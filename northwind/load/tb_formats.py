"""One reader per ERP export format. Each turns rows into TBLines (debit = plus).

The reader is chosen by the erp_system column of entities.csv, so a new entity
on a known ERP needs no new code. A value that cannot be read is a STOP problem
with its file and line: a trial balance with an unreadable amount cannot be
trusted. Account codes stay text, so the UK's 0030 is not turned into 30.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from ..gates import IssueLog
from ..model import Action, SourceRef, SourceRow, TBLine
from ..money import parse_amount
from .entities import Entity

_CURRENCY = re.compile(r"[A-Z]{3}")
_MONTH = re.compile(r"([0-9]{4})-([0-9]{2})")


@dataclass(frozen=True)
class ReadContext:
    entity: Entity
    period_start: date
    period_end: date
    period_label: str  # what a Tally export should say in its period column, e.g. "FY25 YTD"
    log: IssueLog
    stage: str


@dataclass(frozen=True)
class MonthlyAmount:
    ledger: str
    name: str
    month: date  # the first day of the month
    amount: Decimal  # debit = plus
    ref: SourceRef


@dataclass(frozen=True)
class TBFormat:
    erp_system: str
    columns: tuple[str, ...]
    read: Callable[[ReadContext, tuple[SourceRow, ...]], list[TBLine]]


def read_netsuite(ctx: ReadContext, rows: tuple[SourceRow, ...]) -> list[TBLine]:
    """NetSuite: separate debit and credit columns. Amount = debit - credit."""
    lines = []
    for row in rows:
        code = _code(ctx, row, "account_code")
        debit = _amount(ctx, row, "debit")
        credit = _amount(ctx, row, "credit")
        if code is None or debit is None or credit is None:
            continue
        if debit < 0 or credit < 0:
            _stop(ctx, row, "negative_debit_or_credit", "a debit or credit column holds a negative number")
            continue
        lines.append(_line(ctx, row, code, row.get("account_name"), debit - credit))
    return lines


def read_sage(ctx: ReadContext, rows: tuple[SourceRow, ...]) -> list[TBLine]:
    """Sage 50: one signed balance column (minus = credit), plus cost centre and
    the transaction currency for items held in a foreign currency."""
    lines = []
    for row in rows:
        code = _code(ctx, row, "nominal_code")
        balance = _amount(ctx, row, "balance")
        if code is None or balance is None:
            continue
        txn_currency = row.get("txn_currency").strip() or None
        txn_text = row.get("txn_amount").strip()
        txn_amount = None
        if txn_currency is not None and not _CURRENCY.fullmatch(txn_currency):
            _stop(ctx, row, "bad_currency_code", f"txn_currency {txn_currency!r} is not a 3-letter code")
            continue
        if txn_currency is not None and txn_currency != ctx.entity.currency:
            if not txn_text:
                _flag(ctx, row, "foreign_amount_missing", f"the balance is held in {txn_currency} but the {txn_currency} amount is missing, so it cannot be retranslated", balance)
            else:
                txn_amount = _amount(ctx, row, "txn_amount")
                if txn_amount is None:
                    continue
                if (txn_amount > 0) != (balance > 0) and txn_amount != 0 and balance != 0:
                    _flag(ctx, row, "foreign_amount_sign", f"the {txn_currency} amount and the {ctx.entity.currency} balance have opposite signs", balance)
        elif txn_text:
            txn_value = _amount(ctx, row, "txn_amount")
            if txn_value is None:
                continue
            if txn_value != balance:
                _flag(ctx, row, "txn_amount_differs", f"txn_amount {txn_value} differs from the balance {balance} in the same currency", balance)
        lines.append(
            _line(
                ctx,
                row,
                code,
                row.get("description"),
                balance,
                cost_centre=row.get("cost_centre").strip() or None,
                txn_currency=txn_currency if txn_currency != ctx.entity.currency else None,
                txn_amount=txn_amount,
            )
        )
    return lines


def read_tally(ctx: ReadContext, rows: tuple[SourceRow, ...]) -> list[TBLine]:
    """Tally Prime: a positive amount with Dr or Cr, and a period label that must
    match the entity's year to date at the group year end (India: FY25 YTD)."""
    lines = []
    for row in rows:
        code = _code(ctx, row, "ledger_code")
        amount = _amount(ctx, row, "amount")
        side = _side(ctx, row)
        period = row.get("period").strip()
        if period != ctx.period_label:
            _stop(ctx, row, "wrong_period", f"the period is {period!r} but a trial balance at {ctx.period_end} must say {ctx.period_label!r}")
            continue
        if code is None or amount is None or side is None:
            continue
        if amount < 0:
            _stop(ctx, row, "negative_amount_with_side", "the amount is negative although Dr/Cr already gives the side")
            continue
        lines.append(_line(ctx, row, code, row.get("ledger_name"), amount if side == "Dr" else -amount))
    return lines


