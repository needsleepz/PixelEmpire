"""Locate the tree origin (white center node) and red start-node spacing.

Usage: python tools/origin.py [name]  -> grabs view, prints origin logical x,y and
scale (= mean distance origin->red nodes in logical px).
"""
import subprocess
import sys

import cv2
import numpy as np

S = 2560 / 1456.0
X0, Y0, X1, Y1 = 415, 278, 1040, 598
name = sys.argv[1] if len(sys.argv) > 1 else "o"
png = f"raw/tree/{name}.png"
subprocess.run([sys.executable, "tools/grab.py", png, str(X0), str(Y0), str(X1), str(Y1)], check=True,
               capture_output=True)
img = cv2.imread(png)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
red = (((hsv[..., 0] < 8) | (hsv[..., 0] > 170)) & (hsv[..., 1] > 110) & (hsv[..., 2] > 110)).astype(np.uint8)
n, lab, st, cen = cv2.connectedComponentsWithStats(red)
blobs = [cen[i] for i in range(1, n) if 6 <= st[i, cv2.CC_STAT_AREA] <= 400]
if len(blobs) < 4:
    print("reds not found", len(blobs))
    sys.exit(1)
# find 4 blobs forming an axis-aligned square (top-left a)
blobs = np.array(blobs)
q = None


def near(p):
    d = np.linalg.norm(blobs - p, axis=1)
    i = int(np.argmin(d))
    return blobs[i] if d[i] < 3 else None


for a in blobs:
    for b in blobs:
        dx = b[0] - a[0]
        if abs(b[1] - a[1]) < 3 and 12 < dx < 140:
            c = near(a + [0, dx])
            d = near(b + [0, dx])
            if c is not None and d is not None:
                q = np.array([a, b, c, d])
                break
    if q is not None:
        break
if q is None:
    print("square not found")
    sys.exit(1)
c = q.mean(0)
r = np.linalg.norm(q - c, axis=1).mean()
print(f"origin=({X0 + c[0] / S:.1f},{Y0 + c[1] / S:.1f}) red_r={r / S:.2f}")
