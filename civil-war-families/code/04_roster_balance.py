"""Roster-internal exogeneity pre-test for Study A (Louisiana).

Are company death rates predicted by the pre-war traits of the men in the company, once
enlistment place and period are held fixed? Traits come from the roster itself (birthplace,
occupation, age, marital status, residence), recorded for a minority of men. This is a stand-in
for the test in the brief, which needs 1860 census wealth and slaveholding (names required).

Input : data/built/la_soldiers_loo.csv
Output: output/studyA_roster_balance.csv, output/studyA_roster_balance.png
"""
from pathlib import Path
import re
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
s = pd.read_csv(ROOT / "data/built/la_soldiers_loo.csv", dtype=str).fillna("")
s["dead"] = s.dead.astype(int)
s["combat_dead"] = s.combat_dead.astype(int)


def place(p):
    p = re.sub(r"[^a-z ]", "", p.lower().replace("- ", ""))
    if "orleans" in p: return "New Orleans"
    if "moore" in p: return "Camp Moore"
    for k in ["monroe", "lewis", "pratt", "baton rouge", "natchitoches", "alexandria", "shreveport", "mansfield"]:
        if k in p: return k.title()
    return "Other" if p.strip() else ""


US = ("louis lou new orleans mississippi miss georgia alabama ala new york kentucky virginia tennessee south carolina "
      "north carolina ohio maryland missouri texas arkansas florida penn massachusetts maine indiana illinois").split()
s["en_place"] = s.enlistment_place.map(place)
s["en_period"] = s.enlistment_date.str[:4] + "H" + np.where(s.enlistment_date.str[5:7].replace("", "01").astype(int) <= 6, "1", "2")
s.loc[s.enlistment_date == "", "en_period"] = ""
bp = s.birthplace.str.lower()
s["foreign"] = np.where(bp == "", np.nan, (~bp.apply(lambda b: any(u in b for u in US))).astype(float))
oc = s.occupation.str.lower()
s["farmer"] = np.where(oc == "", np.nan, oc.str.contains("farm|fanner|planter").astype(float))
s["laborer"] = np.where(oc == "", np.nan, oc.str.contains("labor").astype(float))
s["married"] = np.where(s.marital == "", np.nan, (s.marital == "married").astype(float))
s["age"] = pd.to_numeric(s.age_at_enlistment, errors="coerce").where(lambda a: a.between(14, 60))
rs = s.residence.str.lower().str.replace("- ", "")
s["res_new_orleans"] = np.where(rs == "", np.nan, rs.str.contains("orleans").astype(float))
TRAITS = ["foreign", "farmer", "laborer", "married", "age", "res_new_orleans"]


def mode(x):
    x = x[x != ""]
    return x.mode().iloc[0] if len(x) else ""


g = s.groupby("company_id")
co = g.agg(n=("dead", "size"), death_rate=("dead", "mean"), combat_rate=("combat_dead", "mean"), regiment=("regiment", "first"),
           en_place=("en_place", mode), en_period=("en_period", mode)).reset_index()
for t in TRAITS:
    co[t] = g[t].mean().values
    co[t + "_n"] = g[t].count().values
co = co[(co.n >= 30) & (co.en_place != "") & (co.en_period != "")].copy()
co["cell"] = co.en_place + " | " + co.en_period
co["arm"] = co.regiment.str.extract(r"(Inf|Cav|HvyArty|Arty)")[0].fillna("other")
co["y"] = (co.death_rate - co.death_rate.mean()) / co.death_rate.std()
co["yc"] = (co.combat_rate - co.combat_rate.mean()) / co.combat_rate.std()
co["noncombat"] = co.death_rate - co.combat_rate
co["yn"] = (co.noncombat - co.noncombat.mean()) / co.noncombat.std()
print("companies in test:", len(co), "| enlistment cells:", co.cell.nunique(), "| men:", int(co.n.sum()))

rows = []
for t in TRAITS:
    d = co[co[t + "_n"] >= 5].copy()
    d["x"] = (d[t] - d[t].mean()) / d[t].std()
    for spec, f in [("no controls", "y ~ x"), ("enlistment place x period FE", "y ~ x + C(cell)"),
                    ("FE + arm of service", "y ~ x + C(cell) + C(arm)"),
                    ("regiment FE (within regiment)", "y ~ x + C(regiment)"),
                    ("combat deaths only, FE + arm", "yc ~ x + C(cell) + C(arm)"),
                    ("non-combat deaths only, FE + arm", "yn ~ x + C(cell) + C(arm)")]:
        m = smf.ols(f, d).fit(cov_type="cluster", cov_kwds={"groups": d.regiment})
        rows.append(dict(trait=t, spec=spec, coef=m.params["x"], se=m.bse["x"], p=m.pvalues["x"], companies=len(d)))
res = pd.DataFrame(rows)
res.to_csv(ROOT / "output/studyA_roster_balance.csv", index=False)
print(res.round(3).to_string(index=False))

# joint test, companies with all traits
d = co[(co[[t + "_n" for t in TRAITS]] >= 5).all(axis=1)].copy()
m = smf.ols("y ~ " + " + ".join(TRAITS) + " + C(cell) + C(arm)", d).fit()
jt = m.f_test(" = ".join(TRAITS) + " = 0")
print("joint F-test of all traits (n=%d companies): F=%.2f p=%.3f" % (len(d), float(jt.fvalue), float(jt.pvalue)))
with open(ROOT / "output/studyA_roster_balance_joint.txt", "w") as fh:
    fh.write("joint F-test, all roster traits, FE + arm: companies=%d F=%.2f p=%.3f\n" % (len(d), float(jt.fvalue), float(jt.pvalue)))

LAB = {"foreign": "Share foreign-born", "farmer": "Share farmers or planters", "laborer": "Share labourers",
       "married": "Share married", "age": "Mean age at enlistment", "res_new_orleans": "Share resident in New Orleans"}
fig, ax = plt.subplots(figsize=(7.8, 4.6))
specs = [("FE + arm of service", "o", "0.0"), ("combat deaths only, FE + arm", "s", "0.4"),
         ("non-combat deaths only, FE + arm", "D", "0.7")]
NAMES = {"FE + arm of service": "All deaths", "combat deaths only, FE + arm": "Killed or died of wounds",
         "non-combat deaths only, FE + arm": "Died of disease or other causes"}
for j, (sp, mk, col) in enumerate(specs):
    r = res[res.spec == sp].set_index("trait").loc[TRAITS]
    y = np.arange(len(TRAITS))[::-1] + (1 - j) * 0.22
    ax.errorbar(r.coef, y, xerr=1.96 * r.se, fmt=mk, color=col, ms=5, lw=1.2, capsize=0, label=NAMES[sp])
ax.axvline(0, color="0.5", lw=0.8)
ax.set_yticks(np.arange(len(TRAITS))[::-1])
ax.set_yticklabels([LAB[t] for t in TRAITS])
ax.set_xlabel("Change in company death rate (SD) per 1 SD of company trait, 95% CI\nControls: enlistment place x half-year, arm of service. 66 to 370 companies per row.", fontsize=8)
ax.set_title("Louisiana: do pre-war traits of a company predict its death rate?", fontsize=10, loc="left")
ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(1.0, 1.0))
for sp_ in ["top", "right"]:
    ax.spines[sp_].set_visible(False)
fig.tight_layout()
fig.savefig(ROOT / "output/studyA_roster_balance.png", dpi=200)
