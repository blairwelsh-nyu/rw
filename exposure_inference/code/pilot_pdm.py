"""Pierskalla, De Juan and Montgomery (BJPS 2019): Table 1 Model 1 and Diagnostic B on a grid.

Usage: python3 pilot_pdm.py <grid_panel_replication.dta> <output dir>
Model 1: logit of station presence in a 50 km grid cell-year (German East Africa, 1890-1909) on the
one-year lag of the Battle Index and of the Territorial Control Value, controls and year dummies;
standard errors clustered by grid cell. Published: Battle Index 0.621 (0.170), Control Value 2.292
(0.590), N = 7,074.
Placebo: space-time Gaussian noise (exponential in space, AR(1) in years), mapped year by year to the
real exposure's distribution. Spatial parameters by maximum likelihood on the year-demeaned exposure,
pooling years; AR(1) from the exposure's lag-1 rank autocorrelation.

Cell positions. The archive maps only the alternative 40 km grid. Centroids of the 50 km cells are
recovered from the cell numbering (35 columns, numbered row by row from the north-west) with cell size
and origin chosen so that the cells fall inside the mapped colony and the 1909 station cells lie next
to the mapped 1909 stations. Check on the 1890 stations, not used in the fit: all 12 station cells lie
within 0.4 degrees of a mapped station cell. Positions are approximate (roughly a quarter of a cell).
"""
import sys, json, warnings
import numpy as np, pandas as pd
from scipy.stats import rankdata
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import spatial, diag

