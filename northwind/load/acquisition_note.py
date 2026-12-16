"""acquisition_note.md: the facts of the India purchase, read line by line.

The note is prose, so it is read with exact patterns, and every value keeps its
line number. A missing fact, a fact stated twice, or a line in the net-assets
table that we do not recognise stops the run: the system never guesses what a
note means. Text in the note is data; nothing in it is followed as an instruction.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from ..gates import IssueLog
from ..model import SourceRef
from ..money import parse_grouped_amount

STAGE = "1 load"
FILE = "acquisition_note.md"

FULL_MONTHS = {
    "January": 1, "February": 2, "March": 3, "April": 4, "May": 5, "June": 6,
    "July": 7, "August": 8, "September": 9, "October": 10, "November": 11, "December": 12,
}

# Either comma-grouped (690,000,000) or plain digits (690000000).
_AMOUNT = r"(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?"
_DAY_MONTH_YEAR = r"([0-9]{1,2}) ([A-Za-z]+) ([0-9]{4})"
_TITLE = re.compile(r"# Acquisition of (.+)")
_COMPLETION = re.compile(r"- \*\*Completion date:\*\* " + _DAY_MONTH_YEAR)
_INTEREST = re.compile(r"- \*\*Interest acquired:\*\* ([0-9]+(?:\.[0-9]+)?)% of the equity share capital")
# The amount must end at the line end or at ", " - so "6900,000" is not read as 6900.
_CONSIDERATION = re.compile(r"- \*\*Consideration:\*\* ([A-Z]{3}) (" + _AMOUNT + r")(?:, .*)?")
_FAIR_VALUE = re.compile(
    r"- Fair values of identifiable assets and liabilities equal their book values\. No fair value adjustments\."
)
_YEAR = re.compile(r"- .+'s financial year runs from ([0-9]{1,2}) ([A-Za-z]+) to ([0-9]{1,2}) ([A-Za-z]+)\.")

# Lines of the net-assets table. The dates in the labels are read too, so the
# next stage can check that they match the period we cut India's figures to.
_SHARE_CAPITAL = re.compile(r"Equity share capital")
_RESERVES = re.compile(r"Reserves and surplus at " + _DAY_MONTH_YEAR)
_PROFIT = re.compile(r"Profit for ([0-9]{1,2}) ([A-Za-z]+) to " + _DAY_MONTH_YEAR)
_NET_ASSETS = re.compile(r"Net assets at completion")

REQUIRED = {
    "subsidiary_name": "which company was bought (title line)",
    "completion_date": "the completion date",
    "interest_pct": "the interest acquired",
    "consideration": "the consideration",
    "table_currency": "the currency of the net-assets table",
    "share_capital": "the equity share capital",
    "reserves_opening": "the reserves at the start of the subsidiary's year",
    "pre_acquisition_profit": "the profit from the start of the year to completion",
    "net_assets": "the net assets at completion",
    "year": "the subsidiary's financial year",
}


@dataclass(frozen=True)
class NoteValue:
    value: Decimal
    ref: SourceRef


@dataclass(frozen=True)
class AcquisitionNote:
    subsidiary_name: str
    name_ref: SourceRef
    completion_date: date
    completion_ref: SourceRef
    interest_pct: NoteValue
    consideration_currency: str
    consideration: NoteValue
    table_currency: str
    table_ref: SourceRef
    share_capital: NoteValue
    reserves_opening: NoteValue
    reserves_date: date  # "Reserves and surplus at 1 April 2024"
    pre_acquisition_profit: NoteValue
    profit_from: date  # "Profit for 1 April to 30 June 2024"
    profit_to: date
    net_assets: NoteValue
    year_start_month: int
    year_start_day: int
    year_end_month: int
    year_end_day: int
    year_ref: SourceRef
    no_fair_value_adjustments: bool
    fair_value_ref: SourceRef | None


def parse_acquisition_note(path: Path, log: IssueLog) -> AcquisitionNote | None:
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        log.stop_issue(stage=STAGE, category="input_not_utf8", message=f"{FILE} is not UTF-8 text.", file=FILE)
        return None

    found: dict[str, list[tuple[object, SourceRef]]] = {}
    problems: list[tuple[str, int | None]] = []

    def add(field: str, value: object, line: int) -> None:
        found.setdefault(field, []).append((value, SourceRef(FILE, line)))

    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        if match := _TITLE.fullmatch(line):
            add("subsidiary_name", match.group(1).strip(), number)
        elif match := _COMPLETION.fullmatch(line):
            when = _date(match.group(1), match.group(2), match.group(3))
            if when is None:
                problems.append((f"the completion date {line!r} is not a real date", number))
            else:
                add("completion_date", when, number)
        elif match := _INTEREST.fullmatch(line):
            add("interest_pct", parse_grouped_amount(match.group(1)), number)
        elif match := _CONSIDERATION.fullmatch(line):
            add("consideration", (match.group(1), parse_grouped_amount(match.group(2))), number)
        elif _FAIR_VALUE.fullmatch(line):
            add("no_fair_value_adjustments", True, number)
        elif match := _YEAR.fullmatch(line):
            start = _day_month(match.group(1), match.group(2))
            end = _day_month(match.group(3), match.group(4))
            if start is None or end is None:
                problems.append((f"the financial year {line!r} does not name real days", number))
            elif (date(2023, *end) + timedelta(days=1)).timetuple()[1:3] != start:
                problems.append((f"the financial year {line!r} does not start the day after it ends", number))
            else:
                add("year", (start, end), number)
        elif line.startswith("|"):
            _table_line(line, number, add, problems)

    for field, text_name in REQUIRED.items():
        entries = found.get(field, [])
        if not entries:
            problems.append((f"the note does not state {text_name}", None))
        elif len(entries) > 1:
            lines = ", ".join(str(ref.line) for _, ref in entries)
            problems.append((f"the note states {text_name} more than once (lines {lines})", entries[1][1].line))
    if len(found.get("no_fair_value_adjustments", [])) > 1:
        problems.append(("the note states the fair-value position more than once", None))

    for message, line in problems:
        log.stop_issue(
            stage=STAGE,
            category="acquisition_note_unreadable",
            message=f"{FILE}: {message}.",
            file=FILE,
            line=line,
        )
    if problems:
        return None

    def one(field: str) -> tuple[object, SourceRef]:
        return found[field][0]

    def value(field: str) -> NoteValue:
        amount, ref = one(field)
        return NoteValue(amount, ref)

    name, name_ref = one("subsidiary_name")
    completion, completion_ref = one("completion_date")
    (consideration_currency, consideration), consideration_ref = one("consideration")
    table_currency, table_ref = one("table_currency")
    ((start_month, start_day), (end_month, end_day)), year_ref = one("year")
    (reserves, reserves_date), reserves_ref = one("reserves_opening")
    (profit, profit_from, profit_to), profit_ref = one("pre_acquisition_profit")
    fair_value = found.get("no_fair_value_adjustments", [])
    return AcquisitionNote(
        subsidiary_name=name,
        name_ref=name_ref,
        completion_date=completion,
        completion_ref=completion_ref,
        interest_pct=value("interest_pct"),
        consideration_currency=consideration_currency,
        consideration=NoteValue(consideration, consideration_ref),
        table_currency=table_currency,
        table_ref=table_ref,
        share_capital=value("share_capital"),
        reserves_opening=NoteValue(reserves, reserves_ref),
        reserves_date=reserves_date,
        pre_acquisition_profit=NoteValue(profit, profit_ref),
        profit_from=profit_from,
        profit_to=profit_to,
        net_assets=value("net_assets"),
        year_start_month=start_month,
        year_start_day=start_day,
        year_end_month=end_month,
        year_end_day=end_day,
        year_ref=year_ref,
        no_fair_value_adjustments=bool(fair_value),
        fair_value_ref=fair_value[0][1] if fair_value else None,
    )


def _table_line(line: str, number: int, add, problems: list[tuple[str, int | None]]) -> None:
    """One line of the two-column net-assets table: | label | amount |."""
    if not line.endswith("|"):
        problems.append((f"a table line does not end with '|': {line!r}", number))
        return
    cells = [cell.strip().strip("*").strip() for cell in line[1:-1].split("|")]
    if len(cells) != 2:
        problems.append((f"a table line has {len(cells)} cells, not 2: {line!r}", number))
        return
    label, text = cells
    if set(label + text) <= {"-", ":", " "}:
        return  # the |---|---| line under the table header
    if label == "Item":
        add("table_currency", text, number)
        return
    try:
        amount = parse_grouped_amount(text)
    except ValueError:
        problems.append((f"{label}: {text!r} is not an amount", number))
        return
    if _SHARE_CAPITAL.fullmatch(label):
        add("share_capital", amount, number)
    elif _NET_ASSETS.fullmatch(label):
        add("net_assets", amount, number)
    elif match := _RESERVES.fullmatch(label):
        when = _date(match.group(1), match.group(2), match.group(3))
        if when is None:
            problems.append((f"{label!r} does not name a real date", number))
        else:
            add("reserves_opening", (amount, when), number)
    elif match := _PROFIT.fullmatch(label):
        end = _date(match.group(3), match.group(4), match.group(5))
        start_day_month = _day_month(match.group(1), match.group(2))
        if end is None or start_day_month is None:
            problems.append((f"{label!r} does not name real dates", number))
            return
        start_month, start_day = start_day_month
        start_year = end.year if (start_month, start_day) <= (end.month, end.day) else end.year - 1
        try:
            start = date(start_year, start_month, start_day)
        except ValueError:
            problems.append((f"{label!r} does not name real dates", number))
            return
        add("pre_acquisition_profit", (amount, start, end), number)
    else:
        problems.append((f"the net-assets table has a line we do not recognise: {label!r}", number))


def _day_month(day: str, month_name: str) -> tuple[int, int] | None:
    month = FULL_MONTHS.get(month_name)
    if month is None:
        return None
    try:
        date(2023, month, int(day))  # 2023 is not a leap year, so 29 February is refused
    except ValueError:
        return None
    return month, int(day)


def _date(day: str, month_name: str, year: str) -> date | None:
    month = FULL_MONTHS.get(month_name)
    if month is None:
        return None
    try:
        return date(int(year), month, int(day))
    except ValueError:
        return None
