"""Game mechanics & beginner guide (EN + TH): hunts, unsecured loot, threat, night, respawn, town gates,
progression (class change, attributes, passives, ascendancy, skill slots), quests, party, PvP and endgame.

Every fact on this page was observed in game; text lives here (no data file) because it is prose, not tables.
The party EXP bonus is read from data/levels.json so it stays in sync with the Levels page.
"""
import json
import os

KEY = "guide"

L = {
    "th": {"title": "กลไกเกม & คู่มือมือใหม่", "sub": "ระบบล่า ของที่ยังไม่ปลอดภัย กลางคืน การเก็บเลเวล และการเปลี่ยนอาชีพ",
           "intro": "สรุประบบหลักของ Pixel Empire ที่ตรวจสอบจากในเกมแล้ว ตั้งแต่ออกจากเมืองครั้งแรกจนถึงแมพ Lv 400+",
           "desc": "คู่มือมือใหม่ Pixel Empire: ระบบ Hunt และรูน ของ Unsecured, Threat, กลางคืน +25% ดรอป, บอส Mutant, เสาวาร์ป, ประตูเมือง Eldoria, AFK, เปลี่ยนอาชีพ Lv 10, พาสซีฟ, Ascendancy และช่องสกิล",
           "toc": "สารบัญ", "verified": "ตรวจสอบในเกมแล้ว", "tips": "เคล็ดลับ", "see": "ดูเพิ่ม"},
    "en": {"title": "Game Mechanics & Beginner Guide", "sub": "Hunts, unsecured loot, night, levelling and class change",
           "intro": "How Pixel Empire actually works, verified in game: from your first step out of town to the Lv 400+ maps.",
           "desc": "Pixel Empire beginner guide: hunts and rune cards, unsecured loot, threat level, night (+25% drops), mutant bosses, warp pillars, Eldoria gates, AFK mode, class change at Lv 10, passives, ascendancy and skill slots.",
           "toc": "Contents", "verified": "Verified in game", "tips": "Tips", "see": "See also"},
}


