/* Justujuu, My Career Profile (owner, 1 Jan 2027): profile form, basic skills test, report and plan, matching jobs, job emails.
   Record jj_career in this browser: {uid, ts, p: profile, pts, t: {subject: {n tests taken, last, first, hist}}, run: unfinished subject}.
   Signed in: the same record in Firestore users/{uid}/career/profile (Store.careerLoad / careerSave), merged, never simply overwritten.
   Job emails: jobalerts/{uid} = {email, name, m: matching facts as text, at}, made only when the student asks (team can read it). */
(async () => {
const M = document.getElementById('careermount'); if (!M || !window.JJ) return;
const {Store, LS, esc, goLogin, ROOT, ga, friendly, previewNote, fmtDate} = window.JJ, CM = window.CareerMatch;
const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)];
let D, Q = null;
try { D = await (await fetch(ROOT + 'data/career-jobs.json')).json(); } catch (e) { M.innerHTML = '<p class="notice">Could not load. Please check your connection and reload the page.</p>'; return; }
const KEY = 'jj_career', blank = () => ({uid: '', ts: 0, p: null, pts: 0, t: {}, run: null});
let R = Object.assign(blank(), LS.get(KEY, {})), user = null, tab = '', alertOn = null, syncMsg = '', draft = null;
const SUB = Object.fromEntries(D.subj.map(s => [s.k, s]));
const minority = () => !!(R.p && (R.p.q || []).includes('minority'));
const subs = () => D.subj.filter(s => s.k !== (minority() ? 'is' : 'et'));
const done = () => subs().filter(s => R.t[s.k] && R.t[s.k].last);
const rate = c => c >= 7 ? ['Strong', 'st'] : c >= 5 ? ['Average', 'av'] : ['Weak', 'wk'];
const opt = (v, l, cur) => `<option value="${esc(v)}"${String(cur == null ? '' : cur) === String(v) ? ' selected' : ''}>${esc(l)}</option>`;

/* ---------- saving ---------- */
function merge(a, b) {   // a, b: two copies of one student's record
  const o = Object.assign(blank(), a);
  if ((b.pts || 0) > (o.pts || 0)) { o.p = b.p; o.pts = b.pts; }
  for (const k in b.t || {}) { const x = o.t[k], y = b.t[k]; if (!x || (y.last.ts || 0) > (x.last.ts || 0)) o.t[k] = y; }
  if (b.run && (!o.run || (b.run.ts || 0) > (o.run.ts || 0))) o.run = b.run;
  if (o.run && o.t[o.run.k] && o.t[o.run.k].last.ts >= o.run.ts) o.run = null;
  o.ts = Math.max(a.ts || 0, b.ts || 0); return o;
}
const keep = () => LS.set(KEY, R);
async function save(cloud = true) {
  R.ts = Date.now(); if (user) R.uid = user.uid; keep();
  if (!user || !cloud) return;
  try { await Store.careerSave(R); syncMsg = ''; } catch (e) { syncMsg = 'Saved on this device. It could not be saved to your account just now; we will try again the next time you open this page.'; console.warn('career', e); }
}
/* A phone may be shared: a record that belongs to another account is never shown or merged. */
async function onUser(u) {
  user = u; alertOn = null;
  if (u) {
    if (R.uid && R.uid !== u.uid) R = blank();
    try { const c = await Store.careerLoad(); const had = R.ts; if (c) R = merge(R, c); R.uid = u.uid; keep(); if (had) await save(); } catch (e) { R.uid = u.uid; keep(); syncMsg = 'Your account copy could not be read just now. What you see is saved on this device.'; }
    try { const fb = window.JJ.fb; if (fb) alertOn = (await fb.fs.getDoc(fb.fs.doc(fb.db, 'jobalerts', u.uid))).exists(); } catch (e) { alertOn = null; }
    if (LS.get('jj_career_mail', 0)) { LS.set('jj_career_mail', 0); if (CM.ready(R.p) && !alertOn) { await setAlert(true); tab = 'jobs'; } }
  }
  draw();
}
const facts = p => ({dob: p.dob, sex: p.sex, prov: p.prov, dist: p.dist, q: p.q || [], edu: (p.edu || []).map(x => ({l: x.l, f: x.f, d: x.d})), exp: p.exp || 0, reg: p.reg || [], lic: p.lic || '', ty: p.ty || 0, sh: p.sh || 0, ht: p.ht || 0, minb: p.minb == null ? -1 : p.minb});
let alertMsg = '';
async function setAlert(on) {
  const fb = window.JJ.fb; alertMsg = '';
  if (!fb || !user) { alertMsg = 'Emails need a connection to your Justujuu account. Please reload the page.'; return; }
  const ref = fb.fs.doc(fb.db, 'jobalerts', user.uid);
  try {
    if (on) { await fb.fs.setDoc(ref, {email: user.email || '', name: String(R.p.name || user.name || '').slice(0, 60), m: JSON.stringify(facts(R.p)), at: fb.fs.serverTimestamp()}); ga('job_email_on'); }
    else await fb.fs.deleteDoc(ref);
    alertOn = on;
  } catch (e) { alertMsg = /permission/i.test(e.code || e.message || '') ? 'Job emails are being set up. Please try again later.' : 'Could not save just now. Please check your connection and try again.'; }
}

