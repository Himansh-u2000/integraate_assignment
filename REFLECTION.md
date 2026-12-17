# Reflection

## With 3 months instead of 12 hours

- **Measure the agent before trusting it.** Build a labelled set of past issues with known right answers, and score each model and effort level on it: how often the proposal is right, how often it escalates when it should, what it costs. Today the model choice rests on judgement, not on numbers.
- **A review screen instead of a command.** The accountant should see each proposal next to its evidence rows and its effect on every figure, then approve or reject in one place. Rejections should be recorded too, so the same proposal is not made again next month.
- **A ledger, not files.** Postings would go into an append-only database table, with each decision versioned. "Why did this figure change since last month?" becomes a query.
- **More of the real close:** comparatives and several periods, a cash flow statement (the chart already carries cash-flow categories), a clearly labelled preview mode, and the tests for the agent layer that were left for later.

## Where it breaks at scale (thousands of accounts, dozens of entities)

- **Everything is in memory, in one process,** and `lineage.json` holds every posting with every source row. With millions of lines that file and the run time grow too large; lineage would have to move into the ledger and be queried, not written out whole.
- **Every agent proposal re-runs the whole consolidation.** That is cheap for three entities and far too slow for fifty. The checker would need to recompute only what a decision touches.
- **Intercompany matching is pairwise and simple.** Dozens of entities mean many pairs, several currencies, part payments and netting. A 31-day in-transit rule will not cover them.
- **Keyword rules for mappings** catch a few wrong mappings well. With thousands of accounts they will raise many false alarms, and a reviewed mapping table with its own history is needed.
- **Ownership is one level deep.** There are no sub-subsidiaries, step acquisitions, disposals or changes in ownership during the year.
- **Agent cost grows with the number of issues.** Each issue is investigated twice, one after another. Hundreds of issues need triage, parallel runs and reuse of last month's answers.

## One thing I think is underestimated

**Materiality, and what an honest null costs.** One 40,000 SGD bank account, under 0.1% of group assets, makes five of the twelve control figures null, including profit and total equity. The brief rewards that, and this system does it on purpose: nothing is invented. But a CFO cannot sign a report with no profit figure, and a human accountant would book the account at the average rate, say so in a note, and move on, because the amount cannot change any decision. A real product needs a third path between "null" and "guess": an estimate that is explicitly labelled, limited by a materiality threshold, approved by a named person, and reversed automatically when the real rate arrives. Building that safely, so that it never becomes a quiet way to fill gaps, is harder than the consolidation itself.
