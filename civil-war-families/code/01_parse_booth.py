"""Parse Booth (1920), Records of Louisiana Confederate Soldiers, from archive.org OCR text.

Input : data/raw/booth/<identifier>.html  (archive.org full-text pages; public domain)
Output: data/built/la_soldiers.csv        (one row per roster entry)

Fields follow the handoff brief: soldier_id, name, state, regiment, company, enlistment_date,
enlistment_place, fate, date, source. Extra fields kept where the roster gives them
(rank, residence, birthplace, occupation, age at enlistment, marital status).
"""
import csv
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "booth"
OUT = ROOT / "data" / "built" / "la_soldiers.csv"

# archive.org identifiers in alphabetical (volume) order
PARTS = [
    ("recordsofl00loui", "v1"),
    ("recordsoflo00loui", "v2 pt1"),
    ("recordsoflouisi00loui", "v2 pt2"),
    ("recordsoflouis00loui", "v3 bk1 pt1"),
    ("recordsofloui00loui", "v3 bk1 pt2"),
    ("recordsoflou00loui", "v3 bk2 pt1"),
    ("recordsoflouisia00loui", "v3 bk2 pt2"),
]

UNIT_TOKEN = re.compile(
    r"\b(Co[.,]|Infty|Inf\b|Cav|Arty|Art\b|Regt|Battn|Batty|Mil\b|Pvt|Sergt|Corpl|Lt[.,]|Capt|"
    r"Surg|Musician|Col[.,]|Maj[.,]|Legion|Guards?|Zouaves|Rangers)",
    re.I,
)
START = re.compile(r"^([A-Z][A-Za-z'\-]{2,24}(?: [A-Z][a-z]+)?)[.,]\s+([A-Z(])")
NOT_SURNAME = {"Roll", "Rolls", "Present", "Absent", "Record", "Federal", "Miss", "Tenn", "Camp",
               "Orleans", "Moore", "Paroled", "Captured", "Transfd", "Sent", "Died", "Killed",
               "Hospl", "Prison", "Louis", "Island", "Point", "City", "March", "May", "June",
               "July", "April", "Sept", "Jan", "Feb", "Aug", "Oct", "Nov", "Dec", "Infty", "Regt"}
MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "jul": 7, "aug": 8,
    "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}
MONTH_RE = r"(Jan|Feb|Mar|March|Apr|April|May|June?|July?|Aug|Sept?|Oct|Nov|Dec)[a-z]*[.,]?"
# OCR mangles the year (1803, 18G2, 1N62 ...): accept 1 + three characters, read the last digit.
YEAR_RE = r"(1[0-9A-Za-z]{3})"
DATE_RE = re.compile(MONTH_RE + r"\s*(\d{1,2})?[a-z]{0,2}[.,]?\s*" + YEAR_RE)
OCR_DIGIT = str.maketrans({"l": "1", "I": "1", "O": "0", "o": "0", "G": "6", "S": "5", "N": "8", "B": "8"})


def war_year(tok):
    """Return 1861-1865 from an OCR'd year token, else None."""
    t = tok.translate(OCR_DIGIT)
    if len(t) == 4 and t[-1].isdigit():
        d = int(t[-1])
        if 1 <= d <= 5:
            return 1860 + d
    return None


def parse_date(text):
    m = DATE_RE.search(text)
    if not m:
        return ""
    y = war_year(m.group(3))
    if not y:
        return ""
    mo = MONTHS[m.group(1)[:3].lower()]
    day = m.group(2)
    return f"{y}-{mo:02d}-{int(day):02d}" if day and 1 <= int(day) <= 31 else f"{y}-{mo:02d}"


def load_text(identifier):
    t = (RAW / f"{identifier}.html").read_text(encoding="utf-8", errors="replace")
    i, j = t.find("<pre>"), t.rfind("</pre>")
    return html.unescape(t[i + 5 : j])


