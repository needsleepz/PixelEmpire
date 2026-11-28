"""Quest database: every quest from the in-game quest log, grouped by type with chip filters.

Data: data/quests.json (English client) and data/th/quests.json (official Thai client, same schema; quests pair by "id").
Fields used: id, type, name, lv, giver, accept, desc, objective, reward_items[{item, qty, icon}], items_needed, note,
translated (text translated from the other client), pending (details not captured yet).
"""
import json
import os

KEY = "questdb"
TYPES = ["main", "side", "bounty", "daily", "tower"]
L = {
    "th": {"title": "รายชื่อเควสทั้งหมด", "sub": "เควสทุกแท็บ เลเวล NPC และรางวัล",
           "desc": "รายชื่อเควสทั้งหมดของ Pixel Empire: เนื้อเรื่องหลัก เควสรอง ล่าค่าหัว และประจำวัน พร้อมเลเวลที่ต้องการ NPC ที่ให้เควส เป้าหมาย และรางวัลทอง XP ไอเท็ม",
           "types": {"main": "เนื้อเรื่องหลัก", "side": "เควสรอง", "bounty": "ล่าค่าหัว", "daily": "ประจำวัน", "tower": "หอคอย"},
           "all": "ทั้งหมด", "obj": "เป้าหมาย", "rewards": "รางวัล", "need": "ของที่ต้องใช้", "giver": "คุยกับ", "log": "รับจากสมุดเควสได้เลย",
           "req": "ต้องการ", "rules": "ระบบเควส", "table": "ตารางสรุป", "name": "เควส", "type": "ประเภท", "gold": "ทอง",
           "tr": "ข้อความแปลจากไคลเอนต์ภาษาอังกฤษ (ยังไม่ได้เก็บภาพภาษาไทย)", "pending": "ยังไม่ได้เก็บรายละเอียดเควสนี้",
           "unsure": "ชื่อจากไอคอน ไม่แน่ใจ", "empty": "ตอนนี้ยังไม่มีเควสหอคอย", "items": "ไอเท็ม"},
    "en": {"title": "Quest List", "sub": "Every quest by tab, level, NPC and reward",
           "desc": "Full Pixel Empire quest list: Main Story, Side, Bounties and Daily quests with required level, quest giver NPC, objective and gold, XP and item rewards.",
           "types": {"main": "Main Story", "side": "Side", "bounty": "Bounties", "daily": "Daily", "tower": "Tower"},
           "all": "All", "obj": "Objective", "rewards": "Rewards", "need": "Items needed", "giver": "Talk to", "log": "Accept from the quest log",
           "req": "Requires", "rules": "How quests work", "table": "Summary table", "name": "Quest", "type": "Type", "gold": "Gold",
           "tr": "Text translated from the Thai client (English screenshot not captured yet)", "pending": "Details for this quest have not been captured yet",
           "unsure": "named from icon, unsure", "empty": "No Tower quests right now", "items": "Items"},
}
TCOL = {"main": "var(--gold)", "side": "var(--blue)", "bounty": "var(--ember)", "daily": "var(--dex)", "tower": "var(--lilac)"}

CSS = """<style>
.ql-card{border-left:4px solid var(--qc)}
.ql-card h3{color:var(--qc)}
.ql-card .obj{font-weight:700;color:var(--cream)}
.ql-rw{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.ql-rw .tip-frame{padding:3px 8px;font:700 13px var(--ui);color:var(--text)}
.ql-rw .tip-frame b{color:var(--gold)}
.ql-rw .unsure{color:var(--muted);font-weight:600}
.ql-meta{font-size:13px;color:var(--muted);margin-top:8px}
.ql-flag{font-size:12px;color:var(--muted);font-style:italic}
.ql-rules li{margin:4px 0}
.ql-rules-card{padding:12px 16px}
.ql-num{text-align:right;font-variant-numeric:tabular-nums}
</style>"""


def _load(S, lang):
    base = os.path.join(S.ROOT, "data")
    fp = os.path.join(base, "th", "quests.json") if lang == "th" else ""
    if not (fp and os.path.exists(fp)):
        fp = os.path.join(base, "quests.json")
    with open(fp, encoding="utf-8") as f:
        return json.load(f)


def register(S):
    S.register(KEY, "quest-list/", "quests", L["th"]["title"], L["en"]["title"], L["th"]["sub"], L["en"]["sub"], nav="db")


def _amount(q, icon):
    return next((r["qty"] for r in q.get("reward_items", []) if r.get("icon") == icon), 0)


