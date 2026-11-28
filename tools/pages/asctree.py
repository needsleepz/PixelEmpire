"""Ascendancy tree planner: draws each class's 12 ascendancy nodes as an SVG tree with hover tooltips and a point allocator.

Layout (from raw/asc_1.png / asc_2.png): in game every ascendancy shows 12 round node icons in 2 rows of 6, with no visible
prerequisite links ("Unlocks as this class"), so any node may be picked. Row 0 holds the plain stat nodes, row 1 the
proc / mechanic nodes. Here the class crest is the start node in the middle, row 0 forms the inner ring and row 1 the
outer ring. Points: +2 at Lv 35 / 50 / 60 / 70, each node costs 2, so at most 4 of 12 nodes.

Node icons are cut at build time from the two overview screenshots into <OUT>/assets/asc/nodes.png
(12 columns = node index row*6+col, 12 rows = class index). Without Pillow or the raw captures the page draws plain discs.
"""
import json
import os

KEY = "asctree"
L = {
    "th": {"title": "ต้นไม้แอสเซนแดนซี", "sub": "วางแผนโหนด Ascendancy แบบต้นไม้ในเกม",
           "desc": "ผังต้นไม้ Ascendancy ของ Pixel Empire ทั้ง 12 สาย วางแผนลงแต้ม (+2 แต้มที่ Lv 35/50/60/70 โหนดละ 2 แต้ม) ดูสเตตัสทุกโหนดและแชร์เป็นลิงก์",
           "lead": "เลือกสาย แล้วคลิกโหนดเพื่อลงแต้ม ได้ +2 แต้มที่ Lv 35 / 50 / 60 / 70 โหนดละ 2 แต้ม (สูงสุด 4 โหนด) ในเกมไม่มีเส้นบังคับลำดับ เลือกโหนดไหนก่อนก็ได้",
           "pts": "แต้ม Ascendancy", "lv": "เลเวล", "cost": "ใช้ 2 แต้ม", "picked": "โหนดที่เลือก", "none": "ยังไม่ได้เลือกโหนด",
           "reset": "รีเซ็ต", "share": "คัดลอกลิงก์", "copied": "คัดลอกแล้ว", "inner": "วงใน: โหนดสเตตัส", "outer": "วงนอก: โหนดกลไก/ติดผล",
           "full": "แต้มไม่พอ", "all": "ดูรายการทั้งหมด", "noscript": "ต้องเปิด JavaScript เพื่อใช้ผังต้นไม้"},
    "en": {"title": "Ascendancy Tree", "sub": "Plan your ascendancy nodes on the in-game layout",
           "desc": "Pixel Empire ascendancy tree planner for all 12 ascendancies: pick nodes with the real point rules (+2 points at Lv 35/50/60/70, 2 per node), read every node's stats and share the build as a link.",
           "lead": "Pick an ascendancy, then click nodes to allocate. You get +2 points at Lv 35 / 50 / 60 / 70 and each node costs 2 (max 4 nodes). The game has no prerequisite links, so any node can be taken first.",
           "pts": "Ascendancy points", "lv": "Level", "cost": "Costs 2 points", "picked": "Allocated nodes", "none": "No nodes allocated yet",
           "reset": "Reset", "share": "Copy link", "copied": "Copied", "inner": "Inner ring: stat nodes", "outer": "Outer ring: mechanic / proc nodes",
           "full": "Not enough points", "all": "Full node list", "noscript": "Turn on JavaScript to use the tree planner"},
}
LEVELS = [35, 50, 60, 70]
BASEC = {"Warrior": "var(--str)", "Ranger": "var(--dex)", "Mage": "var(--int)", "Acolyte": "var(--fai)"}

# Icon centres in the overview captures: per screenshot, the y of (group0 row0, group0 row1, group1 row0, group1 row1).
_SHOTS = [("asc_1.png", [317, 354, 572, 608]), ("asc_2.png", [332, 369, 587, 624])]
_X0 = [391, 636, 881]
_STEP = 36.2
_CELL = 30
_sprite_ok = None


