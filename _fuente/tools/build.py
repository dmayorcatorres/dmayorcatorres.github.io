#!/usr/bin/env python3
"""
Static site generator for dagoberto-mayorca.com
------------------------------------------------
Zero dependencies (Python 3.9+ standard library only).

    python3 _fuente/tools/build.py --publish   # writes the site at the repository root (what GitHub Pages serves)
    python3 _fuente/tools/build.py --serve     # preview build in _fuente/_site, served on http://localhost:8000
    python3 _fuente/tools/build.py --serve --borradores   # same, including notes marked «status: borrador»

Content lives in ./content (JSON + HTML fragments). Static assets live in ./static.
Nothing in ./_site should be edited by hand: it is regenerated on every build.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import html
import json
import math
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
STATIC = ROOT / "static"
OUT = ROOT / "_site"
LANGS = ("es", "en")
BUILD_DATE = _dt.date.today().isoformat()


# --------------------------------------------------------------------------- data
def load(name):
    """Read a content file; on a syntax error, explain where it is in plain Spanish (most edits happen on github.com)."""
    text = (CONTENT / name).read_text(encoding="utf-8")
    try:
        return json.loads(text)
    except json.JSONDecodeError as err:
        lines = text.splitlines()
        ctx = "\n".join(f"  {i + 1:>4} | {lines[i]}" for i in range(max(0, err.lineno - 3), min(len(lines), err.lineno + 1)))
        raise SystemExit(
            f"\nERROR en _fuente/content/{name}, línea {err.lineno}, columna {err.colno}: {err.msg}\n{ctx}\n"
            "Causas habituales: falta una coma entre dos bloques { … }, sobra una coma antes de } o ], "
            "comillas sin cerrar o comillas tipográficas (“ ”) en lugar de \" \". Vea _fuente/docs/07-guia-de-edicion.md.\n")


def validate():
    """Catch the most likely editing mistakes before any page is written."""
    probs = []
    types = set(I18N["es"]["pub_types"])
    for i, p in enumerate(PUBS, 1):
        for k in ("id", "type", "year", "title", "authors", "topics"):
            if k not in p: probs.append(f"publications.json, publicación n.º {i} («{p.get('title', '?')[:50]}»): falta el campo «{k}»")
        if p.get("type") not in types: probs.append(f"publications.json, publicación n.º {i}: «type» debe ser uno de {sorted(types)}")
        if not isinstance(p.get("year"), int): probs.append(f"publications.json, publicación n.º {i}: «year» debe ser un número sin comillas, p. ej. 2027")
    ids = [p.get("id") for p in PUBS]
    for d in sorted({x for x in ids if ids.count(x) > 1}): probs.append(f"publications.json: el «id» «{d}» está repetido")
    for i, t in enumerate(ACT["talks"], 1):
        if t.get("kind") not in ("invited", "talk", "poster", "organization"): probs.append(f"activities.json, ponencia n.º {i}: «kind» debe ser invited, talk, poster u organization")
        if not re.match(r"^\d{4}(-\d{2}){0,2}$", str(t.get("date", ""))): probs.append(f"activities.json, ponencia n.º {i}: «date» debe tener la forma AAAA-MM o AAAA-MM-DD")
        if t.get("video") and not str(t["video"]).startswith("https://"): probs.append(f"activities.json, ponencia n.º {i}: «video» debe empezar por https://")
    for i, x in enumerate(SUP["supervision"], 1):
        if x.get("level") not in ("master", "undergrad"): probs.append(f"supervision.json, trabajo n.º {i}: «level» debe ser master o undergrad")
        if not isinstance(x.get("year"), int): probs.append(f"supervision.json, trabajo n.º {i}: «year» debe ser un número sin comillas")
    start = PROFILE.get("current_role", {}).get("start")
    if start and not re.match(r"^\d{4}(-\d{2})?$", str(start)): probs.append("profile.json: «current_role.start» debe tener la forma AAAA-MM, p. ej. \"2026-12\"")
    if probs:
        raise SystemExit("\nHay que corregir el contenido antes de generar el sitio:\n- " + "\n- ".join(probs) + "\n")


I18N = load("i18n.json")
PROFILE = load("profile.json")
PUBS = load("publications.json")
PROJECTS = load("projects.json")
TIMELINE = load("timeline.json")
RESEARCH = load("research.json")
TEACHING = load("teaching.json")
SUP = load("supervision.json")
ACT = load("activities.json")
ROUTES = I18N["routes"]
DRAFTS = "--borradores" in sys.argv and "--publish" not in sys.argv   # drafts only ever appear in the local preview


def md_inline(t):
    t = e(t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\*\w])\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', t)
    return t


def md_to_html(md):
    """Small Markdown subset for notes: ## / ### headings, paragraphs, - and 1. lists, > quotes, **bold**, *italics*, `code`, [links](url)."""
    out, para, lst, kind = [], [], [], None
    def flush():
        nonlocal para, lst, kind
        if para: out.append(f"<p>{md_inline(' '.join(para))}</p>"); para = []
        if lst: out.append(f"<{kind}>" + "".join(f"<li>{md_inline(i)}</li>" for i in lst) + f"</{kind}>"); lst = []; kind = None
    for line in md.splitlines():
        st = line.strip()
        if not st: flush(); continue
        m = re.match(r"^(#{2,3})\s+(.*)", st)
        if m: flush(); lvl = len(m.group(1)); out.append(f"<h{lvl}>{md_inline(m.group(2))}</h{lvl}>"); continue
        m = re.match(r"^(?:[-*]|(\d+)\.)\s+(.*)", st)
        if m:
            k = "ol" if m.group(1) else "ul"
            if para or (lst and kind != k): flush()
            kind = k; lst.append(m.group(2)); continue
        if st.startswith(">"): flush(); out.append(f"<blockquote><p>{md_inline(st.lstrip('> '))}</p></blockquote>"); continue
        if lst: lst[-1] += " " + st
        else: para.append(st)
    flush()
    return "\n".join(out)


def load_notes():
    notes = []
    for f in sorted((CONTENT / "notes").glob("*.md")):
        if f.name.startswith("_"): continue
        raw = f.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
        if not m: raise SystemExit(f"{f}: falta la cabecera --- … ---")
        meta = {}
        for ln in m.group(1).splitlines():
            if ":" in ln:
                k, v = ln.split(":", 1); meta[k.strip()] = v.strip()
        for k in ("slug", "lang", "title", "date", "description", "status"):
            if not meta.get(k): raise SystemExit(f"{f}: falta el campo «{k}»")
        if meta["status"] not in ("publicado", "borrador"): raise SystemExit(f"{f}: status debe ser «publicado» o «borrador»")
        if meta["status"] == "borrador" and not DRAFTS: continue
        meta["body"] = m.group(2); meta["source"] = f.name
        notes.append(meta)
    return sorted(notes, key=lambda n: n["date"], reverse=True)


NOTES = load_notes()
if not NOTES:
    ROUTES.pop("notes", None)   # the section appears only once there is something to read


def note_url(n):
    return ROUTES["notes"][n["lang"]] + n["slug"] + "/"
SITE = PROFILE["site_url"].rstrip("/")


def fragment(lang, name):
    p = CONTENT / "pages" / lang / f"{name}.html"
    return p.read_text(encoding="utf-8") if p.exists() else ""


def e(s):
    return html.escape(str(s or ""), quote=True)


def url(page, lang):
    return ROUTES[page][lang]


def abs_url(path):
    return SITE + path


# --------------------------------------------------------------------------- assets
def asset_version():
    h = hashlib.sha256()
    for p in sorted((STATIC / "assets").rglob("*")):
        if p.is_file() and p.suffix in {".css", ".js"}:
            h.update(p.read_bytes())
    return h.hexdigest()[:10]


VER = None

MONOGRAM = (
    '<svg viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
    '<rect x="1" y="1" width="62" height="62" rx="12" fill="#0B1F33" stroke="#2DD4BF" stroke-opacity=".6" stroke-width="1.5"/>'
    '<path d="M13 15v31h5.5c8.6 0 13-6.2 13-15.5S27.1 15 18.5 15H13z" fill="none" stroke="#F2EEE4" stroke-width="3.4" stroke-linejoin="round"/>'
    '<path d="M35 46V15l8.5 16L52 15v31" fill="none" stroke="#F2EEE4" stroke-width="3.4" stroke-linejoin="round" stroke-linecap="round"/>'
    '<path d="M11 53h20l2.5-4.5 3 8 2.5-3.5H53" fill="none" stroke="#4FD1C5" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    "</svg>"
)


