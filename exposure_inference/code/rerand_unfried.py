"""Unfried and Kis-Katos (JPR 2023): event re-randomisation placebo.

Usage: python3 rerand_unfried.py <final_dataset.dta> <ged171.csv> <output dir> <variant> [reps]
variant: common  = all events moved by one vector (100 to 400 km, random bearing)
         country = each country's events moved by its own such vector
Event dates and death counts are kept. Each draw rebuilds deaths within 50 km by location-year,
recodes high-intensity years (>= 1,000 deaths), sums them over each child's ages and refits the
published regression (Table 3 column 4). The real "moderate conflict years" control is kept.
UCDP GED 17.1, Africa, events located at least to second-order administrative division
(where_prec <= 3), best estimate: the version and filter that best match the archive's counts.
"""
import sys, json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

dta, gedcsv, out, variant = sys.argv[1:5]
REPS = int(sys.argv[5]) if len(sys.argv) > 5 else 500
rng = np.random.default_rng({'common': 1, 'country': 2}[variant] + 20261215)
EARTH, Y0, T = 6371.0, 1989, 30
ages = [f'death_50_{k}' for k in range(13)]
cols = ['i_educyears', 'drought', 'flood', 'weight', 'location', 'country_cohort', 'age_sex', 'hh', 'region',
        'lat_s', 'lon_s', 'i_birthyear', 'death_50_utero', 'death_lim1000_50', 'death_lim0_50'] + ages
df = pd.read_stata(dta, columns=cols, convert_categoricals=False)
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


def within(x, tol=1e-7, maxit=200):
    x = np.array(x, float, copy=True)
    scale = x.std() + 1e-12
    for _ in range(maxit):
        delta = 0.0
        for f, sw in zip(fes, fw):
            m = np.bincount(f, weights=w * x) / sw
            delta = max(delta, np.abs(m).max())
            x -= m[f]
        if delta < tol * scale:
            break
    return x


def fit(X, y):
    XtW = X.T * w
    XX = XtW @ X
    b = np.linalg.solve(XX, XtW @ y)
    e = y - X @ b
    s = (X * (w * e)[:, None]) @ np.linalg.inv(XX)[:, 0]
    sg = np.bincount(reg, weights=s, minlength=Greg)
    adj = Greg / (Greg - 1) * (n - 1) / (n - X.shape[1])
    return b[0], b[0] / np.sqrt(adj * (sg ** 2).sum())


yt = within(df.i_educyears.to_numpy(float))
sev = df.death_lim1000_50.to_numpy(float)
low_t = within(df.death_lim0_50.to_numpy(float) - sev)
d_t, f_t = within(df.drought.to_numpy(float)), within(df.flood.to_numpy(float))
b_pub, t_pub = fit(np.column_stack([within(sev), low_t, d_t, f_t]), yt)
print('published exposure: coef %.4f t %.3f N %d' % (b_pub, t_pub, n), flush=True)

loc_codes, loc_first = np.unique(df.location.to_numpy(), return_index=True)
lidx = np.searchsorted(loc_codes, df.location.to_numpy())
L = len(loc_codes)
lat, lon = df.lat_s.to_numpy(float)[loc_first], df.lon_s.to_numpy(float)[loc_first]
by = df.i_birthyear.to_numpy(int)
age_cols = np.column_stack([by + a - Y0 for a in range(-1, 13)])


def xyz(la, lo):
    la, lo = np.radians(la), np.radians(lo)
    return np.column_stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])


tree = cKDTree(xyz(lat, lon))
CH = 2 * np.sin(50 / EARTH / 2)
g = pd.read_csv(gedcsv, usecols=['year', 'latitude', 'longitude', 'country', 'region', 'best', 'where_prec'], low_memory=False)
g = g[(g.region == 'Africa') & g.year.between(Y0, Y0 + T - 1) & (g.where_prec <= 3) & (g.best > 0)].reset_index(drop=True)
ela, elo = g.latitude.to_numpy(float), g.longitude.to_numpy(float)
eyr, edeath = g.year.to_numpy(int) - Y0, g.best.to_numpy(float)
ectry = pd.factorize(g.country)[0]


def exposure(la, lo):
    """Individual-level count of high-intensity years from event positions; also the number of such location-years."""
    m = cKDTree(xyz(la, lo)).sparse_distance_matrix(tree, CH, output_type='ndarray')
    D = np.bincount(m['j'] * T + eyr[m['i']], weights=edeath[m['i']], minlength=L * T).reshape(L, T)
    H = (D >= 1000).astype(float)
    return H[lidx[:, None], age_cols].sum(1), H


def move(la, lo, dist_km, bearing):
    la, lo, d = np.radians(la), np.radians(lo), dist_km / EARTH
    la2 = np.arcsin(np.sin(la) * np.cos(d) + np.cos(la) * np.sin(d) * np.cos(bearing))
    lo2 = lo + np.arctan2(np.sin(bearing) * np.sin(d) * np.cos(la), np.cos(d) - np.sin(la) * np.sin(la2))
    return np.degrees(la2), np.degrees(lo2)


x0, H0 = exposure(ela, elo)
agree = float((x0 == sev).mean())
b_reb, t_reb = fit(np.column_stack([within(x0), low_t, d_t, f_t]), yt)
print('rebuilt from GED: individual exposure equal to published %.4f, corr %.4f; coef %.4f t %.3f; events %d'
      % (agree, np.corrcoef(x0, sev)[0, 1], b_reb, t_reb, len(g)), flush=True)

tt = np.empty(REPS); bb = np.empty(REPS); mean_x = np.empty(REPS); corr = np.empty(REPS)
nc = ectry.max() + 1
for r in range(REPS):
    if variant == 'common':
        la, lo = move(ela, elo, rng.uniform(100, 400), rng.uniform(0, 2 * np.pi))
    else:
        dist, bear = rng.uniform(100, 400, nc)[ectry], rng.uniform(0, 2 * np.pi, nc)[ectry]
        la, lo = move(ela, elo, dist, bear)
    xp, _ = exposure(la, lo)
    mean_x[r] = xp.mean(); corr[r] = np.corrcoef(xp, x0)[0, 1] if xp.std() > 0 else np.nan
    if xp.std() == 0:
        bb[r] = tt[r] = np.nan
        continue
    bb[r], tt[r] = fit(np.column_stack([within(xp), low_t, d_t, f_t]), yt)
    if r % 50 == 0:
        print(r, flush=True)
ok = ~np.isnan(tt)
res = dict(variant=variant, reps=REPS, valid_draws=int(ok.sum()), coef_published=float(b_pub), t_published=float(t_pub),
           rebuilt_equal_share=agree, coef_rebuilt=float(b_reb), t_rebuilt=float(t_reb),
           share_abs_t_ge_published=float((np.abs(tt[ok]) >= abs(t_pub)).mean()),
           reject_rate_5pct=float((np.abs(tt[ok]) > 1.96).mean()),
           t_mean=float(tt[ok].mean()), t_sd=float(tt[ok].std(ddof=1)), abs_t_q95=float(np.quantile(np.abs(tt[ok]), .95)),
           mean_exposure_real=float(sev.mean()), mean_exposure_placebo=float(mean_x.mean()),
           mean_corr_with_real_exposure=float(np.nanmean(corr)))
print(json.dumps(res, indent=1))
json.dump(res, open(f'{out}/unfried_rerand_{variant}.json', 'w'), indent=1)
pd.DataFrame({'coef': bb, 't': tt, 'mean_exposure': mean_x}).to_csv(f'{out}/unfried_rerand_{variant}.csv', index=False)
