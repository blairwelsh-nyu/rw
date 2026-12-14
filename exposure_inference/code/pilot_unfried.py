"""Unfried and Kis-Katos (JPR 2023): reproduce Tables 2-3 and run Diagnostics A and B.

Usage: python3 pilot_unfried.py <path to final_dataset.dta> <output dir>
The data file (which contains DHS cluster coordinates) is read by path and never copied.
Headline: Table 3 column 4, high-intensity conflict years (>= 1,000 deaths within 50 km in a year),
household, country-cohort and age-sex fixed effects, DHS weights, clustered by region.
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import diag, spatial

dta, out = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(20261214)
RADII = [25, 50, 100, 200]
THR = [20, 50, 100, 200, 500, 1000, 2000, 5000]
REPS = 500
ages = [f'death_50_{k}' for k in range(13)]
cols = (['i_educyears', 'drought', 'flood', 'weight', 'location', 'country_cohort', 'age_sex', 'hh', 'region',
         'lat_s', 'lon_s', 'i_birthyear', 'country', 'death_50_utero'] + ages
        + [f'death_lim{t}_{r}' for t in THR + [0] for r in RADII])
df = pd.read_stata(dta, columns=cols, convert_categoricals=False)

# singletons in the household fixed effect are dropped, as reghdfe does
while True:
    keep = np.ones(len(df), bool)
    for fe in ('hh', 'country_cohort', 'age_sex'):
        keep &= df.groupby(fe)[fe].transform('size').to_numpy() > 1
    if keep.all():
        break
    df = df[keep]
df = df.reset_index(drop=True)
n = len(df)
w = df.weight.to_numpy(float)
fes = [pd.factorize(df[fe])[0] for fe in ('hh', 'country_cohort', 'age_sex')]
fw = [np.bincount(f, weights=w) for f in fes]
reg = pd.factorize(df.region)[0]
Greg = reg.max() + 1
print('N', n, 'regions', Greg, flush=True)


def within(M, tol=1e-7, maxit=200):
    """Weighted within transformation for the three fixed effects (alternating projections).

    Stops when the largest group-mean adjustment in a sweep is below tol times the column scale.
    """
    M = np.array(M, float, copy=True)
    M = M[:, None] if M.ndim == 1 else M
    for j in range(M.shape[1]):
        x = M[:, j]
        scale = x.std() + 1e-12
        for _ in range(maxit):
            delta = 0.0
            for f, sw in zip(fes, fw):
                m = np.bincount(f, weights=w * x) / sw
                delta = max(delta, np.abs(m).max())
                x -= m[f]
            if delta < tol * scale:
                break
        within.iters = _ + 1
    return M


def fit(X, y, coef=0):
    """Weighted OLS on within-transformed data; region-clustered se (CR1). Returns est, se, unit scores."""
    XtW = X.T * w
    XX = XtW @ X
    b = np.linalg.solve(XX, XtW @ y)
    e = y - X @ b
    s = (X * (w * e)[:, None]) @ np.linalg.inv(XX)[:, coef]        # obs-level influence for the coefficient
    sg = np.bincount(reg, weights=s, minlength=Greg)
    k = X.shape[1]
    adj = Greg / (Greg - 1) * (n - 1) / (n - k)
    return b[coef], np.sqrt(adj * (sg ** 2).sum()), s, e


import time; _t = time.time()
yt = within(df.i_educyears.to_numpy(float))[:, 0]
print('within y: iterations', within.iters, 'seconds %.1f' % (time.time() - _t), flush=True)
Wt = within(df[['drought', 'flood']].to_numpy(float))
cells, infl, rows = [], [], []
for r in RADII:
    tot = df[f'death_lim0_{r}'].to_numpy(float)
    for t in THR:
        sev = df[f'death_lim{t}_{r}'].to_numpy(float)
        Xt = np.column_stack([within(np.column_stack([sev, tot - sev])), Wt])
        est, se, s, e = fit(Xt, yt)
        cells.append((r, t)); infl.append(np.bincount(reg, weights=s, minlength=Greg))
        rows.append(dict(radius=r, threshold=t, coef=est, se=se, t=est / se, mean_exposure=float(sev.mean())))
        if (r, t) == (50, 1000):
            s_pub, e_pub, se_pub, est_pub = s, e, se, est
            Xt_pub = Xt
            est_low, se_low, _, _ = fit(Xt, yt, coef=1)
tab = pd.DataFrame(rows)
print('REPRODUCTION Table 3 col 4: high-intensity %.4f (%.4f) t %.2f; moderate %.4f (%.4f)'
      % (est_pub, se_pub, est_pub / se_pub, est_low, se_low))
infl = np.column_stack(infl)
is_r = np.array([t == 1000 for r, t in cells])
c_rad, _ = diag.supt_multiplier(infl[:, is_r], 9999, rng)
c_all, _ = diag.supt_multiplier(infl, 9999, rng)
tab['lo_point'] = tab.coef - 1.96 * tab.se; tab['hi_point'] = tab.coef + 1.96 * tab.se
tab['lo_unif_all'] = tab.coef - c_all * tab.se; tab['hi_unif_all'] = tab.coef + c_all * tab.se
tab['lo_unif_radius'] = np.where(tab.threshold == 1000, tab.coef - c_rad * tab.se, np.nan)
tab['hi_unif_radius'] = np.where(tab.threshold == 1000, tab.coef + c_rad * tab.se, np.nan)
tab.to_csv(f'{out}/unfried_A_grid.csv', index=False)
rr = tab[tab.threshold == 1000]
sign = np.sign(est_pub)
A = dict(n=n, regions=int(Greg), coef=float(est_pub), se=float(se_pub), t=float(est_pub / se_pub),
         pointwise_ci=[float(est_pub - 1.96 * se_pub), float(est_pub + 1.96 * se_pub)],
         crit_radius_grid=float(c_rad), crit_radius_by_threshold_grid=float(c_all),
         uniform_ci_radius_grid=[float(est_pub - c_rad * se_pub), float(est_pub + c_rad * se_pub)],
         uniform_ci_full_grid=[float(est_pub - c_all * se_pub), float(est_pub + c_all * se_pub)],
         radius_grid_same_sign=float((np.sign(rr.coef) == sign).mean()),
         radius_grid_excl_zero_pointwise=float((rr.t.abs() > 1.96).mean()),
         radius_grid_excl_zero_uniform=float((rr.t.abs() > c_rad).mean()),
         full_grid_cells=len(tab), full_grid_same_sign=float((np.sign(tab.coef) == sign).mean()),
         full_grid_excl_zero_pointwise=float((tab.t.abs() > 1.96).mean()),
         full_grid_excl_zero_uniform=float((tab.t.abs() > c_all).mean()))
print(json.dumps(A, indent=1))
print(tab[['radius', 'threshold', 'coef', 'se', 't', 'mean_exposure']].round(4).to_string(index=False))

# ---------------- Diagnostic B ----------------
loc_codes, loc_first = np.unique(df.location.to_numpy(), return_index=True)
lidx = np.searchsorted(loc_codes, df.location.to_numpy())
L = len(loc_codes)
lat, lon = df.lat_s.to_numpy(float)[loc_first], df.lon_s.to_numpy(float)[loc_first]
ctry = df.country.to_numpy()[loc_first]
nL = np.bincount(lidx).astype(float)

rbar = np.bincount(lidx, weights=w * e_pub) / np.bincount(lidx, weights=w)
nb = spatial.knn_weights(lat, lon, 5)
mI, mz, mp = spatial.moran(rbar, nb, rng)
print('Moran residuals: I %.4f z %.2f p %.4f' % (mI, mz, mp))
sl = np.bincount(lidx, weights=s_pub, minlength=L)
alt = {'region cluster (published)': (se_pub, int(Greg))}
for bw in (100, 500):
    alt[f'Conley {bw} km'] = (spatial.conley_se(sl, lat, lon, bw), None)
for sdeg in (1, 2):
    alt[f'{sdeg}-degree cells'] = spatial.grouped_se(sl, np.floor(lat / sdeg).astype(int) * 1000 + np.floor(lon / sdeg).astype(int))
alt['country'] = spatial.grouped_se(sl, ctry)
for k_, (s_, g_) in alt.items():
    print('  se %-28s %.5f t %.3f groups %s' % (k_, s_, est_pub / s_, g_))

# location-year indicator of a high-intensity year, rebuilt from the age-specific death counts
Y0 = 1989
by = df.i_birthyear.to_numpy(int)
T = 2018 - Y0 + 1
S = np.full((L, T), np.nan)
S[lidx, by - 1 - Y0] = df.death_50_utero.to_numpy(float) >= 1000
for k in range(13):
    S[lidx, by + k - Y0] = df[f'death_50_{k}'].to_numpy(float) >= 1000
obs = ~np.isnan(S)
age_cols = np.column_stack([by + a - Y0 for a in range(-1, 13)])       # n x 14 year indices
rebuilt = np.nan_to_num(S)[lidx[:, None], age_cols].sum(1)
print('rebuilt exposure equals published variable: %.4f' % (rebuilt == df.death_lim1000_50.to_numpy()).mean())
cnt = {c: int(np.nansum(S[ctry == c])) for c in np.unique(ctry)}
print('location-years observed %d, high-intensity %d, countries with any %d'
      % (obs.sum(), int(np.nansum(S)), sum(v > 0 for v in cnt.values())))

pairs = spatial.pair_bins(lat, lon, ctry, bins=[0, 25, 50, 100, 200, 400])
pairs = [(i[:: max(1, len(i) // 150000)], j[:: max(1, len(j) // 150000)]) for i, j in pairs]


def summarise(P):
    """Spatial correlogram (same year, within country) and lag-1 temporal correlation of an L x T indicator."""
    m = np.where(obs, P, np.nan)
    cm = np.zeros(L)
    for c in np.unique(ctry):
        cm[ctry == c] = np.nanmean(m[ctry == c])
    x = m - cm[:, None]
    v = np.nanmean(x * x)
    sp = [np.nanmean(x[i] * x[j]) / v for i, j in pairs]
    return np.array(sp + [np.nanmean(x[:, 1:] * x[:, :-1]) / v])


def simulate(F, phi):
    z = np.empty((L, T))
    z[:, 0] = spatial.draw_field(F, L, rng)
    for t in range(1, T):
        z[:, t] = phi * z[:, t - 1] + np.sqrt(1 - phi ** 2) * spatial.draw_field(F, L, rng)
    P = np.zeros((L, T))
    for c, k in cnt.items():
        if k == 0:
            continue
        rws = np.flatnonzero(ctry == c)
        sub = np.where(obs[rws], z[rws], -np.inf)
        thr = np.partition(sub.ravel(), -k)[-k]
        P[rws] = sub >= thr
    return P


target = summarise(np.nan_to_num(S))
best = None
for rho in (50, 100, 200, 400, 800):
    for tau in (0.0, 0.2):
        F = spatial.field_factors(lat, lon, ctry, rho, tau)
        for phi in (0.5, 0.8, 0.95):
            fitted = np.mean([summarise(simulate(F, phi)) for _ in range(3)], axis=0)
            loss = float(((fitted - target) ** 2).sum())
            if best is None or loss < best['loss']:
                best = dict(rho=rho, tau=tau, phi=phi, loss=loss, fitted=fitted)
print('calibration target (5 distance bins, then lag-1 year):', target.round(3))
print('calibrated: range %s km, nugget %.1f, AR(1) %.2f; fitted' % (best['rho'], best['tau'], best['phi']), best['fitted'].round(3))

F = spatial.field_factors(lat, lon, ctry, best['rho'], best['tau'])
low_t, d_t, f_t = Xt_pub[:, 1], Xt_pub[:, 2], Xt_pub[:, 3]
tt = np.empty(REPS); bb = np.empty(REPS)
for r_ in range(REPS):
    P = simulate(F, best['phi'])
    pe = P[lidx[:, None], age_cols].sum(1)
    Xp = np.column_stack([within(pe)[:, 0], low_t, d_t, f_t])
    b_, se_, _, _ = fit(Xp, yt)
    bb[r_], tt[r_] = b_, b_ / se_
t_pub = est_pub / se_pub
B = dict(moran_resid_I=float(mI), moran_resid_z=float(mz), moran_resid_p=float(mp),
         alt_se={k_: float(v[0]) for k_, v in alt.items()}, alt_t={k_: float(est_pub / v[0]) for k_, v in alt.items()},
         calibrated=dict(range_km=best['rho'], nugget=best['tau'], ar1=best['phi'],
                         target=target.tolist(), fitted=best['fitted'].tolist()),
         placebo_reps=REPS, placebo_share_abs_t_ge_published=float((np.abs(tt) >= abs(t_pub)).mean()),
         placebo_reject_rate_5pct=float((np.abs(tt) > 1.96).mean()),
         placebo_t_sd=float(tt.std(ddof=1)), placebo_abs_t_q95=float(np.quantile(np.abs(tt), 0.95)))
print(json.dumps(B, indent=1))
json.dump(dict(A=A, B=B), open(f'{out}/unfried_summary.json', 'w'), indent=1)
pd.DataFrame({'placebo_coef': bb, 'placebo_t': tt}).to_csv(f'{out}/unfried_B_placebo.csv', index=False)
