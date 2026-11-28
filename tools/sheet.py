"""Build a labelled contact sheet of captured tooltips for reading.

Usage: python tools/sheet.py raw/tips/t0 out.png [start] [count]
Each tooltip is drawn with its index label on the left.
"""
import os
import sys

from PIL import Image, ImageDraw

d, out = sys.argv[1], sys.argv[2]
start = int(sys.argv[3]) if len(sys.argv) > 3 else 0
count = int(sys.argv[4]) if len(sys.argv) > 4 else 40
files = sorted(f for f in os.listdir(d) if f.endswith(".png"))[start:start + count]
ims = [Image.open(os.path.join(d, f)) for f in files]
cols = 2
colw = max([i.width for i in ims] + [100]) + 70
rows = (len(ims) + cols - 1) // cols
heights = []
for r in range(rows):
    heights.append(max(i.height for i in ims[r * cols:(r + 1) * cols]) + 6)
sheet = Image.new("RGB", (colw * cols, sum(heights) + 4), (255, 255, 255))
dr = ImageDraw.Draw(sheet)
y = 2
for r in range(rows):
    for c in range(cols):
        k = r * cols + c
        if k >= len(ims):
            break
        x = c * colw
        dr.text((x + 4, y + 4), files[k].split("_")[0], fill=(200, 0, 0))
        sheet.paste(ims[k], (x + 60, y))
    y += heights[r]
sheet.save(out)
print(len(ims), "tooltips", sheet.size)
