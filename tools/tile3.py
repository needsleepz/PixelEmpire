"""Grab the current tree view, register it (SIFT), detect nodes, list new ones.

Usage: python tools/tile3.py <name> [--nograb]
Writes raw/tree/<name>.json {"nodes": [[lx, ly, gx, gy, r], ...]} with only nodes
not already in raw/tree/known.json; prints the hover list.
"""
import json
import subprocess
import sys

import numpy as np

S = 2560 / 1456.0
X0, Y0, X1, Y1 = 415, 278, 1040, 598
name = sys.argv[1]
png = f"raw/tree/{name}.png"
if "--nograb" not in sys.argv:
    subprocess.run([sys.executable, "tools/grab.py", png, str(X0), str(Y0), str(X1), str(Y1)], check=True,
                   capture_output=True)
r = subprocess.run([sys.executable, "tools/register.py", name], capture_output=True, text=True)
print(r.stdout.strip() or r.stderr.strip())
reg = json.load(open("raw/tree/registry.json"))
A = np.array(reg[name]["A"])
subprocess.run([sys.executable, "tools/detect_nodes.py", png, f"raw/tree/{name}_det.json"], check=True,
               capture_output=True)
try:
    known = json.load(open("raw/tree/known.json"))
except FileNotFoundError:
    known = []
kg = np.array([k["g"] for k in known]) if known else np.zeros((0, 2))
hov = []
for p in json.load(open(f"raw/tree/{name}_det.json")):
    lx, ly = X0 + p["x"] / S, Y0 + p["y"] / S
    if lx < 425 or lx > 1032 or ly < 284 or ly > 592 or (lx > 890 and ly < 335) or p["r"] > 13:
        continue
    g = A @ np.array([p["x"], p["y"], 1.0])
    if len(kg) and np.min(np.sum((kg - g) ** 2, axis=1)) < 0.3 ** 2:
        continue
    hov.append([round(lx), round(ly), round(float(g[0]), 3), round(float(g[1]), 3), p["r"]])
hov.sort(key=lambda h: (h[1] // 18, h[0] if (h[1] // 18) % 2 == 0 else -h[0]))
json.dump({"nodes": hov}, open(f"raw/tree/{name}.json", "w"))
print(f"new nodes: {len(hov)}")
print(json.dumps([[h[0], h[1]] for h in hov], separators=(",", ":")))
