"""Bridge test, North Carolina: do counties whose soldiers took heavier combat losses show more
Klan violence in the 1871-72 hearings?

Unit: 1870 county. Exposure, three versions:
  own      combat deaths / soldiers among men the roster places in the county
  regiment mean, over the county's soldiers, of their regiment's combat death rate computed
           WITHOUT the county's own men (losses driven by where the regiment was sent)
  disease  non-combat death rate (placebo-type comparison: selection, not battle)
Outcome: violent mentions of the county in the hearings (any; log(1+n); Poisson count).
Controls: log soldiers on the roster, log Black males 1870, share of entries with any remark.
Robust standard errors. Descriptive.

Input : data/built/nc_soldiers_loo.csv, data/built/aggregate/klan_hearings_county_index.csv,
        data/built/south_fathers.csv.gz
Output: data/built/aggregate/nc_bridge_county.csv, output/bridge_nc_estimates.csv, output/bridge_nc_plot.png
"""
from pathlib import Path
import re
import numpy as np, pandas as pd, jellyfish
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
k = pd.read_csv(ROOT / "data/built/aggregate/klan_hearings_county_index.csv")
k = k[k.STATEFIP == 37].copy()
f = pd.read_csv(ROOT / "data/built/south_fathers.csv.gz", usecols=["STATEFIP", "COUNTYICP", "LIT"], low_memory=False)
f = f[f.STATEFIP == 37]
bm = f.groupby("COUNTYICP").agg(black_males=("LIT", "size"), black_lit=("LIT", lambda x: (x == 4).mean())).reset_index()
k = k.merge(bm, on="COUNTYICP")            # keeps counties that existed in 1870
names = {re.sub(r"[^a-z]", "", n.lower()): n for n in k.county}

def norm(x):
    x = re.sub(r"[^a-z]", "", str(x).lower())
    if not x: return None
    if x in names: return names[x]
    best = max(names, key=lambda n: jellyfish.jaro_winkler_similarity(x, n))
    return names[best] if jellyfish.jaro_winkler_similarity(x, best) >= 0.93 else None

d = pd.read_csv(ROOT / "data/built/nc_soldiers_loo.csv", low_memory=False)
m = {p: norm(p) for p in d.enlistment_place.dropna().unique()}
d["county"] = d.enlistment_place.map(m)
print("roster entries: %d | placed in an 1870 county: %d (%.0f%%)" % (len(d), d.county.notna().sum(), 100 * d.county.notna().mean()))
d["disease_dead"] = d.dead - d.combat_dead
d = d[d.regiment.notna()]
# regiment combat rate leaving out the county's own men
rg = d.groupby("regiment").agg(R_n=("dead", "size"), R_c=("combat_dead", "sum"))
rc = d[d.county.notna()].groupby(["regiment", "county"]).agg(n=("dead", "size"), c=("combat_dead", "sum")).reset_index().join(rg, on="regiment")
rc["reg_out"] = (rc.R_c - rc.c) / (rc.R_n - rc.n).where(rc.R_n - rc.n >= 50)
rc = rc.dropna(subset=["reg_out"])
reg = rc.groupby("county").apply(lambda g: np.average(g.reg_out, weights=g.n)).rename("regiment_rate")
c = d[d.county.notna()].groupby("county").agg(soldiers=("dead", "size"), own_rate=("combat_dead", "mean"), disease_rate=("disease_dead", "mean"),
                                              remark=("has_remark", "mean")).join(reg).reset_index()
c = k.merge(c, on="county", how="left")
print("1870 counties: %d | with 100+ roster soldiers: %d" % (len(c), (c.soldiers >= 100).sum()))
c = c[c.soldiers >= 100].copy()
c["any_v"] = (c.violent_mentions > 0).astype(int)
c["ln_v"] = np.log1p(c.violent_mentions)
c["ln_s"] = np.log(c.soldiers); c["ln_bm"] = np.log(c.black_males)
for v in ("own_rate", "regiment_rate", "disease_rate"):
    c[v + "_z"] = (c[v] - c[v].mean()) / c[v].std()
