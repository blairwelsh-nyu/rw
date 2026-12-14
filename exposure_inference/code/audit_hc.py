"""Huang and Cao (Foreign Policy Analysis 2023), Chinese aid and preference for experts: Diagnostic A.

Usage: python3 audit_hc.py <Chinese aid sample_1.dta> <output dir>
Linear probability version of the main model (authors' Figure 4 code): prefers experts to run the
economy on active and inactive Chinese aid project within r km, controls, region and year dummies;
clustered by survey location. Estimand: active minus inactive. Published radius: 20 km; the authors'
figure sweeps 20 to 50 km. Exposure is rebuilt here from the archive's distances at 10 to 100 km.
The archive has no coordinates. Estimates are unverified against the article (not readable from here).
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from audit_common import ols_contrast, grouped_t, supt_summary

f, out = sys.argv[1:3]
rng = np.random.default_rng(20261217)
d = pd.read_stata(f, convert_categoricals=False)
ctl = ['age', 'gender', 'education', 'urban', 'capdist', 'bdist3', 'nlights_calib_mean', 'excluded', 'oil', 'diamond', 'gold']
m = d.dropna(subset=['experts_dummy', 'region', 'year', 'geome_id', 'pre_dis', 'post_dis'] + ctl).reset_index(drop=True)
C = np.column_stack([np.ones(len(m)), m[ctl].to_numpy(float), pd.get_dummies(m.region, drop_first=True).to_numpy(float),
                     pd.get_dummies(m.year, drop_first=True).to_numpy(float)])
cl = pd.factorize(m.geome_id)[0]; G = cl.max() + 1
y = m.experts_dummy.to_numpy(float)
con = np.r_[1.0, -1.0, np.zeros(C.shape[1])]
chk = {r: float(((m.pre_dis <= r).astype(float) == m[f'active{r}']).mean()) for r in (20, 30, 50)}
chk_i = {r: float((((m.post_dis <= r) & ~(m.pre_dis <= r)).astype(float) == m[f'inactive{r}']).mean()) for r in (20, 30, 50)}
print('rebuilt exposure equals archive variable: active', chk, 'inactive', chk_i)
res = {}
for name, radii in (('authors_sweep_20_50', list(range(20, 51))), ('grid_10_100', [10, 15, 20, 25, 30, 40, 50, 75, 100])):
    rows, infl = [], []
    for r in radii:
        a = (m.pre_dis <= r).to_numpy(float); i = ((m.post_dis <= r).to_numpy() & (a == 0)).astype(float)
        est, se, g, s = ols_contrast(y, np.column_stack([a, i, C]), con, cl, G)
        rows.append(dict(radius=r, est=est, se=se, t=est / se, share_active=a.mean(), share_inactive=i.mean())); infl.append(g)
        if r == 20:
            alt = dict(t_region=grouped_t(est, s, m.region.to_numpy())[0], t_country=grouped_t(est, s, m.country.to_numpy())[0],
                       n=len(m), clusters=int(G), regions=int(m.region.nunique()), countries=int(m.country.nunique()))
    tab = pd.DataFrame(rows); tab.to_csv(f'{out}/hc_{name}.csv', index=False)
    res[name] = supt_summary(tab, np.column_stack(infl), 20, rng); res[name].update(alt)
    print(name); print(tab.round(4).to_string(index=False) if len(tab) < 12 else tab.iloc[::5].round(4).to_string(index=False))
res['rebuild_check'] = dict(active=chk, inactive=chk_i)
json.dump(res, open(f'{out}/hc_summary.json', 'w'), indent=1); print(json.dumps(res, indent=1))
