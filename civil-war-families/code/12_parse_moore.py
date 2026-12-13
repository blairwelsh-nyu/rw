"""Parse Moore (1882), Roster of North Carolina Troops in the War Between the States, from
archive.org OCR text (public domain).

Input : data/raw/moore/<identifier>.txt
Output: data/built/nc_soldiers.csv (one row per roster entry; names, not committed)

The roster is arranged by regiment and company. Each line is
  'Surname, First, e. July 11th, '61; Alexander co.; k. May 3d, '63, at Chancellorsville.'
(officers and NCOs are 'First Last, Rank, cm./e. ...'). Abbreviations: e. enlisted, cm. commissioned,
k. killed, w. wounded, d. died, dg. discharged, dt. deserted, pr. prisoner, p. promoted, tr. transferred,
m. missing, r. resigned.
"""
import csv, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/moore"
OUT = ROOT / "data/built/nc_soldiers.csv"
PARTS = [("rosternorthcaro00moorgoog", "v1"), ("rosterofnorthcar02nort", "v2"),
         ("rosterofnorthcar03moor", "v3"), ("rosterofnorthcar04moor", "v4")]
ORD = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9,
       "tenth": 10, "eleventh": 11, "twelfth": 12, "thirteenth": 13, "fourteenth": 14, "fifteenth": 15, "sixteenth": 16,
       "seventeenth": 17, "eighteenth": 18, "nineteenth": 19, "twentieth": 20, "thirtieth": 30, "fortieth": 40,
       "fiftieth": 50, "sixtieth": 60, "seventieth": 70, "eightieth": 80}
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80}
MONTHS = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
DATE = re.compile(r"(Jan|Feb|Mar|Mnr|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?,?\s*(\d{1,2}|[lI]\d?|\dl)?[a-z]{0,2}[.,]?\s*['*^\"‘’`]?\s?(6[1-5])\b")
START = re.compile(r"[,.]\s*(?:e|cm|c|fs)[.,]\s+(?=[A-Z'‘’*i]|\d)")
RANK = re.compile(r"\b(Captain|Capt|Lieut\w*|Sergeant|Sergt|Corporal|Corp|Musician|Colonel|Major|Surgeon|Adjutant|Chaplain|"
                  r"Quartermaster|Commissary|Ensign|Drummer|Bugler)\b", re.I)
RUNHEAD = re.compile(r"^(?:Company\s+(\S{1,2})|(.{3,40}?))\s*[—~\-–]+\s*(.{3,40}?)\s+(Regiment|Battalion)\.?\s*[\dIl]*\s*$", re.I)
REGHEAD = re.compile(r"^([A-Z][A-Z\- ]{3,30})\s+(REGIMENT|BATTALION)\b")
COMPANY = re.compile(r"^COMPANY\s+(\S{1,2})\.?\s*$", re.I)
ARMHEAD = re.compile(r"\b(INFANTRY|CAVALRY|ARTILLERY|RESERVES|SENIOR RESERVES|JUNIOR RESERVES|PARTISAN|SHARPSHOOTERS)\b")


import difflib
VOCAB = list(ORD) + list(TENS)


def ordinal(s):
    """'Twenty-Sixth' -> 26, tolerating OCR errors ('Tbirtieth'); returns '' if not an ordinal."""
    w = re.sub(r"[^a-z\- ]", "", s.lower()).replace(" ", "-").split("-")
    w = [x for x in w if x]
    w = [(difflib.get_close_matches(x, VOCAB, n=1, cutoff=0.72) or [x])[0] for x in w]
    if not w: return ""
    if len(w) == 1 and w[0] in ORD: return ORD[w[0]]
    if len(w) == 2 and w[0] in TENS and w[1] in ORD and ORD[w[1]] < 10: return TENS[w[0]] + ORD[w[1]]
    return ""


def pdate(seg):
    m = DATE.search(seg)
    if not m: return ""
    mo = MONTHS.get(m.group(1)[:3].lower().replace("mnr", "mar"), 0) or 3
    day = (m.group(2) or "").replace("l", "1").replace("I", "1")
    y = 1800 + int(m.group(3))
    return f"{y}-{mo:02d}-{int(day):02d}" if day.isdigit() and 1 <= int(day) <= 31 else f"{y}-{mo:02d}"


