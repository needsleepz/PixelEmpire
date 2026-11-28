"""Build data/classes.json from the Class Info board + transcribed skills (data/skills.json)."""
import json

SK = json.load(open("data/skills.json", encoding="utf-8"))["skills"]


def skill(name, key, lv=None):
    s = SK.get(name, {})
    return {"name": name, "key": key, "level": lv, "desc": s.get("desc"), "mp": s.get("mp"), "cd": s.get("cd")}


BASE = {
    "Novice": ("-","Every adventurer starts here.", [("Power Strike", "Q")], "Starting class"),
    "Warrior": ("STR", "Front-line fighter with sword and shield.", [("Whirling Cleave", "Q"), ("Shield Bash", "E"), ("War Cry", "R")], "Warrior Master"),
    "Ranger": ("DEX", "Fast archer who fights from range.", [("Multishot", "Q"), ("Evasive Roll", "E"), ("Snare Trap", "R")], "Ranger Master"),
    "Mage": ("INT", "Master of fire, ice and lightning.", [("Fireball", "Q"), ("Frost Nova", "E"), ("Chain Lightning", "R")], "Mage Master"),
    "Acolyte": ("FAI", "Healer and summoner blessed by the light.", [("Smite", "Q"), ("Healing Circle", "E")], "High Priest"),
}
ASC = {
    "Paladin": ("Warrior", "Holy tank who shields the party.", None, "Consecration", "Divine Bulwark"),
    "Berserker": ("Warrior", "The lower your HP, the harder you hit.", None, "Blood Whirlwind", "Undying Rage"),
    "Warlord": ("Warrior", "Commander who empowers allies.", None, "Battle Standard", "Call to Arms"),
    "Marksman": ("Ranger", "Long-range critical specialist.", None, "Piercing Barrage", "Ballista Rain"),
    "Beastmaster": ("Ranger", "Fights alongside up to 6 pets.", None, "Pack Command", "Primal Roar"),
    "Shadowstalker": ("Ranger", "Assassin of poison and shadow.", None, "Shadow Step", "Thousand Cuts"),
    "Elementalist": ("Mage", "Combines fire, ice and lightning.", None, "Meteor", "Elemental Storm"),
    "Chronomancer": ("Mage", "Bends time: slows foes, speeds allies.", None, "Time Bomb", "Stasis Field"),
    "Spellblade": ("Mage", "Melee mage wielding arcane blades.", None, "Arcane Blade Dance", "Sword Sovereign"),
    "Saint": ("Acolyte", "Supreme healer of the party.", "Sanctuary", "Summon Wisps", "Resurrection Light"),
    "Necromancer": ("Acolyte", "Commands an army of the dead.", None, "Raise Skeletons", "Army of the Dead"),
    "Warlock": ("Acolyte", "Curses and demonic power.", None, "Hex Plague", "Demon Pact"),
}
out = {"note": "From the Class Info board in Eldoria. Base classes unlock at Lv 10 (quest \"The Job Trial\"); ascendancies at Lv 35 (Trial of Ascension, an Ascension Sigil and 40+ in the main stat).",
       "classes": []}
for name, (stat, desc, skills, master) in BASE.items():
    out["classes"].append({"name": name, "tier": 0 if name == "Novice" else 1, "main_stat": stat, "desc": desc,
                           "change_at": master, "requires": [] if name == "Novice" else ["Be a Novice first", "Requires Lv 10", "The Job Trial"],
                           "skills": [skill(s, k) for s, k in skills]})
for name, (base, desc, e_override, r, f) in ASC.items():
    b = BASE[base]
    sk = [skill(b[2][0][0], "Q"), skill(e_override or b[2][1][0], "E"), skill(r, "R", 65), skill(f, "F", 80)]
    out["classes"].append({"name": name, "tier": 2, "base": base, "main_stat": b[0], "desc": desc, "change_at": b[3],
                           "requires": [f"Be a {base} first", "Requires Lv 35", "Trial of Ascension", "You need an Ascension Sigil", "Main status must be 40+"],
                           "skills": sk})
json.dump(out, open("data/classes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
miss = [s["name"] for c in out["classes"] for s in c["skills"] if not s["desc"]]
print(len(out["classes"]), "classes; missing skill text:", miss)

