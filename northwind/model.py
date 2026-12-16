"""The building blocks. All are frozen: once made, they cannot be changed.

Sign rule everywhere: debit = plus, credit = minus.
"""

from __future__ import annotations

from dataclasses import dataclass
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


POSTING_KINDS = frozenset(
    {"tb", "journal", "translation", "revaluation", "elimination", "goodwill", "nci", "rounding"}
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
    amount_local: Decimal
    amount_gbp: Decimal | None
    rule: str
    derived_from: tuple[str, ...]
    rate_ref: str | None = None
    decision_id: str | None = None

    def __post_init__(self) -> None:
        if self.kind not in POSTING_KINDS:
            raise ValueError(f"unknown posting kind {self.kind!r}")
        _require_decimal("amount_local", self.amount_local)
        if self.amount_gbp is not None:
            _require_decimal("amount_gbp", self.amount_gbp)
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
