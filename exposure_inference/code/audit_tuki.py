"""Tuki (Defence and Peace Economics 2026), violent conflict and support for military rule in Nigeria.

Usage: python3 audit_tuki.py <R9_R10_AB_pooled.dta> <output dir>
Author's do-file: Afrobarometer rounds 9 and 10 in Nigeria; support for military rule (ordered
probit) and preference for democracy on the standardised number of violent incidents within 10 km
of the enumeration area, with controls, region and year dummies; robust standard errors that are
not clustered. Departure: linear models are used for both outcomes (the author's own Table A6 is
linear for preference for democracy). The archive has no enumeration-area identifier; one is rebuilt
as the group of respondents sharing year, district and all buffer variables. The 30 km exposure is
also in the archive. No coordinates, so no placebo.
"""
import sys, json, warnings
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import diag
from audit_common import ols_contrast

warnings.simplefilter('ignore')
f, out = sys.argv[1:3]
d = pd.read_stata(f, convert_categoricals=False)
ea = d.groupby(['year', 'adm2_pcode', 'vio_incids_10km', 'vio_incids_30km', 'pop_10km', 'pop_30km', 'night_10km'], dropna=False).ngroup()
d['ea'] = ea
ctl = ['urban', 'index_trust_gov', 'trust_army', 'index_corrupt', 'ind_poverty', 'educ', 'age', 'gender', 'grid_electric', 'good_road', 'checkpoint']
res = {'respondents': len(d), 'rebuilt_enumeration_areas': int(d.ea.nunique())}; rng = np.random.default_rng(20261220)
for yv in ('military_rule', 'prefer_democ'):
    rows = []; infl = []
    for r in (10, 30):
        m = d[[yv, f'vio_incids_{r}km', f'night_{r}km', f'log_pop_{r}km', 'REGION', 'year', 'ea', 'adm2_pcode', 'adm1_pcode'] + ctl].dropna().reset_index(drop=True)
        x = (m[f'vio_incids_{r}km'] - d[f'vio_incids_{r}km'].mean()) / d[f'vio_incids_{r}km'].std()
        X = np.column_stack([x, np.ones(len(m)), m[[f'night_{r}km', f'log_pop_{r}km'] + ctl].to_numpy(float),
                             pd.get_dummies(m.REGION, drop_first=True).to_numpy(float), pd.get_dummies(m.year, drop_first=True).to_numpy(float)])
        c = np.zeros(X.shape[1]); c[0] = 1; y = m[yv].to_numpy(float)
        est, se, _, _ = ols_contrast(y, X, c, np.arange(len(m)), len(m))
        t = {}
        for nm, col in (('enumeration area', 'ea'), ('district', 'adm2_pcode'), ('state', 'adm1_pcode')):
            cc = pd.factorize(m[col])[0]; e2, s2, g, _ = ols_contrast(y, X, c, cc, d[col].nunique() if col != 'ea' else int(d.ea.max()) + 1)
            t[nm] = float(e2 / s2); t[nm + ' clusters'] = int(cc.max() + 1)
            if col == 'ea': ge = np.zeros(int(d.ea.max()) + 1); ge[:len(g)] = g; infl.append(ge / s2)
        rows.append(dict(radius=r, n=len(m), est=float(est), se_robust=float(se), t_robust=float(est / se), **t))
    crit, _ = diag.supt_multiplier(np.column_stack(infl), 9999, rng)
    res[yv] = dict(grid=rows, supt_crit_ea_clusters=float(crit))
    print(yv, json.dumps(rows), 'crit', round(float(crit), 2))
json.dump(res, open(f'{out}/tuki_summary.json', 'w'), indent=1)
