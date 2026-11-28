"""Entity detail pages: one page per skill (skills/<slug>/) and per map (maps/<slug>/).

Reuses the existing "skills" and "maps" sections, so it adds no nav entry (no register()).
Runs after the core pages, so it also repoints search-index entries at the new pages.
"""
import json
import os
import re

L = {
    "th": {"used_by": "อาชีพที่ใช้สกิลนี้", "races_fit": "เผ่าที่เข้ากับสกิลนี้", "more": "สกิลอื่นของอาชีพเดียวกัน",
           "key": "ปุ่ม", "mp": "MP", "cd": "คูลดาวน์", "levels": "ช่วงเลเวล", "monsters": "จำนวนมอนสเตอร์",
           "reward": "รางวัล Codex", "kind": "ประเภท", "field": "แมพปกติ", "special": "แมพพิเศษ",
           "nearby": "แมพใกล้เคียง", "classes_at": "อาชีพที่เปลี่ยนได้ในช่วงเลเวลนี้", "prev": "ก่อนหน้า", "next": "ถัดไป",
           "all_skills": "ดูสกิลทั้งหมด", "all_maps": "ดูแมพทั้งหมด", "all_races": "ดูเผ่าทั้งหมด", "main": "สเตตัสหลัก",
           "diamonds": "เพชร", "unlock_base": "เปลี่ยนเป็นอาชีพหลักได้ที่ Lv 10", "unlock_asc": "เปลี่ยนเป็น Ascendancy ได้ที่ Lv 35",
           "skill_desc": "{n} สกิลของ {c} ใน Pixel Empire: {d}", "map_desc": "{n} แมพ Lv {lv} ใน Pixel Empire: มอนสเตอร์ {m} ตัว รางวัล Codex {r} เพชร",
           "races_note": "เผ่าที่ให้โบนัสสเตตัสหลักของอาชีพนี้",
           "mob": "มอนสเตอร์ในแมพนี้", "mob_n": "มอนสเตอร์", "mob_mini": "★ มินิบอส", "mob_boss": "บอส", "mob_world": "บอสโลก",
           "mob_more": "+{n} ตัวที่ tooltip ไม่ได้แสดง", "mob_link": "ดูในแผนที่โลก & สมุดมอนสเตอร์"},
    "en": {"used_by": "Classes with this skill", "races_fit": "Races that suit this skill", "more": "Other skills of the same classes",
           "key": "Key", "mp": "MP", "cd": "Cooldown", "levels": "Level range", "monsters": "Monsters",
           "reward": "Codex reward", "kind": "Type", "field": "Field map", "special": "Special map",
           "nearby": "Nearby maps", "classes_at": "Class changes in this level range", "prev": "Previous", "next": "Next",
           "all_skills": "All skills", "all_maps": "All maps", "all_races": "All races", "main": "Main stat",
           "diamonds": "diamonds", "unlock_base": "Base classes unlock at Lv 10", "unlock_asc": "Ascendancies unlock at Lv 35",
           "skill_desc": "{n}, a {c} skill in Pixel Empire: {d}", "map_desc": "{n}, a Lv {lv} map in Pixel Empire: {m} monsters, codex reward {r} diamonds.",
           "races_note": "Races whose bonuses boost this class's main stat",
           "mob": "Monsters in this map", "mob_n": "Monsters", "mob_mini": "★ Mini-boss", "mob_boss": "Boss", "mob_world": "World boss",
           "mob_more": "+{n} more not shown in the tooltip", "mob_link": "Open in the World Map & Bestiary"},
}


def lv_range(s):
    m = re.findall(r"\d+", s or "")
    return (int(m[0]), int(m[-1])) if m else (None, None)


def ent(S, href, img, name, sub, depth):
    pic = S.asset_img(img, depth, 64, name) if img else ""
    return (f'<a class="card ent" href="{href}"><span class="portrait">{pic or "<span class=glyph>" + S.e(name[:1]) + "</span>"}</span>'
            f'<span><h3>{S.e(name)}</h3><span class="muted" style="font-size:13px">{sub}</span></span></a>')


def prevnext(S, l, items, i, depth_prefix, slugs=None):
    slugs = slugs or [S.slug(x) for x in items]
    out = []
    if i > 0:
        out.append(f'<a class="btn dark" href="{depth_prefix}{slugs[i - 1]}/" rel="prev">◀ {l["prev"]}: {S.e(items[i - 1])}</a>')
    if i < len(items) - 1:
        out.append(f'<a class="btn dark" href="{depth_prefix}{slugs[i + 1]}/" rel="next">{l["next"]}: {S.e(items[i + 1])} ▶</a>')
    return f'<div class="meta-row section">{"".join(out)}</div>'


