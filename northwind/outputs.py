"""Output files built from the consolidated books.

Amounts: `amount_gbp` is the reported figure, rounded to 2 places by the money
rules; `amount_gbp_full` is the same amount at full precision, so anyone can
re-add the entries without rounding errors. A figure the inputs cannot give is
written as null.
"""

from __future__ import annotations

import re

from .consolidate import ConsolidatedBooks
from .model import GroupAccount, Posting
from .money import MoneyRules
from .write import encode_csv

ELIMINATIONS_FILE = "eliminations.csv"
ELIMINATION_COLUMNS = [
    "entry_id", "entry", "posting_id", "kind", "entity", "group_account", "account_name", "currency",
    "amount_local", "amount_gbp", "amount_gbp_full", "rate", "rate_ref", "rule", "eliminates", "source_rows",
]
_REF = re.compile(r"(.+?):L([0-9]+)(.*)")


def eliminations_csv(books: ConsolidatedBooks, chart: dict[str, GroupAccount], rules: MoneyRules) -> bytes:
    """Every consolidation entry, line by line, with the source rows behind it."""
    index = {p.id: p for p in books.postings}
    rows = []
    for entry in books.entries:
        for p in entry.postings:
            rows.append([
                entry.id,
                entry.title,
                p.id,
                p.kind,
                p.entity,
                p.group_account,
                chart[p.group_account].name,
                p.currency,
                _exact(p.amount_local),
                "null" if p.amount_gbp is None else rules.fmt(p.amount_gbp),
                _exact(p.amount_gbp),
                "" if p.rate is None else format(p.rate, "f"),
                p.rate_ref or "",
                p.rule,
                "; ".join(p.derived_from),
                "; ".join(source_rows(p.derived_from, index)),
            ])
    return encode_csv(ELIMINATION_COLUMNS, rows)


def source_rows(ids: tuple[str, ...], index: dict[str, Posting]) -> list[str]:
    """Follow postings back to the input rows they came from."""
    found: set[str] = set()
    seen: set[str] = set()
    stack = list(ids)
    while stack:
        item = stack.pop()
        if item in seen:
            continue
        seen.add(item)
        posting = index.get(item)
        if posting is None:
            found.add(item)  # an input row (or note line), not a posting
            continue
        for parent in posting.derived_from:
            if parent == item:
                found.add(item)  # a trial-balance posting is named after its own row
            else:
                stack.append(parent)
    return sorted(found, key=_ref_key)


def _ref_key(ref: str) -> tuple:
    match = _REF.fullmatch(ref)
    return (match.group(1), int(match.group(2)), match.group(3)) if match else (ref, 0, "")


def _exact(amount) -> str:
    return "null" if amount is None else format(amount, "f")
