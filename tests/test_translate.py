"""Stage 5: translation into GBP.

Real-data tests check the engine against figures worked out by hand: plain
Decimal arithmetic on the numbers in fx_rates.csv, without the engine's own
rate lookup. Tamper tests change a copy of the data, or one setting, and check
the run's reaction.
"""

import dataclasses
import decimal
import json
import shutil
import tempfile
import unittest
from datetime import date
from decimal import Decimal as D
from pathlib import Path

from northwind import pipeline
from northwind.gates import IssueLog
from northwind.journals import post_journals
from northwind.load import load_inputs
from northwind.mapping import map_accounts
from northwind.money import MoneyRules
from northwind.normalise import normalise
from northwind.settings import load_settings
from northwind.translate import translate

SETTINGS = load_settings()
CONTEXT = MoneyRules.from_settings(SETTINGS).context()
ZERO = D("0")

# fx_rates.csv, typed in by hand: units of the quote currency per 1 base.
GBP_USD = {"opening": D("1.2730"), "average": D("1.2780"), "h2_average": D("1.2840"), "spot": D("1.2645"), "closing": D("1.2530")}
USD_INR = {"opening": D("83.21"), "average": D("83.68"), "h2_average": D("83.95"), "spot": D("83.39"), "closing": D("85.62")}
CLOSING_LINE = "GBP,USD,closing,1.2530,2024-12-31,USD per 1 GBP"
SGD_AVERAGE_LINE = "GBP,SGD,average,1.7120,FY2024,SGD per 1 GBP"


def build(settings=SETTINGS):
    log = IssueLog()
    with decimal.localcontext(MoneyRules.from_settings(settings).context()):
        inputs = load_inputs(settings, log)
        books = normalise(inputs, settings, log)
        mapped = map_accounts(inputs, books, settings, log)
        ledger = post_journals(inputs, books, mapped, settings, log)
        translated = translate(inputs, books, mapped, ledger, settings, log)
    return log, mapped, ledger, translated


def run_changed(test, changes=(), **setting_changes):
    """Run on a copy of the data with text replacements and changed settings."""
    with tempfile.TemporaryDirectory() as tmp:
        data = Path(tmp, "data")
        shutil.copytree(SETTINGS.data_dir, data)
        for file_name, old, new in changes:
            path = data / file_name
            text = path.read_bytes().decode("utf-8")
            if "\r\n" not in text:  # a fresh clone has LF line endings (.gitattributes); the original files have CRLF
                old, new = old.replace("\r\n", "\n"), new.replace("\r\n", "\n")
            test.assertEqual(text.count(old), 1, f"{old!r} should appear once in {file_name}")
            path.write_bytes(text.replace(old, new).encode("utf-8"))
        decisions_file = Path(tmp, "decisions.json")
        decisions_file.write_text('{"version": 1, "decisions": []}', encoding="utf-8")
        settings = dataclasses.replace(
            load_settings(data_dir=data, output_dir=Path(tmp, "out")), decisions_file=decisions_file, **setting_changes
        )
        result = pipeline.run(settings)
        built = build(settings) if result.status == pipeline.COMPLETE else None
        issues = json.loads(Path(tmp, "out", "issues.json").read_text(encoding="utf-8"), parse_float=D)["issues"]
    return result, built, issues


class RealDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.log, cls.mapped, cls.ledger, cls.t = build()
        cls.chart = cls.mapped.chart
        cls.by_id = {p.id: p for p in cls.t.postings}

    def test_rates_are_read_and_crossed(self):
        rates = self.t.rates
        self.assertEqual(len(rates.rows), 12)
        with decimal.localcontext(CONTEXT):
            inr = rates.closing("INR")
            self.assertEqual(inr.value, GBP_USD["closing"] * USD_INR["closing"])
            self.assertEqual([str(r) for r in inr.refs], ["fx_rates.csv:L6", "fx_rates.csv:L11"])
            self.assertEqual(rates.average("INR", date(2024, 7, 1), date(2024, 12, 31)).value, GBP_USD["h2_average"] * USD_INR["h2_average"])
            self.assertEqual(rates.average("USD", date(2024, 1, 1), date(2024, 12, 31)).value, GBP_USD["average"])
        self.assertIsNone(rates.closing("SGD"))
        self.assertIn("fx_rates.csv:L12", rates.why_missing("SGD", "closing", date(2024, 12, 31), date(2024, 12, 31)))

    def test_every_line_uses_the_rate_the_policy_gives(self):
        """Pick the rate again from the rules in group_policies.md 2, line by line."""
        checked = 0
        with decimal.localcontext(CONTEXT):
            for p in self.t.postings:
                if p.kind not in ("tb", "journal"):
                    continue
                account = self.chart[p.group_account]
                if p.entity == "UK":
                    expected = p.amount_local
                elif p.entity == "US":
                    if p.group_account in ("1600", "1610", "3100", "3200"):
                        continue  # historical amounts: their own tests below
                    rate = GBP_USD["average"] if account.statement == "PL" else GBP_USD["closing"]
                    expected = p.amount_local / rate
                else:
                    if p.pre_acquisition or account.type == "Equity":
                        rate = GBP_USD["spot"] * USD_INR["spot"]
                    elif account.statement == "PL":
                        rate = GBP_USD["h2_average"] * USD_INR["h2_average"]
                    else:
                        rate = GBP_USD["closing"] * USD_INR["closing"]
                    expected = p.amount_local / rate
                self.assertEqual(p.amount_gbp, expected, p.id)
                checked += 1
        self.assertEqual(checked, len(self.ledger.lines) - 4)

    def test_investment_in_india_at_its_cost_in_gbp(self):
        with decimal.localcontext(CONTEXT):
            self.assertEqual(self.by_id["tb_us.csv:L10"].amount_gbp, D("8274373.43") / GBP_USD["spot"])
        self.assertEqual(self.by_id["tb_us.csv:L10"].rate_ref, "fx_rates.csv:L5")

    def test_investment_in_uk_assumed_equal_to_its_share_capital(self):
        self.assertEqual(self.by_id["tb_us.csv:L9"].amount_gbp, D("1000000.00"))
        (issue,) = [i for i in self.log.issues if i.category == "historical_rate_missing"]
        self.assertEqual((issue.action.value, issue.file, issue.line), ("assumed", "tb_us.csv", 9))
        self.assertIn("A-INV-UK", issue.message)
        self.assertIn("2016-03-01", issue.message)

    def test_parent_equity_at_its_opening_carrying_amount(self):
        with decimal.localcontext(CONTEXT):
            opening_net_assets_without_investments = D("2000000.00") + D("14069373.43") - D("1270000.00")
            carrying = opening_net_assets_without_investments / GBP_USD["opening"] + D("1000000.00")
            self.assertEqual(self.by_id["tb_us.csv:L16"].amount_gbp, D("-1250000.00"))
            self.assertEqual(self.by_id["tb_us.csv:L17"].amount_gbp, -(carrying - D("1250000.00")))

    def test_opening_group_equity_matches_last_years_report(self):
        """US equity at its carrying amount, less its investment in the UK, plus UK equity
        = prior_year_group.csv 3100 + 3200 + 3300. (Step 5 removes the investment against
        the UK's equity; this checks the amounts are ready for that.)"""
        with decimal.localcontext(CONTEXT):
            us = -(self.by_id["tb_us.csv:L16"].amount_gbp + self.by_id["tb_us.csv:L17"].amount_gbp)
            investment_in_uk = self.by_id["tb_us.csv:L9"].amount_gbp
            uk = D("1000000.00") + D("1641510.00")
            prior = D("1250000.00") + D("12604747.93") + D("412350.00")
            gap = us - investment_in_uk + uk - prior
        self.assertLess(abs(gap), D("0.005"))  # last year's figures are rounded to 2 places

    def test_translation_differences_worked_out_by_hand(self):
        with decimal.localcontext(CONTEXT):
            o, c, a, s = (GBP_USD[k] for k in ("opening", "closing", "average", "spot"))
            us_gain = (
                (D("16069373.43") - D("1270000.00")) * (1 / c - 1 / o)  # opening net assets without the UK investment
                + (D("2145000.00") - D("288750.00")) * (1 / c - 1 / a)  # profit after the posted journals
                - D("8274373.43") * (1 / c - 1 / s)  # cash moved into India on 1 July
            )
            inr_c = c * USD_INR["closing"]
            inr_s = s * USD_INR["spot"]
            inr_h2 = GBP_USD["h2_average"] * USD_INR["h2_average"]
            in_gain = D("678000000") * (1 / inr_c - 1 / inr_s) + (D("42000000") - D("9200000")) * (1 / inr_c - 1 / inr_h2)
        self.assertLess(abs(self.t.differences["US"] + us_gain), D("0.000001"))
        self.assertLess(abs(self.t.differences["IN"] + in_gain), D("0.000001"))
        self.assertEqual(us_gain.quantize(D("0.01")), D("154486.88"))
        self.assertEqual(in_gain.quantize(D("0.01")), D("-108544.12"))
        self.assertEqual(self.by_id["translation/US"].group_account, "3300")
        self.assertNotIn("UK", self.t.differences)

    def test_uk_usd_payable_retranslated_into_fx_differences(self):
        with decimal.localcontext(CONTEXT):
            at_closing = D("-629840") / GBP_USD["closing"]
            difference = at_closing - D("-490707.72")
            reverse = -difference  # a minus sign also rounds to the context's precision
        self.assertEqual(self.t.retranslated["tb_uk.csv:L10"], at_closing)
        self.assertEqual(self.by_id["tb_uk.csv:L10/revalue"].amount_gbp, difference)
        self.assertEqual(self.by_id["tb_uk.csv:L10/revalue-fx"].amount_gbp, reverse)
        self.assertEqual(self.by_id["tb_uk.csv:L10/revalue-fx"].group_account, "7300")
        self.assertEqual(difference.quantize(D("0.01")), D("-11957.88"))  # a loss of 11,957.88

    def test_sgd_bank_and_its_exchange_difference_are_null(self):
        """No GBP/SGD closing rate: nothing is assumed in its place."""
        self.assertIsNone(self.t.retranslated["tb_uk.csv:L3"])
        self.assertEqual(self.by_id["tb_uk.csv:L3"].amount_gbp, D("23010.00"))  # the booked value is a fact
        for part, account in (("revalue", "1100"), ("revalue-fx", "7300")):
            posting = self.by_id[f"tb_uk.csv:L3/{part}"]
            self.assertEqual(posting.group_account, account)
            self.assertIsNone(posting.amount_gbp)  # the retranslation is unknown, so the totals become null
            self.assertIsNone(posting.amount_local)
        (issue,) = [i for i in self.log.issues if i.category == "closing_rate_missing"]
        self.assertEqual((issue.action.value, issue.file, issue.line, issue.amount), ("blocked", "tb_uk.csv", 3, D("23010.00")))
        self.assertIn("sgd_bank_gbp", issue.message)

    def test_every_entity_balances_and_every_posting_has_a_source(self):
        for entity in ("US", "UK", "IN"):
            with decimal.localcontext(CONTEXT):
                total = sum((p.amount_gbp for p in self.t.postings if p.entity == entity and p.amount_gbp is not None), ZERO)
            self.assertEqual(total, ZERO, entity)
        ledger_ids = {m.id for m in self.ledger.lines}
        translated_ids = [p.id for p in self.t.postings if p.kind in ("tb", "journal")]
        self.assertEqual(sorted(translated_ids), sorted(ledger_ids))
        for p in self.t.postings:
            self.assertTrue(p.derived_from, p.id)
            if p.entity != "UK" and p.kind in ("tb", "journal"):
                self.assertTrue(p.rate_ref, p.id)

    def test_gates_pass(self):
        gates = {g.name: g.result for g in self.log.gates}
        for name in ("rates_valid", "every_line_translated", "translation_difference_rechecked", "entities_balance_in_gbp"):
            self.assertEqual(gates[name], "PASS", name)


