"""County counts of witnesses and reported attacks in the South Carolina volumes (3-5) of the
1871-72 congressional Klan hearings (public domain; OCR text from archive.org).

Each testimony block starts 'NAME (colored) sworn and examined'. A block is assigned to a county
from the first county named in the opening of the testimony, else from the town where the
sub-committee sat. A block counts as a first-person attack report if the witness says he or she
was whipped, shot, beaten or otherwise attacked.

Output: data/built/aggregate/klan_hearings_sc_by_county.csv (counts only; no names)
"""
import html, re
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SC = {"Abbeville": 10, "Anderson": 70, "Barnwell": 110, "Beaufort": 130, "Charleston": 190, "Chester": 230,
      "Chesterfield": 250, "Clarendon": 270, "Colleton": 290, "Darlington": 310, "Edgefield": 370, "Fairfield": 390,
      "Georgetown": 430, "Greenville": 450, "Horry": 510, "Kershaw": 550, "Lancaster": 570, "Laurens": 590,
      "Lexington": 630, "Marion": 670, "Marlboro": 690, "Newberry": 710, "Oconee": 730, "Orangeburg": 750,
      "Pickens": 770, "Richland": 790, "Spartanburg": 830, "Sumter": 850, "Union": 870, "Williamsburg": 890, "York": 910}
TOWN = {"SPARTANBURG": "Spartanburg", "UNIONVILLE": "Union", "UNION": "Union", "YORKVILLE": "York", "LIMESTONE": "Spartanburg"}
ATTACK = re.compile(r"whipped me|whip me|beat me|shot me|shot at me|struck me|hit me|they hung me|took me out|"
                    r"dragged me|knocked me|cut me|stripped me|burned my|killed my (?:husband|son|father|brother)", re.I)
HEAD = re.compile(r"\n\s*([A-Z][A-Z.' -]{4,45}?)\s*(\((?:colored|col'd)\))?,?\s*sworn\s+and\s+examined", re.I)
TOWNLINE = re.compile(r"\n\s*([A-Z]{4,}[A-Z ]*),\s*SOUTH\s+CAROLINA,\s*[A-Z][a-z]+\s+\d", re.M)

rows = []
for n in ("03", "04", "05"):
    t = (ROOT / f"data/raw/public/klan_hearings/v{n}.html").read_text(encoding="utf-8", errors="replace")
    b = re.sub(r"[ \t]+", " ", html.unescape(t[t.find("<pre>") + 5 : t.rfind("</pre>")]))
    heads = list(HEAD.finditer(b))
    towns = [(m.start(), m.group(1).strip()) for m in TOWNLINE.finditer(b)]
    for i, m in enumerate(heads):
        blk = b[m.end() : heads[i + 1].start() if i + 1 < len(heads) else len(b)]
        town = next((tw for pos, tw in reversed(towns) if pos < m.start()), "")
        county = ""
        mc = re.search(r"\b(" + "|".join(SC) + r")(?:gh)? (?:County|District)", blk[:3000])
        if mc:
            county = mc.group(1)
        else:
            county = next((v for k, v in TOWN.items() if k in town.upper()), "")
        rows.append(dict(volume=n, town=town.title(), county=county, colored=int(bool(m.group(2))),
                         attack=int(bool(ATTACK.search(blk))), chars=len(blk)))
d = pd.DataFrame(rows)
print("testimony blocks:", len(d), "| marked colored:", int(d.colored.sum()), "| first-person attack reports:", int(d.attack.sum()),
      "| no county assigned:", int((d.county == "").sum()))
print(d.groupby("town").size().sort_values(ascending=False).head(8).to_dict())
g = d[d.county != ""].groupby("county").agg(witnesses=("attack", "size"), black_witnesses=("colored", "sum"),
                                            attack_reports=("attack", "sum"),
                                            black_attack_reports=("attack", lambda a: int((a * d.loc[a.index, "colored"]).sum()))).reset_index()
g["COUNTYICP"] = g.county.map(SC)
full = pd.DataFrame({"county": list(SC), "COUNTYICP": list(SC.values())}).merge(g.drop(columns="COUNTYICP"), on="county", how="left").fillna(0)
(ROOT / "data/built/aggregate").mkdir(parents=True, exist_ok=True)
full.to_csv(ROOT / "data/built/aggregate/klan_hearings_sc_by_county.csv", index=False)
print(full.sort_values("attack_reports", ascending=False).head(14).to_string(index=False))
