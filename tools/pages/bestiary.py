"""World map + bestiary: clickable world-map grid (assets/img/worldmap.webp) and a searchable flat monster table.

Data: data/map_monsters.json (Thai override data/th/map_monsters.json, same schema; monster names stay in English
as shown in-game, only notes are translated and every entry is flagged "unofficial").
Roles: monster, mini (mini-boss, shown with a star), boss (yellow name in-game), world (red name = world/major boss).
"""
import json
import os

KEY = "bestiary"
IMG_W, IMG_H = 796, 1088
# tile geometry measured on worldmap.webp (px): origin, pitch, size
X0, Y0, DX, DY, TW, TH = 33, 28, 147.3, 149.6, 145, 146

L = {
    "th": {"title": "แผนที่โลก & สมุดมอนสเตอร์", "nav": "สมุดมอนสเตอร์", "sub": "แผนที่โลก มอนสเตอร์ มินิบอส และบอสของทุกแมพ",
           "desc": "แผนที่โลกของ Pixel Empire แบบคลิกได้ พร้อมรายชื่อมอนสเตอร์ มินิบอส บอส และบอสโลกของทั้ง 32 แมพ ค้นหาได้ว่ามอนตัวไหนอยู่แมพไหน เลเวลเท่าไร",
           "lead": "คลิกแมพบนแผนที่โลกเพื่อดูมอนสเตอร์ ★ มินิบอส และบอส (ชื่อสีเหลือง = บอส, สีแดง = บอสโลก/บอสใหญ่) ข้อมูลอ่านจาก tooltip ของแผนที่โลกในเกม",
           "worldmap": "แผนที่โลก", "pick": "เลือกแมพบนแผนที่", "monsters": "มอนสเตอร์", "mini": "มินิบอส", "boss": "บอส", "world": "บอสโลก",
           "monster": "มอนสเตอร์", "more": "+{n} ตัวที่ tooltip ไม่ได้แสดง", "none": "ยังไม่มีข้อมูลมอนสเตอร์ของแมพนี้ (tooltip ไม่แสดงหรือยังเก็บไม่ได้)",
           "town": "เมือง", "mappage": "หน้ารายละเอียดแมพ", "table": "รายชื่อมอนสเตอร์ทั้งหมด", "find": "ค้นหามอนสเตอร์หรือแมพ…",
           "name": "ชื่อ", "map": "แมพ", "lv": "เลเวลแมพ", "role": "ประเภท", "all": "ทั้งหมด",
           "foot": "ชื่อมอนสเตอร์คงไว้เป็นภาษาอังกฤษตามในเกม คำแปลส่วนอื่นเป็นฉบับไม่เป็นทางการ บางแมพมีมอนสเตอร์มากกว่าที่ tooltip แสดง"},
    "en": {"title": "World Map & Bestiary", "nav": "Bestiary", "sub": "World map, monsters, mini-bosses and bosses of every map",
           "desc": "Interactive Pixel Empire world map with the monsters, mini-bosses, bosses and world bosses of all 32 maps. Search which map a monster lives in and its level range.",
           "lead": "Click a map on the world map to see its monsters, ★ mini-bosses and bosses (yellow name = boss, red name = world/major boss). Read from the in-game world-map tooltips.",
           "worldmap": "World map", "pick": "Pick a map on the world map", "monsters": "Monsters", "mini": "Mini-boss", "boss": "Boss", "world": "World boss",
           "monster": "Monster", "more": "+{n} more not shown in the tooltip", "none": "No monster list yet for this map (the tooltip does not show one or it was not captured).",
           "town": "Town", "mappage": "Map details", "table": "All monsters", "find": "Search monsters or maps…",
           "name": "Name", "map": "Map", "lv": "Map Lv", "role": "Role", "all": "All",
           "foot": "Some maps have more monsters than the tooltip lists; those are counted but not named yet."},
}
ROLEC = {"monster": "var(--blue)", "mini": "var(--lilac)", "boss": "var(--gold)", "world": "var(--red)"}


def load(S, lang):
    for p in ([os.path.join(S.ROOT, "data", "th", "map_monsters.json")] if lang == "th" else []) + [os.path.join(S.ROOT, "data", "map_monsters.json")]:
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return json.load(f)
    return []


def roster(m):
    """[(name, role)] for one map entry."""
    out = [(n, "monster") for n in m.get("monsters", [])]
    out += [(n, "mini") for n in m.get("mini_bosses", [])]
    out += [(b["name"], "world" if b.get("color") == "red" else "boss") for b in m.get("bosses", [])]
    return out


def lvtxt(m):
    return f'{m["lv"][0]}-{m["lv"][1]}' if m.get("lv") else "???"


def register(S):
    S.register(KEY, "bestiary/", "world-map", L["th"]["nav"], L["en"]["nav"], L["th"]["sub"], L["en"]["sub"], nav="world")


