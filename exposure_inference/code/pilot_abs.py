"""Acharya, Blackwell and Sen (JOP 2016): county-level Table 1 and Diagnostic B.

Usage: python3 pilot_abs.py <abs-jop-cces-white-countydata file> <output dir>
Specification (authors' script, cnty.res.full): share of whites identifying as Democrat on proportion
slave in 1860, 1860 covariates, latitude and longitude quadratics and state fixed effects; weighted by
county sample size; conventional lm standard errors.
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import diag, spatial

f, out = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(20261214)
REPS = 1000
ST = ["AL", "AR", "GA", "FL", "KY", "LA", "MS", "MO", "NC", "SC", "TN", "TX", "VA", "WV"]
d = pd.read_csv(f, sep=None, engine='python')
d = d[d['state.abb'].isin(ST)].copy()
res = {}
for dv, wt in (('dem', 'sample.size'), ('affirm', 'sample.size'), ('resent', 'sample.size.res')):
    v = ['pslave1860', 'coarea00', 'latitude', 'longitude', 'rugged', 'land.ineq1860', 'sfarmprop1860', 'totpop1860',
         'fvalpac1860', 'acimp1860', 'fbprop1860', 'rail1860', 'water1860', dv, wt, 'state.abb']
    s = d[v].replace([np.inf, -np.inf], np.nan).dropna()
    s = s[(s[wt] > 0) & (s.coarea00 > 0) & (s.totpop1860 > 0) & (s.fvalpac1860 > 0) & (s.acimp1860 > 0)]
    n = len(s)
    lat, lon = s.latitude.to_numpy(float), s.longitude.to_numpy(float)
    C = np.column_stack([np.ones(n), np.log(s.coarea00), lat, lat ** 2, lon, lon ** 2, s.rugged, s['land.ineq1860'],
                         s.sfarmprop1860, np.log(s.totpop1860), np.log(s.fvalpac1860), np.log(s.acimp1860),
                         s.fbprop1860, s.rail1860, s.water1860,
                         pd.get_dummies(s['state.abb'], drop_first=True).to_numpy(float)]).astype(float)
    x, y, w = s.pslave1860.to_numpy(float), s[dv].to_numpy(float), s[wt].to_numpy(float)
    sw = np.sqrt(w)

    def fit(xv):
        X = np.column_stack([xv, C]) * sw[:, None]
        yy = y * sw
        XtXi = np.linalg.inv(X.T @ X)
        b = XtXi @ X.T @ yy
        e = yy - X @ b
        k = X.shape[1]
        se = np.sqrt(e @ e / (n - k) * XtXi[0, 0])
        infl = (X * e[:, None]) @ XtXi[:, 0]
        return b[0], se, infl, e / sw

    b, se, infl, e = fit(x)
    t_pub = b / se
    nb = spatial.knn_weights(lat, lon, 5)
    mI, mz, mp = spatial.moran(e, nb, rng)
    alt = {'conventional (published)': se, 'heteroskedasticity-robust': float(np.sqrt(n / (n - C.shape[1] - 1) * (infl ** 2).sum()))}
    for bw in (100, 300, 500):
        alt[f'Conley {bw} km'] = spatial.conley_se(infl, lat, lon, bw)
    alt['state clusters'] = spatial.grouped_se(infl, s['state.abb'].to_numpy())[0]
    alt['2-degree cells'] = spatial.grouped_se(infl, np.floor(lat / 2).astype(int) * 1000 + np.floor(lon / 2).astype(int))[0]

    one = np.zeros(n, int)
    # variant 1 (brief): covariance fitted to the exposure itself; noise mapped to the exposure's distribution
    f1 = spatial.fit_exp_nugget(x - x.mean(), lat, lon, one)
    F1 = spatial.field_factors(lat, lon, one, f1['rho'], f1['tau'])
    xs = np.sort(x)
    # variant 2 (Conley-Kelly style): covariance fitted to the exposure net of the controls; noise added to the fit
    Cw = C * sw[:, None]
    xhat = C @ np.linalg.lstsq(Cw, x * sw, rcond=None)[0]
    r = x - xhat
    f2 = spatial.fit_exp_nugget(r, lat, lon, one)
    F2 = spatial.field_factors(lat, lon, one, f2['rho'], f2['tau'])
    t1 = np.empty(REPS); t2 = np.empty(REPS); m1 = np.empty(REPS)
    K300 = np.clip(1 - diag.dist_matrix_km(lat, lon) / 300.0, 0, None)
    hc = lambda bb, inf: bb / np.sqrt(n / (n - C.shape[1] - 1) * (inf ** 2).sum())
    cn = lambda bb, inf: bb / np.sqrt(inf @ K300 @ inf)
    t2_hc = np.empty(REPS); t2_cn = np.empty(REPS)
    t_hc, t_cn = hc(b, infl), cn(b, infl)
    for i in range(REPS):
        z = spatial.draw_field(F1, n, rng)
        p1 = xs[np.argsort(np.argsort(z))]
        b1, s1, _, _ = fit(p1); t1[i] = b1 / s1
        m1[i] = spatial.moran(p1, nb)[0]
        p2 = xhat + np.sqrt(f2['s2']) * spatial.draw_field(F2, n, rng)
        b2, s2, i2, _ = fit(p2); t2[i] = b2 / s2; t2_hc[i] = hc(b2, i2); t2_cn[i] = cn(b2, i2)
    res[dv] = dict(
        n=n, coef=float(b), se=float(se), t=float(t_pub),
        moran_resid_I=float(mI), moran_resid_z=float(mz), moran_resid_p=float(mp),
        alt_se={k: float(v) for k, v in alt.items()}, alt_t={k: float(b / v) for k, v in alt.items()},
        fit_raw=dict(range_km=f1['rho'], nugget=f1['tau']), fit_net_of_controls=dict(range_km=f2['rho'], nugget=f2['tau']),
        moran_exposure_real=float(spatial.moran(x, nb)[0]), moran_exposure_placebo_raw_mean=float(m1.mean()),
        placebo_raw=dict(share_abs_t_ge_published=float((np.abs(t1) >= abs(t_pub)).mean()),
                         reject_rate_5pct=float((np.abs(t1) > 1.96).mean()), abs_t_q95=float(np.quantile(np.abs(t1), .95))),
        placebo_net_of_controls_robust=dict(t=float(t_hc), share_abs_t_ge=float((np.abs(t2_hc) >= abs(t_hc)).mean()),
                                            reject_rate_5pct=float((np.abs(t2_hc) > 1.96).mean())),
        placebo_net_of_controls_conley300=dict(t=float(t_cn), share_abs_t_ge=float((np.abs(t2_cn) >= abs(t_cn)).mean()),
                                               reject_rate_5pct=float((np.abs(t2_cn) > 1.96).mean())),
        weight_share_top_5pct_counties=float(np.sort(w)[-max(1, n // 20):].sum() / w.sum()),
        placebo_net_of_controls=dict(share_abs_t_ge_published=float((np.abs(t2) >= abs(t_pub)).mean()),
                                     reject_rate_5pct=float((np.abs(t2) > 1.96).mean()), abs_t_q95=float(np.quantile(np.abs(t2), .95))))
    print(dv, {k: res[dv][k] for k in ('n', 'coef', 'se', 't', 'moran_resid_I', 'moran_resid_z', 'weight_share_top_5pct_counties', 'placebo_raw', 'placebo_net_of_controls', 'placebo_net_of_controls_robust', 'placebo_net_of_controls_conley300')}, flush=True)
json.dump(res, open(f'{out}/abs_summary.json', 'w'), indent=1)
