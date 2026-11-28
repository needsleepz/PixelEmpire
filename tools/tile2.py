"""Capture one tree tile reached by: zoom fully out, then 8 notches in at P.

Model (measured): view origin C' = P + (Q - P) * K, Q=(740.7,457.0), K=3.398,
scale = 23.24 logical px per tree unit (tree unit = red-node radius / 1).
Usage: python tools/tile2.py <name> <Px> <Py>
Writes raw/tree/<name>.json with nodes [lx, ly, gx, gy, r] where g = (l - C')/SCALE,
and prints the hover list (logical coords).
"""
import json
import subprocess
import sys

S = 2560 / 1456.0
Q = (740.7, 457.0)
K = 3.398
SCALE = 23.24
X0, Y0, X1, Y1 = 415, 278, 1040, 598
try:
    KNOWN = json.load(open('raw/tree/known.json'))
except FileNotFoundError:
    KNOWN = []
name, px, py = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
cx, cy = px + (Q[0] - px) * K, py + (Q[1] - py) * K
png = f"raw/tree/{name}.png"
subprocess.run([sys.executable, "tools/grab.py", png, str(X0), str(Y0), str(X1), str(Y1)], check=True,
               capture_output=True)
subprocess.run([sys.executable, "tools/detect_nodes.py", png, f"raw/tree/{name}_det.json"], check=True,
               capture_output=True)
pts = json.load(open(f"raw/tree/{name}_det.json"))
hov = []
for p in pts:
    lx, ly = X0 + p["x"] / S, Y0 + p["y"] / S
    if lx < 425 or lx > 1032 or ly < 284 or ly > 592:
        continue
    if lx > 890 and ly < 335:
        continue
    if p["r"] > 13:
        continue
    gx, gy = (lx - cx) / SCALE, (ly - cy) / SCALE
    if any((k['g'][0] - gx) ** 2 + (k['g'][1] - gy) ** 2 < 0.3 ** 2 for k in KNOWN):
        continue
    hov.append([round(lx), round(ly), round((lx - cx) / SCALE, 3), round((ly - cy) / SCALE, 3), p["r"]])
hov.sort(key=lambda h: (h[1] // 18, h[0] if (h[1] // 18) % 2 == 0 else -h[0]))
json.dump({"C": [cx, cy], "scale": SCALE, "nodes": hov}, open(f"raw/tree/{name}.json", "w"))
print(f"C=({cx:.1f},{cy:.1f}) n={len(hov)}")
print(json.dumps([[h[0], h[1]] for h in hov], separators=(",", ":")))