def _sections(lang, bonus):
    th = lang == "th"
    # each section: id, hud icon, title, art (optional), list of (label, text), tips, links [(label, href)]
    return [
        {"id": "town", "ico": "world-map", "art": "art-lanterns",
         "t": "เมือง Eldoria" if th else "Eldoria, the starting town",
         "items": ([("ประตู 4 ทิศ", "ทิศตะวันตก → Whisperwood, ตะวันออก → Dunes of Khar, ใต้ → Fallen Outskirts, เหนือ → Mirewood Bog"),
                    ("โหมด AFK", "คุยกับทหารที่กองไฟหน้าป้อมเพื่อเข้าโหมด AFK"),
                    ("Guild Hall", "มี Job Master ของ Warrior, Ranger, Mage และ Acolyte สำหรับเปลี่ยนอาชีพ"),
                    ("กระดานค่าหัว", "Bounty board ในเมืองให้เควสต์ล่ามอนสเตอร์"),
                    ("ลีดเดอร์บอร์ด", "แสดงผู้เล่นอันดับต้น ๆ ซึ่งเลเวลอยู่ราว 1,600–2,000+")] if th else
                   [("Four gates", "West → Whisperwood, East → Dunes of Khar, South → Fallen Outskirts, North → Mirewood Bog."),
                    ("AFK mode", "Talk to the soldier at the campfire in front of the fort."),
                    ("Guild Hall", "Home of the Warrior, Ranger, Mage and Acolyte Job Masters (class change)."),
                    ("Bounty board", "Picks up monster-hunting quests."),
                    ("Leaderboard", "Shows the top players, currently around Lv 1,600–2,000+.")]),
         "links": [("แผนที่" if th else "Maps", "../maps/"), ("เควสต์" if th else "Quests", "../quests/")]},

        {"id": "hunt", "ico": "codex", "art": "art-glider",
         "t": "การล่า (Hunt) & การ์ดรูน" if th else "Hunts & rune cards",
         "items": ([("เริ่มล่า", "ทันทีที่ออกจากเมืองจะเริ่ม Hunt ใหม่"),
                    ("Hunt Lv", "Hunt Lv เพิ่มขึ้นเมื่อฆ่ามอนสเตอร์ ทุกครั้งที่ขึ้นเลเวลจะให้เลือกการ์ดรูน 1 จาก 3 ใบ"),
                    ("Threat", "ยิ่งอยู่ในแมพนาน ระดับ Threat ยิ่งสูงขึ้น มอนจะอันตรายขึ้น")] if th else
                   [("Starting a hunt", "Leaving town starts a new Hunt."),
                    ("Hunt Lv", "Hunt Lv rises as you kill. Each Hunt level offers 3 rune cards to pick one from."),
                    ("Threat", "Threat level rises the longer you stay out, so monsters get more dangerous.")]),
         "tips": ("เลือกรูนที่เสริมอาวุธหรือสกิลหลักของคุณก่อน" if th else
                  "Pick runes that boost your main weapon or skill first."),
         "links": [("การ์ดล่า" if th else "Hunt cards", "../hunt-cards/")]},

        {"id": "unsecured", "ico": "inventory",
         "t": "ของที่ยังไม่ปลอดภัย (Unsecured)" if th else "Unsecured loot",
         "items": ([("Unsecured", "เงินและไอเทมที่เก็บระหว่าง Hunt ยังเป็น \"Unsecured\" จนกว่าจะกลับเมือง"),
                    ("HUD", "หน้าจอแสดง \"Unsecured: X gold, Y items\""),
                    ("ความเสี่ยง", "ถ้าตายระหว่างล่า ของที่ยังไม่ปลอดภัยอาจหายได้")] if th else
                   [("Unsecured", "Gold and items picked up during a hunt stay \"Unsecured\" until you return to town."),
                    ("HUD", "The HUD shows \"Unsecured: X gold, Y items\"."),
                    ("Risk", "Dying out in the field risks losing unsecured loot.")]),
         "tips": ("เมื่อ Threat สูงหรือกระเป๋าใกล้เต็ม ให้กลับเมืองเพื่อเก็บของให้ปลอดภัย แล้วขายของที่ไม่ใช้" if th else
                  "When Threat is high or your bag is nearly full, head back to town to secure the haul, then sell what you don't need.")},

        {"id": "night", "ico": "achievements", "art": "art-siege",
         "t": "กลางวัน/กลางคืน & บอส Mutant" if th else "Day/night & mutant bosses",
         "items": ([("กลางคืน", "\"Night falls - monsters 25% stronger, item drops +25%\""),
                    ("รุ่งเช้า", "เมื่อฟ้าสาง ทุกอย่างกลับเป็นปกติ"),
                    ("Mutant", "บอส Lv 5 ขึ้นไปมีโอกาสกลายเป็น Mutant (มีออร่าสีรุ้ง)")] if th else
                   [("Night", "\"Night falls - monsters 25% stronger, item drops +25%\"."),
                    ("Dawn", "At dawn everything returns to normal."),
                    ("Mutants", "Bosses Lv 5+ can turn Mutant, marked by a rainbow aura.")]),
         "tips": ("กลางคืนเหมาะกับการฟาร์มของถ้าตัวละครแข็งแรงพอ" if th else "Night is the best time to farm drops if your character can handle stronger monsters.")},

        {"id": "respawn", "ico": "world-map",
         "t": "เสาวาร์ป & จุดเกิด" if th else "Warp pillars & respawn",
         "items": ([("เสาวาร์ป", "เสาวาร์ปของแต่ละแมพจะกลายเป็นจุดเกิดใหม่ของคุณเมื่อเปิดใช้")] if th else
                   [("Warp pillar", "Each map's warp pillar becomes your respawn point once activated.")]),
         "tips": ("เปิดเสาวาร์ปทุกครั้งที่เข้าแมพใหม่" if th else "Activate the warp pillar every time you reach a new map.")},

        {"id": "class", "ico": "character", "art": "art-duel",
         "t": "เปลี่ยนอาชีพ (Lv 10)" if th else "Class change (Lv 10)",
         "items": ([("เควสต์", "ที่ Lv 10 ทำเควสต์ The Job Trial กับ Job Master"),
                    ("Job Master", "Warrior, Ranger, Mage, Acolyte อยู่ที่ Guild Hall ในเมือง")] if th else
                   [("Quest", "At Lv 10, take The Job Trial from a Job Master."),
                    ("Job Masters", "Warrior, Ranger, Mage and Acolyte masters stand in the Guild Hall.")]),
         "links": [("อาชีพ" if th else "Classes", "../classes/"), ("เลเวล" if th else "Levels", "../levels/")]},

        {"id": "stats", "ico": "character",
         "t": "แต้มสเตตัส & อุปกรณ์" if th else "Attributes & gear",
         "items": ([("Apply", "แต้มสเตตัสต้องกด Apply เพื่อยืนยัน ก่อนกดสามารถ Reset ได้"),
                    ("Equip best", "ปุ่ม \"Equip best\" ใส่อุปกรณ์ที่แรงที่สุดสำหรับอาชีพให้อัตโนมัติ")] if th else
                   [("Apply", "Attribute points must be confirmed with Apply; Reset is available until you apply."),
                    ("Equip best", "The \"Equip best\" button auto-equips the strongest gear for your class.")]),
         "tips": ("กด Equip best หลังกลับเมืองทุกครั้งที่ได้ของใหม่" if th else "Press Equip best every time you come back with new loot."),
         "links": [("สเตตัส & สูตร" if th else "Stats & formulas", "../stats/"), ("ไอเทม" if th else "Items", "../items/")]},

        {"id": "passives", "ico": "passive-tree",
         "t": "พาสซีฟ & Ascendancy" if th else "Passives & ascendancy",
         "items": ([("แต้มพาสซีฟ", "ได้ประมาณ 1 แต้มทุก ๆ ไม่กี่เลเวล (ที่ Lv 9 เกมแจ้งว่าแต้มถัดไปที่ Lv 16)"),
                    ("Ascendancy", "ได้ +2 แต้มที่ Lv 35/50/60/70 แต่ละโหนดใช้ 2 แต้ม"),
                    ("รีแต้ม", "ล้างโหนดละ 50,000 gold (หรือใช้ Orb of Regret) คลิกขวาที่โหนดที่เรียนแล้วเพื่อทำเครื่องหมาย ต้องถอดจากปลายสายเข้ามา")] if th else
                   [("Passive points", "Roughly 1 point every few levels (at Lv 9 the game showed the next point at Lv 16)."),
                    ("Ascendancy", "+2 ascendancy points at Lv 35, 50, 60 and 70; every ascendancy node costs 2."),
                    ("Re-skill", "50,000 gold per node (or an Orb of Regret). Right-click a learned node to mark it; nodes come off from the branch end inward.")]),
         "tips": ("วางแผนใน Passive Tree Planner ก่อนลงแต้มจริง เพราะรีแต้มแพง" if th else "Plan in the Passive Tree Planner first; refunds are expensive."),
         "links": [("Passive Tree", "../tree/"), ("Ascendancy", "../ascendancy/")]},

        {"id": "skills", "ico": "inventory",
         "t": "ช่องสกิล" if th else "Skill slots",
         "items": ([("Q, E, G", "ใช้ได้ตั้งแต่ต้นเกม G คือสกิลเผ่า"),
                    ("R", "ปลดล็อกที่ Lv 65"), ("F", "ปลดล็อกที่ Lv 80")] if th else
                   [("Q, E, G", "Available early; G is your race skill."),
                    ("R", "Unlocks at Lv 65."), ("F", "Unlocks at Lv 80.")]),
         "links": [("สกิล" if th else "Skills", "../skills/"), ("เผ่า" if th else "Races", "../races/")]},

        {"id": "social", "ico": "party",
         "t": "ปาร์ตี้ & PvP" if th else "Party & PvP",
         "items": ([("โบนัสปาร์ตี้", f"เล่นเป็นปาร์ตี้ได้ EXP เพิ่ม (×{bonus})"),
                    ("War Mode", "จุดสีแดงบนมินิแมพคือผู้เล่นที่โจมตีคุณได้")] if th else
                   [("Party bonus", f"Partying grants bonus EXP (×{bonus})."),
                    ("War Mode", "Red minimap dots are players who can hit you.")]),
         "tips": ("อยู่ใกล้เพื่อนร่วมปาร์ตี้เพื่อช่วยกันและรับโบนัส EXP" if th else "Stay close to your party to help each other and share the bonus."),
         "links": [("เลเวล & EXP" if th else "Levels & EXP", "../levels/")]},

        {"id": "endgame", "ico": "achievements",
         "t": "เส้นทางสู่ End-game" if th else "Road to the endgame",
         "items": ([("แมพสูงสุด", "แมพไปถึง Lv 430–490 (Duskhollow of Lost Things)"),
                    ("เรด", "The Lightless Realm (Lv ???)")] if th else
                   [("Highest map", "Maps go up to Lv 430–490 (Duskhollow of Lost Things)."),
                    ("Raid", "The Lightless Realm (Lv ???).")]),
         "links": [("แผนที่" if th else "Maps", "../maps/")]},
    ]


