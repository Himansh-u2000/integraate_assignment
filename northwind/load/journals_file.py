"""adjustments.json: the manual journals, read for shape only.

Values (dates, amounts, accounts) are checked in stage 4. Each journal keeps the
line in the file where its id is written, and each journal line the line of its
"account" key, so issues can point at the exact place.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from ..gates import IssueLog
from ..model import SourceRef
from .jsonfile import object_keys_ok, read_json

STAGE = "1 load"
TOP_REQUIRED = ("entries",)
TOP_OPTIONAL = ("batch", "period", "note")
ENTRY_KEYS = ("id", "entity", "date", "description", "prepared_by", "lines")
LINE_REQUIRED = ("account", "debit", "credit")
LINE_OPTIONAL = ("memo",)
_JOURNAL_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,31}")


@dataclass(frozen=True)
class RawJournalLine:
    account: str
    debit: str
    credit: str
    memo: str | None
    ref: SourceRef  # adjustments.json:L14#JE-001/1


@dataclass(frozen=True)
class RawJournal:
    id: str
    entity: str
    date: str
    description: str
    prepared_by: str  # kept for the record; never written to any output
    lines: tuple[RawJournalLine, ...]
    ref: SourceRef  # adjustments.json:L7#JE-001


@dataclass(frozen=True)
class RawJournalBatch:
    file: str
    batch: str | None
    period: str | None
    note: str | None
    journals: tuple[RawJournal, ...]


def read_journals(path: Path, log: IssueLog) -> RawJournalBatch | None:
    name = path.name
    document = read_json(path, log)
    if document is None:
        return None
    problems: list[str] = []
    if not object_keys_ok(document, TOP_REQUIRED, TOP_OPTIONAL, "the top level", problems):
        return _fail(name, problems, log)
    for key in TOP_OPTIONAL:
        if key in document and not isinstance(document[key], str):
            problems.append(f"{key} must be text")
    entries = document["entries"]
    if not isinstance(entries, list):
        problems.append("entries must be a list")
        return _fail(name, problems, log)

    text = path.read_text(encoding="utf-8-sig")
    journals: list[RawJournal] = []
    seen: set[str] = set()
    for index, entry in enumerate(entries, start=1):
        where = f"entry {index}"
        if not object_keys_ok(entry, ENTRY_KEYS, (), where, problems):
            continue
        strings_ok = True
        for key in ENTRY_KEYS[:-1]:
            if not isinstance(entry[key], str):
                problems.append(f"{where}: {key} must be text")
                strings_ok = False
        if not strings_ok:
            continue
        journal_id = entry["id"]
        if not _JOURNAL_ID.fullmatch(journal_id):
            problems.append(f"{where}: id {journal_id!r} must be letters, digits and dashes")
            continue
        if journal_id in seen:
            problems.append(f"journal id {journal_id} is used twice")
            continue
        seen.add(journal_id)
        lines_value = entry["lines"]
        if not isinstance(lines_value, list) or not lines_value:
            problems.append(f"{journal_id}: lines must be a non-empty list")
            continue
        id_line, account_lines = _locate(text, journal_id, len(lines_value))
        lines: list[RawJournalLine] = []
        for number, line in enumerate(lines_value, start=1):
            line_where = f"{journal_id} line {number}"
            if not object_keys_ok(line, LINE_REQUIRED, LINE_OPTIONAL, line_where, problems):
                continue
            if not all(isinstance(line[key], str) for key in line):
                problems.append(f"{line_where}: every value must be text")
                continue
            ref = SourceRef(name, account_lines[number - 1] if account_lines else None, f"{journal_id}/{number}")
            lines.append(RawJournalLine(line["account"], line["debit"], line["credit"], line.get("memo"), ref))
        if len(lines) == len(lines_value):
            journals.append(
                RawJournal(
                    id=journal_id,
                    entity=entry["entity"],
                    date=entry["date"],
                    description=entry["description"],
                    prepared_by=entry["prepared_by"],
                    lines=tuple(lines),
                    ref=SourceRef(name, id_line, journal_id),
                )
            )
    if problems:
        return _fail(name, problems, log)
    return RawJournalBatch(name, document.get("batch"), document.get("period"), document.get("note"), tuple(journals))


def _locate(text: str, journal_id: str, line_count: int) -> tuple[int | None, list[int] | None]:
    """The file line of the journal's id, and of each of its "account" keys.

    Found by searching the text; if the search is not clear-cut, the journal is
    cited by its key alone (adjustments.json#JE-001), which is still exact.
    """
    id_pattern = re.compile(r'"id"\s*:\s*"' + re.escape(journal_id) + '"')
    found = list(id_pattern.finditer(text))
    if len(found) != 1:
        return None, None
    start = found[0].start()
    following = re.compile(r'"id"\s*:').search(text, found[0].end())
    end = following.start() if following else len(text)
    id_line = text.count("\n", 0, start) + 1
    accounts = [text.count("\n", 0, m.start()) + 1 for m in re.finditer(r'"account"\s*:', text[:end]) if m.start() > start]
    return id_line, accounts if len(accounts) == line_count else None


def _fail(name: str, problems: list[str], log: IssueLog) -> None:
    for problem in problems:
        log.stop_issue(stage=STAGE, category="journal_file_unreadable", message=f"{name}: {problem}.", file=name)
    return None
