"""Brazys and Kotsadam (ISQ 2020): Diagnostic B, spatial noise placebo and spatial standard errors.

Usage: python3 pilot_brazys_B.py <path to ISQ_REPLICATION.dta> <output dir>
"""
import sys, re, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import diag, spatial

dta, out = sys.argv[1], sys.argv[2]
REPS = 1000
rng = np.random.default_rng(20261214)
it = pd.read_stata(dta, iterator=True)
cols = list(it.variable_labels())
cd = [c for c in cols if re.fullmatch(r'cd\d+', c)][:-1]   # last dummy of each set is collinear
yd = [c for c in cols if re.fullmatch(r'yd\d+', c)][:-1]
base = ['age', 'age2', 'female', 'urban']
df = pd.read_stata(dta, columns=['bribe_d', 'cluster', 'g_lat', 'g_lon', 'country', 'active_binary_50', 'inactive_50']
                   + base + cd + yd, convert_categoricals=False).dropna()
df = df.sort_values('cluster', kind='stable').reset_index(drop=True)
n = len(df)
C = np.column_stack([np.ones(n), df[cd + yd + base].to_numpy(float)])
k0 = C.shape[1]
y = df.bribe_d.to_numpy(float)
a_row, i_row = df.active_binary_50.to_numpy(float), df.inactive_50.to_numpy(float)
g = df.cluster.to_numpy()
starts = np.r_[0, np.flatnonzero(g[1:] != g[:-1]) + 1, n]
G = len(starts) - 1
loc = df.iloc[starts[:-1]]
lat, lon, country = loc.g_lat.to_numpy(float), loc.g_lon.to_numpy(float), loc.country.to_numpy()
ng = np.diff(starts).astype(float)

# published specification: fit and location-level influence values
W = np.column_stack([C, a_row, i_row, y])
CP = np.empty((G, k0 + 3, k0 + 3))
for j in range(G):
    Wg = W[starts[j]:starts[j + 1]]
    CP[j] = Wg.T @ Wg
contrast = np.r_[np.zeros(k0), 1.0, -1.0]
est, se, infl, b = diag.cluster_fit(CP, list(range(k0 + 2)), k0 + 2, n, contrast)
t_pub = est / se
print('published spec: diff %.6f se %.6f t %.3f' % (est, se, t_pub))

# residual Moran's I at location level
resid = y - np.column_stack([C, a_row, i_row]) @ b
rbar = np.add.reduceat(resid, starts[:-1]) / ng
nb = spatial.knn_weights(lat, lon, 5)
mI, mz, mp = spatial.moran(rbar, nb, rng)
print('Moran residuals (5 nearest neighbours): I %.4f z %.2f p %.4f' % (mI, mz, mp))

# alternative standard errors for the same estimate
raw = infl / np.sqrt(G / (G - 1) * (n - 1) / (n - (k0 + 2)))
alt = {'location cluster (published)': se}
for bw in (100, 500):
    alt[f'Conley {bw} km'] = spatial.conley_se(raw, lat, lon, bw)
cell = lambda s: np.floor(lat / s).astype(int) * 1000 + np.floor(lon / s).astype(int)
for s in (1, 2):
    alt[f'{s}-degree cells'], Gc = spatial.grouped_se(raw, cell(s))
    alt[f'{s}-degree cells'] = (alt[f'{s}-degree cells'], Gc)
alt['country'] = spatial.grouped_se(raw, country)
for k, v in alt.items():
    s_, G_ = v if isinstance(v, tuple) else (v, None)
    print('  se %-30s %.6f  t %.3f  groups %s' % (k, s_, est / s_, G_))

