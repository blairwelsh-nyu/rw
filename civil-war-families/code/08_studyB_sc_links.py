"""Study B, South Carolina habeas corpus boundary: sample, link rates and 1870 balance.

Input : data/raw/ipums/fc1870_sc__*.csv.gz, data/raw/clp/crosswalk_1870_{1880,1900}.csv (public, CC0)
Output: data/built/sc1870_black_men.parquet-like csv (individual; not committed)
        output/studyB_sc_link_rates.csv, output/studyB_sc_balance.csv (aggregates)
"""
from pathlib import Path
import glob
import numpy as np, pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
TREATED = {830: "Spartanburg", 910: "York", 870: "Union", 230: "Chester", 590: "Laurens", 710: "Newberry",
           390: "Fairfield", 570: "Lancaster", 250: "Chesterfield"}
ADJ = {450: "Greenville", 10: "Abbeville", 370: "Edgefield", 630: "Lexington", 790: "Richland", 550: "Kershaw",
       310: "Darlington", 690: "Marlboro", 70: "Anderson"}   # adjacency from memory; to be checked on an 1870 map
MARION = 670

d = pd.read_csv(glob.glob(str(ROOT / "data/raw/ipums/fc1870_sc__*.csv.gz"))[0], dtype={"HISTID": str})
d["HISTID"] = d.HISTID.str.upper()
d["hh_real"] = d.groupby("SERIAL").REALPROP.transform("sum")
d["hh_pers"] = d.groupby("SERIAL").PERSPROP.transform("sum")
d["group"] = np.select([d.COUNTYICP.isin(TREATED), d.COUNTYICP.isin(ADJ), d.COUNTYICP == MARION],
                       ["treated", "adjacent", "marion"], "rest of SC")
b = d[(d.RACE == 2) & (d.SEX == 1)].copy()
ids = set(b.HISTID)
for yr in (1880, 1900):
    hits = []
    for ch in pd.read_csv(ROOT / f"data/raw/clp/crosswalk_1870_{yr}.csv", dtype=str, chunksize=2_000_000,
                          usecols=["histid_1870", f"histid_{yr}", "abe_nysiis_standard"]):
        ch = ch[ch.abe_nysiis_standard == "1"]
        ch = ch[ch.histid_1870.str.upper().isin(ids)]
        hits.append(ch)
    x = pd.concat(hits); x["histid_1870"] = x.histid_1870.str.upper()
    x = x.drop_duplicates("histid_1870")
    b = b.merge(x[["histid_1870", f"histid_{yr}"]], left_on="HISTID", right_on="histid_1870", how="left").drop(columns="histid_1870")
    b[f"linked_{yr}"] = b[f"histid_{yr}"].notna().astype(int)
b["literate"] = np.where(b.AGE >= 10, (b.LIT == 4).astype(float), np.nan)
b["in_school"] = np.where(b.AGE.between(6, 17), (b.SCHOOL == 2).astype(float), np.nan)
b["farm"] = (b.FARM == 2).astype(float)
b["hh_owns_land"] = (b.hh_real > 0).astype(float)
b["hh_any_property"] = ((b.hh_real + b.hh_pers) > 0).astype(float)
b["occscore"] = np.where((b.AGE >= 18) & (b.OCCSCORE > 0), b.OCCSCORE, np.nan)
b["age"] = b.AGE
b.to_csv(ROOT / "data/built/sc1870_black_men.csv.gz", index=False)

lr = b.groupby("group").agg(black_males=("HISTID", "size"), boys_0_17=("AGE", lambda a: int((a <= 17).sum())),
                            linked_1880=("linked_1880", "mean"), linked_1900=("linked_1900", "mean"),
                            n_linked_1880=("linked_1880", "sum"), n_linked_1900=("linked_1900", "sum")).reset_index()
tot = pd.DataFrame([dict(group="all SC", black_males=len(b), boys_0_17=int((b.AGE <= 17).sum()), linked_1880=b.linked_1880.mean(),
                         linked_1900=b.linked_1900.mean(), n_linked_1880=b.linked_1880.sum(), n_linked_1900=b.linked_1900.sum())])
lr = pd.concat([lr, tot]); lr.to_csv(ROOT / "output/studyB_sc_link_rates.csv", index=False)
print(lr.round(3).to_string(index=False))
w = d[(d.RACE == 1) & (d.SEX == 1)]
print("for comparison, white males in SC:", len(w))

# balance: treated vs adjacent, county-clustered; and linked vs not linked
s = b[b.group.isin(["treated", "adjacent"])].copy()
s["T"] = (s.group == "treated").astype(int)
rows = []
for v in ["literate", "in_school", "farm", "hh_owns_land", "hh_any_property", "occscore", "age", "linked_1880", "linked_1900"]:
    for lab, dd in [("all Black males", s), ("linked to 1880", s[s.linked_1880 == 1])]:
        q = dd.dropna(subset=[v])
        m = smf.ols(f"{v} ~ T", q).fit(cov_type="cluster", cov_kwds={"groups": q.COUNTYICP})
        rows.append(dict(variable=v, sample=lab, adjacent_mean=m.params["Intercept"], treated_minus_adjacent=m.params["T"],
                         se=m.bse["T"], p=m.pvalues["T"], n=len(q)))
for v in ["literate", "in_school", "farm", "hh_owns_land", "occscore", "age"]:
    q = s.dropna(subset=[v])
    m = smf.ols(f"{v} ~ linked_1880", q).fit(cov_type="cluster", cov_kwds={"groups": q.COUNTYICP})
    rows.append(dict(variable=v, sample="linked minus unlinked (1880)", adjacent_mean=m.params["Intercept"],
                     treated_minus_adjacent=m.params["linked_1880"], se=m.bse["linked_1880"], p=m.pvalues["linked_1880"], n=len(q)))
bal = pd.DataFrame(rows); bal.to_csv(ROOT / "output/studyB_sc_balance.csv", index=False)
print(bal.round(3).to_string(index=False))
