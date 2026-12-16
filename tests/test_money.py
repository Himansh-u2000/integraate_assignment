import unittest
from decimal import Decimal, FloatOperation, localcontext

from northwind.money import MoneyRules, parse_amount, parse_grouped_amount
from northwind.settings import load_settings

RULES = MoneyRules.from_settings(load_settings())


class ParseAmountTest(unittest.TestCase):
    def test_reads_plain_amounts_exactly(self):
        self.assertEqual(parse_amount("4875000.00"), Decimal("4875000.00"))
        self.assertEqual(parse_amount("-1060000.00"), Decimal("-1060000.00"))
        self.assertEqual(parse_amount("83.21"), Decimal("83.21"))
        self.assertEqual(parse_amount(" 12 "), Decimal("12"))

    def test_refuses_anything_that_is_not_plain_digits(self):
        for text in ["", "  ", "1,234.00", "1e5", "12.", ".5", "abc", "+5", "--1", "NaN", "Infinity", "١٢"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse_amount(text)

    def test_refuses_floats(self):
        with self.assertRaises(TypeError):
            parse_amount(0.1)


class ParseGroupedAmountTest(unittest.TestCase):
    def test_reads_thousands_commas(self):
        self.assertEqual(parse_grouped_amount("690,000,000"), Decimal("690000000"))
        self.assertEqual(parse_grouped_amount("1,234.50"), Decimal("1234.50"))
        self.assertEqual(parse_grouped_amount("678000000"), Decimal("678000000"))

    def test_refuses_commas_in_the_wrong_places(self):
        for text in ("69,00,00,000", "6900,000", "1,23", ",100", "100,", "1,,000"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_grouped_amount(text)


class ReportRoundingTest(unittest.TestCase):
    def test_half_up_to_two_places(self):
        self.assertEqual(RULES.report(Decimal("2.345")), Decimal("2.35"))
        self.assertEqual(RULES.report(Decimal("2.335")), Decimal("2.34"))
        self.assertEqual(RULES.report(Decimal("-2.345")), Decimal("-2.35"))
        self.assertEqual(RULES.report(Decimal("2.344999")), Decimal("2.34"))

    def test_never_shows_negative_zero(self):
        self.assertEqual(RULES.fmt(Decimal("-0.001")), "0.00")

    def test_never_uses_an_exponent(self):
        self.assertEqual(RULES.fmt(Decimal("1E+7")), "10000000.00")

    def test_refuses_floats(self):
        with self.assertRaises(TypeError):
            RULES.report(2.345)


class ArithmeticContextTest(unittest.TestCase):
    def test_floats_cannot_sneak_into_the_maths(self):
        with localcontext(RULES.context()):
            with self.assertRaises(FloatOperation):
                Decimal(0.1)
            with self.assertRaises(FloatOperation):
                Decimal("3.5") < 3.7

    def test_division_is_fixed_at_34_digits(self):
        # US cash (tb_us.csv:L2) at the GBP/USD closing rate (fx_rates.csv:L6).
        with localcontext(RULES.context()):
            gbp = parse_amount("4875000.00") / parse_amount("1.2530")
        self.assertEqual(gbp, Decimal("3890662.410215482841181165203511572"))
        self.assertEqual(RULES.fmt(gbp), "3890662.41")


if __name__ == "__main__":
    unittest.main()
