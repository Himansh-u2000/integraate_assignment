# Northwind Group consolidation (FY2024, GBP)

Bundle ID: NWG-D0BC

Consolidates Northwind Inc. (US, USD), Northwind UK Ltd (GBP, 100%) and Northwind India Pvt Ltd (INR, 80% from 1 July 2024) into GBP statements for the year ended 31 December 2024. Every figure is made by code and traces back to source rows.

> **Build status: step 6 of 8.** The run checks and fingerprints every input, reads the three trial balances into one shape (debit = plus, credit = minus), checks that each balances, cuts India's income and expense at 1 July 2024, gives every line a group account, checks the 20 manual journals (posted, rejected or held), translates every line into GBP at the rates in `fx_rates.csv` (no other rates are ever used), consolidates (intercompany, investments, goodwill, non-controlling interest, opening equity, with a subledger check), and builds the statements and control figures, checking them before anything is written. The agent layer and the documents come next. Design: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Requirements

Python 3.11 or newer. Standard library only: nothing to install.

## Run

```
python -m northwind run
```

On Windows, if `python` is not found, use `py -m northwind run`.

Outputs go to `output/`. Exit code 0 means the run completed; 1 means a check stopped it (see `output/issues.json`; then no statements are written); 2 means the settings file is missing or wrong.

| Output | What |
|---|---|
| `consolidated_tb.csv` | One row per group account: the GBP balance (debit = plus), each company's part and the consolidation part, the postings, any null postings, and the source rows and rate rows |
| `balance_sheet.json`, `profit_and_loss.json`, `changes_in_equity.json` | The statements, with the non-controlling interest and the translation reserve. Each line names its accounts; each total shows its rounding difference; a null line gives its reason |
| `eliminations.csv` | Every consolidation entry, line by line, with the rate, the rule and the source rows it eliminates |
| `issues.json` | Every problem found: file, line, amount, and what the system did (blocked, assumed or flagged) |
| `control_figures_hh.json` | The 12 control figures; `null_reasons` for any null, and `basis` for how each is made |
| `lineage.json` | Every figure down to its postings, and every posting down to its source rows |
| `run_manifest.json` | Fingerprints of every input, the code and every output, and the result of every gate |

Amounts are GBP. Each figure is kept at full precision and rounded once, to 2 places, half-up.

## Check a figure, or the whole output

```
python -m northwind explain total_assets
python -m northwind explain 1100
python -m northwind verify
```

`explain` prints a control figure, an account or a posting down to its rates, rules and source rows. `verify` runs everything again into an empty folder and compares each output with the committed one; it prints `MATCH` if they are the same byte for byte.

## Test

```
python -m unittest discover -s tests -t . -v
```

## Where things are

| Path | What |
|---|---|
| `Integraate_Assignment/` | The original data bundle. Never edited. |
| `config/settings.toml` | Precision, rounding, financial year, input file list, group account roles, the investment accounts, the intercompany and subledger settings, the two emailed assumptions (each can be switched off), and where each account appears in the statements |
| `decisions/decisions.json` | Human-approved fixes: `map_account`, `post_journal`, `hold_journal` (empty so far; format in `northwind/load/decisions_file.py`) |
| `northwind/` | The engine |
| `tests/` | Tests |
| `output/` | Generated files |
| `docs/ARCHITECTURE.md` | The design |