def read_tally_monthly(ctx: ReadContext, rows: tuple[SourceRow, ...]) -> list[MonthlyAmount]:
    """Tally monthly income and expense: one row per ledger per month."""
    items = []
    for row in rows:
        code = _code(ctx, row, "ledger_code")
        amount = _amount(ctx, row, "amount")
        side = _side(ctx, row)
        month = _month(ctx, row)
        if code is None or amount is None or side is None or month is None:
            continue
        if amount < 0:
            _stop(ctx, row, "negative_amount_with_side", "the amount is negative although Dr/Cr already gives the side")
            continue
        items.append(MonthlyAmount(code, row.get("ledger_name").strip(), month, amount if side == "Dr" else -amount, row.ref))
    return items


FORMATS = {
    "NetSuite": TBFormat("NetSuite", ("account_code", "account_name", "debit", "credit"), read_netsuite),
    "Sage 50": TBFormat(
        "Sage 50",
        ("nominal_code", "description", "cost_centre", "txn_currency", "txn_amount", "balance"),
        read_sage,
    ),
    "Tally Prime": TBFormat("Tally Prime", ("ledger_code", "ledger_name", "period", "amount", "dr_cr"), read_tally),
}
MONTHLY_COLUMNS = ("ledger_code", "ledger_name", "month", "amount", "dr_cr")


def _line(ctx: ReadContext, row: SourceRow, code: str, name: str, amount: Decimal, **extra) -> TBLine:
    return TBLine(
        entity=ctx.entity.id,
        local_account=code,
        local_name=name.strip(),
        currency=ctx.entity.currency,
        amount=amount,
        period_start=ctx.period_start,
        period_end=ctx.period_end,
        source=(row.ref,),
        **extra,
    )


def _code(ctx: ReadContext, row: SourceRow, column: str) -> str | None:
    code = row.get(column).strip()
    if not code:
        _stop(ctx, row, "missing_account_code", f"{column} is empty")
        return None
    return code


def _amount(ctx: ReadContext, row: SourceRow, column: str) -> Decimal | None:
    text = row.get(column)
    try:
        return parse_amount(text)
    except ValueError:
        _stop(ctx, row, "unreadable_amount", f"{column} {text!r} is not a plain amount")
        return None


def _side(ctx: ReadContext, row: SourceRow) -> str | None:
    side = row.get("dr_cr").strip()
    if side not in ("Dr", "Cr"):
        _stop(ctx, row, "unreadable_side", f"dr_cr {side!r} must be Dr or Cr")
        return None
    return side


def _month(ctx: ReadContext, row: SourceRow) -> date | None:
    text = row.get("month").strip()
    match = _MONTH.fullmatch(text)
    if match and 1 <= int(match.group(2)) <= 12:
        return date(int(match.group(1)), int(match.group(2)), 1)
    _stop(ctx, row, "unreadable_month", f"month {text!r} is not like 2024-07")
    return None


def _stop(ctx: ReadContext, row: SourceRow, category: str, problem: str) -> None:
    ctx.log.stop_issue(
        stage=ctx.stage,
        category=category,
        message=f"{row.ref.file} line {row.ref.line}: {problem}.",
        file=row.ref.file,
        line=row.ref.line,
        refs=(str(row.ref),),
    )


def _flag(ctx: ReadContext, row: SourceRow, category: str, problem: str, amount: Decimal) -> None:
    ctx.log.record(
        stage=ctx.stage,
        category=category,
        message=f"{row.ref.file} line {row.ref.line}: {problem}.",
        action=Action.FLAGGED,
        file=row.ref.file,
        line=row.ref.line,
        amount=amount,
        currency=ctx.entity.currency,
        refs=(str(row.ref),),
    )
