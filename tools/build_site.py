"""Static site generator for the Pixel Empire Wiki.

Reads data/*.json and writes pre-rendered pages to /th/... and /en/... (plus the root
language picker, 404.html, sitemap.xml, robots.txt and search indexes). Run:
    python tools/build_site.py
"""
import datetime
import html
import json
import os
import re
import shutil

BASE = "https://needsleepz.github.io/PixelEmpire"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VER = datetime.datetime.now().strftime("%Y%m%d%H%M")
TODAY = datetime.date.today().isoformat()
LANGS = ["th", "en"]
OUT = os.environ.get("PE_OUT", ROOT)  # agents build into their own folder to avoid clobbering


def load(name):
    with open(os.path.join(ROOT, "data", name + ".json"), encoding="utf-8") as f:
        return json.load(f)


D = {n: load(n) for n in ["passive_tree", "ascendancy", "classes", "races", "achievements", "maps", "stats",
                           "items", "quests", "hunt_cards", "skills"]}
e = html.escape
D_EN = D


def data_for(lang):
    if lang != 'th':
        return D_EN
    out = {}
    for n, v in D_EN.items():
        fp = os.path.join(ROOT, 'data', 'th', n + '.json')
        out[n] = json.load(open(fp, encoding='utf-8')) if os.path.exists(fp) else v
    return out


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def map_slugs():
    """URL slugs for D["maps"]["maps"], by position, always from the English data so TH/EN share paths."""
    return [slug(m["name"]) for m in D_EN["maps"]["maps"]]


def map_slug_by_name(maps):
    """{display name (any language): EN slug} for a localized maps list aligned by index with the EN one."""
    return {m["name"]: s for m, s in zip(maps, map_slugs())}


_MM_EN = None


def mm_en_name(entry):
    """English map name for a (possibly localized) map_monsters.json entry, matched by world-map grid cell."""
    global _MM_EN
    if _MM_EN is None:
        with open(os.path.join(ROOT, "data", "map_monsters.json"), encoding="utf-8") as f:
            _MM_EN = {(x["grid"]["row"], x["grid"]["col"]): x["map"] for x in json.load(f)}
    g = entry.get("grid") or {}
    return _MM_EN.get((g.get("row"), g.get("col")), entry["map"])


T = {
    "th": {
        "site": "Pixel Empire วิกิ", "tag": "วิกิและเครื่องมือวางแผน Build ของเกม Pixel Empire บน Roblox",
        "search": "ค้นหาโหนด สกิล เผ่า แมพ…", "tree": "Passive Tree", "sim": "จำลอง Build", "db": "ฐานข้อมูล", "world": "โลก",
        "classes": "อาชีพ", "asc": "Ascendancy", "races": "เผ่า", "skills": "สกิล", "stats": "สเตตัส & สูตร",
        "maps": "แผนที่ & มอนสเตอร์", "items": "ไอเทม & ร้านค้า", "quests": "เควสต์", "ach": "ความสำเร็จ", "cards": "การ์ดล่า",
        "home": "หน้าแรก", "about": "เกี่ยวกับโปรเจกต์", "new_h": "มีอะไรใหม่", "all_h": "ทุกหมวดในวิกิ",
        "news": [("guide", "เควสต์รายวันและค่าหัว EXP สูง สัตว์เลี้ยงและไข่ ม้วนรีเซ็ตสเตตัส บอสอันตรายที่นครมรณะวาร์นและรอยแยกห้วงลึก"), ("tree", "Passive Tree วางตำแหน่ง วงแหวน และเส้นเชื่อมใหม่ตามภาพจากเกม"), ("guide", "อัปเดตฤดูหนาว เงินที่ยังไม่ปลอดภัยหายราว 3% ทุกชั่วโมง ชานเมืองล่มสลาย ม้วนวาร์ป และน้ำพุ Warp back"),
                 ("bestiary", "บอสใหม่: มอร์เวน ราชินีแบนชี (Lv54), แครกก์ เต่ายักษ์แมกมา (Lv42), ฮูกเทพรัตติกาล และบอสชานเมืองล่มสลาย"), ("shops", "ร้านค้า NPC พร้อมราคาที่ตรวจในเกม และวัตถุดิบ"), ("classes", "สกิลอาชีพและชื่อภาษาไทยที่ยืนยันแล้ว"),
                 ("stats", "ทูลทิปสเตตัสแบบในเกม"), ("bestiary", "สมุดมอนสเตอร์และแผนที่โลก"), ("questdb", "ฐานข้อมูลเควสต์"),
                 ("runes", "รูนทั้งหมด"), ("guide", "คู่มือเริ่มเล่น"), ("asctree", "ต้นไม้ Ascendancy"), ("levels", "ปรับสูตร EXP ใหม่ตามข้อมูลจริง")],
        "hero_t": "คู่มือฉบับสมบูรณ์ของ Pixel Empire",
        "hero_p": "วางแผน Passive Tree แบบในเกม ดูอาชีพ เผ่า สกิล แมพ และจำลองค่าสเตตัส — ข้อมูลเก็บจากในเกมโดยตรง",
        "open_tree": "เปิด Passive Tree", "browse": "ดูฐานข้อมูล", "coverage": "ความครบของข้อมูลในวิกิ",
        "updated": "อัปเดต", "beta": "BETA", "mp": "MP", "cd": "CD", "lv": "Lv", "requires": "เงื่อนไข",
        "change_at": "เปลี่ยนอาชีพที่", "passive": "พาสซีฟ", "race_skill": "สกิลเผ่า", "odds": "โอกาสสุ่ม",
        "all": "ทั้งหมด", "showing": "แสดง", "of": "จาก", "reward": "รางวัล", "monsters": "มอนสเตอร์",
        "points": "แต้มที่ใช้", "share": "คัดลอกลิงก์", "reset": "รีเซ็ต", "fit": "พอดีจอ", "undo": "ย้อน", "redo": "ทำซ้ำ",
        "totals": "ค่าที่ได้รวม", "effects": "เอฟเฟกต์พิเศษ", "none": "ยังไม่ได้เลือกโหนด แตะโหนดใดก็ได้ แล้วระบบจะหาเส้นทางที่สั้นที่สุดให้",
        "data_note": "ข้อมูลเก็บจากในเกมโดยตรง ถ้าพบจุดผิด แจ้งได้ที่ GitHub",
        "tiles": [("tree", "art-siege", "Passive Tree Planner", "วางแผนบน Tree ที่วางตำแหน่งตามเกม ไอคอนจริงจากเกม แชร์ Build เป็นลิงก์ได้"),
                  ("classes", "art-duel", "17 อาชีพ & สกิล", "จาก Novice สู่ 12 Ascendancy พร้อม MP/CD ทุกสกิล"),
                  ("races", "art-lanterns", "18 เผ่า", "โบนัส พาสซีฟ และสกิลเผ่า จัดตามความหายาก"),
                  ("maps", "art-glider", "30 แมพ & Tower", "ช่วงเลเวล จำนวนมอน และรางวัล Codex"),
                  ("items", "art-train", "Royal Market & ไอเทม", "ราคา Robux/เพชร และของใช้ทั้งหมด"), ("sim", "art-duel", "จำลอง Build", "รวมเผ่า แต้มสเตตัส และ Passive Tree เป็นค่าสเตตัสจริงตามสูตรในเกม")],
    },
    "en": {
        "site": "Pixel Empire Wiki", "tag": "Wiki and build planner for the Roblox game Pixel Empire",
        "search": "Search nodes, skills, races, maps…", "tree": "Passive Tree", "sim": "Build Simulator", "db": "Database", "world": "World",
        "classes": "Classes", "asc": "Ascendancy", "races": "Races", "skills": "Skills", "stats": "Stats & Formulas",
        "maps": "Maps & Monsters", "items": "Items & Shops", "quests": "Quests", "ach": "Achievements", "cards": "Hunt Cards",
        "home": "Home", "about": "About", "new_h": "What's new", "all_h": "Every section",
        "news": [("guide", "Daily quests and big-EXP bounties, pets and eggs, the Status Reset scroll, deadly bosses in Varn Necropolis and Abyssal Rift"), ("tree", "Passive tree re-laid from in-game captures: positions, rings and links"), ("guide", "Winter update, the hourly ~3% unsecured-gold drain, Fallen Outskirts routes and bosses, Town Portal and the fountain's Warp back"),
                 ("bestiary", "New boss notes: Morwen the Banshee Queen (Lv54), Kragg the Magma Behemoth (Lv42), Nocturne Owl and the Fallen Outskirts bosses"), ("shops", "NPC shops with in-game verified prices, plus materials"), ("classes", "Verified class skills and Thai names"),
                 ("stats", "Game-style stat tooltips"), ("bestiary", "Bestiary and world map"), ("questdb", "Quest database"),
                 ("runes", "All runes"), ("guide", "Beginner game guide"), ("asctree", "Ascendancy tree"), ("levels", "EXP curve refit to captured data")],
        "hero_t": "The complete Pixel Empire companion",
        "hero_p": "Plan your passive tree exactly as it looks in game, look up classes, races, skills and maps, and simulate your stats. Every number is read from the live game.",
        "open_tree": "Open the Passive Tree", "browse": "Browse the database", "coverage": "How complete this wiki is",
        "updated": "Updated", "beta": "BETA", "mp": "MP", "cd": "CD", "lv": "Lv", "requires": "Requirements",
        "change_at": "Change at", "passive": "Passive", "race_skill": "Race skill", "odds": "Roll odds",
        "all": "All", "showing": "Showing", "of": "of", "reward": "Reward", "monsters": "Monsters",
        "points": "Points used", "share": "Copy link", "reset": "Reset", "fit": "Fit", "undo": "Undo", "redo": "Redo",
        "totals": "Totals", "effects": "Special effects", "none": "Nothing allocated yet. Tap any node and the shortest path to it is planned for you.",
        "data_note": "Data is read straight from the game. Spot a mistake? Report it on GitHub.",
        "tiles": [("tree", "art-siege", "Passive Tree Planner", "The tree laid out like the game, with real in-game icons. Share any build as a link."),
                  ("classes", "art-duel", "17 classes & skills", "From Novice to 12 ascendancies, with MP and cooldown for every skill."),
                  ("races", "art-lanterns", "18 races", "Bonuses, passives and race skills by rarity."),
                  ("maps", "art-glider", "30 maps & the Tower", "Level ranges, monster counts and codex rewards."),
                  ("items", "art-train", "Royal Market & items", "Robux and diamond prices, consumables and stones."), ("sim", "art-duel", "Build simulator", "Race, attributes and passive tree combined with the real game formulas.")],
    },
}
NEWS_DATE = "2026-11-30"
NAV_DB = [("classes", "character"), ("asc", "passive-tree"), ("races", "race"), ("skills", "inventory"), ("stats", "character")]
NAV_WORLD = [("maps", "world-map"), ("cards", "codex"), ("items", "inventory"), ("quests", "quests"), ("ach", "achievements")]
PATH = {"home": "", "tree": "tree/", "sim": "sim/", "classes": "classes/", "asc": "ascendancy/", "races": "races/",
        "skills": "skills/", "stats": "stats/", "maps": "maps/", "items": "items/", "quests": "quests/", "ach": "achievements/",
        "cards": "hunt-cards/", "about": "about/"}
