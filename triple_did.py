"""
Triple DiD: Effect of anti-ransomware payment bans on ransomware attacks.

Treatment:
  North Carolina ban: effective April 5, 2022  → Post = Apr 2022 onward
  Florida ban:        effective July 1, 2022   → Post = Jul 2022 onward

Design:
  - Reshape panel to state × month × sector (public/private) long format
  - Sector (public/private) × treated state × post-ban = DDD coefficient θ
  - The ban covers only public-sector entities, so private attacks are a
    within-state control; sector × time FEs absorb national sector trends

Specification:
  Y_{s,t,k} = α_{s×k} + γ_{t} + λ_{k×t} + θ(Treated_s × Post_{s,t} × Public_k)
             + β(Treated_s × Post_{s,t}) + ε_{s,t,k}

  α_{s×k}  : state × sector FE  (state-specific sector baseline)
  γ_{t}    : year-month FE      (common time shocks)
  λ_{k×t}  : sector × time FE  (national public vs private trend)
  θ        : DDD coefficient    (ban effect on public attacks in treated states)
  β        : DiD for private    (placebo: should be ~0)

Estimators:
  1. OLS-TWFE  (feols)
  2. PPML      (fepois) — primary; handles count/zero structure
  Both with standard errors clustered at the state level.

Outputs:
  - triple_did_results.txt   : regression tables (main + robustness)
  - event_study.png          : dynamic DDD coefficients ±95% CI
"""

import warnings
warnings.filterwarnings("ignore")

import io, sys
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pyfixest as pf

def capture_summary(model):
    """Return pyfixest summary as a string (it prints to stdout, returns None)."""
    buf = io.StringIO()
    old = sys.stdout
    sys.stdout = buf
    model.summary()
    sys.stdout = old
    return buf.getvalue()

# ── 1. Load & reshape to long (state × month × sector) ───────────────────────
wide = pd.read_csv("ransomware_panel.csv")

# Long: one row per state-month-sector
pub = wide[["state_name","year","month","year_month","n_public"]].copy()
pub["sector"]    = "public"
pub["public"]    = 1
pub["n_attacks"] = pub["n_public"]

prv = wide[["state_name","year","month","year_month","n_private"]].copy()
prv["sector"]    = "private"
prv["public"]    = 0
prv["n_attacks"] = prv["n_private"]

long = pd.concat([pub, prv], ignore_index=True)
long = long.drop(columns=["n_public","n_private"])

# ── 2. Treatment indicators ───────────────────────────────────────────────────
treated_states = {"North Carolina", "Florida"}
long["treated"] = long["state_name"].isin(treated_states).astype(int)

# State-specific post indicator (staggered)
nc_post = (long["year"] > 2022) | ((long["year"] == 2022) & (long["month"] >= 4))
fl_post = (long["year"] > 2022) | ((long["year"] == 2022) & (long["month"] >= 7))

long["post"] = 0
long.loc[(long["state_name"] == "North Carolina") & nc_post, "post"] = 1
long.loc[(long["state_name"] == "Florida")        & fl_post, "post"] = 1

# Interaction terms
long["treated_x_post"]        = long["treated"] * long["post"]
long["ddd"]                   = long["treated"] * long["post"] * long["public"]
long["did_private"]           = long["treated"] * long["post"] * (1 - long["public"])

# ── 3. Fixed-effect group identifiers ────────────────────────────────────────
long["state_sector"] = long["state_name"] + "_" + long["sector"]   # α_{s×k}
long["sector_time"]  = long["sector"]     + "_" + long["year_month"]  # λ_{k×t}

# Numeric panel id for pyfixest
long["panel_id"] = pd.factorize(long["state_sector"])[0]

# ── 4. Restrict to clean pre-period + post-period ────────────────────────────
# Drop 2025 Aug (partial month at end) — keep Jan 2018 – Jul 2025
# Actually keep full sample; partial 2025 months are in the data already
# Sample: Jan 2018 – Aug 2025 (full available)

# ── 5. Main regressions ───────────────────────────────────────────────────────
FE  = "| state_sector + year_month + sector_time"
CLU = {"CRV1": "state_name"}

# 5a. PPML (primary)
ppml = pf.fepois(
    f"n_attacks ~ ddd + did_private {FE}",
    data=long, vcov=CLU
)

