"""Unfried and Kis-Katos (JPR 2023): three further checks on the rebuilt exposure.

Usage: python3 checks_unfried.py <final_dataset.dta> <ged171.csv> <output dir> [displacement draws]

All three use exposure rebuilt from UCDP GED 17.1 (see rerand_unfried.py), with both the
high-intensity count (years with >= 1,000 deaths within the radius) and the moderate-year control
(years with 1 to 999 deaths) rebuilt for every cell, so that cells differ only in radius and ages.

1. Radius-by-age-window grid. Radii 25, 50, 100, 200 km; age windows in utero to 12 (published),
   0 to 12, in utero to 5, 0 to 5, 6 to 12, in utero to 8. Uniform (sup-t) band over the 24 cells.
2. Spatial-block band. The same band with scores summed over DHS regions (published), 2 and 4
   degree cells, and countries.
3. DHS displacement. Regression calibration in the spirit of Warren et al. (2016): the indicator for
   a high-intensity (moderate) location-year is replaced by its average over candidate true
   positions, drawn from the DHS displacement rule around the published position (all clusters in
   the archive are coded rural: 0 to 5 km, 1 in 100 up to 10 km, uniform direction). Displacement is
   not restricted to the administrative unit, which the DHS procedure does.
"""
import sys, json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import diag

dta, gedcsv, out = sys.argv[1:4]
K = int(sys.argv[4]) if len(sys.argv) > 4 else 40
rng = np.random.default_rng(20261222)
EARTH, Y0, T = 6371.0, 1989, 30
RADII = [25, 50, 100, 200]
WIN = {'utero-12': (-1, 12), '0-12': (0, 12), 'utero-5': (-1, 5), '0-5': (0, 5), '6-12': (6, 12), 'utero-8': (-1, 8)}
cols = ['i_educyears', 'drought', 'flood', 'weight', 'location', 'country_cohort', 'age_sex', 'hh', 'region', 'country',
        'lat_s', 'lon_s', 'i_birthyear', 'death_lim1000_50', 'death_lim0_50']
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
    """Weighted OLS on demeaned data; coefficient on the first column and its observation scores."""
    XtW = X.T * w
    XX = XtW @ X
    b = np.linalg.solve(XX, XtW @ y)
    e = y - X @ b
    return b[0], (X * (w * e)[:, None]) @ np.linalg.inv(XX)[:, 0]


loc_codes, loc_first = np.unique(df.location.to_numpy(), return_index=True)
lidx = np.searchsorted(loc_codes, df.location.to_numpy())
L = len(loc_codes)
lat, lon = df.lat_s.to_numpy(float)[loc_first], df.lon_s.to_numpy(float)[loc_first]
by = df.i_birthyear.to_numpy(int)
groups = {'region': pd.factorize(df.region)[0], 'country': pd.factorize(df.country)[0]}
for deg in (2, 4):
    groups[f'cell_{deg}deg'] = pd.factorize(pd.Series(np.floor(lat / deg) * 1000 + np.floor(lon / deg))[lidx].to_numpy())[0]


def clustered(s, g):
    sg = np.bincount(g, weights=s); G = len(sg)
    return sg * np.sqrt(G / (G - 1) * (n - 1) / (n - 4))


def xyz(la, lo):
    la, lo = np.radians(la), np.radians(lo)
    return np.column_stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])


g = pd.read_csv(gedcsv, usecols=['year', 'latitude', 'longitude', 'region', 'best', 'where_prec'], low_memory=False)
g = g[(g.region == 'Africa') & g.year.between(Y0, Y0 + T - 1) & (g.where_prec <= 3) & (g.best > 0)].reset_index(drop=True)
etree = cKDTree(xyz(g.latitude.to_numpy(float), g.longitude.to_numpy(float)))
eyr, edeath = g.year.to_numpy(int) - Y0, g.best.to_numpy(float)


def deaths(la, lo, radius):
    """Deaths within radius by position and year (len(la) x T)."""
    m = etree.sparse_distance_matrix(cKDTree(xyz(la, lo)), 2 * np.sin(radius / EARTH / 2), output_type='ndarray')
    return np.bincount(m['j'] * T + eyr[m['i']], weights=edeath[m['i']], minlength=len(la) * T).reshape(len(la), T)


def person(H, a0, a1):
    idx = np.column_stack([by + a - Y0 for a in range(a0, a1 + 1)])
    assert idx.min() >= 0 and idx.max() < T
    return H[lidx[:, None], idx].sum(1)