/* ---------- frame ---------- */
const TABS = [['profile', '1', 'My details'], ['test', '2', 'Skills test'], ['report', '3', 'My report'], ['jobs', '4', 'My jobs']];
function go(t) { tab = t; if (location.hash.slice(1) !== t) history.replaceState(null, '', '#' + t); draw(); const y = top(); if (scrollY > y) scrollTo(0, y); }
const top = () => { const h = document.querySelector('header'); return $('#cpband').getBoundingClientRect().top + scrollY - (h && /sticky|fixed/.test(getComputedStyle(h).position) ? h.offsetHeight : 0); };
function draw() {
  const need = !user && R.uid;   // somebody's account record on this device, but nobody is logged in
  if (need) {
    M.innerHTML = `<div class="cpcard"><h2>Log in to see your profile</h2><p>A career profile on this device belongs to a Justujuu account. Log in to open it.</p><div class="btns"><button class="btn red" type="button" data-login>Log in</button><button class="btn ghost" type="button" data-fresh>I am a different student: start new</button></div></div>`;
    $('[data-login]', M).onclick = goLogin; $('[data-fresh]', M).onclick = () => { R = blank(); keep(); tab = 'profile'; draw(); }; return;
  }
  if (!tab) tab = location.hash === '#email' ? 'jobs' : TABS.some(x => '#' + x[0] === location.hash) ? location.hash.slice(1) : !CM.ready(R.p) ? 'profile' : done().length < subs().length ? 'test' : 'jobs';
  const ok = {profile: CM.ready(R.p), test: done().length === subs().length, report: done().length > 0, jobs: CM.ready(R.p)};
  M.innerHTML = `${previewNote()}<nav class="cptabs" aria-label="Steps">${TABS.map(([k, n, l]) => `<button type="button" data-tab="${k}"${k === tab ? ' aria-current="step"' : ''}><i>${ok[k] && k !== 'jobs' && k !== 'report' ? '✓' : n}</i>${l}</button>`).join('')}</nav>
    ${syncMsg ? `<p class="notice">${esc(syncMsg)}</p>` : ''}<div id="cpview"></div>`;
  $$('[data-tab]', M).forEach(b => b.onclick = () => go(b.dataset.tab));
  ({profile: vProfile, test: vTest, report: vReport, jobs: vJobs})[tab]($('#cpview'));
}

/* ---------- 1. details ---------- */
const LEVELS = [[5, 'Primary'], [8, 'Middle'], [10, 'Matric / O level'], [12, 'Intermediate / A level / three-year diploma'], [14, 'Bachelor’s, two years (BA, BSc, BCom, ADP)'], [16, 'BS, four-year degree, LLB, MBBS or master’s (16 years)'], [18, 'MS / MPhil / LLM (18 years)'], [20, 'PhD']];
const DIVS = [[1, 'First division (60% or more)'], [2, 'Second division (45 to 59%)'], [3, 'Third division or a bare pass'], [0, 'Not sure']];
const groups = [...new Set(D.fgroups.map(x => x[2]))];
const fieldSel = (cur, lv) => `<select data-e="f" aria-label="Subject"><option value="">Choose the subject</option>${groups.filter(g => lv <= 10 ? g === 'Matric' || g === 'Other' : lv === 12 ? g === 'Intermediate' || g === 'Health' || g === 'Other' : g !== 'Matric' && g !== 'Intermediate').map(g => `<optgroup label="${esc(g)}">${D.fgroups.filter(x => x[2] === g).map(x => opt(x[0], x[1], cur)).join('')}</optgroup>`).join('')}</select>`;
const eduRow = x => `<div class="cprow" data-edu><label>Level<select data-e="l"><option value="">Choose</option>${LEVELS.map(([v, l]) => opt(v, l, x.l)).join('')}</select></label><label>Subject${fieldSel(x.f, x.l || 16)}</label>
  <label>Result<select data-e="d"><option value="">Choose</option>${DIVS.map(([v, l]) => opt(v, l, x.d)).join('')}</select></label><label>Year passed<input data-e="y" inputmode="numeric" maxlength="4" value="${esc(x.y || '')}" placeholder="2022"></label><button type="button" class="cpx" data-del aria-label="Remove this qualification">✕</button></div>`;
