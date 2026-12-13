"""Options 1 and 3: political outcomes of Klan violence, and persistence of violence. County level.

Exposure: hearing index (klan_z, heavy) as in script 17; and "missing men" (script 20) for the loss side.
Outcomes, all from public replication files on Harvard Dataverse:
  Democratic share of the presidential vote, 1848-1900        Acharya, Blackwell & Sen (doi:10.7910/DVN/CAEEG7)
  lynchings 1882-1930 (Project HAL)                            same file
  turnout, presidential elections 1872-1900                    Gray & Jenkins (doi:10.7910/DVN/QIY9EM)
  any Black officeholder during Reconstruction; controls       Albertus & Rogowski (doi:10.7910/DVN/6ZHSUP)
Specification: outcome ~ exposure + state FE + Black share 1870 and its square + log Black males 1870
  + slave share 1860 + Breckinridge share 1860 + log population 1860 + Freedmen's Bureau office.
Robust standard errors. The 1868 election is not in these files (see output note).

Output: data/built/aggregate/politics_county.csv, output/politics_estimates.csv,
        output/politics_demshare_plot.png, output/persistence_plot.png
"""
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]; DV = ROOT / "data/raw/dataverse"
ST = {1: "AL", 12: "FL", 13: "GA", 28: "MS", 37: "NC", 45: "SC"}
NAME = {"ALABAMA": 1, "FLORIDA": 12, "GEORGIA": 13, "MISSISSIPPI": 28, "NORTH CAROLINA": 37, "SOUTH CAROLINA": 45}

cells = pd.read_csv(ROOT / "data/built/aggregate/cohort_literacy_cells.csv")
c = cells[["STATEFIP", "COUNTYICP", "klan_z", "heavy"]].drop_duplicates()
bm = cells[(cells.year == 1870) & (cells.RACE == 2)].groupby(["STATEFIP", "COUNTYICP"]).n.sum().rename("black1870")
c = c.join(bm, on=["STATEFIP", "COUNTYICP"])
k = pd.read_csv(ROOT / "data/built/aggregate/klan_hearings_county_index.csv")[["STATEFIP", "COUNTYICP", "county", "violent_mentions"]]
c = c.merge(k, how="left").fillna({"violent_mentions": 0})
b = pd.read_csv(ROOT / "data/built/aggregate/bridge_six_county.csv")[["STATEFIP", "COUNTYICP", "missing_z"]]
c = c.merge(b, how="left")
c["fips"] = c.STATEFIP * 1000 + c.COUNTYICP // 10

a = pd.read_csv(DV / "abs_countydata.dta_or_csv", low_memory=False)
YEARS = [y for y in range(1848, 1904, 4) if y != 1864]      # no Confederate-state returns in 1864
a = a[["fips", "blkprop1870", "sprop", "totpop", "lynchings", "breckinridge1860"] + [f"pdem{y}" for y in YEARS]]
a.loc[:, "pdem1868"] = np.nan          # the file holds zeros for 1868, not returns
fb = pd.read_csv(DV / "fb_data1880.csv")[["fips", "has_office", "any_black_officials", "presrep2party1876", "hastroopsover6mo"]]
c = c.merge(a, on="fips", how="left").merge(fb, on="fips", how="left")
g = pd.read_stata(DV / "gj_county.orig")
g["STATEFIP"] = g.state.astype(str).str.replace(r" \(.*", "", regex=True).map(NAME)
g = g.dropna(subset=["STATEFIP"]); g["key"] = g.county.str.upper().str.replace(r"[^A-Z]", "", regex=True)
c["key"] = c.county.str.upper().str.replace(r"[^A-Z]", "", regex=True)
t = g[g.year.between(1872, 1900)].pivot_table(index=["STATEFIP", "key"], columns="year", values="turnout")
t.columns = [f"turnout{int(y)}" for y in t.columns]
c = c.merge(t.reset_index(), on=["STATEFIP", "key"], how="left")
c["st"] = c.STATEFIP.map(ST); c["bs"] = c.blkprop1870; c["ln_b"] = np.log(c.black1870); c["ln_pop60"] = np.log(c.totpop)
c["lynch_ln"] = np.log1p(c.lynchings)
c.drop(columns="key").to_csv(ROOT / "data/built/aggregate/politics_county.csv", index=False)
print("counties:", len(c), "| with 1872 returns:", c.pdem1872.notna().sum(), "| turnout 1872:", c.turnout1872.notna().sum(),
      "| officeholder data:", c.any_black_officials.notna().sum(), "| lynchings:", c.lynchings.notna().sum())

