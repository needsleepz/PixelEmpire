"""Rebuild data/passive_tree.json (+ data/th/) and the node atlas from the redesigned-tree captures.

Inputs: raw/tree2/work/graph.json (tools/tree2_graph.py), the old data/passive_tree.json (names,
tooltips, ids), assets/tree/atlas.* (old icons).
- old nodes are fitted onto the new detections with one similarity transform (median error ~1 px)
  and keep their id, name, stats, tooltip and icon;
- new nodes (the DEX/INT outer arcs etc.) get fresh ids, a generic name and "unread": true;
- links inside the captured area come from the captures; old nodes outside it keep their old
  positions and links and get "approx": true (raw/tree2/MISSING.md lists those regions);
- layout facts the renderer needs (gold ring, dotted rings, labels) go in "layout".
Usage: python tools/tree2_build.py  (after tools/tree2_mosaic.py, tree2_detect.py, tree2_graph.py)
"""
import json
import math
import os

import cv2
import numpy as np

W = "raw/tree2/work/"
g = json.load(open(W + "graph.json"))
old_en = json.load(open("data/passive_tree.json", encoding="utf-8"))
old_th = json.load(open("data/th/passive_tree.json", encoding="utf-8"))
if "layout" in old_en:  # already rebuilt: start again from the pre-redesign copy
    old_en = json.load(open(W + "old_passive_tree.json", encoding="utf-8"))
    old_th = json.load(open(W + "old_passive_tree_th.json", encoding="utf-8"))
