"""Tuki (Politics and Religion 2026), exposure to violent conflict and religiosity in Nigeria (World Values Survey).

Usage: python3 audit_tuki_ng.py <data_Nigeria.dta> <output dir>
Table 1 (author's do-file): importance of God on violent incidents within 30 km of the respondent's
location, with religion, gender, age, marital status, a deprivation index, education and a northern
dummy; robust standard errors that are not clustered. The archive has the exposure at 20, 30 and
40 km. No coordinates and no location identifier: locations are rebuilt as groups of respondents
with identical exposure at all three radii and the two other event counts.
"""
import sys, json, warnings
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import diag
from audit_common import ols_contrast

warnings.simplefilter('ignore')
f, out = sys.argv[1:3]
d = pd.read_stata(f, convert_categoricals=False)
d['importance_god'] = d.Q164; d['gender'] = d.Q260.replace(2, 0); d['age'] = d.X003R
d['married'] = d.Q273.isin([1, 3, 4, 5]).astype(float)
d['relig'] = np.where(d.Q289CS9 == 50000000, 1.0, 0.0); d.loc[d.Q289CS9.isin([-5, -2, -1, 40000000, 60000000]), 'relig'] = np.nan
for v, q, bad in (('food', 'Q51', (-2, -1)), ('medicine', 'Q53', (-2, -1)), ('income', 'Q54', (-5, -1)), ('shelter', 'Q55', (-5, -1))):
    d[v] = d[q].where(~d[q].isin(bad))
d['socioeconomic_ind'] = d.food + d.medicine + d.income + d.shelter
d['educ'] = d.Q275A.map({566001 + i: i for i in range(9)}); d.loc[d.Q275A == 566010, 'educ'] = 0
south = [int(x) for x in sys.argv[3].split(',')]
d['north'] = (~d.N_REGION_ISO.isin(south)).astype(float)
d['loc'] = d.groupby(['acl_vio_20km', 'acl_vio_30km', 'acl_vio_40km', 'gtd_30km', 'ucdp_30km'], dropna=False).ngroup()
ctl = ['relig', 'gender', 'age', 'married', 'socioeconomic_ind', 'educ', 'north']
m = d[['importance_god', 'loc', 'N_REGION_ISO', 'acl_vio_20km', 'acl_vio_30km', 'acl_vio_40km'] + ctl].dropna().reset_index(drop=True); n = len(m)
rows = []; infl = []; cl = pd.factorize(m['loc'])[0]; cr = pd.factorize(m.N_REGION_ISO)[0]; y = m.importance_god.to_numpy(float)
for r in (20, 30, 40):
    X = np.column_stack([m[f'acl_vio_{r}km'], np.ones(n), m[ctl].to_numpy(float)]); c = np.zeros(X.shape[1]); c[0] = 1
    est, se, _, _ = ols_contrast(y, X, c, np.arange(n), n); _, sl, g, _ = ols_contrast(y, X, c, cl, cl.max() + 1); _, sr, _, _ = ols_contrast(y, X, c, cr, cr.max() + 1)
    rows.append(dict(radius=r, est=est, se_robust=se, t_robust=est / se, t_location=est / sl, t_region=est / sr)); infl.append(g / sl)
crit, _ = diag.supt_multiplier(np.column_stack(infl), 9999, np.random.default_rng(20261222))
res = dict(n=n, rebuilt_locations=int(cl.max() + 1), regions=int(cr.max() + 1), grid=rows, supt_crit_location_clusters=float(crit))
print(json.dumps(res)); json.dump(res, open(f'{out}/tuki_ng_summary.json', 'w'), indent=1)