const expRow = x => `<div class="cprow cpexp" data-exp><label>Post or work<input data-e="w" maxlength="80" value="${esc(x.w || '')}" placeholder="Accounts assistant"></label><label>Years<input data-e="n" type="number" min="0" max="45" step="0.5" value="${esc(x.n == null ? '' : x.n)}"></label><label>Sector<select data-e="s">${[['p', 'Private'], ['g', 'Government'], ['o', 'Other']].map(([v, l]) => opt(v, l, x.s)).join('')}</select></label><button type="button" class="cpx" data-del aria-label="Remove this experience">✕</button></div>`;
function vProfile(V) {
  const p = draft || R.p || {name: user ? user.name : '', edu: [], jobs: [], reg: [], q: []}, has = (k, v) => (p[k] || []).includes(v) ? ' checked' : '';
  const ft = p.ht ? Math.floor(p.ht / 12) : '', inch = p.ht ? p.ht % 12 : '';
  V.innerHTML = `<form id="cpf" novalidate><p class="note">About three minutes. Fields marked <b class="rq">*</b> decide which jobs fit you. We do not ask for your CNIC, phone number or address, so please do not write them anywhere.</p>
  <fieldset><legend>About you</legend><div class="cpgrid">
    <label>Name<input name="name" maxlength="60" autocomplete="name" value="${esc(p.name || '')}"></label>
    <label>Date of birth <b class="rq">*</b><input name="dob" type="date" min="1950-01-01" max="2013-12-31" value="${esc(p.dob || '')}"></label>
    <label>Gender <b class="rq">*</b><select name="sex"><option value="">Choose</option>${opt('m', 'Male', p.sex)}${opt('f', 'Female', p.sex)}${opt('x', 'Other', p.sex)}</select></label>
    <label>Province of domicile <b class="rq">*</b><select name="prov"><option value="">Choose</option>${Object.keys(D.districts).map(x => opt(x, x, p.prov)).join('')}</select></label>
    <label>District of domicile <b class="rq">*</b><select name="dist"></select></label></div></fieldset>
  <fieldset><legend>Education <b class="rq">*</b></legend><p class="note">Add every certificate and degree you have completed, starting with matric. Some jobs ask for a second division in a certain one.</p><div id="edus">${(p.edu.length ? p.edu : [{l: 10}]).map(eduRow).join('')}</div><button type="button" class="btn ghost" data-add="edu">＋ Add another qualification</button></fieldset>
  <fieldset><legend>Experience</legend><p class="note">Leave this empty if you have not worked yet.</p><div id="exps">${(p.jobs || []).map(expRow).join('')}</div><button type="button" class="btn ghost" data-add="exp">＋ Add experience</button></fieldset>
  <fieldset><legend>Registration and skills</legend><p class="note">Tick what you already have.</p><div class="cpchk">${Object.entries(D.cfg.regs).map(([k, l]) => `<label><input type="checkbox" name="reg" value="${k}"${has('reg', k)}> ${esc(l)}</label>`).join('')}<label><input type="checkbox" name="lic" value="ltv"${p.lic ? ' checked' : ''}> LTV driving licence</label></div>
    <div class="cpgrid"><label>English typing, words a minute<input name="ty" type="number" min="0" max="150" value="${esc(p.ty || '')}" placeholder="0"></label><label>Shorthand, words a minute<input name="sh" type="number" min="0" max="200" value="${esc(p.sh || '')}" placeholder="0"></label></div>
    <p class="note">Not sure of your speed? Take the <a href="${ROOT}typing-test.html" target="_blank">typing speed test</a>.</p></fieldset>
  <fieldset><legend>Quota and physical standard (optional)</legend><p class="note">Some seats are reserved, and police and field posts have a height standard. Fill this in only if you want such jobs matched.</p>
    <div class="cpchk"><label><input type="checkbox" name="q" value="minority"${has('q', 'minority')}> I am a non-Muslim Pakistani (minority quota; the test then has Ethics in place of Islamic Studies)</label><label><input type="checkbox" name="q" value="disabled"${has('q', 'disabled')}> I have a disability certificate (disability quota)</label></div>
    <div class="cpgrid"><label>Height, feet<input name="ft" type="number" min="4" max="7" value="${ft}"></label><label>Inches<input name="inch" type="number" min="0" max="11" value="${inch}"></label></div></fieldset>
  <fieldset><legend>What you want</legend><div class="cpgrid"><label>Show me posts of<select name="minb">${D.grades.map(([v, l]) => opt(v, l, p.minb == null ? -1 : p.minb)).join('')}</select></label><label>Hours I can study in a week<input name="hrs" type="number" min="2" max="80" value="${esc(p.hrs || 14)}"></label></div></fieldset>
  <p class="cperr" role="alert" hidden></p><div class="btns"><button class="btn red" type="submit">Save my details</button></div></form>`;
  const f = $('#cpf');
  const dist = keepIt => { const L = D.districts[f.prov.value] || []; f.dist.innerHTML = `<option value="">${L.length ? 'Choose' : 'Choose the province first'}</option>` + L.map(x => opt(x, x, keepIt ? p.dist : '')).join(''); if (L.length === 1) f.dist.value = L[0]; };
  dist(true); f.prov.onchange = () => dist(false);
  f.addEventListener('change', e => { if (e.target.dataset.e === 'l') { const row = e.target.closest('[data-edu]'), s = $('[data-e=f]', row), v = s.value; s.outerHTML = fieldSel(v, +e.target.value || 16); } });
  f.addEventListener('click', e => {
    const a = e.target.closest('[data-add]'), d = e.target.closest('[data-del]');
    if (a) { const box = $(a.dataset.add === 'edu' ? '#edus' : '#exps'); if (box.children.length >= 8) return; box.insertAdjacentHTML('beforeend', a.dataset.add === 'edu' ? eduRow({}) : expRow({s: 'p'})); $('select,input', box.lastElementChild).focus(); }
    if (d) d.parentNode.remove();
  });
  const read = () => {
    const n = (x, lo, hi) => { const v = parseFloat(x); return isFinite(v) ? Math.min(hi, Math.max(lo, v)) : 0; }, val = (r, k) => $(`[data-e=${k}]`, r).value.trim(), ck = k => $$(`[name=${k}]:checked`, f).map(x => x.value);
    const jobs = $$('[data-exp]', f).map(r => ({w: val(r, 'w').slice(0, 80), n: n(val(r, 'n'), 0, 45), s: val(r, 's')})).filter(x => x.w || x.n);
    return {name: f.name.value.trim().slice(0, 60), dob: f.dob.value, sex: f.sex.value, prov: f.prov.value, dist: f.dist.value,
      edu: $$('[data-edu]', f).map(r => ({l: +val(r, 'l') || 0, f: val(r, 'f'), d: val(r, 'd') === '' ? -1 : +val(r, 'd'), y: val(r, 'y').replace(/\D/g, '').slice(0, 4)})).filter(x => x.l || x.f),
      jobs, exp: Math.min(50, jobs.reduce((s, x) => s + x.n, 0)), reg: ck('reg'), lic: f.lic.checked ? 'ltv' : '', ty: n(f.ty.value, 0, 150), sh: n(f.sh.value, 0, 200), q: ck('q'),
      ht: f.ft.value ? n(f.ft.value, 4, 7) * 12 + n(f.inch.value, 0, 11) : 0, minb: +f.minb.value, hrs: n(f.hrs.value, 2, 80) || 14};
  };
  f.addEventListener('input', () => { draft = read(); });
  f.onsubmit = async e => {
    e.preventDefault(); const q = read(), er = [], age = q.dob ? CM.ageOn(q.dob, new Date().toISOString()).y : 0;
    if (!q.dob) er.push('your date of birth'); else if (age < 14 || age > 75) er.push('a correct date of birth');
    if (!q.sex) er.push('your gender'); if (!q.prov) er.push('your province'); if (!q.dist) er.push('your district');
    if (!q.edu.length) er.push('at least one qualification'); else if (q.edu.some(x => !x.l || !x.f || x.d < 0)) er.push('the level, subject and result of every qualification');
    const b = $('.cperr', f); b.hidden = !er.length; if (er.length) { b.textContent = 'Please give ' + er.join(', ') + '.'; b.scrollIntoView({block: 'center'}); return; }
    const first = !R.p; R.p = q; R.pts = Date.now(); draft = null; $('[type=submit]', f).disabled = true;
    await save(); if (alertOn) await setAlert(true);   // the emails use the new details from now on
    ga('career_profile_saved', {first: first ? 1 : 0}); go(done().length < subs().length ? 'test' : 'jobs');
  };
}

