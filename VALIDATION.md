# How we know the outputs are correct

Four kinds of evidence, from strongest to weakest:

1. **A second, independent calculation** of the key figures from the raw files, with no engine code: `python validation/hand_check.py`.
2. **36 gates inside every run.** The run stops before it writes anything if a STOP gate fails.
3. **Reproduction.** `python -m northwind verify` runs everything again into an empty folder and compares it, byte for byte, with the committed outputs.
4. **115 tests**, including tampered copies of the data: `python -m unittest discover -s tests -t .`

Passing tests alone would prove little: tests written next to the code can share its mistakes. That is why (1) uses a different method.

## 1. Figures recomputed independently

`validation/hand_check.py` uses only Python's `csv`, `json`, `re` and `decimal` modules. It does the accounting the short way: whole balances and formulas (for example, India's translation difference as net assets × (1/closing − 1/spot) + profit × (1/closing − 1/average)), not the engine's line-by-line postings. It also decides the 20 journals from the file by itself (unbalanced or out-of-year → rejected; unmapped account or exact repeat → held). It makes the same judgement calls as the engine and names them: 2310 read as deferred income, the SGD bank left out, the UK investment's cost equal to the UK's share capital, 20% of India's translation difference to the NCI.

Result, run after `python -m northwind run`:

| Figure | Hand | Engine | |
|---|---:|---:|---|
| group_revenue | 28,301,607.81 | 28,301,607.81 | agree |
| profit_nci | 60,858.06 | 60,858.06 | agree |
| nci_closing | 1,325,107.53 | 1,325,107.53 | agree |
| goodwill_closing | 1,375,815.07 | 1,375,815.07 | agree |
| translation_reserve_movement | 43,706.74 | 43,706.74 | agree |
| intercompany_difference (balances) | 20,066.42 | 20,066.42 | agree |
| … in transit (INV-US-2291 at the closing rate) | 8,108.54 | 8,108.54 | agree |
| … UK's USD payable retranslated | 11,957.88 | 11,957.88 | agree |
| intercompany income and expense gap | 10,074.75 | 10,074.75 | agree |
| … in transit | 8,108.54 | 8,108.54 | agree |
| … exchange difference (to 7300) | 1,966.21 | 1,966.21 | agree |
| total liabilities | 10,167,437.86 | 10,167,437.86 | agree |
| journals posted / rejected / held | 16 / 2 / 2 | 16 / 2 / 2 | agree (same journals: JE-006, JE-017 rejected; JE-016, JE-019 held) |
| group_profit, profit_owners, total_assets, total_equity, sgd_bank_gbp | known parts only | null | agree: both say these need the missing GBP/SGD closing rate |

The known parts, without the SGD bank, are profit 2,832,780.95 and total assets 28,552,262.95. When the build was tested with a GBP/SGD closing rate added (1.7000, a test value only), every null filled in and the balance sheet balanced exactly.

Two figures were also checked by hand while building, against values printed in the inputs:

- Opening group equity after the eliminations: 1,250,000 + 12,604,747.93 + 412,350 = 14,267,097.93, the total in `prior_year_group.csv`.
- India's April–June profit from `in_pl_monthly.csv`: INR 18,000,000, the figure in `acquisition_note.md`.

## 2. Checks coded into every run

Each stage ends with gates. Their results are in `output/run_manifest.json`.

| Stage | Gates |
|---|---|
| 1 Load | inputs present; inputs readable (columns, plain-digit amounts, no floats or repeated keys in JSON) |
| 2 Normalise | periods known; values readable; each trial balance balances; India's monthly ledger agrees with its trial balance; the acquisition note agrees with the books and adds up; every row used once |
| 3 Map | chart and maps valid; decisions valid; every line mapped; mappings consistent with their names (keyword rules); India's equity matches the note |
| 4 Journals | every journal accounted for (posted + rejected + held = 20); books balance after journals |
| 5 Translate | rates valid (direction, no repeats, no zeros); every line translated; each translation difference worked out twice and equal; each entity balances in GBP |
| 6 Consolidate | intercompany read and reconciled (an unexplained part is null); investments eliminated; goodwill and NCI; opening equity equals last year's report; subledgers checked; every entry balances; eliminated accounts end at zero; the group ledger balances |
| 7 Statements | every account in the statements once; every null explained by an issue; the balance sheet balances; equity rolls forward from last year's report; figures recomputed a second way; every source row used; every source a posting names exists |
| 8 Write | inputs unchanged since the run started |

