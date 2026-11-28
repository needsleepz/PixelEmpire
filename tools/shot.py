"""Screenshot wiki pages with headless Chromium for design QA.

Usage: python tools/shot.py <path> <w> <h> <out.png> [--full] [--js "code"] [--wait ms]
<path> is relative to http://localhost:8765/ (the preview server).
"""
import sys

from playwright.sync_api import sync_playwright

path, w, h, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
full = "--full" in sys.argv
js = sys.argv[sys.argv.index("--js") + 1] if "--js" in sys.argv else None
wait = int(sys.argv[sys.argv.index("--wait") + 1]) if "--wait" in sys.argv else 1200
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=w < 700, has_touch=w < 700)
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.goto("http://localhost:8765/" + path, wait_until="networkidle")
    pg.wait_for_timeout(wait)
    if js:
        pg.evaluate(js)
        pg.wait_for_timeout(700)
    pg.screenshot(path=out, full_page=full)
    print("errors:", errors[:5])
    b.close()
