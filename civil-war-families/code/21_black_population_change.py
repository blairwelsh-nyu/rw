"""Did the Black population fall in heavy-Klan counties between 1870 and 1880? Full counts, no linking.

Outcome: change in log population aged 10-59, 1870 to 1880, by county; Black, white, and Black minus white.
Exposure and controls as in script 17. State fixed effects, robust SEs. Counties whose white population
changed by more than 40% (mostly boundary changes) are dropped.

Input : data/built/aggregate/cohort_literacy_cells.csv, data/raw/ipums/fc1870_six_white__*.csv.gz
Output: output/black_population_change.csv
"""
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / "data/built/aggregate/cohort_literacy_cells.csv")
p = d.groupby(["STATEFIP", "COUNTYICP", "year", "RACE"]).n.sum().unstack(["year", "RACE"])
p.columns = [f"{'b' if r == 2 else 'w'}{y}" for y, r in p.columns]
w = pd.read_csv(next((ROOT / "data/raw/ipums").glob("fc1870_six_white__*.csv.gz")), usecols=["STATEFIP", "COUNTYICP", "AGE"])
p = p.join(w[w.AGE.between(10, 59)].groupby(["STATEFIP", "COUNTYICP"]).size().rename("w1870")).reset_index()
p = p.merge(d[["STATEFIP", "COUNTYICP", "klan_z", "heavy"]].drop_duplicates()).dropna()
p["d_b"] = np.log(p.b1880 / p.b1870); p["d_w"] = np.log(p.w1880 / p.w1870); p["d_bw"] = p.d_b - p.d_w
p["ln_b"] = np.log(p.b1870); p["sh"] = p.b1870 / (p.b1870 + p.w1870)
q = p[p.d_w.abs() < 0.4]
print("counties:", len(p), "kept:", len(q), "| mean change Black %.3f white %.3f" % (q.d_b.mean(), q.d_w.mean()))
rows = []
for y, yl in [("d_b", "Black"), ("d_w", "White"), ("d_bw", "Black minus white")]:
    for x in ("heavy", "klan_z"):
        m = smf.wls(f"{y} ~ {x} + ln_b + sh + C(STATEFIP)", q, weights=q.b1870).fit(cov_type="HC1")
        rows.append(dict(outcome=f"Change in log population 10-59, 1870-80: {yl}", exposure=x, coef=m.params[x], se=m.bse[x], p=m.pvalues[x], n=int(m.nobs)))
r = pd.DataFrame(rows); r.to_csv(ROOT / "output/black_population_change.csv", index=False); print(r.round(3).to_string(index=False))