# location-level exposure (modal category across years at the location)
A = np.add.reduceat(a_row, starts[:-1]) / ng
I_ = np.add.reduceat(i_row, starts[:-1]) / ng
act = (A >= 0.5).astype(float)
ina = ((I_ >= 0.5) & (act == 0)).astype(float)
anyp = np.maximum(act, ina)
print('location shares: active %.3f inactive %.3f any %.3f; locations with within-location change %d'
      % (act.mean(), ina.mean(), anyp.mean(), int(((A > 0) & (A < 1)).sum())))


def demean(x, by):
    _, inv = np.unique(by, return_inverse=True)
    return x - (np.bincount(inv, weights=x) / np.bincount(inv))[inv]


# stage 1: near any project; stage 2: active among near
fit1 = spatial.fit_exp_nugget(demean(anyp, country), lat, lon, country)
near = anyp == 1
fit2 = spatial.fit_exp_nugget(demean(act[near], country[near]), lat[near], lon[near], country[near])
print('ML fit, near any project: range %s km, nugget share %.2f' % (fit1['rho'], fit1['tau']))
print('ML fit, active among near: range %s km, nugget share %.2f' % (fit2['rho'], fit2['tau']))
F1 = spatial.field_factors(lat, lon, country, fit1['rho'], fit1['tau'])
F2 = spatial.field_factors(lat, lon, country, fit2['rho'], fit2['tau'])


def top_within(z, by, counts, eligible=None):
    """Indicator for the top counts[b] values of z within each block b (among eligible units)."""
    outv = np.zeros(len(z))
    for bname, k in counts.items():
        ix = np.flatnonzero((by == bname) & (eligible if eligible is not None else True))
        if k > 0:
            outv[ix[np.argsort(-z[ix])[:k]]] = 1.0
    return outv


cnt_any = {c: int(anyp[country == c].sum()) for c in np.unique(country)}
cnt_act = {c: int(act[country == c].sum()) for c in np.unique(country)}

# fast refit with location-constant regressors
CC = CP[:, :k0, :k0]; Cy = CP[:, :k0, k0 + 2]
sC = np.add.reduceat(C, starts[:-1], axis=0); sy = np.add.reduceat(y, starts[:-1])
CCs, Cys = CC.sum(0), Cy.sum(0)


def refit(a, i):
    XX = np.empty((k0 + 2, k0 + 2)); XX[:k0, :k0] = CCs
    XX[:k0, k0] = XX[k0, :k0] = sC.T @ a; XX[:k0, k0 + 1] = XX[k0 + 1, :k0] = sC.T @ i
    XX[k0, k0] = ng @ (a * a); XX[k0 + 1, k0 + 1] = ng @ (i * i); XX[k0, k0 + 1] = XX[k0 + 1, k0] = ng @ (a * i)
    Xy = np.r_[Cys, a @ sy, i @ sy]
    bb = np.linalg.solve(XX, Xy)
    lin = a * bb[k0] + i * bb[k0 + 1]
    e1 = sy - sC @ bb[:k0] - ng * lin
    S = np.column_stack([Cy - CC @ bb[:k0] - sC * lin[:, None], a * e1, i * e1])
    adj = G / (G - 1) * (n - 1) / (n - (k0 + 2))
    inf = S @ np.linalg.solve(XX, contrast)
    d = bb[k0] - bb[k0 + 1]
    return d, d / np.sqrt(adj * (inf ** 2).sum())


# check: the location-level version of the real exposure should be close to the published fit
d0, t0 = refit(act, ina)
print('real exposure, location-level coding: diff %.6f t %.3f' % (d0, t0))

m_act, _, _ = spatial.moran(demean(act, country), nb)
m_any, _, _ = spatial.moran(demean(anyp, country), nb)


