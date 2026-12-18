"""Two commands for an auditor: explain a figure, and verify the outputs.

explain reads lineage.json, after checking that it is the file the last run
wrote (its fingerprint must match run_manifest.json), and prints a figure down
to its postings, rates, rules and source rows.

verify runs the whole consolidation again into an empty folder and compares
every output with the committed one, byte for byte, and each committed file
with the fingerprint in the committed run_manifest.json. MATCH means the
outputs in the repository are exactly what the code makes from the inputs:
none was edited by hand.
"""

from __future__ import annotations

import json
import tempfile
from dataclasses import replace
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from . import pipeline
from .fingerprint import text_fingerprint
from .settings import Settings
from .write import encode_json


class AuditError(Exception):
    """The files needed are missing or do not match the last run."""


def explain(settings: Settings, name: str, full: bool = False) -> str:
    lineage = _load_lineage(settings)
    figures, postings = lineage["figures"], lineage["postings"]
    key = _resolve(name, lineage)
    if key is None:
        control = _control_entry(settings, name)
        if control is not None:
            # encode_json, not json.dumps: the file's amounts are read back as Decimals
            return f"{name} (control figure, from {settings.control_figures_file}):\n{encode_json(control).decode('utf-8').rstrip()}"
        raise AuditError(f"no figure, account or posting called {name!r}. Try a control figure such as total_assets, "
                         "an account such as 1100, or a key from lineage.json")
    if key in postings:
        lines = [f"posting {key}"]
        _posting_tree(key, postings, lines, "  ", full, set())
        return "\n".join(lines)
    figure = figures[key]
    lines = [f"{key}: {figure['label']} = {_amount(figure['amount'])} GBP"]
    if figure["null_postings"]:
        lines.append(f"  null because these postings are null: {', '.join(figure['null_postings'])} (see issues.json)")
    elif figure["amount"] is None:
        reason = (_control_entry(settings, "null_reasons") or {}).get(name)
        lines.append(f"  null: {reason or 'see issues.json'}")
    by_account: dict[str, list[str]] = {}
    for pid in figure["postings"]:
        by_account.setdefault(postings[pid]["group_account"], []).append(pid)
    for code in sorted(by_account):
        account = figures.get(f"account.{code}", {})
        subtotal = _sum([postings[pid]["amount_gbp"] for pid in by_account[code]])
        lines.append(f"  account {code} {account.get('label', '')}: {_amount(subtotal)} GBP (debit = plus), "
                     f"{len(by_account[code])} posting(s)")
        for pid in by_account[code]:
            _posting_line(pid, postings[pid], lines, "    ", full)
    return "\n".join(lines)


def verify(settings: Settings) -> tuple[bool, list[str]]:
    committed = settings.output_dir
    report: list[str] = []
    manifest_path = committed / pipeline.MANIFEST_FILE
    if not manifest_path.is_file():
        return False, [f"{manifest_path} not found: run python -m northwind run first"]
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    ok = True
    for name, expected in sorted(manifest["outputs"].items()):
        path = committed / name
        if not path.is_file():
            ok = False
            report.append(f"MISSING  {name}: listed in run_manifest.json but not in {committed}")
        elif text_fingerprint(path) != expected:
            ok = False
            report.append(f"EDITED   {name}: its content does not match the fingerprint in run_manifest.json")
    with tempfile.TemporaryDirectory() as tmp:
        result = pipeline.run(replace(settings, output_dir=Path(tmp)))
        fresh = {p.name: p for p in Path(tmp).iterdir() if p.is_file()}
        partial = sum(1 for g in result.gates if g.result == 'PASS' and g.not_checked)
        report.append(f"fresh run: {result.status}, {sum(1 for g in result.gates if g.result == 'PASS')} of {len(result.gates)} gates passed"
                      + (f"; {partial} of them could not check everything (see not_checked in run_manifest.json)" if partial else ""))
        names = sorted(set(fresh) | {p.name for p in committed.iterdir() if p.is_file() and p.name in pipeline.known_output_names(settings)})
        for name in names:
            old = committed / name
            if name not in fresh:
                ok = False
                report.append(f"EXTRA    {name}: in {committed} but a fresh run does not write it")
            elif not old.is_file():
                ok = False
                report.append(f"MISSING  {name}: a fresh run writes it but it is not in {committed}")
            elif text_fingerprint(old) != text_fingerprint(fresh[name]):
                ok = False
                report.append(f"DIFFERS  {name}: a fresh run gives different content")
            else:
                report.append(f"same     {name}")
    report.append("MATCH: every output is exactly what the code makes from the inputs" if ok
                  else "NO MATCH: see the lines above")
    return ok, report


def _load_lineage(settings: Settings) -> dict:
    path = settings.output_dir / pipeline.LINEAGE_FILE
    manifest_path = settings.output_dir / pipeline.MANIFEST_FILE
    if not path.is_file() or not manifest_path.is_file():
        raise AuditError(f"{path.name} or {manifest_path.name} not found in {settings.output_dir}: run python -m northwind run first")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("outputs", {}).get(path.name) != text_fingerprint(path):
        raise AuditError(f"{path.name} does not match run_manifest.json, so it may not come from the last run. Run again.")
    return json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)


def _resolve(name: str, lineage: dict) -> str | None:
    figures, postings = lineage["figures"], lineage["postings"]
    if name in lineage["control_figures"]:
        return lineage["control_figures"][name]
    if name in figures or name in postings:
        return name
    if f"account.{name}" in figures:
        return f"account.{name}"
    matches = [key for key in figures if key.split(".", 1)[-1] == name]
    return matches[0] if len(matches) == 1 else None


def _control_entry(settings: Settings, name: str):
    path = settings.output_dir / settings.control_figures_file
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal).get(name)


def _posting_line(pid: str, p: dict, lines: list[str], indent: str, full: bool) -> None:
    local = "" if p["currency"] == "GBP" or p["amount_local"] is None else f" = {_amount(p['amount_local'])} {p['currency']}"
    rate = "" if p["rate"] is None else f" / {p['rate']}" + (f" [{p['rate_ref']}]" if p["rate_ref"] else "")
    lines.append(f"{indent}{pid} ({p['kind']}, {p['entity']}): {_amount(p['amount_gbp'])} GBP{local}{rate}")
    rule = p["rule"] if full or len(p["rule"]) <= 150 else p["rule"][:147] + "..."
    lines.append(f"{indent}  rule: {rule}")
    if p["mapped_by"]:
        lines.append(f"{indent}  mapped by: {p['mapped_by']}")
    lines.append(f"{indent}  source rows: {', '.join(p['source_rows'])}")


def _posting_tree(pid: str, postings: dict, lines: list[str], indent: str, full: bool, seen: set) -> None:
    if pid in seen:
        return
    seen.add(pid)
    _posting_line(pid, postings[pid], lines, indent, full)
    for parent in postings[pid]["derived_from"]:
        if parent in postings and parent != pid:
            _posting_tree(parent, postings, lines, indent + "    ", full, seen)


def _sum(amounts) -> Decimal | None:
    total = Decimal(0)
    for amount in amounts:
        if amount is None:
            return None
        total += Decimal(amount)
    return total


def _amount(value) -> str:
    if value is None:
        return "null"
    return f"{Decimal(value).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):,}"
