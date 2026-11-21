"""
Do state bans on public-sector ransom payments change ransomware attacks?

Treated states (only outright payment bans in force during the data window, Jan 2018 - Aug 2025):
  * North Carolina - G.S. 143-800, enacted in S.L. 2021-180 (signed 18 Nov 2021).
      Covers State agencies AND local government entities, incl. local school units
      and community colleges  -> covered sectors: Government + Education.
      Main start: Dec 2021 (first full month). Robustness: Apr 2022 (widely publicised).
  * Florida - F.S. 282.3186, HB 7055 (2022), effective 1 Jul 2022.
      Covers state agencies, counties, municipalities. School districts / universities
      are NOT covered -> covered sector: Government only.
  * Ohio's conditional rule (HB 96) starts Sep 2025, after the data end, so it is ignored.

Design: the bans bind only public entities, so the comparison of interest is
covered-sector attacks vs. uncovered-sector (private Business) attacks in the SAME state,
before vs. after, relative to the same gap in other states (triple difference).
Pooling everything (or using `industry_gov`, which also lumps in all Healthcare,
mostly private hospitals) dilutes any effect.

With only two treated states, conventional clustered SEs are unreliable, so inference
is by randomisation (placebo-in-space): give every other state the same law/date and
see where NC and FL fall in that distribution.
"""
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import pyfixest as pf

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

LAWS = {  # state: (start year, start month, covered sectors)
    "North Carolina": (2021, 12, ("Government", "Education")),
    "Florida": (2022, 7, ("Government",)),
}
MIN_PRE = 10
SECTORS = ["Government", "Education", "Healthcare", "Business"]


# ---------------------------------------------------------------- data
def build_panel():
    raw = pd.read_csv(ROOT / "ransomware.csv", low_memory=False)
    raw = raw.rename(columns={"Month_N": "month", "Year": "year"})
    states = pd.read_csv(ROOT / "state_month_year_panel_full.csv")[["state_name"]].drop_duplicates()
    valid = set(states.state_name)
    dropped = raw[~raw.state_name.isin(valid)]
    raw = raw[raw.state_name.isin(valid)]  # drops DC, 'New Dakota', multi-state, missing
    months = pd.DataFrame(
        [(y, m) for y in range(2018, 2026) for m in range(1, 13) if (y, m) <= (2025, 8)],
        columns=["year", "month"],
    )
    grid = (states.merge(months, how="cross")
            .merge(pd.DataFrame({"sector": SECTORS}), how="cross"))
    cnt = raw.groupby(["state_name", "year", "month", "Industry"]).size().rename("attacks").reset_index()
    cnt = cnt.rename(columns={"Industry": "sector"})
    p = grid.merge(cnt, how="left", on=["state_name", "year", "month", "sector"]).fillna({"attacks": 0})
    p["t"] = (p.year - 2018) * 12 + p.month  # 1..92
    p["half"] = p.year.astype(str) + "H" + np.where(p.month <= 6, "1", "2")
    return p, raw, dropped


def add_treatment(p, laws):
    p = p.copy()
    p["post"] = 0
    p["covered"] = 0
    for st, (y, m, secs) in laws.items():
        t0 = (y - 2018) * 12 + m
        is_st = p.state_name == st
        p.loc[is_st & (p.t >= t0), "post"] = 1
        p.loc[is_st & p.sector.isin(secs), "covered"] = 1
    p["treat"] = p.post * p.covered
    return p


# ---------------------------------------------------------------- models
def did_sector(p, sector, laws):
    """Simple DiD within one sector: state FE + month FE, Poisson."""
    d = add_treatment(p[p.sector == sector], laws)
    d["treat"] = d.post  # law in force in that state (regardless of coverage)
    d = d[d.groupby("state_name").attacks.transform("sum") > 0]
    m = pf.fepois("attacks ~ treat | state_name + t", data=d, vcov={"CRV1": "state_name"})
    return m.coef()["treat"], m.se()["treat"]