# 5b. OLS-TWFE (robustness)
ols = pf.feols(
    f"n_attacks ~ ddd + did_private {FE}",
    data=long, vcov=CLU
)

# 5c. PPML: public sector only (direct DiD on public attacks)
ppml_pub = pf.fepois(
    "n_attacks ~ treated_x_post | state_sector + year_month",
    data=long[long["public"] == 1], vcov=CLU
)

# 5d. PPML: private sector only (placebo DiD)
ppml_prv = pf.fepois(
    "n_attacks ~ treated_x_post | state_sector + year_month",
    data=long[long["public"] == 0], vcov=CLU
)

# ── 6. Event study (dynamic DDD) ─────────────────────────────────────────────
# Months relative to treatment (NC = 2022m4, FL = 2022m7)
# Assign each state its own treatment month; for never-treated states use a
# large sentinel so their relative-time dummies never fire
long["treat_ym"] = np.nan
long.loc[long["state_name"] == "North Carolina", "treat_ym"] = 2022 * 12 + 4
long.loc[long["state_name"] == "Florida",        "treat_ym"] = 2022 * 12 + 7

long["ym_num"]   = long["year"] * 12 + long["month"]
long["rel_time"] = long["ym_num"] - long["treat_ym"]   # NaN for controls

# Bin leads/lags: we only need this for the DDD event study
# Create lead/lag dummies interacted with public sector
# Window: -12 to +12 months; collapse beyond ±12 to endpoints
WINDOW = 12
long["rel_bin"] = long["rel_time"].clip(-WINDOW, WINDOW)

# For OLS event study DDD: one dummy per (rel_bin × public) for treated states,
# omitting the reference period (rel_bin == -1) to avoid multicollinearity
# Controls enter with rel_time = NaN → they don't fire any rel dummy

ref_period = -1

es_dummies = []
for r in range(-WINDOW, WINDOW + 1):
    if r == ref_period:
        continue
    # Use 'm' prefix and 'p' prefix to avoid formulaic syntax errors
    tag = f"m{abs(r)}" if r < 0 else f"p{r}"
    col = f"es_{tag}"
    # DDD: treated × rel_bin==r × public
    long[col] = (
        (long["treated"] == 1) &
        (long["rel_bin"] == r) &
        (long["public"] == 1)
    ).astype(float)
    es_dummies.append((r, col))

# Build ordered list for formula and store mapping for labels
es_dummy_cols   = [col for _, col in es_dummies]
es_dummy_labels = [r   for r, _  in es_dummies]

es_formula = "n_attacks ~ " + " + ".join(es_dummy_cols) + " " + FE
es_ols = pf.feols(es_formula, data=long, vcov=CLU)

# Extract event-study coefficients and map back to relative-time integer labels
coef_df = es_ols.tidy().reset_index()
coef_df = coef_df[coef_df["Coefficient"].str.startswith("es_")].copy()
label_map = {col: r for r, col in es_dummies}
coef_df["rel"] = coef_df["Coefficient"].map(label_map)
coef_df = coef_df.sort_values("rel")

# Add reference period row (coef = 0, SE = 0)
ref_row = pd.DataFrame({
    "rel": [ref_period],
    "Estimate": [0.0],
    "Std. Error": [0.0],
    "2.5%": [0.0],
    "97.5%": [0.0],
})
coef_df = pd.concat([coef_df, ref_row], ignore_index=True).sort_values("rel").reset_index(drop=True)

# ── 7. Plot event study ───────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5))

pre  = coef_df[coef_df["rel"] < 0]
post = coef_df[coef_df["rel"] >= 0]

for segment in [pre, post]:
    color = "#d62728" if segment["rel"].iloc[0] >= 0 else "#1f77b4"
    ax.plot(segment["rel"], segment["Estimate"], "o-", color=color,
            linewidth=1.8, markersize=5, zorder=3)
    ax.fill_between(segment["rel"], segment["2.5%"], segment["97.5%"],
                    alpha=0.15, color=color)

ax.axhline(0,  color="black",  linewidth=0.8, linestyle="--")
ax.axvline(-0.5, color="black", linewidth=1.2, linestyle=":")
ax.text(0.3, ax.get_ylim()[1] * 0.92, "Ban enacted", fontsize=9,
        color="black", va="top")

