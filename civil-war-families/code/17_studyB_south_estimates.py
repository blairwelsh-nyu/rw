"""Study B, six states: Black families in counties with heavy Klan violence (1868-71) followed to
1880, 1900 and, through sons living with them in 1900, to 1940.

Exposure: county index from the 1871-72 hearings (violent mentions per 1,000 Black males in 1870),
standardised within state; and "heavy" = top tenth of counties within the state.
Comparison is within state (state fixed effects), with 1870 individual and county controls.
Standard errors clustered on 1870 county. Descriptive: violence was targeted, and the index also
reflects where the committee took testimony.

Input : data/built/south_fathers.csv.gz, data/built/south_sons_1940.csv.gz,
        data/built/aggregate/klan_hearings_county_index.csv
Output: output/studyB_south_estimates.csv, output/studyB_south_sample.csv, output/studyB_south_coefplot.png
"""
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
SOUTH = {1, 5, 12, 13, 22, 28, 37, 45, 47, 48, 51}
f = pd.read_csv(ROOT / "data/built/south_fathers.csv.gz", low_memory=False)
f["lit70"] = (f.LIT == 4).astype(int)
f["farm70"] = (f.FARM == 2).astype(int)
f["land70"] = (f.hh_real > 0).astype(int)

# county file: 1870 Black male population, composition, and the hearing index
c = f.groupby(["STATEFIP", "COUNTYICP"]).agg(black_males=("AGE", "size"), c_lit=("lit70", "mean"), c_land=("land70", "mean"),
                                             c_farm=("farm70", "mean")).reset_index()
k = pd.read_csv(ROOT / "data/built/aggregate/klan_hearings_county_index.csv")
c = c.merge(k[["STATEFIP", "COUNTYICP", "violent_mentions"]], on=["STATEFIP", "COUNTYICP"], how="left")
print("1870 counties:", len(c), "| matched to the county table:", int(c.violent_mentions.notna().sum()))
c["violent_mentions"] = c.violent_mentions.fillna(0)
c["rate"] = np.log1p(1000 * c.violent_mentions / c.black_males)
c["klan_z"] = c.groupby("STATEFIP").rate.transform(lambda x: (x - x.mean()) / x.std())
c["heavy"] = (c.groupby("STATEFIP").violent_mentions.rank(pct=True) > 0.9).astype(int) * (c.violent_mentions > 0)
c["ln_bm"] = np.log(c.black_males)
print(c.groupby("STATEFIP").agg(counties=("heavy", "size"), heavy=("heavy", "sum"), men_in_heavy=("black_males", lambda x: int(x[c.loc[x.index, "heavy"] == 1].sum()))))
f = f.merge(c[["STATEFIP", "COUNTYICP", "klan_z", "heavy", "ln_bm", "c_lit", "c_land", "c_farm"]], on=["STATEFIP", "COUNTYICP"])
f["cid"] = f.STATEFIP * 10000 + f.COUNTYICP
f = f[f.AGE <= 40]

s = pd.read_csv(ROOT / "data/built/south_sons_1940.csv.gz", low_memory=False)
s = s[s.valid_1940 == 1].merge(c[["STATEFIP", "COUNTYICP", "klan_z", "heavy", "ln_bm", "c_lit", "c_land", "c_farm"]],
                               left_on=["f_state_1870", "f_county_1870"], right_on=["STATEFIP", "COUNTYICP"])
s["cid"] = s.f_state_1870 * 10000 + s.f_county_1870
YRS = {0: 0, 1: 3, 2: 7, 3: 9, 4: 10, 5: 11, 6: 12, 7: 13, 8: 14, 9: 15, 10: 16, 11: 17}
s["educ_years_1940"] = s.EDUC_1940.map(YRS)
s["grade8_1940"] = (s.educ_years_1940 >= 8).astype(float).where(s.educ_years_1940.notna())
w = s.INCWAGE_1940.where(s.INCWAGE_1940 < 999998)
s["ln_wage_1940"] = np.log(w.where(w > 0))
s["owns_home_1940"] = np.where(s.OWNERSHP_1940.isin([1, 2]), (s.OWNERSHP_1940 == 1).astype(float), np.nan)
s["left_south_1940"] = (~s.STATEFIP_1940.isin(SOUTH)).astype(float)
s["left_state_1940"] = (s.STATEFIP_1940 != s.f_state_1870).astype(float)
s["age"] = s.AGE_1940
s["f_lit"] = (s.f_lit_1870 == 4).astype(int); s["f_land"] = (s.f_hh_real_1870 > 0).astype(int); s["f_farm"] = (s.f_farm_1870 == 2).astype(int)
s["state70"] = s.f_state_1870

