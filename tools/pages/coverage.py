"""Data coverage page: what the wiki has captured from the game vs. the official totals.

Counts are computed from data/*.json at build time, so the page never claims more than the files hold.
Official totals come from the in-game codex / menus (see data/ingame_notes.md); None = no official total known.
"""
import json
import os

KEY = "coverage"

L = {
    "th": {"title": "สถานะข้อมูล", "sub": "ข้อมูลที่วิกิเก็บจากในเกมแล้ว เทียบกับจำนวนจริงในเกม",
           "desc": "สถานะความครบถ้วนของข้อมูลวิกิ Pixel Empire แยกตามระบบ: มอนสเตอร์ สัตว์เลี้ยง อาชีพ เผ่า สกิล รูน ต้นไม้พาสซีฟ เควส และอื่น ๆ นับจากไฟล์ข้อมูลจริงตอนสร้างเว็บ",
           "intro": "ตัวเลขทุกตัวนับจากไฟล์ข้อมูลของวิกิทุกครั้งที่สร้างเว็บ ไม่มีการปัดหรือเดา ระบบที่ยังไม่ครบต้องเข้าเกมไปเก็บข้อมูลเพิ่ม",
           "sys": "ระบบ", "have": "มีแล้ว", "total": "ทั้งหมดในเกม", "note": "หมายเหตุ", "unknown": "ไม่ทราบจำนวนรวม",
           "done": "ครบแล้ว", "need": "ต้องเก็บในเกมเพิ่ม", "overall": "รวมระบบที่ทราบจำนวน", "listed": "รายการ"},
    "en": {"title": "Data coverage", "sub": "What the wiki has captured from the game vs. the official totals",
           "desc": "How complete the Pixel Empire wiki is, system by system: monsters, pets, classes, races, skills, runes, passive tree, quests and more, counted from the real data files at build time.",
           "intro": "Every number here is counted from the wiki's data files on each build, with no rounding up or guessing. Systems that are not complete still need in-game capture.",
           "sys": "System", "have": "Captured", "total": "In game", "note": "Notes", "unknown": "total unknown",
           "done": "complete", "need": "needs in-game capture", "overall": "Overall (systems with a known total)", "listed": "entries"},
}


def register(S):
    S.register(KEY, "coverage/", "codex", L["th"]["title"], L["en"]["title"], L["th"]["sub"], L["en"]["sub"], nav="db")


