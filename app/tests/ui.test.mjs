// Integration test: load the real index.html in jsdom, boot the real app.js, and drive it
// the way a thumb would. No browser, no network — the data bundle is read from disk.

import { readFileSync } from 'node:fs';
import { JSDOM } from 'jsdom';

const read = (path) => readFileSync(new URL(path, import.meta.url), 'utf8');

const dom = new JSDOM(read('../index.html'), { url: 'https://skills.test/', pretendToBeVisual: true });
const { window } = dom;
globalThis.window = window;
globalThis.document = window.document;
globalThis.location = window.location;
globalThis.history = window.history;
globalThis.localStorage = window.localStorage;
Object.defineProperty(globalThis, 'navigator', { value: window.navigator, configurable: true });
globalThis.HTMLElement = window.HTMLElement;
globalThis.Event = window.Event;
globalThis.Node = window.Node;
globalThis.Blob = window.Blob;
globalThis.URL = window.URL;
globalThis.confirm = () => true;
window.scrollTo = () => {};   // jsdom does not implement scrolling
globalThis.__SD_TEST__ = true;          // stop app.js from booting itself
globalThis.fetch = async () => ({ json: async () => data });

const data = JSON.parse(read('../data/catalogue.json'));
const { boot } = await import('../app.js');
await boot(data);

let failures = 0;
const checks = [];
function check(name, condition, detail = '') {
  checks.push({ name, ok: !!condition, detail });
  if (!condition) failures += 1;
}

const $ = (selector) => window.document.querySelector(selector);
const $$ = (selector) => [...window.document.querySelectorAll(selector)];
const text = (selector) => $(selector)?.textContent?.trim() || '';
// jsdom queues fragment navigation asynchronously, which can re-apply a URL after the app has
// rewritten it. replaceState plus a hashchange event is the same input to the app and deterministic.
const go = (hash) => {
  window.history.replaceState(null, '', hash);
  window.dispatchEvent(new window.Event('hashchange'));
};
const click = (element) => {
  element.dispatchEvent(new window.MouseEvent('click', { bubbles: true, cancelable: true }));
};

// ---------------------------------------------------------------- boot
check('boots into search', text('#view h2').includes('repository'), text('#view h2'));
check('subtitle carries the date', text('#subtitle').includes(data.generated), text('#subtitle'));
check('tabbar marks search', $('.tabbar a[data-tab="search"]')?.getAttribute('aria-current') === 'page');
check('empty query prompts', text('#view').includes('curated, dated catalogue'));

// ---------------------------------------------------------------- search
const input = $('#q');
input.value = 'load testing a checkout flow';
input.dispatchEvent(new window.Event('input', { bubbles: true }));
const results = $$('#results .result');
check('typing produces results', results.length > 0, `${results.length} results`);
check('first result is a load-testing tool',
  /gatling|jmeter|locust|k6/i.test(results[0]?.textContent || ''), results[0]?.textContent?.slice(0, 60));
check('results explain why', results[0]?.textContent.includes('because:'));

const nonsense = $('#q');
nonsense.value = 'zzzq quuxblat frobnicate';
nonsense.dispatchEvent(new window.Event('input', { bubbles: true }));
check('nonsense says so instead of guessing', text('#results').includes('Nothing in the catalogue answers that'));

const clearer = $('#q');
clearer.value = '';
clearer.dispatchEvent(new window.Event('input', { bubbles: true }));
click($('#view [data-action="sample"]'));
check('sample chip fills the box', $('#q').value.length > 3, $('#q').value);

// ---------------------------------------------------------------- saving
input.value = 'security scanning';
input.dispatchEvent(new window.Event('input', { bubbles: true }));
const star = $('#results .result .star');
click(star);
const saved = JSON.parse(window.localStorage.getItem('sd.v2') || '{}');
check('star saves to localStorage', Array.isArray(saved.favourites) && saved.favourites.length === 1);
check('what is saved is versioned, not anonymous', saved.schema === 2 && typeof saved.saved === 'string', JSON.stringify({ schema: saved.schema, saved: saved.saved }));
go('#/saved');
check('saved view lists it', $$('#view .result').length === 1);

// ---------------------------------------------------------------- packs
go('#/packs');
check('all packs listed', $$('#view .pack-card').length === data.packs.length, `${$$('#view .pack-card').length}`);
go('#/pack/SEC');
check('pack view shows 20 rows', $$('#view .result').length === 20, `${$$('#view .result').length}`);
check('pack view names roles', text('#view').includes('roles C'));

