"""OCR tooltip crops with the built-in Windows OCR engine.

Usage: python tools/ocr.py <png> [<png> ...]   -> prints JSON {file: [lines]}
       python tools/ocr.py --dir raw/tips/t0    -> OCR every png in dir
Images are upscaled 2x and inverted (dark text on light) for accuracy.
Each line also carries its dominant colour class (title/stat/desc/warn).
"""
import asyncio
import json
import os
import sys

import numpy as np
from PIL import Image, ImageOps
from winrt.windows.graphics.imaging import BitmapPixelFormat, SoftwareBitmap
from winrt.windows.media.ocr import OcrEngine
from winrt.windows.globalization import Language
from winrt.windows.storage.streams import DataWriter

engine = OcrEngine.try_create_from_language(Language("en-US"))


def to_bitmap(img):
    img = img.convert("RGBA")
    w, h = img.size
    dw = DataWriter()
    dw.write_bytes(img.tobytes())
    buf = dw.detach_buffer()
    return SoftwareBitmap.create_copy_from_buffer(buf, BitmapPixelFormat.RGBA8, w, h)


def colour_class(rgb):
    r, g, b = rgb
    if r > 200 and g > 150 and b < 120:
        return "gold"
    if r > 200 and g < 140 and b < 140:
        return "red"
    if r > 200 and 120 <= g <= 190 and b < 110:
        return "orange"
    if b > 180 and r < 170:
        return "blue"
    if r > 200 and g > 200 and b > 200:
        return "white"
    return "other"


async def ocr(path):
    src = Image.open(path).convert("RGB")
    arr = np.asarray(src)
    K = 4
    res = await engine.recognize_async(to_bitmap(ImageOps.invert(src.resize((src.width * K, src.height * K), Image.NEAREST))))
    alt = await engine.recognize_async(to_bitmap(ImageOps.invert(src.resize((src.width * 3, src.height * 3), Image.LANCZOS))))
    alt_lines = [l.text for l in alt.lines]
    out = []
    for line in res.lines:
        words = list(line.words)
        x0 = min(w.bounding_rect.x for w in words) / K
        y0 = min(w.bounding_rect.y for w in words) / K
        x1 = max(w.bounding_rect.x + w.bounding_rect.width for w in words) / K
        y1 = max(w.bounding_rect.y + w.bounding_rect.height for w in words) / K
        reg = arr[int(y0):int(y1) + 1, int(x0):int(x1) + 1].reshape(-1, 3)
        bright = reg[reg.max(1) > 150]
        col = colour_class(np.median(bright, 0)) if len(bright) else "other"
        out.append({"text": line.text, "c": col})
    if [o["text"] for o in out] != alt_lines:
        out.append({"alt": alt_lines})
    return out


async def main(paths):
    res = {}
    for p in paths:
        res[os.path.basename(p)] = await ocr(p)
    return res


if __name__ == "__main__":
    if sys.argv[1] == "--dir":
        d = sys.argv[2]
        paths = sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".png"))
    else:
        paths = sys.argv[1:]
    print(json.dumps(asyncio.run(main(paths)), ensure_ascii=False))


