"""OCR every known node's tooltip and build data/passive_tree.json (nodes only).

Usage: python tools/build_tree.py
Writes raw/tree/ocr.json (cache) and data/passive_tree.json:
 {"nodes": [{"id", "x", "y", "kind", "name", "stats": [...], "desc": [...], "src"}]}
kind: origin | small | notable | keystone | other
"""
import asyncio
import json
import os
import re
import sys

sys.path.insert(0, "tools")
import ocr  # noqa: E402

known = json.load(open("raw/tree/known.json"))
cache_f = "raw/tree/ocr.json"
cache = json.load(open(cache_f)) if os.path.exists(cache_f) else {}


async def run():
    todo = []
    for n in known:
        for f in n['files']:
            if f not in cache:
                todo.append(f)
    for i, f in enumerate(todo):
        cache[f] = await ocr.ocr(os.path.join("raw/tips", f))
        if i % 50 == 0:
            json.dump(cache, open(cache_f, "w"))
    json.dump(cache, open(cache_f, "w"))


asyncio.run(run())

WARN = re.compile(r"^(Must connect|Click to|Right-click|Learned|Requires)", re.I)
nodes = []
def best_file(n):
    def score(f):
        ls = [l for l in cache.get(f, []) if 'text' in l]
        ok = bool(ls) and ls[0]['c'] in ('white', 'gold', 'orange') and ls[0]['text'][:1].isupper()
        return (ok, sum(len(l['text']) for l in ls))
    return max(n['files'], key=score)


for n in known:
    n['files'] = [best_file(n)]
for i, n in enumerate(sorted(known, key=lambda k: (round(k["g"][1], 1), k["g"][0]))):
    lines = [l for l in cache[n["files"][-1]] if "text" in l]
    alt = next((l["alt"] for l in cache[n["files"][-1]] if "alt" in l), None)
    if not lines or lines[0]['c'] not in ('white', 'gold', 'orange') or not lines[0]['text'][:1].isupper():
        continue
    title = lines[0]
    rest = [l for l in lines[1:] if not WARN.match(l["text"])]
    name = title["text"]
    if name == "Origin":
        kind = "origin"
    elif name == "Passive" and title["c"] == "white":
        kind = "small"
    elif name == 'Rune Socket':
        kind = 'socket'
    elif name.endswith(' Gate'):
        kind = 'gate'
    elif title['c'] == 'white':
        kind = 'master'
    elif title['c'] == 'orange':
        kind = "keystone"
    elif title["c"] == "gold":
        kind = "notable"
    else:
        kind = "other:" + title["c"]
    stats = [l["text"] for l in rest if l["c"] == "blue"]
    desc = [l["text"] for l in rest if l["c"] != "blue"]
    rec = {"id": i, "x": n["g"][0], "y": n["g"][1], "kind": kind, "name": name, "stats": stats,
           "desc": desc, "src": n["files"][-1]}
    if alt and [re.sub(r"\D", "", t) for t in alt] != [re.sub(r"\D", "", l["text"]) for l in lines]:
        rec["check"] = alt
    nodes.append(rec)
os.makedirs("data", exist_ok=True)
json.dump({"nodes": nodes}, open("data/passive_tree.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter  # noqa: E402

print(len(nodes), Counter(n["kind"] for n in nodes), "need check:", sum(1 for n in nodes if "check" in n))


