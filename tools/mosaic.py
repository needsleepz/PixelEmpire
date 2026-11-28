"""Stitch all registered passive-tree tiles into one image in global tree units.

Output: assets/tree/tree.webp (+ tree.json with scale/origin) at S px per unit.
For every canvas pixel the tile whose pixel is farthest from its own border wins,
so seams sit in the middle of overlaps and UI chrome near tile edges is dropped.
"""
import json
import os

import cv2
import numpy as np

S = 40.0                      # canvas px per tree unit
X0, Y0, X1, Y1 = -19.0, -19.0, 17.5, 17.5
W, H = int((X1 - X0) * S), int((Y1 - Y0) * S)
reg = json.load(open("raw/tree/registry.json"))
best = np.zeros((H, W, 3), np.uint8)
score = np.full((H, W), -1.0, np.float32)
for name, r in reg.items():
    img = cv2.imread(r["png"])
    if img is None:
        continue
    h, w = img.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    mask[14:h - 22, 14:w - 14] = 255
    mask[:115, w - 245:] = 0          # "Mark to reset" + zoom buttons
    dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
    A = np.array(r["A"])              # pixel -> global
    M = S * A
    M[:, 2] -= S * np.array([X0, Y0])  # global -> canvas
    # scale quality: prefer higher-resolution tiles (more px per unit)
    ppu = 1.0 / np.sqrt(abs(np.linalg.det(A[:, :2])))
    warped = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LANCZOS4)
    wd = cv2.warpAffine(dist, M, (W, H), flags=cv2.INTER_LINEAR) * (ppu / 40.0) ** 0.5
    take = wd > score
    best[take] = warped[take]
    score[take] = wd[take]
empty = score <= 0
raw_mosaic = best.copy()

# --- node sprite atlas: every node's real in-game icon with a round alpha mask
tree0 = json.load(open("data/passive_tree.json", encoding="utf-8"))
CELL = 56
RAD = {"small": 0.30, "notable": 0.42, "keystone": 0.46, "master": 0.48, "socket": 0.40, "gate": 0.42, "origin": 0.5}
cols = 24
rows = (len(tree0["nodes"]) + cols - 1) // cols
atlas = np.zeros((rows * CELL, cols * CELL, 4), np.uint8)
yy0, xx0 = np.mgrid[0:CELL, 0:CELL]
rr0 = np.sqrt((xx0 - CELL / 2 + 0.5) ** 2 + (yy0 - CELL / 2 + 0.5) ** 2)
meta = {}
for i, n in enumerate(tree0["nodes"]):
    cx, cy = (n["x"] - X0) * S, (n["y"] - Y0) * S
    M = np.float32([[1, 0, cx - CELL / 2], [0, 1, cy - CELL / 2]])
    crop = cv2.warpAffine(raw_mosaic, M, (CELL, CELL), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    rad = RAD.get(n["kind"], 0.3) * S
    alpha = np.clip((rad - rr0) * 255 / 1.5, 0, 255).astype(np.uint8)
    cell = np.dstack([crop, alpha])
    r_, c_ = divmod(i, cols)
    atlas[r_ * CELL:(r_ + 1) * CELL, c_ * CELL:(c_ + 1) * CELL] = cell
    meta[n["id"]] = [c_ * CELL, r_ * CELL, round(rad / S, 3)]
os.makedirs("assets/tree", exist_ok=True)
cv2.imwrite("assets/tree/atlas.webp", atlas, [cv2.IMWRITE_WEBP_QUALITY, 92])
json.dump({"cell": CELL, "scale": S, "sprites": meta}, open("assets/tree/atlas.json", "w"))

# --- inner circle (nebula + rings) as a transparent disc
R_CORE = 7.62
c0 = int((0 - X0) * S), int((0 - Y0) * S)
half = int(R_CORE * S) + 2
core = raw_mosaic[c0[1] - half:c0[1] + half, c0[0] - half:c0[0] + half].copy()
yy1, xx1 = np.mgrid[0:2 * half, 0:2 * half]
rr1 = np.sqrt((xx1 - half) ** 2 + (yy1 - half) ** 2)
a1 = np.clip((R_CORE * S - rr1) * 255 / 2, 0, 255).astype(np.uint8)
cv2.imwrite("assets/tree/core.webp", np.dstack([core, a1]), [cv2.IMWRITE_WEBP_QUALITY, 90])
print("atlas", atlas.shape, "core", core.shape)
# --- clean background: outside the gold ring, replace flat panel pixels by one smooth
# radial gradient so tile seams (each capture had its own vignette) disappear.
yy, xx = np.mgrid[0:H, 0:W]
gx, gy = xx / S + X0, yy / S + Y0
r = np.sqrt(gx ** 2 + gy ** 2)
hsv = cv2.cvtColor(best, cv2.COLOR_BGR2HSV)
sat, val = hsv[..., 1].astype(int), hsv[..., 2].astype(int)
# foreground = node rings/icons and link lines (greyish) + coloured special nodes
fg = ((sat < 75) & (val > 48)) | ((val > 120) & (sat > 90))
fg = cv2.morphologyEx(fg.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
keep = np.zeros(n, bool)
keep[1:] = st[1:, cv2.CC_STAT_AREA] >= 12          # drop single star pixels
fg = keep[lab]
fg = cv2.dilate(fg.astype(np.uint8), np.ones((3, 3), np.uint8))
# always keep every known node disc and link line (dark keystone nodes, faint links)
tree = json.load(open("data/passive_tree.json", encoding="utf-8"))
P = {n["id"]: (int((n["x"] - X0) * S), int((n["y"] - Y0) * S)) for n in tree["nodes"]}
for a, b in tree["edges"]:
    cv2.line(fg, P[a], P[b], 1, 4)
for n in tree["nodes"]:
    rad = 15 if n["kind"] in ("small",) else 20
    cv2.circle(fg, P[n["id"]], rad, 1, -1)
flat = ~fg.astype(bool)
t = np.clip((r - 7.6) / 12.0, 0, 1)[..., None]
inner = np.array([78, 46, 52], np.float32)    # BGR near the ring
outer = np.array([38, 22, 26], np.float32)    # BGR far edge
grad = (inner * (1 - t) + outer * t).astype(np.uint8)
# subtle starfield so the backdrop is not dead flat
rng = np.random.default_rng(7)
stars = rng.random((H, W)) > 0.9985
grad[stars] = (150, 120, 140)
repl = (flat | empty) & (r > 7.75)
best[repl] = grad[repl]
# attribute region labels are drawn by the page; erase baked ones (DEX/STR/FAI)
for lx, ly in [(-14.3, -14.6), (-14.3, 14.0), (14.3, 14.0), (14.3, -14.6)]:
    cx, cy = int((lx - X0) * S), int((ly - Y0) * S)
    sl = (slice(max(0, cy - 45), cy + 45), slice(max(0, cx - 60), cx + 60))
    best[sl] = grad[sl]
os.makedirs("assets/tree", exist_ok=True)
cv2.imwrite("assets/tree/tree.webp", best, [cv2.IMWRITE_WEBP_QUALITY, 88])
cv2.imwrite("raw/tree/mosaic_preview.jpg", cv2.resize(best, (W // 2, H // 2)))
json.dump({"scale": S, "x0": X0, "y0": Y0, "w": W, "h": H}, open("assets/tree/tree.json", "w"))
print(W, H, "coverage", round(float((~empty).mean()), 3), os.path.getsize("assets/tree/tree.webp") // 1024, "KB")