ICON = {"tree": "passive-tree", "sim": "party", "classes": "character", "asc": "passive-tree", "races": "race", "skills": "inventory",
        "stats": "character", "maps": "world-map", "items": "inventory", "quests": "quests", "ach": "achievements", "cards": "codex",
        "about": "codex", "home": "passive-tree"}
DESC_SUB = {
    "th": {"classes": "Novice + 4 อาชีพหลัก + 12 Ascendancy", "asc": "12 สาย × 12 โหนด", "races": "18 เผ่า 6 ระดับความหายาก", "skills": "สกิลอาชีพและสกิลเผ่า",
           "stats": "แอตทริบิวต์และสูตรคำนวณ", "maps": "30 แมพ + Tower + Raid", "cards": "การ์ดรูนระหว่างล่า", "items": "Royal Market และของใช้", "quests": "เควสต์หลัก", "ach": "60 ความสำเร็จ"},
    "en": {"classes": "Novice, 4 base classes, 12 ascendancies", "asc": "12 paths × 12 nodes", "races": "18 races in 6 rarities", "skills": "Class and race skills",
           "stats": "Attributes and formulas", "maps": "30 maps, the Tower and the Raid", "cards": "Rune cards offered while hunting", "items": "Royal Market and consumables", "quests": "Main story quests", "ach": "60 achievements"},
}


def url(lang, key, extra=""):
    return f"{BASE}/{lang}/{PATH[key]}{extra}"


def rel(depth):
    return "../" * depth


def icon(name, depth, size=32, alt=""):
    return f'<img class="pix" src="{rel(depth)}assets/ui/hud/{name}.png" width="{size}" height="{size}" alt="{e(alt)}" loading="lazy">'


# Thai meta descriptions for section pages whose generator passes an English string (avoids duplicate TH/EN descriptions).
DESC_TH = {
    "asc": "โหนด Ascendancy ของ Pixel Empire ครบทั้ง 12 สาย: Paladin, Berserker, Warlord, Marksman, Beastmaster, Shadowstalker, Elementalist, Chronomancer, Spellblade, Saint, Necromancer, Warlock",
    "skills": "สกิลอาชีพและสกิลเผ่าทั้งหมดของ Pixel Empire พร้อมค่า MP คูลดาวน์ และคำอธิบาย",
    "maps": "แผนที่ทั้งหมดของ Pixel Empire พร้อมช่วงเลเวล จำนวนมอนสเตอร์ และรางวัล Codex ตั้งแต่ Whisperwood ถึง Tower of Trials",
    "items": "ราคาสินค้า Royal Market ของ Pixel Empire (Robux และเพชร) แพ็กเพชร และของใช้ทั้งหมด",
    "quests": "เควสต์หลักของ Pixel Empire: เป้าหมาย NPC และรางวัล",
    "ach": "ความสำเร็จทั้ง 60 รายการของ Pixel Empire พร้อมเงื่อนไขและรางวัลทอง/เพชร และเช็กลิสต์เก็บความคืบหน้า",
    "cards": "การ์ดล่า (การ์ดรูน) ของ Pixel Empire ที่สุ่มให้เลือกระหว่างล่ามอน พร้อมเอฟเฟกต์ตามระดับความหายาก",
    "stats": "เอฟเฟกต์ของแอตทริบิวต์ (STR, DEX, INT, FAI, VIT) และสูตรคำนวณสเตตัสที่ตรวจสอบแล้วของ Pixel Empire",
    "sim": "จำลอง Build ของ Pixel Empire: รวมเผ่า แต้มสเตตัส และ Passive Tree เป็นแผ่นสเตตัสเดียว",
}


