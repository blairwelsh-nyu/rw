"""Homola, Pereira and Tavits (APSR 2020), Legacies of the Third Reich.

Usage: python3 audit_hom.py <EVS_main.csv> <output dir>
Authors' R script, models with pre-treatment variables: intolerance, resentment and far-right
support of EVS respondents on distance from the district to the nearest concentration camp, with
1925 and 1933 district covariates; lm() with default standard errors. The analysis file has no
coordinates, so only the clustering can be examined. The exposure is shared by all respondents of
a district; districts are rebuilt as groups with identical distance and covariates.
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from audit_common import ols_contrast

f, out = sys.argv[1:3]
d = pd.read_csv(f, low_memory=False)
ctl = ['prop_jewish25', 'unemployment33', 'population25', 'nazishare33']
d['district'] = d.groupby(['Distance'] + ctl, dropna=False).ngroup()
res = {}
for yv in ('intolerance', 'resentment', 'far_right'):
    m = d[[yv, 'Distance', 'district', 'state', 'closest_camp'] + ctl].dropna().reset_index(drop=True); n = len(m)
    X = np.column_stack([m.Distance, np.ones(n), m[ctl].to_numpy(float)]); c = np.zeros(X.shape[1]); c[0] = 1; y = m[yv].to_numpy(float)
    b = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X @ b
    se0 = np.sqrt((e @ e) / (n - X.shape[1]) * np.linalg.inv(X.T @ X)[0, 0])
    r = dict(n=n, est=float(b[0]), t_default=float(b[0] / se0))
    for nm in ('district', 'state', 'closest_camp'):
        cc = pd.factorize(m[nm])[0]; est, se, _, _ = ols_contrast(y, X, c, cc, cc.max() + 1)
        r[f't_{nm}'] = float(est / se); r[f'{nm}_clusters'] = int(cc.max() + 1)
    res[yv] = r; print(yv, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
json.dump(res, open(f'{out}/hom_summary.json', 'w'), indent=1)