/* ---------- 2. skills test ---------- */
async function questions() { if (!Q) Q = await (await fetch(ROOT + 'data/career-test.json')).json(); return Q; }
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const LAST = /^(none|all|both|neither) of/i;
function vTest(V) {
  if (R.run) return vRun(V);
  const S = subs(), d = done(), nx = S.find(s => !R.t[s.k]);
  V.innerHTML = `<h2>Basic skills test</h2><p>${d.length === S.length ? 'You have finished all nine subjects. To measure your progress, test yourself again after about four weeks: the questions will be different.' : `Nine subjects, ten questions each. Aim at nine minutes a subject, as in a PPSC paper. <b>${d.length} of ${S.length} done.</b>`}</p>
    <div class="cpbar" role="img" aria-label="${d.length} of ${S.length} subjects done"><i style="width:${Math.round(d.length / S.length * 100)}%"></i></div>
    ${nx ? `<div class="btns"><button class="btn red" type="button" data-go="${nx.k}">${d.length ? 'Next subject: ' : 'Start with '}${esc(nx.n)}</button>${d.length ? '<button class="btn ghost" type="button" data-rep>See my report so far</button>' : ''}</div>` : '<div class="btns"><button class="btn red" type="button" data-rep>See my report</button></div>'}
    <div class="cpsubs">${S.map(s => { const t = R.t[s.k], r = t && rate(t.last.c); return `<div class="cpsub"><b>${esc(s.n)}</b><span>${esc(s.d)}</span>${t ? `<em class="cpr ${r[1]}">${t.last.c}/${t.last.q.length} · ${r[0]}</em>` : '<em class="cpr">Not done yet</em>'}<button class="btn ghost" type="button" data-go="${s.k}">${t ? 'Test again' : 'Start'}</button></div>`; }).join('')}</div>`;
  $$('[data-go]', V).forEach(b => b.onclick = () => start(b.dataset.go)); const r = $('[data-rep]', V); if (r) r.onclick = () => go('report');
}
async function start(k) {
  let q; try { q = await questions(); } catch (e) { $('#cpview').insertAdjacentHTML('afterbegin', '<p class="notice">The questions could not be loaded. Please check your connection and try again.</p>'); return; }
  const v = ((R.t[k] && R.t[k].n) || 0) % q.s[k].length, ids = shuffle(q.s[k][v].map((_, i) => i));
  R.run = {k, v, ids, ord: ids.map(i => { const o = q.s[k][v][i][1], fix = o.map((x, j) => j).filter(j => LAST.test(o[j])); return [...shuffle(o.map((x, j) => j).filter(j => !fix.includes(j))), ...fix]; }), a: ids.map(() => null), i: 0, secs: 0, ts: Date.now()};
  await save(false); ga('test_start', {test_type: 'career', test_name: SUB[k].n, questions: ids.length}); go('test');
}
let clock = null;
async function vRun(V) {
  let q; try { q = await questions(); } catch (e) { V.innerHTML = '<p class="notice">The questions could not be loaded. Please check your connection and reload.</p>'; return; }
  const r = R.run, B = q.s[r.k] && q.s[r.k][r.v]; if (!B || r.ids.some(i => !B[i])) { R.run = null; keep(); return vTest(V); }
  const n = r.ids.length, item = B[r.ids[r.i]], left = r.a.filter(x => x == null).length;
  V.innerHTML = `<div class="cprun"><p class="cptop"><b>${esc(SUB[r.k].n)}</b><span>Question ${r.i + 1} of ${n}</span><span data-clock></span></p><div class="cpbar"><i style="width:${Math.round((n - left) / n * 100)}%"></i></div>
    <p class="cpq" dir="auto" id="cpq" tabindex="-1">${esc(item[0])}</p><div class="cpo" role="radiogroup" aria-labelledby="cpq">${r.ord[r.i].map((o, j) => `<button type="button" role="radio" aria-checked="${r.a[r.i] === o}" data-o="${o}" dir="auto"><i>${'ABCDE'[j]}</i>${esc(item[1][o])}</button>`).join('')}</div>
    <div class="btns cpnav"><button class="btn ghost" type="button" data-b${r.i ? '' : ' disabled'}>‹ Back</button>${r.i < n - 1 ? `<button class="btn" type="button" data-n>${r.a[r.i] == null ? 'Skip' : 'Next'} ›</button>` : ''}${left === 0 || r.i === n - 1 ? '<button class="btn red" type="button" data-f>Finish this subject</button>' : ''}</div>
    <p class="note" data-m></p><p><button type="button" class="cplink" data-stop>Stop and continue later</button></p></div>`;
  const tick = () => { const c = $('[data-clock]', V); if (!c || !R.run) { clearInterval(clock); return; } if (!document.hidden) R.run.secs++; c.textContent = '⏱ ' + Math.floor(R.run.secs / 60) + ':' + String(R.run.secs % 60).padStart(2, '0'); };
  clearInterval(clock); R.run.secs--; tick(); clock = setInterval(tick, 1000);
  const mv = d => { r.i = Math.max(0, Math.min(n - 1, r.i + d)); keep(); vRun(V).then(() => { const e = $('#cpq'); if (e) e.focus({preventScroll: true}); }); };
  $$('[data-o]', V).forEach(b => b.onclick = () => { r.a[r.i] = +b.dataset.o; keep(); if (r.i < n - 1) { $$('[data-o]', V).forEach(x => x.setAttribute('aria-checked', x === b)); const at = r.i; setTimeout(() => { if (R.run === r && r.i === at && b.isConnected) mv(1); }, 220); } else vRun(V); });
  $('[data-b]', V).onclick = () => mv(-1); const nx = $('[data-n]', V); if (nx) nx.onclick = () => mv(1);
  $('[data-stop]', V).onclick = async () => { clearInterval(clock); await save(); V.innerHTML = `<div class="cpcard"><h2>Saved</h2><p>Your answers in ${esc(SUB[r.k].n)} are kept. Open this page again to go on from here.</p><div class="btns"><button class="btn red" type="button" data-c>Continue now</button><button class="btn ghost" type="button" data-d>Leave this subject and choose another</button></div></div>`; $('[data-c]', V).onclick = () => vRun(V); $('[data-d]', V).onclick = () => { R.run = null; save(); draw(); }; };
  const fin = $('[data-f]', V); if (fin) fin.onclick = () => {
    const l = r.a.filter(x => x == null).length;
    if (l && !fin.dataset.ok) { fin.dataset.ok = 1; $('[data-m]', V).innerHTML = `<b>${l} question${l > 1 ? 's' : ''} not answered.</b> Press “Finish this subject” again to finish, or Back to answer.`; return; }
    finish(V, B);
  };
}
async function finish(V, B) {
  clearInterval(clock); const r = R.run, k = r.k, qs = r.ids.map((i, j) => [i, r.a[j]]), c = qs.filter(([i, a]) => a === B[i][2]).length, sk = qs.filter(x => x[1] == null).length, old = R.t[k];
  const last = {c, sk, q: qs, v: r.v, secs: r.secs, ts: Date.now()};
  R.t[k] = {n: ((old && old.n) || 0) + 1, first: old ? old.first : {c, ts: last.ts}, last, hist: [...((old && old.hist) || []), {c, ts: last.ts}].slice(-12)};
  R.run = null; const sv = save(); ga('test_complete', {test_type: 'career', test_name: SUB[k].n, questions: qs.length, answered: qs.length - sk, score_pct: Math.round(c / qs.length * 100)});
  const [lab, cl] = rate(c), nx = subs().find(s => !R.t[s.k]);
  V.innerHTML = `<div class="cpcard"><h2 tabindex="-1" id="cpres">${esc(SUB[k].n)}: ${c} of ${qs.length} right <em class="cpr ${cl}">${lab}</em></h2>${old ? `<p>Last time: ${old.last.c} of ${old.last.q.length}.</p>` : ''}
    <div class="btns">${nx ? `<button class="btn red" type="button" data-x>Next subject: ${esc(nx.n)}</button><button class="btn ghost" type="button" data-rep>My report so far</button>` : '<button class="btn red" type="button" data-rep>See my full report</button>'}</div></div><h3>Your answers</h3>${review(k, R.t[k].last)}`;
  $('#cpres').focus({preventScroll: true}); scrollTo(0, top());
  const x = $('[data-x]', V); if (x) x.onclick = () => start(nx.k); $('[data-rep]', V).onclick = () => go('report'); await sv;
}
function review(k, L) {
  const B = Q.s[k][L.v]; return `<ol class="cprev">${L.q.map(([i, a]) => { const q = B[i]; if (!q) return ''; const ok = a === q[2]; return `<li class="${ok ? 'ok' : 'no'}"><p dir="auto"><b>${esc(q[0])}</b></p><p dir="auto">${ok ? '✓ ' : `<span class="cpyou">${a == null ? 'Not answered' : 'You: ' + esc(q[1][a])}</span><br>Right answer: `}${esc(q[1][q[2]])}</p>${q[3] ? `<p class="note" dir="auto">${esc(q[3])}</p>` : ''}</li>`; }).join('')}</ol>`;
}