def detail(S, t, m, maps_known, depth_pre=""):
    """Card body listing one map's roster (also reused idea in skillpages)."""
    e = S.e
    r = roster(m)
    if not r:
        return f'<p class="muted">{e(t["town"]) if m["map"] == "Eldoria" else e(t["none"])}</p>'
    out = ""
    groups = [("monster", t["monsters"]), ("mini", t["mini"]), ("boss", t["boss"]), ("world", t["world"])]
    for role, lab in groups:
        names = [n for n, ro in r if ro == role]
        if not names:
            continue
        star = "★ " if role == "mini" else ""
        out += (f'<div class="bs-grp"><b>{e(lab)} <span class="muted">{len(names)}</span></b><div class="tags">' +
                "".join(f'<span class="tag bs-{role}">{star}{e(n)}</span>' for n in names))
        if role == "monster" and m.get("more_hidden"):
            out += f'<span class="tag muted">{e(t["more"].format(n=m["more_hidden"]))}</span>'
        out += "</div></div>"
    return out


def build(lang, S):
    e = S.e
    t, tl = L[lang], S.T[lang]
    M = load(S, lang)
    known = {x["name"] for x in S.D_EN["maps"]["maps"]}
    dp = S.rel(2)
    tiles, panels, rows = [], [], []
    counts = {"monster": 0, "mini": 0, "boss": 0, "world": 0}
    for m in M:
        sl = S.slug(m["map"])
        g = m["grid"]
        left = (X0 + g["col"] * DX) / IMG_W * 100
        top = (Y0 + g["row"] * DY) / IMG_H * 100
        r = roster(m)
        tiles.append(f'<a class="bs-tile" href="#m-{sl}" data-m="{sl}" style="left:{left:.2f}%;top:{top:.2f}%" '
                     f'title="{e(m["map"])} · Lv {lvtxt(m)}"><span>{e(m["map"])}</span></a>')
        link = f' <a class="btn dark" href="../maps/{sl}/">{e(t["mappage"])}</a>' if m["map"] in known else ""
        note = f'<p class="muted" style="font-size:13px">{e(m["note"])}</p>' if m.get("note") else ""
        panels.append(f'<article class="win bs-panel" id="m-{sl}" data-m="{sl}"><div class="win-title">{e(m["map"])} '
                      f'<span class="tag gold">Lv {lvtxt(m)}</span></div>{detail(S, t, m, known)}{note}<p>{link}</p></article>')
        for n, role in r:
            counts[role] += 1
            star = "★ " if role == "mini" else ""
            rows.append((m["lv"][0] if m.get("lv") else 9999,
                         f'<tr data-role="{role}" data-text="{e((n + " " + m["map"]).lower())}"><td class="bs-{role}">{star}{e(n)}</td>'
                         f'<td><a href="#m-{sl}" data-m="{sl}">{e(m["map"])}</a></td><td>{lvtxt(m)}</td>'
                         f'<td><span class="tag" style="color:{ROLEC[role]}">{e(t[role])}</span></td></tr>'))
            S.SEARCH[lang].append([n, f'{t[role]} · {m["map"]} Lv {lvtxt(m)}', f"{KEY}/#m-{sl}", "codex"])
    rows.sort(key=lambda x: x[0])
    style = """<style>
.bs-wrap{display:grid;gap:18px;grid-template-columns:minmax(0,560px) minmax(0,1fr);align-items:start}
@media(max-width:900px){.bs-wrap{grid-template-columns:1fr}}
.bs-map{position:relative;margin:0;border:3px solid #000;box-shadow:0 0 0 3px var(--gold-2);border-radius:4px;overflow:hidden;line-height:0}
.bs-map img{width:100%;height:auto;display:block;image-rendering:auto}
.bs-tile{position:absolute;width:""" + f"{TW / IMG_W * 100:.2f}%;height:{TH / IMG_H * 100:.2f}%" + """;border:2px solid transparent;border-radius:3px;line-height:1.2}
.bs-tile span{position:absolute;left:-9999px}
.bs-tile:hover,.bs-tile:focus-visible{border-color:var(--cream);background:#fff2;outline:none}
.bs-tile.on{border-color:var(--gold);box-shadow:0 0 0 2px #000,inset 0 0 0 2px #000;background:#ecbc4c22}
.bs-side{position:sticky;top:80px}
.bs-js .bs-panel{display:none}.bs-js .bs-panel.on{display:block}
.bs-panel+.bs-panel{margin-top:14px}.bs-js .bs-panel.on{margin-top:0}
.bs-grp{margin-top:10px}.bs-grp b{font:700 13px var(--ui);color:var(--cream)}.bs-grp .tags{margin-top:4px}
.bs-monster{color:var(--blue)}.tag.bs-mini,td.bs-mini{color:var(--lilac)}.tag.bs-boss,td.bs-boss{color:var(--gold)}.tag.bs-world,td.bs-world{color:var(--red)}
td.bs-monster{color:var(--text)}.bs-hint{margin:0 0 10px}
#bs-table td,#bs-table th{white-space:nowrap}
</style>"""
    chips = (f'<div class="filterbar"><input type="search" data-bq placeholder="{e(t["find"])}" aria-label="{e(t["find"])}">'
             f'<span class="count" data-bcount></span></div><div class="chips" style="margin:-6px 0 16px">'
             f'<button class="chip" aria-pressed="true" data-v="">{e(t["all"])} {sum(counts.values())}</button>' +
             "".join(f'<button class="chip" aria-pressed="false" data-v="{k}" style="--cc:{ROLEC[k]}">{"★ " if k == "mini" else ""}{e(t[k])} {counts[k]}</button>'
                     for k in counts if counts[k]) + "</div>")
    table = (f'<div class="tbl card"><table id="bs-table"><thead><tr><th scope="col">{e(t["name"])}</th><th scope="col">{e(t["map"])}</th>'
             f'<th scope="col">{e(t["lv"])}</th><th scope="col">{e(t["role"])}</th></tr></thead><tbody>{"".join(r for _, r in rows)}</tbody></table></div>')
    script = """<script>(function(){var root=document.getElementById('bs');root.classList.add('bs-js');
var ps=[].slice.call(document.querySelectorAll('.bs-panel')),ts=[].slice.call(document.querySelectorAll('.bs-tile'));
function pick(s,scroll){var p=document.getElementById('m-'+s);if(!p)return;ps.forEach(function(x){x.classList.toggle('on',x===p)});
ts.forEach(function(x){x.classList.toggle('on',x.dataset.m===s);x.setAttribute('aria-current',x.dataset.m===s?'true':'false')});
if(scroll!==false)history.replaceState(null,'','#m-'+s);if(scroll&&window.innerWidth<=900)p.scrollIntoView({behavior:'smooth',block:'start'})}
document.addEventListener('click',function(ev){var a=ev.target.closest('a[data-m]');if(!a)return;ev.preventDefault();pick(a.dataset.m,true);
if(!a.classList.contains('bs-tile'))document.getElementById('worldmap').scrollIntoView({behavior:'smooth'})});
var h=(location.hash||'').replace('#m-','');pick(document.getElementById('m-'+h)?h:'whisperwood',h?0:false);
var q=document.querySelector('[data-bq]'),cs=[].slice.call(document.querySelectorAll('#bs-list .chip')),
rs=[].slice.call(document.querySelectorAll('#bs-table tbody tr')),ct=document.querySelector('[data-bcount]'),role='';
function run(){var v=q.value.trim().toLowerCase(),n=0;cs.forEach(function(c){c.setAttribute('aria-pressed',c.dataset.v===role)});
rs.forEach(function(r){var ok=(!role||r.dataset.role===role)&&(!v||r.dataset.text.indexOf(v)>=0);r.hidden=!ok;n+=ok});ct.textContent=n+' / '+rs.length}
q.addEventListener('input',run);cs.forEach(function(c){c.addEventListener('click',function(){role=c.dataset.v;run()})});run();})();</script>"""
    img = (f'<img src="{dp}assets/img/worldmap.webp" width="{IMG_W}" height="{IMG_H}" alt="{e(t["worldmap"])} — Pixel Empire" '
           f'loading="eager" decoding="async">')
    body = (S.phead(lang, KEY, t["title"], e(t["lead"]), 2, "art-glider", ico="world-map") +
            f'<div class="wrap page" id="bs">{style}<section class="section" id="worldmap"><h2>{e(t["worldmap"])}</h2>'
            f'<div class="bs-wrap"><figure class="bs-map">{img}{"".join(tiles)}</figure>'
            f'<div class="bs-side"><p class="muted bs-hint">{e(t["pick"])}</p>{"".join(panels)}</div></div></section>'
            f'<section class="section" id="bs-list"><h2>{e(t["table"])}</h2>{chips}{table}'
            f'<p class="muted section">{e(t["foot"])}</p></section></div>{script}')
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": t["title"], "description": t["desc"],
           "url": S.url(lang, KEY), "inLanguage": lang, "isPartOf": {"@type": "VideoGame", "name": "Pixel Empire", "gamePlatform": "Roblox"}}]
    S.SEARCH[lang].append([t["title"], t["sub"], f"{KEY}/", "world-map"])
    S.write(lang, KEY, S.layout(lang, KEY, t["title"], t["desc"], body, 2, jsonld=ld,
                                crumbs=S.crumbs(lang, (t["title"], S.url(lang, KEY)))))