def register(S):
    S.register(KEY, "asc-tree/", "passive-tree", L["th"]["title"], L["en"]["title"], L["th"]["sub"], L["en"]["sub"], nav="db")


def _sprite(S):
    """Cut the 144 node icons from the captures into one sprite in the build output. Returns True when it exists."""
    global _sprite_ok
    if _sprite_ok is not None:
        return _sprite_ok
    out = os.path.join(S.OUT, "assets", "asc", "nodes.png")
    try:
        from PIL import Image, ImageDraw
        mask = Image.new("L", (_CELL, _CELL), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, _CELL - 1, _CELL - 1), fill=255)
        sheet = Image.new("RGBA", (_CELL * 12, _CELL * 12), (0, 0, 0, 0))
        A = S.D_EN["ascendancy"]["classes"]
        h = _CELL // 2
        for ci, c in enumerate(A):
            fn, ys = _SHOTS[ci // 6]
            im = Image.open(os.path.join(S.ROOT, "raw", fn)).convert("RGBA")
            g, card = (ci % 6) // 3, ci % 3
            for n in c["nodes"]:
                if not n:
                    continue
                x = round(_X0[card] + _STEP * n["col"])
                y = ys[g * 2 + n["row"]]
                icon = im.crop((x - h, y - h, x + h, y + h))
                cell = Image.new("RGBA", (_CELL, _CELL), (0, 0, 0, 0))
                cell.paste(icon, (0, 0), mask)
                sheet.paste(cell, ((n["row"] * 6 + n["col"]) * _CELL, ci * _CELL))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        sheet.save(out, optimize=True)
        _sprite_ok = True
    except Exception as ex:  # Pillow or raw captures missing: fall back to an existing sprite or plain discs
        print("asctree: node sprite not built:", ex)
        _sprite_ok = os.path.exists(out)
    return _sprite_ok


def build(lang, S):
    e = S.e
    t = L[lang]
    has_sprite = _sprite(S)
    A, AE = S.D["ascendancy"]["classes"], S.D_EN["ascendancy"]["classes"]
    data = []
    for ci, c in enumerate(AE):
        cl = A[ci] if ci < len(A) else c
        nodes = []
        for ni, n in enumerate(c["nodes"]):
            if not n:
                continue
            ln = (cl["nodes"][ni] if ni < len(cl["nodes"]) and cl["nodes"][ni] else n)
            nodes.append({"i": n["row"] * 6 + n["col"], "r": n["row"], "c": n["col"], "n": ln.get("name") or n["name"],
                          "s": ln.get("summary") or n.get("summary") or "", "st": ln.get("stats") or n.get("stats") or []})
        nodes.sort(key=lambda x: x["i"])
        data.append({"id": S.slug(c["name"]), "name": c["name"], "base": c["base"], "desc": cl.get("desc") or c.get("desc") or "",
                     "col": BASEC.get(c["base"], "var(--gold)"), "nodes": nodes})
        S.SEARCH[lang].append([c["name"], f'{t["title"]} · {c["base"]}', f'{KEY}/?c={S.slug(c["name"])}', "passive-tree"])

    picker = ""
    for base in ["Warrior", "Ranger", "Mage", "Acolyte"]:
        btns = "".join(f'<button class="chip" type="button" aria-pressed="false" data-c="{d["id"]}">'
                       f'{S.asset_img("assets/classes/" + d["id"] + ".png", 2, 20, "")}{e(d["name"])}</button>'
                       for d in data if d["base"] == base)
        picker += f'<div class="at-grp"><b style="color:{BASEC[base]}">{base}</b><div class="chips">{btns}</div></div>'
    lvls = "".join(f'<button class="chip" type="button" aria-pressed="false" data-lv="{lv}">Lv {lv}</button>' for lv in LEVELS)
    i18 = {k: t[k] for k in ("cost", "none", "copied", "share", "full", "picked")}
    style = """<style>
.at-pick{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px 18px;margin-bottom:16px}
.at-grp b{display:block;font:800 14px var(--ui);margin-bottom:4px}.at-grp .chips{display:flex;flex-wrap:wrap;gap:6px}
.at-main{display:grid;grid-template-columns:minmax(0,1fr) 320px;gap:18px;align-items:start}
@media (max-width:900px){.at-main{grid-template-columns:1fr}}
.at-stage{position:relative;padding:10px}.at-stage svg{display:block;width:100%;height:auto;max-height:78vh;touch-action:manipulation}
.at-hd{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin:0 0 6px}.at-hd h2{margin:0;font-size:22px}
.at-bar{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:8px 0}
.at-pts{font:800 15px var(--ui);color:var(--cream)}.at-pts b{color:var(--gold);font-variant-numeric:tabular-nums}
.an{cursor:pointer;outline:none}.an .ring{fill:#161128;stroke:#5a4a80;stroke-width:3}
.an:hover .ring,.an:focus-visible .ring{stroke:var(--cream)}
.an.on .ring{stroke:var(--gold);stroke-width:4;filter:drop-shadow(0 0 6px rgba(236,188,76,.9))}
.an.dim{opacity:.45}.an.on.dim{opacity:1}
.an:focus-visible .ring{stroke-dasharray:4 3}
.sp{stroke:#3b3058;stroke-width:3}.sp.on{stroke:var(--gold);stroke-width:4}
.at-ring{fill:none;stroke:#2e2546;stroke-width:2;stroke-dasharray:3 6}
.at-tip{position:absolute;z-index:5;pointer-events:none;max-width:300px;padding:8px 12px;font:600 14px/1.35 var(--ui)}
.at-tip h4{margin:0 0 2px;font:800 16px var(--ui);color:var(--gold)}.at-tip p{margin:0;color:var(--text)}
.at-tip .st{color:var(--blue);font-weight:800}.at-tip .ct{color:var(--muted);margin-top:4px}.at-tip .ct.bad{color:var(--red)}
.at-side{padding:12px 14px}.at-side h3{margin:0 0 8px}.at-side ol{margin:0;padding-left:20px}.at-side li{margin:6px 0}.at-side li b{color:var(--gold)}
.at-side .stat{color:var(--blue);font-weight:700;font-size:13px}.at-leg{display:flex;flex-direction:column;gap:4px;margin-top:12px;font-size:13px}
</style>"""
    blob = json.dumps({"classes": data, "i18n": i18, "sprite": has_sprite}, ensure_ascii=False).replace("</", "<\\/")
    body = (S.phead(lang, KEY, t["title"], e(t["lead"]), 2, "art-duel", ico="passive-tree") +
            f'<div class="wrap page" id="at-app">{style}'
            f'<div class="at-pick">{picker}</div>'
            f'<div class="at-main"><div class="win at-stage"><div class="at-hd"><h2 data-name></h2><span class="tag" data-base></span><span class="muted" data-desc></span></div>'
            f'<div class="at-bar"><span class="at-pts">{e(t["pts"])} <b data-used>0</b> / <b data-max>8</b></span>'
            f'<span class="muted">{e(t["lv"])}</span><div class="chips">{lvls}</div>'
            f'<button class="btn dark" type="button" data-a="reset">{e(t["reset"])}</button>'
            f'<button class="btn" type="button" data-a="share">{e(t["share"])}</button></div>'
            f'<svg viewBox="20 40 600 482" role="group" aria-label="{e(t["title"])}" data-svg></svg>'
            f'<div class="at-tip tip-frame" hidden data-tip></div>'
            f'<noscript><p>{e(t["noscript"])}</p></noscript></div>'
            f'<aside class="card at-side"><h3>{e(t["picked"])}</h3><div data-list></div>'
            f'<div class="at-leg muted"><span>◯ {e(t["inner"])}</span><span>◎ {e(t["outer"])}</span></div>'
            f'<p style="margin-top:12px"><a href="../ascendancy/">{e(t["all"])} →</a></p></aside></div></div>'
            f'<script id="at-data" type="application/json">{blob}</script>'
            f'<script>{SCRIPT}</script>')
    S.write(lang, KEY, S.layout(lang, KEY, t["title"], t["desc"], body, 2, crumbs=S.crumbs(lang, (t["title"], S.url(lang, KEY)))))


SCRIPT = r"""(function(){
var J=JSON.parse(document.getElementById('at-data').textContent),C=J.classes,I=J.i18n,app=document.getElementById('at-app'),
svg=app.querySelector('[data-svg]'),tip=app.querySelector('[data-tip]'),stage=app.querySelector('.at-stage'),NS='http://www.w3.org/2000/svg',
SPR='../../assets/asc/nodes.png',CX=320,CY=280,R0=128,R1=228,NR=30,cur=null,pick=[],lv=70,hover=null;
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function el(n,a,p){var x=document.createElementNS(NS,n);for(var k in a)x.setAttribute(k,a[k]);if(p)p.appendChild(x);return x}
function max(){return 2*[35,50,60,70].filter(function(v){return v<=lv}).length}
function pos(n){var a=(n.r?-60:-90)+60*n.c,r=n.r?R1:R0;a=a*Math.PI/180;return[CX+r*Math.cos(a),CY+r*Math.sin(a)]}
function load(){var p=new URLSearchParams(location.search),c=p.get('c');cur=C.filter(function(x){return x.id===c})[0]||C[0];
 lv=+p.get('lv')||70;if([35,50,60,70].indexOf(lv)<0)lv=70;
 pick=(p.get('n')||'').split('.').filter(function(v){return v!==''}).map(Number).filter(function(i,k,a){return cur.nodes.some(function(n){return n.i===i})&&a.indexOf(i)===k});
 pick=pick.slice(0,max()/2)}
function save(){var u=new URL(location);u.searchParams.set('c',cur.id);pick.length?u.searchParams.set('n',pick.join('.')):u.searchParams.delete('n');
 lv!==70?u.searchParams.set('lv',lv):u.searchParams.delete('lv');history.replaceState(null,'',u)}
function draw(){svg.textContent='';var ci=C.indexOf(cur),full=pick.length*2>=max();
 el('circle',{'class':'at-ring',cx:CX,cy:CY,r:R0},svg);el('circle',{'class':'at-ring',cx:CX,cy:CY,r:R1},svg);
 cur.nodes.forEach(function(n){var p=pos(n);el('line',{'class':'sp'+(pick.indexOf(n.i)>=0?' on':''),x1:CX,y1:CY,x2:p[0],y2:p[1]},svg)});
 var g=el('g',{},svg);el('circle',{cx:CX,cy:CY,r:48,fill:'#161128',stroke:cur.col,'stroke-width':5},g);
 el('image',{href:'../../assets/classes/'+cur.id+'.png',x:CX-34,y:CY-34,width:68,height:68,style:'image-rendering:pixelated'},g);
 cur.nodes.forEach(function(n){var p=pos(n),on=pick.indexOf(n.i)>=0,r=n.r?NR+2:NR,
  a=el('g',{'class':'an'+(on?' on':'')+(full&&!on?' dim':''),tabindex:0,role:'button','aria-pressed':on,'aria-label':n.n,'data-i':n.i},svg);
  el('circle',{'class':'ring',cx:p[0],cy:p[1],r:r},a);
  if(J.sprite){var s=el('svg',{x:p[0]-r+3,y:p[1]-r+3,width:2*r-6,height:2*r-6,viewBox:(n.i*30)+' '+(ci*30)+' 30 30'},a);
   el('image',{href:SPR,width:360,height:360,style:'image-rendering:pixelated'},s)}
  else el('circle',{cx:p[0],cy:p[1],r:r-8,fill:cur.col,opacity:on?1:.5},a);
  if(on){el('circle',{cx:p[0]+r-6,cy:p[1]-r+6,r:10,fill:'#ecbc4c',stroke:'#000','stroke-width':2},a);
   var tx=el('text',{x:p[0]+r-6,y:p[1]-r+11,'text-anchor':'middle','font-size':13,'font-weight':800,fill:'#2a1a05'},a);tx.textContent=pick.indexOf(n.i)+1}
 });
 app.querySelector('[data-name]').textContent=cur.name;app.querySelector('[data-base]').textContent=cur.base;
 app.querySelector('[data-base]').style.color=cur.col;app.querySelector('[data-desc]').textContent=cur.desc;
 app.querySelector('[data-used]').textContent=pick.length*2;app.querySelector('[data-max]').textContent=max();
 app.querySelectorAll('[data-c]').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.c===cur.id)});
 app.querySelectorAll('[data-lv]').forEach(function(b){b.setAttribute('aria-pressed',+b.dataset.lv===lv)});
 var L=app.querySelector('[data-list]');L.innerHTML=pick.length?'<ol>'+pick.map(function(i){var n=cur.nodes.filter(function(x){return x.i===i})[0];
  return '<li><b>'+esc(n.n)+'</b><br>'+(n.s?esc(n.s)+'<br>':'')+n.st.map(function(s){return '<span class="stat">'+esc(s)+'</span>'}).join('<br>')+'</li>'}).join('')+'</ol>'
  :'<p class="muted">'+esc(I.none)+'</p>';
 if(hover!=null)showTip(hover)}
function node(i){return cur.nodes.filter(function(x){return x.i===i})[0]}
function showTip(i){var n=node(i);if(!n){tip.hidden=true;return}hover=i;var on=pick.indexOf(i)>=0,bad=!on&&pick.length*2+2>max();
 tip.innerHTML='<h4>'+esc(n.n)+'</h4>'+(n.s?'<p>'+esc(n.s)+'</p>':'')+n.st.map(function(s){return '<p class="st">'+esc(s)+'</p>'}).join('')+
  '<p class="ct'+(bad?' bad':'')+'">'+esc(bad?I.full+' · '+I.cost:I.cost)+'</p>';tip.hidden=false;
 var g=svg.querySelector('[data-i="'+i+'"]');if(!g)return;var b=g.getBoundingClientRect(),s=stage.getBoundingClientRect(),w=tip.offsetWidth,h=tip.offsetHeight,
 x=b.left-s.left+b.width/2-w/2,y=b.top-s.top-h-8;if(y<0)y=b.bottom-s.top+8;x=Math.max(4,Math.min(x,s.width-w-4));tip.style.left=x+'px';tip.style.top=y+'px'}
function hideTip(){hover=null;tip.hidden=true}
function toggle(i){var k=pick.indexOf(i);if(k>=0)pick.splice(k,1);else if(pick.length*2+2<=max())pick.push(i);else return;save();draw()}
svg.addEventListener('click',function(e){var g=e.target.closest('.an');if(g)toggle(+g.dataset.i)});
svg.addEventListener('keydown',function(e){var g=e.target.closest('.an');if(g&&(e.key==='Enter'||e.key===' ')){e.preventDefault();var i=+g.dataset.i;toggle(i);var f=svg.querySelector('[data-i="'+i+'"]');f&&f.focus()}});
svg.addEventListener('pointerover',function(e){var g=e.target.closest('.an');if(g)showTip(+g.dataset.i)});
svg.addEventListener('pointerout',function(e){var g=e.target.closest('.an');if(g&&!g.contains(e.relatedTarget))hideTip()});
svg.addEventListener('focusin',function(e){var g=e.target.closest('.an');if(g)showTip(+g.dataset.i)});
svg.addEventListener('focusout',hideTip);
app.addEventListener('click',function(e){var b=e.target.closest('[data-c],[data-lv],[data-a]');if(!b)return;
 if(b.dataset.c){cur=C.filter(function(x){return x.id===b.dataset.c})[0];pick=[];hideTip()}
 else if(b.dataset.lv){lv=+b.dataset.lv;pick=pick.slice(0,max()/2)}
 else if(b.dataset.a==='reset')pick=[];
 else if(b.dataset.a==='share'){save();var t=b.textContent;(navigator.clipboard?navigator.clipboard.writeText(location.href):Promise.reject()).then(function(){b.textContent=I.copied;setTimeout(function(){b.textContent=t},1400)},function(){prompt('URL',location.href)});return}
 save();draw()});
load();save();draw();})();"""