def build_skills(lang, S):
    t, l, D = S.T[lang], L[lang], S.D
    classes = D["classes"]["classes"]
    races = D["races"]["races"]
    skills = D["skills"]["skills"]
    names = list(skills)
    for i, name in enumerate(names):
        sk = skills[name]
        sl = S.slug(name)
        users = [c for c in classes if any(x["name"] == name for x in c["skills"])]
        cs = next((x for c in users for x in c["skills"] if x["name"] == name), {})
        key = cs.get("key")
        first = users[0]["name"] if users else ""
        stats = sorted({c.get("main_stat") for c in users if c.get("main_stat") not in (None, "-")})
        img = "assets/skills/" + sl + ".png"
        meta = "".join([
            f'<span class="tag">{l["key"]} {S.e(key)}</span>' if key else "",
            f'<span class="tag">{l["mp"]} {sk["mp"]}</span>' if sk.get("mp") is not None else "",
            f'<span class="tag">{l["cd"]} {sk["cd"]:g}s</span>' if sk.get("cd") is not None else "",
            f'<span class="tag gold">{t["lv"]} {cs["level"]}</span>' if cs.get("level") else "",
            "".join(f'<span class="tag">{l["main"]} {s}</span>' for s in stats)])
        body = S.phead(lang, "skills", name, S.e(sk.get("desc") or ""), 3, "art-duel", img=img if S.asset_img(img, 3, 84) else None,
                       extra=f'<div class="meta-row">{meta}</div>')
        body += '<div class="wrap page">'
        if users:
            body += f'<section class="section"><h2>{l["used_by"]}</h2><div class="grid sm">' + "".join(
                ent(S, f'../../classes/{S.slug(c["name"])}/', "assets/classes/" + S.slug(c["name"]) + ".png", c["name"],
                    S.e(" · ".join(x for x in [c.get("base") or "", c.get("main_stat") if c.get("main_stat") != "-" else ""] if x)), 3)
                for c in users) + "</div></section>"
        others = []
        for c in users:
            for x in c["skills"]:
                if x["name"] != name and x["name"] not in others and x["name"] in skills:
                    others.append(x["name"])
        if others:
            body += f'<section class="section"><h2>{l["more"]}</h2><div class="tags">' + "".join(
                f'<a class="tag" href="../{S.slug(o)}/">{S.e(o)}</a>' for o in others) + "</div></section>"
        fit = [r for r in races if any(re.search(r"\b" + s + r"\b", b) for s in stats for b in r["bonuses"])]
        if fit:
            body += f'<section class="section"><h2>{l["races_fit"]}</h2><p class="muted">{l["races_note"]}</p><div class="grid sm">' + "".join(
                ent(S, f'../../races/{S.slug(r["name"])}/', "assets/races/" + S.slug(r["name"]) + ".png", r["name"],
                    S.e(r["rarity"] + " · " + ", ".join(r["bonuses"][:2])), 3) for r in fit) + "</div></section>"
        body += prevnext(S, l, names, i, "../")
        body += f'<p class="section"><a class="btn" href="../">{l["all_skills"]}</a></p><p class="muted section">{S.e(D["skills"].get("note", ""))}</p></div>'
        u = S.url(lang, "skills", sl + "/")
        desc = l["skill_desc"].format(n=name, c=", ".join(c["name"] for c in users) or "Pixel Empire", d=sk.get("desc") or "")
        og = f"{S.BASE}/{img}" if S.asset_img(img, 0, 1) else None
        ld = [{"@context": "https://schema.org", "@type": "Thing", "name": name, "description": sk.get("desc") or "", "url": u,
               "inLanguage": lang, **({"image": og} if og else {}),
               "isPartOf": {"@type": "VideoGame", "name": "Pixel Empire", "gamePlatform": "Roblox"}}]
        S.write(lang, "skills", S.layout(lang, "skills", name, desc[:300], body, 3, sub=sl + "/", img=og, jsonld=ld,
                                         crumbs=S.crumbs(lang, (t["skills"], S.url(lang, "skills")), (name, u))), sl + "/")
    # repoint class-skill search entries at the new pages
    for row in S.SEARCH[lang]:
        if row[0] in skills and row[2].startswith("classes/") and "#s-" in row[2]:
            row[2] = f"skills/{S.slug(row[0])}/"


def map_monsters(S, lang):
    """{map name: entry} from data/map_monsters.json (Thai override data/th/map_monsters.json)."""
    for p in ([os.path.join(S.ROOT, "data", "th", "map_monsters.json")] if lang == "th" else []) + [os.path.join(S.ROOT, "data", "map_monsters.json")]:
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return {S.slug(S.mm_en_name(x)): x for x in json.load(f)}
    return {}


