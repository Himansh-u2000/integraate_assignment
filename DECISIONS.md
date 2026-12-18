# Design decisions

The seven decisions that shaped the system. "The AI" means the coding assistant used to build it (Claude Code). The full chats are in `transcripts/`, so each "AI suggestion" below can be checked there.

## 1. A deterministic engine, and an agent that only investigates and proposes

- **Options.** (a) Send the trial balances to a frontier model. (b) One script, no AI. (c) A pipeline of stages with a check after each, no AI at run time. (d) The pipeline plus one advisory AI step (suggest a mapping, label a memo). (e) An agent in the middle that chooses which step runs next. (f) A team of agents.
- **Chosen.** The pipeline (c) makes every number. Beside it, a separate agent investigates the open issues and proposes one action from a fixed menu with no amount field. Code tests each proposal by running the whole consolidation with it, and a person approves it into `decisions.json`.
- **Trade-off.** More code than (d), and each investigation is slow and costs money. In return the agent does real investigation (several look-ups, and it corrects itself when the checker sends a proposal back), while no model can change a number. (a) and (f) were ruled out at the start: their numbers cannot be traced or repeated.
- **AI suggestion.** The AI recommended (d), built in two phases. The user rejected it as "a smart ledger book with some suggestions", not an agent, and asked for an agent with "maximum deterministic work". The AI then designed the guarded agent. **Partly taken:** the deterministic core was the AI's suggestion; the advisory-only AI step was not.

## 2. Missing input → null, and every total that needs it is null too

- **Options for the UK's SGD bank** (40,000 SGD; there is no GBP/SGD closing rate): keep the booked 23,010.00 GBP in the totals and flag it; use the opening or average SGD rate; use a market rate from outside the files; null.
- **Chosen.** `sgd_bank_gbp` is null, and so are cash, the FX line, profit, retained earnings, total assets and total equity. The booked 23,010.00 stays as a fact, next to two null postings for the unknown exchange difference, so `issues.json` shows exactly which part is missing.
- **Trade-off.** Five of the twelve control figures are null because of one account worth under 0.1% of assets. The reader gets less, but nothing they get is invented. The hand check prints the known parts: profit 2,832,780.95 and assets 28,552,262.95, each before the SGD part.
- **AI suggestion.** The AI made `sgd_bank_gbp` null but kept the booked value inside the totals, marked `assumed`, and listed it as a choice to push back on. The user rejected it: "null is always better than assumption". **Not taken.** Later, the AI's first draft of `REFLECTION.md` and an outside AI review (ChatGPT) both suggested filling such a gap with the year's average rate once a person approves it. The user rejected that too: flag the affected items and report them, never estimate. **Not taken.**

## 3. Wrong but fixable → a logged decision that a person can switch off

- **Options for data that is wrong when the files show the fix** (UK 2310 *Deferred income* is mapped to revenue): use it as given; make the affected figures null; fix it silently in code; fix it as a logged override, marked and switchable.
- **Chosen.** A logged override, marked `assumed` in `issues.json`. The source files are never edited. A setting or a decision turns it off, and the numbers change back. The same rule covers the two clarifying questions the build could not wait for (section 7).
- **Trade-off.** The system acts on a judgement, but the narrowest one possible: the group chart has an account with the same name, of the right type. As given, 180,000 of deferred income would sit in revenue on purpose. Null would blank revenue, profit and equity for a fix the files already show.
- **AI suggestion.** The AI proposed the logged override. The user pushed back: why assume, when the brief says null instead of guess? The AI split the cases: not in the files → null; in the files but wrong → logged fix. The user agreed. **Taken.**

## 4. A failed STOP check writes no statements

