"""One run: inputs in, outputs out. Deterministic, offline, no AI.

Stage 1 checks that every input exists, takes its fingerprint and reads it;
stage 2 turns the three trial balances into one shape and checks them; stage 3
gives every line a group account; stage 4 checks the manual journals and posts
the valid ones; stage 5 translates every line into GBP; stage 6 consolidates
(intercompany, investments, goodwill, NCI, opening equity) and checks the
subledgers; stage 7 builds the statements and control figures and checks them;
stage 8 checks that no input changed during the run and writes every output.
Statements are written only when every STOP gate passes; otherwise only
issues.json and run_manifest.json.
"""

from __future__ import annotations

import decimal
from dataclasses import dataclass
from pathlib import Path

from .consolidate import consolidate
from .fingerprint import code_fingerprint, fingerprint_bytes, text_fingerprint
from .gates import GateResult, IssueLog, StopRun
from .journals import post_journals
from .load import load_inputs
from .model import Issue
from .mapping import map_accounts
from .money import MoneyRules
from .normalise import normalise
from .outputs import CONSOLIDATED_TB_FILE, ELIMINATIONS_FILE, consolidated_tb_csv, eliminations_csv, lineage_document
from .settings import Settings
from .statements import build_statements
from .translate import translate
from .write import encode_json, write_bytes

COMPLETE = "COMPLETE"
STOPPED = "STOPPED"

STAGE_LOAD = "1 load"
STAGE_WRITE = "8 write"

ISSUES_FILE = "issues.json"
MANIFEST_FILE = "run_manifest.json"
LINEAGE_FILE = "lineage.json"
BALANCE_SHEET_FILE = "balance_sheet.json"
PROFIT_AND_LOSS_FILE = "profit_and_loss.json"
CHANGES_IN_EQUITY_FILE = "changes_in_equity.json"

FINGERPRINT_NOTE = (
    "Fingerprints are SHA-256 of each file, with CRLF line endings read as LF, "
    "so they are the same on every operating system."
)


def known_output_names(settings: Settings) -> tuple[str, ...]:
    """Every file this program can write.

    Each run deletes these first, so a statement left by an earlier run can
    never be mistaken for the current one. Other files are left alone.
    """
    return (
        CONSOLIDATED_TB_FILE,
        BALANCE_SHEET_FILE,
        PROFIT_AND_LOSS_FILE,
        CHANGES_IN_EQUITY_FILE,
        ELIMINATIONS_FILE,
        ISSUES_FILE,
        settings.control_figures_file,
        LINEAGE_FILE,
        MANIFEST_FILE,
    )


@dataclass(frozen=True)
class RunResult:
    status: str
    stopped_at: str | None
    issues: tuple[Issue, ...]
    gates: tuple[GateResult, ...]
    written: tuple[Path, ...]


@dataclass(frozen=True)
class _Fingerprints:
    data: dict[str, str | None]
    decisions: str | None
    settings: str | None


def run(settings: Settings) -> RunResult:
    rules = MoneyRules.from_settings(settings)
    log = IssueLog()
    settings.output_dir.mkdir(parents=True, exist_ok=True)
    for name in known_output_names(settings):
        (settings.output_dir / name).unlink(missing_ok=True)

    start = _take_fingerprints(settings)
    consolidated = mapped = statements = inputs = None
    with decimal.localcontext(rules.context()):
        try:
            _gate_inputs_present(settings, start, log)
            inputs = load_inputs(settings, log)
            books = normalise(inputs, settings, log)
            mapped = map_accounts(inputs, books, settings, log)
            ledger = post_journals(inputs, books, mapped, settings, log)
            translated = translate(inputs, books, mapped, ledger, settings, log)
            consolidated = consolidate(inputs, books, mapped, ledger, translated, settings, log)
            statements = build_statements(inputs, books, mapped.chart, ledger, translated, consolidated, settings, rules, log)
            _gate_inputs_unchanged(settings, start, log)
            status, stopped_at = COMPLETE, None
        except StopRun as stop:
            status, stopped_at = STOPPED, stop.stage

    written: list[Path] = []
    output_fingerprints: dict[str, str] = {}
    with decimal.localcontext(rules.context()):
        documents = {ISSUES_FILE: encode_json(_issues_document(status, stopped_at, log, rules))}
    if status == COMPLETE:
        with decimal.localcontext(rules.context()):
            entity_ids = [e.id for e in inputs.entities]
            documents[CONSOLIDATED_TB_FILE] = consolidated_tb_csv(consolidated, statements, mapped.chart, entity_ids, rules)
            documents[BALANCE_SHEET_FILE] = encode_json(statements.balance_sheet)
            documents[PROFIT_AND_LOSS_FILE] = encode_json(statements.profit_and_loss)
            documents[CHANGES_IN_EQUITY_FILE] = encode_json(statements.changes_in_equity)
            documents[ELIMINATIONS_FILE] = eliminations_csv(consolidated, mapped.chart, rules)
            documents[settings.control_figures_file] = encode_json(statements.control_figures)
            documents[LINEAGE_FILE] = encode_json(lineage_document(consolidated, statements, rules))
    for name, data in documents.items():
        path = settings.output_dir / name
        write_bytes(path, data)
        written.append(path)
        output_fingerprints[name] = fingerprint_bytes(data)

    manifest = _manifest_document(status, stopped_at, start, log, output_fingerprints)
    manifest_path = settings.output_dir / MANIFEST_FILE
    write_bytes(manifest_path, encode_json(manifest))
    written.append(manifest_path)

    return RunResult(status, stopped_at, log.issues, log.gates, tuple(written))