def split_entries(body):
    """Yield raw entry strings. An entry starts with 'Surname, Given' plus a rank or unit token.
    The roster is alphabetical, so a candidate start is kept only if its surname initial is within
    one letter of the running median initial of nearby candidates (screens out continuation lines)."""
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in body.split("\n")]
    lines = [ln for ln in lines if ln]
    cand = []
    for i, s in enumerate(lines):
        m = START.match(s)
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if m and UNIT_TOKEN.search((s + " " + nxt)[:110]) and m.group(1) not in NOT_SURNAME:
            cand.append((i, ord(m.group(1)[0])))
    starts = set()
    W = 100
    for k, (i, letter) in enumerate(cand):
        win = sorted(c[1] for c in cand[max(0, k - W) : k + W + 1])
        if abs(letter - win[len(win) // 2]) <= 1:
            starts.add(i)
    cur = []
    for i, s in enumerate(lines):
        if i in starts:
            if cur:
                yield " ".join(cur)
            cur = [s]
        elif cur:
            cur.append(s)
    if cur:
        yield " ".join(cur)


ARM = [
    (r"Cav", "Cav"), (r"H(?:vy|eavy)\.? ?Art|H\. ?A\b", "HvyArty"), (r"Art|Batty|Battery", "Arty"),
    (r"Mil", "Militia"), (r"Inf|lnf|lofty|Infty", "Inf"),
]


def norm_unit(u):
    """Standardise a unit string to e.g. '12 Inf', '1 Cav', 'Crescent Inf'."""
    u = re.sub(r"\(.*?\)", " ", u)
    u = re.sub(r"\bLa\b\.?|\bRegt\b\.?|\bVols?\b\.?", " ", u)
    arm = ""
    for pat, lab in ARM:
        if re.search(pat, u, re.I):
            arm = lab
            break
    battn = " Battn" if re.search(r"Battn|Battalion|Bn\b", u, re.I) else ""
    m = re.search(r"\b([0-9lIOS]{1,2})(?:st|nd|rd|th|lh|tb|ih)\b", u)
    if m:
        num = m.group(1).translate(OCR_DIGIT)
        if num.isdigit():
            return f"{int(num)}{battn} {arm}".strip()
    name = re.sub(r"Infty|Inf\b|Cav\w*|Arty|Art\b|Batty|Battn|Mil\w*|[.,]", " ", u)
    name = re.sub(r"\s+", " ", name).strip()
    return f"{name}{battn} {arm}".strip() if name else ""


DEATH_KIA = re.compile(r"\bKilled\b", re.I)
DEATH_DOW = re.compile(r"Died\W+(?:\w+\W+){0,3}?wounds|mortally wounded", re.I)
DEATH_ANY = re.compile(r"\b(Died|Dead|Deceased|Drowned)\b")
SURV = re.compile(
    r"Paroled|Surrendered|Discharged|Exchanged|Released|Took oath|Oath of Allegiance|Resigned|"
    r"Retired|Dropped|Transf|Deserted|Present",
    re.I,
)


def classify(entry):
    """Return (fate, fate_date, last_seen_year)."""
    years = [war_year(y) for y in re.findall(YEAR_RE, entry)]
    years = [y for y in years if y]
    last = max(years) if years else ""
    m = DEATH_DOW.search(entry)
    if m:
        return "died of wounds", parse_date(entry[m.start() : m.start() + 160]), last
    m = DEATH_KIA.search(entry)
    if m:
        return "killed", parse_date(entry[m.start() : m.start() + 120]), last
    m = DEATH_ANY.search(entry)
    if m:
        return "died of disease/other", parse_date(entry[m.start() : m.start() + 120]), last
    if SURV.search(entry):
        return "survived (no death recorded)", "", last
    return "unknown", "", last


def parse_entry(e):
    head = e[:220]
    m = re.match(r"^(.*?)[.,]\s+(.*?)(?=[.,]\s*(?:Pvt|Sergt|Corpl|Capt|Lt|\d|[A-Z][a-z]*\.? ?Co[.,]|Co[.,]))", head)
    name = (m.group(1) + ", " + m.group(2)).strip() if m else head.split(".")[0][:60]
    name = re.sub(r"\s+", " ", name)[:80]
    rank = ""
    mr = re.search(r"\b(Pvt|Sergt|Corpl|Capt|Lt|Major|Maj|Col|Musician|Surg\w*|Bugler|Drummer|Teamster)\b", head)
    if mr:
        rank = mr.group(1)
    company = ""
    mc = re.search(r"\bCo[.,]\s*([A-Z1l])[.,\s]", head)
    if mc:
        company = {"1": "I", "l": "I"}.get(mc.group(1), mc.group(1))
    # unit: text after the company (or rank) up to 'En.' or first sentence end
    start = mc.end() if mc else (mr.end() if mr else 0)
    tail = e[start : start + 120]
    mu = re.search(r"^(.*?)(?:\bEn\b|\bEn\.|Roll|Rolls|Federal|Appears|On |Present|Record)", tail)
    unit_raw = (mu.group(1) if mu else tail[:60]).strip(" .,")
    unit = norm_unit(unit_raw)
    en_date = en_place = ""
    me = re.search(r"\bEn[.,]\s+(.{0,90})", e)
    if me:
        seg = me.group(1)
        en_date = parse_date(seg)
        md = DATE_RE.search(seg)
        if md:
            place = seg[md.end() :]
            place = re.split(r"\.\s+(?=[A-Z][a-z])|Present|Roll", place)[0]
            en_place = place.strip(" .,")[:50]
    fate, fdate, last = classify(e)
    res = ""
    mres = re.search(r"\bRes[.,]+\s+((?:St\.\s*)?[^.]{2,40}?)(?:\s+Par\b|,\s*La|\.)", e)
    if mres:
        res = mres.group(1).strip(" ,")
    born = ""
    mb = re.search(r"\b[Bb]orn\s+([A-Z][A-Za-z ]{2,20})", e)
    if mb:
        born = mb.group(1).strip()
    occ = ""
    mo = re.search(r"occupation\s+([A-Za-z ]{3,25})", e)
    if mo:
        occ = mo.group(1).strip()
    age = ""
    ma = re.search(r"age when enlisted\s+(\d{2})", e)
    if ma:
        age = ma.group(1)
    marital = ""
    mm = re.search(r"\b(single|married)\b", e)
    if mm:
        marital = mm.group(1)
    return dict(
        name=name, rank=rank, state="LA", regiment=unit, regiment_raw=unit_raw[:60], company=company,
        enlistment_date=en_date, enlistment_place=en_place, fate=fate, date=fdate,
        last_year_on_record=last, residence=res, birthplace=born, occupation=occ,
        age_at_enlistment=age, marital=marital, entry_chars=len(e),
    )


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    rows, n = [], 0
    for ident, vol in PARTS:
        k = 0
        for e in split_entries(load_text(ident)):
            r = parse_entry(e)
            n += 1
            k += 1
            r["soldier_id"] = f"LA{n:06d}"
            r["source"] = f"Booth 1920 {vol} (archive.org/{ident})"
            rows.append(r)
        print(f"{vol:12s} {k:7d} entries", file=sys.stderr)
    cols = ["soldier_id", "name", "state", "regiment", "company", "enlistment_date",
            "enlistment_place", "fate", "date", "source", "rank", "regiment_raw",
            "last_year_on_record", "residence", "birthplace", "occupation", "age_at_enlistment",
            "marital", "entry_chars"]
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print(f"total {n} entries -> {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
