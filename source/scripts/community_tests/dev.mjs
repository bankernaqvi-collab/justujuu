// Test bench: serves public/ like Netlify, runs the real functions, and stands in for Firestore (memory only), applying the real
// firestore.rules through rules.mjs. node dev.mjs [port]. Pages load firebase from /__fb/ (the tests redirect gstatic.com there).
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import {parse, allowed, TS} from './rules.mjs';
const ROOT = path.resolve(import.meta.dirname, '../../..'), PORT = +process.argv[2] || 8799, rules = parse(fs.readFileSync(ROOT + '/firestore.rules', 'utf8'));
let DB = new Map(), skew = 0, mails = []; const now = () => Date.now() + skew;
const users = {}; // uid -> token claims
const dec = v => v && v.__t !== undefined ? new TS(v.__t) : v && v.__now ? new TS(CUR) : Array.isArray(v) ? v.map(dec) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, dec(x)])) : v;
const enc = v => v instanceof TS ? {__t: v.ms} : Array.isArray(v) ? v.map(enc) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, enc(x)])) : v;
const nested = v => Array.isArray(v) && v.some(Array.isArray) || (v && typeof v === 'object' && Object.values(v).some(nested)); let CUR = 0;
export const reads = {n: 0};
function commit(uid, W) { CUR = now(); const aft = new Map(DB), plan = [];
  for (const w of W) { const before = aft.get(w.p); let data; if (w.op === 'delete') aft.delete(w.p); else { if (JSON.stringify(w.d).includes('undefined')) throw 0; if (nested(w.d)) throw {code: 'invalid-argument'}; const d = dec(w.d); for (const k in d) if (d[k] && d[k].__inc !== undefined) d[k] = ((before || {})[k] || 0) + d[k].__inc; if (w.op === 'update' && !before) throw {code: 'not-found'}; data = w.op === 'update' || w.merge ? {...before, ...d} : d; aft.set(w.p, data); } plan.push({w, data}); }
  for (const {w, data} of plan) { const before = DB.get(w.p), op = w.op === 'delete' ? 'delete' : before ? 'update' : 'create'; const r = allowed(rules, {uid, token: users[uid], op, path: w.p, data: op === 'delete' ? undefined : data, before, now: CUR}, {get: p => DB.get(p), after: p => aft.get(p)}); if (!r.ok) throw {code: 'permission-denied', at: op + ' ' + w.p, errs: r.errs}; }
  DB = aft; }
function read(uid, p) { reads.n++; const b = DB.get(p), r = allowed(rules, {uid, token: users[uid], op: 'get', path: p, before: b, now: now()}, {get: q => DB.get(q), after: q => DB.get(q)}); if (!r.ok) throw {code: 'permission-denied', at: 'get ' + p, errs: r.errs}; return b; }
const val = v => v instanceof TS ? v.ms : v && v.__t !== undefined ? v.__t : v;
function query(uid, c, W, O, lim) { const n = c.split('/').length + 1; let L = [...DB].filter(([p]) => p.startsWith(c + '/') && p.split('/').length === n);
  for (const [f, o, v] of W) L = L.filter(([, d]) => { const x = val(d[f]), y = val(v); return o === '==' ? x === y : o === '>=' ? x >= y : o === '>' ? x > y : o === 'in' ? y.includes(x) : o === 'array-contains' ? (d[f] || []).includes(v) : false; });
  if (c === 'questions' && DB.has('staff/' + uid)) return L;   // its older rule asks for the owner first and the team second: Firestore accepts that, rules.mjs is stricter
  if (O) L = L.filter(([, d]) => d[O[0]] !== undefined).sort((a, b) => (val(a[1][O[0]]) > val(b[1][O[0]]) ? 1 : -1) * (O[1] === 'desc' ? -1 : 1)); if (lim) L = L.slice(0, lim);
  // Firestore must be able to tell from the query alone that every result is readable: check each result and also an unseen document
  for (const [p, d] of L) { const r = allowed(rules, {uid, token: users[uid], op: 'list', path: p, before: d, now: now()}, {get: q => DB.get(q), after: q => DB.get(q)}); if (!r.ok) throw {code: 'permission-denied', at: 'list ' + p, errs: r.errs}; }
  const probe = Object.fromEntries(W.filter(w => w[1] === '==').map(w => [w[0], w[2]])), r = allowed(rules, {uid, token: users[uid], op: 'list', path: c + '/zz', before: probe, now: now()}, {get: q => DB.get(q), after: q => DB.get(q)}); if (!r.ok) throw {code: 'permission-denied', at: 'list ' + c, errs: r.errs};
  reads.n += Math.max(1, L.length); return L; }
