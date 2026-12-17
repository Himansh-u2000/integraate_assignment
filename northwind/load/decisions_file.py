"""decisions/decisions.json: the changes a human has approved.

This file is the only way anything other than the data, the settings and the
code can change a number. An AI never writes to it: a person adds entries by
hand or with `python -m northwind approve`. Each entry is one action from a short,
fixed menu. Unknown actions or fields stop the run, so a typing mistake can never
be silently ignored.

  {"version": 1, "decisions": [
    {"id": "D-001", "action": "map_account", "entity": "IN", "local_account": "IN-GST-ITC",
     "group_account": "1400", "reason": "...", "approved_by": "..."},
    {"id": "D-002", "action": "post_journal", "journal": "JE-019", "reason": "...", "approved_by": "..."},
    {"id": "D-003", "action": "hold_journal", "journal": "JE-018", "reason": "...", "approved_by": "..."}
  ]}

map_account   use this group account for an entity's local account. Also the way
              to turn off an assumed mapping fix.
post_journal  post a journal the system held as a possible duplicate or for
              instruction-like text. It cannot post a rejected journal.
hold_journal  do not post this journal.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from ..gates import IssueLog
from ..model import SourceRef
from .jsonfile import object_keys_ok, read_json

STAGE = "1 load"
COMMON = ("id", "action", "reason", "approved_by")
OPTIONAL = ("approved_on", "proposal")  # written by the approve command
ACTIONS = {
    "map_account": ("entity", "local_account", "group_account"),
    "post_journal": ("journal",),
    "hold_journal": ("journal",),
}
_DECISION_ID = re.compile(r"D-[0-9]{3}")


@dataclass(frozen=True)
class Decision:
    id: str
    action: str
    params: tuple[tuple[str, str], ...]
    reason: str
    ref: SourceRef  # decisions.json#D-001; approved_by is checked but not copied anywhere

    def get(self, name: str) -> str:
        return dict(self.params)[name]


def read_decisions(path: Path, log: IssueLog) -> tuple[Decision, ...] | None:
    name = path.name
    document = read_json(path, log, allow_small_ints=True)
    if document is None:
        return None
    problems: list[str] = []
    if not object_keys_ok(document, ("version", "decisions"), (), "the top level", problems):
        return _fail(name, problems, log)
    if document["version"] != 1:
        problems.append(f"version {document['version']!r} is not supported (expected 1)")
    entries = document["decisions"]
    if not isinstance(entries, list):
        problems.append("decisions must be a list")
        return _fail(name, problems, log)

    decisions: list[Decision] = []
    for index, entry in enumerate(entries, start=1):
        where = f"decision {index}"
        action = entry.get("action") if isinstance(entry, dict) else None
        if action not in ACTIONS:
            problems.append(f"{where}: action {action!r} is not one of {', '.join(ACTIONS)}")
            continue
        if not object_keys_ok(entry, COMMON + ACTIONS[action], OPTIONAL, where, problems):
            continue
        if not all(isinstance(value, str) and value.strip() for value in entry.values()):
            problems.append(f"{where}: every value must be non-empty text")
            continue
        if not _DECISION_ID.fullmatch(entry["id"]):
            problems.append(f"{where}: id {entry['id']!r} must look like D-001")
            continue
        if any(d.id == entry["id"] for d in decisions):
            problems.append(f"decision id {entry['id']} is used twice")
            continue
        params = tuple((key, entry[key].strip()) for key in ACTIONS[action])
        decisions.append(Decision(entry["id"], action, params, entry["reason"].strip(), SourceRef(name, key=entry["id"])))
    if problems:
        return _fail(name, problems, log)
    return tuple(decisions)


def _fail(name: str, problems: list[str], log: IssueLog) -> None:
    for problem in problems:
        log.stop_issue(stage=STAGE, category="decisions_file_unreadable", message=f"{name}: {problem}.", file=name)
    return None
