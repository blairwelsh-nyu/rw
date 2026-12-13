"""Cohort design on full populations (no record linking).

Idea: Klan violence in 1868-71 hit the first freedpeople's schools. Black children of school age in
those years should then be less literate as adults, relative to older Black cohorts in the same
county, in heavy-Klan counties compared with other counties of the same state. Uses everyone
enumerated in 1880 (both sexes) by county of residence in 1880.

  literate = b_c * heavy x cohort + county FE + state x cohort FE        (cells weighted by people)
  cohorts by age in 1880: 10-14 (schooled after the Klan), 15-19 and 20-24 (school age in 1868-71),
  25-29 (partly), 30-59 (adult by 1868; reference).
Checks: same regression for whites (should be flat); Black minus white (triple difference);
the same age groups in the 1870 census (age profile before the cohorts were exposed).
Standard errors clustered on county.

Input : data/raw/ipums/fc1880_us__*.csv.gz, fc1870_south_black__*.csv.gz, klan_hearings_county_index.csv
Output: data/built/aggregate/cohort_literacy_cells.csv, output/cohort_literacy_estimates.csv, output/cohort_literacy_plot.png
"""
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.api as sm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
SIX = [1, 12, 13, 28, 37, 45]
BINS = [10, 15, 20, 25, 30, 60]; LABS = ["10-14", "15-19", "20-24", "25-29", "30-59"]

def cells(path, year, cols):
    out = []
    for ch in pd.read_csv(path, usecols=cols, chunksize=2_000_000):
        ch = ch[ch.STATEFIP.isin(SIX) & ch.AGE.between(10, 59)] if "STATEFIP" in ch else ch[ch.AGE.between(10, 59)]
        if "RACE" not in ch: ch = ch.assign(RACE=2)
        ch = ch[ch.RACE.isin([1, 2]) & ch.LIT.isin([1, 2, 3, 4])]
        ch = ch.assign(lit=(ch.LIT == 4).astype(int), coh=pd.cut(ch.AGE, BINS, right=False, labels=LABS))
        out.append(ch.groupby(["STATEFIP", "COUNTYICP", "RACE", "SEX", "coh"], observed=True).lit.agg(["sum", "size"]).reset_index())
    d = pd.concat(out).groupby(["STATEFIP", "COUNTYICP", "RACE", "SEX", "coh"], observed=True)[["sum", "size"]].sum().reset_index()
    d["year"] = year; d["lit"] = d["sum"] / d["size"]; return d

raw = ROOT / "data/raw/ipums"
c80 = cells(next(raw.glob("fc1880_us__*.csv.gz")), 1880, ["STATEFIP", "COUNTYICP", "RACE", "SEX", "AGE", "LIT"])
b70 = pd.read_csv(next(raw.glob("fc1870_south_black__*.csv.gz")), usecols=["STATEFIP", "COUNTYICP", "SEX", "AGE", "LIT"])
b70 = b70[b70.STATEFIP.isin(SIX) & b70.AGE.between(10, 59) & b70.LIT.isin([1, 2, 3, 4])].assign(RACE=2)
b70 = b70.assign(lit=(b70.LIT == 4).astype(int), coh=pd.cut(b70.AGE, BINS, right=False, labels=LABS))
c70 = b70.groupby(["STATEFIP", "COUNTYICP", "RACE", "SEX", "coh"], observed=True).lit.agg(["sum", "size"]).reset_index()
c70["year"] = 1870; c70["lit"] = c70["sum"] / c70["size"]
d = pd.concat([c80, c70])

# exposure defined on 1870 counties, as in script 17
k = pd.read_csv(ROOT / "data/built/aggregate/klan_hearings_county_index.csv")
bm = pd.read_csv(ROOT / "data/built/south_fathers.csv.gz", usecols=["STATEFIP", "COUNTYICP"]).value_counts().rename("black_males").reset_index()
k = bm.merge(k[["STATEFIP", "COUNTYICP", "violent_mentions"]], how="left").fillna({"violent_mentions": 0})
k["rate"] = np.log1p(1000 * k.violent_mentions / k.black_males)
k["klan_z"] = k.groupby("STATEFIP").rate.transform(lambda x: (x - x.mean()) / x.std())
k["heavy"] = ((k.groupby("STATEFIP").violent_mentions.rank(pct=True) > 0.9) & (k.violent_mentions > 0)).astype(int)
d = d.merge(k[["STATEFIP", "COUNTYICP", "klan_z", "heavy"]], on=["STATEFIP", "COUNTYICP"])
d["cid"] = d.STATEFIP * 10000 + d.COUNTYICP
d["coh"] = d.coh.astype(str)
d.drop(columns="sum").rename(columns={"size": "n"}).to_csv(ROOT / "data/built/aggregate/cohort_literacy_cells.csv", index=False)
print("people in cells:", d.groupby(["year", "RACE"])["size"].sum().to_dict(), "| counties:", d.cid.nunique())
print(d[d.year == 1880].groupby(["RACE", "heavy", "coh"]).apply(lambda g: np.average(g.lit, weights=g["size"])).unstack().round(3))

