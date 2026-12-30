// Justujuu Community: public pages and small data files, built from Firestore's PUBLIC collections only (cfthreads, cfreplies,
// cfindex, cfsettings; anything waiting for approval sits in cfsubs, which this function cannot read). Pages are ready-made HTML,
// so Google and a phone without JavaScript see the whole discussion. Netlify's CDN keeps each page for a minute.
//   /community  /community/c/<category>  /community/<discussion>  /sitemap-community.xml
//   /api/community/state (open?, number of discussions per page and MCQ)  /api/community/index  /api/community/page?p=/x
import { SHELL, KEY } from '../lib/community-shell.mjs';
import '../lib/community-lib.mjs';

export const config = { path: ['/community', '/community/*', '/sitemap-community.xml', '/api/community/*'] };

const C = globalThis.CF, SITE = 'https://justujuu.org';
const FS = 'https://firestore.googleapis.com/v1/projects/justujuu-df48f/databases/(default)/documents';
const val = v => !v ? undefined : 'stringValue' in v ? v.stringValue : 'booleanValue' in v ? v.booleanValue : 'timestampValue' in v ? Date.parse(v.timestampValue)
  : 'integerValue' in v ? Number(v.integerValue) : 'doubleValue' in v ? v.doubleValue : 'mapValue' in v ? obj(v.mapValue.fields) : 'arrayValue' in v ? (v.arrayValue.values || []).map(val) : null;
const obj = f => Object.fromEntries(Object.entries(f || {}).map(([k, v]) => [k, val(v)]));
const withId = d => ({ id: d.name.split('/').pop(), ...obj(d.fields) });

async function doc(path) {
  const r = await fetch(`${FS}/${path}?key=${KEY}`, { signal: AbortSignal.timeout(8000) });
  if (r.status === 404 || r.status === 403) return null;     // 403: the community rules are not published yet
  if (!r.ok) throw new Error('firestore ' + r.status);
  return withId(await r.json());
}
async function replies(thread) {
  const r = await fetch(`${FS}:runQuery?key=${KEY}`, { method: 'POST', headers: { 'content-type': 'application/json' }, signal: AbortSignal.timeout(8000), body: JSON.stringify({ structuredQuery: {
    from: [{ collectionId: 'cfreplies' }], limit: 400, where: { fieldFilter: { field: { fieldPath: 'thread' }, op: 'EQUAL', value: { stringValue: thread } } } } }) });
  if (!r.ok) throw new Error('firestore ' + r.status);
  return (await r.json()).filter(x => x.document).map(x => withId(x.document));
}
let mem = { t: 0 };
async function base() {
  if (Date.now() - mem.t < 45000) return mem;
  const [s, i] = await Promise.all([doc('cfsettings/main'), doc('cfindex/main')]);
  let list = []; try { list = JSON.parse((i && i.j) || '[]'); } catch (e) {}
  return (mem = { t: Date.now(), st: C.settings(s), list });
}
const cache = s => ({ 'cache-control': 'public, max-age=0, must-revalidate', 'netlify-cdn-cache-control': `public, s-maxage=${s}, stale-while-revalidate=${s * 3}` });
const json = (o, s = 120) => new Response(JSON.stringify(o), { headers: { 'content-type': 'application/json; charset=utf-8', ...cache(s), 'netlify-vary': 'query=p' } });
function html({ title, desc, body, canon, noindex, ld, status = 200, ttl = 60 }) {
  const head = (noindex ? '<meta name="robots" content="noindex">' : '') + (ld ? `<script type="application/ld+json">${JSON.stringify(ld).replace(/</g, '\\u003c')}</script>` : '');
  const put = { TITLE: C.esc(title), DESC: C.esc(desc), BODY: body, CANON: SITE + canon, HEAD: head };
  return new Response(SHELL.replace(/%%(TITLE|DESC|BODY|CANON|HEAD)%%/g, (m, k) => put[k]), { status, headers: { 'content-type': 'text/html; charset=utf-8', ...cache(ttl), 'netlify-vary': 'query=none' } });
}
const crumbs = a => ({ '@context': 'https://schema.org', '@type': 'BreadcrumbList', itemListElement: a.map(([name, u], i) => ({ '@type': 'ListItem', position: i + 1, name, item: SITE + u })) });