def ddd(p, laws, control=("Business",), time="t"):
    """Covered sector(s) vs control sector within state. FE: state x sector,
    sector x time, state x time.  Coefficient = proportional change in covered-sector
    attacks relative to the control sector, relative to other states."""
    d = add_treatment(p, laws)
    treated_secs = set(s for _, _, secs in laws.values() for s in secs)
    keep = set(control) | treated_secs
    d = d[d.sector.isin(keep)].copy()
    # for non-treated states, 'covered' sectors are the same public sectors (placebo sense)
    d["pub"] = d.sector.isin(treated_secs).astype(int)
    if time == "half":
        d = d.groupby(["state_name", "sector", "half", "pub"], as_index=False).agg(
            attacks=("attacks", "sum"), treat=("treat", "max"))
        # a half-year is 'post' only if fully post (drop the partial half)
        tcol = "half"
    else:
        tcol = "t"
    d["ss"] = d.state_name + "_" + d.sector
    d["st_t"] = d.state_name + "_" + d[tcol].astype(str)
    d["sec_t"] = d.sector + "_" + d[tcol].astype(str)
    m = pf.fepois("attacks ~ treat | ss + st_t + sec_t", data=d, vcov={"CRV1": "state_name"})
    return m.coef()["treat"], m.se()["treat"]


def event_study(p, st, secs):
    d = p[(p.sector.isin(set(secs) | {"Business"}))].copy()
    d = d.groupby(["state_name", "sector", "year"], as_index=False).attacks.sum()
    d["cov"] = (d.state_name == st) & d.sector.isin(secs)
    yrs = [yr for yr in range(2020, 2026)]
    for yr in yrs:
        d[f"y{yr}"] = (d["cov"] & (d.year == yr)).astype(int)
    d["ss"] = d.state_name + "_" + d.sector
    d["st_t"] = d.state_name + "_" + d.year.astype(str)
    d["sec_t"] = d.sector + "_" + d.year.astype(str)
    fml = "attacks ~ " + " + ".join(f"y{yr}" for yr in yrs) + " | ss + st_t + sec_t"
    m = pf.fepois(fml, data=d, vcov="hetero")
    return {yr: m.coef()[f"y{yr}"] for yr in yrs}


def placebo_distribution(p, real_state, fn):
    """Re-assign real_state's law (date + covered sectors) to each other state."""
    y, m, secs = LAWS[real_state]
    t0 = (y - 2018) * 12 + m
    q = p[p.sector.isin(secs)]
    pre = q[q.t < t0].groupby("state_name").attacks.sum()
    post = q[q.t >= t0].groupby("state_name").attacks.sum()
    # comparable placebo states: >= MIN_PRE covered-sector attacks before the date and
    # >= 1 after (otherwise the Poisson DDD is separated and explodes towards +-inf)
    others = [s for s in p.state_name.unique()
              if s not in LAWS and pre.get(s, 0) >= MIN_PRE and post.get(s, 0) >= 1]
    pl = p[~p.state_name.isin([s for s in LAWS if s != real_state])]  # drop the other treated state
    est = {}
    for s in others:
        try:
            b, _ = fn(pl, {s: (y, m, secs)})
        except ValueError:  # too few attacks in that state: separated / not identified
            b = np.nan
        est[s] = b
    return pd.Series(est)


def ri_pvalue(real, dist):
    dist = dist.dropna()
    return (1 + (np.abs(dist) >= abs(real)).sum()) / (1 + len(dist)), len(dist)


