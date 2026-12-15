"""Uniform band with scores summed over spatial blocks: Brazys and Kotsadam (ISQ 2020) and
Pengl, Roessler and Rueda (APSR 2022).

Usage: python3 checks_blocks.py brazys <ISQ_REPLICATION.dta> <output dir>
       python3 checks_blocks.py pengl  <pickle of data_ab.rds> <output dir>
The published regressions and grids are those of pilot_brazys_A.py (ten radii, active minus
inactive) and audit_pengl.py (polygon measure and seven buffers). For each grouping of the scores
(published clusters; 1, 2 and 4 degree cells; countries) the script reports the t statistic of the
published cell, the sup-t critical value over the grid, and the number of cells beyond the band.
Coordinates are read by path and used only to form the cells.
"""
import sys, re, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import diag

which, f, out = sys.argv[1:4]
rng = np.random.default_rng(20261223)


def resid_maker(C):
    Q, R = np.linalg.qr(C); Q = Q[:, np.abs(np.diag(R)) > 1e-8 * np.abs(np.diag(R)).max()]
    return (lambda v: v - Q @ (Q.T @ v)), Q.shape[1]


if which == 'brazys':
    GRID = [5, 10, 15, 20, 25, 30, 40, 50, 75, 100]; PUB = 50
    cols = list(pd.read_stata(f, iterator=True).variable_labels())
    cd = [c for c in cols if re.fullmatch(r'cd\d+', c)]; yd = [c for c in cols if re.fullmatch(r'yd\d+', c)]
    base = ['age', 'age2', 'female', 'urban']
    ex = [f'{a}_{r}' for r in GRID for a in ('active_binary', 'inactive')]
    df = pd.read_stata(f, columns=['bribe_d', 'cluster', 'g_lat', 'g_lon', 'country'] + base + cd + yd + ex, convert_categoricals=False)
    df = df.dropna(subset=['bribe_d', 'cluster'] + base + cd + yd + ['active_binary_50', 'inactive_50']).reset_index(drop=True)
    n = len(df)
    M, kc = resid_maker(np.column_stack([np.ones(n), df[cd + yd + base].to_numpy(float)]))
    y = M(df.bribe_d.to_numpy(float)); k = kc + 2
    est, S = [], []
    for r in GRID:
        X = np.column_stack([M(df[f'active_binary_{r}'].to_numpy(float)), M(df[f'inactive_{r}'].to_numpy(float))])
        XXi = np.linalg.inv(X.T @ X); b = XXi @ X.T @ y
        est.append(b[0] - b[1]); S.append((X * (y - X @ b)[:, None]) @ (XXi @ np.array([1.0, -1.0])))
    lat, lon = df.g_lat.to_numpy(float), df.g_lon.to_numpy(float)
    groups = {'published clusters': df.cluster.to_numpy(), 'country': df.country.to_numpy()}
    labels = [f'{r} km' for r in GRID]; pub = GRID.index(PUB)
else:
    BUF = [5, 10, 15, 20, 25, 50, 100]
    d = pd.read_pickle(f); d.columns = [str(c) for c in d.columns]
    num = ['sex', 'age', 'age2', 'urban', 'ea_sex', 'ea_age', 'ruggedness_nunn_puga', 'elevation_mean', 'malaria_suit_max',
           'TSI_CRU_mean_1901_1920', 'temperature_fao', 'precipitation_fao', 'coast_log', 'latitude', 'agric_suit',
           'longitude', 'lpopc_hyde_meanprecol_poly', 'explorers_log', 'cities_log', 'capital_log', 'dist.prot_log', 'dist.print_log']
    fac = ['f.educ', 'f.food', 'f.income', 'f.water']
    need = ['identity_more_ethnic_sc', 'crop_poly_sc', 'country_survey_round', 'loc.id', 'country_iso3c'] + num + fac
    m = d[need + [f'hance_crops5_sum_{r}km' for r in BUF]].dropna(subset=need).reset_index(drop=True)
    n = len(m)
    C = np.column_stack([m[num].to_numpy(float)] + [pd.get_dummies(m[c].astype(str), drop_first=True).to_numpy(float) for c in fac]
                        + [pd.get_dummies(m.country_survey_round.astype(str)).to_numpy(float)])
    C = (C - C.mean(0)) / (C.std(0) + 1e-12)
    M, kc = resid_maker(np.column_stack([np.ones(n), C])); k = kc + 1
    y = M(m.identity_more_ethnic_sc.to_numpy(float))
    xs = [m.crop_poly_sc.to_numpy(float)]
    for r in BUF:
        v = m[f'hance_crops5_sum_{r}km'].to_numpy(float) / (np.pi * r * r); v = np.where(np.isnan(v), np.nanmean(v), v)
        xs.append((v - v.mean()) / v.std())
    est, S = [], []
    for x in xs:
        xr = M(x); b = (xr @ y) / (xr @ xr); est.append(b); S.append(xr * (y - b * xr) / (xr @ xr))
    lat, lon = m.latitude.to_numpy(float), m.longitude.to_numpy(float)
    groups = {'published clusters': m['loc.id'].astype(str).to_numpy(), 'country': m.country_iso3c.astype(str).to_numpy()}
    labels = ['polygon'] + [f'{r} km buffer' for r in BUF]; pub = 0

for deg in (1, 2, 4):
    groups[f'{deg} degree cells'] = np.floor(lat / deg) * 1000 + np.floor(lon / deg)
est = np.array(est); S = np.column_stack(S); res = dict(n=n, cells=labels, est=[float(e) for e in est], groupings={})
for name in ['published clusters', '1 degree cells', '2 degree cells', '4 degree cells', 'country']:
    gi = pd.factorize(groups[name])[0]; G = gi.max() + 1
    infl = np.zeros((G, S.shape[1])); np.add.at(infl, gi, S)
    infl *= np.sqrt(G / (G - 1) * (n - 1) / (n - k))
    t = est / np.sqrt((infl ** 2).sum(0)); crit, _ = diag.supt_multiplier(infl, 9999, rng)
    res['groupings'][name] = dict(groups=int(G), t_published_cell=float(t[pub]), supt_crit=float(crit),
                                  pointwise=int((np.abs(t) > 1.96).sum()), beyond_band=int((np.abs(t) > crit).sum()),
                                  t=[float(v) for v in t])
    print(name, {a: b for a, b in res['groupings'][name].items() if a != 't'}, flush=True)
json.dump(res, open(f'{out}/{which}_blocks.json', 'w'), indent=1)
