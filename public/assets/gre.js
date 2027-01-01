/* Justujuu GRE engine (GRE audit, 28 Dec 2026). One file for:
   #gresim       the GRE simulator: essay 30 min, Verbal 12/18 and 15/23, Quant 12/21 and 15/26, section-level adaptive second
                 sections, independent timers with automatic submission, Mark and Review, on-screen calculator, navigation only
                 inside the active section, recovery after an interruption (state saved in this browser);
   #grepractice  practice by GRE question format, learn or timed mode, mistakes bank;
   #grewrite     Analytical Writing studio: 30-minute timer, live word count, automatic draft saving, ETS-style self-scoring;
   #greprogress  performance report: by chapter, format, difficulty, time per question, history, weak areas, recommendations;
   [data-gk]     study-plan and checklist boxes on any GRE page.
   Progress lives in this browser (jj_gre_p) and, for signed-in students, in Firebase users/{uid}/gre/progress.
   Practice marks only: no GRE score is predicted.
   Technical directions of 29 Dec 2026: every result counts right, wrong and skipped separately; a skipped question is never
   a mistake or a weakness and its time is left out of averages; progress is merged (not overwritten) between tabs, the
   browser copy and the account copy; an unfinished mock follows the student to another device at each section and when
   the page is hidden; Unicode superscripts and subscripts are drawn as <sup>/<sub> so every phone shows them alike. */
(() => {
'use strict';
// app.js loads after this file and sets window.JJ (Store, ga, fileReport): read it when needed, not at load time.
// (Before 29 Dec 2026 this read window.JJ at load, found nothing, and so the account copy was never used.)
const J = new Proxy({}, {get: (t, k) => (window.JJ || {})[k]});
const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
// math(): an escaped string with Unicode superscripts/subscripts (x², 2ˣ⁺³, aᵐ, a₁, aₙ) drawn as <sup>/<sub>: some phone fonts lack
// ⁴, ˣ or ᵐ, or draw them at another size than ², so formulas looked uneven; NFKC gives the plain character for each
const SUPR = /[\u00B2\u00B3\u00B9\u02B0-\u02B8\u02E0-\u02E4\u1D2C-\u1D61\u1D9B-\u1DBF\u2070-\u207F]+/g, SUBR = /[\u2080-\u209C\u1D62-\u1D6A]+/g;
const plain = m => m.normalize('NFKC').replace(/-/g, '−');
const math = h => h.replace(SUPR, m => '<sup>' + plain(m) + '</sup>').replace(SUBR, m => '<sub>' + plain(m) + '</sub>');
const mesc = s => math(esc(s));
const rich = s => math(esc(s)).replace(/&lt;(\/?)b&gt;/g, '<$1b>').replace(/_{4,}/g, '<span class="gblank" aria-label="blank">&nbsp;</span>');
const $ = (s, r) => (r || document).querySelector(s), $$ = (s, r) => [...(r || document).querySelectorAll(s)];
const ls = {get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* storage full or blocked */ } },
  del(k) { try { localStorage.removeItem(k); } catch (e) { /* ignore */ } }};
