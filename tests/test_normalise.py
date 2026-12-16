"""Stages 1 and 2: reading the three trial balances and checking them.

Real-data tests check the figures worked out by hand. Tamper tests copy the data
to a temporary folder, change one thing, and check the run STOPs with the right
reason. The real data files are never changed.
"""

import shutil
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from northwind import pipeline
from northwind.gates import IssueLog
from northwind.load import load_inputs
from northwind.normalise import normalise
from northwind.settings import load_settings

SETTINGS = load_settings()
ZERO = Decimal("0")


def load_real():
    log = IssueLog()
    inputs = load_inputs(SETTINGS, log)
    books = normalise(inputs, SETTINGS, log)
    return log, books


class RealDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.log, cls.books = load_real()

    def lines(self, entity, account=None):
        return [l for l in self.books.lines if l.entity == entity and (account is None or l.local_account == account)]

    def test_every_gate_passes(self):
        self.assertTrue(self.log.gates)
        self.assertEqual({g.result for g in self.log.gates}, {"PASS"})
        self.assertEqual(self.log.stop_count(), 0)

    def test_line_counts(self):
        # US 25 rows, UK 23 rows; India 12 balance-sheet rows + 8 income/expense rows cut in two.
        self.assertEqual(len(self.lines("US")), 25)
        self.assertEqual(len(self.lines("UK")), 23)
        self.assertEqual(len(self.lines("IN")), 12 + 8 * 2)

    def test_each_entity_sums_to_zero(self):
        for entity in ("US", "UK", "IN"):
            self.assertEqual(sum((l.amount for l in self.lines(entity)), ZERO), ZERO, entity)

    def test_us_debits_equal_credits(self):
        debits = sum((l.amount for l in self.lines("US") if l.amount > 0), ZERO)
        self.assertEqual(debits, Decimal("43534373.43"))

    def test_signs_follow_debit_plus_credit_minus(self):
        (us_cash,) = self.lines("US", "1100")
        self.assertEqual(us_cash.amount, Decimal("4875000.00"))
        (uk_capital,) = self.lines("UK", "3000")
        self.assertEqual(uk_capital.amount, Decimal("-1000000.00"))
        (in_capital,) = self.lines("IN", "IN-SC")
        self.assertEqual(in_capital.amount, Decimal("-250000000.00"))

    def test_uk_leading_zero_code_is_kept(self):
        self.assertEqual(len(self.lines("UK", "0030")), 1)
        self.assertEqual(self.lines("UK", "30"), [])

    def test_uk_wages_rows_are_both_kept(self):
        wages = self.lines("UK", "7000")
        self.assertEqual([l.cost_centre for l in wages], ["CC-OPS", "CC-SALES"])
        self.assertEqual([str(l.source[0]) for l in wages], ["tb_uk.csv:L18", "tb_uk.csv:L19"])
        flags = [i for i in self.log.issues if i.category == "account_split_by_cost_centre"]
        self.assertEqual(len(flags), 1)
        self.assertEqual(flags[0].amount, Decimal("1625000.00"))

    def test_uk_foreign_currency_rows_keep_their_foreign_amounts(self):
        (sgd,) = self.lines("UK", "1210")
        self.assertEqual((sgd.txn_currency, sgd.txn_amount, sgd.amount), ("SGD", Decimal("40000.00"), Decimal("23010.00")))
        (due,) = self.lines("UK", "2150")
        self.assertEqual((due.txn_currency, due.txn_amount), ("USD", Decimal("-629840.00")))
        (gbp_bank,) = self.lines("UK", "1200")
        self.assertIsNone(gbp_bank.txn_currency)

    def test_india_profit_split_18m_before_42m_after(self):
        pre = [l for l in self.lines("IN") if l.pre_acquisition]
        post = [l for l in self.lines("IN") if not l.pre_acquisition and l.period_start.month == 7]
        self.assertEqual(-sum((l.amount for l in pre), ZERO), Decimal("18000000.00"))
        self.assertEqual(-sum((l.amount for l in post), ZERO), Decimal("42000000.00"))
        self.assertEqual(len(pre), 8)
        self.assertEqual(len(post), 8)

    def test_india_cut_lines_trace_to_monthly_rows_and_replace_the_tb_row(self):
        revenue = self.lines("IN", "IN-REV")
        self.assertEqual(len(revenue), 2)
        before, after = revenue
        self.assertTrue(before.pre_acquisition)
        self.assertEqual((str(before.period_start), str(before.period_end)), ("2024-04-01", "2024-06-30"))
        self.assertEqual((str(after.period_start), str(after.period_end)), ("2024-07-01", "2024-12-31"))
        self.assertEqual(len(before.source), 3)  # April, May, June
        self.assertEqual(len(after.source), 6)  # July to December
        self.assertTrue(all(ref.file == "in_pl_monthly.csv" for ref in before.source + after.source))
        self.assertEqual(before.replaces, after.replaces)
        self.assertEqual(before.replaces[0].file, "tb_in.csv")
        self.assertEqual(before.amount + after.amount, Decimal("-642000000.00"))

    def test_india_balance_sheet_lines_are_not_cut(self):
        (bank,) = self.lines("IN", "IN-BNK-01")
        self.assertEqual(bank.amount, Decimal("285000000.00"))
        self.assertFalse(bank.pre_acquisition)
        self.assertEqual(bank.replaces, ())

    def test_acquisition_note_values(self):
        note = self.books.acquired_in_year["IN"]
        self.assertEqual(note.net_assets.value, Decimal("678000000"))
        self.assertEqual(str(note.net_assets.ref), "acquisition_note.md:L14")
        self.assertEqual(note.consideration.value, Decimal("690000000"))
        self.assertEqual(note.interest_pct.value, Decimal("80"))
        self.assertTrue(note.no_fair_value_adjustments)

    def test_uk_bought_in_2016_is_not_cut(self):
        period = self.books.periods["UK"]
        self.assertFalse(period.needs_cut)
        self.assertNotIn("UK", self.books.acquired_in_year)


