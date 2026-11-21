"""
Bayesian hierarchical model of ransom-payment bans, sharing information across states.

Data: attacks by state (50) x sector (Gov, Edu, Health, Business) x year (2018-2025; 2025 =
Jan-Aug, absorbed by the sector-year effects).

  y[s,g,t] ~ NegBin(mu, alpha)
  log mu   = A[s] + E[s,g] + C[g,t] + b[s,g]*trend[t] + theta[s]*Dcov[s,g,t] + phi[s]*Dunc[s,g,t]

  A[s]      state level                         ~ N(0, sigma_A)
  E[s,g]    state-specific sector mix            ~ N(0, sigma_E)     (pooled over 200 cells)
  C[g,t]    national sector-year effects         ~ N(0, 3)
  b[s,g]    state-sector-specific linear trends  ~ N(0, sigma_b)     (pooled: the 48 non-ban
            states tell the model how large idiosyncratic trends usually are, which disciplines
            how much of NC's pre-law decline can be 'trend' vs 'effect')
  Dcov      share of the year the ban was in force, for covered sectors of a ban state
  Dunc      same, for the uncovered sectors of a ban state (spillover / whole-state backlash)
  theta[s]  ~ N(mu_theta, tau_theta),  phi[s] ~ N(mu_phi, tau_phi)   (NC & FL partially pooled)
  mu_theta, mu_phi ~ N(0, 1)   -- symmetric: no prior tilt to backlash or deterrence

Variants: main; no state-specific trends; tighter effect prior; looser/tighter tau.
"""
import sys
import warnings
from pathlib import Path

import arviz as az
import numpy as np
import pandas as pd
import pymc as pm

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ransom_ban_analysis as R  # noqa: E402

OUT = Path(__file__).resolve().parent / "output"
BAN = list(R.LAWS)


def build():
    p, _, _ = R.build_panel()
    d = p.groupby(["state_name", "sector", "year"], as_index=False).attacks.sum()
    d["Dcov"] = 0.0
    d["Dunc"] = 0.0
    for st, (y, m, secs) in R.LAWS.items():
        months_in_year = np.where(d.year == 2025, 8, 12)
        post_months = np.clip(np.where(d.year < y, 0, np.where(d.year == y, months_in_year - (m - 1), months_in_year)),
                              0, None)
        frac = post_months / months_in_year
        is_st = d.state_name == st
        d.loc[is_st & d.sector.isin(secs), "Dcov"] = frac[is_st & d.sector.isin(secs)]
        d.loc[is_st & ~d.sector.isin(secs), "Dunc"] = frac[is_st & ~d.sector.isin(secs)]
    d["s"] = pd.Categorical(d.state_name).codes.astype(int)
    d["g"] = pd.Categorical(d.sector, categories=R.SECTORS).codes.astype(int)
    d["t"] = (d.year - 2018).astype(int)
    d["sg"] = d.s * len(R.SECTORS) + d.g
    d["gyr"] = d.g * 8 + d.t
    d["trend"] = (d.year - 2021.5) / 3.5
    d["ban_idx"] = d.state_name.map({s: i for i, s in enumerate(BAN)}).fillna(0).astype(int)
    return d


def fit(d, trends=True, mu_sd=1.0, tau_sd=0.5, draws=1000, tune=1500, seed=1):
    S, SG, GT = int(d.s.max()) + 1, int(d.sg.max()) + 1, int(d.gyr.max()) + 1
    with pm.Model() as model:
        sigma_A = pm.HalfNormal("sigma_A", 2)
        A = pm.Normal("A_raw", 0, 1, shape=S) * sigma_A
        sigma_E = pm.HalfNormal("sigma_E", 1)
        E = pm.Normal("E_raw", 0, 1, shape=SG) * sigma_E
        C = pm.Normal("C", -1, 3, shape=GT)
        eta = A[d.s.values] + E[d.sg.values] + C[d.gyr.values]
        if trends:
            sigma_b = pm.HalfNormal("sigma_b", 0.5)
            b = pm.Normal("b_raw", 0, 1, shape=SG) * sigma_b
            eta = eta + b[d.sg.values] * d.trend.values
        mu_theta = pm.Normal("mu_theta", 0, mu_sd)
        tau_theta = pm.HalfNormal("tau_theta", tau_sd)
        theta = pm.Deterministic("theta", mu_theta + tau_theta * pm.Normal("theta_raw", 0, 1, shape=2))
        mu_phi = pm.Normal("mu_phi", 0, mu_sd)
        tau_phi = pm.HalfNormal("tau_phi", tau_sd)
        phi = pm.Deterministic("phi", mu_phi + tau_phi * pm.Normal("phi_raw", 0, 1, shape=2))
        pm.Deterministic("theta_new", mu_theta + tau_theta * pm.Normal("new_raw", 0, 1))
        eta = eta + theta[d.ban_idx.values] * d.Dcov.values + phi[d.ban_idx.values] * d.Dunc.values
        inv_alpha = pm.HalfNormal("inv_alpha", 0.5)
        pm.NegativeBinomial("y", mu=pm.math.exp(eta), alpha=1 / inv_alpha, observed=d.attacks.values)
        idata = pm.sample(draws=draws, tune=tune, chains=4, cores=4, target_accept=0.95,
                          random_seed=seed, progressbar=False)
    return idata