samp = pd.DataFrame([dict(sample="Black males aged 0-40 in 1870, six states", n=len(f), heavy=int(f.heavy.sum())),
                     dict(sample="with valid link to 1880", n=int(f.valid_1880.sum()), heavy=int(f.loc[f.heavy == 1, "valid_1880"].sum())),
                     dict(sample="with valid link to 1900", n=int(f.valid_1900.sum()), heavy=int(f.loc[f.heavy == 1, "valid_1900"].sum())),
                     dict(sample="sons found in 1940", n=len(s), heavy=int(s.heavy.sum())),
                     dict(sample="fathers of those sons", n=s.father_histid_1870.nunique(), heavy=s.loc[s.heavy == 1, "father_histid_1870"].nunique())])
samp.to_csv(ROOT / "output/studyB_south_sample.csv", index=False); print(samp.to_string(index=False))

CC = "ln_bm + c_lit + c_land + c_farm"
F_OUT = [("literate_1880", "Literate, 1880"), ("left_county_1880", "Left 1870 county by 1880"), ("occscore_1880", "Occupational score, 1880"),
         ("literate_1900", "Literate, 1900"), ("occscore_1900", "Occupational score, 1900"), ("owns_home_1900", "Owns home, 1900"),
         ("left_south_1900", "Left the South by 1900")]
S_OUT = [("educ_years_1940", "Sons: years of schooling, 1940"), ("grade8_1940", "Sons: completed grade 8, 1940"),
         ("ln_wage_1940", "Sons: log wage income, 1940"), ("owns_home_1940", "Sons: owns home, 1940"),
         ("left_south_1940", "Sons: left the South by 1940")]
rows = []
for data, outs, ctrl, st in [(f, F_OUT, f"AGE + I(AGE**2) + land70 + farm70 + {CC}", "STATEFIP"),
                             (s, S_OUT, f"age + I(age**2) + f_lit + f_land + f_farm + {CC}", "state70")]:
    for v, lab in outs:
        q = data.dropna(subset=[v])
        for x in ("klan_z", "heavy"):
            m = smf.ols(f"{v} ~ {x} + {ctrl} + C({st})", q).fit(cov_type="cluster", cov_kwds={"groups": q.cid})
            sd = q[v].std()
            rows.append(dict(outcome=lab, exposure=x, mean=q[v].mean(), coef=m.params[x], se=m.bse[x], p=m.pvalues[x],
                             coef_sd=m.params[x] / sd, se_sd=m.bse[x] / sd, n=len(q), counties=q.cid.nunique()))
res = pd.DataFrame(rows); res.to_csv(ROOT / "output/studyB_south_estimates.csv", index=False)
pd.set_option("display.width", 200); print(res.drop(columns=["coef_sd", "se_sd"]).round(3).to_string(index=False))

# balance on 1870 traits
for v in ["lit70", "land70", "farm70"]:
    m = smf.ols(f"{v} ~ heavy + AGE + C(STATEFIP)", f).fit(cov_type="cluster", cov_kwds={"groups": f.cid})
    print("1870 balance", v, "heavy coef %.3f se %.3f p %.3f" % (m.params["heavy"], m.bse["heavy"], m.pvalues["heavy"]))
m = smf.ols("valid_1880 ~ heavy + AGE + C(STATEFIP)", f).fit(cov_type="cluster", cov_kwds={"groups": f.cid})
print("link rate 1880, heavy coef %.3f p %.3f" % (m.params["heavy"], m.pvalues["heavy"]))

labs = [l for _, l in F_OUT + S_OUT]
r = res[res.exposure == "heavy"].set_index("outcome").reindex(labs)
fig, ax = plt.subplots(figsize=(8, 5.6))
y = np.arange(len(labs))[::-1]
ns = len(S_OUT)
ax.errorbar(r.coef_sd[:-ns], y[:-ns], xerr=1.96 * r.se_sd[:-ns], fmt="o", color="0.0", ms=5, lw=1.2, label="Men and boys of 1870")
ax.errorbar(r.coef_sd[-ns:], y[-ns:], xerr=1.96 * r.se_sd[-ns:], fmt="s", color="0.5", ms=5, lw=1.2, label="Their sons in 1940")
ax.axvline(0, color="0.5", lw=0.8)
ax.set_yticks(y); ax.set_yticklabels(labs)
ax.set_xlabel("Heavy-Klan county in 1870 vs other counties in the same state, in SD of the outcome, 95% CI\n"
              "Six states; state fixed effects, 1870 individual and county controls; SEs clustered on county", fontsize=8)
ax.set_title("Black families from heavy Klan-violence counties, 1880 to 1940", fontsize=10, loc="left")
ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(1.0, 1.0))
for s_ in ["top", "right"]:
    ax.spines[s_].set_visible(False)
fig.tight_layout(); fig.savefig(ROOT / "output/studyB_south_coefplot.png", dpi=200)