def run_with_change(test, file_name, old, new, count=1):
    """Copy the data, replace text in one file, run, and return (result, issues)."""
    with tempfile.TemporaryDirectory() as tmp:
        data = Path(tmp, "data")
        shutil.copytree(SETTINGS.data_dir, data)
        path = data / file_name
        text = path.read_bytes().decode("utf-8")
        test.assertEqual(text.count(old), count, f"{old!r} should appear {count} time(s) in {file_name}")
        path.write_bytes(text.replace(old, new).encode("utf-8"))
        result = pipeline.run(load_settings(data_dir=data, output_dir=Path(tmp, "out")))
    stops = [i for i in result.issues if i.severity == "STOP"]
    return result, stops


class TamperTest(unittest.TestCase):
    def assert_stopped(self, result, stage, gate):
        self.assertEqual(result.status, pipeline.STOPPED)
        self.assertEqual(result.stopped_at, stage)
        self.assertEqual((result.gates[-1].name, result.gates[-1].result), (gate, "STOP"))

    def test_unbalanced_tb_stops_with_the_exact_difference(self):
        result, stops = run_with_change(self, "tb_uk.csv", "4000,Sales,,GBP,,-9850000.00", "4000,Sales,,GBP,,-9850000.01")
        self.assert_stopped(result, "2 normalise", "trial_balances_balance")
        (stop,) = stops
        self.assertEqual(stop.amount, Decimal("-0.01"))
        self.assertIn("difference -0.01 GBP", stop.message)

    def test_unreadable_amount_stops_with_file_and_line(self):
        result, stops = run_with_change(self, "tb_us.csv", "4875000.00", "4,875,000.00")
        self.assert_stopped(result, "1 load", "inputs_readable")  # the extra commas break the row shape
        self.assertEqual((stops[0].file, stops[0].line), ("tb_us.csv", 2))

    def test_amount_with_letters_stops_at_its_line(self):
        result, stops = run_with_change(self, "tb_in.csv", "285000000.00,Dr", "285000000.00x,Dr")
        self.assert_stopped(result, "2 normalise", "values_readable")
        self.assertEqual((stops[0].file, stops[0].line, stops[0].category), ("tb_in.csv", 2, "unreadable_amount"))

    def test_wrong_tally_period_stops(self):
        result, stops = run_with_change(self, "tb_in.csv", "IN-AR,Sundry debtors,FY25 YTD", "IN-AR,Sundry debtors,FY24 YTD")
        self.assert_stopped(result, "2 normalise", "values_readable")
        self.assertEqual(stops[0].category, "wrong_period")

    def test_mid_month_acquisition_stops_and_is_never_prorated(self):
        result, stops = run_with_change(self, "entities.csv", "80,2024-07-01", "80,2024-07-15")
        self.assert_stopped(result, "2 normalise", "periods_known")
        self.assertEqual(stops[0].category, "acquisition_not_month_start")

    def test_monthly_figure_that_disagrees_with_tb_stops(self):
        result, stops = run_with_change(self, "in_pl_monthly.csv", "IN-REV,Revenue from operations,2024-04,65600000.00", "IN-REV,Revenue from operations,2024-04,65600001.00")
        self.assert_stopped(result, "2 normalise", "monthly_figures_agree")
        self.assertEqual(stops[0].category, "monthly_total_differs_from_tb")
        self.assertEqual(stops[0].amount, Decimal("-1.00"))

    def test_moving_profit_between_months_breaks_the_note_check(self):
        # Total unchanged, so the TB still agrees; only the cut moves.
        text_from = "IN-REV,Revenue from operations,2024-06,"
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp, "data")
            shutil.copytree(SETTINGS.data_dir, data)
            path = data / "in_pl_monthly.csv"
            rows = path.read_bytes().decode("utf-8").splitlines(keepends=True)
            june = next(i for i, r in enumerate(rows) if r.startswith(text_from))
            july = next(i for i, r in enumerate(rows) if r.startswith("IN-REV,Revenue from operations,2024-07,"))
            rows[june] = rows[june].replace(rows[june].split(",")[3], str(Decimal(rows[june].split(",")[3]) + 1000))
            rows[july] = rows[july].replace(rows[july].split(",")[3], str(Decimal(rows[july].split(",")[3]) - 1000))
            path.write_bytes("".join(rows).encode("utf-8"))
            result = pipeline.run(load_settings(data_dir=data, output_dir=Path(tmp, "out")))
        self.assert_stopped(result, "2 normalise", "acquisition_note_agrees")
        stops = [i for i in result.issues if i.severity == "STOP"]
        self.assertEqual([s.category for s in stops], ["pre_acquisition_profit_differs"])
        self.assertEqual(stops[0].amount, Decimal("1000.00"))

    def test_note_that_does_not_add_up_stops(self):
        result, stops = run_with_change(self, "acquisition_note.md", "**678,000,000**", "**679,000,000**")
        self.assert_stopped(result, "2 normalise", "acquisition_note_agrees")
        self.assertEqual([s.category for s in stops], ["acquisition_note_does_not_add_up"])
        self.assertEqual(stops[0].line, 14)

    def test_note_and_entities_disagree_on_ownership(self):
        result, stops = run_with_change(self, "acquisition_note.md", "80% of the equity", "75% of the equity")
        self.assert_stopped(result, "2 normalise", "acquisition_note_agrees")
        self.assertIn("75", stops[0].message)

    def test_note_with_unknown_table_line_stops(self):
        result, stops = run_with_change(self, "acquisition_note.md", "| Equity share capital |", "| Share capital and premium |")
        self.assert_stopped(result, "1 load", "inputs_readable")
        self.assertIn("do not recognise", stops[0].message)

    def test_note_with_indian_digit_grouping_stops(self):
        result, stops = run_with_change(self, "acquisition_note.md", "| 250,000,000 |", "| 25,00,00,000 |")
        self.assert_stopped(result, "1 load", "inputs_readable")
        self.assertIn("is not an amount", stops[0].message)

    def test_wrong_columns_stop(self):
        result, stops = run_with_change(self, "tb_uk.csv", "nominal_code,description", "code,description")
        self.assert_stopped(result, "1 load", "inputs_readable")
        self.assertEqual(stops[0].category, "unexpected_columns")

    def test_tb_row_missing_from_monthly_ledger_stops(self):
        result, stops = run_with_change(self, "tb_in.csv", "IN-TXE,Tax expense", "IN-TAXX,Tax expense")
        self.assert_stopped(result, "2 normalise", "monthly_figures_agree")
        self.assertEqual(stops[0].category, "monthly_ledger_not_in_tb")

    def test_bom_and_blank_lines_are_handled(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp, "data")
            shutil.copytree(SETTINGS.data_dir, data)
            path = data / "tb_uk.csv"
            path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes().replace(b"1200,Bank", b"\r\n1200,Bank", 1))
            log = IssueLog()
            inputs = load_inputs(load_settings(data_dir=data), log)
        self.assertEqual(log.stop_count(), 0)
        refs = [str(r.ref) for r in inputs.tb_rows["UK"][:2]]
        self.assertEqual(refs, ["tb_uk.csv:L3", "tb_uk.csv:L4"])  # line 2 is now blank and skipped


if __name__ == "__main__":
    unittest.main()
