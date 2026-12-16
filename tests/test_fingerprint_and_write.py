import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from northwind.fingerprint import code_fingerprint, text_fingerprint
from northwind.write import encode_csv, encode_json


class FingerprintTest(unittest.TestCase):
    def test_line_endings_do_not_change_the_fingerprint(self):
        with tempfile.TemporaryDirectory() as tmp:
            lf = Path(tmp, "lf.csv")
            crlf = Path(tmp, "crlf.csv")
            lf.write_bytes(b"a,b\n1,2\n")
            crlf.write_bytes(b"a,b\r\n1,2\r\n")
            self.assertEqual(text_fingerprint(lf), text_fingerprint(crlf))

    def test_any_content_change_changes_the_fingerprint(self):
        with tempfile.TemporaryDirectory() as tmp:
            before = Path(tmp, "a.csv")
            after = Path(tmp, "b.csv")
            before.write_bytes(b"a,b\n1,2\n")
            after.write_bytes(b"a,b\n1,3\n")
            self.assertNotEqual(text_fingerprint(before), text_fingerprint(after))

    def test_code_fingerprint_is_stable(self):
        first = code_fingerprint()
        self.assertEqual(first, code_fingerprint())
        self.assertEqual(len(first), 64)


class CsvWriterTest(unittest.TestCase):
    def test_uses_utf8_and_lf_only(self):
        data = encode_csv(["a", "b"], [["1", "é"]])
        self.assertEqual(data, "a,b\n1,é\n".encode("utf-8"))
        self.assertNotIn(b"\r", data)

    def test_refuses_cells_that_are_not_text(self):
        with self.assertRaises(TypeError):
            encode_csv(["amount"], [[Decimal("1.00")]])


class JsonWriterTest(unittest.TestCase):
    def test_writes_decimals_exactly_as_numbers(self):
        text = encode_json({"x": Decimal("1625000.00"), "y": None, "z": [1, "a"]}).decode("utf-8")
        self.assertIn('"x": 1625000.00', text)
        self.assertEqual(json.loads(text, parse_float=Decimal)["x"], Decimal("1625000.00"))

    def test_refuses_floats(self):
        with self.assertRaises(TypeError):
            encode_json({"x": 0.1})

    def test_keeps_the_given_key_order_and_ends_with_a_newline(self):
        text = encode_json({"b": 1, "a": 2}).decode("utf-8")
        self.assertLess(text.index('"b"'), text.index('"a"'))
        self.assertTrue(text.endswith("}\n"))
        self.assertNotIn("\r", text)

    def test_never_writes_negative_zero(self):
        self.assertEqual(encode_json(Decimal("-0.00")), b"0.00\n")


if __name__ == "__main__":
    unittest.main()