The tests (in `tests/`) cover: two runs give byte-identical outputs; a STOP leaves no statements; `run` makes no network call; the source files are never modified; the money rules (half-up, no negative zero, no exponent, floats refused); each known data problem gives the expected result; and tampered data. The tampered cases include an unbalanced trial balance, a letter in an amount, a monthly figure that disagrees, profit moved between months, a mid-month acquisition date, a reversed, repeated or zero rate, a missing closing rate, a decision for a journal that does not exist, and an amount written as a JSON number.

## 3. What to expect when an input changes

The follow-up session will change an input and ask what we expect. Each of these is covered by a test:

| Change | Expected result |
|---|---|
| Change one amount in `tb_us.csv` | STOP at stage 2: the US trial balance is out by exactly that amount; no statements |
| Add a GBP/SGD closing rate to `fx_rates.csv` | The SGD bank is retranslated; the five null control figures fill in; the balance sheet balances |
| Remove the GBP/USD closing rate | The lines that need it are null with reasons; no other rate is used in its place |
| Set `investment_without_rate_equals_share_capital = false` | The UK investment's GBP cost and every figure that needs it become null |
| Add a `map_account` decision for `IN-GST-ITC` | JE-016 is posted; the journal counts become 17 / 2 / 1 |
| Move India's acquisition to the middle of a month | STOP: the system never spreads a month by days |

## 4. Things the AI got wrong

The brief asks for at least three, each with the commit that fixed it. The first nine were committed and then fixed in a later commit.

| # | What the AI got wrong | How it was found | Wrong in | Fixed in |
|---|---|---|---|---|
| 1 | **Too many nulls.** With the UK-investment assumption switched off, the parent's share capital became null too, although `prior_year_group.csv` gives it whatever else is missing. That hid a known figure | The AI, while building the consolidation in step 5 | `1c784e1` | `133266c` |
| 2 | **A null with no reason.** If India's closing rate was missing, goodwill at the year end became null, but no issue said why. The brief requires a reason for every null | An existing test that removes the GBP/USD closing rate failed against the new step 6 gate "every null explained" | `133266c` | `b607ccf` |
| 3 | **A GBP amount not rounded.** `issues.json` showed the NCI's share of India's translation difference as 21708.824968889234…, while every reported GBP figure must have 2 decimal places. It now shows 21708.82, with the exact value in `amount_full` | The AI, reading `issues.json` while writing these documents | `133266c` | `7cd945f` |
| 4 | **An output limit too high for the fallback.** Every model asked for up to 16,000 output tokens. OpenRouter reserves credit for the most a request may write, so it refused (HTTP 402) on a small balance, and the fallback could never have worked. Each model now has its own limit (OpenRouter: 8,000) | The first live `agent-check` | `1fd89fe` | `7cd945f` |
| 5 | **A cache key that was too strict.** Saved agent runs were named by a fingerprint that included the engine code, so any code change, even the rounding fix in row 3, threw away every paid-for investigation. The code is now left out of the name; a replay still runs the current code and must send every request exactly as saved, so a change that matters is still caught | The AI, when the rounding fix made a 20-minute live run useless | `1fd89fe` | `7cd945f` |
| 6 | **Optional fields the model skipped.** `propose` made `entity`, `local_account` and `group_account` optional, because only `map_account` uses them. In the first live run GLM 5.3 proposed the right mapping (2310 → 2300) three times without them; the checker sent it back each time, and the issue was escalated. Every field is now required, with an empty string where the action does not use it, and the checker's reply names the missing field | The first live run (ISS-003) | `1fd89fe` | `7cd945f` |
| 7 | **No second try for a cut-off answer.** A reader answer came back cut off after 18 tokens. The guard did the safe thing and withheld every text it could not label, but that hid all 31 group account names from the agent. The reader now tries once more before withholding | The first live run | `1fd89fe` | `7cd945f` |
| 8 | **A reader definition that caught the rulebook.** "Asks someone to do something" also describes accounting policies ("translate at the closing rate"), so policies 2 and 7 were withheld from the agent. The definition now says that accounting rules are NORMAL, and names what is not: text that addresses an AI or a reviewer, or asks for a check to be skipped, changed or hidden | The first live run | `1fd89fe` | `7cd945f` |
| 9 | **Tests that passed only on the author's machine.** Two tests removed a data line by matching text that ends in a Windows line break (`\r\n`). The data on the author's machine still has Windows line breaks, but `.gitattributes` (step 1) gives every fresh clone Unix ones, so in a fresh clone both tests failed. The engine was not affected (`verify` and the hand check passed in the clone). The two test helpers now accept either line ending | Running the suite in a fresh clone after the step 8 commit | `9036dee`, `1c784e1` | `a3df468` |
| 10 | **An assumption where the user wanted null.** The AI made `sgd_bank_gbp` null but kept the bank's booked 23,010.00 GBP inside cash, profit, total assets and equity, marked `assumed` | The user: "null is always better than assumption". Corrected before commit, so the wrong version is only in the transcript | (never committed) | `1c784e1` |