def _take_fingerprints(settings: Settings) -> _Fingerprints:
    def fingerprint_or_none(path: Path) -> str | None:
        return text_fingerprint(path) if path.is_file() else None

    return _Fingerprints(
        data={name: fingerprint_or_none(settings.data_dir / name) for name in settings.input_files},
        decisions=fingerprint_or_none(settings.decisions_file),
        settings=fingerprint_or_none(settings.settings_file),
    )


def _gate_inputs_present(settings: Settings, start: _Fingerprints, log: IssueLog) -> None:
    missing = [name for name, fp in start.data.items() if fp is None]
    for name in missing:
        log.stop_issue(
            stage=STAGE_LOAD,
            category="input_missing",
            message=f"Required input file {name} was not found in the data folder.",
            file=name,
        )
    if start.decisions is None:
        log.stop_issue(
            stage=STAGE_LOAD,
            category="decisions_missing",
            message="The approved-decisions file was not found. Create it with an empty list if there are no decisions.",
            file=settings.decisions_file.name,
        )
    total = len(start.data)
    log.gate(
        stage=STAGE_LOAD,
        name="inputs_present",
        passed=not missing and start.decisions is not None,
        detail=f"{total - len(missing)} of {total} data files found; decisions file "
        + ("found" if start.decisions is not None else "missing"),
    )


def _gate_inputs_unchanged(settings: Settings, start: _Fingerprints, log: IssueLog) -> None:
    end = _take_fingerprints(settings)
    changed = [name for name in start.data if start.data[name] != end.data[name]]
    if start.decisions != end.decisions:
        changed.append(settings.decisions_file.name)
    if start.settings != end.settings:
        changed.append(settings.settings_file.name)
    for name in changed:
        log.stop_issue(
            stage=STAGE_WRITE,
            category="input_changed_during_run",
            message=f"{name} changed while the run was in progress, so it is unclear which version the numbers came from.",
            file=name,
        )
    log.gate(
        stage=STAGE_WRITE,
        name="inputs_unchanged",
        passed=not changed,
        detail="every input has the same fingerprint as at the start" if not changed else f"{len(changed)} input(s) changed",
    )


def _issues_document(status: str, stopped_at: str | None, log: IssueLog, rules: MoneyRules) -> dict:
    issues = []
    for issue in log.issues:
        doc = issue.to_json()
        # An amount the engine worked out (not read from a file) can have more
        # than 2 places. Show it rounded, like every reported figure, and keep
        # the exact value next to it only when the two differ.
        if issue.amount is not None and rules.report(issue.amount) != issue.amount:
            items = list(doc.items())
            at = list(doc).index("amount")
            items[at:at + 1] = [("amount", rules.report(issue.amount)), ("amount_full", issue.amount)]
            doc = dict(items)
        issues.append(doc)
    return {
        "run_status": status,
        "stopped_at": stopped_at,
        "issue_count": len(log.issues),
        "issues": issues,
    }


def _manifest_document(
    status: str,
    stopped_at: str | None,
    start: _Fingerprints,
    log: IssueLog,
    outputs: dict[str, str],
) -> dict:
    return {
        "run_status": status,
        "stopped_at": stopped_at,
        "inputs": {
            "data_files": {name: start.data[name] for name in sorted(start.data)},
            "decisions_file": start.decisions,
            "settings_file": start.settings,
            "code": code_fingerprint(),
        },
        "gates": [gate.to_json() for gate in log.gates],
        "outputs": {name: outputs[name] for name in sorted(outputs)},
        "note": FINGERPRINT_NOTE,
    }
