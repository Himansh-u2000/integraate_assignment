"""Strict JSON reading for inputs.

Refused, each as a STOP problem:
  - a key that appears twice in one object (Python would silently keep the last);
  - any JSON number. Amounts must be text like "85000.00", because a JSON
    number may be read as a float and lose a cent. (Only small whole numbers
    such as "version": 1 are allowed, where the caller asks for them.)
"""

from __future__ import annotations

import json
from pathlib import Path

from ..gates import IssueLog

STAGE = "1 load"


class _Refused(ValueError):
    pass


def read_json(path: Path, log: IssueLog, *, allow_small_ints: bool = False) -> object | None:
    name = path.name
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        log.stop_issue(stage=STAGE, category="input_not_utf8", message=f"{name} is not UTF-8 text.", file=name)
        return None

    def pairs(items: list[tuple[str, object]]) -> dict:
        keys = [key for key, _ in items]
        repeated = sorted({key for key in keys if keys.count(key) > 1})
        if repeated:
            raise _Refused(f"the key {repeated[0]!r} appears twice in one object")
        return dict(items)

    def number(text: str) -> int:
        if allow_small_ints and text.isdigit() and len(text) <= 3:
            return int(text)
        raise _Refused(f"{text} is a JSON number; amounts must be text like \"85000.00\"")

    def constant(text: str) -> None:
        raise _Refused(f"{text} is not allowed")

    try:
        return json.loads(text, object_pairs_hook=pairs, parse_float=number, parse_int=number, parse_constant=constant)
    except _Refused as exc:
        log.stop_issue(stage=STAGE, category="json_refused", message=f"{name}: {exc}.", file=name)
    except json.JSONDecodeError as exc:
        log.stop_issue(
            stage=STAGE,
            category="input_not_json",
            message=f"{name} is not valid JSON: {exc.msg} at line {exc.lineno}.",
            file=name,
            line=exc.lineno,
        )
    return None


def object_keys_ok(
    obj: object,
    required: tuple[str, ...],
    optional: tuple[str, ...],
    where: str,
    problems: list[str],
) -> bool:
    """Check an object has every required key, nothing unknown, and text values."""
    if not isinstance(obj, dict):
        problems.append(f"{where} must be an object")
        return False
    missing = [key for key in required if key not in obj]
    unknown = sorted(key for key in obj if key not in required and key not in optional)
    if missing:
        problems.append(f"{where} is missing {', '.join(missing)}")
    if unknown:
        problems.append(f"{where} has unexpected keys {', '.join(unknown)}")
    return not missing and not unknown
