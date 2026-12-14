"""Shared routines for the exposure-inference diagnostics.

Everything works from per-cluster cross-products, so a cluster (pairs) bootstrap is a
re-weighting of clusters and no microdata are touched after the first pass.
"""
import numpy as np


def cluster_crossproducts(W, groups):
    """W: n x p matrix of [regressors, outcome]. Returns G x p x p array of W_g'W_g and group labels."""
    order = np.argsort(groups, kind='stable')
    W = W[order]
    g = groups[order]
    starts = np.r_[0, np.flatnonzero(g[1:] != g[:-1]) + 1, len(g)]
    out = np.empty((len(starts) - 1, W.shape[1], W.shape[1]))
    for i in range(len(starts) - 1):
        Wg = W[starts[i]:starts[i + 1]]
        out[i] = Wg.T @ Wg
    return out, g[starts[:-1]]


def ols_from_cp(A, xi, yi):
    """Coefficients from a summed cross-product matrix A, regressor indices xi, outcome index yi."""
    return np.linalg.solve(A[np.ix_(xi, xi)], A[xi, yi])


def cluster_fit(CP, xi, yi, n_obs, contrast):
    """OLS with Stata-style CR1 cluster-robust variance. Returns estimate, se, influence values.

    contrast: vector over xi giving the linear combination of interest.
    Influence values are per-cluster contributions to the contrast (sum of squares ~ variance).
    """
    A = CP.sum(0)
    XX = A[np.ix_(xi, xi)]
    b = np.linalg.solve(XX, A[xi, yi])
    scores = CP[:, xi, yi] - CP[:, xi][:, :, xi] @ b          # G x k: X_g'e_g
    G, k = scores.shape
    adj = G / (G - 1) * (n_obs - 1) / (n_obs - k)
    infl = scores @ np.linalg.solve(XX, contrast)             # G
    est = contrast @ b
    se = np.sqrt(adj * (infl ** 2).sum())
    return est, se, infl * np.sqrt(adj), b


def pairs_bootstrap(CP, specs, yi, reps, rng):
    """Pairs cluster bootstrap of several specifications at once.

    specs: list of (xi, contrast). Returns reps x len(specs) array of contrast estimates.
    """
    G = CP.shape[0]
    flat = CP.reshape(G, -1)
    out = np.empty((reps, len(specs)))
    for r in range(reps):
        w = rng.multinomial(G, np.full(G, 1.0 / G)).astype(float)
        A = (w @ flat).reshape(CP.shape[1:])
        for j, (xi, c) in enumerate(specs):
            try:
                out[r, j] = c @ ols_from_cp(A, xi, yi)
            except np.linalg.LinAlgError:
                out[r, j] = np.nan
    return out


def supt_from_draws(draws, est=None, level=0.95):
    """Sup-t critical value from draws of the estimator (rows) across grid points (columns).

    Follows Montiel Olea and Plagborg-Moller (2019): scale each column by its own standard
    deviation and take the quantile of the maximum absolute standardised deviation.
    Returns critical value and the per-column standard deviations.
    """
    draws = draws[~np.isnan(draws).any(1)]
    centre = draws.mean(0) if est is None else est
    sd = draws.std(0, ddof=1)
    m = np.abs((draws - centre) / sd).max(1)
    return np.quantile(m, level), sd


def supt_multiplier(infl, reps, rng, level=0.95):
    """Sup-t critical value from cluster influence values (G x J) by a Gaussian multiplier bootstrap."""
    se = np.sqrt((infl ** 2).sum(0))
    m = np.empty(reps)
    for r in range(reps):
        m[r] = np.abs((rng.standard_normal(infl.shape[0]) @ infl) / se).max()
    return np.quantile(m, level), se


def haversine_km(lat1, lon1, lat2, lon2):
    p = np.pi / 180
    a = (np.sin((lat2 - lat1) * p / 2) ** 2
         + np.cos(lat1 * p) * np.cos(lat2 * p) * np.sin((lon2 - lon1) * p / 2) ** 2)
    return 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def dist_matrix_km(lat, lon):
    return haversine_km(lat[:, None], lon[:, None], lat[None, :], lon[None, :])
