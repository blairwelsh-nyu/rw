"""Figure: Honest-DiD sensitivity (pooled) and Bayesian posteriors for the covered-sector effect."""
from pathlib import Path

import matplotlib
import matplotlib.ticker
import numpy as np
import pandas as pd
from scipy.stats import gaussian_kde

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUT = Path(__file__).resolve().parent / "output"
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, MUTED, GRID = "#1f1f1e", "#6b6a64", "#e4e3de"

plt.rcParams.update({"font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK})
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.8), dpi=200)

# --- Panel A: Honest DiD, pooled
h = pd.read_csv(OUT / "honest_did.csv")
h = h[h.unit == "Pooled (GLS)"]
for cls, col, lab, off in [("SD", BLUE, "Smoothness: trend slope may bend by M per year", -0.012),
                           ("RM", ORANGE, "Relative magnitudes: post shifts ≤ M̄ × largest pre shift", 0.012)]:
    s = h[h["class"] == cls]
    x = s.M.values + off
    a1.vlines(x, np.exp(s.lo), np.exp(s.hi), color=col, lw=2, label=lab)
    a1.scatter(x, np.exp(s.lo), color=col, s=10)
    a1.scatter(x, np.exp(s.hi), color=col, s=10)
    if cls == "SD":
        a1.scatter(x, np.exp(s.centre), color=col, s=22, zorder=3, edgecolor="white", lw=1)
a1.axhline(1, color=INK, lw=0.8)
a1.axhline(0.54, color=MUTED, lw=0.8, ls="--")
a1.text(0.6, 0.58, "conventional DiD 0.54×", color=MUTED, fontsize=7.5, va="bottom")
a1.set_yscale("log")
a1.set_yticks([0.05, 0.1, 0.25, 0.5, 1, 2, 4, 10, 30])
a1.set_yticklabels(["0.05", "0.1", "0.25", "0.5", "1", "2", "4", "10", "30"])
a1.set_ylim(0.02, 60)
a1.set_xlabel("Allowed violation of parallel trends (M or M̄)")
a1.set_ylabel("Covered-sector IRR, 95% CI (log scale)")
a1.set_title("A. Pre-trend sensitivity (NC + FL pooled)", loc="left", fontsize=10)
a1.text(0.01, 0.97, "above 1 = backlash, below 1 = deterrence", transform=a1.transAxes, fontsize=7.5,
        color=MUTED, va="top")
a1.legend(frameon=False, fontsize=7.5, loc="upper left", bbox_to_anchor=(0, -0.16))
a1.grid(axis="y", color=GRID, lw=0.6)
a1.spines[["top", "right"]].set_visible(False)

# --- Panel B: Bayesian posteriors
dr = pd.read_csv(OUT / "bayes_main_draws.csv")
xs = np.linspace(np.log(0.2), np.log(3), 400)
for col, c, lab in [("mu_theta", BLUE, "Average ban effect"), ("theta_NC", ORANGE, "North Carolina"),
                    ("theta_FL", AQUA, "Florida")]:
    k = gaussian_kde(dr[col])(xs)
    a2.plot(np.exp(xs), k, color=c, lw=2, label=f"{lab}: P(backlash) = {np.mean(dr[col] > 0):.2f}")
    a2.fill_between(np.exp(xs), k, where=xs > 0, color=c, alpha=0.12, lw=0)
a2.axvline(1, color=INK, lw=0.8)
a2.set_xscale("log")
a2.set_xticks([0.25, 0.5, 1, 2, 3])
a2.set_xticklabels(["0.25", "0.5", "1", "2", "3"])
a2.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
a2.set_xlabel("Covered-sector IRR (log scale)")
a2.set_ylabel("Posterior density")
a2.set_title("B. Bayesian hierarchical model (shaded = backlash region)", loc="left", fontsize=10)
a2.legend(frameon=False, fontsize=7.5, loc="upper left", bbox_to_anchor=(0, -0.16))
a2.spines[["top", "right"]].set_visible(False)
a2.set_yticks([])

fig.tight_layout()
fig.savefig(OUT / "robustness_honestdid_bayes.png")
