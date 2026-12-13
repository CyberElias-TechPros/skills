// Skills Directory — the app. Vanilla ES modules, no framework, works offline.
// All ranking and audit maths lives in core.js so it can be tested without a DOM.

import {
  search, audit, planProgress, packRows, roleRows, DOMAIN_ORDER, PLACEHOLDER_QUERIES,
  licenceClassLabel,
} from './core.js';
import { applyStaticStrings, LANGS, setLang, t } from './i18n.js';

const STORE = 'sd.v2';
const SCHEMA = 2;
const LEGACY_STORES = ['sd.v1'];
const $ = (selector) => document.querySelector(selector);
const esc = (value) => String(value ?? '').replace(/[&<>"']/g, (c) => (
  { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]
));
const num = (n) => Number(n).toLocaleString('en-GB');

const THEME_CHOICES = ['system', 'light', 'dark'];

// Where the app was served from. Every generated page lives in a directory, so a relative
// `./data/catalogue.json` would resolve to /repo/owner/name/data/… — this is the one place that
// knows the difference, and it also keeps the app working under a subdirectory deploy.
const ROOT = new URL('.', import.meta.url);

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
    const word = (choice) => t(`theme:${choice}`);
    button.setAttribute('aria-label', `${t('Colour theme')}: ${word(state.theme)} · ${t('Switch to {next}', { next: word(next) })}`);
    button.title = `${t('Colour theme')}: ${word(state.theme)}`;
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
  lang: 'auto',
  bySlug: new Map(),
  version: '',
  savedAt: '',
  storageBroken: false,
  updateReady: null,
};

// ---------------------------------------------------------------- persistence

// Everything this app remembers lives in one key, versioned, so a future change can migrate rather
// than reset. A corrupt or foreign value is ignored rather than allowed to break the boot.
function readStored() {
  const parse = (key) => {
    try {
      const value = JSON.parse(localStorage.getItem(key) || 'null');
      return value && typeof value === 'object' ? value : null;
    } catch { return null; }
  };
  const current = parse(STORE);
  if (current) return { raw: current, migrated: false };
  for (const legacy of LEGACY_STORES) {
    const old = parse(legacy);
    if (old) return { raw: old, migrated: true };
  }
  return { raw: {}, migrated: false };
}

function loadStored() {
  const { raw, migrated } = readStored();
  if (Array.isArray(raw.favourites)) {
    state.favourites = new Set(raw.favourites.filter((url) => typeof url === 'string'));
  }
  if (Array.isArray(raw.compare)) {
    state.compare = raw.compare.filter((url) => typeof url === 'string').slice(0, 4);
  }
  if (raw.plan && typeof raw.plan === 'object') {
    const plan = {};
    for (const [area, value] of Object.entries(raw.plan)) {
      if (value === 'done' || value === 'skip') plan[area] = value;
    }
    state.plan = plan;
  }
  if (raw.auditSel && typeof raw.auditSel === 'object') {
    const list = (value) => (Array.isArray(value) ? value.filter((id) => typeof id === 'string') : []);
    state.auditSel = { roles: list(raw.auditSel.roles), areas: list(raw.auditSel.areas) };
  }
  if (['system', 'light', 'dark'].includes(raw.theme)) state.theme = raw.theme;
  if (['auto', 'en', 'fr', 'es'].includes(raw.lang)) state.lang = raw.lang;
  if (typeof raw.saved === 'string') state.savedAt = raw.saved;
  if (migrated) saveStored();
}

function saveStored() {
  try {
    localStorage.setItem(STORE, JSON.stringify({
      schema: SCHEMA,
      saved: new Date().toISOString(),
      favourites: [...state.favourites], compare: state.compare, plan: state.plan,
      auditSel: state.auditSel, theme: state.theme, lang: state.lang,
    }));
    state.storageBroken = false;
  } catch {
    // Private mode, or the quota is gone. The app keeps working; it just cannot promise to remember.
    state.storageBroken = true;
  }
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
  about: { tab: 'more' }, repo: { tab: 'search' },
};

// Every view has a real path: `/repo/gatling/gatling/`, `/pack/PLT/`, `/role/BE/`, `/plan/`. A
// fragment is not a URL a search engine indexes or a chat app previews, so the address bar carries
// paths — and each one exists as a generated file. Old `#/…` links still work: they are rewritten
// to their path the moment they are opened.
const VIEW_PATHS = ['packs', 'roles', 'plan', 'more', 'audit', 'compare', 'saved', 'about'];

