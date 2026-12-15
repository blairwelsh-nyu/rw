"""Uniform band with coarse clusters for the survey studies whose archives have no coordinates.

Usage: python3 checks_coarse.py <study> <data file> <output dir>     study: kkow | wpm | pick | hc
Regressions and grids are those of audit_kkow.py, audit_wpm.py, audit_pick.py and audit_hc.py.
For each grouping of the scores (published clusters, then the administrative units in the archive)
scores carry the (n-1)/(n-k) factor and each grouping the G/(G-1) factor, as in the audit scripts;
the script reports the number of groups, the t statistic at each grid cell, the sup-t critical
value over the grid, and how many cells exceed 1.96 and the band.
"""
import sys, re, json, warnings
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import diag

study, f, out = sys.argv[1:4]
warnings.simplefilter('ignore')
rng = np.random.default_rng(20261225)


def fit(y, X, c):
    Q, R = np.linalg.qr(X); keep = np.abs(np.diag(R)) > 1e-8 * np.abs(np.diag(R)).max()
    X = X[:, keep]; c = np.asarray(c, float)[keep]
    XXi = np.linalg.inv(X.T @ X); b = XXi @ X.T @ y
    return float(c @ b), (X * (y - X @ b)[:, None]) @ (XXi @ c) * np.sqrt((len(y) - 1) / (len(y) - X.shape[1]))


def summarise(cells, levels, pub):
    """cells: list of (label, est, scores, {level: labels aligned with scores}, row ids)."""
    o = {}
    for lev in levels:
        codes = pd.factorize(np.concatenate([np.asarray(c[3][lev]).astype(str) for c in cells]))[0]
        G = codes.max() + 1; infl = np.zeros((G, len(cells))); pos = 0; t = []
        for j, (lab, est, s, labs, _) in enumerate(cells):
            g = codes[pos:pos + len(s)]; pos += len(s)
            np.add.at(infl[:, j], g, s); Gj = len(np.unique(g))
            t.append(est / np.sqrt(Gj / (Gj - 1) * (infl[:, j] ** 2).sum()))
        t = np.array(t); crit, _ = diag.supt_multiplier(infl, 9999, rng)
        o[lev] = dict(groups=int(G), supt_crit=float(crit), pointwise=int((np.abs(t) > 1.96).sum()),
                      beyond_band=int((np.abs(t) > crit).sum()), cells=len(t),
                      t={c[0]: float(v) for c, v in zip(cells, t)})
        if pub is not None:
            o[lev]['t_published_cell'] = float(t[[c[0] for c in cells].index(pub)])
            o[lev]['published_cell_beyond_band'] = bool(abs(o[lev]['t_published_cell']) > crit)
    return o


res = {}
if study == 'kkow':
    d = pd.read_stata(f, convert_categoricals=False)
    fe = [c for c in d.columns if re.match(r'_[IY]', c)]; base = ['urban', 'age', 'age2', 'female', 'education']
    levels = ['cluster', 'district_id', 'region_id', 'country']
    for yv in ['bribe_police', 'bribe_permit', 'local_corruption', 'corruption_police']:
        cells = []
        for r in [25, 50, 100, 200]:
            m = d[d[f'suspended{r}'] == 0] if r in (25, 50) else d
            m = m.dropna(subset=[yv, f'active{r}', f'inactive{r}', 'cluster'] + base)
            X = np.column_stack([m[f'active{r}'], m[f'inactive{r}'], np.ones(len(m)), m[base + fe].to_numpy(float)]).astype(float)
            est, s = fit(m[yv].to_numpy(float), X, np.r_[1.0, -1.0, np.zeros(X.shape[1] - 2)])
            cells.append((str(r), est, s, {l: m[l].to_numpy() for l in levels}, None))
        res[yv] = summarise(cells, levels, '50')
