"""Study A link test: Louisiana roster against the 1860 IPUMS 1% sample (public, with names).

Estimates (i) how often military-age white Louisiana men in 1860 match a roster entry by name,
(ii) the false-match rate, from the same match run on men living in other Southern states, and
(iii) for uniquely matched men, whether company death rates are predicted by 1860 household wealth.

Input : data/built/la_soldiers_loo.csv, data/built/la_soldiers.csv, data/raw/ipums/samples_1860_1870_names__*.csv.gz
Output: output/studyA_link_test.txt, output/studyA_census_balance.csv   (aggregates only)
        data/built/la_linked_1pct.csv                                   (individual; not committed)
"""
from pathlib import Path
import glob, re
import numpy as np, pandas as pd, jellyfish
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
out = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)

def clean(s):
    return re.sub(r"[^A-Z ]", "", str(s).upper()).strip()

# ---------- roster ----------
r = pd.read_csv(ROOT / "data/built/la_soldiers.csv", dtype=str).fillna("")
loo = pd.read_csv(ROOT / "data/built/la_soldiers_loo.csv", dtype=str).fillna("").set_index("soldier_id")
nm = r.name.str.split(",", n=1, expand=True)
r["last"] = nm[0].map(clean)
r["first"] = nm[1].fillna("").str.replace(r"\(.*", "", regex=True).map(clean)
r = r[(r["last"].str.len() >= 3) & (r["first"].str.len() >= 1)].copy()
r["f1"] = r["first"].str.split().str[0]
r["nys"] = r["last"].map(jellyfish.nysiis)
by_nys = {k: g for k, g in r.groupby("nys")}
say("roster entries with usable name:", len(r))

def first_ok(a, b):
    """First names compatible: equal/near-equal, or initial match when either side is an initial."""
    if not a or not b: return False
    if len(a) == 1 or len(b) == 1: return a[0] == b[0]
    return a == b or jellyfish.jaro_winkler_similarity(a, b) >= 0.90

def match(last, first):
    g = by_nys.get(jellyfish.nysiis(last))
    if g is None: return []
    f1 = first.split()[0] if first else ""
    ok = [(jellyfish.jaro_winkler_similarity(last, l) >= 0.92) and first_ok(f1, f) for l, f in zip(g["last"], g["f1"])]
    return list(g.soldier_id[ok])

# ---------- census 1860 1% ----------
c = pd.read_csv(glob.glob(str(ROOT / "data/raw/ipums/samples_1860_1870_names__*.csv.gz"))[0], dtype=str)
c = c[c.YEAR == "1860"].copy()
for v in ["AGE", "REALPROP", "PERSPROP"]:
    c[v] = pd.to_numeric(c[v], errors="coerce")
c["wealth"] = c.REALPROP.fillna(0) + c.PERSPROP.fillna(0)
c["hh_wealth"] = c.groupby(["STATEFIP", "SERIAL"]).wealth.transform("sum")
c["hh_real"] = c.groupby(["STATEFIP", "SERIAL"]).REALPROP.transform("sum")
c["last"] = c.NAMELAST.map(clean); c["first"] = c.NAMEFRST.map(clean)
men = c[(c.SEX == "1") & (c.RACE == "1") & c.AGE.between(13, 45) & (c["last"].str.len() >= 3) & (c["first"].str.len() >= 1)].copy()
men["ids"] = [match(l, f) for l, f in zip(men["last"], men["first"])]
men["n_match"] = men.ids.map(len)
# a man can appear in the roster more than once (several units); count distinct roster name strings
name_of = r.set_index("soldier_id")[["last", "first"]].agg(" ".join, axis=1)
men["n_names"] = men.ids.map(lambda ids: len({name_of[i] for i in ids}))
men["la"] = (men.STATEFIP == "22").astype(int)

la, pl = men[men.la == 1], men[men.la == 0]
say("\nWhite men aged 13-45 in the 1860 1% sample: Louisiana", len(la), "| other ten Confederate states (placebo)", len(pl))
for lab, f in [("any roster match", lambda d: d.n_match >= 1), ("exactly one roster name", lambda d: d.n_names == 1)]:
    a, b = f(la).mean(), f(pl).mean()
    say(f"  {lab:26s} Louisiana {a:.3f} | placebo {b:.3f} | difference {a - b:.3f}")
uniq = la[la.n_names == 1]
fp = (pl.n_names == 1).mean()
say("  uniquely matched Louisiana men:", len(uniq), "| implied share that are false matches: %.2f" % (fp / (la.n_names == 1).mean()))
# soldier-side link rate: sample is 1%, so scale by 100
n_vol = int((~r.regiment.str.contains("Militia")).sum())
say("\nSoldier-side link rate (unique matches x 100 / roster entries):")
say("  gross: %.1f%% of all entries | net of false matches: %.1f%%" % (
    100 * len(uniq) * 100 / len(r), 100 * len(uniq) * 100 * (1 - fp / (la.n_names == 1).mean()) / len(r)))
say("  (the roster counts the same man once per unit, so entries overstate men)")

# ---------- balance on linked men ----------
uniq = uniq.copy()
uniq["sid"] = uniq.ids.map(lambda ids: next((i for i in ids if i in loo.index), None))
k = uniq.dropna(subset=["sid"]).join(loo[["company_id", "n_co", "loo_death_rate", "loo_combat_rate", "regiment"]], on="sid")
for v in ["n_co", "loo_death_rate", "loo_combat_rate"]:
    k[v] = pd.to_numeric(k[v], errors="coerce")
k = k[k.n_co >= 30].copy()
k["ln_wealth"] = np.log1p(k.hh_wealth); k["owns_land"] = (k.hh_real > 0).astype(int)
k["farm"] = (k.FARM == "2").astype(int); k["foreign"] = (pd.to_numeric(k.BPL) >= 150).astype(int)
k["new_orleans"] = (k.COUNTYICP == "710").astype(int)
k.drop(columns=["ids"]).to_csv(ROOT / "data/built/la_linked_1pct.csv", index=False)
say("\nLinked men in companies of 30+ (balance sample):", len(k), "| companies:", k.company_id.nunique())
rows = []
for y, ylab in [("loo_death_rate", "all deaths"), ("loo_combat_rate", "combat deaths")]:
    k["y"] = (k[y] - k[y].mean()) / k[y].std()
    for x in ["ln_wealth", "owns_land", "farm", "foreign", "AGE", "new_orleans"]:
        k["x"] = (k[x] - k[x].mean()) / k[x].std()
        for spec, f in [("raw", "y ~ x"), ("parish FE", "y ~ x + C(COUNTYICP)")]:
            m = smf.ols(f, k).fit(cov_type="cluster", cov_kwds={"groups": k.company_id})
            rows.append(dict(outcome=ylab, trait=x, spec=spec, coef=m.params["x"], se=m.bse["x"], p=m.pvalues["x"], n=len(k)))
    m = smf.ols("y ~ ln_wealth + owns_land + farm + foreign + AGE + C(COUNTYICP)", k).fit()
    jt = m.f_test("ln_wealth = owns_land = farm = foreign = AGE = 0")
    say(f"  joint F-test, {ylab}, parish FE: F={float(jt.fvalue):.2f} p={float(jt.pvalue):.3f}")
res = pd.DataFrame(rows); res.to_csv(ROOT / "output/studyA_census_balance.csv", index=False)
say(res.round(3).to_string(index=False))
(ROOT / "output/studyA_link_test.txt").write_text("\n".join(out) + "\n")
