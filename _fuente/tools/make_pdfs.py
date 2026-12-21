#!/usr/bin/env python3
"""
Regenerates the public CV PDFs from the web CV (single source of truth: ./content).

    pip install playwright && playwright install chromium
    python3 tools/build.py && python3 tools/make_pdfs.py && python3 tools/build.py

Output: static/assets/docs/cv-dagoberto-mayorca-{es,en}.pdf
The public PDFs deliberately contain no phone number, ID number, birth date or home address.
"""
import functools
import http.server
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "_site"
DOCS = ROOT / "static/assets/docs"
PAGES = {"es": "/hoja-de-vida/", "en": "/en/cv/"}
FOOT = {"es": "Dagoberto Mayorca Torres · Hoja de vida", "en": "Dagoberto Mayorca Torres · Curriculum vitae"}


def main():
    DOCS.mkdir(parents=True, exist_ok=True)
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE))
    handler = type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None})
    handler = functools.partial(handler, directory=str(SITE))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_port}"
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        for lang, path in PAGES.items():
            pg.goto(base + path, wait_until="networkidle")
            pg.emulate_media(media="print")
            out = DOCS / f"cv-dagoberto-mayorca-{lang}.pdf"
            pg.pdf(path=str(out), format="A4", print_background=True, display_header_footer=True,
                   header_template="<span></span>",
                   footer_template=f'<div style="font:8px sans-serif;color:#555;width:100%;padding:0 15mm;display:flex;justify-content:space-between"><span>{FOOT[lang]} · dagoberto-mayorca.com</span><span><span class="pageNumber"></span>/<span class="totalPages"></span></span></div>',
                   margin={"top": "16mm", "bottom": "18mm", "left": "15mm", "right": "15mm"})
            print("wrote", out.relative_to(ROOT))
        b.close()
    srv.shutdown()


if __name__ == "__main__":
    main()
