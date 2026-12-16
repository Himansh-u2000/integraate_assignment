import unittest
from dataclasses import FrozenInstanceError
from decimal import Decimal

from northwind.model import Action, Issue, Posting, Severity, SourceRef


def posting(**changes):
    values = dict(
        id="P-1",
        kind="tb",
        entity="UK",
        group_account="6100",
        currency="GBP",
        amount_local=Decimal("812500.00"),
        amount_gbp=Decimal("812500.00"),
        rule="UK functional currency is GBP",
        derived_from=("tb_uk.csv:L18",),
    )
    values.update(changes)
    return Posting(**values)


class SourceRefTest(unittest.TestCase):
    def test_reads_like_an_address(self):
        self.assertEqual(str(SourceRef("tb_uk.csv", 18)), "tb_uk.csv:L18")
        self.assertEqual(str(SourceRef("adjustments.json", key="JE-016")), "adjustments.json#JE-016")

    def test_needs_a_line_or_a_key(self):
        with self.assertRaises(ValueError):
            SourceRef("tb_uk.csv")
        with self.assertRaises(ValueError):
            SourceRef("tb_uk.csv", 0)

    def test_cannot_be_changed(self):
        ref = SourceRef("tb_uk.csv", 18)
        with self.assertRaises(FrozenInstanceError):
            ref.line = 19

    def test_sorts_by_line_number_not_text(self):
        refs = [SourceRef("tb_uk.csv", 10), SourceRef("tb_uk.csv", 2)]
        self.assertEqual([r.line for r in sorted(refs, key=SourceRef.sort_key)], [2, 10])


class PostingTest(unittest.TestCase):
    def test_a_posting_must_have_a_source(self):
        with self.assertRaises(ValueError):
            posting(derived_from=())

    def test_a_posting_must_name_its_rule(self):
        with self.assertRaises(ValueError):
            posting(rule="")

    def test_a_posting_refuses_floats(self):
        with self.assertRaises(TypeError):
            posting(amount_local=812500.0)

    def test_a_posting_cannot_be_changed(self):
        with self.assertRaises(FrozenInstanceError):
            posting().amount_gbp = Decimal("1")


class IssueTest(unittest.TestCase):
    def test_a_stop_issue_must_block(self):
        with self.assertRaises(ValueError):
            Issue(id="ISS-001", severity=Severity.STOP, stage="2", category="x", message="m", action=Action.FLAGGED)


if __name__ == "__main__":
    unittest.main()
