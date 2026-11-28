"""Pets page: verified pet mechanics only (capture items, pet slots, Stable Master quests, eggs, official counts).

Data: data/pets.json (items, stats, quests ids, eggs, official_counts, pets[]); Stable Master quests are read
from data/quests.json (Thai page: data/th/quests.json). The pet list itself is "coming soon" until captured.
"""
import json
import os

KEY = "pets"

L = {
    "th": {"title": "สัตว์เลี้ยง", "sub": "จับมอนสเตอร์มาเป็นสัตว์เลี้ยง ฟักไข่ และเลี้ยงให้เติบโต",
           "desc": "ระบบสัตว์เลี้ยงของ Pixel Empire: คริสตัลผนึก การจับมอนสเตอร์ ช่องสัตว์เลี้ยง สมุนไพรฟื้นใจ เควสผู้ดูแลคอกสัตว์ และไข่",
           "how": "ระบบสัตว์เลี้ยงทำงานยังไง", "items": "ไอเทมสำหรับสัตว์เลี้ยง", "quests": "เควสผู้ดูแลคอกสัตว์",
           "eggs": "ไข่สัตว์เลี้ยง", "list": "รายชื่อสัตว์เลี้ยง", "soon": "เร็วๆ นี้ - กำลังจับและบันทึกข้อมูล",
           "soon_d": "เรากำลังจับสัตว์เลี้ยงในเกมเพื่อบันทึกข้อมูลจริง รายชื่อจะเพิ่มเมื่อตรวจสอบแล้ว",
           "price": "ราคา", "gold": "ทอง", "day": "/วัน", "lv": "Lv", "reward": "รางวัล",
           "total": "สัตว์เลี้ยงทั้งหมด", "cap": "จับได้", "egg": "จากไข่", "official": "ตัวเลขทางการจากเกม",
           "steps": [
               "ซื้อ <b>คริสตัลผนึกขั้นต้น</b> (400 ทอง จำกัด 5 ชิ้น/วัน) แล้วใช้กับมอนสเตอร์ที่อ่อนแรงเพื่อจับ (มอนสเตอร์ Lv ไม่เกิน 25)",
               "เริ่มเกมมี <b>ช่องสัตว์เลี้ยง</b> (Pet Slots) 1 ช่อง",
               "สัตว์เลี้ยงหมดสติได้ ใช้ <b>สมุนไพรฟื้นใจ</b> (2,500 ทอง) ชุบชีวิต 1 ตัว",
               "สัตว์เลี้ยงเก่งขึ้นจากการต่อสู้ร่วมกับคุณ (เควส เติบโตไปด้วยกัน: เลี้ยงให้ถึง Lv 15)",
               "<b>ผู้ดูแลคอกสัตว์</b> ในเมืองมีเควสจับสัตว์หลายเควส",
           ]},
    "en": {"title": "Pets", "sub": "Capture monsters as pets, hatch eggs and raise them",
           "desc": "Pixel Empire pet system: seal crystals, capturing monsters, pet slots, Revival Herb, Stable Master quests and eggs.",
           "how": "How pets work", "items": "Pet items", "quests": "Stable Master quests",
           "eggs": "Eggs", "list": "Pet list", "soon": "Coming soon - capture in progress",
           "soon_d": "We are capturing pets in-game to record real data. The list will be added once verified.",
           "price": "Price", "gold": "gold", "day": "/day", "lv": "Lv", "reward": "Rewards",
           "total": "Pets in total", "cap": "Capturable", "egg": "From eggs", "official": "Official in-game counts",
           "steps": [
               "Buy a <b>Basic Seal Crystal</b> (400 gold, limit 5/day) and use it on a weakened monster to capture it (monster Lv 25 or lower).",
               "You start with <b>1 Pet Slot</b>.",
               "Pets can faint; a <b>Revival Herb</b> (2,500 gold) revives 1 fainted pet.",
               "Pets grow from fights you share (quest Growing Together: raise a pet to Lv 15).",
               "The <b>Stable Master</b> in town gives a chain of capture quests.",
           ]},
}


def register(S):
    S.register(KEY, "pets/", "codex", L["th"]["title"], L["en"]["title"], L["th"]["sub"], L["en"]["sub"], nav="db")