/* ---------- 3. report ---------- */
const halves = x => Math.round(x * 2) / 2;
const hm = x => { const m = Math.round(x * 60); return m >= 60 ? Math.floor(m / 60) + ' h' + (m % 60 ? ' ' + m % 60 + ' min' : '') : m + ' min'; };
async function vReport(V) {
  const d = done(), S = subs();
  if (!d.length) { V.innerHTML = '<div class="cpcard"><h2>No result yet</h2><p>Take at least one subject of the skills test and your report appears here.</p><div class="btns"><button class="btn red" type="button" data-t>Go to the test</button></div></div>'; $('[data-t]', V).onclick = () => go('test'); return; }
  try { await questions(); } catch (e) { V.innerHTML = '<p class="notice">The report needs the questions, which could not be loaded. Please check your connection and reload.</p>'; return; }
  const rows = d.map(s => ({s, L: R.t[s.k].last, f: R.t[s.k].first, n: R.t[s.k].n})).sort((a, b) => a.L.c / a.L.q.length - b.L.c / b.L.q.length), g = l => rows.filter(x => rate(x.L.c)[0] === l);
  const tot = rows.reduce((a, x) => a + x.L.c, 0), of = rows.reduce((a, x) => a + x.L.q.length, 0), hrs = (R.p && R.p.hrs) || 14, W = {Weak: 3, Average: 2, Strong: 1}, sum = rows.reduce((a, x) => a + W[rate(x.L.c)[0]], 0);
  const list = l => g(l).map(x => esc(x.s.n)).join(', ') || 'none', oldest = Math.max(...rows.map(x => x.L.ts)), again = oldest + 28 * 864e5;
  const miss = x => { const m = new Map(); x.L.q.forEach(([i, a]) => { const q = Q.s[x.s.k][x.L.v][i]; if (q && a !== q[2] && q[4] >= 0) m.set(q[4], (m.get(q[4]) || 0) + 1); }); return [...m.entries()].sort((a, b) => b[1] - a[1]).slice(0, 4).map(([t]) => Q.tp[t]); };
  V.innerHTML = `<h2>${R.p && R.p.name ? esc(R.p.name) + ': your' : 'Your'} skills report</h2>
    ${d.length < S.length ? `<p class="notice"><b>${S.length - d.length} subject${S.length - d.length > 1 ? 's' : ''} still to do:</b> ${S.filter(s => !d.includes(s)).map(s => esc(s.n)).join(', ')}. <button type="button" class="cplink" data-t>Go on with the test</button></p>` : ''}
    <div class="stats"><div class="stat"><b>${tot}/${of}</b><span>Right answers</span></div><div class="stat"><b>${g('Strong').length}</b><span>Strong subjects</span></div><div class="stat"><b>${g('Average').length}</b><span>Average</span></div><div class="stat"><b>${g('Weak').length}</b><span>Weak: start here</span></div></div>
    <div class="bars cpbars">${rows.map(x => { const [l, c] = rate(x.L.c), dl = x.n > 1 ? x.L.c - x.f.c : 0; return `<div class="bar"><span>${esc(x.s.n)}</span><span class="tr"><i class="${c}" style="width:${Math.max(3, Math.round(x.L.c / x.L.q.length * 100))}%"></i></span><b>${x.L.c}/${x.L.q.length} <em class="cpr ${c}">${l}</em>${x.n > 1 ? `<small>${dl > 0 ? '▲ ' + dl + ' since the first test' : dl < 0 ? '▼ ' + -dl + ' since the first test' : 'same as the first test'}</small>` : ''}</b></div>`; }).join('')}</div>
    <p><b>Weak:</b> ${list('Weak')}. <b>Average:</b> ${list('Average')}. <b>Strong:</b> ${list('Strong')}.</p>
    <h2>What to prepare, in this order</h2><p class="note">You said that you can study about <b>${hrs} hours a week</b>. Weak subjects get three parts of the time, average ones two, strong ones one. <button type="button" class="cplink" data-p>Change the hours</button></p>
    <ol class="cpplan">${rows.map(x => { const [l, c] = rate(x.L.c), ms = miss(x); return `<li><p><b>${esc(x.s.n)}</b> <em class="cpr ${c}">${l}</em> <b class="cph">${hm(Math.max(.5, halves(hrs * W[l] / sum)))} a week</b></p><p>${esc(l === 'Strong' ? 'Keep it fresh: one mixed test a week is enough.' : x.s.how)}</p>${ms.length ? `<p>Topics you missed: ${ms.map(t => `<a href="${ROOT}${esc(t[2] || t[1])}">${esc(t[0])}</a>`).join(' · ')}</p>` : ''}<p class="cpl"><a class="btn ghost" href="${ROOT}${x.s.mcq}">Practise</a>${x.s.notes !== x.s.mcq ? `<a class="btn ghost" href="${ROOT}${x.s.notes}">Notes</a>` : ''}<button type="button" class="btn ghost" data-rv="${x.s.k}">My answers</button></p><div data-rvb="${x.s.k}" hidden></div></li>`; }).join('')}</ol>
    <h2>Your next four weeks</h2><ol class="cpweeks"><li><b>Weeks 1 and 2:</b> ${g('Weak').length ? `work only on ${g('Weak').slice(0, 3).map(x => esc(x.s.n)).join(', ')}, and do ten minutes of current affairs each day.` : `work on ${rows.slice(0, 3).map(x => esc(x.s.n)).join(', ')}, and do ten minutes of current affairs each day.`}</li><li><b>Week 3:</b> follow the full weekly table above. Revise your wrong answers on <a href="${ROOT}revision.html">My revision</a>.</li><li><b>Week 4:</b> take two full mocks: the <a href="${ROOT}exams/ppsc-assistant-general-ability-2027.html">General Ability mock</a> covers all these subjects.</li><li><b>${Date.now() > again ? 'Now' : 'From ' + fmtDate(again)}:</b> take the skills test again and compare. Ten questions a subject give a first idea only, so look at the change over several tests.</li></ol>
    ${paths()}<div class="btns"><button class="btn red" type="button" data-j>See the jobs that fit me</button></div>`;
  const on = (s, f) => $$(s, V).forEach(b => b.onclick = () => f(b)); on('[data-t]', () => go('test')); on('[data-p]', () => go('profile')); on('[data-j]', () => go('jobs'));
  on('[data-rv]', b => { const x = $(`[data-rvb=${b.dataset.rv}]`, V); if (!x.innerHTML) x.innerHTML = review(b.dataset.rv, R.t[b.dataset.rv].last); x.hidden = !x.hidden; });
}
/* Larger examinations worth a look, from the level of education and (for CSS) age. */
function paths() {
  const p = R.p; if (!CM.ready(p)) return '';
  const top = Math.max(...p.edu.map(x => x.l)), age = CM.ageOn(p.dob, new Date().toISOString()).y, f = c => p.edu.some(x => x.f === c), o = [];
  if (top >= 14 && age <= 30) o.push(['css-corner.html', 'CSS', 'A second-division bachelor’s degree and age 21 to 30' + (age < 21 ? ': you can start preparing now.' : '; some groups get two more years.')]);
  if (top >= 14) o.push(['pms.html', 'PMS of your province', 'A bachelor’s degree; each province sets its own age limit.']);
  if (f('law')) o.push(['judicial.html', 'Civil Judge and prosecutor', 'For law graduates; most provinces ask for practice as an advocate.'], ['law-gat.html', 'LAW-GAT', 'Needed before enrolment as an advocate.']);
  if (top === 12 && age <= 25) o.push(['lat.html', 'LAT', 'For admission to LLB.']);
  if (f('premed') && top === 12) o.push(['mdcat.html', 'MDCAT', 'For medical and dental colleges.']);
  if (top === 16) o.push(['hat.html', 'HAT', 'For MS and MPhil admission and HEC scholarships.']);
  o.push(['job-tests.html', 'Job tests', 'PPSC, FPSC, KPPSC, SPSC, BPSC, NTS and ETEA papers, with mocks.']);
  return `<h2>Examinations to consider</h2><ul class="cppaths">${o.map(([h, t, d]) => `<li><a href="${ROOT}${h}"><b>${t}</b></a><span>${d}</span></li>`).join('')}</ul>`;
}

