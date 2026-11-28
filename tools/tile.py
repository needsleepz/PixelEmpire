"""Grab current tree view, detect nodes, estimate pan offset vs reference.

Usage:
  python tools/tile.py ref               -> saves raw/tree/ref.png
  python tools/tile.py <name>            -> raw/tree/<name>.png/.json, prints hover list
Region (logical): x 415..1040, y 278..598. Safe hover area excludes edges and
top-right buttons. Global coords = logical - offset (offset = pan vs ref).
"""
import json
import subprocess
import sys

import cv2
import numpy as np

S = 2560 / 1456.0
X0, Y0, X1, Y1 = 415, 278, 1040, 598
name = sys.argv[1]
png = f"raw/tree/{name}.png"
subprocess.run([sys.executable, "tools/grab.py", png, str(X0), str(Y0), str(X1), str(Y1)], check=True,
               capture_output=True)
if name == "ref":
    print("ref saved")
    sys.exit()
subprocess.run([sys.executable, "tools/detect_nodes.py", png, f"raw/tree/{name}_det.json"], check=True,
               capture_output=True)
ref = cv2.imread("raw/tree/ref.png", 0).astype(np.float32)
cur = cv2.imread(png, 0).astype(np.float32)
(dx, dy), resp = cv2.phaseCorrelate(ref, cur)
dx, dy = dx / S, dy / S  # logical pan of content vs ref
pts = json.load(open(f"raw/tree/{name}_det.json"))
hov = []
for p in pts:
    lx = X0 + p["x"] / S
    ly = Y0 + p["y"] / S
    if lx < 425 or lx > 1032 or ly < 284 or ly > 590:
        continue
    if lx > 890 and ly < 335:  # buttons
        continue
    hov.append([round(lx), round(ly), round(lx - dx, 1), round(ly - dy, 1), p["r"]])
# snake order by rows of 18px
hov.sort(key=lambda h: (h[1] // 18, h[0] if (h[1] // 18) % 2 == 0 else -h[0]))
json.dump({"offset": [dx, dy], "resp": resp, "nodes": hov}, open(f"raw/tree/{name}.json", "w"))
print(f"offset=({dx:.1f},{dy:.1f}) resp={resp:.2f} n={len(hov)}")
print(json.dumps([[h[0], h[1]] for h in hov], separators=(",", ":")))