def dipole_field_svg(theme="light"):
    """Equipotential and field lines of a 2-D electric dipole (bipolar coordinates).
    The dipole is the classical model of the heart behind electrocardiography.
    theme="light" for the site (dark strokes on light ground), "dark" for the Open Graph cards."""
    W, H, a = 1000, 760, 120.0
    cx, cy = 540, 380
    if theme == "light":
        field, equi, glow1, glow2, pole_a, pole_b, k_op = "#0B1F33", "#0D9488", "#14B8A6", "#2563EB", "#0D9488", "#2563EB", 0.75
    else:
        field, equi, glow1, glow2, pole_a, pole_b, k_op = "#F2EEE4", "#4FD1C5", "#4FD1C5", "#4FD1C5", "#4FD1C5", "#F2EEE4", 1.0
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" aria-hidden="true" focusable="false">',
           f'<defs><radialGradient id="g" cx="54%" cy="50%" r="55%"><stop offset="0" stop-color="{glow1}" stop-opacity=".14"/>'
           f'<stop offset=".6" stop-color="{glow2}" stop-opacity=".05"/><stop offset="1" stop-color="{glow2}" stop-opacity="0"/></radialGradient>'
           f'<linearGradient id="eq" x1="0" x2="1"><stop offset="0" stop-color="{equi}"/><stop offset="1" stop-color="{glow2}"/></linearGradient></defs>',
           f'<rect width="{W}" height="{H}" fill="url(#g)"/>']
    for k in range(1, 12):
        tau = math.pi * k / 12
        r = a / abs(math.sin(tau))
        yc = a / math.tan(tau)
        for sgn in (1, -1):
            out.append(f'<circle cx="{cx}" cy="{cy + sgn * yc:.1f}" r="{r:.1f}" fill="none" stroke="{field}" stroke-opacity=".06" stroke-width="1"/>')
    for k in range(1, 10):
        s = 0.22 * k
        r = a / math.sinh(s)
        xc = a / math.tanh(s)
        op = (0.10 + 0.035 * k) * k_op
        for sgn in (1, -1):
            col = "url(#eq)" if theme == "light" else equi
            out.append(f'<circle cx="{cx + sgn * xc:.1f}" cy="{cy}" r="{r:.1f}" fill="none" stroke="{col}" stroke-opacity="{op:.2f}" stroke-width="1.1"/>')
    out.append(f'<line x1="{cx - a - 400}" y1="{cy}" x2="{cx + a + 400}" y2="{cy}" stroke="{field}" stroke-opacity=".07"/>')
    out.append(f'<circle cx="{cx - a}" cy="{cy}" r="5" fill="{pole_a}"/><circle cx="{cx + a}" cy="{cy}" r="5" fill="{pole_b}"/>')
    out.append("</svg>")
    return "".join(out)


# --------------------------------------------------------------------------- JSON-LD
def person_ld():
    same = [p["url"] for p in PROFILE["profiles"] if p["url"] and not p["url"].startswith("https://scholar.google.com/scholar?")]
    return {
        "@type": "Person", "@id": SITE + "/#person", "name": PROFILE["name"], "alternateName": PROFILE["brand"],
        "url": SITE + "/", "image": SITE + "/assets/img/dagoberto-mayorca-800.jpg",
        "email": "mailto:" + PROFILE["email"],
        "jobTitle": [PROFILE["current_role"]["es"], PROFILE["current_role"]["en"]],
        "worksFor": {"@type": "CollegeOrUniversity", "name": "Universidad Mariana", "url": "https://www.umariana.edu.co/"},
        "alumniOf": [{"@type": "CollegeOrUniversity", "name": n} for n in ("Universidad de Granada", "Universidad de Caldas", "Universidad del Cauca")],
        "hasCredential": [{"@type": "EducationalOccupationalCredential", "credentialCategory": "degree", "name": ed["degree"]["en"], "recognizedBy": {"@type": "CollegeOrUniversity", "name": ed["org"]}} for ed in PROFILE["education"]],
        "knowsAbout": PROFILE["knows_about"], "knowsLanguage": ["es", "en"],
        "address": {"@type": "PostalAddress", "addressLocality": "Pasto", "addressRegion": "Nariño", "addressCountry": "CO"},
        "sameAs": same,
        "identifier": [{"@type": "PropertyValue", "propertyID": "ORCID", "value": "0000-0002-4342-0238"}],
    }


def website_ld():
    return {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": PROFILE["brand"],
            "inLanguage": ["es", "en"], "publisher": {"@id": SITE + "/#person"}}


def scholarly_ld(p):
    t = "ScholarlyArticle" if p["type"] in ("journal", "conference", "workingpaper") else ("Chapter" if p["type"] in ("chapter", "proceedings") else ("Book" if p["type"] == "book" else ("SoftwareApplication" if p["type"] == "software" else "CreativeWork")))
    d = {"@type": t, "name": p["title"], "headline": p["title"][:110], "datePublished": str(p["year"]),
         "author": [{"@type": "Person", "name": a.strip()} for a in re.split(r",\s*(?=[A-ZÁÉÍÓÚÑ]\.)", p["authors"]) if a.strip()],
         "inLanguage": p.get("lang", "en")}
    if p.get("venue"): d["isPartOf"] = {"@type": "CreativeWork", "name": p["venue"].split(",")[0]}
    if p.get("doi"): d["sameAs"] = "https://doi.org/" + p["doi"]; d["identifier"] = {"@type": "PropertyValue", "propertyID": "DOI", "value": p["doi"]}
    elif p.get("url"): d["url"] = p["url"]
    return d


# --------------------------------------------------------------------------- layout
def nav_html(lang, page):
    L = I18N[lang]
    items = ["about", "research", "publications", "leadership", "teaching", "collaborate"]
    li = []
    for k in items:
        cur = ' aria-current="page"' if k == page else ""
        li.append(f'<li><a href="{url(k, lang)}"{cur}>{e(L["nav"][k])}</a></li>')
    cur = ' aria-current="page"' if page == "cv" else ""
    li.append(f'<li class="nav-cv"><a href="{url("cv", lang)}"{cur}>{e(L["nav"]["cv"])}</a></li>')
    return "".join(li)


def layout(lang, page, body, *, title=None, description=None, head_extra="", ld_extra=None, path=None, alt_path=None, robots="index,follow", translated=False):
    L = I18N[lang]
    other = "en" if lang == "es" else "es"
    meta = L["pages"].get(page, {})
    title = title or meta.get("title", "")
    full_title = title if page == "home" else f"{title} — {PROFILE['brand']}"
    description = description or meta.get("description", "")
    path = path or url(page, lang)
    alt_path = alt_path or (url(page, other) if page in ROUTES else ROUTES["home"][other])
    canonical = abs_url(path)
    og_img = SITE + f"/assets/img/og-{lang}.jpg"
    page_type = {"about": "AboutPage", "home": "ProfilePage", "cv": "ProfilePage", "publications": "CollectionPage", "projects": "CollectionPage", "collaborate": "ContactPage"}.get(page, "WebPage")
    graph = [website_ld(), person_ld(), {"@type": page_type, "@id": canonical + "#webpage", "url": canonical, "name": full_title,
             "description": description, "inLanguage": lang, "isPartOf": {"@id": SITE + "/#website"},
             "about": {"@id": SITE + "/#person"}, **({"mainEntity": {"@id": SITE + "/#person"}} if page_type == "ProfilePage" else {}),
             "dateModified": BUILD_DATE}]
    if page != "home" and page in ROUTES:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": L["nav"]["home"], "item": abs_url(url("home", lang))},
            {"@type": "ListItem", "position": 2, "name": L["nav"][page], "item": canonical}]})
    if ld_extra: graph.extend(ld_extra)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    hreflang = ""
    if page in ROUTES or page == "home" or translated:
        es_p, en_p = (path, alt_path) if lang == "es" else (alt_path, path)
        hreflang = (f'<link rel="alternate" hreflang="es" href="{abs_url(es_p)}">'
                    f'<link rel="alternate" hreflang="en" href="{abs_url(en_p)}">'
                    f'<link rel="alternate" hreflang="x-default" href="{abs_url(en_p)}">')
    me_links = "".join(f'<link rel="me" href="{e(p["url"])}">' for p in PROFILE["profiles"] if p["url"] and p["id"] in ("orcid", "github", "linkedin"))
    year = _dt.date.today().year
    gsv = (f'\n<meta name="google-site-verification" content="{e(PROFILE["google_site_verification"])}">'
           if PROFILE.get("google_site_verification") and page == "home" else "")
    foot_nav = "".join(f'<li><a href="{url(k, lang)}">{e(L["nav"][k])}</a></li>' for k in ("about", "research", "publications", "leadership", "teaching", "notes", "collaborate", "cv", "bio") if k in ROUTES)
    return f"""<!doctype html>
<html lang="{lang}" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
<meta name="author" content="{e(PROFILE['name'])}">
<meta name="robots" content="{robots}">
<meta name="referrer" content="strict-origin-when-cross-origin">{gsv}
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'; upgrade-insecure-requests">
<meta name="theme-color" content="#F8FAFC">
<link rel="canonical" href="{canonical}">
{hreflang}
{me_links}
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/ibm-plex-sans-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/ibm-plex-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css?v={VER}">
<script src="/assets/js/site.js?v={VER}" defer></script>
<meta property="og:type" content="{'profile' if page in ('home', 'about', 'cv') else 'website'}">
<meta property="og:site_name" content="{e(PROFILE['brand'])}">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(PROFILE['name'] + ' — ' + PROFILE['tagline'][lang])}">
<meta property="og:locale" content="{L['locale']}">
<meta property="og:locale:alternate" content="{I18N[other]['locale']}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld}</script>
{head_extra}
</head>
<body>
<a class="skip" href="#main">{e(L['skip'])}</a>
<header class="site-header">
  <div class="wrap header-in">
    <a class="brand" href="{url('home', lang)}" aria-label="{e(PROFILE['brand'])} — {e(L['nav']['home'])}">{MONOGRAM}<span class="brand-name">{e(PROFILE['brand'])}</span></a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="primary-nav"><span class="nav-toggle-bars" aria-hidden="true"><span></span></span><span class="nav-toggle-label">{e(L['menu'])}</span></button>
    <nav class="primary-nav" id="primary-nav" aria-label="{e(L['nav_label'])}"><ul>{nav_html(lang, page)}</ul></nav>
    <a class="lang-switch" href="{alt_path}" hreflang="{other}" lang="{other}">{other.upper()}<span class="visually-hidden"> — {e(L['lang_switch_label'])}</span></a>
  </div>
</header>
<main id="main" tabindex="-1">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <div class="footer-brand">{MONOGRAM}<span>{e(PROFILE['name'])}</span></div>
        <p>{e(PROFILE['tagline'][lang])}</p>
        <p><a href="mailto:{e(PROFILE['email'])}">{e(PROFILE['email'])}</a><br>{e(PROFILE['location'][lang])}</p>
      </div>
      <nav aria-label="{e(L['nav_label'])} (footer)"><h2>{'Secciones' if lang == 'es' else 'Sections'}</h2><ul>{foot_nav}</ul></nav>
      <div><h2>{e(L['ui']['profiles'])}</h2><ul>{"".join(f'<li><a href="{e(p["url"])}" rel="me noopener">{e(p["label"])}</a></li>' for p in PROFILE["profiles"] if p["url"])}</ul></div>
    </div>
    <div class="footer-bottom"><p>© {year} {e(PROFILE['name'])}. {e(L['ui']['footer_note'])}</p><p>{e(L['ui']['last_update'])}: <time datetime="{BUILD_DATE}">{BUILD_DATE}</time></p></div>
  </div>
</footer>
<div id="live" class="visually-hidden" aria-live="polite"></div>
</body>
</html>
"""


