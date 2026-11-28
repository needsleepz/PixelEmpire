"""Assign tooltip captures to nodes.

Usage: python tools/assign_tips.py raw/tips/t0 raw/tree/t0.json out.json
Anchor (where cursor was when tooltip appeared) = box origin - (25, 10) phys.
Match anchor to nearest detected node (in logical coords) within 9 px.
Unmatched anchors are kept as extra nodes (detector misses).
"""
import json
import sys

S = 2560 / 1456.0
tipdir, tilef, out = sys.argv[1:4]
tile = json.load(open(tilef))
nodes = tile["nodes"]  # [lx, ly, gx, gy, r]
dx, dy = tile.get("offset", [0, 0])
recs = [json.loads(l) for l in open(f"{tipdir}/index.jsonl")]
res = {}
for r in recs:
    bx, by, bw, bh = r["box"]
    ax, ay = (bx - 25) / S, (by - 10) / S
    best, bd = None, 1e9
    for i, n in enumerate(nodes):
        d = (n[0] - ax) ** 2 + (n[1] - ay) ** 2
        if d < bd:
            best, bd = i, d
    key = f"n{best}" if bd < 81 else f"x{round(ax)}_{round(ay)}"
    lx, ly = (nodes[best][0], nodes[best][1]) if bd < 81 else (ax, ay)
    item = res.setdefault(key, {"lx": lx, "ly": ly, "gx": round(lx - dx, 1), "gy": round(ly - dy, 1),
                                "r": nodes[best][4] if bd < 81 else None, "files": []})
    item["files"].append(r["file"])
json.dump(res, open(out, "w"), indent=0)
matched = sum(1 for k in res if k[0] == "n")
print(f"captures={len(recs)} unique={len(res)} matched={matched} extra={len(res) - matched} "
      f"nodes_without_tip={len(nodes) - matched}")