def _load(S, name):
    fp = os.path.join(S.ROOT, "data", name + ".json")
    if not os.path.exists(fp):
        return None
    try:
        with open(fp, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _len(d, *keys):
    for k in keys:
        if not isinstance(d, dict):
            return 0
        d = d.get(k)
    return len(d) if isinstance(d, (list, dict)) else 0


def _rows(S):
    g = lambda n: _load(S, n)
    classes = _len(g("classes"), "classes")
    races = _len(g("races"), "races")
    cl = (g("classes") or {}).get("classes", [])
    skills = {s.get("name") for c in cl for s in c.get("skills", []) if isinstance(s, dict)}
    skills |= set(((g("skills") or {}).get("skills") or {}))
    skills.discard(None)
    shops = g("shops") or {}
    shop_items = sum(len(v.get("items", [])) for v in shops.values() if isinstance(v, dict) and isinstance(v.get("items"), list))
    shop_n = sum(1 for v in shops.values() if isinstance(v, dict) and isinstance(v.get("items"), list))
    it = g("items") or {}
    items = sum(len(v) for v in it.values() if isinstance(v, list))
    mm = g("map_monsters") or []
    mons, tips = set(), 0
    for m in mm if isinstance(mm, list) else []:
        mons.update(x for x in m.get("monsters", []) if isinstance(x, str))
        mons.update(x for x in m.get("mini_bosses", []) if isinstance(x, str))
        mons.update(b.get("name") if isinstance(b, dict) else b for b in m.get("bosses", []))
        tips += 1 if m.get("tooltip_captured") else 0
    mons.discard(None)
    pets = g("pets")
    pets = len(pets) if isinstance(pets, list) else _len(pets, "pets")
    maps = _len(g("maps"), "maps")
    lv = g("levels") or {}
    exp_known, max_lv = len(lv.get("exp_known") or []), lv.get("max_level") or 100
    st = g("stats") or {}
    asc = g("ascendancy") or {}
    asc_n = sum(1 for c in asc.get("classes", []) for n in c.get("nodes", []) if n)
    runes = g("runes_seen")
    runes = len(runes) if isinstance(runes, list) else _len(runes, "runes")
    # (en, th, captured, official or None, en note, th note)
    return [
        ("Races", "เผ่า", races, 18, "", ""),
        ("Classes", "อาชีพ", classes, 17, "", ""),
        ("Skills", "สกิล", len(skills), 67, "Unique skill names from class pages + skill list.", "นับชื่อสกิลไม่ซ้ำจากหน้าอาชีพและรายการสกิล"),
        ("Passive tree nodes (tooltip read)", "โหนดต้นไม้พาสซีฟ (อ่านทูลทิปแล้ว)", sum(1 for n in (g("passive_tree") or {}).get("nodes", []) if not n.get("unread")),
         max(522, _len(g("passive_tree"), "nodes")), "Nodes placed from the 2026-11-30 tree captures; the rest still need their tooltips hovered.",
         "ตำแหน่งโหนดมาจากภาพ Tree วันที่ 2026-11-30 ส่วนที่เหลือยังต้องชี้เมาส์อ่านทูลทิป"),
        ("Ascendancy nodes", "โหนดอาชีพขั้นสูง", asc_n, 144, "", ""),
        ("Monsters", "มอนสเตอร์", len(mons), 708, f"Names seen on {len(mm)} map panels; stat tooltips captured on {tips} maps.", f"ชื่อจากหน้าต่างแมพ {len(mm)} แมพ มีค่าสเตตัสจากทูลทิป {tips} แมพ"),
        ("Pets", "สัตว์เลี้ยง", pets, 473, "No pet data captured yet.", "ยังไม่มีข้อมูลสัตว์เลี้ยงเลย"),
        ("Maps", "แมพ", maps, 33, "", ""),
        ("Levels with EXP", "เลเวลที่รู้ค่า EXP", exp_known, max_lv, "Read off the EXP bar; the rest of the curve is a fit.", "อ่านจากแถบ EXP ที่เหลือเป็นค่าประมาณจากสูตร"),
        ("Hunt runes", "รูนล่า", runes, 330, "", ""),
        ("Hunt cards", "การ์ดล่า", _len(g("hunt_cards"), "cards"), 33, "", ""),
        ("Quests", "เควส", _len(g("quests"), "quests"), 110, "", ""),
        ("Achievements", "ความสำเร็จ", _len(g("achievements"), "achievements"), 60, "", ""),
        ("Shop listings", "สินค้าในร้าน", shop_items, None, f"NPC shops with item lists: {shop_n}.", f"เก็บร้านค้า NPC แล้ว {shop_n} ร้าน"),
        ("Items & materials", "ไอเทมและวัตถุดิบ", items, None, "Gear drops and crafting not captured yet.", "ยังไม่มีอุปกรณ์ที่ดรอปและการคราฟต์"),
        ("Stats", "ค่าสเตตัส", _len(st, "stats") + _len(st, "attributes"), None, "", ""),
        ("Effects", "เอฟเฟกต์", _len(g("effects"), "effects"), None, "", ""),
    ]


def build(lang, S):
    e, t = S.e, L[lang]
    trs, a_sum, b_sum = [], 0, 0
    for en, th, a, b, ne, nt in _rows(S):
        name = th if lang == "th" else en
        note = nt if lang == "th" else ne
        if b:
            a_c = min(a, b)
            a_sum, b_sum = a_sum + a_c, b_sum + b
            pct = a_c * 100 // b
            full = a >= b
            status = f'<span class="cv-ok">{e(t["done"])}</span>' if full else f'<span class="cv-need">{e(t["need"])}</span>'
            bar = f'<span class="cv-bar" role="img" aria-label="{pct}%"><i style="width:{pct}%"></i></span><small>{pct}%</small>'
            tot = f"{b:,}"
        else:
            status, bar, tot = f'<span class="cv-unk">{e(t["unknown"])}</span>', "", "?"
        trs.append(f'<tr><th scope="row">{e(name)}</th><td class="n">{a:,}</td><td class="n">{tot}</td><td class="cv-p">{bar}</td>'
                   f'<td>{status}{" · " + e(note) if note else ""}</td></tr>')
    pct = a_sum * 100 // b_sum if b_sum else 0
    style = """<style>.cv-t{width:100%;border-collapse:collapse}.cv-t th,.cv-t td{padding:.45rem .5rem;border-bottom:1px solid var(--line,#3a3a4a);text-align:left;vertical-align:middle}
.cv-t td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}.cv-p{min-width:140px}.cv-p small{margin-left:.4rem;opacity:.8}
.cv-bar{display:inline-block;width:110px;height:10px;background:rgba(127,127,127,.25);vertical-align:middle;image-rendering:pixelated;border:1px solid rgba(0,0,0,.4)}
.cv-bar i{display:block;height:100%;background:var(--gold,#e6b422)}.cv-ok{color:var(--good,#6c6)}.cv-need{color:var(--ember,#e8743b)}.cv-unk{opacity:.7}
.cv-sum{font-size:1.1rem;margin:.5rem 0 1rem}.cv-sum .cv-bar{width:220px;height:14px}.cv-scroll{overflow-x:auto}</style>"""
    head = f'<tr><th scope="col">{e(t["sys"])}</th><th scope="col">{e(t["have"])}</th><th scope="col">{e(t["total"])}</th><th scope="col">%</th><th scope="col">{e(t["note"])}</th></tr>'
    summary = (f'<p class="cv-sum">{e(t["overall"])}: <b>{a_sum:,}/{b_sum:,}</b> '
               f'<span class="cv-bar"><i style="width:{pct}%"></i></span> <small>{pct}%</small></p>')
    body = (S.phead(lang, KEY, t["title"], e(t["sub"]), 2, ico="codex") +
            f'<div class="wrap page">{style}<p>{e(t["intro"])}</p>{summary}'
            f'<div class="cv-scroll"><table class="cv-t"><thead>{head}</thead><tbody>{"".join(trs)}</tbody></table></div></div>')
    S.SEARCH[lang].append([t["title"], t["sub"], f"{KEY}/", "codex"])
    S.write(lang, KEY, S.layout(lang, KEY, t["title"], t["desc"], body, 2, crumbs=S.crumbs(lang, (t["title"], S.url(lang, KEY)))))
