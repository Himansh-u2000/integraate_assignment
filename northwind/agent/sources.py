"""Read-only views of the inputs for the agent's tools.

Nothing here can write. Every row keeps its file and line, so anything the
agent cites can be checked. Before data reaches a model:
  - names of people (prepared_by) become stable pseudonyms: person-1, person-2;
  - free text is wrapped in Text, and the text guard decides what is shown.
"""

from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass

from ..gates import IssueLog
from ..load.journals_file import RawJournal, read_journals
from ..settings import Settings
from .config import AgentConfig

JOURNALS_FILE = "adjustments.json"
POLICIES_FILE = "group_policies.md"
CHART_FILE = "group_coa.csv"
# A value like 4100, IN-GST-ITC, GBP, 2024-12-31 or 1240000.00 is data, not
# free text. Anything else (spaces, punctuation) goes through the text guard.
_CODE_LIKE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/+-]{0,31}")
_POLICY_START = re.compile(r"([0-9]+)\.\s")


@dataclass(frozen=True)
class Text:
    """Free text. The guard shows it, or a label in its place.

    capped: a data row field, shown only if at most max_plain_text long.
    reader: written by the client, so the reader labels it. False only for the
    program's own messages (issues.json): the engine never copies
    instruction-like data into them, and they still pass the code scan.
    """

    value: str
    capped: bool = True
    reader: bool = True


def is_free_text(value: str) -> bool:
    return bool(value) and not _CODE_LIKE.fullmatch(value)


class Sources:
    def __init__(self, settings: Settings, config: AgentConfig, journal_status: dict[str, str]) -> None:
        self.settings = settings
        self.config = config
        self.csv_files = tuple(n for n in settings.input_files if n.endswith(".csv"))
        self._rows: dict[str, dict[int, dict[str, str]]] = {}
        batch = read_journals(settings.data_dir / JOURNALS_FILE, IssueLog())
        self.journals: dict[str, RawJournal] = {j.id: j for j in batch.journals} if batch else {}
        self.journal_status = journal_status
        names = sorted({j.prepared_by for j in self.journals.values() if j.prepared_by})
        self.pseudonyms = {name: f"person-{n}" for n, name in enumerate(names, start=1)}
        self.policies = self._read_policies()

    # --- rows -------------------------------------------------------------------

    def rows(self, file: str) -> dict[int, dict[str, str]]:
        if file not in self._rows:
            text = (self.settings.data_dir / file).read_text(encoding="utf-8-sig")
            reader = csv.reader(io.StringIO(text, newline=""))
            header = next(reader, [])
            rows: dict[int, dict[str, str]] = {}
            for cells in reader:
                if cells:
                    rows[reader.line_num] = dict(zip(header, cells))
            self._rows[file] = rows
        return self._rows[file]

    def row_view(self, file: str, line: int) -> dict:
        values = {}
        for column, value in self.rows(file)[line].items():
            if column in self.config.personal_fields:
                values[column] = self.pseudonyms.get(value, "person-?") if value else value
            else:
                values[column] = Text(value) if is_free_text(value) else value
        return {"file": file, "line": line, "values": values}

    def search(self, file: str, text: str) -> list[int]:
        needle = text.casefold()
        return [line for line, row in self.rows(file).items()
                if any(needle in value.casefold() for column, value in row.items() if column not in self.config.personal_fields)]

    # --- journals -----------------------------------------------------------------

    def journal_view(self, journal_id: str) -> dict:
        journal = self.journals[journal_id]
        lines = []
        for line in journal.lines:
            entry = {"line": line.ref.line, "account": line.account, "debit": line.debit, "credit": line.credit}
            if line.memo:
                entry["memo"] = Text(line.memo)
            lines.append(entry)
        return {
            "journal": journal.id,
            "file": JOURNALS_FILE,
            "line": journal.ref.line,
            "entity": journal.entity,
            "date": journal.date,
            "description": Text(journal.description) if journal.description else "",
            "prepared_by": self.pseudonyms.get(journal.prepared_by, "person-?"),
            "status_in_this_run": self.journal_status.get(journal.id, "unknown"),
            "lines": lines,
        }

    def journal_lines(self, journal_id: str) -> set[int]:
        journal = self.journals[journal_id]
        return {journal.ref.line, *(line.ref.line for line in journal.lines)}

    # --- policies -------------------------------------------------------------------

    def _read_policies(self) -> dict[int, tuple[int, str]]:
        policies: dict[int, tuple[int, list[str]]] = {}
        current = None
        text = (self.settings.data_dir / POLICIES_FILE).read_text(encoding="utf-8-sig")
        for number, line in enumerate(text.splitlines(), start=1):
            match = _POLICY_START.match(line)
            if match:
                current = int(match.group(1))
                policies[current] = (number, [line])
            elif current is not None and line.strip():
                policies[current][1].append(line)
        return {n: (start, "\n".join(lines)) for n, (start, lines) in policies.items()}

    # --- checks used by the validator -------------------------------------------------

    def exists(self, file: str, line: int) -> bool:
        if file in self.csv_files:
            return line in self.rows(file)
        if file == JOURNALS_FILE:
            return any(line in self.journal_lines(j) for j in self.journals)
        if file == POLICIES_FILE:
            return any(start == line for start, _ in self.policies.values())
        return False

    def mentions(self, file: str, line: int, token: str) -> bool:
        """Does this row name the account or journal a proposal changes?"""
        if file in self.csv_files:
            return token in self.rows(file).get(line, {}).values()
        if file == JOURNALS_FILE:
            for journal in self.journals.values():
                if line in self.journal_lines(journal.id):
                    return token == journal.id or any(token == l.account for l in journal.lines)
        return False

    def entity_accounts(self, entity: str) -> set[str]:
        """Every local account an entity uses: trial balance, map file and journals."""
        accounts = {l.account for j in self.journals.values() if j.entity == entity for l in j.lines}
        for file in (f"tb_{entity.lower()}.csv", f"map_{entity.lower()}.csv"):
            if file in self.csv_files:
                # The first column of a trial balance or map file is the local account code.
                accounts.update(next(iter(row.values())) for row in self.rows(file).values())
        return accounts
