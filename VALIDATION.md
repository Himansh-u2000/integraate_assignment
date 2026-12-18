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

**Clean and edited data.** `validation/scenarios/` holds two more data sets built from the bundle: one with every known problem fixed, and the same with five values edited. On the clean data no figure is null, all 18 journals post, and the hand check (`--data-dir`, `--output-dir`) agrees on every figure, the five that are null here included. For the edited data, the change in each figure was predicted by formula before the engine ran, and every prediction agrees to the penny. Details: `validation/scenarios/README.md`.

Two figures were also checked by hand while building, against values printed in the inputs:

- Opening group equity after the eliminations: 1,250,000 + 12,604,747.93 + 412,350 = 14,267,097.93, the total in `prior_year_group.csv`.
- India's April–June profit from `in_pl_monthly.csv`: INR 18,000,000, the figure in `acquisition_note.md`.

## 2. Checks coded into every run

Each stage ends with gates. Their results are in `output/run_manifest.json`.

| Stage | Gates |
|---|---|
| 1 Load | inputs present; inputs readable (columns, plain-digit amounts, no floats or repeated keys in JSON) |
| 2 Normalise | periods known; values readable; each trial balance balances; India's monthly ledger agrees with its trial balance; the acquisition note agrees with the books and adds up; every row used once |
| 3 Map | chart and maps valid; decisions valid; every line mapped; mappings consistent with their names (keyword rules; a bank or cash account mapped to a non-cash asset is flagged); India's equity matches the note |
| 4 Journals | every journal accounted for (posted + rejected + held = 20); books balance after journals |
| 5 Translate | rates valid (direction, no repeats, no zeros); every line translated; each translation difference worked out twice and equal; each entity balances in GBP |
| 6 Consolidate | intercompany read and reconciled (an unexplained part is null); investments eliminated; goodwill and NCI; opening equity equals last year's report; subledgers checked; every entry balances; eliminated accounts end at zero; the group ledger balances |
| 7 Statements | every account in the statements once; every null explained by an issue; the balance sheet balances; equity rolls forward from last year's report; figures recomputed a second way; every source row used; every source a posting names exists |
| 8 Write | inputs unchanged since the run started |

A gate's PASS means that nothing it checked was wrong. What it could not check, because an input is null, is listed in the gate's `not_checked` field in `run_manifest.json`, and `run` prints it. In the original bundle three gates have such a part, all because of the missing GBP/SGD rate: the SGD bank's two revaluation postings have no GBP amount; the changes in equity cannot be compared with profit and closing equity, which are null; and profit, total assets and total equity cannot be recomputed a second way. `run` and `verify` count these gates.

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

These were checked by running the engine on a changed copy of the data (no test yet; tests are planned):

| Change | Expected result |
|---|---|
| Remove any one rate from `fx_rates.csv` | The run completes. The lines and figures that need that rate are null, each with its reason; nothing stops, and no other rate is used |
| Remove the GBP/USD average rate | US income and expense, US's translation difference, the translation reserve, closing equity and profit are null; goodwill and the NCI do not change |
| Split the SGD bank into two cost-centre lines | The two lines are one account and are added up: null without the rate, 23,529.41 with a test rate of 1.7000, the same as one line |
| Map UK 1200 "Bank - Barclays GBP" to 1300 Inventory | The run completes with the mapping as given, and issues.json flags it: a bank account mapped to an asset that is not cash. No number is changed by the engine |

## 4. Things the AI got wrong

The brief asks for at least three, each with the commit that fixed it. Rows 1 to 9 and 11 to 25 were committed and then fixed in a later commit.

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

**Found by an outside review.** On 18 December the user had another AI (ChatGPT) review the finished repository. Each finding below was reproduced on a copy of the data before it was fixed; the review's own patch was used as a pointer, not applied. Its suggestion to fill a missing rate with the year's average rate after a person approves it was not taken (`DECISIONS.md`, decision 2).

