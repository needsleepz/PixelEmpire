"""NPC shops & services of Eldoria: General Store merchant, selling, Storage Keeper, VIP note, reset/class-change box, materials.

Data: data/shops.json (EN) and data/th/shops.json (TH, full copy). Materials come from data/items.json "materials".
"""
import json
import os

KEY = "shops"
L = {
    "th": {"title": "ร้านค้า NPC & บริการ", "sub": "พ่อค้า คลังสินค้า รีเซ็ตแต้ม เปลี่ยนอาชีพ",
           "desc": "ร้านค้าทั่วไปของ Pixel Empire ในเมือง Eldoria: ราคายา ม้วนวาร์ป ม้วนรีเซ็ตสเตตัส คัมภีร์เกิดใหม่ (เปลี่ยนอาชีพ) วิธีขายของ ราคาช่องคลังสินค้า และวัตถุดิบ",
           "item": "ไอเทม", "gloss": "ชื่ออังกฤษ", "price": "ราคา (ทอง)", "effect": "ผล", "limit": "จำกัด", "buy": "ซื้อ",
           "sell": "การขายของ", "storage": "คลังสินค้า", "slot": "ช่องที่", "slot_price": "ราคาช่องนี้", "total": "รวมสะสม",
           "approx": "ค่าประมาณจากสูตร 350 × 1.25^(n−1) การปัดเศษในเกมอาจต่างเล็กน้อย", "rarity": "ระดับความหายาก",
           "rm": "Royal Market (Robux/เพชร)", "rm_go": "ดูราคา Royal Market", "untested": "ยังไม่ได้ทดสอบ",
           "what": "ต้องการ", "how": "ใช้อะไร", "cost": "ค่าใช้จ่าย", "note": "หมายเหตุ", "mats": "วัตถุดิบ", "crafts": "ใช้ทำ",
           "gold": "ทอง"},
    "en": {"title": "NPC Shops & Services", "sub": "Merchant, storage, resets and class change",
           "desc": "Pixel Empire General Store in Eldoria: potion and scroll prices, Stat Reset Scroll, Rebirth Tome (change class), how selling works, storage slot prices and crafting materials.",
           "item": "Item", "gloss": "Thai name", "price": "Price (gold)", "effect": "Effect", "limit": "Limit", "buy": "Buy",
           "sell": "Selling items", "storage": "Storage", "slot": "Slot", "slot_price": "This slot", "total": "Running total",
           "approx": "Estimated from 350 × 1.25^(n−1); in-game rounding may differ slightly.", "rarity": "Rarity tiers",
           "rm": "Royal Market (Robux/diamonds)", "rm_go": "See Royal Market prices", "untested": "not tested",
           "what": "To reset", "how": "Use", "cost": "Cost", "note": "Notes", "mats": "Materials", "crafts": "Crafts",
           "gold": "gold"},
}
RARC = {"common": "#d8d8d8", "magic": "#5aa0ff", "rare": "#f0d050", "epic": "#b070ff", "legendary": "#ff9a3c", "mythic": "#ff5a5a", "god": "#ffd6ff"}


def _load(S, lang):
    for p in ([os.path.join(S.ROOT, "data", "th", "shops.json")] if lang == "th" else []) + [os.path.join(S.ROOT, "data", "shops.json")]:
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return json.load(f)


def register(S):
    S.register(KEY, "shops/", "inventory", L["th"]["title"], L["en"]["title"], L["th"]["sub"], L["en"]["sub"], nav="world")


