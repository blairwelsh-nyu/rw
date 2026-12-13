"""Company-level death rates from the parsed North Carolina roster (Moore 1882).

Input : data/built/nc_soldiers.csv
Output: data/built/aggregate/nc_company_rates.csv (aggregate), data/built/nc_soldiers_loo.csv (individual)
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / "data/built/nc_soldiers.csv", dtype=str).fillna("")
d["dead"] = d.fate.isin(["killed", "died of wounds", "died of disease/other"]).astype(int)
d["combat_dead"] = d.fate.isin(["killed", "died of wounds"]).astype(int)
d["has_remark"] = (d.fate != "unknown").astype(int)
s = d[d.regiment.str.match(r"^\d+ (Regt|Battn)$") & d.company.str.match(r"^[A-M]$")].copy()
s["company_id"] = s.regiment + " / " + s.company
g = s.groupby("company_id")
s["n_co"] = g.dead.transform("size")
s["loo_death_rate"] = (g.dead.transform("sum") - s.dead) / (s.n_co - 1).where(s.n_co > 1)
s["loo_combat_rate"] = (g.combat_dead.transform("sum") - s.combat_dead) / (s.n_co - 1).where(s.n_co > 1)
co = g.agg(regiment=("regiment", "first"), company=("company", "first"), arm=("arm", lambda x: x.mode().iloc[0]),
           n=("dead", "size"), deaths=("dead", "sum"), combat_deaths=("combat_dead", "sum"), with_remark=("has_remark", "sum"),
           home_county=("enlistment_place", lambda x: x[x != ""].mode().iloc[0] if (x != "").any() else ""),
           home_county_share=("enlistment_place", lambda x: x[x != ""].value_counts(normalize=True).iloc[0] if (x != "").any() else 0)).reset_index()
co["death_rate"] = co.deaths / co.n
co["combat_death_rate"] = co.combat_deaths / co.n
co["share_with_remark"] = co.with_remark / co.n
(ROOT / "data/built/aggregate").mkdir(parents=True, exist_ok=True)
co.to_csv(ROOT / "data/built/aggregate/nc_company_rates.csv", index=False)
s.to_csv(ROOT / "data/built/nc_soldiers_loo.csv", index=False)
big = co[co.n >= 30]
print("entries", len(d), "| analysis sample (numbered unit, lettered company)", len(s))
print("companies", len(co), "| with >=30 men", len(big), "| men in those", int(big.n.sum()))
print("death rate %.3f | combat %.3f | share with any remark %.3f" % (s.dead.mean(), s.combat_dead.mean(), s.has_remark.mean()))
print("company death rate (n>=30): mean %.3f sd %.3f p10 %.3f p50 %.3f p90 %.3f" % (
    big.death_rate.mean(), big.death_rate.std(), *big.death_rate.quantile([.1, .5, .9])))
print("company combat death rate (n>=30): mean %.3f sd %.3f" % (big.combat_death_rate.mean(), big.combat_death_rate.std()))
big = big.assign(rm=big.groupby("regiment").death_rate.transform("mean"), rc=big.groupby("regiment").combat_death_rate.transform("mean"))
print("share of company variance within regiment: all deaths %.2f | combat %.2f" % (
    (big.death_rate - big.rm).var() / big.death_rate.var(), (big.combat_death_rate - big.rc).var() / big.combat_death_rate.var()))
print("median share of a company from its modal county: %.2f" % big.home_county_share.median())
print(big.groupby("arm").agg(companies=("n", "size"), men=("n", "sum"), death_rate=("death_rate", "mean"), combat=("combat_death_rate", "mean")).round(3))