def page_head(lang, page, title, intro, eyebrow=None):
    L = I18N[lang]
    crumbs = f'<nav class="breadcrumb" aria-label="Breadcrumb"><ol><li><a href="{url("home", lang)}">{e(L["nav"]["home"])}</a></li><li aria-current="page">{e(L["nav"].get(page, title))}</li></ol></nav>'
    eb = ""  # editorial style: no label above page titles
    return f"""<section class="page-head band">
  <div class="hero-art" aria-hidden="true"><img src="/assets/img/dipole-field.svg" alt="" width="1000" height="760"></div>
  <div class="wrap">{crumbs}{eb}<h1>{e(title)}</h1><p>{e(intro)}</p></div>
</section>"""


# --------------------------------------------------------------------------- helpers
def stats():
    c = lambda t: sum(1 for p in PUBS if p["type"] == t)
    sup = SUP["supervision"]
    return {
        "journal": c("journal"), "conference": c("conference"), "chapters": c("chapter") + c("proceedings"),
        "patent": c("patent"), "software": c("software"), "total": len(PUBS),
        "sup_total": len(sup), "sup_master": sum(1 for s in sup if s["level"] == "master"),
        "sup_ug": sum(1 for s in sup if s["level"] == "undergrad"), "jury": len(SUP["jury"]),
        "honors": sum(1 for s in sup if s["honor"]),
    }


def fmt_authors(a):
    return re.sub(r"(D\. Mayorca(?:-Torres)?(?: Torres)?)", r'<span class="me">\1</span>', e(a))


def citation(p):
    s = f"{p['authors']} ({p['year']}). {p['title']}. {p['venue']}."
    if p.get("doi"): s += f" https://doi.org/{p['doi']}"
    return re.sub(r"\s+", " ", s.replace(" (verificar autoría)", ""))


def pub_link(p, lang):
    L = I18N[lang]["ui"]
    if p.get("doi"):
        return f'<a href="https://doi.org/{e(p["doi"])}" rel="noopener">{L["doi"]}: {e(p["doi"])}</a>'
    if p.get("url"):
        return f'<a href="{e(p["url"])}" rel="noopener">{L["open"]}<span class="visually-hidden">: {e(p["title"])}</span></a>'
    return ""


TECH_TYPES = ("patent", "software", "prototype", "technical")


def pub_item(p, lang):
    L = I18N[lang]
    metric = f'<span class="metric">{e(p["metrics"])}</span>' if p.get("metrics") else ""
    grp = "tech" if p["type"] in TECH_TYPES else "sci"
    return (f'<li class="pub" data-year="{p["year"]}" data-type="{p["type"]}" data-group="{grp}" data-topics="{" ".join(p["topics"])}">'
            f'<div><p class="t">{e(p["title"])}</p><p class="a">{fmt_authors(p["authors"])}</p><p class="v">{e(p["venue"])}</p></div>'
            f'<div class="tools"><span class="ptype">{e(L["pub_types"][p["type"]])}</span>{metric}{pub_link(p, lang)}'
            f'<button type="button" class="copy-cite js-only" data-cite="{e(citation(p))}">{e(L["ui"]["copy_citation"])}<span class="visually-hidden">: {e(p["title"])}</span></button></div></li>')


def pub_card(p, lang):
    L = I18N[lang]
    link = pub_link(p, lang) or f'<a class="arrow-link" href="{url("publications", lang)}">{e(L["ui"]["see_all"])}</a>'
    return (f'<article class="pub-card"><span class="year">{p["year"]} · {e(L["pub_types"][p["type"]])}</span>'
            f'<h3>{e(p["title"])}</h3><p class="venue">{e(p["venue"])}</p>{link}</article>')


def featured_pubs():
    order = ["journal", "conference", "patent"]
    f = [p for p in PUBS if p.get("featured")]
    return sorted(f, key=lambda p: (-p["year"], order.index(p["type"]) if p["type"] in order else 9))[:3]


def picture(lang, eager=True):
    alt = "Dagoberto Mayorca Torres" if lang == "en" else "Dagoberto Mayorca Torres"
    load_attr = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return ('<picture><source type="image/webp" srcset="/assets/img/dagoberto-mayorca-480.webp 480w, /assets/img/dagoberto-mayorca-800.webp 800w" sizes="(max-width: 980px) 17rem, 22rem">'
            f'<img src="/assets/img/dagoberto-mayorca-800.jpg" srcset="/assets/img/dagoberto-mayorca-480.jpg 480w, /assets/img/dagoberto-mayorca-800.jpg 800w" sizes="(max-width: 980px) 17rem, 22rem" width="800" height="1000" alt="{alt}" {load_attr} decoding="async"></picture>')


def talks_block(lang, open_first=False):
    L = I18N[lang]; u = L["ui"]; es = lang == "es"
    kinds = ["invited", "talk", "poster", "organization"]
    out = []
    for k in kinds:
        items = [t for t in ACT["talks"] if t["kind"] == k]
        rows = "".join(f'<li><span class="y">{e(t["date"][:7])}</span><div>{e(t["text"])}{(" <span class=\"m\">(" + e(u["accepted"]) + ")</span>") if t.get("accepted") else ""}{(" · <a href=\"" + e(t["video"]) + "\" rel=\"noopener\">" + e(u["video"]) + "</a>") if t.get("video") else ""}</div></li>' for t in items)
        out.append(f'<details class="disclosure"><summary>{e(u["talk_kinds"][k])} ({len(items)})</summary><div class="inner"><ul class="thesis-list">{rows}</ul></div></details>')
    return "".join(out)


def jury_list(lang):
    u = I18N[lang]["ui"]
    rows = "".join(f'<li><span class="y">{s["year"]}</span><div>{e(s["title"])}<span class="m">{e(u[s["level"]])} · {e(s["institution"])}</span></div></li>' for s in sorted(SUP["jury"], key=lambda x: -x["year"]))
    return rows


def evaluation_list(lang):
    return "".join(f'<li><span class="y">{e(v["date"][:7]) if v["date"] else "—"}</span><div>{e(v["text"])}<span class="m">{e(v["kind"])}</span></div></li>' for v in ACT["evaluation"])


# --------------------------------------------------------------------------- pages
ICONS = {
    "research": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12h3l2.5-6 4 12 2.5-6H21"/></svg>',
    "leadership": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="6" rx="1.5"/><rect x="3" y="14" width="18" height="6" rx="1.5"/><path d="M7 7h.01M7 17h.01M11 7h6M11 17h6"/></svg>',
    "teaching": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5z"/></svg>',
}


