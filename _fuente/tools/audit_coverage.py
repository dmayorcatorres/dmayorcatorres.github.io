"""Coverage audit: every record of the LaTeX CV and of the CvLAC (OCR text) vs. the built site.

Usage (private sources live in private/, which is git-ignored):
    python3 tools/audit_coverage.py _site private/cv_raw.json private/cvlac_ocr.txt [-v]
cv_raw.json comes from the LaTeX CV (see docs/06); cvlac_ocr.txt from `tesseract -l spa` over the CvLAC PDF."""
import json, re, sys, unicodedata, pathlib
from html.parser import HTMLParser

SITE = pathlib.Path(sys.argv[1]); RAW = json.load(open(sys.argv[2])); OCR = open(sys.argv[3], encoding="utf-8").read()

class T(HTMLParser):
    def __init__(s): super().__init__(); s.t = []; s.skip = False
    def handle_starttag(s, tag, a): s.skip = tag in ("script", "style")
    def handle_endtag(s, tag): s.skip = False
    def handle_data(s, d):
        if not s.skip: s.t.append(d)

def norm(x):
    x = unicodedata.normalize("NFD", x.lower()); x = "".join(c for c in x if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", x).strip()

site = []
for f in SITE.rglob("*.html"):
    p = T(); p.feed(f.read_text(encoding="utf-8")); site.append(norm(" ".join(p.t)))
for f in (SITE / "assets/docs").glob("*.txt"): site.append(norm(f.read_text()))
S = " " + " ".join(site) + " "
STOP = set("de la el en y a los las del para por con un una al se mediante uso the of and for in on to using a an".split())

def covered(title, k=4):
    w = [t for t in norm(title).split() if t not in STOP and len(t) > 1]
    if len(w) < k: return (" ".join(w) in S), 1.0
    sh = [" ".join(w[i:i + k]) for i in range(len(w) - k + 1)]
    # shingle must appear (stopwords removed) — compare against stopword-free site
    return None, sh

S2 = " " + " ".join(t for t in S.split() if t not in STOP) + " "
def score(title, k=3):
    w = [t for t in norm(title).split() if t not in STOP and len(t) > 1]
    if not w: return 1.0
    if len(w) <= k: return 1.0 if (" " + " ".join(w) + " ") in S2 else 0.0
    sh = [" ".join(w[i:i + k]) for i in range(len(w) - k + 1)]
    return sum(1 for s in sh if s in S2) / len(sh)

items = []
def add(src, sec, title):
    title = re.sub(r"\s+elaborad[oa] por .*$", "", title or "").strip()
    if len(norm(title)) > 8: items.append((src, sec, title))

pick = {"03_education": [1, 5], "04_teaching_experience": [1, 2], "05_professional_experience": [1, 2], "06_research_experience": [3],
        "07_advisor": [1], "08_dissertations": [2], "08_01_evaluation commites": [1, 3], "09_awards": [1], "10_invited_talks": [3],
        "11_01_theses": [1], "11_02_journals": [3], "11_03_bookchapter": [3], "11_05_notes": [3], "11_06_paperconference": [3], "11_07_technical": [1]}
for f, idx in pick.items():
    for e in RAW[f]:
        a = e["a"]
        if e["kind"] == "cvitem":
            for part in re.split(r";\s*", a[1]): add("tex", f, re.sub(r"\(\d{4}\)\.?$", "", part))
        else:
            for i in idx:
                if i < len(a): add("tex", f, a[i])

o = OCR.replace("\n", " ")
for m in re.finditer(r"DAGOBERTO MAYORCA TORRES\s+(.{20,260}?)\s+(?:Universidad|UNIVERSIDAD|Corporaci|UNIR|Estado:|UNIVERSIDAD ICESI)", o): add("cvlac", "trabajos", m.group(1))
for m in re.finditer(r"T[ií]tulo:\s*(.{10,260}?)\s+Tipo de trabajo", o): add("cvlac", "jurado", m.group(1))
for m in re.finditer(r"Nombre del producto:\s*[\"'”“]?(.{10,220}?)\s+Tipo de producto", o): add("cvlac", "eventos-producto", m.group(1))
for m in re.finditer(r"Nombre del evento:\s*(.{8,200}?)\s+Tipo de evento", o): add("cvlac", "eventos", m.group(1))
for m in re.finditer(r"DAGOBERTO MAYORCA TORRES(?:,\s*[A-ZÁÉÍÓÚÑ ]+)*,\s*(.{10,220}?),\s*Nombre comercial", o): add("cvlac", "prototipos/software", m.group(1))
for m in re.finditer(r"[\"“]([^\"”]{15,260})[\"”]\s*\.?\s*(?:En:|una|Una|Investigaci|experiencias|Experiencias)", o): add("cvlac", "artículos/capítulos", m.group(1))
for m in re.finditer(r"Reconocimientos(.{0,2500}?)Cursos de corta", o):
    for r in re.findall(r"[•«*]?\s*([A-ZÁÉÍÓÚ][^,]{6,90}),\s*(?:Universidad|UNIVERSIDAD)", m.group(1)): add("cvlac", "reconocimientos", r)
for m in re.finditer(r"Proyectos(.*)", o):
    for r in re.findall(r"Tipo de proyecto:\s*[^ ]+ y desarrollo\s+(.{10,200}?)\s+Inicio:", m.group(1)): add("cvlac", "proyectos", r)

res = []
for src, sec, t in items:
    res.append((score(t), src, sec, t))
miss = [r for r in res if r[0] < 0.5]
from collections import Counter
tot = Counter((r[1], r[2]) for r in res); bad = Counter((r[1], r[2]) for r in miss)
print(f"{len(res)} registros, {len(res) - len(miss)} cubiertos, {len(miss)} sin cubrir\n")
for k in sorted(tot): print(f"{k[0]:6} {k[1]:30} {tot[k]-bad[k]:>3}/{tot[k]}")
if "-v" in sys.argv:
    print()
    for s, src, sec, t in sorted(miss, key=lambda r: (r[1], r[2])): print(f"{s:.2f} {src:5} {sec:26} {t[:150]}")

