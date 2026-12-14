"""Wang, Pearson and McCauley (JOP 2022), Chinese FDI and perceptions: reproduction and Diagnostic A.

Usage: python3 audit_wpm.py <data_respno_FDI.RData> <output dir>
Table 1 (authors' script): outcome on active and announced Chinese FDI project within 50 km, among
Afrobarometer respondents within 50 km of any project; urban, age, age squared, gender, education,
country and round fixed effects; clustered by township or village. Estimand: active minus announced.
Posted log, column 1: announced 0.059, active -0.019, difference -0.077, F 21.531, N 36,744.
Radius grid: exposure is rebuilt from the archive's distances to the nearest active, announced and
eventual project (200 km file) at 10 to 100 km. The archive has no respondent coordinates, so the
placebo and Conley standard errors are not run; region and country clustering are reported instead.
"""
import sys, json, warnings
import numpy as np, pandas as pd, rdata
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import diag

f, out = sys.argv[1:3]
warnings.simplefilter('ignore')
rng = np.random.default_rng(20261216)
L = rdata.conversion.convert(rdata.parser.parse_file(f))['data_respno_FDI']
L = {str(k): v for k, v in L.items()}
RADII = [10, 20, 30, 40, 50, 60, 75, 100]
DVS = ['PSP_econ_D', 'PSP_econ_O', 'PSP_econin1yr_D', 'PSP_econin1yr_O']


def prep(d):
    """Authors' sample rule: respondents near a project; drop countries lacking the needed status mix."""
    d = d[d.D_close_fdi == 1]
    tab = pd.crosstab(d.country, d.resp_status)
    drop = tab.index[((tab.iloc[:, 0] == 0) & (tab.iloc[:, 1] == 0)) | (tab.iloc[:, 2] == 0)]
    return d[~d.country.isin(drop)]


def fit(d, dv, a='D_close_active_fdi', b_='D_close_ancmt_fdi'):
    m = d[[dv, a, b_, 'D_close_eventual_fdi', 'Urban', 'age', 'gender', 'Edu', 'country', 'round', 'twnvill', 'region_name', '_id']].dropna(
        subset=[dv, a, b_, 'Urban', 'age', 'gender', 'Edu'])
    X = np.column_stack([m[a], m[b_], np.ones(len(m)), m.age, m.age ** 2] +
                        [pd.get_dummies(m[c].astype(str), drop_first=True).to_numpy(float) for c in ('Urban', 'gender', 'Edu', 'country', 'round')]).astype(float)
    Q, R = np.linalg.qr(X)
    X = X[:, np.abs(np.diag(R)) > 1e-8 * np.abs(np.diag(R)).max()]
    y = m[dv].to_numpy(float); n, k = X.shape
    XXi = np.linalg.inv(X.T @ X); b = XXi @ X.T @ y; e = y - X @ b
    c = np.zeros(k); c[0], c[1] = 1, -1
    s = (X * e[:, None]) @ (XXi @ c)
    return dict(n=n, active=b[0], ancmt=b[1], diff=b[0] - b[1], s=s, m=m, k=k)


def cse(s, lab, n=None, k=None):
    g = np.bincount(pd.factorize(lab, use_na_sentinel=False)[0], weights=s); G = len(g)
    adj = G / (G - 1) * ((n - 1) / (n - k) if n else 1)       # lm.cluster (sandwich::vcovCL default HC1)
    return np.sqrt(adj * (g ** 2).sum()), G


d50 = L['50km'].copy(); d50['_id'] = np.arange(len(d50))
p50 = prep(d50)
res = {}
for dv in DVS:
    r = fit(p50, dv); se, G = cse(r['s'], r['m'].twnvill.to_numpy(), r['n'], r['k'])
    res[dv] = dict(n=r['n'], clusters=G, announced=float(r['ancmt']), active=float(r['active']), diff=float(r['diff']),
                   se=float(se), t=float(r['diff'] / se), F=float((r['diff'] / se) ** 2),
                   t_region=float(r['diff'] / cse(r['s'], r['m'].region_name.astype(str).to_numpy())[0]),
                   t_country=float(r['diff'] / cse(r['s'], r['m'].country.astype(str).to_numpy())[0]))
    print('REPRO', dv, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res[dv].items()}, flush=True)

# radius grid from the 200 km file
d = L['200km'].copy(); d['_id'] = np.arange(len(d))
dist = d[['Distance_active_min', 'Distance_ancmt_min', 'Distance_eventual_min']].to_numpy(float)
print('distance units check: max', np.nanmax(dist), flush=True)
chk = None
twn = pd.factorize(d.twnvill, use_na_sentinel=False)[0]; NG = twn.max() + 1
rows = []; infl = {dv: [] for dv in DVS}
for r_ in RADII:
    x = d.copy()
    near = np.nan_to_num(dist, nan=np.inf) <= r_
    x['A'] = near[:, 0].astype(float)
    x['B'] = (near[:, 1] & ~near[:, 0]).astype(float)
    x['E'] = (near[:, 2] & ~near[:, 0] & ~near[:, 1]).astype(float)
    x = x[near.any(1)]
    x = x.assign(D_close_fdi=1, resp_status=np.where(x.A == 1, 'a', np.where(x.B == 1, 'b', 'c')))
    tab = pd.crosstab(x.country, x.resp_status).reindex(columns=['a', 'b', 'c'], fill_value=0)
    drop = tab.index[((tab['a'] == 0) & (tab['b'] == 0)) | (tab['c'] == 0)]
    x = x[~x.country.isin(drop)]
    for dv in DVS:
        r = fit(x.rename(columns={'A': 'aa', 'B': 'bb'}), dv, 'aa', 'bb')
        g = np.bincount(twn[r['m']._id.to_numpy()], weights=r['s'], minlength=NG)
        G = len(np.unique(twn[r['m']._id.to_numpy()])); adj = G / (G - 1) * (r['n'] - 1) / (r['n'] - r['k'])
        se = np.sqrt(adj * (g ** 2).sum()); infl[dv].append(g * np.sqrt(adj))
        rows.append(dict(outcome=dv, radius=r_, n=r['n'], clusters=G, countries=x.country.nunique(), active=r['active'],
                         announced=r['ancmt'], diff=r['diff'], se=se, t=r['diff'] / se))
tab = pd.DataFrame(rows)
tab.to_csv(f'{out}/wpm_grid.csv', index=False)
print(tab.round(4).to_string(index=False))
for dv in DVS:
    crit, _ = diag.supt_multiplier(np.column_stack(infl[dv]), 9999, rng)
    t_ = tab[tab.outcome == dv].set_index('radius'); p = t_.loc[50]
    res[dv].update(rebuilt_50=dict(n=int(p.n), diff=float(p['diff']), t=float(p.t)), supt_crit=float(crit),
                   uniform_ci_rebuilt_50=[float(p['diff'] - crit * p.se), float(p['diff'] + crit * p.se)],
                   same_sign=int((np.sign(t_['diff']) == np.sign(p['diff'])).sum()), grid_points=len(t_),
                   excl_zero_pointwise=int((t_.t.abs() > 1.96).sum()), excl_zero_uniform=int((t_.t.abs() > crit).sum()))
json.dump(res, open(f'{out}/wpm_summary.json', 'w'), indent=1)
print(json.dumps(res, indent=1))
