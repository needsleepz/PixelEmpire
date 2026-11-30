"""Turn node detections (raw/tree2/work/det.json) into a graph: filter, classify, find links.

Links are the dark (or gold, when allocated) strokes the game draws between nodes; a pair is
linked when the straight segment between their rims runs over link pixels nearly all the way
and no other node sits on it. Writes raw/tree2/work/graph.json and graph_overlay.png.
"""
import json
import math

import cv2
import numpy as np

W = "raw/tree2/work/"
CX, CY, RING = 1263.5, 723.5, 213.8  # gold ring fit (see tools/tree2_mosaic.py)
img = cv2.imread(W + "mosaic.png")
cov = cv2.imread(W + "coverage.png", 0)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
v = hsv[..., 2].astype(int)
bg = cv2.medianBlur(hsv[..., 2], 41).astype(int)
# the game paints links in three flat colours: locked grey, tan (can allocate), gold (allocated)
rgb = img[..., ::-1].astype(int)
link = np.zeros(img.shape[:2], bool)
for c in [(46, 40, 58), (120, 100, 70), (255, 206, 90)]:
    link |= np.abs(rgb - np.array(c)).max(-1) <= 4
# nebula clouds can share the grey: keep only thin strokes (links are ~3-4 px wide)
lk = link.astype(np.uint8)
blob = cv2.dilate(cv2.morphologyEx(lk, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))), np.ones((3, 3), np.uint8))
link_raw = (np.abs(rgb - np.array((120, 100, 70))).max(-1) <= 4) | (np.abs(rgb - np.array((255, 206, 90))).max(-1) <= 4)  # tan/gold only
link &= blob == 0
yy, xx = np.mgrid[:img.shape[0], :img.shape[1]]
ringband = np.abs(np.hypot(xx - CX, yy - CY) - RING) < 6
link &= ~ringband
H, Wd = link.shape
covd = cv2.erode(cov, np.ones((25, 25), np.uint8))  # node fully inside captured area

det = json.load(open(W + "det.json"))
# DEX / INT labels and icons are not nodes
LABELS = [(785, 222, 838, 302), (1692, 228, 1748, 302)]
nodes = []
for p in det:
    x, y = p["x"], p["y"]
    if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in LABELS):
        continue
    if covd[int(y), int(x)] == 0:
        continue
    nodes.append(p)
# origin: its big white ring merges with the node above it in the detector
nodes = [n for n in nodes if math.hypot(n["x"] - CX, n["y"] - CY) > 22]
nodes.append({"x": CX, "y": CY + 1, "r": 10.5, "dark": False, "origin": True})
for x, y, r in [(1264, 694, 6.5)]:
    if all(math.hypot(n["x"] - x, n["y"] - y) > 6 for n in nodes):
        nodes.append({"x": x, "y": y, "r": r, "dark": False})
print("nodes", len(nodes))


def on_link(x, y, nx, ny):
    for o in (0, -1, 1):
        px, py = int(round(x + nx * o)), int(round(y + ny * o))
        if 0 <= px < Wd and 0 <= py < H and link[py, px]:
            return True
    return False


# a thick gold (allocated) link junction can look like a disc: drop "nodes" that are mostly link colour
def linkish(n):
    x, y, r = int(round(n["x"])), int(round(n["y"])), max(3, int(n["r"] * 0.7))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    m = (xx * xx + yy * yy) <= r * r
    win = link_raw[y - r:y + r + 1, x - r:x + r + 1]
    return win.shape == m.shape and win[m].mean() > 0.3


dropped = [n for n in nodes if not n.get("origin") and linkish(n)]
nodes = [n for n in nodes if n not in dropped]
print("dropped link-junction blobs:", [(n["x"], n["y"]) for n in dropped])
P = np.array([[n["x"], n["y"]] for n in nodes])
R = np.array([n["r"] for n in nodes])
edges = []
for i in range(len(nodes)):
    for j in range(i + 1, len(nodes)):
        dx, dy = P[j] - P[i]
        L = math.hypot(dx, dy)
        if L > 135 or L < R[i] + R[j] - 1:
            continue
        ux, uy = dx / L, dy / L
        a, b = R[i] + 0.5, L - R[j] - 0.5
        tight = b - a < 3
        if tight:  # rims almost touch: one link-coloured pixel in the gap is enough
            a, b = (a + b) / 2 - 2, (a + b) / 2 + 2
        # another node in the way?
        blocked = False
        for k in range(len(nodes)):
            if k in (i, j):
                continue
            t = (P[k] - P[i]) @ np.array([ux, uy])
            if a - 2 < t < b + 2:
                perp = abs((P[k][0] - P[i][0]) * uy - (P[k][1] - P[i][1]) * ux)
                if perp < R[k] + 1:
                    blocked = True
                    break
        if blocked:
            continue
        ts = np.arange(a, b + 0.01, 1.0)
        ts = [t for t in ts if not ringband[int(P[i][1] + uy * t), int(P[i][0] + ux * t)]] or ts
        hit = sum(on_link(P[i][0] + ux * t, P[i][1] + uy * t, -uy, ux) for t in ts)
        f = hit / len(ts)
        if f >= 0.75 or (tight and hit >= 1):
            edges.append((i, j, round(f, 2)))
