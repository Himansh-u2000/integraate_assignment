"""A second, independent calculation of the key figures, straight from the raw files.

It uses only the csv, json, re and decimal modules: no code from the `northwind`
package. It does the accounting the short way (whole balances and formulas,
not line-by-line postings), so a bug in the engine would not repeat here.

Run from the repository root, after `python -m northwind run`:

    python validation/hand_check.py

or, for another data folder and the outputs the engine wrote from it:

    python validation/hand_check.py --data-dir <folder> --output-dir <folder>

It prints each figure twice (hand and engine) and exits 1 if any differ.
The same judgement calls are made as in the engine, and each is named below:
UK 2310 is read as deferred income (2300); the SGD bank is left out when there
is no GBP/SGD closing rate (and then the figures that need it must be null);
the US investment in the UK equals the UK's share capital; 20% of India's
translation difference goes to the NCI.
"""

import argparse
import csv
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal as D, getcontext
from pathlib import Path

getcontext().prec = 34
ROOT = Path(__file__).resolve().parent.parent
options = argparse.ArgumentParser(description=__doc__.splitlines()[0])
options.add_argument("--data-dir", type=Path, default=ROOT / "Integraate_Assignment" / "Northwind_TakeHome_v2" / "data")
options.add_argument("--output-dir", type=Path, default=ROOT / "output")
args = options.parse_args()
DATA, OUT = args.data_dir, args.output_dir


