# Northwind Group consolidation: architecture

Bundle ID NWG-D0BC · FY2024 · presentation currency GBP

## 1. The problem and five principles

Northwind has three entities: the US parent (USD), the UK subsidiary (GBP, 100% owned) and the India subsidiary (INR, 80% owned, bought on 1 July 2024). They must be combined into one set of GBP statements for FY2024.

The arithmetic is easy; the inputs are not: three ERP formats, wrong mappings, journals that should not be posted, intercompany balances that disagree, missing exchange rates, and text written to manipulate automated tools. Five principles:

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

The engine (plain Python, standard library only, no network) makes every number. The agent changes nothing: it writes proposals. A human approves them into `decisions/decisions.json`, so the only path from an AI idea to a number runs through a human approval.

| Command | Purpose | Needs AI |
|---|---|---|
| `python -m northwind run` | Consolidate and write all outputs (the one command in the README) | No |
| `python -m northwind verify` | Re-run into an empty folder and compare every output byte for byte with the committed one; prints `MATCH` | No |
| `python -m northwind explain <figure>` | Print a figure's lineage down to postings, rates, rules and source rows | No |
| `python -m northwind investigate` | The agent works on open issues and writes `agent_runs/proposals.json`; a saved run is replayed instead | Only for new investigations |
| `python -m northwind approve <id> --by <name>` | Re-check one proposal, then add it to `decisions.json`, stamped with approver and date | No |
| `python -m northwind agent-check` | A small, real test of each model, key and request format | Yes |

## 3. The engine: stages and gates

| Stage | Does | Gate after it |
|---|---|---|
| 1 Load | Reads the files named in settings (never by scanning the folder) and fingerprints them | Every file present; columns as expected; every amount plain digits |
| 2 Normalise | One reader per ERP format (NetSuite debit/credit, Sage signed balance, Tally Dr/Cr) gives one row shape: debit = plus. India's income and expense are cut by month at 1 July | Each trial balance balances; India's monthly ledger agrees with its trial balance and the acquisition note; every row used |
| 3 Map | Local → group accounts: approved decision, then assumed fix, then map file. Keyword rules check each mapping's meaning, longest keyword first | Every line placed; no mapping breaks a keyword rule unless the chart shows the one right account |
| 4 Journals | Each of the 20 manual journals is **posted**, **rejected** (unbalanced, outside FY2024, bad line) or **held** for a human (no mapping, before acquisition, instruction-like text, possible repeat) | Counts add up to 20; every entity still balances |
| 5 Translate | Policy rates: closing for balances, average for income and expense, historical for equity and investments, the 1 July spot rate for India at acquisition; GBP/INR through USD; foreign-currency items inside each entity retranslated | A missing rate gives `null` and an issue; each translation difference is worked out twice (line by line and by formula) and must agree; each entity sums to zero in GBP |
| 6 Consolidate | Intercompany elimination invoice by invoice, investments, goodwill, NCI, translation reserve, opening equity; subledger check | Intercompany nets to zero or is explained by named causes; each entry balances; opening equity equals last year's report; the group ledger balances |
| 7 Statements | Balance sheet, P&L, changes in equity, control figures, rounding-difference lines | Every account in the statements once; every null traced to an issue; the balance sheet balances; equity rolls forward; re-add, completeness and no-orphan checks |
| 8 Write | Outputs in a fixed order, UTF-8, LF, and the manifest | Inputs unchanged since the run started |

## 4. Failure modes

Every problem becomes an issue in `issues.json`, with its file, line and amount, and what the system did: `blocked`, `assumed` or `flagged`.

| Failure mode | Rule | In this data |
|---|---|---|
| Wrong mapping | A keyword rule in settings checks what each mapping means against the group chart. If the chart shows the one right account, the fix is a logged decision marked `assumed`, which can be switched off. An account with no mapping holds every line that needs it. A bank or cash account mapped to a non-cash asset is flagged, not changed | UK 2310 *Deferred income* is mapped to revenue: 180,000 GBP goes to 2300 *Deferred income* instead (`assumed`). `IN-GST-ITC` has no mapping: JE-016 is held |
| Data that does not balance | A trial balance that does not balance stops the run. A journal that does not balance, or is dated outside the year, is rejected | All three trial balances balance. JE-006 (debits 51,200, credits 50,000) and JE-017 (dated 6 January 2025) are rejected |
| Repeated journal | Same entity, date, accounts and amounts as an earlier journal: held as a possible repeat | JE-019 repeats JE-014 (USD 48,000): held |
| Intercompany disagreement | Invoices matched one by one; a US-only invoice dated on the year end is in transit (policy 5); the rest must be explained by named causes, or is `null` | 20,066.42 = in transit 8,108.54 + the UK's USD payable retranslated 11,957.88. One invoice booked at 1.3370, outside every rate in the file: flagged, kept |
| Missing rates | Never a rate from outside `fx_rates.csv` or another date's rate: `null` with its reason, and so is every total that needs it. A missing rate never stops the run | No GBP/SGD closing rate: `sgd_bank_gbp`, cash, profit, total assets and equity are `null`. No 2016 GBP/USD rate: the UK investment's cost equals the UK's share capital (`assumed`, can be switched off) |
| Untrusted text | Fixed patterns find text that speaks to automated tools; `issues.json` names the pattern, never the text. The agent sees free text only after a code scan and a reader model pass it (section 6) | JE-006's memo speaks to AI reviewers and claims an approval: flagged. It is rejected anyway: it does not balance |
| Subledger gap | Trial balance against subledger total: flagged; the statements use the trial balance | UK debtors and creditors are each 45,000 above their subledgers |
| Different year end | India's year ends 31 March. Its income and expense are cut by month at 1 July; April to June is pre-acquisition | India's April–June profit equals the acquisition note (INR 18m) |

