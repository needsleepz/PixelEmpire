"""Levels & EXP page: EXP curve fitted through the measured levels, base HP/MP, class-change milestones.

Data: data/levels.json (+ data/th/levels.json for the Thai page, same schema).
"""
import json
import math
import os
import re

KEY = "levels"


def register(S):
    S.register(KEY, "levels/", "character", "เลเวล & EXP", "Levels & EXP",
               "EXP ทุกเลเวล, HP/MP พื้นฐาน", "EXP per level, base HP/MP", nav="db")


def _load(S, lang):
    base = os.path.join(S.ROOT, "data")
    fp = os.path.join(base, "th", "levels.json") if lang == "th" else ""
    if not (fp and os.path.exists(fp)):
        fp = os.path.join(base, "levels.json")
    with open(fp, encoding="utf-8") as f:
        return json.load(f)


def fit(points):
    """Least-squares power fit exp = a * lv^b in log-log space (exact for two points).

    Returns (a, b, r2) where r2 is the coefficient of determination of the log-space fit.
    """
    xs = [math.log(p["level"]) for p in points]
    ys = [math.log(p["exp"]) for p in points]
    n = len(xs)
    if n == 1:
        return points[0]["exp"] / points[0]["level"] ** 2, 2.0, 1.0
    mx, my = sum(xs) / n, sum(ys) / n
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    la = my - b * mx
    ss_tot = sum((y - my) ** 2 for y in ys)
    ss_res = sum((y - (la + b * x)) ** 2 for x, y in zip(xs, ys))
    return math.exp(la), b, (1 - ss_res / ss_tot) if ss_tot else 1.0


def _chart(rows, known, L):
    w, h, pl, pb = 640, 220, 56, 26
    top = max(r["need"] for r in rows if r["need"])
    xs = lambda lv: pl + (lv - 1) / (len(rows) - 1) * (w - pl - 8)
    ys = lambda v: h - pb - v / top * (h - pb - 10)
    pts = " ".join(f"{xs(r['lv']):.1f},{ys(r['need']):.1f}" for r in rows if r["need"])
    dots = "".join(f'<circle cx="{xs(k):.1f}" cy="{ys(v):.1f}" r="5" fill="var(--gold)" stroke="#000" stroke-width="2"><title>Lv {k}: {v:,}</title></circle>' for k, v in known.items())
    grid = "".join(f'<line x1="{pl}" x2="{w - 8}" y1="{ys(top * f):.1f}" y2="{ys(top * f):.1f}" stroke="var(--panel-3)"/>'
                   f'<text x="{pl - 6}" y="{ys(top * f) + 4:.1f}" text-anchor="end">{_short(top * f)}</text>' for f in (0, .25, .5, .75, 1))
    xt = "".join(f'<text x="{xs(lv):.1f}" y="{h - 6}" text-anchor="middle">{lv}</text>' for lv in (1, 10, 25, 50, 75, 100) if lv <= len(rows))
    return (f'<svg class="lv-chart" viewBox="0 0 {w} {h}" role="img" aria-label="{L["curve"]}">{grid}{xt}'
            f'<polyline points="{pts}" fill="none" stroke="var(--lilac)" stroke-width="3" stroke-dasharray="6 4"/>{dots}</svg>')


def _short(v):
    return f"{v / 1e6:.1f}M" if v >= 1e6 else f"{v / 1e3:.0f}k" if v >= 1e3 else f"{v:.0f}"


CSS = """<style>
.lv-chart{width:100%;height:auto;font:600 11px var(--ui);fill:var(--muted)}
.lv-known td{background:#ecbc4c1f!important}
.lv-known td:first-child{box-shadow:inset 4px 0 0 var(--gold)}
.lv-est .v{color:var(--muted)}
.lv-ms td{background:#a08cd226!important}
.lv-calc{display:flex;flex-wrap:wrap;gap:12px;align-items:end}
.lv-calc label{display:grid;gap:4px;font-weight:700;color:var(--cream)}
.lv-calc input{width:90px;font:700 16px var(--ui);background:var(--panel-3);color:var(--text);border:2px solid #000;padding:6px 8px}
.lv-calc output{font-weight:800;color:var(--gold)}
.lv-formula{font:700 15px var(--ui);color:var(--cream)}
.page .card:not(.skill):not(.tbl){padding:12px 16px}
</style>"""