BASE = "bs + I(bs**2) + ln_b + C(st)"
FULL = BASE + " + sprop + breckinridge1860 + ln_pop60 + has_office"
rows = []
def est(y, x, lab, ctrl, kind="ols", q=None):
    q = (c if q is None else q).dropna(subset=[y, x])
    try:
        m = (smf.poisson if kind == "poisson" else smf.ols)(f"{y} ~ {x} + {ctrl}", q).fit(cov_type="HC1", **({"disp": 0, "maxiter": 300} if kind == "poisson" else {}))
    except Exception as e:
        print("failed", y, x, e); return
    rows.append(dict(outcome=lab, y=y, exposure=x, controls="full" if ctrl == FULL else "base", model=kind, mean=q[y].mean(),
                     coef=m.params[x], se=m.bse[x], p=m.pvalues[x], n=int(m.nobs)))

for x in ("klan_z", "heavy"):
    for y in YEARS:
        if y != 1868:
            est(f"pdem{y}", x, f"Democratic share, {y}", BASE if y <= 1860 else FULL)
    for y in range(1872, 1904, 4):
        est(f"turnout{y}", x, f"Turnout, {y}", FULL)
    est("any_black_officials", x, "Any Black officeholder, Reconstruction", FULL)
    est("presrep2party1876", x, "Republican two-party share, 1876 (A&R)", FULL)
    # change within county: Democratic share relative to 1872
    for y in (1876, 1880, 1884, 1888):
        c[f"d{y}"] = c[f"pdem{y}"] - c.pdem1872
        est(f"d{y}", x, f"Change in Democratic share, 1872 to {y}", FULL)
# persistence of violence
for x in ("klan_z", "heavy", "missing_z"):
    est("lynch_ln", x, "Log(1 + lynchings 1882-1930)", FULL)
    est("lynch_ln", x, "Log(1 + lynchings 1882-1930)", BASE)
for s_ in ["AL", "FL", "GA", "MS", "NC"]:      # South Carolina: too few counties for the controls
    est("lynch_ln", "klan_z", f"Log(1 + lynchings), {s_} only", FULL.replace(" + C(st)", ""), q=c[c.st == s_])
# balance / pre-period
for y, lab in [("sprop", "Slave share 1860"), ("bs", "Black share 1870"), ("breckinridge1860", "Breckinridge share 1860"), ("has_office", "Freedmen's Bureau office"),
               ("hastroopsover6mo", "Federal troops 6+ months")]:
    est(y, "klan_z", "balance: " + lab, "C(st)")
r = pd.DataFrame(rows); r.to_csv(ROOT / "output/politics_estimates.csv", index=False)
pd.set_option("display.width", 200); print(r.drop(columns="y").round(3).to_string(index=False))

fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharex=True)
for ax, pre, ttl in [(axes[0], "pdem", "Democratic share of presidential vote"), (axes[1], "turnout", "Turnout")]:
    q = r[(r.exposure == "klan_z") & r.y.str.match(pre + r"\d{4}$")].copy(); q["yr"] = q.y.str[-4:].astype(int)
    ax.errorbar(q.yr, q.coef, yerr=1.96 * q.se, fmt="o", color="black", capsize=0)
    ax.axhline(0, color="0.5", lw=1); ax.axvspan(1868, 1871, color="0.85"); ax.set_title(ttl, fontsize=10)
    ax.set_xlabel("Election year (shaded: Klan years 1868-71; no 1864 or 1868 returns)", fontsize=8)
    for s_ in ("top", "right"): ax.spines[s_].set_visible(False)
axes[0].set_ylabel("Points per SD of Klan index, 95% CI")
fig.suptitle("Klan violence index and presidential voting, six states (state FE, Black share and 1860 controls)", fontsize=9)
fig.tight_layout(); fig.savefig(ROOT / "output/politics_demshare_plot.png", dpi=200)

q = r[(r.y == "lynch_ln") & (r.controls == "full")].reset_index(drop=True)
labs = {"klan_z": "Klan index (per SD)", "heavy": "Heavy-Klan county", "missing_z": "Missing men (per SD)"}
fig, ax = plt.subplots(figsize=(7, 3.6)); ys = np.arange(len(q))[::-1]
for i, y in enumerate(ys):
    ax.errorbar(q.coef[i], y, xerr=1.96 * q.se[i], fmt="o", color="black" if i < 3 else "0.5", capsize=0)
ax.axvline(0, color="0.5", lw=1); ax.set_yticks(ys)
ax.set_yticklabels([labs[e] if i < 3 else o.split(", ")[1] + " (Klan index)" for i, (e, o) in enumerate(zip(q.exposure, q.outcome))], fontsize=8)
ax.set_xlabel("Effect on log(1 + lynchings, 1882-1930), 95% CI\nState FE; Black share, 1860 controls, Freedmen's Bureau office", fontsize=8)
ax.set_title("Reconstruction-era violence, wartime losses and later lynching", fontsize=10)
for s_ in ("top", "right"): ax.spines[s_].set_visible(False)
fig.tight_layout(); fig.savefig(ROOT / "output/persistence_plot.png", dpi=200)
