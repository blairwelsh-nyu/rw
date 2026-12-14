"""Brazys and Kotsadam (ISQ 2020): site re-randomisation placebo.

Usage: python3 rerand_brazys.py <ISQ_REPLICATION.dta> <FDI site csv> <output dir>

The archive's site file has project coordinates but no start dates. Start years are imputed from the
published exposure variables (the latest survey year at which a location within 50 km of the site is
still coded "inactive", plus one), and the rebuilt exposure is checked against the published one.
Placebo sites keep their imputed start years and are moved in two ways:
  relocate: agglomerations of sites (linked within 50 km) are moved rigidly so that their centroid falls
            on a randomly drawn survey location in the same country;
  shift:    all sites are moved by one common vector, 75 to 300 km long, in a random direction.
Each draw rebuilds the 50 km buffers and refits the published regression.
"""
import sys, re, json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import diag

dta, sites_csv, out = sys.argv[1:4]
REPS, R_KM, EARTH = 1000, 50.0, 6371.0
rng = np.random.default_rng(20261215)


def xyz(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.column_stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])


chord = lambda km: 2 * np.sin(km / EARTH / 2)

it = pd.read_stata(dta, iterator=True)
cols = list(it.variable_labels())
cd = [c for c in cols if re.fullmatch(r'cd\d+', c)][:-1]
yd = [c for c in cols if re.fullmatch(r'yd\d+', c)][:-1]
base = ['age', 'age2', 'female', 'urban']
df = pd.read_stata(dta, columns=['bribe_d', 'cluster', 'year', 'g_lat', 'g_lon', 'country', 'active_binary_50',
                                 'inactive_50'] + base + cd + yd, convert_categoricals=False).dropna()
df = df.sort_values(['cluster', 'year'], kind='stable').reset_index(drop=True)
n = len(df)
C = np.column_stack([np.ones(n), df[cd + yd + base].to_numpy(float)])
k0 = C.shape[1]
y = df.bribe_d.to_numpy(float)
a_row, i_row = df.active_binary_50.to_numpy(float), df.inactive_50.to_numpy(float)

# cells = location x survey year; clusters = locations
key = df.cluster.to_numpy() * 10000 + df.year.to_numpy().astype(int)
starts = np.r_[0, np.flatnonzero(key[1:] != key[:-1]) + 1]
M = len(starts)
cell = df.iloc[starts]
c_clu, c_year = cell.cluster.to_numpy(), cell.year.to_numpy().astype(int)
clu_ids, c2g = np.unique(c_clu, return_inverse=True)
G = len(clu_ids)
first = np.r_[0, np.flatnonzero(c_clu[1:] != c_clu[:-1]) + 1]
lat, lon, country = (cell.g_lat.to_numpy(float)[first], cell.g_lon.to_numpy(float)[first],
                     cell.country.to_numpy()[first])
ng = np.diff(np.r_[starts, n]).astype(float)
sC = np.add.reduceat(C, starts, axis=0); sy = np.add.reduceat(y, starts)
CCs = C.T @ C; Cys = C.T @ y
# per-cell C'C and C'y, needed for the cluster scores
CC = np.empty((M, k0, k0)); Cy = np.empty((M, k0))
ends = np.r_[starts[1:], n]
for j in range(M):
    Cg = C[starts[j]:ends[j]]
    CC[j] = Cg.T @ Cg; Cy[j] = Cg.T @ y[starts[j]:ends[j]]
contrast = np.r_[np.zeros(k0), 1.0, -1.0]
adj = G / (G - 1) * (n - 1) / (n - (k0 + 2))


def refit(a, i):
    """a, i: cell-level indicators. Returns active-minus-inactive difference and its location-clustered t."""
    XX = np.empty((k0 + 2, k0 + 2)); XX[:k0, :k0] = CCs
    XX[:k0, k0] = XX[k0, :k0] = sC.T @ a; XX[:k0, k0 + 1] = XX[k0 + 1, :k0] = sC.T @ i
    XX[k0, k0] = ng @ (a * a); XX[k0 + 1, k0 + 1] = ng @ (i * i); XX[k0, k0 + 1] = XX[k0 + 1, k0] = ng @ (a * i)
    bb = np.linalg.solve(XX, np.r_[Cys, a @ sy, i @ sy])
    lin = a * bb[k0] + i * bb[k0 + 1]
    e1 = sy - sC @ bb[:k0] - ng * lin
    S = np.column_stack([Cy - np.einsum('mjk,k->mj', CC, bb[:k0]) - sC * lin[:, None], a * e1, i * e1])
    inf = np.bincount(c2g, weights=S @ np.linalg.solve(XX, contrast), minlength=G)
    d = bb[k0] - bb[k0 + 1]
    return d, d / np.sqrt(adj * (inf ** 2).sum())


a_cell, i_cell = a_row[starts], i_row[starts]
assert (np.add.reduceat(a_row, starts) == a_cell * ng).all() and (np.add.reduceat(i_row, starts) == i_cell * ng).all()
d_pub, t_pub = refit(a_cell, i_cell)
print('published exposure: diff %.6f t %.3f (cells %d, locations %d, N %d)' % (d_pub, t_pub, M, G, n))

# ---- sites ----
s = pd.read_csv(sites_csv).dropna(subset=['latitude', 'longitude'])
slat, slon = s.latitude.to_numpy(float), s.longitude.to_numpy(float)
P = xyz(lat, lon); tree_c = cKDTree(P)


def exposure(site_xyz, start):
    """Cell-level active / inactive indicators from site positions and start years (50 km buffers)."""
    first_start = np.full(G, np.inf)
    hits = cKDTree(site_xyz).query_ball_tree(tree_c, chord(R_KM))
    for j, h in enumerate(hits):
        if h:
            np.minimum.at(first_start, h, start[j])
    near = np.isfinite(first_start) | (first_start == -np.inf)
    act = (first_start[c2g] <= c_year).astype(float)
    return act, near[c2g].astype(float) - act, near