function feed(st, list, cat) {
  const L = C.arrange(cat ? list.filter(x => x.c === cat) : list, 'latest', Date.now(), { cat }), used = new Set(list.map(x => x.c));
  const name = cat ? C.catName(st, cat) : 'Justujuu Community';
  const chips = st.cats.filter(c => c.on !== false && used.has(c.id)).map(c => `<a href="/community/c/${c.id}"${c.id === cat ? ' aria-current="page"' : ''}>${C.esc(c.name)}</a>`).join('');
  return html({ canon: cat ? '/community/c/' + cat : '/community', noindex: cat ? L.length < 3 : !L.length,
    title: cat ? `${name}: Questions and Discussions | Justujuu Community` : 'Justujuu Community: Discuss CSS, PMS, MDCAT, GRE and Job Tests',
    desc: cat ? `Questions, answers and first-hand experiences on ${name}, checked by the Justujuu team before they are published. Free to read; free account to take part.`
      : 'Ask, answer and share exam experience with students across Pakistan. Every post is checked by the Justujuu team before it appears. Free to read, no login needed.',
    ld: cat ? crumbs([['Community', '/community'], [name, '/community/c/' + cat]]) : null,
    body: `<section class="band pagehead cf-head"><div class="wrap"><p class="crumb"><a href="/index.html">Home</a> › ${cat ? `<a href="/community">Community</a> › ${C.esc(name)}` : 'Community'}</p>
<h1>${C.esc(name)}</h1><p>${cat ? 'Questions, answers and experiences, newest activity first.' : 'Ask, answer and share what you learnt from your own exams. Every post is checked by the Justujuu team before it appears.'}</p>
<div class="btns"><a class="btn red" href="/community-ask${cat ? '?cat=' + cat : ''}">Ask a question</a><a class="btn ghost" href="/community-me">My discussions</a><a class="btn ghost" href="/community-rules">Rules</a></div></div></section>
<section class="band"><div class="wrap cf-feed" id="cffeed" data-cat="${cat || ''}">
${st.notice ? `<p class="notice">${C.esc(st.notice)}</p>` : ''}
<form class="cf-search" role="search"><input type="search" name="q" placeholder="Search discussions" aria-label="Search discussions" dir="auto"><button class="btn" type="submit">Search</button></form>
<div class="cf-filters" role="group" aria-label="Show">${C.FILTERS.map(([k, v]) => `<button type="button" data-f="${k}" aria-pressed="${k === 'latest'}">${v}</button>`).join('')}</div>
${chips ? `<nav class="cf-cats" aria-label="Categories"><a href="/community"${cat ? '' : ' aria-current="page"'}>All</a>${chips}</nav>` : ''}
<div id="cflist">${L.slice(0, 30).map(x => C.card(x, st)).join('') || '<p class="note">No discussions here yet. Ask the first question.</p>'}</div></div></section>` });
}
const soon = () => html({ canon: '/community', noindex: true, title: 'Justujuu Community: Opening Soon | Justujuu', desc: 'A free, moderated discussion forum for students of CSS, PMS, MDCAT, GRE and job tests in Pakistan.',
  body: `<section class="band pagehead"><div class="wrap"><h1>Justujuu Community opens soon</h1><p>A free, moderated place to ask, answer and share exam experience.</p><div class="btns"><a class="btn red" href="/ask">Ask the Justujuu team now</a><a class="btn ghost" href="/community-rules">Read the rules</a></div></div></section>` });
const gone = (title = 'This discussion is not here') => html({ canon: '/community', noindex: true, status: 404, title: title + ' | Justujuu', desc: 'The discussion may have been removed or merged.',
  body: `<section class="band pagehead"><div class="wrap"><h1>${title}</h1><p>It may have been removed, or the address is wrong.</p><div class="btns"><a class="btn red" href="/community">See all discussions</a></div></div></section>` });

