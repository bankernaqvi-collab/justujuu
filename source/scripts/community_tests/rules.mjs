// A small evaluator for the Firestore rules language, enough to run the real firestore.rules file in tests (the official emulator
// cannot be downloaded in this environment). Parses the file; an error inside a rule means "deny", as in Firestore.
export class TS { constructor(ms) { this.ms = ms; } }
class Dur { constructor(ms) { this.ms = ms; } }
class Path { constructor(p) { this.p = p; } }
class SetX { constructor(a) { this.a = [...a]; } }
function lex(src) {
  const out = [], re = /\s+|\/\/[^\n]*|('(?:\\.|[^'\\])*')|(\d+(?:\.\d+)?)|([A-Za-z_]\w*)|(==|!=|<=|>=|&&|\|\||[{}()\[\].,;:?!<>+\-*\/%=$])/gy; let m; re.lastIndex = 0;
  while (re.lastIndex < src.length) { const at = re.lastIndex; m = re.exec(src); if (!m) throw new Error('lex at ' + src.slice(at, at + 40));
    if (m[1]) out.push({t: 's', v: m[1].slice(1, -1).replace(/\\(.)/g, '$1')}); else if (m[2]) out.push({t: 'n', v: +m[2]}); else if (m[3]) out.push({t: 'i', v: m[3]}); else if (m[4]) out.push({t: 'p', v: m[4], ws: /\s/.test(src[at - 1] || ' ')}); }
  return out;
}
export function parse(src) {
  const T = lex(src); let i = 0; const pk = (o = 0) => T[i + o] || {}, is = (v, o = 0) => pk(o).v === v && pk(o).t !== 's', eat = v => { if (!is(v)) throw new Error(`expected ${v} got ${JSON.stringify(pk())} at ${i}: ${T.slice(i - 6, i + 3).map(x => x.v).join(' ')}`); return T[i++]; };
  const path = () => { const segs = []; while (is('/')) { i++; if (is('$')) { i++; eat('('); segs.push({e: expr()}); eat(')'); } else if (is('(')) { i++; const n = T[i++].v; eat(')'); segs.push({s: `(${n})`}); } else if (is('{')) { i++; const v = T[i++].v; eat('}'); segs.push({v}); } else segs.push({s: T[i++].v}); } return segs; };
  const prim = () => { const k = pk();
    if (is('(')) { i++; const e = expr(); eat(')'); return e; } if (is('[')) { i++; const a = []; while (!is(']')) { a.push(expr()); if (is(',')) i++; } i++; return {k: 'list', a}; }
    if (is('/')) return {k: 'path', a: path()}; i++;
    if (k.t === 's' || k.t === 'n') return {k: 'lit', v: k.v}; if (k.v === 'true' || k.v === 'false') return {k: 'lit', v: k.v === 'true'}; if (k.v === 'null') return {k: 'lit', v: null};
    if (k.t === 'i') return {k: 'id', v: k.v}; throw new Error('unexpected ' + JSON.stringify(k)); };
  const post = () => { let e = prim(); for (;;) { if (is('.')) { i++; e = {k: 'mem', e, n: T[i++].v}; } else if (is('[')) { i++; const x = expr(); eat(']'); e = {k: 'idx', e, x}; } else if (is('(')) { i++; const a = []; while (!is(')')) { a.push(expr()); if (is(',')) i++; } i++; e = {k: 'call', e, a}; } else return e; } };
  const un = () => { if (is('!')) { i++; return {k: 'not', e: un()}; } if (is('-')) { i++; return {k: 'neg', e: un()}; } return post(); };
  const lv = [['||'], ['&&'], ['==', '!='], ['<', '<=', '>', '>=', 'in', 'is'], ['+', '-'], ['*', '%']];
  const bin = n => { if (n === lv.length) return un(); let l = bin(n + 1); while (lv[n].some(o => is(o))) { const o = T[i++].v; if (o === 'is') { l = {k: 'is', e: l, t: T[i++].v}; continue; } l = {k: 'bin', o, l, r: bin(n + 1)}; } return l; };
  function expr() { const c = bin(0); if (is('?')) { i++; const a = expr(); eat(':'); return {k: 'if', c, a, b: expr()}; } return c; }
  const block = () => { const b = {fns: {}, allows: [], subs: []}; eat('{'); while (!is('}')) {
    if (is('match')) { i++; const p = path(); b.subs.push({p, b: block()}); }
    else if (is('function')) { i++; const n = T[i++].v; eat('('); const ps = []; while (!is(')')) { ps.push(T[i++].v); if (is(',')) i++; } i++; eat('{'); const lets = []; while (is('let')) { i++; const v = T[i++].v; eat('='); lets.push([v, expr()]); eat(';'); } eat('return'); const r = expr(); eat(';'); eat('}'); b.fns[n] = {ps, lets, r}; }
    else { eat('allow'); const ops = [T[i++].v]; while (is(',')) { i++; ops.push(T[i++].v); } eat(':'); eat('if'); b.allows.push({ops, e: expr()}); eat(';'); } } i++; return b; };
  while (!is('service')) i++; i += 1; while (!is('{')) i++; return block();
}
const eq = (a, b) => { if (a instanceof TS && b instanceof TS) return a.ms === b.ms; if (a && b && typeof a === 'object' && typeof b === 'object') { const x = JSON.stringify(sorted(a)), y = JSON.stringify(sorted(b)); return x === y; } return a === b; };
const sorted = o => Array.isArray(o) ? o.map(sorted) : o instanceof TS ? {ts: o.ms} : o && typeof o === 'object' ? Object.fromEntries(Object.keys(o).sort().map(k => [k, sorted(o[k])])) : o;
const num = v => v instanceof TS || v instanceof Dur ? v.ms : v;
/* req: {uid, token, op, path: 'a/b', data (after), before, now}; dbs: {get(path), after(path)} -> data or undefined */
export function allowed(root, q, dbs) {
  const seen = new Set(); let calls = 0; const lookup = (p, aft) => { const k = (aft ? 'A' : 'B') + p; if (!seen.has(k)) { seen.add(k); calls++; } if (calls > 20) throw new Error('too many document reads in a rule'); return aft ? dbs.after(p) : dbs.get(p); };
  const segs = ('databases/(default)/documents/' + q.path).split('/'); const res = d => d === undefined ? null : {data: d, id: segs[segs.length - 1]};
  const request = {auth: q.uid ? {uid: q.uid, token: q.token || {}} : null, time: new TS(q.now), resource: q.data === undefined ? null : {data: q.data}}, resource = res(q.before);
  const callFn = (f, args, env, fns) => { const e2 = {...env}; f.ps.forEach((p, n) => { e2[p] = args[n]; }); f.lets.forEach(([v, x]) => { e2[v] = ev(x, e2, fns); }); return ev(f.r, e2, fns); };
  function ev(n, env, fns) { switch (n.k) {
    case 'lit': return n.v; case 'list': return n.a.map(x => ev(x, env, fns));
    case 'path': return new Path(n.a.map(s => s.e ? ev(s.e, env, fns) : s.s).join('/').replace(/^databases\/[^/]+\/documents\//, ''));
    case 'id': if (n.v in env) return env[n.v]; if (n.v === 'request') return request; if (n.v === 'resource') return resource; throw new Error('unknown ' + n.v);
    case 'not': { const v = ev(n.e, env, fns); if (typeof v !== 'boolean') throw new Error('! on non-bool'); return !v; } case 'neg': return -ev(n.e, env, fns);
    case 'if': { const c = ev(n.c, env, fns); if (typeof c !== 'boolean') throw new Error('?: on non-bool'); return ev(c ? n.a : n.b, env, fns); }
    case 'is': { const v = ev(n.e, env, fns); return {string: typeof v === 'string', bool: typeof v === 'boolean', int: Number.isInteger(v), number: typeof v === 'number', list: Array.isArray(v), map: v && v.constructor === Object, timestamp: v instanceof TS}[n.t] || false; }
    case 'mem': { const o = ev(n.e, env, fns); if (o == null) throw new Error('null.' + n.n); if (!(n.n in o) || typeof o !== 'object') throw new Error('no field ' + n.n); return o[n.n]; }
    case 'idx': { const o = ev(n.e, env, fns), x = ev(n.x, env, fns); if (o == null || !(x in o)) throw new Error('no index ' + x); return o[x]; }
    case 'bin': { if (n.o === '||' || n.o === '&&') { const l = ev(n.l, env, fns); if (typeof l !== 'boolean') throw new Error('bool'); if (l === (n.o === '||')) return l; const r = ev(n.r, env, fns); if (typeof r !== 'boolean') throw new Error('bool'); /* strict: an error on the left refuses, whatever is on the right */ return r; }
      const l = ev(n.l, env, fns), r = ev(n.r, env, fns); switch (n.o) { case '==': return eq(l, r); case '!=': return !eq(l, r); case 'in': if (Array.isArray(r)) return r.some(x => eq(x, l)); if (r instanceof SetX) return r.a.includes(l); if (r && typeof r === 'object') return l in r; throw new Error('in');
        case '+': return l + r; case '*': return l * r; case '%': return l % r; case '-': return l instanceof TS ? (r instanceof Dur ? new TS(l.ms - r.ms) : new Dur(l.ms - r.ms)) : l - r; }
      if (l == null || r == null || (l.constructor !== r.constructor)) throw new Error('compare'); return {'<': num(l) < num(r), '<=': num(l) <= num(r), '>': num(l) > num(r), '>=': num(l) >= num(r)}[n.o]; }
    case 'call': { const a = n.a.map(x => ev(x, env, fns));
      if (n.e.k === 'id') { const f = n.e.v; if (f in fns) return callFn(fns[f].f, a, fns[f].env, fns[f].fns); const p = a[0].p;
        if (f === 'get' || f === 'getAfter') { const d = lookup(p, f === 'getAfter'); if (d === undefined) throw new Error('missing ' + p); return {data: d}; } if (f === 'exists' || f === 'existsAfter') return lookup(p, f === 'existsAfter') !== undefined; throw new Error('fn ' + f); }
      const m = n.e.n; if (n.e.e.k === 'id' && n.e.e.v === 'duration' && m === 'value') return new Dur(a[0] * {s: 1e3, m: 6e4, h: 36e5, d: 864e5}[a[1]]);
      const o = ev(n.e.e, env, fns); if (o == null) throw new Error('null.' + m + '()');
      if (typeof o === 'string') { if (m === 'size') return [...o].length; if (m === 'lower') return o.toLowerCase(); if (m === 'matches') { let s = a[0], fl = 'u'; if (s.startsWith('(?s)')) { s = s.slice(4); fl += 's'; } return new RegExp('^(?:' + s + ')$', fl).test(o); } }
      if (Array.isArray(o)) { if (m === 'size') return o.length; if (m === 'hasOnly') return o.every(x => a[0].includes(x)); if (m === 'hasAll') return a[0].every(x => o.includes(x)); }
      if (o instanceof SetX) { if (m === 'hasOnly') return o.a.every(x => a[0].includes(x)); if (m === 'size') return o.a.length; }
      if (o instanceof TS && m === 'date') return new TS(Math.floor(o.ms / 864e5) * 864e5);
      if (o.__diff && m === 'affectedKeys') return new SetX(o.__diff);
      if (m === 'keys') return new SetX(Object.keys(o)); if (m === 'diff') { const b = a[0]; return {__diff: [...new Set([...Object.keys(o), ...Object.keys(b)])].filter(k => !(k in o) || !(k in b) || !eq(o[k], b[k]))}; }
      throw new Error('method ' + m); } } }
  const errs = []; let ok = false;
  const walk = (b, k, env, fns) => { const mine = {...fns}; for (const [n, f] of Object.entries(b.fns)) mine[n] = {f, env, fns: mine};
    if (k === segs.length) for (const a of b.allows) { if (!a.ops.some(o => o === q.op || (o === 'read' && ['get', 'list'].includes(q.op)) || (o === 'write' && ['create', 'update', 'delete'].includes(q.op)))) continue; try { if (ev(a.e, env, mine) === true) ok = true; } catch (e) { errs.push(e.message); } }
    for (const s of b.subs) { if (k + s.p.length > segs.length) continue; const e2 = {...env}; if (s.p.every((x, n) => x.v ? ((e2[x.v] = segs[k + n]), true) : x.s === segs[k + n] || (x.s === '(default)' && segs[k + n] === '(default)'))) walk(s.b, k + s.p.length, e2, mine); } };
  walk(root, 0, {}, {}); return {ok, errs, calls};
}
