"""Stage 5: translate every line into GBP (group_policies.md 2 and 3).

Which rate each line gets:
  GBP entity (UK)                      none: already GBP
  asset or liability                   closing rate, 31 Dec 2024
  income or expense in the group       average for the period the entity is in
                                       the group: US FY2024, India 1 Jul-31 Dec
  India's equity, and its income and   spot rate on 1 Jul 2024, the acquisition
  expense before 1 July                date: together they are the net assets bought
  parent's investment in a subsidiary  historical cost: spot on the acquisition
                                       date (India); for the UK (2016, no rate)
                                       the UK share capital (working assumption)
  parent's own equity                  its opening carrying amount in the group:
                                       share capital at the historical amount in
                                       prior_year_group.csv; the other equity line
                                       takes the rest of the parent's opening net
                                       assets (at the opening rate) plus the
                                       investments it already held (at cost)

Inside the UK's own books (policy 3), money held in another currency is
retranslated at the closing rate and the difference goes to 7300. With no
GBP/SGD closing rate, the SGD bank cannot be retranslated: sgd_bank_gbp is null.

Then each entity's GBP lines no longer add to zero. The gap is its translation
difference, posted to 3300 (policy 2). It is worked out a second way, by
formula, and the two must agree.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal

from .gates import IssueLog
from .journals import Ledger
from .load import LoadedInputs
from .load.entities import Entity
from .mapping import MappedBooks
from .model import Action, MappedLine, Posting
from .normalise import NormalisedBooks
from .rates import PriorYearRow, Quote, RateTable, read_prior_year, read_rates
from .settings import Settings

STAGE = "5 translate"
ZERO = Decimal("0")


@dataclass(frozen=True)
class TranslatedBooks:
    postings: tuple[Posting, ...]
    rates: RateTable
    prior_year: dict[str, PriorYearRow]
    differences: dict[str, Decimal | None]  # entity -> amount posted to 3300 (credit = minus = gain)
    retranslated: dict[str, Decimal | None]  # foreign-currency item (line id) -> GBP at closing, None if no rate


def translate(
    inputs: LoadedInputs,
    books: NormalisedBooks,
    mapped: MappedBooks,
    ledger: Ledger,
    settings: Settings,
    log: IssueLog,
) -> TranslatedBooks:
    chart = mapped.chart
    gbp = settings.presentation_currency

    # 1. Rates and opening equity.
    stops = log.stop_count()
    rates = read_rates(inputs.rate_rows, settings, log)
    prior = read_prior_year(inputs.prior_year_rows, chart, settings, log)
    if settings.account("share_capital") not in prior:
        log.stop_issue(stage=STAGE, category="prior_year_incomplete", message=f"{settings.prior_year_file} has no row for share capital ({settings.account('share_capital')}).")
    failed = log.stop_count() - stops
    log.gate(
        stage=STAGE,
        name="rates_valid",
        passed=failed == 0,
        detail=f"{len(rates.rows)} rates, {len(prior)} opening equity rows" if failed == 0 else f"{failed} problem(s) in the rates or opening equity",
    )

    # 2. One posting per ledger line.
    stops = log.stop_count()
    t = _Translator(inputs, books, mapped, ledger, settings, rates, prior, log)
    postings = [t.posting(m) for m in ledger.lines]
    postings = t.fill_parent_equity(postings)
    revaluations, retranslated = t.revalue_foreign_items()
    postings.extend(revaluations)
    if len(postings) - len(revaluations) != len(ledger.lines):
        log.stop_issue(stage=STAGE, category="lines_not_translated", message="not every ledger line has exactly one translated posting.")
    nulls = [p for p in postings if p.amount_gbp is None]
    nulls_by_entity: dict[str, int] = defaultdict(int)
    for p in nulls:
        nulls_by_entity[p.entity] += 1
    failed = log.stop_count() - stops
    rules = defaultdict(int)
    for p in postings:
        rules[p.rule.split(":")[0].split(" (")[0]] += 1
    log.gate(
        stage=STAGE,
        name="every_line_translated",
        passed=failed == 0,
        detail=f"{len(postings)} postings ("
        + ", ".join(f"{n} {k}" for k, n in sorted(rules.items()))
        + f"); {len(nulls)} without a GBP amount" + (" (see issues.json)" if nulls else "")
        if failed == 0
        else f"{failed} line(s) cannot be translated",
        not_checked=[f"GBP amount of {n} {entity} posting(s)" for entity, n in sorted(nulls_by_entity.items())],
    )

    # 3. Translation differences, and the recheck by formula.
    stops = log.stop_count()
    differences: dict[str, Decimal | None] = {}
    details = []
    unknown_differences = []
    for entity in inputs.entities:
        if entity.currency == gbp:
            continue
        own = [p for p in postings if p.entity == entity.id]
        posting_id = f"translation/{entity.id}"
        unknown = any(p.amount_gbp is None for p in own)
        amount = None if unknown else -sum((p.amount_gbp for p in own), ZERO)
        differences[entity.id] = amount
        # An unknown difference is still posted, as a null, so that every total
        # that includes the translation reserve is null too, never short of it.
        postings.append(
            Posting(
                id=posting_id,
                kind="translation",
                entity=entity.id,
                group_account=settings.account("translation_reserve"),
                currency=gbp,
                amount_local=amount,
                amount_gbp=amount,
                rule=(f"translation difference: the amount that brings {entity.id}'s GBP lines back to zero (policy 2: to 3300)"
                      if not unknown else
                      f"translation difference: unknown (null), because some of {entity.id}'s lines have no GBP amount (policy 2: to 3300)"),
                derived_from=tuple(p.id for p in own),
            )
        )
        if unknown:
            missing = sorted(p.id for p in own if p.amount_gbp is None)
            log.record(
                stage=STAGE,
                category="translation_difference_unknown",
                message=f"{entity.id}'s translation difference cannot be worked out, because these lines have no GBP amount: "
                f"{', '.join(missing)}. It is null ({posting_id}), and so is every total that includes it.",
                action=Action.BLOCKED,
                currency=gbp,
                refs=(posting_id,),
            )
            details.append(f"{entity.id} not checked (its difference is null)")
            unknown_differences.append(f"{entity.id} translation difference")
            continue
        by_formula = t.difference_by_formula(entity, own)
        if by_formula is None:
            details.append(f"{entity.id} {_show2(abs(amount))} {'gain' if amount < 0 else 'loss'} line by line, "
                           "not rechecked by formula (a rate the formula needs is missing)")
            unknown_differences.append(f"{entity.id} translation difference by formula")
            continue
        gap = amount - by_formula
        if abs(gap) > settings.recheck_tolerance:
            log.stop_issue(
                stage=STAGE,
                category="translation_recheck_failed",
                message=f"{entity.id}: the translation difference is {amount} line by line but {by_formula} by formula; "
                f"they differ by {gap}. A line has the wrong rate.",
                amount=gap,
                currency=gbp,
            )
        else:
            details.append(f"{entity.id} {_show2(abs(amount))} {'gain' if amount < 0 else 'loss'} (both ways)")
    failed = log.stop_count() - stops
    log.gate(
        stage=STAGE,
        name="translation_difference_rechecked",
        passed=failed == 0,
        detail="; ".join(details) or "no entity needs translating" if failed == 0 else f"{failed} difference(s) disagree",
        not_checked=unknown_differences,
    )

    # 4. Every entity adds to zero in GBP. An unknown exchange difference is a
    # pair of null postings (+x to the item, -x to 7300) that offset each
    # other whatever x is, so the known postings must still add to zero.
    # Null translated lines make the entity's translation difference null
    # (recorded above), so that entity cannot be checked in GBP.
    stops = log.stop_count()
    checked, left_out, not_checked = [], 0, []
    for entity in inputs.entities:
        own = [p for p in postings if p.entity == entity.id]
        unknown = [p for p in own if p.amount_gbp is None]
        if any(p.kind != "revaluation" for p in unknown):
            not_checked.append(entity.id)
            continue
        if len(unknown) % 2:
            log.stop_issue(stage=STAGE, category="gbp_lines_do_not_balance", message=f"{entity.id}: an unknown exchange difference has only one side.")
            continue
        total = sum((p.amount_gbp for p in own if p.amount_gbp is not None), ZERO)
        if total != ZERO:
            log.stop_issue(stage=STAGE, category="gbp_lines_do_not_balance", message=f"{entity.id}: GBP postings add up to {total}, not zero.", amount=total, currency=gbp)
        checked.append(entity.id)
        left_out += len(unknown)
    failed = log.stop_count() - stops
    detail = f"{', '.join(checked)} sum to zero in GBP"
    if left_out:
        detail += f" ({left_out} null revaluation postings left out: they come in pairs that offset each other)"
    if not_checked:
        detail += f"; not checked: {', '.join(not_checked)} (lines without a GBP amount, see issues.json)"
    log.gate(
        stage=STAGE,
        name="entities_balance_in_gbp",
        passed=failed == 0,
        detail=detail if failed == 0 else f"{failed} entity(ies) out of balance",
        not_checked=[f"{e} in GBP" for e in not_checked],
    )
    return TranslatedBooks(tuple(postings), rates, prior, differences, retranslated)


class _Translator:
    def __init__(self, inputs, books, mapped, ledger, settings, rates, prior, log) -> None:
        self.inputs: LoadedInputs = inputs
        self.books: NormalisedBooks = books
        self.chart = mapped.chart
        self.ledger: Ledger = ledger
        self.settings: Settings = settings
        self.rates: RateTable = rates
        self.prior: dict[str, PriorYearRow] = prior
        self.log: IssueLog = log
        self.entities = {e.id: e for e in inputs.entities}
        (self.parent,) = [e for e in inputs.entities if e.is_parent]
        self.gbp = settings.presentation_currency
        self.investment_of = {code: sub for sub, code in settings.investments}  # group account -> subsidiary
        self._reported: set[str] = set()

    # --- one line ---------------------------------------------------------------

    def posting(self, m: MappedLine) -> Posting:
        line = m.line
        entity = self.entities[line.entity]
        account = self.chart[m.group_account]
        period = self.books.periods[entity.id]

        if entity.currency == self.gbp:
            return self._make(m, line.amount, Decimal(1), "GBP: no translation needed (functional currency is GBP)", None)
        if entity.is_parent and m.group_account in self.investment_of:
            return self._investment(m, self.entities[self.investment_of[m.group_account]])
        if account.type == "Equity":
            if m.kind != "tb":
                return self._unsupported(m, "a journal posted to equity")
            if entity.is_parent:
                return self._make(m, None, None, "parent equity: filled in below", None)  # see fill_parent_equity
            if entity.acquisition_date and entity.acquisition_date >= self.settings.fy_start:
                return self._rated(m, self.rates.spot(entity.currency, entity.acquisition_date),
                                   f"spot at acquisition {entity.acquisition_date}: pre-acquisition equity, part of the net assets bought",
                                   "spot", entity.acquisition_date, entity.acquisition_date)
            return self._unsupported(m, "equity of a non-GBP subsidiary owned before the year")
        if account.statement == "PL":
            if line.pre_acquisition:
                return self._rated(m, self.rates.spot(entity.currency, entity.acquisition_date),
                                   f"spot at acquisition {entity.acquisition_date}: income or expense before the group owned "
                                   f"{entity.id}, part of the net assets bought", "spot", entity.acquisition_date, entity.acquisition_date)
            start, end = period.group_start, period.year_end
            return self._rated(m, self.rates.average(entity.currency, start, end),
                               f"average {start} to {end}: income or expense for the period in the group (policy 2)",
                               "average", start, end)
        return self._rated(m, self.rates.closing(entity.currency),
                           f"closing {self.settings.fy_end}: asset or liability (policy 2)", "closing",
                           self.settings.fy_end, self.settings.fy_end)

    def _investment(self, m: MappedLine, sub: Entity) -> Posting:
        quote = self.rates.spot(self.parent.currency, sub.acquisition_date)
        if quote is not None:
            return self._rated(m, quote, f"historical cost: spot on {sub.acquisition_date}, when {sub.id} was bought",
                               "spot", sub.acquisition_date, sub.acquisition_date)
        why = self.rates.why_missing(self.parent.currency, "spot", sub.acquisition_date, sub.acquisition_date)
        sub_capital = [
            p for p in self.ledger.lines if p.line.entity == sub.id and p.group_account == self.settings.account("share_capital")
        ]
        if self.settings.investment_without_rate_equals_share_capital and sub.currency == self.gbp and sub_capital:
            cost = -sum((p.line.amount for p in sub_capital), ZERO)
            assumption = f"A-INV-{sub.id}"
            self.log.record(
                stage=STAGE,
                category="historical_rate_missing",
                message=(
                    f"{self.parent.id} holds its investment in {sub.id} ({m.id}) at {_show(m.line.amount)} {self.parent.currency}, "
                    f"paid when {sub.id} was bought on {sub.acquisition_date}. Its GBP cost needs the rate on that day, but {why}. "
                    f"Working assumption, not confirmed (emailed question 2; no answer on the accounting yet): its GBP cost is taken to equal {sub.id}'s share capital, {_show(cost)} GBP "
                    f"({', '.join(p.id for p in sub_capital)}), so there is no goodwill on {sub.id} ({assumption}). "
                    "To turn this off, set investment_without_rate_equals_share_capital = false in settings; the figures "
                    "that depend on it then become null."
                ),
                action=Action.ASSUMED,
                file=m.line.source[0].file,
                line=m.line.source[0].line,
                amount=m.line.amount,
                currency=self.parent.currency,
                refs=(m.id,) + tuple(p.id for p in sub_capital),
            )
            return self._make(m, cost, None, f"assumed equal to {sub.id} share capital ({assumption}): no rate for {sub.acquisition_date}",
                              ", ".join(p.id for p in sub_capital))
        self._null(m, f"{why}, so its GBP cost is unknown")
        return self._make(m, None, None, f"no rate for {sub.acquisition_date}", None)

    def fill_parent_equity(self, postings: list[Posting]) -> list[Posting]:
        """The parent's equity lines, at their opening carrying amount in the group."""
        parent = self.parent
        equity = [p for p in postings if p.entity == parent.id and self.chart[p.group_account].type == "Equity" and p.kind == "tb"]
        if not equity:
            return postings
        capital_code = self.settings.account("share_capital")
        capital = [p for p in equity if p.group_account == capital_code]
        others = [p for p in equity if p.group_account != capital_code]
        if len(capital) != 1 or len(others) != 1:
            for p in equity:
                self._unsupported_record(p.id, f"{parent.id} has {len(capital)} share capital line(s) and {len(others)} other equity line(s); exactly one of each is supported")
            return postings
        (capital,), (other,) = capital, others

        held_at_start = [
            p for p in postings
            if p.entity == parent.id and p.group_account in self.investment_of
            and self.entities[self.investment_of[p.group_account]].acquisition_date < self.settings.fy_start
        ]
        opening = self.rates.opening(parent.currency)
        prior_capital = self.prior.get(capital_code)
        equity_local = -(capital.amount_local + other.amount_local)  # opening equity, as a positive number
        held_local = sum((p.amount_local for p in held_at_start), ZERO)
        if opening is None or prior_capital is None or any(p.amount_gbp is None for p in held_at_start):
            opening_day = self.settings.fy_start - timedelta(days=1)
            if opening is None:
                reason = self.rates.why_missing(parent.currency, "opening", opening_day, opening_day)
            elif prior_capital is None:
                reason = "prior_year_group.csv has no share capital row"
            else:
                reason = "an investment held at the start has no GBP cost"
            if prior_capital is None:
                for p in (capital, other):
                    self._null_id(p.id, reason)
                return postings
            # Share capital is known from last year's report whatever else is
            # missing; only the rest of the parent's equity depends on the gap.
            self._null_id(other.id, reason)
            known = _replace(capital, -prior_capital.amount, None,
                             f"historical: share capital as in {prior_capital.ref} (policy 2: equity at historical rates)",
                             str(prior_capital.ref))
            return [known if p.id == capital.id else p for p in postings]
        held_gbp = sum((p.amount_gbp for p in held_at_start), ZERO)
        carrying = (equity_local - held_local) / opening.value + held_gbp
        capital_gbp = prior_capital.amount
        rule = (
            f"opening carrying amount: {parent.id}'s opening net assets without its investments "
            f"({_show(equity_local - held_local)} {parent.currency}) at the opening rate {opening.value}, plus the investments it "
            f"already held at their GBP cost ({_show(held_gbp)}), less share capital at its historical amount ({_show(capital_gbp)})"
        )
        replaced = {
            capital.id: _replace(capital, -capital_gbp, None,
                                 f"historical: share capital as in {prior_capital.ref} (policy 2: equity at historical rates)",
                                 str(prior_capital.ref)),
            other.id: _replace(other, -(carrying - capital_gbp), None, rule,
                               " ; ".join([opening.ref_text, str(prior_capital.ref)] + [p.id for p in held_at_start])),
        }
        return [replaced.get(p.id, p) for p in postings]

    # --- policy 3: foreign-currency items inside a GBP entity ----------------------

    def revalue_foreign_items(self) -> tuple[list[Posting], dict[str, Decimal | None]]:
        postings: list[Posting] = []
        retranslated: dict[str, Decimal | None] = {}
        fx_account = self.settings.account("fx_differences")
        for m in self.ledger.lines:
            line = m.line
            if line.txn_currency is None:
                continue
            entity = self.entities[line.entity]
            if entity.currency != self.gbp:
                self._unsupported_record(m.id, f"a {line.txn_currency} item inside a {entity.currency} entity")
                continue
            quote = self.rates.closing(line.txn_currency) if line.txn_amount is not None else None
            if quote is None:
                # Nothing is put in its place: not the booked value, not another
                # date's rate. The exchange difference is unknown, so it is null,
                # and every total that includes it becomes null too.
                retranslated[m.id] = None
                why = (
                    self.rates.why_missing(line.txn_currency, "closing", self.settings.fy_end, self.settings.fy_end)
                    if line.txn_amount is not None
                    else f"the {line.txn_currency} amount is missing"
                )
                rule = f"policy 3: {line.txn_currency} item to be retranslated at the closing rate, but there is none: amount unknown"
                common = dict(kind="revaluation", entity=entity.id, currency=self.gbp, derived_from=(m.id,),
                              amount_local=None, amount_gbp=None)
                postings.append(Posting(id=f"{m.id}/revalue", group_account=m.group_account, rule=rule, **common))
                postings.append(Posting(id=f"{m.id}/revalue-fx", group_account=fx_account,
                                        rule=f"{rule}; the difference would go to profit or loss", **common))
                self.log.record(
                    stage=STAGE,
                    category="closing_rate_missing",
                    message=(
                        f"{m.id} {entity.id} {line.local_account} {line.local_name} holds "
                        f"{_show(line.txn_amount) if line.txn_amount is not None else 'an unknown amount of'} "
                        f"{line.txn_currency}, booked at {_show(line.amount)} GBP. Policy 3 says retranslate it at the "
                        f"closing rate, but {why}. Its GBP value at {self.settings.fy_end} is therefore null"
                        + (" (control figure sgd_bank_gbp)" if line.txn_currency == "SGD" else "")
                        + f". The exchange difference that policy 3 would post to {fx_account} is unknown too, so it is "
                        f"null ({m.id}/revalue and {m.id}/revalue-fx). Nothing is assumed in its place: every total that "
                        f"includes either of them is null as well (group accounts {m.group_account} and {fx_account}, "
                        "and so, for example, total assets, group profit and total equity)."
                    ),
                    action=Action.BLOCKED,
                    file=line.source[0].file,
                    line=line.source[0].line,
                    amount=line.amount,
                    currency=self.gbp,
                    refs=(m.id, f"{m.id}/revalue", f"{m.id}/revalue-fx"),
                )
                continue
            value = line.txn_amount / quote.value
            retranslated[m.id] = value
            difference = value - line.amount
            if difference == ZERO:
                continue
            rule = f"policy 3: {line.txn_currency} item retranslated at closing {quote.value} ({_show(line.txn_amount)} {line.txn_currency})"
            common = dict(kind="revaluation", entity=entity.id, currency=self.gbp, derived_from=(m.id,),
                          rate_ref=quote.ref_text, rate=quote.value)
            postings.append(Posting(id=f"{m.id}/revalue", group_account=m.group_account, amount_local=difference,
                                    amount_gbp=difference, rule=rule, **common))
            postings.append(Posting(id=f"{m.id}/revalue-fx", group_account=fx_account, amount_local=-difference,
                                    amount_gbp=-difference, rule=f"{rule}; the difference goes to profit or loss", **common))
        return postings, retranslated

    # --- the recheck ---------------------------------------------------------------

    def difference_by_formula(self, entity: Entity, own: list[Posting]) -> Decimal | None:
        """The translation difference again, from totals instead of lines.

        opening position x (1/closing - 1/its rate) + profit x (1/closing - 1/average)
        - money moved into a new subsidiary x (1/closing - 1/its rate)
        Returned with the sign of the 3300 posting (credit = minus = gain).
        """
        closing = self.rates.closing(entity.currency)
        period = self.books.periods[entity.id]
        average = self.rates.average(entity.currency, period.group_start, period.year_end)
        if closing is None or average is None:
            return None
        lines = [p for p in own if p.kind in ("tb", "journal")]

        def is_pl(p: Posting) -> bool:
            return self.chart[p.group_account].statement == "PL"

        profit = -sum((p.amount_local for p in lines if is_pl(p) and not p.pre_acquisition), ZERO)
        moved_out = ZERO
        if entity.is_parent:
            opening = self.rates.opening(entity.currency)
            invested = [p for p in lines if p.group_account in self.investment_of]
            held_local = sum((p.amount_local for p in invested if self.entities[self.investment_of[p.group_account]].acquisition_date < self.settings.fy_start), ZERO)
            equity_local = -sum((p.amount_local for p in lines if self.chart[p.group_account].type == "Equity"), ZERO)
            position, position_rate = equity_local - held_local, opening
            for p in invested:
                sub = self.entities[self.investment_of[p.group_account]]
                if sub.acquisition_date >= self.settings.fy_start:
                    spot = self.rates.spot(entity.currency, sub.acquisition_date)
                    if spot is None:
                        return None
                    moved_out += p.amount_local * (1 / closing.value - 1 / spot.value)
        else:
            position_rate = self.rates.spot(entity.currency, entity.acquisition_date)
            position = -sum((p.amount_local for p in lines if self.chart[p.group_account].type == "Equity" or p.pre_acquisition), ZERO)
        if position_rate is None:
            return None
        gain = position * (1 / closing.value - 1 / position_rate.value) + profit * (1 / closing.value - 1 / average.value) - moved_out
        return -gain

    # --- helpers ------------------------------------------------------------------

    def _rated(self, m: MappedLine, quote: Quote | None, rule: str, kind: str, start, end) -> Posting:
        if quote is None:
            why = self.rates.why_missing(self.entities[m.line.entity].currency, kind, start, end)
            self._null(m, why)
            return self._make(m, None, None, f"{rule.split(':')[0]}: rate missing", None)
        rule = f"{rule} [{quote.how}]"
        return self._make(m, m.line.amount / quote.value, quote.value, rule, quote.ref_text)

    def _make(self, m: MappedLine, amount_gbp, rate, rule: str, rate_ref) -> Posting:
        line = m.line
        return Posting(
            id=m.id,
            kind=m.kind,
            entity=line.entity,
            group_account=m.group_account,
            currency=line.currency,
            amount_local=line.amount,
            amount_gbp=amount_gbp,
            rule=rule,
            derived_from=tuple(str(r) for r in line.source + line.replaces),
            rate_ref=rate_ref,
            decision_id=m.how if m.how.startswith("D-") else None,
            rate=rate,
            pre_acquisition=line.pre_acquisition,
            mapped_by=m.how,
            journal=m.journal,
        )

    def _null(self, m: MappedLine, why: str) -> None:
        self._null_id(m.id, why, m.line.amount, m.line.currency)

    def _null_id(self, posting_id: str, why: str, amount=None, currency=None) -> None:
        if posting_id in self._reported:
            return
        self._reported.add(posting_id)
        self.log.record(
            stage=STAGE,
            category="rate_missing",
            message=f"{posting_id} has no GBP amount: {why}. It is null, and so is every total that needs it.",
            action=Action.BLOCKED,
            amount=amount,
            currency=currency,
            refs=(posting_id,),
        )

    def _unsupported(self, m: MappedLine, what: str) -> Posting:
        self._unsupported_record(m.id, what)
        return self._make(m, None, None, f"not supported: {what}", None)

    def _unsupported_record(self, posting_id: str, what: str) -> None:
        self.log.stop_issue(
            stage=STAGE,
            category="translation_not_supported",
            message=f"{posting_id}: {what} is not handled by this version, so the translation would be a guess.",
            refs=(posting_id,),
        )


def _replace(p: Posting, amount_gbp: Decimal, rate, rule: str, rate_ref: str | None) -> Posting:
    return Posting(
        id=p.id, kind=p.kind, entity=p.entity, group_account=p.group_account, currency=p.currency,
        amount_local=p.amount_local, amount_gbp=amount_gbp, rule=rule, derived_from=p.derived_from,
        rate_ref=rate_ref, decision_id=p.decision_id, rate=rate, pre_acquisition=p.pre_acquisition,
        mapped_by=p.mapped_by, journal=p.journal,
    )


def _show(amount: Decimal) -> str:
    return f"{amount:,}"


def _show2(amount: Decimal) -> str:
    """For gate details only: two decimals. Reported figures are rounded elsewhere."""
    return f"{amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):,}"