def summarise(idata, label, w):
    post = idata.posterior
    div = int(np.asarray(idata.sample_stats["diverging"]).sum())
    sm = az.summary(idata, var_names=["mu_theta", "theta", "mu_phi", "phi", "tau_theta", "tau_phi"])
    rhat = pd.to_numeric(sm["r_hat"], errors="coerce").max()
    ess = pd.to_numeric(sm["ess_bulk"], errors="coerce").min()
    w(f"\n--- {label}  (divergences={div}, max R-hat={rhat:.3f}, min bulk ESS={ess:.0f}) ---")
    if "sigma_b" in post.data_vars:
        w(f"  sigma_b (sd of state-sector trends, log pts over 2018-25 half-range): "
          f"{float(np.median(np.asarray(post["sigma_b"]))):.2f}")

    def line(name, x):
        x = np.exp(np.asarray(x).ravel())
        q = np.quantile(x, [0.05, 0.5, 0.95])
        w(f"  {name:44s} IRR median {q[1]:.2f}  90% CrI [{q[0]:.2f}, {q[2]:.2f}]  "
          f"P(>1)={np.mean(x > 1):.2f}  P(>1.25)={np.mean(x > 1.25):.2f}  P(<0.8)={np.mean(x < 0.8):.2f}")

    line("Covered sectors, average ban effect (mu_theta)", post["mu_theta"])
    for i, s in enumerate(BAN):
        line(f"  {s}", post["theta"].sel(theta_dim_0=i))
    line("Covered, predicted for a NEW ban state", post["theta_new"])
    line("Uncovered sectors in ban state (mu_phi)", post["mu_phi"])
    for i, s in enumerate(BAN):
        line(f"  {s}", post["phi"].sel(phi_dim_0=i))


def main():
    d = build()
    L = []
    w = L.append
    w(f"Observations: {len(d)} state-sector-years, {int(d.attacks.sum())} attacks")
    w("P(>1) = posterior probability of MORE attacks (backlash); P(>1.25) = at least +25%;")
    w("P(<0.8) = at least a 20% reduction (deterrence).")
    variants = [
        ("MAIN: partial-pooled state-sector trends, mu~N(0,1), tau~HN(0.5)", dict()),
        ("No state-specific trends (conventional DiD analogue)", dict(trends=False)),
        ("Sceptical effect prior mu~N(0,0.5)", dict(mu_sd=0.5)),
        ("Tighter pooling of NC/FL, tau~HN(0.2)", dict(tau_sd=0.2)),
        ("Looser pooling of NC/FL, tau~HN(1.0)", dict(tau_sd=1.0)),
    ]
    for label, kw in variants:
        idata = fit(d, **kw)
        summarise(idata, label, w)
        if label.startswith("MAIN"):
            post = idata.posterior
            pd.DataFrame({
                "mu_theta": np.asarray(post["mu_theta"]).ravel(),
                "theta_NC": np.asarray(post["theta"].sel(theta_dim_0=0)).ravel(),
                "theta_FL": np.asarray(post["theta"].sel(theta_dim_0=1)).ravel(),
                "theta_new": np.asarray(post["theta_new"]).ravel(),
                "mu_phi": np.asarray(post["mu_phi"]).ravel(),
            }).to_csv(OUT / "bayes_main_draws.csv", index=False)
        print("\n".join(L[-12:]), flush=True)
    (OUT / "results_bayes.txt").write_text("\n".join(L))


if __name__ == "__main__":
    main()
