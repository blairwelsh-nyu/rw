"""Tuki (Terrorism and Political Violence 2024), violent conflict and outgroup hostility in Nigeria.

Usage: python3 audit_tuki24.py <data.dta> <output dir>
Table 2 Model 2 (author's do-file): two-stage least squares of outgroup hostility (Afrobarometer
round 7, q87a and q87b reversed and summed) on violent incidents within 30 km, instrumented by forest
cover within 30 km and its square, with controls and ethnic-group effects; default standard errors.
The archive has the exposure, instruments and buffer controls at 20, 30 and 40 km and no
coordinates. Buffers are drawn around each dwelling: grouping respondents with identical buffer
variables gives 1,370 groups for 1,406 respondents, so that grouping is close to no clustering and
the district (138) is the smallest usable spatial cluster.
Reported: the estimate at each radius with default, robust, location-, district- and
state-clustered standard errors, the first-stage F with each, and the sup-t critical value over the
three radii. The published table was not read: estimates are unverified.
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import diag

f, out = sys.argv[1:3]
rng = np.random.default_rng(20261224)
d = pd.read_stata(f, convert_categoricals=False)
for q in ('q87a', 'q87b'):
    d.loc[d[q] > 5, q] = np.nan
d['out_host'] = (6 - d.q87a) + (6 - d.q87b)
d['educate'] = d.q97.where(d.q97 <= 9)
for q in ('q8a', 'q8b', 'q8c', 'q8d', 'q8e'):
    d.loc[d[q] > 4, q] = np.nan
d['deprivation'] = d[['q8a', 'q8b', 'q8c', 'q8d', 'q8e']].sum(axis=1, skipna=False)
d['gender'] = np.where(d.q101 == 2, 0, d.q101)
d['age'] = d.q1.where(d.q1 != 998)
d['religion'] = np.where(d.q98.isin(list(range(1, 18)) + [30, 31, 32, 33]), 1.0,
                         np.where(d.q98.isin([18, 19, 20, 21, 22, 23, 24, 620]), 0.0, np.nan))
bufvars = [c for c in d.columns if c.endswith('km')]
ind = ['deprivation', 'educate', 'religion', 'gender', 'age']
m = d.dropna(subset=['out_host', 'q84'] + ind + bufvars).reset_index(drop=True)
n = len(m)
m['loc'] = m.groupby(bufvars, sort=False).ngroup()
E_ = pd.get_dummies(m.q84.astype(int), drop_first=True).to_numpy(float)
groups = {'location': m['loc'], 'district': m.district.astype(str), 'state': m.region.astype(str)}
gi = {k: pd.factorize(v)[0] for k, v in groups.items()}
y = m.out_host.to_numpy(float)
res = dict(n=n, groups={k: int(v.max() + 1) for k, v in gi.items()}, radii={})
infl = []


def cl(s, g, k):
    sg = np.zeros((g.max() + 1, s.shape[1])); np.add.at(sg, g, s); G = sg.shape[0]
    return sg, G / (G - 1) * (n - 1) / (n - k)


for r in (20, 30, 40):
    W = np.column_stack([np.ones(n), m[[f'night_light_2016_{r}km', f'stunt_both_{r}km', f'log_total_pop_{r}km'] + ind].to_numpy(float), E_])
    Q, R = np.linalg.qr(W); W = W[:, np.abs(np.diag(R)) > 1e-9 * np.abs(np.diag(R)).max()]
    x = m[f'vio_incids_{r}km'].to_numpy(float); fz = m[f'forest_ratio_globcover_{r}km'].to_numpy(float)
    Z = np.column_stack([fz, fz ** 2, W]); X = np.column_stack([x, W]); k = X.shape[1]
    # first stage
    ZZi = np.linalg.inv(Z.T @ Z); pi = ZZi @ Z.T @ x; v = x - Z @ pi
    Fs = {}
    Vd = ZZi * (v @ v) / (n - Z.shape[1]); Fs['default'] = float(pi[:2] @ np.linalg.solve(Vd[:2, :2], pi[:2]) / 2)
    for name, g in gi.items():
        sg, adj = cl(Z * v[:, None], g, Z.shape[1]); V = adj * ZZi @ (sg.T @ sg) @ ZZi
        Fs[name] = float(pi[:2] @ np.linalg.solve(V[:2, :2], pi[:2]) / 2)
    # second stage
    Xh = np.column_stack([Z @ pi, W]); XXi = np.linalg.inv(Xh.T @ Xh); b = XXi @ Xh.T @ y; e = y - X @ b
    S = (Xh * e[:, None]) @ XXi[:, 0]
    t = {'default': float(b[0] / np.sqrt(XXi[0, 0] * (e @ e) / n)), 'robust': float(b[0] / np.sqrt((S ** 2).sum()))}
    for name, g in gi.items():
        sg, adj = cl(S[:, None], g, k); t[name] = float(b[0] / np.sqrt(adj * (sg ** 2).sum()))
        if name == 'location':
            infl.append(sg[:, 0])
    bo = np.linalg.lstsq(X, y, rcond=None)[0]
    res['radii'][str(r)] = dict(coef_2sls=float(b[0]), t=t, first_stage_F=Fs, coef_ols=float(bo[0]),
                                mean_exposure=float(x.mean()), sd_exposure=float(x.std()))
    print(r, res['radii'][str(r)], flush=True)
crit, _ = diag.supt_multiplier(np.column_stack(infl), 9999, rng)
res['supt_crit_location_clusters'] = float(crit)
print(res['n'], res['groups'], crit)
json.dump(res, open(f'{out}/tuki24_summary.json', 'w'), indent=1)