def run_placebo(F1, F2):
    tt = np.empty(REPS); dd = np.empty(REPS); mor = np.empty((REPS, 2))
    for r in range(REPS):
        z1 = spatial.draw_field(F1, G, rng); z2 = spatial.draw_field(F2, G, rng)
        p_any = top_within(z1, country, cnt_any)
        p_act = top_within(z2, country, cnt_act, eligible=p_any == 1)
        dd[r], tt[r] = refit(p_act, p_any - p_act)
        mor[r] = spatial.moran(demean(p_any, country), nb)[0], spatial.moran(demean(p_act, country), nb)[0]
    return dict(
        share_abs_t_ge_published=float((np.abs(tt) >= abs(t_pub)).mean()),
        share_abs_t_ge_location_coding=float((np.abs(tt) >= abs(t0)).mean()),
        reject_rate_5pct=float((np.abs(tt) > 1.96).mean()),
        t_sd=float(tt.std(ddof=1)), abs_t_q95=float(np.quantile(np.abs(tt), 0.95)),
        moran_any_placebo_mean=float(mor[:, 0].mean()), moran_active_placebo_mean=float(mor[:, 1].mean())), dd, tt


res_ml, dd, tt = run_placebo(F1, F2)
print('placebo, ML parameters:', res_ml)

# calibrated version: latent parameters chosen so the thresholded noise matches the exposure's correlogram
pairs = spatial.pair_bins(lat, lon, country)
dm = lambda x: demean(x, country)
tgt1 = spatial.correlogram(dm(anyp), pairs)
cal1 = spatial.calibrate_clipped(tgt1, lambda z: top_within(z, country, cnt_any), lat, lon, country, pairs, dm, rng)
ln, lo2, cn = lat[near], lon[near], country[near]
pairs2 = spatial.pair_bins(ln, lo2, cn)
dm2 = lambda x: demean(x, cn)
tgt2 = spatial.correlogram(dm2(act[near]), pairs2)
cal2 = spatial.calibrate_clipped(tgt2, lambda z: top_within(z, cn, cnt_act), ln, lo2, cn, pairs2, dm2, rng)
print('correlogram bins (km):', spatial.BINS)
print('near any: target', tgt1.round(3), 'fitted', cal1['fitted'].round(3), 'rho', cal1['rho'], 'tau', cal1['tau'])
print('active|near: target', tgt2.round(3), 'fitted', cal2['fitted'].round(3), 'rho', cal2['rho'], 'tau', cal2['tau'])
res_cal, dd2, tt2 = run_placebo(spatial.field_factors(lat, lon, country, cal1['rho'], cal1['tau']),
                                spatial.field_factors(lat, lon, country, cal2['rho'], cal2['tau']))
print('placebo, calibrated parameters:', res_cal)

summ = dict(
    diff=float(est), t_published=float(t_pub), t_location_coding=float(t0),
    moran_resid_I=float(mI), moran_resid_z=float(mz), moran_resid_p=float(mp),
    alt_se={k: (float(v[0]) if isinstance(v, tuple) else float(v)) for k, v in alt.items()},
    alt_t={k: float(est / (v[0] if isinstance(v, tuple) else v)) for k, v in alt.items()},
    fit_any=dict(range_km=fit1['rho'], nugget=fit1['tau']), fit_active=dict(range_km=fit2['rho'], nugget=fit2['tau']),
    placebo_reps=REPS, moran_exposure_any_real=float(m_any), moran_exposure_active_real=float(m_act),
    placebo_ml=res_ml,
    calibrated_any=dict(range_km=cal1['rho'], nugget=cal1['tau'], target=tgt1.tolist(), fitted=cal1['fitted'].tolist()),
    calibrated_active=dict(range_km=cal2['rho'], nugget=cal2['tau'], target=tgt2.tolist(), fitted=cal2['fitted'].tolist()),
    placebo_calibrated=res_cal,
)
json.dump(summ, open(f'{out}/brazys_B_summary.json', 'w'), indent=1)
pd.DataFrame({'ml_diff': dd, 'ml_t': tt, 'cal_diff': dd2, 'cal_t': tt2}).to_csv(f'{out}/brazys_B_placebo.csv', index=False)
print(json.dumps(summ, indent=1))
