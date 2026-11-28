"""OCR every tooltip crop in a directory, dedupe by title, save JSON.

Usage: python tools/ocr_dir.py raw/tips/races raw/tips/races_ocr.json
Output: {title: {"file": ..., "lines": [{"text", "c"}]}} keeping the most complete capture.
"""
import asyncio
import json
import os
import sys

sys.path.insert(0, "tools")
import ocr  # noqa: E402

d, out = sys.argv[1], sys.argv[2]


async def main():
    res = {}
    for f in sorted(os.listdir(d)):
        if not f.endswith(".png"):
            continue
        lines = [l for l in await ocr.ocr(os.path.join(d, f)) if "text" in l]
        if not lines:
            continue
        title = lines[0]["text"].strip()
        size = sum(len(l["text"]) for l in lines)
        if title not in res or size > res[title]["size"]:
            res[title] = {"file": f, "size": size, "lines": lines}
    json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(res), list(res))


asyncio.run(main())
