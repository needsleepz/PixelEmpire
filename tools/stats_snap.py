"""Snapshot the character sheet stats (OCR) into raw/stats/<label>.json (merging).

Usage: python tools/stats_snap.py <label>
Reads the two stat columns of the Inventory & Character window (logical coords
for a maximized 2560x1440 Roblox window) plus the attribute values.
"""
import asyncio
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, "tools")
import ocr  # noqa: E402

label = sys.argv[1]
os.makedirs("raw/stats", exist_ok=True)
REG = {
    "left": (770, 470, 922, 672),
    "right": (930, 470, 1082, 672),
    "attrs": (770, 312, 1082, 440),
    "head": (770, 225, 1082, 300),
}


async def main():
    out_f = f"raw/stats/{label}.json"
    data = json.load(open(out_f)) if os.path.exists(out_f) else {}
    for k, (x0, y0, x1, y1) in REG.items():
        png = f"raw/stats/_{k}.png"
        subprocess.run([sys.executable, "tools/grab.py", png, str(x0), str(y0), str(x1), str(y1)], check=True,
                       capture_output=True)
        lines = [l["text"] for l in await ocr.ocr(png) if "text" in l]
        if k in ("left", "right"):
            for ln in lines:
                m = re.match(r"^(.*?)\s+([+\-]?[\d.,]+\s*(?:%|/s)?)$", ln.strip())
                if m:
                    data[m.group(1).strip()] = m.group(2).replace(" ", "")
        else:
            data["_" + k] = lines
    json.dump(data, open(out_f, "w"), indent=1)
    print(json.dumps(data))


asyncio.run(main())