- **Options.** Write the statements with warnings; write nothing; write a separate, clearly labelled preview.
- **Chosen.** Two severities. RECORD sets one item aside and the run goes on. STOP (a trial balance or the group balance sheet that does not balance, an input that changed during the run, a figure that fails the re-add check) writes only `issues.json` and `run_manifest.json`, clears every old output, and exits 1.
- **Trade-off.** One broken entity blocks the whole report, even when a CFO wants a rough view. A labelled preview mode is left for the full product.
- **AI suggestion.** The AI proposed it. The user asked for the reasoning before approving the design. **Taken.**

## 5. Same inputs, same bytes: Decimal, one rounding step, fingerprints

- **Options.** Floats; Decimal rounded at each step; Decimal at full precision, rounded once when reported, with the rounding difference shown.
- **Chosen.** Decimal at 34 significant digits, and any float stops the run. Each reported figure is a sum of postings rounded once, half-up. Each total shows its `rounding_difference`. The four inputs (data, decisions, settings, code) are fingerprinted in `run_manifest.json`, and `verify` re-runs and compares byte for byte.
- **Trade-off.** Rounded lines may not add up to the rounded total: the liabilities lines come to 0.01 more. That penny is shown, not hidden by forcing one line.
- **AI suggestion.** The user set the requirement: the same values on every run, and every figure traced to source. The AI proposed Decimal, the fingerprints and a replayable agent log, and offered the rounding-difference line; the user chose to show it. **Taken.**

## 6. Agent models: Gemini 4 Hydrogen, with GLM 5.3 on OpenRouter as the fallback

- **Options.** Claude Opus 5.5 on the Messages API; a hosted agent service; Gemini 4 Hydrogen with OpenRouter as the fallback; one model and no fallback.
- **Chosen.** Gemini 4 Hydrogen on the Gemini Interactions API; GLM 5.3 through OpenRouter when Gemini cannot answer. Our own loop, stateless (`store: false`, the whole history in each request), over plain HTTPS, so nothing needs installing. Every request and answer is saved and can be replayed without a model.
- **Trade-off.** Two wire formats to build and test, and a second provider that sees the data when the first fails. OpenRouter is limited to providers that do not store or train on prompts. A hosted agent service would keep the conversation on the provider's side, which a privacy-first design avoids.
- **AI suggestion.** The AI designed the agent on Claude Opus 5.5, with our own loop rather than a hosted service. The user chose Gemini and OpenRouter. **The provider was not taken; the own-loop design was.**

## 7. Where the group policies are silent

The brief says: where `group_policies.md` is silent, choose, say so here, and apply it consistently.

| Question | Choice | Why |
|---|---|---|
| Does the NCI share India's translation difference? | Yes: 20%, 21,708.82 of a 108,544.12 loss | NCI is its share of net assets (policy 4), and net assets include the difference. Clarifying question 1; `assumed`; switch in settings |
| GBP cost of the US investment in the UK, with no 2016 rate | Equal to the UK's share capital, so no goodwill | Clarifying question 2; `assumed`; switched off, the figures that need it are null |
| The parent's equity in the group | Share capital from `prior_year_group.csv`; the rest such that opening group equity equals last year's report | Policy 2: equity at historical rates; opening group equity comes from that file |
| What counts as "in transit" | An invoice in the seller's books only, dated at most 31 days before the year end. An older one is an unexplained difference, and null | INV-US-2291 is dated 31 December |
| Subledger totals disagree with the trial balance | Flag; the statements use the trial balance | The files do not say which side is right |
| A booking rate outside every rate in the file | Flag; keep as booked | The file has no rate for that day, so it cannot be proved wrong |
| A journal identical to an earlier one | Hold for a person; do not post | Policy 6 posts only valid journals, and a repeat cannot be proved valid |
| Rounding mode | Half-up to 2 places | Policy 7 says round, but not how |
| Goodwill's exchange difference | All to the owners | NCI at its share of net assets carries no goodwill |

**AI suggestion.** The AI found each gap and drafted the clarifying questions. For the subledger gap and the booking rate it offered two options each and recommended "flag"; the user chose the recommended option both times. **Taken.**
