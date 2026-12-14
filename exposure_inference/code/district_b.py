"""Diagnostic B for a regression with one exposure of interest, from arrays.

run() takes the outcome, the exposure, a control matrix (constant and fixed-effect dummies included),
a location index with coordinates, and the published clustering. It reports the estimate with CR1
standard errors, Moran's I of location-mean residuals, t statistics with Conley and coarser-cluster
standard errors, and a spatial-noise placebo: Gaussian noise with exponential-plus-nugget covariance
fitted to the location-mean exposure net of controls, scaled to its standard deviation and used in
place of the exposure. cluster=None gives heteroskedasticity-robust (HC1) standard errors.
pub_kernel=(bandwidth_km, 'uniform' or 'bartlett') makes a Conley standard error the published one.
"""
import json
import numpy as np, pandas as pd
import spatial


def run(name, y, x, C, loc, lat, lon, cluster=None, block=None, weights=None, coarse=None,
        conley=(50, 100, 250, 500), pub_kernel=None, ranges=(10, 25, 50, 100, 200, 400, 800), reps=1000, seed=20261217, out=None):
    rng = np.random.default_rng(seed)
    y, x = np.asarray(y, float), np.asarray(x, float); n = len(y)
    w = np.ones(n) if weights is None else np.asarray(weights, float); sw = np.sqrt(w)
    Q, R = np.linalg.qr(C * sw[:, None]); keep = np.abs(np.diag(R)) > 1e-9 * np.abs(np.diag(R)).max()
    Q, _ = np.linalg.qr((C * sw[:, None])[:, keep]); k = keep.sum() + 1
    M = lambda v: v * sw - Q @ (Q.T @ (v * sw))
    yt = M(y)
    lu, li = np.unique(loc, return_inverse=True); G = len(lu); nl = np.bincount(li).astype(float)
    first = np.array(pd.Series(np.arange(n)).groupby(li).first())
    la, lo = np.asarray(lat, float)[first], np.asarray(lon, float)[first]
    if cluster is None:
        ci = np.arange(n); adj = n / (n - k)
    else:
        ci = pd.factorize(cluster)[0]; g_ = ci.max() + 1; adj = g_ / (g_ - 1) * (n - 1) / (n - k)
    Gc = ci.max() + 1

    def fit(xt):
        b = (xt @ yt) / (xt @ xt); s = xt * (yt - b * xt) / (xt @ xt)
        se = np.sqrt(adj * (np.bincount(ci, weights=s, minlength=Gc) ** 2).sum())
        return b, se, np.bincount(li, weights=s, minlength=G)

    K = spatial.sparse_kernel(la, lo, *pub_kernel) if pub_kernel else None

    def fit(xt, _f=fit):
        b, se, g = _f(xt)
        return (b, spatial.kernel_se(g, K), g) if K is not None else (b, se, g)

    xt = M(x); b, se, g = fit(xt); t_pub = b / se
    nb = spatial.knn_weights(la, lo, 5)
    mI, mz, _ = spatial.moran(np.bincount(li, weights=(yt - b * xt) / sw) / nl, nb, rng, perms=499)
    alt = {f'Conley {bw} km': float(b / spatial.conley_se(g, la, lo, bw)) for bw in conley}
    labs = {}
    for k_, v in (coarse or {}).items():
        labs[k_] = np.asarray(v)[first]; alt[k_] = float(b / spatial.grouped_se(g, labs[k_])[0])
    xl = np.bincount(li, weights=xt / sw) / nl
    blk = np.zeros(G, int) if block is None else pd.factorize(np.asarray(block)[first])[0]
    fp = spatial.fit_exp_nugget(xl / xl.std(), la, lo, blk, ranges=list(ranges))
    F = spatial.field_factors(la, lo, blk, fp['rho'], fp['tau'])
    tt = np.empty(reps); ad = {k_: np.empty(reps) for k_ in labs}; mor = []
    for r in range(reps):
        z = xl.std() * spatial.draw_field(F, G, rng)
        bp, sp, gp = fit(M(z[li])); tt[r] = bp / sp
        for k_ in labs:
            ad[k_][r] = bp / spatial.grouped_se(gp, labs[k_])[0]
        if r < 50:
            mor.append(spatial.moran(z, nb)[0])
    res = dict(name=name, n=int(n), locations=int(G), clusters=int(Gc), coef=float(b), se=float(se), t=float(t_pub),
               moran_resid_I=float(mI), moran_resid_z=float(mz), alt_t=alt,
               noise=dict(range_km=fp['rho'], nugget=fp['tau']),
               moran_exposure_net_real=float(spatial.moran(xl, nb)[0]), moran_exposure_net_placebo=float(np.mean(mor)),
               placebo_reps=reps, share_abs_t_ge_published=float((np.abs(tt) >= abs(t_pub)).mean()),
               reject_rate_5pct=float((np.abs(tt) > 1.96).mean()), abs_t_q95=float(np.quantile(np.abs(tt), .95)),
               other_se={k_: dict(share_abs_t_ge=float((np.abs(v) >= abs(alt[k_])).mean()),
                                  reject_rate_5pct=float((np.abs(v) > 1.96).mean())) for k_, v in ad.items()})
    print('%s: n %d loc %d coef %.4f se %.4f t %.2f | Moran e %.2f (z %.1f) | alt %s | noise %s | share %.3f reject %.3f | other %s | Moran x %.2f vs %.2f'
          % (name, n, G, b, se, t_pub, mI, mz, {a: round(v, 2) for a, v in alt.items()}, res['noise'],
             res['share_abs_t_ge_published'], res['reject_rate_5pct'],
             {a: round(v['reject_rate_5pct'], 3) for a, v in res['other_se'].items()},
             res['moran_exposure_net_real'], res['moran_exposure_net_placebo']), flush=True)
    if out:
        json.dump(res, open(out, 'w'), indent=1)
    return res


def dummies(*cols):
    """Constant plus dummy columns for each categorical array."""
    parts = [np.ones((len(cols[0]), 1))] if cols else []
    for c in cols:
        parts.append(pd.get_dummies(pd.Series(np.asarray(c)), drop_first=True).to_numpy(float))
    return np.column_stack(parts)
