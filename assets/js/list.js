/* List pages: chip filters (state in URL), text filter, sortable tables, achievement checklist. */
(function () {
  const params = new URLSearchParams(location.search);
  document.querySelectorAll('[data-filter]').forEach((bar) => {
    const key = bar.dataset.filter;
    const sel = bar.dataset.target === 'section' ? 'section[data-base]' : bar.dataset.target === 'tr' ? 'tbody tr' : '.grid > [data-' + key + ']';
    const items = [...document.querySelectorAll(sel)];
    const count = bar.querySelector('[data-count]');
    function apply(v) {
      bar.querySelectorAll('.chip').forEach((c) => c.setAttribute('aria-pressed', c.dataset.v === v));
      let n = 0;
      items.forEach((it) => { const ok = !v || (it.dataset[key] ?? it.dataset.base) === v; it.hidden = !ok; n += ok; });
      if (count) count.textContent = `${n} / ${items.length}`;
      const u = new URL(location); v ? u.searchParams.set(key, v) : u.searchParams.delete(key); history.replaceState(null, '', u);
    }
    bar.addEventListener('click', (e) => { const c = e.target.closest('.chip'); if (c) apply(c.dataset.v); });
    apply(params.get(key) || '');
  });
  const q = document.querySelector('[data-q]');
  if (q) {
    const items = [...document.querySelectorAll('[data-text]')]; const count = document.querySelector('[data-count]');
    const run = () => { const v = q.value.trim().toLowerCase(); let n = 0; items.forEach((it) => { const ok = !v || it.dataset.text.includes(v) || it.textContent.toLowerCase().includes(v); it.hidden = !ok; n += ok; }); count.textContent = `${n} / ${items.length}`; };
    q.addEventListener('input', run); run();
  }
  document.querySelectorAll('table[data-sortable]').forEach((tb) => {
    tb.querySelectorAll('th').forEach((th, i) => th.addEventListener('click', () => {
      const asc = th.getAttribute('aria-sort') !== 'ascending';
      tb.querySelectorAll('th').forEach((x) => x.removeAttribute('aria-sort')); th.setAttribute('aria-sort', asc ? 'ascending' : 'descending');
      const rows = [...tb.tBodies[0].rows];
      const val = (r) => { const t = r.cells[i].textContent.trim(); const n = parseFloat(t.replace(/[^\d.-]/g, '')); return isNaN(n) ? t.toLowerCase() : n; };
      rows.sort((a, b) => (val(a) > val(b) ? 1 : -1) * (asc ? 1 : -1)); rows.forEach((r) => tb.tBodies[0].appendChild(r));
    }));
  });
  const done = PE.store.get('ach', {});
  document.querySelectorAll('[data-ach]').forEach((cb) => { cb.checked = !!done[cb.dataset.ach]; cb.addEventListener('change', () => { done[cb.dataset.ach] = cb.checked; PE.store.set('ach', done); }); });
})();