def page_home(lang):
    L = I18N[lang]; S = stats(); u = L["ui"]
    es = lang == "es"
    bio = ("Dagoberto Mayorca Torres es doctor en Tecnologías de la Información y la Comunicación por la Universidad de Granada (España), con Mención Internacional, magíster en Ingeniería Computacional e ingeniero físico. "
           "Investiga en inteligencia artificial aplicada a la salud —en particular, la reconstrucción no invasiva de la actividad eléctrica del corazón— y es Investigador Sénior del sistema nacional de ciencia de Colombia (MinCiencias). "
           "En la Universidad Mariana dirige la infraestructura tecnológica y los sistemas de información y es profesor investigador. También enseña en el Máster en Inteligencia Artificial de la Universidad Internacional de La Rioja (UNIR)."
           if es else
           "Dagoberto Mayorca Torres holds a PhD in Information and Communication Technologies from the University of Granada (Spain), with International Mention, an MSc in Computational Engineering and a degree in Engineering Physics. "
           "He researches artificial intelligence for health, in particular the non-invasive reconstruction of the heart’s electrical activity, and is a Senior Researcher in Colombia’s national science system (MinCiencias). "
           "At Universidad Mariana he leads technology infrastructure and information systems and is a research professor. He also teaches in the Master’s in Artificial Intelligence at Universidad Internacional de La Rioja (UNIR).")
    hero = f"""<section class="hero band" aria-labelledby="hero-h">
  <div class="hero-art" aria-hidden="true"><img src="/assets/img/dipole-field.svg" alt="" width="1000" height="760"></div>
  <div class="wrap hero-grid">
    <div>
      <h1 id="hero-h">{e(PROFILE['name'])}</h1>
      <p class="hero-role">{e(PROFILE['tagline'][lang])}</p>
      <p class="lead">{e(bio)}</p>
      <div class="actions">
        <a class="btn btn-primary" href="{url('cv', lang)}">{'Hoja de vida' if es else 'Curriculum vitae'}</a>
        <a class="btn btn-ghost" href="{url('publications', lang)}">{'Publicaciones' if es else 'Publications'}</a>
      </div>
      <ul class="hero-links">{"".join(f'<li><a href="{e(p["url"])}" rel="me noopener">{e(p["label"])}</a></li>' for p in PROFILE["profiles"] if p["url"])}</ul>
    </div>
    <figure class="portrait">{picture(lang)}</figure>
  </div>
</section>"""
    feat = "".join(pub_card(p, lang) for p in featured_pubs())
    mgmt = ("Coordinó proyectos de I+D en Trace Technologies (Suiza) y Kawara Solutions (Colombia). En la Universidad Mariana coordinó la internacionalización de Ingeniería Mecatrónica y hoy dirige la infraestructura tecnológica y los sistemas de información. Fue además ejecutor técnico del programa nacional de formación en inteligencia artificial Talento Tech (MinTIC)."
            if es else
            "He coordinated R&D projects at Trace Technologies (Switzerland) and Kawara Solutions (Colombia). At Universidad Mariana he coordinated internationalization for Mechatronics Engineering and now leads technology infrastructure and information systems. He was also technical lead of Talento Tech, Colombia’s national AI training programme.")
    return layout(lang, "home", f"""{hero}
<section class="section" aria-labelledby="pub-h">
  <div class="wrap">
    <div class="section-head"><h2 id="pub-h">{'Publicaciones seleccionadas' if es else 'Selected publications'}</h2>
    <a class="arrow-link" href="{url('publications', lang)}">{'Todas las publicaciones' if es else 'All publications'}</a></div>
    <div class="pub-feature">{feat}</div>
  </div>
</section>
<section class="section alt" aria-labelledby="now-h">
  <div class="wrap grid-2">
    <div>
      <h2 id="now-h">{'Investigación actual' if es else 'Current research'}</h2>
      <p>{'Proyecto INTI3-217: una arquitectura de aprendizaje profundo multimodal, con regularización fisicomatemática y fisiológica, para reconstruir imágenes electrocardiográficas sin procedimientos invasivos.' if es else 'Project INTI3-217: a multimodal deep-learning architecture with physical-mathematical and physiological regularization to reconstruct electrocardiographic images without invasive procedures.'}</p>
      <a class="arrow-link" href="{url('research', lang)}#{'proyectos' if es else 'projects'}">{'Proyectos de investigación' if es else 'Research projects'}</a>
    </div>
    <div>
      <h2>{'Gestión tecnológica' if es else 'Technology management'}</h2>
      <p>{e(mgmt)}</p>
      <a class="arrow-link" href="{url('leadership', lang)}">{e(L['nav']['leadership'])}</a>
    </div>
  </div>
</section>
{cta_band(lang)}""")


def cta_band(lang):
    es = lang == "es"
    return f"""<section class="cta-band band-dark" aria-labelledby="cta-h">
  <div class="wrap">
    <div><h2 id="cta-h">{'¿Trabajamos juntos?' if es else 'Shall we work together?'}</h2>
    <p>{'Investigación conjunta, proyectos internacionales, codirección de tesis o cooperación en transformación digital universitaria.' if es else 'Joint research, international projects, thesis co-supervision or cooperation on university digital transformation.'}</p></div>
    <div class="actions"><a class="btn btn-primary" href="{url('collaborate', lang)}">{'Formas de colaborar' if es else 'Ways to collaborate'}</a></div>
  </div>
</section>"""


def page_about(lang):
    es = lang == "es"; L = I18N[lang]
    head = page_head(lang, "about", "Trayectoria y enfoque" if es else "Profile and approach",
                     "De la ingeniería física y la visión por computador a la inteligencia artificial y el liderazgo tecnológico universitario." if es else "From engineering physics and computer vision to artificial intelligence and university technology leadership.",
                     L["nav"]["about"])
    edu = "".join(f'<li><strong>{e(d["degree"][lang])}</strong><br><span class="small">{e(d["org"])} · {e(d["years"])}</span></li>' for d in PROFILE["education"])
    aside = f"""<aside class="aside-card" aria-labelledby="edu-h"><h2 id="edu-h">{'Formación' if es else 'Education'}</h2><ul>{edu}</ul>
<p class="small mt-1">{e(PROFILE['languages'][lang])}</p>
<a class="arrow-link" href="{url('cv', lang)}">{e(L['nav']['cv'])}</a></aside>"""
    return layout(lang, "about", f"""{head}
<section class="section"><div class="wrap layout-aside"><div>{fragment(lang, 'about')}</div>{aside}</div></section>
<section class="section" aria-labelledby="journey-h" id="{'trayectoria' if es else 'journey'}"><div class="wrap">
  <div class="section-head"><h2 id="journey-h">{'Trayectoria' if es else 'Career timeline'}</h2></div>
  {timeline_html(lang)}
</div></section>
{cta_band(lang)}""")


def page_research(lang):
    es = lang == "es"; L = I18N[lang]; S = stats()
    head = page_head(lang, "research", L["pages"]["research"]["title"], RESEARCH["intro"][lang], L["nav"]["research"])
    lines = []
    for i, ln in enumerate(RESEARCH["lines"], 1):
        n = sum(1 for p in PUBS if ln["topic"] in p["topics"])
        badge = f' data-badge="{"Foco actual" if es else "Current focus"}"' if ln.get("primary") else ""
        lines.append(f'<article class="line{" primary" if ln.get("primary") else ""}"><span class="n">0{i}</span><div><h3{badge}>{e(ln[lang]["title"])}</h3><p>{e(ln[lang]["text"])}</p></div>'
                     f'<a class="count" href="{url("publications", lang)}?tema={ln["topic"]}">{n} {"productos" if es else "outputs"} →</a></article>')
    feat = "".join(pub_card(p, lang) for p in featured_pubs())
    profiles = "".join(f'<li><a href="{e(p["url"])}" rel="me noopener">{e(p["label"])}</a></li>' for p in PROFILE["profiles"] if p["url"])
    partners = "".join(f"<li>{e(x)}</li>" for x in RESEARCH["collaborators"])
    innov = [
        (str(S["patent"]), "Patente de invención: «Equipo para la enseñanza de la cinemática» (SIC, 2023)" if es else "Invention patent: “Equipment for teaching kinematics” (SIC, Colombia, 2023)"),
        (str(S["software"]), "Programas de software registrados en CvLAC, como GAITHUMANAPP y STAMP VISION" if es else "Software tools registered in CvLAC, such as GAITHUMANAPP and STAMP VISION"),
        ("26", "Prototipos industriales en biomedicina, visión, robótica, agro y educación" if es else "Industrial prototypes in biomedicine, vision, robotics, agriculture and education"),
        ("7 · 26", "Productos de nuevo conocimiento y de desarrollo tecnológico clasificados Top/A (MinCiencias, 2024)" if es else "New-knowledge and technological-development outputs rated Top/A (MinCiencias, 2024)"),
    ]
    innov_html = "".join(f'<div class="stat"><b>{e(n)}</b><span>{e(t)}</span></div>' for n, t in innov)
    return layout(lang, "research", f"""{head}
<section class="section" aria-labelledby="lines-h"><div class="wrap">
  <div class="section-head"><div><h2 id="lines-h">{'Líneas de investigación' if es else 'Research lines'}</h2></div></div>
  <div class="lines">{"".join(lines)}</div>
</div></section>
<section class="section" aria-labelledby="proj-h" id="{'proyectos' if es else 'projects'}"><div class="wrap">
  <div class="section-head"><h2 id="proj-h">{'Proyectos' if es else 'Projects'}</h2><p>{'Cada proyecto se describe con el problema, el método, la contribución personal y los resultados verificables.' if es else 'Each project is described by problem, method, personal contribution and verifiable results.'}</p></div>
  {projects_html(lang)}
</div></section>
<section class="section alt" aria-labelledby="fp-h"><div class="wrap">
  <div class="section-head"><div><h2 id="fp-h">{'Contribuciones científicas destacadas' if es else 'Key scientific contributions'}</h2></div><a class="arrow-link" href="{url('publications', lang)}">{e(L['nav']['publications'])}</a></div>
  <div class="pub-feature">{feat}</div>
</div></section>
<section class="section" aria-labelledby="in-h"><div class="wrap">
  <div class="section-head"><div><h2 id="in-h">{'Desarrollo tecnológico y transferencia' if es else 'Technology development and transfer'}</h2></div></div>
  <div class="stat-row">{innov_html}</div>
</div></section>
<section class="section" aria-labelledby="talks-h"><div class="wrap">
  <div class="section-head"><div><h2 id="talks-h">{'Ponencias, conferencias y eventos' if es else 'Talks, lectures and events'}</h2>
  <p>{(f"{len(ACT['talks'])} registros de participación en congresos, seminarios y eventos en Colombia, Ecuador, España, Argentina, Brasil, Costa Rica, México y Marruecos." if es else f"{len(ACT['talks'])} records of participation in conferences, seminars and events in Colombia, Ecuador, Spain, Argentina, Brazil, Costa Rica, Mexico and Morocco.")}</p></div></div>
  {talks_block(lang)}
  <p class="note mt-1">{e(L['ui']['original_lang'])}</p>
</div></section>
{'' if es else f'<section class="section"><div class="wrap"><p class="notice">{GLOSSARY_EN}</p></div></section>'}
<section class="section" aria-labelledby="areas-h"><div class="wrap grid-2">
  <div><h2 id="areas-h">{'Áreas de actuación' if es else 'Fields of activity'}</h2><ul class="partners">{"".join(f"<li>{e(x)}</li>" for x in PROFILE['cvlac']['areas'][lang])}</ul></div>
  <div><h2>{'Líneas de investigación registradas' if es else 'Registered research lines'}</h2><ul class="partners">{"".join(f"<li>{e(x)}</li>" for x in PROFILE['cvlac']['lines'][lang])}</ul>
  <p class="note mt-1">{'Grupo de investigación: GRIM UNIMAR (Universidad Mariana).' if es else 'Research group: GRIM UNIMAR (Universidad Mariana).'}</p></div>
</div></section>
<section class="section" aria-labelledby="col-h"><div class="wrap grid-2">
  <div><h2 id="col-h">{'Colaboraciones' if es else 'Collaborations'}</h2><ul class="partners">{partners}</ul></div>
  <div><h2>{e(L['ui']['profiles'])}</h2>
  <p class="section-intro">{'Toda la producción citada en este sitio puede verificarse en los perfiles académicos y mediante sus DOI.' if es else 'All outputs cited on this site can be verified through scholarly profiles and their DOIs.'}</p>
  <ul class="profiles">{profiles}</ul></div>
</div></section>
{cta_band(lang)}""")


