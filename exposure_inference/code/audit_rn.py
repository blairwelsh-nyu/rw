"""Reny and Newman (APSR 2018), Protecting the Right to Discriminate (California Proposition 14).

Usage: python3 audit_rn.py <clean_data_final_reny_newman.csv> <output dir>
Table 1 (authors' R script): tract-level Yes share on Proposition 14 on proximity to the nearest
black neighbourhood, where a black neighbourhood is a tract above the 98th percentile of percent
black; controls for income, unemployment, home ownership, Democratic registration and density;
tracts at least 90% white; robust standard errors. The archive also has the exposure for the 95th,
90th, 85th and 80th percentile definitions, so the search over the definition can be adjusted for.
The analysis file has no tract coordinates, so Diagnostic B is not run.
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import diag
from audit_common import ols_contrast

f, out = sys.argv[1:3]
d = pd.read_csv(f, low_memory=False); d = d[d.pct_white_1960 >= 0.90]
ctl = ['median_income', 'pct_unemployed_1960', 'pct_owner_occupied', 'pct_dem_1964', 'popden']
P = (98, 95, 90, 85, 80); xs = [f'dist_black_{p}_percentile' for p in P]
m = d[['pct_14_yes', 'county'] + xs + ctl].dropna().reset_index(drop=True); n = len(m)
rows = []; infl = []; cty = pd.factorize(m.county)[0]
for p, xv in zip(P, xs):
    X = np.column_stack([m[xv], np.ones(n), m[ctl].to_numpy(float)]); c = np.zeros(X.shape[1]); c[0] = 1
    est, se, s, _ = ols_contrast(m.pct_14_yes.to_numpy(float), X, c, np.arange(n), n)
    _, sec, _, _ = ols_contrast(m.pct_14_yes.to_numpy(float), X, c, cty, cty.max() + 1)
    rows.append(dict(percentile=p, est=est, se=se, t=est / se, t_county=est / sec)); infl.append(s / se)
tab = pd.DataFrame(rows); crit, _ = diag.supt_multiplier(np.column_stack(infl), 9999, np.random.default_rng(20261219))
res = dict(n=n, counties=int(cty.max() + 1), supt_crit=float(crit), grid=rows,
           uniform_ci_98=[float(tab.est[0] - crit * tab.se[0]), float(tab.est[0] + crit * tab.se[0])],
           excl_zero_pointwise=int((tab.t.abs() > 1.96).sum()), excl_zero_uniform=int((tab.t.abs() > crit).sum()))
print(tab.round(3).to_string(index=False)); print({k: v for k, v in res.items() if k != 'grid'})
json.dump(res, open(f'{out}/rn_summary.json', 'w'), indent=1)
