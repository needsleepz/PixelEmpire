"""List known nodes whose tooltip capture is bad, mapped into the current view.

Bad = crop narrower than 60 px, no OCR text, or the parsed kind is "other:*"
(truncated title). Usage: python tools/redo_list.py <tile-in-registry-for-current-view>
Prints hover coords (logical) for bad nodes inside the safe view area, and
writes raw/tree/redo.json with all bad node indices.
"""
import json
import sys

import numpy as np
from PIL import Image

S = 2560 / 1456.0
X0, Y0 = 415, 278
view = sys.argv[1]
reg = json.load(open("raw/tree/registry.json"))
A = np.array(reg[view]["A"])
Ainv = np.linalg.inv(np.vstack([A, [0, 0, 1]]))
known = json.load(open("raw/tree/known.json"))
cache = json.load(open("raw/tree/ocr.json"))
done = set(json.load(open("raw/tree/redo_done.json"))) if len(sys.argv) > 2 else set()
bad = []
for i, n in enumerate(known):
    f = n["files"][-1]
    w = Image.open(f"raw/tips/{f}").width
    lines = [l for l in cache.get(f, []) if "text" in l]
    title_ok = bool(lines) and lines[0]["c"] in ("white", "gold", "orange") and lines[0]["text"][:1].isupper()
    if w < 60 or not title_ok:
        bad.append(i)
hov = []
for i in bad:
    gx, gy = known[i]["g"]
    p = Ainv @ np.array([gx, gy, 1.0])
    lx, ly = X0 + p[0] / S, Y0 + p[1] / S
    if 425 <= lx <= 1032 and 284 <= ly <= 592 and not (lx > 890 and ly < 335):
        hov.append([round(lx), round(ly)])
json.dump(bad, open("raw/tree/redo.json", "w"))
print(f"bad={len(bad)} in_view={len(hov)}")
print(json.dumps(hov, separators=(",", ":")))
