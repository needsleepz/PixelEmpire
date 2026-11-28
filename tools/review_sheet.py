"""Make labelled contact sheets of passive nodes that need manual review.

Usage: python tools/review_sheet.py  -> raw/review/sheet_N.png (+ ids.json)
A node needs review if a stat line has no number, a description looks cut,
or the OCR cross-check flagged a digit mismatch.
"""
import json
import os
import re

from PIL import Image, ImageDraw

d = json.load(open("data/passive_tree.json", encoding="utf-8"))["nodes"]
over = json.load(open("data/tree_overrides.json", encoding="utf-8")) if os.path.exists("data/tree_overrides.json") else {}
need = []
for n in d:
    if str(n["id"]) in over:
        continue
    bad = any(not re.match(r"^[+-]?\d", s) for s in n["stats"]) or "check" in n
    bad = bad or (n["kind"] in ("keystone", "notable", "master") and n["desc"] and not n["desc"][-1].rstrip().endswith((".", ")", "%", "s")))
    if bad:
        need.append(n)
os.makedirs("raw/review", exist_ok=True)
per = 14
for s in range(0, len(need), per):
    part = need[s:s + per]
    ims = [Image.open("raw/tips/" + n["src"]) for n in part]
    W = max(i.width for i in ims) + 50
    H = sum(i.height + 6 for i in ims)
    c = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(c)
    y = 0
    for n, im in zip(part, ims):
        dr.text((4, y + 4), str(n["id"]), fill=(200, 0, 0))
        c.paste(im, (50, y))
        y += im.height + 6
    c.save(f"raw/review/sheet_{s // per}.png")
json.dump([n["id"] for n in need], open("raw/review/ids.json", "w"))
print(len(need), "nodes ->", (len(need) + per - 1) // per, "sheets")
