"""Shared helpers for the audit scripts: OLS with a linear contrast and cluster scores, sup-t summary."""
import numpy as np, pandas as pd
import diag


def ols_contrast(y, X, contrast, cluster_codes, n_clusters_total):
    """OLS; returns contrast estimate, CR1 cluster se, scaled cluster scores (length n_clusters_total)."""
    Q, R = np.linalg.qr(X)
    keep = np.abs(np.diag(R)) > 1e-8 * np.abs(np.diag(R)).max()
    X = X[:, keep]; c = np.asarray(contrast, float)[keep]
    n, k = X.shape
    XXi = np.linalg.inv(X.T @ X); b = XXi @ X.T @ y; e = y - X @ b
    s = (X * e[:, None]) @ (XXi @ c)
    g = np.bincount(cluster_codes, weights=s, minlength=n_clusters_total)
    G = len(np.unique(cluster_codes))
    adj = G / (G - 1) * (n - 1) / (n - k)
    return float(c @ b), float(np.sqrt(adj * (g ** 2).sum())), g * np.sqrt(adj), s


def grouped_t(est, s, labels):
    g = np.bincount(pd.factorize(labels, use_na_sentinel=False)[0], weights=s); G = len(g)
    return float(est / np.sqrt(G / (G - 1) * (g ** 2).sum())), G


def supt_summary(tab, infl, pub_radius, rng, reps=9999):
    """tab: rows with radius, est, se (same order as infl columns)."""
    crit, _ = diag.supt_multiplier(infl, reps, rng)
    t = tab.est / tab.se; p = tab[tab.radius == pub_radius].iloc[0]
    return dict(est=float(p.est), se=float(p.se), t=float(p.est / p.se), supt_crit=float(crit),
                pointwise_ci=[float(p.est - 1.96 * p.se), float(p.est + 1.96 * p.se)],
                uniform_ci=[float(p.est - crit * p.se), float(p.est + crit * p.se)], grid_points=len(tab),
                same_sign=int((np.sign(tab.est) == np.sign(p.est)).sum()),
                excl_zero_pointwise=int((t.abs() > 1.96).sum()), excl_zero_uniform=int((t.abs() > crit).sum()))
