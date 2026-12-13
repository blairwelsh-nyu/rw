"""Study A link test for North Carolina: Moore's roster against the 1860 IPUMS 1% sample (with names).

Match rule: surname (NYSIIS block, Jaro-Winkler >= 0.92) and compatible first name, within the county the
soldier enlisted from (own county, else the company's modal county). Two placebos give the false-match
rate: the same men assigned a different NC county, and men living in other Confederate states assigned a
random NC county. For uniquely linked men, company death rates are regressed on 1860 household traits.

Output: output/studyA_nc_link_test.txt, output/studyA_nc_census_balance.csv (aggregates)
        data/built/nc_linked_1pct.csv (individual; not committed)
"""
from pathlib import Path
import glob, re, difflib
import numpy as np, pandas as pd, jellyfish
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
NC = ("Alamance Alexander Alleghany Anson Ashe Avery Beaufort Bertie Bladen Brunswick Buncombe Burke Cabarrus Caldwell "
      "Camden Carteret Caswell Catawba Chatham Cherokee Chowan Clay Cleveland Columbus Craven Cumberland Currituck Dare "
      "Davidson Davie Duplin Durham Edgecombe Forsyth Franklin Gaston Gates Graham Granville Greene Guilford Halifax "
      "Harnett Haywood Henderson Hertford Hoke Hyde Iredell Jackson Johnston Jones Lee Lenoir Lincoln McDowell Macon "
      "Madison Martin Mecklenburg Mitchell Montgomery Moore Nash NewHanover Northampton Onslow Orange Pamlico Pasquotank "
      "Pender Perquimans Person Pitt Polk Randolph Richmond Robeson Rockingham Rowan Rutherford Sampson Scotland Stanly "
      "Stokes Surry Swain Transylvania Tyrrell Union Vance Wake Warren Washington Watauga Wayne Wilkes Wilson Yadkin Yancey").split()
CODE = {c.lower(): str((2 * i + 1) * 10) for i, c in enumerate(NC)}
out = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)
def clean(s): return re.sub(r"[^A-Z ]", "", str(s).upper()).strip()
_cache = {}
def county_code(c):
    k = re.sub(r"[^a-z]", "", c.lower())
    if k not in _cache:
        m = difflib.get_close_matches(k, list(CODE), n=1, cutoff=0.8) if len(k) >= 4 else []
        _cache[k] = CODE[m[0]] if m else ""
    return _cache[k]

# ---------- roster ----------
r = pd.read_csv(ROOT / "data/built/nc_soldiers_loo.csv", dtype=str).fillna("")
nm = r.name.str.split(",", n=1, expand=True)
r["last"] = nm[0].map(clean); r["f1"] = nm[1].fillna("").map(clean).str.split().str[0].fillna("")
r["own"] = r.enlistment_place.map(county_code)
g = r[r.own != ""].groupby("company_id").own
home = g.agg(lambda x: x.mode().iloc[0])[(g.size() >= 5) & (g.agg(lambda x: x.value_counts(normalize=True).iloc[0]) >= 0.5)]
r["cty"] = np.where(r.own != "", r.own, r.company_id.map(home).fillna(""))
say("roster entries in analysis sample:", len(r), "| own county mapped:", int((r.own != "").sum()),
    "| own or company county:", int((r.cty != "").sum()))
rp = r[(r.cty != "") & (r["last"].str.len() >= 3) & (r.f1 != "")].copy()
rp["nys"] = rp["last"].map(jellyfish.nysiis)
idx = {k: v for k, v in rp.groupby(["cty", "nys"])}
codes = sorted(set(rp.cty))

def first_ok(a, b):
    if len(a) == 1 or len(b) == 1: return a[0] == b[0]
    return a == b or jellyfish.jaro_winkler_similarity(a, b) >= 0.90
def matches(last, f1, cty):
    gg = idx.get((cty, jellyfish.nysiis(last)))
    if gg is None or not f1: return []
    return [(sid, l + " " + f) for sid, l, f in zip(gg.soldier_id, gg["last"], gg.f1)
            if jellyfish.jaro_winkler_similarity(last, l) >= 0.92 and first_ok(f1, f)]
def uniq(last, f1, cty):
    m = matches(last, f1, cty)
    return m[0][0] if len({x[1] for x in m}) == 1 else None

