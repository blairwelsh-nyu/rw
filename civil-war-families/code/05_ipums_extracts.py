"""Submit, poll and download IPUMS USA extracts through the API.

The API key is read from the environment variable IPUMS_API_KEY and never written to disk.
Extract files go to data/raw/ipums/ (ignored by git; IPUMS data may not be redistributed).
Usage: python3 code/05_ipums_extracts.py submit | status | download
"""
import json, os, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/raw/ipums"
BASE = "https://api.ipums.org/extracts"
Q = "?collection=usa&version=2"
SOUTH = ["01", "05", "12", "13", "22", "28", "37", "45", "47", "48", "51"]


def call(url, payload=None):
    req = urllib.request.Request(url, data=json.dumps(payload).encode() if payload else None,
                                 headers={"Authorization": os.environ["IPUMS_API_KEY"], "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def spec(desc, samples, variables, states=None):
    v = {k: {} for k in variables}
    if states:
        v["STATEFIP"] = {"caseSelections": {"general": states}}
    return {"description": desc, "dataStructure": {"rectangular": {"on": "P"}}, "dataFormat": "csv",
            "samples": {s: {} for s in samples}, "variables": v}


EXTRACTS = {
    # 1% samples with name strings, former Confederate states: soldier-to-1860 link test
    "samples_1860_1870_names": spec("cwf: 1860/1870 1% samples with names, South", ["us1860a", "us1870a"],
        ["STATEFIP", "COUNTYICP", "NAMELAST", "NAMEFRST", "AGE", "SEX", "RACE", "BPL", "RELATE", "OCC1950",
         "REALPROP", "PERSPROP", "LIT", "SCHOOL", "FARM"], SOUTH),
    # 1870 full count, South Carolina: base population for the habeas corpus boundary design
    "fc1870_sc": spec("cwf: 1870 full count, South Carolina", ["us1870c"],
        ["STATEFIP", "COUNTYICP", "HISTID", "AGE", "SEX", "RACE", "BPL", "RELATE", "OCC1950", "OCCSCORE",
         "REALPROP", "PERSPROP", "LIT", "SCHOOL", "FARM"], ["45"]),
    # 1880 and 1900 full counts, national, minimal variables: outcomes for linked men wherever they moved
    "fc1880_us": spec("cwf: 1880 full count, outcomes", ["us1880e"],
        ["STATEFIP", "COUNTYICP", "HISTID", "AGE", "SEX", "RACE", "OCC1950", "OCCSCORE", "LIT", "FARM", "RELATE"]),
    "fc1900_us": spec("cwf: 1900 full count, outcomes", ["us1900m"],
        ["STATEFIP", "COUNTYICP", "HISTID", "AGE", "SEX", "RACE", "OCC1950", "OCCSCORE", "LIT", "FARM", "OWNERSHP", "RELATE"]),
    # 1940 full count, Black males only: outcomes for sons and grandsons (education, wages, home ownership)
    "fc1940_black_males": {**spec("cwf: 1940 full count, Black males, outcomes", ["us1940b"],
        ["STATEFIP", "COUNTYICP", "HISTID", "AGE", "BPL", "EDUC", "INCWAGE", "OCCSCORE", "OWNERSHP", "LABFORCE", "URBAN"]),
        "variables": {**{k: {} for k in ["STATEFIP", "COUNTYICP", "HISTID", "AGE", "BPL", "EDUC", "INCWAGE", "OCCSCORE",
                                         "OWNERSHP", "LABFORCE", "URBAN"]},
                      "RACE": {"caseSelections": {"general": ["2"]}}, "SEX": {"caseSelections": {"general": ["1"]}}}},
    # 1870 full count, Black population of the eleven former Confederate states: wider Study B sample
    "fc1870_south_black": {**spec("cwf: 1870 full count, Black population, South", ["us1870c"], []),
        "variables": {**{k: {} for k in ["COUNTYICP", "HISTID", "AGE", "SEX", "BPL", "RELATE", "OCC1950", "OCCSCORE",
                                         "REALPROP", "PERSPROP", "LIT", "SCHOOL", "FARM"]},
                      "STATEFIP": {"caseSelections": {"general": SOUTH}}, "RACE": {"caseSelections": {"general": ["2"]}}}},
    # 1860 and 1870 full counts, white population of the six hearing states: county "missing men" measure
    **{f"fc{y}_six_white": {**spec(f"cwf: {y} full count, white population, six states", [smp], []),
        "variables": {**{k: {} for k in ["COUNTYICP", "AGE", "SEX", "BPL"]},
                      "STATEFIP": {"caseSelections": {"general": ["01", "12", "13", "28", "37", "45"]}},
                      "RACE": {"caseSelections": {"general": ["1"]}}}}
       for y, smp in [(1860, "us1860c"), (1870, "us1870c")]},
}
LOG = OUT / "extracts.json"

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    cmd = sys.argv[1]
    log = json.loads(LOG.read_text()) if LOG.exists() else {}
    if cmd == "submit":
        for name, sp in EXTRACTS.items():
            if name in log:
                continue
            try:
                r = call(BASE + Q, sp)
                log[name] = r["number"]
                print(name, "-> extract", r["number"], r["status"])
            except urllib.error.HTTPError as e:
                print(name, "FAILED", e.code, e.read().decode()[:600])
        LOG.write_text(json.dumps(log, indent=1))
    elif cmd in ("status", "download"):
        for name, num in log.items():
            r = call(f"{BASE}/{num}{Q}")
            print(name, num, r["status"])
            if cmd == "download" and r["status"] == "completed":
                for kind, link in r["downloadLinks"].items():
                    if kind not in ("data", "basicCodebook"):
                        continue
                    dest = OUT / f"{name}__{link['url'].rsplit('/', 1)[-1]}"
                    if dest.exists():
                        continue
                    req = urllib.request.Request(link["url"], headers={"Authorization": os.environ["IPUMS_API_KEY"]})
                    with urllib.request.urlopen(req, timeout=3600) as resp, open(dest, "wb") as fh:
                        while chunk := resp.read(1 << 20):
                            fh.write(chunk)
                    print("   saved", dest.name, dest.stat().st_size)
