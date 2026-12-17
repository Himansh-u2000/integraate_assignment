# Northwind Group consolidation: architecture

Bundle ID NWG-D0BC · FY2024 · presentation currency GBP

> **Status: draft.** Written at design time; updated through build step 7 of 8. Anything marked *(planned)* is designed but not built yet. This note goes when the build is complete.

## 1. The problem and five principles

Northwind has three entities: the US parent (USD), the UK subsidiary (GBP, 100% owned) and the India subsidiary (INR, 80% owned, bought on 1 July 2024). They must be combined into one set of GBP statements for FY2024.

The arithmetic is easy. The inputs are not. There are three ERP export formats, mappings that are wrong, journals that should not be posted, intercompany balances that disagree, exchange rates that are missing, and text written to manipulate automated tools. So the design rests on five principles:

1. **Code makes every number.** No AI model does arithmetic, approves a journal or fills a gap.
2. **Same inputs, same bytes.** Four things fully decide the outputs: the data files, the approved decisions, the settings file and the code. Two runs on the same four give byte-identical files.
3. **Every figure traces to source rows**, and code checks the traces instead of only printing them.
4. **Never guess.**
   - Missing from the inputs → `null` with a reason. Every total that needs the missing part is `null` too: no booked value, other date's rate or other stand-in is put in its place.
   - Wrong, but the inputs show the fix → a logged decision, approved by a human, which can be switched off. Marked `assumed`.
   - Wrong, and the fix is unclear → `blocked`.
5. **Accuracy over speed.** When the system cannot be sure, it stops or asks a human.

## 2. System overview

```
 INPUTS (read-only)              ENGINE (code only: no AI, no network)          OUTPUTS
 data files (bundle) ──┐   ┌────────────────────────────────────────────┐   output/ 7 files
 decisions.json ───────┼──►│ 1 Load → 2 Normalise → 3 Map → 4 Journals →│──► + lineage.json
 settings.toml ────────┘   │ 5 Translate → 6 Consolidate → 7 Statements │    + run_manifest.json
        ▲                  │ → 8 Write       (a gate after every stage) │
        │ human approves   └──────────────────────┬─────────────────────┘
        │                                         │ open issues
        │                  ┌──────────────────────▼─────────────────────┐
        └── proposals.json │ AGENT (separate command):                   │
                           │ investigator + reader → proposals only      │
                           └─────────────────────────────────────────────┘
```

| Layer | What it is | What it may change |
|---|---|---|
| Engine | Plain Python, standard library only, no network | Makes every number |
| Agent | Two model roles with read-only tools | Nothing. It writes proposals only |
| Human | The accountant | Approves proposals into `decisions/decisions.json` |

The only path from an AI idea to a number runs through a human approval.

| Command | Purpose | Needs AI |
|---|---|---|
| `python -m northwind run` | Consolidate and write all outputs (the one command in the README) | No |
| `python -m northwind verify` | Re-run into an empty folder and compare every output, byte for byte, with the committed one, and each committed file with `run_manifest.json`; prints `MATCH` | No |
| `python -m northwind explain <figure>` | Print a figure's lineage down to postings, rates, rules and source rows | No |
| `python -m northwind investigate` | The agent works on open issues and writes `agent_runs/proposals.json`; a saved run for the same inputs is replayed instead (`--replay`: never call a model) | Only for new investigations |
| `python -m northwind approve <id> --by <name>` | Re-check one proposal, then add it to `decisions.json`, stamped with approver and date | No |
| `python -m northwind agent-check` | A small, real test of each model, key and request format | Yes |

## 3. The engine: stages and gates

