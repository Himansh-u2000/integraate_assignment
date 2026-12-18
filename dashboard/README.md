# Northwind dashboard

A read-only page to explore the consolidation results in a browser.

**Not one of the deliverables.** The brief does not ask for a dashboard. I added it for my own understanding of the data, because the output JSON files are hard to audit by eye. It reads the data and output files and never changes them; every figure on it comes from the engine's outputs. An AI helper agent built it and I checked it in a browser ([transcript](../transcripts/session-2-subagent-dashboard.md)).

## Build it

```
py dashboard/build_dashboard.py
```

This needs only Python. It reads the data and output files and writes one file:
`dashboard/northwind_dashboard.html`.
The same inputs always give the same file.

## Open it

Double-click `dashboard/northwind_dashboard.html`. No server and no internet are needed.
Use the "Data set" box at the top to switch between the original bundle, clean data and edited clean data.

## The tabs

- **Overview**: run status, gates passed, issue counts, the 12 control figures, and a table to compare data sets.
- **Statements**: balance sheet, profit and loss, and changes in equity.
- **Trial balance**: every group account. Search it, or filter BS and PL.
- **Eliminations**: the elimination postings, grouped by entry. Click an entry to open it.
- **Issues**: filter by action and category, or search the text.
- **Trace**: pick a figure, account or posting and follow it down to the real source line.
- **Gates**: all checks by stage, with result, detail and what was not checked.
- **Agent proposals**: shown only when the data set has them. The model's own words are marked as not checked.

Amber "null" means the number cannot be worked out. Hover to see why.
Any ref, account, posting or figure name you can click opens in Trace.

`dashboard_template.html` is the page layout that the build script fills in. Keep it next to the script.