def build(lang, S):
    e = S.e
    t = L[lang]
    Q = _load(S, lang)
    items = Q.get("items", {})
    quests = sorted(Q["quests"], key=lambda q: (TYPES.index(q["type"]) if q["type"] in TYPES else 9, q.get("lv") or q.get("level") or 0))
    present = [ty for ty in TYPES if any(q["type"] == ty for q in quests)]

    cards = []
    for q in quests:
        lv = q.get("lv") or q.get("level") or 1
        rw = []
        for r in q.get("reward_items", []):
            sure = items.get(r.get("icon"), {}).get("sure", True)
            qty = f'{r["qty"]:,}' if r.get("icon") in ("gold", "xp") else f'×{r["qty"]}'
            un = f' <span class="unsure" title="{e(t["unsure"])}">?</span>' if not sure else ""
            rw.append(f'<span class="tip-frame">{e(r["item"])} <b>{qty}</b>{un}</span>')
        who = (f'{t["giver"]} <b>{e(q["giver"])}</b>' if q.get("giver") else t["log"] if q.get("accept") == "log" else "")
        need = "".join(f'<p class="muted"><b>{t["need"]}:</b> {e(x)}</p>' for x in q.get("items_needed", []))
        flags = ""
        if q.get("translated"):
            flags += f'<p class="ql-flag">{e(t["tr"])}</p>'
        if q.get("pending"):
            flags += f'<p class="ql-flag">{e(t["pending"])}</p>'
        body = (f'<p>{e(q["desc"])}</p>' if q.get("desc") else "") + \
               (f'<p class="obj">{t["obj"]}: {e(q["objective"])}</p>' if q.get("objective") else "")
        cards.append(
            f'<article class="card skill ql-card" id="q-{e(q["id"])}" data-type="{q["type"]}" style="--qc:{TCOL.get(q["type"], "var(--gold)")}">'
            f'<div class="hd"><span class="key">{lv}</span><h3>{e(q["name"])}</h3><span class="tag">{e(t["types"].get(q["type"], q["type"]))}</span></div>'
            f'{body}{need}{f"<p class=muted>{e(q[chr(110)+chr(111)+chr(116)+chr(101)])}</p>" if q.get("note") else ""}'
            f'{f"<div class=ql-rw>{chr(32).join(rw)}</div>" if rw else ""}'
            f'<div class="ql-meta">{t["req"]} Lv {lv}{" · " + who if who else ""}</div>{flags}</article>')
        S.SEARCH[lang].append([q["name"], f'{t["title"]} · {t["types"].get(q["type"], "")} · Lv {lv}', f'quest-list/#q-{q["id"]}', "quests"])

    counts = {ty: sum(q["type"] == ty for q in quests) for ty in TYPES}
    chips = (f'<div class="filterbar" data-filter="type"><button class="chip" aria-pressed="true" data-v="">{t["all"]}</button>'
             + "".join(f'<button class="chip" aria-pressed="false" data-v="{ty}">{e(t["types"][ty])} ({counts[ty]})</button>' for ty in present)
             + '<span class="count" data-count></span></div>')
    tower = "" if "tower" in present else f'<p class="muted">{e(t["types"]["tower"])}: {e(t["empty"])}</p>'

    rules = "".join(f"<li>{e(r)}</li>" for r in Q.get("rules", []))
    rules_sec = (f'<section class="section"><h2>{t["rules"]}</h2><div class="card ql-rules-card"><ul class="ql-rules">{rules}</ul>'
                 f'<p class="muted">{e(Q.get("item_note", ""))}</p></div></section>') if rules else ""

    rows = []
    for q in quests:
        lv = q.get("lv") or q.get("level") or 1
        other = ", ".join(f'{r["item"]} ×{r["qty"]}' for r in q.get("reward_items", []) if r.get("icon") not in ("gold", "xp"))
        rows.append(f'<tr><td><a href="#q-{e(q["id"])}">{e(q["name"])}</a></td><td>{e(t["types"].get(q["type"], ""))}</td><td class="ql-num">{lv}</td>'
                    f'<td class="ql-num">{_amount(q, "gold"):,}</td><td class="ql-num">{_amount(q, "xp"):,}</td><td>{e(other)}</td>'
                    f'<td>{e(q.get("giver") or (t["log"] if q.get("accept") == "log" else ""))}</td></tr>')
    tbl = S.table([t["name"], t["type"], "Lv", t["gold"], "XP", t["items"], t["giver"]], rows)

    body = (S.phead(lang, KEY, t["title"], e(Q["note"]), 2, "art-lanterns", ico="quests")
            + f'<div class="wrap page">{rules_sec}<section class="section" id="list">{chips}{tower}<div class="grid">{"".join(cards)}</div></section>'
            f'<section class="section"><h2>{t["table"]}</h2>{tbl}</section></div>')
    S.SEARCH[lang].append([t["title"], t["sub"], "quest-list/", "quests"])
    S.write(lang, KEY, S.layout(lang, KEY, t["title"], t["desc"], body, 2, crumbs=S.crumbs(lang, (t["title"], S.url(lang, KEY))),
                                scripts=["list.js"], head_extra=CSS))
