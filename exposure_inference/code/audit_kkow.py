"""Knutsen, Kotsadam, Olsen and Wig (AJPS 2017), Mining and Local Corruption in Africa: Diagnostic A.

Usage: python3 audit_kkow.py <mininglocal.dta> <output dir>
Table 1 (authors' do-file): outcome on active and inactive mine within 50 km, urban, age, age squared,
female, education, country and year dummies; locations with a suspended mine dropped; clustered by
survey cluster. Estimand: active minus inactive. Radii in the archive: 25, 50, 100, 200 km (the
do-file drops suspended-mine locations at 25 and 50 km; the archive has no such flag at 100 and 200).
The posted archive has no coordinates, so the placebo and Conley standard errors cannot be run;
standard errors at district, region and country level are reported instead.
"""
import sys, re, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import diag

dta, out = sys.argv[1:3]
rng = np.random.default_rng(20261216)
d = pd.read_stata(dta, convert_categoricals=False)
fe = [c for c in d.columns if re.match(r'_[IY]', c)]
base = ['urban', 'age', 'age2', 'female', 'education']
RADII = [25, 50, 100, 200]
OUT = ['bribe_police', 'bribe_permit', 'local_corruption', 'corruption_police']
res, rows = {}, []
allinfl = {}
clu_all, cidx_all = np.unique(d.cluster.to_numpy(), return_inverse=True)
for yv in OUT:
    infl_r = []
    for r in RADII:
        m = d[[yv, f'active{r}', f'inactive{r}', 'cluster', 'district_id', 'region_id', 'country'] + base + fe].copy()
        m['_row'] = np.arange(len(d))
        if r in (25, 50):
            m = m[d[f'suspended{r}'] == 0]
        m = m.dropna(subset=[yv, f'active{r}', f'inactive{r}', 'cluster'] + base)
        X = np.column_stack([m[f'active{r}'], m[f'inactive{r}'], np.ones(len(m)), m[base + fe].to_numpy(float)]).astype(float)
        keep = [0, 1, 2]
        Q, R = np.linalg.qr(X)
        keep = np.flatnonzero(np.abs(np.diag(R)) > 1e-8 * np.abs(np.diag(R)).max())
        X = X[:, keep]; y = m[yv].to_numpy(float); n, k = X.shape
        XXi = np.linalg.inv(X.T @ X); b = XXi @ X.T @ y; e = y - X @ b
        c = np.zeros(k); c[0], c[1] = 1, -1
        s_obs = (X * e[:, None]) @ (XXi @ c)
        ci = cidx_all[m._row.to_numpy()]
        sg = np.bincount(ci, weights=s_obs, minlength=len(clu_all))
        G = len(np.unique(ci))
        adj = G / (G - 1) * (n - 1) / (n - k)
        est = b[0] - b[1]; se = np.sqrt(adj * (sg ** 2).sum())
        alt = {}
        for lev in ('district_id', 'region_id', 'country'):
            lab = pd.factorize(m[lev].astype(str), use_na_sentinel=False)[0]
            s2 = np.bincount(lab, weights=s_obs); g2 = len(s2)
            alt[lev] = float(est / np.sqrt(g2 / (g2 - 1) * (s2 ** 2).sum()))
        infl_r.append(sg * np.sqrt(adj))
        rows.append(dict(outcome=yv, radius=r, n=n, clusters=G, active=b[0], inactive=b[1], diff=est, se=se, t=est / se,
                         t_district=alt['district_id'], t_region=alt['region_id'], t_country=alt['country']))
    allinfl[yv] = np.column_stack(infl_r)
tab = pd.DataFrame(rows)
crit_all, _ = diag.supt_multiplier(np.column_stack([allinfl[y] for y in OUT]), 9999, rng)
for yv in OUT:
    crit, _ = diag.supt_multiplier(allinfl[yv], 9999, rng)
    t_ = tab[tab.outcome == yv].set_index('radius')
    pub = t_.loc[50]
    res[yv] = dict(n=int(pub.n), clusters=int(pub.clusters), active=float(pub.active), inactive=float(pub.inactive),
                   diff=float(pub['diff']), se=float(pub.se), t=float(pub.t),
                   pointwise_ci=[float(pub['diff'] - 1.96 * pub.se), float(pub['diff'] + 1.96 * pub.se)],
                   supt_crit_radii=float(crit), uniform_ci=[float(pub['diff'] - crit * pub.se), float(pub['diff'] + crit * pub.se)],
                   supt_crit_radii_and_outcomes=float(crit_all),
                   same_sign=int((np.sign(t_['diff']) == np.sign(pub['diff'])).sum()),
                   excl_zero_pointwise=int((t_.t.abs() > 1.96).sum()), excl_zero_uniform=int((t_.t.abs() > crit).sum()),
                   t_by_radius={int(r): float(v) for r, v in t_.t.items()},
                   t_district=float(pub.t_district), t_region=float(pub.t_region), t_country=float(pub.t_country))
tab.to_csv(f'{out}/kkow_grid.csv', index=False)
json.dump(res, open(f'{out}/kkow_summary.json', 'w'), indent=1)
print(tab.round(4).to_string(index=False)); print(json.dumps(res, indent=1))
