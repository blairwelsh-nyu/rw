"""
How much power is there, where does the noise come from, and which estimator uses the
fixed data most efficiently?

Uses the pre/post log-ratio form of the DiD / triple-difference estimators, so every
variance component is explicit:
    dC_s = log(C_post / C_pre)  -  log(national C_post / C_pre)     (covered public sector)
    dB_s = same for private Business in state s
    estimator(w) = dC_s - w * dB_s        w=0: DiD vs other states, w=1: triple difference
Poisson variance of each log-ratio is 1/pre + 1/post; any variance beyond that across
placebo states is a genuine state-level shock that a within-state control could remove.
"""
import sys
import warnings
from pathlib import Path

import numpy as np
from scipy.stats import norm

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ransom_ban_analysis as R  # noqa: E402

OUT = Path(__file__).resolve().parent / "output"
MIN_CELL = 3  # placebo states need >=3 attacks in every pre/post cell used


def log_ratios(p, st, t0, secs, excl=None, tmax=None):
    q = p[~p.state_name.isin([s for s in R.LAWS if s != st])].copy()
    q["grp"] = np.where(q.sector.isin(secs), "C", np.where(q.sector == "Business", "B", None))
    q = q[q.grp.notna()]
    if excl:
        q = q[~q.t.between(*excl)]
    if tmax:
        q = q[q.t < tmax]
    q["post"] = (q.t >= t0).astype(int)
    T = q.groupby(["state_name", "grp", "post"]).attacks.sum().unstack(["grp", "post"])
    T.columns = [f"{a}{b}" for a, b in T.columns]
    nat = T.drop(st).sum()
    for g in "CB":
        T[f"d{g}"] = np.log(T[f"{g}1"] / T[f"{g}0"]) - np.log(nat[f"{g}1"] / nat[f"{g}0"])
        T[f"v{g}"] = 1 / T[f"{g}0"] + 1 / T[f"{g}1"]
        T[f"vn{g}"] = 1 / nat[f"{g}0"] + 1 / nat[f"{g}1"]
    return T


def main():
    p, _, _ = R.build_panel()
    L = []
    w = L.append
    pooled = {}
    zdist = {}

    for st, (y, m, secs) in R.LAWS.items():
        t0 = (y - 2018) * 12 + m
        T = log_ratios(p, st, t0, secs)
        tr = T.loc[st]
        w(f"\n=== {st} (covered: {', '.join(secs)}; start {y}-{m:02d}) ===")
        w("Attack counts  covered pre/post: {:.0f}/{:.0f}   business pre/post: {:.0f}/{:.0f}".format(
            tr.C0, tr.C1, tr.B0, tr.B1))

        # 1. variance decomposition of the triple difference
        parts = {"treated covered": tr.vC, "treated business": tr.vB,
                 "other states (both sectors)": tr.vnC + tr.vnB}
        tot = sum(parts.values())
        w("Share of triple-difference sampling variance: " +
          ", ".join(f"{k} {v/tot:.0%}" for k, v in parts.items()))

        # 2. excess (non-Poisson) state-level shocks, from placebo states
        P = T.drop(st)
        P = P[(P[["C0", "C1", "B0", "B1"]] >= MIN_CELL).all(axis=1)]
        sC = np.mean(P.dC ** 2 - P.vC)
        sB = np.mean(P.dB ** 2 - P.vB)
        cCB = np.mean(P.dC * P.dB)
        w(f"Placebo states n={len(P)}: excess state-shock var covered={sC:+.3f}, business={sB:+.3f}, "
          f"cov={cCB:+.3f};  SD of standardised placebo DiD = {(P.dC/np.sqrt(P.vC)).std():.2f} "
          f"(1.0 = pure Poisson noise)")

        # 3. estimators
        vC, vB = tr.vC + max(sC, 0), tr.vB + max(sB, 0)
        w_opt = float(np.clip(cCB / vB, 0, 1))
        for lab, ww in [("DiD vs other states (w=0)", 0.0), ("Triple diff (w=1)", 1.0),
                        (f"Optimal control weight (w={w_opt:.2f})", w_opt)]:
            e = tr.dC - ww * tr.dB
            se = np.sqrt(vC + ww * ww * vB - 2 * ww * cCB)
            w(f"  {lab:36s} IRR={np.exp(e):.2f}  se={se:.2f}  one-sided p={norm.cdf(e / se):.3f}")
            pooled.setdefault(lab.split(" (")[0], []).append((e, se))

        # 4. studentised randomisation inference for the DiD
        Pz = T.drop(st)
        Pz = Pz[(Pz[["C0", "C1"]] >= MIN_CELL).all(axis=1)]
        z_pl = (Pz.dC / np.sqrt(Pz.vC)).values
        z_tr = tr.dC / np.sqrt(tr.vC)
        zdist[st] = (z_tr, z_pl, 1 / tr.vC, Pz.vC.values)
        w(f"  Studentised RI (DiD): z={z_tr:+.2f}, one-sided p={(1 + (z_pl <= z_tr).sum()) / (1 + len(z_pl)):.3f} "
          f"(n placebo={len(z_pl)}; smallest attainable p={1/(1+len(z_pl)):.3f})")

        # 5. robustness of the DiD
        for lab, kw in [("donut: drop 12 months before law", {"excl": (t0 - 12, t0 - 1)}),
                        ("horizon: through Dec 2023 only", {"tmax": 73})]:
            Tr = log_ratios(p, st, t0, secs, **kw).loc[st]
            w(f"  {lab:36s} IRR={np.exp(Tr.dC):.2f}  se={np.sqrt(Tr.vC):.2f}")
        Tf = log_ratios(p, st, t0 - 24, secs, tmax=t0).loc[st]
        w(f"  {'placebo-in-time (law 2 yrs early)':36s} IRR={np.exp(Tf.dC):.2f}  se={np.sqrt(Tf.vC):.2f}")

    w("\n=== Pooled across NC and FL (inverse-variance weights) ===")
    for k, v in pooled.items():
        e = np.array([a for a, _ in v])
        s = np.array([b for _, b in v])
        wt = 1 / s ** 2
        pe, ps = (wt * e).sum() / wt.sum(), 1 / np.sqrt(wt.sum())
        w(f"  {k:24s} IRR={np.exp(pe):.2f}  90% CI [{np.exp(pe - 1.645 * ps):.2f}, {np.exp(pe + 1.645 * ps):.2f}]"
          f"  one-sided p={norm.cdf(pe / ps):.3f}  80%-power MDE (one-sided 5%): IRR {np.exp(-2.486 * ps):.2f}")

    # joint studentised RI: random pairs of placebo states, inverse-variance pooled z
    (zn, pn, wn, vpn), (zf, pf_, wf, vpf) = zdist["North Carolina"], zdist["Florida"]
    real = (zn * np.sqrt(wn) + zf * np.sqrt(wf)) / np.sqrt(wn + wf)
    rng = np.random.default_rng(1)
    i, j = rng.integers(len(pn), size=20000), rng.integers(len(pf_), size=20000)
    wi, wj = 1 / vpn[i], 1 / vpf[j]
    sim = (pn[i] * np.sqrt(wi) + pf_[j] * np.sqrt(wj)) / np.sqrt(wi + wj)
    w(f"  Joint studentised RI (pooled DiD z={real:+.2f}): one-sided p={(sim <= real).mean():.3f}")

    txt = "\n".join(L)
    (OUT / "results_power.txt").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
