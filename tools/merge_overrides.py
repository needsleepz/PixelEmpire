"""Merge id-keyed review overrides (raw/review/ov_*.json and legacy numeric keys) into
data/tree_overrides.json keyed by node position "@x,y" so they survive id changes."""
import glob
import json

nodes = {n["id"]: n for n in json.load(open("data/passive_tree.json", encoding="utf-8"))["nodes"]}
o = json.load(open("data/tree_overrides.json", encoding="utf-8"))
for f in sorted(glob.glob("raw/review/ov_*.json")):
    o.update(json.load(open(f, encoding="utf-8")))
out = {}
for k, v in o.items():
    if k.startswith("@"):
        out[k] = v
        continue
    n = nodes[int(k)]
    v["name"] = v.get("name", n["name"])
    out["@%.2f,%.2f" % (n["x"], n["y"])] = v
json.dump(out, open("data/tree_overrides.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), "overrides")
