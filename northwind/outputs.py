"""Output files built from the consolidated books.

Amounts: `amount_gbp` is the reported figure, rounded to 2 places by the money
rules; `amount_gbp_full` is the same amount at full precision, so anyone can
re-add the entries without rounding errors. A figure the inputs cannot give is
written as null.
"""

from __future__ import annotations

import re

from collections import defaultdict
from decimal import Decimal

from .consolidate import ConsolidatedBooks
from .model import GroupAccount, Posting
from .money import MoneyRules
from .statements import CONSOLIDATION, OWN_BOOKS_KINDS, Statements
from .trace import ref_key as _ref_key
from .trace import source_rows
from .write import encode_csv

ELIMINATIONS_FILE = "eliminations.csv"
CONSOLIDATED_TB_FILE = "consolidated_tb.csv"
_RATE_REF = re.compile(r"[A-Za-z0-9_.-]+\.(?:csv|md|json):L[0-9]+")
ELIMINATION_COLUMNS = [
    "entry_id", "entry", "posting_id", "kind", "entity", "group_account", "account_name", "currency",
    "amount_local", "amount_gbp", "amount_gbp_full", "rate", "rate_ref", "rule", "eliminates", "source_rows",
]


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


def _exact(amount) -> str:
    return "null" if amount is None else format(amount, "f")


def consolidated_tb_csv(books: ConsolidatedBooks, statements: Statements, chart: dict[str, GroupAccount],
                        entity_ids: list[str], rules: MoneyRules) -> bytes:
    """One row per group account: the balance, where it comes from, and its source rows.

    The entity columns are each company's own books translated into GBP (with
    its manual journals); the consolidation column is every group entry in
    eliminations.csv. They add up to the balance.
    """
    index = {p.id: p for p in books.postings}
    header = ["group_account", "account_name", "account_type", "statement", "balance_gbp", "balance_gbp_full",
              *[f"{entity}_gbp" for entity in entity_ids], f"{CONSOLIDATION}_gbp",
              "postings", "null_postings", "reason", "source_rows", "rate_rows"]
    rows = []
    for code, account in sorted(chart.items()):
        balance = statements.balances[code]
        postings = [index[pid] for pid in balance.postings]
        parts: dict[str, list[Posting]] = defaultdict(list)
        for p in postings:
            parts[p.entity if p.kind in OWN_BOOKS_KINDS else CONSOLIDATION].append(p)
        rates = sorted({ref for p in postings if p.rate_ref for ref in _RATE_REF.findall(p.rate_ref)}, key=_ref_key)
        reason = ""
        if balance.amount is None:
            reason = "null: it includes a posting the inputs cannot give (null_postings); issues.json says why"
        rows.append([
            code,
            account.name,
            account.type,
            account.statement,
            _rounded(balance.amount, rules),
            _exact(balance.amount),
            *[_rounded(_sum(parts.get(entity, [])), rules) for entity in entity_ids],
            _rounded(_sum(parts.get(CONSOLIDATION, [])), rules),
            str(len(postings)),
            "; ".join(balance.nulls),
            reason,
            "; ".join(source_rows(tuple(p.id for p in postings), index)),
            "; ".join(rates),
        ])
    return encode_csv(header, rows)


def lineage_document(books: ConsolidatedBooks, statements: Statements, rules: MoneyRules) -> dict:
    """Every reported figure, down to the postings and source rows behind it."""
    index = {p.id: p for p in books.postings}
    entries = {p.id: entry.id for entry in books.entries for p in entry.postings}
    figures = {}
    for key, figure in sorted({**statements.figures, **{f"account.{k}": v for k, v in statements.balances.items()}}.items()):
        figures[key] = {
            "label": figure.label,
            "amount": None if figure.amount is None else rules.report(figure.amount),
            "amount_full": figure.amount,
            "accounts": list(figure.accounts),
            "postings": list(figure.postings),
            "null_postings": list(figure.nulls),
        }
    postings = {}
    for p in books.postings:
        postings[p.id] = {
            "kind": p.kind,
            "entry": entries.get(p.id),
            "entity": p.entity,
            "group_account": p.group_account,
            "currency": p.currency,
            "amount_local": p.amount_local,
            "amount_gbp": p.amount_gbp,
            "rate": p.rate,
            "rate_ref": p.rate_ref,
            "rule": p.rule,
            "mapped_by": p.mapped_by,
            "journal": p.journal,
            "decision": p.decision_id,
            "derived_from": list(p.derived_from),
            "source_rows": source_rows(p.derived_from, index),
        }
    return {
        "note": ("Each figure lists the postings it adds up (debit = plus, shown with the statement's sign); each posting "
                 "lists what it came from, the rule and the rate. Follow derived_from down to the source rows, or run: "
                 "python -m northwind explain <figure>."),
        "control_figures": dict(sorted(statements.control_keys.items())),
        "figures": figures,
        "postings": postings,
    }


def _sum(postings: list[Posting]) -> Decimal | None:
    total = Decimal(0)
    for p in postings:
        if p.amount_gbp is None:
            return None
        total += p.amount_gbp
    return total


def _rounded(amount: Decimal | None, rules: MoneyRules) -> str:
    return "null" if amount is None else rules.fmt(amount)
