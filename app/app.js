// Skills Directory — the app. Vanilla ES modules, no framework, works offline.
// All ranking and audit maths lives in core.js so it can be tested without a DOM.

import {
  search, audit, planProgress, packRows, roleRows, DOMAIN_ORDER, PLACEHOLDER_QUERIES,
  licenceClassLabel,
} from './core.js';

const STORE = 'sd.v1';
const $ = (selector) => document.querySelector(selector);
const esc = (value) => String(value ?? '').replace(/[&<>"']/g, (c) => (
  { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]
));
const num = (n) => Number(n).toLocaleString('en-GB');

const THEME_CHOICES = ['system', 'light', 'dark'];

function prefersReducedMotion() {
  try { return window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch { return false; }
}

function resolvedTheme(choice) {
  if (choice !== 'system') return choice;
  try { return window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark'; } catch { return 'dark'; }
}

// The button shows the choice; the page shows the result. They are not the same thing
// on a machine that flips theme at sunset, so both are written down.
function applyTheme() {
  const root = document.documentElement;
  const resolved = resolvedTheme(state.theme);
  root.dataset.theme = resolved;
  root.dataset.themeChoice = state.theme;
  const next = THEME_CHOICES[(THEME_CHOICES.indexOf(state.theme) + 1) % THEME_CHOICES.length];
  const button = $('#theme-toggle');
  if (button) {
    button.setAttribute('aria-label', `Colour theme: ${state.theme}. Switch to ${next}`);
    button.title = `Colour theme: ${state.theme} — click for ${next}`;
    for (const icon of button.querySelectorAll('[data-theme-icon]')) {
      if (icon.dataset.themeIcon === state.theme) icon.setAttribute('data-active', '');
      else icon.removeAttribute('data-active');
    }
  }
  let meta = document.querySelector('meta[name="theme-color"]:not([media])');
  if (!meta) {
    meta = document.createElement('meta');
    meta.setAttribute('name', 'theme-color');
    document.head.append(meta);
  }
  meta.setAttribute('content', resolved === 'light' ? '#f6f7f9' : '#0a0d12');
}

function announce(message) {
  const region = $('#announce');
  if (region) region.textContent = message;
}

// Browsers that can cross-fade a route change get to; the rest swap the DOM the obvious way.
function withViewTransition(update) {
  if (typeof document.startViewTransition === 'function' && !prefersReducedMotion()) {
    try { document.startViewTransition(update); return; } catch { /* fall through */ }
  }
  update();
}

function headingOf(html) {
  const match = html.match(/<h2[^>]*>([\s\S]*?)<\/h2>/);
  return match ? match[1].replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim() : '';
}

const state = {
  data: null,
  route: { name: 'search', arg: '' },
  query: '',
  licence: 'any',
  agentOnly: false,
  activeOnly: false,
  favourites: new Set(),
  compare: [],
  plan: {},
  auditSel: { roles: [], areas: [] },
  auditResult: null,
  deferredPrompt: null,
  theme: 'system',
};

// ---------------------------------------------------------------- persistence

function loadStored() {
  try {
    const raw = JSON.parse(localStorage.getItem(STORE) || '{}');
    if (Array.isArray(raw.favourites)) state.favourites = new Set(raw.favourites);
    if (Array.isArray(raw.compare)) state.compare = raw.compare.slice(0, 4);
    if (raw.plan && typeof raw.plan === 'object') state.plan = raw.plan;
    if (raw.auditSel) state.auditSel = { roles: raw.auditSel.roles || [], areas: raw.auditSel.areas || [] };
    if (raw.theme) state.theme = raw.theme;
  } catch { /* a corrupt store should not stop the app */ }
}

function saveStored() {
  try {
    localStorage.setItem(STORE, JSON.stringify({
      favourites: [...state.favourites], compare: state.compare, plan: state.plan,
      auditSel: state.auditSel, theme: state.theme,
    }));
  } catch { /* private mode: everything still works, nothing persists */ }
}

function toast(message) {
  const el = $('#toast');
  if (!el) return;
  el.textContent = message;
  el.classList.add('show');
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => el.classList.remove('show'), 1800);
}

// ---------------------------------------------------------------- routing

const ROUTES = {
  search: { tab: 'search' }, packs: { tab: 'packs' }, pack: { tab: 'packs' },
  roles: { tab: 'roles' }, role: { tab: 'roles' }, plan: { tab: 'plan' }, area: { tab: 'plan' },
  more: { tab: 'more' }, audit: { tab: 'more' }, compare: { tab: 'more' }, saved: { tab: 'more' },
  about: { tab: 'more' },
};

function parseHash() {
  const raw = (location.hash || '#/search').replace(/^#\/?/, '');
  const [name, arg = ''] = raw.split('/');
  return ROUTES[name] ? { name, arg: decodeURIComponent(arg) } : { name: 'search', arg: '' };
}


// ---------------------------------------------------------------- art

// Every tile, sigil and glow in the app is derived from the data it labels, so nothing here is a
// stock graphic and nothing needs the network. Two letters, one hue, no images.
const PALETTE = [
  ['#f6c453', '#ff8a5c'],
  ['#52e0b0', '#3ea8ff'],
  ['#a78bfa', '#f472b6'],
  ['#38bdf8', '#818cf8'],
  ['#fb7185', '#f6c453'],
  ['#34d399', '#52e0b0'],
];

function hashOf(text) {
  let hash = 7;
  for (const char of String(text)) hash = (hash * 31 + char.charCodeAt(0)) % 100003;
  return hash;
}

function monogram(row) {
  const words = String(row.n || row.s || '?').replace(/[^A-Za-z0-9 ]/g, ' ').trim().split(/\s+/).filter(Boolean);
  const letters = (words.length > 1 ? words[0][0] + words[1][0] : (words[0] || '?').slice(0, 2)).toUpperCase();
  const [from, to] = PALETTE[hashOf(row.s || row.n) % PALETTE.length];
  const angle = hashOf(`${row.s}angle`) % 360;
  return `<span class="mono-tile" aria-hidden="true" style="--from:${from};--to:${to};--angle:${angle}deg">${esc(letters)}</span>`;
}

// A pack gets a coat of arms: concentric arcs, cut at a pseudo-random angle, tinted from the same
// palette as the tiles. Deterministic, so a pack looks the same every time you open it.
function sigil(code, small = false) {
  const seed = hashOf(code);
  const [from, to] = PALETTE[seed % PALETTE.length];
  const id = `sig-${code.replace(/[^A-Za-z0-9]/g, '')}`;
  const arcs = [15, 22, 29]
    .map((radius, index) => {
      const dash = 26 + ((seed >> (index * 3)) % 70);
      const turn = (seed + index * 47) % 360;
      return `<circle cx="32" cy="32" r="${radius}" fill="none" stroke="url(#${id})" stroke-width="2.4" `
        + `stroke-dasharray="${dash} 200" stroke-linecap="round" transform="rotate(${turn} 32 32)"/>`;
    })
    .join('');
  const dotX = 20 + (seed % 24);
  const dotY = 20 + ((seed >> 2) % 24);
  const side = small ? 42 : 54;
  return `<span class="sigil${small ? ' sm' : ''}" aria-hidden="true"><svg viewBox="0 0 64 64" width="${side}" height="${side}" role="presentation">
      <defs><linearGradient id="${id}" x1="0" y1="0" x2="64" y2="64" gradientUnits="userSpaceOnUse">
        <stop offset="0" stop-color="${from}"/><stop offset="1" stop-color="${to}"/>
      </linearGradient></defs>
      <circle cx="32" cy="32" r="31" fill="none" stroke="currentColor" stroke-opacity=".14" stroke-width="1"/>
      ${arcs}
      <circle cx="${dotX}" cy="${dotY}" r="2.6" fill="${from}"/>
    </svg></span>`;
}

// The catalogue answering its own question: the strongest quality signal that is still active and
// permissively licensed. Ranked by the data, labelled as such — not an editor's taste.
function spotlightCard() {
  const candidates = state.data.rows.filter((row) => row.m === 'active' && row.lc === 'permissive');
  if (!candidates.length) return '';
  const best = candidates.reduce((a, b) => (b.q > a.q ? b : a));
  return `<a class="spotlight" href="${esc(best.u)}" target="_blank" rel="noopener noreferrer">
      ${monogram(best)}
      <span class="spotlight-copy">
        <span class="eyebrow">Start here · highest Q among active, permissive rows</span>
        <strong>${esc(best.n)}</strong>
        <span class="fine">${esc(best.d)} · ${esc(best.l)} · verified ${esc(best.v)}</span>
      </span>
      <span class="spotlight-arrow" aria-hidden="true">→</span>
    </a>`;
}

// ---------------------------------------------------------------- view helpers

function badge(row) {
  const stateBadge = `<span class="badge state-${esc(row.m)}"><span class="dot ${esc(row.m)}"></span> ${esc(row.m)}</span>`;
  const licence = row.lc === 'absent' ? 'NO LICENCE' : row.l;
  return [
    `<span class="badge">${esc(row.d)}</span>`,
    `<span class="badge lic-${esc(row.lc)}" title="${esc(licenceClassLabel(row.lc))}">${esc(licence)}</span>`,
    stateBadge,
    `<span class="badge q">Q${esc(row.q)}</span>`,
    row.sk ? `<span class="badge">${esc(row.sk)} skills</span>` : '',
    `<span class="badge">verified ${esc(row.v)}</span>`,
  ].join('');
}

function rowCard(row, index, extra = '') {
  const saved = state.favourites.has(row.u);
  const compared = state.compare.includes(row.u);
  return `<article class="card result">
    <div class="result-main">
      <div class="result-head">
        ${monogram(row)}
        <div class="result-title">
          <h3><a href="${esc(row.u)}" target="_blank" rel="noopener noreferrer">${index ? `<span class="rank">${index}</span>` : ''}${esc(row.n)}</a></h3>
          <div class="slug">${esc(row.s)}</div>
        </div>
      </div>
      <div class="meta">${badge(row)}</div>
      ${row.desc ? `<p class="desc">${esc(row.desc)}</p>` : ''}
      ${extra}
    </div>
    <div class="actions">
      <button class="star" type="button" data-action="save" data-url="${esc(row.u)}"
        aria-pressed="${saved}" aria-label="${saved ? 'Remove from saved' : 'Save'} ${esc(row.n)}">${saved ? '★' : '☆'}</button>
      <button class="plus" type="button" data-action="compare" data-url="${esc(row.u)}"
        aria-pressed="${compared}" aria-label="${compared ? 'Remove from compare' : 'Add to compare'} ${esc(row.n)}">⇄</button>
    </div>
  </article>`;
}

function backLink(href, label) {
  return `<a class="back" href="${esc(href)}">← ${esc(label)}</a>`;
}

function dominatedRows(code) {
  const pack = state.data.packs.find((p) => p.code === code);
  return pack ? packRows(state.data.rows, code) : [];
}

// ---------------------------------------------------------------- views

function searchView() {
  const counts = state.data.counts;
  const results = state.query.trim()
    ? search(state.data.rows, state.query, {
      limit: 12, licence: state.licence, agent_only: state.agentOnly, active_only: state.activeOnly,
    })
    : [];
  return `<section class="hero">
      <div class="hero-art" aria-hidden="true"><i></i><i></i><i></i><span class="grain"></span></div>
      <p class="eyebrow"><span class="pulse"></span>Offline catalogue · verified ${esc(state.data.generated)}</p>
      <h2 class="display">Find the <em>repository</em><br>to open</h2>
      <p class="lede">Ask in your own words. The ranking is the same one the command line uses — same
      data, same date, ${num(counts.unique)} repositories.</p>
      <div class="search-box">
        <svg class="lens" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M16.5 16.5L21 21"/></svg>
        <input id="q" type="search" enterkeyhint="search" autocomplete="off" spellcheck="false"
          value="${esc(state.query)}" placeholder="e.g. load testing a checkout flow" aria-label="Search the catalogue"
          aria-keyshortcuts="/ Control+K">
        ${state.query ? '<button class="clear" type="button" data-action="clear-search" aria-label="Clear search">✕</button>' : ''}
        <span class="kbd" aria-hidden="true">/</span>
      </div>
      <div class="chips" role="group" aria-label="Filters">
        <button class="chip" type="button" data-action="filter" data-key="licence" data-value="any" aria-pressed="${state.licence === 'any'}">Any licence</button>
        <button class="chip" type="button" data-action="filter" data-key="licence" data-value="permissive" aria-pressed="${state.licence === 'permissive'}">Permissive only</button>
        <button class="chip" type="button" data-action="filter" data-key="agent" data-value="1" aria-pressed="${state.agentOnly}">Agent skills</button>
        <button class="chip" type="button" data-action="filter" data-key="active" data-value="1" aria-pressed="${state.activeOnly}">Active only</button>
      </div>
      <dl class="stats">
        <div class="stat"><dt>repositories</dt><dd>${num(counts.unique)}</dd></div>
        <div class="stat"><dt>roles</dt><dd>${counts.roles}</dd></div>
        <div class="stat"><dt>plan areas</dt><dd>${counts.areas}</dd></div>
        <div class="stat"><dt>packs</dt><dd>${counts.packs}</dd></div>
      </dl>
    </section>
    ${state.query.trim() ? '' : spotlightCard()}
    <div id="results">${resultsHtml(results)}</div>`;
}

function resultsHtml(hits) {
  if (!state.query.trim()) {
    return `<div class="notice"><strong>What this is.</strong> A curated, dated catalogue — not a search
      engine over GitHub. It knows ${num(state.data.counts.unique)} repositories and says so when the answer
      is not one of them.</div>
      <div class="suggestions">${PLACEHOLDER_QUERIES.map((q) => `<button class="chip small" type="button" data-action="sample" data-q="${esc(q)}">${esc(q)}</button>`).join('')}</div>`;
  }
  if (!hits.length) {
    return `<div class="empty"><strong>Nothing in the catalogue answers that.</strong>
      That is a real answer, not an error: ${num(state.data.counts.unique)} curated rows, twenty per domain.
      Try a broader phrase, or browse the packs.</div>`;
  }
  return `<p class="section-title">${hits.length} answer${hits.length === 1 ? '' : 's'} · verified ${esc(state.data.generated)}</p>
    ${hits.map((hit) => rowCard(hit.row, 0, `<p class="why">because: ${esc(hit.why.slice(0, 3).join('; '))}${hit.wordMatched ? '' : ' · pack-level match, no repository names your words'}</p>`)).join('')}
    <p class="fine" style="color:var(--muted);font-size:12px;margin-top:12px">A listing is not an endorsement. Nothing here was executed. Read the licence before copying code.</p>`;
}

function packsView() {
  return `<div class="view-head"><div><h2>Capability packs</h2>
      <p>${state.data.packs.length} packs, twenty rows each: rows 1–5 are hand-picked entry points, the rest
      follow the automated signal. Every pack names its own gaps.</p></div></div>
    <div class="grid two">${state.data.packs.map((pack) => {
    const pct = Math.round((pack.permissive / pack.count) * 100);
    return `<a class="pack-card" href="#/pack/${esc(pack.code)}">
        <div class="pack-top">
          ${sigil(pack.code)}
          <div class="pack-title">
            <span class="code">${esc(pack.code)}-20</span>
            <h3>${esc(pack.domain)}</h3>
          </div>
        </div>
        <div class="bar"><span style="width:${pct}%"></span></div>
        <div class="fine">${pack.permissive} of ${pack.count} permissive · ${pack.roles.length} role${pack.roles.length === 1 ? '' : 's'}${pack.archived ? ` · ${pack.archived} archived` : ''}</div>
      </a>`;
  }).join('')}</div>`;
}

function packView(code) {
  const rows = dominatedRows(code.toUpperCase());
  if (!rows.length) return `<div class="empty"><strong>No pack ${esc(code)}.</strong> Open Packs to see the list.</div>`;
  const pack = state.data.packs.find((p) => p.code === code.toUpperCase());
  return `${backLink('#/packs', 'All packs')}
    <div class="view-head">${sigil(pack.code)}<div><h2>${esc(pack.domain)}</h2>
      <p><span class="code" style="font-family:ui-monospace,monospace;color:var(--amber)">${esc(pack.code)}-20</span>
      · ${pack.count} rows · ${Math.round((pack.permissive / pack.count) * 100)}% permissive
      ${pack.roles.length ? `· roles ${pack.roles.map((r) => `<a href="#/role/${esc(r)}">${esc(r)}</a>`).join(' ')}` : ''}</p></div></div>
    ${rows.map((row, i) => rowCard(row, i + 1)).join('')}`;
}

function rolesView() {
  const families = [...new Set(state.data.roles.map((r) => r.family))];
  return `<div class="view-head"><div><h2>${state.data.counts.roles} roles</h2>
      <p>Each role has a primary pack and an adjacent one at the boundary it shares with another discipline.
      Tap a role for its twenty, then read the adjacent pack.</p></div></div>
    ${families.map((family) => `<div class="card">
      <div class="family-head">${sigil(family, true)}<div class="section-title" style="margin-top:0">${esc(family)}</div></div>
      ${state.data.roles.filter((r) => r.family === family).map((role) => `<a class="role-row" href="#/role/${esc(role.id)}" style="text-decoration:none">
          <span class="id">${esc(role.id)}</span>
          <span class="name">${esc(role.role)}</span>
          <span class="packs">${esc(role.pp)}${role.sp ? ` · ${esc(role.sp)}` : ''}</span>
        </a>`).join('')}
    </div>`).join('')}`;
}

function roleView(id) {
  const role = state.data.roles.find((r) => r.id === id.toUpperCase());
  if (!role) return `<div class="empty"><strong>Unknown role ${esc(id)}.</strong> Open Roles to see the list.</div>`;
  const primary = roleRows(state.data.rows, role, false);
  const adjacent = role.sp ? roleRows(state.data.rows, { ...role, pp: role.sp, sp: '' }, false) : [];
  return `${backLink('#/roles', 'All roles')}
    <div class="view-head"><div><h2>${esc(role.role)}</h2>
      <p><span style="font-family:ui-monospace,monospace;color:var(--amber)">${esc(role.id)}</span> · ${esc(role.family)}
      · primary <a href="#/pack/${esc(role.pp)}">${esc(role.pd)}</a>${role.sp ? ` · adjacent <a href="#/pack/${esc(role.sp)}">${esc(role.sd)}</a>` : ''}</p></div></div>
    <p class="section-title">Primary pack — ${esc(role.pp)}-20</p>
    ${primary.map((row, i) => rowCard(row, i + 1)).join('')}
    ${adjacent.length ? `<p class="section-title">Adjacent pack — ${esc(role.sp)}-20</p>
      <p style="color:var(--muted);font-size:13px;margin:0 0 10px">Where this role meets the next discipline. Read these when the work crosses the boundary.</p>
      ${adjacent.map((row, i) => rowCard(row, i + 1)).join('')}` : ''}`;
}

function planView() {
  const progress = planProgress(state.data, state.plan);
  const pct = Math.round((progress.decided / progress.total) * 100);
  return `<div class="view-head"><div><h2>Plan</h2>
      <p>The 72 areas from the App Planning Master System, offline. Mark each one done or deliberately
      skipped — a written skip is a decision, an untouched row is a default.</p></div></div>
    <div class="card progress-card">
      <div class="progress-ring" style="--p:${pct}" role="img" aria-label="${pct}% decided"><span>${pct}%</span></div>
      <div>
        <div style="font-size:15px">${progress.decided} of ${progress.total} decided</div>
        <div style="color:var(--muted);font-size:13px">${progress.done} done · ${progress.skipped} skipped · ${progress.total - progress.decided} untouched</div>
      </div>
    </div>
    ${progress.layers.map((layer) => `<details class="layer" ${layer.n === 1 ? 'open' : ''}>
      <summary><span class="n">L${layer.n}</span><span class="t">${esc(layer.name)}</span>
        <span class="c">${layer.decided}/${layer.total}</span></summary>
      ${state.data.areas.filter((a) => a.layer === layer.n).map((area) => {
    const status = state.plan[area.id] || 'todo';
    return `<div class="area-row" data-status="${status}">
          <div>
            <a href="#/area/${esc(area.id)}" style="color:inherit"><span class="a-id">${esc(area.id)}</span><span class="a-title">${esc(area.title)}</span></a>
            <div class="a-owner">${esc(area.roleLabel)}${area.type === 'C' ? ' · conditional' : ''}</div>
          </div>
          <button class="status-btn" type="button" data-action="status" data-area="${esc(area.id)}" data-status="${status}"
            aria-label="Cycle status for ${esc(area.title)}, currently ${status}"
            title="Click to cycle: open → done → skipped">${status === 'done' ? '✓ Done' : status === 'skip' ? '⊘ Skipped' : '○ Open'}</button>
        </div>`;
  }).join('')}
    </details>`).join('')}
    <div class="btn-row" style="margin-top:16px">
      <button class="btn" type="button" data-action="export">Export plan</button>
      <button class="btn danger" type="button" data-action="reset-plan">Reset plan</button>
    </div>`;
}

function areaView(id) {
  const area = state.data.areas.find((a) => a.id === id.toUpperCase());
  if (!area) return `<div class="empty"><strong>Unknown area ${esc(id)}.</strong> Open Plan to see the list.</div>`;
  const status = state.plan[area.id] || 'todo';
  const role = state.data.roles.find((r) => r.id === area.role);
  const fields = [
    ['Purpose', area.purpose], ['Requirement', area.requirement], ['Options', area.options],
    ['Depends on', area.depends], ['Risks', area.risks], ['Evidence', area.evidence],
    ['Acceptance', area.acceptance], ['Lifecycle', area.lifecycle],
  ].filter(([, value]) => value);
  return `${backLink('#/plan', 'Plan')}
    <div class="view-head"><div><h2><span style="font-family:ui-monospace,monospace;color:var(--amber);font-size:15px">${esc(area.id)}</span> ${esc(area.title)}</h2>
      <p>Layer ${area.layer} · ${area.type === 'C' ? `conditional — ${esc(area.trigger || 'trigger-based')}` : 'always required'}</p></div></div>
    <div class="card">
      <dl class="kv">
        <dt>Accountable</dt><dd>${role ? `<a href="#/role/${esc(role.id)}">${esc(role.role)}</a>` : esc(area.roleLabel)}</dd>
        ${area.consultedLabels.length ? `<dt>Consulted</dt><dd>${esc(area.consultedLabels.join(', '))}</dd>` : ''}
        ${role ? `<dt>Pack</dt><dd><a href="#/pack/${esc(role.pp)}">${esc(role.pd)}</a></dd>` : ''}
      </dl>
      <div class="btn-row" style="margin-top:14px">
        <button class="btn" type="button" data-action="status" data-area="${esc(area.id)}" data-status="${status}">
          Status: ${status === 'done' ? 'done' : status === 'skip' ? 'skipped' : 'untouched'} — tap to change</button>
      </div>
    </div>
    ${fields.map(([label, value]) => `<div class="card"><div class="section-title" style="margin-top:0">${esc(label)}</div>
      <div style="font-size:14px">${esc(value)}</div></div>`).join('')}
    <p style="color:var(--muted);font-size:12px">Source: app-planning/MASTER.md · nine fields per area.</p>`;
}

function moreView() {
  const saved = state.favourites.size;
  const compared = state.compare.length;
  return `<div class="view-head"><div><h2>More</h2>
      <p>Everything else: coverage audit, comparison, saved rows, and what this app does not know.</p></div></div>
    <div class="card">
      <a class="role-row" href="#/audit"><span class="id">⌗</span><span class="name">Capability audit</span><span class="packs">coverage</span></a>
      <a class="role-row" href="#/compare"><span class="id">⇄</span><span class="name">Compare repositories</span><span class="packs">${compared}/4</span></a>
      <a class="role-row" href="#/saved"><span class="id">★</span><span class="name">Saved</span><span class="packs">${saved}</span></a>
      <a class="role-row" href="#/plan"><span class="id">✓</span><span class="name">Planning progress</span><span class="packs">72 areas</span></a>
      <a class="role-row" href="#/about"><span class="id">i</span><span class="name">About, licences and limits</span><span class="packs"></span></a>
    </div>
    <div class="card">
      <div class="section-title" style="margin-top:0">This install</div>
      <dl class="kv">
        <dt>Data</dt><dd>${num(state.data.counts.unique)} repositories · verified ${esc(state.data.generated)}</dd>
        <dt>Offline</dt><dd>works with no network; the bundle ships inside the app</dd>
        <dt>Storage</dt><dd>saved rows and plan progress stay on this device</dd>
      </dl>
      <div class="btn-row" style="margin-top:14px">
        <button class="btn primary" type="button" data-action="install">Install app</button>
        <button class="btn" type="button" data-action="export">Export plan</button>
        <label class="btn" for="import-file">Import plan</label>
        <input id="import-file" type="file" accept="application/json" hidden>
      </div>
    </div>`;
}

function auditView() {
  const result = state.auditResult;
  const families = [...new Set(state.data.roles.map((r) => r.family))];
  const roleChips = families.map((family) => `<div class="group-label">${esc(family)}</div>
    <div class="chips">${state.data.roles.filter((r) => r.family === family).map((role) => `
      <button class="chip small" type="button" data-action="audit-role" data-id="${esc(role.id)}"
        aria-pressed="${state.auditSel.roles.includes(role.id)}" title="${esc(role.role)}">${esc(role.id)} ${esc(role.role.split('/')[0].trim().slice(0, 22))}</button>`).join('')}</div>`).join('');

  const areaChips = state.data.layers.map((layer) => `<details class="layer">
      <summary><span class="n">L${layer.n}</span><span class="t">${esc(layer.name)}</span>
        <span class="c">${state.data.areas.filter((a) => a.layer === layer.n && state.auditSel.areas.includes(a.id)).length} selected</span></summary>
      <div class="chips" style="padding:10px 12px;flex-wrap:wrap">
        ${state.data.areas.filter((a) => a.layer === layer.n).map((area) => `<button class="chip small" type="button"
          data-action="audit-area" data-id="${esc(area.id)}" aria-pressed="${state.auditSel.areas.includes(area.id)}"
          title="${esc(area.title)}">${esc(area.id)}</button>`).join('')}
      </div>
    </details>`).join('');

  const results = result ? `<p class="section-title">Coverage</p>
    <div class="card" style="padding:6px 10px">
      <div class="table-wrap"><table class="coverage">
        <thead><tr><th>Domain</th><th>Roles</th><th>Opener</th></tr></thead>
        <tbody>${result.coverage.map((cov) => `<tr>
          <td>${esc(cov.domain)}<div class="fine" style="font-family:ui-monospace,monospace;font-size:10.5px;color:var(--muted)">${esc(cov.code)}-20</div></td>
          <td class="${cov.roles.length ? '' : 'gap'}">${cov.roles.length ? esc(cov.roles.slice(0, 5).join(', ')) : 'none'}</td>
          <td>${cov.opener.map((row) => `<a href="${esc(row.u)}" target="_blank" rel="noopener noreferrer">${esc(row.n)}</a>`).join('<br>')}</td>
        </tr>`).join('')}</tbody></table></div>
    </div>
    <div class="coverage-strip" role="img" aria-label="${result.coverage.length - result.gaps.length} of ${result.coverage.length} domains engaged">
      ${result.coverage.map((cov) => `<span class="${cov.roles.length ? 'on' : 'off'}" title="${esc(cov.domain)}${cov.roles.length ? '' : ' — uncovered'}"></span>`).join('')}
    </div>
    <div class="notice"><strong>${result.coverage.length - result.gaps.length} of ${result.coverage.length} domains engaged, ${result.gaps.length} uncovered.</strong>
      A gap is not automatically a defect — a single-screen internal tool does not need a localisation
      specialist. It should be a written decision rather than a default.</div>
    ${result.gaps.length ? `<div class="card"><div class="section-title" style="margin-top:0">Uncovered</div>
      ${result.gaps.map((gap) => `<div style="margin-bottom:10px;font-size:13.5px"><strong>${esc(gap.domain)}</strong>
        — no engaged role. ${rolesOwning(gap.code)}</div>`).join('')}</div>` : ''}
    ${result.unknownRoles.length || result.unknownAreas.length ? `<p style="color:var(--danger);font-size:13px">Ignored: ${esc([...result.unknownRoles, ...result.unknownAreas].join(', '))}</p>` : ''}`
    : '';

  return `${backLink('#/more', 'More')}
    <div class="view-head"><div><h2>Capability audit</h2>
      <p>Pick the roles you actually have, and any areas you already scoped. The audit says which of the
      thirteen capability domains they engage — and which are left with nobody accountable.</p></div></div>
    <div class="card">
      <div class="section-title" style="margin-top:0">Roles (${state.auditSel.roles.length})</div>
      <div class="picker">${roleChips}</div>
      <div class="section-title">Areas (${state.auditSel.areas.length})</div>
      ${areaChips}
      <div class="btn-row" style="margin-top:14px">
        <button class="btn primary" type="button" data-action="audit-run">Run audit</button>
        <button class="btn" type="button" data-action="audit-clear">Clear</button>
      </div>
    </div>
    ${results}`;
}

function rolesOwning(code) {
  const ids = state.data.roles.filter((r) => r.pp === code || r.sp === code)
    .map((r) => `${esc(r.id)} ${esc(r.role)}`).slice(0, 4);
  return ids.length ? `Roles that would own it: ${ids.join(', ')}.` : 'No role in the roster owns this domain.';
}

function compareView() {
  const rows = state.compare
    .map((url) => state.data.rows.find((row) => row.u === url))
    .filter(Boolean);
  if (!rows.length) {
    return `${backLink('#/more', 'More')}<div class="empty"><strong>Nothing to compare yet.</strong>
      Add up to four repositories with the ⇄ button on any result.</div>`;
  }
  return `${backLink('#/more', 'More')}
    <div class="view-head"><div><h2>Compare</h2><p>Same four facts for each: licence, state, quality signal, date verified.</p></div></div>
    <div class="card" style="padding:6px 10px"><div class="table-wrap"><table class="coverage">
      <thead><tr><th>Repository</th><th>Licence</th><th>State</th><th>Q</th><th></th></tr></thead>
      <tbody>${rows.map((row) => `<tr>
        <td><a href="${esc(row.u)}" target="_blank" rel="noopener noreferrer">${esc(row.n)}</a>
          <div class="fine" style="font-family:ui-monospace,monospace;font-size:10.5px;color:var(--muted)">${esc(row.s)}</div></td>
        <td><span class="badge lic-${esc(row.lc)}">${esc(row.lc === 'absent' ? 'none' : row.l)}</span></td>
        <td>${esc(row.m)}</td><td>Q${esc(row.q)}</td>
        <td><button class="star" type="button" data-action="compare" data-url="${esc(row.u)}" aria-label="Remove ${esc(row.n)}">✕</button></td>
      </tr>`).join('')}</tbody></table></div></div>
    <p style="color:var(--muted);font-size:12px">Licence and stars are what the GitHub API reported on ${esc(state.data.generated)}. They are not advice.</p>`;
}

function savedView() {
  const rows = [...state.favourites]
    .map((url) => state.data.rows.find((row) => row.u === url))
    .filter(Boolean);
  return `${backLink('#/more', 'More')}
    <div class="view-head"><div><h2>Saved</h2><p>${rows.length} row${rows.length === 1 ? '' : 's'} kept on this device.</p></div></div>
    ${rows.length ? rows.map((row) => rowCard(row, 0)).join('') : `<div class="empty"><strong>Nothing saved.</strong> Tap ☆ on any row to keep it here.</div>`}`;
}

function aboutView() {
  return `${backLink('#/more', 'More')}
    <div class="view-head"><div><h2>About</h2>
      <p>A dated catalogue of ${num(state.data.counts.unique)} repositories, ${state.data.counts.roles} professional
      roles and a 72-area planning system, bundled for offline use.</p></div></div>
    <div class="card"><dl class="kv">
      <dt>Verified</dt><dd>${esc(state.data.generated)} against the GitHub API</dd>
      <dt>Slots</dt><dd>${num(state.data.counts.slots)} roles × 20 … ${num(state.data.counts.slots)} rows, ${num(state.data.counts.unique)} unique</dd>
      <dt>Roles</dt><dd>${state.data.counts.roles}</dd>
      <dt>Assignments</dt><dd>${num(state.data.counts.assignments)} role-to-repository</dd>
      <dt>Areas</dt><dd>${state.data.counts.areas}</dd>
    </dl></div>
    <div class="card">
      <div class="section-title" style="margin-top:0">Licences</div>
      <p style="font-size:13.5px;margin:0">Code is MIT. Documents, skills and catalogue data are CC BY 4.0.
      Linked repositories keep their own licences — ${esc(licenceSummary())}. If you reuse the catalogue,
      keep the date and the qualification with it.</p>
    </div>
    <div class="card">
      <div class="section-title" style="margin-top:0">What this app does not know</div>
      <ul style="font-size:13.5px;margin:0;padding-left:18px;color:var(--muted)">
        <li>Whether any repository is safe. Nothing was executed; the static pass covers 27 of 267.</li>
        <li>Anything outside the catalogue. New libraries are invisible until the next verification.</li>
        <li>What applies to you legally. GDPR and the Nigeria Data Protection Act 2023 are named where
        relevant; this is engineering guidance, not legal advice.</li>
      </ul>
    </div>
    <div class="card">
      <div class="section-title" style="margin-top:0">Links</div>
      <p style="font-size:13.5px;margin:0">
        <a href="https://github.com/CyberElias-TechPros/skills" target="_blank" rel="noopener noreferrer">Repository</a> ·
        <a href="https://github.com/CyberElias-TechPros/skills/blob/main/README.md" target="_blank" rel="noopener noreferrer">README</a> ·
        <a href="https://github.com/CyberElias-TechPros/skills/blob/main/SECURITY.md" target="_blank" rel="noopener noreferrer">Security policy</a>
      </p>
    </div>`;
}

function licenceSummary() {
  const counts = {};
  for (const row of state.data.rows) counts[row.lc] = (counts[row.lc] || 0) + 1;
  return `${counts.permissive || 0} permissive, ${(counts.weak || 0) + (counts.strong || 0)} copyleft, ${(counts.absent || 0) + (counts.unclear || 0)} unspecified`;
}

// ---------------------------------------------------------------- render

function render() {
  const route = parseHash();
  state.route = route;
  const views = {
    search: searchView, packs: packsView, pack: () => packView(route.arg),
    roles: rolesView, role: () => roleView(route.arg), plan: planView, area: () => areaView(route.arg),
    more: moreView, audit: auditView, compare: compareView, saved: savedView, about: aboutView,
  };
  const view = $('#view');
  if (!view || !state.data) return;
  const html = (views[route.name] || searchView)();
  const heading = headingOf(html);
  document.title = heading ? `${heading} — Skills Directory` : 'Skills Directory';
  withViewTransition(() => {
    view.innerHTML = html;
    announce(heading || 'Skills Directory');
  });
  document.querySelectorAll('.tabbar a').forEach((link) => {
    const current = link.dataset.tab === (ROUTES[route.name]?.tab || 'search');
    if (current) link.setAttribute('aria-current', 'page'); else link.removeAttribute('aria-current');
  });
  $('#subtitle').textContent = `${num(state.data.counts.unique)} repos · verified ${state.data.generated}`;
  if (route.name === 'search' && state.query) {
    const input = $('#q');
    if (input && document.activeElement !== input) input.value = state.query;
  }
}

function renderResultsOnly() {
  const container = $('#results');
  if (!container) { render(); return; }
  const hits = state.query.trim()
    ? search(state.data.rows, state.query, {
      limit: 12, licence: state.licence, agent_only: state.agentOnly, active_only: state.activeOnly,
    })
    : [];
  container.innerHTML = resultsHtml(hits);
}

// ---------------------------------------------------------------- actions

const actions = {
  save(url) {
    if (state.favourites.has(url)) { state.favourites.delete(url); toast('Removed from saved'); }
    else { state.favourites.add(url); toast('Saved'); }
    saveStored();
    render();
  },
  compare(url) {
    const index = state.compare.indexOf(url);
    if (index >= 0) { state.compare.splice(index, 1); toast('Removed from compare'); }
    else if (state.compare.length >= 4) { toast('Four is the limit — remove one first'); return; }
    else { state.compare.push(url); toast('Added to compare'); }
    saveStored();
    render();
  },
  status(areaId, current) {
    const next = current === 'todo' ? 'done' : current === 'done' ? 'skip' : 'todo';
    if (next === 'todo') delete state.plan[areaId]; else state.plan[areaId] = next;
    saveStored();
    render();
  },
  filter(key, value) {
    if (key === 'licence') state.licence = value;
    if (key === 'agent') state.agentOnly = !state.agentOnly;
    if (key === 'active') state.activeOnly = !state.activeOnly;
    render();
  },
  sample(query) {
    state.query = query;
    render();
    const input = $('#q');
    if (input) { input.value = query; input.focus(); }
  },
  'clear-search'() { state.query = ''; render(); $('#q')?.focus(); },
  'audit-role'(id) {
    const list = state.auditSel.roles;
    const index = list.indexOf(id);
    if (index >= 0) list.splice(index, 1); else list.push(id);
    saveStored();
    render();
  },
  'audit-area'(id) {
    const list = state.auditSel.areas;
    const index = list.indexOf(id);
    if (index >= 0) list.splice(index, 1); else list.push(id);
    saveStored();
    render();
  },
  'audit-run'() {
    state.auditResult = audit(state.data, state.auditSel.roles, state.auditSel.areas);
    render();
    setTimeout(() => {
      const notice = document.querySelector('.notice');
      // Not every WebView implements scrollIntoView; a missing method must not throw.
      if (notice && typeof notice.scrollIntoView === 'function') {
        notice.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    }, 40);
  },
  'audit-clear'() {
    state.auditSel = { roles: [], areas: [] };
    state.auditResult = null;
    saveStored();
    render();
    toast('Selection cleared');
  },
  export() {
    const payload = {
      exported: new Date().toISOString().slice(0, 10),
      catalogue: state.data.generated,
      plan: state.plan,
      favourites: [...state.favourites],
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `skills-directory-plan-${payload.exported}.json`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    toast('Plan exported');
  },
  async install() {
    if (state.deferredPrompt) {
      state.deferredPrompt.prompt();
      const choice = await state.deferredPrompt.userChoice;
      state.deferredPrompt = null;
      toast(choice.outcome === 'accepted' ? 'Installing…' : 'Install dismissed');
      return;
    }
    toast('Use your browser menu → “Add to Home screen”');
  },
  'reset-plan'() {
    if (!confirm('Clear every plan status on this device?')) return;
    state.plan = {};
    saveStored();
    render();
    toast('Plan reset');
  },
};

document.addEventListener('click', (event) => {
  const target = event.target.closest('[data-action]');
  if (!target) return;
  const action = actions[target.dataset.action];
  if (!action) return;
  event.preventDefault();
  const arg = target.dataset.url || target.dataset.area || target.dataset.id || target.dataset.q;
  action(arg, target.dataset.status || target.dataset.value);
});

document.addEventListener('input', (event) => {
  if (event.target.id !== 'q') return;
  state.query = event.target.value;
  if (!state.route.name.startsWith('search')) return;
  renderResultsOnly();
});

window.addEventListener('hashchange', () => {
  render();
  window.scrollTo({ top: 0 });
});

document.addEventListener('change', async (event) => {
  if (event.target.id !== 'import-file' || !event.target.files?.length) return;
  try {
    const text = await event.target.files[0].text();
    const payload = JSON.parse(text);
    if (payload.plan && typeof payload.plan === 'object') {
      state.plan = payload.plan;
      if (Array.isArray(payload.favourites)) state.favourites = new Set(payload.favourites);
      saveStored();
      render();
      toast('Plan imported');
    } else {
      toast('That file has no plan in it');
    }
  } catch {
    toast('Could not read that file');
  }
});

$('#theme-toggle')?.addEventListener('click', () => {
  state.theme = THEME_CHOICES[(THEME_CHOICES.indexOf(state.theme) + 1) % THEME_CHOICES.length];
  applyTheme();
  saveStored();
  toast(state.theme === 'system'
    ? 'Following the system theme'
    : `${state.theme === 'light' ? 'Light' : 'Dark'} theme`);
});

// ---------------------------------------------------------------- keyboard

function focusSearch() {
  if (state.route.name !== 'search') {
    location.hash = '#/search';
    render();
  }
  const input = $('#q');
  if (!input) return;
  input.focus();
  if (typeof input.select === 'function') input.select();
}

$('#quick-search')?.addEventListener('click', focusSearch);

document.addEventListener('keydown', (event) => {
  const target = event.target;
  const typing = !!target && (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA' || target.isContentEditable);
  if ((event.metaKey || event.ctrlKey) && String(event.key).toLowerCase() === 'k') {
    event.preventDefault();
    focusSearch();
    return;
  }
  if (event.key === '/' && !typing) {
    event.preventDefault();
    focusSearch();
    return;
  }
  if (event.key === 'Escape' && typing && target.id === 'q') {
    if (target.value) {
      state.query = '';
      target.value = '';
      render();
      $('#q')?.focus();
    } else {
      target.blur();
    }
  }
});

window.addEventListener('beforeinstallprompt', (event) => {
  event.preventDefault();
  state.deferredPrompt = event;
});

// ---------------------------------------------------------------- boot

export async function boot(override) {
  loadStored();
  applyTheme();
  try {
    window.matchMedia('(prefers-color-scheme: light)').addEventListener('change', () => {
      if (state.theme === 'system') applyTheme();
    });
  } catch { /* WebViews without a change listener still get the right theme at boot */ }
  const data = override || await fetch('./data/catalogue.json').then((response) => response.json());
  state.data = data;
  if (!location.hash) history.replaceState(null, '', '#/search');
  render();
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('./sw.js').catch(() => { /* offline still works from cache */ });
  }
  return state;
}

if (typeof document !== 'undefined' && !globalThis.__SD_TEST__) {
  boot().catch((error) => {
    const view = $('#view');
    if (view) {
      view.innerHTML = `<div class="empty"><strong>The catalogue could not load.</strong>
        ${esc(error.message)} — if this is the first run, open the app once online.</div>`;
    }
  });
}
