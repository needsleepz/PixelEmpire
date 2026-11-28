"""Cut race portraits out of a race-list capture.

Usage: python tools/cut_portraits.py raw/ui/racelistN.png "Farmer,Miner,Fisher,..."
Portrait frames sit at x≈8..60 (physical px) in each row; the frame top edge is a long
horizontal run of bright border pixels. Names are given in on-screen order (fully
visible rows only). Saves assets/races/<slug>.png (inner art only).
"""
import os
import sys

import numpy as np
from PIL import Image

src = Image.open(sys.argv[1]).convert("RGB")
names = [n.strip() for n in sys.argv[2].split(",") if n.strip()]
a = np.asarray(src).astype(int)
# each frame's left border is a vertical run (~46 px) of bright pixels around x = 9..12
strip = a[:, 8:13]
vb = (strip.max(2) > 110).any(1)
tops, y = [], 0
while y < len(vb):
    if vb[y]:
        y0 = y
        while y < len(vb) and vb[y]:
            y += 1
        if 40 <= y - y0 <= 56 and y0 > 0 and y < len(vb):
            tops.append(y0)
    y += 1
os.makedirs("assets/races", exist_ok=True)
print("frames at", tops)
for y, n in zip(tops, names):
    src.crop((11, y + 3, 57, y + 49)).save(f"assets/races/{n.lower()}.png")
    print("saved", n)
