"""Merge tooltip assignments from all tiles into raw/tree/known.json (global coords).

Uses raw/tree/registry.json (pixel -> global affine per tile). Assignment files
raw/tree/<tile>_tips.json map keys -> {lx, ly, files}.
Usage: python tools/merge_tree.py t0 tA tB ...
"""
import json
import sys

import numpy as np

S = 2560 / 1456.0
X0, Y0 = 415, 278
reg = json.load(open("raw/tree/registry.json"))
known = []
for t in sys.argv[1:]:
    A = np.array(reg[t]["A"])
    try:
        tips = json.load(open(f"raw/tree/{t}_tips.json"))
    except FileNotFoundError:
        continue
    for k, v in tips.items():
        p = np.array([(v["lx"] - X0) * S, (v["ly"] - Y0) * S, 1.0])
        g = A @ p
        dup = None
        for kn in known:
            if (kn["g"][0] - g[0]) ** 2 + (kn["g"][1] - g[1]) ** 2 < 0.3 ** 2:
                dup = kn
                break
        rec = {"tile": t, "g": [round(float(g[0]), 3), round(float(g[1]), 3)],
               "files": [f"{t}/{f}" for f in v["files"]]}
        if dup:
            dup['files'].extend(rec['files'])
        else:
            known.append(rec)
json.dump(known, open("raw/tree/known.json", "w"))
print(len(known), "unique nodes", sum(1 for k in known if "alt" in k), "with duplicates")

