"""Stage 1: read every input into frozen rows, with file and line for each.

Only the shape is checked here (files, columns, row lengths, the acquisition
note's facts). Values are read in stage 2, by the reader for each ERP format.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..gates import IssueLog
from ..model import SourceRow
from ..settings import Settings
from .acquisition_note import FILE as ACQUISITION_NOTE_FILE
from .acquisition_note import AcquisitionNote, parse_acquisition_note
from .csvfile import read_csv
from .entities import COLUMNS as ENTITY_COLUMNS
from .entities import FILE as ENTITIES_FILE
from .entities import Entity, parse_entities
from .tb_formats import FORMATS, MONTHLY_COLUMNS

STAGE = "1 load"

# Entities whose income and expense must be cut to the group's period, and the
# file with their monthly figures.
MONTHLY_PL_FILES = {"IN": "in_pl_monthly.csv"}


@dataclass(frozen=True)
class LoadedInputs:
    entities: tuple[Entity, ...]
    tb_rows: dict[str, tuple[SourceRow, ...]]
    monthly_rows: dict[str, tuple[SourceRow, ...]]
    note: AcquisitionNote | None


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

    failed = log.stop_count() - stops_before
    tb_count = sum(len(rows) for rows in tb_rows.values())
    monthly_count = sum(len(rows) for rows in monthly_rows.values())
    log.gate(
        stage=STAGE,
        name="inputs_readable",
        passed=failed == 0,
        detail=(
            f"{len(entities)} entities, {tb_count} trial-balance rows, {monthly_count} monthly rows and the acquisition note read"
            if failed == 0
            else f"{failed} problem(s) reading the inputs"
        ),
    )
    return LoadedInputs(entities, tb_rows, monthly_rows, note)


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