def page_leadership(lang):
    es = lang == "es"; L = I18N[lang]
    head = page_head(lang, "leadership", L["pages"]["leadership"]["title"],
                     "Experiencia en gestión de proyectos, equipos, infraestructura y sistemas de información en contextos científicos, empresariales y universitarios." if es else "Experience managing projects, teams, infrastructure and information systems in scientific, industrial and university settings.",
                     L["nav"]["leadership"])
    return layout(lang, "leadership", f"""{head}
<section class="section"><div class="wrap">{fragment(lang, 'leadership')}</div></section>
{cta_band(lang)}""")


def projects_html(lang):
    L = I18N[lang]; u = L["ui"]
    areas = list(dict.fromkeys(p["area"] for p in PROJECTS))
    chips = f'<button type="button" class="chip" data-area-chip="" aria-pressed="true">{e(u["filter_all"])}</button>' + "".join(
        f'<button type="button" class="chip" data-area-chip="{a}" aria-pressed="false">{e(L["areas"][a])}</button>' for a in areas)
    cards = []
    for p in PROJECTS:
        c = p[lang]
        rows = "".join(f"<dt>{e(u[k if k != 'results' else 'results_label'])}</dt><dd>{e(c[k])}</dd>" for k in ("problem", "purpose", "method", "contribution", "results", "impact") if c.get(k))
        status = f' <span class="status">{e(u["ongoing"])}</span>' if p["status"] == "active" else ""
        official = f'<p class="official"><span>{e(u["official"])}:</span> {e(p["official"])}</p>' if p.get("official") else ""
        cards.append(f"""<article class="project" data-area="{p['area']}" id="{p['id']}">
  <div class="project-meta"><span class="years">{e(p['years'])}</span><span class="tag">{e(L['areas'][p['area']])}</span>{status}
  <dl><dt>{e(u['role'])}</dt><dd>{e(p['role'][lang])}</dd><dt>{e(u['partners'])}</dt><dd>{e(p['partners'])}</dd></dl></div>
  <div class="project-body"><h3>{e(c['title'])}</h3>{official}<dl>{rows}</dl></div>
</article>""")
    return f"""<div class="project-filter" id="project-filter" role="group" aria-label="{e(u['filter_topic'])}" hidden>{chips}<span id="proj-count" class="visually-hidden" aria-live="polite"></span></div>
  <div class="projects">{"".join(cards)}</div>"""


def page_publications(lang):
    es = lang == "es"; L = I18N[lang]; u = L["ui"]; S = stats()
    head = page_head(lang, "publications", L["pages"]["publications"]["title"],
                     (f"{S['journal']} artículos en revistas, {S['conference']} en congresos internacionales y {S['chapters']} capítulos. La producción técnica (patente, software y prototipos) se consulta en el filtro «Ámbito». Los títulos se conservan en su idioma original." if es else
                      f"{S['journal']} journal articles, {S['conference']} international conference papers and {S['chapters']} chapters. Technical output (patent, software and prototypes) is under the “Scope” filter. Titles are kept in their original language."),
                     L["nav"]["publications"])
    years = sorted({p["year"] for p in PUBS}, reverse=True)
    types = [t for t in L["pub_types"] if any(p["type"] == t for p in PUBS)]
    topics = [t for t in L["topics"] if any(t in p["topics"] for p in PUBS)]
    yopts = "".join(f'<option value="{y}">{y}</option>' for y in years)
    topts = "".join(f'<option value="{t}">{e(L["pub_types"][t])} ({sum(1 for p in PUBS if p["type"] == t)})</option>' for t in types)
    chips = "".join(f'<button type="button" class="chip" data-topic-chip="{t}" aria-pressed="false">{e(L["topics"][t])}</button>' for t in topics)
    groups = []
    for y in years:
        items = "".join(pub_item(p, lang) for p in PUBS if p["year"] == y)
        groups.append(f'<section class="year-group" aria-labelledby="y{y}"><h2 id="y{y}">{y}</h2><ul class="pub-list">{items}</ul></section>')
    controls = f"""<div class="pub-controls" id="pub-controls" role="search" hidden>
  <div class="field"><label for="pub-q">{e(u['search'])}</label><input id="pub-q" type="search" autocomplete="off"></div>
  <div class="field"><label for="pub-scope">{e(u['pub_scope'])}</label><select id="pub-scope"><option value="sci">{e(u['scope_sci'])} ({sum(1 for p in PUBS if p['type'] not in TECH_TYPES)})</option><option value="tech">{e(u['scope_tech'])} ({sum(1 for p in PUBS if p['type'] in TECH_TYPES)})</option><option value="">{e(u['filter_all'])} ({len(PUBS)})</option></select></div>
  <div class="field"><label for="pub-year">{e(u['filter_year'])}</label><select id="pub-year"><option value="">{e(u['filter_all'])}</option>{yopts}</select></div>
  <div class="field"><label for="pub-type">{e(u['filter_type'])}</label><select id="pub-type"><option value="">{e(u['filter_all'])}</option>{topts}</select></div>
  <fieldset class="topic-chips"><legend>{e(u['filter_topic'])}</legend>{chips}</fieldset>
</div>"""
    ld = [{"@type": "ItemList", "name": L["pages"]["publications"]["title"], "numberOfItems": len(PUBS),
           "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": scholarly_ld(p)} for i, p in enumerate(PUBS)]}]
    return layout(lang, "publications", f"""{head}
<section class="section"><div class="wrap">
  {controls}
  <div class="pub-status"><p id="pub-count" aria-live="polite">{len(PUBS)} {e(u['results'])}</p><button type="button" class="linkbtn js-only" id="pub-clear">{e(u['clear'])}</button></div>
  <p class="empty" id="pub-empty" hidden>{e(u['no_results'])}</p>
  <div data-publications>{"".join(groups)}</div>
  <p class="note mt-2">{'Fuente: hoja de vida académica y CvLAC (MinCiencias). Métricas de cuartil según SJR/JCR del año de publicación indicado por el autor.' if es else 'Source: academic CV and CvLAC (MinCiencias). Quartile metrics per SJR/JCR as reported by the author for the publication year.'}</p>
</div></section>""", ld_extra=ld)