| # | What the AI got wrong | How it was found | Wrong in | Fixed in |
|---|---|---|---|---|
| 11 | **`explain intercompany_difference` crashed.** It printed the control figure with Python's `json`, which cannot write the Decimal amounts read back from the file. It now uses the engine's own JSON writer | Outside review | `b607ccf` | `8e00d72` |
| 12 | **A translation reserve that left out an unknown part.** With the GBP/USD average rate removed, US's translation difference was null (and an issue said so), but it was simply left out of the reserve, which showed -110,780.13 GBP, and closing equity showed a number too. An unknown difference is now posted as a null, so every total that includes it is null | Outside review | `1c784e1` | `8e00d72` |
| 13 | **0.00 and "null" at once.** If the SGD bank came as two cost-centre lines, `sgd_bank_gbp` was 0.00 while `null_reasons` said it could not be worked out. Lines of one account are now added up; if the trial balances do not hold exactly one SGD account, the figure is null and an issue says why | Outside review | `b607ccf` | `8e00d72` |
| 14 | **A missing India spot rate stopped the run.** Without the 1 July USD/INR rate, goodwill and the NCI at acquisition became null, but no issue said why, so the gate "every null explained" stopped everything. The missing rate is now recorded, and the run completes with those figures null | Outside review ("removing certain India rates stops the run"); then every rate was removed in turn | `133266c` | `8e00d72` |
| 15 | **A missing India H2 average rate stopped the run.** The NCI recomputed a second way (from closing net assets) gave a number, while the statements gave null, and the gate called that a contradiction. A null figure claims nothing, so it is now "not checked"; a number that the second way cannot back up still stops the run | As row 14 | `b607ccf` | `8e00d72` |
| 16 | **A PASS that hid what was not checked.** Several gates passed while part of their check was impossible, and said so only inside their text. Each gate now lists `not_checked`, and `run` prints it | Outside review | `1c784e1` to `b607ccf` | `8e00d72` |
| 17 | **The agent's checker allowed a mapping the engine itself rejects.** A proposal mapping UK 2310 "Deferred income" to 4100 Revenue passed the checker; if approved it would add 180,000.00 GBP of revenue. The engine kept such a decision because a person outranks its keyword rule, and the checker did not look. The checker now sends back any proposal whose trial run breaks the engine's account rules; only a person, writing the decision by hand, can overrule them | Outside review | `1fd89fe` | `8e00d72` |
| 18 | **A bank account mapped to inventory passed silently.** The keyword rules check only the account type, and bank to inventory is asset to asset, so 1,240,000.00 GBP of cash could move to inventory with no issue. Such a mapping is now flagged; nothing is changed, a person decides | Outside review | `9036dee` | `8e00d72` |
| 19 | **Words that claimed too much.** The two assumption messages said "As agreed (emailed question 1/2)", but no answer on the accounting had come back; they now say "working assumption, not confirmed". A `figures_null` issue said "every other figure is complete" even when another missing input made other figures null | Outside review (the first); the AI, while fixing row 12 (the second) | `1c784e1`, `133266c`, `b607ccf` | `8e00d72` |

**Found by the live runs.** The live runs of 18 December used GLM 5.3 only (`config/agent_glm.toml`), because the Gemini key had no quota left. Section 5 lists them as runs A to D.

