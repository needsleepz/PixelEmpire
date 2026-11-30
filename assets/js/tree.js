/* Passive tree planner — draws the real in-game node icons (atlas cut from captures)
   over the captured inner circle, with game-style links, path preview and stat totals. */
(async function () {
  const app = document.getElementById('tree-app'); if (!app) return;
  const { ROOT, esc, store, LANG } = window.PE;
  const I18 = JSON.parse(document.getElementById('tree-i18n').textContent);
  const getJson = (u) => fetch(u).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); });
  const treeUrl = `${ROOT}data/passive_tree.json`;
  const [data, atlasMeta] = await Promise.all([ // translated tree (same ids/edges) for /th, English as fallback
    LANG !== 'en' ? getJson(`${ROOT}data/${LANG}/passive_tree.json`).catch(() => getJson(treeUrl)) : getJson(treeUrl),
    getJson(`${ROOT}assets/tree/atlas.json`)]);
  // search also matches the English text on translated pages (players often type English stat names)
  const enText = new Map();
  if (LANG !== 'en') getJson(treeUrl).then((en) => { for (const n of en.nodes) enText.set(n.id, [n.name, ...(n.stats || []), ...(n.desc || [])].join(' ').toLowerCase()); }).catch(() => {});
  const loadImg = (src) => new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = src; });
  const LAY = data.layout || { ring: 7.5, dots: [], labels: [] };
  const [atlas, ...labelImg] = await Promise.all([loadImg(`${ROOT}assets/tree/atlas.webp`), ...LAY.labels.map((l) => (l[4] ? loadImg(`${ROOT}assets/tree/${l[4]}.png`) : null))]);

  const nodes = data.nodes.map((n) => ({ ...n, adj: [] }));
  const byId = new Map(nodes.map((n) => [n.id, n]));
  const origin = nodes.find((n) => n.kind === 'origin');
  const edges = data.edges.map(([a, b]) => [byId.get(a), byId.get(b)]).filter(([a, b]) => a && b);
  for (const [a, b] of edges) { a.adj.push(b); b.adj.push(a); }
  const KCOL = { small: '#d8d2ea', notable: '#f4c04e', keystone: '#ff9a3c', master: '#ffffff', socket: '#c79bff', gate: '#ff8a80', origin: '#ffffff' };
  const KNAME = { small: 'Passive', notable: 'Notable', keystone: 'Keystone', master: 'Master', socket: 'Rune socket', gate: 'Attribute gate', origin: 'Origin' };
  // link colours sampled from the game: locked grey, can-allocate tan, allocated gold
  const LINK = { off: '#2e283a', can: '#786446', on: '#ffce5a' };
  const B = (() => { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (const n of [...nodes, ...LAY.labels.map((l) => ({ x: l[1], y: l[2] }))]) { a = Math.min(a, n.x); b = Math.min(b, n.y); c = Math.max(c, n.x); d = Math.max(d, n.y); } return { x0: a - 1.5, y0: b - 3.5, x1: c + 1.5, y1: d + 1.5 }; })();

  const stage = app.querySelector('.tree-stage'); const cv = stage.querySelector('canvas'); const ctx = cv.getContext('2d');
  const mini = app.querySelector('.minimap canvas'); const mctx = mini.getContext('2d');
  const side = app.querySelector('.tree-side'); const sumEl = side.querySelector('[data-sum]');
  const ptsEls = app.querySelectorAll('[data-pts],[data-pts2]'); app.querySelector('[data-cnt]').textContent = ` · ${nodes.length} nodes`;
  const searchEl = app.querySelector('.tree-search input'); const searchOut = app.querySelector('.tree-search output');

  let alloc = new Set([origin.id]); const undo = []; const redo = [];
  let view = { x: 0, y: 0, s: 30 }; let dpr = 1; let hover = null; let preview = []; let matches = []; let mi = -1; let t0 = performance.now();
  const coarse = matchMedia('(pointer: coarse)').matches; let armed = null;

  // stars backdrop (deterministic)
  const stars = []; let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 700; i++) { const a = rnd() * 6.2832, r = Math.sqrt(rnd()) * (LAY.ring - 0.15); stars.push([Math.cos(a) * r, Math.sin(a) * r, rnd() * 1.3 + 0.4, rnd()]); }

  const q = new URLSearchParams(location.search);
  if (q.get('b')) { for (const s of q.get('b').split('.')) { const id = parseInt(s, 36); if (byId.has(id)) alloc.add(id); } if (!connected(alloc)) alloc = new Set([origin.id]); }

  function connected(set) { const seen = new Set([origin.id]); const st = [origin]; while (st.length) { const n = st.pop(); for (const m of n.adj) if (set.has(m.id) && !seen.has(m.id)) { seen.add(m.id); st.push(m); } } return seen.size === set.size; }
  function pathTo(target) { // BFS from allocated set to target, returns nodes to add
    if (alloc.has(target.id)) return [];
    const prev = new Map(); const qu = []; for (const id of alloc) { prev.set(id, null); qu.push(byId.get(id)); }
    while (qu.length) { const n = qu.shift(); if (n === target) break; for (const m of n.adj) if (!prev.has(m.id)) { prev.set(m.id, n); qu.push(m); } }
    if (!prev.has(target.id)) return [];
    const out = []; for (let n = target; n && !alloc.has(n.id); n = prev.get(n.id)) out.push(n); return out.reverse();
  }
  function removeWithDependents(n) { const s = new Set(alloc); s.delete(n.id); const keep = new Set([origin.id]); const st = [origin]; while (st.length) { const x = st.pop(); for (const m of x.adj) if (s.has(m.id) && !keep.has(m.id)) { keep.add(m.id); st.push(m); } } return keep; }
  function commit(next) { undo.push([...alloc]); redo.length = 0; alloc = next; changed(); }

  function resize() { dpr = devicePixelRatio || 1; const r = stage.getBoundingClientRect(); cv.width = r.width * dpr; cv.height = r.height * dpr; draw(); }
  function fit() { const r = stage.getBoundingClientRect(); view = { x: (B.x0 + B.x1) / 2, y: (B.y0 + B.y1) / 2, s: Math.min(r.width / (B.x1 - B.x0), r.height / (B.y1 - B.y0)) }; draw(); }
  const W2S = (x, y) => [(x - view.x) * view.s * dpr + cv.width / 2, (y - view.y) * view.s * dpr + cv.height / 2];
  const S2W = (sx, sy) => [(sx * dpr - cv.width / 2) / (view.s * dpr) + view.x, (sy * dpr - cv.height / 2) / (view.s * dpr) + view.y];

  function draw() {
    const W = cv.width, H = cv.height, s = view.s * dpr, now = performance.now();
    // sky: the game's vertical purple gradient
    const sky = ctx.createLinearGradient(0, 0, 0, H); sky.addColorStop(0, '#3b3260'); sky.addColorStop(1, '#1c1630');
    ctx.fillStyle = sky; ctx.fillRect(0, 0, W, H);
    const [ox, oy] = W2S(0, 0); const R = LAY.ring * s;
    // core disc: night sky with the four attribute nebulae (DEX green, INT blue, STR red, FAI amber)
    ctx.save(); ctx.beginPath(); ctx.arc(ox, oy, R, 0, 7); ctx.clip();
    const core = ctx.createRadialGradient(ox, oy, 0, ox, oy, R); core.addColorStop(0, '#2a2350'); core.addColorStop(0.8, '#221c42'); core.addColorStop(1, '#171230');
    ctx.fillStyle = core; ctx.fillRect(ox - R, oy - R, 2 * R, 2 * R);
    for (const [ax, ay, c] of [[-1, -1, '76,140,110'], [1, -1, '70,90,170'], [-1, 1, '150,50,70'], [1, 1, '160,120,60']]) {
      const cx = ox + ax * R * 0.36, cy = oy + ay * R * 0.36; const neb = ctx.createRadialGradient(cx, cy, 0, cx, cy, R * 0.55);
      neb.addColorStop(0, `rgba(${c},0.42)`); neb.addColorStop(1, `rgba(${c},0)`); ctx.fillStyle = neb; ctx.fillRect(ox - R, oy - R, 2 * R, 2 * R);
    }
    for (const [x, y, r, a] of stars) { const [sx, sy] = W2S(x, y); if (sx < -5 || sy < -5 || sx > W + 5 || sy > H + 5) continue; ctx.globalAlpha = 0.3 + 0.55 * a; ctx.fillStyle = '#e4dcff'; const z = Math.max(1, r * dpr * Math.min(1.6, view.s / 30)); ctx.fillRect(sx, sy, z, z); }
    ctx.globalAlpha = 1;
    // dotted rings: concentric, evenly spaced dots like the game's
    ctx.fillStyle = 'rgba(150,130,230,0.5)';
    const dotR = Math.max(0.8 * dpr, 0.03 * s);
    for (const rr of LAY.dots) { const rp = rr * s; const n = Math.round(2 * Math.PI * rr / 0.13); for (let i = 0; i < n; i++) { const t = (i / n) * 2 * Math.PI; ctx.fillRect(ox + Math.cos(t) * rp - dotR, oy + Math.sin(t) * rp - dotR, 2 * dotR, 2 * dotR); } }
    const vig = ctx.createRadialGradient(ox, oy, R * 0.85, ox, oy, R); vig.addColorStop(0, 'rgba(10,8,24,0)'); vig.addColorStop(1, 'rgba(10,8,24,0.55)'); ctx.fillStyle = vig; ctx.fillRect(ox - R, oy - R, 2 * R, 2 * R);
    ctx.restore();
    // gold rim
    ctx.strokeStyle = '#120e22'; ctx.lineWidth = Math.max(2 * dpr, 0.2 * s); ctx.beginPath(); ctx.arc(ox, oy, R, 0, 7); ctx.stroke();
    ctx.strokeStyle = '#d6ac63'; ctx.lineWidth = Math.max(1.5 * dpr, 0.1 * s); ctx.beginPath(); ctx.arc(ox, oy, R, 0, 7); ctx.stroke();
    // attribute labels (icons cut from the captures for DEX / INT)
    ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
    LAY.labels.forEach(([t, x, y, c], i) => {
      const [lx, ly] = W2S(x, y); const img = labelImg[i]; const k = s / 28.5;
      if (img) { ctx.imageSmoothingEnabled = false; ctx.drawImage(img, lx - img.width * k / 2, ly - img.height * k / 2, img.width * k, img.height * k); }
      ctx.font = `700 ${Math.max(12 * dpr, 0.62 * s)}px 'Pixelify Sans', sans-serif`; const ty = ly + (img ? img.height * k / 2 + 0.75 * s : 0);
      ctx.fillStyle = '#120e22'; ctx.fillText(t, lx + 2 * dpr, ty + 2 * dpr); ctx.fillStyle = c; ctx.fillText(t, lx, ty);
    });
    // links: straight node-to-node strokes in the game's colours (locked, then can-allocate, then allocated on top)
    const pv = new Set(preview.map((n) => n.id));
    ctx.lineCap = 'round';
    for (const pass of [0, 1, 2]) for (const [a, b] of edges) {
      const on = alloc.has(a.id) && alloc.has(b.id);
      const pre = !on && (pv.has(a.id) || alloc.has(a.id)) && (pv.has(b.id) || alloc.has(b.id)) && (pv.has(a.id) || pv.has(b.id));
      const can = !on && !pre && (alloc.has(a.id) || alloc.has(b.id));
      if ((on ? 2 : pre || can ? 1 : 0) !== pass) continue;
      const [x1, y1] = W2S(a.x, a.y), [x2, y2] = W2S(b.x, b.y);
      if (Math.max(x1, x2) < -20 || Math.max(y1, y2) < -20 || Math.min(x1, x2) > W + 20 || Math.min(y1, y2) > H + 20) continue;
      if (on) { ctx.shadowColor = '#ffce5a'; ctx.shadowBlur = 8 * dpr; }
      ctx.strokeStyle = on ? LINK.on : pre ? '#fff3c4' : can ? LINK.can : LINK.off; ctx.lineWidth = Math.max(2 * dpr, (on ? 0.16 : 0.13) * s);
      if (pre) ctx.setLineDash([0.22 * s, 0.12 * s]); else if (a.approx || b.approx) ctx.setLineDash([0.2 * s, 0.14 * s]);
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke(); ctx.setLineDash([]); ctx.shadowBlur = 0;
    }
    // nodes
    const pulse = 0.5 + 0.5 * Math.sin((now - t0) / 380);
    const mset = new Set(matches.map((n) => n.id));
    ctx.imageSmoothingEnabled = view.s < 40;
    for (const n of nodes) {
      const [x, y] = W2S(n.x, n.y); const m = atlasMeta.sprites[n.id]; const rad = (m ? m[2] : 0.3) * s;
      if (x < -60 || y < -60 || x > W + 60 || y > H + 60) continue;
      const on = alloc.has(n.id); const reach = !on && n.adj.some((k) => alloc.has(k.id));
      if (on) { ctx.shadowColor = '#f4c04e'; ctx.shadowBlur = 16 * dpr; }
      if (atlas && m) { const c = atlasMeta.cell; ctx.globalAlpha = (on || reach || pv.has(n.id) ? 1 : 0.9) * (n.approx ? 0.6 : 1); ctx.drawImage(atlas, m[0], m[1], c, c, x - c / 2 * s / atlasMeta.scale, y - c / 2 * s / atlasMeta.scale, c * s / atlasMeta.scale, c * s / atlasMeta.scale); ctx.globalAlpha = 1; }
      ctx.shadowBlur = 0;
      const ring = (col, w, extra = 0) => { ctx.strokeStyle = col; ctx.lineWidth = w; ctx.beginPath(); ctx.arc(x, y, rad + extra, 0, 7); ctx.stroke(); };
      if (on) ring('#f4c04e', 0.07 * s + 1.5 * dpr);
      else if (pv.has(n.id)) ring('#fff3c4', 0.05 * s + dpr);
      else if (reach) ring(`rgba(255,255,255,${0.25 + 0.35 * pulse})`, 0.04 * s + dpr);
      if (mset.has(n.id)) ring(`rgba(111,227,154,${0.5 + 0.5 * pulse})`, 3 * dpr, 4 * dpr + 3 * pulse * dpr);
      if (n === hover) ring('#ffffff', 2 * dpr, 3 * dpr);
      if (view.s > 78 && n.kind !== 'small' && n.kind !== 'origin') { ctx.font = `700 ${Math.min(14, s * 0.26) * dpr}px Montserrat, sans-serif`; ctx.fillStyle = '#000'; ctx.fillText(n.name, x + dpr, y + rad + 15 * dpr); ctx.fillStyle = KCOL[n.kind]; ctx.fillText(n.name, x, y + rad + 14 * dpr); }
    }
    drawMini();
  }
  const MK = () => Math.min(mini.width / (B.x1 - B.x0), mini.height / (B.y1 - B.y0));
  const M = (x, y) => [mini.width / 2 + (x - (B.x0 + B.x1) / 2) * MK(), mini.height / 2 + (y - (B.y0 + B.y1) / 2) * MK()];
  function drawMini() {
    if (!mini.offsetParent) return;
    const w = mini.width, h = mini.height; mctx.fillStyle = '#1c1630'; mctx.fillRect(0, 0, w, h);
    for (const n of nodes) { mctx.fillStyle = alloc.has(n.id) ? '#f4c04e' : n.kind === 'small' ? '#6b6390' : KCOL[n.kind]; const [mx, my] = M(n.x, n.y); mctx.fillRect(mx - 1, my - 1, 2, 2); }
    const r = stage.getBoundingClientRect(); const vw = r.width / view.s, vh = r.height / view.s; const [ax, ay] = M(view.x - vw / 2, view.y - vh / 2);
    mctx.strokeStyle = '#fff3c4'; mctx.lineWidth = 1.5; mctx.strokeRect(ax, ay, vw * MK(), vh * MK());
  }
  (function loop() { if (alloc.size > 1 || matches.length || preview.length) draw(); setTimeout(() => requestAnimationFrame(loop), 60); })();

  function nodeAt(cx, cy) {
    const [wx, wy] = S2W(cx, cy); let best = null, bd = 1e9;
    for (const n of nodes) { const d = Math.hypot(n.x - wx, n.y - wy); if (d < bd) { bd = d; best = n; } }
    const m = atlasMeta.sprites[best.id]; return bd <= Math.max((m ? m[2] : 0.3) + 0.08, 12 / view.s) ? best : null;
  }
  function tip(n, ev) {
    if (!n) { PE.showTip(null); return; }
    const p = pathTo(n);
    const hint = alloc.has(n.id) ? (n === origin ? '' : (document.documentElement.lang === 'th' ? 'คลิกเพื่อถอดโหนดนี้ (และโหนดที่ต่อจากมัน)' : 'Click to remove (and anything that depends on it)'))
      : p.length ? (document.documentElement.lang === 'th' ? `คลิกเพื่อลง ${p.length} แต้มตามเส้นทาง` : `Click to allocate ${p.length} point${p.length > 1 ? 's' : ''} along this path`) : '';
    const th = document.documentElement.lang === 'th';
    const note = n.approx ? [th ? 'ตำแหน่งจากภาพเก่า (ส่วนนี้ยังไม่ได้ถ่ายใหม่)' : 'Position from an older capture (this part is not re-captured yet)'] : [];
    PE.showTip({ n: n.name, k: KNAME[n.kind], c: KCOL[n.kind], s: n.stats, d: [...(n.desc || []).filter((d) => !/^Must connect/i.test(d)), ...note], h: hint }, ev.clientX, ev.clientY);
  }
  function act(n) {
    if (!n || n === origin) return;
    if (alloc.has(n.id)) commit(removeWithDependents(n));
    else { const p = pathTo(n); if (p.length) commit(new Set([...alloc, ...p.map((x) => x.id)])); }
    preview = []; armed = null;
  }

  // pointer handling (drag, pinch, click/tap)
  const pts = new Map(); let drag = null; let pinch = null;
  cv.addEventListener('pointerdown', (e) => { cv.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.offsetX, e.offsetY]);
    if (pts.size === 2) { const [a, b] = [...pts.values()]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), s: view.s }; drag = null; } else drag = { x: e.clientX, y: e.clientY, vx: view.x, vy: view.y, moved: false }; });
  cv.addEventListener('pointermove', (e) => {
    if (pts.has(e.pointerId)) pts.set(e.pointerId, [e.offsetX, e.offsetY]);
    if (pinch && pts.size === 2) { const [a, b] = [...pts.values()]; view.s = clamp(pinch.s * Math.hypot(a[0] - b[0], a[1] - b[1]) / pinch.d, 8, 160); draw(); return; }
    if (drag) { const dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (Math.abs(dx) + Math.abs(dy) > 5) { drag.moved = true; cv.classList.add('grab'); } if (drag.moved) { view.x = drag.vx - dx / view.s; view.y = drag.vy - dy / view.s; PE.showTip(null); draw(); return; } }
    if (coarse) return;
    const n = nodeAt(e.offsetX, e.offsetY);
    if (n !== hover) { hover = n; preview = n && !alloc.has(n.id) ? pathTo(n) : []; draw(); }
    tip(n, e);
  });
  const up = (e) => {
    pts.delete(e.pointerId); if (pts.size < 2) pinch = null; cv.classList.remove('grab');
    if (drag && !drag.moved) {
      const n = nodeAt(e.offsetX, e.offsetY);
      if (coarse) { // tap once to preview, tap again to confirm
        if (n && armed === n) act(n); else { armed = n; hover = n; preview = n && !alloc.has(n.id) ? pathTo(n) : []; tip(n, e); }
      } else act(n);
      draw(); if (!coarse) tip(n, e);
    }
    drag = null;
  };
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  cv.addEventListener('pointerleave', () => { if (!coarse) { hover = null; preview = []; PE.showTip(null); draw(); } });
  cv.addEventListener('wheel', (e) => { e.preventDefault(); zoomAt(e.offsetX, e.offsetY, e.deltaY < 0 ? 1.18 : 1 / 1.18); }, { passive: false });
  function zoomAt(cx, cy, f) { const [wx, wy] = S2W(cx, cy); view.s = clamp(view.s * f, 8, 160); const [nx, ny] = S2W(cx, cy); view.x += wx - nx; view.y += wy - ny; draw(); }
  mini.addEventListener('click', (e) => { const k = MK(); view.x = (e.offsetX * mini.width / mini.clientWidth - mini.width / 2) / k + (B.x0 + B.x1) / 2; view.y = (e.offsetY * mini.height / mini.clientHeight - mini.height / 2) / k + (B.y0 + B.y1) / 2; draw(); });

  // toolbar
  app.addEventListener('click', async (e) => {
    const a = e.target.closest('[data-a]')?.dataset.a; if (!a) return;
    const r = stage.getBoundingClientRect();
    if (a === 'fit') fit();
    if (a === 'in' || a === 'out') zoomAt(r.width / 2, r.height / 2, a === 'in' ? 1.3 : 1 / 1.3);
    if (a === 'reset') commit(new Set([origin.id]));
    if (a === 'undo' && undo.length) { redo.push([...alloc]); alloc = new Set(undo.pop()); changed(); }
    if (a === 'redo' && redo.length) { undo.push([...alloc]); alloc = new Set(redo.pop()); changed(); }
    if (a === 'share') {
      const b = e.target.closest('[data-a]');
      try {
        await navigator.clipboard.writeText(location.href);
        if (!b.dataset.html) b.dataset.html = b.innerHTML;
        b.innerHTML = '<svg class="pxi" viewBox="0 0 8 8" width="16" height="16" shape-rendering="crispEdges" aria-hidden="true"><path d="M7 1h1v1h-1zM6 2h2v1h-2zM0 3h1v1h-1zM5 3h2v1h-2zM0 4h2v1h-2zM4 4h2v1h-2zM1 5h4v1h-4zM2 6h2v1h-2z" fill="currentColor"/></svg>' + I18.share;
        setTimeout(() => (b.innerHTML = b.dataset.html), 1400);
      } catch (_) { prompt('URL', location.href); }
    }
  });
  side.querySelector('[data-grip]').addEventListener('click', () => side.classList.toggle('open'));
  document.addEventListener('keydown', (e) => {
    if (/INPUT/.test(document.activeElement.tagName)) return;
    if (e.ctrlKey && e.key === 'z') app.querySelector('[data-a=undo]').click();
    if (e.ctrlKey && (e.key === 'y' || (e.shiftKey && e.key === 'Z'))) app.querySelector('[data-a=redo]').click();
    if (e.key === '+' || e.key === '=') app.querySelector('[data-a=in]').click();
    if (e.key === '-') app.querySelector('[data-a=out]').click();
    if (e.key === '0') fit();
  });
  searchEl.addEventListener('input', () => {
    const v = searchEl.value.trim().toLowerCase(); matches = v.length > 1 ? nodes.filter((n) => ((n.name + ' ' + (n.stats || []).join(' ') + ' ' + (n.desc || []).join(' ')).toLowerCase() + ' ' + (enText.get(n.id) || '')).includes(v)) : []; mi = -1;
    searchOut.textContent = v.length > 1 ? `${matches.length}` : ''; draw();
  });
  searchEl.addEventListener('keydown', (e) => { if (e.key === 'Enter' && matches.length) { mi = (mi + 1) % matches.length; const n = matches[mi]; view.x = n.x; view.y = n.y; view.s = Math.max(view.s, 60); searchOut.textContent = `${mi + 1}/${matches.length}`; draw(); } });

  function parse(s) { const m = s.match(/^([+-]?\d+(?:\.\d+)?)(%?)\s+(.+)$/); return m ? { v: parseFloat(m[1]), pct: !!m[2], label: m[3].trim() } : null; }
  function changed() {
    const chosen = nodes.filter((n) => alloc.has(n.id) && n !== origin);
    ptsEls.forEach((el) => (el.textContent = chosen.length));
    const ids = chosen.map((n) => n.id).sort((a, b) => a - b).map((i) => i.toString(36)).join('.');
    const u = new URL(location); ids ? u.searchParams.set('b', ids) : u.searchParams.delete('b'); u.searchParams.delete('focus'); history.replaceState(null, '', u);
    store.set('lastTree', u.search);
    if (!chosen.length) { sumEl.innerHTML = `<p class="muted">${esc(I18.none)}</p>`; draw(); return; }
    const tot = new Map(); const fx = [];
    for (const n of chosen) {
      for (const s of n.stats) { const p = parse(s); if (!p) { fx.push(s); continue; } const k = (p.pct ? '%' : '') + p.label; const c = tot.get(k) || { ...p, v: 0 }; c.v += p.v; tot.set(k, c); }
      if (n.kind === 'keystone' || n.kind === 'master') for (const d of n.desc) if (!/^Must connect/i.test(d)) fx.push(`${n.name}: ${d}`);
    }
    sumEl.innerHTML = `<ul class="sum">${[...tot.values()].sort((a, b) => a.label.localeCompare(b.label)).map((c) => `<li><span>${esc(c.label)}</span><b>${c.v > 0 ? '+' : ''}${+c.v.toFixed(2)}${c.pct ? '%' : ''}</b></li>`).join('')}</ul>` +
      (fx.length ? `<h3>${esc(I18.effects)}</h3><ul class="sum">${fx.map((f) => `<li><span class="desc">${esc(f)}</span></li>`).join('')}</ul>` : '');
    draw();
  }
  new ResizeObserver(resize).observe(stage);
  resize(); fit(); changed();
  const f = q.get('focus'); if (f && byId.has(+f)) { const n = byId.get(+f); view = { x: n.x, y: n.y, s: 70 }; matches = [n]; draw(); }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
})();