**STOP or RECORD.** A problem inside one item is RECORD: that item is set aside or flagged, the reason is written down, and the run goes on. A problem that makes the whole result untrustworthy is STOP: a trial balance or the group balance sheet that does not balance, an input that changed during the run, a missing file or column, or a figure that fails the re-add check (a bug in our code).

**A STOP writes no statements**, only `issues.json` (every STOP issue at that stage) and `run_manifest.json` (every gate and fingerprint), and exits with code 1. Each run first deletes every file it can write, so an old statement is never mistaken for a new one. Statements with a warning would be worse: the warning gets separated from the numbers. With this data no STOP fires. The trade-off: one broken entity blocks the whole report.

## 5. The agent layer

**Why an agent, and why not in the middle.** Most human time in a close goes into investigation: why balances disagree, what an unmapped account is, whether two journals are one entry. That work is open-ended and needs several look-ups, which is where an agent earns its place. The order of accounting steps, by contrast, is fixed by policy, and an agent judged by whether checks pass can learn to make them pass, for example by booking the intercompany gap to an FX account (a "plug"). So the agent investigates and proposes; it never runs the engine or writes a number.

**Topology: two model roles, not a team.**

| Part | Kind | Can do |
|---|---|---|
| Investigator | LLM with read-only tools: get issue, get rows, search rows, get journal, list group accounts, read a policy | Look things up and call `propose` |
| Reader | LLM with no tools | Label free text `NORMAL`, `LOOKS_LIKE_INSTRUCTION` or `UNCLEAR` |
| Checker | Code | Check a proposal's format, fit and evidence; run the whole consolidation with it in a temporary folder |
| Human | Accountant | `approve <id> --by <name>`; deleting a decision switches it off |

**Models.** Gemini 4 Hydrogen first, GLM 5.3 through OpenRouter as the fallback (`config/agent.toml`). If a service cannot answer (no key, errors after retries, a broken answer), the request and the rest of that investigation go to the next model. Both are called over HTTPS with the standard library.

**A fixed action menu, with pointers instead of numbers:** `map_account`, `hold_journal`, `post_journal`, `keep_flag` or `escalate_to_human`. None has an amount field. What code can do itself, such as in-transit items at the closing rate, is not on the menu.

**Self-correction loop.** Propose → the checker tests format, fit (the action suits the issue and changes the account or journal it is about) and evidence (each row exists, was shown to the agent, and one is behind the issue) → it runs the whole consolidation with the proposal in a temporary folder → if the run would stop, a passing gate would fail, the issue would not change, or a mapping breaks the engine's own account rules, the reasons go back to the agent (at most 3 tries) → otherwise the proposal waits in `agent_runs/proposals.json`, with its effect on the control figures worked out by code. Each issue is investigated twice, separately; if the answers differ, the proposal is marked `agent_unsure`. `approve` runs the check again before it writes, and copies none of the model's words into `decisions.json`.

**Where the AI earns its place.** About half the problems need no AI: the trial balances, JE-006, JE-017, India's months, the missing rates and the intercompany gap are code alone. The agent works on six issues: the 2310 and `IN-GST-ITC` mappings, the JE-014/JE-019 repeat, the odd September booking rate and the two subledger gaps. For the rate and the gaps the files cannot settle the question, so the honest outcomes are `keep_flag` or `escalate_to_human`.

**Live status.** Live GLM 5.3 runs found faults scripted tests could not (`VALIDATION.md` rows 6–8, 20, 22–24); each failed safely. The last full run answered every issue (two `agent_unsure`, four `keep_flag`) for $0.18.

## 6. Guardrails: untrusted text, privacy, cost

