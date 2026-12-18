"""Stage 7: the statements and the control figures (group_policies.md 1 and 7).

Every figure is a sum of consolidated postings, kept at full precision and
rounded once, when it is written. A figure that needs a null posting is null;
its reason names the postings and the issues that explain them. Rounded lines
may not add up to their rounded total, so each total shows the difference on
its own line ("rounding_difference") instead of hiding it inside a line.

Signs: the ledger uses debit = plus. The statements show assets, liabilities
and equity as positive amounts; in the profit and loss, income is positive and
costs are negative, so each section adds up to its total.

Gates: the layout covers every account once; every null has an issue; the
balance sheet balances; equity rolls forward from last year's report to this
year's balance sheet; key figures are recomputed a second way; every source
row is used or explained; every source row named exists.
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from .consolidate import ACQUISITION, OPENING, PROFIT, TRANSLATION, ConsolidatedBooks
from .gates import IssueLog
from .journals import Ledger
from .load import LoadedInputs
from .model import Action, GroupAccount, Posting
from .money import MoneyRules
from .normalise import NormalisedBooks
from .settings import Settings
from .trace import ref_key, source_rows
from .translate import TranslatedBooks

STAGE = "7 statements"
ZERO = Decimal("0")
PLUS, MINUS = Decimal(1), Decimal(-1)
JOURNALS = "journals"  # changes-in-equity row for manual journals that post to equity
CONSOLIDATION = "consolidation"  # consolidated_tb.csv column for group-level entries

# Postings from an entity's own books (translated); the rest are consolidation entries.
OWN_BOOKS_KINDS = ("tb", "journal", "translation", "revaluation")

SECTION_LABELS = {
    "non_current_assets": "Non-current assets",
    "current_assets": "Current assets",
    "current_liabilities": "Current liabilities",
    "non_current_liabilities": "Non-current liabilities",
    "liabilities": "Liabilities",
    "equity": "Equity attributable to owners of the parent",
    "non_controlling_interest": "Non-controlling interest",
    "revenue": "Revenue",
    "cost_of_sales": "Cost of sales",
    "operating_expenses": "Operating expenses",
    "finance_costs": "Finance costs",
    "foreign_exchange": "Foreign exchange gains and losses",
    "income_tax": "Income tax",
}
SECTION_SIDE = {
    "non_current_assets": "Asset",
    "current_assets": "Asset",
    "current_liabilities": "Liability",
    "non_current_liabilities": "Liability",
    "liabilities": "Liability",
    "equity": "Equity",
    "non_controlling_interest": "Equity",
}
# Running subtotals in the profit and loss, after these sections.
PL_SUBTOTALS = {
    "cost_of_sales": ("gross_profit", "Gross profit"),
    "operating_expenses": ("operating_profit", "Operating profit"),
    "foreign_exchange": ("profit_before_tax", "Profit before tax"),
    "income_tax": ("profit_for_the_year", "Profit for the year"),
}
EQUITY_COLUMNS = ("share_capital", "retained_earnings", "translation_reserve", "non_controlling_interest")
OWNER_COLUMNS = EQUITY_COLUMNS[:3]

CONTROL_KEYS = (
    "group_revenue", "group_profit", "profit_owners", "profit_nci", "nci_closing", "goodwill_closing",
    "translation_reserve_movement", "total_assets", "total_equity", "intercompany_difference", "sgd_bank_gbp", "journals",
)

_MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
_SOURCE_REF = re.compile(r"([A-Za-z0-9_.-]+\.(?:csv|md|json)):L([0-9]+)")
_RATE_REFS = re.compile(r"[A-Za-z0-9_.-]+\.(?:csv|md|json):L[0-9]+")


@dataclass(frozen=True)
class Figure:
    """One reported figure: the postings it adds up, shown with a sign."""

    key: str
    label: str
    amount: Decimal | None  # full precision, as shown; None if any posting in it is null
    postings: tuple[str, ...]
    nulls: tuple[str, ...]  # the null postings that make it null
    accounts: tuple[str, ...] = ()


@dataclass(frozen=True)
class Statements:
    balance_sheet: dict
    profit_and_loss: dict
    changes_in_equity: dict
    control_figures: dict
    figures: dict[str, Figure]  # every named figure, for lineage.json and explain
    balances: dict[str, Figure]  # group account -> its consolidated balance (debit = plus)
    control_keys: dict[str, str]  # control figure -> the figure it reports


def build_statements(
    inputs: LoadedInputs,
    books: NormalisedBooks,
    chart: dict[str, GroupAccount],
    ledger: Ledger,
    translated: TranslatedBooks,
    consolidated: ConsolidatedBooks,
    settings: Settings,
    rules: MoneyRules,
    log: IssueLog,
) -> Statements:
    s = _Builder(inputs, books, chart, ledger, translated, consolidated, settings, rules, log)
    s.check_layout()
    s.check_nulls_explained()
    balance_sheet = s.balance_sheet()
    profit_and_loss = s.profit_and_loss()
    changes_in_equity = s.changes_in_equity()
    control_figures = s.control_figures()
    balance_sheet["check"] = s.check_balance_sheet()  # says what the gate could establish
    s.check_equity_roll_forward()
    s.check_recomputed()
    s.check_every_row_used()
    s.check_sources_exist()
    s.record_null_figures()
    return Statements(balance_sheet, profit_and_loss, changes_in_equity, control_figures, dict(s.figures), dict(s.balances),
                      {key: figure.key for key, figure in s.control.items()})


class _Builder:
    def __init__(self, inputs, books, chart, ledger, translated, consolidated, settings, rules, log) -> None:
        self.inputs: LoadedInputs = inputs
        self.books: NormalisedBooks = books
        self.chart: dict[str, GroupAccount] = chart
        self.ledger: Ledger = ledger
        self.t: TranslatedBooks = translated
        self.c: ConsolidatedBooks = consolidated
        self.settings: Settings = settings
        self.rules: MoneyRules = rules
        self.log: IssueLog = log
        self.gbp = settings.presentation_currency
        self.postings: tuple[Posting, ...] = consolidated.postings
        self.index = {p.id: p for p in self.postings}
        self.by_account: dict[str, list[Posting]] = defaultdict(list)
        for p in self.postings:
            self.by_account[p.group_account].append(p)
        self.pl_postings = [p for p in self.postings if chart[p.group_account].statement == "PL"]
        self.entry_rows = {p.id: entry.equity_row for entry in consolidated.entries for p in entry.postings}
        parent = next(e for e in inputs.entities if e.is_parent)
        self.held_at_start = {parent.id} | {
            e.id for e in inputs.entities if not e.is_parent and e.acquisition_date < settings.fy_start
        }
        self.figures: dict[str, Figure] = {}
        self.balances: dict[str, Figure] = {
            code: self.make(f"account.{code}", account.name, self.by_account[code], PLUS, (code,), register=False)
            for code, account in sorted(chart.items())
        }
        self.columns = {settings.account(role): role for role in EQUITY_COLUMNS}
        self.soce_cells: dict[tuple[str, str], Figure] = {}
        self.soce_rows: list[str] = []

    # --- figures -------------------------------------------------------------------

    def make(self, key: str, label: str, postings: list[Posting], sign: Decimal, accounts=(), register: bool = True) -> Figure:
        nulls = tuple(p.id for p in postings if p.amount_gbp is None)
        amount = None if nulls else sign * sum((p.amount_gbp for p in postings), ZERO)
        figure = Figure(key, label, amount, tuple(p.id for p in postings), nulls, tuple(accounts))
        if register:
            if key in self.figures:
                raise ValueError(f"figure {key} made twice")
            self.figures[key] = figure
        return figure

    def shown(self, figure: Figure | None) -> Decimal | None:
        return None if figure is None or figure.amount is None else self.rules.report(figure.amount)

    def reason(self, figure: Figure) -> str | None:
        if figure.amount is not None:
            return None
        if figure.key == "control.sgd_bank_gbp" and self.sgd_problem:
            return self.sgd_problem
        names = list(figure.nulls)
        issues = self.issues_about(names)
        listed = ", ".join(names[:4]) + (f" and {len(names) - 4} more" if len(names) > 4 else "")
        return (f"Cannot be worked out from the inputs: it includes {listed}, which "
                f"{'is' if len(names) == 1 else 'are'} null. Nothing is put in its place. See {', '.join(issues)} in issues.json.")

    def issues_about(self, posting_ids) -> list[str]:
        """The issues behind these null postings: those that name them, or name a null posting they came from."""
        wanted: set[str] = set()
        stack = list(posting_ids)
        while stack:
            pid = stack.pop()
            if pid in wanted:
                continue
            wanted.add(pid)
            posting = self.index.get(pid)
            if posting is not None:
                stack += [parent for parent in posting.derived_from
                          if parent in self.index and self.index[parent].amount_gbp is None]
        return [i.id for i in self.log.issues if wanted & set(i.refs)]

    def line_doc(self, figure: Figure, **extra) -> dict:
        doc = {"key": figure.key.split(".", 1)[1], "label": figure.label, **extra, "amount": self.shown(figure)}
        if figure.amount is None:
            doc["reason"] = self.reason(figure)
        return doc

    def rounding_difference(self, total: Figure, parts: list[Figure]) -> Decimal | None:
        """What the rounded parts miss of the rounded total (it is rounded once, at full precision)."""
        if total.amount is None or any(p.amount is None for p in parts):
            return None
        return self.rules.report(total.amount) - sum((self.rules.report(p.amount) for p in parts), ZERO)

    # --- the layout ---------------------------------------------------------------

    def check_layout(self) -> None:
        problems = []
        seen: dict[str, str] = {}
        for statement, layout in (("BS", self.settings.balance_sheet_layout), ("PL", self.settings.profit_and_loss_layout)):
            for section, codes in layout:
                for code in codes:
                    account = self.chart.get(code)
                    if account is None:
                        problems.append(f"{section} lists {code}, which is not in the group chart")
                        continue
                    if code in seen:
                        problems.append(f"{code} is in both {seen[code]} and {section}")
                    seen[code] = section
                    if account.statement != statement:
                        problems.append(f"{code} {account.name} belongs to the {account.statement} statement, not {section}")
                    elif statement == "BS" and account.type != SECTION_SIDE[section]:
                        problems.append(f"{code} {account.name} is {account.type}, so it cannot be in {section}")
        for code, account in sorted(self.chart.items()):
            if code not in seen:
                problems.append(f"{code} {account.name} is in no statement section, so its balance would be left out")
            if account.type == "Equity" and code not in self.columns:
                problems.append(f"{code} {account.name} is an equity account with no column in the changes in equity")
        equity_section = dict(self.settings.balance_sheet_layout)
        for role in OWNER_COLUMNS:
            if self.settings.account(role) not in equity_section.get("equity", ()):
                problems.append(f"the {role} account {self.settings.account(role)} must be in the equity section")
        if self.settings.account("non_controlling_interest") not in equity_section.get("non_controlling_interest", ()):
            problems.append("the non-controlling interest account must be in the non_controlling_interest section")
        for problem in problems:
            self.log.stop_issue(stage=STAGE, category="statement_layout", message=f"[statements] in settings: {problem}.",
                                file=self.settings.settings_file.name)
        self.log.gate(stage=STAGE, name="statement_layout_complete", passed=not problems,
                      detail=f"all {len(self.chart)} group accounts appear exactly once in the statements"
                      if not problems else f"{len(problems)} problem(s) in the statement layout")

    def check_nulls_explained(self) -> None:
        unexplained = [p.id for p in self.postings if p.amount_gbp is None and not self.issues_about([p.id])]
        for pid in unexplained:
            self.log.stop_issue(stage=STAGE, category="null_without_reason",
                                message=f"Posting {pid} is null but no issue explains why. Every null must have a reason.")
        nulls = sum(1 for p in self.postings if p.amount_gbp is None)
        self.log.gate(stage=STAGE, name="every_null_explained", passed=not unexplained,
                      detail=f"{nulls} null posting(s), each named in an issue or made from a null posting that is"
                      if not unexplained else f"{len(unexplained)} null(s) without a reason")

    # --- balance sheet ------------------------------------------------------------------

    def balance_sheet(self) -> dict:
        retained = self.settings.account("retained_earnings")
        sections, side_postings, side_figures = [], defaultdict(list), {}
        for name, codes in self.settings.balance_sheet_layout:
            side = SECTION_SIDE[name]
            sign = PLUS if side == "Asset" else MINUS
            lines, section_postings = [], []
            for code in codes:
                postings = list(self.by_account[code])
                accounts = (code,)
                if code == retained:
                    # Closing retained earnings include this year's profit or loss.
                    postings += self.pl_postings
                    accounts = (code, "profit or loss accounts")
                lines.append(self.make(f"balance_sheet.{code}", self.chart[code].name, postings, sign, accounts))
                section_postings += postings
            total = self.make(f"balance_sheet.{name}", SECTION_LABELS[name], section_postings, sign, codes)
            side_postings[side if name != "non_controlling_interest" else "NCI"] += section_postings
            side_figures[name] = total
            sections.append({
                "section": name,
                "label": SECTION_LABELS[name],
                "lines": [self.line_doc(f, accounts=list(f.accounts)) for f in lines],
                "rounding_difference": self.rounding_difference(total, lines),
                "total": self.shown(total),
                **({"reason": self.reason(total)} if total.amount is None else {}),
            })
        assets = self.make("balance_sheet.total_assets", "Total assets", side_postings["Asset"], PLUS)
        liabilities = self.make("balance_sheet.total_liabilities", "Total liabilities", side_postings["Liability"], MINUS)
        owners = side_figures["equity"]
        nci = side_figures["non_controlling_interest"]
        equity = self.make("balance_sheet.total_equity", "Total equity", side_postings["Equity"] + side_postings["NCI"], MINUS)
        both = self.make("balance_sheet.total_liabilities_and_equity", "Total liabilities and equity",
                         side_postings["Liability"] + side_postings["Equity"] + side_postings["NCI"], MINUS)
        asset_sections = [side_figures[n] for n, _ in self.settings.balance_sheet_layout if SECTION_SIDE[n] == "Asset"]
        liability_sections = [side_figures[n] for n, _ in self.settings.balance_sheet_layout if SECTION_SIDE[n] == "Liability"]
        self.bs = {"total_assets": assets, "total_liabilities": liabilities, "total_equity": equity, "owners": owners, "nci": nci}
        totals = {}
        for key, figure, parts in (
            ("total_assets", assets, asset_sections),
            ("total_liabilities", liabilities, liability_sections),
            ("total_equity", equity, [owners, nci]),
            ("total_liabilities_and_equity", both, [liabilities, equity]),
        ):
            totals[key] = {"amount": self.shown(figure), "rounding_difference": self.rounding_difference(figure, parts)}
            if figure.amount is None:
                totals[key]["reason"] = self.reason(figure)
        return {
            "statement": "Consolidated balance sheet",
            "group": "Northwind Group",
            "as_at": str(self.settings.fy_end),
            "currency": self.gbp,
            "signs": "assets, liabilities and equity are shown as positive amounts; a negative line reduces its section",
            "rounding": "each line and each total is rounded once from full precision; rounding_difference is what the rounded lines miss of the rounded total",
            "sections": sections,
            "totals": totals,
            "check": "total_assets - total_liabilities_and_equity = 0 at full precision (gate balance_sheet_balances in run_manifest.json)",
        }

    # --- profit and loss ----------------------------------------------------------------

    def profit_and_loss(self) -> dict:
        sections, running, since_subtotal = [], [], []
        last_subtotal: Figure | None = None
        for name, codes in self.settings.profit_and_loss_layout:
            lines = [self.make(f"profit_and_loss.{code}", self.chart[code].name, self.by_account[code], MINUS, (code,)) for code in codes]
            section_postings = [p for code in codes for p in self.by_account[code]]
            total = self.make(f"profit_and_loss.{name}", SECTION_LABELS[name], section_postings, MINUS, codes)
            running += section_postings
            since_subtotal.append(total)
            doc = {
                "section": name,
                "label": SECTION_LABELS[name],
                "lines": [self.line_doc(f, accounts=list(f.accounts)) for f in lines],
                "rounding_difference": self.rounding_difference(total, lines),
                "total": self.shown(total),
                **({"reason": self.reason(total)} if total.amount is None else {}),
            }
            if name in PL_SUBTOTALS:
                key, label = PL_SUBTOTALS[name]
                subtotal = self.make(f"profit_and_loss.{key}", label, list(running), MINUS)
                parts = ([last_subtotal] if last_subtotal else []) + since_subtotal
                doc["then"] = {"key": key, "label": label, "amount": self.shown(subtotal),
                               "rounding_difference": self.rounding_difference(subtotal, parts)}
                if subtotal.amount is None:
                    doc["then"]["reason"] = self.reason(subtotal)
                last_subtotal, since_subtotal = subtotal, []
            sections.append(doc)
        profit = last_subtotal
        nci_account = self.settings.account("non_controlling_interest")
        nci_postings = [p for p in self.by_account[nci_account] if self.entry_rows.get(p.id) == PROFIT]
        owners_postings = self.pl_postings + [
            p for p in self.postings if self.entry_rows.get(p.id) == PROFIT and p.group_account != nci_account
            and self.chart[p.group_account].type == "Equity"
        ]
        nci = self.make("profit_and_loss.profit_nci", "Non-controlling interest", nci_postings, MINUS, (nci_account,))
        owners = self.make("profit_and_loss.profit_owners", "Owners of the parent", owners_postings, MINUS)
        self.pl = {"revenue": self.figures["profit_and_loss.revenue"], "profit": profit, "owners": owners, "nci": nci}
        attributable = {
            "owners_of_the_parent": self.shown(owners),
            "non_controlling_interest": self.shown(nci),
            "rounding_difference": self.rounding_difference(profit, [owners, nci]),
        }
        for key, figure in (("owners_of_the_parent", owners), ("non_controlling_interest", nci)):
            if figure.amount is None:
                attributable[f"{key}_reason"] = self.reason(figure)
        subs = sorted(self.books.acquired_in_year)
        return {
            "statement": "Consolidated profit and loss",
            "group": "Northwind Group",
            "period": f"{self.settings.fy_start} to {self.settings.fy_end}",
            "currency": self.gbp,
            "signs": "income is positive and costs are negative, so each section adds up to its total",
            "rounding": "each line and each total is rounded once from full precision; rounding_difference is what the rounded parts miss of the rounded total",
            "included": (f"{', '.join(subs)} only from its acquisition date; its results before that belong to the net assets bought "
                         "(eliminated in eliminations.csv)") if subs else "every entity for the whole year",
            "sections": sections,
            "profit_for_the_year_attributable_to": attributable,
        }

    # --- changes in equity ------------------------------------------------------------

    def equity_row(self, p: Posting) -> str | None:
        if p.id in self.entry_rows:
            return self.entry_rows[p.id] or None
        if p.kind == "translation":
            return TRANSLATION
        if p.kind == "journal":
            return JOURNALS
        if p.kind == "tb":
            return OPENING if p.entity in self.held_at_start else ACQUISITION
        return None

    def changes_in_equity(self) -> dict:
        retained = self.settings.account("retained_earnings")
        cells: dict[tuple[str, str], list[Posting]] = defaultdict(list)
        self.unclassified = []
        for p in self.postings:
            account = self.chart[p.group_account]
            if account.statement == "PL":
                cells[(PROFIT, self.columns[retained])].append(p)
            elif account.type == "Equity":
                row = self.equity_row(p)
                if row is None:
                    self.unclassified.append(p.id)
                else:
                    cells[(row, self.columns[p.group_account])].append(p)
        names = {e.id: e.legal_name for e in self.inputs.entities}
        subs = ", ".join(f"{names[s]} ({s})" for s in sorted(self.books.acquired_in_year)) or "a subsidiary"
        labels = {
            OPENING: f"Balance at {_long_date(self.settings.fy_start)}",
            PROFIT: "Profit for the year",
            TRANSLATION: "Exchange differences on translating foreign operations (other comprehensive income)",
            ACQUISITION: f"Acquisition of {subs}: non-controlling interest at acquisition",
            JOURNALS: "Other movements posted by manual journals",
        }
        order = [OPENING, PROFIT, TRANSLATION, "total_comprehensive_income", ACQUISITION, JOURNALS, "closing"]
        present = {row for row, _ in cells}
        rows, movement_rows = [], []
        for row in order:
            if row in (ACQUISITION, JOURNALS) and row not in present:
                continue
            if row == "total_comprehensive_income":
                parts = [PROFIT, TRANSLATION]
                label = "Total comprehensive income for the year"
            elif row == "closing":
                parts = [r for r in (OPENING, PROFIT, TRANSLATION, ACQUISITION, JOURNALS)]
                label = f"Balance at {_long_date(self.settings.fy_end)}"
            else:
                parts = [row]
                label = labels[row]
                movement_rows.append(row)
            figures = {}
            for column in EQUITY_COLUMNS:
                postings = [p for part in parts for p in cells.get((part, column), [])]
                figures[column] = self.make(f"changes_in_equity.{row}.{column}", f"{label}: {column}", postings, MINUS)
            figures["owners_total"] = self.make(
                f"changes_in_equity.{row}.owners_total", f"{label}: owners' total",
                [p for part in parts for column in OWNER_COLUMNS for p in cells.get((part, column), [])], MINUS)
            figures["total"] = self.make(
                f"changes_in_equity.{row}.total", f"{label}: total",
                [p for part in parts for column in EQUITY_COLUMNS for p in cells.get((part, column), [])], MINUS)
            for column, figure in figures.items():
                self.soce_cells[(row, column)] = figure
            doc = {"row": row, "label": label}
            for column in (*OWNER_COLUMNS, "owners_total", "non_controlling_interest", "total"):
                doc[column] = self.shown(figures[column])
            reasons = {column: self.reason(f) for column, f in figures.items() if f.amount is None}
            if reasons:
                doc["null_reasons"] = reasons
            rows.append(doc)
        self.soce_rows = movement_rows
        rounding = {"row": "rounding_difference",
                    "label": "Rounding difference (the rounded rows above, without the subtotal, against the rounded closing balance)"}
        for column in (*OWNER_COLUMNS, "owners_total", "non_controlling_interest", "total"):
            rounding[column] = self.rounding_difference(self.soce_cells[("closing", column)],
                                                        [self.soce_cells[(r, column)] for r in movement_rows])
        rows.insert(len(rows) - 1, rounding)
        return {
            "statement": "Consolidated statement of changes in equity",
            "group": "Northwind Group",
            "period": f"{self.settings.fy_start} to {self.settings.fy_end}",
            "currency": self.gbp,
            "columns": {
                "share_capital": f"account {self.settings.account('share_capital')}",
                "retained_earnings": f"account {retained}, plus the year's profit or loss",
                "translation_reserve": f"account {self.settings.account('translation_reserve')}",
                "owners_total": "equity attributable to owners of the parent",
                "non_controlling_interest": f"account {self.settings.account('non_controlling_interest')}",
                "total": "total equity",
            },
            "signs": "equity is positive; a negative amount reduces it",
            "opening_balance": f"equals {self.settings.prior_year_file} (gate equity_rolls_forward)",
            "rows": rows,
        }

    # --- control figures --------------------------------------------------------------

    def control_figures(self) -> dict:
        reserve = self.settings.account("translation_reserve")
        goodwill_account = self.settings.account("goodwill")
        acquired = sorted(self.books.acquired_in_year)
        goodwill = self.make("control.goodwill_closing", "Goodwill on the acquisition in the year, at the closing rate",
                             [p for p in self.by_account[goodwill_account] if p.entity in acquired], PLUS, (goodwill_account,))
        movement = self.make("control.translation_reserve_movement", "Movement in the translation reserve",
                             [p for p in self.by_account[reserve] if self.equity_row(p) != OPENING], MINUS, (reserve,))
        sgd = self.sgd_bank()
        figures = {
            "group_revenue": self.pl["revenue"],
            "group_profit": self.pl["profit"],
            "profit_owners": self.pl["owners"],
            "profit_nci": self.pl["nci"],
            "nci_closing": self.bs["nci"],
            "goodwill_closing": goodwill,
            "translation_reserve_movement": movement,
            "total_assets": self.bs["total_assets"],
            "total_equity": self.bs["total_equity"],
            "sgd_bank_gbp": sgd,
        }
        self.control = figures
        document: dict = {}
        reasons: dict[str, str] = {}
        for key in CONTROL_KEYS:
            if key == "intercompany_difference":
                document[key] = self.intercompany_difference()
            elif key == "journals":
                counts = defaultdict(int)
                for journal in self.ledger.journals:
                    counts[journal.status] += 1
                document[key] = {"posted": counts["posted"], "rejected": counts["rejected"], "held_for_review": counts["held"]}
            else:
                figure = figures[key]
                document[key] = self.shown(figure)
                if figure.amount is None:
                    reasons[key] = self.reason(figure)
        accounts = self.settings.account
        journal_ids = defaultdict(list)
        for journal in self.ledger.journals:
            journal_ids["held_for_review" if journal.status == "held" else journal.status].append(journal.id)
        document["null_reasons"] = reasons
        document["basis"] = {
            "currency": f"{self.gbp}, rounded to 2 places once, from full precision",
            "group_revenue": "revenue section of profit_and_loss.json: accounts " + ", ".join(dict(self.settings.profit_and_loss_layout)["revenue"]) + " after eliminations",
            "group_profit": "profit for the year in profit_and_loss.json: every profit and loss account after eliminations",
            "profit_owners": "group profit less the non-controlling interest's share",
            "profit_nci": f"the non-controlling interest's share of profit since acquisition (entries nci/*/profit in eliminations.csv)",
            "nci_closing": f"account {accounts('non_controlling_interest')} in the balance sheet",
            "goodwill_closing": f"account {goodwill_account} for {', '.join(acquired) or 'no subsidiary'}: goodwill in its own currency at the closing rate (policy 4)",
            "translation_reserve_movement": f"account {reserve}: closing less opening ({self.settings.prior_year_file}); owners' share only",
            "total_assets": "every asset account in the balance sheet",
            "total_equity": "equity attributable to owners plus the non-controlling interest",
            "intercompany_difference": "seller's receivable at the closing rate less the buyer's payable as it booked it, split into its causes",
            "sgd_bank_gbp": "the UK's SGD bank account retranslated at the GBP/SGD closing rate (policy 3)",
            "journals": {status: ids for status, ids in sorted(journal_ids.items())},
        }
        return document

    def sgd_bank(self) -> Figure:
        key, label = "control.sgd_bank_gbp", "UK SGD bank account in GBP"
        lines = [m for m in self.ledger.lines if m.kind == "tb" and m.line.txn_currency == "SGD"]
        # One account may come as several lines (for example one per cost centre): they are added up.
        accounts = sorted({(m.line.entity, m.line.local_account) for m in lines})
        self.sgd_problem = None
        if len(accounts) != 1:
            found = ", ".join(f"{e} {a}" for e, a in accounts) or "none"
            self.sgd_problem = (f"Cannot be worked out: the trial balances should hold exactly one SGD account (the SGD bank), "
                                f"but hold {len(accounts)} ({found}). Nothing is put in its place.")
            self.log.record(stage=STAGE, category="sgd_bank_not_found", action=Action.BLOCKED,
                            message=f"sgd_bank_gbp is null. {self.sgd_problem}", refs=tuple(m.id for m in lines))
            figure = Figure(key, label, None, (), (), ())
            self.figures[key] = figure
            return figure
        postings = []
        for line in lines:
            postings.append(self.index[line.id])
            postings += [p for p in self.by_account[line.group_account] if line.id in p.derived_from and p.id != line.id]
        return self.make(key, label, postings, PLUS, tuple(sorted({line.group_account for line in lines})))

    def intercompany_difference(self) -> dict:
        def block(recs) -> dict:
            difference = _total([r.difference for r in recs])
            unexplained = _total([r.unexplained for r in recs])
            causes = []
            for r in recs:
                for cause in r.causes:
                    rows = source_rows(cause.refs, self.index)
                    rates = {ref for pid in cause.refs if pid in self.index and self.index[pid].rate_ref
                             for ref in _RATE_REFS.findall(self.index[pid].rate_ref)}
                    causes.append({"cause": cause.label if len(self.c.reconciliations) <= 2 else f"{r.seller}/{r.buyer}: {cause.label}",
                                   "amount": None if cause.amount is None else self.rules.report(cause.amount),
                                   "source_rows": sorted(set(rows) | rates, key=ref_key),
                                   "postings": [pid for pid in cause.refs if pid in self.index]})
            out = {
                "amount": None if difference is None else self.rules.report(difference),
                "between": "; ".join(f"{r.seller} says {_fmt(self.rules, r.seller_says)}, {r.buyer} booked {_fmt(self.rules, r.buyer_says)}"
                                     + (f" ({r.note})" if r.note else "") for r in recs),
                "causes": causes,
                "unexplained": None if unexplained is None else self.rules.report(unexplained),
            }
            parts = [c["amount"] for c in causes] + [out["unexplained"]]
            out["rounding_difference"] = (None if out["amount"] is None or any(x is None for x in parts)
                                          else out["amount"] - sum(parts, ZERO))
            if unexplained is None:
                out["reason"] = "part of the difference is not explained by the files; see the intercompany issues in issues.json"
            return out

        balances = [r for r in self.c.reconciliations if r.what == "balances"]
        income = [r for r in self.c.reconciliations if r.what == "income and expense"]
        if not balances:
            return {"amount": ZERO, "causes": [], "unexplained": ZERO, "note": "no intercompany balances"}
        doc = block(balances)
        if income:
            doc["income_and_expense"] = block(income)
        return doc

    # --- gates --------------------------------------------------------------------

    def nulls_offset(self, null_ids: list[str]) -> bool:
        """True if the null postings cancel out as a set, so the known parts must balance.

        That is so when they come in whole groups that balance by construction:
        a consolidation entry whose postings are all null, or a revaluation pair.
        """
        remaining = set(null_ids)
        for entry in self.c.entries:
            ids = {p.id for p in entry.postings}
            if ids and ids <= remaining:
                remaining -= ids
        revaluations = defaultdict(set)
        for p in self.postings:
            if p.kind == "revaluation":
                revaluations[p.derived_from].add(p.id)
        for ids in revaluations.values():
            if len(ids) == 2 and ids <= remaining:
                remaining -= ids
        return not remaining

    def check_balance_sheet(self) -> str:
        """The gate balance_sheet_balances. Returns the balance sheet's "check" line, which says what was established."""
        tolerance = self.settings.recheck_tolerance
        where = " (gate balance_sheet_balances in run_manifest.json)"
        assets, both = self.bs["total_assets"], self.figures["balance_sheet.total_liabilities_and_equity"]
        null_ids = [p.id for p in self.postings if p.amount_gbp is None]
        not_checked: list[str] = []
        if assets.amount is not None and both.amount is not None:
            gap = assets.amount - both.amount
            detail = f"total assets {self.rules.fmt(assets.amount)} = total liabilities and equity {self.rules.fmt(both.amount)}"
            check = "total_assets - total_liabilities_and_equity = 0 at full precision" + where
        elif self.nulls_offset(null_ids):
            known = [p for p in self.postings if p.amount_gbp is not None and self.chart[p.group_account].statement in ("BS", "PL")]
            gap = sum((p.amount_gbp for p in known), ZERO)
            detail = (f"totals are null ({len(null_ids)} null postings), but they offset each other, and every known amount "
                      "balances: assets = liabilities + equity without them")
            check = ("a total is null, but its null postings offset each other and every known amount balances, so "
                     "assets = liabilities + equity whatever the null amounts are" + where)
        else:
            gap = None
            null_totals = [name for name, f in (("total assets", assets), ("total liabilities and equity", both)) if f.amount is None]
            nulls = " and ".join(null_totals) + (" are" if len(null_totals) > 1 else " is")
            detail = f"not checked: {nulls} null, and the {len(null_ids)} null postings do not offset each other (see issues.json)"
            check = f"not checked: {nulls} null, so the balance sheet cannot be shown to balance" + where
            not_checked.append("total assets against total liabilities and equity")
        failed = gap is not None and abs(gap) > tolerance
        if failed:
            self.log.stop_issue(stage=STAGE, category="balance_sheet_does_not_balance",
                                message=f"Total assets differ from total liabilities and equity by {gap} GBP.", amount=gap, currency=self.gbp)
        self.log.gate(stage=STAGE, name="balance_sheet_balances", passed=not failed, detail=detail if not failed else "the balance sheet does not balance",
                      not_checked=not_checked)
        return check

    def check_equity_roll_forward(self) -> None:
        tolerance = self.settings.recheck_tolerance
        stops = self.log.stop_count()
        problems: list[str] = []
        both_null: list[str] = []  # comparisons with nothing to compare: listed, never counted as agreeing
        if self.unclassified:
            problems.append(f"{len(self.unclassified)} equity posting(s) belong to no row: {', '.join(self.unclassified[:5])}")

        def same(a: Figure, b: Figure, what: str) -> None:
            if a.amount is None and b.amount is None:
                both_null.append(what)
            elif (a.amount is None) != (b.amount is None):
                problems.append(f"{what}: one is null and the other is not")
            elif a.amount is not None and abs(a.amount - b.amount) > tolerance:
                problems.append(f"{what}: {a.amount} against {b.amount}")

        same(self.soce_cells[(PROFIT, "total")], self.pl["profit"], "profit in the changes in equity and in the profit and loss")
        same(self.soce_cells[(PROFIT, "non_controlling_interest")], self.pl["nci"], "the non-controlling interest's profit")
        same(self.soce_cells[(PROFIT, "owners_total")], self.pl["owners"], "the owners' profit")
        for column in EQUITY_COLUMNS:
            code = self.settings.account(column)
            same(self.soce_cells[("closing", column)], self.figures[f"balance_sheet.{code}"], f"closing {column} and the balance sheet")
        same(self.soce_cells[("closing", "total")], self.bs["total_equity"], "closing equity and the balance sheet")
        movement = self.soce_cells[(TRANSLATION, "translation_reserve")]
        same(self.control["translation_reserve_movement"], movement, "translation reserve movement")
        # Opening balances must equal last year's report. A null opening balance
        # (it needs an input that is missing, see issues.json) cannot be checked.
        checked, opening_unchecked = [], []
        for column in EQUITY_COLUMNS:
            code = self.settings.account(column)
            ours = self.soce_cells[(OPENING, column)]
            prior = self.t.prior_year.get(code)
            theirs = prior.amount if prior else ZERO
            if ours.amount is None:
                opening_unchecked.append(column)
            elif self.rules.report(ours.amount) != theirs:
                problems.append(f"opening {column} is {self.rules.fmt(ours.amount)} but {prior.ref if prior else self.settings.prior_year_file} says {theirs}")
            else:
                checked.append(column)
        for problem in problems:
            self.log.stop_issue(stage=STAGE, category="equity_does_not_roll_forward", message=f"Changes in equity: {problem}.")
        failed = self.log.stop_count() - stops
        self.log.gate(stage=STAGE, name="equity_rolls_forward", passed=failed == 0,
                      detail=(f"opening equals {self.settings.prior_year_file} ({', '.join(checked)})"
                              + (f"; opening {', '.join(opening_unchecked)} null, so not checked (see issues.json)" if opening_unchecked else "")
                              + ("; profit, other comprehensive income and the acquisition carry it to the closing balance "
                                 "sheet; profit agrees with the profit and loss" if not both_null else
                                 "; every comparison with numbers on both sides agrees; null on both sides, so not compared: "
                                 + ", ".join(both_null) + " (see issues.json)"))
                      if failed == 0 else f"{failed} problem(s)",
                      not_checked=[f"opening {c}" for c in opening_unchecked] + both_null)

    def check_recomputed(self) -> None:
        """Key figures worked out a second way, from the postings and rates alone."""
        tolerance = self.settings.recheck_tolerance
        problems: list[str] = []
        done: list[str] = []
        null_both: list[str] = []

        def compare(what: str, ours: Decimal | None, again: Decimal | None) -> None:
            if ours is None:
                # A null figure claims nothing, so there is nothing to check. The second way
                # may need fewer inputs and give a number; it is not used in place of the null.
                null_both.append(what if again is None else f"{what} (null in the statements)")
                return
            if again is None:
                # A number that the second way cannot back up is a real problem.
                problems.append(f"{what}: the statements give {ours}, but the second way gives null")
                return
            if abs(ours - again) > tolerance:
                problems.append(f"{what}: {ours} against {again}")
            else:
                done.append(what)

        # 1. Every foreign-currency amount: GBP = local amount / rate.
        bad = [p.id for p in self.postings
               if p.currency != self.gbp and p.rate is not None and p.amount_local is not None and p.amount_gbp is not None
               and abs(p.amount_local / p.rate - p.amount_gbp) > tolerance]
        counted = sum(1 for p in self.postings if p.currency != self.gbp and p.rate is not None and p.amount_gbp is not None)
        no_gbp = sum(1 for p in self.postings if p.currency != self.gbp and p.amount_gbp is None)
        if no_gbp:
            null_both.append(f"{no_gbp} foreign-currency amount(s) without a GBP amount")
        problems += [f"{pid}: GBP amount is not the local amount divided by its rate" for pid in bad]
        # 2. Totals from the chart's own types, not from the statement layout.
        by_type = defaultdict(list)
        for p in self.postings:
            by_type[self.chart[p.group_account].type].append(p.amount_gbp)
        compare("revenue", self.pl["revenue"].amount, _neg(_total(by_type["Revenue"])))
        compare("profit", self.pl["profit"].amount, _neg(_total(by_type["Revenue"] + by_type["Expense"])))
        compare("total assets", self.bs["total_assets"].amount, _total(by_type["Asset"]))
        compare("total equity", self.bs["total_equity"].amount, _neg(_total(by_type["Equity"] + by_type["Revenue"] + by_type["Expense"])))
        # 3. Goodwill: its own currency amount at the closing rate.
        acquired = sorted(self.books.acquired_in_year)
        compare("goodwill", self.control["goodwill_closing"].amount, _total([self.c.goodwill_closing.get(s) for s in acquired]) if acquired else ZERO)
        # 4. Non-controlling interest: its share of each subsidiary's closing net assets at the closing rate.
        if self.settings.nci_shares_translation_difference:
            again: Decimal | None = ZERO
            for sub in self.inputs.entities:
                if sub.is_parent or sub.ownership_pct >= 100:
                    continue
                net = _total([p.amount_gbp for p in self.postings if p.entity == sub.id and p.kind in OWN_BOOKS_KINDS
                              and self.chart[p.group_account].type in ("Asset", "Liability")])
                again = None if net is None or again is None else again + (100 - sub.ownership_pct) / 100 * net
            compare("non-controlling interest", self.bs["nci"].amount, again)
        # 5. Each intercompany difference equals its causes plus what is unexplained.
        # A difference can be known while a cause is not (it needs a missing rate):
        # then the split is null, which issues.json explains, and there is nothing to compare.
        for r in self.c.reconciliations:
            parts = _total([c.amount for c in r.causes] + [r.unexplained])
            if parts is None:
                null_both.append(f"intercompany {r.what} split")
            else:
                compare(f"intercompany {r.what}", r.difference, parts)
        for problem in problems:
            self.log.stop_issue(stage=STAGE, category="figure_does_not_recompute", message=f"Recomputed a second way: {problem}.")
        self.log.gate(stage=STAGE, name="figures_recomputed", passed=not problems,
                      detail=(f"{counted} foreign-currency amounts equal their local amount divided by their rate; "
                              f"recomputed and equal: {', '.join(done)}"
                              + (f"; null both ways: {', '.join(null_both)}" if null_both else ""))
                      if not problems else f"{len(problems)} figure(s) differ",
                      not_checked=null_both)

    def check_every_row_used(self) -> None:
        """Nothing disappears: each row that carries an amount reaches a posting or an issue."""
        used: set[tuple[str, int]] = set()
        for p in self.postings:
            for text in (p.id, *p.derived_from):
                used.update(_refs(text))
        for m in self.ledger.lines:
            if m.id in self.index:
                for ref in m.line.replaces + m.line.source:
                    if ref.line is not None:
                        used.add((ref.file, ref.line))
        for issue in self.log.issues:
            if issue.file and issue.line:
                used.add((issue.file, issue.line))
            for text in issue.refs:
                used.update(_refs(text))
        expected: list[tuple[str, int]] = []
        for rows in list(self.inputs.tb_rows.values()) + list(self.inputs.monthly_rows.values()) + [self.inputs.intercompany_rows]:
            expected += [(r.ref.file, r.ref.line) for r in rows]
        if self.inputs.journals is not None:
            expected += [(j.ref.file, j.ref.line) for j in self.inputs.journals.journals]
            for j in self.inputs.journals.journals:
                if (j.ref.file, j.ref.line) not in used and any((line.ref.file, line.ref.line) in used for line in j.lines):
                    used.add((j.ref.file, j.ref.line))
        lost = [f"{file}:L{line}" for file, line in expected if (file, line) not in used]
        for ref in lost:
            self.log.stop_issue(stage=STAGE, category="source_row_lost", message=f"{ref} carries an amount but reaches no posting and no issue.",
                                file=ref.split(":")[0], line=int(ref.rsplit("L", 1)[1]))
        self.log.gate(stage=STAGE, name="every_source_row_used", passed=not lost,
                      detail=f"{len(expected)} trial-balance, monthly, intercompany and journal rows each reach a posting or an issue"
                      if not lost else f"{len(lost)} row(s) lost")

    def check_sources_exist(self) -> None:
        """Nothing from nowhere: every source row named exists in an input file."""
        lengths: dict[str, int] = {}
        for name in self.settings.input_files:
            path = self.settings.data_dir / name
            lengths[name] = len(path.read_bytes().splitlines()) if path.is_file() else 0
        named: set[tuple[str, int]] = set()
        for p in self.postings:
            for text in (*p.derived_from, p.rate_ref or ""):
                named.update(_refs(text))
        missing = sorted(f"{file}:L{line}" for file, line in named if not 1 <= line <= lengths.get(file, 0))
        empty = [key for key, f in self.figures.items() if f.amount not in (None, ZERO) and not f.postings]
        for ref in missing:
            self.log.stop_issue(stage=STAGE, category="source_row_missing", message=f"A posting names {ref}, which is not a row of an input file.")
        for key in empty:
            self.log.stop_issue(stage=STAGE, category="figure_without_source", message=f"Figure {key} has an amount but no posting behind it.")
        self.log.gate(stage=STAGE, name="every_source_exists", passed=not missing and not empty,
                      detail=f"{len(named)} source rows named by postings, each a real row of an input file; every figure has postings behind it"
                      if not missing and not empty else f"{len(missing) + len(empty)} problem(s)")

    def record_null_figures(self) -> None:
        """Say, for each missing input, which control figures it makes null."""
        by_issue: dict[str, list[str]] = defaultdict(list)
        for key, figure in self.control.items():
            if figure.amount is None:
                for issue_id in self.issues_about(figure.nulls):
                    by_issue[issue_id].append(key)
        issues = {i.id: i for i in self.log.issues}
        all_null = {key for key, figure in self.control.items() if figure.amount is None}
        for issue_id, keys in sorted(by_issue.items()):
            root = issues[issue_id]
            rest = ("Every other figure is complete." if set(keys) == all_null else
                    "Other figures are null as well, for other reasons; null_reasons in the control figures file lists every one.")
            self.log.record(
                stage=STAGE,
                category="figures_null",
                message=(f"Because of {issue_id} ({root.category}), these control figures are null: {', '.join(keys)}. "
                         "No value is put in their place; control_figures file null_reasons and the statements say the same. "
                         + rest),
                action=Action.BLOCKED,
                file=root.file,
                line=root.line,
                refs=(issue_id, *keys),
            )


def _refs(text: str) -> set[tuple[str, int]]:
    return {(m.group(1), int(m.group(2))) for m in _SOURCE_REF.finditer(text)}


def _total(amounts) -> Decimal | None:
    total = ZERO
    for amount in amounts:
        if amount is None:
            return None
        total += amount
    return total


def _neg(amount: Decimal | None) -> Decimal | None:
    return None if amount is None else -amount


def _fmt(rules: MoneyRules, amount: Decimal | None) -> str:
    return "null" if amount is None else f"{rules.report(amount):,}"


def _long_date(day: date) -> str:
    return f"{day.day} {_MONTHS[day.month - 1]} {day.year}"
