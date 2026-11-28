"""Hunt runes page: the rune cards offered each Hunt Lv while outside town, read from the Thai client.

Data: data/runes_seen.json (list of cards: name_th, name_en_guess, type_th/type_en, rarity, stars,
effects_by_level / effect_en, sightings[]). Optional data/th/runes_seen.json overrides for the Thai page.
Thai names are the official in-game text; English names are unofficial guesses and are labelled as such.
"""
import json
import os

KEY = "runes"
RAR = ["common", "rare", "epic"]
RAR_TH = {"common": "ธรรมดา", "rare": "หายาก", "epic": "มหากาพย์"}
RAR_EN = {"common": "Common", "rare": "Rare", "epic": "Epic"}
TYPES = [("boon", "พรเสริม", "Boons"), ("weapon", "อาวุธรูน", "Rune weapons"), ("class", "การ์ดอาชีพ", "Class cards")]
TYPE_COL = {"boon": "var(--gold)", "weapon": "var(--ember)", "class": "var(--lilac)"}

L = {
    "th": {"title": "รูนล่า", "sub": "การ์ดรูนที่สุ่มให้เลือกทุกครั้งที่ Hunt Lv เพิ่ม",
           "desc": "รายการการ์ดรูนล่าของ Pixel Empire ทั้งพรเสริม อาวุธรูน และการ์ดอาชีพ พร้อมระดับความหายาก 1-3 ดาว และเอฟเฟกต์ตามเลเวลการ์ด",
           "how": "ระบบรูนทำงานยังไง", "find": "ค้นหารูน เอฟเฟกต์…", "lv": "Lv", "max": "สูงสุด", "seen": "เห็นใน",
           "en_note": "ชื่อภาษาอังกฤษเป็นการเดาของวิกิ ไม่ใช่ชื่อทางการ", "unoff": "ชื่อ EN ไม่เป็นทางการ",
           "steps": [
               "ทุกครั้งที่ออกจากเมืองไปล่าในแมพ นับเป็น 1 รอบล่า (Hunt) — ฆ่ามอนสเตอร์จะเพิ่ม <b>Hunt Lv</b> ของรอบนั้น",
               "ทุกครั้งที่ Hunt Lv ขึ้น เกมจะสุ่มการ์ด 3 ใบให้เลือก 1 ใบ",
               "<b>พรเสริม</b> = บัฟสเตตัส (ดาเมจ ความเร็ว คริ EXP ฯลฯ) · <b>อาวุธรูน</b> = การโจมตีอัตโนมัติที่ยิงเองตามรอบเวลา · <b>การ์ดอาชีพ</b> = โบนัสเฉพาะอาชีพ",
               "ความหายาก ธรรมดา ★ / หายาก ★★ / มหากาพย์ ★★★ ยิ่งหายากตัวเลขยิ่งสูง การ์ดที่มีป้าย ▲ คืออัปความหายากของรูนที่มีอยู่",
               "เลือกการ์ดเดิมซ้ำเพื่ออัปเลเวลการ์ดได้จนถึงเลเวลสูงสุด (เช่น ปัญญา สูงสุด Lv3)",
               "เปิดสวิตช์ <b>เลือกอัตโนมัติ</b> ให้เกมเลือกการ์ดที่ดีที่สุดให้ได้ ถ้าเลือกไม่ทัน",
               "รูนทั้งหมดจะรีเซ็ตเมื่อจบรอบล่า (กลับเมือง/ตาย) — ต้องเก็บใหม่ทุกรอบ",
           ]},
    "en": {"title": "Hunt Runes", "sub": "Rune cards you pick each time your Hunt Lv rises",
           "desc": "Every Pixel Empire hunt rune card seen so far: boons, rune weapons and class cards, with 1-3 star rarity and effects by card level.",
           "how": "How runes work", "find": "Search runes, effects…", "lv": "Lv", "max": "max", "seen": "seen in",
           "en_note": "English names are unofficial wiki guesses; the Thai names are the official in-game text.", "unoff": "unofficial EN name",
           "steps": [
               "Every trip out of town into a map is one <b>hunt</b>. Killing monsters raises your <b>Hunt Lv</b> for that trip.",
               "Each time Hunt Lv goes up, the game offers 3 random cards and you pick 1.",
               "<b>Boons</b> are stat buffs (damage, speed, crit, EXP…). <b>Rune weapons</b> are extra attacks that fire on their own on a timer. <b>Class cards</b> are class-specific bonuses.",
               "Rarity: Common ★ / Rare ★★ / Epic ★★★. Higher rarity means bigger numbers. A card tagged ▲ upgrades the rarity of a rune you already have.",
               "Picking the same card again stacks its level up to a cap (e.g. Wisdom maxes at Lv3).",
               "Turn on the <b>Auto-pick</b> toggle and the game picks the best card for you when you can't keep up.",
               "All runes reset when the hunt ends (back to town or death), so every hunt starts from zero.",
           ]},
}


