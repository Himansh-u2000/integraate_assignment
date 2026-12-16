"""Following a posting back to the input rows it came from."""

from __future__ import annotations

import re

from .model import Posting

_REF = re.compile(r"(.+?):L([0-9]+)(.*)")


def source_rows(ids, index: dict[str, Posting]) -> list[str]:
    """Follow postings back to the input rows they came from, in file and line order."""
    found: set[str] = set()
    seen: set[str] = set()
    stack = list(ids)
    while stack:
        item = stack.pop()
        if item in seen:
            continue
        seen.add(item)
        posting = index.get(item)
        if posting is None:
            found.add(item)  # an input row (or note line), not a posting
            continue
        for parent in posting.derived_from:
            if parent == item:
                found.add(item)  # a trial-balance posting is named after its own row
            else:
                stack.append(parent)
    return sorted(found, key=ref_key)


def ref_key(ref: str) -> tuple:
    """Sort key: file name, then line number as a number (L9 before L10)."""
    match = _REF.fullmatch(ref)
    return (match.group(1), int(match.group(2)), match.group(3)) if match else (ref, 0, "")
