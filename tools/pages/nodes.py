"""Passive notables & keystones database page (/th/nodes/, /en/nodes/).

Lists every notable and keystone from data/passive_tree.json with its real in-game icon
(cut from assets/tree/atlas.webp), stats/mechanic text, stat-family chips, a kind toggle and
a text filter. Each row links to the tree planner with ?focus=<id>.
"""
import json
import os
import re

KEY = "nodes"

# (family id, EN label, TH label, regex matched against stat/desc text)
FAMILIES = [
    ("crit", "Critical", "คริติคอล", r"crit"),
    ("speed", "Speed", "ความเร็ว", r"attack speed|move speed|cd reduction|cooldown"),
    ("elem", "Elemental", "ธาตุ", r"fire|ice|lightning|elemental"),
    ("shadow", "Shadow", "เงามืด", r"shadow|curse"),
    ("holy", "Holy & healing", "ศักดิ์สิทธิ์ & ฮีล", r"holy|heal"),
    ("pet", "Pets & summons", "สัตว์เลี้ยง & ซัมมอน", r"\bpets?\b|summon|skeleton|capture"),
    ("defense", "Defense", "ป้องกัน", r"armou?r|arm or|resist|evasion|block|tenacity|barrier|immune|shield"),
    ("life", "Life & leech", "พลังชีวิต & ดูดเลือด", r"max hp|hp regen|lifesteal|leech|hp on kill|\bhp\b"),
    ("mana", "Mana", "มานา", r"\bmp\b|mana"),
    ("damage", "Damage", "ดาเมจ", r"damage"),
    ("proj", "Projectiles & area", "กระสุน & พื้นที่", r"projectile|pierce|chain|area|cleave|arc"),
    ("util", "Utility", "อื่น ๆ", r"rarity|potion|debuff|knock|stun|poison|bleed"),
]

L = {
    "en": {"label": "Notables & Keystones", "sub": "Every big passive node", "kind": "Type", "all": "All", "notable": "Notable",
           "keystone": "Keystone", "name": "Node", "fx": "Stats / mechanic", "fam": "Family", "open": "Open in tree",
           "ph": "Filter by name or stat, e.g. crit, pet, fire…", "unknown": "Not captured yet",
           "lead": "{n} notables and {k} keystones from the passive tree. Filter by stat family or type, then tap a node to jump to it in the planner.",
           "desc": "All Pixel Empire passive tree notables and keystones with stats, mechanics and stat-family filters, each linked to the tree planner."},
    "th": {"label": "โหนด Notable & Keystone", "sub": "โหนดใหญ่ทั้งหมดใน Passive Tree", "kind": "ประเภท", "all": "ทั้งหมด", "notable": "Notable",
           "keystone": "Keystone", "name": "โหนด", "fx": "สเตตัส / กลไก", "fam": "หมวด", "open": "เปิดใน Tree",
           "ph": "กรองตามชื่อหรือสเตตัส เช่น crit, pet, fire…", "unknown": "ยังไม่ได้เก็บข้อมูล",
           "lead": "Notable {n} โหนด และ Keystone {k} โหนดจาก Passive Tree กรองตามหมวดสเตตัสหรือประเภท แล้วแตะโหนดเพื่อไปดูตำแหน่งใน Tree",
           "desc": "รวมโหนด Notable และ Keystone ทั้งหมดใน Passive Tree ของ Pixel Empire พร้อมสเตตัส กลไก และตัวกรองตามหมวด ลิงก์ไปยังตัววางแผน Tree"},
}

ATLAS_W, ATLAS_CELL, ICON_PX = 1344, 56, 44


def register(S):
    S.register(KEY, "nodes/", "passive-tree", L["th"]["label"], L["en"]["label"], L["th"]["sub"], L["en"]["sub"], nav="db")


def _clean(s):
    return re.sub(r"\s+", " ", s.replace("�", "").replace("Arm or", "Armor")).strip(" :").lstrip("•·*-– ")


def families(n):
    txt = " ".join(n.get("stats", []) + n.get("desc", [])).lower()
    fam = [f for f, _, _, rx in FAMILIES if re.search(rx, txt)]
    return fam


def _sprite(nid, sprites, depth):
    m = sprites.get(str(nid))
    if not m:
        return '<span class="nd-ico"></span>'
    k = ICON_PX / ATLAS_CELL
    return (f'<span class="nd-ico" style="background-position:-{m[0] * k:.1f}px -{m[1] * k:.1f}px"></span>')