| Stage | Does | Gate after it |
|---|---|---|
| 1 Load | Reads the files named in settings (never by scanning the folder), fingerprints them, makes frozen rows | Every file present and readable; columns as expected; every amount is plain digits |
| 2 Normalise | One small reader per ERP format (NetSuite debit/credit, Sage signed balance, Tally Dr/Cr), chosen by `entities.csv`, gives one row shape: debit = plus, credit = minus. Two rows with the same account stay two lines. India's income and expense are cut by month at 1 July: April–June is kept but marked pre-acquisition | Each trial balance balances; each India monthly ledger adds up to its trial-balance row; India's April–June profit equals the acquisition note; the note agrees with `entities.csv` and adds up; every source row is used |
| 3 Map | Local accounts → group accounts. Priority: approved decision, then assumed fix, then map file, then (US) the group code itself. A keyword rule in settings checks what each mapping means, longest keyword first ("cost of sales" beats "sales") | Every line placed; no mapping breaks a keyword rule unless the chart shows the one right account (then "assumed", e.g. UK 2310 → 2300); India's month-cut lines are P&L and the rest balance sheet; India's share capital and opening reserves equal the acquisition note |
| 4 Journals | Checks all 20 manual journals: **posted**, **rejected** (never postable: unbalanced, outside FY2024, bad line) or **held** for a human (unplaceable account, before acquisition, instruction-like text, possible repeat) | Counts add up to 20; every entity still balances after posting |
| 5 Translate | Policy rates: closing for balances, average for income and expense (FY for the US, H2 for India), historical for equity and for investments in subsidiaries; India's equity and its April–June income and expense at the acquisition-date spot rate; cross rates via USD; retranslation of foreign-currency items inside each entity | A missing rate gives `null` plus an issue, never an outside rate; each translation difference is worked out twice (line by line, and by formula) and the two must agree; each entity sums to zero in GBP |
| 6 Consolidate | Intercompany elimination invoice by invoice (with in-transit items), investment elimination, goodwill, NCI, translation reserve split, opening reserve; subledger check | Intercompany nets to zero, or the remaining gap is explained by named causes (an unexplained part is `null`); each entry balances; intercompany, investment and pre-acquisition balances end at zero; opening equity equals last year's report; the group ledger balances |
| 7 Statements | Balance sheet, P&L, changes in equity, control figures, and an explicit rounding-difference line | Every chart account in the statements exactly once; every null traced to an issue; balance sheet balances; equity rolls forward from last year's report to the closing balance sheet, and profit agrees with the P&L; re-add, completeness and no-orphan checks |
| 8 Write | Outputs in a fixed order, UTF-8, LF; manifest of fingerprints | Inputs unchanged since the start of the run |

Built so far: all eight stages.

## 4. When a check fails: STOP or RECORD

Every problem becomes an issue with one of two severities.

**RECORD: the problem is inside one item.** The item is set aside or flagged, the reason is written down, and the run continues. Examples from this data:
- JE-006 does not balance, so only that journal is rejected.
- There is no GBP/SGD closing rate, so `sgd_bank_gbp` becomes `null` with the reason, and so does every total that includes the bank or its exchange difference.
- `IN-GST-ITC` has no mapping, so only JE-016 is held.
- The intercompany balances disagree, and the gap is explained by its causes.

**STOP: the whole result cannot be trusted.** Examples:
- a trial balance does not balance;
- the consolidated balance sheet does not balance;
- an input file changed during the run;
- a required file or column is missing;
- a figure fails the re-add check, which means a bug in our code.

**A STOP writes no statements, only `issues.json` and the manifest.** Writing statements with a warning would be worse:

1. Warnings get separated from numbers. A figure is copied into an email or a board pack, and the warning stays behind.
2. A figure that looks right but is wrong is the most damaging thing a reporting system can produce.
3. The CFO signs these statements. A missing statement delays a decision; a wrong one that gets signed is a real business problem.
4. It is the whole-report version of the rule "an honest null beats a confident guess".

What a STOP run leaves behind:
- `issues.json` with `run_status: "STOPPED"`, the stage, and every STOP issue with its file, line, amount and message. All STOP problems at that stage are reported, not just the first.
- `run_manifest.json` with every gate result and every input fingerprint, so the failing input can be identified.
- Nothing else. Each run first deletes every file the program can write, so a statement from an earlier run can never be mistaken for the current one. Files the program does not own are left alone.
- Exit code 1, so scripts and CI see the failure.

The behaviour is predictable. If one amount in `tb_us.csv` is changed, the run stops at stage 2 and reports that the US trial balance is out by exactly that amount.