def _json(S, name, lang):
    base = os.path.join(S.ROOT, "data")
    fp = os.path.join(base, "th", name)
    if lang != "th" or not os.path.exists(fp):
        fp = os.path.join(base, name)
    with open(fp, encoding="utf-8") as f:
        return json.load(f)


def build(lang, S):
    e = S.e
    t = L[lang]
    th = lang == "th"
    P = _json(S, "pets.json", lang)
    Q = {q.get("id"): q for q in _json(S, "quests.json", lang).get("quests", [])}
    c = P.get("official_counts", {})
    counts = (f'<section class="win pe-sec"><div class="win-title">{e(t["official"])}</div><div class="pe-cnt">' +
              "".join(f'<div class="card"><b>{c.get(k, 0)}</b><span>{e(t[lab])}</span></div>'
                      for k, lab in (("total", "total"), ("capturable", "cap"), ("eggs", "egg"))) + "</div></section>")
    how = (f'<section class="win pe-sec"><div class="win-title">{e(t["how"])}</div><ol>' +
           "".join(f"<li>{s}</li>" for s in t["steps"]) + "</ol></section>")
    items = ""
    for it in P.get("items", []):
        main, alt = (it["name_th"], it["name_en"]) if th else (it["name_en"], it["name_th"])
        lim = f' <span class="muted">({it["limit_per_day"]}{e(t["day"])})</span>' if it.get("limit_per_day") else ""
        items += (f'<article class="card pe-it" id="i-{e(it["id"])}"><h3>{e(main)}</h3><div class="muted">{e(alt)}</div>'
                  f'<p>{e(it["effect_th"] if th else it["effect_en"])}</p>'
                  f'<div class="tag">{e(t["price"])}: {it["price_gold"]:,} {e(t["gold"])}{lim}</div></article>')
        S.SEARCH[lang].append([main, t["title"], f'{KEY}/#i-{it["id"]}', "codex"])
    rows = ""
    for qid in sorted(P.get("quests", []), key=lambda x: (Q.get(x) or {}).get("lv") or 0):
        q = Q.get(qid)
        if not q:
            continue
        rows += (f'<tr><td><a href="{S.url(lang, "questdb", "#q-" + qid)}">{e(q.get("name", qid))}</a></td>'
                 f'<td class="pe-n">{e(str(q.get("lv", "")))}</td><td>{e(q.get("objective", ""))}</td>'
                 f'<td>{e(", ".join(q.get("rewards") or []))}</td></tr>')
    quests = (f'<section class="pe-sec"><h2>{e(t["quests"])}</h2><div class="tbl-wrap"><table><thead><tr><th></th>'
              f'<th>{e(t["lv"])}</th><th></th><th>{e(t["reward"])}</th></tr></thead><tbody>{rows}</tbody></table></div></section>')
    eg = P.get("eggs", {})
    eggs = f'<section class="pe-sec"><h2>{e(t["eggs"])}</h2><p>{e(eg.get("note_th" if th else "note_en", ""))}</p></section>'
    plist = P.get("pets") or []
    lst = (f'<section class="win pe-sec pe-soon"><div class="win-title">{e(t["list"])}</div>'
           f'<p><b>{e(t["soon"])}</b></p><p class="muted">{e(t["soon_d"])}</p></section>') if not plist else ""
    style = """<style>.pe-sec{margin-bottom:22px}.pe-sec ol{margin:0;padding-left:22px}.pe-sec li{margin:4px 0}
.pe-cnt{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px}.pe-cnt .card{padding:10px;text-align:center}
.pe-cnt b{display:block;font-size:28px;color:var(--gold)}.pe-its{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;margin-bottom:22px}
.pe-it{padding:12px 14px}.pe-it h3{margin:0;color:var(--gold)}.pe-n{text-align:right}.pe-soon b{color:var(--ember)}
.tbl-wrap{overflow-x:auto}</style>"""
    body = (S.phead(lang, KEY, t["title"], e(t["sub"]), 2, "art-duel", ico="codex") +
            f'<div class="wrap page">{style}{counts}{how}<h2>{e(t["items"])}</h2><div class="pe-its">{items}</div>'
            f'{quests}{eggs}{lst}</div>')
    S.write(lang, KEY, S.layout(lang, KEY, t["title"], t["desc"], body, 2, crumbs=S.crumbs(lang, (t["title"], S.url(lang, KEY)))))
