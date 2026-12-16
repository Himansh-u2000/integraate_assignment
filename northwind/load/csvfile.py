"""Read a CSV input into frozen rows that remember their line numbers.

Line numbers are physical lines with the header as line 1, as in a text editor.
Columns are found by name, so their order does not matter, but the set of
columns must be exactly the expected one. A file with the wrong columns, or a
row with the wrong number of values, is a STOP problem: if the shape is wrong,
nothing read from the file can be trusted. A byte-order mark (BOM), which some
ERP exports add, is ignored.
"""

from __future__ import annotations

import csv
from pathlib import Path

from ..gates import IssueLog
from ..model import SourceRef, SourceRow

STAGE = "1 load"


def read_csv(path: Path, expected_columns: tuple[str, ...], log: IssueLog) -> tuple[SourceRow, ...]:
    name = path.name
    rows: list[SourceRow] = []
    last_line = 0
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle, strict=True)
            header = next(reader, None)
            if header is None:
                log.stop_issue(stage=STAGE, category="input_empty", message=f"{name} is empty.", file=name)
                return ()
            header = [cell.strip() for cell in header]
            if not _header_ok(name, header, expected_columns, log):
                return ()
            last_line = reader.line_num
            for cells in reader:
                line = last_line + 1
                last_line = reader.line_num
                if all(not cell.strip() for cell in cells):
                    continue  # a blank line is not a row
                if len(cells) != len(header):
                    log.stop_issue(
                        stage=STAGE,
                        category="malformed_row",
                        message=f"{name} line {line} has {len(cells)} values but the header has {len(header)}.",
                        file=name,
                        line=line,
                    )
                    continue
                rows.append(SourceRow(SourceRef(name, line), tuple(zip(header, cells))))
    except UnicodeDecodeError:
        log.stop_issue(stage=STAGE, category="input_not_utf8", message=f"{name} is not UTF-8 text.", file=name)
        return ()
    except csv.Error as exc:
        log.stop_issue(
            stage=STAGE,
            category="input_not_csv",
            message=f"{name} could not be read as CSV after line {last_line}: {exc}.",
            file=name,
            line=last_line + 1,
        )
        return ()
    return tuple(rows)


def _header_ok(name: str, header: list[str], expected: tuple[str, ...], log: IssueLog) -> bool:
    repeated = sorted({column for column in header if header.count(column) > 1})
    missing = [column for column in expected if column not in header]
    unexpected = [column for column in header if column not in expected]
    if not repeated and not missing and not unexpected:
        return True
    parts = []
    if missing:
        parts.append(f"missing {', '.join(missing)}")
    if unexpected:
        parts.append(f"unexpected {', '.join(unexpected)}")
    if repeated:
        parts.append(f"repeated {', '.join(repeated)}")
    log.stop_issue(
        stage=STAGE,
        category="unexpected_columns",
        message=f"{name} does not have the expected columns ({'; '.join(parts)}).",
        file=name,
        line=1,
    )
    return False
