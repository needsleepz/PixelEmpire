"""Build data/ascendancy.json from the two ascendancy hover passes.

Each capture's cursor position (logical) is matched to an icon cell:
class column base x [633, 772, 912] + 20.45*i (i=0..5), two rows per class.
"""
import asyncio
import json
import os
import sys

sys.path.insert(0, "tools")
import ocr  # noqa: E402

S = 2560 / 1456.0
GROUPS = [
    ("asc1", "Warrior", ["Paladin", "Berserker", "Warlord"], (421, 441)),
    ("asc1", "Ranger", ["Marksman", "Beastmaster", "Shadowstalker"], (565, 586)),
    ("asc2", "Mage", ["Elementalist", "Chronomancer", "Spellblade"], (429, 450)),
    ("asc2", "Acolyte", ["Saint", "Necromancer", "Warlock"], (574, 595)),
]
DESC = {
    "Paladin": "Holy tank who shields the party.", "Berserker": "The lower your HP, the harder you hit.",
    "Warlord": "Commander who empowers allies.", "Marksman": "Long-range critical specialist.",
    "Beastmaster": "Fights alongside up to 6 pets.", "Shadowstalker": "Assassin of poison and shadow.",
    "Elementalist": "Combines fire, ice and lightning.", "Chronomancer": "Bends time: slows foes, speeds allies.",
    "Spellblade": "Melee mage wielding arcane", "Saint": "Supreme healer of the party.",
    "Necromancer": "Commands an army of the dead.", "Warlock": "Curses and demonic power.",
}
BASE_X = [633, 772, 912]


async def main():
    out = {"rules": {"points": "+2 points at Lv 35 / 50 / 60 / 70", "node_cost": 2,
                     "unlock": "Pick your first class (Lv 10 and the quest \"The Job Trial\") at a class master in town"},
           "classes": []}
    for d, base, asc_names, rows in GROUPS:
        recs = [json.loads(l) for l in open(f"raw/tips/{d}/index.jsonl")]
        for ci, an in enumerate(asc_names):
            nodes = []
            for r_i, ry in enumerate(rows):
                for i in range(6):
                    cx, cy = BASE_X[ci] + 20.45 * i, ry
                    best = None
                    for r in recs:
                        lx, ly = r["cur"][0] / S, r["cur"][1] / S
                        dd = (lx - cx) ** 2 + (ly - cy) ** 2
                        if dd < 36 and (best is None or dd < best[0]):
                            best = (dd, r)
                    if not best:
                        nodes.append(None)
                        continue
                    lines = [l for l in await ocr.ocr(f"raw/tips/{d}/{best[1]['file']}") if "text" in l]
                    lines = [l for l in lines if not l["text"].startswith("Unlocks as")]
                    nodes.append({"row": r_i, "col": i, "name": lines[0]["text"] if lines else "?",
                                  "summary": " ".join(l["text"] for l in lines[1:] if l["c"] != "blue"),
                                  "stats": [l["text"] for l in lines[1:] if l["c"] == "blue"],
                                  "src": f"{d}/{best[1]['file']}"})
            out["classes"].append({"base": base, "name": an, "desc": DESC[an], "nodes": nodes})
    json.dump(out, open("data/ascendancy.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for c in out["classes"]:
        print(c["base"], c["name"], [n["name"] if n else None for n in c["nodes"]])


asyncio.run(main())