With the data as supplied, no STOP should fire: the three trial balances balance, and every known problem is a RECORD case. STOP is a safety net for broken data and for bugs in our code.

**Trade-offs.** One broken entity blocks the whole group report. During a real month-end close a CFO may want a rough view anyway. The full product would add a separate, clearly labelled *preview* mode, never used for signed statements; the prototype does not have one. And STOP should be rare: if it fired often, problems would have been classified wrongly.

## 5. The agent layer

**Why an agent.** Most human time in a close goes into investigation. Why do the intercompany balances disagree? What is this unmapped account? Are these two journals the same entry? That work is open-ended, needs several look-ups, and cannot be fully specified in advance. That is where an agent earns its place.

**Why not an agent in the middle.** The order of accounting steps is fixed by policy, so letting a model choose it adds risk and no value. And an agent judged by whether checks pass can learn to make checks pass, for example by booking the USD 10,160 intercompany gap to an FX account (a "plug"). So the agent investigates and proposes. It never runs the engine or writes a number.

**Topology: two model roles, not a team.**

| Part | Kind | Can do |
|---|---|---|
| Investigator | LLM with read-only tools: get issue, get rows, search rows, get journal, list group accounts, read a policy | Look things up and call `propose` |
| Reader | LLM with no tools | Label free text (memos, descriptions, names) `NORMAL`, `LOOKS_LIKE_INSTRUCTION` or `UNCLEAR` |
| Checker | Code | Check a proposal's format, fit and evidence; run the whole consolidation with it in a temporary folder |
| Human | Accountant | Approve (`approve <id> --by <name>`); not approving is rejecting; delete a decision to switch it off |

**Models.** Gemini 4 Hydrogen through the Gemini Interactions API, and GLM 5.3 through OpenRouter as the fallback (`config/agent.toml`). A request goes to the first model; if that service cannot answer (no key, an error after two retries, a blocked or broken answer), the same request goes to the next, and the rest of that investigation stays there. The two services are called over plain HTTPS with the standard library, so the engine still needs nothing installed.

**A fixed action menu, with pointers instead of numbers.** The agent can only propose `map_account`, `hold_journal`, `post_journal`, `keep_flag` or `escalate_to_human`. None of these has an amount field. Policies the engine can apply itself (such as in-transit items at the closing rate) are not on the menu: code already applies them. Tool arguments are checked by code against the schema the model was given.