def page_teaching(lang):
    es = lang == "es"; L = I18N[lang]; u = L["ui"]; S = stats()
    head = page_head(lang, "teaching", L["pages"]["teaching"]["title"], TEACHING["intro"][lang], L["nav"]["teaching"])
    st = [(S["sup_total"], "trabajos dirigidos o codirigidos" if es else "theses supervised or co-supervised"),
          (S["sup_master"], "de maestría (UNIR, Icesi, Universidad Mariana)" if es else "at master’s level (UNIR, Icesi, Universidad Mariana)"),
          (S["honors"], "con mención laureada o meritoria" if es else "with summa or magna distinction"),
          (S["jury"], "participaciones como jurado" if es else "examination panels")]
    st_html = "".join(f'<div class="stat"><b>{n}</b><span>{e(t)}</span></div>' for n, t in st)
    appts = "".join(f'<li><span class="yrs">{e(a["years"])}</span><div><strong>{e(a[lang])}</strong><span class="org">{e(a["org"])}</span></div></li>' for a in TEACHING["appointments"])
    courses = "".join(f"<li>{e(c)}</li>" for c in TEACHING["courses"][lang])
    auth = "".join(f'<li><span class="yrs">{e(a["years"])}</span><div><strong>{e(a[lang])}</strong><span class="org">{e(a["org"])}</span></div></li>' for a in TEACHING["content_authoring"])

    def thesis_list(level):
        rows = []
        for s in sorted([x for x in SUP["supervision"] if x["level"] == level], key=lambda x: -x["year"]):
            hon = f' · {e(u[s["honor"]])}' if s["honor"] else ""
            ttl = (f'{e(s["title_en"])}<span class="m" lang="es">{e(s["title"])}</span>' if (not es and s.get("title_en")) else e(s["title"]))
            rows.append(f'<li><span class="y">{s["year"]}</span><div>{ttl}<span class="m">{e(u[s["role"]])} · {e(s["institution"])}{hon}</span></div></li>')
        return "".join(rows)
    note = ("Por respeto a la privacidad de los estudiantes, se muestran títulos e instituciones sin nombres propios. Los títulos se conservan en su idioma original." if es else
            "To respect students’ privacy, titles and institutions are shown without names. Master’s thesis titles are translated, with the original Spanish title below; other titles, talks and thesis committees are listed in their original language.")
    return layout(lang, "teaching", f"""{head}
<section class="section" aria-labelledby="sup-h"><div class="wrap">
  <div class="section-head"><div><h2 id="sup-h">{'Dirección de trabajos de grado y de máster' if es else 'Thesis supervision'}</h2></div></div>
  <div class="stat-row">{st_html}</div>
  <details class="disclosure"><summary>{e(u['master'])} ({S['sup_master']})</summary><div class="inner"><ul class="thesis-list">{thesis_list('master')}</ul></div></details>
  <details class="disclosure"><summary>{e(u['undergrad'])} ({S['sup_ug']})</summary><div class="inner"><ul class="thesis-list">{thesis_list('undergrad')}</ul></div></details>
  <details class="disclosure"><summary>{e(u['jury'])} ({S['jury']})</summary><div class="inner"><ul class="thesis-list">{jury_list(lang)}</ul></div></details>
  <p class="note mt-1">{e(note)}</p>
</div></section>
<section class="section" aria-labelledby="ev-h"><div class="wrap">
  <div class="section-head"><div><h2 id="ev-h">{'Evaluación de proyectos, revistas y semilleros' if es else 'Evaluation of projects, journals and student research'}</h2></div></div>
  <details class="disclosure" open><summary>{'Comités y actividades de evaluación' if es else 'Committees and evaluation activities'} ({len(ACT['evaluation'])})</summary><div class="inner"><ul class="thesis-list">{evaluation_list(lang)}</ul></div></details>
</div></section>
<section class="section" aria-labelledby="ap-h"><div class="wrap grid-2">
  <div><h2 id="ap-h">{'Vinculaciones docentes' if es else 'Teaching appointments'}</h2><ul class="def-list">{appts}</ul></div>
  <div><h2>{'Autoría de contenidos académicos' if es else 'Academic content authoring'}</h2><ul class="def-list">{auth}</ul></div>
</div></section>
<section class="section" aria-labelledby="co-h"><div class="wrap">
  <h2 id="co-h">{'Asignaturas impartidas' if es else 'Courses taught'}</h2>
  <ul class="course-list">{courses}</ul>
  <p class="mt-1">{e(PROFILE['teaching_extra'][lang])}</p>
</div></section>
{cta_band(lang)}""")


def timeline_html(lang):
    L = I18N[lang]
    items = []
    for t in sorted(TIMELINE, key=lambda x: (-int(x["start"][:4]), x.get("now") is not True)):
        c = t[lang]
        if t.get("now"):
            when = L["ui"]["now"]
        elif t["end"] and t["end"] != t["start"]:
            when = f'{t["start"]}<br>– {t["end"]}'
        else:
            when = t["start"]
        txt = f"<p>{e(c['text'])}</p>" if c["text"] else ""
        items.append(f'<li class="tl{" now" if t.get("now") else ""}"><div class="when">{when}</div><div><span class="tag">{e(L["kinds"][t["kind"]])}</span><h3>{e(c["title"])}</h3><p class="org">{e(c["org"])}</p>{txt}</div></li>')
    return f'<ol class="timeline">{"".join(items)}</ol>'


def page_collaborate(lang):
    es = lang == "es"; L = I18N[lang]
    head = page_head(lang, "collaborate", L["pages"]["collaborate"]["title"],
                     "Abierto a la cooperación científica, a los proyectos internacionales y al intercambio de conocimiento tecnológico." if es else "Open to scientific cooperation, international projects and the exchange of technological knowledge.",
                     L["nav"]["collaborate"])
    profiles = "".join(f'<li><a href="{e(p["url"])}" rel="me noopener">{e(p["label"])}</a></li>' for p in PROFILE["profiles"] if p["url"])
    subject = "Propuesta de colaboración" if es else "Collaboration proposal"
    contact = f"""<div class="card contact-card">
  <h2>{e(L['ui']['contact'])}</h2>
  <p>{'La forma más directa de contactarme es por correo electrónico. Cuéntame brevemente el problema o la propuesta, tu institución y el tipo de colaboración que imaginas.' if es else 'Email is the most direct way to reach me. Briefly describe the problem or proposal, your institution and the kind of collaboration you have in mind.'}</p>
  <p><a class="btn btn-dark" href="mailto:{e(PROFILE['email'])}?subject={e(subject.replace(' ', '%20'))}">{e(L['ui']['contact_me'])}: {e(PROFILE['email'])}</a></p>
  <p class="note">{e(L['ui']['location'])}: {e(PROFILE['location'][lang])} · {'Español e inglés' if es else 'Spanish and English'}</p>
  <h3 class="mt-2">{e(L['ui']['profiles'])}</h3><ul class="profiles">{profiles}</ul>
</div>"""
    return layout(lang, "collaborate", f"""{head}
<section class="section"><div class="wrap">{fragment(lang, 'collaborate')}{contact}</div></section>""")


EXPERIENCE = [
    ("2016–2019", {"es": "Coordinador de internacionalización, Ingeniería Mecatrónica · Universidad Mariana", "en": "Internationalization coordinator, Mechatronics Engineering · Universidad Mariana"},
     {"es": "Coordinó la movilidad académica, los encuentros binacionales (UTN–UNIMAR) y la organización de los Simposios Internacionales de Ingeniería Mecatrónica (I–III) y los congresos CIBSIR.", "en": "Coordinated academic mobility, the UTN–UNIMAR binational meetings and the organization of the International Mechatronics Engineering Symposia (I–III) and the CIBSIR congresses."}),
    ("2021", {"es": "Beca de investigación · SDAS Group", "en": "Research fellowship · SDAS Group"},
     {"es": "Programación avanzada en Python, creación de material académico, optimización de código y control de versiones con GitLab; revisión por pares de contenidos educativos y formación virtual a estudiantes de ingeniería.", "en": "Advanced Python programming, academic materials, code optimization and GitLab version control; peer review of educational content and online training for engineering students."}),
    ("2011–2015", {"es": "Coordinador científico · Trace Technologies (Lausana, Suiza)", "en": "Scientific coordinator · Trace Technologies (Lausanne, Switzerland)"},
     {"es": "Lideró el desarrollo de modelos matemáticos y algoritmos en tiempo real para tecnología deportiva vestible; coordinó equipos interdisciplinarios en Suiza y Colombia; software para procesamiento de señales y análisis biomecánico; simulación por elementos finitos.", "en": "Led the development of mathematical models and real-time algorithms for wearable sports technology; coordinated interdisciplinary teams in Switzerland and Colombia; signal-processing and biomechanics software; finite-element simulation."}),
    ("2011–2015", {"es": "Coordinador científico y líder de proyectos I+D · Kawara Solutions (Popayán, Colombia)", "en": "Scientific coordinator and R&D project lead · Kawara Solutions (Popayán, Colombia)"},
     {"es": "Dirigió la investigación y el desarrollo en modelación matemática, sistemas embebidos y procesamiento de imágenes para aplicaciones industriales; implementación de algoritmos de IA en C/C++ y Python.", "en": "Directed R&D in mathematical modelling, embedded systems and image processing for industrial applications; implementation of AI algorithms in C/C++ and Python."}),
    ("2012–2014", {"es": "Investigador, Grupo de Óptica y Láser · Universidad del Cauca (Popayán)", "en": "Researcher, Optics and Laser Group · Universidad del Cauca (Popayán)"},
     {"es": "Mapas de probabilidad como perfiles de pronóstico de corto alcance e insumos para modelos climáticos, mediante bandas interespectrales y correlación orográfica.", "en": "Probability maps as short-range forecast profiles and inputs for climate models, using inter-spectral bands and orographic correlation."}),
]