/* ---------- 4. jobs ---------- */
const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const day = c => +c.slice(8, 10) + ' ' + MON[+c.slice(5, 7) - 1] + ' ' + c.slice(0, 4), left = c => { const n = Math.round((Date.parse(c.slice(0, 10)) - Date.parse(new Date(Date.now() + 5 * 36e5).toISOString().slice(0, 10))) / 864e5); return n <= 0 ? 'last day today' : n === 1 ? '1 day left' : n + ' days left'; };
function mailBox() {
  const act = !user ? '<button class="btn red" type="button" data-mail="login">Register free and get job emails</button>' : alertOn ? '<span class="cpon">✓ Job emails are on</span><button class="btn ghost" type="button" data-mail="0">Stop the emails</button>' : '<button class="btn red" type="button" data-mail="1">Email me jobs that fit me</button>';
  return `<div class="alertbox cpmail" id="email"><h3>📩 New jobs by email</h3><p>${alertOn ? `When we add jobs that fit your profile, we send one email with all of them to <b>${esc(user.email || '')}</b>.` : 'When we add government jobs that fit your profile, we send you one email with all of them: last dates, what to check and the official link.'}</p><div class="btns">${act}</div><p class="note">${alertMsg ? `<b>${esc(alertMsg)}</b>` : alertOn ? 'The emails use the details on this page. Change them here at any time.' : 'We keep the facts that decide a match with your email address, for this purpose only. You can stop at any time.'}</p></div>`;
}
function vJobs(V) {
  if (!CM.ready(R.p)) { V.innerHTML = '<div class="cpcard"><h2>First, your details</h2><p>We need your age, domicile and education to find your jobs.</p><div class="btns"><button class="btn red" type="button" data-p>Fill in my details</button></div></div>'; $('[data-p]', V).onclick = () => go('profile'); return; }
  const all = CM.match(R.p, D.jobs, D.cfg), yes = all.filter(x => x.v === 'yes'), chk = all.filter(x => x.v === 'check'), no = all.filter(x => x.v === 'no');
  const post = p => `<li class="${p.v}"><b>${esc(p.p)}</b>${p.s ? ` <span class="note">${p.s.toLocaleString()} seat${p.s > 1 ? 's' : ''}</span>` : ''}${p.v === 'yes' ? '<span class="cpok">✓ You appear eligible</span>' : `<span class="cpck">Check: ${p.chk.map(esc).join('; ').replace(/\.;/g, ';')}</span>`}</li>`;
  const card = x => `<article class="cpjob ${x.v}"><p class="cpjt"><span>${esc(x.job.region)}</span><b>${left(x.job.close)}</b></p><h3>${esc(x.job.title)}</h3><p class="note">${esc(x.job.org)} · last date ${day(x.job.close)}</p><ul>${x.posts.filter(p => p.v !== 'no').slice(0, 6).map(post).join('')}</ul>
    <p class="cpl"><a class="btn" href="${ROOT}${x.job.on || 'govt-jobs.html#' + x.job.id}">Details and official link</a>${(x.job.prep || []).slice(0, 1).map(([h, l]) => `<a class="btn ghost" href="${ROOT}${esc(h)}">${esc(l)}</a>`).join('')}</p></article>`;
  // one missing thing that a student can get: shorthand, a licence
  const gain = {}; all.forEach(x => x.posts.forEach(p => { if (p.v === 'no' && p.why.length === 1) { const k = /shorthand/.test(p.why[0]) ? 'shorthand' : /licence/.test(p.why[0]) ? 'an LTV driving licence' : ''; if (k) (gain[k] = gain[k] || []).push(p.p); } }));
  const gs = Object.entries(gain);
  V.innerHTML = `${mailBox()}<h2>${yes.length + chk.length ? `${yes.length + chk.length} open job${yes.length + chk.length > 1 ? 's' : ''} to look at` : 'No open job fits your profile today'}</h2><p class="note">Compared with the jobs on our board that are open today. This is guidance: read the official advertisement before you apply, because it decides.</p>
    ${yes.length ? `<h3>You appear eligible</h3><div class="cpjobs">${yes.map(card).join('')}</div>` : ''}${chk.length ? `<h3>Possible: check these points first</h3><div class="cpjobs">${chk.map(card).join('')}</div>` : ''}
    ${!yes.length && !chk.length ? '<p>New jobs are added every few days. Turn on the emails above and we will tell you.</p>' : ''}
    ${gs.length ? `<div class="cpcard"><h3>One skill would open more posts</h3><ul>${gs.map(([k, a]) => `<li>With <b>${k}</b>: ${[...new Set(a)].slice(0, 4).map(esc).join(', ')}${a.length > 4 ? ' and others' : ''}</li>`).join('')}</ul></div>` : ''}
    ${no.length ? `<details class="more"><summary><b>Jobs that do not fit, and why</b></summary><ul class="cpno">${no.map(x => `<li><a href="${ROOT}${x.job.on || 'govt-jobs.html#' + x.job.id}">${esc(x.job.title)}</a>: ${esc(x.posts.reduce((a, b) => b.why.length < a.why.length ? b : a).why.slice(0, 2).join('; '))}</li>`).join('')}</ul><p class="note">If a reason is wrong, correct <button type="button" class="cplink" data-p>your details</button>.</p></details>` : ''}
    <div class="btns"><a class="btn ghost" href="${ROOT}govt-jobs.html">All government jobs</a>${done().length < subs().length ? '<button class="btn ghost" type="button" data-t>Take the skills test</button>' : ''}</div>`;
  $$('[data-p]', V).forEach(b => b.onclick = () => go('profile')); const t = $('[data-t]', V); if (t) t.onclick = () => go('test');
  const m = $('[data-mail=login]', V); if (m) m.onclick = () => { LS.set('jj_career_mail', 1); goLogin(); };
  $$('[data-mail="0"],[data-mail="1"]', V).forEach(b => b.onclick = async () => { b.disabled = true; await setAlert(b.dataset.mail === '1'); draw(); });
}

addEventListener('hashchange', () => { const h = location.hash.slice(1); if (TABS.some(x => x[0] === h) && h !== tab) go(h); });
document.addEventListener('visibilitychange', () => { if (document.hidden && R.run) keep(); });
ga('career_open'); Store.onAuth(onUser);
})();
