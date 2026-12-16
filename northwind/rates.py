"""fx_rates.csv and prior_year_group.csv: the rates and the opening equity.

Every rate means "units of the quote currency per 1 base currency", and the
convention column must say exactly that, or the run stops: a rate read the
wrong way round is a silent, large error.

A rate is looked up by meaning, not by row name:
  opening  the rate at the day before the year starts (2023-12-31)
  closing  the rate at the year end (2024-12-31)
  spot     the rate on one stated day (2024-07-01)
  average  the average over a stated period (FY2024, or 2024-07-01 to 2024-12-31)

Rates come only from this file: never from the internet, never inverted, never
borrowed from another date. Where GBP has no direct rate for a currency,
group_policies.md 2 allows one thing: the product of two given rates of the
same type and date, through one other currency
(GBP/INR closing = GBP/USD closing x USD/INR closing).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

from .gates import IssueLog
from .model import GroupAccount, SourceRef, SourceRow
from .money import parse_amount
from .settings import Settings

STAGE = "5 translate"
POINT_KINDS = ("opening", "closing", "spot")
_CURRENCY = re.compile(r"[A-Z]{3}")
_DAY = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_FY = re.compile(r"FY([0-9]{4})")
_RANGE = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2}) to ([0-9]{4}-[0-9]{2}-[0-9]{2})")


@dataclass(frozen=True)
class RateRow:
    base: str
    quote: str
    kind: str  # opening, closing, spot or average
    type_name: str  # as written in the file, e.g. h2_average
    rate: Decimal
    start: date
    end: date
    ref: SourceRef


@dataclass(frozen=True)
class Quote:
    """Units of `currency` per 1 GBP, and where that came from."""

    currency: str
    value: Decimal
    kind: str
    start: date
    end: date
    refs: tuple[SourceRef, ...]
    how: str  # "GBP/USD closing" or "GBP/USD closing x USD/INR closing"

    @property
    def ref_text(self) -> str:
        return " x ".join(str(ref) for ref in self.refs)

    @property
    def when(self) -> str:
        return str(self.start) if self.start == self.end else f"{self.start} to {self.end}"


class RateTable:
    def __init__(self, rows: tuple[RateRow, ...], presentation: str, settings: Settings) -> None:
        self.rows = rows
        self.presentation = presentation
        self.fy_start = settings.fy_start
        self.fy_end = settings.fy_end

    def opening(self, currency: str) -> Quote | None:
        day = self.fy_start - timedelta(days=1)
        return self.find(currency, "opening", day, day)

    def closing(self, currency: str) -> Quote | None:
        return self.find(currency, "closing", self.fy_end, self.fy_end)

    def spot(self, currency: str, day: date) -> Quote | None:
        return self.find(currency, "spot", day, day)

    def average(self, currency: str, start: date, end: date) -> Quote | None:
        return self.find(currency, "average", start, end)

    def find(self, currency: str, kind: str, start: date, end: date) -> Quote | None:
        base = self.presentation

        def rows(b: str, q: str) -> list[RateRow]:
            return [r for r in self.rows if (r.base, r.quote, r.kind, r.start, r.end) == (b, q, kind, start, end)]

        direct = rows(base, currency)
        if direct:
            (row,) = direct  # duplicates were refused when the file was read
            return Quote(currency, row.rate, kind, start, end, (row.ref,), f"{base}/{currency} {row.type_name}")
        firsts = [r for r in self.rows if r.base == base and (r.kind, r.start, r.end) == (kind, start, end)]
        routes = [(first, second) for first in firsts for second in rows(first.quote, currency)]
        if len(routes) != 1:
            return None  # none, or more than one route: never pick one silently
        first, second = routes[0]
        return Quote(
            currency,
            first.rate * second.rate,
            kind,
            start,
            end,
            (first.ref, second.ref),
            f"{base}/{first.quote} {first.type_name} x {first.quote}/{currency} {second.type_name}",
        )

    def why_missing(self, currency: str, kind: str, start: date, end: date) -> str:
        """Plain words for a rate that cannot be found, naming what the file does have."""
        when = str(start) if start == end else f"{start} to {end}"
        pair = [r for r in self.rows if {r.base, r.quote} == {self.presentation, currency}]
        have = ", ".join(f"{r.type_name} {r.start if r.start == r.end else f'{r.start} to {r.end}'} ({r.ref})" for r in pair)
        return (
            f"fx_rates.csv has no {self.presentation}/{currency} {kind} rate for {when}, and no route through another "
            f"currency" + (f"; for {self.presentation}/{currency} it has only: {have}" if have else "")
        )


def read_rates(rows: tuple[SourceRow, ...], settings: Settings, log: IssueLog) -> RateTable:
    parsed: list[RateRow] = []
    for row in rows:
        problems: list[str] = []
        base = row.get("base_currency").strip()
        quote = row.get("quote_currency").strip()
        type_name = row.get("rate_type").strip()
        as_of = row.get("as_of").strip()
        convention = row.get("convention").strip()
        if not (_CURRENCY.fullmatch(base) and _CURRENCY.fullmatch(quote)) or base == quote:
            problems.append(f"currencies {base!r} and {quote!r} must be two different 3-letter codes")
        if type_name in POINT_KINDS:
            kind = type_name
        elif type_name.endswith("average"):
            kind = "average"
        else:
            kind = None
            problems.append(f"rate_type {type_name!r} is not opening, closing, spot or an average")
        rate = None
        try:
            rate = parse_amount(row.get("rate"))
            if rate <= 0:
                problems.append("the rate must be above zero")
        except ValueError:
            problems.append(f"rate {row.get('rate')!r} is not a plain number")
        expected_convention = f"{quote} per 1 {base}"
        if convention != expected_convention:
            problems.append(f"convention {convention!r} must read {expected_convention!r}, or the direction of the rate is unclear")
        start, end = _as_of(as_of, settings, problems)
        if kind is not None and start is not None:
            is_point = start == end and not as_of.startswith("FY") and " to " not in as_of
            if kind == "average" and is_point:
                problems.append(f"an average needs a period, not the single day {as_of!r}")
            if kind != "average" and not is_point:
                problems.append(f"a {kind} rate needs a single day, not {as_of!r}")
            if kind == "opening" and is_point and start != settings.fy_start - timedelta(days=1):
                problems.append(f"an opening rate must be at {settings.fy_start - timedelta(days=1)}, not {start}")
            if kind == "closing" and is_point and start != settings.fy_end:
                problems.append(f"a closing rate must be at {settings.fy_end}, not {start}")
        if problems:
            for problem in problems:
                log.stop_issue(stage=STAGE, category="bad_rate_row", message=f"{row.ref.file} line {row.ref.line}: {problem}.", file=row.ref.file, line=row.ref.line)
            continue
        candidate = RateRow(base, quote, kind, type_name, rate, start, end, row.ref)
        for other in parsed:
            if (other.base, other.quote, other.kind, other.start, other.end) == (base, quote, kind, start, end):
                log.stop_issue(
                    stage=STAGE,
                    category="bad_rate_row",
                    message=f"{row.ref}: the same {base}/{quote} {kind} rate for {as_of} is already given on line {other.ref.line}.",
                    file=row.ref.file,
                    line=row.ref.line,
                )
                break
        else:
            parsed.append(candidate)
    return RateTable(tuple(parsed), settings.presentation_currency, settings)


def _as_of(text: str, settings: Settings, problems: list[str]) -> tuple[date | None, date | None]:
    try:
        if _DAY.fullmatch(text):
            day = date.fromisoformat(text)
            return day, day
        if match := _FY.fullmatch(text):
            if int(match.group(1)) != settings.fy_end.year:
                problems.append(f"as_of {text!r} is not the group's financial year FY{settings.fy_end.year}")
                return None, None
            return settings.fy_start, settings.fy_end
        if match := _RANGE.fullmatch(text):
            start, end = date.fromisoformat(match.group(1)), date.fromisoformat(match.group(2))
            if end <= start:
                problems.append(f"as_of {text!r} ends before it starts")
                return None, None
            return start, end
    except ValueError:
        pass
    problems.append(f"as_of {text!r} is not a date, FYyyyy, or 'date to date'")
    return None, None


@dataclass(frozen=True)
class PriorYearRow:
    group_account: str
    amount: Decimal  # as written: equity shown as a positive number
    ref: SourceRef


def read_prior_year(
    rows: tuple[SourceRow, ...], chart: dict[str, GroupAccount], settings: Settings, log: IssueLog
) -> dict[str, PriorYearRow]:
    """Opening group equity in GBP, by group account (group_policies.md 2)."""
    opening_day = settings.fy_start - timedelta(days=1)
    result: dict[str, PriorYearRow] = {}
    for row in rows:
        code = row.get("group_account").strip()
        problem = None
        account = chart.get(code)
        if account is None:
            problem = f"group_account {code!r} is not in the group chart"
        elif account.type != "Equity":
            problem = f"{code} is a {account.type} account; this file holds opening equity only"
        elif row.get("as_of").strip() != str(opening_day):
            problem = f"as_of must be {opening_day}, the day before the year starts"
        elif code in result:
            problem = f"{code} is already given on line {result[code].ref.line}"
        try:
            amount = parse_amount(row.get("amount_gbp"))
        except ValueError:
            problem = problem or f"amount_gbp {row.get('amount_gbp')!r} is not a plain number"
        if problem:
            log.stop_issue(stage=STAGE, category="bad_prior_year_row", message=f"{row.ref.file} line {row.ref.line}: {problem}.", file=row.ref.file, line=row.ref.line)
            continue
        result[code] = PriorYearRow(code, amount, row.ref)
    return result