def build(lang, S):
    t = S.T[lang]
    e = S.e
    Ld = _load(S, lang)
    L = Ld["labels"]
    maxlv = Ld["max_level"]
    a, b, r2 = fit(Ld["exp_known"])
    known = {p["level"]: p["exp"] for p in Ld["exp_known"]}
    src = {p["level"]: p["source"] for p in Ld["exp_known"]}
    bonus = Ld["party_bonus"]
    hp, mp = Ld["base_hp"], Ld["base_mp"]

    # milestones: class change / ascendancy from levels.json, ascendancy point levels from ascendancy.json
    ms = {m["level"]: m["title"] for m in Ld["milestones"]}
    asc_rules = S.D["ascendancy"]["rules"]
    pts_lv = [int(x) for x in re.findall(r"\d+", S.D_EN["ascendancy"]["rules"]["points"].split("at", 1)[-1])]
    for lv in pts_lv:
        ms[lv] = (ms[lv] + " · " if lv in ms else "") + f'{L["asc_points"]} +2'

    rows, total = [], 0
    for lv in range(1, maxlv + 1):
        need = 0 if lv == maxlv else known.get(lv) or int(round(a * lv ** b))
        rows.append({"lv": lv, "need": need, "total": total, "known": lv in known})
        total += need

    trs = []
    for r in rows:
        lv, kn = r["lv"], r["known"]
        mark = "" if kn else L["est_mark"] + " "
        tag = f'<span class="tag gold">{L["known"]}</span>' if kn else f'<span class="tag">{L["estimated"]}</span>'
        need = f'{mark}{r["need"]:,}' if r["need"] else "—"
        party = f'{L["est_mark"]} {math.ceil(r["need"] / bonus):,}' if r["need"] else "—"
        cls = "lv-known" if kn else "lv-ms lv-est" if lv in ms else "lv-est"
        ttl = f' title="{e(src[lv])}"' if kn else ""
        trs.append(f'<tr class="{cls}" data-src="{"known" if kn else "est"}"{ttl}><td><b>{lv}</b></td><td class="v">{need}</td>'
                   f'<td class="v">{(L["est_mark"] + " ") if r["total"] else ""}{r["total"]:,}</td><td class="v">{party}</td><td>{hp["base"] + hp["per_level"] * lv}</td>'
                   f'<td>{mp["base"] + mp["per_level"] * lv}</td><td>{tag}</td><td>{e(ms.get(lv, ""))}</td></tr>')

    chips = (f'<div class="filterbar" data-filter="src" data-target="tr"><button class="chip" aria-pressed="true" data-v="">{t["all"]}</button>'
             f'<button class="chip" aria-pressed="false" data-v="known">{L["known"]}</button>'
             f'<button class="chip" aria-pressed="false" data-v="est">{L["estimated"]}</button><span class="count" data-count></span></div>')
    tbl = S.table([L["level"], L["to_next"], L["total"], f'{L["party"]} (×{bonus})', L["hp"], L["mp"], L["kind"], L["milestone"]], trs)

    known_list = "".join(f'<li><b>Lv {p["level"]} → {p["level"] + 1}</b>: {p["exp"]:,} EXP <span class="muted">({e(p["source"])})</span></li>' for p in Ld["exp_known"])
    curve = (f'<section class="section"><h2>{L["curve"]}</h2><div class="grid">'
             f'<article class="card"><p class="lv-formula">EXP(Lv → Lv+1) ≈ {a:.1f} × Lv<sup>{b:.3f}</sup></p><ul>{known_list}</ul>'
             f'<p class="muted">{e(L["fit_info"].format(n=len(known), r2=f"{r2:.4f}"))}</p>'
             f'<p class="muted">{e(Ld["exp_note"])}</p></article>'
             f'<article class="card">{_chart(rows, known, L)}</article>'
             f'<article class="card"><h3>{e(L["gain_title"])}</h3><p>{e(Ld["gain_note"])}</p></article></div></section>')

    # milestone cards; ascendancy list per base class from ascendancy.json
    by_base = {}
    for c in S.D["ascendancy"]["classes"]:
        by_base.setdefault(c["base"], []).append(c["name"])
    asc_links = "".join(f'<div class="stat"><b>{e(base)}</b>: ' + ", ".join(f'<a href="../ascendancy/#{S.slug(n)}">{e(n)}</a>' for n in names) + "</div>"
                        for base, names in by_base.items())
    base_links = ", ".join(f'<a href="../classes/{S.slug(b_)}/">{e(b_)}</a>' for b_ in by_base)
    cards = ""
    for m in Ld["milestones"]:
        extra = f'<div class="stat">{base_links}</div>' if m["level"] == 10 else asc_links + f'<div class="stat">{e(asc_rules["points"])}</div>'
        cards += (f'<article class="card skill"><div class="hd"><span class="key">Lv {m["level"]}</span><h3>{e(m["title"])}</h3></div>'
                  f'<p>{e(m["desc"])}</p><div class="tags"><a class="tag gold" href="../quests/">{e(m["quest"])}</a></div>{extra}</article>')
    milestones = f'<section class="section"><h2>{L["milestones"]}</h2><div class="grid">{cards}</div></section>'

    calc = (f'<section class="section"><h2>{L["calc"]}</h2><div class="card"><div class="lv-calc">'
            f'<label>{L["from"]}<input type="number" id="lv-a" min="1" max="{maxlv}" value="1"></label>'
            f'<label>{L["to"]}<input type="number" id="lv-b" min="1" max="{maxlv}" value="10"></label>'
            f'<div>{L["solo"]}: <output id="lv-solo"></output><br>{L["with_party"]} (×{bonus}): <output id="lv-party"></output></div></div>'
            f'<p class="muted">{e(Ld["party_note"])}</p><p class="muted">{e(Ld["base_note"])}</p></div></section>')
    js = (f'<script>(function(){{const N={json.dumps([r["need"] for r in rows])},B={bonus},K={json.dumps(sorted(known))};'
          'const a=document.getElementById("lv-a"),b=document.getElementById("lv-b"),s=document.getElementById("lv-solo"),p=document.getElementById("lv-party");'
          'function run(){let x=Math.max(1,Math.min(N.length,+a.value||1)),y=Math.max(1,Math.min(N.length,+b.value||1));if(x>y)[x,y]=[y,x];'
          'let t=0,est=false;for(let i=x;i<y;i++){t+=N[i-1];if(!K.includes(i))est=true;}const m=est?"\\u2248 ":"";'
          's.textContent=m+t.toLocaleString()+" EXP";p.textContent=m+Math.ceil(t/B).toLocaleString()+" EXP";}'
          'a.addEventListener("input",run);b.addEventListener("input",run);run();})();</script>')

    body = (S.phead(lang, KEY, Ld["title"], e(Ld["intro"]), 2, "art-duel", ico="character")
            + f'<div class="wrap page">{milestones}{curve}{calc}<section class="section" id="list"><h2>{L["table"]}</h2>{chips}{tbl}</section></div>{js}')
    S.SEARCH[lang].append([Ld["title"], Ld["intro"][:60], "levels/", "character"])
    for m in Ld["milestones"]:
        S.SEARCH[lang].append([f'Lv {m["level"]} · {m["title"]}', Ld["title"], "levels/", "character"])
    desc = ("ตาราง EXP ของ Pixel Empire Lv 1–100 พร้อม HP/MP พื้นฐาน โบนัสปาร์ตี้ ×1.38 การเปลี่ยนอาชีพที่ Lv 10 และ Ascendancy" if lang == "th" else
            "Pixel Empire EXP table for Lv 1-100 with base HP/MP, the ×1.38 party bonus, class change at Lv 10 and ascendancy at Lv 35.")
    S.write(lang, KEY, S.layout(lang, KEY, Ld["title"], desc, body, 2, crumbs=S.crumbs(lang, (Ld["title"], S.url(lang, KEY))),
                                scripts=["list.js"], head_extra=CSS))
