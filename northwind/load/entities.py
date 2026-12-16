"""entities.csv: the companies in the group.

Month names are read from a fixed English table, not from the computer's
language settings, so the result is the same on every machine.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path

from ..gates import IssueLog
from ..model import SourceRef, SourceRow
from ..money import parse_amount

STAGE = "1 load"
FILE = "entities.csv"
COLUMNS = (
    "entity_id",
    "legal_name",
    "country",
    "functional_currency",
    "ownership_pct",
    "acquisition_date",
    "financial_year_end",
    "erp_system",
    "tb_file",
)

SHORT_MONTHS = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
    "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12,
}
_YEAR_END = re.compile(r"([0-9]{1,2})-([A-Z][a-z]{2})")
_CURRENCY = re.compile(r"[A-Z]{3}")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


@dataclass(frozen=True)
class Entity:
    id: str
    legal_name: str
    currency: str
    ownership_pct: Decimal | None  # None for the parent
    acquisition_date: date | None  # None for the parent
    year_end_month: int
    year_end_day: int
    erp_system: str
    tb_file: str
    ref: SourceRef

    @property
    def is_parent(self) -> bool:
        return self.ownership_pct is None


def parse_entities(rows: tuple[SourceRow, ...], log: IssueLog) -> tuple[Entity, ...]:
    entities: list[Entity] = []
    for row in rows:
        problems: list[str] = []
        entity_id = row.get("entity_id").strip()
        legal_name = row.get("legal_name").strip()
        currency = row.get("functional_currency").strip()
        erp_system = row.get("erp_system").strip()
        tb_file = row.get("tb_file").strip()
        if not entity_id:
            problems.append("entity_id is empty")
        if not legal_name:
            problems.append("legal_name is empty")
        if not _CURRENCY.fullmatch(currency):
            problems.append(f"functional_currency {currency!r} is not a 3-letter code")
        if not erp_system:
            problems.append("erp_system is empty")
        if not tb_file or Path(tb_file).name != tb_file:
            problems.append(f"tb_file {tb_file!r} is not a plain file name")

        ownership = _ownership(row.get("ownership_pct").strip(), problems)
        acquired = _acquisition_date(row.get("acquisition_date").strip(), problems)
        if (ownership is None) != (acquired is None):
            problems.append("ownership_pct and acquisition_date must both be given (subsidiary) or both be empty (parent)")
        year_end = _year_end(row.get("financial_year_end").strip(), problems)

        if problems:
            for problem in problems:
                log.stop_issue(
                    stage=STAGE,
                    category="bad_entity_row",
                    message=f"{FILE} line {row.ref.line}: {problem}.",
                    file=FILE,
                    line=row.ref.line,
                )
            continue
        entities.append(
            Entity(
                id=entity_id,
                legal_name=legal_name,
                currency=currency,
                ownership_pct=ownership,
                acquisition_date=acquired,
                year_end_month=year_end[0],
                year_end_day=year_end[1],
                erp_system=erp_system,
                tb_file=tb_file,
                ref=row.ref,
            )
        )

    ids = [entity.id for entity in entities]
    for repeated in sorted({i for i in ids if ids.count(i) > 1}):
        log.stop_issue(stage=STAGE, category="bad_entity_row", message=f"{FILE}: entity {repeated} is listed twice.", file=FILE)
    parents = [entity.id for entity in entities if entity.is_parent]
    if entities and len(parents) != 1:
        log.stop_issue(
            stage=STAGE,
            category="bad_entity_row",
            message=f"{FILE}: exactly one parent (no ownership_pct) is needed, found {len(parents)}.",
            file=FILE,
        )
    return tuple(entities)


def _ownership(text: str, problems: list[str]) -> Decimal | None:
    if not text:
        return None
    try:
        value = parse_amount(text)
    except ValueError:
        problems.append(f"ownership_pct {text!r} is not a number")
        return None
    if not Decimal(0) < value <= Decimal(100):
        problems.append(f"ownership_pct {text} must be above 0 and at most 100")
    return value


def _acquisition_date(text: str, problems: list[str]) -> date | None:
    if not text:
        return None
    if _DATE.fullmatch(text):
        try:
            return date.fromisoformat(text)
        except ValueError:
            pass
    problems.append(f"acquisition_date {text!r} is not a date like 2024-07-01")
    return None


def _year_end(text: str, problems: list[str]) -> tuple[int, int]:
    match = _YEAR_END.fullmatch(text)
    if match and match.group(2) in SHORT_MONTHS:
        day, month = int(match.group(1)), SHORT_MONTHS[match.group(2)]
        try:
            date(2023, month, day)  # 2023 is not a leap year, so 29-Feb is refused
            return month, day
        except ValueError:
            pass
    problems.append(f"financial_year_end {text!r} is not a day and month like 31-Dec")
    return 12, 31
