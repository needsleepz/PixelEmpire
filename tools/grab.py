"""Grab a region of the Roblox window (physical pixels) for analysis.

Usage: python tools/grab.py out.png [x0 y0 x1 y1 in LOGICAL 1456x819 coords]
Only ever used on regions inside the maximized, frontmost Roblox window.
"""
import ctypes
import sys

from PIL import ImageGrab

ctypes.windll.shcore.SetProcessDpiAwareness(2)
W = ctypes.windll.user32.GetSystemMetrics(0)
H = ctypes.windll.user32.GetSystemMetrics(1)
S = W / 1456.0
out = sys.argv[1]
if len(sys.argv) >= 6:
    x0, y0, x1, y1 = (float(v) for v in sys.argv[2:6])
    box = (int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S))
else:
    box = (0, 0, W, H)
ImageGrab.grab(bbox=box).save(out)
print(W, H, round(S, 4), box)
