"""Build one file of 1880 and 1900 outcomes for all linked Black males in South Carolina in 1870.

Input : data/built/sc1870_black_men.csv.gz, data/raw/ipums/fc1880_us__*.csv.gz, fc1900_us__*.csv.gz
Output: data/built/sc_linked_outcomes.csv.gz (individual level; not committed)
"""
from pathlib import Path
import glob
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOUTH = {1, 5, 12, 13, 22, 28, 37, 45, 47, 48, 51}
b = pd.read_csv(ROOT / "data/built/sc1870_black_men.csv.gz", dtype={"HISTID": str, "histid_1880": str, "histid_1900": str})
for yr, cols in [(1880, ["STATEFIP", "COUNTYICP", "AGE", "RACE", "LIT", "OCCSCORE", "FARM"]),
                 (1900, ["STATEFIP", "COUNTYICP", "AGE", "RACE", "LIT", "OCCSCORE", "FARM", "OWNERSHP"])]:
    b[f"histid_{yr}"] = b[f"histid_{yr}"].str.upper()
    want = set(b[f"histid_{yr}"].dropna())
    keep = []
    for ch in pd.read_csv(glob.glob(str(ROOT / f"data/raw/ipums/fc{yr}_us__*.csv.gz"))[0], usecols=["HISTID"] + cols,
                          dtype={"HISTID": str}, chunksize=3_000_000):
        ch["HISTID"] = ch.HISTID.str.upper()
        keep.append(ch[ch.HISTID.isin(want)])
    x = pd.concat(keep).drop_duplicates("HISTID").rename(columns={c: f"{c}_{yr}" for c in cols}).rename(columns={"HISTID": f"histid_{yr}"})
    b = b.merge(x, on=f"histid_{yr}", how="left")
    ok = b[f"RACE_{yr}"] == 2          # drop links to non-Black records (false matches)
    b[f"left_county_{yr}"] = np.where(ok, ((b[f"COUNTYICP_{yr}"] != b.COUNTYICP) | (b[f"STATEFIP_{yr}"] != 45)).astype(float), np.nan)
    b[f"left_sc_{yr}"] = np.where(ok, (b[f"STATEFIP_{yr}"] != 45).astype(float), np.nan)
    b[f"left_south_{yr}"] = np.where(ok, (~b[f"STATEFIP_{yr}"].isin(SOUTH)).astype(float), np.nan)
    b[f"literate_{yr}"] = np.where(ok & (b[f"LIT_{yr}"] > 0), (b[f"LIT_{yr}"] == 4).astype(float), np.nan)
    b[f"occscore_{yr}"] = np.where(ok & (b[f"OCCSCORE_{yr}"] > 0), b[f"OCCSCORE_{yr}"], np.nan)
    b[f"farm_{yr}"] = np.where(ok, (b[f"FARM_{yr}"] == 2).astype(float), np.nan)
b["owns_home_1900"] = np.where((b.RACE_1900 == 2) & (b.OWNERSHP_1900 == 1), 1.0, np.where((b.RACE_1900 == 2) & (b.OWNERSHP_1900 == 2), 0.0, np.nan))
b.to_csv(ROOT / "data/built/sc_linked_outcomes.csv.gz", index=False)
print(len(b), "rows;", int(b.left_county_1880.notna().sum()), "valid 1880 links;", int(b.left_county_1900.notna().sum()), "valid 1900 links")
