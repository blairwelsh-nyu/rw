"""Spatial routines: exponential-plus-nugget covariance by maximum likelihood within blocks,
simulation of noise fields, Moran's I, Conley and large-cluster variances from influence values."""
import numpy as np
import diag

RANGES = [5, 10, 20, 35, 50, 75, 100, 150, 200, 300, 500, 800, 1200]
NUGGETS = np.round(np.arange(0.0, 0.96, 0.05), 2)


def fit_exp_nugget(resid, lat, lon, block, ranges=RANGES, nuggets=NUGGETS):
    """Gaussian ML for cov = s2 * [(1 - tau) exp(-d / rho) + tau I], independent across blocks.

    Exponential is Matern with smoothness 0.5, as in Conley and Kelly's software.
    Returns dict with rho (km), tau (nugget share), s2 and the log-likelihood surface.
    """
    blocks = [np.flatnonzero(block == b) for b in np.unique(block)]
    D = [diag.dist_matrix_km(lat[ix], lon[ix]) for ix in blocks]
    N = len(resid)
    best, surf = None, np.empty((len(ranges), len(nuggets)))
    for i, rho in enumerate(ranges):
        eig = []
        for ix, d in zip(blocks, D):
            lam, V = np.linalg.eigh(np.exp(-d / rho))
            eig.append((np.clip(lam, 0, None), (V.T @ resid[ix]) ** 2))
        for j, tau in enumerate(nuggets):
            q = sum((z2 / ((1 - tau) * lam + tau + 1e-10)).sum() for lam, z2 in eig)
            ld = sum(np.log((1 - tau) * lam + tau + 1e-10).sum() for lam, _ in eig)
            ll = -0.5 * (N * np.log(q / N) + ld + N)
            surf[i, j] = ll
            if best is None or ll > best['ll']:
                best = dict(rho=rho, tau=float(tau), s2=q / N, ll=ll)
    best['surface'] = surf
    return best


def field_factors(lat, lon, block, rho, tau):
    """Cholesky factors per block for simulating unit-variance fields."""
    out = []
    for b in np.unique(block):
        ix = np.flatnonzero(block == b)
        S = (1 - tau) * np.exp(-diag.dist_matrix_km(lat[ix], lon[ix]) / rho) + tau * np.eye(len(ix))
        out.append((ix, np.linalg.cholesky(S + 1e-9 * np.eye(len(ix)))))
    return out


def draw_field(factors, n, rng):
    z = np.empty(n)
    for ix, L in factors:
        z[ix] = L @ rng.standard_normal(len(ix))
    return z


def knn_weights(lat, lon, k=5):
    """Row-standardised k-nearest-neighbour index array (n x k)."""
    n = len(lat)
    nb = np.empty((n, k), int)
    step = 2000
    for s in range(0, n, step):
        d = diag.haversine_km(lat[s:s + step, None], lon[s:s + step, None], lat[None, :], lon[None, :])
        d[np.arange(d.shape[0]), np.arange(s, s + d.shape[0])] = np.inf
        nb[s:s + step] = np.argpartition(d, k, axis=1)[:, :k]
    return nb


def moran(x, nb, rng=None, perms=999):
    """Moran's I with kNN row-standardised weights; permutation z-score and p-value."""
    x = x - x.mean()
    stat = lambda v: (v * v[nb].mean(1)).sum() / (v * v).sum()
    I = stat(x)
    if rng is None:
        return I, np.nan, np.nan
    sims = np.array([stat(rng.permutation(x)) for _ in range(perms)])
    return I, (I - sims.mean()) / sims.std(ddof=1), (1 + (sims >= I).sum()) / (perms + 1)


def conley_se(infl, lat, lon, bandwidth_km):
    """Conley (1999) variance with a Bartlett kernel in distance, from unit influence values."""
    v = 0.0
    step = 2000
    for s in range(0, len(infl), step):
        d = diag.haversine_km(lat[s:s + step, None], lon[s:s + step, None], lat[None, :], lon[None, :])
        K = np.clip(1 - d / bandwidth_km, 0, None)
        v += infl[s:s + step] @ (K @ infl)
    return np.sqrt(max(v, 0.0))


def grouped_se(infl, labels):
    """Cluster-robust se at a coarser grouping, from unit influence values (with G/(G-1))."""
    _, inv = np.unique(labels, return_inverse=True)
    s = np.bincount(inv, weights=infl)
    G = len(s)
    return np.sqrt(G / (G - 1) * (s ** 2).sum()), G


BINS = [0, 10, 25, 50, 100, 200, 400]


def pair_bins(lat, lon, block, bins=BINS):
    """Within-block location pairs grouped by distance bin. Returns list of (i, j) index arrays."""
    out = [([], []) for _ in bins[:-1]]
    for b in np.unique(block):
        ix = np.flatnonzero(block == b)
        d = diag.dist_matrix_km(lat[ix], lon[ix])
        iu, ju = np.triu_indices(len(ix), 1)
        dv = d[iu, ju]
        for k in range(len(bins) - 1):
            m = (dv >= bins[k]) & (dv < bins[k + 1])
            out[k][0].append(ix[iu[m]]); out[k][1].append(ix[ju[m]])
    return [(np.concatenate(a), np.concatenate(c)) for a, c in out]


def correlogram(x, pairs):
    """Correlation of a (block-demeaned) variable across pairs in each distance bin."""
    v = (x * x).mean()
    return np.array([(x[i] * x[j]).mean() / v if len(i) else np.nan for i, j in pairs])


def calibrate_clipped(target, make_indicator, lat, lon, block, pairs, demean, rng, draws=6,
                      ranges=RANGES, nuggets=NUGGETS[::2]):
    """Choose (rho, tau) of the latent field so the thresholded noise reproduces the target correlogram.

    make_indicator(z) maps a latent draw to the placebo indicator. Simulated minimum distance over a grid.
    """
    best = None
    for rho in ranges:
        for tau in nuggets:
            F = field_factors(lat, lon, block, rho, tau)
            c = np.mean([correlogram(demean(make_indicator(draw_field(F, len(lat), rng))), pairs)
                         for _ in range(draws)], axis=0)
            loss = np.nansum((c - target) ** 2)
            if best is None or loss < best['loss']:
                best = dict(rho=rho, tau=float(tau), loss=float(loss), fitted=c)
    return best


def sparse_kernel(lat, lon, bandwidth_km, kernel='bartlett'):
    """Sparse kernel matrix in great-circle distance (uniform or Bartlett), built with a k-d tree."""
    from scipy.spatial import cKDTree
    from scipy import sparse
    la, lo = np.radians(lat), np.radians(lon)
    xyz = np.column_stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    chord = 2 * np.sin(bandwidth_km / 6371.0 / 2)
    P = cKDTree(xyz).query_pairs(chord, output_type='ndarray')
    d = 6371.0 * 2 * np.arcsin(np.clip(np.linalg.norm(xyz[P[:, 0]] - xyz[P[:, 1]], axis=1) / 2, 0, 1))
    w = np.ones(len(d)) if kernel == 'uniform' else 1 - d / bandwidth_km
    n = len(lat)
    K = sparse.coo_matrix((w, (P[:, 0], P[:, 1])), shape=(n, n)).tocsr()
    return K + K.T + sparse.identity(n, format='csr')


def kernel_se(infl, K):
    return np.sqrt(max(float(infl @ (K @ infl)), 0.0))