# ---------------------------------------------------------------- run
def main():
    p, raw, dropped = build_panel()
    lines = []
    w = lines.append
    w(f"Attacks used: {int(p.attacks.sum())} (dropped {len(dropped)}: DC / ambiguous / missing state)")

    # descriptive: pre/post means per month for covered sectors
    w("\n== Raw counts: attacks per year, treated states, by sector ==")
    for st in LAWS:
        tab = raw[raw.state_name == st].pivot_table(index="year", columns="Industry",
                                                     values="Company Affected", aggfunc="size", fill_value=0)
        w(f"\n{st}\n{tab.reindex(columns=SECTORS, fill_value=0).to_string()}")

    w("\n== Monthly attack rate before/after law (treated state vs rest of US) ==")
    for st, (y, m, secs) in LAWS.items():
        t0 = (y - 2018) * 12 + m
        for sec in SECTORS:
            q = p[p.sector == sec]
            pre, post = q.t < t0, q.t >= t0
            a = q[(q.state_name == st)]
            r = q[~q.state_name.isin(LAWS)]
            npre, npost = (pre & (q.state_name == st)).sum(), (post & (q.state_name == st)).sum()
            sp, so = a[a.t < t0].attacks.mean(), a[a.t >= t0].attacks.mean()
            rp = r[r.t < t0].groupby("t").attacks.sum().mean()
            ro = r[r.t >= t0].groupby("t").attacks.sum().mean()
            w(f"{st:15s} {sec:11s} {'COVERED' if sec in secs else '       '} "
              f"state {sp:.3f}->{so:.3f} (x{so/sp if sp else np.nan:.2f})   rest-of-US {rp:.1f}->{ro:.1f} (x{ro/rp:.2f})")

    w("\n== Sector-by-sector DiD (Poisson, state + month FE; IRR = exp(b)) ==")
    w("   Both laws pooled; 'treat' = law in force in that state")
    for sec in SECTORS:
        b, se = did_sector(p, sec, LAWS)
        w(f"  {sec:11s} b={b:+.3f} (se {se:.3f})  IRR={np.exp(b):.2f}")

    w("  -- pooled, for comparison with earlier analysis --")
    for label, secs in [("industry_gov (Gov+Edu+Health)", ["Government", "Education", "Healthcare"]),
                        ("All attacks", SECTORS)]:
        d = p[p.sector.isin(secs)].groupby(["state_name", "t"], as_index=False).attacks.sum()
        d = add_treatment(d.assign(sector="x"), LAWS).assign(treat=lambda x: x.post)
        m_ = pf.fepois("attacks ~ treat | state_name + t", data=d, vcov={"CRV1": "state_name"})
        w(f"  {label:30s} b={m_.coef()['treat']:+.3f} (se {m_.se()['treat']:.3f})  IRR={np.exp(m_.coef()['treat']):.2f}")

    w("\n== Triple difference: covered public sector vs private Business, same state ==")
    specs = {
        "Main (NC Dec-2021, FL Jul-2022), monthly": (LAWS, "t"),
        "Half-year aggregation": (LAWS, "half"),
        "NC start Apr-2022": ({**LAWS, "North Carolina": (2022, 4, LAWS["North Carolina"][2])}, "t"),
        "NC Government only": ({**LAWS, "North Carolina": (2021, 12, ("Government",))}, "t"),
        "NC only": ({"North Carolina": LAWS["North Carolina"]}, "t"),
        "FL only": ({"Florida": LAWS["Florida"]}, "t"),
    }
    res = {}
    for name, (laws, tm) in specs.items():
        b, se = ddd(p, laws, time=tm)
        res[name] = b
        w(f"  {name:45s} b={b:+.3f} (clustered se {se:.3f})  IRR={np.exp(b):.2f}")

    w("\n== Randomisation inference (placebo-in-space, DDD) ==")
    ri = {}
    for st in LAWS:
        real = res[f"{'NC' if st=='North Carolina' else 'FL'} only"]
        dist = placebo_distribution(p, st, lambda d, l: ddd(d, l))
        pv, n = ri_pvalue(real, dist)
        ri[st] = (real, dist)
        lo, hi = np.percentile(dist.dropna(), [5, 95])
        w(f"  {st:15s} b={real:+.3f}  RI p={pv:.2f} (n placebos={n}); "
          f"placebo 90% range [{lo:+.2f}, {hi:+.2f}] -> IRR [{np.exp(lo):.2f}, {np.exp(hi):.2f}]")
        dist.rename("placebo_b").to_csv(OUT / f"placebo_{st.replace(' ', '_')}.csv")
    # joint statistic: average of the two
    joint_real = np.mean([ri[s][0] for s in LAWS])
    d1, d2 = ri["North Carolina"][1].dropna().values, ri["Florida"][1].dropna().values
    rng = np.random.default_rng(0)
    joint = (rng.choice(d1, 5000) + rng.choice(d2, 5000)) / 2
    w(f"  Joint (mean of NC,FL) b={joint_real:+.3f}  RI p={(np.abs(joint) >= abs(joint_real)).mean():.2f}; "
      f"placebo 90% range IRR [{np.exp(np.percentile(joint,5)):.2f}, {np.exp(np.percentile(joint,95)):.2f}]")

    w("\n== Event study (DDD by year, covered vs Business, ref = 2018-2019) ==")
    for st, (y, m, secs) in LAWS.items():
        w(f"  {st}: " + "  ".join(f"{yr}:{b:+.2f}" for yr, b in event_study(p, st, secs).items()))

    w("\n== Placebo-in-time: pretend law started 2 years earlier, pre-law data only ==")
    for st, (y, m, secs) in LAWS.items():
        t0 = (y - 2018) * 12 + m
        b, se = ddd(p[p.t < t0], {st: (y - 2, m, secs)})
        w(f"  {st:15s} fake start {y-2}-{m:02d}: b={b:+.3f}  IRR={np.exp(b):.2f}")

    w("\n== Ransom payment outcomes (public entities; 'Unknown' excluded) ==")
    r2 = raw[raw.Industry.isin(["Government", "Education"])].copy()
    r2["t"] = (r2.year - 2018) * 12 + r2.month
    r2["grp"] = np.where(r2.state_name.isin(LAWS), "NC+FL", "Other")
    r2["period"] = np.where(r2.t >= 48, "2022+", "pre-2022")
    w(r2[r2.Ransom_Paid != "Unknown"].pivot_table(index=["grp", "period"], columns="Ransom_Paid",
                                                   values="Company Affected", aggfunc="size",
                                                   fill_value=0).to_string())
    from scipy.stats import fisher_exact
    k = r2[r2.Ransom_Paid != "Unknown"]
    a = k[(k.grp == "NC+FL") & (k.period == "2022+")].Ransom_Paid.value_counts()
    b_ = k[(k.grp == "Other") & (k.period == "2022+")].Ransom_Paid.value_counts()
    _, fp = fisher_exact([[a.get("Yes", 0), a.get("No", 0)], [b_.get("Yes", 0), b_.get("No", 0)]])
    w(f"  Fisher exact, 2022+ paid share NC+FL vs other: p={fp:.2f}")
    w("  NC/FL public entities recorded as paying: " + "; ".join(
        f"{r['Company Affected']} ({r.state_name} {r.year}, {r.Industry})"
        for _, r in r2[(r2.grp == 'NC+FL') & (r2.Ransom_Paid == 'Yes')].iterrows()))
    w("  Known-status share by year (all sectors): " +
      str((raw.Ransom_Paid != "Unknown").groupby(raw.year).mean().round(2).to_dict()))

    txt = "\n".join(lines)
    (OUT / "results.txt").write_text(txt)
    print(txt)
    make_figures(p, ri)


