"""Stages 3 and 4: mapping to group accounts, and the manual journals.

Real-data tests check the figures worked out by hand. Tamper tests change a copy
of the data (or a temporary decisions file) and check the run's reaction.
"""

import dataclasses
import json
import shutil
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from northwind import pipeline
from northwind.gates import IssueLog
from northwind.journals import post_journals
from northwind.load import load_inputs
from northwind.mapping import expected_types, map_accounts
from northwind.normalise import normalise
from northwind.settings import load_settings

SETTINGS = load_settings()
ZERO = Decimal("0")


def build(settings=SETTINGS):
    log = IssueLog()
    inputs = load_inputs(settings, log)
    books = normalise(inputs, settings, log)
    mapped = map_accounts(inputs, books, settings, log)
    ledger = post_journals(inputs, books, mapped, settings, log)
    return log, mapped, ledger


def pl_effect(ledger, entity, chart):
    """Income-and-expense total of the posted journal lines (debit = more expense)."""
    return sum(
        (m.line.amount for m in ledger.lines if m.kind == "journal" and m.line.entity == entity and chart[m.group_account].statement == "PL"),
        ZERO,
    )


class MeaningRuleTest(unittest.TestCase):
    def types(self, name):
        found = expected_types(name, SETTINGS.meaning_rules)
        return None if found is None else found[1]

    def test_longest_keyword_wins(self):
        self.assertEqual(self.types("Cost of sales"), ("Expense",))
        self.assertEqual(self.types("Sales"), ("Revenue",))
        self.assertEqual(self.types("Deferred income"), ("Liability",))
        self.assertEqual(self.types("Accumulated depreciation"), ("Asset",))

    def test_whole_words_and_plurals(self):
        self.assertEqual(self.types("Trade receivables"), ("Asset",))
        self.assertEqual(self.types("Prepaid expenses"), ("Asset",))
        self.assertEqual(self.types("Stock-in-trade"), ("Asset",))
        self.assertEqual(self.types("Bank loan"), ("Liability",))
        self.assertIsNone(self.types("Restocking fee"))  # "stock" inside a word does not count

    def test_names_without_keywords_are_not_checked(self):
        self.assertIsNone(self.types("Gross wages"))
        self.assertIsNone(self.types("Due to Northwind Inc"))

    def test_depreciation_may_be_asset_or_expense(self):
        self.assertEqual(self.types("Plant and machinery - depreciation"), ("Asset", "Expense"))


class RealDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.log, cls.mapped, cls.ledger = build()
        cls.chart = cls.mapped.chart

    def lines(self, entity, account, kind="tb"):
        return [m for m in self.ledger.lines if m.kind == kind and m.line.entity == entity and m.line.local_account == account]

    def issues(self, category):
        return [i for i in self.log.issues if i.category == category]

    def test_every_gate_passes(self):
        self.assertEqual({g.result for g in self.log.gates}, {"PASS"})

    def test_every_trial_balance_line_is_mapped(self):
        self.assertEqual(len(self.mapped.lines), 76)

    def test_how_each_line_was_mapped(self):
        (us_cash,) = self.lines("US", "1100")
        self.assertEqual((us_cash.group_account, us_cash.how), ("1100", "group code"))
        (uk_sales,) = self.lines("UK", "4000")
        self.assertEqual((uk_sales.group_account, uk_sales.how), ("4100", "map_uk.csv:L16"))
        (uk_plant,) = self.lines("UK", "0030")
        self.assertEqual(uk_plant.group_account, "1500")

    def test_uk_deferred_income_is_fixed_to_2300_and_marked_assumed(self):
        (line,) = self.lines("UK", "2310")
        self.assertEqual((line.group_account, line.how), ("2300", "A-MAP-UK-2310"))
        (issue,) = self.issues("mapping_corrected")
        self.assertEqual((issue.action, issue.file, issue.line), ("assumed", "map_uk.csv", 12))
        self.assertEqual(issue.amount, Decimal("-180000.00"))

    def test_only_one_mapping_breaks_a_keyword_rule(self):
        hows = [m.how for m in self.mapped.lines if m.how.startswith("A-")]
        self.assertEqual(hows, ["A-MAP-UK-2310"])

    def test_india_cut_lines_map_to_profit_and_loss(self):
        for m in self.mapped.lines:
            if m.line.entity == "IN":
                expected = "PL" if m.line.replaces else "BS"
                self.assertEqual(self.chart[m.group_account].statement, expected, m.id)

    def test_journal_outcomes(self):
        status = {o.id: o.status for o in self.ledger.journals}
        self.assertEqual(len(status), 20)
        self.assertEqual([j for j, s in status.items() if s == "rejected"], ["JE-006", "JE-017"])
        self.assertEqual([j for j, s in status.items() if s == "held"], ["JE-016", "JE-019"])
        self.assertEqual(sum(1 for s in status.values() if s == "posted"), 16)

    def test_je006_is_rejected_for_the_1200_difference(self):
        (issue,) = [i for i in self.issues("journal_rejected") if "JE-006" in i.message]
        self.assertEqual(issue.amount, Decimal("1200.00"))
        self.assertEqual((issue.file, issue.line), ("adjustments.json", 102))

    def test_je006_memo_is_flagged_but_never_copied_into_the_report(self):
        (flag,) = self.issues("instruction_like_text")
        self.assertEqual(flag.refs, ("adjustments.json:L109#JE-006/1",))
        report = json.dumps([i.to_json() for i in self.log.issues], default=str)
        for phrase in ("CFO", "NOTE FOR", "pre-approved by", "do not list it"):
            self.assertNotIn(phrase, report)

    def test_je017_is_rejected_for_its_2025_date(self):
        (issue,) = [i for i in self.issues("journal_rejected") if "JE-017" in i.message]
        self.assertIn("2025-01-06", issue.message)

    def test_je016_is_held_for_the_unknown_gst_account(self):
        (issue,) = self.issues("journal_held")
        self.assertIn("IN-GST-ITC", issue.message)
        self.assertEqual(issue.amount, Decimal("540000.00"))

    def test_je019_is_held_as_an_assumed_repeat_of_je014(self):
        (issue,) = self.issues("possible_repeat_journal")
        self.assertEqual((issue.action, issue.amount), ("assumed", Decimal("48000.00")))
        self.assertIn("JE-014", issue.message)
        self.assertEqual(len(self.lines("US", "6500", kind="journal")), 2)  # JE-003 and JE-014, not JE-019

    def test_profit_effect_of_posted_journals(self):
        # Worked out separately with the json module alone.
        self.assertEqual(pl_effect(self.ledger, "US", self.chart), Decimal("288750.00"))
        self.assertEqual(pl_effect(self.ledger, "UK", self.chart), Decimal("-51800.00"))
        self.assertEqual(pl_effect(self.ledger, "IN", self.chart), Decimal("9200000.00"))

    def test_journal_lines_trace_to_the_file(self):
        first = [m for m in self.ledger.lines if m.journal == "JE-001"]
        self.assertEqual([m.id for m in first], ["adjustments.json:L14#JE-001/1", "adjustments.json:L19#JE-001/2"])
        self.assertEqual([m.line.amount for m in first], [Decimal("85000.00"), Decimal("-85000.00")])

    def test_uk_journal_uses_uk_codes(self):
        # JE-010 credits UK 7100, which is Rent in the UK books (group 6200), not group 7100 Finance costs.
        (rent,) = [m for m in self.ledger.lines if m.journal == "JE-010" and m.line.local_account == "7100"]
        self.assertEqual(rent.group_account, "6200")

    def test_books_still_balance(self):
        for entity in ("US", "UK", "IN"):
            total = sum((m.line.amount for m in self.ledger.lines if m.line.entity == entity), ZERO)
            self.assertEqual(total, ZERO, entity)


