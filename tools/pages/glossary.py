"""Buffs & status effects glossary: every effect keyword found in skills, races, ascendancy and passive tree text.

Effect definitions (names, descriptions, match patterns) live in data/effects.json; sources are found by
regex-matching the English game text, then shown with the page language's names.
"""
import json
import os
import re

KEY = "glossary"
L = {
    "th": {"title": "บัฟ & สถานะ", "sub": "คำศัพท์เอฟเฟกต์ บัฟ ดีบัฟ และการควบคุม",
           "desc": "อภิธานศัพท์บัฟ ดีบัฟ และสถานะผิดปกติทั้งหมดของ Pixel Empire เช่น Bleed, Burn, Stun, Barrier, Lifesteal, Crit พร้อมสกิล เผ่า และโหนดที่ให้เอฟเฟกต์นั้น",
           "skills": "สกิล", "races": "เผ่า", "asc": "Ascendancy", "tree": "Passive Tree", "small": "โหนดเล็ก", "find": "ค้นหาเอฟเฟกต์ สกิล เผ่า…",
           "sources": "แหล่งที่มา", "passive": "พาสซีฟ", "skill": "สกิลเผ่า", "bonus": "โบนัส"},
    "en": {"title": "Buffs & Effects", "sub": "Glossary of buffs, debuffs and crowd control",
           "desc": "Glossary of every Pixel Empire buff, debuff and status effect (Bleed, Burn, Stun, Barrier, Lifesteal, Crit and more) with the skills, races and passive nodes that grant it.",
           "skills": "Skills", "races": "Races", "asc": "Ascendancy", "tree": "Passive Tree", "small": "small nodes", "find": "Search effects, skills, races…",
           "sources": "sources", "passive": "Passive", "skill": "Race skill", "bonus": "Bonus"},
}
CATC = {"buff": "var(--gold)", "debuff": "var(--ember)", "cc": "var(--int)", "dot": "var(--str)", "sustain": "var(--dex)", "stat": "var(--blue)"}


def _load(S):
    with open(os.path.join(S.ROOT, "data", "effects.json"), encoding="utf-8") as f:
        return json.load(f)


def register(S):
    S.register(KEY, "glossary/", "codex", L["th"]["title"], L["en"]["title"], L["th"]["sub"], L["en"]["sub"], nav="db")


def _sources(S):
    """List of (group, label_en_index_key, english_text, href, kind) built from the English data."""
    E = S.D_EN
    out = []  # (group, ref, text, href, kind)
    seen = set()
    for ci, c in enumerate(E["classes"]["classes"]):
        for si, s in enumerate(c["skills"]):
            if s["name"] in seen:
                continue
            seen.add(s["name"])
            out.append(("skills", ("cls", ci, si), s["name"] + ". " + (s.get("desc") or ""), f'classes/{S.slug(c["name"])}/#s-{S.slug(s["name"])}', ""))
    for name, s in E["skills"]["skills"].items():
        if name not in seen:
            seen.add(name)
            out.append(("skills", ("sk", name), name + ". " + (s.get("desc") or ""), f"skills/#s-{S.slug(name)}", ""))
    for ri, r in enumerate(E["races"]["races"]):
        href = f'races/{S.slug(r["name"])}/'
        out.append(("races", ("rb", ri), " ".join(r["bonuses"]), href, "bonus"))
        out.append(("races", ("rp", ri), r["passive"]["name"] + ". " + r["passive"]["desc"], href, "passive"))
        out.append(("races", ("rs", ri), r["skill"]["name"] + ". " + r["skill"]["desc"], href, "skill"))
    for ai, a in enumerate(E["ascendancy"]["classes"]):
        for ni, n in enumerate(a["nodes"]):
            if n:
                out.append(("asc", ("an", ai, ni), " ".join([n["name"], n.get("summary") or ""] + n["stats"]), f'ascendancy/#{S.slug(a["name"])}', ""))
    for ti, n in enumerate(E["passive_tree"]["nodes"]):
        txt = " ".join([n.get("name") or ""] + n.get("stats", []) + n.get("desc", []))
        out.append(("tree", ("tn", ti), txt, f'tree/?focus={n["id"]}', n.get("kind", "small")))
    return out


def _label(S, ref, lang):
    """Display name for a source in the page language (falls back to English when Thai data lacks it)."""
    t = L[lang]
    for Dx in (S.D, S.D_EN):
        try:
            k = ref[0]
            if k == "cls":
                return Dx["classes"]["classes"][ref[1]]["skills"][ref[2]]["name"]
            if k == "sk":
                return ref[1]
            if k in ("rb", "rp", "rs"):
                r = Dx["races"]["races"][ref[1]]
                return {"rb": f'{r["name"]} · {t["bonus"]}', "rp": f'{r["name"]} · {r["passive"]["name"]}', "rs": f'{r["name"]} · {r["skill"]["name"]}'}[k]
            if k == "an":
                a = Dx["ascendancy"]["classes"][ref[1]]
                return f'{a["nodes"][ref[2]]["name"]} ({a["name"]})'
            if k == "tn":
                return Dx["passive_tree"]["nodes"][ref[1]].get("name") or "?"
        except (KeyError, IndexError, TypeError):
            continue
    return "?"


