"""
Joint (multiple-implication) tests of competing theories of the ransom-payment bans.

For each ban state we compute standardised DiD statistics (log pre/post ratio relative to
the national change, divided by its Poisson s.e.; 0.5 added to each cell) for:
    cov = covered public sectors   (NC: Government+Education, FL: Government)
    unc = uncovered sectors in the same state (Healthcare, Business, + Education in FL)
Each theory predicts a sign pattern:
    Backlash vs public bodies      cov +
    Backlash vs the state          cov +, unc +      (whole state targeted)
    Deterrence                     cov -
    Deterrence + displacement      cov -, unc +      (attackers shift to entities that can pay)
Test statistic for theory h: sum over both ban states and its components of sign*z.
Inference: randomisation over placebo states (pairs drawn for the NC-law and FL-law
assignments), which keeps the real correlation between components. One-sided p in each
theory's predicted direction (the theories were stated before seeing these results), plus
an omnibus "anything changed" chi-square statistic.

Run twice: baseline = all pre-law months, and baseline = only the 12 months before the law
(the two choices that the Honest-DiD analysis showed drive the sign).
"""
import sys
import warnings
from pathlib import Path

import numpy as np
from scipy.stats import fisher_exact

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ransom_ban_analysis as R  # noqa: E402

OUT = Path(__file__).resolve().parent / "output"
MIN_TOTAL = 5  # placebo state needs >=5 attacks per outcome (pre+post) in the window
HALDANE = 0.5  # added to every cell so zero counts are usable
THEORIES = {
    "Backlash vs public bodies (cov+)": {"cov": 1},
    "Backlash vs whole state (cov+, unc+)": {"cov": 1, "unc": 1},
    "Deterrence (cov-)": {"cov": -1},
    "Deterrence + displacement (cov-, unc+)": {"cov": -1, "unc": 1},
}


def zstats(p, st, t0, secs, pre_months=None):
    q = p[~p.state_name.isin([s for s in R.LAWS if s != st])].copy()
    if pre_months:
        q = q[q.t >= t0 - pre_months]
    q["grp"] = np.where(q.sector.isin(secs), "cov", "unc")
    q["post"] = (q.t >= t0).astype(int)
    T = q.groupby(["state_name", "grp", "post"]).attacks.sum().unstack(["grp", "post"])
    T.columns = [f"{a}{b}" for a, b in T.columns]
    raw_T = T.copy()
    nat = T.drop(st).sum()
    T = T + HALDANE
    Z = {}
    for g in ["cov", "unc"]:
        d = np.log(T[f"{g}1"] / T[f"{g}0"]) - np.log(nat[f"{g}1"] / nat[f"{g}0"])
        Z[g] = d / np.sqrt(1 / T[f"{g}0"] + 1 / T[f"{g}1"])
        Z[g + "_irr"] = np.exp(d)
    ok = ((raw_T.cov0 + raw_T.cov1) >= MIN_TOTAL) & ((raw_T.unc0 + raw_T.unc1) >= MIN_TOTAL)
    return {k: v for k, v in Z.items()}, ok


def run(p, pre_months, w, nsim=40000, seed=0):
    rng = np.random.default_rng(seed)
    real, plac = {}, {}
    for st, (y, m, secs) in R.LAWS.items():
        Z, ok = zstats(p, st, (y - 2018) * 12 + m, secs, pre_months)
        real[st] = {g: Z[g][st] for g in ["cov", "unc"]}
        w(f"  {st:15s} covered IRR {Z['cov_irr'][st]:.2f} (z {Z['cov'][st]:+.2f}) | "
          f"uncovered IRR {Z['unc_irr'][st]:.2f} (z {Z['unc'][st]:+.2f})")
        idx = [s for s in ok.index[ok] if s not in R.LAWS]
        plac[st] = np.column_stack([Z["cov"][idx].values, Z["unc"][idx].values])
        w(f"     placebo states n={len(idx)}")
    a, b = plac["North Carolina"], plac["Florida"]
    i, j = rng.integers(len(a), size=nsim), rng.integers(len(b), size=nsim)
    for name, signs in THEORIES.items():
        sv = np.array([signs.get("cov", 0), signs.get("unc", 0)])
        t_real = sum(sv @ np.array([real[s]["cov"], real[s]["unc"]]) for s in R.LAWS)
        t_sim = a[i] @ sv + b[j] @ sv
        w(f"  {name:42s} T={t_real:+.2f}  one-sided RI p={(t_sim >= t_real).mean():.3f}")
    om_real = sum(real[s]["cov"] ** 2 + real[s]["unc"] ** 2 for s in R.LAWS)
    om_sim = (a[i] ** 2).sum(1) + (b[j] ** 2).sum(1)
    w(f"  {'Omnibus: anything changed (sum z^2)':42s} T={om_real:.2f}  RI p={(om_sim >= om_real).mean():.3f}")


def main():
    p, raw, _ = R.build_panel()
    L = []
    w = L.append
    w("=== Baseline: all pre-law months ===")
    run(p, None, w)
    w("\n=== Baseline: 12 months before the law only ===")
    run(p, 12, w)

    w("\n=== Auxiliary implication: ransom payments by covered public bodies ===")
    w("  (both deterrence and compliance predict fewer payments; backlash-by-non-payment predicts")
    w("   payments fall too, so this tests whether the law binds, not which theory holds)")
    r = raw.copy()
    r["t"] = (r.year - 2018) * 12 + r.month
    r["ban_cov"] = False
    for st, (y, m, secs) in R.LAWS.items():
        r.loc[(r.state_name == st) & r.Industry.isin(secs) & (r.t >= (y - 2018) * 12 + m), "ban_cov"] = True
    k = r[r.Industry.isin(["Government", "Education"]) & (r.year >= 2022) & (r.Ransom_Paid != "Unknown")]
    tab = k.groupby("ban_cov").Ransom_Paid.value_counts().unstack(fill_value=0)
    w(tab.to_string())
    _, pv = fisher_exact([[tab.loc[True].get("Yes", 0), tab.loc[True].get("No", 0)],
                          [tab.loc[False].get("Yes", 0), tab.loc[False].get("No", 0)]], alternative="less")
    w(f"  One-sided Fisher (lower payment rate under ban): p={pv:.2f}")
    txt = "\n".join(L)
    (OUT / "results_joint_test.txt").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