S0 = xyz(slat, slon)
hits0 = cKDTree(S0).query_ball_tree(tree_c, chord(R_KM))
near_pub = np.bincount(c2g, weights=np.maximum(a_cell, i_cell), minlength=G) > 0
near_site = np.zeros(G, bool)
for h in hits0:
    near_site[h] = True
print('sites %d (distinct positions %d); locations near a site: from site file %d, from published variables %d, agree %.4f'
      % (len(s), len(np.unique(np.column_stack([slat, slon]), axis=0)), near_site.sum(), near_pub.sum(),
         (near_site == near_pub).mean()))

# imputed start years: a site cannot have started by year y if a location within 50 km is "inactive" at y
last_inactive = np.full(G, -np.inf)
np.maximum.at(last_inactive, c2g[i_cell == 1], c_year[i_cell == 1].astype(float))
start0 = np.array([max((last_inactive[h].max() if h else -np.inf), -np.inf) + 1 for h in hits0])
act0, ina0, _ = exposure(S0, start0)
print('rebuilt exposure with imputed start years: active agrees %.4f, inactive agrees %.4f of cells'
      % ((act0 == a_cell).mean(), (ina0 == i_cell).mean()))
d_reb, t_reb = refit(act0, ina0)
print('rebuilt exposure: diff %.6f t %.3f' % (d_reb, t_reb))
used = np.array([len(h) > 0 for h in hits0])
print('sites within 50 km of a survey location: %d; imputed as active throughout: %d'
      % (used.sum(), int((np.isinf(start0) & used).sum())))

# ---- agglomerations of sites (single linkage at 50 km) and their countries ----
S_u, st_u = S0[used], start0[used]
pairs = cKDTree(S_u).query_pairs(chord(R_KM), output_type='ndarray')
from scipy.sparse import coo_matrix
ncomp, lab = connected_components(coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(len(S_u),) * 2))
cen = np.vstack([S_u[lab == k].mean(0) for k in range(ncomp)]); cen /= np.linalg.norm(cen, axis=1)[:, None]
_, nearest = tree_c.query(cen)
comp_country = country[nearest]
by_country = {c: np.flatnonzero(country == c) for c in np.unique(country)}
print('agglomerations %d' % ncomp)


def rotate_to(points, src, dst):
    """Rotate points on the sphere by the rotation taking unit vector src to dst."""
    v = np.cross(src, dst); sn = np.linalg.norm(v); cs = src @ dst
    if sn < 1e-12:
        return points
    v /= sn
    return points * cs + np.cross(v, points) * sn + np.outer(points @ v, v) * (1 - cs)


def draw_relocate():
    Q = np.empty_like(S_u)
    for k in range(ncomp):
        tgt = P[rng.choice(by_country[comp_country[k]])]
        Q[lab == k] = rotate_to(S_u[lab == k], cen[k], tgt)
    return Q


def draw_shift():
    dist, bearing = rng.uniform(75, 300) / EARTH, rng.uniform(0, 2 * np.pi)
    la, lo = np.radians(slat[used]), np.radians(slon[used])
    la2 = np.arcsin(np.sin(la) * np.cos(dist) + np.cos(la) * np.sin(dist) * np.cos(bearing))
    lo2 = lo + np.arctan2(np.sin(bearing) * np.sin(dist) * np.cos(la), np.cos(dist) - np.sin(la) * np.sin(la2))
    return xyz(np.degrees(la2), np.degrees(lo2))


res, draws = {}, {}
real_share = dict(active=float((act0 * ng).sum() / n), inactive=float((ina0 * ng).sum() / n))
for name, fn in (('relocate', draw_relocate), ('shift', draw_shift)):
    tt = np.empty(REPS); dd = np.empty(REPS); sh = np.empty((REPS, 2)); ov = np.empty(REPS)
    for r in range(REPS):
        a, i, near = exposure(fn(), st_u)
        dd[r], tt[r] = refit(a, i)
        sh[r] = (a * ng).sum() / n, (i * ng).sum() / n
        ov[r] = (near & near_site).sum() / max(near.sum(), 1)
    res[name] = dict(share_abs_t_ge_published=float((np.abs(tt) >= abs(t_pub)).mean()),
                     reject_rate_5pct=float((np.abs(tt) > 1.96).mean()),
                     t_mean=float(tt.mean()), t_sd=float(tt.std(ddof=1)), abs_t_q95=float(np.quantile(np.abs(tt), .95)),
                     share_diff_le_published=float((dd <= d_pub).mean()),
                     placebo_respondent_share_active=float(sh[:, 0].mean()),
                     placebo_respondent_share_inactive=float(sh[:, 1].mean()),
                     placebo_near_locations_also_really_near=float(ov.mean()))
    draws[name + '_t'] = tt; draws[name + '_diff'] = dd
    print(name, res[name], flush=True)

summ = dict(reps=REPS, diff_published=float(d_pub), t_published=float(t_pub),
            near_agreement=float((near_site == near_pub).mean()),
            rebuilt_active_agreement=float((act0 == a_cell).mean()), rebuilt_inactive_agreement=float((ina0 == i_cell).mean()),
            diff_rebuilt=float(d_reb), t_rebuilt=float(t_reb), sites_used=int(used.sum()), agglomerations=int(ncomp),
            real_respondent_share=real_share, placebo=res)
json.dump(summ, open(f'{out}/brazys_rerand_summary.json', 'w'), indent=1)
pd.DataFrame(draws).to_csv(f'{out}/brazys_rerand_placebo.csv', index=False)
