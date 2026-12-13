"""Bridge test in six states with a census measure of wartime losses ("missing men").

Rosters with fates are public for North Carolina only among the hearing states, so losses are
measured from the 1860 and 1870 full counts instead:
  missing = -[ ln(M/F), whites aged 24-54 in 1870  -  ln(M/F), whites aged 14-44 in 1860 ]
i.e. the fall in the sex ratio of the cohort of military age in 1861-65, by county. Using the ratio
to women of the same cohort nets out migration common to both sexes and county boundary changes.
Placebo cohort: children aged 0-9 in 1860 (10-19 in 1870), too young to serve.
Outcome: violent mentions of the county in the 1871-72 Klan hearings. State fixed effects; robust SEs.

Input : data/raw/ipums/fc1860_six_white__*.csv.gz, fc1870_six_white__*.csv.gz,
        data/built/aggregate/klan_hearings_county_index.csv, data/built/south_fathers.csv.gz,
        data/built/aggregate/nc_bridge_county.csv (roster rates, for validation)
Output: data/built/aggregate/bridge_six_county.csv, output/bridge_six_estimates.csv, output/bridge_six_plot.png
"""
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]; raw = ROOT / "data/raw/ipums"
ST = {1: "AL", 12: "FL", 13: "GA", 28: "MS", 37: "NC", 45: "SC"}

def counts(year, lo):
    d = pd.read_csv(next(raw.glob(f"fc{year}_six_white__*.csv.gz")), usecols=["STATEFIP", "COUNTYICP", "SEX", "AGE"])
    d["grp"] = np.select([d.AGE.between(lo, lo + 30), d.AGE.between(lo - 14, lo - 5)], ["war", "kid"], "")
    t = d[d.grp != ""].groupby(["STATEFIP", "COUNTYICP", "grp", "SEX"]).size().unstack(["grp", "SEX"])
    t.columns = [f"{g}_{'m' if s == 1 else 'f'}{year}" for g, s in t.columns]
    return t.join(d.groupby(["STATEFIP", "COUNTYICP"]).size().rename(f"white{year}"))

c = counts(1860, 14).join(counts(1870, 24), how="inner").reset_index()
c["missing"] = -(np.log(c.war_m1870 / c.war_f1870) - np.log(c.war_m1860 / c.war_f1860))
c["missing_kid"] = -(np.log(c.kid_m1870 / c.kid_f1870) - np.log(c.kid_m1860 / c.kid_f1860))
c["surv_gap"] = c.war_f1870 / c.war_f1860 - c.war_m1870 / c.war_m1860      # boundary-sensitive alternative
k = pd.read_csv(ROOT / "data/built/aggregate/klan_hearings_county_index.csv")
bm = pd.read_csv(ROOT / "data/built/south_fathers.csv.gz", usecols=["STATEFIP", "COUNTYICP"]).value_counts().rename("black_males").reset_index()
c = c.merge(bm, on=["STATEFIP", "COUNTYICP"]).merge(k[["STATEFIP", "COUNTYICP", "county", "violent_mentions"]], on=["STATEFIP", "COUNTYICP"], how="left")
c["violent_mentions"] = c.violent_mentions.fillna(0)
c = c[(c.war_m1860 >= 200) & (c.white1870 / c.white1860).between(0.6, 1.6)].copy()      # drop tiny counties and big boundary changes
c["any_v"] = (c.violent_mentions > 0).astype(int); c["ln_v"] = np.log1p(c.violent_mentions)
c["ln_w"] = np.log(c.white1860); c["ln_bm"] = np.log(c.black_males)
c["black_share"] = 2 * c.black_males / (2 * c.black_males + c.white1870)
for v in ("missing", "missing_kid", "surv_gap"):
    c[v + "_z"] = c.groupby("STATEFIP")[v].transform(lambda x: (x - x.mean()) / x.std())