def register(S):
    S.register(KEY, "runes/", "codex", L["th"]["title"], L["en"]["title"], L["th"]["sub"], L["en"]["sub"], nav="db")


def _load(S, lang):
    base = os.path.join(S.ROOT, "data")
    fp = os.path.join(base, "th", "runes_seen.json") if lang == "th" else ""
    if not (fp and os.path.exists(fp)):
        fp = os.path.join(base, "runes_seen.json")
    with open(fp, encoding="utf-8") as f:
        d = json.load(f)
    return d if isinstance(d, list) else d.get("runes", [])


def _kind(r):
    t = (r.get("type_th") or "") + " " + (r.get("type_en") or "")
    if "อาวุธ" in t or "weapon" in t:
        return "weapon"
    if "อาชีพ" in t or "class" in t:
        return "class"
    return "boon"


def _lst(v):
    return v if isinstance(v, list) else [v] if v is not None else []


def _rar_key(name):
    n = (name or "").lower()
    for k, th in RAR_TH.items():
        if n == k or name == th:
            return k
    return "common"


def _rows(r, th):
    """(level, rarity_key, text) rows from the sightings (one per rarity/level seen)."""
    rows = []
    for s in r.get("sightings") or []:
        rk = _rar_key(s.get("rarity_th"))
        txt = s.get("effect_th") if th else s.get("effect_en")
        rows.append((str(s.get("level_shown") or "?"), rk, txt or "", len(s.get("files") or [])))
    if not rows:  # fall back to effects_by_level
        src = r.get("effects_by_level" if th else "effect_en") or {}
        rk = _rar_key(_lst(r.get("rarity_en"))[0] if _lst(r.get("rarity_en")) else "common")
        rows = [(lv, rk, txt, 0) for lv, txt in src.items()]

    def lvn(x):
        try:
            return float(x[0].split("→")[-1])
        except ValueError:
            return 99
    rows.sort(key=lambda x: (lvn(x), RAR.index(x[1])))
    return rows