class TamperTest(unittest.TestCase):
    def test_a_rate_with_its_direction_reversed_stops_the_run(self):
        result, _, issues = run_changed(self, [("fx_rates.csv", CLOSING_LINE, CLOSING_LINE.replace("USD per 1 GBP", "GBP per 1 USD"))])
        self.assertEqual(result.status, pipeline.STOPPED)
        (issue,) = [i for i in issues if i["category"] == "bad_rate_row"]
        self.assertEqual((issue["file"], issue["line"]), ("fx_rates.csv", 6))

    def test_the_same_rate_given_twice_stops_the_run(self):
        result, _, issues = run_changed(self, [("fx_rates.csv", CLOSING_LINE, CLOSING_LINE + "\r\n" + CLOSING_LINE.replace("1.2530", "1.2600"))])
        self.assertEqual(result.status, pipeline.STOPPED)
        self.assertTrue(any(i["category"] == "bad_rate_row" and "already given on line 6" in i["message"] for i in issues))

    def test_a_zero_rate_stops_the_run(self):
        result, _, issues = run_changed(self, [("fx_rates.csv", CLOSING_LINE, CLOSING_LINE.replace("1.2530", "0.0000"))])
        self.assertEqual(result.status, pipeline.STOPPED)
        self.assertTrue(any(i["category"] == "bad_rate_row" for i in issues))

    def test_wrong_date_on_last_years_figures_stops_the_run(self):
        change = ("prior_year_group.csv", "3100,Share capital,1250000.00,2023-12-31", "3100,Share capital,1250000.00,2024-12-31")
        result, _, issues = run_changed(self, [change])
        self.assertEqual(result.status, pipeline.STOPPED)
        self.assertTrue(any(i["category"] == "bad_prior_year_row" for i in issues))

    def test_a_missing_closing_rate_makes_lines_null_not_guessed(self):
        result, built, issues = run_changed(self, [("fx_rates.csv", CLOSING_LINE + "\r\n", "")])
        self.assertEqual(result.status, pipeline.COMPLETE)
        log, _, _, t = built
        self.assertIsNone(t.differences["US"])
        self.assertIsNone(t.differences["IN"])
        self.assertIsNone(t.retranslated["tb_uk.csv:L10"])
        nulls = [p for p in t.postings if p.amount_gbp is None and p.kind in ("tb", "journal")]
        self.assertTrue(nulls)
        self.assertTrue(all(p.entity in ("US", "IN") for p in nulls))
        blocked = [i for i in issues if i["category"] == "rate_missing"]
        self.assertEqual(len(blocked), len(nulls))
        self.assertTrue(all(i["action"] == "blocked" for i in blocked))

    def test_adding_a_sgd_closing_rate_retranslates_the_bank(self):
        """What a reviewer might do: give the missing rate, and predict the change."""
        new_line = SGD_AVERAGE_LINE + "\r\nGBP,SGD,closing,1.7000,2024-12-31,SGD per 1 GBP"
        result, built, issues = run_changed(self, [("fx_rates.csv", SGD_AVERAGE_LINE, new_line)])
        self.assertEqual(result.status, pipeline.COMPLETE)
        _, _, _, t = built
        with decimal.localcontext(CONTEXT):
            at_closing = D("40000") / D("1.7000")
            gain = at_closing - D("23010.00")
        self.assertEqual(t.retranslated["tb_uk.csv:L3"], at_closing)
        by_id = {p.id: p for p in t.postings}
        self.assertEqual(by_id["tb_uk.csv:L3/revalue"].amount_gbp, gain)
        self.assertEqual(gain.quantize(D("0.01")), D("519.41"))
        self.assertFalse(any(i["category"] == "closing_rate_missing" for i in issues))

    def test_turning_off_the_uk_investment_assumption_gives_nulls(self):
        result, built, issues = run_changed(self, investment_without_rate_equals_share_capital=False)
        self.assertEqual(result.status, pipeline.COMPLETE)
        _, _, _, t = built
        by_id = {p.id: p for p in t.postings}
        for line in ("tb_us.csv:L9", "tb_us.csv:L17"):
            self.assertIsNone(by_id[line].amount_gbp, line)
        self.assertEqual(by_id["tb_us.csv:L16"].amount_gbp, D("-1250000.00"))  # share capital does not depend on it
        self.assertIsNone(t.differences["US"])
        self.assertIsNotNone(t.differences["IN"])  # India does not depend on it
        self.assertFalse(any(i["category"] == "historical_rate_missing" for i in issues))
        self.assertTrue(any(i["category"] == "translation_difference_unknown" and i["action"] == "blocked" for i in issues))


if __name__ == "__main__":
    unittest.main()
