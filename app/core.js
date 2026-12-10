// Pure logic: search ranking, capability audit, plan maths. No DOM, no network.
//
// This is a port of router/search.py and router/audit.py. The vocabulary comes from
// lang.js, which tools/build_app.py exports from the Python source, and
// app/tests/parity.test.mjs fails the build if the two rankings ever disagree.

import { ALIASES, STOPWORDS } from './lang.js';

const SUFFIXES = ['ability', 'ibility', 'able', 'ible', 'ance', 'ence', 'ing', 'ed', 'es', 's', 'ity'];

export function tokens(text) {
  return String(text || '')
    .toLowerCase()
    .split(/[^a-z0-9+#.]+/)
    .filter((t) => t && !STOPWORDS.has(t));
}

export function aliasOf(token) {
  if (ALIASES[token]) return ALIASES[token];
  for (const suffix of SUFFIXES) {
    if (token.endsWith(suffix) && token.length > suffix.length + 3) {
      const stem = token.slice(0, -suffix.length);
      for (const candidate of [stem, stem + 'e', stem + 'y']) {
        if (ALIASES[candidate]) return ALIASES[candidate];
      }
    }
  }
  return null;
}

function overlap(query, text) {
  const hay = new Set(tokens(text));
  return query.filter((t) => hay.has(t));
}

function documentTokens(row) {
  return new Set(tokens(`${row.n} ${row.d} ${row.desc || ''}`));
}

export const DOMAIN_ORDER = ['PD', 'AI', 'UX', 'SEC', 'A11Y', 'PRIV', 'FE', 'QA', 'BE', 'SRE', 'DATA', 'GROWTH', 'SUPPORT'];

/**
 * Rank the catalogue for a question. Mirrors router/search.py exactly:
 * idf-weighted name/domain/description matches, a pack alias when the wording maps to a
 * capability, then quality and maintenance adjustments, then a rarest-word bonus.
 */
export function search(rows, query, options = {}) {
  const limit = options.limit ?? 5;
  const licence = options.licence || 'any';
  const agentOnly = !!options.agent_only;
  const activeOnly = !!options.active_only;

  const q = tokens(query);
  if (!q.length) return [];

  const packs = new Set(q.map(aliasOf).filter(Boolean));
  const docs = new Map(rows.map((row) => [row.u, documentTokens(row)]));
  const total = Math.max(docs.size, 1);

  const idf = new Map();
  for (const token of q) {
    let df = 0;
    for (const doc of docs.values()) if (doc.has(token)) df += 1;
    idf.set(token, Math.max(0.6, Math.log(total / (1 + df))));
  }

  // Rarest word the corpus actually knows; ties resolve to the earlier query word,
  // matching Python's min(key=...).
  let rarest = null;
  let rarestDf = Infinity;
  for (const token of q) {
    let df = 0;
    for (const doc of docs.values()) if (doc.has(token)) df += 1;
    if (df && df < rarestDf) { rarest = token; rarestDf = df; }
  }
  const rarestIdf = rarest ? idf.get(rarest) : 0;

  const hits = [];
  for (const row of rows) {
    let score = 0;
    const why = [];

    if (packs.has(row.p)) {
      let best = 0;
      for (const token of q) if (aliasOf(token) === row.p) best = Math.max(best, idf.get(token));
      score += 8 * best;
      why.push(`pack ${row.p} matches your wording`);
    }

    const nameHits = overlap(q, row.n.replace(/-/g, ' '));
    if (nameHits.length) {
      score += 5 * nameHits.reduce((sum, t) => sum + idf.get(t), 0);
      why.push(`name: ${nameHits.join(', ')}`);
    }
    const domainHits = overlap(q, row.d);
    if (domainHits.length) {
      score += 2.5 * domainHits.reduce((sum, t) => sum + idf.get(t), 0);
      why.push(`domain: ${domainHits.join(', ')}`);
    }
    const descHits = overlap(q, row.desc || '');
    if (descHits.length) {
      score += 2.5 * descHits.slice(0, 4).reduce((sum, t) => sum + idf.get(t), 0);
      why.push(`description: ${descHits.slice(0, 4).join(', ')}`);
    }

    if (score === 0) continue;

    score += (row.q - 3) * 0.8;
    if (row.m === 'archived') { score -= 4; why.push('archived'); }
    else if (row.m === 'dormant') { score -= 2.5; why.push('dormant: check it still applies'); }

    if (rarest && (nameHits.includes(rarest) || descHits.includes(rarest))) {
      score += 3 * rarestIdf;
      why.push(`specific: "${rarest}"`);
    }
    if (row.t === 'Agent skill') score += 0.5;

    if (licence === 'permissive' && row.lc !== 'permissive') continue;
    if (agentOnly && row.t !== 'Agent skill') continue;
    if (activeOnly && row.m !== 'active') continue;

    hits.push({ row, score, why, wordMatched: why.some((w) => !w.startsWith('pack ')) });
  }

  hits.sort((a, b) => (b.score - a.score) || (b.row.q - a.row.q) || (a.row.n < b.row.n ? -1 : a.row.n > b.row.n ? 1 : 0));
  return hits.slice(0, limit);
}

export function packRows(rows, code) {
  return rows.filter((row) => row.p === code);
}

export function roleRows(rows, role, includeAdjacent) {
  const wanted = new Set([role.pp]);
  if (includeAdjacent && role.sp) wanted.add(role.sp);
  return rows.filter((row) => wanted.has(row.p));
}

/** Mirrors router/audit.py: which capability domains a scope engages, and what is left. */
export function audit(data, roleIds = [], areaIds = []) {
  const rows = data.rows;
  const byId = new Map(data.roles.map((r) => [r.id, r]));
  const areasById = new Map(data.areas.map((a) => [a.id, a]));

  const unknownAreas = areaIds.filter((id) => !areasById.has(id.toUpperCase()));
  const selectedAreas = areaIds.map((id) => areasById.get(id.toUpperCase())).filter(Boolean);

  let engaged;
  if (!roleIds.length && !areaIds.length) engaged = data.roles.map((r) => r.id);
  else if (areaIds.length && !roleIds.length) engaged = [...new Set(selectedAreas.map((a) => a.role))].sort();
  else engaged = [...new Set([...roleIds, ...selectedAreas.map((a) => a.role)])].sort();

  const unknownRoles = engaged.filter((id) => !byId.has(id));
  engaged = engaged.filter((id) => byId.has(id));

  const coverage = DOMAIN_ORDER.map((code) => {
    const members = packRows(rows, code);
    if (!members.length) return null;
    return { code, domain: members[0].d, roles: [], areas: [], opener: members.slice(0, 3) };
  }).filter(Boolean);

  const byCode = new Map(coverage.map((c) => [c.code, c]));
  for (const id of engaged) {
    const role = byId.get(id);
    const primary = role.pp;
    for (const code of new Set([role.pp, role.sp].filter(Boolean))) {
      const cov = byCode.get(code);
      if (!cov || cov.roles.includes(id)) continue;
      cov.roles.push(id);
      if (code === primary) {
        cov.roles.sort((a, b) => (byId.get(a)?.pp !== code ? 1 : 0) - (byId.get(b)?.pp !== code ? 1 : 0));
      }
    }
  }
  for (const area of selectedAreas) {
    const role = byId.get(area.role);
    if (!role) continue;
    const cov = byCode.get(role.pp);
    if (cov) cov.areas.push(area.id);
  }

  const gaps = coverage.filter((c) => !c.roles.length);
  return { scope: { roles: roleIds.length, areas: areaIds.length }, engaged, unknownRoles, unknownAreas, coverage, gaps };
}

export function licenceClassLabel(code) {
  return {
    permissive: 'permissive', weak: 'weak copyleft', strong: 'strong copyleft',
    docs: 'docs licence', unclear: 'unclear', absent: 'no licence', other: 'other',
  }[code] || code;
}

export function planProgress(data, plan) {
  const layers = data.layers.map((layer) => {
    const areas = data.areas.filter((a) => a.layer === layer.n);
    const done = areas.filter((a) => plan[a.id] === 'done').length;
    const skipped = areas.filter((a) => plan[a.id] === 'skip').length;
    return { ...layer, total: areas.length, done, skipped, decided: done + skipped };
  });
  const total = data.areas.length;
  const done = data.areas.filter((a) => plan[a.id] === 'done').length;
  const skipped = data.areas.filter((a) => plan[a.id] === 'skip').length;
  return { layers, total, done, skipped, decided: done + skipped };
}

export const PLACEHOLDER_QUERIES = [
  'wcag evidence for procurement',
  'load testing a checkout flow',
  'gdpr consent banner',
  'threat model for an api',
  'design tokens',
];