def move(la, lo, dist_km, bearing):
    la, lo, d = np.radians(la), np.radians(lo), dist_km / EARTH
    la2 = np.arcsin(np.sin(la) * np.cos(d) + np.cos(la) * np.sin(d) * np.cos(bearing))
    lo2 = lo + np.arctan2(np.sin(bearing) * np.sin(d) * np.cos(la), np.cos(d) - np.sin(la) * np.sin(la2))
    return np.degrees(la2), np.degrees(lo2)


yt = within(df.i_educyears.to_numpy(float))
d_t, f_t = within(df.drought.to_numpy(float)), within(df.flood.to_numpy(float))
sev = df.death_lim1000_50.to_numpy(float); low = df.death_lim0_50.to_numpy(float) - sev
b, s = fit(np.column_stack([within(sev), within(low), d_t, f_t]), yt)
res = dict(n=n, locations=int(L), n_groups={k: int(v.max() + 1) for k, v in groups.items()},
           archive=dict(coef=float(b), t={k: float(b / np.sqrt((clustered(s, v) ** 2).sum())) for k, v in groups.items()}))
print(res, flush=True)

# 1 and 2: grid and bands
rows, S = [], []
Hs = {}
for r in RADII:
    D = deaths(lat, lon, r)
    Hs[r] = ((D >= 1000).astype(float), ((D > 0) & (D < 1000)).astype(float))
    for name, (a0, a1) in WIN.items():
        x, m = person(Hs[r][0], a0, a1), person(Hs[r][1], a0, a1)
        if r == 50 and name == 'utero-12':
            res['rebuilt_equal_share'] = dict(high=float((x == sev).mean()), moderate=float((m == low).mean()))
        b, s = fit(np.column_stack([within(x), within(m), d_t, f_t]), yt)
        S.append(s)
        rows.append(dict(radius=r, window=name, mean_exposure=float(x.mean()), est=float(b),
                         **{f't_{k}': float(b / np.sqrt((clustered(s, v) ** 2).sum())) for k, v in groups.items()}))
        print(rows[-1], flush=True)
tab = pd.DataFrame(rows)
tab.to_csv(f'{out}/unfried_window_grid.csv', index=False)
S = np.column_stack(S)
pub = int(np.flatnonzero((tab.radius == 50) & (tab.window == 'utero-12'))[0])
res['grid'] = {}
for k, v in groups.items():
    infl = np.column_stack([clustered(S[:, j], v) for j in range(S.shape[1])])
    t = tab[f't_{k}'].to_numpy()
    out_k = dict(t_published_cell=float(t[pub]), pointwise=int((np.abs(t) > 1.96).sum()), cells=len(t))
    for label, sel in (('all_24', np.ones(len(t), bool)), ('radii_only', (tab.window == 'utero-12').to_numpy()),
                       ('windows_only', (tab.radius == 50).to_numpy())):
        crit, _ = diag.supt_multiplier(infl[:, sel], 9999, rng)
        out_k[label] = dict(crit=float(crit), cells=int(sel.sum()), beyond_band=int((np.abs(t[sel]) > crit).sum()),
                            published_cell_beyond_band=bool(abs(t[pub]) > crit))
    res['grid'][k] = out_k
    print(k, out_k, flush=True)

# 3: displacement
res['displacement'] = {}
for r in (25, 50):
    EH = np.zeros((L, T)); EM = np.zeros((L, T))
    for _ in range(K):
        far = rng.random(L) < 0.01
        la, lo = move(lat, lon, rng.uniform(0, 1, L) * np.where(far, 10.0, 5.0), rng.uniform(0, 2 * np.pi, L))
        D = deaths(la, lo, r)
        EH += D >= 1000; EM += (D > 0) & (D < 1000)
    EH /= K; EM /= K
    x0, m0 = person(Hs[r][0], -1, 12), person(Hs[r][1], -1, 12)
    x1, m1 = person(EH, -1, 12), person(EM, -1, 12)
    b0, s0 = fit(np.column_stack([within(x0), within(m0), d_t, f_t]), yt)
    b1, s1 = fit(np.column_stack([within(x1), within(m1), d_t, f_t]), yt)
    reg = groups['region']
    res['displacement'][str(r)] = dict(
        draws=K, coef_naive=float(b0), t_naive=float(b0 / np.sqrt((clustered(s0, reg) ** 2).sum())),
        coef_calibrated=float(b1), t_calibrated=float(b1 / np.sqrt((clustered(s1, reg) ** 2).sum())),
        corr_naive_calibrated=float(np.corrcoef(x0, x1)[0, 1]),
        share_location_years_changed=float((np.abs(EH - Hs[r][0]) > 0).mean()),
        share_persons_changed=float((np.abs(x1 - x0) > 1e-9).mean()))
    print(r, res['displacement'][str(r)], flush=True)
json.dump(res, open(f'{out}/unfried_checks.json', 'w'), indent=1)