export default async (req) => {
  const u = new URL(req.url), path = u.pathname.replace(/\/+$/, '').replace(/\.html$/, '');
  if (req.method !== 'GET' && req.method !== 'HEAD') return new Response('GET only', { status: 405 });
  let b;
  try { b = await base(); } catch (e) {
    console.warn('community', e.message);
    if (path.startsWith('/api/')) return new Response('{"open":false,"error":"busy"}', { status: 503, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });
    return new Response(SHELL.replace(/%%(TITLE|DESC|BODY|CANON|HEAD)%%/g, (m, k) => ({ TITLE: 'Justujuu Community', DESC: '', CANON: SITE + '/community', HEAD: '<meta name="robots" content="noindex">',
      BODY: '<section class="band pagehead"><div class="wrap"><h1>Could not load the discussions just now</h1><p>Please reload the page in a minute.</p></div></section>' }[k])), { status: 503, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'retry-after': '60' } });
  }
  const { st, list } = b;
  if (path === '/sitemap-community.xml') {
    const L = st.open ? list.filter(C.worth) : [], cats = {}; (st.open ? list : []).forEach(x => (cats[x.c] = cats[x.c] || []).push(x.la || x.at));
    const d = t => new Date(t).toISOString().slice(0, 10), last = a => Math.max(...a);
    const rows = st.open && list.length ? [['/community', d(last(list.map(x => x.la || x.at)))], ...Object.entries(cats).filter(([, a]) => a.length >= 3).map(([c, a]) => ['/community/c/' + c, d(last(a))]), ...L.map(x => ['/community/' + x.id, d(x.la || x.at)])] : [['/community-rules', '2026-12-29']];
    return new Response(`<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${rows.map(([p, t]) => `<url><loc>${SITE}${p}</loc><lastmod>${t}</lastmod></url>`).join('\n')}\n</urlset>\n`, { headers: { 'content-type': 'application/xml; charset=utf-8', ...cache(600) } });
  }
  if (path === '/api/community/state') {
    const p = {}, q = {}; if (st.open) list.forEach(x => { if (x.p) p[x.p] = (p[x.p] || 0) + 1; if (x.q) q[x.q] = (q[x.q] || 0) + 1; });
    return json({ open: !!st.open, p, q });
  }
  if (path === '/api/community/index') return json({ open: !!st.open, st: { cats: st.cats, notice: st.notice, daily: st.daily, dailyTrusted: st.dailyTrusted, gap: st.gap, maxBody: st.maxBody }, list: st.open ? list : [] }, 60);
  if (path === '/api/community/page') { const p = C.pageKey(u.searchParams.get('p')); return json({ list: st.open ? C.arrange(list.filter(x => x.p === p), 'latest').slice(0, 20) : [], cats: st.cats }); }
  if (path.startsWith('/api/')) return new Response('{}', { status: 404 });
  if (!st.open) return path === '/community' ? soon() : gone('Justujuu Community opens soon');
  if (path === '/community') return feed(st, list, '');
  const c = path.match(/^\/community\/c\/([a-z0-9-]{2,30})$/);
  if (c) return st.cats.some(x => x.id === c[1]) ? feed(st, list, c[1]) : gone('This category is not here');
  const m = path.match(/^\/community\/([a-z0-9-]{8,90})$/); if (!m) return gone();
  let t, rs;
  try { t = await doc('cfthreads/' + m[1]); if (t && !t.into) rs = await replies(t.id); } catch (e) { console.warn('community', e.message); return new Response('Please reload in a minute.', { status: 503, headers: { 'retry-after': '60' } }); }
  if (!t) return gone();
  if (t.into) return new Response(null, { status: 301, headers: { location: '/community/' + t.into, ...cache(300) } });
  t.n = rs.filter(r => r.kind === 'answer').length;
  const url = SITE + '/community/' + t.id;
  const near = C.similar(t.title, list, 0.2, t.id).map(y => y.x), more = [...near, ...C.arrange(list.filter(x => x.c === t.cat && x.id !== t.id && !near.includes(x)), 'latest')].slice(0, 5);
  return html({ canon: '/community/' + t.id, noindex: !C.worth(t), title: `${C.excerpt(t.title, 80)} | Justujuu Community`,
    desc: C.excerpt((rs.find(r => r.id === t.accepted) || rs.find(r => r.kind === 'answer' && r.label === 'official') || t).body, 155), ld: C.jsonld(t, rs, url),
    body: C.threadHtml(t, rs, st) + (more.length ? `<section class="band soft"><div class="wrap cf-w"><h2>Related discussions</h2><ul class="cf-more">${more.map(x => `<li dir="auto"><a href="/community/${x.id}">${C.esc(x.t)}</a></li>`).join('')}</ul></div></section>` : '') });
};
