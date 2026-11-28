"""Register a tile image into global tree coordinates using SIFT + RANSAC.

Global units: origin = tree center, 1 unit = red-node diagonal radius (t0: 20.1 logical px).
Registry raw/tree/registry.json: {name: {"png":..., "A": 2x3 affine pixel->global}}.
t0 is seeded from its known origin/scale.

Usage: python tools/register.py <name>   (raw/tree/<name>.png must exist)
"""
import json
import os
import sys

import cv2
import numpy as np

S = 2560 / 1456.0
X0, Y0 = 415, 278
REG = "raw/tree/registry.json"
reg = json.load(open(REG)) if os.path.exists(REG) else {}
if "t0" not in reg:
    # pixel p -> logical (X0 + p/S) -> global ((l - O)/20.1)
    sc = 1 / (S * 20.1)
    reg["t0"] = {"png": "raw/tree/ref.png",
                 "A": [[sc, 0, (X0 - 736.1) / 20.1], [0, sc, (Y0 - 455.25) / 20.1]]}

name = sys.argv[1]
sift = cv2.SIFT_create(nfeatures=6000)
img = cv2.imread(f"raw/tree/{name}.png", 0)
mask = np.full(img.shape, 255, np.uint8)
mask[:110, -230:] = 0  # buttons
kp, des = sift.detectAndCompute(img, mask)
bm = cv2.BFMatcher()
best = None
for rn, rv in reg.items():
    if rn == name:
        continue
    rimg = cv2.imread(rv["png"], 0)
    rkp, rdes = sift.detectAndCompute(rimg, None)
    ms = bm.knnMatch(des, rdes, k=2)
    good = [m for m, n in ms if m.distance < 0.75 * n.distance]
    if len(good) < 10:
        continue
    src = np.float32([kp[m.queryIdx].pt for m in good])
    dst = np.float32([rkp[m.trainIdx].pt for m in good])
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=3)
    if M is None:
        continue
    ninl = int(inl.sum())
    if best is None or ninl > best[0]:
        best = (ninl, rn, M)
if best is None:
    print("no registration")
    sys.exit(1)
ninl, rn, M = best
RA = np.array(reg[rn]["A"])
A = RA[:, :2] @ M[:, :2]
t = RA[:, :2] @ M[:, 2] + RA[:, 2]
A = np.hstack([A, t[:, None]])
scale = np.sqrt(abs(np.linalg.det(M[:, :2])))
reg[name] = {"png": f"raw/tree/{name}.png", "A": A.tolist(), "via": rn, "inliers": ninl}
json.dump(reg, open(REG, "w"), indent=1)
print(f"{name}: via {rn} inliers={ninl} rel_scale={scale:.4f}")