rows = []
def run(q, lab, x, extra=""):
    # county fixed effects (county x race in the triple difference) absorbed by weighted demeaning
    q = q.copy().reset_index(drop=True); cols = []
    for i, co in enumerate(LABS[:-1]):
        q[f"x{i}"] = q[x] * (q.coh == co); cols.append(f"x{i}")
        if extra: q[f"xb{i}"] = q[f"x{i}"] * q.black; cols.append(f"xb{i}")
    grp = ["STATEFIP", "coh"] + (["black"] if extra else [])
    lab_ = q[grp].astype(str).agg("_".join, axis=1).where(q.coh != LABS[-1])   # reference cohort has no dummy
    X = pd.concat([q[cols], pd.get_dummies(lab_, dtype=float), (q.SEX == 2).astype(float).rename("female")], axis=1)
    X["y"] = q.lit
    g = (q.cid * 10 + q.black) if extra else q.cid
    w = q["size"].astype(float)
    Xd = X - X.mul(w, axis=0).groupby(g).transform("sum").div(w.groupby(g).transform("sum"), axis=0)
    Xd = Xd.loc[:, Xd.abs().sum() > 1e-9]
    m = sm.WLS(Xd.y, Xd.drop(columns="y"), weights=w).fit(cov_type="cluster", cov_kwds={"groups": q.cid})
    for i, co in enumerate(LABS[:-1]):
        key = f"xb{i}" if extra else f"x{i}"
        rows.append(dict(sample=lab, exposure=x, cohort=co, coef=m.params[key], se=m.bse[key], p=m.pvalues[key], people=int(q["size"].sum())))

d["black"] = (d.RACE == 2).astype(int)
e = d[d.year == 1880].copy()
for x in ("heavy", "klan_z"):
    run(e[e.RACE == 2], "Black, 1880", x)
    run(e[e.RACE == 1], "White, 1880", x)
    run(e, "Black minus white, 1880", x, extra="triple")
    run(d[(d.year == 1870)], "Black, 1870 (same ages, before exposure)", x)
    for sx, sl in [(1, "Black men, 1880"), (2, "Black women, 1880")]:
        run(e[(e.RACE == 2) & (e.SEX == sx)], sl, x)
r = pd.DataFrame(rows); r.to_csv(ROOT / "output/cohort_literacy_estimates.csv", index=False)
print(r.round(4).to_string(index=False))

fig, ax = plt.subplots(figsize=(7, 4))
for lab, mk, col, off in [("Black, 1880", "o", "black", -0.12), ("White, 1880", "s", "0.55", 0), ("Black, 1870 (same ages, before exposure)", "^", "0.75", 0.12)]:
    q = r[(r["sample"] == lab) & (r.exposure == "heavy")]
    ax.errorbar(np.arange(4) + off, 100 * q.coef, yerr=196 * q.se, fmt=mk, color=col, capsize=0, label=lab)
ax.axhline(0, color="0.5", lw=1); ax.set_xticks(range(4)); ax.set_xticklabels(LABS[:-1])
ax.set_xlabel("Age at the census (reference: ages 30-59)\nHeavy-Klan county vs other counties in the same state; county and state-by-cohort fixed effects; 95% CI", fontsize=8)
ax.set_ylabel("Literacy gap, percentage points"); ax.legend(frameon=False, fontsize=8, loc="lower right")
ax.set_title("Literacy by cohort in heavy-Klan counties, six states", fontsize=10)
for s_ in ("top", "right"): ax.spines[s_].set_visible(False)
fig.tight_layout(); fig.savefig(ROOT / "output/cohort_literacy_plot.png", dpi=200)
