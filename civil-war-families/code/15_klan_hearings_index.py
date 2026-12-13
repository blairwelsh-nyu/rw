"""County index of Klan violence from the 1871-72 congressional hearings (13 volumes, public domain).

For each of the six states with testimony volumes, count how often each county is named, and how
often it is named within 300 characters of a violence word (whipped, killed, shot, Ku-Klux ...).
This is a text-mention index, not an incident count: it reflects where the committee took
testimony and whom it called as well as where violence happened.

Input : data/raw/public/klan_hearings/vNN.html, data/raw/public/census/national_county.txt
Output: data/built/aggregate/klan_hearings_county_index.csv (counts only)
"""
import html, re
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
VOLS = {"NC": ["02"], "SC": ["03", "04", "05"], "GA": ["06", "07"], "AL": ["08", "09", "10"], "MS": ["11", "12"], "FL": ["13"]}
VIOL = re.compile(r"whip|kill|murder|shot|hung|hanged|ku[- ]?klux|outrage|disguise|raid|beat", re.I)
fips = pd.read_csv(ROOT / "data/raw/public/census/national_county.txt", header=None, dtype=str,
                   names=["st", "statefip", "cfips", "name", "cls"])
fips["county"] = fips.name.str.replace(r" (County|Parish)$", "", regex=True)
rows = []
for st, vols in VOLS.items():
    text = ""
    for n in vols:
        t = (ROOT / f"data/raw/public/klan_hearings/v{n}.html").read_text(encoding="utf-8", errors="replace")
        text += re.sub(r"\s+", " ", html.unescape(t[t.find("<pre>") + 5 : t.rfind("</pre>")]))
    for _, c in fips[fips.st == st].iterrows():
        nm = re.escape(c.county).replace(r"\ ", r"\s+")
        pat = re.compile(r"\b" + nm + r"(?:gh|ugh)?\s+(?:County|District)\b|\bcounty\s+of\s+" + nm + r"\b", re.I)
        hits = [m.start() for m in pat.finditer(text)]
        viol = sum(1 for h in hits if VIOL.search(text[max(0, h - 300) : h + 300]))
        rows.append(dict(state=st, STATEFIP=int(c.statefip), COUNTYICP=int(c.cfips) * 10, county=c.county,
                         mentions=len(hits), violent_mentions=viol, volume_chars=len(text)))
d = pd.DataFrame(rows)
d.to_csv(ROOT / "data/built/aggregate/klan_hearings_county_index.csv", index=False)
print(d.groupby("state").agg(counties=("county", "size"), named=("mentions", lambda x: int((x > 0).sum())),
                             mentions=("mentions", "sum"), violent=("violent_mentions", "sum")))
for st in VOLS:
    top = d[d.state == st].sort_values("violent_mentions", ascending=False).head(12)
    print(st, "|", ", ".join(f"{r.county} {r.violent_mentions}" for r in top.itertuples()))