CSS = """<style>
.gd{display:grid;grid-template-columns:240px 1fr;gap:20px;align-items:start}
.gd-toc{position:sticky;top:80px}
.gd-toc ol{margin:0;padding:0;list-style:none;display:grid;gap:4px}
.gd-toc a{display:flex;gap:8px;align-items:center;padding:6px 8px;font-weight:700;color:var(--cream);text-decoration:none}
.gd-toc a:hover{background:var(--panel-3)}
.gd-sec{scroll-margin-top:80px;margin-bottom:20px;padding:14px 18px}
@media(max-width:600px){.gd-sec{padding:12px 12px}.gd-list li{grid-template-columns:1fr;gap:2px}}
.gd-sec .hd{display:flex;gap:12px;align-items:center}
.gd-sec .hd h2{margin:0}
.gd-art{width:100%;max-height:160px;object-fit:cover;image-rendering:pixelated;border:2px solid #000;margin:12px 0}
.gd-list{margin:12px 0 0;padding:0;list-style:none;display:grid;gap:8px}
.gd-list li{display:grid;grid-template-columns:150px 1fr;gap:10px}
.gd-list b{color:var(--gold)}
.gd-tip{margin-top:12px;padding:8px 12px}
.gd-ok{font-size:12px}
@media(max-width:760px){.gd{grid-template-columns:1fr}.gd-toc{position:static}.gd-list li{grid-template-columns:1fr;gap:2px}}
</style>"""