c["st"] = c.STATEFIP.map(ST)
c.to_csv(ROOT / "data/built/aggregate/bridge_six_county.csv", index=False)
print("counties:", len(c), c.st.value_counts().to_dict())
print("war-cohort sex ratio (M/F): 1860 %.3f -> 1870 %.3f | children: %.3f -> %.3f" % (
    c.war_m1860.sum() / c.war_f1860.sum(), c.war_m1870.sum() / c.war_f1870.sum(), c.kid_m1860.sum() / c.kid_f1860.sum(), c.kid_m1870.sum() / c.kid_f1870.sum()))
print(c.groupby("st")[["missing", "missing_kid"]].agg(["mean", "std"]).round(3))

# validation against the North Carolina roster
nc = pd.read_csv(ROOT / "data/built/aggregate/nc_bridge_county.csv")[["COUNTYICP", "own_rate", "disease_rate", "remark"]]
v = c[c.STATEFIP == 37].merge(nc, on="COUNTYICP"); v["all_rate"] = v.own_rate + v.disease_rate
print("NC validation (n=%d): corr(missing, roster all-cause death rate) = %.2f | combat = %.2f | remark share = %.2f" % (
    len(v), v.missing.corr(v.all_rate), v.missing.corr(v.own_rate), v.missing.corr(v.remark)))

CT = "ln_w + ln_bm + black_share"
rows = []
def est(q, x, y, kind, ctrl, lab, fe=True):
    f_ = f"{y} ~ {x} + {ctrl}" + (" + C(st)" if fe else "")
    m = smf.poisson(f_, q).fit(cov_type="HC1", disp=0, maxiter=200) if kind == "poisson" else smf.ols(f_, q).fit(cov_type="HC1")
    rows.append(dict(sample=lab, exposure=x, outcome=y, model=kind, controls=ctrl != "1", coef=m.params[x], se=m.bse[x], p=m.pvalues[x], n=int(m.nobs), sd_y=q[y].std()))
for x in ("missing_z", "missing_kid_z", "surv_gap_z"):
    for y, kind in [("any_v", "ols"), ("ln_v", "ols"), ("violent_mentions", "poisson")]:
        for ctrl in ("1", CT):
            est(c, x, y, kind, ctrl, "six states")
for s_ in ST.values():
    est(c[c.st == s_], "missing_z", "ln_v", "ols", CT, s_, fe=False)
for y in ("ln_w", "ln_bm", "black_share"):
    est(c, "missing_z", y, "ols", "1", "balance")
r = pd.DataFrame(rows); r.to_csv(ROOT / "output/bridge_six_estimates.csv", index=False)
print(r.round(3).to_string(index=False))

p = pd.concat([r[(r["sample"] == "six states") & r.controls & (r.outcome == "ln_v") & r.exposure.isin(["missing_z", "missing_kid_z"])],
               r[r["sample"].isin(ST.values())]]).reset_index(drop=True)
labs = ["Six states: military-age cohort", "Six states: children (placebo)"] + [f"{s} only" for s in p["sample"][2:]]
fig, ax = plt.subplots(figsize=(7, 3.8)); ys = np.arange(len(p))[::-1]
for i, y in enumerate(ys):
    ax.errorbar(p.coef[i] / p.sd_y[i], y, xerr=1.96 * p.se[i] / p.sd_y[i], fmt="o" if i != 1 else "s", color="black" if i < 1 else "0.5", capsize=0)
ax.axvline(0, color="0.5", lw=1); ax.set_yticks(ys); ax.set_yticklabels(labs, fontsize=8)
ax.set_xlabel("SD of log(1 + violent mentions in the Klan hearings) per SD of missing white men, 95% CI\nState fixed effects; controls: log white population 1860, log Black males 1870, Black share", fontsize=8)
ax.set_title("Missing men after the war and Klan violence, by county", fontsize=10)
for s_ in ("top", "right"): ax.spines[s_].set_visible(False)
fig.tight_layout(); fig.savefig(ROOT / "output/bridge_six_plot.png", dpi=200)
