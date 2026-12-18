"""Stage 3: give every line a group account, and check what each mapping means.

Where a group account comes from, in order of priority:
  1. an approved decision in decisions.json (map_account);
  2. an assumed fix, when the map file is wrong and the files show the fix;
  3. the entity's map file (map_uk.csv, map_in.csv);
  4. for an entity that keeps group codes in its own books (the US), the code itself.

The mapping-meaning check: a keyword in the local account name says what type
of group account it must be (the rules are in config/settings.toml). When a
map-file row breaks a rule:
  - if the group chart has exactly one account of an allowed type with the same
    name, that account is used, marked "assumed" in issues.json, and a human can
    turn it off with a map_account decision (the files show the fix);
  - otherwise the line cannot be placed and the run stops (we cannot tell what
    is right).
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal

from .gates import IssueLog
from .load import LoadedInputs
from .load.decisions_file import Decision
from .model import Action, GroupAccount, MappedLine, SourceRef, TBLine
from .normalise import NormalisedBooks
from .settings import ACCOUNT_ROLES, GROUP_TYPES, MeaningRule, Settings

STAGE = "3 map"
ZERO = Decimal("0")
STATEMENT_OF_TYPE = {"Asset": "BS", "Liability": "BS", "Equity": "BS", "Revenue": "PL", "Expense": "PL"}


@dataclass(frozen=True)
class AccountMapping:
    entity: str
    local_account: str
    local_name: str  # as named in the map file, or in the chart for group-code entities
    group_account: str
    how: str  # "map_uk.csv:L12", "group code", "A-MAP-UK-2310" or "D-001"
    ref: SourceRef | None = None
    decision: str | None = None


@dataclass(frozen=True)
class Resolution:
    mapping: AccountMapping | None  # None: the account cannot be placed
    problem: str | None = None
    new_assumption: str | None = None  # message for issues.json, the first time an assumption is made
    replaced: AccountMapping | None = None  # the map-file row an assumption replaces


class Mapper:
    """Finds the group account for (entity, local account), once per pair.

    Stage 3 uses it for trial-balance lines and stage 4 for journal lines, so
    both follow exactly the same rules.
    """

    def __init__(
        self,
        chart: dict[str, GroupAccount],
        mappings: dict[str, dict[str, AccountMapping]],
        rules: tuple[MeaningRule, ...],
        map_files: dict[str, str],
        log: IssueLog,
        cash_name: re.Pattern | None = None,
    ) -> None:
        self.chart = chart
        self.mappings = mappings
        self.rules = rules
        self.cash_name = cash_name
        self.map_files = map_files
        self.log = log
        self._cache: dict[tuple[str, str], Resolution] = {}
        self.assumptions: dict[str, AccountMapping] = {}

    def resolve(self, entity: str, account: str, books_name: str | None) -> Resolution:
        key = (entity, account)
        if key in self._cache:
            cached = self._cache[key]
            return Resolution(cached.mapping, cached.problem)  # the assumption is reported once
        result = self._resolve(entity, account, books_name)
        self._cache[key] = result
        if result.mapping is not None:
            self._check_cash(entity, account, books_name or result.mapping.local_name, result.mapping)
        return result

    def _check_cash(self, entity: str, account: str, name: str, mapping: AccountMapping) -> None:
        """Flag a bank or cash account mapped to an asset that is not cash. Nothing is changed."""
        if self.cash_name is None or not self.cash_name.search(name):
            return
        group = self.chart[mapping.group_account]
        cash = sorted(code for code, a in self.chart.items() if a.cash_flow_category == "Cash")
        if group.type != "Asset" or group.cash_flow_category == "Cash" or not cash:
            return  # a bank loan or bank charges is not a cash account; a chart with no cash account cannot be checked
        self.log.record(
            stage=STAGE,
            category="cash_account_mapped_outside_cash",
            message=(f"{mapping.how} maps {entity} {account} ({name}) to {group.code} {group.name}, an asset that is not cash; "
                     f"the name says it is a bank or cash account, and the group chart's cash account(s): {', '.join(cash)}. "
                     "The mapping is kept as given and nothing is changed: a person should check it."),
            action=Action.FLAGGED,
            file=mapping.ref.file if mapping.ref else None,
            line=mapping.ref.line if mapping.ref else None,
        )

    def _resolve(self, entity: str, account: str, books_name: str | None) -> Resolution:
        mapping = self.mappings.get(entity, {}).get(account)
        if mapping is None:
            if entity in self.map_files:
                where = f"{self.map_files[entity]} has no row for it and no approved decision maps it"
            else:
                where = f"{entity} books use group codes, and it is not a code in the group chart"
            return Resolution(None, f"{entity} account {account} cannot be placed: {where}")

        name = books_name or mapping.local_name
        expected = expected_types(name, self.rules)
        group = self.chart[mapping.group_account]
        if expected is None or group.type in expected[1]:
            return Resolution(mapping)
        keywords, types = expected
        conflict = (
            f"{mapping.how} maps {entity} {account} ({name}) to {group.code} {group.name}, a {group.type} account, "
            f"but the keyword {' / '.join(repr(k) for k in keywords)} says it must be {' or '.join(types)}"
        )
        if mapping.decision is not None:
            self.log.record(
                stage=STAGE,
                category="decision_breaks_keyword_rule",
                message=f"{conflict}. Kept, because a human approved it in {mapping.decision}.",
                action=Action.FLAGGED,
                refs=(str(mapping.decision),),
            )
            return Resolution(mapping)

        same_name = [
            a for a in self.chart.values() if _plain(a.name) == _plain(name) and a.type in types
        ]
        if len(same_name) != 1:
            found = "no" if not same_name else f"{len(same_name)}"
            return Resolution(
                None,
                f"{conflict}. The group chart has {found} {' or '.join(types)} account(s) named {name!r}, "
                "so the right account cannot be told from the files",
            )
        fix = same_name[0]
        assumption_id = f"A-MAP-{entity}-{account}"
        assumed = AccountMapping(entity, account, mapping.local_name, fix.code, assumption_id, mapping.ref)
        self.mappings[entity][account] = assumed
        self.assumptions[assumption_id] = assumed
        message = (
            f"{conflict}. The group chart has exactly one {fix.type} account with the same name, {fix.code} {fix.name} "
            f"({fix.ref}), so {fix.code} is used instead ({assumption_id}). The map file itself is not changed. "
            f"To undo this, approve a map_account decision: {entity} {account} -> {group.code}."
        )
        return Resolution(assumed, new_assumption=message, replaced=mapping)


@dataclass(frozen=True)
class MappedBooks:
    chart: dict[str, GroupAccount]
    mapper: Mapper
    lines: tuple[MappedLine, ...]
    used_decisions: frozenset[str]


def map_accounts(inputs: LoadedInputs, books: NormalisedBooks, settings: Settings, log: IssueLog) -> MappedBooks:
    # 1. The chart and the map files.
    stops = log.stop_count()
    chart = _read_chart(inputs, settings, log)
    map_files = dict(settings.map_files)
    mappings = _read_maps(inputs, chart, settings, log)
    failed = log.stop_count() - stops
    log.gate(
        stage=STAGE,
        name="chart_and_maps_valid",
        passed=failed == 0,
        detail=f"{len(chart)} group accounts; map rows: "
        + ", ".join(f"{e} {len(inputs.map_rows[e])}" for e in sorted(inputs.map_rows))
        + f"; group codes used directly by {', '.join(settings.group_code_entities)}"
        if failed == 0
        else f"{failed} problem(s) in the chart or the map files",
    )

    # 2. Approved map_account decisions.
    stops = log.stop_count()
    used = _apply_map_decisions(inputs.decisions, chart, mappings, inputs, log)
    failed = log.stop_count() - stops
    log.gate(
        stage=STAGE,
        name="map_decisions_valid",
        passed=failed == 0,
        detail=f"{len(used)} map_account decision(s) applied" if failed == 0 else f"{failed} decision(s) cannot be applied",
    )

    # 3. Map every trial-balance line.
    stops = log.stop_count()
    mapper = Mapper(chart, mappings, settings.meaning_rules, map_files, log, settings.cash_name)
    by_account: dict[tuple[str, str], list[TBLine]] = defaultdict(list)
    for line in books.lines:
        by_account[(line.entity, line.local_account)].append(line)
    group_of: dict[tuple[str, str], AccountMapping] = {}
    for (entity, account), lines in by_account.items():
        resolution = mapper.resolve(entity, account, lines[0].local_name)
        if resolution.mapping is None:
            log.stop_issue(
                stage=STAGE,
                category="line_cannot_be_mapped",
                message=f"{resolution.problem}. Its trial-balance amount cannot be placed in the group accounts.",
                file=lines[0].source[0].file,
                line=lines[0].source[0].line,
                amount=sum((l.amount for l in lines), ZERO),
                currency=lines[0].currency,
                refs=tuple(str(l.source[0]) for l in lines),
            )
            continue
        group_of[(entity, account)] = resolution.mapping
        if resolution.new_assumption:
            total = sum((l.amount for l in lines), ZERO)
            log.record(
                stage=STAGE,
                category="mapping_corrected",
                message=f"{resolution.new_assumption} Amount affected: {_show(total)} {lines[0].currency}.",
                action=Action.ASSUMED,
                file=resolution.replaced.ref.file if resolution.replaced.ref else None,
                line=resolution.replaced.ref.line if resolution.replaced.ref else None,
                amount=total,
                currency=lines[0].currency,
                refs=tuple(str(l.source[0]) for l in lines),
            )
        mapping = resolution.mapping
        if mapping.ref is not None and _plain(mapping.local_name) != _plain(lines[0].local_name):
            log.record(
                stage=STAGE,
                category="map_name_differs",
                message=f"{mapping.ref} calls {entity} {account} {mapping.local_name!r} but the trial balance calls it "
                f"{lines[0].local_name!r}. Matched by code.",
                action=Action.FLAGGED,
                file=mapping.ref.file,
                line=mapping.ref.line,
                refs=(str(lines[0].source[0]),),
            )

    mapped = [
        MappedLine(_line_id(line), "tb", line, group_of[(line.entity, line.local_account)].group_account,
                   group_of[(line.entity, line.local_account)].how)
        for line in books.lines
        if (line.entity, line.local_account) in group_of
    ]
    for entity in sorted({line.entity for line in books.lines}):
        total = sum((m.line.amount for m in mapped if m.line.entity == entity), ZERO)
        if total != ZERO and log.stop_count() == stops:
            log.stop_issue(stage=STAGE, category="lines_do_not_balance", message=f"{entity}: mapped lines add up to {_show(total)}, not zero.")
    failed = log.stop_count() - stops
    hows = defaultdict(int)
    for m in mapped:
        hows[_how_kind(m.how)] += 1
    log.gate(
        stage=STAGE,
        name="every_line_mapped",
        passed=failed == 0,
        detail=f"{len(mapped)} lines mapped (" + ", ".join(f"{n} by {k}" for k, n in sorted(hows.items())) + ")"
        if failed == 0
        else f"{failed} line(s) cannot be placed",
    )

    # 4. Income and expense were cut by month only for P&L accounts.
    stops = log.stop_count()
    _check_statements(mapped, chart, books, log)
    failed = log.stop_count() - stops
    log.gate(
        stage=STAGE,
        name="statements_consistent",
        passed=failed == 0,
        detail="every line cut by month maps to a P&L account, and every other line of a cut entity to a balance-sheet account"
        if failed == 0
        else f"{failed} line(s) on the wrong statement",
    )

    # 5. The acquisition note's equity agrees with the books.
    stops = log.stop_count()
    details = _check_note_equity(mapped, books, settings, log)
    failed = log.stop_count() - stops
    log.gate(
        stage=STAGE,
        name="acquisition_note_matches_books",
        passed=failed == 0,
        detail="; ".join(details) or "no entity was acquired this year",
    )
    return MappedBooks(chart, mapper, tuple(mapped), frozenset(used))


# --- the chart and the maps ---------------------------------------------------


def _read_chart(inputs: LoadedInputs, settings: Settings, log: IssueLog) -> dict[str, GroupAccount]:
    chart: dict[str, GroupAccount] = {}
    for row in inputs.chart_rows:
        problems = []
        code = row.get("account_code").strip()
        name = row.get("account_name").strip()
        kind = row.get("account_type").strip()
        statement = row.get("statement").strip()
        normal = row.get("normal_balance").strip()
        if not code or not name:
            problems.append("account_code and account_name must not be empty")
        if code in chart:
            problems.append(f"account {code} is listed twice")
        if kind not in GROUP_TYPES:
            problems.append(f"account_type {kind!r} is not one of {', '.join(GROUP_TYPES)}")
        elif statement != STATEMENT_OF_TYPE[kind]:
            problems.append(f"a {kind} account belongs on {STATEMENT_OF_TYPE[kind]}, not {statement!r}")
        if normal not in ("Debit", "Credit"):
            problems.append(f"normal_balance {normal!r} must be Debit or Credit")
        if problems:
            for problem in problems:
                _row_stop(log, row.ref, "bad_chart_row", problem)
            continue
        chart[code] = GroupAccount(code, name, kind, statement, normal, row.ref, (row.get("cash_flow_category") or "").strip())
    for role, code in settings.accounts:
        account = chart.get(code)
        if account is None:
            log.stop_issue(stage=STAGE, category="settings_account_missing", message=f"settings [accounts] {role} = {code}, which is not in {settings.chart_file}.")
        elif account.type != ACCOUNT_ROLES[role]:
            log.stop_issue(stage=STAGE, category="settings_account_wrong_type", message=f"settings [accounts] {role} = {code}, a {account.type} account; it must be {ACCOUNT_ROLES[role]}.")
    return chart


def _read_maps(
    inputs: LoadedInputs, chart: dict[str, GroupAccount], settings: Settings, log: IssueLog
) -> dict[str, dict[str, AccountMapping]]:
    entity_ids = [e.id for e in inputs.entities]
    map_files = dict(settings.map_files)
    mappings: dict[str, dict[str, AccountMapping]] = {}
    for entity in sorted(set(map_files) | set(settings.group_code_entities)):
        if entity not in entity_ids:
            log.stop_issue(stage=STAGE, category="settings_entity_unknown", message=f"settings [mapping] name entity {entity}, which is not in entities.csv.")
    for entity in entity_ids:
        if entity in settings.group_code_entities:
            mappings[entity] = {
                code: AccountMapping(entity, code, account.name, code, "group code") for code, account in chart.items()
            }
            continue
        if entity not in map_files:
            log.stop_issue(
                stage=STAGE,
                category="no_mapping_for_entity",
                message=f"{entity} has no map file in settings [mapping] and is not listed as using group codes.",
            )
            continue
        entity_map: dict[str, AccountMapping] = {}
        for row in inputs.map_rows[entity]:
            local = row.get("local_code").strip()
            name = row.get("local_name").strip()
            group = row.get("group_code").strip()
            if not local:
                _row_stop(log, row.ref, "bad_map_row", "local_code is empty")
            elif local in entity_map:
                _row_stop(log, row.ref, "bad_map_row", f"local_code {local} is already mapped on line {entity_map[local].ref.line}")
            elif group not in chart:
                _row_stop(log, row.ref, "bad_map_row", f"group_code {group!r} is not in {settings.chart_file}")
            else:
                entity_map[local] = AccountMapping(entity, local, name, group, str(row.ref), row.ref)
        mappings[entity] = entity_map
    return mappings


def _apply_map_decisions(
    decisions: tuple[Decision, ...],
    chart: dict[str, GroupAccount],
    mappings: dict[str, dict[str, AccountMapping]],
    inputs: LoadedInputs,
    log: IssueLog,
) -> list[str]:
    used = []
    seen: dict[tuple[str, str], str] = {}
    for decision in decisions:
        if decision.action != "map_account":
            continue
        entity, local, group = decision.get("entity"), decision.get("local_account"), decision.get("group_account")
        problem = None
        if entity not in mappings:
            problem = f"entity {entity!r} is not in entities.csv"
        elif group not in chart:
            problem = f"group account {group!r} is not in the group chart"
        elif (entity, local) in seen:
            problem = f"{entity} {local} is already mapped by {seen[(entity, local)]}"
        if problem:
            log.stop_issue(stage=STAGE, category="decision_invalid", message=f"{decision.id}: {problem}.", refs=(str(decision.ref),))
            continue
        seen[(entity, local)] = decision.id
        before = mappings[entity].get(local)
        name = before.local_name if before else local
        mappings[entity][local] = AccountMapping(entity, local, name, group, decision.id, before.ref if before else None, decision.id)
        used.append(decision.id)
        log.record(
            stage=STAGE,
            category="decision_applied",
            message=f"{decision.id} (approved): {entity} {local} maps to {group} {chart[group].name}"
            + (f", instead of {before.group_account} from {before.how}" if before else "")
            + f". Reason given: {decision.reason}",
            action=Action.FLAGGED,
            refs=(str(decision.ref),),
        )
    return used


# --- checks -------------------------------------------------------------------


def _check_statements(mapped: list[MappedLine], chart: dict[str, GroupAccount], books: NormalisedBooks, log: IssueLog) -> None:
    for m in mapped:
        period = books.periods[m.line.entity]
        if not period.needs_cut:
            continue
        statement = chart[m.group_account].statement
        was_cut = bool(m.line.replaces)
        if was_cut and statement != "PL":
            problem = "was cut by month as income or expense, but maps to a balance-sheet account"
        elif not was_cut and statement != "BS":
            problem = (
                f"maps to a P&L account, but it is not in the monthly file, so it covers {period.books_start} to "
                f"{period.year_end} and cannot be cut at {period.group_start}"
            )
        else:
            continue
        ref = m.line.replaces[0] if was_cut else m.line.source[0]
        log.stop_issue(
            stage=STAGE,
            category="wrong_statement",
            message=f"{ref} {m.line.entity} {m.line.local_account} ({m.line.local_name}) {problem}.",
            file=ref.file,
            line=ref.line,
            amount=m.line.amount,
            currency=m.line.currency,
            refs=(m.id,),
        )


def _check_note_equity(mapped: list[MappedLine], books: NormalisedBooks, settings: Settings, log: IssueLog) -> list[str]:
    details = []
    for entity, note in books.acquired_in_year.items():
        checks = (
            ("share_capital", note.share_capital, "share capital"),
            ("retained_earnings", note.reserves_opening, f"reserves at {note.reserves_date}"),
        )
        for role, note_value, label in checks:
            code = settings.account(role)
            lines = [m for m in mapped if m.line.entity == entity and m.group_account == code]
            books_value = -sum((m.line.amount for m in lines), ZERO)  # equity is a credit
            if books_value != note_value.value:
                log.stop_issue(
                    stage=STAGE,
                    category="acquisition_note_differs_from_books",
                    message=f"acquisition_note.md gives {entity} {label} of {_show(note_value.value)}, but the trial-balance "
                    f"lines mapped to {code} add up to {_show(books_value)}; difference {_show(books_value - note_value.value)}.",
                    file=note_value.ref.file,
                    line=note_value.ref.line,
                    amount=books_value - note_value.value,
                    refs=(str(note_value.ref),) + tuple(m.id for m in lines),
                )
            else:
                details.append(f"{entity} {label} {_show(books_value)} = note")
    return details


# --- small helpers ------------------------------------------------------------


def expected_types(name: str, rules: tuple[MeaningRule, ...]) -> tuple[list[str], tuple[str, ...]] | None:
    """The keyword(s) found in a name and the group types they allow. The longest keyword wins."""
    matches = [rule for rule in rules if rule.matches(name)]
    if not matches:
        return None
    longest = max(len(rule.keyword) for rule in matches)
    best = [rule for rule in matches if len(rule.keyword) == longest]
    types = tuple(t for t in GROUP_TYPES if any(t in rule.group_types for rule in best))
    return sorted(rule.keyword for rule in best), types


def _line_id(line: TBLine) -> str:
    if line.replaces:
        return f"{line.replaces[0]}/{'pre' if line.pre_acquisition else 'group'}"
    return str(line.source[0])


def _how_kind(how: str) -> str:
    if how == "group code":
        return "group code"
    if how.startswith("A-"):
        return "assumption"
    if how.startswith("D-"):
        return "decision"
    return how.split(":")[0]


def _plain(name: str) -> str:
    return " ".join(name.lower().split())


def _row_stop(log: IssueLog, ref: SourceRef, category: str, problem: str) -> None:
    log.stop_issue(stage=STAGE, category=category, message=f"{ref.file} line {ref.line}: {problem}.", file=ref.file, line=ref.line, refs=(str(ref),))


def _show(amount: Decimal) -> str:
    return f"{amount:,}"