def register(S):
    S.register(KEY, "guide/", "quests", L["th"]["title"], L["en"]["title"], L["th"]["sub"], L["en"]["sub"], nav="world")


def build(lang, S):
    e = S.e
    t = L[lang]
    try:
        with open(os.path.join(S.ROOT, "data", "levels.json"), encoding="utf-8") as f:
            bonus = json.load(f).get("party_bonus", 1.38)
    except (OSError, ValueError):
        bonus = 1.38
    secs = _sections(lang, bonus)
    toc = "".join(f'<li><a href="#{s["id"]}">{S.icon(s["ico"], 2, 24)}{e(s["t"])}</a></li>' for s in secs)
    body_secs = ""
    for s in secs:
        art = (f'<img class="gd-art" src="../../assets/img/{s["art"]}-sm.webp" alt="" width="384" height="216" loading="lazy">'
               if s.get("art") and os.path.exists(os.path.join(S.ROOT, "assets", "img", s["art"] + "-sm.webp")) else "")
        items = "".join(f'<li><b>{e(a)}</b><span>{e(b)}</span></li>' for a, b in s["items"])
        tip = f'<div class="tip-frame gd-tip"><b>{e(t["tips"])}:</b> {e(s["tips"])}</div>' if s.get("tips") else ""
        links = ("<div class=\"tags\" style=\"margin-top:12px\">" + "".join(f'<a class="tag gold" href="{h}">{e(lb)}</a>' for lb, h in s["links"]) + "</div>") if s.get("links") else ""
        body_secs += (f'<section class="gd-sec card" id="{s["id"]}"><div class="hd">{S.icon(s["ico"], 2, 40)}<h2>{e(s["t"])}</h2>'
                      f'<span class="tag gd-ok">✔ {e(t["verified"])}</span></div>{art}<ul class="gd-list">{items}</ul>{tip}{links}</section>')
        S.SEARCH[lang].append([s["t"], t["title"], f'guide/#{s["id"]}', s["ico"]])
    S.SEARCH[lang].append([t["title"], t["sub"], "guide/", "quests"])
    body = (S.phead(lang, KEY, t["title"], e(t["intro"]), 2, "art-glider", ico="quests")
            + f'<div class="wrap page"><div class="gd"><nav class="gd-toc win" aria-label="{e(t["toc"])}"><h2 style="margin:0 0 8px">{e(t["toc"])}</h2><ol>{toc}</ol></nav>'
            + f'<div>{body_secs}</div></div></div>')
    S.write(lang, KEY, S.layout(lang, KEY, t["title"], t["desc"], body, 2, crumbs=S.crumbs(lang, (t["title"], S.url(lang, KEY))), head_extra=CSS))
