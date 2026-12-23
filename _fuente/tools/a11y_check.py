#!/usr/bin/env python3
"""
Accessibility (axe-core, WCAG 2.0/2.1/2.2 A+AA rules) and load-performance audit of the built site.

    npm install axe-core           # once, in the repository root (node_modules is git-ignored)
    pip install playwright && playwright install chromium
    python3 tools/build.py && python3 tools/a11y_check.py [--json report.json]
"""
import functools
import http.server
import json
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "_site"
AXE = next((p for p in [ROOT / "node_modules/axe-core/axe.min.js", Path.home() / "node_modules/axe-core/axe.min.js"] if p.exists()), None)
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]


def main():
    if not AXE: sys.exit("axe-core not found: run `npm install axe-core`")
    handler = type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None})
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(handler, directory=str(SITE)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_port}"
    pages = sorted("/" + str(p.relative_to(SITE)).replace("index.html", "") for p in SITE.rglob("index.html")
                   if 'http-equiv="refresh"' not in p.read_text(encoding="utf-8"))  # skip redirect stubs
    report, total = [], 0
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for width in (1366, 390):
            pg = b.new_page(viewport={"width": width, "height": 900}, bypass_csp=True)  # only so axe can be injected
            errs = []
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda ex: errs.append(str(ex)))
            for path in pages:
                pg.goto(base + path, wait_until="load")
                perf = pg.evaluate("""() => { const n = performance.getEntriesByType('navigation')[0];
                    const r = performance.getEntriesByType('resource'); const fcp = performance.getEntriesByName('first-contentful-paint')[0];
                    return {transfer: r.reduce((s, x) => s + (x.encodedBodySize || 0), 0) + (n.encodedBodySize || 0),
                            requests: r.length + 1, domContentLoaded: Math.round(n.domContentLoadedEventEnd), fcp: fcp ? Math.round(fcp.startTime) : null}; }""")
                pg.add_script_tag(path=str(AXE))
                res = pg.evaluate("t => axe.run(document, {runOnly: {type: 'tag', values: t}})", TAGS)
                v = [{"id": x["id"], "impact": x["impact"], "nodes": len(x["nodes"]), "help": x["help"],
                      "targets": [n["target"] for n in x["nodes"][:3]]} for x in res["violations"]]
                total += sum(x["nodes"] for x in v)
                report.append({"page": path, "width": width, "violations": v, "passes": len(res["passes"]), "perf": perf, "console_errors": list(errs)})
                errs.clear()
                flag = "OK " if not v else "FAIL"
                print(f"{flag} {width:>4}px {path:<32} passes={len(res['passes']):>2} violations={len(v)} weight={perf['transfer']/1024:.0f}KB req={perf['requests']} FCP={perf['fcp']}ms")
                for x in v: print(f"      - [{x['impact']}] {x['id']}: {x['help']} ({x['nodes']}) {x['targets']}")
            pg.close()
        b.close()
    srv.shutdown()
    if "--json" in sys.argv:
        Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"\nTotal violating nodes: {total}")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