else:
    json.dump(old_en, open(W + "old_passive_tree.json", "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(old_th, open(W + "old_passive_tree_th.json", "w", encoding="utf-8"), ensure_ascii=False)
    for f in ("atlas.webp", "atlas.json"):
        if not os.path.exists(W + "old_" + f):
            open(W + "old_" + f, "wb").write(open("assets/tree/" + f, "rb").read())
oldN = old_en["nodes"]
thById = {n["id"]: n for n in old_th["nodes"]}
cov = cv2.imread(W + "coverage.png", 0)
covd = cv2.erode(cov, np.ones((25, 25), np.uint8))
mosaic = cv2.imread(W + "mosaic.png")

NP = np.array([[n["x"], n["y"]] for n in g["nodes"]])
OP = np.array([[o["x"], o["y"]] for o in oldN])


def fit(src, dst):
    X = np.c_[src[:, 0], -src[:, 1], np.ones(len(src)), np.zeros(len(src))]
    Y = np.c_[src[:, 1], src[:, 0], np.zeros(len(src)), np.ones(len(src))]
    a, b, tx, ty = np.linalg.lstsq(np.vstack([X, Y]), np.r_[dst[:, 0], dst[:, 1]], rcond=None)[0]
    return np.array([[a, -b, tx], [b, a, ty]])


cx, cy = g["center"]
A = np.array([[g["ring"] / 7.62, 0, cx], [0, g["ring"] / 7.62, cy]])
for th in (14, 10, 8, 7, 7, 7):
    T = OP @ A[:, :2].T + A[:, 2]
    d = np.hypot(T[:, None, 0] - NP[None, :, 0], T[:, None, 1] - NP[None, :, 1])
    sel = d.min(1) < th
    A = fit(OP[sel], NP[d.argmin(1)[sel]])
T = OP @ A[:, :2].T + A[:, 2]
d = np.hypot(T[:, None, 0] - NP[None, :, 0], T[:, None, 1] - NP[None, :, 1])
S = math.hypot(A[0, 0], A[1, 0])  # px per world unit
Ainv = np.linalg.inv(np.vstack([A, [0, 0, 1]]))[:2]
print(f"old->new: {S:.3f} px/unit, rot {math.degrees(math.atan2(A[1, 0], A[0, 0])):.2f} deg")

# match: mutual nearest within 7 px, then leftovers within 11 px
o2n = {}
for i in range(len(oldN)):
    j = int(d[i].argmin())
    if d[i, j] < 7 and int(d[:, j].argmin()) == i:
        o2n[i] = j
taken = set(o2n.values())
for i in np.argsort(d.min(1)):
    i = int(i)
    if i in o2n:
        continue
    for j in np.argsort(d[i])[:3]:
        j = int(j)
        if d[i, j] < 11 and j not in taken:
            o2n[i] = j
            taken.add(j)
            break
n2o = {j: i for i, j in o2n.items()}
print("matched", len(o2n), "of", len(oldN), "old;", len(g["nodes"]) - len(n2o), "new nodes")


def inside(x, y):
    xi, yi = int(round(x)), int(round(y))
    return 0 <= yi < covd.shape[0] and 0 <= xi < covd.shape[1] and covd[yi, xi] > 0


def units(px, py):
    u = Ainv @ np.array([px, py, 1.0])
    return round(float(u[0]), 3), round(float(u[1]), 3)


RING_PX = g["ring"]
nodes_en, nodes_th = [], []
newid = max(o["id"] for o in oldN) + 1
id_of_new = {}
for j, p in enumerate(g["nodes"]):
    x, y = units(p["x"], p["y"])
    if j in n2o:
        o = oldN[n2o[j]]
        ne = dict(o, x=x, y=y)
        nt = dict(thById[o["id"]], x=x, y=y)
    else:
        r, dark = p["r"], p["dark"]
        inner = math.hypot(p["x"] - cx, p["y"] - cy) < RING_PX
        kind = "socket" if dark and inner else "keystone" if r >= 10.4 else "notable" if r >= 7.9 else "small"
        nm = {"small": ("Passive", "พาสซีฟ"), "notable": ("Notable", "Notable"), "keystone": ("Keystone", "Keystone"),
              "socket": ("Rune Socket", "ช่องรูน")}[kind]
        ne = {"id": newid, "x": x, "y": y, "kind": kind, "name": nm[0], "stats": [], "desc": ["Tooltip not captured yet."],
              "src": "", "unread": True}
        nt = dict(ne, name=nm[1], desc=["ยังไม่ได้เก็บข้อความของโหนดนี้"])
        id_of_new[j] = newid
        newid += 1
    nodes_en.append(ne)
    nodes_th.append(nt)
idx = {j: (oldN[n2o[j]]["id"] if j in n2o else id_of_new[j]) for j in range(len(g["nodes"]))}
edges = {tuple(sorted((idx[i], idx[j]))) for i, j, _ in g["edges"]}
# old nodes the captures don't reach: keep them where the old layout had them
kept = 0
for i, o in enumerate(oldN):
    if i in o2n or inside(*T[i]):
        continue
    nodes_en.append(dict(o, approx=True))
    nodes_th.append(dict(thById[o["id"]], approx=True))
    kept += 1
oldonly = {n["id"] for n in nodes_en if n.get("approx")}
for a, b in old_en["edges"]:
    if a in oldonly or b in oldonly:
        edges.add(tuple(sorted((a, b))))
ids = {n["id"] for n in nodes_en}
edges = sorted([list(e) for e in edges if e[0] in ids and e[1] in ids and e[0] != e[1]])
print("kept old-only (outside captures):", kept, "edges", len(edges))

lay = {
    "ring": round(RING_PX / S, 3),
    "dots": [round(r / S, 3) for r in (53, 93, 120, 137, 169, 185)],  # dotted rings (radial profile of the capture)
    "labels": [["DEX", *units(811, 248), "#6fe39a", "dex"], ["INT", *units(1719, 252), "#86adff", "int"],
               ["STR", *units(811, 2 * cy - 248), "#ff7b7b", ""], ["FAI", *units(1719, 2 * cy - 252), "#f6d860", ""]],
    "covered_to_y": units(cx, 975)[1],
    "src": "raw/tree2 captures, 2026-11-30",
}
nodes_en.sort(key=lambda n: n["id"])
nodes_th.sort(key=lambda n: n["id"])
json.dump({"layout": lay, "nodes": nodes_en, "edges": edges}, open("data/passive_tree.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"layout": lay, "nodes": nodes_th, "edges": edges}, open("data/th/passive_tree.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---- atlas: old icons for old ids, new icons cut from the capture (alpha = round mask)
oa = cv2.imread(W + "old_atlas.webp", cv2.IMREAD_UNCHANGED)
om = json.load(open(W + "old_atlas.json"))
CELL, SC, COLS = om["cell"], om["scale"], 24
allids = [n["id"] for n in nodes_en]
rows = (len(allids) + COLS - 1) // COLS
atlas = np.zeros((rows * CELL, COLS * CELL, 4), np.uint8)
meta = {}
k = SC / S
newpos = {v: j for j, v in idx.items()}
for t, nid in enumerate(allids):
    r_, c_ = divmod(t, COLS)
    oy, ox = r_ * CELL, c_ * CELL
    if str(nid) in om["sprites"]:
        sx, sy, rr = om["sprites"][str(nid)]
        atlas[oy:oy + CELL, ox:ox + CELL] = oa[sy:sy + CELL, sx:sx + CELL]
        meta[str(nid)] = [ox, oy, rr]
        continue
    p = g["nodes"][newpos[nid]]
    h = int(math.ceil(p["r"] + 2))
    crop = mosaic[int(p["y"]) - h:int(p["y"]) + h + 1, int(p["x"]) - h:int(p["x"]) + h + 1]
    big = cv2.resize(crop, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    sz = min(big.shape[0], CELL)
    big = big[:sz, :sz]
    yy, xx = np.mgrid[:sz, :sz]
    rad = (p["r"] + 0.3) * k
    alpha = np.clip((rad - np.hypot(xx - sz / 2 + 0.5, yy - sz / 2 + 0.5)) * 2 + 0.5, 0, 1)
    cell = np.zeros((CELL, CELL, 4), np.uint8)
    o = (CELL - sz) // 2
    cell[o:o + sz, o:o + sz, :3] = big
    cell[o:o + sz, o:o + sz, 3] = (alpha * 255).astype(np.uint8)
    atlas[oy:oy + CELL, ox:ox + CELL] = cell
    meta[str(nid)] = [ox, oy, round(p["r"] / S, 2)]
cv2.imwrite("assets/tree/atlas.webp", atlas, [cv2.IMWRITE_WEBP_QUALITY, 92])
json.dump({"cell": CELL, "scale": SC, "sprites": meta}, open("assets/tree/atlas.json", "w"))
# attribute icons for the labels (leaf / eye), cut from the capture with a background key
for name, (x0, y0, x1, y1) in {"dex": (789, 227, 828, 272), "int": (1699, 236, 1740, 267)}.items():
    c = mosaic[y0:y1, x0:x1]
    bgv = np.median(np.concatenate([c[0], c[-1], c[:, 0], c[:, -1]]), axis=0)
    a = (np.abs(c.astype(int) - bgv).max(-1) > 22).astype(np.uint8) * 255
    cv2.imwrite(f"assets/tree/{name}.png", np.dstack([c, a]))
print("atlas", atlas.shape, "nodes", len(nodes_en))
