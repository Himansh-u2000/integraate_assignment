# Northwind Group consolidation (FY2024, GBP)

Bundle ID: NWG-D0BC

Consolidates Northwind Inc. (US, USD), Northwind UK Ltd (GBP, 100%) and Northwind India Pvt Ltd (INR, 80% from 1 July 2024) into GBP statements for the year ended 31 December 2024. Every figure is made by code and traces back to source rows.

> **Build status: step 5 of 8.** The run checks and fingerprints every input, reads the three trial balances into one shape (debit = plus, credit = minus), checks that each balances, cuts India's income and expense at 1 July 2024, gives every line a group account, checks the 20 manual journals (posted, rejected or held), translates every line into GBP at the rates in `fx_rates.csv` (no other rates are ever used), and consolidates: intercompany, investments, goodwill, non-controlling interest and opening equity, with a subledger check. It writes `issues.json`, `eliminations.csv` and `run_manifest.json`. The statements arrive in later steps. Design: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Requirements

Python 3.11 or newer. Standard library only: nothing to install.

## Run

```
python -m northwind run
```

On Windows, if `python` is not found, use `py -m northwind run`.

Outputs go to `output/`. Exit code 0 means the run completed; 1 means a check stopped it (see `output/issues.json`); 2 means the settings file is missing or wrong.

## Test

```
python -m unittest discover -s tests -t . -v
```

## Where things are

| Path | What |
|---|---|
| `Integraate_Assignment/` | The original data bundle. Never edited. |
| `config/settings.toml` | Precision, rounding, financial year, input file list, group account roles, the investment accounts, the intercompany and subledger settings, and the two emailed assumptions (each can be switched off) |
| `decisions/decisions.json` | Human-approved fixes: `map_account`, `post_journal`, `hold_journal` (empty so far; format in `northwind/load/decisions_file.py`) |
| `northwind/` | The engine |
| `tests/` | Tests |
| `output/` | Generated files |
| `docs/ARCHITECTURE.md` | The design |