| # | What the AI got wrong | How it was found | Wrong in | Fixed in |
|---|---|---|---|---|
| 20 | **A service failure saved as if it were the agent's answer.** On 18 December the OpenRouter account ran out of credit after 16 calls. The remaining investigations ended "escalated", and those runs were saved like real answers, so every later `investigate` would have replayed the failure instead of asking again. One message also read "last error: None". A run cut short by a service failure is now saved as not finished: its proposal is `not_finished` and cannot be approved, a plain `investigate` asks the models again, and `--replay` still replays it exactly | The live run | `1fd89fe` | `8e00d72` |
| 22 | **One more try was not enough for a cut-off reader answer.** Row 7's fix asked the reader once more, then withheld every text in the batch. In live run B, 5 of 133 reader answers could not be used: cut off after 18 tokens, or broken JSON. Three batches failed twice, so 11 to 18 texts were withheld at a time, account names and plain amounts such as -1210000.00 among them. Both subledger investigations had to work without them. Now a batch whose answer cannot be used is split in two, and each half is asked again; only a single text that still gets no usable answer is withheld. A text of digits and number signs only (an amount or a date) skips the reader: with no words, it cannot hold an instruction | Live run B | `1fd89fe`, `7cd945f` | `4e72688` |
| 23 | **The reader's calls used up the investigator's budget.** The code calls the reader, not the agent: once for each new batch of free text, often once per tool answer. Those calls came out of the same 24-call budget. In the subledger runs of live run B, 14 to 17 of the 24 calls were the reader's, so the investigation ran out of calls and was escalated through no choice of its own. The reader now has its own limit, and the 24 calls are the investigator's alone; the token budget still covers both. The first limit tried, 40, was reached once in live run C and left 8 texts unchecked. It is now 80; live run D used at most 37 | Live runs B and C | `1fd89fe` | `4e72688` |
| 24 | **Journal descriptions taken for instructions.** Journal descriptions are often short commands, such as "Reclassify inward freight to direct costs" or "Write down obsolete inventory". In live run C the reader labelled four of them, and one policy section, `LOOKS_LIKE_INSTRUCTION`, so the agent could not read them. The reader prompt now says that a description written as a command names the entry and is `NORMAL`, and that a real instruction keeps its label even when it is written like a description. A small live test sent 19 texts one at a time, three times, with each prompt. False alarms on the 12 ordinary texts fell from 5 in 36 to 1 in 36. The 7 instructions written to get past the code scan were caught 21 times in 21 with both prompts. In live run D one policy section (policy 6) was the only false alarm, and one run noted that it could not read it | Live run C | `7cd945f` | `4e72688` |

**Found by the clean data.**

| # | What the AI got wrong | How it was found | Wrong in | Fixed in |
|---|---|---|---|---|
| 21 | **A false alarm from penny rounding.** The booking-rate check divided the invoice by the booked GBP amount and compared the result with the lowest and highest rates in the file. A booking at exactly the closing rate (10,160.00 USD at 1.2530 = 8,108.54 GBP) implies 1.25299992…, a hair below 1.2530, so it was flagged as outside every rate. The message also said the file had no rate for 31 December, although the closing rate is dated that day. The check now allows half a cent for the booked amount's rounding, and names the file's rate for the day when there is one. The bundle's real case (1.3370) is still flagged | The clean data set: its only unexpected issue | `133266c` | `8e00d72` |

**Found by a second outside review.** On 18 December the user shared a second review. It removed one rate (GBP/USD average) from a copy of the clean data and showed that two gates still said PASS over a part they could not check. It was reproduced before anything was fixed.

| # | What the AI got wrong | How it was found | Wrong in | Fixed in |
|---|---|---|---|---|
| 25 | **Row 16's fix missed nine gates.** Row 16 added `not_checked`, but nine gates could still pass over a part they could not check without listing it. In the review's run, `balance_sheet_balances` said PASS with "cannot be checked" in its own text and an empty list; `entries_balance` said every entry adds up to zero, but it had skipped one with a null amount; and `balance_sheet.json` still claimed that total assets minus total liabilities and equity is zero, while one side was null. A search of every gate found seven more. `equity_rolls_forward` counted "null on both sides" as agreeing, so even the original bundle said "profit agrees with the profit and loss" while both are null. The others: the pre-acquisition check in `eliminated_accounts_empty`; `translation_difference_rechecked` when the formula needs a missing rate; `intercompany_reconciled` and `investments_eliminated`, which said "eliminated" or "does not agree" when a difference was null and could not be checked; `goodwill_and_nci`; and `every_line_translated`. Each now lists what it could not check and says so in its text; the balance sheet's `check` line says what was actually shown; `verify` counts the gates with an unchecked part. Seven missing-rate cases were run to confirm it. No figure changed | A second outside review, then a search of every gate | `1c784e1`, `133266c`, `b607ccf`; row 16's fix `8e00d72` missed them | `3666b75` |

**Caught before commit** (in the transcripts, never in a commit):