def fate(rem):
    r = " " + rem
    if re.search(r"\bd\.[^;]{0,40}\bof w\b|mortally w|\bd\. of w", r):
        m = re.search(r"\bd\.", r); return "died of wounds", pdate(r[m.start():m.start() + 60]) if m else ""
    m = re.search(r"(?<![a-z])k\.|\bkilled\b", r)
    if m: return "killed", pdate(r[m.start():m.start() + 60])
    m = re.search(r"(?<![a-zA-Z])d\.(?!\s*g)|\bdied\b", r)
    if m: return "died of disease/other", pdate(r[m.start():m.start() + 60])
    if re.search(r"[a-z]", rem): return "survived (no death recorded)", ""
    return "unknown", ""


def parse(entry, reg, arm, co, vol, n):
    m = START.search(entry[:90])
    if not m: return None
    namepart, rest = entry[:m.start()].strip(" ,.;"), entry[m.end():]
    rank = ""
    mr = RANK.search(namepart)
    if mr:
        rank = mr.group(1)
        nm = namepart[:mr.start()].strip(" ,.;0123456789stndrh")
        nm = re.sub(r",?\s*\d?(?:st|d|nd|rd|th)?\s*$", "", nm).strip(" ,")
        toks = nm.split()
        name = (toks[-1] + ", " + " ".join(toks[:-1])) if len(toks) >= 2 else nm
    else:
        name = namepart
    name = re.sub(r"\s+", " ", name)
    if not re.match(r"^[A-Za-z]", name) or len(name) < 4 or len(name) > 45: return None
    en = pdate(rest[:40])
    mc = re.search(r"([A-Z][A-Za-z]+(?:\s[A-Z][a-z]+)?)\s+(?:co|oo|CO|c0)\b[.,;]?", rest[:90])
    county = mc.group(1) if mc else ""
    rem = rest[mc.end():] if mc else (rest[DATE.search(rest[:40]).end():] if DATE.search(rest[:40]) else rest)
    f, fd = fate(rem)
    return dict(soldier_id=f"NC{n:06d}", name=name, state="NC", regiment=reg, arm=arm, company=co, enlistment_date=en,
                enlistment_place=county, fate=f, date=fd, source=f"Moore 1882 {vol}", rank=rank, remarks=rem.strip(" ;.")[:120])


def main():
    rows, n, lines_total, cand = [], 0, 0, 0
    for ident, vol in PARTS:
        reg, arm, co, cur = "", "", "", ""
        k0 = len(rows)

        def flush():
            nonlocal cur, n
            if cur:
                r = parse(cur, reg, arm, co, vol, n + 1)
                if r:
                    n += 1; rows.append(r)
            cur = ""
        for line in (RAW / f"{ident}.txt").read_text(encoding="utf-8", errors="replace").split("\n"):
            s = re.sub(r"\s+", " ", line).strip()
            if not s: continue
            lines_total += 1
            if re.search(r"North Carolina,? State Troops|State Troops\.?,?\s*\d*$", s, re.I) and len(s) < 60:
                continue   # page running head
            mh = RUNHEAD.match(s)
            if mh:
                num = ordinal(mh.group(3))
                unit = (f"{num} " if num else mh.group(3).title() + " ") + ("Battn" if mh.group(4).lower().startswith("b") else "Regt")
                reg = unit
                if not mh.group(1) and mh.group(2):   # battery or named company in a battalion
                    pass
                continue
            mg = REGHEAD.match(s)
            if mg and ordinal(mg.group(1)) != "":
                flush(); reg = f"{ordinal(mg.group(1))} " + ("Battn" if mg.group(2).startswith("B") else "Regt"); co = ""
                ma = ARMHEAD.search(s)
                if ma: arm = ma.group(1).title()
                continue
            ma = ARMHEAD.search(s)
            if ma and s.isupper() and len(s) < 60:
                arm = ma.group(1).title()
            mcpy = COMPANY.match(s)
            if mcpy:
                flush(); co = mcpy.group(1).upper().strip(".")[:1]; continue
            if s.isupper() and len(s) < 60 and re.search(r"BATTERY|COMPANY|GUARDS|RANGERS|ARTILLERY", s) and not START.search(s):
                flush(); co = s.title()[:30]; continue
            if s.isupper() or re.match(r"^(OFFICERS|PRIVATES|NON-COMMISSIONED)", s):
                flush(); continue
            if START.search(s[:90]):
                flush(); cand += 1; cur = s
            elif cur and len(cur) < 400:
                cur += " " + s
        flush()
        print(f"{vol}: {len(rows) - k0} entries", file=sys.stderr)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print(f"non-empty lines {lines_total} | candidate entry lines {cand} | parsed entries {n} -> {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
