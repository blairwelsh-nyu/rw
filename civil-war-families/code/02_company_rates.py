"""Company-level death rates from the parsed Louisiana roster.

Input : data/built/la_soldiers.csv
Output: data/built/aggregate/la_company_rates.csv   (aggregate; safe to commit)
        data/built/la_soldiers_loo.csv              (soldier file with leave-one-out rate)
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / "data/built/la_soldiers.csv", dtype=str).fillna("")
d["dead"] = d.fate.isin(["killed", "died of wounds", "died of disease/other"]).astype(int)
d["combat_dead"] = d.fate.isin(["killed", "died of wounds"]).astype(int)
d["known"] = (d.fate != "unknown").astype(int)
d["militia"] = d.regiment.str.contains("Militia").astype(int)

# analysis sample: volunteer units (not state militia) with a regiment and company letter
s = d[(d.militia == 0) & (d.regiment != "") & (d.company != "")].copy()
s["company_id"] = s.regiment + " / " + s.company
g = s.groupby("company_id")
s["n_co"] = g.dead.transform("size")
s["loo_death_rate"] = (g.dead.transform("sum") - s.dead) / (s.n_co - 1).where(s.n_co > 1)
s["loo_combat_rate"] = (g.combat_dead.transform("sum") - s.combat_dead) / (s.n_co - 1).where(s.n_co > 1)

co = g.agg(regiment=("regiment", "first"), company=("company", "first"), n=("dead", "size"),
           deaths=("dead", "sum"), combat_deaths=("combat_dead", "sum"), known=("known", "sum")).reset_index()
co["death_rate"] = co.deaths / co.n
co["combat_death_rate"] = co.combat_deaths / co.n
co["share_fate_known"] = co.known / co.n
(ROOT / "data/built/aggregate").mkdir(parents=True, exist_ok=True)
co.to_csv(ROOT / "data/built/aggregate/la_company_rates.csv", index=False)
s.to_csv(ROOT / "data/built/la_soldiers_loo.csv", index=False)

big = co[co.n >= 30]
print("entries total", len(d), "| militia", int(d.militia.sum()), "| analysis sample", len(s))
print("companies", len(co), "| with >=30 men", len(big), "| men in those", int(big.n.sum()))
print("death rate, analysis sample: %.3f (combat %.3f)" % (s.dead.mean(), s.combat_dead.mean()))
print("company death rate (n>=30): mean %.3f sd %.3f p10 %.3f p50 %.3f p90 %.3f" % (
    big.death_rate.mean(), big.death_rate.std(), *big.death_rate.quantile([.1, .5, .9])))
# variance decomposition: how much company variation is within regiment?
big = big.assign(reg_mean=big.groupby("regiment").death_rate.transform("mean"))
tot = big.death_rate.var()
within = (big.death_rate - big.reg_mean).var()
print("share of company variance within regiment: %.2f" % (within / tot))
arm = big.regiment.str.extract(r"(Inf|Cav|HvyArty|Arty)")[0].fillna("other")
print(big.groupby(arm).agg(companies=("n", "size"), men=("n", "sum"), death_rate=("death_rate", "mean")).round(3))
print(big.sort_values("n", ascending=False).head(8)[["company_id", "n", "deaths", "death_rate"]])