ax.set_xlabel("Months relative to ban", fontsize=11)
ax.set_ylabel("DDD coefficient (OLS)", fontsize=11)
ax.set_title("Event study: Anti-ransomware ban effect on public-sector attacks\n"
             "(Treated × Post × Public, relative to t = −1; 95% CI, SE clustered by state)",
             fontsize=11)
ax.xaxis.set_major_locator(mticker.MultipleLocator(3))
ax.grid(axis="y", linestyle=":", linewidth=0.6, alpha=0.7)
plt.tight_layout()
plt.savefig("event_study.png", dpi=150)
plt.close()

# ── 8. Write results ──────────────────────────────────────────────────────────
with open("triple_did_results.txt", "w") as f:

    def hdr(title):
        f.write("\n" + "=" * 70 + "\n")
        f.write(f"  {title}\n")
        f.write("=" * 70 + "\n")

    f.write("TRIPLE DiD: ANTI-RANSOMWARE BAN EFFECT\n")
    f.write("NC ban: Apr 2022 | FL ban: Jul 2022\n")
    f.write(f"Sample: Jan 2018 – Aug 2025  |  N (long panel) = {len(long):,}\n")
    f.write(f"Outcomes: monthly ransomware attack counts per state-sector cell\n")
    f.write("FEs: state×sector + year-month + sector×year-month\n")
    f.write("SEs: clustered by state\n")

    hdr("TABLE 1 — Main DDD (PPML)")
    f.write(capture_summary(ppml))

    hdr("TABLE 2 — Main DDD (OLS-TWFE, robustness)")
    f.write(capture_summary(ols))

    hdr("TABLE 3 — DiD: public sector only (PPML)")
    f.write(capture_summary(ppml_pub))

    hdr("TABLE 4 — Placebo DiD: private sector only (PPML)")
    f.write(capture_summary(ppml_prv))

    hdr("TABLE 5 — Event study coefficients (OLS DDD)")
    f.write(coef_df[["rel","Estimate","Std. Error","2.5%","97.5%"]].to_string(index=False))

    # Interpretation
    hdr("INTERPRETATION")
    # PPML: exp(coef) - 1 is the % change
    ddd_coef = ppml.tidy().loc["ddd", "Estimate"]
    ddd_ci_lo = ppml.tidy().loc["ddd", "2.5%"]
    ddd_ci_hi = ppml.tidy().loc["ddd", "97.5%"]
    pct = (np.exp(ddd_coef) - 1) * 100
    pct_lo = (np.exp(ddd_ci_lo) - 1) * 100
    pct_hi = (np.exp(ddd_ci_hi) - 1) * 100

    prv_coef = ppml.tidy().loc["did_private", "Estimate"]
    prv_pct  = (np.exp(prv_coef) - 1) * 100

    f.write(f"\nDDD coefficient (PPML log-linear):\n")
    f.write(f"  β = {ddd_coef:.4f}  →  {pct:+.1f}% change in public attacks\n")
    f.write(f"  95% CI: [{pct_lo:+.1f}%, {pct_hi:+.1f}%]\n")
    f.write(f"\nPrivate-sector placebo (PPML):\n")
    f.write(f"  β = {prv_coef:.4f}  →  {prv_pct:+.1f}% change in private attacks (expected ~0)\n")

    # Pre-trend test: t-stats on leads from event study
    pre_coefs = coef_df[coef_df["rel"] < ref_period]
    pre_tstat = (pre_coefs["Estimate"] / pre_coefs["Std. Error"]).abs()
    f.write(f"\nPre-trend test (leads from event study):\n")
    f.write(f"  Max |t| on pre-treatment leads: {pre_tstat.max():.2f}\n")
    f.write(f"  Any lead significant at 5%: "
            f"{'YES — inspect event study plot' if (pre_tstat > 1.96).any() else 'No'}\n")

print("Done.")
print(f"  → triple_did_results.txt")
print(f"  → event_study.png")

# Also print quick summary to console
print("\n── PPML DDD (primary) ──────────────────────────────────────")
print(ppml.summary())
print("\n── PPML public-only DiD ────────────────────────────────────")
print(ppml_pub.summary())
print("\n── PPML private-sector placebo ─────────────────────────────")
print(ppml_prv.summary())
