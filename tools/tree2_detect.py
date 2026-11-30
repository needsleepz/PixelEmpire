"""Detect node centres on the redesigned-tree mosaic (raw/tree2/work/mosaic.png).

Rim map (brighter than local median, low saturation) -> fill holes -> open with a disc
(drops links, dotted rings, stars) -> distance-transform peaks = node centres.
Writes raw/tree2/work/det.json [{x, y, r, dark}] and det_overlay.png.
"""
import json
import sys

import cv2
import numpy as np

W = "raw/tree2/work/"
TH = int(sys.argv[1]) if len(sys.argv) > 1 else 14
img = cv2.imread(W + "mosaic.png")
cov = cv2.imread(W + "coverage.png", 0)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
v = hsv[..., 2].astype(int)
bg = cv2.medianBlur(hsv[..., 2], 41).astype(int)
rim = ((np.abs(v - bg) > TH) & (cov > 0)).astype(np.uint8) * 255
rim = cv2.morphologyEx(rim, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
# fill holes
n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.bitwise_not(rim), connectivity=4)
small = np.zeros(n, bool)
small[1:] = st[1:, cv2.CC_STAT_AREA] < 520  # holes inside a node rim (not the space between rings)
filled = rim | (small[lab].astype(np.uint8) * 255)
body = cv2.morphologyEx(filled, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
cv2.imwrite(W + "body.png", body)
dist = cv2.distanceTransform(body, cv2.DIST_L2, 5)
mx = cv2.dilate(dist, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
ys, xs = np.nonzero((dist == mx) & (dist >= 3.6))
cand = sorted(((float(dist[y, x]), x, y) for x, y in zip(xs, ys)), reverse=True)
pts = []
for d, x, y in cand:
    if any((p["x"] - x) ** 2 + (p["y"] - y) ** 2 < (max(p["r"], d) + 2.5) ** 2 for p in pts):
        continue
    pts.append({"x": float(x), "y": float(y), "r": round(d + 0.8, 1), "dark": False})
# dark socket discs (black fill, thin gold rim)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
dk = ((gray < 22) & (cov > 0)).astype(np.uint8) * 255
dk = cv2.morphologyEx(dk, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
cs, _ = cv2.findContours(dk, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
for c in cs:
    (x, y), r = cv2.minEnclosingCircle(c)
    if 3.5 <= r <= 14 and cv2.contourArea(c) / (np.pi * r * r + 1e-6) > 0.5:
        pts = [p for p in pts if (p["x"] - x) ** 2 + (p["y"] - y) ** 2 > (r + 3) ** 2]
        pts.append({"x": round(float(x), 1), "y": round(float(y), 1), "r": round(float(r) + 2, 1), "dark": True})
json.dump(pts, open(W + "det.json", "w"))
print(len(pts), "nodes")
ov = img.copy()
for p in pts:
    cv2.circle(ov, (int(round(p["x"])), int(round(p["y"]))), int(round(p["r"])) + 1, (0, 0, 255) if p["dark"] else (0, 255, 0), 1)
cv2.imwrite(W + "det_overlay.png", ov)