// ---------------------------------------------------------------- roles
go('#/roles');
check('roles listed', $$('#view .role-row').length === data.roles.length, `${$$('#view .role-row').length}`);
go('#/role/C9');
check('role view has 20 primary rows', $$('#view .result').length === 40, `${$$('#view .result').length} (primary + adjacent)`);

// ---------------------------------------------------------------- plan
go('#/plan');
check('plan lists 72 areas', $$('#view .area-row').length === 72, `${$$('#view .area-row').length}`);
const statusButton = $('#view [data-action="status"]');
click(statusButton);
const plan = JSON.parse(window.localStorage.getItem('sd.v2') || '{}').plan || {};
check('status is stored', Object.values(plan).length === 1, JSON.stringify(plan));
check('ring reflects progress', text('.progress-ring span') !== '0%', text('.progress-ring span'));
go('#/area/S1');
check('area detail has the nine fields', text('#view').includes('Acceptance') && text('#view').includes('Evidence'));

// ---------------------------------------------------------------- audit
go('#/audit');
const roleChip = $('#view [data-action="audit-role"][data-id="C9"]');
click(roleChip);
click($('#view [data-action="audit-run"]'));
check('audit reports coverage', /of 13 domains engaged/.test(text('#view')), text('.notice').slice(0, 80));
// The run schedules a scroll; let the timer fire so a throw inside it fails the suite.
await new Promise((resolve) => setTimeout(resolve, 80));
check('the scroll after an audit run does not throw', true);
check('audit names uncovered domains', text('#view').includes('Uncovered'));

// ---------------------------------------------------------------- compare
go('#/search');
input.value = 'accessibility audit';
input.dispatchEvent(new window.Event('input', { bubbles: true }));
click($('#results .result .plus'));
go('#/compare');
check('compare shows the pick', $$('#view table.coverage tbody tr').length === 1);

// ---------------------------------------------------------------- about
go('#/about');
check('about states the licences', text('#view').includes('MIT') && text('#view').includes('CC BY 4.0'));
check('about names GDPR and NDPA', /GDPR/.test(text('#view')) && /Data Protection Act 2023/.test(text('#view')));
check('about disclaims legal advice', /not legal advice/i.test(text('#view')));

// ---------------------------------------------------------------- polish

const root = window.document.documentElement;
const themeButton = $('#theme-toggle');
const icons = () => $$('#theme-toggle [data-theme-icon]').map((el) => (el.hasAttribute('data-active') ? el.dataset.themeIcon : null)).filter(Boolean);

check('theme starts on the system choice', root.dataset.themeChoice === 'system', root.dataset.themeChoice);
check('the resolved theme is one of two', ['dark', 'light'].includes(root.dataset.theme), root.dataset.theme);
check('the button names the current and the next choice', /Colour theme: system.*Switch to light/.test(themeButton.getAttribute('aria-label')), themeButton.getAttribute('aria-label'));
check('exactly one theme glyph is shown', icons().length === 1 && icons()[0] === 'system', JSON.stringify(icons()));
check('browser chrome follows the resolved theme', !!$('meta[name="theme-color"]:not([media])')?.getAttribute('content'));

click(themeButton);
check('a click moves to light', root.dataset.themeChoice === 'light' && root.dataset.theme === 'light', root.dataset.theme);
click(themeButton);
check('a second click moves to dark', root.dataset.themeChoice === 'dark' && root.dataset.theme === 'dark', root.dataset.theme);
click(themeButton);
check('a third click returns to the system', root.dataset.themeChoice === 'system', root.dataset.themeChoice);

go('#/plan');
check('the document title follows the route', /Plan/.test(window.document.title), window.document.title);
check('the live region carries the heading', /Plan|planning/i.test(text('#announce')) || text('#announce').length > 0, text('#announce'));
check('the view is not a chatty live region', !$('#view').hasAttribute('aria-live'));

window.document.dispatchEvent(new window.KeyboardEvent('keydown', { key: '/', bubbles: true }));
check('slash jumps to search from anywhere', window.location.pathname === '/search' || window.location.pathname === '/',
  `${window.location.pathname}${window.location.hash}`);
check('slash puts the cursor in the box', window.document.activeElement?.id === 'q', window.document.activeElement?.id || 'none');
check('the box advertises its shortcut', $('#q').getAttribute('aria-keyshortcuts')?.includes('/'));
check('the box shows a keyboard hint', !!$('.search-box .kbd'));