elif study == 'wpm':
    import rdata
    L = rdata.conversion.convert(rdata.parser.parse_file(f))['data_respno_FDI']; L = {str(k): v for k, v in L.items()}
    d = L['200km'].copy()
    dist = np.nan_to_num(d[['Distance_active_min', 'Distance_ancmt_min', 'Distance_eventual_min']].to_numpy(float), nan=np.inf)
    levels = ['twnvill', 'region_name', 'country']
    for dv in ['PSP_econ_D', 'PSP_econ_O', 'PSP_econin1yr_D', 'PSP_econin1yr_O']:
        cells = []
        for r in [10, 20, 30, 40, 50, 60, 75, 100]:
            near = dist <= r; x = d.copy()
            x['A'] = near[:, 0].astype(float); x['B'] = (near[:, 1] & ~near[:, 0]).astype(float)
            x = x[near.any(1)]; st = np.where(x.A == 1, 'a', np.where(x.B == 1, 'b', 'c'))
            tab = pd.crosstab(x.country, st).reindex(columns=['a', 'b', 'c'], fill_value=0)
            x = x[~x.country.isin(tab.index[((tab['a'] == 0) & (tab['b'] == 0)) | (tab['c'] == 0)])]
            m = x.dropna(subset=[dv, 'Urban', 'age', 'gender', 'Edu'])
            X = np.column_stack([m.A, m.B, np.ones(len(m)), m.age, m.age ** 2] +
                                [pd.get_dummies(m[c].astype(str), drop_first=True).to_numpy(float) for c in ('Urban', 'gender', 'Edu', 'country', 'round')]).astype(float)
            est, s = fit(m[dv].to_numpy(float), X, np.r_[1.0, -1.0, np.zeros(X.shape[1] - 2)])
            cells.append((str(r), est, s, {l: (m.country.astype(str) + '|' + m[l].astype(str)).to_numpy() if l == 'region_name' else m[l].astype(str).to_numpy() for l in levels}, None))
        res[dv] = summarise(cells, levels, '50')
elif study == 'pick':
    RADII = [1, 5, 10, 15, 20, 25]; OUTC = ['water_improved', 'water_travel_time', 'water_waiting_time']
    d = pd.read_stata(f, columns=['id', 'district', 'survey_wave', 'missing_coords'] + OUTC + [f'treat_{r}km' for r in RADII], convert_categoricals=False)
    d = d[d.missing_coords != 1]; levels = ['id', 'district']
    for yv in OUTC:
        m = d.dropna(subset=[yv, 'district', 'survey_wave', 'id'] + [f'treat_{r}km' for r in RADII])
        C = np.column_stack([np.ones(len(m)), pd.get_dummies(m.district, drop_first=True).to_numpy(float), pd.get_dummies(m.survey_wave, drop_first=True).to_numpy(float)])
        cells = []
        for r in RADII:
            est, s = fit(m[yv].to_numpy(float), np.column_stack([m[f'treat_{r}km'].to_numpy(float), C]), np.r_[1.0, np.zeros(C.shape[1])])
            cells.append((str(r), est, s, {l: m[l].to_numpy() for l in levels}, None))
        res[yv] = summarise(cells, levels, None)
else:
    d = pd.read_stata(f, convert_categoricals=False)
    ctl = ['age', 'gender', 'education', 'urban', 'capdist', 'bdist3', 'nlights_calib_mean', 'excluded', 'oil', 'diamond', 'gold']
    m = d.dropna(subset=['experts_dummy', 'region', 'year', 'geome_id', 'pre_dis', 'post_dis'] + ctl)
    C = np.column_stack([np.ones(len(m)), m[ctl].to_numpy(float), pd.get_dummies(m.region, drop_first=True).to_numpy(float), pd.get_dummies(m.year, drop_first=True).to_numpy(float)])
    levels = ['geome_id', 'region', 'country']; y = m.experts_dummy.to_numpy(float)
    for name, radii in (('authors_sweep_20_50', list(range(20, 51))), ('grid_10_100', [10, 15, 20, 25, 30, 40, 50, 75, 100])):
        cells = []
        for r in radii:
            a = (m.pre_dis <= r).to_numpy(float); i = ((m.post_dis <= r).to_numpy() & (a == 0)).astype(float)
            est, s = fit(y, np.column_stack([a, i, C]), np.r_[1.0, -1.0, np.zeros(C.shape[1])])
            cells.append((str(r), est, s, {l: m[l].to_numpy() for l in levels}, None))
        res[name] = summarise(cells, levels, '20')
for k, v in res.items():
    for lev, o in v.items():
        print(k, lev, {a: (round(b, 2) if isinstance(b, float) else b) for a, b in o.items() if a != 't'}, flush=True)
json.dump(res, open(f'{out}/{study}_coarse.json', 'w'), indent=1)
