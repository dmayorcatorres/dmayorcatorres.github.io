#!/usr/bin/env python3
"""
Regenerates the image assets in static/ (run only when the photo or the brand changes).

    pip install pillow playwright && playwright install chromium
    python3 tools/make_images.py path/to/new-portrait.jpg

- Portrait: 4:5 crops at 480 and 800 px wide, WebP + JPEG, EXIF/GPS metadata stripped.
- Icons (favicon.svg, PNG fallbacks) and Open Graph cards (og-es.png, og-en.png).
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "static/assets/img"
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402  (reuses the monogram and the dipole artwork)


def portrait(src):
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    w, h = im.size
    th = int(w * 5 / 4)
    top = max(0, min(int(h * 0.03), h - th)) if th <= h else 0
    im = im.crop((0, top, w, top + min(th, h)))
    for width in (480, 800):
        r = im.resize((width, int(width * 5 / 4)), Image.LANCZOS)
        r.save(IMG / f"dagoberto-mayorca-{width}.jpg", "JPEG", quality=82, progressive=True, optimize=True)
        r.save(IMG / f"dagoberto-mayorca-{width}.webp", "WEBP", quality=80, method=6)


OG = """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:S;src:url(data:font/woff2;base64,{f_sans})}}
@font-face{{font-family:M;src:url(data:font/woff2;base64,{f_mono})}}
html,body{{margin:0;width:1200px;height:630px;background:#0B1F33;overflow:hidden}}
.art{{position:absolute;right:-180px;top:-60px;width:1100px;opacity:.95}}
.m{{position:absolute;left:80px;top:80px;width:96px;height:96px}}
h1{{position:absolute;left:80px;top:215px;margin:0;font:600 76px/1.05 S;color:#fff;letter-spacing:-2px}}
p{{position:absolute;left:84px;margin:0;font:400 22px/1.4 M;color:#4FD1C5;letter-spacing:2px;text-transform:uppercase}}
.r{{top:400px;color:#B9C4D0;font-size:21px;letter-spacing:.5px;text-transform:none;width:760px}}
.u{{top:520px;font-size:20px}}
</style></head><body><div class="art">{art}</div><div class="m">{mono}</div>
<h1>Dagoberto<br>Mayorca</h1><p class="r">{role}</p><p class="u">dagoberto-mayorca.com</p></body></html>"""


def icons_and_og():
    from playwright.sync_api import sync_playwright
    (ROOT / "static/favicon.svg").write_text(build.MONOGRAM.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" '), encoding="utf-8")
    import base64
    fdir = ROOT / "static/assets/fonts"
    f_sans = base64.b64encode((fdir / "ibm-plex-sans-latin-600-normal.woff2").read_bytes()).decode()
    f_mono = base64.b64encode((fdir / "ibm-plex-mono-latin-400-normal.woff2").read_bytes()).decode()
    roles = {"es": "Doctor en TIC · Investigación en inteligencia artificial · Gestión tecnológica",
             "en": "PhD in ICT · Artificial intelligence research · Technology management"}
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        for size, name in ((32, "favicon-32.png"), (180, "apple-touch-icon.png"), (192, "icon-192.png"), (512, "icon-512.png")):
            pg.set_viewport_size({"width": size, "height": size})
            pg.set_content(f'<html><body style="margin:0;background:#0B1F33">{build.MONOGRAM.replace("<svg ", f"<svg width={size} height={size} ")}</body></html>')
            pg.screenshot(path=str(ROOT / "static" / name), omit_background=False)
        pg.set_viewport_size({"width": 1200, "height": 630})
        for lang, role in roles.items():
            pg.set_content(OG.format(f_sans=f_sans, f_mono=f_mono, art=build.dipole_field_svg("dark"), mono=build.MONOGRAM, role=role))
            pg.wait_for_timeout(600)
            pg.screenshot(path=str(IMG / f"og-{lang}.jpg"), type="jpeg", quality=86)
        b.close()


if __name__ == "__main__":
    IMG.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 1:
        portrait(sys.argv[1])
    icons_and_og()
    print("Images regenerated in static/")