# ---------- census ----------
c = pd.read_csv(glob.glob(str(ROOT / "data/raw/ipums/samples_1860_1870_names__*.csv.gz"))[0], dtype=str)
c = c[c.YEAR == "1860"].copy()
for v in ["AGE", "REALPROP", "PERSPROP"]: c[v] = pd.to_numeric(c[v], errors="coerce")
c["hh_wealth"] = (c.REALPROP.fillna(0) + c.PERSPROP.fillna(0)).groupby([c.STATEFIP, c.SERIAL]).transform("sum")
c["hh_real"] = c.REALPROP.fillna(0).groupby([c.STATEFIP, c.SERIAL]).transform("sum")
c["last"] = c.NAMELAST.map(clean); c["f1"] = c.NAMEFRST.map(clean).str.split().str[0].fillna("")
men = c[(c.SEX == "1") & (c.RACE == "1") & c.AGE.between(13, 45) & (c["last"].str.len() >= 3) & (c.f1 != "")].copy()
nc, oth = men[men.STATEFIP == "37"].copy(), men[men.STATEFIP != "37"].copy()
say("census counties covered by roster:", "%.2f" % nc.COUNTYICP.isin(codes).mean())
nc["sid"] = [uniq(l, f, p) for l, f, p in zip(nc["last"], nc.f1, nc.COUNTYICP)]
rng = np.random.default_rng(11)
pars = nc.COUNTYICP.values
def other(p):
    q = p
    while q == p: q = pars[rng.integers(len(pars))]
    return q
wrong = np.mean([np.mean([uniq(l, f, other(p)) is not None for l, f, p in zip(nc["last"], nc.f1, pars)]) for _ in range(10)])
oth_rate = np.mean([np.mean([uniq(l, f, pars[rng.integers(len(pars))]) is not None for l, f in zip(oth["last"], oth.f1)]) for _ in range(3)])
u = nc.sid.notna().mean()
say(f"\nWhite men aged 13-45 in the 1860 1% sample: North Carolina {len(nc)} | other Confederate states {len(oth)}")
say(f"  unique name-and-county match: {u:.3f} ({int(nc.sid.notna().sum())} men)")
say(f"  placebo, same men in a wrong NC county: {wrong:.3f} | false share {wrong / u:.2f}")
say(f"  placebo, men from other states in a random NC county: {oth_rate:.3f} | false share {oth_rate / u:.2f}")
k = int(nc.sid.notna().sum())
say(f"\nSoldier-side link rate (unique matches x 100 / roster entries): gross {100 * k * 100 / len(r):.1f}% "
    f"| net of false matches {100 * k * 100 * (1 - wrong / u) / len(r):.1f}% to {100 * k * 100 * (1 - oth_rate / u) / len(r):.1f}%")
say(f"  per entry with a county: gross {100 * k * 100 / len(rp):.1f}%   (bar in the brief: about 15%)")

# ---------- balance ----------
loo = r.set_index("soldier_id")
L = nc.dropna(subset=["sid"]).join(loo[["company_id", "n_co", "loo_death_rate", "loo_combat_rate", "fate", "enlistment_date"]], on="sid")
for v in ["n_co", "loo_death_rate", "loo_combat_rate"]: L[v] = pd.to_numeric(L[v], errors="coerce")
L = L[L.n_co >= 30].copy()
L["ln_wealth"] = np.log1p(L.hh_wealth); L["owns_land"] = (L.hh_real > 0).astype(int); L["farm"] = (L.FARM == "2").astype(int)
L["age"] = L.AGE; L["en_year"] = L.enlistment_date.str[:4].replace("", "none")
L.to_csv(ROOT / "data/built/nc_linked_1pct.csv", index=False)
say(f"\nBalance sample: {len(L)} uniquely linked men in {L.company_id.nunique()} companies of 30+, {L.COUNTYICP.nunique()} counties")
rows = []
for y, ylab in [("loo_death_rate", "all deaths"), ("loo_combat_rate", "combat deaths")]:
    L["y"] = (L[y] - L[y].mean()) / L[y].std()
    for x in ["ln_wealth", "owns_land", "farm", "age"]:
        L["x"] = (L[x] - L[x].mean()) / L[x].std()
        for spec, f in [("raw", "y ~ x"), ("county FE", "y ~ x + C(COUNTYICP)"), ("county FE + enlistment year", "y ~ x + C(COUNTYICP) + C(en_year)")]:
            m = smf.ols(f, L).fit(cov_type="cluster", cov_kwds={"groups": L.company_id})
            rows.append(dict(outcome=ylab, trait=x, spec=spec, coef=m.params["x"], se=m.bse["x"], p=m.pvalues["x"], n=len(L)))
    m = smf.ols("y ~ ln_wealth + owns_land + farm + age + C(COUNTYICP) + C(en_year)", L).fit(cov_type="cluster", cov_kwds={"groups": L.company_id})
    jt = m.wald_test("ln_wealth = 0, owns_land = 0, farm = 0, age = 0", use_f=True, scalar=True)
    say(f"  joint test, {ylab}, county FE + enlistment year: F={float(jt.statistic):.2f} p={float(jt.pvalue):.3f}")
res = pd.DataFrame(rows); res.to_csv(ROOT / "output/studyA_nc_census_balance.csv", index=False)
say(res.round(3).to_string(index=False))
(ROOT / "output/studyA_nc_link_test.txt").write_text("\n".join(out) + "\n")