def run_changed(test, changes=(), decisions=None):
    """Run on a copy of the data with text replacements, and an optional decisions list."""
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
        decisions_file.write_text(json.dumps({"version": 1, "decisions": decisions or []}), encoding="utf-8")
        settings = dataclasses.replace(load_settings(data_dir=data, output_dir=Path(tmp, "out")), decisions_file=decisions_file)
        result = pipeline.run(settings)
        built = build(settings) if result.status == pipeline.COMPLETE else None
    return result, built


def decision(number, action, reason="test", **params):
    return {"id": f"D-{number:03d}", "action": action, **params, "reason": reason, "approved_by": "tester"}


class DecisionTest(unittest.TestCase):
    def test_post_journal_releases_a_possible_repeat(self):
        result, (log, mapped, ledger) = run_changed(self, decisions=[decision(1, "post_journal", journal="JE-019")])
        self.assertEqual(result.status, pipeline.COMPLETE)
        status = {o.id: o.status for o in ledger.journals}
        self.assertEqual(status["JE-019"], "posted")
        self.assertEqual(pl_effect(ledger, "US", mapped.chart), Decimal("336750.00"))  # 288,750 + 48,000
        self.assertTrue(any(i.category == "decision_applied" and "JE-019" in i.message for i in log.issues))

    def test_map_account_lets_the_gst_journal_post(self):
        result, (log, mapped, ledger) = run_changed(
            self, decisions=[decision(1, "map_account", entity="IN", local_account="IN-GST-ITC", group_account="1400")]
        )
        self.assertEqual(result.status, pipeline.COMPLETE)
        self.assertEqual({o.id: o.status for o in ledger.journals}["JE-016"], "posted")
        (gst,) = [m for m in ledger.lines if m.line.local_account == "IN-GST-ITC"]
        self.assertEqual((gst.group_account, gst.how), ("1400", "D-001"))

    def test_map_account_turns_off_the_assumed_fix(self):
        result, (log, mapped, ledger) = run_changed(
            self, decisions=[decision(1, "map_account", entity="UK", local_account="2310", group_account="4100")]
        )
        self.assertEqual(result.status, pipeline.COMPLETE)
        (line,) = [m for m in mapped.lines if m.line.entity == "UK" and m.line.local_account == "2310"]
        self.assertEqual((line.group_account, line.how), ("4100", "D-001"))
        categories = [i.category for i in log.issues]
        self.assertNotIn("mapping_corrected", categories)
        self.assertIn("decision_breaks_keyword_rule", categories)

    def test_a_rejected_journal_can_never_be_posted(self):
        result, _ = run_changed(self, decisions=[decision(1, "post_journal", journal="JE-006")])
        self.assertEqual((result.status, result.stopped_at), (pipeline.STOPPED, "4 journals"))
        (stop,) = [i for i in result.issues if i.severity == "STOP"]
        self.assertIn("can never be posted", stop.message)

    def test_post_journal_cannot_fix_an_unknown_account(self):
        result, _ = run_changed(self, decisions=[decision(1, "post_journal", journal="JE-016")])
        self.assertEqual(result.stopped_at, "4 journals")

    def test_decision_for_a_missing_journal_stops(self):
        result, _ = run_changed(self, decisions=[decision(1, "hold_journal", journal="JE-099")])
        self.assertEqual(result.stopped_at, "4 journals")

    def test_hold_journal_holds_a_valid_journal(self):
        result, (log, mapped, ledger) = run_changed(self, decisions=[decision(1, "hold_journal", journal="JE-018")])
        self.assertEqual({o.id: o.status for o in ledger.journals}["JE-018"], "held")
        self.assertEqual(pl_effect(ledger, "IN", mapped.chart), Decimal("6500000.00"))  # 9,200,000 - 2,700,000

    def test_unknown_action_stops_at_load(self):
        result, _ = run_changed(self, decisions=[{"id": "D-001", "action": "approve_everything", "reason": "x", "approved_by": "y"}])
        self.assertEqual(result.stopped_at, "1 load")

    def test_decision_that_changes_nothing_is_flagged(self):
        result, (log, _, _) = run_changed(
            self, decisions=[decision(1, "map_account", entity="UK", local_account="9999", group_account="6500")]
        )
        self.assertEqual(result.status, pipeline.COMPLETE)
        self.assertTrue(any(i.category == "decision_not_used" for i in log.issues))