**Caught before commit** (in the transcripts, never in a commit):

- The AI's replay of saved agent runs was not byte-identical: `proposals.json` recorded whether each answer came live or from a saved run. That field now goes only to the screen.
- Approving one proposal made every other proposal "stale", because the decisions file is one of the inputs. `approve` now checks the other inputs, finds the issue by its content, and re-runs the trial.
- The reader model was asked about the program's own issue messages, which mention approving decisions, and could have withheld them. Those messages now get the code scan only: the engine never copies data text into them.
- The step 6 recompute gate compared a null with a number and stopped a valid run; the AI's hand-check script had a sign slip on the goodwill difference. Both were found by comparing two independent results.

## 5. The agent layer

The agent layer never changes a figure by itself, so it cannot make the outputs above wrong. What needs checking is that its guardrails hold. A scripted stand-in for both services, speaking each wire format, showed that:

- a Gemini outage moves the work to OpenRouter;
- a proposal citing a row the agent had not looked at, and one trying to post JE-006, are sent back;
- JE-006's memo and every preparer's name never leave the machine;
- two runs that disagree are marked `agent_unsure`;
- budgets, and both services being down, escalate to a human;
- a replay rebuilds `proposals.json` byte for byte with no model call, and an edited saved run is refused.

**Live runs.** `agent-check` passed for both models (for Gemini, before its free daily quota ran out): each labelled two texts correctly and completed a tool round trip. Two short live attempts on ISS-003 found faults 6, 7 and 8 above, which the scripted stand-in could not show, and one more: after a network error the client retried for only 6 seconds, too short for a brief DNS failure that hit both services at once. It now retries for about 22 seconds. In every one of these failures the agent did the safe thing (it withheld text, or escalated to a human); none could change a figure.

The saved record of the second attempt is kept as evidence in `validation/live_attempts/2026-12-17-ISS-003.json` (every request and answer; no key). It was made by the code before these fixes, so it no longer replays.

A full live run of all six issues is still to do. The Gemini key in use is on Google's free tier: it allows 20 requests a day, and a full run needs well over 100. Google's terms also let it use free-tier data to improve its products (this is the assignment's sample data, not a client's). The OpenRouter account has no credit bought; everything so far cost about 11 US cents. So no saved runs are committed, and `agent_runs/` does not exist until `investigate` is run.
