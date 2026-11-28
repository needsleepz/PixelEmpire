"""Cut skill icons from Class Info skill panels (raw/ui/skillpanels/*.png) and name them by OCR."""
import asyncio
import glob
import os
import re
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, "tools")
import ocr  # noqa: E402
from extract_ui import knockout  # noqa: E402

os.makedirs("assets/skills", exist_ok=True)
known = {}


async def main():
    for f in sorted(glob.glob("raw/ui/skillpanels/*.png")):
        im = Image.open(f).convert("RGB")
        a = np.asarray(im).astype(int)
        band = a[:, 4:34]
        bg = np.median(a[:, 36:40].reshape(-1, 3), 0)
        ink = (np.abs(band - bg).max(2) > 40).sum(1) > 4
        rows, y = [], 0
        while y < len(ink):
            if ink[y]:
                y0 = y
                while y < len(ink) and ink[y]:
                    y += 1
                if 18 <= y - y0 <= 40:
                    rows.append((y0, y))
            y += 1
        for y0, y1 in rows:
            cy = (y0 + y1) // 2
            text_crop = im.crop((36, cy - 14, im.width, cy + 14)).resize((im.width * 2 - 72, 56), Image.LANCZOS)
            text_crop.save("raw/ui/_t.png")
            lines = [l["text"] for l in await ocr.ocr("raw/ui/_t.png") if "text" in l]
            if not lines:
                continue
            name = re.sub(r"\(.*", "", re.sub(r"^\W*\[?[A-Z]\]?\s*", "", lines[0])).strip()
            name = re.sub(r"[^A-Za-z' ]", "", name).strip()
            name = re.sub(r"^[IlJ1|] ", "", name).strip().title().replace("Of The", "of the").replace("To Arms", "to Arms")
            if len(name) < 3 or name in known:
                continue
            icon = im.crop((7, cy - 16, 38, cy + 15))
            knockout(icon, tuple(int(v) for v in bg), 26).save(f"assets/skills/{name.lower().replace(' ', '-').replace(chr(39), '')}.png")
            known[name] = f
    print(len(known), sorted(known))


asyncio.run(main())
