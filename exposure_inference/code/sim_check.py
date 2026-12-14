"""Size check for both diagnostics on synthetic data with a true effect of zero.

Usage: python3 sim_check.py <output dir> [reps]
Design: 600 survey clusters placed uniformly in a 700 km square. Events come from a clustered point
process; exposure at radius r is log(1 + events within r km). The outcome is a cluster mean made of a
spatial Gaussian field (exponential covariance, range `rho_y`, share `share_y` of variance) plus
independent noise, and is independent of the events. Regressions are at cluster level with
heteroskedasticity-robust standard errors, which is what sampling-cluster standard errors reduce to.
"""
import sys, json
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import spatial

GRID = [5, 10, 15, 20, 25, 30, 40, 50, 75, 100]
PUB = 25
NC, SIDE = 600, 700.0


def euclid(a, b):
    return np.sqrt(((a[:, None, :] - b[None, :, :]) ** 2).sum(-1))


def tstats(X, y):
    """X: n x J matrix of alternative regressors (each used alone with a constant). Returns t and influence."""
    Xc = X - X.mean(0)
    yc = y - y.mean()
    b = (Xc * yc[:, None]).sum(0) / (Xc ** 2).sum(0)
    e = yc[:, None] - Xc * b
    infl = Xc * e / (Xc ** 2).sum(0)
    n = len(y)
    se = np.sqrt(n / (n - 2) * (infl ** 2).sum(0))
    return b / se, infl


def one(args):
    seed, rho_y, share_y, do_placebo = args
    rng = np.random.default_rng(seed)
    xy = rng.uniform(0, SIDE, (NC, 2))
    D = euclid(xy, xy)
    # clustered events: parents uniform, Poisson offspring with 30 km spread
    parents = rng.uniform(-100, SIDE + 100, (20, 2))
    ev = np.concatenate([p + rng.normal(0, 30, (rng.poisson(25), 2)) for p in parents])
    De = euclid(xy, ev)
    X = np.column_stack([np.log1p((De <= r).sum(1)) for r in GRID])
    if share_y > 0:
        Ly = np.linalg.cholesky(np.exp(-D / rho_y) + 1e-8 * np.eye(NC))
        y = np.sqrt(share_y) * (Ly @ rng.standard_normal(NC)) + np.sqrt(1 - share_y) * rng.standard_normal(NC)
    else:
        y = rng.standard_normal(NC)
    t, infl = tstats(X, y)
    j = GRID.index(PUB)
    # sup-t critical value by multiplier bootstrap over clusters
    se = np.sqrt((infl ** 2).sum(0))
    m = np.abs((rng.standard_normal((999, NC)) @ infl) / se).max(1)
    crit = np.quantile(m, 0.95)
    res = dict(point_fixed=abs(t[j]) > 1.96, point_search=np.abs(t).max() > 1.96, uniform=np.abs(t).max() > crit, crit=crit)
    if do_placebo:
        x = X[:, j]
        lam_cache = {}
        best = None
        r0 = x - x.mean()
        for rho in spatial.RANGES:
            lam, V = np.linalg.eigh(np.exp(-D / rho))
            lam = np.clip(lam, 0, None); z2 = (V.T @ r0) ** 2
            for tau in spatial.NUGGETS:
                dd = (1 - tau) * lam + tau + 1e-10
                ll = -0.5 * (NC * np.log((z2 / dd).sum() / NC) + np.log(dd).sum())
                if best is None or ll > best[0]:
                    best = (ll, rho, tau)
        _, rho, tau = best
        Lx = np.linalg.cholesky((1 - tau) * np.exp(-D / rho) + tau * np.eye(NC) + 1e-8 * np.eye(NC))
        Z = Lx @ rng.standard_normal((NC, 400))
        xs = np.sort(x)
        P = xs[np.argsort(np.argsort(Z, axis=0), axis=0)]            # rank-map noise to the exposure distribution
        tp, _ = tstats(P, y)
        res.update(placebo=np.mean(np.abs(tp) >= abs(t[j])) < 0.05, placebo_size_of_cluster_test=float(np.mean(np.abs(tp) > 1.96)),
                   fit_rho=rho, fit_tau=float(tau))
    return res


if __name__ == '__main__':
    out, reps = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 400
    scen = {'independent outcome': (100.0, 0.0), 'spatial outcome, range 50 km': (50.0, 0.5),
            'spatial outcome, range 150 km': (150.0, 0.5)}
    summary = {}
    with Pool(4) as pool:
        for k, (name, (rho, share)) in enumerate(scen.items()):
            rs = pool.map(one, [(1000 * k + i, rho, share, True) for i in range(reps)])
            summary[name] = {key: float(np.mean([r[key] for r in rs])) for key in rs[0]}
            summary[name]['reps'] = reps
            print(name, json.dumps(summary[name]), flush=True)
    json.dump(summary, open(f'{out}/sim_check.json', 'w'), indent=1)
