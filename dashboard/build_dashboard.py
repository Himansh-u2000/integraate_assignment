#!/usr/bin/env python3
"""Build one self-contained, read-only HTML dashboard for the Northwind results.

Standard library only. No network. Reads files directly (no northwind import).
Run:  py dashboard/build_dashboard.py
"""
import csv
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT_FILE = HERE / "northwind_dashboard.html"

DATASETS = [
    ("original", "Original bundle",
     "Integraate_Assignment/Northwind_TakeHome_v2/data", "output", "agent_runs/proposals.json"),
    ("clean", "Clean data",
     "validation/scenarios/clean/data", "validation/scenarios/clean/output", None),
    ("clean_edited", "Clean data, edited",
     "validation/scenarios/clean_edited/data", "validation/scenarios/clean_edited/output", None),
]

JSON_OUT = ["control_figures_hh", "balance_sheet", "profit_and_loss", "changes_in_equity",
            "issues", "lineage", "run_manifest"]
CSV_OUT = ["consolidated_tb", "eliminations"]
TEXT_SUFFIXES = {".csv", ".json", ".md", ".txt"}


def read_text(path):
    text = Path(path).read_text(encoding="utf-8-sig")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def load_json(path):
    # parse_float=str keeps every decimal number exactly as the file wrote it.
    return json.loads(read_text(path), parse_float=str)


def load_csv(path):
    return list(csv.DictReader(io.StringIO(read_text(path), newline="")))


def source_lines(folder):
    files = {}
    for p in sorted(folder.iterdir(), key=lambda q: q.name):
        if p.is_file() and p.suffix.lower() in TEXT_SUFFIXES:
            text = read_text(p)
            lines = text.split("\n")
            if lines and lines[-1] == "":
                lines.pop()
            files[p.name] = lines
    return files


def build_dataset(key, name, data_dir, out_dir, prop_file):
    data_p, out_p = ROOT / data_dir, ROOT / out_dir
    if not out_p.is_dir() or not data_p.is_dir():
        return None
    o = {}
    for n in JSON_OUT:
        f = out_p / (n + ".json")
        o[n] = load_json(f) if f.is_file() else None
    for n in CSV_OUT:
        f = out_p / (n + ".csv")
        o[n] = load_csv(f) if f.is_file() else []
    proposals = None
    if prop_file and (ROOT / prop_file).is_file():
        proposals = load_json(ROOT / prop_file)
    return {"id": key, "name": name, "data_dir": data_dir, "out_dir": out_dir,
            "o": o, "files": source_lines(data_p), "proposals": proposals}


def safe_json(obj):
    s = json.dumps(obj, ensure_ascii=True, separators=(",", ":"))
    return s.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def main():
    sets = [d for d in (build_dataset(*a) for a in DATASETS) if d]
    if not sets:
        raise SystemExit("No data sets found.")
    template = (HERE / "dashboard_template.html").read_text(encoding="utf-8")
    html = template.replace("/*__DATA__*/", safe_json({"datasets": sets}))
    OUT_FILE.write_bytes(html.encode("utf-8"))
    print("wrote %s (%d bytes, %d data sets)" % (OUT_FILE, OUT_FILE.stat().st_size, len(sets)))


if __name__ == "__main__":
    main()