const ga = (e, p) => { try { (J.ga || (() => {}))(e, p); } catch (x) { /* ignore */ } };
const me = document.currentScript && document.currentScript.getAttribute('src') || '';
const ROOT = me.replace(/assets\/gre\.js.*$/, '');
const L = 'ABCDEFGHI', ROM = ['i', 'ii', 'iii'];
const DAY = 864e5;
const fmtT = ms => { const s = Math.max(0, Math.round(ms / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
const pct = (c, n) => n ? Math.round(100 * c / n) : 0;
const CAT = {tc: 'Text completion', se: 'Sentence equivalence', rc: 'Reading comprehension', arg: 'Critical reasoning (arguments)',
  arith: 'Arithmetic', alg: 'Algebra', geo: 'Geometry', data: 'Data analysis'};
const CHAP = {tc: 'text-completion-sentence-equivalence', se: 'text-completion-sentence-equivalence', rc: 'reading-comprehension', arg: 'critical-reasoning',
  arith: 'arithmetic', alg: 'algebra', geo: 'geometry', data: 'data-analysis'};
const SETOF = {tc: 'tc1', se: 'se', rc: 'rc', arg: 'arg', arith: 'mixQ', alg: 'mixQ', geo: 'mixQ', data: 'data'};
const TYPE = {mc: 'One answer', qc: 'Quantitative comparison', ma: 'Select one or more', se: 'Sentence equivalence', tc: 'Text completion (2–3 blanks)', ne: 'Numeric entry', sip: 'Select in passage'};
const typeOf = it => it.t === 'mc' ? (it.m === 'V' ? (it.cat === 'tc' ? 'Text completion (1 blank)' : it.cat === 'arg' ? 'Argument' : 'Reading: one answer') : 'Problem solving: one answer') : it.t === 'ma' ? (it.m === 'V' ? 'Reading: select all' : 'Problem solving: select one or more') : TYPE[it.t];
const LV = {1: 'Easier', 2: 'Medium', 3: 'Harder'};

/* ---------------- progress (browser + Firebase) ---------------- */
const PK = 'jj_gre_p';
// att[id] = [last result 1/0, time, average seconds over timed attempts, attempts, right, area, level, measure, times skipped,
//            timed attempts, results from before v2 that were right, results from before v2 that were 'not right' (wrong or skipped)]
// miss[id] = {ts, due, k} or {ts, done: 1} (a tombstone, so a learnt mistake does not come back from another copy)
// run = {ts, S} the unfinished mock, shared between devices; {ts, none: 1} when there is none
const blank = () => ({v: 3, sims: [], prac: [], att: {}, miss: {}, essays: {}, plan: {}, run: null, ts: 0});
// Version 3 (29 Dec 2026, technical review): corrects records kept by earlier versions, in this browser and in the account copy.
//  - before v2 a skipped question was stored as a wrong answer. A right answer is certain, a 'not right' one is not, so both are
//    moved out of the attempts (columns 10 and 11): they no longer touch accuracy, weak areas or advice. recover() puts back
//    exactly what can still be proved from saved answers.
//  - before v3 the simulator restarted a question's clock at every tap, so stored times were far too short: they are dropped.
function mig(p) {
  if (!p) return p;
  const v = p.v || 1; if (v >= 3) return p;
  p = Object.assign(blank(), p);
  const old = v < 2 || p.legacy;
  for (const [id, x] of Object.entries(p.att)) {
    const a = x.slice(); while (a.length < 12) a.push(0);
    a[2] = 0; a[9] = 0;
    if (old) {
      // a row that version 2 has added an attempt to keeps that last attempt; everything before it is old
      const keep = x.length >= 9 && !a[8] && a[3] > 1 ? 1 : 0, r = keep && a[0] === 1 ? 1 : 0;
      a[10] = a[4] - r; a[11] = (a[3] - keep) - a[10]; a[3] = keep; a[4] = r;
      if (!keep) { a[0] = -1; const m = p.miss[id]; if (m && !m.done) p.miss[id] = Object.assign({}, m, {u: 1}); }
    }
    p.att[id] = a;
  }
  p.v = 3; if (old && (Object.keys(p.att).length || p.sims.length)) p.legacy = 1;
  return p;
}
let P = mig(Object.assign({v: 3}, blank(), ls.get(PK, {})));
let pushT = null, onSync = [], lastPull = 0, syncBad = false, onRemote = null;   // onRemote: the simulator looks at the account copy before it is merged
const live = () => Object.entries(P.miss).filter(([, v]) => !v.done);   // u: 1 = from the old records, may only have been skipped
const sure = () => live().filter(([, v]) => !v.u);
const redraw = () => onSync.forEach(f => { try { f(); } catch (e) { /* keep the others */ } });
function trim() {
  P.sims = P.sims.slice(-40); P.prac = P.prac.slice(-150);
  const ids = Object.keys(P.att);
  if (ids.length > 2500) ids.sort((a, b) => P.att[a][1] - P.att[b][1]).slice(0, ids.length - 2500).forEach(k => delete P.att[k]);
  Object.keys(P.essays).forEach(k => { if (String(P.essays[k].txt || '').length > 12000) P.essays[k].txt = P.essays[k].txt.slice(0, 12000); });
  const old = Date.now() - 90 * DAY;
  Object.keys(P.miss).forEach(k => { if (P.miss[k].done && P.miss[k].ts < old) delete P.miss[k]; });
  // the account copy is one Firebase document (1 MB at most): keep the newest 40 essays' text if it grows large
  if (new Blob([JSON.stringify(P)]).size > 800000) Object.entries(P.essays).sort((x, y) => y[1].ts - x[1].ts).slice(40).forEach(([, e]) => { e.txt = ''; });
}
function save() {
  const cur = ls.get(PK, null);
  if (cur && cur.ts && cur.ts !== P.ts) P = merge(cur, P);   // another tab saved meanwhile: merge, never overwrite
  P.ts = Date.now(); trim(); ls.set(PK, P);
  clearTimeout(pushT); pushT = setTimeout(push, 1500);
}
// account copy: read, merge, write (so a second device's newer work is kept, not overwritten)
async function push() {
  const S = J.Store; if (!S || !S.user || !S.greSave) return;
  try {
    const r = S.greLoad ? await S.greLoad() : null; lastPull = Date.now(); if (r && onRemote) onRemote(r);
    if (r) { const before = JSON.stringify(P); P = merge(P, r); if (JSON.stringify(P) !== before) { ls.set(PK, P); redraw(); } }
    await S.greSave(JSON.parse(JSON.stringify(P)));
    if (syncBad) { syncBad = false; redraw(); }
  } catch (e) { console.warn('GRE account copy not saved', e); if (!syncBad) { syncBad = true; redraw(); } }   // the browser copy is kept and sent next time
}
const pushNow = () => { clearTimeout(pushT); push(); };   // a phone may freeze a hidden page before a delayed save runs
async function pull() {
  const S = J.Store; if (!S || !S.user || !S.greLoad || Date.now() - lastPull < 60000) return;
  lastPull = Date.now();
  try { const r = await S.greLoad(); if (r && onRemote) onRemote(r); if (r) { const before = JSON.stringify(P); P = merge(P, r); if (JSON.stringify(P) !== before) { ls.set(PK, P); redraw(); } } } catch (e) { /* offline */ }
}
window.addEventListener('storage', ev => { if (ev.key === PK && ev.newValue) { try { P = merge(P, JSON.parse(ev.newValue)); redraw(); } catch (e) { /* ignore */ } } });
document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') pull(); });
function merge(a, b) {
  a = mig(a); b = mig(b);
  const o = blank();
  const byTs = (x, y) => { const m = new Map(); [...(x || []), ...(y || [])].forEach(r => m.set(r.ts, r)); return [...m.values()].sort((p, q) => p.ts - q.ts); };
  o.sims = byTs(a.sims, b.sims); o.prac = byTs(a.prac, b.prac);
  o.run = [a.run, b.run].filter(Boolean).sort((x, y) => (y.ts || 0) - (x.ts || 0))[0] || null;
  if (a.legacy || b.legacy) o.legacy = 1;
  for (const k of ['att', 'miss', 'essays', 'plan']) {
    o[k] = Object.assign({}, a[k] || {});
    for (const [id, v] of Object.entries(b[k] || {})) {
      const t = x => Array.isArray(x) ? x[1] : (x && x.ts) || 0;
      if (!(id in o[k]) || t(v) > t(o[k][id])) o[k][id] = v;
    }
  }
  o.ts = Math.max(a.ts || 0, b.ts || 0);
  return o;
}
(function hook(n) {
  const S = J.Store; if (!S || !S.onAuth) { if ((n || 0) < 100) setTimeout(() => hook((n || 0) + 1), 100); return; }
  S.onAuth(async u => {
    redraw();   // texts that depend on being logged in
    if (!u || !S.greLoad) return;
    try { const r = await S.greLoad(); lastPull = Date.now(); if (r) { P = merge(P, r); ls.set(PK, P); redraw(); } await S.greSave(JSON.parse(JSON.stringify(P))); } catch (e) { /* ignore */ }
  });
})();
// r: 1 right, 0 wrong (answered, or partly answered, and not right), -1 skipped (nothing entered)
const outcome = (it, a) => status(it, a) === 'no' ? -1 : isRight(it, a) ? 1 : 0;
function record(it, r, secs) {
  const a = P.att[it.id] || [-1, 0, 0, 0, 0, it.cat, it.lv || 2, it.m, 0, 0, 0, 0];
  const sk = a[8] || 0;
  const n = a[9] || 0, t = secs > 0 ? 1 : 0, old = [a[10] || 0, a[11] || 0];
  if (r < 0) { P.att[it.id] = [a[0], Date.now(), a[2], a[3], a[4], it.cat, it.lv || 2, it.m, sk + 1, n, ...old]; return; }   // not a mistake, no time
  P.att[it.id] = [r, Date.now(), t ? Math.round(10 * (a[2] * n + secs) / (n + 1)) / 10 : a[2], a[3] + 1, a[4] + r, it.cat, it.lv || 2, it.m, sk, n + t, ...old];
  const m = P.miss[it.id];
  if (!r) P.miss[it.id] = {ts: Date.now(), due: Date.now() + DAY, k: 0};
  else if (m && !m.done) { P.miss[it.id] = m.k >= 1 ? {ts: Date.now(), done: 1} : {ts: Date.now(), due: Date.now() + 3 * DAY, k: m.k + 1}; }
}
// Exact correction of an old mock whose answers are still saved in this browser: right, wrong and skipped are worked out again
async function recover() {
  const SV = ls.get('jj_gre_sim', null); if (!SV || SV.stage !== 'done' || !SV.secs) return false;
  const r = P.sims.find(x => x.ts === SV.ts); if (!r || r.Vx) return false;
  let D; try { D = await load('gre-sim.json'); } catch (e) { return false; }
  const m = D.mocks.find(x => x.n === SV.mock); if (!m) return false;
  const x = {V: [0, 0, 0], Q: [0, 0, 0]}, todo = [];
  for (const s of SV.secs) {
    if (s.key === 'AW') continue;
    const its = (m.sec[s.key] || {})[s.var]; if (!its) return false;
    its.forEach((it, i) => { const o = outcome(it, s.ans[i]); x[s.key[0]][o === 1 ? 0 : o === 0 ? 1 : 2]++; todo.push([it, o]); });
  }
  if (x.V[0] !== r.V[0] || x.Q[0] !== r.Q[0]) return false;   // the questions have changed since: do not guess
  r.Vx = x.V; r.Qx = x.Q; r.fixed = 1;
  todo.forEach(([it, o]) => {
    const a = P.att[it.id]; if (!a || a[3] || a[8] || (a[10] || 0) + (a[11] || 0) !== 1) return;   // only a single old result
    a[10] = a[11] = 0; if (o < 0) a[8] = 1; else { a[3] = 1; a[4] = o; a[0] = o; }
    const k = P.miss[it.id]; if (k && k.u) { if (o < 0) P.miss[it.id] = {ts: Date.now(), done: 1}; else P.miss[it.id] = {ts: Date.now(), due: k.due, k: k.k}; }
  });
  save(); redraw(); return true;
}
// rows by area/format/level: [right, questions, seconds on attempted, attempted, skipped, attempts with a time]
const addRow = (o, k, r, t) => { const x = o[k] = o[k] || [0, 0, 0, 0, 0, 0]; x[0] += r === 1 ? 1 : 0; x[1]++; if (r >= 0) { x[2] += t; x[3]++; if (t > 0) x[5]++; } else x[4]++; };
const acc = v => (v[3] != null ? v[3] : v[1]) ? pct(v[0], v[3] != null ? v[3] : v[1]) + '%' : '–';
const secT = t => t > 0 && t < 1 ? 'under 1 s' : Math.round(t || 0) + ' s';
const each = v => { const n = v[5] != null ? v[5] : v[3] != null ? v[3] : v[1]; return n ? secT(v[2] / n) : '–'; };
const wrongOf = v => (v[3] != null ? v[3] : v[1]) - v[0];

/* ---------------- data ---------------- */
const cache = {};
const load = f => cache[f] || (cache[f] = fetch(ROOT + 'data/' + f).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }));

/* ---------------- one question ---------------- */
function numVal(s) {
  s = String(s == null ? '' : s).trim().replace(/,/g, '').replace(/−/g, '-');
  if (!s) return NaN;
  if (s.includes('/')) { const [p, q] = s.split('/'); return +q ? (+p) / (+q) : NaN; }
  return s === '-' || s === '.' ? NaN : +s;
}
function isRight(it, a) {
  if (a == null) return false;
  if (it.t === 'ne') return Math.abs(numVal(a) - numVal(it.a)) < 1e-9;
  if (it.t === 'tc') return Array.isArray(a) && it.a.every((x, i) => a[i] === x);
  const s = [...a].sort((x, y) => x - y), t = [...it.a].sort((x, y) => x - y);
  return s.length === t.length && s.every((x, i) => x === t[i]);
}
function status(it, a) {
  if (a == null) return 'no';
  if (it.t === 'ne') { const v = String(a); if (!v.trim() || v === '/') return 'no'; return isNaN(numVal(v)) ? 'inc' : 'ans'; }
  if (it.t === 'tc') { const k = a.filter(x => x != null && x >= 0).length; return k === it.b.length ? 'ans' : k ? 'inc' : 'no'; }
  if (it.t === 'se') return a.length === 2 ? 'ans' : a.length ? 'inc' : 'no';
  return a.length ? 'ans' : 'no';
}
const ansText = (it, a) => {
  if (a == null || status(it, a) === 'no') return 'not answered';
  if (it.t === 'ne') return String(a) + (it.unit === '%' ? '%' : '');
  if (it.t === 'tc') return a.map((x, i) => `(${ROM[i]}) ${x >= 0 ? it.b[i][x] : '—'}`).join('; ');
  if (it.t === 'sip') return '“' + it.o[a[0]] + '”';
  return a.map(x => (it.t === 'qc' ? L[x] + '. ' : '') + it.o[x]).join('; ');
};
const rightText = it => it.t === 'ne' ? (it.unit === '$' ? '$' : '') + it.a + (it.unit === '%' ? '%' : '') : ansText(it, it.a);
function instruction(it) {
  if (it.t === 'se') return 'Select the <b>two</b> answers that complete the sentence and give it the same meaning.';
  if (it.t === 'tc') return 'For each blank, select one entry from its column.';
  if (it.t === 'ma') return 'Select <b>all</b> the answers that apply. There may be one or more.';
  if (it.t === 'ne') return 'Enter your answer in the box.' + (String(it.a).includes('/') ? ' Give a fraction: numerator above, denominator below. It need not be in lowest terms.' : ' Give an exact value.');
  if (it.t === 'sip') return 'Select the sentence in the passage. Tap it.';
  if (it.t === 'qc') return 'Compare Quantity A and Quantity B, using the information given. Select one answer.';
  return 'Select one answer.';
}
function qHTML(it, a, ro) {
  // ro: read-only (review) shows the right answer
  const dis = ro ? ' disabled' : '';
  const sel = i => Array.isArray(a) && a.includes(i);
  let h = '';
  const psg = it.psg ? (it.t === 'sip'
    ? `<div class="gpsg" role="group" aria-label="Passage">${it.o.map((s, i) => `<span class="gsent${sel(i) ? ' on' : ''}${ro && it.a.includes(i) ? ' ok' : ''}" data-s="${i}" role="button" tabindex="0">${rich(s)}</span>`).join(' ')}</div>`
    : `<div class="gpsg">${it.psg.split(/\n\n/).map(p => `<p>${rich(p)}</p>`).join('')}</div>`) : '';
  const tbl = it.tbl ? `<div class="gtbl scroll">${it.tbl}</div>` : '';
  h += `<p class="ginst">${instruction(it)}</p>`;
  if (it.t === 'qc') {
    h += (it.s ? `<p class="gstem">${rich(it.s)}</p>` : '') + `<div class="gqc"><div><b>Quantity A</b><span>${rich(it.qa)}</span></div><div><b>Quantity B</b><span>${rich(it.qb)}</span></div></div>`;
  } else if (it.t === 'tc') {
    let k = 0;
    h += `<p class="gstem">${mesc(it.s).replace(/\(?(i{1,3})\)?\s*_{4,}|_{4,}/g, () => `<span class="gblank n">(${ROM[k++]})</span>`)}</p>`;
    h += `<div class="gcols">${it.b.map((col, bi) => `<div class="gcol"><div class="gch">Blank (${ROM[bi]})</div>${col.map((o, oi) => `<button type="button" class="gcell${a && a[bi] === oi ? ' on' : ''}${ro && it.a[bi] === oi ? ' ok' : ''}" data-b="${bi}" data-o="${oi}"${dis}>${mesc(o)}</button>`).join('')}</div>`).join('')}</div>`;
  } else if (it.t !== 'sip') {
    h += `<p class="gstem">${rich(it.s)}</p>`;
  } else h += `<p class="gstem">${rich(it.s)}</p>`;
  if (['mc', 'qc', 'ma', 'se'].includes(it.t)) {
    const box = it.t === 'ma' || it.t === 'se';
    h += `<div class="gopts${box ? ' box' : ''}">${it.o.map((o, i) => `<button type="button" class="gopt${sel(i) ? ' on' : ''}${ro && it.a.includes(i) ? ' ok' : ''}${ro && sel(i) && !it.a.includes(i) ? ' no' : ''}" data-o="${i}" aria-pressed="${sel(i)}"${dis}><span class="gmk">${box ? (sel(i) ? '☑' : '☐') : (sel(i) ? '●' : '○')}</span><span>${it.t === 'qc' ? L[i] + '. ' : ''}${mesc(o)}</span></button>`).join('')}</div>`;
  }
  if (it.t === 'ne') {
    const fr = String(it.a).includes('/');
    const v = a == null ? '' : String(a), [n, d] = fr ? (v.includes('/') ? v.split('/') : [v, '']) : [v, ''];
    h += fr ? `<div class="gne fr"><input inputmode="decimal" aria-label="Numerator" data-ne="n" value="${esc(n)}"${dis}><hr><input inputmode="decimal" aria-label="Denominator" data-ne="d" value="${esc(d)}"${dis}></div>`
      : `<div class="gne">${it.unit === '$' ? '<span>$</span>' : ''}<input inputmode="decimal" aria-label="Your answer" data-ne="v" value="${esc(v)}"${dis}>${it.unit === '%' ? '<span>%</span>' : ''}</div>`;
  }
  return `<div class="gq${it.psg || it.tbl ? ' two' : ''}">${psg || tbl ? `<div class="gleft">${psg}${tbl}</div>` : ''}<div class="gright">${h}</div></div>`;
}
// wire a question area: returns nothing; calls set(newAnswer) on every change
function wire(box, it, get, set) {
  box.onclick = ev => {
    const o = ev.target.closest('[data-o]'), s = ev.target.closest('[data-s]');
    if (o && o.disabled) return;
    if (it.t === 'tc' && o && o.dataset.b != null) {
      const a = (get() || it.b.map(() => -1)).slice(); a[+o.dataset.b] = +o.dataset.o; set(a); return;
    }
    if (o && ['mc', 'qc'].includes(it.t)) { set([+o.dataset.o]); return; }
    if (o && ['ma', 'se'].includes(it.t)) {
      const i = +o.dataset.o, a = (get() || []).slice(), k = a.indexOf(i);
      if (k >= 0) a.splice(k, 1); else a.push(i);
      set(a); return;
    }
    if (s && it.t === 'sip' && !box.dataset.ro) set([+s.dataset.s]);
  };
  box.onkeydown = ev => { const s = ev.target.closest('[data-s]'); if (s && (ev.key === 'Enter' || ev.key === ' ') && it.t === 'sip' && !box.dataset.ro) { ev.preventDefault(); set([+s.dataset.s]); } };
  box.oninput = ev => {
    const inp = ev.target.closest('[data-ne]'); if (!inp) return;
    inp.value = inp.value.replace(/[^0-9.\-−,]/g, '').replace('−', '-');
    if (inp.dataset.ne === 'v') set(inp.value);
    else { const n = $('[data-ne=n]', box).value, d = $('[data-ne=d]', box).value; set(n || d ? `${n}/${d}` : ''); }
  };
}

/* ---------------- on-screen calculator (like the GRE's: order of operations, memory, transfer) ---------------- */
let calcEl = null, calcTarget = null;
function calcEval(expr) {
  const t = expr.match(/\d+\.?\d*|\.\d+|[()+\-×÷]/g) || [];
  let i = 0;
  const peek = () => t[i], next = () => t[i++];
  function prim() {
    const x = next();
    if (x === '(') { const v = sum(); if (peek() === ')') next(); return v; }
    if (x === '-') return -prim();
    const v = parseFloat(x); if (isNaN(v)) throw new Error('bad'); return v;
  }
  function prod() { let v = prim(); while (peek() === '×' || peek() === '÷') { const o = next(), w = prim(); v = o === '×' ? v * w : v / w; } return v; }
  function sum() { let v = prod(); while (peek() === '+' || peek() === '-') { const o = next(), w = prod(); v = o === '+' ? v + w : v - w; } return v; }
  const v = sum(); if (i < t.length) throw new Error('bad'); return v;
}
const calcFmt = v => { if (!isFinite(v)) return 'Error'; const r = +v.toPrecision(8); return String(Math.abs(r) >= 1e8 ? r.toExponential(3) : r); };
function calc(open) {
  if (!calcEl) {
    calcEl = document.createElement('div'); calcEl.className = 'gcalc'; calcEl.hidden = true;
    calcEl.innerHTML = `<div class="gcalh" data-drag>Calculator <button type="button" data-k="x" aria-label="Close calculator">✕</button></div><div class="gcald" aria-live="polite"><div data-ex></div><div data-v>0</div></div>
      <div class="gcalk">${['MR', 'MC', 'M+', '(', ')', '7', '8', '9', '÷', 'C', '4', '5', '6', '×', 'CE', '1', '2', '3', '-', '√', '0', '.', '±', '+', '='].map(k => `<button type="button" data-k="${k}">${k === '-' ? '−' : k}</button>`).join('')}</div><button type="button" class="gcalt" data-k="T">Transfer display</button>`;
    document.body.appendChild(calcEl);
    let ex = '', cur = '0', mem = 0, fresh = true;
    const show = () => { $('[data-ex]', calcEl).textContent = ex; $('[data-v]', calcEl).textContent = cur; };
    calcEl.addEventListener('click', ev => {
      const b = ev.target.closest('[data-k]'); if (!b) return; const k = b.dataset.k;
      if (k === 'x') { calcEl.hidden = true; return; }
      if (/^[0-9]$/.test(k)) { cur = fresh || cur === '0' ? k : (cur.replace(/[^0-9]/g, '').length < 8 ? cur + k : cur); fresh = false; }
      else if (k === '.') { if (fresh) { cur = '0.'; fresh = false; } else if (!cur.includes('.')) cur += '.'; }
      else if (k === '±') { cur = cur.startsWith('-') ? cur.slice(1) : (cur === '0' ? cur : '-' + cur); }
      else if (k === 'CE') { cur = '0'; fresh = true; }
      else if (k === 'C') { cur = '0'; ex = ''; fresh = true; }
      else if (k === '√') { const v = +cur; cur = v < 0 ? 'Error' : calcFmt(Math.sqrt(v)); fresh = true; }
      else if (k === 'MR') { cur = calcFmt(mem); fresh = true; }
      else if (k === 'MC') { mem = 0; }
      else if (k === 'M+') { mem += +cur || 0; fresh = true; }
      else if (k === '(') { ex += (fresh || cur === '0' ? '' : cur + ' × ') + '('; cur = '0'; fresh = true; }
      else if (k === ')') { ex += cur + ')'; fresh = true; cur = '0'; }
      else if ('+-×÷'.includes(k)) { ex += (ex.endsWith(')') && fresh ? '' : cur) + ' ' + k + ' '; fresh = true; }
      else if (k === '=') { try { const v = calcEval((ex + (ex.endsWith(')') && fresh ? '' : cur)).replace(/\s/g, '')); cur = calcFmt(v); } catch (e) { cur = 'Error'; } ex = ''; fresh = true; }
      else if (k === 'T') { if (calcTarget && cur !== 'Error') calcTarget(cur); }
      show();
    });
    // drag by the title bar
    let dx = 0, dy = 0, drag = false;
    calcEl.addEventListener('pointerdown', ev => { if (!ev.target.closest('[data-drag]') || ev.target.closest('button')) return; drag = true; const r = calcEl.getBoundingClientRect(); dx = ev.clientX - r.left; dy = ev.clientY - r.top; calcEl.setPointerCapture(ev.pointerId); });
    calcEl.addEventListener('pointermove', ev => { if (!drag) return; calcEl.style.left = Math.max(0, ev.clientX - dx) + 'px'; calcEl.style.top = Math.max(0, ev.clientY - dy) + 'px'; calcEl.style.right = 'auto'; calcEl.style.bottom = 'auto'; });
    calcEl.addEventListener('pointerup', () => { drag = false; });
  }
  calcEl.hidden = open === undefined ? !calcEl.hidden : !open;
}

/* ---------------- report a mistake (same two copies as every other question on the site) ---------------- */
function reportForm(host, it) {
  if ($('.qt-form', host)) return;
  const f = document.createElement('form'); f.className = 'qt-form';
  f.innerHTML = `<label>What is wrong with this question? (ID ${esc(it.id)})<textarea name="problem" rows="3" required></textarea></label><label>Your name (optional)<input name="name" autocomplete="name"></label>
    <div class="btns"><button class="btn red" type="submit">Send report</button><button class="btn ghost" type="button" data-x>Cancel</button></div>`;
  host.appendChild(f);
  f.addEventListener('click', ev => { if (ev.target.closest('[data-x]')) f.remove(); });
  f.addEventListener('submit', async ev => {
    ev.preventDefault();
    const q = (it.psg ? it.psg.slice(0, 300) + ' … ' : '') + (it.s || '') + (it.qa ? ` A: ${it.qa} B: ${it.qb}` : '');
    const opts = it.t === 'tc' ? it.b.map(b => b.join(' / ')).join(' | ') : (it.o || []).join(' | ');
    const ans = rightText(it), topic = `ID ${it.id} · GRE · ${it.src}`;
    const btn = $('button[type=submit]', f); btn.disabled = true; btn.textContent = 'Sending…';
    const a = J.fileReport ? J.fileReport({kind: 'mcq', q, opts, ans, page: location.pathname, ptitle: document.title.split('|')[0].trim(), topic, problem: f.problem.value, name: f.name.value}) : Promise.reject();
    const body = new URLSearchParams({'form-name': 'report', question: q, options: opts, answer: ans, page: location.href, topic, problem: f.problem.value, name: f.name.value});
    const b = fetch('/', {method: 'POST', headers: {'Content-Type': 'application/x-www-form-urlencoded'}, body}).then(r => { if (!r.ok) throw new Error(r.status); });
    const got = await Promise.allSettled([a, b]);
    if (got.some(x => x.status === 'fulfilled')) { f.outerHTML = '<p class="note">Thank you. Your report has reached the Justujuu team; we check it against a source and correct the question.</p>'; }
    else { btn.disabled = false; btn.textContent = 'Send report'; }
  });
}
function reviewItem(it, a, extra) {
  const r = outcome(it, a);
  return `<div class="grev ${r === 1 ? 'right' : r === 0 ? 'wrong' : 'skip'}" data-id="${esc(it.id)}"><div class="grevh"><b>${r === 1 ? '✓ Right' : r < 0 ? '— Skipped (not counted as a mistake)' : '✗ Wrong'}</b> · ${esc(typeOf(it))} · ${esc(CAT[it.cat] || '')} · ${LV[it.lv || 2]}${extra || ''} <span class="gid">${esc(it.id)}</span></div>
    <div class="gro" data-ro="1">${qHTML(it, a, true)}</div>
    <p><b>Your answer:</b> ${mesc(ansText(it, a))}<br><b>Right answer:</b> ${mesc(rightText(it))}</p>
    <p class="gex"><b>Explanation:</b> ${rich(it.ex || '')}</p><p class="gsrc">${esc(it.src)} · <button type="button" class="linkbtn" data-rep="${esc(it.id)}">⚑ Report a mistake</button></p></div>`;
}
function wireReports(box, find) { box.addEventListener('click', ev => { const b = ev.target.closest('[data-rep]'); if (b) reportForm(b.closest('.grev'), find(b.dataset.rep)); }); }

/* ---------------- in-page confirm (no browser dialogs) ---------------- */
let askShut = null;   // closes an open question with 'no': when the time runs out, a late tap must not act on the next section
function ask(host, html, yes, no) {
  if (askShut) askShut();
  const d = document.createElement('div'); d.className = 'gask'; d.setAttribute('role', 'alertdialog');
  d.innerHTML = `<div class="gaskb"><p>${html}</p><div class="btns"><button type="button" class="btn red" data-y>${yes}</button><button type="button" class="btn ghost" data-n>${no || 'Return'}</button></div></div>`;
  document.body.appendChild(d); $('[data-y]', d).focus();
  return new Promise(r => {
    const end = v => { d.remove(); askShut = null; r(v); };
    askShut = () => end(false);
    d.addEventListener('click', ev => { if (ev.target.closest('[data-y]')) end(true); else if (ev.target.closest('[data-n]') || ev.target === d) end(false); });
  });
}

/* ================================================================ SIMULATOR */
const SK = 'jj_gre_sim', ROUTE = 7;
const NAME = {AW: 'Analytical Writing', V: 'Verbal Reasoning', Q: 'Quantitative Reasoning'};
async function simulator(mount) {
  let D;
  try { D = await load('gre-sim.json'); } catch (e) { mount.innerHTML = '<p class="notice">The simulator could not load. Check your connection and reload the page.</p>'; return; }
  const mocks = D.mocks;
  let S = ls.get(SK, null), tick = null, qT = 0, here = true, flush = null;   // flush: adds the running seconds to the question on the screen
  const TAB = Math.random().toString(36).slice(2);
  const mock = () => mocks.find(m => m.n === S.mock);
  const secItems = s => s.key === 'AW' ? [] : mock().sec[s.key][s.var];
  const persist = () => { if (!S || !here) return; S.tab = TAB; S.at = Date.now(); ls.set(SK, S); };
  // the unfinished test also goes into the progress record (and so to the account) at each section and when the page is hidden
  const share = () => { if (!S || !here) return; persist(); P.run = S.stage === 'done' ? {ts: Date.now(), none: 1} : {ts: S.at, S: JSON.parse(JSON.stringify(S))}; save(); };
  const unshare = () => { P.run = {ts: Date.now(), none: 1}; save(); };
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden' && S && tick) { if (flush) flush(); share(); pushNow(); } });
  window.addEventListener('pagehide', () => { if (S && tick) { if (flush) flush(); persist(); } });
  // the same test opened in a second tab: the clock stops here, so two clocks never run at once
  window.addEventListener('storage', ev => {
    if (ev.key !== SK || !S || !here) return;
    let o = null; try { o = JSON.parse(ev.newValue || 'null'); } catch (e) { return; }
    if (!o || o.tab === TAB || o.ts !== S.ts || !tick) return;
    freeze('in another tab or window', () => ls.get(SK, S));
  });
  function freeze(where, get) {
    stop(); here = false;
    mount.innerHTML = `<div class="panel"><p class="notice"><b>This test is now open ${where}.</b> Its clock has stopped here so that two clocks never run at once. Carry on there, or move the test back to this one.</p><div class="btns"><button class="btn red" data-here>Continue here</button></div></div>`;
    $('[data-here]', mount).onclick = () => { S = get(); here = true; claim(); resume(); };
  }
  // the same test on a second device (seen in the account copy): the device that took it over last keeps the clock
  let claimed = Date.now();
  const claim = () => { claimed = Date.now(); share(); pushNow(); };
  onRemote = r => {
    if (!S || !here || S.stage === 'done') return;
    if ((r.sims || []).some(x => x.ts === S.ts)) { stop(); S = null; ls.del(SK); P.run = {ts: Date.now(), none: 1}; intro(); mount.insertAdjacentHTML('afterbegin', '<p class="notice">This test was finished on another device. The result is on <a href="my-progress.html">My GRE progress</a>.</p>'); return; }
    const o = r.run && r.run.S;
    if (tick && o && o.ts === S.ts && o.tab && o.tab !== TAB && o.at > claimed) { P.run = r.run; freeze('on another device', () => { const f = P.run && P.run.S; return f && f.ts === o.ts && f.at > o.at ? f : o; }); }
  };
  const resume = () => (S.stage === 'review' ? review() : S.stage === 'run' ? run() : S.stage === 'essay' ? (S.secs[S.si].started ? essay() : secIntro()) : secIntro());
  const started = n => P.sims.filter(r => r.mock === n).length;
  const nextMock = () => [1, 2, 3, 5, 6, 7, 8, 9, 10, 4].find(n => mocks.some(m => m.n === n) && !P.sims.some(r => r.mock === n)) || 1;
  // a section begun before the question file changed: keep each answer with its own question
  function align() {
    if (!S || S.stage === 'done') return;
    S.secs.forEach(s => {
      if (s.key === 'AW' || !s.ids) return;
      const now = secItems(s).map(x => x.id); if (now.join() === s.ids.join()) return;
      ['ans', 'time', 'mark'].forEach(k => { const o = s[k]; s[k] = now.map(id => { const j = s.ids.indexOf(id); return j < 0 || o[j] === undefined ? null : o[j]; }); });
      s.ids = now;
    });
  }
  function intro() {
    stop();
    const q = new URLSearchParams(location.search), pre = +q.get('mock') || 0;
    // an unfinished test saved on another device (or later than this browser's copy) is offered for resuming here
    const far = P.run && P.run.S && P.run.S.stage !== 'done' && mocks.some(m => m.n === P.run.S.mock) ? P.run.S : null;
    if (far && (!S || S.stage === 'done' || (far.ts !== S.ts ? far.at > (S.at || 0) : far.at > (S.at || 0) + 5000))) { S = far; S.fromFar = 1; }
    align();
    mount.innerHTML = `<div class="panel gsimintro">
      ${S && S.stage !== 'done' ? `<div class="notice"><b>You have an unfinished test${S.fromFar ? ' (saved from another device or tab)' : ''}:</b> ${esc(mocks.find(m => m.n === S.mock).title)}, ${esc(S.secs[S.si] ? (S.secs[S.si].key === 'AW' ? NAME.AW : NAME[S.secs[S.si].key[0]] + ', section ' + S.secs[S.si].key[1]) : '')}, ${fmtT(S.secs[S.si] ? S.secs[S.si].left : 0)} left in that section.<div class="btns"><button class="btn red" data-resume>Resume the test</button><button class="btn ghost" data-discard>Discard it</button></div></div>` : ''}
      <h2>Choose a mock test</h2>
      <div class="gmocks">${mocks.map(m => `<label class="gmock"><input type="radio" name="mock" value="${m.n}"${(pre ? pre === m.n : m.n === nextMock()) ? ' checked' : ''}><b>${esc(m.title)}</b><span>${started(m.n) ? `taken ${started(m.n)}×` : 'not taken yet'}</span></label>`).join('')}</div>
      <label class="gchk"><input type="checkbox" data-aw checked> Begin with the essay (30 minutes), as on test day</label>
      <label class="gchk"><input type="checkbox" data-showt checked> Show the timer</label>
      <h3>How it works</h3>
      <ul><li>Five sections, each with its own clock: the essay first, then two Verbal and two Quantitative sections. As on the real test, the order of Verbal and Quantitative varies from one mock to another.</li>
      <li>Verbal: 12 questions in 18 minutes, then 15 in 23. Quantitative: 12 in 21, then 15 in 26. When a section’s time runs out it is submitted by itself.</li>
      <li><b>Adaptive:</b> the second section of each measure is harder if you answer ${ROUTE} or more of the first section’s 12 questions correctly, as on the real test. Mock Test 4 is the hard one: take it last.</li>
      <li>Inside a section you can skip, go back, <b>Mark</b> questions and use <b>Review</b>. You cannot return to a finished section.</li>
      <li>An on-screen calculator opens in Quantitative sections. Every GRE answer format is here: one answer, select all, two of six, two- and three-blank completions, select in passage and numeric entry.</li>
      <li>If your phone or connection drops, open this page again: the test resumes where it stopped, with the time left.</li></ul>
      <p class="note">The result is a practice mark: right answers out of 27 per measure, with an analysis. It is not a GRE score; ETS’s free POWERPREP tests give an official estimate.</p>
      <div class="btns"><button class="btn red" data-start>Start the test</button></div></div>`;
    $('[data-start]', mount).onclick = async () => {
      if (S && S.stage !== 'done' && !(await ask(mount, 'Starting a new test will discard your unfinished one. Continue?', 'Start a new test'))) return;
      const n = +$('input[name=mock]:checked', mount).value, m = mocks.find(x => x.n === n), aw = $('[data-aw]', mount).checked;
      S = {mock: n, ts: Date.now(), showT: $('[data-showt]', mount).checked, si: 0, stage: 'secintro',
        secs: [...(aw ? [{key: 'AW', mins: 30}] : []), ...m.order.map(k => ({key: k, mins: m.sec[k].mins}))].map(s => Object.assign(s, {var: 'std', ans: [], mark: [], time: [], left: s.mins * 60000, done: false, idx: 0})), essay: ''};
      persist(); ga('gre_sim_start', {mock: n}); secIntro();
    };
    const r = $('[data-resume]', mount); if (r) r.onclick = () => { delete S.fromFar; claim(); resume(); };
    const d = $('[data-discard]', mount); if (d) d.onclick = () => { S = null; ls.del(SK); unshare(); intro(); };
  }
  onSync.push(() => { if (here && $('.gsimintro', mount) && !tick) intro(); });
  function stop() { clearInterval(tick); tick = null; calc(false); if (askShut) askShut(); }
  function route(sec) {
    if (sec.key === 'AW' || sec.key[1] !== '2') return 'std';
    const first = S.secs.find(s => s.key === sec.key[0] + '1');
    if (!first) return 'std';
    const its = mock().sec[first.key].std;
    return its.filter((it, i) => isRight(it, first.ans[i])).length >= ROUTE ? 'hard' : 'std';
  }
  function secIntro() {
    stop();
    const s = S.secs[S.si];
    if (!s.started) s.var = route(s);
    S.stage = 'secintro'; share();
    const n = s.key === 'AW' ? 1 : secItems(s).length;
    mount.innerHTML = `<div class="panel gsecintro"><p class="kicker">Section ${S.si + 1} of ${S.secs.length}</p><h2>${s.key === 'AW' ? NAME.AW : NAME[s.key[0]]}</h2>
      <p>${s.key === 'AW' ? 'One “Analyze an Issue” task.' : n + ' questions.'} Time: <b>${s.mins} minutes</b>${s.started ? ` (${fmtT(s.left)} left)` : ''}. The clock starts when you press Begin.</p>
      ${s.key !== 'AW' && s.key[1] === '2' ? '<p class="note">This is the second section of the measure. Its difficulty was set by your first section; you will see which version you had in the results.</p>' : ''}
      ${s.key !== 'AW' && s.key[0] === 'Q' ? '<p class="note">The calculator button is in the toolbar.</p>' : ''}
      <div class="btns"><button class="btn red" data-begin>Begin section</button></div></div>`;
    $('[data-begin]', mount).onclick = () => { s.started = true; s.ids = secItems(s).map(x => x.id); S.stage = s.key === 'AW' ? 'essay' : 'run'; persist(); s.key === 'AW' ? essay() : run(); };
    if (S.stage === 'essay' || (s.key === 'AW' && s.started)) { /* resumed straight into the essay */ }
  }
  function clock(s, el, done, onTick) {
    stop(); flush = onTick || null;
    let end = Date.now() + s.left, warned = s.left < 300000;
    const t = () => {
      s.left = Math.max(0, end - Date.now());
      if (el) el.textContent = fmtT(s.left);
      if (!warned && s.left <= 300000) { warned = true; const w = $('.gwarn', mount); if (w) { w.hidden = false; setTimeout(() => { w.hidden = true; }, 6000); } }
      if (s.left <= 0) { stop(); done(); }
    };
    let last = 0, sent = Date.now();
    // saved in this browser every 2 seconds and, for a second device, with the account every 2 minutes
    tick = setInterval(() => { t(); if (tick && Date.now() - last > 2000) { last = Date.now(); if (onTick) onTick(); persist(); if (last - sent > 120000) { sent = last; share(); } } }, 250);
    t();
    return () => { end = Date.now() + s.left; };
  }
  function bar(s, extra) {
    return `<div class="gbar"><div class="gbarl"><b>${s.key === 'AW' ? NAME.AW : NAME[s.key[0]]}</b> · Section ${S.si + 1} of ${S.secs.length}${extra || ''}</div>
      <div class="gbarr"><span class="gtime" ${S.showT ? '' : 'hidden'} data-time></span><button type="button" class="gtb" data-tt>${S.showT ? 'Hide time' : 'Show time'}</button></div></div><p class="gwarn" hidden>Five minutes left in this section.</p>`;
  }
  function toggleTime() { S.showT = !S.showT; persist(); const t = $('[data-time]', mount); if (t) t.hidden = !S.showT; const b = $('[data-tt]', mount); if (b) b.textContent = S.showT ? 'Hide time' : 'Show time'; }
  function essay() {
    const s = S.secs[S.si], m = mock();
    mount.innerHTML = `<div class="gsim">${bar(s)}
      <div class="gq two"><div class="gleft gprompt">${m.prompt.map(p => `<p>${esc(p)}</p>`).join('')}<p class="note">Plan for 4–5 minutes, write for about 20 and leave 5 to read it through. A strong response takes a clear position, develops it with reasons and examples, and answers the specific instruction.</p></div>
      <div class="gright"><textarea class="gessay" spellcheck="false" autocapitalize="sentences" aria-label="Your essay" placeholder="Type your response here.">${esc(S.essay || '')}</textarea><p class="gwc"><span data-wc>0</span> words · saved automatically</p></div></div>
      <div class="gnav"><button class="btn red" data-next>Finish the essay and go on</button></div></div>`;
    const ta = $('.gessay', mount), wc = $('[data-wc]', mount);
    const cnt = () => { wc.textContent = (ta.value.match(/\S+/g) || []).length; };
    cnt(); ta.oninput = () => { S.essay = ta.value; cnt(); };
    $('[data-tt]', mount).onclick = toggleTime;
    const done = () => { S.essay = ta.value; s.done = true; next(); };
    clock(s, $('[data-time]', mount), () => { S.essay = ta.value; s.done = true; S.note = 'Time is up for the essay. It has been saved.'; next(); });
    $('[data-next]', mount).onclick = async () => { if (await ask(mount, `You have ${fmtT(s.left)} left. Finish the essay and move to the next section? You cannot come back to it.`, 'Finish the essay')) done(); };
  }
  function run() {
    const s = S.secs[S.si], its = secItems(s);
    s.idx = Math.min(s.idx || 0, its.length - 1);
    S.stage = 'run'; persist();
    const isQ = s.key[0] === 'Q';
    mount.innerHTML = `<div class="gsim">${bar(s, ` · Question <span data-qn></span> of ${its.length}`)}
      <div class="gtools"><button type="button" class="gtb" data-mark>Mark</button><button type="button" class="gtb" data-rev>Review</button>${isQ ? '<button type="button" class="gtb" data-calc>Calculator</button>' : ''}<span class="gsp"></span><button type="button" class="gtb" data-back>Back</button><button type="button" class="gtb red" data-nextq>Next</button></div>
      ${S.note ? `<p class="notice">${esc(S.note)}</p>` : ''}<div data-qbox></div></div>`;
    S.note = '';
    const box = $('[data-qbox]', mount);
    const show = () => {
      const it = its[s.idx];
      $('[data-qn]', mount).textContent = s.idx + 1;
      box.innerHTML = qHTML(it, s.ans[s.idx], false);
      $('[data-mark]', mount).classList.toggle('on', !!s.mark[s.idx]);
      $('[data-back]', mount).disabled = s.idx === 0;
      $('[data-nextq]', mount).textContent = s.idx === its.length - 1 ? 'Review and finish' : 'Next';
      wire(box, it, () => s.ans[s.idx], a => { stamp(); s.ans[s.idx] = a; persist(); const f = document.activeElement && document.activeElement.dataset ? document.activeElement.dataset.ne : null; if (!f) show(); });
      calcTarget = v => { const inp = $('[data-ne=v]', box) || $('[data-ne=n]', box); if (inp) { inp.value = v; inp.dispatchEvent(new Event('input', {bubbles: true})); } };
      box.scrollIntoView({block: 'nearest'});
    };
    // time on the question shown: added up at every tap, move and 2-second save; never more than the section clock has used
    // (a laptop that sleeps through the end of a section must not give one question an hour)
    qT = Date.now();
    const stamp = () => {
      const now = Date.now(), used = s.mins * 60 - s.left / 1000 + 0.5, sum = s.time.reduce((x, y) => x + (y || 0), 0);
      s.time[s.idx] = (s.time[s.idx] || 0) + Math.max(0, Math.min((now - qT) / 1000, used - sum)); qT = now;
    };
    $('[data-tt]', mount).onclick = toggleTime;
    $('[data-mark]', mount).onclick = () => { s.mark[s.idx] = !s.mark[s.idx]; persist(); $('[data-mark]', mount).classList.toggle('on', !!s.mark[s.idx]); };
    $('[data-back]', mount).onclick = () => { stamp(); if (s.idx > 0) { s.idx--; persist(); show(); } };
    $('[data-nextq]', mount).onclick = () => { stamp(); if (s.idx < its.length - 1) { s.idx++; persist(); show(); } else review(); };
    $('[data-rev]', mount).onclick = () => { stamp(); review(); };
    if (isQ) $('[data-calc]', mount).onclick = () => calc();
    clock(s, $('[data-time]', mount), () => { stamp(); endSection(true); }, stamp);
    show();
  }
  function review() {
    const s = S.secs[S.si], its = secItems(s);
    S.stage = 'review'; persist();
    const st = its.map((it, i) => status(it, s.ans[i]));
    mount.innerHTML = `<div class="gsim">${bar(s, ' · Review')}
      <p>Tap a question to go to it. ${st.filter(x => x !== 'ans').length ? `<b>${st.filter(x => x === 'no').length} not answered, ${st.filter(x => x === 'inc').length} incomplete.</b> A guess costs nothing.` : 'Every question is answered.'}</p>
      <div class="scroll"><table class="grevt"><thead><tr><th>Question</th><th>Status</th><th>Marked</th></tr></thead><tbody>${its.map((it, i) => `<tr data-go="${i}" tabindex="0"><td>${i + 1}</td><td class="st-${st[i]}">${{ans: 'Answered', no: 'Not answered', inc: 'Incomplete'}[st[i]]}</td><td>${s.mark[i] ? '✓' : ''}</td></tr>`).join('')}</tbody></table></div>
      <div class="gnav"><button class="btn ghost" data-ret>Return to the questions</button><button class="btn red" data-exit>Exit section</button></div></div>`;
    $('[data-tt]', mount).onclick = toggleTime;
    const go = i => { s.idx = i; run(); };
    mount.querySelector('tbody').onclick = ev => { const r = ev.target.closest('[data-go]'); if (r) go(+r.dataset.go); };
    mount.querySelector('tbody').onkeydown = ev => { const r = ev.target.closest('[data-go]'); if (r && ev.key === 'Enter') go(+r.dataset.go); };
    $('[data-ret]', mount).onclick = () => run();
    $('[data-exit]', mount).onclick = async () => {
      const left = st.filter(x => x !== 'ans').length;
      if (await ask(mount, `${left ? `<b>${left} question${left > 1 ? 's are' : ' is'} not fully answered.</b> ` : ''}You have ${fmtT(s.left)} left. Once you exit this section you cannot return to it.`, 'Exit section')) endSection(false);
    };
    clock(s, $('[data-time]', mount), () => endSection(true));
  }
  function endSection(timeUp) {
    stop();
    const s = S.secs[S.si]; s.done = true;
    if (timeUp) S.note = 'Time ran out for the last section, so it was submitted with the answers you had given.';
    next();
  }
  function next() {
    stop();
    if (S.si < S.secs.length - 1) { S.si++; persist(); secIntro(); }
    else finish();
  }
  function finish() {
    // V, Q = [right, questions]; Vx, Qx = [right, wrong, skipped]; time = seconds over attempted questions only
    const m = mock(), res = {ts: S.ts || Date.now(), end: Date.now(), mock: m.n, title: m.title, V: [0, 0], Q: [0, 0], Vx: [0, 0, 0], Qx: [0, 0, 0], route: {}, cat: {}, type: {}, lv: {}, time: {V: [0, 0], Q: [0, 0]}, words: (S.essay.match(/\S+/g) || []).length};
    for (const s of S.secs) {
      if (s.key === 'AW') continue;
      const its = secItems(s), mm = s.key[0];
      if (s.key[1] === '2') res.route[mm] = s.var;
      const sec = [0, 0, 0];
      its.forEach((it, i) => {
        const r = outcome(it, s.ans[i]), t = s.time[i] || 0;
        res[mm][0] += r === 1 ? 1 : 0; res[mm][1]++;
        const slot = r === 1 ? 0 : r === 0 ? 1 : 2; res[mm + 'x'][slot]++; sec[slot]++;
        addRow(res.cat, it.cat, r, t); addRow(res.type, typeOf(it), r, t); addRow(res.lv, it.lv || 2, r, t);
        if (r >= 0 && t > 0) { res.time[mm][0] += t; res.time[mm][1]++; }
        record(it, r, t);
      });
      res['s' + s.key] = [sec[0], its.length, sec[0] + sec[1]];
    }
    P.sims.push(res);
    P.run = {ts: Date.now(), none: 1};
    if (S.essay && res.words) P.essays['mock' + m.n + '-' + S.ts] = {ts: Date.now(), prompt: m.prompt.join(' '), txt: S.essay, words: res.words, from: m.title};
    save();
    S.stage = 'done'; S.res = res; persist();
    ga('gre_sim_complete', {mock: m.n, verbal: res.V[0], quant: res.Q[0]});
    results();
  }
  function results() {
    stop();
    const m = mock(), r = S.res, secs = S.secs.filter(s => s.key !== 'AW');
    const all = secs.flatMap(s => secItems(s).map((it, i) => ({it, a: s.ans[i], t: s.time[i] || 0, mk: s.mark[i], sec: s})));
    const ar = v => v[3] ? v[0] / v[3] : 2;   // accuracy on attempted questions; nothing attempted sorts last
    const rows = (o, f) => Object.entries(o).sort((a, b) => ar(a[1]) - ar(b[1])).map(([k, v]) => `<tr><td>${esc(f ? f(k) : k)}</td><td>${v[0]}</td><td>${wrongOf(v)}</td><td>${v[4] || 0}</td><td>${acc(v)}</td><td>${each(v)}</td></tr>`).join('');
    const head = n => `<thead><tr><th>${n}</th><th>Right</th><th>Wrong</th><th>Skipped</th><th>Accuracy</th><th>Time each</th></tr></thead>`;
    const weak = Object.entries(r.cat).filter(([, v]) => v[3] >= 2 && v[0] / v[3] < 0.6).sort((a, b) => ar(a[1]) - ar(b[1]));
    const skippedIn = Object.entries(r.cat).filter(([, v]) => v[4]).map(([k, v]) => `${esc(CAT[k])} ${v[4]}`);
    const line = x => `${x[0]} right · ${x[1]} wrong · ${x[2]} skipped`;
    mount.innerHTML = `<div class="panel gres"><h2>${esc(m.title)}: your result</h2>
      <div class="gsum"><div><span>Verbal</span><b>${r.V[0]} / ${r.V[1]}</b><small>${line(r.Vx)}</small><small>first section ${r.sV1 ? r.sV1[0] + '/' + r.sV1[1] : '–'} · second section ${r.route.V === 'hard' ? 'harder' : 'standard'} version</small></div>
      <div><span>Quantitative</span><b>${r.Q[0]} / ${r.Q[1]}</b><small>${line(r.Qx)}</small><small>first section ${r.sQ1 ? r.sQ1[0] + '/' + r.sQ1[1] : '–'} · second section ${r.route.Q === 'hard' ? 'harder' : 'standard'} version</small></div>
      <div><span>Essay</span><b>${r.words} words</b><small>${r.words ? 'score it below' : 'not written'}</small></div></div>
      <p class="note">These are practice marks (right answers), not GRE scores. On the real test ETS converts both measures to 130–170 and gives credit for reaching the harder second section; only ETS’s POWERPREP tests give an official estimate. Use these marks to compare your own attempts and to find weak areas.</p>
      <p>Average time per question you answered: Verbal ${r.time.V[1] ? Math.round(r.time.V[0] / r.time.V[1]) + ' s' : '–'} (test pace about 90 s), Quantitative ${r.time.Q[1] ? Math.round(r.time.Q[0] / r.time.Q[1]) + ' s' : '–'} (test pace about 105 s). Skipped questions are left out of these averages.</p>
      ${skippedIn.length ? `<p class="note"><b>Skipped:</b> ${skippedIn.join(', ')}. Skipped questions are not counted as mistakes or weak areas, and they do not go to My mistakes. On the real test a blank earns nothing and a wrong answer costs nothing, so when time is short, guess.</p>` : ''}
      ${weak.length ? `<h3>Work on these next</h3><ul>${weak.map(([k, v]) => `<li><b>${esc(CAT[k])}</b>: ${v[0]} right of the ${v[3]} you answered. <a href="${ROOT}gre/${CHAP[k]}.html">Read the chapter</a> · <a href="${ROOT}gre/practice.html?set=${SETOF[k]}">Practise this format</a></li>`).join('')}</ul>` : '<p>No area fell below 60% of the questions you answered.</p>'}
      <p class="note">Accuracy and time are worked out on the questions you answered.</p><h3>By area</h3><div class="scroll"><table class="gtab">${head('Area')}<tbody>${rows(r.cat, k => CAT[k])}</tbody></table></div>
      <h3>By question format</h3><div class="scroll"><table class="gtab">${head('Format')}<tbody>${rows(r.type)}</tbody></table></div>
      <h3>By difficulty</h3><div class="scroll"><table class="gtab">${head('Level')}<tbody>${rows(r.lv, k => LV[k])}</tbody></table></div>
      ${r.words ? `<h3>Your essay</h3><details class="gessayout"><summary>Show your essay and an outline to compare</summary><div class="gessaytxt">${esc(S.essay).replace(/\n/g, '<br>')}</div><h4>An outline to compare</h4><ul>${m.outline.map(x => `<li>${esc(x)}</li>`).join('')}</ul></details>
        <p>Score it against the six-level descriptions in the <a href="${ROOT}gre/writing.html#rubric">Analytical Writing studio</a>, where you can also write more essays with a timer.</p>` : ''}
      <h3>Every question with its answer</h3>${secs.map(s => `<h4>${NAME[s.key[0]]}, section ${s.key[1]}${s.key[1] === '2' ? (s.var === 'hard' ? ' (harder version)' : ' (standard version)') : ''}</h4>` + secItems(s).map((it, i) => reviewItem(it, s.ans[i], ` · ${secT(s.time[i])}${s.mark[i] ? ' · marked' : ''}`)).join('')).join('')}
      <div class="btns"><a class="btn red" href="${ROOT}gre/my-progress.html">See all my GRE progress</a><button class="btn ghost" data-again>Take another mock</button></div></div>`;
    wireReports(mount, id => all.find(x => x.it.id === id).it);
    $('[data-again]', mount).onclick = () => { S = null; ls.del(SK); unshare(); intro(); mount.scrollIntoView({block: 'start'}); };
    mount.scrollIntoView({block: 'start'});
  }
  if (S && S.stage === 'done') { await recover(); S = null; ls.del(SK); }
  intro();
  if (S && new URLSearchParams(location.search).get('resume')) $('[data-resume]', mount) && $('[data-resume]', mount).click();
  window.__greSim = {state: () => S, setLeft: ms => { if (S && S.secs[S.si]) { stop(); S.secs[S.si].left = ms; persist(); resume(); } }};   // for automated tests
}

/* ================================================================ FORMAT PRACTICE */
const SETS = [
  ['tc1', 'Text completion: one blank', it => it.t === 'mc' && it.cat === 'tc'],
  ['tcn', 'Text completion: two and three blanks', it => it.t === 'tc'],
  ['se', 'Sentence equivalence', it => it.t === 'se'],
  ['rc', 'Reading comprehension', it => it.cat === 'rc'],
  ['arg', 'Critical reasoning (arguments)', it => it.cat === 'arg'],
  ['qc', 'Quantitative comparison', it => it.t === 'qc'],
  ['ps', 'Problem solving: one answer', it => it.m === 'Q' && it.t === 'mc'],
  ['psm', 'Problem solving: select one or more', it => it.m === 'Q' && it.t === 'ma'],
  ['ne', 'Numeric entry', it => it.t === 'ne'],
  ['data', 'Data analysis', it => it.cat === 'data'],
  ['mixV', 'Mixed Verbal', it => it.m === 'V'],
  ['mixQ', 'Mixed Quantitative', it => it.m === 'Q'],
];
async function practice(mount) {
  let D;
  try { D = await load('gre-formats.json'); } catch (e) { mount.innerHTML = '<p class="notice">Practice questions could not load. Check your connection and reload.</p>'; return; }
  const pool = D.items;
  let extra = [];
  const missDue = () => { const now = Date.now(), d = live().filter(([, v]) => v.due <= now), s = d.filter(([, v]) => !v.u); return (s.length ? s : d).map(([k]) => k); };   // proved mistakes first, then the old uncertain ones
  const q = new URLSearchParams(location.search);
  let opt = {set: SETS.some(x => x[0] === q.get('set')) || q.get('set') === 'miss' ? q.get('set') : 'mixQ', n: 10, lv: [1, 3].includes(+q.get('lv')) ? +q.get('lv') : 0, mode: 'learn'};
  async function withMock() { if (extra.length) return; try { const s = await load('gre-sim.json'); extra = s.mocks.flatMap(m => Object.values(m.sec).flatMap(x => [...x.std, ...(x.hard || [])])); } catch (e) { /* offline */ } }
  async function setup() {
    if (live().length) await withMock();
    const due = missDue().length, cnt = f => pool.filter(f).length;
    mount.innerHTML = `<div class="panel"><h2>Practise by question format</h2>
      <div class="label">Question format</div><div class="choice gsets">${SETS.map(([k, n, f]) => `<button type="button" data-set="${k}" aria-pressed="${opt.set === k}">${esc(n)}${cnt(f) ? '' : ' (soon)'}</button>`).join('')}<button type="button" data-set="miss" aria-pressed="${opt.set === 'miss'}">My mistakes${due ? ` (${due} due)` : ''}</button></div>
      <div class="label">Number of questions</div><div class="choice" data-k="n">${[5, 10, 20].map(n => `<button type="button" data-v="${n}" aria-pressed="${opt.n === n}">${n}</button>`).join('')}</div>
      <div class="label">Level</div><div class="choice" data-k="lv">${[[0, 'Mixed'], [1, 'Easier first'], [3, 'Harder first']].map(([v, t]) => `<button type="button" data-v="${v}" aria-pressed="${opt.lv === v}">${t}</button>`).join('')}</div>
      <div class="label">Mode</div><div class="choice" data-k="mode">${[['learn', 'Learn: check each answer'], ['timed', 'Timed at test pace, answers at the end']].map(([v, t]) => `<button type="button" data-v="${v}" aria-pressed="${opt.mode === v}">${t}</button>`).join('')}</div>
      <p class="note">These questions come from the practice banks only; the ten mock tests in the simulator use separate questions. Wrong answers go to <b>My mistakes</b> and come back after one day, then after three. A question you skip is not counted as a mistake. One set takes at most one question of each kind of sum, so the same calculation does not come twice with other numbers.</p>
      <div class="btns"><button class="btn red" data-go>Start</button></div></div>`;
    mount.onclick = ev => {
      const b = ev.target.closest('[data-set]'); if (b) { opt.set = b.dataset.set; $$('[data-set]', mount).forEach(x => x.setAttribute('aria-pressed', x === b)); return; }
      const v = ev.target.closest('[data-v]'); if (v) { const k = v.parentElement.dataset.k; opt[k] = k === 'mode' ? v.dataset.v : +v.dataset.v; $$('[data-v]', v.parentElement).forEach(x => x.setAttribute('aria-pressed', x === v)); return; }
      if (ev.target.closest('[data-go]')) go();
    };
  }
  function pick() {
    let src;
    if (opt.set === 'miss') { const ids = new Set(missDue().length ? missDue() : live().map(([k]) => k)); src = [...pool, ...extra].filter(it => ids.has(it.id)); }
    else src = pool.filter(SETS.find(s => s[0] === opt.set)[2]);
    // keep reading passages together: shuffle groups
    const groups = new Map();
    src.forEach(it => { const k = it.psg ? 'p:' + it.psg.slice(0, 80) : it.id; if (!groups.has(k)) groups.set(k, []); groups.get(k).push(it); });
    let gs = [...groups.values()].sort(() => Math.random() - 0.5);
    if (opt.lv) gs.sort((a, b) => opt.lv === 1 ? (a[0].lv || 2) - (b[0].lv || 2) : (b[0].lv || 2) - (a[0].lv || 2));
    const unseen = g => g.every(it => !P.att[it.id] || !(P.att[it.id][3] || P.att[it.id][10]));   // only skipped before counts as unseen
    gs.sort((a, b) => unseen(b) - unseen(a));
    const out = [], fams = new Set();
    for (const g of gs) {
      if (out.length >= opt.n) break;
      if (g.length === 1 && g[0].fam) { if (fams.has(g[0].fam)) continue; fams.add(g[0].fam); }
      out.push(...g);
    }
    return out;
  }
  function go() {
    const qs = pick();
    if (!qs.length) { mount.insertAdjacentHTML('beforeend', '<p class="notice">No questions of this kind yet' + (opt.set === 'miss' ? ': you have no saved mistakes.' : '.') + '</p>'); return; }
    const ans = [], tm = [], checked = [];
    let i = 0, t0 = Date.now(), lim = opt.mode === 'timed' ? qs.reduce((s, it) => s + (it.m === 'V' ? 90 : 105), 0) * 1000 : 0, end = Date.now() + lim, tick = null;
    ga('gre_practice_start', {set: opt.set, n: qs.length});
    // time on question i until it is checked or left; reading the explanation is not counted, nor (in Learn mode) time with the page hidden
    const stamp = () => { const now = Date.now(); if (!checked[i]) tm[i] = (tm[i] || 0) + (now - t0) / 1000; t0 = now; };
    const vis = () => { if (lim) return; if (document.visibilityState === 'hidden') stamp(); else t0 = Date.now(); };
    document.addEventListener('visibilitychange', vis);
    const show = () => {
      const it = qs[i], chk = checked[i];
      mount.innerHTML = `<div class="gsim"><div class="gbar"><div class="gbarl"><b>${esc(opt.set === 'miss' ? 'My mistakes' : SETS.find(s => s[0] === opt.set)[1])}</b> · Question ${i + 1} of ${qs.length}</div><div class="gbarr">${lim ? '<span class="gtime" data-time></span>' : ''}</div></div>
        <div class="gtools">${it.m === 'Q' ? '<button type="button" class="gtb" data-calc>Calculator</button>' : ''}<span class="gsp"></span><button type="button" class="gtb" data-back${i ? '' : ' disabled'}>Back</button>${opt.mode === 'learn' && !chk ? '<button type="button" class="gtb red" data-check>Check</button>' : `<button type="button" class="gtb red" data-nxt>${i === qs.length - 1 ? 'Finish' : 'Next'}</button>`}</div>
        <div data-qbox>${chk ? reviewItem(it, ans[i]) : qHTML(it, ans[i], false)}</div></div>`;
      const box = $('[data-qbox]', mount);
      if (!chk) wire(box, it, () => ans[i], a => { ans[i] = a; const f = document.activeElement && document.activeElement.dataset ? document.activeElement.dataset.ne : null; if (!f) show(); });
      else wireReports(box, () => it);
      calcTarget = v => { const inp = $('[data-ne=v]', box) || $('[data-ne=n]', box); if (inp) { inp.value = v; inp.dispatchEvent(new Event('input', {bubbles: true})); } };
      const c = $('[data-calc]', mount); if (c) c.onclick = () => calc();
      const b = $('[data-back]', mount); if (b) b.onclick = () => { stamp(); i--; show(); };
      const k = $('[data-check]', mount); if (k) k.onclick = () => { stamp(); checked[i] = true; show(); };
      const n = $('[data-nxt]', mount); if (n) n.onclick = () => { stamp(); if (i < qs.length - 1) { i++; show(); } else done(); };
      if (lim && !tick) { const el = () => $('[data-time]', mount); tick = setInterval(() => { const l = end - Date.now(); if (el()) el().textContent = fmtT(l); if (l <= 0) { clearInterval(tick); stamp(); done(true); } }, 250); }
    };
    const done = up => {
      document.removeEventListener('visibilitychange', vis);
      clearInterval(tick); calc(false);
      let c = 0, w = 0, sk = 0, ts = 0; const byCat = {};
      qs.forEach((it, j) => {
        const r = outcome(it, ans[j]), t = tm[j] || 0; record(it, r, t);
        if (r === 1) c++; else if (r === 0) w++; else sk++;
        if (r >= 0) { ts += t; const x = byCat[it.cat] = byCat[it.cat] || [0, 0]; x[0] += r; x[1]++; }   // [right, attempted]
      });
      const nA = c + w;
      P.prac.push({ts: Date.now(), set: opt.set, n: qs.length, c, w, s: sk, cat: byCat, time: Math.round(ts), V: qs.filter(x => x.m === 'V').length, Q: qs.filter(x => x.m === 'Q').length});
      save(); ga('gre_practice_complete', {set: opt.set, n: qs.length, score_pct: pct(c, qs.length)});
      mount.innerHTML = `<div class="panel gres"><h2>${c} of ${qs.length} right</h2><div class="gsum gsum3"><div><span>Right</span><b>${c}</b></div><div><span>Wrong</span><b>${w}</b></div><div><span>Skipped</span><b>${sk}</b></div></div>
        <p>${nA ? `Accuracy on the ${nA} question${nA > 1 ? 's' : ''} you answered: <b>${pct(c, nA)}%</b>. Average time: ${Math.round(ts / nA)} s a question.` : 'You did not answer any question in this set.'}${sk ? ' Skipped questions are not counted as mistakes and are left out of the accuracy and the time.' : ''}</p>${up ? '<p class="notice">Time ran out.</p>' : ''}
        <div class="btns"><button class="btn red" data-again>Practise again</button><a class="btn ghost" href="${ROOT}gre/my-progress.html">My GRE progress</a></div>
        ${qs.map((it, j) => reviewItem(it, ans[j], ` · ${secT(tm[j])}`)).join('')}</div>`;
      wireReports(mount, id => qs.find(x => x.id === id));
      $('[data-again]', mount).onclick = () => setup();
      mount.scrollIntoView({block: 'start'});
    };
    show();
  }
  setup();
}

/* ================================================================ WRITING STUDIO */
async function writing(mount) {
  const prompts = JSON.parse($('#grewrite-data').textContent);
  let cur = null, tick = null, left = 0;
  const key = p => 'w' + p.id;
  let aiOn = false;
  fetch('/api/essay-feedback', {headers: {accept: 'application/json'}}).then(r => r.ok ? r.json() : {}).then(j => { aiOn = !!j.on; }).catch(() => {});
  function list() {
    clearInterval(tick);
    mount.innerHTML = `<div class="panel"><h2>Choose a prompt</h2><p class="note">Each prompt comes with an instruction, as on the test. Your drafts are saved as you type${J.Store && J.Store.user ? ' and kept with your account' : ' in this browser (log in to keep them in your account)'}.</p>
      <div class="gprompts">${prompts.map(p => { const e = P.essays[key(p)]; return `<button type="button" class="gpr" data-p="${p.id}"><b>${esc(p.prompt)}</b><span>${esc(p.kind)}${e ? ` · draft, ${e.words} words${e.self != null ? ' · self-score ' + e.self : ''}` : ''}</span></button>`; }).join('')}</div></div>`;
    mount.onclick = ev => { const b = ev.target.closest('[data-p]'); if (b) open(prompts.find(p => p.id === b.dataset.p)); };
  }
  function open(p) {
    cur = p; const e = P.essays[key(p)] || {txt: ''};
    mount.onclick = null;
    mount.innerHTML = `<div class="gsim"><div class="gbar"><div class="gbarl"><b>Analytical Writing</b> · ${esc(p.kind)}</div><div class="gbarr"><span class="gtime" data-time>30:00</span><button type="button" class="gtb" data-start>Start the 30-minute timer</button></div></div>
      <div class="gq two"><div class="gleft gprompt"><p><b>${esc(p.prompt)}</b></p><p>${esc(p.instr)}</p>${p.hint ? `<details><summary>Ideas to get you started</summary><p>${esc(p.hint)}</p></details>` : ''}</div>
      <div class="gright"><textarea class="gessay" spellcheck="false" aria-label="Your essay" placeholder="Type your response. On test day there is no spell check, so it is off here too.">${esc(e.txt || '')}</textarea><p class="gwc"><span data-wc>0</span> words · <span data-sv>saved</span></p></div></div>
      <div class="gnav"><button class="btn ghost" data-back>All prompts</button><button class="btn red" data-score>I have finished: score it</button></div><div data-out></div></div>`;
    const ta = $('.gessay', mount), wc = $('[data-wc]', mount), sv = $('[data-sv]', mount);
    let svT = null;
    const cnt = () => (ta.value.match(/\S+/g) || []).length;
    const store = () => { P.essays[key(p)] = Object.assign({}, P.essays[key(p)] || {}, {ts: Date.now(), prompt: p.prompt, txt: ta.value, words: cnt()}); save(); sv.textContent = 'saved'; };
    wc.textContent = cnt();
    ta.oninput = () => { wc.textContent = cnt(); sv.textContent = 'saving…'; clearTimeout(svT); svT = setTimeout(store, 800); };
    $('[data-back]', mount).onclick = () => { store(); list(); };
    $('[data-start]', mount).onclick = ev => {
      ev.target.disabled = true; left = 30 * 60000; const end = Date.now() + left;
      clearInterval(tick); tick = setInterval(() => { left = end - Date.now(); $('[data-time]', mount).textContent = fmtT(left); if (left <= 0) { clearInterval(tick); store(); ta.readOnly = true; $('[data-out]', mount).innerHTML = '<p class="notice">Time is up. On test day the essay would now be submitted. Score it below.</p>'; } }, 250);
      ga('gre_essay_timer', {});
    };
    $('[data-score]', mount).onclick = () => { store(); scoreBox(p, ta.value); };
  }
  function scoreBox(p, txt) {
    const out = $('[data-out]', mount), crit = JSON.parse($('#grewrite-rubric').textContent);
    out.innerHTML = `<div class="panel grub"><h3>Score your essay</h3><p class="note">Tick what is true of your essay, then compare it with the score descriptions. This is a self-check against ETS’s published descriptions, in our words, not an ETS score.</p>
      ${crit.map((c, i) => `<label class="gchk"><input type="checkbox" data-c="${i}"> ${esc(c)}</label>`).join('')}
      <p data-est></p>
      <div class="label">Your own score (0 to 6, in half points)</div><div class="choice" data-self>${[6, 5.5, 5, 4.5, 4, 3.5, 3, 2.5, 2, 1.5, 1, 0].map(v => `<button type="button" data-v="${v}">${v}</button>`).join('')}</div>
      ${aiOn ? '<div class="btns"><button class="btn ghost" data-ai>Get AI feedback</button></div><p class="note">The feedback is generated by AI and is an estimate, not an ETS score.</p><div data-aiout></div>' : ''}</div>`;
    const est = () => { const k = $$('[data-c]:checked', out).length; $('[data-est]', out).innerHTML = `${k} of ${crit.length} ticked. ${k >= 7 ? 'This reads like the upper levels (5 to 6) of the descriptions.' : k >= 5 ? 'This reads like the middle levels (about 4).' : k >= 3 ? 'This reads like the lower-middle levels (about 3).' : 'Work on the basics first: a clear position and developed reasons (about 2 or below).'} <a href="#rubric">Read the six levels</a>.`; };
    out.onchange = est; est();
    out.onclick = async ev => {
      const v = ev.target.closest('[data-self] [data-v]');
      if (v) { $$('[data-self] [data-v]', out).forEach(x => x.setAttribute('aria-pressed', x === v)); P.essays[key(p)].self = +v.dataset.v; save(); return; }
      if (ev.target.closest('[data-ai]')) {
        const o = $('[data-aiout]', out); o.textContent = 'Checking…';
        try {
          const r = await fetch('/api/essay-feedback', {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify({type: 'gre', topic: p.prompt, task: p.instr, text: txt})});
          if (!r.ok) { let m = ''; try { m = (await r.json()).error || ''; } catch (e) { /* ignore */ } throw new Error(m || 'The feedback service is not available right now.'); }
          const rd = r.body.getReader(), dec = new TextDecoder(); let buf = '', acc = '';
          for (;;) { const {done, value} = await rd.read(); if (done) break; buf += dec.decode(value, {stream: true}); let k; while ((k = buf.indexOf('\n\n')) >= 0) { const evs = buf.slice(0, k); buf = buf.slice(k + 2); const line = evs.split('\n').find(l => l.startsWith('data:')); if (!line) continue; try { const j = JSON.parse(line.slice(5)); if (j.type === 'content_block_delta' && j.delta && j.delta.text) { acc += j.delta.text; o.textContent = `Reading your essay… (${acc.length} characters of feedback so far)`; } } catch (e) { /* skip */ } } }
          let f; try { f = JSON.parse(acc.slice(acc.indexOf('{'), acc.lastIndexOf('}') + 1)); } catch (e) { f = null; }
          if (!f) { o.textContent = 'The feedback could not be read. Please try again later.'; return; }
          const top = [2, 2, 1, 1];   // the rubric's maximum marks: a mark outside its scale is brought back to it
          f.scores = (f.scores || []).slice(0, 4).map((x, i) => Object.assign({}, x, {max: top[i], score: Math.round(2 * Math.min(top[i], Math.max(0, +x.score || 0))) / 2}));
          if (f.scores.length < 4) { o.textContent = 'The feedback came back incomplete. Please try again.'; return; }
          const tot = f.scores.reduce((s, x) => s + x.score, 0);
          o.innerHTML = `<h4>Estimated score: ${tot} of 6 (an AI estimate for practice, not an ETS score)</h4>${(f.scores || []).map(x => `<p><b>${esc(x.criterion)}: ${esc(x.score)}/${esc(x.max)}</b> ${esc(x.comment)}</p>`).join('')}<p>${esc(f.summary || '')}</p>
            ${(f.strengths || []).length ? `<h4>Strengths</h4><ul>${f.strengths.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}${(f.improvements || []).length ? `<h4>To improve</h4><ul>${f.improvements.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}
            ${(f.errors || []).length ? `<h4>Language</h4><ul>${f.errors.map(x => `<li>“${esc(x.wrong)}” → “${esc(x.right)}”: ${esc(x.why)}</li>`).join('')}</ul>` : ''}${f.better ? `<h4>A stronger version of one passage</h4><p>${esc(f.better)}</p>` : ''}`;
          P.essays[key(p)].ai = tot; save();
        } catch (e) { o.textContent = e.message; }
      }
    };
  }
  list();
}

/* ================================================================ PROGRESS REPORT */
function progress(mount) {
  const draw = () => {
    const diag0 = ls.get('jj_gre_diag', null), dn = diag0 && diag0.ans && diag0.ans.length === 32 ? [diag0.ans.slice(0, 16), diag0.ans.slice(16)].map(x => x.filter(y => y >= 0).length) : [16, 16], diag = diag0 && diag0.pct != null && Math.min(...dn) >= 8 ? diag0 : null;   // an unfinished diagnostic is not a result (QA of 1 Jan 2027)
    const att = Object.values(P.att);
    // rows: [right, questions, seconds on attempted, attempted, skipped] (the same shape as a mock's rows)
    const agg = f => { const o = {}; att.forEach(a => { const k = f(a); if (k == null) return; if (!a[3] && !a[8]) return; const r = o[k] = o[k] || [0, 0, 0, 0, 0, 0]; r[0] += a[4]; r[1] += a[3] + (a[8] || 0); r[2] += a[2] * (a[9] || 0); r[3] += a[3]; r[4] += a[8] || 0; r[5] += a[9] || 0; }); return o; };
    const byCat = agg(a => a[5]), byLv = agg(a => a[6]), byM = agg(a => a[7]);
    const total = att.reduce((s, a) => s + a[3], 0), right = att.reduce((s, a) => s + a[4], 0), skipped = att.reduce((s, a) => s + (a[8] || 0), 0);
    const oldR = att.reduce((s, a) => s + (a[10] || 0), 0), oldU = att.reduce((s, a) => s + (a[11] || 0), 0);   // before 29 Dec 2026: right, and 'wrong or skipped'
    const sims = P.sims, prac = P.prac;
    const due = sure().filter(([, v]) => v.due <= Date.now()).length, nmiss = sure().length;
    const ar = v => v[3] ? v[0] / v[3] : 2;
    const tbl = (o, f, link) => Object.entries(o).sort((a, b) => ar(a[1]) - ar(b[1])).map(([k, v]) => `<tr><td>${link ? `<a href="${ROOT}gre/${CHAP[k]}.html">${esc(f(k))}</a>` : esc(f(k))}</td><td>${v[0]}</td><td>${v[3] - v[0]}</td><td>${v[4]}</td><td>${v[3] ? `<span class="gbarm"><i style="width:${pct(v[0], v[3])}%"></i></span> ` : ''}${acc(v)}</td><td>${each(v)}</td></tr>`).join('');
    const head = n => `<thead><tr><th>${n}</th><th>Right</th><th>Wrong</th><th>Skipped</th><th>Accuracy</th><th>Time each</th></tr></thead>`;
    const weak = Object.entries(byCat).filter(([, v]) => v[3] >= 5 && v[0] / v[3] < 0.6).sort((a, b) => ar(a[1]) - ar(b[1]));
    const strong = Object.entries(byCat).filter(([, v]) => v[3] >= 5 && v[0] / v[3] >= 0.8);
    const meas = m => sims.map(r => [r.ts, pct(r[m][0], r[m][1])]);
    const chart = () => {
      if (sims.length < 1) return '<p class="note">Take a mock test in the simulator to start your history graph.</p>';
      const W = 640, H = 180, n = sims.length, x = i => n === 1 ? W / 2 : 30 + i * (W - 60) / (n - 1), y = v => H - 20 - v * (H - 40) / 100;
      const line = (m, c) => `<polyline fill="none" stroke="${c}" stroke-width="2.5" points="${meas(m).map((p, i) => x(i) + ',' + y(p[1])).join(' ')}"/>` + meas(m).map((p, i) => `<circle cx="${x(i)}" cy="${y(p[1])}" r="4" fill="${c}"><title>${new Date(p[0]).toLocaleDateString()}: ${p[1]}%</title></circle>`).join('');
      return `<svg class="gchart" viewBox="0 0 ${W} ${H}" role="img" aria-label="Mock test marks over time"><line x1="30" x2="${W - 30}" y1="${y(50)}" y2="${y(50)}" stroke="#ccd" stroke-dasharray="4"/><text x="2" y="${y(50) + 4}" font-size="11" fill="#667">50%</text>${line('V', '#1f5fa8')}${line('Q', '#c0392b')}</svg><p class="gleg"><span style="color:#1f5fa8">●</span> Verbal <span style="color:#c0392b">●</span> Quantitative (percent right in each mock, oldest first)</p>`;
    };
    const recs = [];
    if (!diag) recs.push(`Take the <a href="${ROOT}gre/diagnostic.html">free diagnostic test</a> to find your starting level.`);
    weak.slice(0, 3).forEach(([k]) => recs.push(`<b>${esc(CAT[k])}</b> is below 60%: read <a href="${ROOT}gre/${CHAP[k]}.html">the chapter</a>, then do a <a href="${ROOT}gre/practice.html?set=${SETOF[k]}">practice set</a>.`));
    if (skipped && skipped > total / 4) recs.push(`You skipped ${skipped} questions. A blank earns nothing on the GRE and a wrong answer costs nothing: practise <a href="${ROOT}gre/practice.html?set=mixV">timed sets</a> and always enter a guess.`);
    if (due) recs.push(`${due} of your mistakes ${due > 1 ? 'are' : 'is'} due for a second try: <a href="${ROOT}gre/practice.html?set=miss">redo them</a>.`);
    const untaken = [1, 2, 3, 5, 6, 7, 8, 9, 10, 4].filter(n => !sims.some(r => r.mock === n));
    if (untaken.length) recs.push(`Next full test: <a href="${ROOT}gre/simulator.html?mock=${untaken[0]}">Mock test ${untaken[0]}</a> in the simulator.`);
    if (!Object.keys(P.essays).length) recs.push(`Write one timed essay in the <a href="${ROOT}gre/writing.html">writing studio</a>.`);
    const tV = byM.V, tQ = byM.Q;
    const xl = (x, r) => `<br><small>${x ? `${x[1]} wrong · ${x[2]} skipped` : `${r[1] - r[0]} wrong or skipped`}</small>`;
    mount.innerHTML = `<div class="gstats"><div><b>${diag ? diag.pct + '%' : '–'}</b><span>diagnostic${diag ? ' (' + new Date(diag.ts).toLocaleDateString() + ')' : ''}</span></div><div><b>${sims.length}</b><span>mock tests</span></div><div><b>${total}</b><span>questions answered</span></div><div><b>${right}</b><span>right</span></div><div><b>${total - right}</b><span>wrong</span></div><div><b>${skipped}</b><span>skipped</span></div><div><b>${total ? pct(right, total) + '%' : '–'}</b><span>accuracy</span></div><div><b>${Object.keys(P.essays).length}</b><span>essays</span></div><div><b>${nmiss}</b><span>mistakes to redo</span></div></div>
      <p class="note">${J.Store && J.Store.user ? 'Your progress is saved with your account and appears on any device where you log in; it is merged, so work done in two tabs or on two devices is kept.' : 'Your progress is saved in this browser. <a href="' + ROOT + 'login.html">Log in</a> to keep it with your account on every device.'} These are practice marks; no GRE score is predicted. Accuracy and time are worked out on the questions you answered; skipped questions are counted on their own and never as mistakes or weak areas.</p>${syncBad ? '<p class="notice">Your progress could not be saved with your account just now. It is safe in this browser and will be sent again.</p>' : ''}${oldR + oldU ? `<p class="notice"><b>Your older results have been corrected.</b> Before 29 December 2026 a skipped question was saved as a wrong answer. From that time you have ${oldR} right answer${oldR === 1 ? '' : 's'} and ${oldU} saved as “not right”, and the record does not say which of those were only skipped. So none of them count any more in your accuracy, weak areas, times or advice. The older questions stay in My mistakes, to try again.</p>` : ''}
      <section><h2>What to do next</h2>${recs.length ? `<ul>${recs.map(r => `<li>${r}</li>`).join('')}</ul>` : '<p>You are on track. Keep a mix of timed mocks and format practice.</p>'}</section>
      <section><h2>Mock tests over time</h2>${chart()}${sims.length ? `<div class="scroll"><table class="gtab"><thead><tr><th>Date</th><th>Mock</th><th>Verbal</th><th>Quant</th><th>Second sections</th><th>Essay</th></tr></thead><tbody>${sims.slice().reverse().map(r => `<tr><td>${new Date(r.ts).toLocaleDateString()}</td><td>${esc(r.title)}</td><td>${r.V[0]}/${r.V[1]}${xl(r.Vx, r.V)}</td><td>${r.Q[0]}/${r.Q[1]}${xl(r.Qx, r.Q)}</td><td>V ${r.route.V === 'hard' ? 'harder' : 'standard'}, Q ${r.route.Q === 'hard' ? 'harder' : 'standard'}</td><td>${r.words || 0} words</td></tr>`).join('')}</tbody></table></div>` : ''}</section>
      ${total ? `<section><h2>Verbal and Quantitative</h2><div class="scroll"><table class="gtab">${head('Measure')}<tbody>${tbl(byM, k => k === 'V' ? 'Verbal Reasoning' : 'Quantitative Reasoning')}</tbody></table></div>
        <p class="note">Test pace: about ${90} seconds a Verbal question and ${105} a Quantitative one. ${tV && tV[5] && tV[2] / tV[5] > 100 ? 'Your Verbal pace is slow: practise timed sets. ' : ''}${tQ && tQ[5] && tQ[2] / tQ[5] > 120 ? 'Your Quantitative pace is slow: practise timed sets.' : ''}</p></section>
      <section><h2>By chapter and area</h2><div class="scroll"><table class="gtab">${head('Area (chapter)')}<tbody>${tbl(byCat, k => CAT[k] || k, true)}</tbody></table></div>
        ${weak.length ? `<p><b>Weak:</b> ${weak.map(([k]) => esc(CAT[k])).join(', ')}.</p>` : ''}${strong.length ? `<p><b>Strong:</b> ${strong.map(([k]) => esc(CAT[k])).join(', ')}.</p>` : ''}</section>
      <section><h2>By difficulty</h2><div class="scroll"><table class="gtab">${head('Level')}<tbody>${tbl(byLv, k => LV[k])}</tbody></table></div></section>` : '<p>Answer some questions in the simulator or the format practice and your analysis appears here.</p>'}
      ${prac.length ? `<section><h2>Recent practice sets</h2><div class="scroll"><table class="gtab"><thead><tr><th>Date</th><th>Set</th><th>Right</th><th>Wrong</th><th>Skipped</th><th>Time</th></tr></thead><tbody>${prac.slice(-15).reverse().map(r => `<tr><td>${new Date(r.ts).toLocaleDateString()}</td><td>${esc((SETS.find(s => s[0] === r.set) || [0, 'My mistakes'])[1])}</td><td>${r.c} of ${r.n}</td><td>${r.w != null ? r.w : `${r.n - r.c} wrong or skipped`}</td><td>${r.s != null ? r.s : '–'}</td><td>${Math.round(r.time / 60)} min</td></tr>`).join('')}</tbody></table></div></section>` : ''}`;
  };
  draw(); onSync.push(draw); recover();
}

/* ================================================================ STUDY-PLAN CHECKBOXES */
function plans() {
  const boxes = $$('input[data-gk]'); if (!boxes.length) return;
  const set = () => { boxes.forEach(b => { b.checked = !!(P.plan[b.dataset.gk] && P.plan[b.dataset.gk][0]); }); $$('[data-gkcount]').forEach(el => { const g = $$('input[data-gk^="' + el.dataset.gkcount + '"]'); el.textContent = `${g.filter(b => b.checked).length} of ${g.length} done`; }); };
  set(); onSync.push(set);
  document.addEventListener('change', ev => { const b = ev.target.closest('input[data-gk]'); if (!b) return; P.plan[b.dataset.gk] = [b.checked ? 1 : 0, Date.now()]; save(); set(); });
  const tabs = $$('[data-plantab]');
  tabs.forEach(t => t.addEventListener('click', () => { tabs.forEach(x => x.setAttribute('aria-pressed', x === t)); $$('[data-plan]').forEach(p => { p.hidden = p.dataset.plan !== t.dataset.plantab; }); ls.set('jj_gre_plan', t.dataset.plantab); }));
  const pref = ls.get('jj_gre_plan', null); if (pref) { const t = tabs.find(x => x.dataset.plantab === pref); if (t) t.click(); }
}

const m1 = $('#gresim'); if (m1) simulator(m1);
const m2 = $('#grepractice'); if (m2) practice(m2);
const m3 = $('#grewrite'); if (m3) writing(m3);
const m4 = $('#greprogress'); if (m4) progress(m4);
plans();
window.JJGRE = {P: () => P, save, isRight, numVal, calcEval, outcome, merge, math, mig};
})();
