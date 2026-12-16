"""Stage 2: turn every trial balance into TBLines (debit = plus) and check them.

What happens here, in order, with a STOP gate after each step:
  1. Work out the period each trial balance covers, and the period the group
     needs. India's year ends 31 March, so its trial balance at 31 December
     2024 covers 1 April to 31 December ("FY25 YTD").
  2. Read every row with the reader for its ERP format.
  3. Check that each trial balance balances (debits = credits).
  4. Where an entity joined the group during its year (India, 1 July 2024),
     check the monthly figures against the trial balance, then cut income and
     expense at the acquisition date. The part before it is "pre-acquisition":
     it belongs to the net assets the group bought, not to group profit.
  5. Check the acquisition note against entities.csv, against itself, and
     against the monthly figures.
  6. Check that every source row was used and that each entity still balances
     after the cut.

Nothing is rounded here; amounts stay exact. Nothing is merged: two rows with
the same account stay two lines (the UK's wages on two cost centres), so
neither can overwrite the other.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

from .gates import IssueLog
from .load import LoadedInputs
from .load.acquisition_note import AcquisitionNote
from .load.entities import Entity
from .load.tb_formats import FORMATS, MonthlyAmount, ReadContext, read_tally_monthly
from .model import Action, SourceRef, TBLine
from .settings import Settings

STAGE = "2 normalise"
ZERO = Decimal("0")


@dataclass(frozen=True)
class EntityPeriod:
    """books_start..year_end: what the trial balance covers (year to date).
    group_start..year_end: the income and expense that belong to the group."""

    entity: str
    books_start: date
    group_start: date
    year_end: date
    label: str  # e.g. "FY25 YTD": India's year ending 31 March 2025, to date

    @property
    def needs_cut(self) -> bool:
        return self.books_start < self.group_start


@dataclass(frozen=True)
class NormalisedBooks:
    lines: tuple[TBLine, ...]
    periods: dict[str, EntityPeriod]
    acquired_in_year: dict[str, AcquisitionNote]  # entity id -> its acquisition note


def normalise(inputs: LoadedInputs, settings: Settings, log: IssueLog) -> NormalisedBooks:
    entities = inputs.entities

    # 1. Periods.
    stops = log.stop_count()
    periods = {}
    for entity in entities:
        period = _entity_period(entity, settings, inputs, log)
        if period is not None:
            periods[entity.id] = period
    failed = log.stop_count() - stops
    log.gate(
        stage=STAGE,
        name="periods_known",
        passed=failed == 0,
        detail="; ".join(
            f"{p.entity} books {p.books_start}..{p.year_end}, group from {p.group_start}" for p in periods.values()
        )
        if failed == 0
        else f"{failed} problem(s) with entity periods",
    )

    # 2. Read every row.
    stops = log.stop_count()
    tb_lines: dict[str, list[TBLine]] = {}
    monthly: dict[str, list[MonthlyAmount]] = {}
    for entity in entities:
        period = periods[entity.id]
        ctx = ReadContext(entity, period.books_start, period.year_end, period.label, log, STAGE)
        tb_lines[entity.id] = FORMATS[entity.erp_system].read(ctx, inputs.tb_rows[entity.id])
        if entity.id in inputs.monthly_rows:
            monthly[entity.id] = read_tally_monthly(ctx, inputs.monthly_rows[entity.id])
    failed = log.stop_count() - stops
    log.gate(
        stage=STAGE,
        name="values_readable",
        passed=failed == 0,
        detail=f"{sum(len(v) for v in tb_lines.values())} trial-balance lines and "
        f"{sum(len(v) for v in monthly.values())} monthly amounts read"
        if failed == 0
        else f"{failed} value(s) could not be read",
    )

    # 3. Each trial balance balances.
    stops = log.stop_count()
    details = []
    for entity in entities:
        details.append(_check_balances(entity, tb_lines[entity.id], log))
    failed = log.stop_count() - stops
    log.gate(stage=STAGE, name="trial_balances_balance", passed=failed == 0, detail="; ".join(details))

    for entity in entities:
        _flag_repeated_accounts(entity, tb_lines[entity.id], log)

    # 4. Cut income and expense at the acquisition date where needed.
    stops = log.stop_count()
    lines: list[TBLine] = []
    cut_details = []
    for entity in entities:
        period = periods[entity.id]
        if not period.needs_cut:
            lines.extend(tb_lines[entity.id])
            continue
        entity_lines, detail = _cut_at_acquisition(entity, period, tb_lines[entity.id], monthly.get(entity.id, []), log)
        lines.extend(entity_lines)
        cut_details.append(detail)
    failed = log.stop_count() - stops
    log.gate(
        stage=STAGE,
        name="monthly_figures_agree",
        passed=failed == 0,
        detail="; ".join(cut_details) or "no entity needed a cut",
    )

    # 5. The acquisition note.
    stops = log.stop_count()
    acquired = _check_acquisition_note(entities, periods, inputs.note, lines, settings, log)
    failed = log.stop_count() - stops
    log.gate(
        stage=STAGE,
        name="acquisition_note_agrees",
        passed=failed == 0,
        detail=f"{failed} disagreement(s) with the acquisition note"
        if failed
        else "; ".join(f"{eid}: completion {n.completion_date}, {n.interest_pct.value}%, "
                       f"net assets {_show(n.net_assets.value)} {n.table_currency}" for eid, n in acquired.items())
        or "no entity was acquired this year",
    )

    # 6. Every row used; still balanced.
    stops = log.stop_count()
    _check_every_row_used(inputs, lines, log)
    for entity in entities:
        total = sum((line.amount for line in lines if line.entity == entity.id), ZERO)
        if total != ZERO:
            log.stop_issue(
                stage=STAGE,
                category="lines_do_not_balance",
                message=f"{entity.id}: after the cut the lines add up to {_show(total)}, not zero.",
                amount=total,
                currency=entity.currency,
            )
    failed = log.stop_count() - stops
    log.gate(
        stage=STAGE,
        name="every_row_used_once",
        passed=failed == 0,
        detail=f"{len(lines)} lines; every trial-balance and monthly row used, each entity sums to zero"
        if failed == 0
        else f"{failed} problem(s)",
    )
    return NormalisedBooks(tuple(lines), periods, acquired)


# --- 1. periods -------------------------------------------------------------


def _entity_period(entity: Entity, settings: Settings, inputs: LoadedInputs, log: IssueLog) -> EntityPeriod | None:
    fy_start, fy_end = settings.fy_start, settings.fy_end
    # The entity's own year that contains the group year end.
    own_end = date(fy_end.year, entity.year_end_month, entity.year_end_day)
    if own_end < fy_end:
        own_end = date(fy_end.year + 1, entity.year_end_month, entity.year_end_day)
    books_start = date(own_end.year - 1, entity.year_end_month, entity.year_end_day) + timedelta(days=1)
    label = f"FY{own_end.year % 100:02d} YTD"

    def stop(category: str, message: str) -> None:
        log.stop_issue(stage=STAGE, category=category, message=message, file=entity.ref.file, line=entity.ref.line)

    group_start = fy_start
    if entity.acquisition_date is not None:
        if entity.acquisition_date > fy_end:
            stop("acquired_after_year_end", f"{entity.id} was acquired on {entity.acquisition_date}, after the year end {fy_end}.")
            return None
        group_start = max(fy_start, entity.acquisition_date)
    if books_start > group_start:
        stop(
            "books_start_too_late",
            f"{entity.id}'s trial balance starts on {books_start} (its year ends {entity.year_end_day}/{entity.year_end_month}), "
            f"but the group needs its figures from {group_start}. Figures for the gap are missing.",
        )
        return None
    period = EntityPeriod(entity.id, books_start, group_start, fy_end, label)
    if period.needs_cut:
        if group_start.day != 1:
            stop(
                "acquisition_not_month_start",
                f"{entity.id} joined the group on {group_start}, which is not the first day of a month. "
                "Monthly figures cannot be cut there, and the system will not spread a month by days.",
            )
            return None
        if entity.id not in inputs.monthly_rows:
            stop(
                "monthly_figures_missing",
                f"{entity.id}'s trial balance starts on {books_start} but the group needs figures only from {group_start}, "
                "and there is no monthly file to cut them with.",
            )
            return None
    return period


# --- 3. balance -------------------------------------------------------------


def _check_balances(entity: Entity, lines: list[TBLine], log: IssueLog) -> str:
    debits = sum((line.amount for line in lines if line.amount > 0), ZERO)
    credits = -sum((line.amount for line in lines if line.amount < 0), ZERO)
    difference = debits - credits
    if difference != ZERO:
        log.stop_issue(
            stage=STAGE,
            category="trial_balance_does_not_balance",
            message=f"{entity.tb_file} does not balance: debits {_show(debits)}, credits {_show(credits)}, "
            f"difference {_show(difference)} {entity.currency}.",
            file=entity.tb_file,
            amount=difference,
            currency=entity.currency,
        )
    return f"{entity.id} Dr {_show(debits)} = Cr {_show(credits)} {entity.currency}" if difference == ZERO else (
        f"{entity.id} out by {_show(difference)} {entity.currency}"
    )


def _flag_repeated_accounts(entity: Entity, lines: list[TBLine], log: IssueLog) -> None:
    """An account on more than one row. All rows are kept, as separate lines."""
    by_account: dict[str, list[TBLine]] = defaultdict(list)
    for line in lines:
        by_account[line.local_account].append(line)
    for account in sorted(by_account, key=lambda a: by_account[a][0].source[0].sort_key()):
        rows = by_account[account]
        if len(rows) < 2:
            continue
        total = sum((line.amount for line in rows), ZERO)
        refs = tuple(str(line.source[0]) for line in rows)
        line_numbers = ", ".join(str(line.source[0].line) for line in rows)
        centres = [line.cost_centre for line in rows]
        if all(centres) and len(set(centres)) == len(centres):
            category = "account_split_by_cost_centre"
            message = (
                f"{entity.tb_file}: account {account} ({rows[0].local_name}) is on {len(rows)} rows, one per cost centre "
                f"({', '.join(centres)}; lines {line_numbers}). All rows are kept and added together: "
                f"{_show(total)} {entity.currency}."
            )
        else:
            category = "possible_duplicate_row"
            message = (
                f"{entity.tb_file}: account {account} ({rows[0].local_name}) is on {len(rows)} rows with nothing to tell "
                f"them apart (lines {line_numbers}). The trial balance balances with all of them, so all are kept "
                f"({_show(total)} {entity.currency}); please confirm this is not a repeated row."
            )
        log.record(
            stage=STAGE,
            category=category,
            message=message,
            action=Action.FLAGGED,
            file=entity.tb_file,
            line=rows[0].source[0].line,
            amount=total,
            currency=entity.currency,
            refs=refs,
        )


# --- 4. the cut at the acquisition date --------------------------------------


def _cut_at_acquisition(
    entity: Entity,
    period: EntityPeriod,
    lines: list[TBLine],
    monthly: list[MonthlyAmount],
    log: IssueLog,
) -> tuple[list[TBLine], str]:
    monthly_file = monthly[0].ref.file if monthly else "the monthly file"
    stops_before = log.stop_count()

    def stop(category: str, message: str, *, line: int | None = None, amount: Decimal | None = None, refs=()) -> None:
        log.stop_issue(
            stage=STAGE,
            category=category,
            message=message,
            file=monthly_file,
            line=line,
            amount=amount,
            currency=entity.currency if amount is not None else None,
            refs=tuple(refs),
        )

    expected_months = _months(period.books_start, period.year_end)
    by_ledger: dict[str, list[MonthlyAmount]] = defaultdict(list)
    for item in monthly:
        if item.month not in expected_months:
            stop(
                "month_outside_period",
                f"{monthly_file} line {item.ref.line}: month {item.month:%Y-%m} is outside the trial-balance period "
                f"{period.books_start}..{period.year_end}.",
                line=item.ref.line,
            )
            continue
        by_ledger[item.ledger].append(item)

    tb_by_account: dict[str, list[TBLine]] = defaultdict(list)
    for line in lines:
        tb_by_account[line.local_account].append(line)

    for ledger, items in by_ledger.items():
        months = [item.month for item in items]
        repeated = sorted({m for m in months if months.count(m) > 1})
        missing = [m for m in expected_months if m not in months]
        if repeated:
            stop(
                "month_repeated",
                f"{monthly_file}: ledger {ledger} has more than one row for {', '.join(f'{m:%Y-%m}' for m in repeated)}.",
                refs=[str(i.ref) for i in items if i.month in repeated],
            )
        if missing:
            stop(
                "month_missing",
                f"{monthly_file}: ledger {ledger} has no row for {', '.join(f'{m:%Y-%m}' for m in missing)}, "
                "so the cut at the acquisition date cannot be checked.",
            )
        matches = tb_by_account.get(ledger, [])
        if len(matches) != 1:
            stop(
                "monthly_ledger_not_in_tb" if not matches else "monthly_ledger_ambiguous",
                f"{monthly_file}: ledger {ledger} is on {len(matches)} rows of {entity.tb_file}; it must be on exactly one.",
            )
            continue
        tb_line = matches[0]
        monthly_total = sum((item.amount for item in items), ZERO)
        if monthly_total != tb_line.amount:
            difference = monthly_total - tb_line.amount
            stop(
                "monthly_total_differs_from_tb",
                f"{monthly_file}: ledger {ledger} months add up to {_show(monthly_total)} but {tb_line.source[0]} "
                f"shows {_show(tb_line.amount)}; difference {_show(difference)} {entity.currency}.",
                amount=difference,
                refs=[str(tb_line.source[0])],
            )
        names = {item.name for item in items}
        if names != {tb_line.local_name}:
            log.record(
                stage=STAGE,
                category="ledger_name_differs",
                message=f"{monthly_file}: ledger {ledger} is named {sorted(names)} but {tb_line.source[0]} calls it "
                f"{tb_line.local_name!r}. Matched by code.",
                action=Action.FLAGGED,
                file=monthly_file,
                refs=(str(tb_line.source[0]),),
            )

    if log.stop_count() > stops_before:
        return list(lines), f"{entity.id} not cut"

    result: list[TBLine] = []
    pre_total = post_total = ZERO
    day_before = period.group_start - timedelta(days=1)
    for line in lines:
        items = by_ledger.get(line.local_account)
        if items is None:
            result.append(line)  # a balance-sheet item: a balance at the year end, not a flow
            continue
        before = sorted((i for i in items if i.month < period.group_start), key=lambda i: i.month)
        after = sorted((i for i in items if i.month >= period.group_start), key=lambda i: i.month)
        for part, start, end, pre in ((before, period.books_start, day_before, True), (after, period.group_start, period.year_end, False)):
            if not part:
                continue
            amount = sum((i.amount for i in part), ZERO)
            if pre:
                pre_total += amount
            else:
                post_total += amount
            result.append(
                TBLine(
                    entity=line.entity,
                    local_account=line.local_account,
                    local_name=line.local_name,
                    currency=line.currency,
                    amount=amount,
                    period_start=start,
                    period_end=end,
                    source=tuple(i.ref for i in part),
                    replaces=line.source,
                    cost_centre=line.cost_centre,
                    pre_acquisition=pre,
                )
            )

    # Profit = credit, so profit is minus the sum of income and expense lines.
    pre_profit, post_profit = -pre_total, -post_total
    log.record(
        stage=STAGE,
        category="income_cut_at_acquisition",
        message=(
            f"{entity.tb_file} covers {period.books_start} to {period.year_end} ({period.label}), but the group owns "
            f"{entity.id} only from {period.group_start}. Income and expense were cut by month using {monthly_file}: "
            f"profit before {period.group_start} {_show(pre_profit)} {entity.currency} (pre-acquisition: part of the net "
            f"assets bought, not group profit); profit from {period.group_start} {_show(post_profit)} {entity.currency} "
            f"(group). Together {_show(pre_profit + post_profit)}, which agrees with the trial balance."
        ),
        action=Action.FLAGGED,
        file=entity.tb_file,
        amount=pre_profit,
        currency=entity.currency,
        refs=(str(entity.ref),),  # the acquisition date in entities.csv
    )
    detail = (
        f"{entity.id}: {len(by_ledger)} ledgers x {len(expected_months)} months agree with {entity.tb_file}; "
        f"profit before {period.group_start} {_show(pre_profit)}, after {_show(post_profit)} {entity.currency}"
    )
    return result, detail


def _months(start: date, end: date) -> list[date]:
    months = []
    current = date(start.year, start.month, 1)
    while current <= end:
        months.append(current)
        current = date(current.year + current.month // 12, current.month % 12 + 1, 1)
    return months


# --- 5. the acquisition note -------------------------------------------------


def _check_acquisition_note(
    entities: tuple[Entity, ...],
    periods: dict[str, EntityPeriod],
    note: AcquisitionNote | None,
    lines: list[TBLine],
    settings: Settings,
    log: IssueLog,
) -> dict[str, AcquisitionNote]:
    acquired_in_year = [e for e in entities if e.acquisition_date is not None and e.acquisition_date >= settings.fy_start]
    if note is None:
        for entity in acquired_in_year:
            _note_stop(log, None, "acquisition_note_missing", f"{entity.id} was acquired on {entity.acquisition_date} but no acquisition note describes it.")
        return {}

    matches = [e for e in entities if e.legal_name == note.subsidiary_name]
    if len(matches) != 1:
        _note_stop(log, note.name_ref, "acquisition_note_unknown_entity", f"the note is about {note.subsidiary_name!r}, which is not a legal name in entities.csv.")
        return {}
    entity = matches[0]
    for other in acquired_in_year:
        if other.id != entity.id:
            _note_stop(log, None, "acquisition_note_missing", f"{other.id} was acquired on {other.acquisition_date} but no acquisition note describes it.")
    if entity.acquisition_date is None:
        _note_stop(log, note.name_ref, "acquisition_note_about_parent", f"the note describes {entity.id}, which entities.csv lists as the parent.")
        return {}

    period = periods[entity.id]
    checks = [
        (note.completion_date == entity.acquisition_date, note.completion_ref,
         f"completion date {note.completion_date} differs from {entity.ref} acquisition_date {entity.acquisition_date}"),
        (note.interest_pct.value == entity.ownership_pct, note.interest_pct.ref,
         f"interest acquired {note.interest_pct.value}% differs from {entity.ref} ownership_pct {entity.ownership_pct}"),
        (note.table_currency == entity.currency, note.table_ref,
         f"the net-assets table is in {note.table_currency}, but {entity.id}'s currency is {entity.currency}"),
        ((note.year_end_month, note.year_end_day) == (entity.year_end_month, entity.year_end_day), note.year_ref,
         f"the note's year end {note.year_end_day}/{note.year_end_month} differs from {entity.ref} "
         f"{entity.year_end_day}/{entity.year_end_month}"),
        (note.reserves_date == period.books_start, note.reserves_opening.ref,
         f"reserves are given at {note.reserves_date}, not at the start of {entity.id}'s year {period.books_start}"),
        ((note.profit_from, note.profit_to) == (period.books_start, period.group_start - timedelta(days=1)),
         note.pre_acquisition_profit.ref,
         f"the profit is for {note.profit_from}..{note.profit_to}, not for "
         f"{period.books_start}..{period.group_start - timedelta(days=1)} (start of year to the day before completion)"),
    ]
    for ok, ref, message in checks:
        if not ok:
            _note_stop(log, ref, "acquisition_note_disagrees", message + ".")

    parts = note.share_capital.value + note.reserves_opening.value + note.pre_acquisition_profit.value
    if parts != note.net_assets.value:
        _note_stop(
            log,
            note.net_assets.ref,
            "acquisition_note_does_not_add_up",
            f"share capital {_show(note.share_capital.value)} + reserves {_show(note.reserves_opening.value)} + profit "
            f"{_show(note.pre_acquisition_profit.value)} = {_show(parts)}, but the note gives net assets "
            f"{_show(note.net_assets.value)}; difference {_show(parts - note.net_assets.value)}.",
            amount=parts - note.net_assets.value,
            currency=note.table_currency,
        )

    if period.needs_cut:
        pre_profit = -sum((line.amount for line in lines if line.entity == entity.id and line.pre_acquisition), ZERO)
        if pre_profit != note.pre_acquisition_profit.value:
            _note_stop(
                log,
                note.pre_acquisition_profit.ref,
                "pre_acquisition_profit_differs",
                f"the note gives profit before completion of {_show(note.pre_acquisition_profit.value)}, but the monthly "
                f"figures give {_show(pre_profit)}; difference {_show(pre_profit - note.pre_acquisition_profit.value)} "
                f"{entity.currency}.",
                amount=pre_profit - note.pre_acquisition_profit.value,
                currency=entity.currency,
            )
    return {entity.id: note}


def _note_stop(log: IssueLog, ref: SourceRef | None, category: str, message: str, **details) -> None:
    log.stop_issue(
        stage=STAGE,
        category=category,
        message=f"acquisition_note.md: {message}",
        file=ref.file if ref else "acquisition_note.md",
        line=ref.line if ref else None,
        refs=(str(ref),) if ref else (),
        **details,
    )


# --- 6. completeness ---------------------------------------------------------


def _check_every_row_used(inputs: LoadedInputs, lines: list[TBLine], log: IssueLog) -> None:
    """Every source row feeds a line, and no line has a source we did not read."""
    tb_refs = {row.ref for rows in inputs.tb_rows.values() for row in rows}
    monthly_refs = {row.ref for rows in inputs.monthly_rows.values() for row in rows}
    used_tb: set[SourceRef] = set()
    used_monthly: list[SourceRef] = []
    for line in lines:
        for ref in line.source:
            if ref in tb_refs:
                used_tb.add(ref)
            elif ref in monthly_refs:
                used_monthly.append(ref)
            else:
                log.stop_issue(stage=STAGE, category="line_from_nowhere", message=f"a line cites {ref}, which was not read.")
        used_tb.update(ref for ref in line.replaces if ref in tb_refs)
    for ref in sorted(tb_refs - used_tb, key=SourceRef.sort_key):
        log.stop_issue(stage=STAGE, category="row_not_used", message=f"{ref} was read but feeds no line.", file=ref.file, line=ref.line)
    for ref in sorted(monthly_refs - set(used_monthly), key=SourceRef.sort_key):
        log.stop_issue(stage=STAGE, category="row_not_used", message=f"{ref} was read but feeds no line.", file=ref.file, line=ref.line)
    for ref in sorted({r for r in used_monthly if used_monthly.count(r) > 1}, key=SourceRef.sort_key):
        log.stop_issue(stage=STAGE, category="row_used_twice", message=f"{ref} feeds more than one line.", file=ref.file, line=ref.line)


def _show(amount: Decimal) -> str:
    """An exact amount with thousands commas, for messages. No rounding."""
    return f"{amount:,}"