def layout(lang, key, title, desc, body, depth, sub="", crumbs=None, jsonld=None, page_cls="", scripts=(), img=None, head_extra=""):
    t = T[lang]
    if lang == "th" and not sub and key in DESC_TH and desc.isascii():
        desc = DESC_TH[key]
    other = "en" if lang == "th" else "th"
    path = PATH[key] + sub
    canon = f"{BASE}/{lang}/{path}"
    og = img or f"{BASE}/assets/img/og.jpg"
    full_title = f"{title} | {t['site']}" if key != "home" else f"{t['site']} — {t['tag']}"
    navdd = lambda items: "".join(
        f'<a href="{rel(depth)}{lang}/{PATH[k]}">{icon(ic, depth, 32)}<span>{e(t[k])}<small>{e(DESC_SUB[lang][k])}</small></span></a>' for k, ic in items)
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": t["site"], "url": f"{BASE}/{lang}/",
           "inLanguage": lang, "potentialAction": {"@type": "SearchAction", "target": f"{BASE}/{lang}/?q={{q}}", "query-input": "required name=q"}}]
    if crumbs:
        ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]})
    if jsonld:
        ld += jsonld
    crumb_html = ""
    if crumbs:
        parts = []
        for i, (n, u) in enumerate(crumbs):
            parts.append(f'<a href="{u.replace(BASE + "/", rel(depth))}">{e(n)}</a>' if i < len(crumbs) - 1 else f"<span>{e(n)}</span>")
        crumb_html = '<nav class="crumbs" aria-label="Breadcrumb">' + '<span aria-hidden="true">/</span>'.join(parts) + "</nav>"
    body = body.replace("{{CRUMBS}}", crumb_html)
    cur = lambda k: ' aria-current="page"' if k == key else ""
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="{lang}" href="{canon}">
<link rel="alternate" hreflang="{other}" href="{BASE}/{other}/{path}">
<link rel="alternate" hreflang="x-default" href="{BASE}/en/{path}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{e(t['site'])}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{og}"><meta property="og:locale" content="{'th_TH' if lang == 'th' else 'en_US'}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{og}">
<meta name="theme-color" content="#120d22">
<link rel="icon" href="{rel(depth)}assets/img/favicon-48.png" sizes="48x48"><link rel="apple-touch-icon" href="{rel(depth)}assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Kanit:wght@500;700&family=Montserrat:wght@500;700;800&family=Pixelify+Sans:wght@600;700&display=swap">
<link rel="stylesheet" href="{rel(depth)}assets/css/site.css?v={VER}">
{head_extra}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body class="{page_cls}" data-lang="{lang}" data-root="{rel(depth)}">
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
  <a class="logo" href="{rel(depth)}{lang}/"><img src="{rel(depth)}assets/img/game-icon.webp" width="40" height="40" alt=""><span>Pixel Empire<small>{'วิกิ' if lang == 'th' else 'Wiki'}</small></span></a>
  <nav class="nav" aria-label="Main">
    <a href="{rel(depth)}{lang}/tree/"{cur('tree')}>{icon('passive-tree', depth, 26)}{e(t['tree'])}</a>
    <div class="dd"><button type="button" aria-haspopup="true">{icon('character', depth, 26)}{e(t['db'])} ▾</button><div class="dd-menu win">{navdd(NAV_DB)}</div></div>
    <div class="dd"><button type="button" aria-haspopup="true">{icon('world-map', depth, 26)}{e(t['world'])} ▾</button><div class="dd-menu win">{navdd(NAV_WORLD)}</div></div>
    <a href="{rel(depth)}{lang}/sim/"{cur('sim')}>{icon('party', depth, 26)}{e(t['sim'])}</a>
  </nav>
  <div class="top-right">
    <button class="search-btn" type="button" data-open-search aria-label="{e(t['search'])}">🔍<span>{e(t['search'])}</span><kbd>Ctrl K</kbd></button>
    <span class="badge">{t['beta']}</span>
    <nav class="lang" aria-label="Language"><a href="{rel(depth)}th/{path}" hreflang="th"{' aria-current="true"' if lang == 'th' else ''}>TH</a><a href="{rel(depth)}en/{path}" hreflang="en"{' aria-current="true"' if lang == 'en' else ''}>EN</a></nav>
  </div>
</div></header>
<main id="main">{body}</main>
<footer class="foot"><div class="wrap">
  <div><h4>{e(t['site'])}</h4><p>{e(t['data_note'])}</p><p>Fan project · not affiliated with 3014Dev or Roblox.</p></div>
  <div><h4>{e(t['db'])}</h4><ul>{''.join(f'<li><a href="{rel(depth)}{lang}/{PATH[k]}">{e(t[k])}</a></li>' for k, _ in NAV_DB)}</ul></div>
  <div><h4>{e(t['world'])}</h4><ul>{''.join(f'<li><a href="{rel(depth)}{lang}/{PATH[k]}">{e(t[k])}</a></li>' for k, _ in NAV_WORLD)}<li><a href="https://github.com/needsleepz/PixelEmpire">GitHub</a></li></ul></div>
</div></footer>
<nav class="tabbar" aria-label="Quick">
  <a href="{rel(depth)}{lang}/"{cur('home')}>{icon('codex', depth, 30)}{e(t['home'])}</a>
  <a href="{rel(depth)}{lang}/tree/"{cur('tree')}>{icon('passive-tree', depth, 30)}Tree</a>
  <button type="button" data-open-search>{icon('quests', depth, 30)}{'ค้นหา' if lang == 'th' else 'Search'}</button>
  <a href="{rel(depth)}{lang}/classes/"{cur('classes')}>{icon('character', depth, 30)}{e(t['db'])}</a>
  <a href="{rel(depth)}{lang}/maps/"{cur('maps')}>{icon('world-map', depth, 30)}{e(t['world'])}</a>
</nav>
<div id="tt" class="tip-frame" hidden></div>
<div id="palette" hidden><div class="win"><input type="search" placeholder="{e(t['search'])}" aria-label="{e(t['search'])}"><ul role="listbox"></ul></div></div>
<script src="{rel(depth)}assets/js/common.js?v={VER}" defer></script>
{''.join(f'<script src="{rel(depth)}assets/js/{s}?v={VER}" defer></script>' for s in scripts)}
</body>
</html>"""


def phead(lang, key, title, sub, depth, art="art-siege", ico=None, crumbs_ph=True, extra="", img=None):
    head_ico = asset_img(img, depth, 84, title, "ico pix") if img else icon(ico or ICON[key], depth, 84).replace('<img ', '<img class="ico pix" ', 1).replace('class="pix" ', '')
    return f"""<header class="phead"><img class="bg" src="{rel(depth)}assets/img/{art}-sm.webp" alt="" width="384" height="216">
