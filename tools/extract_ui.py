"""Cut in-game UI art into transparent web assets.

Usage: python tools/extract_ui.py hud    -> assets/ui/hud/<name>.png from raw/ui/hud_menu.png
Background removal: pixels close to the panel fill colour (sampled at the tile corner
area) become transparent; result is trimmed to the visible icon.
"""
import os
import sys

import numpy as np
from PIL import Image


def knockout(tile, bg, tol=28):
    a = np.asarray(tile.convert("RGB")).astype(int)
    d = np.abs(a - np.array(bg)).max(2)
    alpha = np.where(d <= tol, 0, 255).astype(np.uint8)
    rgba = np.dstack([a.astype(np.uint8), alpha])
    im = Image.fromarray(rgba, "RGBA")
    bbox = im.getbbox()
    return im.crop(bbox) if bbox else im


def save(im, path, scale=1):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if scale != 1:
        im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    im.save(path)


if len(sys.argv) > 1 and sys.argv[1] == "hud":
    src = Image.open("raw/ui/hud_menu.png").convert("RGB")
    names = ["inventory", "character", "passive-tree", "race", "codex", "party", "quests", "world-map", "achievements"]
    W, H = src.size
    cw, ch = W / 3, H / 3.15
    for i, n in enumerate(names):
        c, r = i % 3, i // 3
        x0, y0 = int(c * cw + 0.27 * cw), int(r * ch + 0.2 * ch)
        tile = src.crop((x0, y0, int(x0 + 0.5 * cw), int(y0 + 0.5 * ch)))
        bg = tile.getpixel((3, tile.height - 4))
        save(knockout(tile, bg), f"assets/ui/hud/{n}.png")
    print("hud icons done")
