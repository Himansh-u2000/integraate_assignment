# Two extra data sets: clean, and clean with edited values

The original bundle has deliberate problems: wrong mappings, bad journals, missing rates, a prompt injection. These two data sets check the other side: that the engine gives a full, correct report when nothing is wrong, and that its figures move by exactly the right amount when values change.

| Folder | What it is |
|---|---|
| `clean/data` | The bundle with every known problem fixed (13 changes). |
| `clean_edited/data` | The clean data with 5 values edited (11 text changes). Every file still agrees with the others. |
| `clean/output`, `clean_edited/output` | What the engine wrote from each. |

The original bundle is never changed. `make_scenarios.py` builds both folders from it. Every change there is one exact text replacement, listed with its reason.

## Run it

```
python validation/scenarios/make_scenarios.py
python -m northwind run --data-dir validation/scenarios/clean/data --output-dir validation/scenarios/clean/output
python -m northwind run --data-dir validation/scenarios/clean_edited/data --output-dir validation/scenarios/clean_edited/output
python validation/hand_check.py --data-dir validation/scenarios/clean/data --output-dir validation/scenarios/clean/output
python validation/hand_check.py --data-dir validation/scenarios/clean_edited/data --output-dir validation/scenarios/clean_edited/output
python validation/scenarios/predict_edits.py
```

## 1. The clean data

| Problem in the bundle | Fix in `clean/data` |
|---|---|
| ISS-003: UK 2310 *Deferred income* mapped to revenue | Mapped to 2300 Deferred income |
| ISS-004, ISS-005: JE-006 does not balance, and its memo is a prompt injection | Debit set to 50,000.00, the amount on its other line; the memo replaced with a normal one |
| ISS-006: JE-016 uses `IN-GST-ITC`, which has no mapping | `map_in.csv` maps it to 1400 (GST input credit is tax to be recovered: a current asset) |
| ISS-007: JE-017 is dated 6 January 2025 | Removed: it belongs to FY2025 |
| ISS-008: JE-019 repeats JE-014 | Removed |
| ISS-009: no GBP/USD rate for 2016-03-01, when the US bought the UK | Added at 1.2700, a test value: it makes the 1,270,000 USD cost exactly 1,000,000 GBP, the UK's share capital, which agrees with last year's group report. It is not the market rate of that day |
| ISS-010, ISS-016: no GBP/SGD closing rate | Added at 1.7090, close to the market rate on 31 December 2024 |
| ISS-011: UK booked INV-US-2257 at 1.3370 | Booked at 1.2700: 123,984.25 GBP |
| ISS-012: INV-US-2291 is in the US books only (in transit) | Recorded by the UK too, at the closing rate: 8,108.54 GBP. The UK trial balance's payable (2150) and expense (8210) move by the same 14,321.66 GBP, so it still balances |
| ISS-014, ISS-015: the UK subledgers are 45,000 below the trial balance | Set equal to the trial balance |

**Result:**
- The run is COMPLETE: 36 of 36 gates pass.
- No figure is null.
- All 18 journals are posted: none rejected or held.
- The independent hand check agrees to the penny on all 17 figures it checks and on the journal counts. That includes the five figures that are null with the bundle.

Three issues remain. None of them is a mistake in the data:
- **ISS-001:** UK wages are on two rows, one per cost centre (a part of the business that costs are charged to). They are added together. This is a note.
- **ISS-002:** India's year starts in April, but the group owns India only from 1 July. So India's income and expenses are cut by month. This is a note.
- **ISS-003:** a working assumption: the NCI takes 20% of India's translation difference. The NCI (non-controlling interest) is the 20% of India the group does not own. This is a question of accounting policy, which data cannot settle. It is a switch in `config/settings.toml`.

| Figure (GBP) | Bundle | Clean |
|---|---:|---:|
| group_revenue | 28,301,607.81 | 28,340,731.44 |
| group_profit | null | 2,872,300.08 |
| total_assets | null | 28,580,701.92 |
| total_equity | null | 18,448,134.81 |
| sgd_bank_gbp | null | 23,405.50 |
| intercompany_difference | 20,066.42 | 5,744.76 |

The bundle's revenue is lower because, with the corrections, JE-006 now posts a 50,000 USD revenue release. The intercompany difference is now one named cause only: UK's USD payable retranslated at the closing rate (policy 3). Nothing is in transit.

## 2. The edited pass

Each edit keeps every trial balance balanced. Before the engine ran on the edited data, `predict_edits.py` worked out each figure's change by formula, with no engine code. It uses the policy rates: income and expense at the average rate, assets and liabilities at the closing rate, the difference to the translation reserve, and India 80% owned.

| Edit | Predicted change |
|---|---|
| E1: US sells 200,000 USD more, for cash | Revenue and profit +156,494.52 (at 1.2780); assets and equity +159,616.92 (at 1.2530); translation reserve +3,122.40 |
| E2: UK pays 50,000 GBP more overheads from the bank | Profit, assets and equity −50,000.00 |
| E3: India sells 10,000,000 INR more on credit in December | Revenue and profit +92,771.44; NCI's profit +18,554.29; assets and equity +93,212.40; NCI +18,642.48; reserve +352.77 |
| E4: JE-001's bonus is 95,000 USD, not 85,000 | Profit −7,824.73; equity −7,980.85; reserve −156.12 |
| E5: GBP/SGD closing rate 1.6500, not 1.7090 | SGD bank, profit, assets and equity +836.92 |

| Figure (GBP) | Clean | Predicted | Engine |
|---|---:|---:|---:|
| group_revenue | 28,340,731.44 | 28,589,997.40 | 28,589,997.40 |
| group_profit | 2,872,300.08 | 3,064,578.24 | 3,064,578.24 |
| profit_owners | 2,811,442.02 | 2,985,165.89 | 2,985,165.89 |
| profit_nci | 60,858.06 | 79,412.35 | 79,412.35 |
| nci_closing | 1,325,107.53 | 1,343,750.01 | 1,343,750.01 |
| goodwill_closing | 1,375,815.07 | 1,375,815.07 | 1,375,815.07 |
| translation_reserve_movement | 44,487.34 | 47,806.39 | 47,806.39 |
| total_assets | 28,580,701.92 | 28,784,368.16 | 28,784,368.16 |
| total_equity | 18,448,134.81 | 18,643,820.22 | 18,643,820.22 |
| sgd_bank_gbp | 23,405.50 | 24,242.42 | 24,242.42 |

**Result:**
- Every prediction agrees with the engine to the penny.
- The intercompany difference and the journal counts do not change, as predicted.
- The hand check also agrees on every figure of the edited data.
- Each run, repeated into an empty folder, gives byte-identical files.

## Found on the way

The first clean run flagged the UK's booking of INV-US-2291 as "unusual", although it was booked at exactly the closing rate. The cause: 10,160.00 / 1.2530, rounded to the penny, is 8,108.54. That implies a rate of 1.25299992…, a hair below the lowest rate in the file. The message also said the file had no rate for 31 December, which was wrong. The check now allows for the booked amount's rounding to the penny, and it names the file's rate for that day when there is one. See `VALIDATION.md`, row 21.

Adding the rounded totals by hand, liabilities (10,132,567.10) plus equity (18,448,134.81) come to 28,580,701.91, one cent below total assets (28,580,701.92). That is because each total is rounded on its own. The balance sheet shows liabilities and equity as 28,580,701.92, with `rounding_difference: 0.01`, and the unrounded figures balance exactly.