def build(lang, S):
    e, t, th = S.e, L[lang], lang == "th"
    G = _load(S, lang)
    m = G["merchant"]
    # merchant table: page-language name first, the other language as gloss
    rows = []
    for it in m["items"]:
        gloss = it.get("name_en") if th else it.get("name_th")
        lim = f'<div><span class="tag gold">{e(t["limit"])}: {e(it["limit"])}</span></div>' if it.get("limit") else ""
        rows.append(f'<tr id="i-{it["id"]}"><td><b>{e(it["name"])}</b><div class="muted">{e(gloss or "")}</div></td>'
                    f'<td data-v="{it["price"]}" style="white-space:nowrap">{it["price"]:,}</td><td>{e(it["effect"])}{lim}</td>'
                    f'<td style="white-space:nowrap">{e(it["buy"])}</td></tr>')
        S.SEARCH[lang].append([it["name"], f'{t["title"]} · {it["price"]:,} {t["gold"]}', f"{KEY}/#i-{it['id']}", "inventory"])
    merch = (f'<section class="section" id="merchant"><h2>{e(m["name"])}</h2><p>{e(m["desc"])}</p>'
             + S.table([t["item"], t["price"], t["effect"], t["buy"]], rows) + "</section>")

    v = G["vip"]
    vip = (f'<div class="win sh-box"><h3>★ {e(v["name"])}' + (f' <span class="tag">{e(t["untested"])}</span>' if v.get("untested") else "")
           + f'</h3><p>{e(v["desc"])}</p><p><a class="btn" href="../items/">{e(t["rm_go"])}</a></p></div>')
    sell = (f'<section class="section" id="sell"><h2>{e(t["sell"])}</h2><div class="win sh-box"><ul>'
            + "".join(f"<li>{e(x)}</li>" for x in m["sell"]) + f"</ul></div>{vip}</section>")

    # reset / class-change box
    R = G["reset"]
    rrows = [f'<tr><td><b>{e(r["what"])}</b></td><td>{e(r["how"])}</td><td style="white-space:nowrap">{e(r["cost"])}</td><td>{e(r["note"])}</td></tr>' for r in R["rows"]]
    reset = (f'<section class="section" id="reset"><h2>{e(R["title"])}</h2>'
             + S.table([t["what"], t["how"], t["cost"], t["note"]], rrows) + "</section>")
    S.SEARCH[lang].append([R["title"], t["title"], f"{KEY}/#reset", "inventory"])

    # storage keeper
    st = G["storage"]
    total, srows = 0.0, []
    marks = {1, 2, 3, 5, 10, 15, 20, 30, 40, 50}
    for n in range(1, 51):
        p = st["first_price"] * (1 + st["growth"]) ** (n - 1)
        total += p
        if n in marks:
            srows.append(f'<tr><td>{n}</td><td data-v="{round(p)}">{round(p):,}</td><td data-v="{round(total)}">{round(total):,}</td></tr>')
    rar = "".join(f'<span class="tag" style="color:{RARC.get(r["id"], "inherit")}">{e(r["name"])}</span> ' for r in st["rarities"])
    storage = (f'<section class="section" id="storage"><h2>{e(st["name"])}</h2><p>{e(st["desc"])}</p>'
               f'<div class="win sh-box"><ul>' + "".join(f"<li>{e(x)}</li>" for x in st["facts"]) + "</ul>"
               f'<p><b>{e(t["rarity"])}:</b> {rar}</p></div>'
               + S.table([t["slot"], t["slot_price"], t["total"]], srows) + f'<p class="muted">{e(t["approx"])}</p></section>')
    S.SEARCH[lang].append([st["name"], t["title"], f"{KEY}/#storage", "inventory"])

    # materials (from items.json)
    mats = S.D["items"].get("materials") or []
    mcards = ""
    for x in mats:
        gloss = x.get("name_en") if th else x.get("name_th")
        crafts = "".join(f'<span class="tag">{e(c)}</span> ' for c in x.get("crafts", []))
        mcards += (f'<article class="card skill" id="m-{x["id"]}"><div class="hd"><h3>{e(x["name"])}</h3></div>'
                   f'<p class="muted">{e(gloss or "")}</p><p>{e(x["effect"])}</p>'
                   + (f'<div><b>{e(t["crafts"])}:</b> {crafts}</div>' if crafts else "") + "</article>")
        S.SEARCH[lang].append([x["name"], f'{t["mats"]}', f"{KEY}/#m-{x['id']}", "inventory"])
    materials = (f'<section class="section" id="materials"><h2>{e(t["mats"])}</h2><p>{e(G.get("materials_note", ""))}</p>'
                 f'<div class="grid">{mcards}</div></section>') if mats else ""

    rm = (f'<section class="section" id="royal"><h2>{e(t["rm"])}</h2><p>{e(G["royal_market"])}</p>'
          f'<p><a class="btn" href="../items/">{e(t["rm_go"])}</a></p></section>')

    toc = "".join(f'<a class="chip" href="#{a}">{e(b)}</a>' for a, b in
                  [("merchant", m["name"]), ("sell", t["sell"]), ("reset", R["title"]), ("storage", st["name"]), ("materials", t["mats"]), ("royal", "Royal Market")])
    style = ('<style>.sh-box{padding:12px 16px;margin:12px 0}.sh-box ul{margin:0;padding-left:20px}.sh-box li{margin:4px 0}'
             '.sh-box h3{margin:0 0 6px}.sh-toc{margin:0 0 16px}.sh-toc .chip{text-decoration:none}'
             'tr:target,.card:target{outline:3px solid var(--gold);outline-offset:2px}</style>')
    body = (S.phead(lang, KEY, t["title"], e(G["note"]), 2, "art-train", ico="inventory")
            + f'<div class="wrap page">{style}<div class="chips sh-toc">{toc}</div>{merch}{reset}{sell}{storage}{materials}{rm}</div>')
    S.write(lang, KEY, S.layout(lang, KEY, t["title"], t["desc"], body, 2,
                                crumbs=S.crumbs(lang, (t["title"], S.url(lang, KEY))), scripts=["list.js"]))
