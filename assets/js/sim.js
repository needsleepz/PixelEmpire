/* Build simulator: race + level + attributes + passive tree link → stat sheet using verified formulas. */
(async function () {
  const host = document.getElementById('sim'); if (!host) return;
  const { ROOT, esc, store, LANG } = window.PE;
  const [races, tree] = await Promise.all([fetch(`${ROOT}data/races.json`).then((r) => r.json()), fetch(`${ROOT}data/passive_tree.json`).then((r) => r.json())]);
  const A = ['STR', 'DEX', 'INT', 'FAI', 'VIT'];
  const COL = { STR: 'var(--str)', DEX: 'var(--dex)', INT: 'var(--int)', FAI: 'var(--fai)', VIT: 'var(--vit)' };
  const th = LANG === 'th';
  const st = Object.assign({ race: 'Orc', level: 10, attrs: { STR: 5, DEX: 5, INT: 5, FAI: 5, VIT: 5 }, tree: store.get('lastTree', '') || '' }, store.get('sim', {}));
  if (!races.races.some((r) => r.name === st.race)) st.race = (races.races.find((r) => r.name === 'Orc') || races.races[0]).name;
  st.attrs = Object.assign({ STR: 5, DEX: 5, INT: 5, FAI: 5, VIT: 5 }, st.attrs); st.tree = String(st.tree || '');
  host.innerHTML = `
  <section class="win" style="padding:6px"><div class="win-title">${th ? 'ตัวละคร' : 'Character'}</div>
    <label>${th ? 'เผ่า' : 'Race'} <select id="s-race" class="chip" style="width:100%;height:42px">${races.races.map((r) => `<option ${r.name === st.race ? 'selected' : ''}>${esc(r.name)}</option>`).join('')}</select></label>
    <div id="s-race-info" class="tags" style="margin:8px 0 14px"></div>
    <label>${th ? 'เลเวล' : 'Level'} <b id="s-lv"></b><input id="s-level" type="range" min="1" max="200" value="${st.level}" style="width:100%;accent-color:#ecbc4c"></label>
    <div id="s-pts" class="muted" style="font-size:13px"></div>
    <div id="s-attrs" style="margin-top:8px"></div></section>
  <section class="win" style="padding:6px"><div class="win-title">Passive Tree</div>
    <input id="s-tree" class="chip" style="width:100%;height:42px" placeholder="${th ? 'วางลิงก์จากหน้า Passive Tree' : 'Paste a link from the Passive Tree page'}" value="${esc(st.tree)}">
    <p style="margin-top:8px"><a id="s-tree-link" href="../tree/">${th ? 'เปิด Passive Tree' : 'Open the Passive Tree'}</a></p>
    <div id="s-out"></div></section>`;
  const $ = (s) => host.querySelector(s);
  function parse(s) { const m = s.match(/^([+-]?\d+(?:\.\d+)?)(%?)\s+(.+)$/); return m ? { v: parseFloat(m[1]), pct: !!m[2], label: m[3].trim() } : null; }
  function renderAttrs() {
    $('#s-attrs').innerHTML = A.map((a) => `<div style="display:grid;grid-template-columns:48px 1fr 46px;gap:10px;align-items:center;margin:6px 0">
      <b style="color:${COL[a]};font-family:var(--pixel)">${a}</b><input type="range" min="1" max="400" value="${st.attrs[a]}" data-a="${a}" style="accent-color:#ecbc4c"><span style="text-align:right">${st.attrs[a]}</span></div>`).join('');
  }
  function compute() {
    const race = races.races.find((r) => r.name === st.race);
    $('#s-race-info').innerHTML = race.bonuses.map((b) => `<span class="tag">${esc(b)}</span>`).join('');
    $('#s-lv').textContent = st.level;
    const spent = A.reduce((s, a) => s + st.attrs[a] - 5, 0); const avail = 15 + 5 * (st.level - 4);
    $('#s-pts').textContent = th ? `ใช้ ${spent} แต้ม (ประมาณ ${avail} แต้มที่เลเวลนี้)` : `${spent} points spent (about ${avail} available at this level)`;
    const add = new Map(); const put = (label, v, pct) => { const k = (pct ? '%' : '') + label; const c = add.get(k) || { label, pct, v: 0 }; c.v += v; add.set(k, c); };
    const at = { ...st.attrs };
    for (const b of race.bonuses) { const p = parse(b); if (!p) continue; if (A.includes(p.label)) at[p.label] += p.v; else if (p.label === 'All Attributes') A.forEach((a) => (at[a] += p.v)); else put(p.label, p.v, p.pct); }
    const ids = (st.tree.match(/b=([0-9a-z.]+)/) || [])[1]; $('#s-tree-link').href = '../tree/' + (ids ? `?b=${ids}` : ''); const set = new Set(ids ? ids.split('.').map((s) => parseInt(s, 36)) : []);
    const picked = tree.nodes.filter((n) => set.has(n.id));
    for (const n of picked) for (const s of n.stats) { const p = parse(s); if (!p) continue; if (A.includes(p.label)) at[p.label] += p.v; else put(p.label, p.v, p.pct); }
    const pct = (k) => (add.get('%' + k)?.v || 0) / 100;
    const baseHP = 108 + 12 * st.level, baseMP = 56 + 4 * st.level;
    const kpi = [
      ['Max HP', Math.floor((baseHP + 3 * at.STR + 15 * at.VIT) * (1 + pct('Max HP')))],
      ['Max MP', Math.floor((baseMP + 4 * at.INT + 2 * at.FAI) * (1 + pct('Max MP')))],
      ['Armor', Math.floor((0.5 * at.STR + 0.3 * at.VIT) * (1 + pct('Armor')))],
      ['Crit Chance', (5 + 0.1 * at.DEX + (add.get('%Crit Chance')?.v || 0)).toFixed(1) + '%'],
      ['Attack Speed', '+' + (0.3 * at.DEX + (add.get('%Attack Speed')?.v || 0)).toFixed(1) + '%'],
      ['Evasion', at.DEX + (add.get('Evasion')?.v || 0)],
      ['CD Reduction', (0.2 * at.INT + (add.get('%CD Reduction')?.v || 0)).toFixed(1) + '%'],
      ['All Resistances', (0.2 * at.FAI + (add.get('%All Resistances')?.v || 0)).toFixed(1) + '%'],
      ['HP Regen/s', (0.1 * at.VIT + (add.get('HP Regen/s')?.v || 0)).toFixed(1)],
    ];
    $('#s-out').innerHTML = `<ul class="sum">${kpi.map(([k, v]) => `<li><span>${k}</span><b>${v}</b></li>`).join('')}</ul>
      <h3 style="margin-top:14px">${th ? 'โบนัสอื่นๆ' : 'Other bonuses'}</h3><ul class="sum">${[...add.values()].filter((c) => !/^(Max HP|Max MP|Armor|Crit Chance|Attack Speed|Evasion|CD Reduction|All Resistances|HP Regen\/s)$/.test(c.label)).map((c) => `<li><span>${esc(c.label)}</span><b>${c.v > 0 ? '+' : ''}${+c.v.toFixed(2)}${c.pct ? '%' : ''}</b></li>`).join('')}</ul>
      <p class="muted" style="font-size:13px;margin-top:10px">${picked.length} passive nodes · ${th ? 'สูตร HP/MP ตามเลเวลยืนยันที่ Lv 4–5 แล้ว ช่วงอื่นเป็นค่าประมาณ' : 'HP/MP per level verified at Lv 4–5; other levels are extrapolated.'}</p>`;
    store.set('sim', st);
  }
  $('#s-race').onchange = (e) => { st.race = e.target.value; compute(); };
  $('#s-level').oninput = (e) => { st.level = +e.target.value; compute(); };
  $('#s-attrs').oninput = (e) => { const a = e.target.dataset.a; if (!a) return; st.attrs[a] = +e.target.value; e.target.nextElementSibling.textContent = e.target.value; compute(); };
  $('#s-tree').oninput = (e) => { st.tree = e.target.value; compute(); };
  renderAttrs(); compute();
})();
