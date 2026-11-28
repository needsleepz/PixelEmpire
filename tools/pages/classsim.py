"""Class & skill rotation simulator page (/th/class-sim/, /en/class-sim/).

Embeds the (language-specific) class, skill, race and stat data into the page; the
simulation itself runs in assets/js/classsim.js. Every result is labelled an estimate.
"""
import json

KEY = "classsim"

TXT = {
    "th": {
        "title": "จำลองคอมโบสกิล",
        "sub": "เลือกอาชีพ เผ่า เลเวล และแต้มสเตตัส แล้วจำลองการกดสกิลตามลำดับความสำคัญ โดยคิด MP และคูลดาวน์ ผลลัพธ์เป็นค่าประมาณ",
        "desc": "จำลองคอมโบสกิล Pixel Empire: เลือกอาชีพ เผ่า เลเวล สเตตัส แล้วดู DPS โดยประมาณ ไทม์ไลน์การกดสกิล และกราฟ MP",
        "nav_sub": "DPS โดยประมาณ ไทม์ไลน์ และกราฟ MP",
    },
    "en": {
        "title": "Skill Rotation Simulator",
        "sub": "Pick a class, race, level and attributes, then simulate a priority rotation that respects MP and cooldowns. All results are estimates.",
        "desc": "Pixel Empire skill rotation simulator: choose class, race, level and attributes to estimate DPS, see a cast timeline and an MP graph.",
        "nav_sub": "Estimated DPS, cast timeline, MP graph",
    },
}

# UI strings consumed by classsim.js
I18N = {
    "th": {
        "build": "ตัวละคร", "cls": "อาชีพ", "race": "เผ่า", "level": "เลเวล", "attrs": "แต้มสเตตัส",
        "pts": "ใช้ {s} แต้ม (ประมาณ {a} แต้มที่เลเวลนี้)", "setup": "ตั้งค่าการจำลอง", "secs": "ระยะเวลา (วินาที)",
        "atk": "พลังโจมตีอาวุธ", "wspd": "ความเร็วอาวุธ (ครั้ง/วิ)", "regen": "MP ฟื้นต่อวิ (% ของ MP สูงสุด)",
        "gcd": "เวลาร่ายต่อสกิล (วิ)", "basic": "โจมตีปกติระหว่างรอ", "rot": "ลำดับสกิล (บนสุดกดก่อน)",
        "mult": "ดาเมจ %", "use": "ใช้", "locked": "ปลดที่ Lv {l}", "nomp": "ไม่มีข้อมูล MP/CD", "racesk": "สกิลเผ่า",
        "run": "จำลอง", "result": "ผลการจำลอง", "dps": "DPS โดยประมาณ", "total": "ดาเมจรวม", "casts": "จำนวนครั้ง",
        "share": "สัดส่วน", "timeline": "ไทม์ไลน์", "mpg": "MP ตามเวลา", "stats": "ค่าสเตตัสที่ใช้", "starved": "MP ไม่พอ",
        "up": "เลื่อนขึ้น", "down": "เลื่อนลง", "attack": "โจมตีปกติ", "buff": "บัฟ",
        "est": "ค่าประมาณเท่านั้น: เกมไม่แสดงตัวคูณดาเมจของสกิลส่วนใหญ่ ค่าดาเมจ % ที่ไม่มีในคำอธิบายสกิลเดาจาก MP (แก้ได้) ยังไม่รวม DoT, ซัมมอน, เกราะ/ต้านทานของมอน และการสเกลดาเมจจากสเตตัส อัตราฟื้น MP เป็นค่าสมมติ",
        "auto": "เดาจาก MP", "parsed": "จากคำอธิบาย",
    },
    "en": {
        "build": "Character", "cls": "Class", "race": "Race", "level": "Level", "attrs": "Attributes",
        "pts": "{s} points spent (about {a} available at this level)", "setup": "Simulation setup", "secs": "Duration (seconds)",
        "atk": "Weapon attack", "wspd": "Weapon speed (hits/s)", "regen": "MP regen per second (% of max MP)",
        "gcd": "Cast time per skill (s)", "basic": "Basic attacks while waiting", "rot": "Priority (top is cast first)",
        "mult": "Dmg %", "use": "Use", "locked": "Unlocks at Lv {l}", "nomp": "No MP/CD data", "racesk": "Race skill",
        "run": "Simulate", "result": "Result", "dps": "Estimated DPS", "total": "Total damage", "casts": "Casts",
        "share": "Share", "timeline": "Timeline", "mpg": "MP over time", "stats": "Stats used", "starved": "Out of MP",
        "up": "Move up", "down": "Move down", "attack": "Basic attack", "buff": "Buff",
        "est": "Estimate only: the game does not show damage multipliers for most skills. Where a description gives no damage %, it is guessed from MP cost (edit it). DoTs, summons, enemy armor/resistances and attribute damage scaling are not modelled, and MP regen is an assumption.",
        "auto": "guessed from MP", "parsed": "from description",
    },
}