def make_figures(p, ri):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.4), dpi=150)
    # panel 1/2: covered vs business, treated state vs rest, annual, indexed to 2018-21 mean
    for ax, (st, (y, m, secs)) in zip(axes[:2], LAWS.items()):
        a = p.copy()
        a["grp"] = np.where(a.sector.isin(secs), "Covered public", np.where(a.sector == "Business", "Business", None))
        a = a[a.grp.notna() & (a.year <= 2024)]
        a["where"] = np.where(a.state_name == st, st, "Rest of US")
        s = a.groupby(["where", "grp", "year"]).attacks.sum().unstack("year")
        s = s.div(s.loc[:, 2018:2021].mean(axis=1), axis=0)
        sty = {("Covered public", st): ("#c0392b", "-"), ("Business", st): ("#c0392b", "--"),
               ("Covered public", "Rest of US"): ("#555", "-"), ("Business", "Rest of US"): ("#555", "--")}
        for (wh, g), row in s.iterrows():
            c, ls = sty[(g, wh)]
            ax.plot(row.index, row.values, color=c, ls=ls, marker="o", ms=3, label=f"{wh}: {g}")
        ax.axvline(y + (m - 1) / 12, color="k", lw=0.8, ls=":")
        ax.set_title(f"{st} ({' + '.join(secs)} covered)", fontsize=10)
        ax.set_ylabel("Attacks / 2018–21 avg")
        ax.legend(fontsize=7, frameon=False)
        ax.spines[["top", "right"]].set_visible(False)
    # panel 3: placebo distributions
    ax = axes[2]
    for st, col in zip(LAWS, ["#c0392b", "#2c7fb8"]):
        real, dist = ri[st]
        ax.hist(np.exp(dist.dropna().clip(-3, 3)), bins=25, alpha=0.45, color=col, label=f"Placebo states ({st} law)")
        ax.axvline(np.exp(real), color=col, lw=2, label=f"{st} actual IRR = {np.exp(real):.2f}")
    ax.axvline(1, color="k", lw=0.6)
    ax.set_xlabel("Triple-difference IRR (covered vs business)")
    ax.set_title("Actual vs placebo-state estimates", fontsize=10)
    ax.legend(fontsize=7, frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "ransom_ban_ddd.png")


if __name__ == "__main__":
    main()
