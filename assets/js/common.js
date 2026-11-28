/* Shared behaviour: Ctrl+K search palette, game-style tooltips, recent pages. */
(function () {
  const ROOT = document.body.dataset.root || '';
  const LANG = document.body.dataset.lang || 'en';
  const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const store = { get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch (_) { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (_) { /* private mode */ } } };
  window.PE = { ROOT, LANG, esc, store };

  /* ---- search palette ---- */
  const pal = document.getElementById('palette');
  const input = pal.querySelector('input');
  const list = pal.querySelector('ul');
  let index = null; let sel = 0; let hits = [];
  async function loadIndex() { if (!index) index = await fetch(`${ROOT}assets/search-${LANG}.json`).then((r) => r.json()).catch(() => []); return index; }
  function norm(s) { return s.toLowerCase().normalize('NFKD'); }
  function score(item, q) {
    const n = norm(item[0]); if (n === q) return 100; if (n.startsWith(q)) return 80; if (n.includes(q)) return 60;
    if (norm(item[1]).includes(q)) return 30;
    let i = 0; for (const ch of n) if (ch === q[i]) i++; return i === q.length ? 10 : 0; // fuzzy subsequence
  }
  function render() {
    const q = norm(input.value.trim());
    hits = q ? index.map((it) => [score(it, q), it]).filter((x) => x[0] > 0).sort((a, b) => b[0] - a[0]).slice(0, 40).map((x) => x[1]) : index.filter((x) => !x[1]);
    sel = 0;
    list.innerHTML = hits.map((h, i) => `<li><a href="${ROOT}${LANG}/${h[2]}" aria-selected="${i === 0}"><img class="pix" src="${ROOT}assets/ui/hud/${h[3]}.png" alt="">${esc(h[0])}<small>${esc(h[1])}</small></a></li>`).join('') ||
      `<li class="muted" style="padding:10px">${LANG === 'th' ? 'ไม่พบผลลัพธ์ ลองคำอื่น' : 'No matches. Try another word.'}</li>`;
  }
  async function open() { await loadIndex(); pal.hidden = false; input.value = ''; render(); input.focus(); }
  function close() { pal.hidden = true; input.blur(); } // a focused hidden input would swallow the '/' shortcut
  document.addEventListener('click', (e) => { if (e.target.closest('[data-open-search]')) { e.preventDefault(); open(); } else if (e.target === pal) close(); });
  input.addEventListener('input', render);
  input.addEventListener('keydown', (e) => {
    const a = [...list.querySelectorAll('a')];
    if ((e.key === 'ArrowDown' || e.key === 'ArrowUp') && a.length) { e.preventDefault(); sel = (sel + (e.key === 'ArrowDown' ? 1 : -1) + a.length) % a.length; a.forEach((x, i) => x.setAttribute('aria-selected', i === sel)); a[sel]?.scrollIntoView({ block: 'nearest' }); }
    if (e.key === 'Enter' && a[sel]) location.href = a[sel].href;
    if (e.key === 'Escape') close();
  });
  document.addEventListener('keydown', (e) => {
    const typing = /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName);
    if ((e.key === 'k' && (e.ctrlKey || e.metaKey)) || (e.key === '/' && !typing)) { e.preventDefault(); open(); }
    if (e.key === 'Escape' && !pal.hidden) close();
  });
  const qp = new URLSearchParams(location.search).get('q');
  if (qp) open().then(() => { input.value = qp; render(); });

  /* ---- game-style tooltip: any element with data-tip='{"n":..,"k":..,"s":[..],"d":[..]}' ---- */
  const tt = document.getElementById('tt');
  window.PE.showTip = function (data, x, y) {
    if (!data) { tt.hidden = true; return; }
    tt.innerHTML = `<div class="n" style="color:${data.c || 'var(--gold)'}">${esc(data.n)} ${data.k ? `<span class="k">${esc(data.k)}</span>` : ''}</div>` +
      (data.s || []).map((s) => `<div class="s">${esc(s)}</div>`).join('') + (data.d || []).map((s) => `<div class="d">${esc(s)}</div>`).join('') + (data.h ? `<div class="h">${esc(data.h)}</div>` : '');
    tt.hidden = false;
    const r = tt.getBoundingClientRect();
    tt.style.left = Math.max(8, Math.min(innerWidth - r.width - 8, x + 18)) + 'px';
    tt.style.top = Math.max(8, Math.min(innerHeight - r.height - 8, y + 16)) + 'px';
  };
  document.addEventListener('mouseover', (e) => { const el = e.target.closest('[data-tip]'); if (el) PE.showTip(JSON.parse(el.dataset.tip), e.clientX, e.clientY); });
  document.addEventListener('mouseout', (e) => { if (e.target.closest('[data-tip]')) tt.hidden = true; });

  /* ---- recently viewed ---- */
  const h1 = document.querySelector('h1');
  if (!document.body.classList.contains('home') && h1) {
    const rec = store.get('recent', []).filter((r) => r.u !== location.pathname);
    rec.unshift({ u: location.pathname, t: h1.textContent.trim() });
    store.set('recent', rec.slice(0, 8));
  }
  const recent = document.getElementById('recent');
  if (recent) {
    const rec = store.get('recent', []).filter((r) => r.u.includes(`/${LANG}/`));
    if (rec.length) { recent.hidden = false; recent.querySelector('.grid').innerHTML = rec.map((r) => `<a class="card" style="padding:12px 14px;font-weight:800" href="${esc(r.u)}">${esc(r.t)}</a>`).join(''); }
  }
})();