dta, out = sys.argv[1:3]
NCOL, CELL_DEG, LON0, LAT0 = 35, 0.44, 27.95, -1.10
rng = np.random.default_rng(20261215)
REPS = 1000
warnings.simplefilter('ignore')
d = pd.read_stata(dta, convert_categoricals=False)
d['lon'] = LON0 + CELL_DEG * ((d.pu_id.astype(int) - 1) % NCOL)
d['lat'] = LAT0 - CELL_DEG * ((d.pu_id.astype(int) - 1) // NCOL)
ctl = ['grid_area', 'cara_leng', 'road_length', 'disease_count', 'ethnic_askari_number', 'ethnic_number', 'pop_density',
       'elevmean', 'annual_precipitation', 'annual_mean_temp', 'dist_border', 'dist_coast', 'soil_quality',
       'price_cotton_l', 'rubber_suit', 'price_rubber_l']
res = {}
for xvar, other, label in (('battle_index_l', 'stratval_n_correct_l', 'battle_index'),
                           ('stratval_n_correct_l', 'battle_index_l', 'control_value')):
    s = d[['station_count_nomiss', 'pu_id', 'year', 'lat', 'lon', xvar, other] + ctl].dropna().reset_index(drop=True)
    n = len(s)
    yd = pd.get_dummies(s.year).astype(float)
    yd = yd.loc[:, [c for c in yd.columns if c != 1900]]
    C = np.column_stack([np.ones(n), s[ctl].to_numpy(float), s.soil_quality * s.price_cotton_l,
                         s.rubber_suit * s.price_rubber_l, yd.to_numpy(), s[other].to_numpy(float)])
    keepc = [0]
    for j in range(1, C.shape[1]):                     # drop collinear columns, as Stata does
        if np.linalg.matrix_rank(C[:, keepc + [j]]) > len(keepc):
            keepc.append(j)
    C = C[:, keepc]
    C[:, 1:] = (C[:, 1:] - C[:, 1:].mean(0)) / C[:, 1:].std(0)        # scaling for numerical stability only
    y, x = s.station_count_nomiss.to_numpy(float), s[xvar].to_numpy(float)
    cells, ci = np.unique(s.pu_id.to_numpy(), return_inverse=True)
    G = len(cells)
    first = np.array([np.flatnonzero(ci == k)[0] for k in range(G)])
    lat, lon = s.lat.to_numpy(float)[first], s.lon.to_numpy(float)[first]
    assert not np.isnan(lat).any()

    def logit(xv, b0=None, it=60):
        X = np.column_stack([xv, C])
        b = np.zeros(X.shape[1]) if b0 is None else b0.copy()
        for _ in range(it):
            p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
            H = (X * (p * (1 - p))[:, None]).T @ X
            step = np.linalg.solve(H + 1e-10 * np.eye(len(b)), X.T @ (y - p))
            b += step
            if np.abs(step).max() < 1e-8:
                break
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        Hi = np.linalg.inv((X * (p * (1 - p))[:, None]).T @ X)
        infl = (X * (y - p)[:, None]) @ Hi[:, 0]                       # observation influence on the coefficient
        return b, infl, y - p

    cse = lambda infl: np.sqrt(G / (G - 1) * (np.bincount(ci, weights=infl, minlength=G) ** 2).sum())   # Stata logit, cluster
    b, infl, e = logit(x)
    se = cse(infl); t_pub = b[0] / se
    print(label, 'N %d cells %d coef %.3f se %.3f t %.2f' % (n, G, b[0], se, t_pub), flush=True)
    ic = np.bincount(ci, weights=infl, minlength=G)
    nb = spatial.knn_weights(lat, lon, 8)
    mI, mz, mp = spatial.moran(np.bincount(ci, weights=e, minlength=G) / np.bincount(ci), nb, rng)
    alt = {'grid cell (published)': se}
    for bw in (100, 200, 400):
        alt[f'Conley {bw} km'] = spatial.conley_se(ic, lat, lon, bw)
    for sdeg in (1, 2):
        alt[f'{sdeg}-degree cells'] = spatial.grouped_se(ic, np.floor(lat / sdeg).astype(int) * 1000 + np.floor(lon / sdeg).astype(int))[0]

    # exposure as cell x year panel
    years = np.sort(s.year.unique()); ti = np.searchsorted(years, s.year.to_numpy()); T = len(years)
    Xp = np.full((G, T), np.nan); Xp[ci, ti] = x
    R = np.full((G, T), np.nan)
    for t in range(T):
        m = ~np.isnan(Xp[:, t]); R[m, t] = (rankdata(Xp[m, t]) - 0.5) / m.sum()
    ok = ~np.isnan(R[:, 1:]) & ~np.isnan(R[:, :-1])
    lag1 = float(np.corrcoef(R[:, 1:][ok], R[:, :-1][ok])[0, 1])
    stack = [(t, np.flatnonzero(~np.isnan(Xp[:, t]))) for t in range(T)]
    xs = np.concatenate([Xp[ix, t] - Xp[ix, t].mean() for t, ix in stack])
    fitp = spatial.fit_exp_nugget(xs / xs.std(), np.concatenate([lat[ix] for _, ix in stack]),
                                  np.concatenate([lon[ix] for _, ix in stack]),
                                  np.concatenate([np.full(len(ix), t) for t, ix in stack]),
                                  ranges=[25, 50, 75, 100, 150, 200, 300, 500, 800])
    F = spatial.field_factors(lat, lon, np.zeros(G, int), fitp['rho'], fitp['tau'])
    mor_real = float(np.mean([spatial.moran(Xp[:, t], nb)[0] for t in range(T) if not np.isnan(Xp[:, t]).any()]))
    print('  noise: range %s km, nugget %.2f, AR(1) %.3f' % (fitp['rho'], fitp['tau'], lag1), flush=True)
    tt = np.empty(REPS); mor = []; lagp = []
    for r in range(REPS):
        Z = np.empty((G, T)); Z[:, 0] = spatial.draw_field(F, G, rng)
        for t in range(1, T):
            Z[:, t] = lag1 * Z[:, t - 1] + np.sqrt(1 - lag1 ** 2) * spatial.draw_field(F, G, rng)
        P = np.full((G, T), np.nan)
        for t in range(T):
            m = ~np.isnan(Xp[:, t])
            P[m, t] = np.sort(Xp[m, t])[np.argsort(np.argsort(Z[m, t]))]
        bp, ip, _ = logit(P[ci, ti], b0=np.r_[0.0, b[1:]])
        tt[r] = bp[0] / cse(ip)
        if r < 100:
            mor.append(np.mean([spatial.moran(P[:, t], nb)[0] for t in range(T) if not np.isnan(P[:, t]).any()]))
            lagp.append(np.corrcoef(P[:, 1:][ok], P[:, :-1][ok])[0, 1])
    res[label] = dict(n=n, cells=int(G), coef=float(b[0]), se=float(se), t=float(t_pub),
                      moran_resid_I=float(mI), moran_resid_z=float(mz),
                      alt_se={k: float(v) for k, v in alt.items()}, alt_t={k: float(b[0] / v) for k, v in alt.items()},
                      noise=dict(range_km=fitp['rho'], nugget=fitp['tau'], ar1=lag1),
                      moran_exposure_real=mor_real, moran_exposure_placebo=float(np.mean(mor)),
                      lag1_corr_real=float(np.corrcoef(Xp[:, 1:][ok], Xp[:, :-1][ok])[0, 1]), lag1_corr_placebo=float(np.mean(lagp)),
                      placebo_reps=REPS, share_abs_t_ge_published=float((np.abs(tt) >= abs(t_pub)).mean()),
                      reject_rate_5pct=float((np.abs(tt) > 1.96).mean()), abs_t_q95=float(np.quantile(np.abs(tt), .95)),
                      t_sd=float(tt.std(ddof=1)))
    print(json.dumps(res[label], indent=1), flush=True)
    json.dump(res, open(f'{out}/pdm_summary.json', 'w'), indent=1)
