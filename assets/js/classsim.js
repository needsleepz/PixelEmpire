/* Class & skill rotation simulator. Data is embedded by tools/pages/classsim.py (#csim-data).
   Stat formulas follow assets/js/sim.js (verified at low level); skill damage multipliers are estimates. */
(function () {
  const host = document.getElementById('csim'); const blob = document.getElementById('csim-data');
  if (!host || !blob) return;
  const { ROOT, esc, store } = window.PE;
  const DATA = JSON.parse(blob.textContent); const L = DATA.i18n;
  const fmt = (s, o) => s.replace(/\{(\w+)\}/g, (_, k) => o[k]);
  const A = ['STR', 'DEX', 'INT', 'FAI', 'VIT'];
  const COL = { STR: 'var(--str)', DEX: 'var(--dex)', INT: 'var(--int)', FAI: 'var(--fai)', VIT: 'var(--vit)' };
  const PAL = ['#ecbc4c', '#86adff', '#6fe39a', '#ff7b7b', '#b57bff', '#ff9a3c', '#ff8fb0', '#5fd6d6'];
  const MINLV = { 0: 1, 1: 10, 2: 35 };
  const nf = (v, d = 0) => Number(v).toLocaleString(undefined, { maximumFractionDigits: d, minimumFractionDigits: d });

  const st = Object.assign({ cls: 'Warrior', race: 'Orc', level: 40, attrs: { STR: 40, DEX: 5, INT: 5, FAI: 5, VIT: 20 },
    secs: 60, atk: 11, wspd: 1, regen: 2, gcd: 0.5, basic: true, rot: {}, mult: {} }, store.get('classsim', {}));
  if (!DATA.classes.some((c) => c.name === st.cls)) st.cls = DATA.classes[0].name;
  if (!DATA.races.some((r) => r.name === st.race)) { // TH names are "Orc (ออร์ค)"; storage is shared across languages
    const base = String(st.race).split(' (')[0]; st.race = (DATA.races.find((r) => r.name.split(' (')[0] === base) || DATA.races[0]).name;
  }
  st.attrs = Object.assign({ STR: 5, DEX: 5, INT: 5, FAI: 5, VIT: 5 }, st.attrs); st.rot = st.rot || {}; st.mult = st.mult || {};

  /* ---------- parsing skill text ---------- */
  const DMG_VERB = /damage|burn|explod|strike|hit|cleave|arrow|lightning|slash|blast|stomp|smite|meteor|freez|cut|backstab|dash|curse|pillar|volley|breath|wave|spin|bash|slam|stab|bolt|flame|crash/i;
  function parseMult(s) {
    const d = s.pdesc || s.desc || ''; // pdesc: English text embedded on translated pages
    const m = d.match(/(?:^|[^+\d])(\d+)%\s*(?:[a-z]+\s)?damage(?!\s*taken)/i);
    if (m) {
      let v = +m[1];
      const c = d.match(/(\d+)\s+(?:[a-z]+\s){0,2}?(?:arrows|volleys|cuts|stars|pillars|copies|bats|hits|strikes)/i);
      if (c && /each/i.test(d)) v *= +c[1];
      return { v, src: 'parsed' };
    }
    if (s.mp != null && DMG_VERB.test(s.name + ' ' + d)) return { v: Math.round((100 + 5 * s.mp) / 10) * 10, src: 'auto' };
    return { v: 0, src: 'auto' };
  }
  const BUFF = [[/attack speed up\s*(\d+)%/gi, 'as'], [/\battack up\s*(\d+)%/gi, 'dmg'], [/magic power up\s*(\d+)%/gi, 'dmg'],
    [/damage \+(\d+)%/gi, 'dmg'], [/critical chance \+(\d+)%/gi, 'cc'], [/critical damage \+(\d+)%/gi, 'cd']];
  function parseBuffs(s) {
    const out = [];
    for (const sent of (s.pdesc || s.desc || '').split(/\.\s/)) {
      const dur = +((sent.match(/for (\d+(?:\.\d+)?)s\b/) || [])[1] || 5);
      for (const clause of sent.split(';')) {
        if (/pets?\b/i.test(clause) && !/you and/i.test(clause)) continue;
        if (/enem|foes/i.test(clause) && /down/i.test(clause) && !/you|party|allies/i.test(clause)) continue;
        for (const [re, k] of BUFF) for (const m of clause.matchAll(re)) out.push({ k, v: +m[1], dur });
      }
    }
    return out;
  }
  function skillList(cls, race) {
    const list = cls.skills.map((s) => ({ ...s, id: s.name, locked: s.level && st.level < s.level }));
    if (race.skill && race.skill.mp != null && race.skill.cd != null) list.push({ ...race.skill, id: 'race:' + race.skill.name, key: 'G', race: true, slug: '', img: false });
    for (const s of list) { s.auto = parseMult(s); s.buffs = parseBuffs(s); s.mult = st.mult[s.id] ?? s.auto.v; }
    const saved = st.rot[cls.name] || [];
    list.sort((a, b) => { const ia = saved.findIndex((x) => x.id === a.id), ib = saved.findIndex((x) => x.id === b.id); return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib); });
    for (const s of list) { const sv = saved.find((x) => x.id === s.id); s.on = sv ? sv.on : s.mult > 0 || s.buffs.length > 0; }
    return list;
  }

  /* ---------- stats (formulas from sim.js / data/stats.json) ---------- */
  function statsFor(race) {
    const at = { ...st.attrs }; const add = {};
    for (const b of race.pbonuses || race.bonuses) {
      const m = b.match(/^([+-]?\d+(?:\.\d+)?)(%?)\s+(.+)$/); if (!m) continue;
      const v = +m[1], label = m[3].trim();
      if (A.includes(label)) at[label] += v; else if (label === 'All Attributes') A.forEach((a) => (at[a] += v)); else add[(m[2] ? '%' : '') + label] = (add[(m[2] ? '%' : '') + label] || 0) + v;
    }
    const g = (k) => add[k] || 0;
    return {
      at, maxMP: Math.floor((56 + 4 * st.level + 4 * at.INT + 2 * at.FAI) * (1 + g('%Max MP') / 100)),
      cdr: Math.min(90, 0.2 * at.INT + g('%CD Reduction')), cc: 5 + 0.1 * at.DEX + g('%Crit Chance'), cd: 150 + g('%Critical Damage'),
      as: 0.3 * at.DEX + g('%Attack Speed'), dmg: g('%Damage'),
    };
  }

  /* ---------- simulation ---------- */
  function simulate(skills, S) {
    const dt = 0.05, T = Math.max(5, Math.min(600, st.secs));
    let mp = S.maxMP, busy = 0, swing = 0; const cdEnd = {}; const buffs = new Map();
    const res = { casts: [], hits: [], mp: [], starve: [], dmg: { basic: 0 }, n: { basic: 0 }, buffWin: [] };
    skills.forEach((s) => { res.dmg[s.id] = 0; res.n[s.id] = 0; });
    const bsum = (k) => { let v = 0; for (const b of buffs.values()) if (b.k === k) v += b.v; return v; };
    const hit = (mult) => {
      const cc = Math.min(100, S.cc + bsum('cc')) / 100, cd = (S.cd + bsum('cd')) / 100;
      return st.atk * (mult / 100) * (1 + (S.dmg + bsum('dmg')) / 100) * (1 + cc * (cd - 1));
    };
    const ready = skills.filter((s) => s.on && !s.locked);
    let starving = false;
    for (let i = 0, t = 0; t < T; i++, t = i * dt) {
      mp = Math.min(S.maxMP, mp + S.maxMP * (st.regen / 100) * dt);
      for (const [k, b] of buffs) if (b.end <= t) buffs.delete(k);
      if (i % 5 === 0) res.mp.push([t, mp]);
      if (t >= busy) {
        let cast = null, wantMp = false;
        for (const s of ready) { if ((cdEnd[s.id] || 0) > t + 1e-9) continue; if (mp + 1e-9 < s.mp) { wantMp = true; continue; } cast = s; break; }
        if (cast) {
          mp -= cast.mp; cdEnd[cast.id] = t + cast.cd * (1 - S.cdr / 100); busy = t + st.gcd;
          for (const b of cast.buffs) { buffs.set(cast.id + b.k, { k: b.k, v: b.v, end: t + b.dur }); res.buffWin.push([cast.id, t, Math.min(T, t + b.dur)]); }
          const d = cast.mult > 0 ? hit(cast.mult) : 0; res.dmg[cast.id] += d; res.n[cast.id]++; res.casts.push([cast.id, t]);
        }
        if (wantMp && !cast && !starving) res.starve.push(t);
        starving = wantMp && !cast;
      }
      if (st.basic && t >= busy && t >= swing) {
        const d = hit(100); res.dmg.basic += d; res.n.basic++; res.hits.push(t);
        swing = t + 1 / (st.wspd * (1 + (S.as + bsum('as')) / 100));
      }
    }
    res.mp.push([T, mp]); res.T = T;
    res.total = Object.values(res.dmg).reduce((a, b) => a + b, 0);
    return res;
  }

  /* ---------- UI ---------- */
  const opt = (arr, cur) => arr.map((x) => `<option value="${esc(x.name)}" ${x.name === cur ? 'selected' : ''}>${esc(x.name)}${x.rarity ? ' · ' + esc(x.rarity) : ''}</option>`).join('');
  const num = (id, v, step, min, max) => `<input type="number" id="${id}" value="${v}" step="${step}" min="${min}" max="${max}">`;
  host.innerHTML = `<div style="display:grid;gap:16px;min-width:0">
  <section class="win"><div class="win-title">${esc(L.build)}</div>
    <label for="cs-cls">${esc(L.cls)}</label><select id="cs-cls">${opt(DATA.classes, st.cls)}</select>
    <label for="cs-race">${esc(L.race)}</label><select id="cs-race">${opt(DATA.races, st.race)}</select>
    <div id="cs-race-info" class="tags"></div>
    <label for="cs-level">${esc(L.level)} <b id="cs-lv" style="color:var(--gold)"></b></label><input id="cs-level" type="range" min="1" max="200" value="${st.level}">
    <label>${esc(L.attrs)}</label><div id="cs-attrs">${A.map((a) => `<div class="cs-attr"><b style="color:${COL[a]}">${a}</b><input type="range" min="1" max="400" value="${st.attrs[a]}" data-a="${a}" aria-label="${a}"><span>${st.attrs[a]}</span></div>`).join('')}</div>
    <div id="cs-pts" class="muted" style="font-size:13px"></div></section>
  <section class="win"><div class="win-title">${esc(L.setup)}</div>
    <div class="cs-two"><div><label for="cs-secs">${esc(L.secs)}</label>${num('cs-secs', st.secs, 5, 5, 600)}</div><div><label for="cs-gcd">${esc(L.gcd)}</label>${num('cs-gcd', st.gcd, 0.1, 0, 3)}</div>
    <div><label for="cs-atk">${esc(L.atk)}</label>${num('cs-atk', st.atk, 1, 1, 99999)}</div><div><label for="cs-wspd">${esc(L.wspd)}</label>${num('cs-wspd', st.wspd, 0.05, 0.1, 10)}</div></div>
    <label for="cs-regen">${esc(L.regen)}</label>${num('cs-regen', st.regen, 0.5, 0, 50)}
    <label style="display:flex;gap:8px;align-items:center"><input type="checkbox" id="cs-basic" ${st.basic ? 'checked' : ''}> ${esc(L.basic)}</label></section></div>
  <div style="display:grid;gap:16px;min-width:0">
  <section class="win"><div class="win-title">${esc(L.rot)}</div><ol id="cs-rot" class="cs-rot"></ol></section>
  <section class="win"><div class="win-title">${esc(L.result)} <span class="cs-est">${esc(L.est.split(':')[0])}</span></div><div id="cs-out"></div>
    <p class="muted" style="font-size:13px;margin-top:12px">⚠ ${esc(L.est)}</p></section></div>`;
  const $ = (s) => host.querySelector(s);
  let skills = [];

  function saveRot() { st.rot[st.cls] = skills.map((s) => ({ id: s.id, on: s.on })); }
  function renderRot() {
    $('#cs-rot').innerHTML = skills.map((s, i) => {
      const img = s.img ? `<img class="pix" src="${ROOT}assets/skills/${s.slug}.png" alt="" width="40" height="40">` : `<span class="key">${esc(s.key || '·')}</span>`;
      const sub = s.locked ? fmt(L.locked, { l: s.level }) : `${s.race ? esc(L.racesk) + ' · ' : ''}MP ${s.mp} · CD ${s.cd}s${s.buffs.length ? ' · ' + esc(L.buff) : ''}`;
      return `<li class="card${s.locked || !s.on ? ' off' : ''}" data-i="${i}" title="${esc(s.desc || '')}">
        <input type="checkbox" data-on ${s.on ? 'checked' : ''} ${s.locked ? 'disabled' : ''} aria-label="${esc(L.use)} ${esc(s.name)}">${img}
        <span class="nm"><b>${s.key ? `<span style="color:var(--cream)">[${esc(s.key)}]</span> ` : ''}${esc(s.name)}</b><small>${sub}</small></span>
        <span class="cs-m"><input type="number" data-mult value="${s.mult}" min="0" step="10" aria-label="${esc(L.mult)}"><small class="muted" style="font-size:10px;display:block;line-height:1.2">${esc(L.mult)} · ${esc(st.mult[s.id] != null ? '✎' : L[s.auto.src])}</small></span>
        <span class="cs-mv"><button class="btn dark" type="button" data-mv="-1" aria-label="${esc(L.up)}" ${i === 0 ? 'disabled' : ''}>▲</button><button class="btn dark" type="button" data-mv="1" aria-label="${esc(L.down)}" ${i === skills.length - 1 ? 'disabled' : ''}>▼</button></span></li>`;
    }).join('');
  }
  function svgTimeline(res, list) {
    const rows = [...list.filter((s) => s.on && !s.locked), ...(st.basic ? [{ id: 'basic', name: L.attack }] : [])];
    const W = 800, LW = 120, RH = 24, H = rows.length * RH + 22, sx = (W - LW - 10) / res.T, x = (t) => LW + t * sx;
    const color = (id) => (id === 'basic' ? 'var(--muted)' : PAL[list.findIndex((s) => s.id === id) % PAL.length]);
    const step = res.T > 120 ? 30 : res.T > 40 ? 10 : 5;
    let g = '';
    for (let t = 0; t <= res.T + 1e-9; t += step) g += `<line x1="${x(t)}" x2="${x(t)}" y1="0" y2="${H - 18}" stroke="#ffffff14"/><text x="${x(t)}" y="${H - 5}" text-anchor="middle">${t}s</text>`;
    rows.forEach((r, i) => {
      const y = i * RH;
      g += `<text x="6" y="${y + 16}" style="fill:var(--cream)">${esc(String(r.name).slice(0, 16))}</text><line x1="${LW}" x2="${W - 10}" y1="${y + RH}" y2="${y + RH}" stroke="#0008"/>`;
      if (r.id === 'basic') g += res.hits.map((t) => `<rect x="${x(t)}" y="${y + 7}" width="1.5" height="10" fill="${color('basic')}"/>`).join('');
      else {
        g += res.buffWin.filter((b) => b[0] === r.id).map((b) => `<rect x="${x(b[1])}" y="${y + 4}" width="${Math.max(1, (b[2] - b[1]) * sx)}" height="${RH - 8}" fill="${color(r.id)}" opacity=".18"/>`).join('');
        g += res.casts.filter((c) => c[0] === r.id).map((c) => `<rect x="${x(c[1])}" y="${y + 4}" width="${Math.max(3, st.gcd * sx)}" height="${RH - 8}" fill="${color(r.id)}" stroke="#000"><title>${esc(r.name)} @ ${c[1].toFixed(2)}s</title></rect>`).join('');
      }
    });
    return `<svg class="cs-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(L.timeline)}">${g}</svg>`;
  }
  function svgMp(res, S) {
    const W = 800, H = 160, LW = 50, top = 8, bot = 22, sx = (W - LW - 10) / res.T, sy = (H - top - bot) / Math.max(1, S.maxMP);
    const x = (t) => LW + t * sx, y = (v) => H - bot - v * sy;
    const pts = res.mp.map(([t, v]) => `${x(t).toFixed(1)},${y(v).toFixed(1)}`).join(' ');
    const step = res.T > 120 ? 30 : res.T > 40 ? 10 : 5;
    let g = '';
    for (let t = 0; t <= res.T + 1e-9; t += step) g += `<text x="${x(t)}" y="${H - 6}" text-anchor="middle">${t}s</text>`;
    [0, 0.5, 1].forEach((f) => { g += `<line x1="${LW}" x2="${W - 10}" y1="${y(S.maxMP * f)}" y2="${y(S.maxMP * f)}" stroke="#ffffff14"/><text x="${LW - 6}" y="${y(S.maxMP * f) + 4}" text-anchor="end">${Math.round(S.maxMP * f)}</text>`; });
    g += `<polygon points="${x(0)},${y(0)} ${pts} ${x(res.T)},${y(0)}" fill="#86adff" opacity=".18"/><polyline points="${pts}" fill="none" stroke="#86adff" stroke-width="2"/>`;
    g += res.starve.map((t) => `<line x1="${x(t)}" x2="${x(t)}" y1="${top}" y2="${H - bot}" stroke="#ff6f7d" stroke-dasharray="3 3"><title>${esc(L.starved)} @ ${t.toFixed(1)}s</title></line>`).join('');
    return `<svg class="cs-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(L.mpg)}">${g}</svg>`;
  }

  function compute() {
    const cls = DATA.classes.find((c) => c.name === st.cls); const race = DATA.races.find((r) => r.name === st.race);
    const minLv = MINLV[cls.tier] || 1; if (st.level < minLv) st.level = minLv;
    $('#cs-level').min = minLv; $('#cs-level').value = st.level; $('#cs-lv').textContent = st.level;
    $('#cs-race-info').innerHTML = race.bonuses.map((b) => `<span class="tag">${esc(b)}</span>`).join('');
    const spent = A.reduce((s, a) => s + st.attrs[a] - 5, 0);
    $('#cs-pts').textContent = fmt(L.pts, { s: spent, a: 15 + 5 * (st.level - 4) });
    skills = skillList(cls, race); renderRot();
    const S = statsFor(race); const res = simulate(skills, S);
    const rows = [...skills.filter((s) => res.n[s.id]), ...(res.n.basic ? [{ id: 'basic', name: L.attack }] : [])].sort((a, b) => res.dmg[b.id] - res.dmg[a.id]);
    const colr = (id) => (id === 'basic' ? 'var(--muted)' : PAL[skills.findIndex((s) => s.id === id) % PAL.length]);
    $('#cs-out').innerHTML = `<div class="cs-kpi">
      <div class="card"><small>${esc(L.dps)}</small><b>~${nf(res.total / res.T, 1)}</b></div>
      <div class="card"><small>${esc(L.total)} (${res.T}s)</small><b>~${nf(res.total)}</b></div>
      <div class="card"><small>${esc(L.casts)}</small><b>${res.casts.length}</b></div>
      <div class="card"><small>${esc(L.starved)}</small><b style="color:${res.starve.length ? 'var(--red)' : 'var(--green)'}">${res.starve.length}×</b></div></div>
      <div class="tbl card"><table><thead><tr><th scope="col">${esc(L.rot.split('(')[0])}</th><th scope="col">${esc(L.casts)}</th><th scope="col">DPS</th><th scope="col">${esc(L.share)}</th></tr></thead><tbody>
      ${rows.map((r) => { const p = res.total ? (res.dmg[r.id] / res.total) * 100 : 0; return `<tr><td><i style="display:inline-block;width:10px;height:10px;background:${colr(r.id)};border:1px solid #000;margin-right:6px"></i>${esc(r.name)}</td><td>${res.n[r.id]}</td><td>~${nf(res.dmg[r.id] / res.T, 1)}</td><td style="min-width:120px"><div class="cs-bar"><i style="width:${p.toFixed(1)}%;background:${colr(r.id)}"></i></div><small class="muted">${p.toFixed(1)}%</small></td></tr>`; }).join('')}
      </tbody></table></div>
      <h3>${esc(L.timeline)}</h3><div class="cs-scroll">${svgTimeline(res, skills)}</div>
      <h3>${esc(L.mpg)}</h3><div class="cs-scroll">${svgMp(res, S)}</div>
      <div class="cs-leg"><span><i style="background:#86adff"></i>MP</span><span><i style="background:#ff6f7d"></i>${esc(L.starved)}</span><span><i style="background:var(--gold);opacity:.4"></i>${esc(L.buff)}</span></div>
      <h3>${esc(L.stats)}</h3><ul class="sum">
      <li><span>Max MP</span><b>${S.maxMP}</b></li><li><span>CD Reduction</span><b>${S.cdr.toFixed(1)}%</b></li>
      <li><span>Crit Chance</span><b>${Math.min(100, S.cc).toFixed(1)}%</b></li><li><span>Critical Damage</span><b>${S.cd}%</b></li>
      <li><span>Attack Speed</span><b>${(st.wspd * (1 + S.as / 100)).toFixed(2)}/s (+${S.as.toFixed(1)}%)</b></li><li><span>Damage</span><b>+${S.dmg}%</b></li>
      <li><span>MP regen</span><b>${nf((S.maxMP * st.regen) / 100, 1)}/s</b></li></ul>`;
    saveRot(); store.set('classsim', st);
  }
  let tm = 0; const later = () => { clearTimeout(tm); tm = setTimeout(compute, 60); };

  $('#cs-cls').onchange = (e) => { st.cls = e.target.value; compute(); };
  $('#cs-race').onchange = (e) => { st.race = e.target.value; compute(); };
  $('#cs-level').oninput = (e) => { st.level = +e.target.value; $('#cs-lv').textContent = st.level; later(); };
  $('#cs-attrs').oninput = (e) => { const a = e.target.dataset.a; if (!a) return; st.attrs[a] = +e.target.value; e.target.nextElementSibling.textContent = e.target.value; later(); };
  for (const [id, k] of [['cs-secs', 'secs'], ['cs-atk', 'atk'], ['cs-wspd', 'wspd'], ['cs-regen', 'regen'], ['cs-gcd', 'gcd']]) $('#' + id).oninput = (e) => { const v = parseFloat(e.target.value); if (Number.isFinite(v) && v >= 0) { st[k] = k === 'wspd' ? Math.max(0.1, v) : v; later(); } };
  $('#cs-basic').onchange = (e) => { st.basic = e.target.checked; compute(); };
  $('#cs-rot').addEventListener('change', (e) => {
    const li = e.target.closest('li'); if (!li) return; const s = skills[+li.dataset.i];
    if (e.target.matches('[data-on]')) s.on = e.target.checked;
    if (e.target.matches('[data-mult]')) { const v = parseFloat(e.target.value); if (Number.isFinite(v) && v >= 0) st.mult[s.id] = v; else delete st.mult[s.id]; }
    saveRot(); compute();
  });
  $('#cs-rot').addEventListener('click', (e) => {
    const b = e.target.closest('[data-mv]'); if (!b) return; const i = +b.closest('li').dataset.i, j = i + +b.dataset.mv;
    if (j < 0 || j >= skills.length) return; [skills[i], skills[j]] = [skills[j], skills[i]]; saveRot(); compute();
  });
  compute();
})();
