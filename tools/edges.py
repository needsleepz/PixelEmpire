"""Detect connections between passive nodes from the registered tile images.

For each node pair within MAXD units, pick a tile where both are well inside,
sample the segment between their rims and score how much of it looks like a
link line (low-saturation grey, brighter than the purple background).
Writes edges into data/passive_tree.json ("edges": [[a, b], ...]) and an
overlay raw/tree/edges.png for checking.
Usage: python tools/edges.py
"""
import json
import math

import cv2
import numpy as np

MAXD = 1.75
data = json.load(open("data/passive_tree.json", encoding="utf-8"))
nodes = data["nodes"]
# drop exact duplicates (same name+stats very close)
keep = []
for n in nodes:
    if any(math.hypot(n["x"] - k["x"], n["y"] - k["y"]) < 0.5 and n["name"] == k["name"] and n["stats"] == k["stats"]
           for k in keep):
        continue
    keep.append(n)
for i, n in enumerate(keep):
    n["id"] = i
nodes = keep
reg = json.load(open("raw/tree/registry.json"))
tiles = []
for name, r in reg.items():
    A = np.vstack([np.array(r["A"]), [0, 0, 1]])
    img = cv2.imread(r["png"])
    if img is None:
        continue
    tiles.append((name, np.linalg.inv(A), cv2.cvtColor(img, cv2.COLOR_BGR2HSV), img.shape))


def to_px(Ainv, x, y):
    p = Ainv @ np.array([x, y, 1.0])
    return p[0], p[1]


def score(a, b):
    best = None
    for name, Ainv, hsv, shape in tiles:
        ax, ay = to_px(Ainv, a["x"], a["y"])
        bx, by = to_px(Ainv, b["x"], b["y"])
        h, w = shape[:2]
        m = min(ax, ay, bx, by, w - ax, w - bx, h - ay, h - by)
        if m < 15:
            continue
        if ax > w - 240 and ay < 110 or bx > w - 240 and by < 110:
            continue
        if best is None or m > best[0]:
            best = (m, hsv, ax, ay, bx, by, Ainv)
    if best is None:
        return None
    _, hsv, ax, ay, bx, by, Ainv = best
    L = math.hypot(bx - ax, by - ay)
    unit = math.hypot(*(to_px(Ainv, 1, 0)[i] - to_px(Ainv, 0, 0)[i] for i in range(2)))
    rim = 0.28 * unit
    if L < 2 * rim + 3:
        return None
    hits = tot = 0
    for t in np.linspace(rim / L, 1 - rim / L, 24):
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        best_px = 0
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                hh, ss, vv = hsv[int(round(y + dy)), int(round(x + dx))]
                if ss < 95 and vv > 48:
                    best_px = 1
        hits += best_px
        tot += 1
    return hits / tot


def blocked(a, b):
    """True if another node sits on the segment a-b (then a-b is really two links)."""
    ax, ay, bx, by = a["x"], a["y"], b["x"], b["y"]
    L2 = (bx - ax) ** 2 + (by - ay) ** 2
    for c in nodes:
        if c is a or c is b:
            continue
        t = ((c["x"] - ax) * (bx - ax) + (c["y"] - ay) * (by - ay)) / L2
        if 0.08 < t < 0.92:
            px, py = ax + t * (bx - ax), ay + t * (by - ay)
            if math.hypot(c["x"] - px, c["y"] - py) < 0.3:
                return True
    return False


cand = []
for i, a in enumerate(nodes):
    for b in nodes[i + 1:]:
        d = math.hypot(a["x"] - b["x"], a["y"] - b["y"])
        if d > MAXD or blocked(a, b):
            continue
        s = score(a, b)
        if s is not None and s >= 0.8:
            cand.append([a["id"], b["id"], round(s, 2), d])
# prefer strong, short links; cap degree at 4
cand.sort(key=lambda e: (-e[2], e[3]))
deg0 = {}
edges = []
for a, b, s, d in cand:
    if deg0.get(a, 0) >= 4 or deg0.get(b, 0) >= 4:
        continue
    deg0[a] = deg0.get(a, 0) + 1
    deg0[b] = deg0.get(b, 0) + 1
    edges.append([a, b, s])
# manual corrections from the review sheets (keyed by node position)
try:
    over = json.load(open("data/tree_overrides.json", encoding="utf-8"))
except FileNotFoundError:
    over = {}
applied = 0
for key, v in over.items():
    ox, oy = (float(t) for t in key[1:].split(","))
    n = min(nodes, key=lambda m: (m["x"] - ox) ** 2 + (m["y"] - oy) ** 2)
    if math.hypot(n["x"] - ox, n["y"] - oy) < 0.15:
        n["stats"], n["desc"] = v["stats"], v["desc"]
        if v.get("note"):
            n["note"] = v["note"]
        n.pop("check", None)
        applied += 1
print("overrides applied:", applied)
data["nodes"] = nodes
data["edges"] = [[e[0], e[1]] for e in edges]
json.dump(data, open("data/passive_tree.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
deg = {}
for a, b, _ in edges:
    deg[a] = deg.get(a, 0) + 1
    deg[b] = deg.get(b, 0) + 1
print(len(nodes), "nodes", len(edges), "edges", "isolated:", sum(1 for n in nodes if n["id"] not in deg))
img = np.zeros((900, 900, 3), np.uint8)
P = lambda n: (int(450 + n["x"] * 24), int(450 + n["y"] * 24))
for a, b, s in edges:
    cv2.line(img, P(nodes[a]), P(nodes[b]), (90, 90, 90), 1)
col = {"small": (200, 200, 200), "notable": (0, 200, 255), "keystone": (0, 128, 255), "master": (255, 255, 255),
       "socket": (255, 0, 255), "gate": (0, 255, 0), "origin": (0, 0, 255)}
for n in nodes:
    cv2.circle(img, P(n), 4 if n["kind"] == "small" else 6, col.get(n["kind"], (0, 0, 255)), -1)
cv2.imwrite("raw/tree/edges.png", img)
