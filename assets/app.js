/* Pixel Empire Wiki — tiny hash router + pages. Data lives in /data/*.json. */
(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const store = {
    get: (k, d) => { try { return localStorage.getItem(k) ?? d; } catch (_) { return d; } },
    set: (k, v) => { try { localStorage.setItem(k, v); } catch (_) { /* private mode */ } },
  };
  window.LANG = store.get('lang', (navigator.language || 'th').startsWith('th') ? 'th' : 'en');
  document.documentElement.lang = window.LANG;
  const theme = store.get('theme', '');
  if (theme) document.documentElement.dataset.theme = theme;

  const cache = {};
  async function load(name) {
    if (!(name in cache)) cache[name] = fetch(`data/${name}.json`, { cache: 'no-cache' }).then((r) => (r.ok ? r.json() : null)).catch(() => null);
    return cache[name];
  }

  const NAV = [
    ['sec_tools', [['tree', '🌌', 'nav_tree'], ['sim', '🧪', 'nav_sim']]],
    ['sec_reference', [['asc', '👑', 'nav_asc'], ['races', '🧬', 'nav_races'], ['classes', '⚔️', 'nav_classes'], ['stats', '📊', 'nav_stats'], ['levels', '📈', 'nav_levels'], ['quests', '📜', 'nav_quests'], ['ach', '🏆', 'nav_ach']]],
    ['sec_world', [['maps', '🗺️', 'nav_maps'], ['runes', '💠', 'nav_runes'], ['items', '🎒', 'nav_items'], ['pets', '🐾', 'nav_pets']]],
  ];
  function renderNav(active) {
    $('#sidenav').innerHTML = `<a href="#/" class="${active === '' ? 'active' : ''}"><span class="ico">🏠</span>${t('nav_home')}</a>` +
      NAV.map(([sec, items]) => `<h4>${t(sec)}</h4>` + items.map(([id, ico, key]) =>
        `<a href="#/${id}" class="${active === id ? 'active' : ''}"><span class="ico">${ico}</span>${t(key)}</a>`).join('')).join('') +
      `<h4>·</h4><a href="#/about" class="${active === 'about' ? 'active' : ''}"><span class="ico">ℹ️</span>${t('nav_about')}</a>`;
  }

  let current = null;
  async function route() {
    const [path, qs] = location.hash.replace(/^#\/?/, '').split('?');
    const [page, arg] = path.split('/');
    const main = $('#main');
    if (current && current.destroy) current.destroy();
    current = null;
    renderNav(page || '');
    $('#sidenav').classList.remove('open');
    main.className = page === 'tree' ? 'full' : '';
    const fn = PAGES[page || 'home'] || PAGES.notfound;
    main.innerHTML = '<p class="muted">…</p>';
    current = await fn(main, arg, new URLSearchParams(qs || ''));
    if (page !== 'tree') window.scrollTo(0, 0);
    document.title = (page ? t('nav_' + page) + ' · ' : '') + 'Pixel Empire Wiki';
  }

  const RARITY_CLASS = (r) => 'r-' + String(r || 'common').toLowerCase();
  const coming = (main, title) => { main.innerHTML = `<h1>${title}</h1><div class="card"><p class="muted">⏳ ${t('coming')}</p></div>`; };

  const PAGES = {
    async home(main) {
      const tree = await load('passive_tree'); const asc = await load('ascendancy');
      const races = await load('races'); const ach = await load('achievements');
      main.innerHTML = `
        <section class="hero">
          <div><h1>Pixel Empire</h1><p class="lead" style="margin:6px 0 0">${t('hero_sub')}</p></div>
          <div class="row"><a class="btn primary" href="#/tree">🌌 ${t('open_tree')}</a><a class="btn" href="#/sim">🧪 ${t('open_sim')}</a></div>
          <div class="kpis">
            <div class="kpi"><b>${tree ? tree.nodes.length : '—'}</b><span>Passive nodes</span></div>
            <div class="kpi"><b>${asc ? asc.classes.length : '—'}</b><span>Ascendancies</span></div>
            <div class="kpi"><b>${races ? races.races.length : '—'}</b><span>${t('nav_races')}</span></div>
            <div class="kpi"><b>${ach ? ach.achievements.length : '—'}</b><span>${t('nav_ach')}</span></div>
          </div>
        </section>
        <div class="grid">
          ${NAV.flatMap(([, items]) => items).map(([id, ico, key]) => `<a class="card link" href="#/${id}"><h3>${ico} ${t(key)}</h3></a>`).join('')}
        </div>
        <p class="note">${t('data_note')}</p>`;
    },

    async tree(main, arg, q) {
      const data = await load('passive_tree');
      if (!data) return coming(main, t('nav_tree'));
      return PassiveTree.mount(main, data, { focus: q.get('focus') ? +q.get('focus') : null });
    },

    async asc(main) {
      const data = await load('ascendancy');
      if (!data) return coming(main, t('nav_asc'));
      const colors = { Warrior: '#ff6b6b', Ranger: '#5fd98a', Mage: '#7aa8ff', Acolyte: '#f4d35e' };
      const bases = [...new Set(data.classes.map((c) => c.base))];
      main.innerHTML = `<h1>👑 ${t('nav_asc')}</h1>
        <p class="lead">${esc(data.rules.unlock)}. ${esc(data.rules.points)} · ${LANG === 'th' ? 'แต่ละโหนดใช้' : 'Each node costs'} ${data.rules.node_cost} ${LANG === 'th' ? 'แต้ม' : 'points'}.</p>
        <div class="chips" id="asc-filter">${['all', ...bases].map((b) => `<button class="chip ${b === 'all' ? 'on' : ''}" data-b="${b}">${b === 'all' ? t('all') : b}</button>`).join('')}</div>
        <div id="asc-list">${data.classes.map((c) => `
          <section class="card asc-class" data-base="${c.base}" style="--ac:${colors[c.base] || '#a98bff'};margin-bottom:14px">
            <h3>${esc(c.name)} <span class="chip">${esc(c.base)}</span></h3>
            <div class="sub">${esc(c.desc)}</div>
            <div class="asc-nodes">${c.nodes.filter(Boolean).map((n) => `
              <div class="asc-node"><b>${esc(n.name)}</b>
                ${n.summary ? `<div>${esc(n.summary)}</div>` : ''}
                ${n.stats.map((s) => `<div class="stat">${esc(s)}</div>`).join('')}</div>`).join('')}
            </div>
          </section>`).join('')}</div>`;
      $('#asc-filter').onclick = (e) => {
        const b = e.target.dataset.b; if (!b) return;
        main.querySelectorAll('#asc-filter .chip').forEach((c) => c.classList.toggle('on', c === e.target));
        main.querySelectorAll('.asc-class').forEach((s) => (s.hidden = b !== 'all' && s.dataset.base !== b));
      };
    },

    async races(main) {
      const data = await load('races');
      if (!data) return coming(main, t('nav_races'));
      main.innerHTML = `<h1>🧬 ${t('nav_races')}</h1><p class="lead">${esc(data.note || '')}</p>
        <h2>${t('odds')}</h2>
        <div class="chips">${data.rarities.map((r) => `<span class="chip ${RARITY_CLASS(r.name)}"><span class="rarity">${r.name}</span> · ${r.odds}</span>`).join('')}</div>
        <div class="grid" style="margin-top:14px">${data.races.map((r) => `
          <article class="card rar ${RARITY_CLASS(r.rarity)}">
            <h3>${esc(r.name)} <span class="rarity" style="font-size:12px">${esc(r.rarity)}</span></h3>
            ${r.lore ? `<div class="sub">${esc(r.lore)}</div>` : ''}
            <div class="chips">${(r.bonuses || []).map((b) => `<span class="chip stat">${esc(b)}</span>`).join('')}</div>
            ${r.passive ? `<div><b class="k-notable">◆ ${t('passive')}: ${esc(r.passive.name)}</b><div class="muted">${esc(r.passive.desc || '')}</div></div>` : ''}
            ${r.skill ? `<div style="margin-top:6px"><b style="color:var(--blue)">◆ ${t('race_skill')}: ${esc(r.skill.name)}</b><div class="muted">${esc(r.skill.desc || '')}</div></div>` : ''}
          </article>`).join('')}</div>`;
    },

    async ach(main) {
      const data = await load('achievements');
      if (!data) return coming(main, t('nav_ach'));
      const cats = [...new Set(data.achievements.map((a) => a.category))];
      main.innerHTML = `<h1>🏆 ${t('nav_ach')}</h1><p class="lead">${data.achievements.length} achievements</p>
        <div class="chips" id="cat">${['all', ...cats].map((c) => `<button class="chip ${c === 'all' ? 'on' : ''}" data-c="${c}">${c === 'all' ? t('all') : c}</button>`).join('')}</div>
        <div class="table-wrap"><table><thead><tr><th>Name</th><th>${t('rarity')}</th><th>${t('requirement')}</th><th>${t('reward')}</th></tr></thead>
        <tbody>${data.achievements.map((a) => `<tr data-c="${esc(a.category)}"><td><b>${esc(a.name)}</b><div class="muted" style="font-size:12px">${esc(a.category)}</div></td>
          <td class="${RARITY_CLASS(a.rarity)}"><span class="rarity">${esc(a.rarity || '')}</span></td><td>${esc(a.requirement)}</td>
          <td>${a.gold ? `🪙 ${a.gold.toLocaleString()}` : ''} ${a.diamonds ? `💎 ${a.diamonds}` : ''}</td></tr>`).join('')}</tbody></table></div>`;
      $('#cat').onclick = (e) => {
        const c = e.target.dataset.c; if (!c) return;
        main.querySelectorAll('#cat .chip').forEach((x) => x.classList.toggle('on', x === e.target));
        main.querySelectorAll('tbody tr').forEach((r) => (r.hidden = c !== 'all' && r.dataset.c !== c));
      };
    },

    async maps(main) {
      const data = await load('maps');
      if (!data) return coming(main, t('nav_maps'));
      main.innerHTML = `<h1>🗺️ ${t('nav_maps')}</h1><p class="lead">${esc(data.note || '')}</p>
        <div class="table-wrap"><table><thead><tr><th>#</th><th>Map</th><th>${t('level')}</th><th>Monsters</th><th>Boss</th><th>💎</th></tr></thead><tbody>
        ${data.maps.map((m, i) => `<tr><td>${i + 1}</td><td><b>${esc(m.name)}</b>${m.name_th ? `<div class="muted">${esc(m.name_th)}</div>` : ''}</td><td>${esc(m.levels)}</td>
          <td>${m.monsters ?? ''}</td><td>${(m.bosses || []).map(esc).join(', ')}</td><td>${m.reward ?? ''}</td></tr>`).join('')}
        </tbody></table></div>`;
    },

    async sim(main) { return window.Simulator ? window.Simulator.mount(main, load) : coming(main, t('nav_sim')); },

    async stats(main) {
      const data = await load('stats');
      if (!data) return coming(main, t('nav_stats'));
      main.innerHTML = `<h1>📊 ${t('nav_stats')}</h1><p class="lead">${esc(data.note || '')}</p>
        <div class="grid">${data.attributes.map((a) => `<div class="card"><h3>${esc(a.key)} · ${esc(a.name)}</h3><div class="sub">${esc(a.effect || '')}</div></div>`).join('')}</div>
        <h2>Stats</h2><div class="table-wrap"><table><thead><tr><th>Stat</th><th>Base</th><th>Notes</th></tr></thead><tbody>
        ${data.stats.map((s) => `<tr><td><b>${esc(s.name)}</b></td><td>${esc(s.base ?? '')}</td><td>${esc(s.note || '')}</td></tr>`).join('')}</tbody></table></div>`;
    },

    async classes(main) {
      const d = await load('classes'); if (!d) return coming(main, t('nav_classes'));
      const statColor = { STR: 'var(--str)', DEX: 'var(--dex)', INT: 'var(--int)', FAI: 'var(--fai)' };
      const skillHtml = (s) => `<div class="asc-node"><b>${s.key ? `[${s.key}] ` : ''}${esc(s.name)}</b>${s.level ? ` <span class="chip">Lv ${s.level}</span>` : ''}
        <div>${esc(s.desc || '')}</div>${s.mp != null ? `<div class="stat">MP ${s.mp} · CD ${s.cd}s</div>` : ''}</div>`;
      const card = (c) => `<section class="card asc-class" id="c-${esc(c.name)}" style="--ac:${statColor[c.main_stat] || 'var(--purple)'};margin-bottom:14px">
          <h3>${esc(c.name)} ${c.main_stat !== '-' ? `<span class="chip" style="color:${statColor[c.main_stat]}">${c.main_stat}</span>` : ''} ${c.base ? `<span class="chip">${esc(c.base)} → Lv 35</span>` : c.tier === 1 ? '<span class="chip">Lv 10</span>' : ''}</h3>
          <div class="sub">${esc(c.desc)}${c.change_at ? ` · ${LANG === 'th' ? 'เปลี่ยนอาชีพที่' : 'Change at'}: <b>${esc(c.change_at)}</b>` : ''}</div>
          ${c.requires && c.requires.length ? `<div class="chips">${c.requires.map((r) => `<span class="chip">${esc(r)}</span>`).join('')}</div>` : ''}
          <div class="asc-nodes">${c.skills.map(skillHtml).join('')}</div>
          ${c.tier === 2 ? `<p style="margin:10px 0 0"><a href="#/asc">👑 ${t('nav_asc')} →</a></p>` : ''}
        </section>`;
      const tier = (n) => d.classes.filter((c) => c.tier === n);
      main.innerHTML = `<h1>⚔️ ${t('nav_classes')}</h1><p class="lead">${esc(d.note)}</p>
        <div class="chips">${d.classes.map((c) => `<a class="chip" href="#/classes" data-j="${esc(c.name)}">${esc(c.name)}</a>`).join('')}</div>
        <h2>Novice</h2>${tier(0).map(card).join('')}
        <h2>${LANG === 'th' ? 'อาชีพหลัก (Lv 10)' : 'Base classes (Lv 10)'}</h2>${tier(1).map(card).join('')}
        <h2>${LANG === 'th' ? 'Ascendancy (Lv 35)' : 'Ascendancies (Lv 35)'}</h2>${tier(2).map(card).join('')}`;
      main.querySelectorAll('[data-j]').forEach((a) => a.onclick = (e) => { e.preventDefault(); document.getElementById('c-' + a.dataset.j).scrollIntoView({ behavior: 'smooth' }); });
    },
    async levels(main) { const d = await load('levels'); if (!d) return coming(main, t('nav_levels')); main.innerHTML = `<h1>📈 ${t('nav_levels')}</h1><div class="table-wrap"><table><thead><tr><th>${t('level')}</th><th>EXP</th></tr></thead><tbody>${d.levels.map((l) => `<tr><td>${l.level}</td><td>${l.exp.toLocaleString()}</td></tr>`).join('')}</tbody></table></div>`; },
    async runes(main) { const d = await load('runes'); if (!d) return coming(main, t('nav_runes')); main.innerHTML = `<h1>💠 ${t('nav_runes')}</h1><p class="lead">${esc(d.note || '')}</p><div class="grid">${d.groups.map((g) => `<div class="card"><h3>${esc(g.name)}</h3><div class="sub">${esc(g.desc || '')}</div></div>`).join('')}</div>`; },
    async items(main) {
      const d = await load('items'); if (!d) return coming(main, t('nav_items'));
      const rm = d.royal_market;
      main.innerHTML = `<h1>🎒 ${t('nav_items')}</h1><p class="lead">${esc(d.note)}</p>
        <h2>🛍️ Royal Market</h2><p class="muted">${esc(rm.desc)}</p>
        <div class="table-wrap"><table><thead><tr><th>Type</th><th>Item</th><th>Effect</th><th>Price</th></tr></thead><tbody>
        ${rm.products.map((p) => `<tr><td><span class="chip">${esc(p.type)}</span></td><td><b>${esc(p.name)}</b>${p.qty ? `<div class="muted">${esc(p.qty)}</div>` : ''}</td><td>${esc(p.effect)}${p.duration ? ` · ${esc(p.duration)}` : ''}</td>
          <td>${p.diamonds ? `💎 ${p.diamonds}<br>` : ''}${p.robux ? `R$ ${p.robux}` : ''}</td></tr>`).join('')}</tbody></table></div>
        <h2>💎 Diamond packs</h2><div class="kpis">${rm.diamond_packs.map((p) => `<div class="kpi"><b>💎 ${p.diamonds.toLocaleString()}</b><span>R$ ${p.robux.toLocaleString()}${p.bonus ? ' · ' + esc(p.bonus) : ''}</span></div>`).join('')}</div>
        <h2>🧪 Consumables</h2><div class="grid">${d.consumables.map((c) => `<div class="card"><h3>${c.key ? `[${c.key}] ` : ''}${esc(c.name)}</h3><div class="sub">${esc(c.effect)}</div>${c.tiers ? `<div class="chips">${c.tiers.map((x) => `<span class="chip">${esc(x)}</span>`).join('')}</div>` : ''}${c.note ? `<div class="muted" style="font-size:12px">${esc(c.note)}</div>` : ''}</div>`).join('')}</div>`;
    },
    async quests(main) {
      const d = await load('quests'); if (!d) return coming(main, 'Quests');
      main.innerHTML = `<h1>📜 ${LANG === 'th' ? 'เควสต์' : 'Quests'}</h1><p class="lead">${esc(d.note)}</p>
        <div class="grid">${d.quests.map((q) => `<article class="card"><h3>${esc(q.name)} <span class="chip">${esc(q.tab)}</span> <span class="chip">Lv ${q.level}</span></h3>
          <div class="sub">${esc(q.desc)}</div><div style="margin-top:6px"><b>${t('requirement')}:</b> ${esc(q.objective)}</div>
          ${q.giver ? `<div class="muted">NPC: ${esc(q.giver)}</div>` : ''}
          ${q.rewards ? `<div class="chips">${q.rewards.map((r) => `<span class="chip stat">${esc(r)}</span>`).join('')}</div>` : ''}
          ${q.items_needed ? `<div class="muted">${q.items_needed.map(esc).join('<br>')}</div>` : ''}</article>`).join('')}</div>`;
    },
    async pets(main) { const d = await load('pets'); if (!d) return coming(main, t('nav_pets')); main.innerHTML = `<h1>🐾 ${t('nav_pets')}</h1>`; },
    async about(main) {
      main.innerHTML = `<h1>ℹ️ ${t('nav_about')}</h1>
        <div class="card"><p>${LANG === 'th' ? 'วิกิโอเพนซอร์สที่ชุมชนช่วยกันดูแล ข้อมูลทั้งหมดเก็บจากในเกมโดยตรง (hover ทุกโหนดแล้ว OCR) ไม่มีการแฮ็กหรือแก้ไขไฟล์เกม' : 'An open-source community wiki. All data is captured from the live game UI (hovering every node + OCR) — no hacking or file extraction.'}</p>
        <p><a href="https://github.com/needsleepz/PixelEmpire" target="_blank" rel="noopener">GitHub repository</a> · ${LANG === 'th' ? 'ส่ง Pull Request หรือ Issue เพื่อแก้ไขข้อมูลได้เลย' : 'Pull requests and issues welcome.'}</p></div>`;
    },
    notfound(main) { main.innerHTML = `<h1>404</h1><p><a href="#/">${t('nav_home')}</a></p>`; },
  };

  /* global search across loaded datasets */
  async function buildIndex() {
    const idx = [];
    const tree = await load('passive_tree');
    if (tree) for (const n of tree.nodes) if (n.kind !== 'small') idx.push({ label: n.name, sub: (n.stats || []).join(', ') || n.kind, href: `#/tree?focus=${n.id}` });
    const asc = await load('ascendancy');
    if (asc) for (const c of asc.classes) { idx.push({ label: c.name, sub: 'Ascendancy · ' + c.base, href: '#/asc' }); for (const n of c.nodes) if (n) idx.push({ label: n.name, sub: c.name, href: '#/asc' }); }
    const races = await load('races');
    if (races) for (const r of races.races) idx.push({ label: r.name, sub: 'Race · ' + r.rarity, href: '#/races' });
    const ach = await load('achievements');
    if (ach) for (const a of ach.achievements) idx.push({ label: a.name, sub: 'Achievement · ' + a.requirement, href: '#/ach' });
    return idx;
  }
  let index = null; let sel = 0;
  const box = $('#search-results'); const input = $('#global-search');
  input.addEventListener('input', async () => {
    index = index || await buildIndex();
    const v = input.value.trim().toLowerCase();
    if (v.length < 2) { box.hidden = true; return; }
    const res = index.filter((i) => (i.label + ' ' + i.sub).toLowerCase().includes(v)).slice(0, 30);
    sel = 0;
    box.innerHTML = res.length ? res.map((r, i) => `<a href="${r.href}" class="${i === 0 ? 'active' : ''}"><span>${esc(r.label)}</span><small>${esc(r.sub)}</small></a>`).join('') : `<div class="muted" style="padding:8px">${t('search_none')}</div>`;
    box.hidden = false;
  });
  input.addEventListener('keydown', (e) => {
    const links = [...box.querySelectorAll('a')];
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); sel = (sel + (e.key === 'ArrowDown' ? 1 : -1) + links.length) % links.length; links.forEach((l, i) => l.classList.toggle('active', i === sel)); }
    if (e.key === 'Enter' && links[sel]) { location.hash = links[sel].getAttribute('href'); box.hidden = true; input.blur(); }
    if (e.key === 'Escape') { box.hidden = true; input.blur(); }
  });
  box.addEventListener('click', () => { box.hidden = true; input.value = ''; });
  document.addEventListener('keydown', (e) => { if (e.key === '/' && document.activeElement.tagName !== 'INPUT') { e.preventDefault(); input.focus(); } });
  document.addEventListener('click', (e) => { if (!e.target.closest('.search')) box.hidden = true; });

  document.addEventListener('click', (e) => {
    const a = e.target.closest('[data-action]'); if (!a) return;
    if (a.dataset.action === 'lang') { window.LANG = LANG === 'th' ? 'en' : 'th'; store.set('lang', LANG); document.documentElement.lang = LANG; input.placeholder = t('search_ph'); route(); }
    if (a.dataset.action === 'theme') { const d = document.documentElement; d.dataset.theme = d.dataset.theme === 'light' ? 'dark' : 'light'; store.set('theme', d.dataset.theme); }
    if (a.dataset.action === 'menu') { const n = $('#sidenav'); n.classList.toggle('open'); a.setAttribute('aria-expanded', n.classList.contains('open')); }
  });
  input.placeholder = t('search_ph');
  window.addEventListener('hashchange', () => { const p = location.hash.split('?')[0]; if (p !== route.last) { route.last = p; route(); } });
  route.last = location.hash.split('?')[0];
  route();
  window.WikiData = { load };
})();
