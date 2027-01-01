/* MDCAT: the student's own data (owner's technical audit, 29 Dec 2026, items 5, 7, 9–13).
   Loaded on mdcat.html, mdcat/*, mcqs/mdcat-* and exams/mdcat-*, after app.js.

   One record, P, in this browser (jj_md_p) and, for a signed-in student, in Firestore users/{uid}/mdcat/progress (window.JJ.Store
   mdLoad/mdSave). Guests keep everything in the browser. Copies are merged, never overwritten:
     on  {unit key: ms}   units ticked          off {unit key: ms}   units unticked (the later of the two wins)
     h   [{ts, t, u, k, n, c, w, s, sec, f, ar:[[subject, right, answered, asked]], un:{unit key:[right, answered, asked]}, lv:{1..3:[r,a,n]}, ty:{R,C,A:[r,a,n]}, wt}]   finished tests
     set {date, days[7], hrs, target, m, f, ts}   plan and target      done {task: ms}   plan tasks finished      und {task: ms}
     rem {id: ms}   admission reminders              seen {question ID: day}   questions met (jj_md_seen, used by the test engine) */
(() => {
  'use strict';
  const J = () => window.JJ || {}, ls = {get(k, d) { try { const v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } }};
  const $ = (s, r) => (r || document).querySelector(s), $$ = (s, r) => [...(r || document).querySelectorAll(s)];
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const ROOT = /^\/(mdcat\/(papers|questions)|mcqs\/[^/]+)\//.test(location.pathname) ? '../../' : /^\/(mdcat|mcqs|exams)\//.test(location.pathname) ? '../' : '';
  const PK = 'jj_md_p', DAY = 864e5, ga = (n, p) => { try { J().ga ? J().ga(n, p) : window.gtag && gtag('event', n, p); } catch (e) {} };
  const SUB = ['Biology', 'Chemistry', 'Physics', 'English', 'Logical Reasoning'], KS = {bio: 'Biology', chem: 'Chemistry', phy: 'Physics', eng: 'English', lr: 'Logical Reasoning'};
  const iso = d => { const x = new Date(d); return x.getFullYear() + '-' + String(x.getMonth() + 1).padStart(2, '0') + '-' + String(x.getDate()).padStart(2, '0'); };
  const nice = s => new Date(s + 'T12:00:00').toLocaleDateString('en-GB', {weekday: 'short', day: 'numeric', month: 'short'});
  const pct = (a, b) => b ? Math.round(a / b * 100) : 0;
  const mmss = s => s >= 60 ? `${Math.floor(s / 60)} min ${Math.round(s % 60)} s` : `${Math.round(s)} s`;

  /* ---------- the record: merge, keep, send ---------- */
  const blank = () => ({v: 1, on: {}, off: {}, h: [], set: null, done: {}, und: {}, rem: {}, seen: {}, day: null});
  const maxMap = (a, b) => { const o = {...a}; for (const k in b || {}) if (!(o[k] > b[k])) o[k] = b[k]; return o; };
  function merge(a, b) {
    a = {...blank(), ...a}; b = {...blank(), ...b};
    const h = new Map(); [...a.h, ...b.h].forEach(x => { if (!x || !x.ts) return; const k = x.ts + '|' + x.t, o = h.get(k), z = y => Object.keys(y.un || {}).length; if (!o || z(x) >= z(o)) h.set(k, x); });
    const later = (x, y) => !x ? y : !y ? x : (y.ts || 0) > (x.ts || 0) ? y : x;
    return {v: 1, on: maxMap(a.on, b.on), off: maxMap(a.off, b.off), h: [...h.values()].sort((x, y) => y.ts - x.ts).slice(0, 200), set: later(a.set, b.set), done: maxMap(a.done, b.done), und: maxMap(a.und, b.und), rem: maxMap(a.rem, b.rem), seen: maxMap(a.seen, b.seen), day: later(a.day, b.day)};
  }
  const isOn = k => (P.on[k] || 0) > (P.off[k] || 0), isDone = k => (P.done[k] || 0) > (P.und[k] || 0);
  let P = merge(ls.get(PK, null), {on: ls.get('jj_mdcat', {}), seen: ls.get('jj_md_seen', {})});
  let sync = 'guest', timer = 0, pulled = 0;
  function mirror() {   // the old keys, read by the tick boxes and the test engine
    const t = {}; for (const k in P.on) if (isOn(k)) t[k] = P.on[k]; ls.set('jj_mdcat', t); ls.set('jj_md_seen', P.seen);
  }
  function keep(send) { P = merge(P, ls.get(PK, null)); P.seen = maxMap(P.seen, ls.get('jj_md_seen', {})); ls.set(PK, P); mirror(); if (send !== false) { clearTimeout(timer); timer = setTimeout(push, 1500); } }
  const S = () => J().Store;
  async function push() {
    const s = S(); if (!s || !s.user || !s.mdLoad) return;
    try { const r = await s.mdLoad(); if (r) { P = merge(P, r); ls.set(PK, P); mirror(); } await s.mdSave(P); sync = s.mode === 'firebase' ? 'ok' : 'local'; } catch (e) { sync = /permission/i.test((e && (e.code || e.message)) || '') ? 'rules' : 'off'; }
    draw();
  }
  (function hook(n) {
    const s = S(); if (!s || !s.onAuth) { if (n < 100) setTimeout(() => hook(n + 1), 100); return; }
    s.onAuth(async u => { if (!u) { sync = 'guest'; draw(); return; } pulled = Date.now(); await push(); repaint(); });
  })(0);
  const repaint = () => dispatchEvent(new Event('pageshow'));   // the tick boxes redraw themselves from jj_mdcat
  document.addEventListener('visibilitychange', () => { if (document.hidden) { if (timer) { clearTimeout(timer); timer = 0; push(); } } else if (S() && S().user && Date.now() - pulled > 6e4) { pulled = Date.now(); push().then(repaint); } });
  addEventListener('storage', e => { if (e.key === PK) { P = merge(P, ls.get(PK, null)); draw(); } });
  document.addEventListener('change', e => { const x = e.target; if (!x.dataset || !x.dataset.mk) return; tick(x.dataset.mk, x.checked); });
  function tick(k, on) { const n = Date.now(); if (on) P.on[k] = n; else P.off[k] = n; keep(); if (on) ga('mdcat_unit_done', {unit: k}); }
  keep(false);

  /* ---------- after every test: detailed analysis, and the result goes into the record ---------- */
  const ukey = u => { const m = /mcqs\/mdcat-([a-z-]+?)\/([^/]+)\.html/.exec(u || ''); return m ? m[1] + '/' + m[2] : ''; };
  let UN = null; const units = () => UN || (UN = fetch(ROOT + 'data/mdcat-units.json').then(r => r.json()).then(d => { d.by = {}; d.path = {}; d.units.forEach(u => { d.by[u[0]] = u; d.path[ukey(u[4])] = u[0]; }); return d; }));
  const LV = {1: 'Easy', 2: 'Moderate', 3: 'Difficult'}, TY = {R: 'Recall', C: 'Concept', A: 'Application'};
  const bar = p => `<span class="mini"><i style="width:${p}%"></i></span> <b>${p}%</b>`;
  const tab = (hd, rows) => `<table class="stack an"><thead><tr>${hd.map(x => `<th>${x}</th>`).join('')}</tr></thead><tbody>${rows.map(r => `<tr>${r.map((c, i) => `<td data-l="${hd[i].replace(/<[^>]+>/g, '')}">${c}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
  const accRow = (n, [r, a, q], x) => [esc(n), `${r} right of ${a} answered${q > a ? `, ${q - a} skipped` : ''}`, a ? bar(pct(r, a)) : '–', ...(x || [])];
  const grab = () => units().catch(e => { UN = null; throw e; });
  document.addEventListener('jj:testdone', ev => { if (ev.detail.meta && ev.detail.meta.md) analyse(ev.detail); });
  async function analyse(d) {
    const {qs, ans, mount, meta, r, secs, qt, omr, fresh, title} = d;
    const top = $('[data-mdw]', mount), rawLine = `Raw result: <b>${r.correct} of ${qs.length} (${pct(r.correct, qs.length)}%)</b>, where every question counts the same.`;
    if (meta.w && top) top.innerHTML = `<p class="negline">${rawLine} Weighted result: working it out…</p>`;
    let D, lost = false; try { D = await grab().catch(grab); } catch (e) { lost = true; D = {path: {}, by: {}}; }   // the raw score stays; the rest can be tried again
    const add = (o, k, i) => { if (!k) return; const x = o[k] || (o[k] = [0, 0, 0]); x[2]++; if (ans[i] >= 0) x[1]++; if (ans[i] === qs[i].a) x[0]++; };
    const ar = {}, un = {}, lv = {}, ty = {}, tm = {};
    qs.forEach((q, i) => {
      const uk = D.path[ukey(q.tu)] || '', sub = SUB.includes(q.g) ? q.g : uk ? KS[uk.split('-')[0]] : ''; add(ar, sub, i); add(un, uk, i); if (meta.mix || q.ty) add(lv, q.lv, i); add(ty, q.ty, i);
      if (sub && qt) { const t = tm[sub] || (tm[sub] = [0, 0]); if (ans[i] >= 0) { t[0] += (qt[i] || 0) / 1000; t[1]++; } }
    });
    const path = meta.path || '', k = /diagnostic/.test(path) ? 'diag' : /sample-paper/.test(path) ? 'sample' : /papers\//.test(path) ? 'paper' : /nums/.test(path) ? 'nums' : /exams\//.test(path) ? 'mock' : 'unit';
    let wt = null; if (meta.w && Object.keys(ar).length) wt = Math.round(SUB.reduce((s, x) => s + (ar[x] ? ar[x][0] / ar[x][2] * meta.w[x] : 0), 0));
    const e = {ts: r.ts, t: title.slice(0, 80), u: path, k, n: qs.length, c: r.correct, w: r.wrong, s: r.skipped, sec: secs, ar: SUB.filter(x => ar[x]).map(x => [x, ...ar[x]]), un, lv, ty, ...(wt != null ? {wt} : {}), ...(omr ? {omr} : {}), ...(fresh != null ? {f: fresh} : {})};
    const was = P.h.findIndex(x => x.ts === e.ts && x.t === e.t); if (was >= 0) P.h[was] = e; else P.h.unshift(e); P.seen = ls.get('jj_md_seen', {}); keep();
    // OMR: were the answers filled one row off?
    let slip = '';
    if (omr && qs.length >= 20) [1, -1].forEach(d => { const s = qs.reduce((n, q, i) => n + (ans[i + d] != null && ans[i + d] >= 0 && ans[i + d] === q.a ? 1 : 0), 0); if (s > r.correct + qs.length * .12) slip = `<p class="notice"><b>Check your rows.</b> Your answers fit much better one row ${d > 0 ? 'higher' : 'lower'}. You probably filled a stretch of the sheet one row off. In the hall, compare the question number with the row number every time you turn a page.</p>`; });
    const slow = qt ? qs.map((q, i) => [qt[i] / 1000, i]).filter(x => x[0] > 90).sort((a, b) => b[0] - a[0]).slice(0, 5) : [];
    const weak = Object.entries(un).filter(([, x]) => x[2] - x[0] > 0).sort((a, b) => (a[1][0] / a[1][2]) - (b[1][0] / b[1][2]) || b[1][2] - a[1][2]).slice(0, 6);
    if (meta.w && top) top.innerHTML = wt != null ? `<p class="negline">${rawLine}<br>Weighted result: <b>${wt} of 180 (${pct(wt, 180)}%)</b>, where each subject counts as much as in MDCAT. Both are right; the weighted one is closer to the real paper.</p>` : `<p class="negline">${rawLine}</p>`;
    $$('.mdan', mount).forEach(x => x.remove());
    const box = document.createElement('div'); box.className = 'mdan';
    box.innerHTML = `<h3 style="margin-top:26px">Detailed analysis</h3>${lost ? '<p class="notice" role="status">The unit-by-unit analysis could not load. Your score above is complete. <button type="button" class="btn ghost" data-mdretry>Try again</button></p>' : ''}${slip}
      ${wt != null ? `<p class="mdwt">Weighted like the real paper: <b>${wt} of 180 (${pct(wt, 180)}%)</b></p><p class="note">Your share in each subject, multiplied by the marks of that subject in MDCAT. An estimate from one question a unit.${prevDiag(e)}</p>` : ''}
      ${Object.keys(ar).length > 1 ? tab(['Subject', 'Result', 'Accuracy', 'Time for each answer'], SUB.filter(x => ar[x]).map(x => accRow(x, ar[x], [tm[x] && tm[x][1] ? mmss(tm[x][0] / tm[x][1]) : '–']))) : tm && Object.values(tm)[0] && Object.values(tm)[0][1] ? `<p>Average time for each answer: <b>${mmss(Object.values(tm)[0][0] / Object.values(tm)[0][1])}</b>. The real paper gives one minute.</p>` : ''}
      ${Object.keys(lv).length > 1 ? '<h4>By difficulty</h4>' + tab(['Level', 'Result', 'Accuracy'], [1, 2, 3].filter(x => lv[x]).map(x => accRow(LV[x], lv[x]))) : ''}
      ${Object.keys(ty).length > 1 ? '<h4>By kind of question</h4>' + tab(['Kind', 'Result', 'Accuracy'], ['R', 'C', 'A'].filter(x => ty[x]).map(x => accRow(TY[x], ty[x]))) : ''}
      ${slow.length ? `<h4>Where the time went</h4><ul>${slow.map(([t, i]) => `<li>Question ${i + 1}: ${mmss(t)}, ${ans[i] < 0 ? 'left empty' : ans[i] === qs[i].a ? 'right' : 'wrong'}</li>`).join('')}</ul><p class="note">In the hall, mark a question that takes more than 90 seconds and come back to it.</p>` : ''}
      ${weak.length && Object.keys(un).length > 1 ? `<h4>Study these units next</h4><ul>${weak.map(([x, v]) => { const u = D.by[x]; return u ? `<li><b>${esc(u[1])} ${u[2]}. ${esc(u[3])}</b> (${v[0]} of ${v[2]} right): <a href="${ROOT}${u[5]}">Notes</a> · <a href="${ROOT}${u[4]}#testmount">Test</a>${u[6] ? ` · <a href="${ROOT}${u[6]}">Past questions</a>` : ''}</li>` : ''; }).join('')}</ul>` : ''}
      ${fresh != null && k !== 'diag' ? `<p class="note">${fresh} of these ${qs.length} questions were new to you.</p>` : ''}
      <div class="btns"><a class="btn" href="${ROOT}mdcat/my-progress.html">My progress</a><a class="btn ghost" href="${ROOT}mdcat/my-plan.html">My plan</a></div>`;
    const h = $$('h3', mount).find(x => /Review answers/.test(x.textContent)); h ? h.before(box) : mount.appendChild(box);
    const rb = $('[data-mdretry]', box); if (rb) rb.onclick = () => { rb.disabled = true; rb.textContent = 'Trying…'; analyse({...d, again: 1}); };
    if (!d.again) ga('mdcat_test_result', {kind: k, questions: qs.length, answered: qs.length - r.skipped, score_pct: pct(r.correct, qs.length), new_questions: fresh || 0, omr: omr || 0});
  }
  function prevDiag(e) { const p = P.h.filter(x => x.k === 'diag' && x.ts < e.ts && x.wt != null)[0]; return p ? ` Last time (${new Date(p.ts).toLocaleDateString('en-GB', {day: 'numeric', month: 'short'})}) it was ${p.wt}.` : ''; }

  /* ---------- figures used by the dashboard and the plan ---------- */
  function stats() {   // per unit, from the last 6 tests that touched it, so old mistakes fade
    const U = {}, sub = {};
    P.h.forEach(x => { if (x.k === 'nums') return; Object.entries(x.un || {}).forEach(([k, v]) => { const y = U[k] || (U[k] = {r: 0, a: 0, n: 0, t: 0, last: null}); if (y.t < 6) { y.r += v[0]; y.a += v[1]; y.n += v[2]; y.t++; } if (x.k === 'unit' && !y.last && v[1] >= 8) y.last = pct(v[0], v[1]); });
      (x.ar || []).forEach(([s, r, a, n]) => { const y = sub[s] || (sub[s] = [0, 0, 0]); y[0] += r; y[1] += a; y[2] += n; }); });
    return {U, sub};
  }
  const acc = x => x && x.a >= 3 ? x.r / x.a : null;
  const revDue = () => { const t = iso(Date.now()), L = Object.values(ls.get('jj_rev', {})).filter(x => /mcqs\/mdcat-/.test(x.u || '')); return [L.filter(x => x.due <= t).length, L.length]; };
  const syncLine = () => ({ok: '✓ Saved in your account: open Justujuu on another phone or computer, log in, and everything is there.', local: 'Saved in this browser.', guest: `Saved in this browser only. <a href="${ROOT}login.html">Log in or register free</a> to see the same work on every device. You can also go on without an account.`,
    rules: 'Saved in this browser. The account copy is being set up; it starts by itself.', off: 'Saved in this browser. The account copy will be sent when the connection is back.'}[sync]);

  /* ---------- the plan: a queue of tasks, laid over the free hours of each day ---------- */
  const DEF = () => ({date: iso(Date.now() + 168 * DAY), days: [1, 1, 1, 1, 1, 1, 0], hrs: 2, first: 1, ts: 0});
  const M = {n: 90, r: 45, t: 25, p: 25, x: 200, d: 65, q: 40};   // minutes: notes (first time), notes again, unit test, past questions, full paper with corrections, diagnostic, revision sheet
  function tasks(D) {
    const s = P.set || DEF(), {U} = stats(), L = [], tested = k => P.h.some(x => x.u === k);
    const add = (id, m, html, done, why) => L.push({id, m, html, done: done || isDone(id), why: why || ''});
    const lk = (u, t) => `<a href="${ROOT}${u}">${t}</a>`, diag = v => P.h.some(x => x.k === 'diag' && x.t.endsWith(v));
    add('d-a', M.d, lk('mdcat/diagnostic.html', 'Diagnostic test, version A'), diag('A'));
    const rank = k => { const a = acc(U[k]); return a != null && a < .6 ? 0 : 1; }, ord = [...D.order].sort((a, b) => rank(a) - rank(b));
    ord.forEach((k, i) => {
      const u = D.by[k], nm = `${esc(u[1])} ${u[2]}: ${esc(u[3])}`, a = acc(U[k]), last = U[k] && U[k].last, weak = a != null && a < .6 ? 'You are weak here: it comes first.' : '';
      add('n-' + k, s.first ? M.n : M.r, `Read ${lk(u[5], nm)}`, isOn(k) || last >= 70, weak);
      add('t-' + k, M.t, `Test: ${lk(u[4] + '#testmount', nm)}`, last >= 70, last != null && last < 70 ? `Last result ${last}%. Reach 70% to finish it.` : '');
      if (u[6]) add('p-' + k, M.p, `Past questions: ${lk(u[6], nm)}`, tested(u[6]));
      if (i === Math.floor(ord.length / 2)) add('d-b', M.d, lk('mdcat/diagnostic.html?v=b', 'Diagnostic test, version B'), diag('B'));
    });
    D.quick.forEach(([n, u]) => add('q-' + n, M.q, `Revision sheet: ${lk(u, n)}`));
    add('d-c', M.d, lk('mdcat/diagnostic.html?v=c', 'Diagnostic test, version C'), diag('C'));
    D.papers.forEach(([id, t, u]) => add('x-' + id, M.x, `Full paper: ${lk(u, esc(t))}, then study your mistakes`, tested(u)));
    return L;
  }
  function plan(D) {
    const s = P.set || DEF(), all = tasks(D), left = all.filter(x => !x.done), today = iso(Date.now()), days = [];
    for (let i = 0, t = new Date(today + 'T12:00:00'); i < 400 && iso(t) < s.date; i++, t.setDate(t.getDate() + 1)) if (s.days[(t.getDay() + 6) % 7]) days.push(iso(t));
    const capa = days.length * s.hrs * 60, need = left.reduce((a, x) => a + x.m, 0), need0 = left.filter(x => !/^[px]-/.test(x.id)).reduce((a, x) => a + x.m, 0) + 5 * M.x;
    // too little time: leave out past questions of units first, then the later full papers
    let queue = left, cut = 0; if (need > capa) { queue = left.slice(); for (let i = queue.length - 1; i >= 0 && queue.reduce((a, x) => a + x.m, 0) > capa; i--) if (/^p-/.test(queue[i].id)) { queue.splice(i, 1); cut++; } let n = queue.filter(x => /^x-/.test(x.id)).length; for (let i = queue.length - 1; i >= 0 && n > 5 && queue.reduce((a, x) => a + x.m, 0) > capa; i--) if (/^x-/.test(queue[i].id)) { queue.splice(i, 1); cut++; n--; } }
    // full papers need a long sitting: they may run over a short day; everything else fills the day's minutes
    const by = {}; let q = queue.slice(), cap = s.hrs * 60, carry = 0;
    // the list of today is fixed when the day begins, so that a finished task stays on it, ticked
    let td = P.day && P.day.d === today && P.day.sig === sig(s) ? P.day : null;
    days.forEach((d, i) => {
      let room = cap - carry; carry = 0; by[d] = [];
      if (i === 0 && d === today && td) { by[d] = td.ids.map(id => all.find(x => x.id === id)).filter(Boolean); const ids = new Set(td.ids); q = q.filter(x => !ids.has(x.id)); return; }
      while (q.length && (room >= q[0].m * .6 || !by[d].length && room > 0)) { const x = q.shift(); by[d].push(x); room -= x.m; }
      if (room < 0) carry = Math.min(-room, cap);
    });
    if (days[0] === today && !td) { const y = P.day && P.day.d < today ? P.day : null; P.day = {d: today, ids: by[today].map(x => x.id), moved: y ? y.ids.filter(id => { const x = all.find(z => z.id === id); return x && !x.done; }).length : 0, sig: sig(s), ts: Date.now()}; ls.set(PK, P); td = P.day; }
    return {s, all, left, days, by, capa, need, need0, cut, moved: (td && td.moved) || 0, rest: q.length, today};
  }
  const sig = s => [s.date, s.days.join(''), s.hrs, s.first].join('|');
  const daysTo = d => Math.round((new Date(d + 'T00:00:00') - new Date(iso(Date.now()) + 'T00:00:00')) / DAY);
  const li = x => `<label class="mdt${x.done ? ' dn' : ''}"><input type="checkbox" data-task="${esc(x.id)}" ${x.done ? 'checked' : ''}><span>${x.html} <small>about ${x.m} min${x.why ? ' · ' + esc(x.why) : ''}</small></span></label>`;
  let edit = false; const made = () => !!(P.set && P.set.plan);
  async function drawPlan() {
    const box = $('#mdplanapp'); if (!box) return; let D; try { D = await units(); } catch (e) { box.innerHTML = '<p class="notice">Could not load the plan. Check your connection and reload.</p>'; return; }
    const s = P.set || DEF(), N = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
    const form = `<form class="panel mdset"><h2>${made() ? 'Change my plan' : 'Make my plan'}</h2>
      <label>I want to be ready by <input type="date" name="date" value="${s.date}" min="${iso(Date.now() + 7 * DAY)}" max="${iso(Date.now() + 700 * DAY)}" required></label><p class="note">PMDC has not announced the date of MDCAT 2027. Choose the date by which you want to be ready, and change it here when the notice comes.</p>
      <fieldset><legend>Days on which I study</legend>${N.map((d, i) => `<label class="dchk"><input type="checkbox" name="d${i}" ${s.days[i] ? 'checked' : ''}>${d}</label>`).join('')}</fieldset>
      <label>Hours on such a day <select name="hrs">${[1, 1.5, 2, 3, 4, 5, 6, 8].map(h => `<option ${h === s.hrs ? 'selected' : ''}>${h}</option>`).join('')}</select></label>
      <label>The syllabus is <select name="first"><option value="1" ${s.first ? 'selected' : ''}>mostly new to me</option><option value="0" ${s.first ? '' : 'selected'}>something I have studied once</option></select></label>
      <div class="btns"><button class="btn red">${made() ? 'Save' : 'Make my plan'}</button>${made() ? '<button type="button" class="btn ghost" data-pl="cancel">Cancel</button>' : ''}</div></form>`;
    if (!made() || edit) { box.innerHTML = form; return; }
    const p = plan(D), n = daysTo(s.date), done = p.all.filter(x => x.done).length, T = p.by[p.today], next = p.days.filter(d => d > p.today).slice(0, 6), [due] = revDue();
    const hneed = p.days.length ? Math.ceil(p.need / 60 / p.days.length * 2) / 2 : 0;
    box.innerHTML = `<div class="mdcnt"><div><b>${Math.max(0, n)}</b><span>day${n === 1 ? '' : 's'} left</span></div><div><b>${p.days.length}</b><span>study days left</span></div><div><b>${pct(done, p.all.length)}%</b><span>of the plan done</span></div></div>
      ${n <= 0 ? '<p class="notice">Your date has come. Choose a new date to make a new plan.</p>' : p.need > p.capa ? `<p class="notice"><b>There is more work than time.</b> At ${s.hrs} hour${s.hrs === 1 ? '' : 's'} a day the plan leaves out ${p.cut} smaller task${p.cut === 1 ? '' : 's'}${p.rest ? ', and some tasks still do not fit before your date' : ''}. For everything you need about ${hneed} hours a day, or a later date.</p>` : `<p class="note">You are on time: about ${Math.round(p.need / 60)} hours of work are left and you have ${Math.round(p.capa / 60)}.</p>`}
      <h2>Today, ${nice(p.today)}</h2>${p.moved ? `<p class="notice">${p.moved} task${p.moved === 1 ? '' : 's'} from your last study day ${p.moved === 1 ? 'was' : 'were'} not finished and moved forward. The later days have been arranged again.</p>` : ''}
      ${due ? `<p><b>First:</b> <a href="${ROOT}revision.html">${due} old mistake${due === 1 ? '' : 's'} to revise</a></p>` : ''}
      ${T ? T.length ? T.map(li).join('') + (T.every(x => x.done) ? '<p class="mdok"><b>✓ Today is done.</b> Rest, or take a task from the next day.</p>' : '') : '<p>Nothing is left for today.</p>' : `<p>Today is a free day. ${next[0] ? 'The next study day is ' + nice(next[0]) + '.' : ''}</p>`}
      <h2>The next days</h2>${next.map((d, i) => `<details class="mdw"${i ? '' : ' open'}><summary><b>${nice(d)}</b> <span class="mdwc">${p.by[d].length} task${p.by[d].length === 1 ? '' : 's'}</span></summary>${p.by[d].map(li).join('') || '<p>Free for revision.</p>'}</details>`).join('')}
      <div class="btns"><button type="button" class="btn ghost" data-pl="edit">Change date or hours</button><a class="btn ghost" href="my-progress.html">My progress</a></div>
      <p class="note">How it works: a unit test of 70% or more ticks the unit by itself. Units below 60% come first. A task you do not finish goes to your next study day. ${syncLine()}</p>`;
  }
  document.addEventListener('submit', e => {
    const f = e.target.closest('.mdset'); if (!f) return; e.preventDefault(); const v = new FormData(f), days = [0, 1, 2, 3, 4, 5, 6].map(i => v.get('d' + i) ? 1 : 0);
    if (!days.some(Boolean)) { days[0] = 1; } P.set = {...(P.set || {}), date: v.get('date'), days, hrs: +v.get('hrs'), first: +v.get('first'), plan: 1, ts: Date.now()}; P.day = null; edit = false;
    const o = ls.get(PK, {}); o.day = null; ls.set(PK, o); keep(); ga('mdcat_plan_set', {hours: P.set.hrs, days_a_week: days.reduce((a, b) => a + b, 0), days_left: daysTo(P.set.date)}); draw(); $('#mdplanapp').scrollIntoView();
  });
  document.addEventListener('click', e => { const b = e.target.closest('[data-pl]'); if (b) { edit = b.dataset.pl === 'edit'; draw(); } });
  document.addEventListener('change', e => {
    const x = e.target; if (!x.dataset || !x.dataset.task) return; const id = x.dataset.task, n = Date.now();
    if (x.checked) P.done[id] = n; else P.und[id] = n;
    if (id.startsWith('n-')) tick(id.slice(2), x.checked); else keep();
    if (x.checked) ga('mdcat_task_done', {task: id}); draw();
  });

  /* ---------- the dashboard ---------- */
  async function drawProgress() {
    const box = $('#mdprogress'); if (!box) return; let D; try { D = await units(); } catch (e) { box.innerHTML = '<p class="notice">Could not load the page data. Check your connection and reload.</p>'; return; }
    const {U, sub} = stats(), [due, bank] = revDue(), s = P.set || {}, mocks = P.h.filter(x => ['mock', 'sample', 'paper'].includes(x.k) && x.n >= 100), small = P.h.filter(x => x.k === 'unit').length, diags = P.h.filter(x => x.k === 'diag');
    const last3 = mocks.slice(0, 3), avg = last3.length ? Math.round(last3.reduce((a, x) => a + x.c / x.n * 100, 0) / last3.length) : null;
    const rows = SUB.map(x => { const us = D.units.filter(u => u[1] === x), d = us.filter(u => isOn(u[0]) || (U[u[0]] && U[u[0]].last >= 70)).length, a = sub[x]; return [esc(x), `${bar(pct(d, us.length))} <small>${d} of ${us.length} units</small>`, a && a[1] >= 3 ? `${bar(pct(a[0], a[1]))} <small>${a[0]} of ${a[1]}</small>` : '<small>No test yet</small>']; });
    const doneU = D.units.filter(u => isOn(u[0]) || (U[u[0]] && U[u[0]].last >= 70)).length;
    const weak = Object.entries(U).filter(([k, x]) => D.by[k] && acc(x) != null && acc(x) < .7).sort((a, b) => acc(a[1]) - acc(b[1])).slice(0, 8);
    const need = () => { if (!(s.target > 0 && s.m > 0 && s.f > 0)) return ''; const n = (s.target - s.m * 10 / 100 - s.f * 40 / 100) / 50; if (n > 1 + 1e-9) return `With these marks ${s.target}% cannot be reached: the highest possible is ${(s.m / 10 + s.f * .4 + 50).toFixed(2)}%.`;
      const q = Math.max(99, Math.ceil(n * 180 - 1e-6)); return `You need <b>${q} of 180</b> (${pct(q, 180)}%) in MDCAT.${avg != null ? avg >= q / 1.8 ? ` Your last full papers average ${avg}%: you are at your target.` : ` Your last full papers average ${avg}%, so ${Math.ceil(q - avg * 1.8)} more marks are needed.` : ' Take a full mock to see how far you are.'}`; };
    const g = mocks.slice(0, 12).reverse();
    box.innerHTML = `<div class="mdcnt"><div><b>${pct(doneU, D.units.length)}%</b><span>syllabus done</span></div><div><b>${avg == null ? '–' : avg + '%'}</b><span>last ${last3.length > 1 ? last3.length + ' ' : ''}full paper${last3.length === 1 ? '' : 's'}</span></div><div><b>${due}</b><span>mistake${due === 1 ? '' : 's'} due today</span></div>${s.plan ? `<div><b>${Math.max(0, daysTo(s.date))}</b><span>days to your date</span></div>` : ''}</div>
      ${P.h.length || doneU ? '' : '<p class="notice">Nothing here yet. Start with the <a href="diagnostic.html">diagnostic test</a>: it fills this page in one hour.</p>'}
      <h2>Syllabus and accuracy</h2>${tab(['Subject', 'Units done', 'Accuracy'], rows)}<p class="note">A unit counts as done when you tick it or score 70% in its test. Accuracy counts the questions you answered in tests; skipped ones are not counted.</p>
      <h2>Weak units</h2>${weak.length ? tab(['Unit', 'Accuracy', 'Study'], weak.map(([k, x]) => { const u = D.by[k]; return [`${esc(u[1])} ${u[2]}. ${esc(u[3])}`, `${bar(Math.round(acc(x) * 100))} <small>${x.r} of ${x.a}</small>`, `<a href="${ROOT}${u[5]}">Notes</a> · <a href="${ROOT}${u[4]}#testmount">Test</a>${u[6] ? ` · <a href="${ROOT}${u[6]}">Past questions</a>` : ''}`]; })) : '<p>No weak unit found yet. A unit is judged after three answered questions, and listed when you are below 70%.</p>'}
      <h2>Full papers and mocks</h2>${g.length ? `<div class="spark mdspark" role="img" aria-label="Your full papers, oldest first: ${g.map(x => pct(x.c, x.n) + '%').join(', ')}">${g.map(x => `<i style="height:${Math.max(4, pct(x.c, x.n))}%" title="${esc(x.t)}: ${pct(x.c, x.n)}%"><em>${pct(x.c, x.n)}</em></i>`).join('')}</div>` + tab(['Paper', 'Date', 'Marks', 'Time'], mocks.slice(0, 15).map(x => [esc(x.t), new Date(x.ts).toLocaleDateString('en-GB', {day: 'numeric', month: 'short', year: '2-digit'}), `<b>${x.c}/${x.n}</b> (${pct(x.c, x.n)}%)`, mmss(x.sec)])) : '<p>No full paper yet. <a href="../exams/mdcat-mock-test.html">Take a mock test</a> when half the units are done.</p>'}
      ${diags.length ? '<h3>Diagnostic tests</h3>' + tab(['Version', 'Date', 'Weighted result'], diags.slice(0, 6).map(x => [esc(x.t.replace('MDCAT ', '')), new Date(x.ts).toLocaleDateString('en-GB', {day: 'numeric', month: 'short', year: '2-digit'}), `<b>${x.wt}/180</b> (${pct(x.wt, 180)}%)`])) : ''}
      <p class="note">${small} unit test${small === 1 ? '' : 's'} taken.</p>
      <h2>My target</h2><form class="mdtgt aggr"><label>Matric % <input type="number" name="m" min="0" max="100" step="any" value="${s.m || ''}"></label><label>FSc % <input type="number" name="f" min="0" max="100" step="any" value="${s.f || ''}"></label><label>Aggregate I want % <input type="number" name="target" min="0" max="100" step="any" value="${s.target || ''}"></label></form><p class="mdneed" role="status">${need()}</p>
      <h2>Revision</h2><p>${bank ? `<b>${due}</b> of your ${bank} MDCAT mistake${bank === 1 ? '' : 's'} ${due === 1 ? 'is' : 'are'} due today. <a href="${ROOT}revision.html">Revise now</a>` : 'No mistakes are waiting. Wrong answers come here by themselves and return after 1, 3, 7 and 14 days.'}</p>
      <p class="note">${syncLine()}</p>`;
    const f = $('.mdtgt', box); f.addEventListener('submit', e => e.preventDefault());
    f.addEventListener('change', () => { const v = new FormData(f); P.set = {...(P.set || DEF()), m: +v.get('m') || 0, f: +v.get('f') || 0, target: +v.get('target') || 0, ts: Date.now()}; keep(); Object.assign(s, P.set); $('.mdneed', box).innerHTML = need(); });
  }

  /* ---------- admission tracker: days left, reminders in this browser, calendar file ---------- */
  const end = d => new Date(d.length > 10 ? d + ':00+05:00' : d + 'T23:59:59+05:00').getTime();
  function left(d) { const t = end(d) - Date.now(), n = Math.round((new Date(d.slice(0, 10) + 'T00:00:00') - new Date(iso(Date.now()) + 'T00:00:00')) / DAY); return t < 0 ? '' : n <= 0 ? 'today' : n === 1 ? 'tomorrow' : n + ' days left'; }
  function drawAdm() {
    const L = $$('[data-adm]'); if (!L.length) return; let n = 0;
    L.forEach(x => { const t = left(x.dataset.adm); x.hidden = !t; if (!t) return; n++; $('.adl', x).textContent = t; x.classList.toggle('soon', /today|tomorrow|^[1-5] /.test(t) && x.dataset.kind === 'apply');
      const b = $('[data-rem]', x), on = !!P.rem[x.dataset.id] && P.rem[x.dataset.id] > (P.und['r-' + x.dataset.id] || 0); b.textContent = on ? '✓ Reminder on' : 'Remind me'; b.setAttribute('aria-pressed', on); });
    $('#admnone').hidden = n > 0;
  }
  document.addEventListener('click', e => {
    const s = e.target.closest('[data-adsite]'); if (s) ga('mdcat_admission_site', {region: s.dataset.adsite});
    const x = e.target.closest('[data-adm]'); if (!x) return; const id = x.dataset.id, tx = $('.adt', x).firstChild.textContent + ' ' + [...$('.adt', x).childNodes].slice(1).filter(n => n.nodeName !== 'SMALL').map(n => n.textContent).join('').trim();
    if (e.target.closest('[data-rem]')) { const on = P.rem[id] > (P.und['r-' + id] || 0); if (on) P.und['r-' + id] = Date.now(); else P.rem[id] = Date.now(); keep(); drawAdm(); ga('mdcat_reminder', {on: on ? 0 : 1}); }
    if (e.target.closest('[data-ics]')) {
      const d = x.dataset.adm, day = d.slice(0, 10).replace(/-/g, ''), nx = iso(new Date(d.slice(0, 10) + 'T12:00:00').getTime() + DAY).replace(/-/g, '');
      const t = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Justujuu//MDCAT admissions//EN', 'BEGIN:VEVENT', 'UID:' + id + '@justujuu.org', 'DTSTAMP:' + new Date().toISOString().replace(/[-:]|\.\d+/g, ''), 'DTSTART;VALUE=DATE:' + day, 'DTEND;VALUE=DATE:' + nx, 'SUMMARY:' + tx.replace(/([,;\\])/g, '\\$1'), 'DESCRIPTION:Confirm on the official portal. https://justujuu.org/mdcat/admissions', 'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:Tomorrow', 'TRIGGER:-P1D', 'END:VALARM', 'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:In three days', 'TRIGGER:-P3D', 'END:VALARM', 'END:VEVENT', 'END:VCALENDAR'].join('\r\n');
      const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([t], {type: 'text/calendar'})); a.download = 'mdcat-' + id + '.ics'; a.click(); ga('mdcat_calendar', {id});
    }
  });
  async function bell() {   // a bar on every MDCAT page from three days before a date with a reminder
    const on = Object.keys(P.rem).filter(k => P.rem[k] > (P.und['r-' + k] || 0)); if (!on.length || $('.mdbell') || $('[data-adm]')) return; let D; try { D = await units(); } catch (e) { return; }
    const L = (D.adm || []).filter(x => on.includes(x[2]) && left(x[0]) && end(x[0]) - Date.now() < 4 * DAY); if (!L.length || ls.get('jj_mdbell', '') === iso(Date.now())) return;
    const b = document.createElement('div'); b.className = 'revbar mdbell'; b.innerHTML = `<div class="wrap"><span>🏛 ${L.map(x => `<b>${esc(x[1])}</b> (${left(x[0])})`).join(' · ')} <a href="${ROOT}mdcat/admissions.html">Open the tracker</a></span><button type="button" aria-label="Hide until tomorrow">✕</button></div>`;
    $('button', b).onclick = () => { ls.set('jj_mdbell', iso(Date.now())); b.remove(); }; const m = $('main'); m && m.prepend(b);
  }
  /* the hub: one line on what to do today */
  async function hub() {
    const n = $('#mdtoday'); if (!n || !made()) return; let D; try { D = await units(); } catch (e) { return; } const p = plan(D), T = (p.by[p.today] || []).filter(x => !x.done);
    n.hidden = false; n.innerHTML = `<p><b>Today:</b> ${T.length ? T[0].html + (T.length > 1 ? ` and ${T.length - 1} more` : '') : p.by[p.today] ? 'all done. Well done.' : 'a free day.'} <a href="mdcat/my-plan.html">My plan</a> · ${Math.max(0, daysTo(P.set.date))} days left</p>`;
  }
  const agg = $('#agg'); if (agg) agg.addEventListener('change', () => { const g = i => parseFloat($('#' + i).value), m = g('m1') / g('m2') * 100, f = g('f1') / g('f2') * 100, t = g('w1'); if (m > 0 && m <= 100 && f > 0 && f <= 100 && t > 0) { P.set = {...(P.set || DEF()), m: Math.round(m * 100) / 100, f: Math.round(f * 100) / 100, target: t, ts: Date.now()}; keep(); } });
  let dq = 0; function draw() { cancelAnimationFrame(dq); dq = requestAnimationFrame(() => { drawPlan(); drawProgress(); drawAdm(); hub(); bell(); }); }
  draw(); setInterval(drawAdm, 6e4);
  window.__md = {get P() { return P; }, merge, plan: async () => plan(await units()), stats};
})();