function parseHash() {
  const raw = (location.hash || '').replace(/^#\/?/, '');
  const [path, query = ''] = raw.split('?');
  const [name, ...rest] = path.split('/');
  const arg = rest.join('/');
  let params = null;
  try { params = new URLSearchParams(query); } catch { params = null; }
  let decoded = '';
  try { decoded = decodeURIComponent(arg); } catch { decoded = arg; }
  return { name: ROUTES[name] ? name : 'search', arg: decoded, params };
}

function parsePath() {
  let params = null;
  try { params = new URLSearchParams(location.search); } catch { params = null; }
  let path = '/';
  try { path = decodeURI(location.pathname || '/'); } catch { path = location.pathname || '/'; }
  path = path.replace(/\/+$/, '') || '/';
  const [head, ...rest] = path.replace(/^\//, '').split('/');
  const arg = rest.join('/');
  if (!head || head === 'index.html' || head === 'search') return { name: 'search', arg: '', params };
  if (['repo', 'pack', 'role', 'area'].includes(head) && arg) return { name: head, arg, params };
  if (VIEW_PATHS.includes(head) && !arg) return { name: head, arg: '', params };
  return { name: 'search', arg: '', params };
}

/** The canonical path for a slug: `owner/name` keeps its slash, every segment is escaped. */
function slugPath(prefix, slug) {
  return `/${prefix}/${String(slug).split('/').map((part) => encodeURIComponent(part)).join('/')}/`;
}

function routePath(route = state.route) {
  switch (route.name) {
    case 'repo': return slugPath('repo', route.arg);
    case 'pack': return slugPath('pack', route.arg);
    case 'role': return slugPath('role', route.arg);
    case 'area': return slugPath('area', route.arg);
    // A legacy hash carries its own query string; the path it becomes must carry it too.
    case 'search': return `/${searchQuery(route.params)}`;
    default: return VIEW_PATHS.includes(route.name) ? `/${route.name}/` : '/';
  }
}

/** Which view a URL asks for. A hash wins (legacy links), then the path. */
function parseRoute() {
  const hash = location.hash || '';
  if (/^#\/?[a-z]/.test(hash)) {
    const route = parseHash();
    route.params = route.params || new URLSearchParams();
    try { history.replaceState(null, '', routePath(route)); } catch { /* the hash still works */ }
    return route;
  }
  return parsePath();
}

function applyRoute(route) {
  if (!route || !route.params) return;
  const params = route.params;
  if (params.has('q')) state.query = String(params.get('q') || '').slice(0, 120);
  const licence = params.get('licence');
  state.licence = licence === 'permissive' ? 'permissive' : 'any';
  state.agentOnly = params.get('agent') === '1';
  state.activeOnly = params.get('active') === '1';
}

// A search is a URL someone can send: query and filters in the query string, on `/search`.
function searchQuery(from = null) {
  const params = new URLSearchParams();
  const query = from ? String(from.get('q') || '').trim() : state.query.trim();
  const licence = from ? from.get('licence') : state.licence;
  if (query) params.set('q', query);
  if (licence && licence !== 'any') params.set('licence', licence);
  if (from ? from.get('agent') === '1' : state.agentOnly) params.set('agent', '1');
  if (from ? from.get('active') === '1' : state.activeOnly) params.set('active', '1');
  const built = params.toString();
  return built ? `search?${built}` : '';
}

function syncUrl() {
  if (state.route.name !== 'search') return;
  const next = `/${searchQuery()}`;
  if (`${location.pathname}${location.search}` !== next) {
    try { history.replaceState(null, '', next); } catch { /* a WebView without history still searches */ }
  }
}

/** Move to a view without a page load; the path is real, so a reload lands in the same place. */
function navigate(path, { replace = false } = {}) {
  const method = replace ? 'replaceState' : 'pushState';
  try { history[method](null, '', path); } catch { location.assign(path); return; }
  applyRoute(parsePath());
  render();
  afterRouteChange();
}

function afterRouteChange() {
  try { window.scrollTo({ top: 0 }); } catch { /* jsdom */ }
  const heading = $('#view h2');
  const active = document.activeElement;
  const typing = !!active && (active.tagName === 'INPUT' || active.tagName === 'TEXTAREA'
    || active.tagName === 'SELECT' || active.isContentEditable);
  if (heading && !typing) {
    heading.setAttribute('tabindex', '-1');
    try { heading.focus({ preventScroll: true }); } catch { heading.focus(); }
  }
}

function daysSince(date) {
  const then = Date.parse(`${date}T00:00:00Z`);
  if (Number.isNaN(then)) return null;
  return Math.max(0, Math.round((Date.now() - then) / 86400000));
}

function freshness() {
  const days = daysSince(state.data.generated);
  if (days === null) return { days: null, label: 'date unknown', stale: false };
  return {
    days,
    label: days === 0 ? 'verified today' : `verified ${days} day${days === 1 ? '' : 's'} ago`,
    stale: days > 45,
  };
}

// A catalogue row is data, and data can be wrong or hostile; only http(s) leaves the app.
function safeUrl(url) {
  return /^https?:\/\//i.test(String(url || '')) ? String(url) : '#';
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
          <h3><a href="${slugPath('repo', row.s)}">${index ? `<span class="rank">${index}</span>` : ''}${esc(row.n)}</a></h3>
          <div class="slug">${esc(row.s)}</div>
        </div>
      </div>
      <div class="meta">${badge(row)}</div>
      ${row.desc ? `<p class="desc">${esc(row.desc)}</p>` : ''}
      ${extra}
    </div>
    <div class="actions">
      <button class="star" type="button" data-action="save" data-url="${esc(row.u)}"
        aria-pressed="${saved}" aria-label="${t(saved ? 'Remove from saved' : 'Save')} ${esc(row.n)}">${saved ? '★' : '☆'}</button>
      <button class="plus" type="button" data-action="compare" data-url="${esc(row.u)}"
        aria-pressed="${compared}" aria-label="${t(compared ? 'Remove from compare' : 'Add to compare')} ${esc(row.n)}">⇄</button>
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
      <p class="eyebrow"><span class="pulse"></span>${t('Offline catalogue')} · ${esc(freshness().label)}</p>
      <h2 class="display">${t('Find the {word}', { word: `<em>${t('repository')}</em>` })}<br>${t('to open')}</h2>
      <p class="lede">${t('Ask in your own words. The ranking is the same one the command line uses — same data, same date, {n} repositories.', { n: num(counts.unique) })}</p>
      <div class="search-box">
        <svg class="lens" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M16.5 16.5L21 21"/></svg>
        <input id="q" type="search" enterkeyhint="search" autocomplete="off" spellcheck="false"
          value="${esc(state.query)}" placeholder="${t('e.g. load testing a checkout flow')}" aria-label="${t('Search the catalogue')}"
          aria-keyshortcuts="/ Control+K">
        ${state.query ? `<button class="clear" type="button" data-action="clear-search" aria-label="${t('Clear search')}">✕</button>` : ''}
        <span class="kbd" aria-hidden="true">/</span>
      </div>
      <div class="chips" role="group" aria-label="${t('Filters')}">
        <button class="chip" type="button" data-action="filter" data-key="licence" data-value="any" aria-pressed="${state.licence === 'any'}">${t('Any licence')}</button>
        <button class="chip" type="button" data-action="filter" data-key="licence" data-value="permissive" aria-pressed="${state.licence === 'permissive'}">${t('Permissive only')}</button>
        <button class="chip" type="button" data-action="filter" data-key="agent" data-value="1" aria-pressed="${state.agentOnly}">${t('Agent skills')}</button>
        <button class="chip" type="button" data-action="filter" data-key="active" data-value="1" aria-pressed="${state.activeOnly}">${t('Active only')}</button>
      </div>
      <dl class="stats">
        <div class="stat"><dt>${t('repositories')}</dt><dd>${num(counts.unique)}</dd></div>
        <div class="stat"><dt>${t('roles')}</dt><dd>${counts.roles}</dd></div>
        <div class="stat"><dt>${t('plan areas')}</dt><dd>${counts.areas}</dd></div>
        <div class="stat"><dt>${t('packs')}</dt><dd>${counts.packs}</dd></div>
      </dl>
    </section>
    ${state.query.trim() ? '' : spotlightCard()}
    <div id="results">${resultsHtml(results)}</div>`;
}

function resultsHtml(hits) {
  if (!state.query.trim()) {
    return `<div class="notice"><strong>${t('What this is.')}</strong> ${t('A curated, dated catalogue — not a search engine over GitHub. It knows {n} repositories and says so when the answer is not one of them.', { n: num(state.data.counts.unique) })}</div>
      <div class="suggestions">${PLACEHOLDER_QUERIES.map((q) => `<button class="chip small" type="button" data-action="sample" data-q="${esc(q)}">${esc(q)}</button>`).join('')}</div>`;
  }
  if (!hits.length) {
    return `<div class="empty"><strong>${t('Nothing in the catalogue answers that.')}</strong>
      ${t('That is a real answer, not an error: {n} curated rows, twenty per domain. Try a broader phrase, or browse the packs.', { n: num(state.data.counts.unique) })}</div>`;
  }
  return `<p class="section-title">${t(hits.length === 1 ? '{n} answer · verified {date}' : '{n} answers · verified {date}',
    { n: hits.length, date: esc(state.data.generated) })}</p>
    ${hits.map((hit) => rowCard(hit.row, 0, `<p class="why">${t('because:')} ${esc(hit.why.slice(0, 3).join('; '))}${hit.wordMatched ? '' : ` · ${t('pack-level match, no repository names your words')}`}</p>`)).join('')}
    <p class="fine" style="color:var(--muted);font-size:12px;margin-top:12px">${t('A listing is not an endorsement. Nothing here was executed. Read the licence before copying code.')}</p>`;
}

function packsView() {
  return `<div class="view-head"><div><h2>${t('Capability packs')}</h2>
      <p>${t('{n} packs, twenty rows each: rows 1–5 are hand-picked entry points, the rest follow the automated signal. Every pack names its own gaps.', { n: state.data.packs.length })}</p></div></div>
    <div class="grid two">${state.data.packs.map((pack) => {
    const pct = Math.round((pack.permissive / pack.count) * 100);
    return `<a class="pack-card" href="${slugPath('pack', pack.code)}">
        <div class="pack-top">
          ${sigil(pack.code)}
          <div class="pack-title">
            <span class="code">${esc(pack.code)}-20</span>
            <h3>${esc(pack.domain)}</h3>
          </div>
        </div>
        <div class="bar"><span style="width:${pct}%"></span></div>
        <div class="fine">${t('{p} of {c} permissive', { p: pack.permissive, c: pack.count })}
          · ${t(pack.roles.length === 1 ? '{n} role' : '{n} roles', { n: pack.roles.length })}${pack.archived ? ` · ${t('{n} archived', { n: pack.archived })}` : ''}</div>
      </a>`;
  }).join('')}</div>`;
}

function packView(code) {
  const rows = dominatedRows(code.toUpperCase());
  if (!rows.length) return `<div class="empty"><strong>${t('No pack {code}.', { code: esc(code) })}</strong> ${t('Open Packs to see the list.')}</div>`;
  const pack = state.data.packs.find((p) => p.code === code.toUpperCase());
  return `${backLink('/packs/', t('All packs'))}
    <div class="view-head">${sigil(pack.code)}<div><h2>${esc(pack.domain)}</h2>
      <p><span class="code" style="font-family:ui-monospace,monospace;color:var(--amber)">${esc(pack.code)}-20</span>
      · ${t('{n} rows', { n: pack.count })} · ${t('{n}% permissive', { n: Math.round((pack.permissive / pack.count) * 100) })}
      ${pack.roles.length ? `· roles ${pack.roles.map((r) => `<a href="${slugPath('role', r)}">${esc(r)}</a>`).join(' ')}` : ''}</p></div></div>
    ${rows.map((row, i) => rowCard(row, i + 1)).join('')}`;
}


function repoView(slug) {
  const back = backLink('/', t('Search'));
  const row = state.bySlug.get(String(slug || ''));
  if (!row) {
    return `${back}<div class="empty"><strong>${t('No row called “{slug}”.', { slug: esc(slug) })}</strong>
      ${t('Rows are addressed by their owner/name slug, for example gatling/gatling. Search for it instead.')}</div>`;
  }
  const saved = state.favourites.has(row.u);
  const compared = state.compare.includes(row.u);
  const since = daysSince(row.v);
  const pack = state.data.packs.find((item) => item.code === row.p);
  const areaList = String(row.r || '').split(/\s+/).filter(Boolean)
    .map((id) => state.data.areas.find((area) => area.id === id))
    .filter(Boolean);
  const state_note = row.m === 'dormant' ? t(' — no push in the last year')
    : row.m === 'archived' ? t(' — read-only, kept for the record') : '';
  const reportBody = [
    `Row: ${row.s}`,
    `Verified: ${row.v}`,
    '',
    'What is wrong with this row? (licence, state, description, wrong domain, better alternative)',
    '',
    '---',
    `row slug: ${row.s}`,
    `catalogue: ${state.data.generated}`,
  ].join('\n');
  const report = 'https://github.com/CyberElias-TechPros/skills/issues/new?labels=data'
    + `&title=${encodeURIComponent(`Row: ${row.s}`)}&body=${encodeURIComponent(reportBody)}`;
  return `${back}
    <div class="view-head">${monogram(row)}
      <div><h2>${esc(row.n)}</h2>
        <p class="mono-line">${esc(row.s)} · ${esc(row.d)}${pack ? ` · pack ${esc(pack.code)}-20` : ''}</p>
      </div>
    </div>
    <div class="card">
      <dl class="kv">
        <dt>${t('Repository')}</dt><dd><a href="${safeUrl(row.u)}" target="_blank" rel="noopener noreferrer">${esc(row.s)} ↗</a></dd>
        <dt>${t('Type')}</dt><dd>${esc(row.t || '—')}</dd>
        <dt>${t('Licence')}</dt><dd>${esc(row.l === 'none' ? t('none detected') : row.l)} <span class="fine">${esc(licenceClassLabel(row.lc))}</span></dd>
        <dt>${t('State')}</dt><dd><span class="dot ${esc(row.m)}"></span> ${esc(row.m)}${esc(state_note)}</dd>
        <dt>${t('Quality')}</dt><dd>Q${esc(row.q)} <span class="fine">${t("the catalogue's own signal, not a review")}</span></dd>
        <dt>${t('Verified')}</dt><dd>${esc(row.v)}${since === null ? '' : ` · ${t(since === 1 ? '{n} day ago' : '{n} days ago', { n: since })}`}</dd>
      </dl>
      <div class="btn-row" style="margin-top:14px">
        <a class="btn primary" href="${safeUrl(row.u)}" target="_blank" rel="noopener noreferrer">${t('Open on GitHub ↗')}</a>
        <button class="btn" type="button" data-action="save" data-url="${esc(row.u)}" aria-pressed="${saved}">${saved ? `★ ${t('Saved')}` : `☆ ${t('Save')}`}</button>
        <button class="btn" type="button" data-action="compare" data-url="${esc(row.u)}" aria-pressed="${compared}">${compared ? `⇄ ${t('In compare')}` : `⇄ ${t('Compare')}`}</button>
        <button class="btn" type="button" data-action="copy-link">⧉ ${t('Copy link')}</button>
      </div>
    </div>
    ${row.desc ? `<div class="card"><div class="section-title" style="margin-top:0">${t('What the catalogue says it is')}</div>
      <p style="font-size:14px;margin:0">${esc(row.desc)}</p></div>` : ''}
    ${areaList.length ? `<div class="card"><div class="section-title" style="margin-top:0">${t('Planning areas it can serve ({n})', { n: areaList.length })}</div>
      <div class="chips wrap">${areaList.map((area) => `<a class="chip small" href="${slugPath('area', area.id)}">${esc(area.id)} · ${esc(area.title)}</a>`).join('')}</div></div>` : ''}
    <div class="card">
      <div class="section-title" style="margin-top:0">${t('Something wrong with this row?')}</div>
      <p style="font-size:13.5px;margin:0 0 12px;color:var(--muted)">${t('Verified is not infallible: licences change, repositories move, and a row can be the wrong fit for the words that found it. The issue this opens carries the slug and the date, so nobody has to guess which row you mean.')}</p>
      <a class="btn" href="${report}" target="_blank" rel="noopener noreferrer">${t('Report this row')}</a>
    </div>`;
}

function rolesView() {
  const families = [...new Set(state.data.roles.map((r) => r.family))];
  return `<div class="view-head"><div><h2>${t('{n} roles', { n: state.data.counts.roles })}</h2>
      <p>${t('Each role has a primary pack and an adjacent one at the boundary it shares with another discipline. Tap a role for its twenty, then read the adjacent pack.')}</p></div></div>
    ${families.map((family) => `<div class="card">
      <div class="family-head">${sigil(family, true)}<div class="section-title" style="margin-top:0">${esc(family)}</div></div>
      ${state.data.roles.filter((r) => r.family === family).map((role) => `<a class="role-row" href="${slugPath('role', role.id)}" style="text-decoration:none">
          <span class="id">${esc(role.id)}</span>
          <span class="name">${esc(role.role)}</span>
          <span class="packs">${esc(role.pp)}${role.sp ? ` · ${esc(role.sp)}` : ''}</span>
        </a>`).join('')}
    </div>`).join('')}`;
}

function roleView(id) {
  const role = state.data.roles.find((r) => r.id === id.toUpperCase());
  if (!role) return `<div class="empty"><strong>${t('Unknown role {id}.', { id: esc(id) })}</strong> ${t('Open Roles to see the list.')}</div>`;
  const primary = roleRows(state.data.rows, role, false);
  const adjacent = role.sp ? roleRows(state.data.rows, { ...role, pp: role.sp, sp: '' }, false) : [];
  return `${backLink('/roles/', t('All roles'))}
    <div class="view-head"><div><h2>${esc(role.role)}</h2>
      <p><span style="font-family:ui-monospace,monospace;color:var(--amber)">${esc(role.id)}</span> · ${esc(role.family)}
      · primary <a href="${slugPath('pack', role.pp)}">${esc(role.pd)}</a>${role.sp ? ` · adjacent <a href="${slugPath('pack', role.sp)}">${esc(role.sd)}</a>` : ''}</p></div></div>
    <p class="section-title">${t('Primary pack — {code}', { code: `${esc(role.pp)}-20` })}</p>
    ${primary.map((row, i) => rowCard(row, i + 1)).join('')}
    ${adjacent.length ? `<p class="section-title">${t('Adjacent pack — {code}', { code: `${esc(role.sp)}-20` })}</p>
      <p style="color:var(--muted);font-size:13px;margin:0 0 10px">${t('Where this role meets the next discipline. Read these when the work crosses the boundary.')}</p>
      ${adjacent.map((row, i) => rowCard(row, i + 1)).join('')}` : ''}`;
}

function planView() {
  const progress = planProgress(state.data, state.plan);
  const pct = Math.round((progress.decided / progress.total) * 100);
  return `<div class="view-head"><div><h2>${t('Plan')}</h2>
      <p>${t('The 72 areas from the App Planning Master System, offline. Mark each one done or deliberately skipped — a written skip is a decision, an untouched row is a default.')}</p></div></div>
    <div class="card progress-card">
      <div class="progress-ring" style="--p:${pct}" role="img" aria-label="${t('{pct}% decided', { pct })}"><span>${pct}%</span></div>
      <div>
        <div style="font-size:15px">${t('{n} of {m} decided', { n: progress.decided, m: progress.total })}</div>
        <div style="color:var(--muted);font-size:13px">${t('{done} done · {skipped} skipped · {open} untouched', {
    done: progress.done, skipped: progress.skipped, open: progress.total - progress.decided,
  })}</div>
      </div>
    </div>
    ${progress.layers.map((layer) => `<details class="layer" ${layer.n === 1 ? 'open' : ''}>
      <summary><span class="n">L${layer.n}</span><span class="t">${esc(layer.name)}</span>
        <span class="c">${layer.decided}/${layer.total}</span></summary>
      ${state.data.areas.filter((a) => a.layer === layer.n).map((area) => {
    const status = state.plan[area.id] || 'todo';
    return `<div class="area-row" data-status="${status}">
          <div>
            <a href="${slugPath('area', area.id)}" style="color:inherit"><span class="a-id">${esc(area.id)}</span><span class="a-title">${esc(area.title)}</span></a>
            <div class="a-owner">${esc(area.roleLabel)}${area.type === 'C' ? t(' · conditional') : ''}</div>
          </div>
          <button class="status-btn" type="button" data-action="status" data-area="${esc(area.id)}" data-status="${status}"
            aria-label="${t('Cycle status for {title}, currently {status}', { title: esc(area.title), status: status === 'done' ? t('Done') : status === 'skip' ? t('Skipped') : t('Open') })}"
            title="${t('Click to cycle: open → done → skipped')}">${status === 'done' ? `✓ ${t('Done')}` : status === 'skip' ? `⊘ ${t('Skipped')}` : `○ ${t('Open')}`}</button>
        </div>`;
  }).join('')}
    </details>`).join('')}
    <div class="btn-row" style="margin-top:16px">
      <button class="btn" type="button" data-action="export">${t('Export plan')}</button>
      <button class="btn danger" type="button" data-action="reset-plan">${t('Reset plan')}</button>
    </div>`;
}

function areaView(id) {
  const area = state.data.areas.find((a) => a.id === id.toUpperCase());
  if (!area) return `<div class="empty"><strong>${t('Unknown area {id}.', { id: esc(id) })}</strong> ${t('Open Plan to see the list.')}</div>`;
  const status = state.plan[area.id] || 'todo';
  const role = state.data.roles.find((r) => r.id === area.role);
  const fields = [
    ['Purpose', area.purpose], ['Requirement', area.requirement], ['Options', area.options],
    ['Depends on', area.depends], ['Risks', area.risks], ['Evidence', area.evidence],
    ['Acceptance', area.acceptance], ['Lifecycle', area.lifecycle],
  ].filter(([, value]) => value);
  return `${backLink('/plan/', t('Plan'))}
    <div class="view-head"><div><h2><span style="font-family:ui-monospace,monospace;color:var(--amber);font-size:15px">${esc(area.id)}</span> ${esc(area.title)}</h2>
      <p>${t('Layer {n}', { n: area.layer })} · ${area.type === 'C'
    ? t('conditional — {trigger}', { trigger: esc(area.trigger || t('trigger-based')) })
    : t('always required')}</p></div></div>
    <div class="card">
      <dl class="kv">
        <dt>${t('Accountable')}</dt><dd>${role ? `<a href="${slugPath('role', role.id)}">${esc(role.role)}</a>` : esc(area.roleLabel)}</dd>
        ${area.consultedLabels.length ? `<dt>${t('Consulted')}</dt><dd>${esc(area.consultedLabels.join(', '))}</dd>` : ''}
        ${role ? `<dt>${t('Pack')}</dt><dd><a href="${slugPath('pack', role.pp)}">${esc(role.pd)}</a></dd>` : ''}
      </dl>
      <div class="btn-row" style="margin-top:14px">
        <button class="btn" type="button" data-action="status" data-area="${esc(area.id)}" data-status="${status}">
          ${t('Status: {state} — tap to change', { state: t(status === 'done' ? 'done' : status === 'skip' ? 'skipped' : 'untouched') })}</button>
      </div>
    </div>
    ${fields.map(([label, value]) => `<div class="card"><div class="section-title" style="margin-top:0">${esc(t(label))}</div>
      <div style="font-size:14px">${esc(value)}</div></div>`).join('')}
    <p style="color:var(--muted);font-size:12px">${t('Source: app-planning/MASTER.md · nine fields per area.')}</p>`;
}

function moreView() {
  const saved = state.favourites.size;
  const compared = state.compare.length;
  return `<div class="view-head"><div><h2>${t('More')}</h2>
      <p>${t('Everything else: coverage audit, comparison, saved rows, and what this app does not know.')}</p></div></div>
    <div class="card">
      <a class="role-row" href="/audit/"><span class="id">⌗</span><span class="name">${t('Capability audit')}</span><span class="packs">${t('coverage')}</span></a>
      <a class="role-row" href="/compare/"><span class="id">⇄</span><span class="name">${t('Compare repositories')}</span><span class="packs">${compared}/4</span></a>
      <a class="role-row" href="/saved/"><span class="id">★</span><span class="name">${t('Saved')}</span><span class="packs">${saved}</span></a>
      <a class="role-row" href="/plan/"><span class="id">✓</span><span class="name">${t('Planning progress')}</span><span class="packs">${t('{n} areas', { n: 72 })}</span></a>
      <a class="role-row" href="/about/"><span class="id">i</span><span class="name">${t('About, licences and limits')}</span><span class="packs"></span></a>
    </div>
    <div class="card">
      <div class="section-title" style="margin-top:0">${t('This install')}</div>
      <dl class="kv">
        <dt>${t('Data')}</dt><dd>${num(state.data.counts.unique)} repositories · ${esc(freshness().label)}</dd>
        <dt>${t('Bundle')}</dt><dd>${state.version ? `<span class="mono">${esc(state.version)}</span>` : t('reading the build stamp…')}</dd>
        <dt>${t('Offline')}</dt><dd>${t('works with no network; the bundle ships inside the app')}</dd>
        <dt>${t('Storage')}</dt><dd>${state.storageBroken
    ? `<span class="badge lic-absent">${t('not being saved')}</span> ${t('this browser refused storage — private mode, or the quota is full')}`
    : t('saved rows and plan progress stay on this device')}</dd>
        <dt>${t('Last change')}</dt><dd>${state.savedAt ? esc(state.savedAt.slice(0, 16).replace('T', ' ')) : t('nothing saved yet')}</dd>
      </dl>
      <div class="btn-row" style="margin-top:14px">
        <button class="btn primary" type="button" data-action="install">${t('Install app')}</button>
        <button class="btn" type="button" data-action="export">${t('Export plan')}</button>
        <label class="btn" for="import-file">${t('Import plan')}</label>
        <input id="import-file" type="file" accept="application/json" hidden>
      </div>
    </div>
    <div class="card">
      <div class="section-title" style="margin-top:0">${t('Language')}</div>
      <p style="font-size:13.5px;margin:0 0 12px;color:var(--muted)">${t('Menus, buttons and messages translate. Repository names, descriptions and the catalogue’s own notes stay in the language they were written in.')}</p>
      <div class="chips wrap" role="group" aria-label="${t('Language')}">
        ${LANGS.map((entry) => `<button class="chip small" type="button" data-action="lang" data-lang="${esc(entry.code)}"
          aria-pressed="${state.lang === entry.code}">${esc(entry.label)}</button>`).join('')}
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

  const results = result ? `<p class="section-title">${t('Coverage')}</p>
    <div class="card" style="padding:6px 10px">
      <div class="table-wrap"><table class="coverage">
        <thead><tr><th>${t('Domain')}</th><th>${t('Roles')}</th><th>${t('Opener')}</th></tr></thead>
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

  return `${backLink('/more/', t('More'))}
    <div class="view-head"><div><h2>${t('Capability audit')}</h2>
      <p>Pick the roles you actually have, and any areas you already scoped. The audit says which of the
      thirteen capability domains they engage — and which are left with nobody accountable.</p></div></div>
    <div class="card">
      <div class="section-title" style="margin-top:0">${t('Roles ({n})', { n: state.auditSel.roles.length })}</div>
      <div class="picker">${roleChips}</div>
      <div class="section-title">${t('Areas ({n})', { n: state.auditSel.areas.length })}</div>
      ${areaChips}
      <div class="btn-row" style="margin-top:14px">
        <button class="btn primary" type="button" data-action="audit-run">${t('Run audit')}</button>
        <button class="btn" type="button" data-action="audit-clear">${t('Clear')}</button>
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
    return `${backLink('/more/', 'More')}<div class="empty"><strong>Nothing to compare yet.</strong>
      Add up to four repositories with the ⇄ button on any result.</div>`;
  }
  return `${backLink('/more/', 'More')}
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
  return `${backLink('/more/', 'More')}
    <div class="view-head"><div><h2>Saved</h2><p>${rows.length} row${rows.length === 1 ? '' : 's'} kept on this device.</p></div></div>
    ${rows.length ? rows.map((row) => rowCard(row, 0)).join('') : `<div class="empty"><strong>Nothing saved.</strong> Tap ☆ on any row to keep it here.</div>`}`;
}

function aboutView() {
  return `${backLink('/more/', 'More')}
    <div class="view-head"><div><h2>About</h2>
      <p>A dated catalogue of ${num(state.data.counts.unique)} repositories, ${state.data.counts.roles} professional
      roles and a 72-area planning system, bundled for offline use.</p></div></div>
    <div class="card"><dl class="kv">
      <dt>Verified</dt><dd>${esc(state.data.generated)} against the GitHub API · ${esc(freshness().label)}</dd>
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
    ${freshness().stale ? `<div class="notice"><strong>This answer is getting old.</strong> The catalogue was
      verified ${freshness().days} days ago. Licences and archived states move; run the refresh workflow, or treat
      a row as a starting point rather than a fact.</div>` : ''}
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
  const route = state.route = parseRoute();
  const views = {
    search: searchView, packs: packsView, pack: () => packView(route.arg),
    roles: rolesView, role: () => roleView(route.arg), plan: planView, area: () => areaView(route.arg),
    repo: () => repoView(route.arg),
    more: moreView, audit: auditView, compare: compareView, saved: savedView, about: aboutView,
  };
  const view = $('#view');
  if (!view || !state.data) return;
  const html = (views[route.name] || searchView)();
  const heading = headingOf(html);
  document.title = heading ? `${heading} — Skills Directory` : 'Skills Directory';
  withViewTransition(() => {
    view.innerHTML = html;
    applyStaticStrings();
    announce(heading || 'Skills Directory');
  });
  document.querySelectorAll('.tabbar a').forEach((link) => {
    const current = link.dataset.tab === (ROUTES[route.name]?.tab || 'search');
    if (current) link.setAttribute('aria-current', 'page'); else link.removeAttribute('aria-current');
  });
  $('#subtitle').textContent = t('{n} repos · verified {date}',
    { n: num(state.data.counts.unique), date: state.data.generated });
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

/** A WebView-safe export: the same JSON, in a textarea with a copy button. */
function showExportSheet(json) {
  document.getElementById('export-sheet')?.remove();
  const host = document.createElement('div');
  host.id = 'export-sheet';
  host.className = 'card';
  host.setAttribute('role', 'dialog');
  host.setAttribute('aria-modal', 'true');
  host.setAttribute('aria-label', t('Your export'));
  host.style.cssText = 'position:fixed;left:12px;right:12px;bottom:12px;z-index:60;max-height:72vh;overflow:auto';
  host.innerHTML = `<h3>${t('Your export')}</h3>
    <p class="fine">${t('This screen cannot save files. Copy the text below — it is the same JSON the browser would download.')}</p>
    <textarea id="export-text" readonly rows="10" style="width:100%;font-family:var(--mono);font-size:12px"></textarea>
    <div class="btn-row" style="margin-top:10px">
      <button class="btn primary" type="button" data-action="copy-export">${t('Copy the export')}</button>
      <button class="btn" type="button" data-action="close-export">${t('Close')}</button>
    </div>`;
  document.body.append(host);
  const box = host.querySelector('#export-text');
  box.value = json;
  box.focus();
  if (typeof box.select === 'function') box.select();
}

// ---------------------------------------------------------------- actions

const actions = {
  save(url) {
    if (state.favourites.has(url)) { state.favourites.delete(url); toast(t('Removed from saved')); }
    else { state.favourites.add(url); toast(t('Saved to this device')); }
    saveStored();
    render();
  },
  compare(url) {
    const index = state.compare.indexOf(url);
    if (index >= 0) { state.compare.splice(index, 1); toast(t('Removed from compare')); }
    else if (state.compare.length >= 4) { toast(t('Four is the limit — remove one first')); return; }
    else { state.compare.push(url); toast(t('Added to compare')); }
    saveStored();
    render();
  },
  status(areaId, current) {
    const next = current === 'todo' ? 'done' : current === 'done' ? 'skip' : 'todo';
    if (next === 'todo') delete state.plan[areaId]; else state.plan[areaId] = next;
    saveStored();
    render();
  },
  lang(code) {
    state.lang = ['auto', 'en', 'fr', 'es'].includes(code) ? code : 'auto';
    setLang(state.lang);
    saveStored();
    render();
    applyStaticStrings();
    toast(t('Language set to {name}', { name: LANGS.find((entry) => entry.code === state.lang)?.label || 'English' }));
  },
  filter(key, value) {
    if (key === 'licence') state.licence = value;
    if (key === 'agent') state.agentOnly = !state.agentOnly;
    if (key === 'active') state.activeOnly = !state.activeOnly;
    syncUrl();
    render();
  },
  sample(query) {
    state.query = query;
    syncUrl();
    render();
    const input = $('#q');
    if (input) { input.value = query; input.focus(); }
  },
  'clear-search'() { state.query = ''; syncUrl(); render(); $('#q')?.focus(); },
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
    toast(t('Selection cleared'));
  },
  export() {
    const payload = {
      exported: new Date().toISOString().slice(0, 10),
      catalogue: state.data.generated,
      // Everything a person would miss on a new device: it is the whole "sync" this app offers.
      plan: state.plan,
      favourites: [...state.favourites],
      compare: state.compare,
      auditSel: state.auditSel,
      lang: state.lang,
    };
    const json = JSON.stringify(payload, null, 2);
    // The Android WebView has no download listener by default: a link with `download` would do
    // nothing at all. Offer the same bytes in a box the reader can copy instead.
    if (globalThis.Capacitor?.isNativePlatform?.()) {
      showExportSheet(json);
      return;
    }
    const blob = new Blob([json], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `skills-directory-plan-${payload.exported}.json`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    toast(t('Plan exported'));
  },
  'copy-export'() {
    const box = document.getElementById('export-text');
    if (!box) return;
    box.select();
    let copied = false;
    try { copied = document.execCommand('copy'); } catch { copied = false; }
    toast(t(copied ? 'Copied — paste it wherever you keep files' : 'Select the text above and copy it'));
  },
  'close-export'() {
    document.getElementById('export-sheet')?.remove();
  },
  async install() {
    if (state.deferredPrompt) {
      state.deferredPrompt.prompt();
      const choice = await state.deferredPrompt.userChoice;
      state.deferredPrompt = null;
      toast(choice.outcome === 'accepted' ? t('Installing…') : t('Install dismissed'));
      return;
    }
    toast(t('Use your browser menu → “Add to Home screen”'));
  },
  async 'copy-link'() {
    // In the installed app the address bar says https://localhost, which is nobody's share link.
    // The build bakes the public origin in when one has been configured; until then, say so.
    const native = Boolean(globalThis.Capacitor?.isNativePlatform?.());
    const origin = document.querySelector('meta[name="site-origin"]')?.getAttribute('content') || '';
    if (native && !origin) {
      toast(t('This build has no public address yet, so there is no link to share. The same row on the website has one.'));
      return;
    }
    const route = location.hash.startsWith('#/') ? `/${location.hash}` : `${location.pathname}${location.search}`;
    const url = native ? `${origin.replace(/\/+$/, '')}${route}` : location.href;
    try {
      await navigator.clipboard.writeText(url);
      toast(t('Link copied'));
      return;
    } catch { /* no clipboard permission, or no clipboard at all */ }
    const field = document.createElement('textarea');
    field.value = url;
    field.setAttribute('readonly', '');
    field.style.position = 'fixed';
    field.style.top = '-1000px';
    document.body.append(field);
    field.select();
    let copied = false;
    try { copied = document.execCommand('copy'); } catch { copied = false; }
    field.remove();
    toast(t(copied ? 'Link copied' : 'Copy failed — the address bar has the link'));
  },
  retry() {
    if (typeof location.reload === 'function') location.reload();
    else location.href = location.href;
  },
  'reset-plan'() {
    if (!confirm('Clear every plan status on this device?')) return;
    state.plan = {};
    saveStored();
    render();
    toast(t('Plan reset'));
  },
};

document.addEventListener('click', (event) => {
  const target = event.target.closest('[data-action]');
  if (!target) return;
  const action = actions[target.dataset.action];
  if (!action) return;
  event.preventDefault();
  const arg = target.dataset.url || target.dataset.area || target.dataset.id || target.dataset.q
    || target.dataset.lang;
  action(arg, target.dataset.status || target.dataset.value);
});

document.addEventListener('input', (event) => {
  if (event.target.id !== 'q') return;
  state.query = event.target.value;
  if (!state.route.name.startsWith('search')) return;
  // replaceState adds no history entry, so the address bar can be kept honest on every keystroke.
  syncUrl();
  renderResultsOnly();
});

// A hash is a legacy link: rewrite it to its path, then render it like any other route.
window.addEventListener('hashchange', () => {
  applyRoute(parseRoute());
  render();
  afterRouteChange();
});

window.addEventListener('popstate', () => {
  applyRoute(parsePath());
  render();
  afterRouteChange();
});

// Real paths are also real links: intercept the ones inside the app and route them, so a click is
// instant but a crawler, a middle-click and "open in new tab" all still get the document.
document.addEventListener('click', (event) => {
  if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey
      || event.shiftKey || event.altKey) return;
  const anchor = event.target.closest && event.target.closest('a[href]');
  if (!anchor || anchor.hasAttribute('data-action') || anchor.dataset.external) return;
  const href = anchor.getAttribute('href') || '';
  if (!href.startsWith('/') || href.startsWith('//')) return;
  if (anchor.target && anchor.target !== '_self') return;
  if (href.startsWith('/icons/') || /\.(png|svg|json|txt|webmanifest|js|css)$/.test(href)) return;
  event.preventDefault();
  navigate(href);
});

document.addEventListener('change', async (event) => {
  if (event.target.id !== 'import-file' || !event.target.files?.length) return;
  try {
    const text = await event.target.files[0].text();
    const payload = JSON.parse(text);
    if (payload.plan && typeof payload.plan === 'object') {
      state.plan = payload.plan;
      if (Array.isArray(payload.favourites)) state.favourites = new Set(payload.favourites);
      if (Array.isArray(payload.compare)) {
        state.compare = payload.compare.filter((url) => typeof url === 'string').slice(0, 4);
      }
      if (payload.auditSel && typeof payload.auditSel === 'object') {
        const list = (value) => (Array.isArray(value) ? value.filter((id) => typeof id === 'string') : []);
        state.auditSel = { roles: list(payload.auditSel.roles), areas: list(payload.auditSel.areas) };
      }
      if (['auto', 'en', 'fr', 'es'].includes(payload.lang)) {
        state.lang = payload.lang;
        setLang(state.lang);
      }
      saveStored();
      render();
      applyStaticStrings();
      toast(t('Plan imported'));
    } else {
      toast(t('That file has no plan in it'));
    }
  } catch {
    toast(t('Could not read that file'));
  }
});

$('#theme-toggle')?.addEventListener('click', () => {
  state.theme = THEME_CHOICES[(THEME_CHOICES.indexOf(state.theme) + 1) % THEME_CHOICES.length];
  applyTheme();
  saveStored();
  toast(state.theme === 'system'
    ? t('Following the system theme')
    : t(state.theme === 'light' ? 'Light theme' : 'Dark theme'));
});

// ---------------------------------------------------------------- keyboard

function focusSearch() {
  const put = () => {
    const input = $('#q');
    if (!input) return false;
    input.focus();
    if (typeof input.select === 'function') input.select();
    return true;
  };
  if (state.route.name !== 'search') navigate('/');
  // The view swap may be deferred to the next frame by the transition, so retry rather than race.
  if (put()) return;
  const retry = (tries) => {
    if (put() || tries <= 0) return;
    requestAnimationFrame(() => retry(tries - 1));
  };
  retry(5);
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
  setLang(state.lang);
  applyStaticStrings();
  applyTheme();
  applyRoute(parseRoute());
  try {
    window.matchMedia('(prefers-color-scheme: light)').addEventListener('change', () => {
      if (state.theme === 'system') applyTheme();
    });
  } catch { /* WebViews without a change listener still get the right theme at boot */ }
  const data = override || await fetch(new URL('data/catalogue.json', ROOT)).then((response) => response.json());
  state.data = data;
  state.bySlug = new Map((data.rows || []).map((row) => [row.s, row]));
  render();
  loadVersion();
  registerWorker();
  return state;
}

async function loadVersion() {
  try {
    const response = await fetch(new URL('data/version.txt', ROOT));
    const stamp = (await response.text()).trim();
    if (!stamp) return;
    state.version = stamp;
    if (['more', 'about'].includes(state.route?.name || parsePath().name)) render();
  } catch { /* the build stamp is a nicety, not a dependency */ }
}

function showUpdateBar(worker) {
  const bar = $('#update-bar');
  if (!bar || state.updateReady === worker) return;
  state.updateReady = worker;
  bar.hidden = false;
  $('#update-reload')?.addEventListener('click', () => {
    try { worker.postMessage({ type: 'SKIP_WAITING' }); } catch { /* next load picks it up */ }
    location.reload();
  }, { once: true });
}

// A new shell is worth interrupting for exactly once: it means a fix or a new catalogue is waiting.
function registerWorker() {
  if (!('serviceWorker' in navigator)) return;
  navigator.serviceWorker.register(new URL('sw.js', ROOT)).then((registration) => {
    const offer = (worker) => {
      if (!worker) return;
      const check = () => { if (worker.state === 'installed' && navigator.serviceWorker.controller) showUpdateBar(worker); };
      worker.addEventListener('statechange', check);
      check();
    };
    if (registration.waiting) offer(registration.waiting);
    registration.addEventListener('updatefound', () => offer(registration.installing));
  }).catch(() => { /* offline still works from cache */ });
}

if (typeof document !== 'undefined' && !globalThis.__SD_TEST__) {
  boot().catch((error) => {
    const view = $('#view');
    if (view) {
      view.innerHTML = `<div class="empty"><strong>${t('The catalogue could not load.')}</strong>
        ${esc(error.message)} — ${t('if this is the first run, open the app once online.')}
        <div class="btn-row" style="margin-top:14px;justify-content:center">
          <button class="btn primary" type="button" data-action="retry">${t('Try again')}</button>
        </div></div>`;
    }
  });
}
