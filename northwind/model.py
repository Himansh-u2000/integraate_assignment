"""The building blocks. All are frozen: once made, they cannot be changed.

Sign rule everywhere: debit = plus, credit = minus.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum


def _require_decimal(name: str, value: object) -> None:
    if not isinstance(value, Decimal):
        raise TypeError(f"{name} must be a Decimal, not {type(value).__name__}")


@dataclass(frozen=True)
class SourceRef:
    """The address of one source row, like tb_uk.csv:L18 or adjustments.json#JE-016.

    line is the physical line in the file, counting the header as line 1, so it
    matches what a person sees in a text editor. key names an item inside a
    file that has no useful line numbers, such as a journal in a JSON file.
    """

    file: str
    line: int | None = None
    key: str | None = None

    def __post_init__(self) -> None:
        if not self.file:
            raise ValueError("a source reference needs a file name")
        if self.line is not None and (isinstance(self.line, bool) or not isinstance(self.line, int) or self.line < 1):
            raise ValueError(f"line must be a whole number from 1, not {self.line!r}")
        if self.line is None and not self.key:
            raise ValueError("a source reference needs a line number or a key")

    def __str__(self) -> str:
        text = self.file
        if self.line is not None:
            text += f":L{self.line}"
        if self.key:
            text += f"#{self.key}"
        return text

    def sort_key(self) -> tuple[str, int, str]:
        return (self.file, self.line or 0, self.key or "")


@dataclass(frozen=True)
class SourceRow:
    """One row exactly as read from a file, with its address."""

    ref: SourceRef
    fields: tuple[tuple[str, str], ...]

    def get(self, name: str) -> str:
        for key, value in self.fields:
            if key == name:
                return value
        raise KeyError(f"{self.ref} has no column {name!r}")


@dataclass(frozen=True)
class TBLine:
    """One amount from an entity's own books, in its functional currency.

    amount: debit = plus, credit = minus.
    period_start, period_end: for income and expense, the span the amount
    covers; for balance-sheet items, the balance is at period_end.
    source: the rows the amount was built from.
    replaces: trial-balance rows this line stands in for. India's income and
    expense rows are rebuilt from monthly figures, so they name the
    trial-balance row they replace.
    txn_currency, txn_amount: for an item held in a foreign currency inside the
    entity's books (the UK's SGD bank account), that currency and amount.
    pre_acquisition: True for income and expense from before the group owned
    the entity. It belongs to the net assets bought, not to group profit.
    """

    entity: str
    local_account: str
    local_name: str
    currency: str
    amount: Decimal
    period_start: date
    period_end: date
    source: tuple[SourceRef, ...]
    replaces: tuple[SourceRef, ...] = ()
    cost_centre: str | None = None
    txn_currency: str | None = None
    txn_amount: Decimal | None = None
    pre_acquisition: bool = False

    def __post_init__(self) -> None:
        _require_decimal("amount", self.amount)
        if self.txn_amount is not None:
            _require_decimal("txn_amount", self.txn_amount)
        if not isinstance(self.source, tuple) or not self.source:
            raise ValueError(f"{self.entity} {self.local_account}: a line needs at least one source row")
        if not all(isinstance(ref, SourceRef) for ref in self.source + self.replaces):
            raise TypeError("source and replaces must hold SourceRef objects")
        if self.period_end < self.period_start:
            raise ValueError(f"{self.entity} {self.local_account}: period ends before it starts")


@dataclass(frozen=True)
class GroupAccount:
    """One row of the group chart of accounts."""

    code: str
    name: str
    type: str  # Asset, Liability, Equity, Revenue or Expense
    statement: str  # BS or PL
    normal_balance: str  # Debit or Credit
    ref: SourceRef
    cash_flow_category: str = ""  # "Cash" for cash and cash equivalents


@dataclass(frozen=True)
class MappedLine:
    """A TBLine (from a trial balance or a posted journal) with its group account.

    id is the line's own address: the source row it came from, plus /pre or
    /group for India's cut lines, e.g. tb_in.csv:L14/group or
    adjustments.json:L14#JE-001/1. how says which rule chose the group account:
    a map-file row, "group code", an assumption id or a decision id.
    """

    id: str
    kind: str  # "tb" or "journal"
    line: TBLine
    group_account: str
    how: str
    journal: str | None = None

    def __post_init__(self) -> None:
        if self.kind not in ("tb", "journal"):
            raise ValueError(f"unknown mapped-line kind {self.kind!r}")
        if not self.how:
            raise ValueError(f"{self.id}: a mapped line must say how its group account was chosen")


POSTING_KINDS = frozenset(
    {"tb", "journal", "translation", "revaluation", "in_transit", "elimination", "goodwill", "nci", "reclass", "rounding"}
)


@dataclass(frozen=True)
class Posting:
    """One line in the group ledger.

    derived_from lists what this line came from: source row addresses or other
    posting ids. It may never be empty, so no number can appear from nowhere.
    """

    id: str
    kind: str
    entity: str
    group_account: str
    currency: str
    amount_local: Decimal | None  # None only when the amount is unknown in every currency
    amount_gbp: Decimal | None  # None: cannot be worked out from the inputs (issues.json says why)
    rule: str
    derived_from: tuple[str, ...]
    rate_ref: str | None = None
    decision_id: str | None = None
    # Units of the posting's currency per 1 GBP. For a GBP posting made from a
    # foreign-currency amount (policy 3 retranslation, policy 5 in transit) it
    # is the rate applied to that amount; the rule names the amount.
    rate: Decimal | None = None
    pre_acquisition: bool = False
    mapped_by: str | None = None  # how the group account was chosen (map-file row, group code, A-..., D-...)
    journal: str | None = None

    def __post_init__(self) -> None:
        if self.kind not in POSTING_KINDS:
            raise ValueError(f"unknown posting kind {self.kind!r}")
        if self.amount_local is None:
            if self.amount_gbp is not None:
                raise ValueError(f"posting {self.id}: a GBP amount needs a known local amount")
        else:
            _require_decimal("amount_local", self.amount_local)
        if self.amount_gbp is not None:
            _require_decimal("amount_gbp", self.amount_gbp)
        if self.rate is not None:
            _require_decimal("rate", self.rate)
        if not isinstance(self.derived_from, tuple) or not self.derived_from:
            raise ValueError(f"posting {self.id} has no source: nothing may appear from nowhere")
        if not self.rule:
            raise ValueError(f"posting {self.id} must name the rule that made it")


class Severity(StrEnum):
    STOP = "STOP"  # the whole result cannot be trusted: no statements are written
    RECORD = "RECORD"  # the problem is inside one item: set it aside, note why, go on


class Action(StrEnum):
    BLOCKED = "blocked"
    ASSUMED = "assumed"
    FLAGGED = "flagged"


@dataclass(frozen=True)
class Issue:
    """One problem found, with where it is and what the system did about it."""

    id: str
    severity: Severity
    stage: str
    category: str
    message: str
    action: Action
    file: str | None = None
    line: int | None = None
    amount: Decimal | None = None
    currency: str | None = None
    refs: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.severity is Severity.STOP and self.action is not Action.BLOCKED:
            raise ValueError("a STOP issue always blocks the run")
        if self.amount is not None:
            _require_decimal("amount", self.amount)
        if not isinstance(self.refs, tuple):
            raise TypeError("refs must be a tuple")

    def to_json(self) -> dict:
        return {
            "id": self.id,
            "severity": self.severity.value,
            "stage": self.stage,
            "category": self.category,
            "file": self.file,
            "line": self.line,
            "amount": self.amount,
            "currency": self.currency,
            "action": self.action.value,
            "message": self.message,
            "refs": list(self.refs),
        }