def seg_frac(i, j, tol=(0, -1, 1, -2, 2)):
    dx, dy = P[j] - P[i]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    ts = [t for t in np.arange(R[i] + 0.5, L - R[j] - 0.49, 1.0) if not ringband[int(P[i][1] + uy * t), int(P[i][0] + ux * t)]]
    if not ts:
        return 1.0
    hit = 0
    for t in ts:
        x, y = P[i][0] + ux * t, P[i][1] + uy * t
        hit += any(0 <= int(round(x - uy * o)) < Wd and 0 <= int(round(y + ux * o)) < H and link[int(round(y + ux * o)), int(round(x - uy * o))] for o in tol)
    return hit / len(ts)


def blocked(i, j):
    d = P[j] - P[i]; L = math.hypot(*d); u = d / L
    for k in range(len(nodes)):
        if k in (i, j):
            continue
        t = (P[k] - P[i]) @ u
        if R[i] < t < L - R[j] and abs((P[k][0] - P[i][0]) * u[1] - (P[k][1] - P[i][1]) * u[0]) < R[k] + 1:
            return True
    return False


def cross(p1, p2, p3, p4):
    def ccw(a, b, c):
        return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])
    return ccw(p1, p2, p3) * ccw(p1, p2, p4) < 0 and ccw(p3, p4, p1) * ccw(p3, p4, p2) < 0


# repair: chain ends with a looser test (links crossing the gold ring, badges over a rim, ...)
for it in range(2):
    deg = [0] * len(nodes)
    have = set()
    for i, j, f in edges:
        deg[i] += 1; deg[j] += 1; have.add((min(i, j), max(i, j)))
    added = 0
    for i in range(len(nodes)):
        if deg[i] > 1:
            continue
        best = None
        for k in range(len(nodes)):
            if k == i or (min(i, k), max(i, k)) in have:
                continue
            L = math.hypot(*(P[k] - P[i]))
            if L > 60 or blocked(i, k):
                continue
            f = seg_frac(i, k)
            if f < 0.45:
                continue
            if any(cross(P[i], P[k], P[a], P[b]) for a, b, _ in edges if len({a, b, i, k}) == 4):
                continue
            sc = f - L / 400
            if best is None or sc > best[0]:
                best = (sc, k, f)
        if best:
            edges.append((i, best[1], round(best[2], 2)))
            have.add((min(i, best[1]), max(i, best[1])))
            deg[i] += 1; deg[best[1]] += 1
            added += 1
    print("repair pass", it, "added", added)

# origin: exactly its four heart neighbours (the X of links under the white ring is hard to read)
oi = len(nodes) - 1 - 1 if False else next(k for k, n in enumerate(nodes) if n.get("origin"))
def crosses_origin(i, j):
    d = P[j] - P[i]; L = math.hypot(*d); u = d / L
    t = (P[oi] - P[i]) @ u
    return 0 < t < L and abs((P[oi][0] - P[i][0]) * u[1] - (P[oi][1] - P[i][1]) * u[0]) < R[oi]
edges = [e for e in edges if oi not in e[:2] and not crosses_origin(e[0], e[1])]
near = sorted(range(len(nodes)), key=lambda k: math.hypot(*(P[k] - P[oi])))[1:9]
hearts = [k for k in near if abs(abs(P[k][0] - P[oi][0]) - abs(P[k][1] - P[oi][1])) < 6]
for k in hearts[:4]:
    edges.append((oi, k, 1.0))
print("origin links", len(hearts[:4]))
print("edges", len(edges))
json.dump({"nodes": nodes, "edges": edges, "center": [CX, CY], "ring": RING}, open(W + "graph.json", "w"))
ov = img.copy()
for i, j, f in edges:
    cv2.line(ov, tuple(int(c) for c in P[i]), tuple(int(c) for c in P[j]), (0, 255, 255), 1)
for n in nodes:
    cv2.circle(ov, (int(n["x"]), int(n["y"])), int(n["r"]) + 1, (0, 0, 255) if n["dark"] else (0, 255, 0), 1)
cv2.imwrite(W + "graph_overlay.png", ov)
