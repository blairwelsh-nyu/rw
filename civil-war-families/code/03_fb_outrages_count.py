"""Count incident records and named victims in the freedmensbureau.com outrage transcriptions.

Input : data/raw/fb/*.htm (volunteer transcriptions of NARA RG 105; pages are not committed)
Output: data/built/fb_incidents.csv                     (record level, names; NOT committed)
        data/built/aggregate/fb_outrages_by_state.csv   (counts only)
The pages are semi-structured "Label : value." records; labels differ by page, so the victim
field is found from a list of label variants. Counts are a first-pass estimate, not a clean file.
"""
import html, re
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
VICTIM = (r"(?:Name of Person injured|Name of party injured|Name of Person Murdered|Person injured|"
          r"Persons? Assaulted|Victim Assaulted|Victim|Injured|Against whom|On whom committed|Names)")
REC = re.compile(r"(?<![A-Za-z] )" + VICTIM + r"\s*:\s*(.{1,120}?)(?=\s+[A-Z][A-Za-z' ]{2,40}\s*:|\n|$)")
COUNTY = re.compile(r"(?:County(?: offense committed)?|Where|Place [Ww]here? committed|Locality|Place)\s*:\s*([^.:\n]{2,60})")
GENERIC = re.compile(r"unknown|not known|freedm[ae]n\b|freed ?(?:wo)?m[ae]n|col'?d (?:wo)?man|negro|a (?:boy|girl|man|woman)|"
                     r"blank|child of|wife of|\bseveral\b|^\W*$", re.I)
FULLNAME = re.compile(r"[A-Z][A-Za-z'.]+\s+(?:[A-Z]\.?\s+)?[A-Z][A-Za-z']{2,}")


def text(fn):
    x = fn.read_text(encoding="latin-1")
    i = x.find("<h1")
    x = x[i:] if i > 0 else x
    x = re.sub(r"<script.*?</script>|<style.*?</style>", "", x, flags=re.S | re.I)
    x = re.sub(r"<br ?/?>|</p>|</tr>|</div>", "\n", x, flags=re.I)
    x = html.unescape(re.sub(r"<[^>]+>", " ", x))
    return re.sub(r"[ \t\xa0]+", " ", x)


rows = []
for fn in sorted((ROOT / "data/raw/fb").glob("*__*.htm")):
    state = fn.name.split("__")[0]
    if "index" in fn.name or "arrests" in fn.name or "prison" in fn.name:
        continue
    t = text(fn)
    for para in t.split("\n"):
        for m in REC.finditer(para):
            v = m.group(1).strip(" .")
            c = COUNTY.search(para)
            rows.append(dict(state=state, page=fn.name, victim=v, place=c.group(1).strip() if c else "",
                             named=int(bool(FULLNAME.search(v)) and not GENERIC.search(v)),
                             black=int(bool(re.search(r"col'?d|colored|freed|black|negro", para[:600], re.I)))))
d = pd.DataFrame(rows)
d.to_csv(ROOT / "data/built/fb_incidents.csv", index=False)
agg = d.groupby("state").agg(pages=("page", "nunique"), records=("victim", "size"), named_victims=("named", "sum"),
                             with_place=("place", lambda s: int((s != "").sum()))).reset_index()
agg.loc[len(agg)] = ["TOTAL", d.page.nunique(), len(d), int(d.named.sum()), int((d.place != "").sum())]
agg.to_csv(ROOT / "data/built/aggregate/fb_outrages_by_state.csv", index=False)
print(agg.to_string(index=False))
pg = d.groupby("page").size()
# unlabeled pages: table rows (Louisiana lists) and paragraphs (lists and narrative letters)
for f in sorted((ROOT / "data/raw/fb").glob("*__*.htm")):
    if f.name in pg.index or "index" in f.name:
        continue
    x = f.read_text(encoding="latin-1")
    print("  unlabeled %-45s table rows %4d  paragraphs %4d" % (f.name, max(0, len(re.findall(r"<tr", x, re.I)) - 2), len(re.findall(r"<p[ >]", x, re.I))))
allp = [f.name for f in (ROOT / "data/raw/fb").glob("*__*.htm")]
print("pages with zero structured records (narrative letters, affidavits):", len([p for p in allp if p not in pg.index]))
