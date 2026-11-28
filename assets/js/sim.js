/* Build simulator: race + class + level + attributes + passive tree link + ascendancy nodes → stat sheet using verified formulas. */
(async function () {
  const host = document.getElementById('sim'); if (!host) return;
  const { ROOT, esc, store, LANG } = window.PE;
  const J = (f) => fetch(`${ROOT}data/${f}`).then((r) => r.json());
  const JL = (f) => (LANG === 'th' ? J('th/' + f).catch(() => J(f)) : J(f));
  const [races, tree, classes, asc, ascL] = await Promise.all([J('races.json'), J('passive_tree.json'), J('classes.json'), J('ascendancy.json'), JL('ascendancy.json')]);
  const ASC_LV = [35, 50, 60, 70], NODE_COST = (asc.rules && asc.rules.node_cost) || 2;
  const A = ['STR', 'DEX', 'INT', 'FAI', 'VIT'];
  const COL = { STR: 'var(--str)', DEX: 'var(--dex)', INT: 'var(--int)', FAI: 'var(--fai)', VIT: 'var(--vit)' };
  const th = LANG === 'th';
  const st = Object.assign({ race: 'Orc', cls: 'Novice', asc: [], level: 10, attrs: { STR: 5, DEX: 5, INT: 5, FAI: 5, VIT: 5 }, tree: store.get('lastTree', '') || '' }, store.get('sim', {}));
  if (!races.races.some((r) => r.name === st.race)) st.race = (races.races.find((r) => r.name === 'Orc') || races.races[0]).name;
  if (!classes.classes.some((c) => c.name === st.cls)) st.cls = 'Novice'; st.asc = Array.isArray(st.asc) ? st.asc.filter((i) => Number.isInteger(i)) : [];
  st.attrs = Object.assign({ STR: 5, DEX: 5, INT: 5, FAI: 5, VIT: 5 }, st.attrs); st.tree = String(st.tree || '');
  host.innerHTML = `
  <section class="win" style="padding:6px"><div class="win-title">${th ? 'ตัวละคร' : 'Character'}</div>
    <label>${th ? 'เผ่า' : 'Race'} <select id="s-race" class="chip" style="width:100%;height:42px">${races.races.map((r) => `<option ${r.name === st.race ? 'selected' : ''}>${esc(r.name)}</option>`).join('')}</select></label>
    <div id="s-race-info" class="tags" style="margin:8px 0 14px"></div>
    <label>${th ? 'อาชีพ' : 'Class'} <select id="s-cls" class="chip" style="width:100%;height:42px">${classes.classes.map((c) => `<option value="${esc(c.name)}" ${c.name === st.cls ? 'selected' : ''}>${esc(c.name)}${c.main_stat !== '-' ? ' (' + c.main_stat + ')' : ''}</option>`).join('')}</select></label>
    <div id="s-cls-info" class="muted" style="font-size:13px;margin:6px 0 14px"></div>
    <label>${th ? 'เลเวล' : 'Level'} <b id="s-lv"></b><input id="s-level" type="range" min="1" max="${Math.max(1, (await J('levels.json').catch(() => ({}))).max_level || 100)}" value="${st.level}" style="width:100%;accent-color:#ecbc4c"></label>
    <div id="s-pts" class="muted" style="font-size:13px"></div>
    <div id="s-attrs" style="margin-top:8px"></div></section>
  <section class="win" style="padding:6px"><div class="win-title">Passive Tree</div>
    <input id="s-tree" class="chip" style="width:100%;height:42px" placeholder="${th ? 'วางลิงก์จากหน้า Passive Tree' : 'Paste a link from the Passive Tree page'}" value="${esc(st.tree)}">
    <p style="margin-top:8px"><a id="s-tree-link" href="../tree/">${th ? 'เปิด Passive Tree' : 'Open the Passive Tree'}</a></p>
    <div id="s-out"></div></section>
  <section class="win" style="padding:6px"><div class="win-title">${th ? 'แอสเซนแดนซี' : 'Ascendancy'}</div>
    <div id="s-asc-pts" class="muted" style="font-size:13px"></div><div id="s-asc" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:6px;margin-top:8px"></div>
    <div id="s-asc-out"></div></section>`;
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
    const cls = classes.classes.find((c) => c.name === st.cls); const main = A.includes(cls.main_stat) ? cls.main_stat : null;
    const ai = asc.classes.findIndex((c) => c.name === st.cls); const ac = ai >= 0 ? asc.classes[ai] : null, acL = ai >= 0 ? (ascL.classes && ascL.classes[ai]) || ac : null;
    const reqLv = cls.tier === 2 ? 35 : cls.tier === 1 ? 10 : 1;
    $('#s-cls-info').textContent = (st.level < reqLv ? (th ? `ต้องการ Lv ${reqLv} · ` : `Needs Lv ${reqLv} · `) : '') + (main ? (th ? `สเตตัสหลัก ${main}: +0.5 พลัง และ +1% ดาเมจอาวุธต่อแต้ม` : `Main stat ${main}: +0.5 power and +1% weapon damage per point`) : (th ? 'ยังไม่มีสเตตัสหลัก' : 'No main stat yet')) + (th ? ' · เปลี่ยนอาชีพจะรีเซ็ตแต้มสเตตัส' : ' · changing class resets attribute points');
    const ascPts = ASC_LV.filter((l) => st.level >= l).length * 2, maxNodes = Math.floor(ascPts / NODE_COST);
    if (!ac) st.asc = []; else { st.asc = st.asc.filter((i) => i >= 0 && i < ac.nodes.length).slice(0, maxNodes); }
    $('#s-asc-pts').textContent = !ac ? (th ? 'เลือกอาชีพขั้นสูง (Lv 35+) เพื่อใช้แต้มแอสเซนแดนซี' : 'Pick an advanced class (Lv 35+) to spend ascendancy points')
      : (th ? `ใช้ ${st.asc.length * NODE_COST} / ${ascPts} แต้ม (+2 ที่ Lv 35/50/60/70, โหนดละ ${NODE_COST})` : `${st.asc.length * NODE_COST} / ${ascPts} points spent (+2 at Lv 35/50/60/70, ${NODE_COST} per node)`);
    $('#s-asc').innerHTML = ac ? ac.nodes.map((n, i) => { const on = st.asc.includes(i), nl = (acL.nodes && acL.nodes[i]) || n, dis = !on && st.asc.length >= maxNodes;
      return `<button type="button" class="chip" data-n="${i}" aria-pressed="${on}" ${dis ? 'disabled' : ''} title="${esc(nl.summary || '')}" style="text-align:left;padding:6px;min-height:42px;${on ? 'outline:2px solid #ecbc4c;' : ''}${dis ? 'opacity:.5;' : ''}"><b style="font-size:13px">${esc(nl.name)}</b><br><span class="muted" style="font-size:12px">${esc(nl.summary || '')}</span></button>`; }).join('') : '';
    const at = { ...st.attrs };
    for (const b of race.bonuses) { const p = parse(b); if (!p) continue; if (A.includes(p.label)) at[p.label] += p.v; else if (p.label === 'All Attributes') A.forEach((a) => (at[a] += p.v)); else put(p.label, p.v, p.pct); }
    const ids = (st.tree.match(/b=([0-9a-z.]+)/) || [])[1]; $('#s-tree-link').href = '../tree/' + (ids ? `?b=${ids}` : ''); const set = new Set(ids ? ids.split('.').map((s) => parseInt(s, 36)) : []);
    const picked = tree.nodes.filter((n) => set.has(n.id));
    for (const n of picked) for (const s of n.stats) { const p = parse(s); if (!p) continue; if (A.includes(p.label)) at[p.label] += p.v; else put(p.label, p.v, p.pct); }
    const ascPicked = ac ? st.asc.map((i) => ac.nodes[i]) : [];
    for (const n of ascPicked) for (const x of n.stats || []) { const p = parse(x); if (!p) continue; if (A.includes(p.label)) at[p.label] += p.v; else put(p.label, p.v, p.pct); }
    $('#s-asc-out').innerHTML = ascPicked.length ? `<h3 style="margin-top:14px">${th ? 'โหนดที่เลือก' : 'Chosen nodes'}</h3><ul class="sum">${st.asc.map((i) => { const n = ac.nodes[i], nl = (acL.nodes && acL.nodes[i]) || n; return `<li><span>${esc(nl.name)}</span><b>${esc((n.stats && n.stats.length ? n.stats.join(', ') : nl.summary) || '')}</b></li>`; }).join('')}</ul>` : '';
    const pct = (k) => (add.get('%' + k)?.v || 0) / 100;
    const baseHP = 108 + 12 * st.level, baseMP = 56 + 4 * st.level;
    const kpi = [
      ...(main ? [['Power', +(0.5 * at[main]).toFixed(1)], ['Weapon Damage', '+' + (1 * at[main] + (add.get('%Weapon Damage')?.v || 0)).toFixed(0) + '%']] : []),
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
      <h3 style="margin-top:14px">${th ? 'โบนัสอื่นๆ' : 'Other bonuses'}</h3><ul class="sum">${[...add.values()].filter((c) => !/^(Max HP|Max MP|Armor|Weapon Damage|Crit Chance|Attack Speed|Evasion|CD Reduction|All Resistances|HP Regen\/s)$/.test(c.label)).map((c) => `<li><span>${esc(c.label)}</span><b>${c.v > 0 ? '+' : ''}${+c.v.toFixed(2)}${c.pct ? '%' : ''}</b></li>`).join('')}</ul>
      <p class="muted" style="font-size:13px;margin-top:10px">${picked.length} passive nodes · ${ascPicked.length} ascendancy nodes · ${th ? 'สูตร HP/MP ตามเลเวลยืนยันที่ Lv 4–5 แล้ว ช่วงอื่นเป็นค่าประมาณ' : 'HP/MP per level verified at Lv 4–5; other levels are extrapolated.'}</p>`;
    store.set('sim', st);
  }
  $('#s-race').onchange = (e) => { st.race = e.target.value; compute(); };
  $('#s-cls').onchange = (e) => { st.cls = e.target.value; st.asc = []; A.forEach((a) => (st.attrs[a] = 5)); renderAttrs(); compute(); };
  $('#s-asc').onclick = (e) => { const b = e.target.closest('button[data-n]'); if (!b || b.disabled) return; const i = +b.dataset.n; st.asc = st.asc.includes(i) ? st.asc.filter((x) => x !== i) : [...st.asc, i]; compute(); };
  $('#s-level').oninput = (e) => { st.level = +e.target.value; compute(); };
  $('#s-attrs').oninput = (e) => { const a = e.target.dataset.a; if (!a) return; st.attrs[a] = +e.target.value; e.target.nextElementSibling.textContent = e.target.value; compute(); };
  $('#s-tree').oninput = (e) => { st.tree = e.target.value; compute(); };
  renderAttrs(); compute();
})();
