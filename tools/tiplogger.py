"""Background tooltip logger (change-driven).

Polls ~10 Hz around the cursor (inside the maximized Roblox window). Whenever a
tooltip box appears at a new screen position (or its size changes), saves the
crop as <outdir>/<n>.png and appends {"file","box":[x,y,w,h] (physical px),
"cur":[x,y]} to <outdir>/index.jsonl. The node the tooltip belongs to sits at
the cursor position when the tooltip appeared, i.e. box origin - (25, 10).
Stops when <outdir>/STOP exists.

Usage: python tools/tiplogger.py outdir
"""
import ctypes
import ctypes.wintypes
import json
import os
import sys
import time

import numpy as np
from PIL import ImageGrab

ctypes.windll.shcore.SetProcessDpiAwareness(2)
W = ctypes.windll.user32.GetSystemMetrics(0)
H = ctypes.windll.user32.GetSystemMetrics(1)
outdir = sys.argv[1]
os.makedirs(outdir, exist_ok=True)
idx = open(os.path.join(outdir, "index.jsonl"), "a", encoding="utf-8")


def cursor():
    p = ctypes.wintypes.POINT()
    ctypes.windll.user32.GetCursorPos(ctypes.byref(p))
    return p.x, p.y


def longest_run(v, gap=12):
    """Longest run of True values, bridging gaps of up to `gap` False values."""
    idx = np.flatnonzero(v)
    if len(idx) == 0:
        return 0, 0
    best, bs, start, prev = 0, 0, idx[0], idx[0]
    for i in idx[1:]:
        if i - prev > gap:
            if prev - start + 1 > best:
                best, bs = prev - start + 1, start
            start = i
        prev = i
    if prev - start + 1 > best:
        best, bs = prev - start + 1, start
    return int(bs), int(best)


TARGET = (0, 0)  # cursor position inside the grabbed region, set per grab


def find_box(a):
    """Find lilac-bordered rectangles; return the one nearest the cursor."""
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    border = (b > 150) & (r > 110) & (g > 95) & (b - g > 25)
    rows = np.where(border.sum(1) > 60)[0]
    if len(rows) < 2:
        return None
    # horizontal edges: (y, x0, w)
    edges = []
    for y in rows:
        x0, w = longest_run(border[y])
        if w >= 60:
            edges.append((int(y), x0, w))
    boxes = []
    for i, (ya, xa, wa) in enumerate(edges):
        for yb, xb, wb in edges[i + 1:]:
            if yb - ya >= 20 and abs(xa - xb) <= 4 and abs(wa - wb) <= 6:
                # left edge must be a vertical border too
                col = border[ya:yb, max(0, xa):xa + 3].any(1).mean()
                if col > 0.8:
                    boxes.append((xa, ya, xa + max(wa, wb), yb + 1))
    if not boxes:
        return None
    # keep the largest box per top-left, then the one nearest the cursor
    tx, ty = TARGET
    best = min(boxes, key=lambda bx: (min(abs(bx[0] - tx), abs(bx[2] - tx)) + abs(bx[1] - ty)) - 0.01 * (bx[3] - bx[1]))
    return best


n = len([f for f in os.listdir(outdir) if f.endswith(".png")])
last = None
while not os.path.exists(os.path.join(outdir, "STOP")):
    x, y = cursor()
    # tooltips open to the lower-right of the cursor; only fall back to a wide
    # search (flipped tooltips near the right edge) when nothing is found there
    box = (x + 8, max(0, y - 420), min(W, x + 800), min(H, y + 400))
    TARGET = (x - box[0], y - box[1])
    img = ImageGrab.grab(bbox=box)
    bb = find_box(np.asarray(img.convert("RGB")))
    if not bb:
        box = (max(0, x - 800), max(0, y - 420), max(1, x - 4), min(H, y + 400))
        TARGET = (x - box[0], y - box[1])
        img = ImageGrab.grab(bbox=box)
        bb = find_box(np.asarray(img.convert("RGB")))
    if bb:
        gb = [bb[0] + box[0], bb[1] + box[1], bb[2] - bb[0], bb[3] - bb[1]]
        if gb != last:
            time.sleep(0.25)  # let the fade-in finish, then re-detect on a fresh grab
            img2 = ImageGrab.grab(bbox=box)
            bb2 = find_box(np.asarray(img2.convert("RGB")))
            if not bb2:
                continue
            gb = [bb2[0] + box[0], bb2[1] + box[1], bb2[2] - bb2[0], bb2[3] - bb2[1]]
            img = img2.crop((bb2[0] - 2, bb2[1] - 2, bb2[2] + 2, bb2[3] + 2))
            n += 1
            name = f"{n:05d}.png"
            img.save(os.path.join(outdir, name))
            idx.write(json.dumps({"file": name, "box": gb, "cur": [x, y], "t": time.time()}) + "\n")
            idx.flush()
            last = gb
    else:
        last = None
    time.sleep(0.06)



