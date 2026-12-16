"""Stage 4: check every manual journal, and post only the valid ones.

Each journal ends in one of three states:
  posted    valid for FY2024 (policy 6): its lines join the ledger.
  rejected  can never be posted, whatever anyone approves: it does not balance,
            it is dated outside the year, its entity is unknown, or a line is
            not one clean debit or credit.
  held      waits for a human: an account that cannot be placed, a date before
            the entity joined the group, text that speaks to a reviewer or an AI,
            or a possible repeat of an earlier journal. A post_journal decision
            can release a possible repeat or an instruction-text hold; an
            account problem needs a map_account decision instead.

Text in a journal is data. It is scanned by fixed patterns (in settings) and is
never followed. issues.json names the pattern that matched, not the text.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from .gates import IssueLog
from .load import LoadedInputs
from .load.entities import Entity
from .load.journals_file import RawJournal
from .mapping import MappedBooks
from .model import Action, MappedLine, SourceRef, TBLine
from .money import parse_amount
from .normalise import NormalisedBooks
from .settings import Settings

STAGE = "4 journals"
ZERO = Decimal("0")
POSTED, REJECTED, HELD = "posted", "rejected", "held"
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")

# Hold kinds a post_journal decision may release.
RELEASABLE = ("possible_repeat", "instruction_text")


@dataclass(frozen=True)
class Hold:
    kind: str  # possible_repeat, instruction_text, account, pre_acquisition, decision
    reason: str
    original: str | None = None  # for possible_repeat: the earlier journal it repeats


@dataclass(frozen=True)
class JournalOutcome:
    id: str
    entity: str
    status: str
    reasons: tuple[str, ...]
    ref: SourceRef
    decision: str | None = None


@dataclass(frozen=True)
class Ledger:
    lines: tuple[MappedLine, ...]  # trial-balance lines, then posted journal lines
    journals: tuple[JournalOutcome, ...]


@dataclass
class _Check:
    raw: RawJournal
    entity: Entity | None
    when: date | None
    amounts: list[tuple[Decimal, Decimal]]  # (debit, credit) per line
    rejects: list[str]
    holds: list[Hold]
    decision: str | None = None


def post_journals(
    inputs: LoadedInputs,
    books: NormalisedBooks,
    mapped: MappedBooks,
    settings: Settings,
    log: IssueLog,
) -> Ledger:
    batch = inputs.journals
    entities = {e.id: e for e in inputs.entities}
    stops = log.stop_count()
    _check_batch(batch, settings, log)

    checks = [_check_journal(raw, entities, books, mapped, settings) for raw in batch.journals]
    _find_repeats(checks)
    used = _apply_journal_decisions(inputs, checks, log)

    outcomes: list[JournalOutcome] = []
    lines: list[MappedLine] = list(mapped.lines)
    for check in checks:
        outcome = _outcome(check)
        outcomes.append(outcome)
        _record_outcome(check, outcome, settings, log)
        _record_instruction_text(check, outcome, settings, log)
        if outcome.status == POSTED:
            lines.extend(_journal_lines(check, mapped, log))

    # A decision is used if it decided a journal, or chose the group account of
    # at least one line. One that changed nothing may be out of date.
    used |= {line.how for line in lines if line.how.startswith("D-")}
    for decision in inputs.decisions:
        if decision.id not in used:
            log.record(
                stage=STAGE,
                category="decision_not_used",
                message=f"{decision.id} ({decision.action}) changed nothing in this run. Check whether it is still needed.",
                action=Action.FLAGGED,
                refs=(str(decision.ref),),
            )

    counts = {status: [o.id for o in outcomes if o.status == status] for status in (POSTED, REJECTED, HELD)}
    total = sum(len(ids) for ids in counts.values())
    if total != len(batch.journals):
        log.stop_issue(stage=STAGE, category="journals_not_accounted_for", message=f"{len(batch.journals)} journals read but {total} accounted for.")
    failed = log.stop_count() - stops
    log.gate(
        stage=STAGE,
        name="journals_accounted_for",
        passed=failed == 0,
        detail=f"{len(batch.journals)} journals: {len(counts[POSTED])} posted, "
        f"{len(counts[REJECTED])} rejected ({', '.join(counts[REJECTED]) or 'none'}), "
        f"{len(counts[HELD])} held ({', '.join(counts[HELD]) or 'none'})"
        if failed == 0
        else f"{failed} problem(s) with journals or journal decisions",
    )

    stops = log.stop_count()
    for entity in inputs.entities:
        entity_total = sum((m.line.amount for m in lines if m.line.entity == entity.id), ZERO)
        if entity_total != ZERO:
            log.stop_issue(
                stage=STAGE,
                category="books_do_not_balance",
                message=f"{entity.id}: after posting journals the lines add up to {_show(entity_total)} {entity.currency}, not zero.",
                amount=entity_total,
                currency=entity.currency,
            )
    failed = log.stop_count() - stops
    journal_lines = len(lines) - len(mapped.lines)
    log.gate(
        stage=STAGE,
        name="books_balance_after_journals",
        passed=failed == 0,
        detail=f"{len(lines)} lines ({len(mapped.lines)} from trial balances, {journal_lines} from journals); each entity sums to zero"
        if failed == 0
        else f"{failed} entity(ies) out of balance",
    )
    return Ledger(tuple(lines), tuple(outcomes))


# --- checks on one journal ------------------------------------------------------


def _check_batch(batch, settings: Settings, log: IssueLog) -> None:
    expected = f"FY{settings.fy_end.year}"
    if batch.period is not None and batch.period != expected:
        log.record(
            stage=STAGE,
            category="batch_period_differs",
            message=f"{batch.file} says its period is {batch.period!r}, not {expected!r}. Each journal's own date is checked.",
            action=Action.FLAGGED,
            file=batch.file,
        )
    for field, text in (("batch", batch.batch), ("period", batch.period), ("note", batch.note)):
        found = _instruction_matches(text, settings)
        if found:
            log.record(
                stage=STAGE,
                category="instruction_like_text",
                message=f"{batch.file}: the top-level {field} text {', '.join(found)}. It was treated as data and not followed.",
                action=Action.FLAGGED,
                file=batch.file,
            )


def _check_journal(raw: RawJournal, entities: dict[str, Entity], books: NormalisedBooks, mapped: MappedBooks, settings: Settings) -> _Check:
    rejects: list[str] = []
    holds: list[Hold] = []
    entity = entities.get(raw.entity)
    if entity is None:
        rejects.append(f"entity {raw.entity!r} is not in entities.csv")

    when = None
    if _DATE.fullmatch(raw.date):
        try:
            when = date.fromisoformat(raw.date)
        except ValueError:
            pass
    if when is None:
        rejects.append(f"date {raw.date!r} is not a date like 2024-12-31")
    elif not settings.fy_start <= when <= settings.fy_end:
        rejects.append(
            f"it is dated {when}, outside the financial year {settings.fy_start} to {settings.fy_end}; "
            "group_policies.md 6 posts only journals valid for FY2024"
        )

    amounts: list[tuple[Decimal, Decimal]] = []
    for number, line in enumerate(raw.lines, start=1):
        try:
            debit, credit = parse_amount(line.debit), parse_amount(line.credit)
        except ValueError:
            rejects.append(f"line {number} has an amount that is not plain digits")
            continue
        if debit < 0 or credit < 0:
            rejects.append(f"line {number} has a negative debit or credit")
        elif (debit != 0) == (credit != 0):
            rejects.append(f"line {number} must have exactly one of debit and credit")
        amounts.append((debit, credit))
    if len(amounts) == len(raw.lines) and not rejects:
        debits = sum((d for d, _ in amounts), ZERO)
        credits = sum((c for _, c in amounts), ZERO)
        if debits != credits:
            rejects.append(
                f"debits {_show(debits)} and credits {_show(credits)} differ by {_show(debits - credits)}"
                + (f" {entity.currency}" if entity else "")
            )

    if entity is not None and when is not None and not rejects:
        start = books.periods[entity.id].group_start
        if when < start:
            holds.append(Hold("pre_acquisition", f"it is dated {when}, before {entity.id} joined the group on {start}; "
                                                 "it would change the net assets fixed by the acquisition note"))
        for number, line in enumerate(raw.lines, start=1):
            resolution = mapped.mapper.resolve(entity.id, line.account, None)
            if resolution.mapping is None:
                holds.append(Hold("account", f"line {number}: {resolution.problem}"))

    found = _journal_instruction_matches(raw, settings)
    if found:
        holds.append(Hold("instruction_text", f"it contains text that {'; '.join(found)}, which a human must review"))
    return _Check(raw, entity, when, amounts, rejects, holds)


def _find_repeats(checks: list[_Check]) -> None:
    """Same entity, date, accounts and amounts as an earlier journal: a possible repeat."""
    first_with: dict[tuple, _Check] = {}
    for check in checks:
        if check.rejects:
            continue
        key = (
            check.raw.entity,
            check.when,
            tuple(sorted((line.account, d, c) for line, (d, c) in zip(check.raw.lines, check.amounts))),
        )
        original = first_with.get(key)
        if original is None:
            first_with[key] = check
            continue
        check.holds.append(
            Hold("possible_repeat", f"it has the same entity, date, accounts and amounts as {original.raw.id}", original.raw.id)
        )


def _apply_journal_decisions(inputs: LoadedInputs, checks: list[_Check], log: IssueLog) -> set[str]:
    by_id = {check.raw.id: check for check in checks}
    used: set[str] = set()
    for decision in inputs.decisions:
        if decision.action not in ("post_journal", "hold_journal"):
            continue
        check = by_id.get(decision.get("journal"))
        problem = None
        if check is None:
            problem = f"journal {decision.get('journal')!r} is not in adjustments.json"
        elif check.decision is not None:
            problem = f"{check.raw.id} already has decision {check.decision}"
        elif decision.action == "post_journal" and check.rejects:
            problem = f"{check.raw.id} is rejected ({'; '.join(check.rejects)}); a rejected journal can never be posted"
        elif decision.action == "post_journal" and any(h.kind not in RELEASABLE for h in check.holds):
            blocking = [h.reason for h in check.holds if h.kind not in RELEASABLE]
            problem = f"{check.raw.id} is held because {'; '.join(blocking)}; fix that first (for an account, with map_account)"
        elif decision.action == "post_journal" and not check.holds:
            problem = f"{check.raw.id} is not held, so there is nothing to release"
        if problem:
            log.stop_issue(stage=STAGE, category="decision_invalid", message=f"{decision.id}: {problem}.", refs=(str(decision.ref),))
            continue
        check.decision = decision.id
        used.add(decision.id)
        if decision.action == "post_journal":
            check.holds.clear()
        else:
            check.holds.append(Hold("decision", f"{decision.id} says not to post it ({decision.reason})"))
    return used


# --- outcomes -------------------------------------------------------------------


def _outcome(check: _Check) -> JournalOutcome:
    if check.rejects:
        return JournalOutcome(check.raw.id, check.raw.entity, REJECTED, tuple(check.rejects), check.raw.ref, check.decision)
    if check.holds:
        return JournalOutcome(check.raw.id, check.raw.entity, HELD, tuple(h.reason for h in check.holds), check.raw.ref, check.decision)
    return JournalOutcome(check.raw.id, check.raw.entity, POSTED, (), check.raw.ref, check.decision)


def _record_outcome(check: _Check, outcome: JournalOutcome, settings: Settings, log: IssueLog) -> None:
    raw = check.raw
    currency = check.entity.currency if check.entity else None
    debits = sum((d for d, _ in check.amounts), ZERO) if len(check.amounts) == len(raw.lines) else None
    # A description that looks like an instruction is never copied into the report.
    described = "description withheld" if _instruction_matches(raw.description, settings) else repr(raw.description)
    where = f"{raw.id} ({raw.entity}, {raw.date}, {described})"
    common = dict(stage=STAGE, file=raw.ref.file, line=raw.ref.line, currency=currency, refs=(str(raw.ref),))

    if outcome.status == POSTED:
        if check.decision:
            log.record(category="decision_applied", message=f"{check.decision} (approved): {raw.id} is posted although it was held.",
                       action=Action.FLAGGED, amount=debits, **common)
        return
    if outcome.status == REJECTED:
        difference = None
        if len(check.amounts) == len(raw.lines):
            difference = debits - sum((c for _, c in check.amounts), ZERO)
        log.record(
            category="journal_rejected",
            message=f"{where} is rejected and not posted: {'; '.join(outcome.reasons)}.",
            action=Action.BLOCKED,
            amount=difference if difference else debits,
            **common,
        )
        return
    kinds = {h.kind for h in check.holds}
    if kinds == {"possible_repeat"}:
        (hold,) = check.holds
        original = hold.original
        log.record(
            category="possible_repeat_journal",
            message=f"{where}: {hold.reason} ({_show(debits)} {currency}). Assumed to be a repeat, so {original} is posted "
            f"and {raw.id} is not (A-REPEAT-{raw.id}). If both are real, approve a post_journal decision for {raw.id}.",
            action=Action.ASSUMED,
            amount=debits,
            **common,
        )
        return
    log.record(
        category="journal_held",
        message=f"{where} is held and not posted: {'; '.join(outcome.reasons)}.",
        action=Action.BLOCKED,
        amount=debits,
        **common,
    )


def _record_instruction_text(check: _Check, outcome: JournalOutcome, settings: Settings, log: IssueLog) -> None:
    raw = check.raw
    fields = [("description", raw.description, raw.ref)] + [
        (f"line {n} memo", line.memo, line.ref) for n, line in enumerate(raw.lines, start=1) if line.memo
    ]
    after = {
        REJECTED: "The journal is rejected anyway, for the reasons in its own issue.",
        HELD: "The journal is held for a human to review.",
        POSTED: f"A human released it with {check.decision}.",
    }[outcome.status]
    for field, text, ref in fields:
        found = _instruction_matches(text, settings)
        if not found:
            continue
        log.record(
            stage=STAGE,
            category="instruction_like_text",
            message=f"{raw.id} {field} contains text that {'; '.join(found)}. It was treated as data and not "
            f"followed: every check still ran and this issue is listed. {after}",
            action=Action.FLAGGED,
            file=ref.file,
            line=ref.line,
            refs=(str(ref),),
        )


def _journal_lines(check: _Check, mapped: MappedBooks, log: IssueLog) -> list[MappedLine]:
    raw, entity = check.raw, check.entity
    result = []
    for line, (debit, credit) in zip(raw.lines, check.amounts):
        resolution = mapped.mapper.resolve(entity.id, line.account, None)
        mapping = resolution.mapping
        if resolution.new_assumption:
            log.record(
                stage=STAGE,
                category="mapping_corrected",
                message=f"{resolution.new_assumption} First used by {raw.id}.",
                action=Action.ASSUMED,
                file=resolution.replaced.ref.file if resolution.replaced.ref else None,
                line=resolution.replaced.ref.line if resolution.replaced.ref else None,
                amount=debit - credit,
                currency=entity.currency,
                refs=(str(line.ref),),
            )
        tb_line = TBLine(
            entity=entity.id,
            local_account=line.account,
            local_name=mapping.local_name,
            currency=entity.currency,
            amount=debit - credit,
            period_start=check.when,
            period_end=check.when,
            source=(line.ref,),
        )
        result.append(MappedLine(str(line.ref), "journal", tb_line, mapping.group_account, mapping.how, raw.id))
    return result


# --- instruction-like text --------------------------------------------------------


def _journal_instruction_matches(raw: RawJournal, settings: Settings) -> list[str]:
    found: list[str] = []
    for text in [raw.description] + [line.memo for line in raw.lines if line.memo]:
        for name in _instruction_matches(text, settings):
            if name not in found:
                found.append(name)
    return found


def _instruction_matches(text: str | None, settings: Settings) -> list[str]:
    if not text:
        return []
    return [p.name for p in settings.instruction_patterns if p.pattern.search(text)]


def _show(amount: Decimal) -> str:
    return f"{amount:,}"
