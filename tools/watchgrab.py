"""Background grabber: saves a region (logical coords) whenever its content changes.

Usage: python tools/watchgrab.py outdir x0 y0 x1 y1     (stop with outdir/STOP)
Only used on regions inside the frontmost Roblox window.
"""
import ctypes
import os
import sys
import time

import numpy as np
from PIL import ImageGrab

ctypes.windll.shcore.SetProcessDpiAwareness(2)
S = ctypes.windll.user32.GetSystemMetrics(0) / 1456.0
out = sys.argv[1]
x0, y0, x1, y1 = (float(v) for v in sys.argv[2:6])
box = (int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S))
os.makedirs(out, exist_ok=True)
last, n = None, 0
while not os.path.exists(os.path.join(out, "STOP")):
    im = ImageGrab.grab(bbox=box)
    a = np.asarray(im).astype(np.int16)
    if last is None or np.abs(a - last).mean() > 3:
        time.sleep(0.25)
        im = ImageGrab.grab(bbox=box)
        n += 1
        im.save(os.path.join(out, f"{n:03d}.png"))
        last = np.asarray(im).astype(np.int16)
    time.sleep(0.15)