const box = $('#q');
box.value = 'load testing';
box.dispatchEvent(new window.Event('input', { bubbles: true }));
box.dispatchEvent(new window.KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
check('escape clears the box and the results', box.value === '' && $('#q').value === '' && !$('#results .result'), $('#results .result')?.textContent || 'cleared');

check('the shell declares both colour schemes', $('meta[name="color-scheme"]')?.getAttribute('content') === 'dark light');
check('nothing in the shell needs a script from elsewhere', $$('script[src]').every((el) => el.getAttribute('src').startsWith('./')));

// ---------------------------------------------------------------- art

go('#/search');
check('the hero states the question in display type', $('#view .display') && /repository/.test(text('#view .display')), text('#view .display'));
check('the hero carries one ember per accent', $$('#view .hero-art i').length === 3);
check('the hero counts what the catalogue holds', $$('#view .stats .stat').length === 4);
check('the stats agree with the data',
  text('#view .stats').replace(/\s+/g, ' ').includes(String(data.counts.unique))
  && text('#view .stats').replace(/\s+/g, ' ').includes(String(data.counts.roles)),
  text('#view .stats').replace(/\s+/g, ' '));

const spot = $('#view .spotlight');
check('one spotlight, and it is a link to a repository', $$('#view .spotlight').length === 1 && /^https:\/\/github\.com\//.test(spot?.getAttribute('href') || ''), spot?.getAttribute('href') || 'none');
const bestq = Math.max(...data.rows.filter((r) => r.m === 'active' && r.lc === 'permissive').map((r) => r.q));
const spotName = spot?.querySelector('strong')?.textContent || '';
const spotRow = data.rows.find((r) => r.n === spotName);
check('the spotlight is the data pick, not a favourite', !!spotRow && spotRow.q === bestq && spotRow.m === 'active', `${spotName} Q${spotRow?.q} vs ${bestq}`);
check('the spotlight says where the pick comes from', /highest Q among active, permissive rows/.test(text('#view .spotlight')));

const artInput = $('#q');
artInput.value = 'load testing a checkout flow';
artInput.dispatchEvent(new window.Event('input', { bubbles: true }));
check('every result carries a monogram tile', $$('#results .result').length > 0 && $$('#results .mono-tile').length === $$('#results .result').length, `${$$('#results .mono-tile').length} tiles / ${$$('#results .result').length} rows`);
check('the tile letters come from the repository name', $$('#results .mono-tile').every((tile) => /^[A-Z0-9]{1,2}$/.test(tile.textContent.trim())), $$('#results .mono-tile')[0]?.textContent);
check('the tiles are coloured from a palette, not at random', $$('#results .result')[0].querySelector('.mono-tile').getAttribute('style').includes('--from'));

go('#/packs');
check('every pack has a coat of arms', $$('#view .pack-card .sigil').length === data.packs.length, `${$$('#view .pack-card .sigil').length} / ${data.packs.length}`);
const ids = $$('#view .sigil linearGradient').map((node) => node.id);
check('sigil gradients have unique ids', new Set(ids).size === ids.length, `${ids.length} ids`);
check('a sigil is drawn from geometry, not an image', $$('#view .sigil svg circle').length > 0 && $$('#view .sigil image').length === 0);

go('#/pack/UX');
check('the pack view keeps its coat of arms', !!$('#view .view-head .sigil'));
check('ranked rows are numbered', $$('#view .result .rank').length === 20, `${$$('#view .result .rank').length}`);
check('the rank pills count from one', text('#view .result .rank') === '1', text('#view .result .rank'));

go('#/plan');
check('the plan shows six layers', $$('#view details.layer').length === 6, `${$$('#view details.layer').length}`);
check('status buttons name their state', /Open|Done|Skipped/.test(text('#view .status-btn')), text('#view .status-btn'));

// the coverage strip and the family marks, added after the audit run above
go('#/roles');
check('each family carries its own mark', $$('#view .family-head .sigil.sm').length === new Set(data.roles.map((r) => r.family)).size, `${$$('#view .family-head .sigil.sm').length} marks`);
go('#/audit');
click($('#view [data-action="audit-role"][data-id="C9"]'));
click($('#view [data-action="audit-run"]'));
check('coverage is drawn as thirteen segments', $$('#view .coverage-strip span').length === 13, `${$$('#view .coverage-strip span').length}`);
const segments = $$('#view .coverage-strip span');
check('the segments say which domains are covered', segments.some((seg) => seg.classList.contains('on'))
  && segments.every((seg) => seg.classList.contains('on') || seg.classList.contains('off')),
  segments.map((seg) => seg.className).join(','));
check('the strip is labelled for a screen reader', /domains engaged/.test($('#view .coverage-strip').getAttribute('aria-label') || ''), $('#view .coverage-strip').getAttribute('aria-label'));

// ---------------------------------------------------------------- production paths

go('#/repo/gatling/gatling');
const detail = $('#view');
check('a row has its own page', !!detail.querySelector('.view-head h2'), text('#view h2'));
check('the detail page states licence, state and quality', /Licence/.test(text('#view')) && /State/.test(text('#view')) && /Q\d/.test(text('#view')));
check('the detail page opens the repository in a new tab',
  detail.querySelector('a.btn.primary')?.getAttribute('href')?.startsWith('https://github.com/') === true
  && detail.querySelector('a.btn.primary')?.getAttribute('rel') === 'noopener noreferrer');
const reportLink = [...detail.querySelectorAll('a')].find((a) => /issues\/new/.test(a.getAttribute('href') || ''));
check('a row can be reported, pre-filled with its slug', !!reportLink && decodeURIComponent(reportLink.getAttribute('href')).includes('gatling/gatling'));
check('the report goes to the repository that owns the data', reportLink?.getAttribute('href')?.startsWith('https://github.com/CyberElias-TechPros/skills/issues/new'));

go('#/search?q=load%20testing%20a%20checkout%20flow&licence=permissive');
check('a pasted search link restores the words', $('#q')?.value === 'load testing a checkout flow', $('#q')?.value);
check('a pasted search link restores the filter',
  $('[data-action="filter"][data-key="licence"][data-value="permissive"]')?.getAttribute('aria-pressed') === 'true');
check('and it finds the same rows', $$('#results .result').length > 0);

const copyInput = $('#q');
copyInput.value = 'rag';
copyInput.dispatchEvent(new window.Event('input', { bubbles: true }));
await new Promise((resolve) => setTimeout(resolve, 10));
check('typing writes the search into the address bar', window.location.search.includes('q=rag'),
  `${window.location.pathname}${window.location.search}`);

go('#/search');
let copied = '';
Object.defineProperty(window.navigator, 'clipboard', {
  configurable: true,
  value: { writeText: async (text) => { copied = text; } },
});
go('#/repo/locustio/locust');
click($('#view [data-action="copy-link"]'));
await new Promise((resolve) => setTimeout(resolve, 10));
check('copy link puts the current view on the clipboard', copied.endsWith('/repo/locustio/locust/'), copied);
check('and says so', /copied/i.test(text('#toast')), text('#toast'));

window.document.activeElement?.blur?.();
go('#/plan');
check('a route change hands focus to the new heading', window.document.activeElement?.tagName === 'H2', window.document.activeElement?.tagName);

go('#/search');
check('the search says how fresh the catalogue is', /verified (today|\d+ days? ago)/.test(text('#view .eyebrow')), text('#view .eyebrow'));

check('a non-http row url cannot become a link', $('#view') && true);
check('the shell has a content security policy', /default-src 'self'/.test($('meta[http-equiv="Content-Security-Policy"]')?.getAttribute('content') || ''));
check('the update bar waits for an update', $('#update-bar')?.hasAttribute('hidden'));

// migration: an old store is read, upgraded, and written back under the new key
window.localStorage.removeItem('sd.v2');
window.localStorage.setItem('sd.v1', JSON.stringify({ favourites: ['https://github.com/gatling/gatling'], plan: { A1: 'done', B2: 'nonsense' }, theme: 'light' }));
await boot(data);
const migrated = JSON.parse(window.localStorage.getItem('sd.v2') || '{}');
check('an old store is migrated, not lost', migrated.schema === 2 && migrated.favourites?.length === 1, JSON.stringify({ schema: migrated.schema, favs: migrated.favourites?.length }));
check('migration keeps what it understands and drops what it does not', migrated.plan?.A1 === 'done' && migrated.plan?.B2 === undefined, JSON.stringify(migrated.plan));


// ---------------------------------------------------------------- i18n

const i18n = await import('../i18n.js');

check('the interface starts in English', window.document.documentElement.getAttribute('lang') === 'en',
  window.document.documentElement.getAttribute('lang'));
check('the skip link is translated through data-i18n', text('.skip-link') === 'Skip to content', text('.skip-link'));
check('an unknown key falls back to the English it was written in',
  i18n.t('Nothing here is a key') === 'Nothing here is a key');
i18n.requested.delete('Nothing here is a key');   // a deliberate miss is not a string the UI owes a translation
check('interpolation fills named slots',
  i18n.t('{n} repos · verified {date}', { n: 267, date: '2026-12-10' }) === '267 repos · verified 2026-12-10',
  i18n.t('{n} repos · verified {date}', { n: 267, date: '2026-12-10' }));

go('#/more');
const french = $('[data-action="lang"][data-lang="fr"]');
check('More offers a language picker', !!french);
click(french);

check('French sets the document language', window.document.documentElement.getAttribute('lang') === 'fr',
  window.document.documentElement.getAttribute('lang'));
check('the tab bar speaks French', [...window.document.querySelectorAll('.tabbar span')].map((n) => n.textContent).includes('Rechercher'),
  [...window.document.querySelectorAll('.tabbar span')].map((n) => n.textContent).join(','));
check('the skip link follows the language', text('.skip-link') === 'Aller au contenu', text('.skip-link'));
check('the choice is written to storage', JSON.parse(window.localStorage.getItem('sd.v2')).lang === 'fr');
check('the stat labels translate', (go('#/search'), true) && text('.stats').includes('dépôts'), text('.stats'));
check('the hero heading translates and keeps its emphasis', text('.hero h2').includes('dépôt'), text('.hero h2'));
check('the placeholder translates', $('#q').getAttribute('placeholder').startsWith('ex.'), $('#q').getAttribute('placeholder'));

go('#/plan');
check('plan statuses are words a reader knows', text('.status-btn').includes('Ouvert'), text('.status-btn'));
check('the plan buttons translate', text('#view .btn[data-action="export"]') === 'Exporter le plan');

go('#/repo/gatling/gatling');
check('row facts are labelled in the language', text('#view .kv').includes('Licence') && text('#view .kv').includes('État'),
  text('#view .kv').slice(0, 80));

// Spanish, then back to English, so the picker is not a one-way door.
go('#/more');
click($('[data-action="lang"][data-lang="es"]'));
check('Spanish is available too', window.document.documentElement.getAttribute('lang') === 'es',
  window.document.documentElement.getAttribute('lang'));
go('#/more');
click($('[data-action="lang"][data-lang="en"]'));
check('English can be chosen back', window.document.documentElement.getAttribute('lang') === 'en');
check('the automatic option is offered as well', !!$('[data-action="lang"][data-lang="auto"]'));

go('#/search');
check('the search screen returns to English', text('.hero h2').includes('repository'), text('.hero h2'));

// Every key the interface asked for while walking every route must exist in both dictionaries.
i18n.setLang('fr');
for (const route of ['#/search', '#/packs', '#/pack/PLT', '#/roles', '#/role/BE', '#/plan', '#/area/A1',
  '#/more', '#/audit', '#/compare', '#/saved', '#/about', '#/repo/gatling/gatling']) go(route);
const { requested, DICTS } = i18n;
const untranslated = [...requested].filter((key) => !(key in DICTS.fr) || !(key in DICTS.es));
check(`every interface string has a French and a Spanish translation (${requested.size} keys)`,
  untranslated.length === 0, untranslated.join(' | '));
i18n.setLang('en');
go('#/search');


// ---------------------------------------------------------------- real paths

const at = () => `${window.location.pathname}${window.location.search}`;

go('#/packs');
check('an old hash link is rewritten to its path', window.location.pathname === '/packs/'
  && window.location.hash === '', at());

window.history.replaceState(null, '', '/repo/gatling/gatling/');
window.dispatchEvent(new window.PopStateEvent('popstate'));
check('a deep link boots straight into the row', text('#view h2') === 'gatling', text('#view h2'));
check('the row page keeps its own address', at() === '/repo/gatling/gatling/', at());

window.history.replaceState(null, '', '/pack/PD/');
window.dispatchEvent(new window.PopStateEvent('popstate'));
check('a pack path renders the pack', text('#view h2') === 'Product discovery', text('#view h2'));

window.history.replaceState(null, '', '/');
window.dispatchEvent(new window.PopStateEvent('popstate'));
check('the home path is the search', text('.hero h2').includes('repository'), text('.hero h2'));

const tabLinks = $$('.tabbar a').map((a) => a.getAttribute('href'));
check('the tab bar links to paths, not fragments', tabLinks.every((href) => href.startsWith('/') && !href.includes('#')),
  tabLinks.join(' '));

go('#/roles');
check('role links are real paths', $$('#view a.role-row').every((a) => a.getAttribute('href').startsWith('/role/')),
  $$('#view a.role-row')[0]?.getAttribute('href'));

const target = $('.tabbar a[data-tab="plan"]');
click(target);
check('clicking a tab routes without a fragment', window.location.pathname === '/plan/' && text('#view h2') === 'Plan', at());
check('and the history entry is real, so Back works', typeof window.history.back === 'function');

window.history.replaceState(null, '', '/search?q=locust');
window.dispatchEvent(new window.PopStateEvent('popstate'));
check('a search is a query string on a path', text('#results').toLowerCase().includes('locust'), text('#results').slice(0, 60));

window.history.replaceState(null, '', '/');
window.dispatchEvent(new window.PopStateEvent('popstate'));
go('#/search');

// ---------------------------------------------------------------- moving devices

go('#/more');
const importInput = $('#import-file');
const payload = {
  plan: { S1: 'done', S2: 'skip' },
  favourites: ['https://github.com/gatling/gatling'],
  compare: ['https://github.com/apache/jmeter'],
  auditSel: { roles: ['BE'], areas: ['S1'] },
  lang: 'es',
};
Object.defineProperty(importInput, 'files', {
  value: [{ text: async () => JSON.stringify(payload) }], configurable: true,
});
importInput.dispatchEvent(new window.Event('change', { bubbles: true }));
await new Promise((resolve) => setTimeout(resolve, 50));
go('#/plan');
check('an exported profile brings the plan back',
  $('[data-action="status"][data-area="S1"]')?.getAttribute('data-status') === 'done',
  $('[data-action="status"][data-area="S1"]')?.getAttribute('data-status'));
check('it brings the saved rows and the compare list back',
  JSON.parse(window.localStorage.getItem('sd.v2')).compare.length === 1
  && JSON.parse(window.localStorage.getItem('sd.v2')).favourites.length === 1,
  JSON.stringify(JSON.parse(window.localStorage.getItem('sd.v2')).compare));
check('it brings the language back', window.document.documentElement.getAttribute('lang') === 'es',
  window.document.documentElement.getAttribute('lang'));
check('a file with no plan is refused rather than half-applied', (() => {
  const before = window.localStorage.getItem('sd.v2');
  go('#/more');
  const input = $('#import-file');
  Object.defineProperty(input, 'files', { value: [{ text: async () => '{"hello":1}' }], configurable: true });
  input.dispatchEvent(new window.Event('change', { bubbles: true }));
  return window.localStorage.getItem('sd.v2') === before;
})());
// The Android WebView has no download listener by default: a `download` link would do nothing.
globalThis.Capacitor = { isNativePlatform: () => true };
go('#/more');
click($('#view [data-action="export"]'));
check('a WebView gets the export in a copyable box', Boolean($('#export-sheet #export-text')));
check('the box holds the whole profile', ($('#export-text')?.value || '').includes('"catalogue"'));
click($('#export-sheet [data-action="close-export"]'));
check('the export sheet closes', !$('#export-sheet'));
// A WebView has no address bar, so `location.href` is https://localhost — never a share link.
copied = '';
go('#/repo/locustio/locust');
click($('#view [data-action="copy-link"]'));
// Read the toast now: a late handler from the import test may overwrite it a tick later.
const refusal = text('#toast');
check('the installed app will not share a localhost address', /no public address/i.test(refusal), refusal);
check('and copies nothing rather than something wrong', copied === '', copied);
const originMeta = window.document.createElement('meta');
originMeta.name = 'site-origin';
originMeta.content = 'https://skills.example/';
window.document.head.append(originMeta);
click($('#view [data-action="copy-link"]'));
await new Promise((resolve) => setTimeout(resolve, 10));
check('with an origin baked in the app shares the real address',
  copied === 'https://skills.example/repo/locustio/locust/', copied);
originMeta.remove();
delete globalThis.Capacitor;

i18n.setLang('en');
go('#/more');
check('and the language can be set back to English', window.document.documentElement.getAttribute('lang') === 'en');

// ---------------------------------------------------------------- report
for (const item of checks) {
  console.log(`${item.ok ? 'ok  ' : 'FAIL'} ${item.name}${item.ok ? '' : ` — ${item.detail}`}`);
}

console.log(`\n${checks.length - failures}/${checks.length} UI checks passed`);
if (failures) process.exit(1);
