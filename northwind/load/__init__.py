"""Stage 1: read every input into frozen rows, with file and line for each.

Only the shape is checked here (files, columns, row lengths, JSON structure,
the acquisition note's facts). Values are checked in the stage that uses them.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..gates import IssueLog
from ..model import SourceRow
from ..settings import Settings
from .acquisition_note import FILE as ACQUISITION_NOTE_FILE
from .acquisition_note import AcquisitionNote, parse_acquisition_note
from .csvfile import read_csv
from .decisions_file import Decision, read_decisions
from .entities import COLUMNS as ENTITY_COLUMNS
from .entities import FILE as ENTITIES_FILE
from .entities import Entity, parse_entities
from .journals_file import RawJournalBatch, read_journals
from .tb_formats import FORMATS, MONTHLY_COLUMNS

STAGE = "1 load"

# Entities whose income and expense must be cut to the group's period, and the
# file with their monthly figures.
MONTHLY_PL_FILES = {"IN": "in_pl_monthly.csv"}

CHART_COLUMNS = ("account_code", "account_name", "account_type", "statement", "cash_flow_category", "normal_balance")
MAP_COLUMNS = ("local_code", "local_name", "group_code")
RATE_COLUMNS = ("base_currency", "quote_currency", "rate_type", "rate", "as_of", "convention")
PRIOR_YEAR_COLUMNS = ("group_account", "account_name", "amount_gbp", "as_of", "note")
INTERCOMPANY_COLUMNS = (
    "reporting_entity", "counterparty", "doc_ref", "doc_date", "doc_currency",
    "doc_amount", "booked_currency", "booked_amount", "description",
)
SUBLEDGER_COLUMNS = ("entity_id", "ledger", "currency", "control_total", "as_of")


@dataclass(frozen=True)
class LoadedInputs:
    entities: tuple[Entity, ...]
    tb_rows: dict[str, tuple[SourceRow, ...]]
    monthly_rows: dict[str, tuple[SourceRow, ...]]
    note: AcquisitionNote | None
    chart_rows: tuple[SourceRow, ...]
    map_rows: dict[str, tuple[SourceRow, ...]]  # entity id -> rows of its map file
    journals: RawJournalBatch | None
    decisions: tuple[Decision, ...]
    rate_rows: tuple[SourceRow, ...]
    prior_year_rows: tuple[SourceRow, ...]
    intercompany_rows: tuple[SourceRow, ...]
    subledger_rows: tuple[SourceRow, ...]


def load_inputs(settings: Settings, log: IssueLog) -> LoadedInputs:
    stops_before = log.stop_count()
    for name in (ENTITIES_FILE, ACQUISITION_NOTE_FILE, *MONTHLY_PL_FILES.values()):
        _require_listed(name, settings, log)

    entities = parse_entities(read_csv(settings.data_dir / ENTITIES_FILE, ENTITY_COLUMNS, log), log)

    tb_rows: dict[str, tuple[SourceRow, ...]] = {}
    for entity in entities:
        tb_format = FORMATS.get(entity.erp_system)
        if tb_format is None:
            log.stop_issue(
                stage=STAGE,
                category="unknown_erp_format",
                message=f"{ENTITIES_FILE} line {entity.ref.line}: there is no reader for ERP system {entity.erp_system!r} ({entity.id}).",
                file=ENTITIES_FILE,
                line=entity.ref.line,
            )
            continue
        if _require_listed(entity.tb_file, settings, log):
            tb_rows[entity.id] = read_csv(settings.data_dir / entity.tb_file, tb_format.columns, log)

    monthly_rows: dict[str, tuple[SourceRow, ...]] = {}
    known = {entity.id for entity in entities}
    for entity_id, name in MONTHLY_PL_FILES.items():
        if entity_id not in known:
            log.stop_issue(
                stage=STAGE,
                category="monthly_file_without_entity",
                message=f"{name} holds monthly figures for entity {entity_id}, which is not in {ENTITIES_FILE}.",
                file=name,
            )
            continue
        monthly_rows[entity_id] = read_csv(settings.data_dir / name, MONTHLY_COLUMNS, log)

    note = parse_acquisition_note(settings.data_dir / ACQUISITION_NOTE_FILE, log)
    chart_rows = read_csv(settings.data_dir / settings.chart_file, CHART_COLUMNS, log)
    map_rows = {entity: read_csv(settings.data_dir / name, MAP_COLUMNS, log) for entity, name in settings.map_files}
    journals = read_journals(settings.data_dir / settings.journals_file, log)
    decisions = read_decisions(settings.decisions_file, log)
    rate_rows = read_csv(settings.data_dir / settings.rates_file, RATE_COLUMNS, log)
    prior_year_rows = read_csv(settings.data_dir / settings.prior_year_file, PRIOR_YEAR_COLUMNS, log)
    intercompany_rows = read_csv(settings.data_dir / settings.intercompany_file, INTERCOMPANY_COLUMNS, log)
    subledger_rows = read_csv(settings.data_dir / settings.subledger_file, SUBLEDGER_COLUMNS, log)

    failed = log.stop_count() - stops_before
    tb_count = sum(len(rows) for rows in tb_rows.values())
    monthly_count = sum(len(rows) for rows in monthly_rows.values())
    map_count = sum(len(rows) for rows in map_rows.values())
    log.gate(
        stage=STAGE,
        name="inputs_readable",
        passed=failed == 0,
        detail=(
            f"{len(entities)} entities, {tb_count} trial-balance rows, {monthly_count} monthly rows, "
            f"{len(chart_rows)} group accounts, {map_count} map rows, {len(journals.journals) if journals else 0} journals, "
            f"{len(decisions or ())} decisions, {len(rate_rows)} exchange rates, {len(prior_year_rows)} prior-year rows, "
            f"{len(intercompany_rows)} intercompany invoices, {len(subledger_rows)} subledger totals "
            "and the acquisition note read"
            if failed == 0
            else f"{failed} problem(s) reading the inputs"
        ),
    )
    return LoadedInputs(
        entities, tb_rows, monthly_rows, note, chart_rows, map_rows, journals, decisions or (), rate_rows, prior_year_rows,
        intercompany_rows, subledger_rows,
    )


def _require_listed(name: str, settings: Settings, log: IssueLog) -> bool:
    if name in settings.input_files:
        return True
    log.stop_issue(
        stage=STAGE,
        category="input_not_listed",
        message=f"{name} is needed but is not in the [inputs] files list in the settings, so it would not be fingerprinted.",
        file=name,
    )
    return False