def build(lang, S):
    e, t, l = S.e, S.T[lang], L[lang]
    depth = 2
    nodes = [n for n in S.D["passive_tree"]["nodes"] if n.get("kind") in ("notable", "keystone") and not n.get("unread")]
    nodes.sort(key=lambda n: (n["kind"] != "keystone", _clean(n["name"]).lower()))
    try:
        sprites = json.load(open(os.path.join(S.ROOT, "assets", "tree", "atlas.json"), encoding="utf-8"))["sprites"]
    except OSError:
        sprites = {}
    flab = {f: (th if lang == "th" else en) for f, en, th, _ in FAMILIES}
    used = {}
    rows = []
    for n in nodes:
        fam = families(n)
        for f in fam:
            used[f] = used.get(f, 0) + 1
        name = _clean(n["name"])
        lines = [_clean(s) for s in n.get("stats", [])] + [_clean(d) for d in n.get("desc", []) if _clean(d) and not re.match(r"^must connect", d, re.I)]
        lines = [x for x in lines if x and x.lower() != "mechanic"]
        fx = "".join(f'<div class="{"stat" if i < len(n.get("stats", [])) else "desc"}">{e(x)}</div>' for i, x in enumerate(lines)) or f'<span class="muted">{e(l["unknown"])}</span>'
        kind_tag = f'<span class="tag {"ember" if n["kind"] == "keystone" else "gold"}">{e(l[n["kind"]])}</span>'
        href = f'../tree/?focus={n["id"]}'
        text = " ".join([name] + lines + [flab[f] for f in fam]).lower()
        rows.append(f'<tr data-kind="{n["kind"]}" data-fam=" {" ".join(fam)} " data-nt="{e(text)}">'
                    f'<td><a class="nd-name" href="{href}" title="{e(l["open"])}">{_sprite(n["id"], sprites, depth)}<b>{e(name)}</b></a></td>'
                    f'<td>{kind_tag}</td><td class="nd-fx">{fx}</td>'
                    f'<td>{"".join(f"<span class=tag>{e(flab[f])}</span> " for f in fam)}</td></tr>')
    chips_fam = f'<button class="chip" type="button" aria-pressed="true" data-fam="">{e(l["all"])}</button>' + "".join(
        f'<button class="chip" type="button" aria-pressed="false" data-fam="{f}">{e(flab[f])} <span class="muted">{used[f]}</span></button>'
        for f, _, _, _ in FAMILIES if used.get(f))
    chips_kind = "".join(f'<button class="chip" type="button" aria-pressed="{"true" if v == "" else "false"}" data-kind="{v}">{e(lab)}</button>'
                         for v, lab in (("", l["all"]), ("notable", l["notable"]), ("keystone", l["keystone"])))
    nk = sum(n["kind"] == "keystone" for n in nodes)
    lead = l["lead"].format(n=len(nodes) - nk, k=nk)
    root = S.rel(depth)
    css = f"""<style>
.nd-ico{{display:inline-block;flex:none;width:{ICON_PX}px;height:{ICON_PX}px;border-radius:50%;background:#0006 url({root}assets/tree/atlas.webp) no-repeat;background-size:{ATLAS_W * ICON_PX / ATLAS_CELL:.0f}px auto;image-rendering:pixelated}}
.nd-name{{display:flex;align-items:center;gap:10px;color:var(--cream);text-decoration:none;min-width:180px}}
.nd-name:hover b{{color:var(--gold);text-decoration:underline}}
tr[data-kind=keystone] .nd-ico{{box-shadow:0 0 0 2px #ff9a3c}} tr[data-kind=notable] .nd-ico{{box-shadow:0 0 0 2px var(--gold)}}
.nd-fx{{min-width:220px;font-size:14px}} .nd-fx .desc{{color:var(--muted)}}
.nd-bar{{margin-bottom:10px}} .chip[aria-pressed=true] .muted{{color:inherit;opacity:.7}} .nd-bar .lbl{{font:700 13px var(--ui);color:var(--muted);margin-right:4px}}
</style>"""
    js = """<script>
(function(){const rows=[...document.querySelectorAll('#nd-table tbody tr')],q=document.querySelector('#nd-q'),cnt=document.querySelector('#nd-count');
const p=new URLSearchParams(location.search);let fam=p.get('fam')||'',kind=p.get('kind')||'';if(q)q.value=p.get('q')||'';
function run(){const v=(q.value||'').trim().toLowerCase();let n=0;
document.querySelectorAll('[data-fam].chip').forEach(c=>c.setAttribute('aria-pressed',c.dataset.fam===fam));
document.querySelectorAll('[data-kind].chip').forEach(c=>c.setAttribute('aria-pressed',c.dataset.kind===kind));
rows.forEach(r=>{const ok=(!fam||r.dataset.fam.includes(' '+fam+' '))&&(!kind||r.dataset.kind===kind)&&(!v||r.dataset.nt.includes(v));r.hidden=!ok;n+=ok;});
cnt.textContent=n+' / '+rows.length;const u=new URL(location);[['fam',fam],['kind',kind],['q',v]].forEach(([k,x])=>x?u.searchParams.set(k,x):u.searchParams.delete(k));history.replaceState(null,'',u);}
document.addEventListener('click',ev=>{const c=ev.target.closest('.chip');if(!c)return;if('fam'in c.dataset)fam=c.dataset.fam;else if('kind'in c.dataset)kind=c.dataset.kind;else return;run();});
q.addEventListener('input',run);run();})();
</script>"""
    body = S.phead(lang, KEY, l["label"], e(lead), depth, "art-siege") + \
        f'<div class="wrap page" id="list">{css}' \
        f'<div class="filterbar"><input type="search" id="nd-q" placeholder="{e(l["ph"])}" aria-label="{e(l["ph"])}"><span class="count" id="nd-count"></span></div>' \
        f'<div class="chips nd-bar" role="group" aria-label="{e(l["kind"])}"><span class="lbl">{e(l["kind"])}</span>{chips_kind}</div>' \
        f'<div class="chips nd-bar" role="group" aria-label="{e(l["fam"])}"><span class="lbl">{e(l["fam"])}</span>{chips_fam}</div>' \
        + S.table([e(l["name"]), e(l["kind"]), e(l["fx"]), e(l["fam"])], rows, 'id="nd-table"') + js + "</div>"
    S.SEARCH[lang].append([l["label"], l["sub"], S.PATH[KEY], "passive-tree"])
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": l["label"], "numberOfItems": len(nodes),
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": _clean(n["name"]), "url": f'{S.BASE}/{lang}/tree/?focus={n["id"]}'} for i, n in enumerate(nodes)]}
    S.write(lang, KEY, S.layout(lang, KEY, l["label"], l["desc"], body, depth,
                                crumbs=S.crumbs(lang, (t["tree"], S.url(lang, "tree")), (l["label"], S.url(lang, KEY))), jsonld=[ld], scripts=["list.js"]))
