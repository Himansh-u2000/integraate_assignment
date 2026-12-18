"""Predict, by formula, how each control figure moves between clean and clean_edited.

No engine code: each edit's effect is worked out from the policy rates alone
(income and expense at the average rate, assets and liabilities at the closing
rate, the difference to the translation reserve; India 80% owned). If the
engine's outputs for both folders exist, each prediction is then compared
with them, to the cent. Run from the repository root:

    python validation/scenarios/predict_edits.py
"""

import csv
import json
import sys
from decimal import ROUND_HALF_UP, Decimal as D, getcontext
from pathlib import Path

getcontext().prec = 34
HERE = Path(__file__).resolve().parent
CLEAN, EDITED = HERE / "clean", HERE / "clean_edited"


def rates(folder):
    with open(folder / "data" / "fx_rates.csv", encoding="utf-8", newline="") as f:
        return {(r["base_currency"], r["quote_currency"], r["rate_type"]): D(r["rate"]) for r in csv.DictReader(f)
                if r["rate_type"] != "spot"}


r = rates(CLEAN)
usd_avg, usd_close = r["GBP", "USD", "average"], r["GBP", "USD", "closing"]
inr_h2 = r["GBP", "USD", "h2_average"] * r["USD", "INR", "h2_average"]  # policy 2: through USD
inr_close = usd_close * r["USD", "INR", "closing"]
own = D("0.8")
sgd_old, sgd_new = r["GBP", "SGD", "closing"], rates(EDITED)["GBP", "SGD", "closing"]

FIGURES = ["group_revenue", "group_profit", "profit_owners", "profit_nci", "nci_closing", "goodwill_closing",
           "translation_reserve_movement", "total_assets", "total_equity", "sgd_bank_gbp"]
ZERO = dict.fromkeys(FIGURES, D(0))


def effect(**moves):
    return {**ZERO, **moves}


# Each edit (see make_scenarios.py), and what it must do to each figure.
e1 = D(200000)  # US: revenue and cash, USD
e2 = D(50000)  # UK: overheads paid from the bank, GBP
e3 = D(10000000)  # India: December revenue and debtors, INR
e4 = D(10000)  # US: JE-001 bonus expense and accrual, USD
EDITS = {
    "E1 US +200,000 USD revenue, for cash": effect(
        group_revenue=e1 / usd_avg, group_profit=e1 / usd_avg, profit_owners=e1 / usd_avg,
        total_assets=e1 / usd_close, total_equity=e1 / usd_close,
        translation_reserve_movement=e1 / usd_close - e1 / usd_avg),
    "E2 UK +50,000 GBP overheads, from the bank": effect(
        group_profit=-e2, profit_owners=-e2, total_assets=-e2, total_equity=-e2),
    "E3 India +10,000,000 INR December revenue, on credit": effect(
        group_revenue=e3 / inr_h2, group_profit=e3 / inr_h2, profit_owners=own * e3 / inr_h2,
        profit_nci=(1 - own) * e3 / inr_h2, nci_closing=(1 - own) * e3 / inr_close,
        total_assets=e3 / inr_close, total_equity=e3 / inr_close,
        translation_reserve_movement=own * (e3 / inr_close - e3 / inr_h2)),
    "E4 US JE-001 bonus +10,000 USD (expense and accrual)": effect(
        group_profit=-e4 / usd_avg, profit_owners=-e4 / usd_avg, total_equity=-e4 / usd_close,
        translation_reserve_movement=-(e4 / usd_close - e4 / usd_avg)),
    "E5 GBP/SGD closing 1.7090 -> 1.6500 (UK's 40,000 SGD bank)": effect(
        sgd_bank_gbp=D(40000) / sgd_new - D(40000) / sgd_old, group_profit=D(40000) / sgd_new - D(40000) / sgd_old,
        profit_owners=D(40000) / sgd_new - D(40000) / sgd_old, total_assets=D(40000) / sgd_new - D(40000) / sgd_old,
        total_equity=D(40000) / sgd_new - D(40000) / sgd_old),
}
total = {f: sum((e[f] for e in EDITS.values()), D(0)) for f in FIGURES}


def cents(x):
    return x.quantize(D("0.01"), rounding=ROUND_HALF_UP)


print("Predicted change in each control figure (GBP), edit by edit:")
for name, e in EDITS.items():
    moved = ", ".join(f"{f} {cents(v):+,}" for f, v in e.items() if v)
    print(f"  {name}:\n    {moved}")
print("  Unchanged by every edit: intercompany_difference and goodwill_closing; journals stay 18 / 0 / 0")


def full(folder):
    """Each control figure at full precision, from the engine's lineage.json."""
    path = folder / "output" / "lineage.json"
    if not path.is_file():
        return None
    lineage = json.loads(path.read_text(encoding="utf-8"), parse_float=D)
    return {name: lineage["figures"][key]["amount_full"] for name, key in lineage["control_figures"].items()}


before, after = full(CLEAN), full(EDITED)
if before is None or after is None:
    print("\nNo engine outputs for both folders yet: run the engine on each, then this again (README.md).")
    sys.exit(0)

cf = {f: json.loads((folder / "output" / "control_figures_hh.json").read_text(encoding="utf-8"), parse_float=D)
      for f, folder in (("before", CLEAN), ("after", EDITED))}
bad = 0
print(f"\n{'figure':<30}{'clean':>16}{'predicted':>16}{'engine':>16}")
for f in FIGURES:
    predicted = cents(D(before[f]) + total[f])
    engine = cf["after"][f]
    same = engine is not None and cents(engine) == predicted
    bad += not same
    print(f"{f:<30}{cf['before'][f]:>16,}{predicted:>16,}{'null' if engine is None else f'{cents(engine):,}':>16}  "
          f"{'AGREE' if same else 'DIFFER'}")
for f in ("intercompany_difference", "journals"):
    old, new = cf["before"][f], cf["after"][f]
    old, new = (old["amount"], new["amount"]) if f == "intercompany_difference" else (old, new)
    same = old == new
    bad += not same
    print(f"{f:<30}{'unchanged' if same else f'{old} -> {new}':>48}  {'AGREE' if same else 'DIFFER'}")
print("\nRESULT:", "every prediction agrees" if not bad else f"{bad} figure(s) differ")
sys.exit(1 if bad else 0)