def page_cv(lang):
    es = lang == "es"; L = I18N[lang]; S = stats(); u = L["ui"]
    other = "en" if es else "es"
    head = page_head(lang, "cv", PROFILE["name"], PROFILE["short_bio"][lang], L["nav"]["cv"])
    pdf_main = f"/assets/docs/cv-dagoberto-mayorca-{lang}.pdf"
    pdf_other = f"/assets/docs/cv-dagoberto-mayorca-{other}.pdf"
    def entries(rows):
        return "".join(f'<div class="cv-entry"><span class="yrs">{e(y)}</span><div><h3>{e(t)}</h3>{f"<p>{e(d)}</p>" if d else ""}</div></div>' for y, t, d in rows)
    def sec(title, body, sid=""):
        return f'<section class="cv-section"{f" id={chr(34)}{sid}{chr(34)}" if sid else ""}><h2>{e(title)}</h2>{body}</section>'
    role = PROFILE["current_role"]
    pos = [(u["now"] if not role["start"] else role["start"] + "–", f'{role[lang]} · {role["org"]}', "")]
    pos += [(a["years"], f'{a[lang]} · {a["org"]}', "") for a in TEACHING["appointments"]]
    courses = ", ".join(TEACHING["courses"][lang])
    exp = [(y, t[lang], d[lang]) for y, t, d in EXPERIENCE] + [(a["years"], f'{a[lang]} · {a["org"]}', "") for a in TEACHING["content_authoring"] if a["org"] != "SDAS Group"]
    edu = [(d["years"], f'{d["degree"][lang]} · {d["org"]} ({d["country"][lang]})', d["detail"][lang]) for d in PROFILE["education"]]
    comp = [(c["years"], c[lang], "") for c in PROFILE.get("complementary", [])]
    proj = [(p["years"], p[lang]["title"], f'{p["role"][lang]} · {p["partners"]}' + (f' — {u["official"]}: {p["official"]}' if p.get("official") else "")) for p in PROJECTS]
    stays = [(t["start"], f'{t[lang]["title"]} · {t[lang]["org"]}', t[lang]["text"]) for t in TIMELINE if "stancia" in t["es"]["title"]]
    rec = [(r["year"], r[lang], "") for r in PROFILE["recognitions"]]
    serv = "".join(f"<li>{e(x[lang])}</li>" for x in PROFILE["service"])
    order = ["journal", "conference", "chapter", "proceedings", "book", "outreach", "workingpaper", "patent", "software", "prototype", "technical"]
    prod = ""
    for ty in order:
        items = [p for p in PUBS if p["type"] == ty]
        if items:
            prod += f'<h3 class="cv-sub">{e(L["pub_types"][ty])} ({len(items)})</h3><ol class="cv-pubs">' + "".join(f"<li>{e(citation(p))}</li>" for p in items) + "</ol>"
    def thes(level):
        return "<ol class=\"cv-pubs\">" + "".join(f'<li>{s["year"]}. {e(s["title_en"]) + " [" + e(s["title"]) + "]" if (not es and s.get("title_en")) else e(s["title"])}. {e(u[s["role"]])} · {e(s["institution"])}{" · " + e(u[s["honor"]]) if s["honor"] else ""}.</li>' for s in sorted([x for x in SUP["supervision"] if x["level"] == level], key=lambda x: -x["year"])) + "</ol>"
    jury = "<ol class=\"cv-pubs\">" + "".join(f'<li>{s["year"]}. {e(s["title"])}. {e(u[s["level"]])} · {e(s["institution"])}.</li>' for s in sorted(SUP["jury"], key=lambda x: -x["year"])) + "</ol>"
    talks = ""
    for k in ("invited", "talk", "poster", "organization"):
        items = [t for t in ACT["talks"] if t["kind"] == k]
        talks += f'<h3 class="cv-sub">{e(u["talk_kinds"][k])} ({len(items)})</h3><ol class="cv-pubs">' + "".join(f'<li>{e(t["date"][:7])}. {e(t["text"])}{" (" + e(u["accepted"]) + ")" if t.get("accepted") else ""}.</li>' for t in items) + "</ol>"
    evals = "<ol class=\"cv-pubs\">" + "".join(f'<li>{(e(v["date"][:7]) + ". ") if v["date"] else ""}{e(v["kind"])}: {e(v["text"])}.</li>' for v in ACT["evaluation"]) + "</ol>"
    refs = "".join(f'<li><strong>{e(r["name"])}</strong> — {e(r["role"][lang])}, {e(r["org"])}</li>' for r in PROFILE["references"])
    contact_line = f'{PROFILE["email"]} · {PROFILE["site_url"].replace("https://", "")} · ORCID 0000-0002-4342-0238 · {PROFILE["location"][lang]}'
    _pl = {x["id"]: x["url"] for x in PROFILE["profiles"] if x["url"]}
    if _pl.get("scholar"): contact_line += " · Google Scholar: " + _pl["scholar"].replace("https://", "")
    if _pl.get("linkedin"): contact_line += " · LinkedIn: " + _pl["linkedin"].replace("https://www.", "").rstrip("/")
    toc_items = [("edu", "Formación" if es else "Education"), ("pos", "Cargos" if es else "Positions"), ("exp", "Experiencia" if es else "Experience"),
                 ("proj", "Proyectos" if es else "Projects"), ("hon", "Distinciones" if es else "Honours"), ("prod", "Producción" if es else "Outputs"),
                 ("sup", "Trabajos dirigidos" if es else "Supervision"), ("talks", "Ponencias" if es else "Talks"), ("eval", "Evaluación" if es else "Review"), ("ref", "Referencias" if es else "References")]
    toc = '<nav class="cv-toc no-print" aria-label="' + ("Secciones de la hoja de vida" if es else "CV sections") + '"><ul>' + "".join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in toc_items) + "</ul></nav>"
    body = "".join([
        sec("Formación académica" if es else "Education", entries(edu) + (f'<h3 class="cv-sub">{"Formación complementaria" if es else "Complementary training"}</h3>' + entries(comp) if comp else "") + f'<p class="small mt-1"><strong>{"Idiomas" if es else "Languages"}:</strong> {e(PROFILE["languages"][lang])}</p>', "edu"),
        sec("Cargos y vinculaciones" if es else "Positions and appointments", entries(pos) + f'<p class="small mt-1"><strong>{"Asignaturas" if es else "Courses"}:</strong> {e(courses)}.</p><p class="small">{e(PROFILE["teaching_extra"][lang])}</p>', "pos"),
        sec("Experiencia profesional" if es else "Professional experience", entries(exp), "exp"),
        sec("Proyectos de investigación y desarrollo" if es else "Research and development projects", entries(proj) + f'<h3 class="cv-sub">{"Estancias internacionales de investigación" if es else "International research stays"}</h3>' + entries(stays), "proj"),
        sec("Distinciones y reconocimientos" if es else "Honours and awards", entries(rec), "hon"),
        sec(f"Producción científica y tecnológica ({S['total']})" if es else f"Scientific and technological output ({S['total']})", prod, "prod"),
        sec(f"Dirección de trabajos de grado y de máster ({S['sup_total']})" if es else f"Thesis supervision ({S['sup_total']})",
            f'<h3 class="cv-sub">{e(u["master"])} ({S["sup_master"]})</h3>' + thes("master") + f'<h3 class="cv-sub">{e(u["undergrad"])} ({S["sup_ug"]})</h3>' + thes("undergrad") +
            f'<h3 class="cv-sub">{"Participación como jurado" if es else "Thesis examiner"} ({S["jury"]})</h3>' + jury, "sup"),
        sec(f"Ponencias, conferencias y organización de eventos ({len(ACT['talks'])})" if es else f"Talks, lectures and event organization ({len(ACT['talks'])})", talks + f'<p class="note">{e(u["original_lang"])}</p>', "talks"),
        sec("Evaluación y servicio académico" if es else "Peer review and academic service", f"<ul>{serv}</ul>" + evals, "eval"),
        sec("Áreas de actuación y líneas registradas (CvLAC)" if es else "Fields of activity and registered lines (CvLAC)",
            f'<p class="small"><strong>{"Áreas" if es else "Fields"}:</strong> {e("; ".join(PROFILE["cvlac"]["areas"][lang]))}.</p><p class="small"><strong>{"Líneas" if es else "Lines"}:</strong> {e("; ".join(PROFILE["cvlac"]["lines"][lang]))}. GRIM UNIMAR.</p>', "areas"),
        sec("Referencias académicas" if es else "Academic references", f'<ul>{refs}</ul><p class="small">{"Datos de contacto disponibles a solicitud." if es else "Contact details available on request."}</p>', "ref"),
    ])
    return layout(lang, "cv", f"""{head}
<section class="section"><div class="wrap cv-wrap">
  <div class="cv-actions">
    <a class="btn btn-dark" href="{pdf_main}" download>{e(L['ui']['download_cv'])}</a>
    <a class="btn btn-line" href="{pdf_other}" download hreflang="{other}">{e(L['ui']['download_cv_en'])}</a>
  </div>
  {toc}
  <p class="print-only">{e(contact_line)}</p>
  {'' if es else f'<p class="notice no-print">{GLOSSARY_EN}</p>'}
  {body}
</div></section>""")


GLOSSARY_EN = ("<strong>About Colombian research terms.</strong> MinCiencias is Colombia’s Ministry of Science, Technology and Innovation. "
               "CvLAC is its national registry of researcher CVs. Senior Researcher (IS) is the highest regular category in its national researcher evaluation. "
               "GRIM UNIMAR is the research group at Universidad Mariana where this work is registered.")


def page_bio(lang):
    es = lang == "es"; L = I18N[lang]; u = L["ui"]
    other = "en" if es else "es"
    head = page_head(lang, "bio", L["pages"]["bio"]["title"],
                     "Textos oficiales para presentaciones, programas de eventos, convocatorias y prensa. Pueden usarse sin pedir autorización." if es else
                     "Official texts for introductions, event programmes, calls and media. They may be used without asking for permission.")
    blocks = []
    for k in ("50", "100", "250"):
        for lg in (lang, other):
            txt = PROFILE["bios"][lg][k]
            n = len(txt.split())
            paras = "".join(f"<p>{e(p)}</p>" for p in txt.split("\n\n"))
            lname = ("Español" if lg == "es" else "English")
            blocks.append(f'''<article class="bio-card" lang="{lg}"><div class="bio-meta"><h2>{n} {e(u["words"])} · {lname}</h2>
<button type="button" class="copy-cite js-only" data-cite="{e(txt)}">{e(u["copy"])}<span class="visually-hidden">: {n} {e(u["words"])}, {lname}</span></button></div>{paras}</article>''')
    photo = f'''<div class="bio-photo"><img src="/assets/img/dagoberto-mayorca-800.jpg" width="800" height="1000" alt="{e(PROFILE['name'])}" loading="lazy">
<p><a class="btn btn-line" href="/assets/img/dagoberto-mayorca-800.jpg" download>{e(u["download_photo"])}</a></p>
<p class="note">{'Uso libre con el crédito «Dagoberto Mayorca Torres».' if es else 'Free to use with the credit “Dagoberto Mayorca Torres”.'}</p></div>'''
    return layout(lang, "bio", f"""{head}
<section class="section"><div class="wrap layout-aside"><div class="bios">{"".join(blocks)}</div>{photo}</div></section>""")