def build(lang, S):
    e = S.e
    t, tl = L[lang], S.T[lang]
    th = lang == "th"
    R = _load(S, lang)
    cards, counts = [], {}
    for i, r in enumerate(R):
        k = _kind(r)
        counts[k] = counts.get(k, 0) + 1
        rars = sorted({_rar_key(x) for x in _lst(r.get("rarity_en"))} or {"common"}, key=RAR.index)
        top = rars[-1]
        en, tn = r.get("name_en_guess") or "", r.get("name_th") or ""
        main, alt = (tn, en) if th else (en or tn, tn)
        rid = S.slug(en or str(i))
        rar_tags = "".join(f'<span class="tag r-{x}"><span class="rar">{"★" * (RAR.index(x) + 1)} {e(RAR_TH[x] if th else RAR_EN[x])}</span></span>' for x in rars)
        tname = next(tt[1] if th else tt[2] for tt in TYPES if tt[0] == k)
        maxlv = any("สูงสุด" in (v or "") or "MAX" in (v or "") for v in list((r.get("effects_by_level") or {}).values()) + list((r.get("effect_en") or {}).values()))
        lis = ""
        rows = _rows(r, th)
        for j, (lv, rk, txt, nfile) in enumerate(rows):
            txt = txt.replace("(MAX level)", "").replace("สูงสุด", "").strip()
            lvl = e(lv) + (f' <b class="ru-max">{e(t["max"])}</b>' if maxlv and j == len(rows) - 1 else "")
            lis += (f'<li class="r-{rk}"><span class="ru-lv">{e(t["lv"])} {lvl}</span>'
                    f'<span class="ru-st rar">{"★" * (RAR.index(rk) + 1)}</span><span class="stat">{e(txt)}</span></li>')
        star = "" if th else f'<sup class="muted" title="{e(t["en_note"])}">*</sup>'
        note = f' <span class="muted">({e(t["unoff"])})</span>' if th and alt else ""
        words = " ".join([en, tn, tname] + [x for x in (r.get("effect_en") or {}).values()] + [x for x in (r.get("effects_by_level") or {}).values()])
        cards.append(
            f'<article class="card ru r-{top}" id="r-{rid}" data-cat="{k}" data-text="{e(words.lower())}">'
            f'<div class="ru-hd"><h3><a href="#r-{rid}" style="color:inherit">{e(main)}</a>{star}</h3>'
            f'<span class="tag" style="color:{TYPE_COL[k]}">{e(tname)}</span></div>'
            f'<div class="ru-alt" lang="{"en" if th else "th"}">{e(alt)}{note}</div>'
            f'<div class="tags">{rar_tags}</div><ul class="ru-fx">{lis}</ul></article>')
        S.SEARCH[lang].append([main, f'{t["title"]} · {tname}', f'{KEY}/#r-{rid}', "codex"])
    chips = (f'<div class="filterbar"><input type="search" data-rq placeholder="{e(t["find"])}" aria-label="{e(t["find"])}">'
             f'<span class="count" data-rcount></span></div><div class="chips" style="margin:-6px 0 16px">'
             f'<button class="chip" aria-pressed="true" data-v="">{e(tl["all"])} {len(R)}</button>' +
             "".join(f'<button class="chip" aria-pressed="false" data-v="{k}">{e(a if th else b)} {counts[k]}</button>'
                     for k, a, b in TYPES if counts.get(k)) + "</div>")
    how = (f'<section class="win ru-how"><div class="win-title">{e(t["how"])}</div><ol>' +
           "".join(f"<li>{s}</li>" for s in t["steps"]) + f'</ol><p class="muted" style="margin:8px 0 0;font-size:13px">* {e(t["en_note"])}</p></section>')
    style = """<style>
.ru-how{margin-bottom:22px}.ru-how ol{margin:0;padding-left:22px}.ru-how li{margin:4px 0}
.ru-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}
.ru{padding:12px 14px;box-shadow:inset 0 0 0 2px var(--rc),0 0 0 2px #000;position:relative}
.ru.r-rare{background:linear-gradient(180deg,#6aa2ff1c,var(--panel) 55%)}.ru.r-epic{background:linear-gradient(180deg,#b57bff26,var(--panel) 55%)}
.ru-hd{display:flex;flex-wrap:wrap;align-items:center;gap:6px;justify-content:space-between}.ru-hd h3{margin:0;font-size:18px;color:var(--rc)}
.ru-alt{font-size:13px;color:var(--muted);margin:2px 0 6px}.ru .tags{display:flex;flex-wrap:wrap;gap:4px;margin-bottom:6px}
.ru-fx{list-style:none;margin:0;padding:0}.ru-fx li{display:grid;grid-template-columns:auto auto 1fr;gap:8px;align-items:baseline;padding:4px 0;border-top:1px solid #ffffff14;font-size:14px}
.ru-lv{font:700 12px var(--ui);color:var(--cream);white-space:nowrap}.ru-st{font-size:12px;letter-spacing:-1px}.ru-max{color:var(--gold);font-size:11px;text-transform:uppercase}
.ru:target{outline:3px solid var(--gold);outline-offset:2px}
</style>"""
    script = """<script>(function(){var q=document.querySelector('[data-rq]'),cs=[].slice.call(document.querySelectorAll('.chips .chip')),
it=[].slice.call(document.querySelectorAll('.ru')),ct=document.querySelector('[data-rcount]'),p=new URLSearchParams(location.search),cat=p.get('type')||'';
q.value=p.get('q')||'';function run(){var v=q.value.trim().toLowerCase(),n=0;cs.forEach(function(c){c.setAttribute('aria-pressed',c.dataset.v===cat)});
it.forEach(function(a){var ok=(!cat||a.dataset.cat===cat)&&(!v||a.dataset.text.indexOf(v)>=0||a.textContent.toLowerCase().indexOf(v)>=0);a.hidden=!ok;n+=ok});
ct.textContent=n+' / '+it.length;var u=new URL(location);cat?u.searchParams.set('type',cat):u.searchParams.delete('type');v?u.searchParams.set('q',v):u.searchParams.delete('q');history.replaceState(null,'',u)}
q.addEventListener('input',run);cs.forEach(function(c){c.addEventListener('click',function(){cat=c.dataset.v;run()})});run();})();</script>"""
    body = (S.phead(lang, KEY, t["title"], e(t["sub"]), 2, "art-duel", ico="codex") +
            f'<div class="wrap page">{style}{how}{chips}<div class="ru-grid">{"".join(cards)}</div></div>{script}')
    S.write(lang, KEY, S.layout(lang, KEY, t["title"], t["desc"], body, 2, crumbs=S.crumbs(lang, (t["title"], S.url(lang, KEY)))))
