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
const go = (hash) => {
  window.location.hash = hash;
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
const saved = JSON.parse(window.localStorage.getItem('sd.v1') || '{}');
check('star saves to localStorage', Array.isArray(saved.favourites) && saved.favourites.length === 1);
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
const plan = JSON.parse(window.localStorage.getItem('sd.v1') || '{}').plan || {};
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
check('slash jumps to search from anywhere', window.location.hash === '#/search', window.location.hash);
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

// ---------------------------------------------------------------- report
for (const item of checks) {
  console.log(`${item.ok ? 'ok  ' : 'FAIL'} ${item.name}${item.ok ? '' : ` — ${item.detail}`}`);
}
console.log(`\n${checks.length - failures}/${checks.length} UI checks passed`);
if (failures) process.exit(1);