def page_404(lang):
    es = lang == "es"; L = I18N[lang]
    body = f"""<section class="section notfound"><div class="wrap narrow">
<h1>{e(L['pages']['404']['title'])}</h1>
<p>{'La dirección puede haber cambiado con la renovación del sitio. Estas son las secciones principales:' if es else 'The address may have changed when the site was redesigned. These are the main sections:'}</p>
<ul>{"".join(f'<li><a href="{url(k, lang)}">{e(L["nav"][k])}</a></li>' for k in ROUTES)}</ul>
<p lang="{'en' if es else 'es'}"><a href="{url('home', 'en' if es else 'es')}">{'English version' if es else 'Versión en español'}</a></p>
</div></section>"""
    return layout(lang, "404", body, path="/404.html", alt_path=url("home", "en" if es else "es"), robots="noindex,follow")


def redirect_page(target, lang="en"):
    t = abs_url(target)
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>Redirecting…</title>
<link rel="canonical" href="{t}"><meta name="robots" content="noindex,follow"><meta http-equiv="refresh" content="0; url={target}">
</head><body><p>This page has moved: <a href="{target}">{t}</a></p></body></html>"""


def fmt_date(d, lang):
    y, m, dd = (int(x) for x in d.split("-"))
    es_m = ["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"]
    en_m = ["January","February","March","April","May","June","July","August","September","October","November","December"]
    return f"{dd} de {es_m[m-1]} de {y}" if lang == "es" else f"{dd} {en_m[m-1]} {y}"


def page_notes(lang):
    es = lang == "es"; L = I18N[lang]
    head = page_head(lang, "notes", L["pages"]["notes"]["title"],
                     "Textos breves sobre inteligencia artificial aplicada a la salud, problemas inversos y gestión de tecnología en la universidad." if es else
                     "Short pieces on artificial intelligence for health, inverse problems and technology management in universities.")
    mine = [n for n in NOTES if n["lang"] == lang]
    others = [n for n in NOTES if n["lang"] != lang]
    def item(n):
        flag = ' <span class="tag">BORRADOR</span>' if n["status"] == "borrador" else ""
        return (f'<li class="note-item" lang="{n["lang"]}"><p class="note-date"><time datetime="{n["date"]}">{fmt_date(n["date"], n["lang"])}</time></p>'
                f'<h2><a href="{note_url(n)}">{e(n["title"])}</a>{flag}</h2><p>{e(n["description"])}</p></li>')
    body = ""
    if mine: body += f'<ul class="note-list">{"".join(item(n) for n in mine)}</ul>'
    if others:
        body += (f'<h2 class="note-other">{"En inglés" if es else "In Spanish"}</h2>' if mine else
                 f'<p>{"Por ahora las notas están disponibles en inglés:" if es else "For now, the notes are available in Spanish:"}</p>')
        body += f'<ul class="note-list">{"".join(item(n) for n in others)}</ul>'
    return layout(lang, "notes", f"""{head}
<section class="section"><div class="wrap narrow">{body}</div></section>""")


def page_note(n):
    lang = n["lang"]; es = lang == "es"; L = I18N[lang]; other = "en" if es else "es"
    tr = next((t for t in NOTES if t["slug"] == n.get("translation") and t["lang"] == other), None)
    path = note_url(n)
    draft = ('<p class="notice">Borrador: esta página solo se ve en la vista previa local y no se publica.</p>' if n["status"] == "borrador" else "")
    tr_link = (f'<p class="note-tr" lang="{other}"><a href="{note_url(tr)}" hreflang="{other}">{"Read in English" if es else "Leer en español"}</a></p>' if tr else "")
    crumbs = (f'<nav class="breadcrumb" aria-label="Breadcrumb"><ol><li><a href="{url("home", lang)}">{e(L["nav"]["home"])}</a></li>'
              f'<li><a href="{url("notes", lang)}">{e(L["nav"]["notes"])}</a></li><li aria-current="page">{e(n["title"])}</li></ol></nav>')
    article_ld = {"@type": "BlogPosting", "@id": abs_url(path) + "#article", "headline": n["title"], "description": n["description"],
                  "datePublished": n["date"], "dateModified": n.get("updated", n["date"]), "inLanguage": lang,
                  "author": {"@id": SITE + "/#person"}, "publisher": {"@id": SITE + "/#person"},
                  "mainEntityOfPage": abs_url(path), "image": SITE + f"/assets/img/og-{lang}.jpg"}
    body = f"""<article class="note">
<header class="page-head band"><div class="wrap narrow">{crumbs}
<h1>{e(n["title"])}</h1>
<p class="note-byline">{e(PROFILE["name"])} · <time datetime="{n["date"]}">{fmt_date(n["date"], lang)}</time></p>{tr_link}{draft}
</div></header>
<div class="section"><div class="wrap narrow prose">{md_to_html(n["body"])}
<p class="note-back"><a href="{url("notes", lang)}">{"← Todas las notas" if es else "← All notes"}</a></p></div></div>
</article>"""
    return layout(lang, "note", body, title=n["title"], description=n["description"], path=path,
                  alt_path=note_url(tr) if tr else url("notes", other), ld_extra=[article_ld], translated=bool(tr),
                  robots="noindex,follow" if n["status"] == "borrador" else "index,follow")


# --------------------------------------------------------------------------- build
PAGES = {"home": page_home, "about": page_about, "research": page_research, "leadership": page_leadership,
         "publications": page_publications, "teaching": page_teaching,
         "collaborate": page_collaborate, "cv": page_cv, "bio": page_bio}
if "notes" in ROUTES:
    PAGES["notes"] = page_notes


WRITTEN: set = set()
MANIFEST = ".sitio-generado.txt"   # dotfile: GitHub Pages (Jekyll) never publishes it


def write(path: str, text: str):
    p = OUT / path.lstrip("/")
    if path.endswith("/"): p = p / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    WRITTEN.add(p.relative_to(OUT).as_posix())


def copy_static():
    for src in STATIC.rglob("*"):
        if src.is_file():
            rel = src.relative_to(STATIC).as_posix()
            dst = OUT / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            WRITTEN.add(rel)


def build(publish=False):
    """publish=False → ./_site (preview).  publish=True → repository root, next to _fuente/,
    for GitHub Pages "Deploy from a branch: main / (root)". Only files listed in the previous
    manifest are ever deleted, so nothing else in the repository is touched."""
    global VER, OUT
    if publish:
        OUT = ROOT.parent
        old = (OUT / MANIFEST).read_text(encoding="utf-8").split() if (OUT / MANIFEST).exists() else []
    else:
        if OUT.exists(): shutil.rmtree(OUT)
        OUT.mkdir(parents=True)
        old = []
    validate()
    copy_static()
    VER = asset_version()
    write("/assets/img/dipole-field.svg", dipole_field_svg())
    for lang in LANGS:
        for key, fn in PAGES.items():
            write(url(key, lang), fn(lang))
    for n in NOTES:
        write(note_url(n), page_note(n))
    write("/404.html", page_404("es"))
    write("/en/404.html", page_404("en"))
    for old_url, new in I18N["legacy_redirects"].items():
        write(old_url, redirect_page(new))
    urls = []
    for key in ROUTES:
        for lang in LANGS:
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{abs_url(url(key, l))}"/>' for l in LANGS)
            alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{abs_url(url(key, "en"))}"/>'
            pr = "1.0" if key == "home" else "0.8"
            urls.append(f"<url><loc>{abs_url(url(key, lang))}</loc><lastmod>{BUILD_DATE}</lastmod><priority>{pr}</priority>{alts}</url>")
    for n in NOTES:
        if n["status"] == "publicado":
            urls.append(f"<url><loc>{abs_url(note_url(n))}</loc><lastmod>{n.get('updated', n['date'])}</lastmod><priority>0.6</priority></url>")
    write("/sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">' + "".join(urls) + "</urlset>\n")
    write("/robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    write("/CNAME", SITE.replace("https://", "") + "\n")
    if publish:
        for rel in old:
            if rel not in WRITTEN and not rel.startswith("_fuente/") and (OUT / rel).is_file():
                (OUT / rel).unlink()
        (OUT / MANIFEST).write_text("\n".join(sorted(WRITTEN)) + "\n", encoding="utf-8")
    else:
        (OUT / ".nojekyll").write_text("", encoding="utf-8")
    n = sum(1 for w in WRITTEN if w.endswith(".html"))
    where = "repository root (ready for GitHub Pages)" if publish else "_site/ (preview)"
    print(f"Built {n} HTML files into {where} · assets v{VER}")


if __name__ == "__main__":
    build(publish="--publish" in sys.argv)
    if "--serve" in sys.argv:
        import functools, http.server
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        print("Serving on http://localhost:8000  (Ctrl+C to stop)")
        http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler).serve_forever()
