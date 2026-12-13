"""Study B, South Carolina boundary: first estimates on 1880 and 1900 outcomes.

Compares Black males living in 1870 in the nine counties where habeas corpus was suspended
(Oct-Nov 1871) with those in adjacent South Carolina counties, linked forward with the public
Census Linking Project crosswalks. Descriptive first look: 18 county clusters, no claim of
causality (the nine counties were chosen because Klan violence there was worst).

Input : data/built/sc1870_black_men.csv.gz, data/raw/ipums/fc1880_us__*.csv.gz, fc1900_us__*.csv.gz
Output: output/studyB_sc_estimates.csv, output/studyB_sc_coefplot.png
"""
from pathlib import Path
import glob
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
SOUTH = {1, 5, 12, 13, 22, 28, 37, 45, 47, 48, 51}
b = pd.read_csv(ROOT / "data/built/sc1870_black_men.csv.gz", dtype={"HISTID": str, "histid_1880": str, "histid_1900": str})
b = b[b.group.isin(["treated", "adjacent"])].copy()
b["T"] = (b.group == "treated").astype(int)
b["lit70"] = (b.LIT == 4).astype(int)


def pull(yr, cols):
    want = set(b[f"histid_{yr}"].dropna().str.upper())
    keep = []
    f = glob.glob(str(ROOT / f"data/raw/ipums/fc{yr}_us__*.csv.gz"))[0]
    for ch in pd.read_csv(f, usecols=["HISTID"] + cols, dtype={"HISTID": str}, chunksize=3_000_000):
        ch["HISTID"] = ch.HISTID.str.upper()
        keep.append(ch[ch.HISTID.isin(want)])
    x = pd.concat(keep).drop_duplicates("HISTID")
    return x.rename(columns={c: f"{c}_{yr}" for c in cols}).rename(columns={"HISTID": f"histid_{yr}"})


for yr, cols in [(1880, ["STATEFIP", "COUNTYICP", "AGE", "RACE", "LIT", "OCCSCORE", "FARM"]),
                 (1900, ["STATEFIP", "COUNTYICP", "AGE", "RACE", "LIT", "OCCSCORE", "FARM", "OWNERSHP"])]:
    b[f"histid_{yr}"] = b[f"histid_{yr}"].str.upper()
    b = b.merge(pull(yr, cols), on=f"histid_{yr}", how="left")
    ok = b[f"STATEFIP_{yr}"].notna()
    print(yr, "linked", int(b[f"linked_{yr}"].sum()), "| found in extract", int(ok.sum()),
          "| recorded Black in %d: %.3f" % (yr, (b.loc[ok, f"RACE_{yr}"] == 2).mean()),
          "| age gap consistent (+-3): %.3f" % ((b.loc[ok, f"AGE_{yr}"] - b.loc[ok, "AGE"] - (yr - 1870)).abs() <= 3).mean())
    # keep only links whose destination record is also Black: the standard crosswalk does not match on
    # race, and a link to a non-Black record is almost certainly a false match
    share_black = (b.loc[ok, f"RACE_{yr}"] == 2).groupby(b.loc[ok, "T"]).mean()
    print("   share recorded Black at destination, adjacent / treated: %.3f / %.3f" % (share_black[0], share_black[1]))
    ok = ok & (b[f"RACE_{yr}"] == 2)
    b[f"left_county_{yr}"] = np.where(ok, ((b[f"COUNTYICP_{yr}"] != b.COUNTYICP) | (b[f"STATEFIP_{yr}"] != 45)).astype(float), np.nan)
    b[f"left_sc_{yr}"] = np.where(ok, (b[f"STATEFIP_{yr}"] != 45).astype(float), np.nan)
    b[f"left_south_{yr}"] = np.where(ok, (~b[f"STATEFIP_{yr}"].isin(SOUTH)).astype(float), np.nan)
    b[f"literate_{yr}"] = np.where(ok & (b[f"LIT_{yr}"] > 0), (b[f"LIT_{yr}"] == 4).astype(float), np.nan)
    b[f"occscore_{yr}"] = np.where(ok & (b[f"OCCSCORE_{yr}"] > 0), b[f"OCCSCORE_{yr}"], np.nan)
    b[f"farm_{yr}"] = np.where(ok, (b[f"FARM_{yr}"] == 2).astype(float), np.nan)
b["owns_home_1900"] = np.where((b.RACE_1900 == 2) & (b.OWNERSHP_1900 == 1), 1.0, np.where((b.RACE_1900 == 2) & (b.OWNERSHP_1900 == 2), 0.0, np.nan))

OUTC = [("left_county_1880", "Left 1870 county by 1880"), ("left_sc_1880", "Left South Carolina by 1880"),
        ("literate_1880", "Literate, 1880"), ("occscore_1880", "Occupational score, 1880"), ("farm_1880", "Lives on farm, 1880"),
        ("left_county_1900", "Left 1870 county by 1900"), ("left_sc_1900", "Left South Carolina by 1900"),
        ("left_south_1900", "Left the South by 1900"), ("literate_1900", "Literate, 1900"),
        ("occscore_1900", "Occupational score, 1900"), ("owns_home_1900", "Household owns home, 1900")]
rows = []
for samp, sel in [("boys aged 0-17 in 1870", b.AGE <= 17), ("men aged 18-40 in 1870", b.AGE.between(18, 40))]:
    for v, lab in OUTC:
        q = b[sel].dropna(subset=[v])
        if len(q) < 200:
            continue
        m = smf.ols(f"{v} ~ T + AGE + I(AGE**2) + hh_owns_land + farm", q).fit(cov_type="cluster", cov_kwds={"groups": q.COUNTYICP})
        sd = q.loc[q["T"] == 0, v].std()
        rows.append(dict(sample=samp, outcome=lab, adjacent_mean=q.loc[q["T"] == 0, v].mean(), coef=m.params["T"], se=m.bse["T"],
                         p=m.pvalues["T"], coef_sd=m.params["T"] / sd, se_sd=m.bse["T"] / sd, n=len(q), counties=q.COUNTYICP.nunique()))
res = pd.DataFrame(rows)
res.to_csv(ROOT / "output/studyB_sc_estimates.csv", index=False)
print(res.round(3).to_string(index=False))

fig, ax = plt.subplots(figsize=(8, 5.2))
labs = [l for _, l in OUTC]
for j, (samp, mk, col) in enumerate([("boys aged 0-17 in 1870", "o", "0.0"), ("men aged 18-40 in 1870", "s", "0.55")]):
    r = res[res["sample"] == samp].set_index("outcome").reindex(labs)
    y = np.arange(len(labs))[::-1] + (0.5 - j) * 0.3
    ax.errorbar(r.coef_sd, y, xerr=1.96 * r.se_sd, fmt=mk, color=col, ms=5, lw=1.2, label=samp.capitalize())
ax.axvline(0, color="0.5", lw=0.8)
ax.set_yticks(np.arange(len(labs))[::-1]); ax.set_yticklabels(labs)
ax.set_xlabel("Treated minus adjacent counties, in SD of the outcome, 95% CI\n"
              "Black males in South Carolina in 1870, linked forward; SEs clustered on 18 counties", fontsize=8)
ax.set_title("South Carolina 1871 habeas corpus counties vs adjacent counties", fontsize=10, loc="left")
ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(1.0, 1.0))
for s_ in ["top", "right"]:
    ax.spines[s_].set_visible(False)
fig.tight_layout(); fig.savefig(ROOT / "output/studyB_sc_coefplot.png", dpi=200)