const rest = v => v === null ? {nullValue: null} : v instanceof TS ? {timestampValue: new Date(v.ms).toISOString()} : typeof v === 'string' ? {stringValue: v} : typeof v === 'boolean' ? {booleanValue: v} : Number.isInteger(v) ? {integerValue: String(v)} : typeof v === 'number' ? {doubleValue: v} : Array.isArray(v) ? {arrayValue: {values: v.map(rest)}} : {mapValue: {fields: Object.fromEntries(Object.entries(v).map(([k, x]) => [k, rest(x)]))}};
const un = v => 'timestampValue' in v ? new TS(Date.parse(v.timestampValue)) : 'stringValue' in v ? v.stringValue : 'booleanValue' in v ? v.booleanValue : null;
const real = fetch; const J = (o, s = 200) => new Response(JSON.stringify(o), {status: s});
globalThis.fetch = async (u, o = {}) => { u = String(u); if (u.startsWith('https://api.brevo.com')) { mails.push(JSON.parse(o.body)); return J({}); } if (!u.startsWith('https://firestore.googleapis.com')) return real(u, o);
  const tok = ((o.headers || {}).authorization || '').replace('Bearer ', ''), uid = tok ? JSON.parse(Buffer.from(tok.split('.')[1], 'base64url')).user_id : null, U = new URL(u), p = U.pathname.split('/documents')[1], out = (q, d) => ({name: 'x/' + q, fields: rest(d).mapValue.fields});
  try { if (p === ':runQuery') { const q = JSON.parse(o.body).structuredQuery, F = q.where.compositeFilter ? q.where.compositeFilter.filters : [q.where]; return J(query(uid, q.from[0].collectionId, F.map(f => [f.fieldFilter.field.fieldPath, '==', un(f.fieldFilter.value)]), null, q.limit).map(([a, d]) => ({document: out(a, d)}))); }
    const q = p.slice(1); if (o.method === 'PATCH') { const f = JSON.parse(o.body).fields; CUR = now(); commit(uid, [{op: 'update', p: q, d: enc(Object.fromEntries(Object.entries(f).map(([k, v]) => [k, un(v)])))}]); return J({}); }
    const d = read(uid, q); return d ? J(out(q, d)) : J({}, 404); } catch (e) { return J({e}, e.code === 'permission-denied' ? 403 : 500); } };
process.env.BREVO_API_KEY = 'k'; process.env.MAIL_FROM = 'a@justujuu.org';
const com = await import(ROOT + '/netlify/functions/community.mjs'), ml = await import(ROOT + '/netlify/functions/community-mail.mjs');
const FB = fs.readFileSync(import.meta.dirname + '/fakefb.js', 'utf8'), TY = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml'};
http.createServer(async (rq, rs) => { const U = new URL(rq.url, 'http://localhost:' + PORT), b = await new Promise(r => { let s = ''; rq.on('data', d => { s += d; }); rq.on('end', () => r(s)); }), end = (s, t, x) => { rs.writeHead(s, {'content-type': t, 'access-control-allow-origin': '*'}); rs.end(x); };
  try {
    if (U.pathname.startsWith('/__fb/')) return end(200, 'text/javascript', FB);
    if (U.pathname === '/__fs') { const q = JSON.parse(b); try { let r = {}; if (q.k === 'get') { const d = read(q.uid, q.p); r = {d: d && enc(d)}; } else if (q.k === 'q') r = {L: query(q.uid, q.c, q.w, q.o, q.l).map(([p, d]) => [p, enc(d)])}; else commit(q.uid, q.W); return end(200, 'application/json', JSON.stringify(r)); } catch (e) { if (!e.code) console.error(e); return end(200, 'application/json', JSON.stringify({err: e.code || 'internal', at: e.at, errs: e.errs})); } }
    if (U.pathname === '/__ctl') { const q = JSON.parse(b); if (q.user) users[q.user.uid] = q.user.token; if (q.put) { CUR = now(); for (const [p, d] of Object.entries(q.put)) DB.set(p, dec(d)); } if (q.del) q.del.forEach(p => DB.delete(p)); if (q.skew !== undefined) skew += q.skew; if (q.reset) { DB = new Map(); mails = []; }
      const o = {mails, reads: reads.n}; if (q.dump) o.db = Object.fromEntries([...DB].filter(([p]) => p.startsWith(q.dump)).map(([p, d]) => [p, enc(d)])); return end(200, 'application/json', JSON.stringify(o)); }
    const F = /^\/(community(\/.*)?|sitemap-community\.xml|api\/community\/.*)$/.test(U.pathname) ? com : U.pathname === '/api/community-mail' ? ml : null;
    if (F) { const old = Date.now; if (F === com) Date.now = () => old() + (globalThis.__k = (globalThis.__k || 0) + 50000); const r = await F.default(new Request(U, {method: rq.method, headers: {...rq.headers, origin: 'http://localhost:1'}, ...(b ? {body: b} : {})})); Date.now = old; rs.writeHead(r.status, Object.fromEntries(r.headers)); return rs.end(Buffer.from(await r.arrayBuffer())); }
    let f = path.join(ROOT, 'public', decodeURIComponent(U.pathname)); if (f.endsWith('/')) f += 'index.html'; if (!fs.existsSync(f) && fs.existsSync(f + '.html')) f += '.html'; if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) return end(404, 'text/html', 'no'); return end(200, TY[path.extname(f)] || 'application/octet-stream', fs.readFileSync(f));
  } catch (e) { console.error(e); end(500, 'text/plain', String(e && e.stack || e)); } }).listen(PORT, () => console.log('ready ' + PORT));
