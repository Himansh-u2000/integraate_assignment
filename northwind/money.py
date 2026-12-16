"""Money rules.

Every amount is a Decimal read from text, never a float: 0.1 + 0.2 is 0.3 here,
not 0.30000000000000004. One fixed arithmetic context (34 significant digits by
default) is used for the whole run, so results never depend on machine settings.
Figures are rounded only when they are reported, never in between.
"""

from __future__ import annotations

import decimal
import re
from dataclasses import dataclass
from decimal import Decimal

# Plain ASCII digits only. \d would also accept digits from other scripts.
_PLAIN_AMOUNT = re.compile(r"-?[0-9]+(\.[0-9]+)?")
# Thousands commas exactly every three digits, as in 690,000,000.
_GROUPED_AMOUNT = re.compile(r"-?[0-9]{1,3}(,[0-9]{3})+(\.[0-9]+)?")

_MODES = {
    "ROUND_HALF_UP": decimal.ROUND_HALF_UP,
    "ROUND_HALF_EVEN": decimal.ROUND_HALF_EVEN,
}


def parse_amount(text: str) -> Decimal:
    """Read an amount written as plain digits, like '4875000.00' or '-1060000.00'.

    Anything else (thousands commas, exponents, blanks, words) is refused, so an
    odd value is reported instead of being read wrongly.
    """
    if not isinstance(text, str):
        raise TypeError(f"amounts must be read from text, not {type(text).__name__}")
    cleaned = text.strip()
    if not _PLAIN_AMOUNT.fullmatch(cleaned):
        raise ValueError(f"not a plain amount: {text!r}")
    return Decimal(cleaned)


def parse_grouped_amount(text: str) -> Decimal:
    """Read an amount that may use thousands commas, like '690,000,000'.

    Commas must sit exactly every three digits. Indian-style grouping such as
    '69,00,00,000' is refused rather than guessed at. Used only for prose inputs
    such as the acquisition note; trial balances must use plain digits.
    """
    if not isinstance(text, str):
        raise TypeError(f"amounts must be read from text, not {type(text).__name__}")
    cleaned = text.strip()
    if _GROUPED_AMOUNT.fullmatch(cleaned):
        return Decimal(cleaned.replace(",", ""))
    return parse_amount(cleaned)


@dataclass(frozen=True)
class MoneyRules:
    precision: int
    internal_rounding: str
    report_rounding: str
    report_places: int

    @classmethod
    def from_settings(cls, settings) -> MoneyRules:
        return cls(
            precision=settings.precision,
            internal_rounding=settings.internal_rounding,
            report_rounding=settings.report_rounding,
            report_places=settings.report_places,
        )

    def context(self) -> decimal.Context:
        """A fresh arithmetic context for the run.

        FloatOperation is trapped, so a float mixed into the maths raises an
        error instead of silently bringing its binary rounding error with it.
        """
        return decimal.Context(
            prec=self.precision,
            rounding=_MODES[self.internal_rounding],
            traps=[
                decimal.FloatOperation,
                decimal.InvalidOperation,
                decimal.DivisionByZero,
                decimal.Overflow,
            ],
        )

    def report(self, value: Decimal) -> Decimal:
        """Round a final figure for reporting (2 places, half-up by default)."""
        if not isinstance(value, Decimal):
            raise TypeError(f"only Decimal amounts can be reported, not {type(value).__name__}")
        quantum = Decimal(1).scaleb(-self.report_places)
        rounded = value.quantize(quantum, rounding=_MODES[self.report_rounding], context=self.context())
        # -0.00 is the same amount as 0.00; always show it as 0.00.
        return rounded.copy_abs() if rounded.is_zero() else rounded

    def fmt(self, value: Decimal) -> str:
        """A reported figure as fixed text, for example '3890662.41'. Never an exponent."""
        return format(self.report(value), "f")
