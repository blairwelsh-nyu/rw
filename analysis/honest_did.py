"""
Rambachan & Roth (2023) "Honest DiD" sensitivity analysis for the ransom-payment bans.

Event study (per ban state): Poisson, covered public-sector attacks per state-month,
state FE + month FE, dummies for 12-month bins relative to the law start
(k <= -4 pooled, -3, -2, [-1 = reference], 0, 1, 2+; the last post bin is merged because
both states record zero covered attacks in months 37+).  Vcov: heteroskedasticity-robust
(placebo analysis showed no excess state-level variance beyond Poisson noise).
NC and FL vectors are combined by GLS for a pooled event study.

Target: theta = average log effect over post bins 0, 1, 2+  (IRR = exp(theta)).
theta > 0 means MORE attacks after the ban (backlash); theta < 0 means fewer (deterrence).

Two restriction classes on the post-period trend violation delta:
  * Smoothness  Delta^SD(M): the slope of the trend may change by at most M per year
    (M = 0 -> linear extrapolation of the pre-trend).
    CI: Rambachan-Roth / Armstrong-Kolesar fixed-length CI (optimal affine estimator).
  * Relative magnitudes Delta^RM(Mbar): each post-period year-to-year violation is at most
    Mbar times the largest pre-period year-to-year change.
    CI: percentile bootstrap of the identified-set bounds (an approximation to RR's
    conditional test; conservative here because the max over noisy pre-changes is biased up).
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import pyfixest as pf
from scipy.optimize import brentq, linprog, minimize
from scipy.stats import norm

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ransom_ban_analysis as R  # noqa: E402

OUT = Path(__file__).resolve().parent / "output"
PRE, POST = [-4, -3, -2], [0, 1, 2]
ALPHA = 0.05


def event_study(p, st, t0, secs):
    d = (p[p.sector.isin(secs) & ~p.state_name.isin([s for s in R.LAWS if s != st])]
         .groupby(["state_name", "t"], as_index=False).attacks.sum())
    d = d[d.groupby("state_name").attacks.transform("sum") > 0]
    k = np.clip(np.floor((d.t - t0) / 12), -4, 2).astype(int)
    names = []
    for kk in PRE + POST:
        n = f"k{'m' if kk < 0 else 'p'}{abs(kk)}"
        names.append(n)
        d[n] = ((d.state_name == st) & (k == kk)).astype(int)
    m = pf.fepois("attacks ~ " + " + ".join(names) + " | state_name + t", data=d, vcov="hetero")
    return m.coef()[names].values, np.asarray(m._vcov)


def gls_combine(items):
    Wsum = sum(np.linalg.inv(S) for _, S in items)
    V = np.linalg.inv(Wsum)
    b = V @ sum(np.linalg.inv(S) @ b for b, S in items)
    return b, V


# ------------------------------------------------------------------ smoothness FLCI
def cv_folded(t, alpha=ALPHA):
    """1-alpha quantile of |N(t,1)|."""
    return brentq(lambda c: norm.cdf(c - t) - norm.cdf(-c - t) - (1 - alpha), 0, t + 10)


def max_bias_sd(w, l, M):
    """max over delta in Delta^SD(M), delta_{-1}=0, of  l'delta_post - w'delta_pre.
    Variables: delta at periods [-4,-3,-2,0,1,2] (delta_-1 = 0 fixed)."""
    if M == 0:
        return 0.0
    periods = [-4, -3, -2, -1, 0, 1, 2]
    free = [-4, -3, -2, 0, 1, 2]
    idx = {pp: i for i, pp in enumerate(free)}
    c = np.zeros(len(free))
    for wi, pp in zip(w, PRE):
        c[idx[pp]] += wi
    for li, pp in zip(l, POST):
        c[idx[pp]] -= li  # linprog minimises  -(l'd_post - w'd_pre)
    A, b = [], []
    for j in range(1, len(periods) - 1):
        row = np.zeros(len(free))
        for pp, coef in [(periods[j - 1], 1), (periods[j], -2), (periods[j + 1], 1)]:
            if pp != -1:
                row[idx[pp]] += coef
        A += [row, -row]
        b += [M, M]
    res = linprog(c, A_ub=np.array(A), b_ub=np.array(b), bounds=[(None, None)] * len(free))
    return -res.fun if res.status == 0 else np.inf


def flci_sd(beta, V, M):
    l = np.ones(len(POST)) / len(POST)
    # invariance to linear trends delta_t = c (t+1):  sum w_k (k+1) = sum l_k (k+1)
    target = sum(li * (k + 1) for li, k in zip(l, POST))

    def w_of(x):  # x = (w_-4, w_-3); w_-2 from the constraint
        w3 = (target - x[0] * (-3) - x[1] * (-2)) / (-1)
        return np.array([x[0], x[1], w3])

    def halflen(x):
        w = w_of(x)
        a = np.concatenate([-w, l])
        sd = np.sqrt(a @ V @ a)
        bias = max_bias_sd(w, l, M)
        return cv_folded(bias / sd) * sd

    best = min((minimize(halflen, x0, method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-6})
                for x0 in [np.zeros(2), np.array([0.5, -0.5]), np.array([-0.5, 0.5])]),
               key=lambda r: r.fun)
    w = w_of(best.x)
    centre = l @ beta[3:] - w @ beta[:3]
    return centre, centre - best.fun, centre + best.fun


# ------------------------------------------------------------------ relative magnitudes
def rm_bounds(beta, Mbar):
    pre_full = np.concatenate([beta[:3], [0.0]])  # delta_-4..-1 (=beta_pre, ref 0)
    mpre = np.max(np.abs(np.diff(pre_full)))
    mean_post = beta[3:].mean()
    # max mean(delta_0..2) with |delta_0|,|delta_1-delta_0|,|delta_2-delta_1| <= Mbar*mpre is 2*Mbar*mpre
    s = 2 * Mbar * mpre
    return mean_post - s, mean_post + s


def rm_ci(beta, V, Mbar, nboot=4000, seed=0):
    rng = np.random.default_rng(seed)
    draws = rng.multivariate_normal(beta, V, size=nboot)
    lb = np.array([rm_bounds(b, Mbar)[0] for b in draws])
    ub = np.array([rm_bounds(b, Mbar)[1] for b in draws])
    return np.quantile(lb, ALPHA / 2), np.quantile(ub, 1 - ALPHA / 2)


def fmt(lo, hi):
    return f"[{np.exp(lo):.2f}, {np.exp(hi):.2f}]"


def main():
    p, _, _ = R.build_panel()
    es = {}
    for st, (y, m, secs) in R.LAWS.items():
        es[st] = event_study(p, st, (y - 2018) * 12 + m, secs)
    es["Pooled (GLS)"] = gls_combine(list(es.values()))

    L = []
    w = L.append
    rows = []
    for name, (b, V) in es.items():
        se = np.sqrt(np.diag(V))
        w(f"\n=== {name} ===")
        w("Event-study IRRs (ref = 12 months before law): " + "  ".join(
            f"k={k}{'+' if k == 2 else ''}:{np.exp(bi):.2f}(se {s:.2f})" for k, bi, s in zip(PRE + POST, b, se)))
        conv = b[3:].mean() - np.concatenate([b[:3], [0]]).mean()
        w(f"Conventional DiD (post avg vs all-pre avg):      IRR {np.exp(conv):.2f}")
        w(f"Parallel trends vs year before law (Mbar=0):     IRR {np.exp(b[3:].mean()):.2f}  95% CI {fmt(*rm_ci(b, V, 0))}")
        w("Smoothness Delta^SD(M), FLCI 95%:")
        for M in [0, 0.1, 0.25, 0.5]:
            c, lo, hi = flci_sd(b, V, M)
            rows.append((name, "SD", M, c, lo, hi))
            w(f"   M={M:<4} centre IRR {np.exp(c):.2f}  CI {fmt(lo, hi)}")
        w("Relative magnitudes Delta^RM(Mbar), 95% (bootstrap of bounds):")
        for Mb in [0, 0.25, 0.5, 1.0]:
            lo, hi = rm_ci(b, V, Mb)
            rows.append((name, "RM", Mb, np.nan, lo, hi))
            w(f"   Mbar={Mb:<4} CI {fmt(lo, hi)}")
        # breakdown values
        for cls, grid, fn in [("SD", np.round(np.arange(0, 1.01, 0.02), 2), lambda M: flci_sd(b, V, M)[1:]),
                              ("RM", np.round(np.arange(0, 2.01, 0.05), 2), lambda M: rm_ci(b, V, M))]:
            lo0, hi0 = fn(0)
            if lo0 > 0 or hi0 < 0:
                bd = next((M for M in grid if fn(M)[0] <= 0 <= fn(M)[1]), None)
                w(f"   Breakdown {cls}: excludes 0 at {cls}=0; robust up to "
                  f"{'>' + str(grid[-1]) if bd is None else bd}")
            else:
                w(f"   Breakdown {cls}: CI includes 0 already at {cls}=0 (no robust sign)")
    pd.DataFrame(rows, columns=["unit", "class", "M", "centre", "lo", "hi"]).to_csv(OUT / "honest_did.csv", index=False)
    txt = "\n".join(L)
    (OUT / "results_honest_did.txt").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