def monster_section(S, l, mm, sl):
    if not mm or not (mm.get("monsters") or mm.get("mini_bosses") or mm.get("bosses")):
        return ""
    groups = [(l["mob_n"], "var(--text)", mm.get("monsters", []), ""), (l["mob_mini"], "var(--lilac)", mm.get("mini_bosses", []), "★ "),
              (l["mob_boss"], "var(--gold)", [b["name"] for b in mm.get("bosses", []) if b.get("color") != "red"], ""),
              (l["mob_world"], "var(--red)", [b["name"] for b in mm.get("bosses", []) if b.get("color") == "red"], "")]
    out = f'<section class="section" id="monsters"><h2>{l["mob"]}</h2><div class="card">'
    for lab, col, names, star in groups:
        if not names:
            continue
        out += (f'<div style="margin:6px 0"><b style="font:700 13px var(--ui);color:var(--cream)">{lab} <span class="muted">{len(names)}</span></b>'
                f'<div class="tags" style="margin-top:4px">' + "".join(f'<span class="tag" style="color:{col}">{star}{S.e(n)}</span>' for n in names))
        if star == "" and names is mm.get("monsters") and mm.get("more_hidden"):
            out += f'<span class="tag muted">{l["mob_more"].format(n=mm["more_hidden"])}</span>'
        out += "</div></div>"
    out += f'</div><p style="margin-top:10px"><a class="btn dark" href="../../bestiary/#m-{sl}">{l["mob_link"]}</a></p></section>'
    return out


def build_maps(lang, S):
    t, l, D = S.T[lang], L[lang], S.D
    M = D["maps"]["maps"]
    classes = D["classes"]["classes"]
    names = [m["name"] for m in M]
    slugs = S.map_slugs()
    MM = map_monsters(S, lang)
    for i, m in enumerate(M):
        sl = slugs[i]
        lo, hi = lv_range(m["levels"])
        meta = (f'<span class="tag gold">{l["levels"]} {S.e(m["levels"])}</span><span class="tag">{l["monsters"]} {m["monsters"]}</span>'
                f'<span class="tag">💎 {m["reward"]}</span><span class="tag">{l[m["kind"]] if m["kind"] in l else S.e(m["kind"])}</span>')
        desc = l["map_desc"].format(n=m["name"], lv=m["levels"], m=m["monsters"], r=m["reward"])
        body = S.phead(lang, "maps", m["name"], S.e(desc), 3, "art-glider", extra=f'<div class="meta-row">{meta}</div>')
        body += '<div class="wrap page">'
        rows = [f'<tr><th scope="row">{l["levels"]}</th><td>{S.e(m["levels"])}</td></tr>',
                f'<tr><th scope="row">{l["monsters"]}</th><td>{m["monsters"]}</td></tr>',
                f'<tr><th scope="row">{l["reward"]}</th><td>💎 {m["reward"]} {l["diamonds"]}</td></tr>',
                f'<tr><th scope="row">{l["kind"]}</th><td>{l.get(m["kind"], S.e(m["kind"]))}</td></tr>']
        body += f'<div class="tbl card"><table><tbody>{"".join(rows)}</tbody></table></div>'
        body += monster_section(S, l, MM.get(sl), sl)
        # class changes reachable in this map's level range
        if lo is not None:
            tiers = []
            if lo <= 10 <= hi or (lo < 10 and hi >= 10):
                tiers.append((1, l["unlock_base"]))
            if lo <= 35 <= hi:
                tiers.append((2, l["unlock_asc"]))
            for tier, note in tiers:
                cs = [c for c in classes if c["tier"] == tier]
                body += f'<section class="section"><h2>{l["classes_at"]}</h2><p class="muted">{note}</p><div class="grid sm">' + "".join(
                    ent(S, f'../../classes/{S.slug(c["name"])}/', "assets/classes/" + S.slug(c["name"]) + ".png", c["name"],
                        S.e(" · ".join(x for x in [c.get("base") or "", c.get("main_stat") or ""] if x and x != "-")), 3) for c in cs) + "</div></section>"
        near = []
        for j, o in enumerate(M):
            if j == i:
                continue
            a, b = lv_range(o["levels"])
            if lo is not None and a is not None and a <= hi and b >= lo:
                near.append((o, slugs[j]))
        if near:
            body += f'<section class="section"><h2>{l["nearby"]}</h2><div class="tags">' + "".join(
                f'<a class="tag" href="../{osl}/">{S.e(o["name"])} · {t["lv"]} {S.e(o["levels"])}</a>' for o, osl in near) + "</div></section>"
        body += prevnext(S, l, names, i, "../", slugs)
        body += f'<p class="section"><a class="btn" href="../">{l["all_maps"]}</a> <a class="btn dark" href="../../races/">{l["all_races"]}</a></p></div>'
        u = S.url(lang, "maps", sl + "/")
        ld = [{"@context": "https://schema.org", "@type": "Place", "name": m["name"], "description": desc, "url": u, "inLanguage": lang,
               "containedInPlace": {"@type": "Place", "name": "Pixel Empire (Roblox)"}}]
        S.write(lang, "maps", S.layout(lang, "maps", m["name"], desc, body, 3, sub=sl + "/", jsonld=ld,
                                       crumbs=S.crumbs(lang, (t["maps"], S.url(lang, "maps")), (m["name"], u))), sl + "/")
    by_name = dict(zip(names, slugs))
    for row in S.SEARCH[lang]:
        if row[2] == "maps/" and row[0] in by_name:
            row[2] = f"maps/{by_name[row[0]]}/"


def build(lang, S):
    build_skills(lang, S)
    build_maps(lang, S)
