"""Encoders for output files: the same bytes on every machine.

Rules: UTF-8, LF line endings, a fixed order, and no floats anywhere. Amounts are
written exactly as the Decimal the caller passes; the caller decides rounding.
"""

from __future__ import annotations

import csv
import io
import json
from decimal import Decimal
from pathlib import Path


def encode_csv(header: list[str], rows: list[list[str]]) -> bytes:
    """CSV text. Every cell must already be text, so amounts are formatted on purpose."""
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    for row in [header, *rows]:
        for cell in row:
            if not isinstance(cell, str):
                raise TypeError(f"CSV cells must be text (format amounts first), got {type(cell).__name__}: {cell!r}")
        writer.writerow(row)
    return buffer.getvalue().encode("utf-8")


def encode_json(document: object) -> bytes:
    """JSON text with Decimals written as exact numbers, e.g. 1625000.00.

    Python's json module cannot write a Decimal without turning it into a
    float first, so this small encoder writes the number text itself.
    """
    return (_encode(document, 0) + "\n").encode("utf-8")


def write_bytes(path: Path, data: bytes) -> None:
    Path(path).write_bytes(data)


def _encode(value: object, level: int) -> str:
    inner = "  " * (level + 1)
    outer = "  " * level
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, float):
        raise TypeError(f"floats are not allowed in outputs: {value!r}")
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError(f"amount is not a finite number: {value!r}")
        return format(value.copy_abs() if value.is_zero() else value, "f")
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, dict):
        if not value:
            return "{}"
        items = []
        for key, item in value.items():
            if not isinstance(key, str):
                raise TypeError(f"JSON keys must be text, got {key!r}")
            items.append(f"{inner}{json.dumps(key, ensure_ascii=False)}: {_encode(item, level + 1)}")
        return "{\n" + ",\n".join(items) + "\n" + outer + "}"
    if isinstance(value, (list, tuple)):
        if not value:
            return "[]"
        return "[\n" + ",\n".join(inner + _encode(item, level + 1) for item in value) + "\n" + outer + "]"
    raise TypeError(f"cannot write {type(value).__name__} to JSON: {value!r}")
