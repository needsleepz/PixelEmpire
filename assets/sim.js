/* Build simulator: race + attributes + passive tree → combined stat sheet.
   Formulas come from data/stats.json ("formulas"); until a formula is known the
   simulator shows the raw additive bonuses so players can still compare builds. */
(function () {
  const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const ATTRS = ['STR', 'DEX', 'INT', 'FAI', 'VIT'];

  async function mount(main, load) {
    const [races, stats, tree] = await Promise.all([load('races'), load('stats'), load('passive_tree')]);
    const st = { race: races ? races.races[0].name : '', level: 1, attrs: { STR: 5, DEX: 5, INT: 5, FAI: 5, VIT: 5 }, treeIds: '' };
    try { Object.assign(st, JSON.parse(localStorage.getItem('sim') || '{}')); } catch (_) { /* ignore */ }
    const save = () => { try { localStorage.setItem('sim', JSON.stringify(st)); } catch (_) { /* ignore */ } };

    main.innerHTML = `<h1>🧪 ${t('nav_sim')}</h1>
      <p class="lead">${LANG === 'th' ? 'เลือกเผ่า แจกแต้มสเตตัส และวางลิงก์ Passive Tree เพื่อดูผลรวมของ Build' : 'Pick a race, spend attribute points and paste a Passive Tree link to see the combined result.'}</p>
      <div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(300px,1fr))">
        <section class="card">
          <h3>${t('nav_races')}</h3>
          <select id="sim-race" style="width:100%">${(races ? races.races : []).map((r) => `<option ${r.name === st.race ? 'selected' : ''}>${esc(r.name)}</option>`).join('')}</select>
          <div id="sim-race-info" class="sub" style="margin-top:8px"></div>
          <h3 style="margin-top:14px">${t('level')}: <span id="lv-v"></span></h3>
          <input id="sim-level" type="range" min="1" max="200" value="${st.level}">
          <h3 style="margin-top:14px">Attributes</h3>
          <div id="sim-attrs"></div>
        </section>
        <section class="card">
          <h3>🌌 Passive Tree</h3>
          <input id="sim-tree" class="input" style="width:100%" placeholder="${LANG === 'th' ? 'วางลิงก์จากหน้า Passive Tree' : 'Paste a link from the Passive Tree page'}" value="${esc(st.treeIds)}">
          <div class="sub" style="margin-top:6px"><a href="#/tree">${t('open_tree')} →</a></div>
          <h3 style="margin-top:14px">${t('summary')}</h3>
          <div id="sim-out"></div>
        </section>
      </div>`;

    const raceSel = main.querySelector('#sim-race');
    const attrsEl = main.querySelector('#sim-attrs');
    function renderAttrs() {
      attrsEl.innerHTML = ATTRS.map((a) => `<div class="row" style="justify-content:space-between;margin:6px 0">
        <b style="width:44px;color:var(--${a === 'VIT' ? 'red' : a.toLowerCase()})">${a}</b>
        <input type="range" min="1" max="500" value="${st.attrs[a]}" data-a="${a}" style="flex:1">
        <span style="width:42px;text-align:right">${st.attrs[a]}</span></div>`).join('');
    }
    function compute() {
      const out = new Map();
      const add = (label, v, pct) => { const k = (pct ? '% ' : '') + label; const c = out.get(k) || { label, pct, value: 0 }; c.value += v; out.set(k, c); };
      const race = races && races.races.find((r) => r.name === st.race);
      main.querySelector('#sim-race-info').innerHTML = race ? `${(race.bonuses || []).map((b) => `<span class="chip stat">${esc(b)}</span>`).join(' ')}${race.passive ? `<div style="margin-top:6px"><b>${esc(race.passive.name)}</b>: ${esc(race.passive.desc)}</div>` : ''}` : '';
      for (const a of ATTRS) add(a, st.attrs[a], false);
      if (race) for (const b of race.bonuses || []) { const p = PassiveTree.parseStat(b); if (p.value != null) add(p.label, p.value, p.pct); }
      const ids = (st.treeIds.match(/b=([0-9a-z.]+)/) || [])[1];
      let picked = [];
      if (tree && ids) { const set = new Set(ids.split('.').map((s) => parseInt(s, 36))); picked = tree.nodes.filter((n) => set.has(n.id)); }
      const { list, extra } = PassiveTree.sumStats(picked);
      for (const s of list) add(s.label, s.value, s.pct);
      const f = (stats && stats.formulas) || {};
      const derived = Object.entries(f).map(([k, fn]) => { try { return [k, Function('a', 'lv', `return (${fn});`)(st.attrs, st.level)]; } catch (_) { return [k, '?']; } });
      main.querySelector('#sim-out').innerHTML =
        (derived.length ? `<div class="kpis">${derived.map(([k, v]) => `<div class="kpi"><b>${typeof v === 'number' ? +v.toFixed(1) : v}</b><span>${esc(k)}</span></div>`).join('')}</div>` : '') +
        `<ul class="sumlist" style="margin-top:10px">${[...out.values()].sort((a, b) => a.label.localeCompare(b.label)).map((s) => `<li><span>${esc(s.label)}</span><b>${s.value > 0 ? '+' : ''}${+s.value.toFixed(2)}${s.pct ? '%' : ''}</b></li>`).join('')}</ul>` +
        (extra.length ? `<ul class="sumlist">${extra.map((e) => `<li><span class="desc">${esc(e)}</span></li>`).join('')}</ul>` : '') +
        `<p class="note">${picked.length} passive nodes · ${LANG === 'th' ? 'สูตรคำนวณจริงจะเพิ่มเมื่อเก็บข้อมูลครบ' : 'Exact game formulas are added as they are measured.'}</p>`;
      main.querySelector('#lv-v').textContent = st.level;
      save();
    }
    raceSel.onchange = () => { st.race = raceSel.value; compute(); };
    main.querySelector('#sim-level').oninput = (e) => { st.level = +e.target.value; compute(); };
    attrsEl.oninput = (e) => { const a = e.target.dataset.a; if (!a) return; st.attrs[a] = +e.target.value; e.target.nextElementSibling.textContent = e.target.value; compute(); };
    main.querySelector('#sim-tree').oninput = (e) => { st.treeIds = e.target.value; compute(); };
    renderAttrs(); compute();
  }
  window.Simulator = { mount };
})();
