"""Detect passive-tree node centers in a native-resolution capture.

Usage: python tools/detect_nodes.py in.png out.json [overlay.png]
Output: list of {x, y, r} in image pixels.
"""
import json
import sys

import cv2
import numpy as np

src, out = sys.argv[1], sys.argv[2]
overlay = sys.argv[3] if len(sys.argv) > 3 else None
img = cv2.imread(src)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
# node rings: grey/teal, low saturation, medium brightness
ring = ((hsv[..., 1] < 90) & (gray > 75)).astype(np.uint8) * 255
ring = cv2.morphologyEx(ring, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
cnts, _ = cv2.findContours(ring, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
pts = []
for c in cnts:
    (x, y), r = cv2.minEnclosingCircle(c)
    area = cv2.contourArea(c)
    if r < 7 or r > 30:
        continue
    circ = area / (np.pi * r * r + 1e-6)
    if circ < 0.55:
        continue
    pts.append({"x": round(x, 1), "y": round(y, 1), "r": round(r, 1)})
def add(x, y, r):
    for p in pts:
        if (p["x"] - x) ** 2 + (p["y"] - y) ** 2 < 10 ** 2:
            return
    pts.append({"x": round(float(x), 1), "y": round(float(y), 1), "r": round(float(r), 1)})


# Hough pass catches ringed nodes merged with background art
blur = cv2.medianBlur(gray, 3)
hc = cv2.HoughCircles(blur, cv2.HOUGH_GRADIENT, dp=1, minDist=12,
                      param1=70, param2=16, minRadius=7, maxRadius=22)
if hc is not None:
    for x, y, r in hc[0]:
        add(x, y, r)
# coloured specials: red start nodes, black/dark socket nodes with bright rim
red = ((hsv[..., 0] < 8) | (hsv[..., 0] > 172)) & (hsv[..., 1] > 120) & (hsv[..., 2] > 120)
for mask in [red.astype(np.uint8) * 255, ((gray < 25)).astype(np.uint8) * 255]:
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    cs, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in cs:
        (x, y), r = cv2.minEnclosingCircle(c)
        if 4 <= r <= 16 and cv2.contourArea(c) / (np.pi * r * r + 1e-6) > 0.5:
            add(x, y, r)
json.dump(pts, open(out, "w"))
print(len(pts), "nodes")
if overlay:
    for p in pts:
        cv2.circle(img, (int(p["x"]), int(p["y"])), int(p["r"]), (0, 255, 0), 1)
    cv2.imwrite(overlay, img)
