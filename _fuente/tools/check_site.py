#!/usr/bin/env python3
"""
Quality gate for the built site (zero dependencies). Run after build.py; used by GitHub Actions.

Checks: internal links and assets resolve, unique ids, one <h1>, lang/title/description/canonical,
hreflang pairs, parseable JSON-LD, images with alt, external links over https, no sensitive data.
Exit code 1 if any error is found.
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, unquote

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "_site"
DOMAIN = "dagoberto-mayorca.com"
# Patterns that must never appear in the public site (phone numbers, national ID, birth date, home address)
SENSITIVE = [r"\b3\d{2}\s?\d{3}\s?\d{4}\b", r"\b10838\d{5}\b", r"1986-06-23", r"(?i)cra\.?\s*32\s*#", r"(?i)c[ée]dula"]


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.ids, self.h1, self.imgs, self.meta, self.ld, self.alts = [], [], 0, [], {}, [], []
        self.lang = None; self.title = ""; self._t = False; self._ld = False; self._buf = ""

    def handle_starttag(self, tag, a):
        a = dict(a)
        if "id" in a: self.ids.append(a["id"])
        if tag == "html": self.lang = a.get("lang")
        if tag == "h1": self.h1 += 1
        if tag == "title": self._t = True
        if tag in ("a", "link") and a.get("href"): self.links.append((tag, a["href"], a.get("rel", ""), a.get("hreflang")))
        if tag in ("img", "script", "source") and (a.get("src") or a.get("srcset")):
            for s in (a.get("srcset") or a.get("src")).split(","):
                self.links.append((tag, s.strip().split(" ")[0], "", None))
        if tag == "img": self.imgs.append(a)
        if tag == "meta": self.meta[a.get("name") or a.get("property") or a.get("http-equiv") or ""] = a.get("content", "")
        if tag == "script" and a.get("type") == "application/ld+json": self._ld = True; self._buf = ""

    def handle_endtag(self, tag):
        if tag == "title": self._t = False
        if tag == "script" and self._ld: self.ld.append(self._buf); self._ld = False

    def handle_data(self, d):
        if self._t: self.title += d
        if self._ld: self._buf += d


def resolve(page: Path, href: str):
    u = urlparse(href)
    if u.scheme in ("mailto", "tel", "data", "javascript"): return None
    if u.scheme in ("http", "https"):
        if u.netloc != DOMAIN: return None
        path = u.path
    else:
        path = u.path
        if not path: return None
        if not path.startswith("/"):
            path = "/" + str((page.parent.relative_to(SITE) / path)).replace("\\", "/")
    p = SITE / unquote(path).lstrip("/")
    if path.endswith("/") or p.is_dir(): p = p / "index.html"
    return p


def main():
    errors, warnings = [], []
    pages = sorted(p for p in SITE.rglob("*.html") if not any(x.startswith(("_", ".")) for x in p.relative_to(SITE).parts))  # Pages never publishes _x or .x
    for page in pages:
        rel = "/" + str(page.relative_to(SITE))
        txt = page.read_text(encoding="utf-8")
        is_redirect = 'http-equiv="refresh"' in txt
        p = P(); p.feed(txt)
        for pat in SENSITIVE:
            if re.search(pat, re.sub(r"<[^>]+>", " ", txt)): errors.append(f"{rel}: sensitive pattern {pat}")
        for tag, href, rel_attr, _ in p.links:
            if href.startswith("http://") and DOMAIN not in href: warnings.append(f"{rel}: non-https link {href}")
            t = resolve(page, href.split("?")[0].split("#")[0] if not href.startswith("#") else "")
            if t is not None and not t.exists(): errors.append(f"{rel}: broken {tag} -> {href}")
        if is_redirect: continue
        dup = {i for i in p.ids if p.ids.count(i) > 1}
        if dup: errors.append(f"{rel}: duplicate ids {dup}")
        if p.h1 != 1: errors.append(f"{rel}: expected one <h1>, found {p.h1}")
        if p.lang not in ("es", "en"): errors.append(f"{rel}: missing/invalid html lang")
        if not p.title.strip(): errors.append(f"{rel}: empty <title>")
        if len(p.meta.get("description", "")) < 50: errors.append(f"{rel}: short meta description")
        if not any(l[2] == "canonical" for l in p.links): errors.append(f"{rel}: no canonical")
        alts = {l[3] for l in p.links if l[2] == "alternate"}
        single_lang_note = (rel.startswith(("/notas/", "/en/notes/")) and not rel.endswith(("/notas/index.html", "/notes/index.html")) and not alts)  # a note without translation
        if "404" not in rel and not single_lang_note and alts != {"es", "en", "x-default"}: errors.append(f"{rel}: incomplete hreflang")
        for img in p.imgs:
            if "alt" not in img: errors.append(f"{rel}: <img> without alt ({img.get('src')})")
            if not (img.get("width") and img.get("height")): warnings.append(f"{rel}: <img> without width/height")
        for block in p.ld:
            try: json.loads(block)
            except Exception as ex: errors.append(f"{rel}: invalid JSON-LD ({ex})")
        if "style=\"" in txt: errors.append(f"{rel}: inline style attribute (blocked by CSP)")
    for f in ("sitemap.xml", "robots.txt", "CNAME", "favicon.svg", "index.html"):
        if not (SITE / f).exists(): errors.append(f"missing /{f}")
    print(f"Checked {len(pages)} HTML files: {len(errors)} errors, {len(warnings)} warnings")
    for w in warnings: print("WARN ", w)
    for x in errors: print("ERROR", x)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