def rows(name):
    with open(DATA / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def money(x):
    return None if x is None else x.quantize(D("0.01"), rounding=ROUND_HALF_UP)


# --- rates: quote currency per 1 base currency, as the file says --------------
# Spot rates only for India's acquisition day; another spot (the 2016 one for
# the UK, say) would otherwise overwrite it here.
india_bought = next(r for r in rows("entities.csv") if r["entity_id"] == "IN")["acquisition_date"]
rate = {(r["base_currency"], r["quote_currency"], r["rate_type"]): D(r["rate"]) for r in rows("fx_rates.csv")
        if r["rate_type"] != "spot" or r["as_of"] == india_bought}
sgd_closing = rate.get(("GBP", "SGD", "closing"))  # None in the bundle
usd = {k[2]: v for k, v in rate.items() if k[:2] == ("GBP", "USD")}
inr = {t: usd[t] * rate["USD", "INR", t] for t in ("closing", "spot", "h2_average")}  # GBP/INR via USD (policy 2)

coa = {r["account_code"]: r for r in rows("group_coa.csv")}
map_uk = {r["local_code"]: r["group_code"] for r in rows("map_uk.csv")}
map_uk["2310"] = "2300"  # "Deferred income" is a liability; the map file says revenue
map_in = {r["local_code"]: r["group_code"] for r in rows("map_in.csv")}
is_pl = lambda acc: coa[acc]["statement"] == "PL"

# --- journals: decide each one from the file alone ----------------------------
journals = json.loads((DATA / "adjustments.json").read_text(encoding="utf-8"))["entries"]
rejected, held, posted, seen = [], [], [], {}
for j in journals:
    lines = tuple(sorted((l["account"], D(l["debit"]), D(l["credit"])) for l in j["lines"]))
    known = {"US": coa, "UK": map_uk, "IN": map_in}[j["entity"]]
    if sum(l[1] for l in lines) != sum(l[2] for l in lines) or not j["date"].startswith("2024"):
        rejected.append(j["id"])  # does not balance, or dated outside FY2024
    elif any(l[0] not in known for l in lines):
        held.append(j["id"])  # an account with no group mapping
    elif (j["entity"], lines) in seen:
        held.append(j["id"])  # the same lines as an earlier journal: a possible repeat
    else:
        seen[(j["entity"], lines)] = j["id"]
        posted.append(j)

# --- balances in GBP by (entity, group account); debit = plus -----------------
bal = {}


def add(entity, acc, gbp):
    bal[(entity, acc)] = bal.get((entity, acc), D(0)) + gbp


for r in rows("tb_us.csv"):
    acc, amt = r["account_code"], D(r["debit"]) - D(r["credit"])
    if is_pl(acc):
        add("US", acc, amt / usd["average"])
    elif acc[0] in "12":
        add("US", acc, amt / usd["closing"])
sgd_bank = None
for r in rows("tb_uk.csv"):
    if r["nominal_code"] == "1210":
        if sgd_closing is None:
            continue  # SGD bank: no GBP/SGD closing rate, so its value is unknown
        sgd_bank = D(r["txn_amount"]) / sgd_closing  # policy 3: retranslated at the closing rate
        add("UK", map_uk["1210"], sgd_bank)
        add("UK", "7300", D(r["balance"]) - sgd_bank)  # the exchange difference (debit = loss)
        continue
    acc = map_uk[r["nominal_code"]]
    if acc[0] != "3":
        add("UK", acc, D(r["balance"]))
for r in rows("tb_in.csv"):
    acc = map_in[r["ledger_code"]]
    if acc[0] in "12":
        add("IN", acc, D(r["amount"]) * (1 if r["dr_cr"] == "Dr" else -1) / inr["closing"])
for r in rows("in_pl_monthly.csv"):  # India's income and expense since 1 July only
    if r["month"] >= "2024-07":
        add("IN", map_in[r["ledger_code"]], D(r["amount"]) * (1 if r["dr_cr"] == "Dr" else -1) / inr["h2_average"])
for j in posted:
    for l in j["lines"]:
        amt = D(l["debit"]) - D(l["credit"])
        if j["entity"] == "US":
            acc = l["account"]
            add("US", acc, amt / (usd["average"] if is_pl(acc) else usd["closing"]))
        elif j["entity"] == "UK":
            add("UK", map_uk[l["account"]], amt)
        else:
            acc = map_in[l["account"]]
            add("IN", acc, amt / (inr["h2_average"] if is_pl(acc) else inr["closing"]))

# --- intercompany (policy 5) ---------------------------------------------------
ic = rows("intercompany.csv")
us_ic = [r for r in ic if r["reporting_entity"] == "US"]
uk_ic = [r for r in ic if r["reporting_entity"] == "UK"]
uk_refs = {r["doc_ref"] for r in uk_ic}
transit_usd = sum(D(r["doc_amount"]) for r in us_ic if r["doc_ref"] not in uk_refs)
us_usd = sum(D(r["doc_amount"]) for r in us_ic)
uk_usd = sum(D(r["doc_amount"]) for r in uk_ic)
uk_gbp = sum(D(r["booked_amount"]) for r in uk_ic)
in_transit = transit_usd / usd["closing"]
uk_payable_loss = uk_usd / usd["closing"] - uk_gbp  # the UK's USD payable at the closing rate (policy 3)
ic_balance_gap = us_usd / usd["closing"] - uk_gbp
ic_pl_gap = us_usd / usd["average"] - uk_gbp
ic_fx = ic_pl_gap - in_transit  # income at the US average rate, expense at the UK's booking rates

# --- India: acquisition, goodwill, NCI (policy 4) ------------------------------
note = (DATA / "acquisition_note.md").read_text(encoding="utf-8")
consideration = D(re.search(r"Consideration:\*\*\s*INR\s*([\d,]+)", note).group(1).replace(",", ""))
net_assets = D(re.search(r"Net assets at completion\*\*\s*\|\s*\*\*([\d,]+)", note).group(1).replace(",", ""))
own = D(next(r for r in rows("entities.csv") if r["entity_id"] == "IN")["ownership_pct"]) / 100
us_tb = {r["account_code"]: D(r["debit"]) - D(r["credit"]) for r in rows("tb_us.csv")}
invest_in_usd, invest_uk_usd = us_tb["1610"], us_tb["1600"]

goodwill_inr = consideration - own * net_assets
goodwill_at_spot = goodwill_inr / inr["spot"]
goodwill_closing = goodwill_inr / inr["closing"]
india_profit_inr = -sum(
    D(r["amount"]) * (1 if r["dr_cr"] == "Dr" else -1) for r in rows("in_pl_monthly.csv") if r["month"] >= "2024-07"
) - sum(D(l["debit"]) - D(l["credit"]) for j in posted if j["entity"] == "IN" for l in j["lines"] if is_pl(map_in[l["account"]]))
india_profit = india_profit_inr / inr["h2_average"]
# translation difference on India's net assets (debit = loss)
india_td = -(net_assets * (1 / inr["closing"] - 1 / inr["spot"])
             + india_profit_inr * (1 / inr["closing"] - 1 / inr["h2_average"]))
nci_closing = (1 - own) * (net_assets / inr["spot"] + india_profit - india_td)

# --- US: translation difference on its net assets (debit = loss) ---------------
us_equity = -sum(v for k, v in us_tb.items() if k[0] == "3")
us_profit = -sum(v for k, v in us_tb.items() if is_pl(k)) - sum(
    D(l["debit"]) - D(l["credit"]) for j in posted if j["entity"] == "US" for l in j["lines"] if is_pl(l["account"]))
us_td = -((us_equity - invest_uk_usd) * (1 / usd["closing"] - 1 / usd["opening"])
          + us_profit * (1 / usd["closing"] - 1 / usd["average"])
          - invest_in_usd * (1 / usd["closing"] - 1 / usd["spot"]))
reserve_movement = -(us_td + own * india_td - (goodwill_closing - goodwill_at_spot))

# --- consolidation effects on the balances -----------------------------------
for e in ("US", "UK", "IN"):
    for acc in ("1250", "2150", "1600", "1610", "4200", "6300"):
        bal.pop((e, acc), None)  # intercompany and the investments cancel out
add("GROUP", "1700", goodwill_closing)
price_rounding = invest_in_usd / usd["spot"] - consideration / inr["spot"]  # the US rounded the price to the cent
add("GROUP", "7300", uk_payable_loss - ic_fx + price_rounding)


def total(test):
    return sum((v for (_, acc), v in bal.items() if test(acc)), D(0))


revenue = -total(lambda a: coa[a]["account_type"] == "Revenue")
liabilities = -total(lambda a: coa[a]["account_type"] == "Liability")
assets_known = total(lambda a: coa[a]["account_type"] == "Asset")
profit_known = -total(is_pl)

# --- compare with the engine --------------------------------------------------
cf = json.loads((OUT / "control_figures_hh.json").read_text(encoding="utf-8"), parse_float=D)
bs = json.loads((OUT / "balance_sheet.json").read_text(encoding="utf-8"), parse_float=D)
icd = cf["intercompany_difference"]


def cause(causes, start):
    """The engine's amount for a named cause; 0 when it lists none."""
    return next((c["amount"] for c in causes if c["cause"].startswith(start)), D(0))


checks = [
    ("group_revenue", revenue, cf["group_revenue"]),
    ("profit_nci", (1 - own) * india_profit, cf["profit_nci"]),
    ("nci_closing", nci_closing, cf["nci_closing"]),
    ("goodwill_closing", goodwill_closing, cf["goodwill_closing"]),
    ("translation_reserve_movement", reserve_movement, cf["translation_reserve_movement"]),
    ("intercompany_difference", ic_balance_gap, icd["amount"]),
    ("  cause: in transit", in_transit, cause(icd["causes"], "in transit")),
    ("  cause: UK payable retranslated", uk_payable_loss, cause(icd["causes"], "UK's foreign-currency payable")),
    ("  income and expense gap", ic_pl_gap, icd["income_and_expense"]["amount"]),
    ("  cause: in transit", in_transit, cause(icd["income_and_expense"]["causes"], "in transit")),
    ("  cause: exchange difference", ic_fx, cause(icd["income_and_expense"]["causes"], "exchange difference")),
    ("total liabilities", liabilities, bs["totals"]["total_liabilities"]["amount"]),
]
if sgd_closing is not None:  # every figure is known: check the ones that are null in the bundle too
    checks += [
        ("group_profit", profit_known, cf["group_profit"]),
        ("profit_owners", profit_known - (1 - own) * india_profit, cf["profit_owners"]),
        ("total_assets", assets_known, cf["total_assets"]),
        ("total_equity", assets_known - liabilities, cf["total_equity"]),
        ("sgd_bank_gbp", sgd_bank, cf["sgd_bank_gbp"]),
    ]
counts = {"posted": len(posted), "rejected": len(rejected), "held_for_review": len(held)}

width = max(len(c[0]) for c in checks) + 2
bad = 0
print(f"{'figure':<{width}}{'hand':>16}{'engine':>16}")
for name, hand, engine in checks:
    same = engine is not None and money(hand) == money(engine)
    bad += not same
    print(f"{name:<{width}}{money(hand):>16,}{'null' if engine is None else f'{money(engine):,}':>16}  {'AGREE' if same else 'DIFFER'}")
same = counts == cf["journals"]
bad += not same
print(f"{'journals':<{width}}{str(counts)}  {'AGREE' if same else 'DIFFER: engine ' + str(cf['journals'])}")
print(f"{'':<{width}}rejected {', '.join(rejected)}; held {', '.join(held)}")

null_checks = [] if sgd_closing is not None else [("group_profit", profit_known, cf["group_profit"]),
                                                  ("total_assets", assets_known, cf["total_assets"]),
                                                  ("sgd_bank_gbp", None, cf["sgd_bank_gbp"])]
if null_checks:
    print("\nNull in the engine (no GBP/SGD closing rate). The known parts, without the SGD bank, are:")
for name, hand, engine in null_checks:
    shown = "unknown" if hand is None else f"{money(hand):,} + the SGD part"
    ok = engine is None
    bad += not ok
    print(f"  {name:<20}{shown:<32}engine: {'null' if ok else engine}  {'AGREE' if ok else 'DIFFER (should be null)'}")

print("\nRESULT:", "every figure agrees" if not bad else f"{bad} figure(s) differ")
sys.exit(1 if bad else 0)