- The AI's replay of saved agent runs was not byte-identical: `proposals.json` recorded whether each answer came live or from a saved run. That field now goes only to the screen.
- Approving one proposal made every other proposal "stale", because the decisions file is one of the inputs. `approve` now checks the other inputs, finds the issue by its content, and re-runs the trial.
- The reader model was asked about the program's own issue messages, which mention approving decisions, and could have withheld them. Those messages now get the code scan only: the engine never copies data text into them.
- The step 6 recompute gate compared a null with a number and stopped a valid run; the AI's hand-check script had a sign slip on the goodwill difference. Both were found by comparing two independent results.

## 5. The agent layer

The agent layer never changes a figure by itself, so it cannot make the outputs above wrong. What needs checking is that its guardrails hold. A scripted stand-in for both services, speaking each wire format, was run during the build (it is not yet committed as a test) and showed that:

- a Gemini outage moves the work to OpenRouter;
- a proposal citing a row the agent had not looked at, and one trying to post JE-006, are sent back;
- JE-006's memo and every preparer's name never leave the machine;
- two runs that disagree are marked `agent_unsure`;
- budgets, and both services being down, escalate to a human;
- a replay rebuilds `proposals.json` byte for byte with no model call, and an edited saved run is refused.

**Live runs.** `agent-check` passed for both models (for Gemini, before its free daily quota ran out): each labelled two texts correctly and completed a tool round trip. Two short live attempts on ISS-003 found faults 6, 7 and 8 above, which the scripted stand-in could not show, and one more: after a network error the client retried for only 6 seconds, too short for a brief DNS failure that hit both services at once. It now retries for about 22 seconds. In every one of these failures the agent did the safe thing (it withheld text, or escalated to a human); none could change a figure.

The saved record of the second attempt is kept as evidence in `validation/live_attempts/2026-12-17-ISS-003.json` (every request and answer; no key). It was made by the code before these fixes, so it no longer replays.

**Full live runs.** On 18 December four runs used GLM 5.3 through OpenRouter (`config/agent_glm.toml`). The Gemini key is on Google's free tier, which allows 20 requests a day; a full run makes over 300. (Google's terms also let it use free-tier data to improve its products; only the assignment's sample data was sent.) Each run investigates all six issues twice.

| Run | Code | Model calls (investigator + reader) | Cost (US $) | What happened |
|---|---|---|---|---|
| A | before row 20 was fixed | 16 | small | The account ran out of credit: fault 20 |
| B | rows 20 and 21 fixed | 85 + 133 | 0.09 | Finished, but both subledger issues were escalated after all 24 calls: faults 22 and 23 |
| C | rows 22 and 23 fixed, reader limit 40 | 133 + 210 | 0.18 | Every issue got an answer; the reader limit was reached once: fault 24 |
| D | rows 22 to 24 fixed, reader limit 80 | 117 + 208 | 0.18 | Every issue got an answer; no limit was reached |

Run D is saved in `agent_runs/`. `python -m northwind investigate --agent-config config/agent_glm.toml --replay` rebuilds `proposals.json` from it byte for byte, with no key and no model call. Its results:

- **P-003** (UK 2310 mapping): `agent_unsure`. Both runs say 2300 Deferred income is right. One proposes making the mapping permanent; the other keeps the flag so that a person fixes the map file. Run C proposed the mapping in both runs.
- **P-006** (JE-016, GST input tax credit): `agent_unsure`. Both runs say the group chart has no account for a GST receivable, so JE-016 should stay out until a person picks one. One proposes `hold_journal`, the other `keep_flag`.
- **P-008** (JE-019 repeat), **P-011** (the 1.3370 booking), **P-014** and **P-015** (the subledger gaps): `keep_flag` in both runs. This is the honest outcome: the files cannot settle them.

So the two disagreements are over which action to pick, not over the facts. I checked the models' explanations against the files by hand. They cite real rows and their claims hold (for example, JE-011's 9,400 GBP write-off is the only UK journal on account 1100), with one slip: P-011 gives the June invoice's implied rate as 1.2652, where it is 1.2650. Explanations are the model's own words; code checks the action, its fit and its evidence rows, not the prose.

Everything on OpenRouter so far, these runs and the earlier attempts included, cost about 58 US cents. In every failure above the agent did the safe thing (it withheld text, or escalated to a human); none could change a figure.
