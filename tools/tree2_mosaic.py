"""Build the same-zoom mosaic of the redesigned passive tree (raw/tree2/*.png).

Offsets come from SIFT translation (tools/stitch2.py off), chained to overview_out.png.
Writes raw/tree2/work/mosaic.png and raw/tree2/work/mosaic.json {origin:[x,y], R:ring_px, files:{name:[x,y]}}.
"""
import json
import sys

import cv2
import numpy as np

sys.path.insert(0, "tools")
D = "raw/tree2/"
# offset of each capture's top-left in overview_out pixel space (SIFT, see docstring)
OFF = {"zA": (-706.3, -328.9), "dB": (100.0, -437.6), "dA": (225.0, -420.0), "ov_top2": (0.0, -283.9),
       "ov_top": (0.0, -212.6), "overview_top": (0.0, -70.0), "overview_out": (0.0, 0.0)}
imgs = {k: cv2.imread(D + k + ".png") for k in OFF}
h, w = imgs["overview_out"].shape[:2]
mn = np.floor(np.min(list(OFF.values()), axis=0)).astype(int)
mx = np.ceil(np.max(list(OFF.values()), axis=0)).astype(int)
W, H = mx[0] - mn[0] + w, mx[1] - mn[1] + h
out = np.zeros((H, W, 3), np.uint8)
cov = np.zeros((H, W), np.uint8)
for k, (ox, oy) in OFF.items():  # later = higher priority
    img = imgs[k]
    m = np.full((h, w), 255, np.uint8)
    m[:100, 845:] = 0   # Mark-to-reset / zoom buttons
    m[553:, :] = 0      # bottom bar
    # whole-pixel shifts keep the game's flat link colours exact (sub-pixel error < 0.5 px)
    M = np.float32([[1, 0, round(ox) - mn[0]], [0, 1, round(oy) - mn[1]]])
    wi = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_NEAREST)
    wm = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_NEAREST)
    wm = cv2.erode(wm, np.ones((3, 3), np.uint8))
    out[wm > 0] = wi[wm > 0]
    cov |= wm
cv2.imwrite(D + "work/mosaic.png", out)
cv2.imwrite(D + "work/coverage.png", cov)
json.dump({"shift": (-mn).tolist(), "files": {k: [v[0] - mn[0], v[1] - mn[1]] for k, v in OFF.items()}},
          open(D + "work/mosaic.json", "w"), indent=1)
print("mosaic", W, H, "shift", -mn)
