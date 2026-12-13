"""Six-state panel for Study B: Black males in 1870 (AL, FL, GA, MS, NC, SC), linked to 1880 and
1900, and their co-resident sons in 1900 linked to 1940. Public data only.

Input : data/raw/ipums/fc1870_south_black__*.csv.gz, fc1880_us__*, fc1900_us__*, fc1940_black_males__*
        data/raw/clp/crosswalk_1870_1880.csv, crosswalk_1870_1900.csv, crosswalk_1900_1940.csv
Output: data/built/south_fathers.csv.gz, data/built/south_sons_1940.csv.gz (individual; not committed)
"""
from pathlib import Path
import glob
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
STATES = [1, 12, 13, 28, 37, 45]
SOUTH = {1, 5, 12, 13, 22, 28, 37, 45, 47, 48, 51}
g = lambda pat: glob.glob(str(ROOT / "data/raw/ipums" / pat))[0]

d = pd.read_csv(g("fc1870_south_black__*.csv.gz"), dtype={"HISTID": str})
d = d[d.STATEFIP.isin(STATES)]
d["hh_real"] = d.groupby(["STATEFIP", "SERIAL"]).REALPROP.transform("sum")
b = d[d.SEX == 1].drop(columns=["YEAR", "SAMPLE", "HHWT", "GQ", "PERWT", "RELATED", "RACED", "BPLD", "VERSIONHIST"], errors="ignore").copy()
b["HISTID"] = b.HISTID.str.upper()
del d
ids = set(b.HISTID)
print("Black males 1870, six states:", len(b))


def xwalk(a, z, want):
    hits = []
    for ch in pd.read_csv(ROOT / f"data/raw/clp/crosswalk_{a}_{z}.csv", dtype=str, chunksize=2_000_000,
                          usecols=[f"histid_{a}", f"histid_{z}", "abe_nysiis_standard"]):
        ch = ch[ch.abe_nysiis_standard == "1"]
        ch[f"histid_{a}"] = ch[f"histid_{a}"].str.upper()
        hits.append(ch[ch[f"histid_{a}"].isin(want)])
    x = pd.concat(hits).drop_duplicates(f"histid_{a}")
    x[f"histid_{z}"] = x[f"histid_{z}"].str.upper()
    return x[[f"histid_{a}", f"histid_{z}"]]


def pull(pat, want, cols, extra=None):
    keep, ex = [], []
    for ch in pd.read_csv(g(pat), usecols=["HISTID"] + cols, dtype={"HISTID": str}, chunksize=3_000_000):
        ch["HISTID"] = ch.HISTID.str.upper()
        keep.append(ch[ch.HISTID.isin(want)])
        if extra is not None:
            ex.append(ch[extra(ch)])
    return pd.concat(keep).drop_duplicates("HISTID"), (pd.concat(ex) if ex else None)


for yr in (1880, 1900):
    x = xwalk(1870, yr, ids)
    b = b.merge(x, left_on="HISTID", right_on="histid_1870", how="left").drop(columns="histid_1870")
    b[f"linked_{yr}"] = b[f"histid_{yr}"].notna().astype(int)
x80, _ = pull("fc1880_us__*.csv.gz", set(b.histid_1880.dropna()), ["STATEFIP", "COUNTYICP", "RACE", "LIT", "OCCSCORE", "FARM"])
b = b.merge(x80.rename(columns={c: c + "_1880" for c in x80.columns if c != "HISTID"}).rename(columns={"HISTID": "histid_1880"}), on="histid_1880", how="left")
x00, _ = pull("fc1900_us__*.csv.gz", set(b.histid_1900.dropna()), ["SERIAL", "STATEFIP", "COUNTYICP", "RACE", "LIT", "OCCSCORE", "FARM", "OWNERSHP", "RELATE"])
b = b.merge(x00.rename(columns={c: c + "_1900" for c in x00.columns if c != "HISTID"}).rename(columns={"HISTID": "histid_1900"}), on="histid_1900", how="left")
for yr in (1880, 1900):
    ok = b[f"RACE_{yr}"] == 2
    b[f"valid_{yr}"] = ok.astype(int)
    b[f"left_county_{yr}"] = np.where(ok, ((b[f"COUNTYICP_{yr}"] != b.COUNTYICP) | (b[f"STATEFIP_{yr}"] != b.STATEFIP)).astype(float), np.nan)
    b[f"left_state_{yr}"] = np.where(ok, (b[f"STATEFIP_{yr}"] != b.STATEFIP).astype(float), np.nan)
    b[f"left_south_{yr}"] = np.where(ok, (~b[f"STATEFIP_{yr}"].isin(SOUTH)).astype(float), np.nan)
    b[f"literate_{yr}"] = np.where(ok & (b[f"LIT_{yr}"] > 0), (b[f"LIT_{yr}"] == 4).astype(float), np.nan)
    b[f"occscore_{yr}"] = np.where(ok & (b[f"OCCSCORE_{yr}"] > 0), b[f"OCCSCORE_{yr}"], np.nan)
b["owns_home_1900"] = np.where((b.valid_1900 == 1) & b.OWNERSHP_1900.isin([1, 2]), (b.OWNERSHP_1900 == 1).astype(float), np.nan)
b.to_csv(ROOT / "data/built/south_fathers.csv.gz", index=False)
print("valid links 1880:", int(b.valid_1880.sum()), "| 1900:", int(b.valid_1900.sum()))

# sons: Black males recorded as child of the head in the 1900 household of a linked man who is head
heads = b[(b.valid_1900 == 1) & (b.RELATE_1900 == 1)][["HISTID", "SERIAL_1900", "STATEFIP", "COUNTYICP", "AGE", "LIT", "hh_real", "FARM"]]
heads = heads.rename(columns={"HISTID": "father_histid_1870", "STATEFIP": "f_state_1870", "COUNTYICP": "f_county_1870",
                              "AGE": "f_age_1870", "LIT": "f_lit_1870", "hh_real": "f_hh_real_1870", "FARM": "f_farm_1870"})
serials = set(heads.SERIAL_1900)
_, kids = pull("fc1900_us__*.csv.gz", set(), ["SERIAL", "AGE", "SEX", "RACE", "RELATE", "LIT"],
               extra=lambda ch: ch.SERIAL.isin(serials) & (ch.RELATE == 3) & (ch.SEX == 1) & (ch.RACE == 2))
sons = kids.rename(columns={"HISTID": "histid_1900", "AGE": "age_1900", "LIT": "lit_1900"}).merge(heads, left_on="SERIAL", right_on="SERIAL_1900")
print("sons found in 1900 households of linked heads:", len(sons), "| fathers with a son:", sons.father_histid_1870.nunique())
x = xwalk(1900, 1940, set(sons.histid_1900))
sons = sons.merge(x, on="histid_1900", how="left")
x40, _ = pull("fc1940_black_males__*.csv.gz", set(sons.histid_1940.dropna()), ["STATEFIP", "COUNTYICP", "AGE", "EDUC", "INCWAGE", "OCCSCORE", "OWNERSHP", "URBAN"])
sons = sons.merge(x40.rename(columns={c: c + "_1940" for c in x40.columns if c != "HISTID"}).rename(columns={"HISTID": "histid_1940"}), on="histid_1940", how="left")
sons["valid_1940"] = sons.STATEFIP_1940.notna().astype(int)      # the 1940 extract holds Black males only
sons.to_csv(ROOT / "data/built/south_sons_1940.csv.gz", index=False)
print("sons linked to 1940 (crosswalk):", int(sons.histid_1940.notna().sum()), "| found as Black male in 1940:", int(sons.valid_1940.sum()))