def build(lang, S):
    e = S.e
    t, tl = L[lang], S.T[lang]
    G = _load(S)
    th = lang == "th"
    nm = lambda x: x.get("name_th") if th and x.get("name_th") else x["name"]
    ds = lambda x: x.get("desc_th") if th and x.get("desc_th") else x["desc"]
    cats = {c["id"]: c for c in G["categories"]}
    srcs = _sources(S)
    cards = []
    counts = {}
    for fx in G["effects"]:
        rx = [re.compile(m, re.I) for m in fx["match"]]
        hits = [s for s in srcs if any(r.search(s[2]) for r in rx)]
        if not hits:
            continue
        counts[fx["cat"]] = counts.get(fx["cat"], 0) + 1
        groups = ""
        words = [fx["name"], nm(fx)]
        for g in ("skills", "races", "asc", "tree"):
            gh = [s for s in hits if s[0] == g]
            if not gh:
                continue
            tags = []
            small = [s for s in gh if g == "tree" and s[4] == "small"]
            for s in gh:
                if s in small:
                    continue
                lab = _label(S, s[1], lang)
                words.append(lab)
                cls = "tag gold" if s[4] in ("keystone", "master") else "tag"
                tags.append(f'<a class="{cls}" href="../{s[3]}" title="{e(s[2][:160])}">{e(lab)}</a>')
            if small:
                tags.append(f'<a class="tag" href="../{small[0][3]}" title="{e(small[0][2][:160])}">+{len(small)} {e(t["small"])}</a>')
            groups += f'<div class="gl-src"><b>{e(t[g])} <span class="muted">{len(gh)}</span></b><div class="tags">{"".join(tags)}</div></div>'
        c = cats[fx["cat"]]
        cards.append(
            f'<article class="card skill gl" id="e-{fx["id"]}" data-cat="{fx["cat"]}" data-text="{e(" ".join(words).lower())}">'
            f'<div class="hd"><h3><a href="#e-{fx["id"]}" style="color:inherit">{e(nm(fx))}</a></h3>'
            f'<span class="tag" style="color:{CATC.get(fx["cat"], "var(--gold)")}">{e(nm(c))}</span><span class="tag gold">{len(hits)} {e(t["sources"])}</span></div>'
            f'<p>{e(ds(fx))}</p>{groups}</article>')
        S.SEARCH[lang].append([nm(fx), f'{t["title"]} · {nm(c)}', f'{KEY}/#e-{fx["id"]}', "codex"])
    chips = (f'<div class="filterbar" id="gl-bar"><input type="search" data-gq placeholder="{e(t["find"])}" aria-label="{e(t["find"])}">'
             f'<span class="count" data-gcount></span></div><div class="chips" style="margin:-6px 0 16px">'
             f'<button class="chip" aria-pressed="true" data-v="">{e(tl["all"])}</button>' +
             "".join(f'<button class="chip" aria-pressed="false" data-v="{c["id"]}" style="--cc:{CATC.get(c["id"])}">{e(nm(c))} {counts[c["id"]]}</button>'
                     for c in G["categories"] if counts.get(c["id"])) + "</div>")
    style = ('<style>.gl .hd{flex-wrap:wrap;gap:6px}.gl-src{margin-top:8px}.gl-src b{font:700 13px var(--ui);color:var(--cream)}'
             '.gl-src .tags{margin-top:4px}.gl:target{outline:3px solid var(--gold);outline-offset:2px}</style>')
    script = """<script>(function(){var q=document.querySelector('[data-gq]'),cs=[].slice.call(document.querySelectorAll('.chips .chip')),
it=[].slice.call(document.querySelectorAll('.gl')),ct=document.querySelector('[data-gcount]'),p=new URLSearchParams(location.search),cat=p.get('cat')||'';
q.value=p.get('q')||'';function run(){var v=q.value.trim().toLowerCase(),n=0;cs.forEach(function(c){c.setAttribute('aria-pressed',c.dataset.v===cat)});
it.forEach(function(a){var ok=(!cat||a.dataset.cat===cat)&&(!v||a.dataset.text.indexOf(v)>=0||a.textContent.toLowerCase().indexOf(v)>=0);a.hidden=!ok;n+=ok});
ct.textContent=n+' / '+it.length;var u=new URL(location);cat?u.searchParams.set('cat',cat):u.searchParams.delete('cat');v?u.searchParams.set('q',v):u.searchParams.delete('q');history.replaceState(null,'',u)}
q.addEventListener('input',run);cs.forEach(function(c){c.addEventListener('click',function(){cat=c.dataset.v;run()})});run();})();</script>"""
    note = G.get("note_th") if th and G.get("note_th") else G["note"]
    body = (S.phead(lang, KEY, t["title"], e(note), 2, "art-duel", ico="codex") +
            f'<div class="wrap page" id="list">{style}{chips}<div class="grid">{"".join(cards)}</div></div>{script}')
    S.write(lang, KEY, S.layout(lang, KEY, t["title"], t["desc"], body, 2, crumbs=S.crumbs(lang, (t["title"], S.url(lang, KEY)))))
