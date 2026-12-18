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

**What an honest null costs, and why the answer is not an estimate.** One 40,000 SGD bank account, under 0.1% of group assets, makes five of the twelve control figures null, including profit and total equity. It is tempting to fill the gap with the year's average rate and a note, and the first draft of this page proposed exactly that, as an estimate a person approves. I decided against it. Once a system can fill a gap with a labelled estimate, the label gets lost in the next report, and nobody can tell which figures are real. The work that is underestimated is making the null useful instead: it must name the one input it is waiting for (here, the GBP/SGD closing rate for 31 December), every figure that input touches, and the issue to send to the person who can supply it. Then the fix is one line in `fx_rates.csv` and a re-run, and every figure is exact again. Getting the missing input quickly, from the right person, matters more than any estimate.