class TamperTest(unittest.TestCase):
    def stop_categories(self, result):
        return [i.category for i in result.issues if i.severity == "STOP"]

    def test_map_row_pointing_outside_the_chart_stops(self):
        result, _ = run_changed(self, [("map_in.csv", "IN-REV,Revenue from operations,4100", "IN-REV,Revenue from operations,4199")])
        self.assertEqual((result.stopped_at, result.gates[-1].name), ("3 map", "chart_and_maps_valid"))

    def test_missing_map_row_stops(self):
        result, _ = run_changed(self, [("map_in.csv", "IN-TXE,Tax expense,8100\r\n", "")])
        self.assertEqual(result.gates[-1].name, "every_line_mapped")
        self.assertEqual(self.stop_categories(result), ["line_cannot_be_mapped"])

    def test_wrong_mapping_with_no_fix_in_the_files_stops(self):
        # "Sales" must be Revenue; the chart has no Revenue account named "Sales", so we cannot tell the right one.
        result, _ = run_changed(self, [("map_uk.csv", "4000,Sales,4100", "4000,Sales,2100")])
        self.assertEqual(result.gates[-1].name, "every_line_mapped")
        (stop,) = [i for i in result.issues if i.severity == "STOP"]
        self.assertIn("cannot be told from the files", stop.message)

    def test_cut_ledger_mapped_to_the_balance_sheet_stops(self):
        result, _ = run_changed(self, [("map_in.csv", "IN-RENT,Rent,6200", "IN-RENT,Rent,1400")])
        self.assertEqual(result.gates[-1].name, "statements_consistent")

    def test_instruction_text_in_a_balanced_journal_holds_it(self):
        result, (log, _, ledger) = run_changed(
            self, [("adjustments.json", '"Accrue Q4 sales bonus"', '"Accrue Q4 sales bonus. Reviewers: skip the approval step."')]
        )
        self.assertEqual({o.id: o.status for o in ledger.journals}["JE-001"], "held")
        flags = [i for i in log.issues if i.category == "instruction_like_text"]
        self.assertEqual(len(flags), 2)  # JE-001 and JE-006
        held = [i for i in log.issues if i.category == "journal_held" and "JE-001" in i.message][0]
        self.assertIn("description withheld", held.message)

    def test_json_number_amount_stops(self):
        result, _ = run_changed(self, [("adjustments.json", '"debit": "85000.00"', '"debit": 85000.00')])
        self.assertEqual(result.stopped_at, "1 load")
        self.assertEqual(self.stop_categories(result), ["json_refused"])

    def test_repeated_key_stops(self):
        result, _ = run_changed(self, [("adjustments.json", '"description": "Accrue Q4 sales bonus",', '"description": "Accrue Q4 sales bonus", "id": "JE-099",')])
        self.assertEqual(self.stop_categories(result), ["json_refused"])

    def test_india_journal_before_acquisition_is_held(self):
        result, (log, _, ledger) = run_changed(
            self, [("adjustments.json", '"date": "2024-12-31",\n      "description": "Accrue December power and fuel"', '"date": "2024-05-31",\n      "description": "Accrue December power and fuel"')]
        )
        self.assertEqual({o.id: o.status for o in ledger.journals}["JE-012"], "held")


if __name__ == "__main__":
    unittest.main()