CSS = """<style>
.csim{display:grid;gap:16px;grid-template-columns:minmax(0,340px) minmax(0,1fr);align-items:start}
@media(max-width:900px){.csim{grid-template-columns:minmax(0,1fr)}}
.csim .win{padding:6px;min-width:0}.csim label{display:block;margin:8px 0 4px;font-weight:700;color:var(--cream);font-size:14px}
.csim select,.csim input[type=number]{width:100%;height:40px;font:600 15px var(--ui);color:var(--text);background:var(--deep);border:2px solid #000;box-shadow:inset 0 0 0 2px var(--panel-3);border-radius:3px;padding:0 8px}
.csim input[type=range]{width:100%;accent-color:#ecbc4c}
.cs-attr{display:grid;grid-template-columns:44px 1fr 40px;gap:8px;align-items:center;margin:4px 0}.cs-attr b{font-family:var(--pixel)}.cs-attr span{text-align:right}
.cs-two{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.cs-rot{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.cs-rot li{display:grid;grid-template-columns:auto 40px minmax(0,1fr) 76px auto;gap:8px;align-items:center;padding:6px 8px}
.cs-rot li.off{opacity:.5}.cs-rot li img{width:40px;height:40px}.cs-rot .nm{min-width:0}.cs-rot .nm b{display:block;color:var(--gold);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cs-rot .nm small{color:var(--muted);font-size:12px}.cs-rot input[type=number]{height:34px;padding:0 4px}
.cs-mv{display:flex;flex-direction:column;gap:2px}.cs-mv button{min-height:20px;padding:0 8px;font-size:11px;line-height:1}
.cs-kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin-bottom:12px}
.cs-kpi .card{padding:8px 10px}.cs-kpi small{display:block;color:var(--muted);font-size:12px}.cs-kpi b{font:800 24px var(--pixel);color:var(--gold)}
.cs-est{display:inline-block;margin-left:6px;font:700 11px var(--ui);color:#2a1a05;background:var(--ember);padding:1px 6px;border-radius:3px;vertical-align:middle}
.cs-svg{display:block;width:100%;height:auto;background:var(--deep);box-shadow:inset 0 0 0 2px #000;border-radius:3px}
.cs-svg text{font:600 11px var(--ui);fill:var(--muted)}
.cs-leg{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:13px;margin:6px 0 2px}.cs-leg i{display:inline-block;width:12px;height:12px;margin-right:5px;vertical-align:-1px;border:1px solid #000}
.cs-bar{height:10px;background:#0006;border:1px solid #000;border-radius:2px}.cs-bar i{display:block;height:100%}
.csim h3{margin:14px 0 6px}
.cs-scroll{overflow-x:auto;max-width:100%}.cs-scroll .cs-svg{min-width:620px}
@media(max-width:600px){.cs-rot li{grid-template-columns:auto 40px minmax(0,1fr);row-gap:6px}.cs-rot .cs-m{grid-column:2/4}
.cs-rot .cs-mv{grid-column:1/-1;flex-direction:row;justify-content:flex-end}.cs-rot .cs-m{display:flex;gap:8px;align-items:center}
.cs-rot .cs-m input{width:90px}.cs-rot .nm b{white-space:normal}}
</style>"""


def register(S):
    S.register(KEY, "class-sim/", "party", TXT["th"]["title"], TXT["en"]["title"], TXT["th"]["nav_sub"], TXT["en"]["nav_sub"], nav="db")


def build(lang, S):
    t, x = S.T[lang], TXT[lang]
    D = S.D
    skills = D["skills"]["skills"]
    EN = S.D_EN
    en_skills = EN["skills"]["skills"]
    en_classes = EN["classes"]["classes"]
    en_races = EN["races"]["races"]

    def en_desc(ci, si, name):
        # classsim.js parses damage %/buffs/stat bonuses with English regexes, so translated
        # pages also carry the English text (same schema, same order as data/th/*.json).
        try:
            s = en_classes[ci]["skills"][si]
        except (IndexError, KeyError):
            s = {}
        return s.get("desc") or en_skills.get(name, {}).get("desc", "")

    classes = []
    for ci, c in enumerate(D["classes"]["classes"]):
        sk = []
        for si, s in enumerate(c["skills"]):
            full = dict(skills.get(s["name"], {}))
            full.update({k: v for k, v in s.items() if v is not None or k == "level"})
            full["slug"] = S.slug(s["name"])
            full["img"] = bool(S.asset_img("assets/skills/" + full["slug"] + ".png", 2, 40))
            if lang != "en":
                full["pdesc"] = en_desc(ci, si, s["name"])
            sk.append(full)
        classes.append({"name": c["name"], "tier": c["tier"], "main_stat": c["main_stat"], "desc": c.get("desc", ""), "slug": S.slug(c["name"]), "skills": sk})
    races = []
    for ri, r in enumerate(D["races"]["races"]):
        row = {"name": r["name"], "rarity": r["rarity"], "bonuses": r["bonuses"], "skill": dict(r.get("skill") or {})}
        if lang != "en" and ri < len(en_races):
            row["pbonuses"] = en_races[ri]["bonuses"]
            if row["skill"] and en_races[ri].get("skill"):
                row["skill"]["pdesc"] = en_races[ri]["skill"].get("desc", "")
        races.append(row)
    payload = {"classes": classes, "races": races, "i18n": I18N[lang]}
    blob = json.dumps(payload, ensure_ascii=False).replace("</", "<\\u002f")
    body = S.phead(lang, KEY, x["title"], S.e(x["sub"]), 2, "art-duel") + \
        f'<div class="wrap page"><noscript><p class="win" style="padding:6px">JavaScript is required for the simulator.</p></noscript><div id="csim" class="csim"></div></div>' + \
        f'<script id="csim-data" type="application/json">{blob}</script>'
    S.SEARCH[lang].append([x["title"], x["nav_sub"], S.PATH[KEY], "party"])
    S.write(lang, KEY, S.layout(lang, KEY, x["title"], x["desc"], body, 2, crumbs=S.crumbs(lang, (x["title"], S.url(lang, KEY))),
                                scripts=["classsim.js"], head_extra=CSS))