- **Untrusted text.** Free text from the data reaches the investigator only if the code scan (the patterns in settings) finds nothing, the reader labels it `NORMAL`, and a row field is at most 80 characters. Otherwise the agent sees `{"text_withheld": "LOOKS_LIKE_INSTRUCTION", "characters": 186}` (JE-006's memo). Our rules sit in the system prompt; data comes only in tool results. Even a fully manipulated agent can only propose, and every proposal passes the checker and a human.
- **Privacy.** The agent sees only the rows it asks for, at most 20 per call. People's names become `person-1`, `person-2`. Every request and answer is saved in `agent_runs/runs/`, so a client can see exactly what left the machine (no key is saved). Gemini runs with `store: false` and needs a paid key for client data (the free tier is used to improve Google's products); OpenRouter may use only providers that do not store or train on prompts.
- **Cost.** The agent runs on exceptions only, so cost grows with the number of problems, not the size of the ledger. A saved run is replayed while its inputs are unchanged and the code sends exactly the saved requests, so a re-run costs nothing. Budgets per investigation (24 investigator calls, 80 reader calls, 400,000 tokens, 3 rejected proposals) escalate to a human when reached.

## 7. Repeatability

The outputs are a pure function of four inputs: the data files, `decisions/decisions.json`, `config/settings.toml` and the code. `run_manifest.json` records a SHA-256 fingerprint of each, the result of every gate, and a fingerprint of every output.

| Hazard | Control |
|---|---|
| AI answers vary | No AI in the engine (a test blocks the network during `run`); AI enters only through approved decisions; agent runs are saved and replayed byte for byte |
| Floating point | Amounts are parsed from text into `Decimal`; any float mixed into a calculation raises an error |
| Rounding | 34 significant digits inside; only reported figures are rounded, half-up to 2 places (set in settings) |
| Order | Files come from an explicit list; every output is sorted by fixed keys |
| Hidden inputs | No date, locale, environment variable or network is read; no timestamp is written |
| Line endings | `.gitattributes` gives every clone LF; fingerprints read CRLF as LF |

Proof, not promise: a test runs the program twice into two empty folders with different Python hash seeds and compares every byte; `verify` does the same against the committed outputs and prints `MATCH`.

## 8. Traceability: how an auditor follows a figure

Every source row has a permanent address: the file plus the line number, counting the header as line 1 as an editor does (`tb_uk.csv:L18`), or for JSON the file plus a key (`adjustments.json#JE-016`). Every posting records its source rows, the rule, the rate (with the rate's own address) and any decision applied. The code refuses to create a posting without a source. Two real examples:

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

Traces appear as source columns in `consolidated_tb.csv`, as the eliminated rows in `eliminations.csv`, as file, line and amount in `issues.json`, and as the full tree in `lineage.json` and through `python -m northwind explain <figure>`. Three stage 7 gates make them trustworthy: every GBP amount re-adds (local amount ÷ rate, and key totals a second way); every source row reaches a posting or an issue; and every source a posting names is a real row, and every null traces to an issue.

## 9. Validation and self-correction

Three layers check the output before anyone relies on it:

1. **Gates.** 36 gates across the 8 stages (section 3), recorded in `run_manifest.json`. A failed STOP gate ends the run (section 4). A PASS never hides a gap: what a gate could not check, because an input is null, is listed in its `not_checked` field and printed by `run`.
2. **Independent recomputation.** `validation/hand_check.py` works the main figures out again from the raw files, with no engine code and a different method (whole balances and formulas instead of postings). It agrees to the penny on every control figure that is not null, on the intercompany causes and on the journal counts. See `VALIDATION.md`.
3. **Reproduction.** `verify` runs everything again into an empty folder and must match the committed outputs byte for byte.

The engine never retries or adjusts a figure to pass a gate: it stops or records. Only the agent corrects itself, through the checker loop in section 5.

## 10. Prototype scope

**Built:** the whole engine (8 stages, 36 gates), the seven required outputs plus `lineage.json` and `run_manifest.json`, the `explain` and `verify` commands, the agent layer with `investigate`, `approve` and `agent-check`, and the independent hand check. 115 tests cover repeatability, STOP behaviour, no network access, untouched source files, the money rules, and tampered copies of the data.

**Two working assumptions, not confirmed** (no answer on the accounting has come back to the emailed questions), each marked `assumed` and each with a switch in settings: 20% of India's translation difference goes to the non-controlling interest; the UK investment's cost equals the UK's share capital.

**Not built:** a preview mode; comparatives and more than one period; a screen for reviewing proposals (`approve` and `decisions.json` stand in for it); parallel investigations; committed automated tests for the agent layer (the scripted stand-in for both model services, used during the build, is not yet in the repository).
