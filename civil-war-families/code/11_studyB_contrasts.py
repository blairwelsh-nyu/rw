"""Study B: contrasts that try to separate Klan violence from federal intervention (South Carolina).

A. All nine suspension counties vs adjacent counties            (violence + intervention)
B. Core Klan counties (Spartanburg, York, Union) vs adjacent    (most violence + intervention)
C. The other six suspension counties vs adjacent                (less violence + intervention)
D. Marion vs its own untreated neighbours                        (suspension by mistake, no Klan finding)

"Core" follows the congressional sub-committee, which sat in Spartanburg, Union and Yorkville;
in the parsed hearing text nearly all located attack reports are from Spartanburg.
Black males aged 0-40 in 1870, linked to 1880/1900, destination record Black.
Standard errors are clustered on 1870 county; contrast D has one treated county and its SEs are
not reliable, so read it as a point estimate only.

Input : data/built/sc_linked_outcomes.csv.gz
Output: output/studyB_sc_contrasts.csv, output/studyB_sc_contrasts.png
"""
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
CORE = [830, 910, 870]
OTHER6 = [230, 590, 710, 390, 570, 250]
ADJ = [450, 10, 370, 630, 790, 550, 310, 690, 70]
MARION, MARION_ADJ = [670], [690, 310, 890, 430, 510]
b = pd.read_csv(ROOT / "data/built/sc_linked_outcomes.csv.gz", low_memory=False)
b = b[b.AGE <= 40].copy()
b["lit70"] = (b.LIT == 4).astype(int)

CONTRASTS = [("A. All nine suspension counties", CORE + OTHER6, ADJ),
             ("B. Core Klan counties (Spartanburg, York, Union)", CORE, ADJ),
             ("C. Other six suspension counties", OTHER6, ADJ),
             ("D. Marion (suspended by mistake) vs its neighbours", MARION, MARION_ADJ)]
OUTC = [("left_county_1880", "Left 1870 county by 1880"), ("left_sc_1880", "Left South Carolina by 1880"),
        ("literate_1880", "Literate, 1880"), ("occscore_1880", "Occupational score, 1880"),
        ("literate_1900", "Literate, 1900"), ("occscore_1900", "Occupational score, 1900"),
        ("owns_home_1900", "Household owns home, 1900")]
rows = []
for name, tr, co in CONTRASTS:
    s = b[b.COUNTYICP.isin(tr + co)].copy()
    s["T"] = s.COUNTYICP.isin(tr).astype(int)
    for v, lab in OUTC:
        q = s.dropna(subset=[v])
        m = smf.ols(f"{v} ~ T + AGE + I(AGE**2) + hh_owns_land + farm", q).fit(cov_type="cluster", cov_kwds={"groups": q.COUNTYICP})
        sd = q.loc[q["T"] == 0, v].std()
        rows.append(dict(contrast=name, outcome=lab, comparison_mean=q.loc[q["T"] == 0, v].mean(), coef=m.params["T"],
                         se=m.bse["T"], p=m.pvalues["T"], coef_sd=m.params["T"] / sd, se_sd=m.bse["T"] / sd,
                         n_treated=int(q["T"].sum()), n_comparison=int((1 - q["T"]).sum()), counties=q.COUNTYICP.nunique()))
res = pd.DataFrame(rows)
res.to_csv(ROOT / "output/studyB_sc_contrasts.csv", index=False)
pd.set_option("display.width", 220)
print(res.drop(columns=["coef_sd", "se_sd"]).round(3).to_string(index=False))

labs = [l for _, l in OUTC]
fig, ax = plt.subplots(figsize=(8.6, 5.4))
style = [("o", "0.0"), ("s", "0.3"), ("D", "0.55"), ("^", "0.75")]
for j, ((name, _, _), (mk, col)) in enumerate(zip(CONTRASTS, style)):
    r = res[res.contrast == name].set_index("outcome").reindex(labs)
    y = np.arange(len(labs))[::-1] + (1.5 - j) * 0.18
    ax.errorbar(r.coef_sd, y, xerr=1.96 * r.se_sd, fmt=mk, color=col, ms=4.5, lw=1.1, label=name)
ax.axvline(0, color="0.5", lw=0.8)
ax.set_yticks(np.arange(len(labs))[::-1]); ax.set_yticklabels(labs)
ax.set_xlabel("Difference from comparison counties, in SD of the outcome, 95% CI (clustered on 1870 county)\n"
              "Black males aged 0-40 in South Carolina in 1870, linked forward. Contrast D has one treated county.", fontsize=8)
ax.set_title("South Carolina: Klan violence and federal intervention, by county group", fontsize=10, loc="left")
ax.legend(frameon=False, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.4, -0.2), ncol=2)
for s_ in ["top", "right"]:
    ax.spines[s_].set_visible(False)
fig.tight_layout(); fig.savefig(ROOT / "output/studyB_sc_contrasts.png", dpi=200)