<div class="wrap">{head_ico}
<div>{'{{CRUMBS}}' if crumbs_ph else ''}<h1>{e(title)}</h1><p>{sub}</p>{extra}</div></div></header>"""


def crumbs(lang, *items):
    t = T[lang]
    return [(t["home"], f"{BASE}/{lang}/")] + list(items)


def write(lang, key, html_, sub=""):
    p = os.path.join(OUT, lang, PATH[key] + sub)
    os.makedirs(p, exist_ok=True)
    with open(os.path.join(p, "index.html"), "w", encoding="utf-8") as f:
        f.write(html_)
    SITEMAP.append(f"{BASE}/{lang}/{PATH[key]}{sub}")


SITEMAP = []
SEARCH = {l: [] for l in LANGS}
RAR = ["Common", "Uncommon", "Rare", "Epic", "Legendary", "Divine"]


def asset_img(path, depth, size, alt="", cls="pix"):
    if not os.path.exists(os.path.join(ROOT, path)):
        return ""
    return f'<img class="{cls}" src="{rel(depth)}{path}" width="{size}" height="{size}" alt="{e(alt)}" loading="lazy">'


# ---------------------------------------------------------------- pages
def page_home(lang):
    t = T[lang]
    tree = D["passive_tree"]
    cov = [("Passive nodes", sum(1 for n in tree["nodes"] if not n.get("unread")), max(522, len(tree["nodes"]))), ("Ascendancy nodes", sum(1 for c in D["ascendancy"]["classes"] for n in c["nodes"] if n), 144),
           ("Classes", 17, 17), ("Races", 18, 18), ("Skills", len(D["skills"]["skills"]) + 18, 67), ("Achievements", 60, 60),
           ("Hunt cards", len(D["hunt_cards"]["cards"]), 33), ("Quests", len(D["quests"]["quests"]), 110), ("Monsters", 3, 708), ("Runes", 0, 330), ("Pets", 0, 473)]
    ledger = "".join(f'<li><span>{e(n)}</span><b>{a}/{b}</b><span class="bar"><i style="width:{min(100, a * 100 // b)}%"></i></span></li>' for n, a, b in cov)
    strip = "".join(f'<a class="card" href="{k and PATH[k]}">{icon(ic, 1, 64)}<span>{e(t[k])}</span></a>'
                    for k, ic in [("tree", "passive-tree"), ("classes", "character"), ("races", "race"), ("maps", "world-map"), ("cards", "codex"),
                                  ("items", "inventory"), ("quests", "quests"), ("ach", "achievements"), ("sim", "party")])
    tiles = "".join(f'<a class="card tile{" big" if i in (0, 3) else " half" if i > 3 else ""}" href="{PATH[k]}"><img src="../assets/img/{art}{"" if i in (0, 3) else "-sm"}.webp" alt="" loading="lazy" width="768" height="432">'
                    f'<span class="t"><h3>{e(h)}</h3><p>{e(p)}</p></span></a>' for i, (k, art, h, p) in enumerate(t["tiles"]))
    news = "".join(f'<li style="display:flex;gap:10px;align-items:center;min-width:0">{icon(ICON.get(k, "codex"), 1, 28)}<span style="min-width:0;overflow-wrap:anywhere">'
                   f'<a href="{PATH[k]}"><b>{e(t[k])}</b></a> — {e(txt)}</span></li>' for k, txt in t["news"] if k in PATH)
    groups = [(t["tree"] + " & " + t["sim"], [("tree", "passive-tree"), ("sim", "party"), ("about", "codex")]), (t["db"], NAV_DB), (t["world"], NAV_WORLD)]
    directory = "".join(
        f'<h3 style="margin:18px 0 10px">{e(g)}</h3><div class="grid sm">' + "".join(
            f'<a class="card" href="{PATH[k]}" style="display:flex;align-items:center;gap:10px;padding:10px 12px;min-width:0">{icon(ic, 1, 40)}'
            f'<span style="min-width:0;overflow-wrap:anywhere"><b>{e(t[k])}</b><small style="display:block;color:var(--muted);font-size:12px">{e(DESC_SUB[lang].get(k, ""))}</small></span></a>'
            for k, ic in items if k in PATH) + "</div>" for g, items in groups)
    body = f"""<section class="hero"><img class="hero-art" src="../assets/img/art-siege.webp" alt="Pixel Empire key art: heroes defend a castle gate" width="768" height="432" fetchpriority="high">
<div class="wrap"><div class="win"><h1>{e(t['hero_t'])}</h1><p>{e(t['hero_p'])}</p>
<div class="cta"><a class="btn" href="tree/">{icon('passive-tree', 1, 26)}{e(t['open_tree'])}</a><button class="btn dark" type="button" data-open-search>🔍 {e(t['browse'])}</button></div></div>
<aside class="ledger win" aria-label="{e(t['coverage'])}"><h3>{e(t['coverage'])}</h3><ol>{ledger}</ol></aside></div></section>
<div class="wrap"><nav class="strip" aria-label="Sections">{strip}</nav>
<section class="tiles">{tiles}</section>
<section class="section" id="whats-new" aria-labelledby="wn-h"><h2 id="wn-h">{icon('quests', 1, 32)}{e(t['new_h'])} <span class="tag gold"><time datetime="{NEWS_DATE}">{NEWS_DATE}</time></span></h2>
<div class="win" style="padding:14px 16px"><ul style="list-style:none;margin:0;padding:0;display:grid;gap:8px">{news}</ul></div></section>
<section class="section" id="all-sections" aria-labelledby="as-h"><h2 id="as-h">{icon('codex', 1, 32)}{e(t['all_h'])}</h2>{directory}</section>
<section class="section" id="recent" hidden><h2>{'ดูล่าสุด' if lang == 'th' else 'Recently viewed'}</h2><div class="grid sm"></div></section></div>"""
    ld = [{"@context": "https://schema.org", "@type": "VideoGame", "name": "Pixel Empire", "gamePlatform": "Roblox", "genre": ["Action RPG", "MMO"],
           "publisher": "3014Dev", "url": "https://www.roblox.com/games/97666777883832", "image": f"{BASE}/assets/img/art-siege.webp"}]
    write(lang, "home", layout(lang, "home", t["site"], t["hero_p"], body, 1, jsonld=ld, page_cls="home"))


PIXI = {  # 8x8 pixel-art toolbar icons, drawn as inline SVG (no emoji)
    "search": [".###....", "#...#...", "#...#...", "#...#...", ".###....", "....##..", ".....##.", "......##"],
    "fit": ["###..###", "#......#", "#......#", "...##...", "...##...", "#......#", "#......#", "###..###"],
    "undo": ["..#.....", ".##.....", "######..", ".##...#.", "..#....#", ".......#", "......#.", "..####.."],
    "redo": [".....#..", ".....##.", "..######", ".#...##.", "#....#..", "#.......", ".#......", "..####.."],
    "reset": ["..###.#.", ".#...##.", "#...###.", "#.......", "#......#", "#......#", ".#....#.", "..####.."],
    "share": ["....###.", "...#...#", "....#..#", "..#.#.#.", ".#.#.#..", "#..#....", "#...#...", ".###...."],
    "plus": ["...##...", "...##...", "...##...", "########", "########", "...##...", "...##...", "...##..."],
    "minus": ["........", "........", "........", "########", "########", "........", "........", "........"],
}


def pixi(name, size=16):
    """Small inline SVG pixel icon from an 8x8 ASCII grid (one rect run per row segment)."""
    d = ""
    for y, row in enumerate(PIXI[name]):
        x = 0
        while x < len(row):
            if row[x] == "#":
                x2 = x
                while x2 < len(row) and row[x2] == "#":
                    x2 += 1
                d += f"M{x} {y}h{x2 - x}v1h-{x2 - x}z"
                x = x2
            else:
                x += 1
    return (f'<svg class="pxi" viewBox="0 0 8 8" width="{size}" height="{size}" shape-rendering="crispEdges" aria-hidden="true" focusable="false">'
            f'<path d="{d}" fill="currentColor"/></svg>')


def page_tree(lang):
    t = T[lang]
    body = f"""<h1 class="skip">{e(t['tree'])}</h1><style>.pxi{{flex:none;vertical-align:-2px;margin-right:6px}}.tool .btn{{display:inline-flex;align-items:center}}.tool .ibtn{{justify-content:center}}.tool .ibtn .pxi,.tool [data-a="redo"] .pxi{{margin:0}}.tree-search .pxi{{margin:0;color:var(--gold)}}</style><div class="tree-app" id="tree-app">
<div class="tree-stage"><canvas aria-label="Passive tree"></canvas>
  <div class="tool tl"><label class="tree-search tip-frame">{pixi('search', 18)}<input type="search" placeholder="{e(t['search'])}" aria-label="Search the tree"><output></output></label>
    <button class="btn dark" data-a="fit" type="button">{pixi('fit')}{e(t['fit'])}</button><button class="btn dark" data-a="undo" type="button" title="Ctrl+Z">{pixi('undo')}{e(t['undo'])}</button><button class="btn dark" data-a="redo" type="button" title="Ctrl+Y" aria-label="Redo">{pixi('redo')}</button>
    <button class="btn dark" data-a="reset" type="button">{pixi('reset')}{e(t['reset'])}</button><button class="btn" data-a="share" type="button">{pixi('share')}{e(t['share'])}</button></div>
  <div class="tool br"><button class="btn dark ibtn" data-a="in" type="button" aria-label="Zoom in">{pixi('plus', 18)}</button><button class="btn dark ibtn" data-a="out" type="button" aria-label="Zoom out">{pixi('minus', 18)}</button></div>
  <div class="minimap card"><canvas width="170" height="170" aria-label="Minimap"></canvas></div>
  <div class="points tip-frame">{e(t['points'])} <b data-pts>0</b><span class="muted" data-cnt></span></div>
