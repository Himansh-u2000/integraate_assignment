"""Stage 6: consolidate (group_policies.md 4 and 5).

The entries, in order. Each one balances, and each posting names what it came
from, so eliminations.csv can list the source rows every entry removes.

  in transit       an invoice the seller booked but the buyer had not by the
                   year end is recorded for the buyer at the closing rate (policy 5)
  intercompany     balances eliminated in full; income and expense eliminated in
                   full, and any remaining exchange difference goes to 7300 (policy 5)
  investments      each subsidiary's equity at acquisition (for India also its
                   April-June results) removed against the parent's investment,
                   with goodwill and the non-controlling interest at acquisition (policy 4)
  goodwill         held in the subsidiary's currency and retranslated at the
                   closing rate; the difference goes to the translation reserve
  NCI              its share of profit since acquisition, and of the translation
                   difference (emailed question 1)
  opening reserve  last year's translation reserve, moved out of retained earnings
                   so opening equity matches prior_year_group.csv

Problems the files cannot settle are never filled in: the amount that depends
on them is null, and issues.json says why.
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from .gates import IssueLog
from .journals import Ledger
from .load import LoadedInputs
from .load.acquisition_note import AcquisitionNote
from .load.entities import Entity
from .mapping import MappedBooks
from .model import Action, Posting, SourceRef, SourceRow
from .money import parse_amount
from .normalise import NormalisedBooks
from .settings import Settings
from .translate import TranslatedBooks

STAGE = "6 consolidate"
ZERO = Decimal("0")
GROUP = "GROUP"  # entity label for an amount that belongs to no single company
HALF_CENT = Decimal("0.005")  # a figure recorded to the cent is at most this far from the exact one
_CURRENCY = re.compile(r"[A-Z]{3}")


# Rows of the statement of changes in equity. Each entry that touches an equity
# account says which row its equity postings belong to.
OPENING, PROFIT, TRANSLATION, ACQUISITION = "opening", "profit", "translation", "acquisition"


@dataclass(frozen=True)
class Entry:
    id: str
    title: str
    postings: tuple[Posting, ...]
    equity_row: str = ""  # OPENING, PROFIT, TRANSLATION or ACQUISITION; "" if it touches no equity account


@dataclass(frozen=True)
class Cause:
    label: str
    amount: Decimal | None  # GBP, positive when it explains the seller's figure being higher
    refs: tuple[str, ...]


@dataclass(frozen=True)
class Reconciliation:
    """One intercompany difference and what explains it, in GBP."""

    seller: str
    buyer: str
    what: str  # "balances" or "income and expense"
    seller_says: Decimal | None
    buyer_says: Decimal | None  # as the buyer booked it
    causes: tuple[Cause, ...]
    unexplained: Decimal | None
    note: str = ""  # what each side shows, in the invoices' own currency

    @property
    def difference(self) -> Decimal | None:
        if self.seller_says is None or self.buyer_says is None:
            return None
        return self.seller_says - self.buyer_says


@dataclass(frozen=True)
class ConsolidatedBooks:
    postings: tuple[Posting, ...]  # the translated postings, then every consolidation posting
    entries: tuple[Entry, ...]
    reconciliations: tuple[Reconciliation, ...]
    goodwill_closing: dict[str, Decimal | None]  # subsidiary -> goodwill in GBP at the closing rate


@dataclass(frozen=True)
class Invoice:
    entity: str
    counterparty: str
    doc_ref: str
    doc_date: date
    doc_currency: str
    doc_amount: Decimal
    booked_currency: str
    booked_amount: Decimal
    ref: SourceRef


def consolidate(
    inputs: LoadedInputs,
    books: NormalisedBooks,
    mapped: MappedBooks,
    ledger: Ledger,
    translated: TranslatedBooks,
    settings: Settings,
    log: IssueLog,
) -> ConsolidatedBooks:
    c = _Consolidator(inputs, books, mapped, ledger, translated, settings, log)
    c.intercompany()
    c.investments()
    c.goodwill_and_nci()
    c.opening_equity()
    c.subledgers()
    c.final_checks()
    return ConsolidatedBooks(tuple(c.postings), tuple(c.entries), tuple(c.reconciliations), dict(c.goodwill_closing))


class _Consolidator:
    def __init__(self, inputs, books, mapped, ledger, translated, settings, log) -> None:
        self.inputs: LoadedInputs = inputs
        self.books: NormalisedBooks = books
        self.chart = mapped.chart
        self.ledger: Ledger = ledger
        self.t: TranslatedBooks = translated
        self.rates = translated.rates
        self.settings: Settings = settings
        self.log: IssueLog = log
        self.entities = {e.id: e for e in inputs.entities}
        (self.parent,) = [e for e in inputs.entities if e.is_parent]
        self.gbp = settings.presentation_currency
        self.postings: list[Posting] = list(translated.postings)
        self.entries: list[Entry] = []
        self.reconciliations: list[Reconciliation] = []
        self.goodwill: dict[str, tuple[Decimal, Decimal | None, tuple[str, ...]]] = {}
        self.goodwill_closing: dict[str, Decimal | None] = {}
        self.account = settings.account
        self.fx = settings.account("fx_differences")

    # --- intercompany (policy 5) -------------------------------------------------

    def intercompany(self) -> None:
        stops = self.log.stop_count()
        invoices = self._read_invoices()
        failed = self.log.stop_count() - stops
        self.log.gate(
            stage=STAGE,
            name="intercompany_read",
            passed=failed == 0,
            detail=f"{len(invoices)} invoices read" if failed == 0 else f"{failed} problem(s) in {self.settings.intercompany_file}",
        )
        stops = self.log.stop_count()
        details, not_checked = [], []
        for a, b in sorted({tuple(sorted((i.entity, i.counterparty))) for i in invoices}):
            detail, unchecked = self._intercompany_pair(a, b, [i for i in invoices if {i.entity, i.counterparty} == {a, b}])
            if detail:
                details.append(detail)
            not_checked += unchecked
        failed = self.log.stop_count() - stops
        self.log.gate(
            stage=STAGE,
            name="intercompany_reconciled",
            passed=failed == 0,
            detail="; ".join(details) or "no intercompany invoices" if failed == 0 else f"{failed} problem(s)",
            not_checked=not_checked,
        )

    def _read_invoices(self) -> list[Invoice]:
        invoices: list[Invoice] = []
        seen: dict[tuple[str, str], SourceRef] = {}
        for row in self.inputs.intercompany_rows:
            problems: list[str] = []
            entity = self.entities.get(row.get("reporting_entity").strip())
            counterparty = self.entities.get(row.get("counterparty").strip())
            if entity is None or counterparty is None or entity is counterparty:
                problems.append("reporting_entity and counterparty must be two different entities from entities.csv")
            doc_currency, booked_currency = row.get("doc_currency").strip(), row.get("booked_currency").strip()
            if not (_CURRENCY.fullmatch(doc_currency) and _CURRENCY.fullmatch(booked_currency)):
                problems.append("currencies must be 3-letter codes")
            elif entity is not None and booked_currency != entity.currency:
                problems.append(f"booked_currency {booked_currency} is not {entity.id}'s currency {entity.currency}")
            amounts = []
            for column in ("doc_amount", "booked_amount"):
                try:
                    amount = parse_amount(row.get(column))
                    if amount == ZERO:
                        problems.append(f"{column} is zero")
                    amounts.append(amount)
                except ValueError:
                    problems.append(f"{column} {row.get(column)!r} is not a plain number")
            if len(amounts) == 2 and doc_currency == booked_currency and amounts[0] != amounts[1]:
                problems.append("the same currency is booked at a different amount")
            try:
                doc_date = date.fromisoformat(row.get("doc_date").strip())
                if not self.settings.fy_start <= doc_date <= self.settings.fy_end:
                    problems.append(f"doc_date {doc_date} is outside the financial year")
            except ValueError:
                doc_date = None
                problems.append(f"doc_date {row.get('doc_date')!r} is not a date")
            doc_ref = row.get("doc_ref").strip()
            if not doc_ref:
                problems.append("doc_ref is empty")
            elif entity is not None and (entity.id, doc_ref) in seen:
                problems.append(f"{entity.id} lists {doc_ref} twice (also line {seen[(entity.id, doc_ref)].line})")
            if problems:
                for problem in problems:
                    self.log.stop_issue(stage=STAGE, category="bad_intercompany_row", message=f"{row.ref.file} line {row.ref.line}: {problem}.", file=row.ref.file, line=row.ref.line)
                continue
            seen[(entity.id, doc_ref)] = row.ref
            invoices.append(Invoice(entity.id, counterparty.id, doc_ref, doc_date, doc_currency, amounts[0], booked_currency, amounts[1], row.ref))
        return invoices

    def _intercompany_pair(self, a: str, b: str, invoices: list[Invoice]) -> tuple[str, list[str]]:
        """Eliminate one pair's intercompany items. Returns the gate detail, and
        what could not be checked because a difference is null."""
        receivable, payable = self.account("intercompany_receivable"), self.account("intercompany_payable")
        income, expense = self.account("intercompany_income"), self.account("intercompany_expense")

        def own(entity: str) -> list[Invoice]:
            return [i for i in invoices if i.entity == entity]

        def booked(entity: str) -> Decimal:
            return sum((i.booked_amount for i in own(entity)), ZERO)

        def books_local(entity: str, account: str) -> Decimal:
            return sum((m.line.amount for m in self.ledger.lines if m.line.entity == entity and m.group_account == account), ZERO)

        # Who sold to whom: the side whose invoices add up to its intercompany
        # income, and the side whose invoices add up to its intercompany expense.
        sellers = [e for e in (a, b) if own(e) and -books_local(e, income) == booked(e)]
        buyers = [e for e in (a, b) if own(e) and books_local(e, expense) == booked(e)]
        if len(sellers) != 1 or len(buyers) != 1 or sellers == buyers:
            totals = "; ".join(
                f"{e}: invoices {_show(booked(e))}, income {_show(-books_local(e, income))}, expense {_show(books_local(e, expense))}"
                for e in (a, b)
            )
            self.log.stop_issue(
                stage=STAGE,
                category="intercompany_disagrees_with_books",
                message=f"{self.settings.intercompany_file} does not add up to the intercompany income and expense in the books "
                f"of {a} and {b} ({totals}), so it cannot be used to eliminate them.",
            )
            return "", []
        (seller,), (buyer,) = sellers, buyers
        sold = {i.doc_ref: i for i in own(seller)}
        bought = {i.doc_ref: i for i in own(buyer)}

        # Match invoice by invoice.
        unexplained: list[tuple[str, Invoice]] = []
        in_transit: list[Invoice] = []
        for ref in sorted(sold.keys() & bought.keys()):
            s, p = sold[ref], bought[ref]
            if (s.doc_currency, s.doc_amount) != (p.doc_currency, p.doc_amount):
                unexplained.append((f"{ref}: {seller} shows {_show(s.doc_amount)} {s.doc_currency} ({s.ref}), {buyer} shows "
                                    f"{_show(p.doc_amount)} {p.doc_currency} ({p.ref})", s))
        for ref in sorted(sold.keys() - bought.keys()):
            s = sold[ref]
            age = (self.settings.fy_end - s.doc_date).days
            if age <= self.settings.in_transit_days:
                in_transit.append(s)
            else:
                unexplained.append((f"{ref}: in {seller}'s books ({s.ref}) but not {buyer}'s, dated {s.doc_date}, "
                                    f"{age} days before the year end, so not in transit", s))
        for ref in sorted(bought.keys() - sold.keys()):
            p = bought[ref]
            unexplained.append((f"{ref}: in {buyer}'s books ({p.ref}) but not {seller}'s", p))
        for text, invoice in unexplained:
            self.log.record(
                stage=STAGE,
                category="intercompany_unexplained",
                message=f"Intercompany {seller}/{buyer}: {text}. The files do not show which side is right, so the "
                "difference it leaves is null.",
                action=Action.BLOCKED,
                refs=(f"elim/ic-balances/{seller}-{buyer}/3", f"elim/ic-pl/{seller}-{buyer}/3"),
                file=invoice.ref.file,
                line=invoice.ref.line,
                amount=invoice.doc_amount,
                currency=invoice.doc_currency,
            )
        self._check_booking_rates(own(a) + own(b))

        # Policy 5: items in transit are recorded by the buyer at the closing rate.
        for s in in_transit:
            self._record_in_transit(s, seller, buyer, expense, payable)

        tolerance = self.settings.recheck_tolerance
        blocked = bool(unexplained)

        # Balances, eliminated in full.
        rec = self._account_postings(seller, receivable)
        pay = self._account_postings(buyer, payable)
        rec_total, pay_total = _sum(rec), _sum(pay)
        gap = None if rec_total is None or pay_total is None else rec_total + pay_total
        entry_id = f"elim/ic-balances/{seller}-{buyer}"
        lines = [
            self._reverse_all(f"{entry_id}/1", rec, seller, receivable, f"policy 5: remove {seller}'s intercompany receivable from {buyer}"),
            self._reverse_all(f"{entry_id}/2", pay, buyer, payable, f"policy 5: remove {buyer}'s intercompany payable to {seller}"),
        ]
        if gap is None or blocked or abs(gap) > tolerance:
            if gap is not None and not blocked:
                self.log.record(
                    stage=STAGE,
                    category="intercompany_unexplained",
                    message=f"Intercompany {seller}/{buyer}: after the items in transit, the receivable and the payable still "
                    f"differ by {_show2(gap)} GBP and the files do not show why. The difference is null.",
                    action=Action.BLOCKED,
                    amount=gap,
                    currency=self.gbp,
                    refs=(f"{entry_id}/3",),
                )
            lines.append(self._post(f"{entry_id}/3", "elimination", GROUP, self.fx, self.gbp, None,
                                    "intercompany balances: difference the files do not explain (null)", tuple(p.id for p in rec + pay)))
        elif gap != ZERO:
            lines.append(self._post(f"{entry_id}/3", "elimination", GROUP, self.fx, self.gbp, gap,
                                    "difference below the recheck tolerance, left by working at 34 significant digits",
                                    tuple(p.id for p in rec + pay)))
        self._add_entry(entry_id, f"Eliminate intercompany balances {seller}/{buyer}", lines)

        # Income and expense, eliminated in full; what remains is an exchange difference (policy 5).
        inc = self._account_postings(seller, income)
        exp = self._account_postings(buyer, expense)
        inc_total, exp_total = _sum(inc), _sum(exp)
        remainder = None if blocked or inc_total is None or exp_total is None else inc_total + exp_total
        entry_id = f"elim/ic-pl/{seller}-{buyer}"
        lines = [
            self._reverse_all(f"{entry_id}/1", inc, seller, income, f"policy 5: remove {seller}'s intercompany income from {buyer}"),
            self._reverse_all(f"{entry_id}/2", exp, buyer, expense, f"policy 5: remove {buyer}'s intercompany expense to {seller}"),
            self._post(
                f"{entry_id}/3", "elimination", GROUP, self.fx, self.gbp, remainder,
                "policy 5: the exchange difference left after eliminating intercompany income (translated at the seller's "
                "average rate) and expense (at the buyer's own booking rates)" if remainder is not None
                else "the difference left after eliminating intercompany income and expense: not explained by the files (null)",
                tuple(p.id for p in inc + exp) + tuple(str(i.ref) for i in own(a) + own(b)),
            ),
        ]
        self._add_entry(entry_id, f"Eliminate intercompany income and expense {seller}/{buyer}", lines)

        # What explains each difference, for control figure intercompany_difference.
        transit_pay = [p for p in pay if p.kind == "in_transit"]
        transit_exp = [p for p in exp if p.kind == "in_transit"]
        revalued = [p for p in pay if p.kind == "revaluation"] + [p for p in rec if p.kind == "revaluation"]
        booked_pay = [p for p in pay if p.kind in ("tb", "journal")]
        booked_exp = [p for p in exp if p.kind in ("tb", "journal")]
        transit_refs = tuple(str(s.ref) for s in in_transit)
        causes = [
            Cause(f"in transit at the year end, recorded for {buyer} at the closing rate (policy 5)", _neg(_sum(transit_pay)),
                  transit_refs + tuple(p.id for p in transit_pay)),
            Cause(f"{buyer}'s foreign-currency payable retranslated at the closing rate (policy 3)",
                  _neg(_sum([p for p in revalued if p.entity == buyer])), tuple(p.id for p in revalued)),
        ]
        seller_says, buyer_says = rec_total, _neg(_sum(booked_pay))
        explained = _sum([ZERO] + [x.amount for x in causes])
        diff = None if seller_says is None or buyer_says is None else seller_says - buyer_says
        left = None if diff is None or explained is None else diff - explained
        currencies = {i.doc_currency for i in invoices}
        note = ""
        if len(currencies) == 1:
            (cur,) = currencies
            note = (f"{seller}'s invoices to {buyer} total {_show(sum((i.doc_amount for i in own(seller)), ZERO))} {cur}; "
                    f"{buyer} recorded {_show(sum((i.doc_amount for i in own(buyer)), ZERO))} {cur}")
        self.reconciliations.append(Reconciliation(seller, buyer, "balances", seller_says, buyer_says, tuple(causes), left, note))
        pl_causes = [
            Cause(f"in transit at the year end, recorded for {buyer} at the closing rate (policy 5)", _sum(transit_exp),
                  transit_refs + tuple(p.id for p in transit_exp)),
            Cause("exchange difference: income at the seller's average rate, expense at the buyer's booking rates (policy 5, to 7300)",
                  _neg(remainder), (f"{entry_id}/3",)),
        ]
        seller_pl, buyer_pl = _neg(inc_total), _sum(booked_exp)
        explained = _sum([ZERO] + [x.amount for x in pl_causes])
        diff = None if seller_pl is None or buyer_pl is None else seller_pl - buyer_pl
        left = None if diff is None or explained is None else diff - explained
        self.reconciliations.append(Reconciliation(seller, buyer, "income and expense", seller_pl, buyer_pl, tuple(pl_causes), left, note))

        matched = len(sold.keys() & bought.keys())
        # A null difference means the elimination could not be checked: say so.
        unchecked = []
        if gap is None or blocked:
            unchecked.append(f"{seller}/{buyer} intercompany balances")
        if remainder is None:
            unchecked.append(f"{seller}/{buyer} intercompany income and expense")
        detail = (
            f"{seller}/{buyer}: {matched} invoices matched, {len(in_transit)} in transit"
            + (f" ({', '.join(s.doc_ref for s in in_transit)})" if in_transit else "")
            + (f", {len(unexplained)} unexplained (null)" if unexplained else "")
        )
        if unchecked:
            detail += "; the difference left after eliminating " + " and ".join(
                u.removeprefix(f"{seller}/{buyer} intercompany ") for u in unchecked) + " is null, so not checked (see issues.json)"
        else:
            detail += ", balances and income/expense eliminated"
        return detail, unchecked

    def _check_booking_rates(self, invoices: list[Invoice]) -> None:
        """Flag a booking rate outside every rate fx_rates.csv gives for that pair.

        The file has no daily rates, so a rate inside the range cannot be
        checked either; one outside it is at least unusual. Nothing is changed.
        The test is done on the booked amount, which was rounded to the cent:
        a booking at exactly a rate in the file can imply a rate a hair outside
        the range (10,160.00 USD at 1.2530 is 8,108.54 GBP, which implies
        1.25299992...), and that is not unusual.
        """
        for i in invoices:
            if i.booked_currency == i.doc_currency or i.booked_currency != self.gbp:
                continue
            given = [r for r in self.rates.rows if (r.base, r.quote) == (self.gbp, i.doc_currency)]
            if not given:
                continue
            implied = i.doc_amount / i.booked_amount
            low, high = min(r.rate for r in given), max(r.rate for r in given)
            half_cent = Decimal("0.005")
            if i.doc_amount / high - half_cent <= i.booked_amount <= i.doc_amount / low + half_cent:
                continue
            on_the_day = [r for r in given if r.start == r.end == i.doc_date]
            day_note = (f"the file's {on_the_day[0].type_name} rate for {i.doc_date} is {on_the_day[0].rate} "
                        f"({on_the_day[0].ref}), and the booking does not match it" if on_the_day
                        else f"the file has no rate for {i.doc_date}, so the booking cannot be checked")
            self.log.record(
                stage=STAGE,
                category="unusual_booking_rate",
                message=(
                    f"{i.ref}: {i.entity} booked {i.doc_ref} ({_show(i.doc_amount)} {i.doc_currency}, dated {i.doc_date}) at "
                    f"{_show(i.booked_amount)} {i.booked_currency}, an implied rate of {implied.quantize(Decimal('0.0001'))} "
                    f"{i.doc_currency} per {self.gbp}. Every {self.gbp}/{i.doc_currency} rate in {self.settings.rates_file} lies "
                    f"between {low} and {high}, and {day_note}. "
                    f"It is kept as booked. Its effect is inside the exchange difference left when intercompany income and "
                    f"expense are eliminated (posted to {self.fx}, policy 5)."
                ),
                action=Action.FLAGGED,
                file=i.ref.file,
                line=i.ref.line,
                amount=i.booked_amount,
                currency=i.booked_currency,
            )

    def _record_in_transit(self, s: Invoice, seller: str, buyer: str, expense: str, payable: str) -> None:
        buyer_entity = self.entities[buyer]
        quote = self.rates.closing(s.doc_currency)
        entry_id = f"intransit/{s.doc_ref}"
        if buyer_entity.currency != self.gbp and buyer_entity.currency != s.doc_currency:
            self.log.stop_issue(stage=STAGE, category="consolidation_not_supported",
                                message=f"{s.ref}: an item in transit in {s.doc_currency} for a {buyer_entity.currency} buyer is not handled by this version.")
            return
        if quote is None:
            local = s.doc_amount if buyer_entity.currency == s.doc_currency else None
            amount_gbp = None
            why = self.rates.why_missing(s.doc_currency, "closing", self.settings.fy_end, self.settings.fy_end)
        else:
            amount_gbp = s.doc_amount / quote.value
            local = s.doc_amount if buyer_entity.currency == s.doc_currency else amount_gbp
            why = ""
        rule = (f"policy 5: {s.doc_ref} in transit at the year end, recorded by {buyer} at the closing rate"
                + (f" {quote.value} [{quote.how}]" if quote else f": no rate ({why})"))
        common = dict(kind="in_transit", entity=buyer, currency=buyer_entity.currency, derived_from=(str(s.ref),),
                      rate=quote.value if quote else None, rate_ref=quote.ref_text if quote else None)
        lines = [
            Posting(id=f"{entry_id}/1", group_account=expense, amount_local=local, amount_gbp=amount_gbp, rule=rule, **common),
            Posting(id=f"{entry_id}/2", group_account=payable, amount_local=None if local is None else -local,
                    amount_gbp=None if amount_gbp is None else -amount_gbp, rule=rule, **common),
        ]
        self._add_entry(entry_id, f"Record {s.doc_ref} for {buyer} (in transit)", lines)
        self.log.record(
            stage=STAGE,
            category="intercompany_in_transit",
            message=(
                f"{s.doc_ref} ({s.ref}): {seller} booked {_show(s.doc_amount)} {s.doc_currency} on {s.doc_date}; {buyer} has no "
                f"record of it. Dated "
                + ("on the year end itself" if s.doc_date == self.settings.fy_end
                   else f"{(self.settings.fy_end - s.doc_date).days} days before the year end")
                + f" (at most {self.settings.in_transit_days} days allowed), it is treated as in transit (policy 5) and recorded for {buyer} at "
                + (f"the closing rate {quote.value}: {_show2(amount_gbp)} GBP, Dr {expense} / Cr {payable}. "
                   if quote else f"the closing rate, which is missing ({why}): null. ")
                + "Assumed: the invoice is late, not disputed. This explains why the two books disagree by "
                f"{_show(s.doc_amount)} {s.doc_currency}."
            ),
            action=Action.ASSUMED,
            file=s.ref.file,
            line=s.ref.line,
            amount=s.doc_amount,
            currency=s.doc_currency,
            refs=(f"{entry_id}/1", f"{entry_id}/2"),
        )

    # --- investments (policy 4) ----------------------------------------------------

    def investments(self) -> None:
        stops = self.log.stop_count()
        details, not_checked = [], []
        for sub_id, account in self.settings.investments:
            sub = self.entities.get(sub_id)
            if sub is None or sub.is_parent:
                self.log.stop_issue(stage=STAGE, category="settings_investment_unknown", message=f"settings [investments] names {sub_id}, which is not a subsidiary in entities.csv.")
                continue
            invested = [p for p in self.postings if p.entity == self.parent.id and p.group_account == account and p.kind in ("tb", "journal")]
            if not invested:
                self.log.stop_issue(stage=STAGE, category="investment_missing", message=f"{self.parent.id} has no balance on {account}, its investment in {sub_id}.")
                continue
            if sub_id in self.books.acquired_in_year:
                details.append(self._acquired_in_year(sub, invested, self.books.acquired_in_year[sub_id], not_checked))
            else:
                details.append(self._held_at_start(sub, invested, not_checked))
        failed = self.log.stop_count() - stops
        self.log.gate(
            stage=STAGE,
            name="investments_eliminated",
            passed=failed == 0,
            detail="; ".join(details) if failed == 0 else f"{failed} problem(s)",
            not_checked=not_checked,
        )

    def _held_at_start(self, sub: Entity, invested: list[Posting], not_checked: list[str]) -> str:
        capital_code = self.account("share_capital")
        capital = [p for p in self.postings if p.entity == sub.id and p.group_account == capital_code and p.kind == "tb"]
        cost, capital_total = _sum(invested), _sum(capital)
        entry_id = f"elim/investment/{sub.id}"
        lines = [
            self._reverse_all(f"{entry_id}/1", capital, sub.id, capital_code, f"policy 4: remove {sub.id}'s share capital, owned by {self.parent.id} since {sub.acquisition_date}"),
            self._reverse_all(f"{entry_id}/2", invested, self.parent.id, invested[0].group_account, f"policy 4: remove {self.parent.id}'s investment in {sub.id}"),
        ]
        gap = None if cost is None or capital_total is None else cost + capital_total
        if gap is None or gap != ZERO:
            # Goodwill and pre-acquisition reserves would need figures from
            # the acquisition date that the inputs do not hold.
            lines.append(self._post(f"{entry_id}/3", "elimination", sub.id, self.account("goodwill"), self.gbp, None,
                                    f"goodwill on {sub.id}: unknown (null)", tuple(p.id for p in capital + invested)))
            self.log.record(
                stage=STAGE,
                category="goodwill_unknown",
                message=f"Goodwill on {sub.id} cannot be worked out: "
                + ("the investment's GBP cost is unknown (see the issue on its missing rate)" if cost is None
                   else f"the investment ({_show2(cost)} GBP) differs from {sub.id}'s share capital by {_show2(gap)} GBP, "
                        f"and splitting that into goodwill and pre-acquisition reserves needs {sub.id}'s balance sheet at "
                        f"{sub.acquisition_date}, which is not in the inputs")
                + ". It is null.",
                action=Action.BLOCKED,
                amount=gap,
                currency=self.gbp,
                refs=tuple(p.id for p in invested) + (f"{entry_id}/3",),
            )
            self._add_entry(entry_id, f"Eliminate the investment in {sub.id}", lines, OPENING)
            if gap is None:
                not_checked.append(f"{sub.id} investment against its share capital")
                return f"{sub.id}: investment against share capital not checked, an amount is null (goodwill null)"
            return f"{sub.id}: goodwill unknown (null)"
        self._add_entry(entry_id, f"Eliminate the investment in {sub.id}", lines, OPENING)
        return f"{sub.id}: investment {_show2(cost)} against share capital, no goodwill"

    def _acquired_in_year(self, sub: Entity, invested: list[Posting], note: AcquisitionNote, not_checked: list[str]) -> str:
        bought = [
            p for p in self.postings
            if p.entity == sub.id and p.kind in ("tb", "journal")
            and (self.chart[p.group_account].type == "Equity" or p.pre_acquisition)
        ]
        net_assets_local = -sum((p.amount_local for p in bought), ZERO)
        if net_assets_local != note.net_assets.value:
            self.log.stop_issue(stage=STAGE, category="acquisition_note_disagrees",
                                message=f"{sub.id}'s equity and pre-acquisition results add up to {_show(net_assets_local)} {sub.currency}, "
                                f"but {note.net_assets.ref} says net assets at completion were {_show(note.net_assets.value)}.")
            return f"{sub.id}: net assets disagree"
        if note.consideration_currency != sub.currency or note.interest_pct.value != sub.ownership_pct:
            self.log.stop_issue(stage=STAGE, category="acquisition_note_disagrees",
                                message=f"{note.consideration.ref}: the consideration must be in {sub.currency} and the interest must "
                                f"equal entities.csv's {sub.ownership_pct}% for this version.")
            return f"{sub.id}: acquisition note not supported"
        share = sub.ownership_pct / 100
        net_assets_gbp = _neg(_sum(bought))
        goodwill_local = _tidy(note.consideration.value - share * net_assets_local)
        spot = self.rates.spot(sub.currency, sub.acquisition_date)
        parent_spot = self.rates.spot(self.parent.currency, sub.acquisition_date)
        goodwill_gbp = goodwill_local / spot.value if spot else None
        cost_local, cost_gbp = sum((p.amount_local for p in invested), ZERO), _sum(invested)
        note_refs = (str(note.consideration.ref), str(note.interest_pct.ref), str(note.net_assets.ref))

        entry_id = f"elim/investment/{sub.id}"
        lines = [
            self._post(f"{entry_id}/{n}", "elimination", sub.id, p.group_account, p.currency, _neg(p.amount_gbp),
                       f"policy 4: remove {sub.id}'s {'result before' if p.pre_acquisition else 'equity at'} "
                       f"{sub.acquisition_date}: part of the net assets bought",
                       (p.id,), amount_local=-p.amount_local, rate=p.rate, rate_ref=p.rate_ref, pre_acquisition=p.pre_acquisition)
            for n, p in enumerate(bought, start=1)
        ]
        n = len(lines)
        lines.append(self._post(
            f"{entry_id}/{n + 1}", "elimination", self.parent.id, invested[0].group_account, self.parent.currency, _neg(cost_gbp),
            f"policy 4: remove {self.parent.id}'s investment in {sub.id} (cost {_show(cost_local)} {self.parent.currency})",
            tuple(p.id for p in invested), amount_local=-cost_local, rate=invested[0].rate, rate_ref=invested[0].rate_ref))
        nci_local = _tidy((1 - share) * net_assets_local)
        lines.append(self._post(
            f"{entry_id}/{n + 2}", "elimination", sub.id, self.account("non_controlling_interest"), sub.currency,
            None if net_assets_gbp is None else -(1 - share) * net_assets_gbp,
            f"policy 4: non-controlling interest at acquisition, its {_show(100 - sub.ownership_pct)}% share of net assets "
            f"{_show(net_assets_local)} {sub.currency}",
            tuple(p.id for p in bought) + (str(note.net_assets.ref),), amount_local=-nci_local,
            rate=spot.value if spot else None, rate_ref=spot.ref_text if spot else None))
        lines.append(self._post(
            f"{entry_id}/{n + 3}", "elimination", sub.id, self.account("goodwill"), sub.currency, goodwill_gbp,
            f"policy 4: goodwill = consideration {_show(note.consideration.value)} {sub.currency} less "
            f"{_show(sub.ownership_pct)}% of net assets {_show(net_assets_local)} = {_show(goodwill_local)} {sub.currency}, "
            f"held in {sub.currency}, at the spot rate on {sub.acquisition_date}",
            note_refs, amount_local=goodwill_local, rate=spot.value if spot else None, rate_ref=spot.ref_text if spot else None))

        if spot is None:
            # Every null this causes is named here, so no null is left without a reason.
            why = self.rates.why_missing(sub.currency, "spot", sub.acquisition_date, sub.acquisition_date)
            null_ids = [p.id for p in lines if p.amount_gbp is None] + [f"{entry_id}/{n + 4}"]
            self.log.record(
                stage=STAGE,
                category="acquisition_rate_missing",
                message=(f"{sub.id} was bought on {sub.acquisition_date}. Goodwill of {_show2(goodwill_local)} {sub.currency} "
                         f"(policy 4) needs the {sub.currency} spot rate on that day, but {why}. Goodwill at acquisition and the "
                         "check of the investment against the acquisition note are null, and so is every total that needs them."),
                action=Action.BLOCKED,
                amount=goodwill_local,
                currency=sub.currency,
                refs=tuple(null_ids),
            )

        # The parent recorded the consideration in its own currency, rounded
        # to the cent; check that, and post what the rounding leaves.
        known = [p.amount_gbp for p in lines]
        residual = None if any(x is None for x in known) else -sum(known, ZERO)
        exact_cost = note.consideration.value * parent_spot.value / spot.value if spot and parent_spot else None
        agrees = exact_cost is not None and abs(cost_local - exact_cost) <= HALF_CENT
        if not agrees or residual is None:
            if exact_cost is None:
                # A rate is missing (its issue is recorded above), so the check cannot be made.
                not_checked.append(f"{sub.id} investment against the acquisition note")
                outcome = "investment against the acquisition note not checked, a rate is missing (null difference)"
            elif agrees:
                # The investment agrees with the note, but a GBP amount in the entry is null.
                outcome = "investment agrees with the note; the rounding difference is null"
                self.log.record(
                    stage=STAGE,
                    category="investment_rounding_unknown",
                    message=f"{self.parent.id}'s investment in {sub.id} agrees with {note.consideration.ref}, but a GBP amount "
                    "in the acquisition entry is null, so the rounding difference is null too.",
                    action=Action.BLOCKED,
                    refs=(f"{entry_id}/{n + 4}",),
                )
            else:
                outcome = "investment does not agree with the note (null difference)"
                self.log.record(
                    stage=STAGE,
                    category="investment_disagrees_with_note",
                    message=f"{self.parent.id} carries its investment in {sub.id} at {_show(cost_local)} {self.parent.currency}, but "
                    f"the consideration in {note.consideration.ref} at the spot rate is {exact_cost} {self.parent.currency}. The "
                    "files do not show which is right, so the difference is null.",
                    action=Action.BLOCKED,
                    amount=cost_local - exact_cost,
                    currency=self.parent.currency,
                    refs=tuple(p.id for p in invested) + (f"{entry_id}/{n + 4}",),
                )
            lines.append(self._post(f"{entry_id}/{n + 4}", "elimination", GROUP, self.fx, self.gbp, None,
                                    "difference between the investment and the acquisition note: unknown (null)",
                                    tuple(p.id for p in invested) + note_refs))
            self._add_entry(entry_id, f"Eliminate the investment in {sub.id} at acquisition", lines, ACQUISITION)
            self.goodwill[sub.id] = (goodwill_local, goodwill_gbp, note_refs + (f"{entry_id}/{n + 3}",))
            return f"{sub.id}: {outcome}"
        if residual != ZERO:
            lines.append(self._post(
                f"{entry_id}/{n + 4}", "elimination", GROUP, self.fx, self.gbp, residual,
                f"{self.parent.id} recorded the consideration as {_show(cost_local)} {self.parent.currency}, rounded to the cent "
                f"(exact: {exact_cost.quantize(Decimal('0.000001'))}); this is the GBP difference that rounding leaves",
                tuple(p.id for p in invested) + note_refs))
        self._add_entry(entry_id, f"Eliminate the investment in {sub.id} at acquisition", lines, ACQUISITION)
        self.goodwill[sub.id] = (goodwill_local, goodwill_gbp, note_refs + (f"{entry_id}/{n + 3}",))
        return (f"{sub.id}: net assets {_show2(net_assets_local)} {sub.currency} removed against cost {_show2(cost_gbp)}; "
                f"goodwill {_show2(goodwill_local)} {sub.currency}, NCI {_show2(nci_local)} {sub.currency}")

    # --- goodwill at the closing rate, and the non-controlling interest -------------

    def goodwill_and_nci(self) -> None:
        stops = self.log.stop_count()
        details, not_checked = [], []
        reserve, nci_account = self.account("translation_reserve"), self.account("non_controlling_interest")
        for sub_id, (local, at_acquisition, refs) in sorted(self.goodwill.items()):
            sub = self.entities[sub_id]
            closing = self.rates.closing(sub.currency)
            at_closing = local / closing.value if closing else None
            self.goodwill_closing[sub_id] = at_closing
            change = None if at_closing is None or at_acquisition is None else at_closing - at_acquisition
            rule = (f"policy 4: goodwill of {_show(local)} {sub.currency} retranslated at the closing rate"
                    + (f" {closing.value} [{closing.how}]" if closing else ": rate missing (null)")
                    + "; the change goes to the translation reserve (policy 2). All of it belongs to the owners: "
                    "the non-controlling interest is measured at its share of net assets, so it has no goodwill")
            entry_id = f"goodwill/{sub_id}"
            common = dict(rate=closing.value if closing else None, rate_ref=closing.ref_text if closing else None)
            self._add_entry(entry_id, f"Retranslate goodwill on {sub_id}", equity_row=TRANSLATION, postings=[
                self._post(f"{entry_id}/1", "goodwill", sub_id, self.account("goodwill"), self.gbp, change, rule, refs, **common),
                self._post(f"{entry_id}/2", "goodwill", sub_id, reserve, self.gbp, _neg(change), rule, refs, **common),
            ])
            if closing is None:
                why = self.rates.why_missing(sub.currency, "closing", self.settings.fy_end, self.settings.fy_end)
                self.log.record(
                    stage=STAGE,
                    category="closing_rate_missing",
                    message=(f"Goodwill on {sub_id} is {_show2(local)} {sub.currency} (policy 4: held in {sub.currency}), but it cannot "
                             f"be retranslated at the closing rate: {why}. Goodwill at the year end and its exchange difference are "
                             "null, and so is every total that needs them."),
                    action=Action.BLOCKED,
                    amount=local,
                    currency=sub.currency,
                    refs=(f"{entry_id}/1", f"{entry_id}/2"),
                )
            details.append(f"goodwill {sub_id} {_show2(at_closing) if at_closing is not None else 'null'} at closing")
            if at_closing is None:
                not_checked.append(f"{sub_id} goodwill at closing")

        for sub in self.inputs.entities:
            if sub.is_parent or sub.ownership_pct >= 100:
                continue
            outside = (100 - sub.ownership_pct) / 100
            results = [
                p for p in self.postings
                if p.entity == sub.id and p.kind in ("tb", "journal") and self.chart[p.group_account].statement == "PL" and not p.pre_acquisition
            ]
            profit = _neg(_sum(results))
            share = None if profit is None else outside * profit
            entry_id = f"nci/{sub.id}/profit"
            rule = (f"the non-controlling interest's {_show(100 - sub.ownership_pct)}% share of {sub.id}'s profit since acquisition"
                    + (f" ({_show2(profit)} GBP)" if profit is not None else " (unknown: null)")
                    + ", moved from retained earnings to the non-controlling interest")
            self._add_entry(entry_id, f"Non-controlling interest in {sub.id}'s profit", equity_row=PROFIT, postings=[
                self._post(f"{entry_id}/1", "nci", sub.id, self.account("retained_earnings"), self.gbp, share, rule, tuple(p.id for p in results)),
                self._post(f"{entry_id}/2", "nci", sub.id, nci_account, self.gbp, _neg(share), rule, tuple(p.id for p in results)),
            ])
            difference = self.t.differences.get(sub.id)
            td_id = f"translation/{sub.id}"
            assumption = f"A-NCI-TD-{sub.id}"
            if difference is None:
                td_share = None
                why = f"{sub.id}'s translation difference is unknown (see issues.json)"
            elif not self.settings.nci_shares_translation_difference:
                td_share = None
                why = "the setting nci_shares_translation_difference is off, and the policies do not say how to split it"
            else:
                td_share = outside * difference
                why = ""
            entry_id = f"nci/{sub.id}/translation"
            rule = (f"the non-controlling interest's {_show(100 - sub.ownership_pct)}% share of {sub.id}'s translation difference"
                    + (f" ({assumption})" if td_share is not None else f": unknown (null), {why}"))
            self._add_entry(entry_id, f"Non-controlling interest in {sub.id}'s translation difference", equity_row=TRANSLATION, postings=[
                self._post(f"{entry_id}/1", "nci", sub.id, reserve, self.gbp, _neg(td_share), rule, (td_id,)),
                self._post(f"{entry_id}/2", "nci", sub.id, nci_account, self.gbp, td_share, rule, (td_id,)),
            ])
            if td_share is not None:
                self.log.record(
                    stage=STAGE,
                    category="nci_share_of_translation",
                    message=(
                        f"Working assumption, not confirmed (emailed question 1; no answer on the accounting yet): the non-controlling interest takes {_show(100 - sub.ownership_pct)}% of "
                        f"{sub.id}'s translation difference: {_show2(abs(td_share))} GBP of a {_show2(abs(difference))} GBP "
                        f"{'loss' if difference > 0 else 'gain'} ({assumption}). To turn this off, set "
                        "nci_shares_translation_difference = false in settings; the figures that depend on it then become null."
                    ),
                    action=Action.ASSUMED,
                    file=sub.ref.file,  # where the ownership share comes from
                    line=sub.ref.line,
                    amount=td_share,
                    currency=self.gbp,
                    refs=(td_id, f"{entry_id}/1", f"{entry_id}/2"),
                )
            else:
                self.log.record(
                    stage=STAGE,
                    category="nci_share_of_translation_unknown",
                    message=f"The non-controlling interest's share of {sub.id}'s translation difference is null: {why}. "
                    "The translation reserve and the non-controlling interest are therefore null too.",
                    action=Action.BLOCKED,
                    refs=(td_id, f"{entry_id}/1", f"{entry_id}/2"),
                )
            details.append(f"NCI {sub.id}: profit share {_show2(share) if share is not None else 'null'}, "
                           f"translation share {_show2(td_share) if td_share is not None else 'null'}")
            if share is None:
                not_checked.append(f"{sub.id} non-controlling interest's share of profit")
            if td_share is None:
                not_checked.append(f"{sub.id} non-controlling interest's share of the translation difference")
        failed = self.log.stop_count() - stops
        self.log.gate(stage=STAGE, name="goodwill_and_nci", passed=failed == 0, detail="; ".join(details) or "nothing to do",
                      not_checked=not_checked)

    # --- opening equity ----------------------------------------------------------

    def opening_equity(self) -> None:
        stops = self.log.stop_count()
        prior = self.t.prior_year
        reserve = self.account("translation_reserve")
        if reserve in prior and prior[reserve].amount != ZERO:
            row = prior[reserve]
            rule = (f"opening translation reserve {_show(row.amount)} ({row.ref}): last year's exchange differences, carried "
                    "inside the parent's opening equity until now, shown in the translation reserve as last year's report does")
            entry_id = "reclass/opening-translation-reserve"
            self._add_entry(entry_id, "Show the opening translation reserve", equity_row=OPENING, postings=[
                self._post(f"{entry_id}/1", "reclass", GROUP, self.account("retained_earnings"), self.gbp, row.amount, rule, (str(row.ref),)),
                self._post(f"{entry_id}/2", "reclass", GROUP, reserve, self.gbp, -row.amount, rule, (str(row.ref),)),
            ])

        # Opening group equity: the parent and the subsidiaries held at the start,
        # with their investment eliminations, plus the reclass above.
        held = {self.parent.id} | {e.id for e in self.inputs.entities if not e.is_parent and e.acquisition_date < self.settings.fy_start}
        held_entries = {f"elim/investment/{e}/" for e in held}
        opening: dict[str, Decimal | None] = defaultdict(lambda: ZERO)
        for p in self.postings:
            if self.chart[p.group_account].type != "Equity":
                continue
            counted = (
                (p.kind == "tb" and p.entity in held)
                or p.kind == "reclass"
                or (p.kind == "elimination" and any(p.id.startswith(prefix) for prefix in held_entries))
            )
            if counted:
                opening[p.group_account] = None if p.amount_gbp is None or opening[p.group_account] is None else opening[p.group_account] + p.amount_gbp
        unknown = sorted(code for code, amount in opening.items() if amount is None)
        if unknown:
            detail = f"cannot be checked: opening equity on {', '.join(unknown)} is null (see issues.json)"
        else:
            checked = []
            for code in sorted(set(opening) | set(prior)):
                ours = -opening.get(code, ZERO)
                theirs = prior[code].amount if code in prior else ZERO
                if _round(ours) != theirs:
                    self.log.stop_issue(
                        stage=STAGE,
                        category="opening_equity_mismatch",
                        message=f"Opening group equity on {code} is {_show2(ours)} GBP, but {prior[code].ref if code in prior else self.settings.prior_year_file} "
                        f"says {_show(theirs)}. Last year's closing figures must be this year's opening figures.",
                        amount=ours - theirs,
                        currency=self.gbp,
                    )
                checked.append(f"{code} {_show(theirs)}")
            detail = "matches " + self.settings.prior_year_file + ": " + ", ".join(checked)
        failed = self.log.stop_count() - stops
        self.log.gate(stage=STAGE, name="opening_equity_matches_prior_year", passed=failed == 0,
                      detail=detail if failed == 0 else f"{failed} account(s) differ",
                      not_checked=[f"opening equity {code}" for code in unknown])

    # --- subledgers ----------------------------------------------------------------

    def subledgers(self) -> None:
        stops = self.log.stop_count()
        ledgers = dict(self.settings.subledger_accounts)
        found: list[tuple[SourceRow, Entity, str, str, Decimal, Decimal, list]] = []
        for row in self.inputs.subledger_rows:
            entity = self.entities.get(row.get("entity_id").strip())
            name = row.get("ledger").strip()
            problem = None
            if entity is None:
                problem = f"entity_id {row.get('entity_id')!r} is not in entities.csv"
            elif name not in ledgers:
                problem = f"ledger {name!r} is not listed in settings [consolidation.subledger_accounts]"
            elif row.get("currency").strip() != entity.currency:
                problem = f"currency {row.get('currency')!r} is not {entity.id}'s currency {entity.currency}"
            elif row.get("as_of").strip() != str(self.settings.fy_end):
                problem = f"as_of must be the year end {self.settings.fy_end}"
            try:
                control = parse_amount(row.get("control_total"))
            except ValueError:
                problem = problem or f"control_total {row.get('control_total')!r} is not a plain number"
            if problem:
                self.log.stop_issue(stage=STAGE, category="bad_subledger_row", message=f"{row.ref.file} line {row.ref.line}: {problem}.", file=row.ref.file, line=row.ref.line)
                continue
            code = ledgers[name]
            sign = Decimal(1) if self.chart[code].normal_balance == "Debit" else Decimal(-1)
            lines = [m for m in self.ledger.lines if m.kind == "tb" and m.line.entity == entity.id and m.group_account == code]
            in_books = sign * sum((m.line.amount for m in lines), ZERO)
            found.append((row, entity, name, code, in_books, control, lines))
        differ = [f for f in found if f[4] != f[5]]
        for row, entity, name, code, in_books, control, lines in differ:
            gap = in_books - control
            journals = [m for m in self.ledger.lines if m.kind == "journal" and m.line.entity == entity.id and m.group_account == code]
            same_size = [f[2] for f in differ if f[1] is entity and f[2] != name and abs(f[4] - f[5]) == abs(gap)]
            message = (
                f"{entity.id} {name}: the trial balance shows {_show(in_books)} {entity.currency} "
                f"({', '.join(m.id for m in lines)}) but the subledger total is {_show(control)} ({row.ref}), "
                f"{_show(abs(gap))} {'more' if gap > 0 else 'less'}. The files do not show which is right, so the statements "
                "use the trial balance, the book of record, and the gap is flagged for the finance team."
            )
            if same_size:
                message += (f" The {same_size[0]} gap is the same size, which suggests one item booked into both control "
                            "accounts; if so, net assets are not affected.")
            if journals:
                message += (" Manual journals also post to this account ("
                            + ", ".join(f"{m.journal} {_show(m.line.amount)}" for m in journals)
                            + "); the comparison uses the trial balance as exported, before manual journals.")
            self.log.record(
                stage=STAGE,
                category="subledger_difference",
                message=message,
                action=Action.FLAGGED,
                file=row.ref.file,
                line=row.ref.line,
                amount=gap,
                currency=entity.currency,
                refs=tuple(m.id for m in lines),
            )
        failed = self.log.stop_count() - stops
        self.log.gate(
            stage=STAGE,
            name="subledgers_checked",
            passed=failed == 0,
            detail=f"{len(found)} subledger totals: {len(found) - len(differ)} agree with the trial balance, {len(differ)} differ (flagged)"
            if failed == 0 else f"{failed} problem(s) in {self.settings.subledger_file}",
        )

    # --- checks on the result --------------------------------------------------------

    def final_checks(self) -> None:
        tolerance = self.settings.recheck_tolerance
        stops = self.log.stop_count()
        with_nulls: list[str] = []  # entries that cannot be added up, so are not checked
        for entry in self.entries:
            amounts = [p.amount_gbp for p in entry.postings]
            if any(a is None for a in amounts):
                with_nulls.append(entry.id)
                continue
            total = sum(amounts, ZERO)
            if total != ZERO:
                self.log.stop_issue(stage=STAGE, category="entry_does_not_balance", message=f"Entry {entry.id} adds up to {total}, not zero.", amount=total, currency=self.gbp)
        failed = self.log.stop_count() - stops
        self.log.gate(stage=STAGE, name="entries_balance", passed=failed == 0,
                      detail=(f"{len(self.entries)} entries, each adds up to zero" if not with_nulls else
                              f"{len(self.entries) - len(with_nulls)} of {len(self.entries)} entries add up to zero; "
                              f"not checked, they hold null amounts (see issues.json): {', '.join(with_nulls)}")
                      if failed == 0 else f"{failed} entry(ies) out of balance",
                      not_checked=with_nulls)

        # Accounts that must be empty after consolidation.
        stops = self.log.stop_count()
        must_clear: list[tuple[str | None, str]] = [
            (None, self.account(role))
            for role in ("intercompany_receivable", "intercompany_payable", "intercompany_income", "intercompany_expense")
        ] + [(None, code) for _, code in self.settings.investments]
        for sub in self.inputs.entities:
            if sub.is_parent:
                continue
            if sub.id in self.books.acquired_in_year:
                # All of its equity was bought (the NCI's part moves to 3400).
                must_clear += [(sub.id, code) for code, acc in sorted(self.chart.items())
                               if acc.type == "Equity" and code != self.account("non_controlling_interest")]
            else:
                must_clear.append((sub.id, self.account("share_capital")))
        cleared, unknown = 0, []
        for entity, code in must_clear:
            own = [p for p in self.postings if p.group_account == code and (entity is None or p.entity == entity)
                   and (entity is None or p.kind in ("tb", "journal", "elimination"))]
            total = _sum(own)
            if total is None:
                unknown.append(f"{entity + ' ' if entity else ''}{code}")
                continue
            if abs(total) > tolerance:
                self.log.stop_issue(stage=STAGE, category="account_not_cleared",
                                    message=f"{'Group' if entity is None else entity} account {code} should be empty after consolidation but holds {total} GBP.",
                                    amount=total, currency=self.gbp)
            cleared += 1
        # India's results before 1 July must be gone too.
        for sub_id in self.books.acquired_in_year:
            pre = [p for p in self.postings if p.entity == sub_id and p.pre_acquisition]
            total = _sum(pre)
            if total is None:
                unknown.append(f"{sub_id} results before acquisition")
            elif abs(total) > tolerance:
                self.log.stop_issue(stage=STAGE, category="account_not_cleared",
                                    message=f"{sub_id}'s results before acquisition still add up to {total} GBP after consolidation.",
                                    amount=total, currency=self.gbp)
        failed = self.log.stop_count() - stops
        self.log.gate(stage=STAGE, name="eliminated_accounts_empty", passed=failed == 0,
                      detail=f"{cleared} intercompany, investment and pre-acquisition balances are zero"
                      + (f"; not checked (null): {', '.join(unknown)}" if unknown else "")
                      if failed == 0 else f"{failed} balance(s) not cleared",
                      not_checked=unknown)

        # The whole group ledger adds up to zero. A null exchange difference is a
        # pair of postings that offset each other, so it can be left out.
        stops = self.log.stop_count()
        nulls = [p for p in self.postings if p.amount_gbp is None]
        pairs_only = all(p.kind == "revaluation" for p in nulls) and len(nulls) % 2 == 0
        if pairs_only:
            total = sum((p.amount_gbp for p in self.postings if p.amount_gbp is not None), ZERO)
            if abs(total) > tolerance:
                self.log.stop_issue(stage=STAGE, category="group_does_not_balance", message=f"The group ledger adds up to {total} GBP, not zero.", amount=total, currency=self.gbp)
            detail = f"{len(self.postings)} postings add up to zero" + (f" ({len(nulls)} null revaluation postings left out: they offset each other)" if nulls else "")
        else:
            detail = f"not checked: {len(nulls)} postings are null (see issues.json)"
        failed = self.log.stop_count() - stops
        self.log.gate(stage=STAGE, name="group_balances", passed=failed == 0, detail=detail if failed == 0 else "the group ledger does not balance",
                      not_checked=() if pairs_only else ["the group ledger total"])

    # --- helpers -------------------------------------------------------------------

    def _account_postings(self, entity: str, account: str) -> list[Posting]:
        return [p for p in self.postings if p.entity == entity and p.group_account == account]

    def _reverse_all(self, posting_id: str, postings: list[Posting], entity: str, account: str, rule: str) -> Posting | None:
        """One posting that clears an account. None when there is nothing to clear."""
        if not postings:
            return None
        currencies = {p.currency for p in postings}
        if len(currencies) == 1 and all(p.amount_local is not None for p in postings):
            # One currency: show the amount removed in that currency too.
            (currency,) = currencies
            rates = {p.rate for p in postings}
            return self._post(posting_id, "elimination", entity, account, currency, _neg(_sum(postings)), rule,
                              tuple(p.id for p in postings), amount_local=-sum((p.amount_local for p in postings), ZERO),
                              rate=rates.pop() if len(rates) == 1 else None,
                              rate_ref=postings[0].rate_ref if len(postings) == 1 else None)
        return self._post(posting_id, "elimination", entity, account, self.gbp, _neg(_sum(postings)), rule, tuple(p.id for p in postings))

    def _post(self, posting_id, kind, entity, account, currency, amount_gbp, rule, derived_from, *,
              amount_local="same", rate=None, rate_ref=None, pre_acquisition=False) -> Posting:
        if isinstance(amount_local, str):  # a GBP posting: the local amount is the GBP amount
            amount_local = amount_gbp
        return Posting(id=posting_id, kind=kind, entity=entity, group_account=account, currency=currency,
                       amount_local=amount_local, amount_gbp=amount_gbp, rule=rule, derived_from=tuple(derived_from),
                       rate=rate, rate_ref=rate_ref, pre_acquisition=pre_acquisition)

    def _add_entry(self, entry_id: str, title: str, postings: list[Posting | None], equity_row: str = "") -> None:
        kept = tuple(p for p in postings if p is not None)
        self.entries.append(Entry(entry_id, title, kept, equity_row))
        self.postings.extend(kept)


def _sum(postings_or_amounts) -> Decimal | None:
    total = ZERO
    for item in postings_or_amounts:
        amount = item.amount_gbp if isinstance(item, Posting) else item
        if amount is None:
            return None
        total += amount
    return total


def _neg(amount: Decimal | None) -> Decimal | None:
    return None if amount is None else -amount


def _round(amount: Decimal) -> Decimal:
    value = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return value.copy_abs() if value.is_zero() else value


def _show(amount: Decimal) -> str:
    return f"{amount:,}"


def _tidy(amount: Decimal) -> Decimal:
    """Drop trailing zeros past the cent (147600000.000 -> 147600000.00); never changes the value."""
    cents = amount.quantize(Decimal("0.01"))
    return cents if cents == amount else amount


def _show2(amount: Decimal) -> str:
    """Two decimals for messages; reported figures are rounded in one place later."""
    return f"{_round(amount):,}"