c.to_csv(ROOT / "data/built/aggregate/nc_bridge_county.csv", index=False)
print(c[["own_rate", "regiment_rate", "disease_rate", "violent_mentions", "any_v"]].describe().round(3).T)
print("corr own vs regiment: %.2f" % c.own_rate.corr(c.regiment_rate))

CT = "ln_s + ln_bm + remark"
rows = []
for x, xl in [("own_rate_z", "Own soldiers' combat death rate"), ("regiment_rate_z", "Regiment combat rate, own men left out"),
              ("disease_rate_z", "Disease death rate")]:
    for y, yl, kind in [("any_v", "Any violent mention", "ols"), ("ln_v", "Log(1 + violent mentions)", "ols"), ("violent_mentions", "Violent mentions (Poisson)", "poisson")]:
        for ctrl, cl in [("1", "none"), (CT, "controls")]:
            q = c.dropna(subset=[x])
            fit = (smf.ols if kind == "ols" else smf.poisson)(f"{y} ~ {x} + {ctrl}", q).fit(cov_type="HC1", disp=0) if kind != "ols" else smf.ols(f"{y} ~ {x} + {ctrl}", q).fit(cov_type="HC1")
            rows.append(dict(exposure=xl, outcome=yl, controls=cl, coef=fit.params[x], se=fit.bse[x], p=fit.pvalues[x], n=int(fit.nobs), sd_y=q[y].std()))
# drop the two extreme counties
q = c[~c.county.isin(c.nlargest(2, "violent_mentions").county)]
for x, xl in [("own_rate_z", "Own soldiers' combat death rate"), ("regiment_rate_z", "Regiment combat rate, own men left out")]:
    fit = smf.ols(f"ln_v ~ {x} + {CT}", q.dropna(subset=[x])).fit(cov_type="HC1")
    rows.append(dict(exposure=xl, outcome="Log(1 + violent mentions), top two counties dropped", controls="controls", coef=fit.params[x], se=fit.bse[x], p=fit.pvalues[x], n=int(fit.nobs), sd_y=q.ln_v.std()))
# balance: does the exposure track 1870 county traits?
for y in ("ln_bm", "black_lit", "ln_s", "remark"):
    for x in ("own_rate_z", "regiment_rate_z"):
        fit = smf.ols(f"{y} ~ {x}", c.dropna(subset=[x])).fit(cov_type="HC1")
        rows.append(dict(exposure=x, outcome="balance: " + y, controls="none", coef=fit.params[x], se=fit.bse[x], p=fit.pvalues[x], n=int(fit.nobs), sd_y=c[y].std()))
r = pd.DataFrame(rows); r.to_csv(ROOT / "output/bridge_nc_estimates.csv", index=False)
print(r.round(3).to_string(index=False))

p = r[(r.controls == "controls") & r.outcome.isin(["Any violent mention", "Log(1 + violent mentions)"])].reset_index(drop=True)
fig, ax = plt.subplots(figsize=(8, 3.6))
ys = np.arange(len(p))[::-1]
for (i, row), y in zip(p.iterrows(), ys):
    b, s = row.coef / row.sd_y, row.se / row.sd_y
    sq = row.outcome.startswith("Log")
    ax.errorbar(b, y, xerr=1.96 * s, fmt="s" if sq else "o", color="0.5" if sq else "black", capsize=0)
ax.axvline(0, color="0.5", lw=1)
ax.set_yticks(ys); ax.set_yticklabels([f"{a}: {b.lower()}" for a, b in zip(p.exposure, p.outcome)], fontsize=8)
ax.set_xlabel("SD of Klan-violence outcome per SD of county death rate, 95% CI\nNorth Carolina counties with 100+ roster soldiers; controls: log soldiers, log Black males 1870, remark share", fontsize=8)
ax.set_title("Wartime losses and Klan violence, North Carolina counties", fontsize=10)
for s_ in ("top", "right"): ax.spines[s_].set_visible(False)
fig.tight_layout(); fig.savefig(ROOT / "output/bridge_nc_plot.png", dpi=200)
