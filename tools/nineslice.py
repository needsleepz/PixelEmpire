"""Build CSS border-image 9-slice frames from the captured game windows.

Outputs (assets/ui/):
  frame-window.png  – big window frame with gem corners (from the Party window)
  frame-card.png    – gold row/card frame (Players nearby rows)
  frame-button.png  – small button frame (Share EXP)
Each output is (2*C + 4) square: corners C px, 4 px edge strip, transparent centre.
"""
import numpy as np
from PIL import Image

src = Image.open("raw/ui/party.png").convert("RGBA")


def build(box, C, out, fill_center=None):
    x0, y0, x1, y1 = box
    w = src.crop(box)
    W, H = w.size
    E = 4
    o = Image.new("RGBA", (2 * C + E, 2 * C + E), (0, 0, 0, 0))
    o.paste(w.crop((0, 0, C, C)), (0, 0))
    o.paste(w.crop((W - C, 0, W, C)), (C + E, 0))
    o.paste(w.crop((0, H - C, C, H)), (0, C + E))
    o.paste(w.crop((W - C, H - C, W, H)), (C + E, C + E))
    mx, my = W // 2, H // 2
    o.paste(w.crop((mx, 0, mx + E, C)), (C, 0))                 # top edge
    o.paste(w.crop((mx, H - C, mx + E, H)), (C, C + E))         # bottom edge
    o.paste(w.crop((0, my, C, my + E)), (0, C))                 # left edge
    o.paste(w.crop((W - C, my, W, my + E)), (C + E, C))         # right edge
    a = np.array(o)
    if fill_center is None:
        a[C:C + E, C:C + E, 3] = 0
    else:
        a[C:C + E, C:C + E] = fill_center
    # make the panel fill inside the corner/edge pieces transparent too, so the
    # CSS background shows through (keep only the bright frame strokes)
    Image.fromarray(a).save(f"assets/ui/{out}")
    print(out, o.size, "slice", C)


build((2, 2, 895, 564), 34, "frame-window.png")
build((474, 95, 858, 141), 10, "frame-card.png")
build((493, 458, 664, 494), 7, "frame-button.png")