</div>
<aside class="tree-side" aria-label="{e(t['totals'])}"><div class="grip" data-grip>{e(t['totals'])} <span data-pts2>0</span></div>
  <div class="legend"><span><i style="background:#3a3456"></i>Small</span><span><i style="background:#f4c04e"></i>Notable</span><span><i style="background:#ff9a3c"></i>Keystone</span><span><i style="background:#fff"></i>Master</span><span><i style="background:#b57bff"></i>Rune socket</span><span><i style="background:#d9534f"></i>Gate</span></div>
  <h3>{e(t['totals'])}</h3><div data-sum><p class="muted">{e(t['none'])}</p></div>
  <p class="muted" style="font-size:13px;margin-top:16px">{e(t['data_note'])}</p></aside></div>
<script id="tree-i18n" type="application/json">{json.dumps({k: t[k] for k in ['none', 'totals', 'effects', 'share']}, ensure_ascii=False)}</script>"""
    nn = len(D["passive_tree"]["nodes"])
    desc = (f"Passive Tree แบบโต้ตอบได้ของ Pixel Empire {nn} โหนด วางตำแหน่งและเส้นเชื่อมตามภาพจากเกม ไอคอนจริง หาเส้นทางอัตโนมัติ สรุปสเตตัส และแชร์ Build เป็นลิงก์"
            if lang == "th" else f"Interactive Pixel Empire passive tree: {nn} nodes laid out from in-game captures, real icons, automatic pathing, stat totals and shareable build links.")
    write(lang, "tree", layout(lang, "tree", t["tree"], desc, body, 2, crumbs=crumbs(lang, (t["tree"], url(lang, "tree"))), page_cls="treepage",
                               scripts=["tree.js"], head_extra=f'<link rel="preload" href="../../assets/tree/atlas.webp" as="image">'))


def skill_card(s, t, show_key=True, depth=3):
    lv = f'<span class="tag gold">{t["lv"]} {s["level"]}</span>' if s.get("level") else ""
    mc = f'<div class="mpcd"><span>{t["mp"]} {s["mp"]}</span><span>{t["cd"]} {s["cd"]:g}s</span></div>' if s.get("mp") is not None else ""
    return f'<article class="card skill" id="s-{slug(s["name"])}"><div class="hd">{asset_img("assets/skills/" + slug(s["name"]) + ".png", depth, 40, s["name"])}{f"<span class=key>{s["key"]}</span>" if show_key and s.get("key") else ""}<h3>{e(s["name"])}</h3>{lv}</div><p>{e(s.get("desc") or "")}</p>{mc}</article>'


STATC = {"STR": "var(--str)", "DEX": "var(--dex)", "INT": "var(--int)", "FAI": "var(--fai)", "-": "var(--gold)"}


def page_classes(lang):
    t = T[lang]
    cls = D["classes"]["classes"]
    cards = "".join(f'<a class="card ent" href="{slug(c["name"])}/" data-tier="{c["tier"]}"><span class="portrait" style="--rc:{STATC[c["main_stat"]]}">{asset_img("assets/classes/" + slug(c["name"]) + ".png", 2, 56, c["name"])}</span>'
                    f'<span><h3>{e(c["name"])}</h3><span class="sub">{e(c["desc"])}</span><span class="tags"><span class="tag" style="color:{STATC[c["main_stat"]]}">{c["main_stat"]}</span>'
                    f'<span class="tag gold">{"Lv 35" if c["tier"] == 2 else "Lv 10" if c["tier"] == 1 else "Lv 1"}</span>{f"<span class=tag>{e(c[chr(98)+chr(97)+chr(115)+chr(101)])}</span>" if c.get("base") else ""}</span></span></a>' for c in cls)
    chips = f'<div class="filterbar" data-filter="tier"><button class="chip" aria-pressed="true" data-v="">{t["all"]}</button><button class="chip" aria-pressed="false" data-v="1">Lv 10</button><button class="chip" aria-pressed="false" data-v="2">Ascendancy · Lv 35</button><span class="count" data-count></span></div>'
    body = phead(lang, "classes", t["classes"], e(D["classes"]["note"]), 2, "art-duel") + f'<div class="wrap page" id="list">{chips}<div class="grid">{cards}</div></div>'
    body = body.replace('<div class="wrap page"', '<main class="page"><div class="wrap"').replace("</div></div>", "</div></div></main>", 1) if False else body
    desc = ("รายชื่ออาชีพทั้ง 17 ของ Pixel Empire พร้อมสกิล MP คูลดาวน์ และเงื่อนไขเปลี่ยนอาชีพ" if lang == "th" else
            "All 17 Pixel Empire classes with skills, MP, cooldowns and job-change requirements.")
    write(lang, "classes", layout(lang, "classes", t["classes"], desc, wrap_page(body), 2, crumbs=crumbs(lang, (t["classes"], url(lang, "classes"))),
                                  jsonld=[itemlist([(c["name"], url(lang, "classes", slug(c["name"]) + "/")) for c in cls])], scripts=["list.js"]))
    for c in cls:
        sk = "".join(skill_card(s, t) for s in c["skills"])
        req = "".join(f'<span class="tag">{e(r)}</span>' for r in c["requires"])
        asc = next((a for a in D["ascendancy"]["classes"] if a["name"] == c["name"]), None)
        asc_html = ""
        if asc:
            asc_html = f'<section class="section"><h2>{t["asc"]}</h2><div class="grid">' + "".join(
                f'<article class="card skill"><h3>{e(n["name"])}</h3>{f"<p>{e(n["summary"])}</p>" if n["summary"] else ""}{"".join(f"<div class=stat>{e(s)}</div>" for s in n["stats"])}</article>'
                for n in asc["nodes"] if n) + "</div></section>"
        children = [x for x in cls if x.get("base") == c["name"]]
        ch_html = (f'<section class="section"><h2>{"สาย Ascendancy" if lang == "th" else "Ascendancy paths"}</h2><div class="grid">' +
                   "".join(f'<a class="card ent" href="../{slug(x["name"])}/"><span class="portrait" style="--rc:{STATC[x["main_stat"]]}">{asset_img("assets/classes/" + slug(x["name"]) + ".png", 3, 56, x["name"])}</span><span><h3>{e(x["name"])}</h3><span class="sub">{e(x["desc"])}</span></span></a>' for x in children) + "</div></section>") if children else ""
        body = phead(lang, "classes", c["name"], e(c["desc"]), 3, "art-duel", img="assets/classes/" + slug(c["name"]) + ".png",
                     extra=f'<div class="meta-row"><span class="tag" style="color:{STATC[c["main_stat"]]}">{c["main_stat"]}</span><span class="tag gold">{e(t["change_at"])}: {e(c["change_at"])}</span>{req}</div>')
        body += f'<div class="wrap page"><section class="section"><h2>{t["skills"]}</h2><div class="grid">{sk}</div></section>{ch_html}{asc_html}</div>'
        d = f'{c["name"]} — {c["desc"]} Skills: ' + ", ".join(s["name"] for s in c["skills"]) + "."
        write(lang, "classes", layout(lang, "classes", c["name"], d, wrap_page(body), 3, sub=slug(c["name"]) + "/",
                                      crumbs=crumbs(lang, (t["classes"], url(lang, "classes")), (c["name"], url(lang, "classes", slug(c["name"]) + "/")))), slug(c["name"]) + "/")
        SEARCH[lang].append([c["name"], t["classes"], f'classes/{slug(c["name"])}/', "character"])
        for s in c["skills"]:
            SEARCH[lang].append([s["name"], f'{t["skills"]} · {c["name"]}', f'classes/{slug(c["name"])}/#s-{slug(s["name"])}', "inventory"])


def wrap_page(body):
    return body.replace('<div class="wrap page"', '<div class="wrap page" role="region"', 1)


def itemlist(items):
    return {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "url": u} for i, (n, u) in enumerate(items)]}


def page_races(lang):
    t = T[lang]
    R = D["races"]
    chips = '<div class="filterbar" data-filter="rarity"><button class="chip" aria-pressed="true" data-v="">' + t["all"] + "</button>" + "".join(
        f'<button class="chip r-{r["name"].lower()}" aria-pressed="false" data-v="{r["name"]}"><span class="rar">{r["name"]}</span> {r["odds"]}</button>' for r in R["rarities"]) + '<span class="count" data-count></span></div>'
    cards = ""
    for r in R["races"]:
        rc = "r-" + r["rarity"].lower()
        cards += (f'<a class="card ent {rc}" href="{slug(r["name"])}/" data-rarity="{r["rarity"]}"><span class="portrait">{asset_img("assets/races/" + slug(r["name"]) + ".png", 2, 64, r["name"])}</span>'
                  f'<span><h3>{e(r["name"])}</h3><span class="rar" style="font-size:13px">{r["rarity"]} · Aura {r["aura"]}</span>'
                  f'<span class="tags">{"".join(f"<span class=tag>{e(b)}</span>" for b in r["bonuses"])}</span></span></a>')
        SEARCH[lang].append([r["name"], f'{t["races"]} · {r["rarity"]}', f'races/{slug(r["name"])}/', "race"])
        sk = r["skill"]
        body = phead(lang, "races", r["name"], e(r["lore"]), 3, "art-lanterns", img="assets/races/" + slug(r["name"]) + ".png",
                     extra=f'<div class="meta-row {rc}"><span class="tag rar">{r["rarity"]}</span><span class="tag">Aura {r["aura"]}</span><span class="tag">{t["odds"]}: {next(x["odds"] for x in R["rarities"] if x["name"] == r["rarity"])}</span></div>')
        body += (f'<div class="wrap page"><div class="grid"><article class="card skill"><h3>{"โบนัส" if lang == "th" else "Bonuses"}</h3>{"".join(f"<div class=stat>{e(b)}</div>" for b in r["bonuses"])}</article>'
                 f'<article class="card skill"><h3>◆ {t["passive"]}: {e(r["passive"]["name"])}</h3><p>{e(r["passive"]["desc"])}</p></article>'
                 f'<article class="card skill"><div class="hd"><span class="key">G</span><h3>{t["race_skill"]}: {e(sk["name"])}</h3></div><p>{e(sk["desc"])}</p>'
                 f'{f"<div class=mpcd><span>MP {sk[chr(109)+chr(112)]}</span><span>CD {sk[chr(99)+chr(100)]}s</span></div>" if sk.get("mp") else ""}</article></div>'
                 f'<p class="muted section">{e(R["note"])}</p></div>')
        write(lang, "races", layout(lang, "races", r["name"], f'{r["name"]} ({r["rarity"]}) — {r["lore"]} Passive: {r["passive"]["name"]}. Race skill: {sk["name"]}.', body, 3,
                                    sub=slug(r["name"]) + "/", crumbs=crumbs(lang, (t["races"], url(lang, "races")), (r["name"], url(lang, "races", slug(r["name"]) + "/")))), slug(r["name"]) + "/")
    body = phead(lang, "races", t["races"], e(R["note"]), 2, "art-lanterns") + f'<div class="wrap page" id="list">{chips}<div class="grid">{cards}</div></div>'
    desc = "ข้อมูลเผ่าทั้ง 18 ของ Pixel Empire: โบนัส พาสซีฟ สกิลเผ่า และอัตราสุ่ม" if lang == "th" else "All 18 Pixel Empire races: bonuses, passives, race skills and roll odds."
    write(lang, "races", layout(lang, "races", t["races"], desc, body, 2, crumbs=crumbs(lang, (t["races"], url(lang, "races"))),
                                jsonld=[itemlist([(r["name"], url(lang, "races", slug(r["name"]) + "/")) for r in R["races"]])], scripts=["list.js"]))


def page_asc(lang):
    t = T[lang]
    A = D["ascendancy"]
    secs = ""
    for c in A["classes"]:
        nodes = "".join(f'<article class="card skill"><h3>{e(n["name"])}</h3>{f"<p>{e(n["summary"])}</p>" if n["summary"] else ""}{"".join(f"<div class=stat>{e(s)}</div>" for s in n["stats"])}</article>' for n in c["nodes"] if n)
        secs += f'<section class="section" id="{slug(c["name"])}" data-base="{c["base"]}"><h2><a href="../classes/{slug(c["name"])}/">{e(c["name"])}</a> <span class="tag">{c["base"]}</span></h2><p class="muted">{e(c["desc"])}</p><div class="grid">{nodes}</div></section>'
        for n in c["nodes"]:
            if n:
                SEARCH[lang].append([n["name"], f'{t["asc"]} · {c["name"]}', f'ascendancy/#{slug(c["name"])}', "passive-tree"])
    chips = '<div class="filterbar" data-filter="base" data-target="section"><button class="chip" aria-pressed="true" data-v="">' + t["all"] + "</button>" + "".join(
        f'<button class="chip" aria-pressed="false" data-v="{b}">{b}</button>' for b in ["Warrior", "Ranger", "Mage", "Acolyte"]) + "</div>"
    sub = f'{e(A["rules"]["unlock"])}. {e(A["rules"]["points"])}. {"แต่ละโหนดใช้ 2 แต้ม" if lang == "th" else "Each node costs 2 points"}.'
    body = phead(lang, "asc", t["asc"], sub, 2, "art-duel") + f'<div class="wrap page" id="list">{chips}{secs}</div>'
    write(lang, "asc", layout(lang, "asc", t["asc"], "Pixel Empire ascendancy nodes for all 12 ascendancies: Paladin, Berserker, Warlord, Marksman, Beastmaster, Shadowstalker, Elementalist, Chronomancer, Spellblade, Saint, Necromancer, Warlock.",
                              body, 2, crumbs=crumbs(lang, (t["asc"], url(lang, "asc"))), scripts=["list.js"]))


def page_skills(lang):
    t = T[lang]
    rows = []
    for c in D["classes"]["classes"]:
        for s in c["skills"]:
            rows.append((s, c["name"]))
    seen = set()
    cards = ""
    for s, cn in rows:
        if s["name"] in seen:
            continue
        seen.add(s["name"])
        users = [c["name"] for c in D["classes"]["classes"] if any(x["name"] == s["name"] for x in c["skills"])]
        cards += f'<div data-text="{e((s["name"] + " " + " ".join(users)).lower())}">{skill_card(s, t, depth=2)[:-10]}<div class="tags">{"".join(f"<a class=tag href=../classes/{slug(u)}/>{e(u)}</a>" for u in users)}</div></article></div>'
    race_cards = "".join(f'<div data-text="{e(r["skill"]["name"].lower())}">' + skill_card({"name": r["skill"]["name"], "key": "G", "desc": r["skill"]["desc"], "mp": r["skill"].get("mp"), "cd": r["skill"].get("cd") or 0}, t, depth=2)[:-10]
                         + f'<div class="tags"><a class="tag" href="../races/{slug(r["name"])}/">{e(r["name"])}</a></div></article></div>' for r in D["races"]["races"])
    body = phead(lang, "skills", t["skills"], "37 class skills and 18 race skills.", 2, "art-duel") + \
        f'<div class="wrap page" id="list"><div class="filterbar"><input type="search" data-q placeholder="{e(t["search"])}"><span class="count" data-count></span></div>' \
        f'<section class="section"><h2>{t["classes"]}</h2><div class="grid">{cards}</div></section><section class="section"><h2>{t["races"]}</h2><div class="grid">{race_cards}</div></section></div>'
    write(lang, "skills", layout(lang, "skills", t["skills"], "Every Pixel Empire class skill and race skill with MP cost, cooldown and description.", body, 2,
                                 crumbs=crumbs(lang, (t["skills"], url(lang, "skills"))), scripts=["list.js"]))


def table(headers, rows, attrs=""):
    return f'<div class="tbl card"><table data-sortable {attrs}><thead><tr>{"".join(f"<th scope=col>{h}</th>" for h in headers)}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


def page_maps(lang):
    t = T[lang]
    M = D["maps"]
    sls = map_slugs()
    rows = [f'<tr><td>{i + 1}</td><td><b><a href="{sls[i]}/">{e(m["name"])}</a></b></td><td>{e(m["levels"])}</td><td>{m["monsters"]}</td><td>💎 {m["reward"]}</td><td>{"Field" if m["kind"] == "field" else "Special"}</td></tr>' for i, m in enumerate(M["maps"])]
    for m, sl in zip(M["maps"], map_slugs()):
        SEARCH[lang].append([m["name"], f'{t["maps"]} · Lv {m["levels"]}', f"maps/{sl}/", "world-map"])
    body = phead(lang, "maps", t["maps"], e(M["note"]), 2, "art-glider") + '<div class="wrap page">' + table(["#", "Map", t["lv"], t["monsters"], t["reward"], "Type"], rows) + "</div>"
    write(lang, "maps", layout(lang, "maps", t["maps"], "All Pixel Empire maps with level ranges, monster counts and codex rewards, from Whisperwood to the Tower of Trials.", body, 2,
                               crumbs=crumbs(lang, (t["maps"], url(lang, "maps"))), scripts=["list.js"]))


def page_items(lang):
    t = T[lang]
    I = D["items"]
    rm = I["royal_market"]
    rows = [f'<tr><td><span class="tag">{e(p["type"])}</span></td><td><b>{e(p["name"])}</b>{f"<div class=muted>{e(p[chr(113)+chr(116)+chr(121)])}</div>" if p.get("qty") else ""}</td><td>{e(p["effect"])}</td>'
            f'<td>{f"💎 {p[chr(100)+chr(105)+chr(97)+chr(109)+chr(111)+chr(110)+chr(100)+chr(115)]}<br>" if p.get("diamonds") else ""}R$ {p["robux"]}</td></tr>' for p in rm["products"]]
    packs = "".join(f'<div class="card skill"><h3>💎 {p["diamonds"]:,}</h3><p class="muted">{e(str(p["bonus"] or ""))}</p><div class="mpcd">R$ {p["robux"]:,}</div></div>' for p in rm["diamond_packs"])
    cons = "".join(f'<article class="card skill"><div class="hd"><span class="key">{c["key"]}</span><h3>{e(c["name"])}</h3></div><p>{e(c["effect"])}</p>{"".join(f"<span class=tag>{e(x)}</span> " for x in c.get("tiers", []))}</article>' for c in I["consumables"])
    for p in rm["products"]:
        SEARCH[lang].append([p["name"], f'Royal Market · R$ {p["robux"]}', "items/", "inventory"])
    body = phead(lang, "items", t["items"], e(rm["desc"]), 2, "art-train") + '<div class="wrap page">' + \
        f'<section class="section"><h2>Royal Market</h2>{table(["Type", "Item", "Effect", "Price"], rows)}</section>' + \
        f'<section class="section"><h2>{"แพ็กเพชร" if lang == "th" else "Diamond packs"}</h2><div class="grid sm">{packs}</div></section>' + \
        f'<section class="section"><h2>{"ของใช้" if lang == "th" else "Consumables"}</h2><div class="grid">{cons}</div></section></div>'
    write(lang, "items", layout(lang, "items", t["items"], "Pixel Empire Royal Market prices (Robux and diamonds), diamond packs and consumables.", body, 2,
                                crumbs=crumbs(lang, (t["items"], url(lang, "items"))), scripts=["list.js"]))


def page_quests(lang):
    t = T[lang]
    Q = D["quests"]
    cards = "".join(f'<article class="card skill"><div class="hd"><span class="key">{q["level"]}</span><h3>{e(q["name"])}</h3><span class="tag">{e(q["tab"])}</span></div><p>{e(q["desc"])}</p>'
                    f'<p><b>{"เป้าหมาย" if lang == "th" else "Objective"}:</b> {e(q["objective"])}</p>{f"<p class=muted>NPC: {e(q[chr(103)+chr(105)+chr(118)+chr(101)+chr(114)])}</p>" if q.get("giver") else ""}'
                    f'<div class="tags">{"".join(f"<span class=tag>{e(r)}</span>" for r in q.get("rewards", []))}</div></article>' for q in Q["quests"])
    for q in Q["quests"]:
        SEARCH[lang].append([q["name"], f'{t["quests"]} · Lv {q["level"]}', "quests/", "quests"])
    body = phead(lang, "quests", t["quests"], e(Q["note"]), 2, "art-lanterns") + f'<div class="wrap page"><div class="grid">{cards}</div></div>'
    write(lang, "quests", layout(lang, "quests", t["quests"], "Pixel Empire main story quests: objectives, NPCs and rewards.", body, 2, crumbs=crumbs(lang, (t["quests"], url(lang, "quests")))))


def page_ach(lang):
    t = T[lang]
    A = D["achievements"]["achievements"]
    cats = list(dict.fromkeys(a["category"] for a in A))
    chips = '<div class="filterbar" data-filter="cat" data-target="tr"><button class="chip" aria-pressed="true" data-v="">' + t["all"] + "</button>" + "".join(f'<button class="chip" aria-pressed="false" data-v="{c}">{c}</button>' for c in cats) + '<span class="count" data-count></span></div>'
    rows = [f'<tr data-cat="{a["category"]}" class="r-{a["rarity"].lower()}"><td><label><input type="checkbox" data-ach="{slug(a["name"])}"> <b>{e(a["name"])}</b></label></td><td class="rar">{a["rarity"]}</td><td>{e(a["requirement"])}</td><td>🪙 {a["gold"]:,} · 💎 {a["diamonds"]}</td></tr>' for a in A]
    body = phead(lang, "ach", t["ach"], e(D["achievements"]["note"]) + (" ติ๊กช่องเพื่อเก็บความคืบหน้าในเครื่องนี้" if lang == "th" else " Tick a box to track your progress on this device."), 2, "art-glider") + \
        f'<div class="wrap page" id="list">{chips}{table(["Achievement", "Rarity", "Requirement", t["reward"]], rows)}</div>'
    write(lang, "ach", layout(lang, "ach", t["ach"], "All 60 Pixel Empire achievements with requirements and gold/diamond rewards, with a progress checklist.", body, 2,
                              crumbs=crumbs(lang, (t["ach"], url(lang, "ach"))), scripts=["list.js"]))


def page_cards(lang):
    t = T[lang]
    H = D["hunt_cards"]
    cards = "".join(f'<article class="card skill"><div class="hd"><h3>{e(c["name"])}</h3><span class="tag">{e(c["type"])}</span></div>' +
                    "".join(f'<div class="r-{r.lower()}"><span class="rar">{r}</span> · <span class="stat">{e(v)}</span></div>' for r, v in c["effects"].items()) + "</article>" for c in H["cards"])
    for c in H["cards"]:
        SEARCH[lang].append([c["name"], t["cards"], "hunt-cards/", "codex"])
    body = phead(lang, "cards", t["cards"], e(H["note"]), 2, "art-siege") + f'<div class="wrap page"><div class="grid">{cards}</div></div>'
    write(lang, "cards", layout(lang, "cards", t["cards"], "Pixel Empire hunt (rune) cards offered while hunting, with effects by rarity.", body, 2, crumbs=crumbs(lang, (t["cards"], url(lang, "cards")))))


def page_stats(lang):
    t = T[lang]
    S = D["stats"]
    attrs = "".join(f'<article class="card skill"><div class="hd">{asset_img("assets/ui/attr-" + a["key"].lower() + ".png", 2, 44, a["key"])}<span class="key" style="color:var(--{a["key"].lower()})">{a["key"]}</span><h3>{e(a["name"])}</h3></div><p class="stat">{e(a["effect"])}</p></article>' for a in S["attributes"])
    rows = [f'<tr><td><b>{e(s["name"])}</b></td><td>{e(str(s["base"]))}</td><td>{e(s["note"])}</td></tr>' for s in S["stats"]]
    body = phead(lang, "stats", t["stats"], e(S["note"]), 2, "art-duel") + f'<div class="wrap page"><section class="section"><h2>Attributes</h2><div class="grid">{attrs}</div></section><section class="section"><h2>Stats</h2>{table(["Stat", "Base", "How it is calculated"], rows)}</section></div>'
    write(lang, "stats", layout(lang, "stats", t["stats"], "Pixel Empire attribute effects (STR, DEX, INT, FAI, VIT) and verified stat formulas.", body, 2, crumbs=crumbs(lang, (t["stats"], url(lang, "stats")))))


def page_sim(lang):
    t = T[lang]
    body = phead(lang, "sim", t["sim"], ("เลือกเผ่า ใส่แต้มสเตตัส และวางลิงก์ Passive Tree เพื่อดูผลรวม" if lang == "th" else "Pick a race, spend attribute points and paste a passive tree link to see the combined result."), 2, "art-train") + \
        '<div class="wrap page"><div id="sim" class="grid"></div></div>'
    write(lang, "sim", layout(lang, "sim", t["sim"], "Pixel Empire build simulator: race, attributes and passive tree combined into one stat sheet.", body, 2,
                              crumbs=crumbs(lang, (t["sim"], url(lang, "sim"))), scripts=["sim.js"]))


def page_about(lang):
    t = T[lang]
    body = phead(lang, "about", t["about"], "Open source · MIT", 2, "art-train") + f'<div class="wrap page"><div class="win" style="padding:6px"><p>{e(t["data_note"])}</p><p><a href="https://github.com/needsleepz/PixelEmpire">github.com/needsleepz/PixelEmpire</a></p></div></div>'
    write(lang, "about", layout(lang, "about", t["about"], t["tag"], body, 2, crumbs=crumbs(lang, (t["about"], url(lang, "about")))))


def search_index(lang):
    t = T[lang]
    for k in ["tree", "classes", "asc", "races", "skills", "stats", "maps", "items", "quests", "ach", "cards", "sim"]:
        SEARCH[lang].append([t[k], "", PATH[k], ICON[k]])
    for n in D["passive_tree"]["nodes"]:
        if n["kind"] not in ("small", "origin") and not n.get("unread"):
            SEARCH[lang].append([n["name"], "Passive · " + ", ".join(n["stats"][:2] or n["desc"][:1])[:60], f'tree/?focus={n["id"]}', "passive-tree"])
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    with open(os.path.join(OUT, "assets", f"search-{lang}.json"), "w", encoding="utf-8") as f:
        json.dump(SEARCH[lang], f, ensure_ascii=False, separators=(",", ":"))


def root_files():
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pixel Empire Wiki</title><meta name="description" content="{e(T['en']['tag'])}">
<link rel="canonical" href="{BASE}/en/"><link rel="alternate" hreflang="th" href="{BASE}/th/"><link rel="alternate" hreflang="en" href="{BASE}/en/"><link rel="alternate" hreflang="x-default" href="{BASE}/en/">
<meta property="og:image" content="{BASE}/assets/img/og.jpg"><link rel="icon" href="assets/img/favicon-48.png">
<script>var q=location.hash.replace(/^#\\/?/,'');var m={{tree:'tree/',races:'races/',classes:'classes/',asc:'ascendancy/',sim:'sim/',ach:'achievements/',maps:'maps/',items:'items/',quests:'quests/',stats:'stats/'}};
var l=(navigator.language||'').toLowerCase().indexOf('th')===0?'th':'en';var p=q.split('?')[0].split('/')[0];location.replace(l+'/'+(m[p]||'')+(q.indexOf('?')>-1?q.slice(q.indexOf('?')):''));</script>
<style>body{{background:#120d22;color:#efe8ff;font:16px system-ui;display:grid;place-items:center;height:100vh;margin:0}}a{{color:#ecbc4c;margin:0 10px}}</style></head>
<body><p><a href="th/">ภาษาไทย</a> · <a href="en/">English</a></p></body></html>""")
    with open(os.path.join(OUT, "404.html"), "w", encoding="utf-8") as f:
        f.write(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Not found | Pixel Empire Wiki</title>
<meta name="robots" content="noindex"><link rel="stylesheet" href="/PixelEmpire/assets/css/site.css?v={VER}"></head><body><div class="wrap" style="padding:15vh 0">
<div class="win" style="padding:8px;max-width:560px"><h1>404</h1><p>This page doesn't exist. It may have moved when the wiki got its new layout.</p>
<p><a class="btn" href="/PixelEmpire/th/">หน้าแรก (ไทย)</a> <a class="btn dark" href="/PixelEmpire/en/">Home (English)</a></p></div></div></body></html>""")
    with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                "".join(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in SITEMAP) + "</urlset>\n")
    with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")


def register(key, path, hud_icon, th_label, en_label, th_sub, en_sub, nav="world"):
    """Plugins call this from register(S) to add a section (path like 'effects/')."""
    PATH[key] = path
    ICON[key] = hud_icon
    T["th"][key], T["en"][key] = th_label, en_label
    DESC_SUB["th"][key], DESC_SUB["en"][key] = th_sub, en_sub
    target = NAV_DB if nav == "db" else NAV_WORLD
    if not any(k == key for k, _ in target):
        target.append((key, hud_icon))


def load_plugins():
    """Each tools/pages/<name>.py may define register(S) and build(lang, S)."""
    import importlib.util
    import sys as _sys
    mods = []
    pdir = os.path.join(ROOT, "tools", "pages")
    if not os.path.isdir(pdir):
        return mods
    for fn in sorted(os.listdir(pdir)):
        if fn.endswith(".py") and not fn.startswith("_"):
            spec = importlib.util.spec_from_file_location("pe_page_" + fn[:-3], os.path.join(pdir, fn))
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            mods.append(m)
    S = _sys.modules[__name__]
    for m in mods:
        if hasattr(m, "register"):
            m.register(S)
    return mods


if __name__ == "__main__":
    import sys as _sys
    _sys.modules.setdefault("build_site", _sys.modules[__name__])
    PLUGINS = load_plugins()
    for lang in LANGS:
        shutil.rmtree(os.path.join(OUT, lang), ignore_errors=True)
    if os.path.abspath(OUT) != os.path.abspath(ROOT):
        for d in ("assets", "data"):
            shutil.copytree(os.path.join(ROOT, d), os.path.join(OUT, d), dirs_exist_ok=True)
    for lang in LANGS:
        D = data_for(lang)
        for fn in [page_home, page_tree, page_classes, page_races, page_asc, page_skills, page_maps, page_items, page_quests, page_ach, page_cards, page_stats, page_sim, page_about]:
            fn(lang)
        for m in PLUGINS:
            if hasattr(m, "build"):
                m.build(lang, _sys.modules[__name__])
        search_index(lang)
    root_files()
    print(len(SITEMAP), "pages")
