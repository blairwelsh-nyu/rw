"""Study A link test, second pass: name plus parish of residence.

Roster entries that record a residence parish are matched to 1860 1% sample men in the same parish.
False-match rate comes from a permutation placebo: each census man is given another man's parish.
Output: output/studyA_link_test_parish.txt
"""
from pathlib import Path
import glob, re
import numpy as np, pandas as pd, jellyfish

ROOT = Path(__file__).resolve().parents[1]
PAR = ("Acadia Allen Ascension Assumption Avoyelles Beauregard Bienville Bossier Caddo Calcasieu Caldwell Cameron "
       "Catahoula Claiborne Concordia DeSoto EastBatonRouge EastCarroll EastFeliciana Evangeline Franklin Grant Iberia "
       "Iberville Jackson Jefferson JeffersonDavis Lafayette Lafourche LaSalle Lincoln Livingston Madison Morehouse "
       "Natchitoches Orleans Ouachita Plaquemines PointeCoupee Rapides RedRiver Richland Sabine StBernard StCharles "
       "StHelena StJames StJohntheBaptist StLandry StMartin StMary StTammany Tangipahoa Tensas Terrebonne Union "
       "Vermilion Vernon Washington Webster WestBatonRouge WestCarroll WestFeliciana Winn").split()
CODE = {p.lower(): str((2 * i + 1) * 10) for i, p in enumerate(PAR)}   # ICPSR county code = FIPS x 10
CITY = {"neworleans": "710", "batonrouge": "330", "shreveport": "170", "alexandria": "790", "monroe": "730",
        "opelousas": "970", "stjohn": "950", "pointcoupee": "770", "pointecoupe": "770", "carroll": "350",
        "feliciana": "", "stmartins": "990"}

def parish(res):
    k = re.sub(r"[^a-z]", "", res.lower().replace("- ", "").replace("xew", "new"))
    if k in CODE: return CODE[k]
    for d in (CITY, CODE):
        for name, code in d.items():
            if len(name) >= 5 and name in k: return code
    return ""

def clean(s): return re.sub(r"[^A-Z ]", "", str(s).upper()).strip()

r = pd.read_csv(ROOT / "data/built/la_soldiers.csv", dtype=str).fillna("")
nm = r.name.str.split(",", n=1, expand=True)
r["last"] = nm[0].map(clean); r["f1"] = nm[1].fillna("").str.replace(r"\(.*", "", regex=True).map(clean).str.split().str[0].fillna("")
r["par"] = r.residence.map(parish)
out = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)
say("roster entries:", len(r), "| with a residence:", int((r.residence != "").sum()), "| mapped to a parish:", int((r.par != "").sum()))
# Companies were raised locally: give every member the company's modal residence parish when at
# least 5 members record one and the mode covers at least half of them.
r["own_par"] = r.par
vol = ~r.regiment.str.contains("Militia") & (r.regiment != "") & (r.company != "")
r["company_id"] = np.where(vol, r.regiment + " / " + r.company, "")
g = r[(r.company_id != "") & (r.par != "")].groupby("company_id").par
home = g.agg(lambda x: x.mode().iloc[0])[(g.size() >= 5) & (g.agg(lambda x: x.value_counts(normalize=True).iloc[0]) >= 0.5)]
r["par"] = np.where(r.par != "", r.par, r.company_id.map(home).fillna(""))
say("companies with an inferred home parish:", len(home), "| entries with own or company parish:", int((r.par != "").sum()),
    "| share of home parishes that are Orleans: %.2f" % (home == "710").mean())
rp = r[(r.par != "") & (r["last"].str.len() >= 3) & (r.f1 != "")].copy()
rp["nys"] = rp["last"].map(jellyfish.nysiis)
idx = {k: g for k, g in rp.groupby(["par", "nys"])}

def first_ok(a, b):
    if len(a) == 1 or len(b) == 1: return a[0] == b[0]
    return a == b or jellyfish.jaro_winkler_similarity(a, b) >= 0.90

def nmatch(last, f1, par):
    g = idx.get((par, jellyfish.nysiis(last)))
    if g is None or not f1: return 0
    return len({(l, f) for l, f in zip(g["last"], g.f1) if jellyfish.jaro_winkler_similarity(last, l) >= 0.92 and first_ok(f1, f)})

c = pd.read_csv(glob.glob(str(ROOT / "data/raw/ipums/samples_1860_1870_names__*.csv.gz"))[0], dtype=str)
m = c[(c.YEAR == "1860") & (c.STATEFIP == "22") & (c.SEX == "1") & (c.RACE == "1")].copy()
m["AGE"] = m.AGE.astype(int); m = m[m.AGE.between(13, 45)]
m["last"] = m.NAMELAST.map(clean); m["f1"] = m.NAMEFRST.map(clean).str.split().str[0].fillna("")
m = m[(m["last"].str.len() >= 3) & (m.f1 != "")]
say("census parishes covered by the roster mapping: %.2f of men" % m.COUNTYICP.isin(set(rp.par)).mean())
true = np.array([nmatch(l, f, p) for l, f, p in zip(m["last"], m.f1, m.COUNTYICP)])
rng = np.random.default_rng(7); fake = []
for _ in range(20):
    perm = rng.permutation(m.COUNTYICP.values)
    fake.append(np.mean([nmatch(l, f, p) == 1 for l, f, p in zip(m["last"], m.f1, perm)]))
u, f = (true == 1).mean(), float(np.mean(fake))
say(f"Louisiana white men 13-45 in the 1% sample: {len(m)}")
say(f"  unique name-and-parish match: {u:.3f} ({int((true == 1).sum())} men) | placebo (shuffled parish): {f:.3f}")
say(f"  implied false-match share among unique matches: {f / u:.2f}" if u else "  no matches")
say(f"  unique matches x 100 / roster entries with a parish: {100 * (true == 1).sum() * 100 / len(rp):.1f}%")
say(f"  unique matches x 100 / all roster entries: {100 * (true == 1).sum() * 100 / len(r):.1f}%")
# stricter placebo: every man is given a parish different from his own; shown separately by New Orleans
pars = m.COUNTYICP.values
def other(p):
    q = p
    while q == p: q = pars[rng.integers(len(pars))]
    return q
fake2 = np.zeros(len(m))
for _ in range(20):
    fake2 += np.array([nmatch(l, f, other(p)) == 1 for l, f, p in zip(m["last"], m.f1, pars)])
fake2 /= 20
for lab, sel in [("New Orleans", pars == "710"), ("rest of Louisiana", pars != "710"), ("all", pars == pars)]:
    u2, f2 = (true[sel] == 1).mean(), fake2[sel].mean()
    say(f"  {lab:18s} men {sel.sum():5d} | unique match {u2:.3f} | wrong-parish placebo {f2:.3f} | false share {f2 / u2:.2f}")
(ROOT / "output/studyA_link_test_parish.txt").write_text("\n".join(out) + "\n")