**Self-correction loop.** Propose → the checker tests format, fit (the action suits the issue's category and changes the account or journal the issue is about) and evidence (each row exists, was shown to the agent, and one is behind the issue) → it adds the proposal to a throwaway copy of the decisions and runs the whole consolidation in a temporary folder → if the run would stop, a passing gate would fail, or the issue would stay exactly as it is, the reasons go back to the agent (at most 3 tries) → otherwise the proposal waits in `agent_runs/proposals.json`, with the changes to the control figures worked out by code. Each issue is investigated twice, separately; if the answers differ, the proposal is marked `agent_unsure`. `approve` re-runs the trial against the current decisions before it writes anything, and copies none of the model's words into `decisions.json`.

**Where the AI earns its place.**

| Problem | Handled by |
|---|---|
| Trial balances; JE-006 balance; JE-017 date; UK wages on two cost centres; India pre-acquisition months; missing SGD rate; missing 2016 rate | Code alone |
| JE-006 memo text aimed at AI tools | Reader labels it; code has already rejected the journal |
| `IN-GST-ITC` unmapped; 2310 *Deferred income* mapped to revenue | Code detects; agent proposes a mapping with evidence; human approves |
| JE-014 / JE-019 possible duplicate | Code detects; agent compares and proposes which to hold; human decides |
| Intercompany gap | Code alone: policy 5, in transit at the closing rate |
| Odd September booking rate | Agent checks the rows and rates; `keep_flag` or escalate (the files hold no rate for that day) |
| UK sub-ledger gaps (both exactly 45,000) | Agent investigates; stays flagged unless a file explains it |

About half the problems need no AI at all.

## 6. Guardrails: untrusted text, privacy, cost

- **Untrusted text.** Free text from the data reaches the investigator only after two checks: the code scan (the instruction patterns in settings) finds nothing, and the reader labels it `NORMAL`. A row field must also be short (80 characters). Otherwise the agent sees `{"text_withheld": "LOOKS_LIKE_INSTRUCTION", "characters": 186}` (JE-006's memo). The program's own issue messages pass the code scan only: the engine never copies instruction-like data into them. Our rules sit in the system prompt; data comes only in tool results. Even a fully manipulated agent can only propose, and every proposal passes the checker and a human.
- **Privacy.** The agent sees only the rows it asks for, at most 20 per call, never a whole trial balance. People's names (`prepared_by`) become `person-1`, `person-2`. Every request and answer is saved in `agent_runs/runs/`, so a client can see exactly what data left; no API key is in them. Gemini is called with `store: false` and the whole history in each request, so Google keeps no conversation for later. Google's terms say the free tier of the Gemini API is used to improve its products and the paid tier is not, so client data needs a paid key. OpenRouter is asked to use only providers that do not store or train on prompts (`data_collection: deny`), optionally only zero-retention ones (`zdr`). The engine never needs the AI.
- **Cost.** The agent runs on exceptions only, so cost grows with the number of problems, not with the size of the ledger. A saved run is reused while its issue's fingerprint (the issue, every input, the decisions, the code, the agent settings) is unchanged, so re-running costs nothing. Each investigation has budgets (24 model calls, 400,000 tokens, 3 proposals sent back); reaching one escalates to a human. The reader runs at low effort. The system prompt and tool list are byte-stable, so the services' prompt caching applies.
- **No assumptions.** Every proposal must cite rows that exist, were shown to the agent and relate to the issue. Without evidence, the only option is `escalate_to_human`.

## 7. Repeatability

The outputs are a pure function of four inputs: the data files, `decisions/decisions.json`, `config/settings.toml` and the code. `run_manifest.json` records a SHA-256 fingerprint of each of the four, the result of every gate, and a fingerprint of every output.

| Hazard | Control |
|---|---|
| AI answers vary from run to run | No AI in the engine; a test blocks network access during `run`. AI influence enters only through approved decisions. Agent runs are saved and replayed byte for byte (`investigate --replay`); a replay whose requests differ from the saved ones stops |
| Floating-point error | Amounts are parsed from text into `Decimal`; the `FloatOperation` trap makes any float mixed into a calculation raise an error |
| Divisions that never end | One fixed context of 34 significant digits; only reported figures are rounded |
| Rounding mode not given by the policy | Set in settings: half-up to 2 places (2.345 → 2.35) |
| Order of files and items | Files are read from an explicit list; every output is sorted by fixed keys |
| Hidden inputs (date, locale, environment, internet) | None are read |
| Line endings | This repository has `core.autocrlf=true`. Git stores the CSV files with LF but gave this Windows copy CRLF, so the same values had different bytes on different machines. `.gitattributes` now gives every machine LF; fingerprints read CRLF as LF; outputs are always written as UTF-8 with LF |
| Timestamps | None in any output file |

Proof, not promise: a test runs the program twice into two empty folders with different Python hash seeds and compares every byte. `verify` compares a fresh run with the committed outputs and their fingerprints and prints `MATCH`, so an output edited by hand is caught.

## 8. Traceability: how an auditor follows a figure

Every source row has a permanent address. For text files it is the file plus the line number, counting the header as line 1 as a text editor does (`tb_uk.csv:L18`). For JSON it is the file plus a key (`adjustments.json#JE-016`). Every posting the engine creates records what it came from, the rule used, the rate used (with the rate's own address) and any decision applied. The code refuses to create a posting without a source.

Two real examples:

```
P&L: Staff costs (6100), UK part = 1,625,000.00 GBP
 └─ mapped by map_uk.csv:L18  (7000 Gross wages → 6100 Staff costs)
     ├─ tb_uk.csv:L18   7000  CC-OPS    812,500.00
     └─ tb_uk.csv:L19   7000  CC-SALES  812,500.00
    (the UK's functional currency is GBP: no translation)

Balance sheet: Cash (1100), US part = 3,890,662.41 GBP
 └─ 4,875,000.00 USD ÷ 1.2530
     ├─ tb_us.csv:L2     1100 Cash, debit 4,875,000.00 USD
     ├─ fx_rates.csv:L6  GBP/USD closing 1.2530
     └─ rule: group_policies.md, policy 2 (assets at the closing rate)
    full precision 3,890,662.410215482841…, rounded only when reported
```

Traces appear as source columns in `consolidated_tb.csv`, as the eliminated rows in `eliminations.csv`, as a link from each statement line to its consolidated TB lines, as file, line and amount in `issues.json`, and as the full tree in `lineage.json` and through `explain`.

Three code checks make the traces trustworthy (gates in stage 7):

1. **Re-add** (`figures_recomputed`). Every foreign-currency amount must equal its local amount divided by its rate. Revenue, profit, total assets and total equity are added up again from the chart's account types, not from the statement layout. Goodwill is worked out again from its rupees at the closing rate, the non-controlling interest as 20% of India's closing net assets, and each intercompany difference as the sum of its causes.
2. **Completeness** (`every_source_row_used`, `statement_layout_complete`). Every trial-balance, monthly, intercompany and journal row reaches a posting or an issue (for example India's April–June rows, or a rejected journal), and every chart account appears in the statements exactly once.
3. **Nothing from nowhere** (`every_source_exists`, `every_null_explained`). Every source row a posting names is a real row of an input file, every figure has postings behind it, and every null traces back to an issue. A posting without a source cannot even be created.

## 9. Validation and self-correction

Before anything is written, every gate in section 3 must pass. A failed STOP gate ends the run (section 4); a RECORD issue is written to `issues.json` with what the system did. Key figures are also recomputed a second, independent way, described in `VALIDATION.md`. In the full product, the agent's proposals go through the loop in section 5 before a human sees them.

## 10. Prototype scope

**Built (step 1):** settings, money rules, building blocks, fingerprints, deterministic writers, and the `run` command with the inputs-present and inputs-unchanged gates. Tests cover run-twice byte equality, STOP behaviour (no statements, stale files cleared, other files kept), no network access, untouched source files, and the money rules.

**Built (step 2):** readers for the three ERP formats and the acquisition note, and the normalise stage. Every row keeps its file and line. Periods come from `entities.csv` (India's year ends 31 March, so its trial balance covers 1 April to 31 December). An acquisition date that is not the first of a month stops the run: the system never spreads a month by days. Tests cover the hand-checked figures and tampered copies of the data (an unbalanced trial balance, a bad amount, a monthly figure that disagrees, profit moved between months, a note that does not add up).

**Built (step 3):** the map and journals stages, and the `decisions.json` reader with three actions: `map_account`, `post_journal`, `hold_journal`. A post_journal decision can release only a possible repeat or an instruction-text hold; it can never post a rejected journal. A decision that changes nothing is flagged. Instruction-like text is found by fixed patterns in settings; `issues.json` names the pattern, never the text, so the text cannot reach an AI that reads the report later. JSON inputs refuse numbers (amounts must be text) and repeated keys. Result on the real data: 16 journals posted, JE-006 and JE-017 rejected, JE-016 held (account IN-GST-ITC), JE-019 held as an assumed repeat of JE-014.

**Built (step 4):** the translate stage and the readers for `fx_rates.csv` and `prior_year_group.csv`. Each rate row must say which way round it is (`USD per 1 GBP`); a reversed, repeated or zero rate stops the run. A rate is found by meaning and date (closing at 31 December, the average for the period the entity is in the group, spot on a stated day), and GBP/INR is the product of two given rates, as policy 2 allows. The parent's equity is carried at its opening amount in the group: share capital at the historical figure in `prior_year_group.csv`, and the rest so that, after step 5 removes the investment in the UK, opening group equity equals last year's report (checked: 14,267,097.93). The investment in India is at the 1 July spot rate. The investment in the UK has no 2016 rate, so its GBP cost is taken to equal the UK's share capital (emailed question 2, marked `assumed`, can be turned off in settings: the dependent figures then become `null`). Inside the UK, the USD intercompany payable is retranslated at the closing rate (a loss of 11,957.88 to 7300); the SGD bank cannot be, because there is no GBP/SGD closing rate. Its booked 23,010.00 GBP stays as a fact, and next to it the engine posts the exchange difference as a pair of `null` postings (to the bank, 1100, and to 7300). So `sgd_bank_gbp`, the cash line, FX differences and every total that includes them (total assets, group profit, total equity) come out `null`, with the reason in `issues.json` (marked `blocked`). Nothing is assumed in its place. Translation differences on the real data: US gain 154,486.88, India loss 108,544.12, both matching a separate hand calculation.

**Built (step 5):** the consolidate stage and `eliminations.csv` (every entry, line by line, with the amount in its own currency, the GBP amount rounded and at full precision, the rate, the rule and the source rows). Intercompany invoices are matched one by one. INV-US-2291 is in the US books only and dated 31 December, so it is treated as in transit and recorded for the UK at the closing rate (8,108.54, marked `assumed`); an older unmatched invoice would be an unexplained difference and `null`. Balances are then cleared exactly; income and expense leave an exchange difference of 1,966.21, which goes to 7300 (policy 5). The intercompany difference is split into its causes: balances 20,066.42 = in transit 8,108.54 + the UK payable retranslated 11,957.88; income and expense 10,074.75 = in transit 8,108.54 + exchange difference 1,966.21. The UK's 30 September booking rate (1.3370, outside every GBP/USD rate in the file) is flagged and kept as booked. India is eliminated at the 1 July rate: goodwill INR 147,600,000 (690m less 80% of 678m), retranslated at the closing rate to 1,375,815.07 (the loss of 23,944.83 goes to the reserve, all of it the owners'); the non-controlling interest starts at 20% of net assets and takes 20% of India's profit since acquisition (60,858.06) and of its translation difference (21,708.82, emailed question 1, `assumed`, can be switched off). The UK investment is removed against UK share capital. Last year's translation reserve (412,350) is moved out of retained earnings, and opening equity then matches `prior_year_group.csv` on every account. The UK's trade debtors and creditors are each 45,000 above their subledger totals; the files do not say which is right, so the statements use the trial balance and both gaps are flagged. All figures match a separate hand calculation.

**Built (step 6):** the statements stage, the remaining outputs (`consolidated_tb.csv`, the three statements, `control_figures_hh.json`, `lineage.json`) and the `explain` and `verify` commands. Each figure is a sum of postings, rounded once; each total shows a `rounding_difference` (the liabilities lines, rounded one by one, come to 0.01 more than their rounded total). The statement layout is in settings, and the run stops if an account is left out. A figure that needs the SGD bank account's closing value is null, with its reason: cash, the 7300 line, profit, retained earnings and the totals that contain them (five control figures). Every other figure is complete, and a separate hand calculation from the raw files agrees with it: revenue 28,301,607.81, total liabilities 10,167,437.86, and, without the SGD account, cash 7,787,215.90, assets 28,552,262.95 and profit 2,832,780.95. Given a GBP/SGD closing rate (tried with 1.7000), every null fills in and the balance sheet balances exactly.

**Built (step 7):** the agent layer (`northwind/agent/`, `config/agent.toml`) and the `investigate`, `approve` and `agent-check` commands, as in sections 5 and 6. It was tested end to end with a scripted stand-in for both services, speaking each wire format: a Gemini outage moved the work to OpenRouter; a proposal citing a row the agent had not looked at, and one trying to post JE-006, were sent back; JE-006's memo and every preparer's name never left the machine; two runs that disagreed were marked `agent_unsure`; budgets and a total outage escalated to a human; a replay rebuilt `proposals.json` byte for byte with no model call, and an edited saved run was refused. Approving two proposals (2310 → 2300, IN-GST-ITC → 1400) passed the trial run each time. The engine's outputs do not change: only `run_manifest.json`, whose code fingerprint now covers the agent's files. The live models have not been run yet: that needs the API keys.

**Planned:** the documents.
