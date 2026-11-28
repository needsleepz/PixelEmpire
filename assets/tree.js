/* Interactive passive tree planner (canvas). Exposes window.PassiveTree. */
(function () {
  const KIND_STYLE = {
    origin: { r: 0.42, fill: '#ffffff', ring: '#ffffff' },
    gate: { r: 0.34, fill: '#d9534f', ring: '#ff8a80' },
    small: { r: 0.2, fill: '#3a3456', ring: '#9a93b5' },
    notable: { r: 0.3, fill: '#4a3a1c', ring: '#f4c04e' },
    keystone: { r: 0.34, fill: '#4a2610', ring: '#ff9a3c' },
    master: { r: 0.36, fill: '#3b3360', ring: '#ffffff' },
    socket: { r: 0.3, fill: '#0d0b14', ring: '#b57bff' },
  };
  const REGIONS = [
    { k: 'DEX', x: -11, y: -12.5, c: '#5fd98a' }, { k: 'INT', x: 11, y: -12.5, c: '#7aa8ff' },
    { k: 'STR', x: -11, y: 13, c: '#ff6b6b' }, { k: 'FAI', x: 11, y: 13, c: '#f4d35e' },
  ];

  /* Parse a stat line like "+10% Pet HP" or "+12 Max HP" into {key, value}. */
  function parseStat(s) {
    const m = s.match(/^([+-]?\d+(?:\.\d+)?)(%?)\s+(.+)$/);
    if (!m) return { key: s, value: null };
    return { key: (m[2] ? '% ' : '') + m[3].trim(), value: parseFloat(m[1]), pct: !!m[2], label: m[3].trim() };
  }
  function sumStats(nodes) {
    const tot = new Map(); const extra = [];
    for (const n of nodes) {
      for (const s of n.stats || []) {
        const p = parseStat(s);
        if (p.value == null) { extra.push(s); continue; }
        const cur = tot.get(p.key) || { label: p.label, pct: p.pct, value: 0 };
        cur.value += p.value; tot.set(p.key, cur);
      }
      if (n.kind === 'keystone' || (n.desc && n.desc.length && n.kind !== 'small')) {
        const d = (n.desc || []).join(' ').trim(); if (d) extra.push(n.name + ': ' + d);
      }
    }
    const list = [...tot.values()].sort((a, b) => a.label.localeCompare(b.label));
    return { list, extra };
  }

  function mount(root, data, opts = {}) {
    const nodes = data.nodes.map((n) => ({ ...n, adj: [] }));
    const byId = new Map(nodes.map((n) => [n.id, n]));
    const origin = nodes.find((n) => n.kind === 'origin') || nodes[0];
    const edges = (data.edges || []).map(([a, b]) => [byId.get(a), byId.get(b)]).filter(([a, b]) => a && b);
    // the origin links to the four attribute gates around it
    for (const g of nodes.filter((n) => n.kind === 'gate' && Math.hypot(n.x - origin.x, n.y - origin.y) < 3)) {
      if (!edges.some(([a, b]) => (a === origin && b === g) || (a === g && b === origin))) edges.push([origin, g]);
    }
    for (const [a, b] of edges) { a.adj.push(b); b.adj.push(a); }

    root.innerHTML = `
      <div class="tree-wrap">
        <div class="tree-stage">
          <canvas aria-label="Passive tree"></canvas>
          <div class="tree-toolbar">
            <input type="search" placeholder="🔎 ${t('search_ph').split('(')[0]}" aria-label="Search tree">
            <button class="btn" data-a="fit">⤢ ${t('fit')}</button>
            <button class="btn" data-a="reset">↺ ${t('reset')}</button>
            <button class="btn" data-a="share">🔗 ${t('share')}</button>
          </div>
          <div class="tree-points">${t('points_used')}: <b class="pts">0</b> · <span class="cnt"></span></div>
        </div>
        <aside class="tree-side">
          <h3>${t('summary')}</h3>
          <div class="legend">
            ${['small', 'notable', 'keystone', 'master', 'socket', 'gate'].map((k) => `<span><i style="background:${KIND_STYLE[k].ring}"></i>${t('legend_' + k)}</span>`).join('')}
          </div>
          <div class="sum"></div>
          <p class="note">${t('data_note')}</p>
        </aside>
      </div>`;
    const stage = root.querySelector('.tree-stage');
    const canvas = root.querySelector('canvas');
    const ctx = canvas.getContext('2d');
    const tip = document.getElementById('tooltip');
    const searchEl = root.querySelector('.tree-toolbar input');
    const sumEl = root.querySelector('.sum');
    const ptsEl = root.querySelector('.pts');
    root.querySelector('.cnt').textContent = `${nodes.length} ${t('nodes')}`;

    let alloc = new Set([origin.id]);
    let view = { x: 0, y: 0, s: 30 };
    let hover = null; let matches = new Set(); let dpr = 1;

    // restore build from URL (?b=id.id.id in base36)
    const q = new URLSearchParams((location.hash.split('?')[1] || ''));
    if (q.get('b')) for (const s of q.get('b').split('.')) { const id = parseInt(s, 36); if (byId.has(id)) alloc.add(id); }
    if (!isConnected(alloc)) alloc = new Set([origin.id]);

    function isConnected(set) {
      const seen = new Set([origin.id]); const st = [origin];
      while (st.length) { const n = st.pop(); for (const m of n.adj) if (set.has(m.id) && !seen.has(m.id)) { seen.add(m.id); st.push(m); } }
      return seen.size === set.size;
    }
    const canLearn = (n) => !alloc.has(n.id) && n.adj.some((m) => alloc.has(m.id));
    function canUnlearn(n) { if (n === origin || !alloc.has(n.id)) return false; const s = new Set(alloc); s.delete(n.id); return isConnected(s); }

    function resize() {
      dpr = window.devicePixelRatio || 1;
      const r = stage.getBoundingClientRect();
      canvas.width = Math.round(r.width * dpr); canvas.height = Math.round(r.height * dpr);
      draw();
    }
    function fit() {
      const r = stage.getBoundingClientRect();
      const xs = nodes.map((n) => n.x), ys = nodes.map((n) => n.y);
      const w = Math.max(...xs) - Math.min(...xs) + 3, h = Math.max(...ys) - Math.min(...ys) + 3;
      view.s = Math.min(r.width / w, r.height / h);
      view.x = (Math.max(...xs) + Math.min(...xs)) / 2; view.y = (Math.max(...ys) + Math.min(...ys)) / 2;
      draw();
    }
    const toScreen = (x, y) => [(x - view.x) * view.s * dpr + canvas.width / 2, (y - view.y) * view.s * dpr + canvas.height / 2];
    const toWorld = (sx, sy) => [(sx * dpr - canvas.width / 2) / (view.s * dpr) + view.x, (sy * dpr - canvas.height / 2) / (view.s * dpr) + view.y];

    function draw() {
      const W = canvas.width, H = canvas.height, s = view.s * dpr;
      ctx.clearRect(0, 0, W, H);
      // inner ring + region labels
      const [ox, oy] = toScreen(origin.x, origin.y);
      ctx.strokeStyle = 'rgba(244,192,78,.55)'; ctx.lineWidth = Math.max(1, s * 0.08);
      ctx.beginPath(); ctx.arc(ox, oy, 7.45 * s, 0, Math.PI * 2); ctx.stroke();
      ctx.strokeStyle = 'rgba(169,139,255,.18)'; ctx.lineWidth = 1 * dpr;
      for (const rr of [2.2, 3.6, 5, 6.3]) { ctx.beginPath(); ctx.arc(ox, oy, rr * s, 0, Math.PI * 2); ctx.stroke(); }
      ctx.textAlign = 'center'; ctx.font = `700 ${Math.max(12, s * 0.9)}px 'Pixelify Sans', sans-serif`;
      for (const r of REGIONS) { const [x, y] = toScreen(r.x, r.y); ctx.fillStyle = r.c; ctx.globalAlpha = 0.85; ctx.fillText(r.k, x, y); }
      ctx.globalAlpha = 1;
      // edges
      for (const [a, b] of edges) {
        const on = alloc.has(a.id) && alloc.has(b.id);
        const [x1, y1] = toScreen(a.x, a.y), [x2, y2] = toScreen(b.x, b.y);
        ctx.strokeStyle = on ? '#f4c04e' : 'rgba(150,140,190,.35)';
        ctx.lineWidth = (on ? 0.12 : 0.07) * s;
        ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
      }
      // nodes
      for (const n of nodes) {
        const st = KIND_STYLE[n.kind] || KIND_STYLE.small;
        const [x, y] = toScreen(n.x, n.y); const r = st.r * s;
        if (x < -40 || y < -40 || x > W + 40 || y > H + 40) continue;
        const on = alloc.has(n.id); const avail = canLearn(n);
        ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2);
        ctx.fillStyle = on ? (n.kind === 'small' ? '#c9a2ff' : st.ring) : st.fill; ctx.fill();
        ctx.lineWidth = Math.max(1.2 * dpr, r * 0.28);
        ctx.strokeStyle = on ? '#fff3c4' : avail ? '#ffffff' : st.ring; ctx.globalAlpha = on || avail ? 1 : 0.8; ctx.stroke(); ctx.globalAlpha = 1;
        if (matches.has(n.id)) { ctx.strokeStyle = '#5fd98a'; ctx.lineWidth = 3 * dpr; ctx.beginPath(); ctx.arc(x, y, r + 5 * dpr, 0, Math.PI * 2); ctx.stroke(); }
        if (hover === n) { ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 2 * dpr; ctx.beginPath(); ctx.arc(x, y, r + 3 * dpr, 0, Math.PI * 2); ctx.stroke(); }
        if (s > 34 && n.kind !== 'small' && n.kind !== 'origin') {
          ctx.fillStyle = 'rgba(236,232,247,.85)'; ctx.font = `600 ${Math.min(13, s * 0.3) * dpr / dpr * dpr}px 'IBM Plex Sans Thai', sans-serif`;
          ctx.fillText(n.name, x, y + r + 12 * dpr);
        }
      }
    }

    function nodeAt(cx, cy) {
      const [wx, wy] = toWorld(cx, cy); let best = null, bd = Infinity;
      for (const n of nodes) { const d = Math.hypot(n.x - wx, n.y - wy); if (d < bd) { bd = d; best = n; } }
      const st = KIND_STYLE[best.kind] || KIND_STYLE.small;
      return bd <= Math.max(st.r + 0.08, 9 / view.s) ? best : null;
    }
    function showTip(n, ev) {
      if (!n) { tip.hidden = true; return; }
      const hint = alloc.has(n.id) ? (canUnlearn(n) ? t('click_unlearn') : '') : canLearn(n) ? t('click_learn') : t('must_connect');
      tip.innerHTML = `<div><span class="tt-name k-${n.kind}">${esc(n.name)}</span><span class="tt-kind">${t('legend_' + n.kind) || n.kind}</span></div>` +
        (n.stats || []).map((s) => `<div class="tt-stat">${esc(s)}</div>`).join('') +
        (n.desc || []).filter((d) => !/^Must connect/i.test(d)).map((s) => `<div class="tt-desc">${esc(s)}</div>`).join('') +
        (hint ? `<div class="tt-hint">${hint}</div>` : '');
      tip.hidden = false;
      const x = Math.min(window.innerWidth - tip.offsetWidth - 10, ev.clientX + 18);
      const y = Math.min(window.innerHeight - tip.offsetHeight - 10, ev.clientY + 14);
      tip.style.left = x + 'px'; tip.style.top = y + 'px';
    }
    function updateSummary() {
      const chosen = nodes.filter((n) => alloc.has(n.id) && n !== origin);
      ptsEl.textContent = chosen.length;
      if (!chosen.length) { sumEl.innerHTML = `<p class="muted">${t('none_yet')}</p>`; return; }
      const { list, extra } = sumStats(chosen);
      sumEl.innerHTML = `<ul class="sumlist">${list.map((s) => `<li><span>${esc(s.label)}</span><b>${s.value > 0 ? '+' : ''}${+s.value.toFixed(2)}${s.pct ? '%' : ''}</b></li>`).join('')}</ul>` +
        (extra.length ? `<h3 style="margin-top:14px">Keystones / Effects</h3><ul class="sumlist">${extra.map((e) => `<li><span class="desc">${esc(e)}</span></li>`).join('')}</ul>` : '');
      const ids = [...alloc].filter((i) => i !== origin.id).sort((a, b) => a - b).map((i) => i.toString(36)).join('.');
      const base = location.hash.split('?')[0] || '#/tree';
      history.replaceState(null, '', ids ? `${base}?b=${ids}` : base);
      opts.onChange && opts.onChange(chosen);
    }

    // interaction
    let drag = null; const pointers = new Map(); let pinch = null;
    canvas.addEventListener('pointerdown', (e) => {
      canvas.setPointerCapture(e.pointerId); pointers.set(e.pointerId, [e.offsetX, e.offsetY]);
      if (pointers.size === 2) { const [a, b] = [...pointers.values()]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), s: view.s }; drag = null; }
      else drag = { x: e.clientX, y: e.clientY, vx: view.x, vy: view.y, moved: false };
    });
    canvas.addEventListener('pointermove', (e) => {
      if (pointers.has(e.pointerId)) pointers.set(e.pointerId, [e.offsetX, e.offsetY]);
      if (pinch && pointers.size === 2) { const [a, b] = [...pointers.values()]; view.s = clamp(pinch.s * Math.hypot(a[0] - b[0], a[1] - b[1]) / pinch.d, 6, 140); draw(); return; }
      if (drag) {
        const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
        if (Math.abs(dx) + Math.abs(dy) > 4) { drag.moved = true; canvas.classList.add('dragging'); }
        if (drag.moved) { view.x = drag.vx - dx / view.s; view.y = drag.vy - dy / view.s; draw(); tip.hidden = true; return; }
      }
      const n = nodeAt(e.offsetX, e.offsetY);
      if (n !== hover) { hover = n; draw(); }
      showTip(n, e);
    });
    const end = (e) => {
      pointers.delete(e.pointerId); if (pointers.size < 2) pinch = null;
      canvas.classList.remove('dragging');
      if (drag && !drag.moved) {
        const n = nodeAt(e.offsetX, e.offsetY);
        if (n) { if (canLearn(n)) alloc.add(n.id); else if (canUnlearn(n)) alloc.delete(n.id); draw(); updateSummary(); showTip(n, e); }
      }
      drag = null;
    };
    canvas.addEventListener('pointerup', end); canvas.addEventListener('pointercancel', end);
    canvas.addEventListener('pointerleave', () => { hover = null; tip.hidden = true; draw(); });
    canvas.addEventListener('wheel', (e) => {
      e.preventDefault();
      const [wx, wy] = toWorld(e.offsetX, e.offsetY);
      view.s = clamp(view.s * (e.deltaY < 0 ? 1.15 : 1 / 1.15), 6, 140);
      const [nx, ny] = toWorld(e.offsetX, e.offsetY);
      view.x += wx - nx; view.y += wy - ny; draw();
    }, { passive: false });
    searchEl.addEventListener('input', () => {
      const v = searchEl.value.trim().toLowerCase(); matches = new Set();
      if (v.length > 1) for (const n of nodes) if ((n.name + ' ' + (n.stats || []).join(' ') + ' ' + (n.desc || []).join(' ')).toLowerCase().includes(v)) matches.add(n.id);
      draw();
    });
    root.querySelector('[data-a=fit]').onclick = fit;
    root.querySelector('[data-a=reset]').onclick = () => { alloc = new Set([origin.id]); draw(); updateSummary(); };
    root.querySelector('[data-a=share]').onclick = async (e) => {
      try { await navigator.clipboard.writeText(location.href); e.target.textContent = '✓ ' + t('copied'); setTimeout(() => (e.target.textContent = '🔗 ' + t('share')), 1500); } catch (_) { prompt('URL', location.href); }
    };
    const ro = new ResizeObserver(resize); ro.observe(stage);
    resize(); fit(); updateSummary();
    if (opts.focus) { const f = nodes.find((n) => n.id === opts.focus); if (f) { view.x = f.x; view.y = f.y; view.s = 60; matches = new Set([f.id]); draw(); } }
    return { destroy: () => ro.disconnect(), get allocated() { return nodes.filter((n) => alloc.has(n.id)); } };
  }
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  window.PassiveTree = { mount, sumStats, parseStat };
})();
