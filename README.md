# Northwind Group consolidation (FY2024, GBP)

Bundle ID: NWG-D0BC

Consolidates Northwind Inc. (US, USD), Northwind UK Ltd (GBP, 100%) and Northwind India Pvt Ltd (INR, 80% from 1 July 2024) into GBP statements for the year ended 31 December 2024. Every figure is made by code and traces back to source rows.

> **Status: all eight steps built.** The run checks and fingerprints every input, reads the three trial balances into one shape (debit = plus, credit = minus), checks that each balances, cuts India's income and expense at 1 July 2024, gives every line a group account, checks the 20 manual journals (posted, rejected or held), translates every line into GBP at the rates in `fx_rates.csv` (no other rates are ever used), consolidates (intercompany, investments, goodwill, non-controlling interest, opening equity, with a subledger check), and builds the statements and control figures, checking them before anything is written. A separate, optional agent layer investigates open issues and proposes decisions for a human. Design: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). The agent layer has passed scripted tests and full live runs with GLM 5.3; the last one is saved in `agent_runs/` and replays with no key ([VALIDATION.md](VALIDATION.md), section 5).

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

## The agent layer (optional)

`run`, `explain` and `verify` never use an AI. The agent layer is separate: it investigates the open issues an accountant would look into (a mapping, a held journal, a possible repeat, the subledger gaps, the odd booking rate) and proposes one action from a fixed menu. A proposal changes nothing until a person approves it.

```
python -m northwind agent-check              # a small, real test of each model and key
python -m northwind investigate              # writes agent_runs/proposals.json
python -m northwind approve                  # list the proposals
python -m northwind approve P-003 --by "Your Name"
python -m northwind run                      # the next run uses the approved decision
```

Models (in `config/agent.toml`): Gemini 4 Hydrogen (Gemini Interactions API), with GLM 5.3 through OpenRouter as the fallback. Put the keys in a `.env` file in this folder (it is git-ignored), or in the environment:

```
GEMINI_API_KEY=...
OPENROUTER_API_KEY=...
```

Use a paid Gemini key for client data: Google's terms say the free tier is used to improve its products. Every request and answer is saved in `agent_runs/runs/` (no key is saved). A saved run is replayed, with no model call, while the data, decisions and settings are unchanged and the code sends exactly the saved requests; `investigate --replay` never calls a model, `--fresh` always does, and `--dry-run` only says what would happen.

The saved live run used GLM 5.3 only (`config/agent_glm.toml`). To rebuild its `proposals.json` with no key and no model call:

```
python -m northwind investigate --agent-config config/agent_glm.toml --replay
```

To look at the results, the issues and the agent's proposals in a browser, run `python dashboard/build_dashboard.py` and open `dashboard/northwind_dashboard.html` ([dashboard/README.md](dashboard/README.md)).

**The dashboard is extra: the brief does not ask for it.** I added it for my own understanding of the data, because the output JSON files are hard to audit by eye. It only reads the data and output files: it never changes them, and no figure comes from it. An AI helper agent built it and I checked it in a browser ([transcript](transcripts/session-2-subagent-dashboard.md)).

## Test

```
python -m unittest discover -s tests -t . -v
python validation/hand_check.py
```

`hand_check.py` recomputes the control figures from the raw files with its own short code (no engine code) and compares them with `output/`.

## Where things are

| Path | What |
|---|---|
| `Integraate_Assignment/` | The original data bundle. Never edited. |
| `config/settings.toml` | Precision, rounding, financial year, input file list, group account roles, the investment accounts, the intercompany and subledger settings, the two emailed assumptions (each can be switched off), and where each account appears in the statements |
| `decisions/decisions.json` | Human-approved fixes: `map_account`, `post_journal`, `hold_journal` (empty so far; format in `northwind/load/decisions_file.py`). `approve` adds to it |
| `config/agent.toml` | The agent layer: models in fallback order, budgets, which issues it works on, privacy settings. `config/agent_glm.toml` is the same with GLM 5.3 only |
| `agent_runs/` | `proposals.json`, and every request and answer of each investigation (written by `investigate`; the saved live run is committed) |
| `dashboard/` | Extra, not asked for by the brief: a read-only page I used to audit the results in a browser |
| `northwind/` | The engine; `northwind/agent/` is the agent layer |
| `tests/` | Tests |
| `output/` | Generated files |
| `docs/ARCHITECTURE.md` | The design |
| `DECISIONS.md` | The main design decisions, the options and what the AI suggested |
| `VALIDATION.md` | The checks, the independent recomputation, and the AI's mistakes with the commits that fixed them |
| `REFLECTION.md` | One page: 3 months against 12 hours, where it breaks at scale, what is underestimated |
| `validation/` | `hand_check.py`, and the saved record of a live agent attempt |
| `transcripts/` | The full AI sessions, with only secrets and personal data redacted (see its README) |
