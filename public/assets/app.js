/* Justujuu — site script: accounts, practice mode, tests, results, search. */
{
const ROOT = document.body.dataset.root || '';
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const LS = {
  get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
};
const SS = {
  get(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } },
  set(k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} }
};
const L = 'ABCDE';
const fmtTime = s => { s = Math.max(0, Math.round(s)); const m = Math.floor(s / 60); return m + ':' + String(s % 60).padStart(2, '0'); };
/* Google Analytics events (owner, 24 Dec 2026: measure real student activity). Never throws, never waits.
   mcq_attempt (value = questions answered), test_start, test_complete, notes_view, past_paper_view, past_paper_open, pwa_install, app_open. */
const ga = (ev, p) => { try { if (typeof gtag === 'function') gtag('event', ev, p || {}); } catch (e) {} };
const fmtDate = ts => { try { return new Date(ts).toLocaleDateString(undefined, {day:'numeric', month:'short', year:'numeric'}); } catch (e) { return ''; } };

/* ---------- Accounts and results (Firebase, or this-browser preview mode) ---------- */
const cfg = window.FIREBASE_CONFIG || {};
let mode = cfg.apiKey ? 'firebase' : 'local';
let user = null, ready = false, fb = null, fbFailed = false;
const listeners = [];
const emit = () => { ready = true; listeners.forEach(f => f(user)); };

const friendly = e => {
  const c = (e && e.code) || '';
  const m = {
    'auth/invalid-email': 'Please enter a valid email address.',
    'auth/email-already-in-use': 'An account with this email already exists. Please log in.',
    'auth/weak-password': 'Password should be at least 6 characters.',
    'auth/invalid-credential': 'Email or password is incorrect.',
    'auth/wrong-password': 'Email or password is incorrect.',
    'auth/user-not-found': 'No account found with this email.',
    'auth/too-many-requests': 'Too many attempts. Please wait a few minutes and try again.',
    'auth/popup-closed-by-user': 'Google sign-in was closed before finishing.',
    'auth/network-request-failed': 'No internet connection. Please try again.',
    'auth/popup-blocked': 'Your browser blocked the Google window. Allow pop-ups for justujuu.org, or sign up with email and password.',
    'auth/cancelled-popup-request': 'Google sign-in was closed before finishing.',
    'auth/unauthorized-domain': 'Google sign-in is not switched on for this address yet. Please use email and password for now.',
    'auth/operation-not-allowed': 'This way of signing in is not switched on yet. Please try the other way, or try again later.',
    'auth/missing-email': 'Please type your email address first.',
    'permission-denied': 'Your result could not be saved. Please log out and log in again.'
  };
  return m[c] || (e && e.message) || 'Something went wrong. Please try again.';
};

async function sha(s) {
  try {
    const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
    return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
  } catch (e) { return 'p:' + s; }
}

const Local = {
  init() {
    const em = LS.get('jj_session', null), users = LS.get('jj_users', {});
    user = em && users[em] ? {uid: em, name: users[em].name, email: em} : null;
    emit();
  },
  async signUp(name, email, pw) {
    email = email.trim().toLowerCase();
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) throw {code: 'auth/invalid-email'};
    if (pw.length < 6) throw {code: 'auth/weak-password'};
    const users = LS.get('jj_users', {});
    if (users[email]) throw {code: 'auth/email-already-in-use'};
    users[email] = {name: name || email.split('@')[0], pw: await sha(pw)};
    LS.set('jj_users', users); LS.set('jj_session', email); Local.init();
  },
  async signIn(email, pw) {
    email = email.trim().toLowerCase();
    const users = LS.get('jj_users', {});
    if (!users[email] || users[email].pw !== await sha(pw)) throw {code: 'auth/invalid-credential'};
    LS.set('jj_session', email); Local.init();
  },
  async google() { throw {message: 'Google sign-in starts working once the site is connected to Firebase.'}; },
  async reset() { throw {message: 'Password reset emails start working once the site is connected to Firebase.'}; },
  async signOut() { LS.set('jj_session', null); Local.init(); },
  async save(r) { const k = 'jj_res_' + user.uid, a = LS.get(k, []); a.unshift(r); LS.set(k, a.slice(0, 300)); },
  async results() { return LS.get('jj_res_' + user.uid, []); },
  async engLoad() { return LS.get('jj_eng_' + user.uid, null); },
  async engSave(p) { LS.set('jj_eng_' + user.uid, p); },
  async greLoad() { return LS.get('jj_gre_' + user.uid, null); },
  async greSave(p) { LS.set('jj_gre_' + user.uid, p); },
  async mdLoad() { return LS.get('jj_mdp_' + user.uid, null); },
  async mdSave(p) { LS.set('jj_mdp_' + user.uid, p); },
  async careerLoad() { return LS.get('jj_career_' + user.uid, null); },
  async careerSave(p) { LS.set('jj_career_' + user.uid, p); }
};

const Fire = {
  async init() {
    const B = 'https://www.gstatic.com/firebasejs/10.14.1/';
    const [app, auth, fs] = await Promise.all([import(B + 'firebase-app.js'), import(B + 'firebase-auth.js'), import(B + 'firebase-firestore.js')]);
    const a = app.initializeApp(cfg);
    fb = {auth, fs, au: auth.getAuth(a), db: fs.getFirestore(a)};
    auth.onAuthStateChanged(fb.au, u => {
      user = u ? {uid: u.uid, name: u.displayName || (u.email || 'Student').split('@')[0], email: u.email} : null;
      emit();
      if (u) Fire.migrate(u);
    });
  },
  // Accounts made before Firebase (Dec 2026) lived in one browser. When the same email signs up or logs in here,
  // copy that browser's results and CSS English progress into the new account, once per email.
  async migrate(u) {
    try {
      const em = (u.email || '').toLowerCase(), done = LS.get('jj_migrated', {});
      if (!em || done[em]) return;
      const res = LS.get('jj_res_' + em, []), eng = LS.get('jj_eng_' + em, null);
      for (const r of res.slice(0, 300).reverse()) {
        if (Number.isInteger(r.total) && Number.isInteger(r.correct)) { try { await fb.fs.addDoc(fb.fs.collection(fb.db, 'users', u.uid, 'results'), r); } catch (e) {} }
      }
      if (eng) {
        const d = await fb.fs.getDoc(fb.fs.doc(fb.db, 'users', u.uid, 'english', 'progress'));
        if (!d.exists()) await fb.fs.setDoc(fb.fs.doc(fb.db, 'users', u.uid, 'english', 'progress'), eng);
      }
      done[em] = Date.now(); LS.set('jj_migrated', done);
    } catch (e) { console.warn('Could not move this-browser results', e); }
  },
  async profile(u, name) {
    try { await fb.fs.setDoc(fb.fs.doc(fb.db, 'users', u.uid), {name: name || u.displayName || '', email: u.email || '', joined: Date.now()}, {merge: true}); } catch (e) {}
  },
  async signUp(name, email, pw) {
    const c = await fb.auth.createUserWithEmailAndPassword(fb.au, email.trim(), pw);
    if (name) await fb.auth.updateProfile(c.user, {displayName: name});
    await Fire.profile(c.user, name);
    user = {uid: c.user.uid, name: name || email.split('@')[0], email: c.user.email}; emit();
  },
  async signIn(email, pw) { await fb.auth.signInWithEmailAndPassword(fb.au, email.trim(), pw); },
  async google() { const c = await fb.auth.signInWithPopup(fb.au, new fb.auth.GoogleAuthProvider()); await Fire.profile(c.user, c.user.displayName); },
  async reset(email) { await fb.auth.sendPasswordResetEmail(fb.au, email.trim()); },
  async signOut() { await fb.auth.signOut(fb.au); },
  async save(r) { await fb.fs.addDoc(fb.fs.collection(fb.db, 'users', user.uid, 'results'), r); },
  async results() {
    const q = fb.fs.query(fb.fs.collection(fb.db, 'users', user.uid, 'results'), fb.fs.orderBy('ts', 'desc'), fb.fs.limit(300));
    return (await fb.fs.getDocs(q)).docs.map(d => d.data());
  },
  async engLoad() { const d = await fb.fs.getDoc(fb.fs.doc(fb.db, 'users', user.uid, 'english', 'progress')); return d.exists() ? d.data() : null; },
  async engSave(p) { await fb.fs.setDoc(fb.fs.doc(fb.db, 'users', user.uid, 'english', 'progress'), p); },
  async greLoad() { const d = await fb.fs.getDoc(fb.fs.doc(fb.db, 'users', user.uid, 'gre', 'progress')); if (!d.exists()) return null; const x = d.data(); return x.j ? JSON.parse(x.j) : x; },
  // kept as one piece of text: Firestore refuses a list inside a list (the answers of an unfinished mock) and limits indexed fields
  async greSave(p) { await fb.fs.setDoc(fb.fs.doc(fb.db, 'users', user.uid, 'gre', 'progress'), {j: JSON.stringify(p), ts: p.ts || Date.now()}); },
  // MDCAT progress (29 Dec 2026): one document, kept as text for the same reasons
  async mdLoad() { const d = await fb.fs.getDoc(fb.fs.doc(fb.db, 'users', user.uid, 'mdcat', 'progress')); return d.exists() ? JSON.parse(d.data().j || 'null') : null; },
  async mdSave(p) { await fb.fs.setDoc(fb.fs.doc(fb.db, 'users', user.uid, 'mdcat', 'progress'), {j: JSON.stringify(p), ts: Date.now()}); },
  // My Career Profile (1 Jan 2027): details, skills test results; one document, kept as text
  async careerLoad() { const d = await fb.fs.getDoc(fb.fs.doc(fb.db, 'users', user.uid, 'career', 'profile')); return d.exists() ? JSON.parse(d.data().j || 'null') : null; },
  async careerSave(p) { await fb.fs.setDoc(fb.fs.doc(fb.db, 'users', user.uid, 'career', 'profile'), {j: JSON.stringify(p), ts: Date.now()}); }
};

let S = mode === 'firebase' ? Fire : Local;
const Store = {
  onAuth(f) { listeners.push(f); if (ready) f(user); },
  get user() { return user; },
  get mode() { return mode; },
  signUp: (...a) => S.signUp(...a), signIn: (...a) => S.signIn(...a), google: () => S.google(),
  reset: e => S.reset(e), signOut: () => S.signOut(), save: r => S.save(r), results: () => S.results(), engLoad: () => S.engLoad(), engSave: p => S.engSave(p), greLoad: () => S.greLoad(), greSave: p => S.greSave(p), mdLoad: () => S.mdLoad(), mdSave: p => S.mdSave(p), careerLoad: () => S.careerLoad(), careerSave: p => S.careerSave(p)
};
(async () => {
  if (mode === 'firebase') {
    // Two tries (a slow phone connection often fails once); then this-browser mode with a clear "could not connect" note.
    for (let i = 0; i < 2; i++) {
      try { await Fire.init(); return; } catch (e) { console.warn('Firebase could not load', e); if (!i) await new Promise(r => setTimeout(r, 2500)); }
    }
    fbFailed = true; mode = 'local'; S = Local;
  }
  Local.init();
})();

const previewNote = () => Store.mode === 'local'
  ? (fbFailed
    ? '<p class="notice"><b>Could not connect to Justujuu accounts just now</b> (slow or interrupted internet). Please <a href="" onclick="location.reload();return false">reload this page</a> before you sign up or log in. Anything you do now is saved on this device only.</p>'
    : '<p class="notice">Preview mode: the site is not connected to Firebase yet, so accounts and results are saved in this browser only.</p>')
  : (!Store.user && Object.keys(LS.get('jj_users', {}) || {}).length
    ? '<p class="notice">Justujuu accounts now work on every phone and computer. If you made an account here before 14 December 2026, please <b>sign up again with the same email</b>: the results and English progress saved in this browser will move to your new account.</p>' : '');

/* header link */
Store.onAuth(u => {
  const a = $('#authLink'); if (!a) return;
  a.textContent = u ? 'My results' : 'Log in';
  a.href = ROOT + (u ? 'account.html' : 'login.html');
});
const goLogin = () => { SS.set('jj_return', location.href); location.href = ROOT + 'login.html'; };

/* ---------- Dated exam cards: pick the current stage, count the days, hide finished exams ----------
   [data-upboard] holds cards (.up[data-phases]); "jobs" also sorts each job into Applications open / Prepare for the test.
   [data-phase-text] shows the current stage of its own data-phases; [data-jobcount] counts jobs still open for applications. */
// A stage date is "YYYY-MM-DD" (the whole day, Pakistan time) or "YYYY-MM-DDTHH:MM" (that time, Pakistan time), e.g. SPSC's 5 pm closing.
var endT = d => Date.parse(d.length > 10 ? d + ':00+05:00' : d + 'T23:59:59+05:00');
var clock = d => { const h = +d.slice(11, 13), m = d.slice(14, 16); return (h % 12 || 12) + (m === '00' ? '' : ':' + m) + (h < 12 ? ' am' : ' pm'); };
// calendar days from today to a date, both in Pakistan, wherever the visitor's phone is
var pkDays = d => Math.round((Date.parse(d.slice(0, 10)) - Date.parse(new Date(Date.now() + 18e6).toISOString().slice(0, 10))) / 864e5);
{
  const now = Date.now();
  const phaseOf = el => {
    const ps = el.dataset.phases.split('|').map(x => { const [d, m] = x.split('~'); return {t: endT(d), d, m}; });
    const i = ps.findIndex(p => p.t >= now);
    return i < 0 ? null : Object.assign({i}, ps[i]);
  };
  $$('[data-phase-text]').forEach(el => { const p = phaseOf(el); if (p) el.textContent = p.m; });
  $$('[data-jobcount]').forEach(el => {
    const n = el.dataset.jobcount.split('|').filter(d => d && endT(d) >= now).length;
    el.textContent = n ? `${n} job${n === 1 ? '' : 's'} open for applications` : 'Prepare for upcoming job tests';
  });
  $$('[data-upboard]').forEach(board => {
    const cards = [];
    $$('.up', board).forEach(c => {
      const cur = phaseOf(c);
      if (!cur) { c.remove(); return; }
      $('.up-when', c).textContent = cur.m;
      const apply = /^Last date/i.test(cur.m);
      const open = !/announced|progress/i.test(cur.m);
      const days = Math.floor((cur.t - now) / 864e5);
      const left = $('.left', c);
      if (left && open && days <= 120) {
        left.textContent = days <= 0 ? (apply ? (cur.d.length > 10 ? 'Last day: until ' + cur.d.slice(11) : 'Last day to apply') : 'Today') : days === 1 ? (apply ? '1 day left to apply' : '1 day left') : `${days} days ${apply ? 'left to apply' : /starts|from/i.test(cur.m) ? 'to go' : 'left'}`;
        left.hidden = false;
        if (apply && days <= 3) left.classList.add('blink');
      }
      // the home Key dates box is strictly by date (owner, 18 Dec 2026); other boards keep the pinned card first
      cards.push({c, apply, pin: !!c.dataset.pin, k: c.dataset.pin && board.dataset.upboard !== 'home' ? -1 : open ? cur.t : 9e15});
    });
    cards.sort((a, b) => a.k - b.k);
    if (board.dataset.upboard === 'jobs') {
      const lo = $('#jobs-open', board), lc = $('#jobs-closed', board);
      cards.forEach(({c, apply}) => (apply ? lo : lc).appendChild(c));
      [[lo, 'No applications are open right now. New jobs appear here as soon as they are announced.'], [lc, 'No job tests are waiting right now.']].forEach(([l, msg]) => {
        if (!$('.up', l)) l.insertAdjacentHTML('beforeend', `<p class="up-when">${msg}</p>`);
      });
      return;
    }
    const note = $('.board-note', board);
    cards.forEach(({c}) => board.insertBefore(c, note));
    const lim = +board.dataset.limit || 0;
    if (lim) cards.forEach(({c, pin}, i) => { c.hidden = i >= lim && !pin; });   // a pinned card (PMS) always shows, in its place by date
    if (!cards.length && board.dataset.upboard === 'home') board.insertBefore(Object.assign(document.createElement('p'), {className: 'up-when', textContent: 'New exam announcements will appear here.'}), note);
  });
}

/* ---------- YouTube: load the player only when tapped ---------- */
$$('.ytbox').forEach(b => b.addEventListener('click', () => {
  if (b.querySelector('iframe')) return;
  const f = document.createElement('iframe');
  f.src = 'https://www.youtube-nocookie.com/embed/videoseries?list=' + encodeURIComponent(b.dataset.list) + '&autoplay=1';
  f.title = 'Latest videos from Justujuu'; f.allow = 'autoplay; encrypted-media; picture-in-picture'; f.allowFullscreen = true;
  b.appendChild(f);
}));

/* ---------- Practice mode (tap an option to check it) ---------- */
const list = $('#qlist');
if (list) {
  let c = 0, w = 0;
  const total = $$('.mcq', list).length;
  const upd = () => { const s = $('#pscore'); if (s) s.innerHTML = `Attempted ${c + w} · <span class="c">${c} correct</span> · <span class="w">${w} wrong</span>`; };
  list.addEventListener('click', e => {
    const b = e.target.closest('.opt'); if (!b) return;
    const m = b.closest('.mcq'); if (m.classList.contains('done')) return;
    const a = +m.dataset.a, i = +b.dataset.i;
    m.classList.add('done');
    $$('.opt', m)[a].classList.add('right');
    if (i === a) c++; else { b.classList.add('wrong'); w++; }
    upd();
    ga('mcq_attempt', {mode: 'practice', correct: i === a ? 1 : 0, value: 1});
  });
  const rv = $('#revealAll');
  rv && rv.addEventListener('click', () => {
    const on = list.classList.toggle('reveal');
    rv.textContent = on ? 'Hide answers' : 'Show all answers';
    rv.setAttribute('aria-pressed', on);
  });
  const rs = $('#resetPractice');
  rs && rs.addEventListener('click', () => {
    // audit J28: reset everything together: marks, the per-question "already logged" flag, the reveal state and its button
    $$('.mcq', list).forEach(m => { m.classList.remove('done'); delete m.dataset.logged; $$('.opt', m).forEach(o => o.classList.remove('right', 'wrong')); });
    list.classList.remove('reveal');
    if (rv) { rv.textContent = 'Show all answers'; rv.setAttribute('aria-pressed', 'false'); }
    c = w = 0; upd();
  });
  upd();
  const sets = $('#sets');
  if (sets) {
    const show = k => {
      $$('.mcq', list).forEach(m => m.classList.toggle('hide', k !== 'all' && m.dataset.set !== k));
      $$('button', sets).forEach(b => b.setAttribute('aria-pressed', b.dataset.set === k));
    };
    sets.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; show(b.dataset.set); list.scrollIntoView({block: 'start'}); });
    const h = location.hash.match(/^#q(\d+)$/);
    show(h ? String(Math.floor((+h[1] - 1) / 50) + 1) : '1');
    if (h) { const el = document.getElementById('q' + h[1]); el && el.scrollIntoView(); }
  }
}

/* ---------- Topic-wise analysis ---------- */
function breakdown(qs, ans, key, fallback) {
  const m = new Map();
  qs.forEach((q, i) => {
    const k = q[key] || fallback;
    const e = m.get(k) || {name: k, c: 0, n: 0, a: 0, tu: q.tu || '', nu: q.nu || '', gid: q.gid || ''};
    e.n++; if (ans[i] >= 0) e.a++; if (ans[i] === q.a) e.c++;
    m.set(k, e);
  });
  return sortAreas([...m.values()]);
}
/* A section is rated only on the questions actually answered, and only when there are enough of them.
   Skipped questions are "Unattempted", not weakness; 1 or 2 answers are "too few to judge". */
const MINJ = 3;
const att = x => x.a == null ? x.n : x.a;            // older saved results have no attempted count
const judged = x => att(x) >= MINJ;
const rank = x => att(x) === 0 ? 2 : judged(x) ? 0 : 1;
function sortAreas(rows) { return rows.sort((a, b) => rank(a) - rank(b) || (judged(a) && judged(b) ? a.c / att(a) - b.c / att(b) : 0) || b.n - a.n); }
const verdict = p => p >= 80 ? '<span class="tag good">Strong</span>' : p >= 50 ? '<span class="tag">Fair</span>' : '<span class="tag bad">Needs work</span>';
function accCell(x) {
  const a = att(x), sk = x.n - a, skn = sk ? ` <span class="note">(${sk} skipped)</span>` : '';
  if (!a) return `<span class="tag">Unattempted</span>`;
  if (a < MINJ) return `<b>${x.c} of ${a}</b> correct <span class="tag">Too few to judge</span>${skn}`;
  const p = Math.round(x.c / a * 100);
  return `<span class="mini"><i style="width:${p}%"></i></span> <b>${p}%</b> ${verdict(p)}${sk ? ` <span class="note">(of ${a} answered)</span>` : ''}`;
}
function analysisTable(rows, label, linkFn) {
  return `<table class="stack an"><thead><tr><th>${label}</th><th class="num">Score</th><th>Accuracy</th><th>Study</th></tr></thead><tbody>${rows.map(x =>
    `<tr><td data-l="${label}">${esc(x.name)}</td><td class="num" data-l="Score">${x.c}/${x.n}</td><td data-l="Accuracy">${accCell(x)}</td><td data-l="Study">${linkFn(x)}</td></tr>`).join('')}</tbody></table>`;
}
function focusNote(rows, what) {
  const j = rows.filter(judged), weak = j.filter(x => x.c / att(x) < 0.6).slice(0, 3).map(x => x.name), un = rows.filter(x => !att(x)).map(x => x.name);
  const few = rows.filter(x => att(x) && !judged(x)).length;
  let t = weak.length ? `Focus next on: <b>${weak.map(esc).join(', ')}</b>.` : j.length ? `No weak ${what} among those you answered enough of. Well done.` : `You answered too few questions in each ${what.replace(/s$/, '')} to judge your strengths and weaknesses. Answer more of them, or take a longer test.`;
  if (few && (weak.length || j.length)) t += ` ${few === 1 ? 'One' : few} ${few === 1 ? what.replace(/s$/, '') + ' has' : what + ' have'} only one or two answers, too few to judge.`;
  if (un.length) t += ` Not rated because you skipped every question: ${un.map(esc).join(', ')}.`;
  return t + ` A ${what.replace(/s$/, '')} is rated once you answer at least ${MINJ} of its questions; weakest first.`;
}
const topicLinks = x => [x.tu ? `<a href="${esc(ROOT + x.tu)}">Practise</a>` : '', x.nu ? `<a href="${esc(ROOT + x.nu)}">Notes</a>` : ''].filter(Boolean).join(' · ') || '–';

/* ---------- Question IDs (owner, 24 Dec 2026, item 7): JJ- + a hash of the question and its correct answer, the same in
   every test, page, search result and report (revise.js uses the same hash for the revision lists). ---------- */
// Review of 25 Dec 2026: djb2 (the old 7-character ID) + 20 bits of FNV-1a, so two different questions never share an ID.
function qid(q, a) { const s = q.replace(/^\[[^\]]*(?:Act|Ordinance|Order|Code|Constitution|laws)\b[^\]]*\] /, '') + '|' + a;  /* the Act's name put in front of a law question is not part of its ID */
  let h = 5381, f = 0x811c9dc5; for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i); h = ((h << 5) + h + c) | 0; f = Math.imul(f ^ c, 0x01000193); }
  return 'JJ-' + ((h >>> 0).toString(36).padStart(7, '0') + ((f >>> 0) & 0xfffff).toString(36).padStart(4, '0')).toUpperCase(); }
/* Options are shuffled in every test (item 3), so no answer position can be learnt. "None of these", "All of the above",
   "Both …" and the like stay last; a question is left as it is if an option or its explanation names a letter (A–D),
   if it has a diagram, or in Urdu, Punjabi and Pashto papers. */
const FIXED_OPT = /^(none of (these|the above|them)|all of (these|the above)|all the above|both\b|neither\b|cannot be determined|data (is )?(inadequate|insufficient)|not given)/i;
const NAMES_LETTER = /\((?:[A-D]|[ivx]+)\)|\b(option|options|choice|choices|statement)s?\s*\(?[A-D]\b|\b[A-D] (and|or|&) [A-D]\b|\b[A-D]\)/;
function mixOpts(q, ur) {
  if (ur || q.keep || q.img || q.o.length < 3 || q.o.some(o => NAMES_LETTER.test(o)) || NAMES_LETTER.test(q.ex || '')) return q;
  const idx = q.o.map((_, i) => i), keep = idx.filter(i => FIXED_OPT.test(String(q.o[i]).trim()));
  const order = shuffle(idx.filter(i => !keep.includes(i))).concat(keep);
  return {...q, o: order.map(i => q.o[i]), a: order.indexOf(q.a)};
}

/* ---------- Test engine ---------- */
function shuffle(a) { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }

function Test(mount, pool, meta) {
  const ex = meta.areas;
  let opts = ex ? {n: meta.full, t: meta.pace, l: 0, m: 0} : {n: Math.min(25, pool.length), t: 0, l: 0, m: 0}, qs = [], ans = [], idx = 0, t0 = 0, limit = 0, tick = null, confirming = false, last = null;
  const practice = $('#practice');
  const guard = e => { e.preventDefault(); e.returnValue = ''; };
  // Review of 25 Dec 2026: a shorter test must still touch every section, so it is never shorter than the number of sections.
  const counts = ex ? [...new Set([10, 25, 50].map(n => Math.max(n, ex.length)))].filter(n => n < meta.full).concat([meta.full]) : [10, 25, 50, 100].filter(n => n < pool.length).concat([pool.length]);
  const timers = ex ? [[0, 'No timer'], [meta.pace, `Exam timing (${meta.mins} min for ${meta.full})`]] : [[0, 'No timer'], [60, '1 min per question'], [36, '36 sec per question']];
  let authHooked = false;
  /* Level: 0 mixed, 1 beginner (basic questions first), 2 advanced (harder questions first) */
  const hasLv = pool.filter(q => q.lv >= 2).length >= 10 && pool.filter(q => q.lv === 1).length >= 10;
  const LVN = ['Mixed', 'Beginner', 'Advanced'];
  /* MDCAT (audit of 29 Dec 2026, items 5 and 6): questions this student has not met come first, then those met longest ago
     (jj_md_seen = {question ID: day number}); and a mock keeps the official share of easy, moderate and difficult questions
     in every section (meta.mix, e.g. [15, 70, 15]). */
  const seen = meta.md ? LS.get('jj_md_seen', {}) : null, sid = q => qid(q.q, q.o[q.a]).slice(3);
  const fresh = list => { const l = shuffle(list); return seen ? l.map(q => [seen[sid(q)] || 0, q]).sort((x, y) => x[0] - y[0]).map(x => x[1]) : l; };
  function byLv(list) {
    if (!opts.l) return fresh(list);
    const hard = q => q.lv >= 2;
    const a = fresh(list.filter(q => q.lv === 3)), b = fresh(list.filter(q => q.lv === 2)), c = fresh(list.filter(q => !hard(q)));
    return opts.l === 2 ? a.concat(b, c) : c.concat(fresh(b.concat(a)));
  }
  function byMix(list, k, want) {
    const out = []; [1, 2, 3].forEach((lv, i) => out.push(...fresh(list.filter(q => q.lv === lv)).slice(0, want[i])));
    return out.length < k ? out.concat(fresh(list.filter(q => !out.includes(q))).slice(0, k - out.length)) : out;
  }
  function pick(n) {
    if (!ex) return shuffle(byLv(pool).slice(0, n));
    if (meta.seq && n >= meta.full) return pool.slice().sort((x, y) => x.no - y.no);   // a past or sample paper: every question, in the paper's own order
    // Largest-remainder split of n over the sections in their official weights, with at least one question per section.
    const tot = ex.reduce((s, a) => s + a.n, 0), quota = ex.map(a => n * a.n / tot);
    const k = quota.map(x => Math.max(1, Math.floor(x)));
    let sum = k.reduce((s, x) => s + x, 0);
    while (sum > n) { let j = -1; k.forEach((x, i) => { if (x > 1 && (j < 0 || x - quota[i] > k[j] - quota[j])) j = i; }); if (j < 0) break; k[j]--; sum--; }
    while (sum < n) { let j = 0; k.forEach((x, i) => { if (quota[i] - x > quota[j] - k[j]) j = i; }); k[j]++; sum++; }
    let out = [], cum = 0, eas = 0, dif = 0;
    ex.forEach((a, i) => {
      if (meta.mix && !opts.l) {   // running totals, so the whole paper has the exact share and every section is as near to it as whole questions allow
        cum += k[i]; const e = Math.round(cum * meta.mix[0] / 100) - eas, h = Math.round(cum * meta.mix[2] / 100) - dif; eas += e; dif += h;
        out = out.concat(byMix(pool.filter(q => q.g === a.name), k[i], [e, k[i] - e - h, h])); return;
      }
      out = out.concat(byLv(pool.filter(q => q.g === a.name)).slice(0, k[i])); });
    return meta.seq ? out.sort((x, y) => x.no - y.no) : shuffle(out);
  }

  function setup() {
    stop(); practice && practice.classList.remove('hide');
    mount.innerHTML = `<div class="panel"><h2>${ex ? (meta.seq ? 'Take this paper' : meta.practice ? 'MCQ practice' : 'Mock test') : 'Take a test'}</h2>
      <p class="note">${ex && meta.pnote ? esc(meta.pnote) : ex && meta.practice ? `This is MCQ practice, not a mock of the paper: the real paper is mostly written. Questions are drawn from every part of the syllabus; the full set is ${meta.full} MCQs in ${meta.mins} minutes.` : ex ? `Questions are drawn from every part of the syllabus. Section weights follow the official pattern where the examining body publishes one; otherwise they are our estimate for practice. The full mock is ${meta.full} MCQs in ${meta.mins} minutes.` : `Questions are picked at random${meta.mixed ? ' from all topics of this subject' : ' from this topic'}.`} At the end you get your score, a topic-wise analysis and every correct answer.</p>
      <div class="label" id="lbn">Number of questions</div>
      <div class="choice" role="group" aria-labelledby="lbn" data-k="n">${counts.map(n => `<button type="button" data-v="${n}" aria-pressed="${n === opts.n}">${ex && n === meta.full ? n + (meta.seq ? ' (full paper)' : meta.practice ? ' (full set)' : ' (full mock)') : n === pool.length && n > 100 ? 'All' : n}</button>`).join('')}</div>
      ${hasLv ? `<div class="label" id="lbl">Level</div>
      <div class="choice" role="group" aria-labelledby="lbl" data-k="l">${[[0, meta.mix ? `Official mix: ${meta.mix[0]}% easy, ${meta.mix[1]}% moderate, ${meta.mix[2]}% difficult` : 'Mixed (like the real paper)'], [1, 'Beginner'], [2, 'Advanced']].map(([v, t]) => `<button type="button" data-v="${v}" aria-pressed="${v === opts.l}">${t}</button>`).join('')}</div>
      <p class="note" style="margin-top:-4px">Beginner: basic questions first. Advanced: harder questions first (reasoning, figures, close options); basic ones fill a gap only where the bank has too few.</p>` : ''}
      <div class="label" id="lbt">Timer</div>
      <div class="choice" role="group" aria-labelledby="lbt" data-k="t">${timers.map(([v, l]) => `<button type="button" data-v="${v}" aria-pressed="${v === opts.t}">${l}</button>`).join('')}</div>
      ${ex && meta.md ? `<div class="label" id="lbm">How to answer</div>
      <div class="choice" role="group" aria-labelledby="lbm" data-k="m">${[[0, 'On the question'], [1, 'OMR sheet, pencil'], [2, 'OMR sheet, pen']].map(([v, t]) => `<button type="button" data-v="${v}" aria-pressed="${v === opts.m}">${t}</button>`).join('')}</div>
      <p class="note" style="margin-top:-4px">OMR sheet: read the question above and fill the bubble on a separate answer sheet below, as in the hall. With a pen a filled bubble cannot be changed.</p>` : ''}
      <div class="btns"><button class="btn red" type="button" id="tStart">Start test</button></div>
      ${meta.md ? '<p class="note">Questions you have not met before come first. Your answers are saved in this browser after every tap, so a closed page or a flat battery does not lose them.</p>' : ''}
      <p class="note" id="tLogin" style="margin-top:12px"></p></div>`;
    const sv = loadRun();
    if (sv) mount.insertAdjacentHTML('afterbegin', `<div class="warn" id="tResume"><b>You have an unfinished test here</b> (${sv.ans.filter(x => x >= 0).length} of ${sv.qs.length} answered${sv.over ? '; its time ran out while you were away' : sv.limit ? ', ' + fmtTime(sv.limit - (Date.now() - sv.t0) / 1000) + ' left' : ''}).
      <div class="btns" style="margin-top:10px"><button type="button" class="btn red" id="tRes">${sv.over ? 'See the result' : 'Resume it'}</button><button type="button" class="btn ghost" id="tDis">Discard it</button></div></div>`);
    if (sv) { $('#tRes', mount).onclick = () => resume(sv); $('#tDis', mount).onclick = () => { clearRun(); $('#tResume', mount).remove(); }; }
    $$('.choice', mount).forEach(g => g.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      opts[g.dataset.k] = +b.dataset.v;
      $$('button', g).forEach(x => x.setAttribute('aria-pressed', x === b));
    }));
    $('#tStart', mount).onclick = () => start(pick(opts.n));
    const hook = u => { const p = $('#tLogin', mount); if (p) p.innerHTML = u ? `Logged in as ${esc(u.name)}. Your result will be saved.` : `<a href="${ROOT}login.html" class="jj-login">Log in</a> to save your results and track progress. You can also test without an account.`; };
    if (!authHooked) { authHooked = true; Store.onAuth(hook); } else hook(Store.user);
  }

  // audit J30: an unfinished test is kept in this browser (order, answers, position, timer) so it can be resumed after leaving the page
  const RUNKEY = 'jj_run_' + location.pathname;
  function saveRun() { try { if (tick) localStorage.setItem(RUNKEY, JSON.stringify({qs, ans, idx, t0, limit, l: opts.l, m: opts.m, qt, ts: Date.now()})); } catch (e) {} }
  function clearRun() { try { localStorage.removeItem(RUNKEY); } catch (e) {} }
  function loadRun() {
    try {
      const s = JSON.parse(localStorage.getItem(RUNKEY) || 'null');
      if (!s || !Array.isArray(s.qs) || !s.qs.length) return null;
      if (Date.now() - s.ts > 3 * 864e5) { clearRun(); return null; }   // older than three days
      if (s.limit && Date.now() - s.t0 > s.limit * 1000) { if (!s.ans.some(x => x >= 0)) { clearRun(); return null; } s.over = 1; }   // the time ran out while the page was closed: the answers given are still marked
      return s;
    } catch (e) { return null; }
  }
  function resume(s) {
    qs = s.qs; ans = s.ans; idx = s.idx || 0; t0 = s.t0; limit = s.limit || 0; opts.l = s.l || 0; opts.m = s.m || 0; qt = s.qt || new Array(qs.length).fill(0); cur = -1; confirming = false;
    if (s.over) { tick = setInterval(() => {}, 36e5); finish(true); return; }
    practice && practice.classList.add('hide');
    addEventListener('beforeunload', guard);
    tick = setInterval(() => { timer(); }, 1000);
    show('q'); mount.scrollIntoView({block: 'start'});
  }
  function start(list) {
    qs = list.map(q => mixOpts(q, meta.ur)); ans = new Array(qs.length).fill(-1); idx = 0; t0 = Date.now(); qt = new Array(qs.length).fill(0); cur = -1; confirming = false;
    // exam timing: the official minutes for a full set (a rounded pace times the count gave e.g. 88:12 for 88 minutes), a matching share for a shorter set
    limit = opts.t ? (ex && opts.t === meta.pace ? Math.round(meta.mins * 60 * qs.length / meta.full) : opts.t * qs.length) : 0;
    practice && practice.classList.add('hide');
    addEventListener('beforeunload', guard);
    tick = setInterval(timer, 1000);
    show(); saveRun(); mount.scrollIntoView({block: 'start'});
    ga('test_start', {test_type: ex ? (meta.practice ? 'mcq_practice' : 'mock') : 'topic_test', test_name: String(meta.title || '').slice(0, 100), questions: qs.length});
  }
  // time spent on each question: counted up at every move, while the page is in view
  let qt = [], cur = -1, curT = 0;
  function lap(next) { const n = Date.now(); if (cur >= 0 && cur < qt.length) qt[cur] += Math.max(0, n - curT); curT = n; cur = next; }
  addEventListener('pagehide', () => { if (tick) { lap(cur); saveRun(); } });
  document.addEventListener('visibilitychange', () => { if (!tick) return; if (document.hidden) { lap(-1); saveRun(); } else { curT = Date.now(); cur = idx; } });
  function stop() { clearInterval(tick); tick = null; removeEventListener('beforeunload', guard); }
  function timer() {
    const el = $('.timer', mount), used = (Date.now() - t0) / 1000;
    if (!el) return;
    if (limit) { el.textContent = fmtTime(limit - used) + ' left'; if (used >= limit) finish(true); }
    else el.textContent = fmtTime(used);
  }
  // audit J34: the student chooses whether a test moves on by itself after an answer; keyboard focus follows the question
  let auto = true; try { auto = localStorage.getItem('jj_autoadv') !== '0'; } catch (e) {}
  function show(focus) {
    lap(idx); saveRun();
    if (opts.m) return showOmr(focus);
    const q = qs[idx], done = ans.filter(a => a >= 0).length;
    mount.innerHTML = `<div class="panel" ${meta.ur ? 'lang="ur"' : ''}>
      <div class="tbar"><span role="status">Question ${idx + 1} of ${qs.length}</span><label class="autoadv"><input type="checkbox" data-auto ${auto ? 'checked' : ''}> Next question after I answer</label><span class="timer" aria-live="off"></span></div>
      <div class="prog"><i style="width:${(done / qs.length) * 100}%"></i></div>
      ${meta.mixed && (q.g || q.t) ? `<p class="note">${esc(q.g || q.t)}</p>` : ''}
      <div class="qn" tabindex="-1"><span class="no">${idx + 1}.</span><span dir="auto">${esc(q.q)}</span></div>
      ${q.img ? `<img class="qimg" src="${esc(q.img)}" alt="Diagram for this question">` : ''}
      <div class="opts">${q.o.map((o, i) => `<button type="button" class="opt ${ans[idx] === i ? 'sel' : ''}" aria-pressed="${ans[idx] === i}" data-i="${i}"><span class="bub">${L[i]}</span><span dir="auto">${esc(o)}</span></button>`).join('')}</div>
      <div class="navrow"><button type="button" class="btn ghost" data-act="prev" ${idx ? '' : 'disabled'}>Previous</button>
      <button type="button" class="btn" data-act="next" ${idx < qs.length - 1 ? '' : 'disabled'}>Next</button></div>
      <div class="navrow" style="align-items:center"><span class="note">${done} of ${qs.length} answered</span><button type="button" class="btn red" data-act="submit">Submit test</button></div>
      ${confirming ? `<div class="warn">You have ${qs.length - done} unanswered question${qs.length - done === 1 ? '' : 's'}. Submit anyway?
        <div class="btns" style="margin-top:10px"><button type="button" class="btn red" data-act="yes">Yes, submit</button><button type="button" class="btn ghost" data-act="no">Keep going</button></div></div>` : ''}
      <details style="margin-top:16px"><summary>Jump to a question</summary>
      <div class="palette">${qs.map((_, i) => `<button type="button" data-go="${i}" class="${ans[i] >= 0 ? 'a' : ''} ${i === idx ? 'cur' : ''}" aria-label="Question ${i + 1}">${i + 1}</button>`).join('')}</div></details></div>`;
    timer();
    if (focus === 'q') { const h = $('.qn', mount); h && h.focus({preventScroll: true}); }
    else if (focus === 'sel') { const s = $('.opt.sel', mount); s && s.focus({preventScroll: true}); }
  }
  /* OMR practice (MDCAT, item 13): the question booklet above, one answer sheet for all questions below. The sheet is drawn once. */
  function showOmr(focus) {
    const q = qs[idx], pen = opts.m === 2;
    if (!$('.omr', mount)) {
      mount.innerHTML = `<div class="panel"><div class="tbar"><span role="status" class="omrst"></span><span class="timer" aria-live="off"></span></div><div class="omrq"></div>
        <h3 class="omrh">Answer sheet <small>(${pen ? 'pen: a filled bubble stays' : 'pencil: tap again to change'})</small></h3><p class="note omrm" role="status"></p>
        <div class="omr" tabindex="0" aria-label="Answer sheet">${qs.map((x, i) => `<div class="omrr" role="group" aria-label="Row ${i + 1}"><b>${i + 1}</b>${x.o.map((_, j) => `<button type="button" data-bub="${i}:${j}" aria-pressed="${ans[i] === j}" aria-label="Row ${i + 1}, ${L[j]}">${L[j]}</button>`).join('')}</div>`).join('')}</div>
        <div class="navrow" style="align-items:center"><span class="note omrn"></span><button type="button" class="btn red" data-act="submit">Submit test</button></div><div class="omrc"></div></div>`;
    }
    $('.omrst', mount).textContent = `Question ${idx + 1} of ${qs.length}`;
    $('.omrq', mount).innerHTML = `${q.g ? `<p class="note">${esc(q.g)}</p>` : ''}<div class="qn" tabindex="-1"><span class="no">${idx + 1}.</span><span dir="auto">${esc(q.q)}</span></div>${q.img ? `<img class="qimg" src="${esc(q.img)}" alt="Diagram for this question">` : ''}
      <ol type="A" class="omro">${q.o.map(o => `<li dir="auto">${esc(o)}</li>`).join('')}</ol>
      <div class="navrow"><button type="button" class="btn ghost" data-act="prev" ${idx ? '' : 'disabled'}>Previous</button><button type="button" class="btn ghost" data-act="row">Row ${idx + 1}</button><button type="button" class="btn" data-act="next" ${idx < qs.length - 1 ? '' : 'disabled'}>Next</button></div>`;
    const done = ans.filter(a => a >= 0).length;
    $('.omrn', mount).textContent = `${done} of ${qs.length} rows filled`;
    $('.omrc', mount).innerHTML = confirming ? `<div class="warn">${qs.length - done} row${qs.length - done === 1 ? ' is' : 's are'} empty. Submit anyway?<div class="btns" style="margin-top:10px"><button type="button" class="btn red" data-act="yes">Yes, submit</button><button type="button" class="btn ghost" data-act="no">Keep going</button></div></div>` : '';
    timer();
    if (focus === 'q') { const h = $('.qn', mount); h && h.focus({preventScroll: true}); }
  }
  mount.addEventListener('click', e => {
    const b = tick && e.target.closest('[data-bub]'); if (!b) return;
    const [i, j] = b.dataset.bub.split(':').map(Number), m = $('.omrm', mount);
    if (opts.m === 2 && ans[i] >= 0) { m.textContent = `Row ${i + 1} is already filled with ${L[ans[i]]}. A pen mark cannot be changed.`; return; }
    ans[i] = ans[i] === j ? -1 : j;
    $$('button', b.parentElement).forEach((x, k) => x.setAttribute('aria-pressed', ans[i] === k));
    m.textContent = ans[i] < 0 ? `Row ${i + 1} is empty again.` : `Row ${i + 1}: ${L[j]} filled.`; $('.omrn', mount).textContent = `${ans.filter(a => a >= 0).length} of ${qs.length} rows filled`; saveRun();
  });
  // QA of 1 Jan 2027: the pending automatic move is cancelled by any other tap, by submitting and by the switch, and it only ever
  // leaves the question that was answered (Previous used to jump forward again).
  let adv = 0; const noAdv = () => { clearTimeout(adv); adv = 0; };
  mount.addEventListener('change', e => { if (e.target.matches('[data-auto]')) { noAdv(); auto = e.target.checked; try { localStorage.setItem('jj_autoadv', auto ? '1' : '0'); } catch (x) {} } });
  mount.addEventListener('click', e => {
    if (!tick) return;
    const o = e.target.closest('.opt'), b = e.target.closest('[data-act],[data-go]');
    if (o) { noAdv(); ans[idx] = +o.dataset.i; show('sel'); if (auto && idx < qs.length - 1) { const at = idx, set = qs; adv = setTimeout(() => { adv = 0; if (tick && auto && qs === set && idx === at && ans[at] >= 0) { idx++; show('q'); } }, 350); } return; }
    if (!b) return;
    noAdv();
    if (b.dataset.go) { idx = +b.dataset.go; confirming = false; show('q'); return; }
    const act = b.dataset.act;
    if (act === 'row') { const s = $('.omr', mount), r = s.children[idx]; s.scrollTop = r.offsetTop - s.offsetTop - s.clientHeight / 3; return; }
    if (act === 'prev' && idx) idx--;
    if (act === 'next' && idx < qs.length - 1) idx++;
    if (act === 'submit') { if (ans.includes(-1)) confirming = true; else return finish(); }
    if (act === 'yes') return finish();
    if (act === 'no') confirming = false;
    show(act === 'prev' || act === 'next' ? 'q' : '');
  });

  async function finish(timeUp) {
    let secs = Math.round((Date.now() - t0) / 1000); if (limit) secs = Math.min(secs, limit);
    noAdv(); lap(-1); stop(); clearRun();
    let nw = 0;
    if (seen) { const day = Math.floor(Date.now() / 864e5); qs.forEach(q => { const k = sid(q); if (!seen[k]) nw++; seen[k] = day; }); LS.set('jj_md_seen', seen); }
    const correct = qs.filter((q, i) => ans[i] === q.a).length, skipped = ans.filter(a => a < 0).length, wrong = qs.length - correct - skipped;
    const raw = Math.round((correct / qs.length) * 100);
    // With negative marking the exam-style score is the headline; the raw count is shown under it.
    const net = meta.neg ? Math.max(0, correct - wrong * meta.neg) : correct, netR = Math.round(net * 100) / 100;
    const pct = meta.neg ? Math.round(net / qs.length * 1000) / 10 : raw;
    const wrongQs = qs.filter((q, i) => ans[i] !== q.a);
    const byTopic = breakdown(qs, ans, 't', meta.title), byArea = ex ? breakdown(qs, ans, 'g', meta.title) : null;
    const r = {title: meta.title + (opts.l ? ` · ${LVN[opts.l]}` : ''), subject: meta.subject, url: meta.path || '', total: qs.length, correct, wrong, skipped, pct, secs, ts: Date.now(), ...(meta.neg ? {net: netR, raw} : {}),
      topics: byTopic.map(x => ({t: x.name, u: x.tu, s: x.nu, n: x.n, c: x.c, a: x.a}))};
    const areaLink = x => `<a href="${esc(meta.path ? ROOT + meta.path : '')}#area-${esc(x.gid)}">Topics and notes</a>`;
    const analysis = `<h3 style="margin-top:26px">${byArea ? 'Syllabus-wise analysis' : 'Topic-wise analysis'}</h3>
      <p class="note">${focusNote(byArea || byTopic, byArea ? 'sections' : 'topics')}</p>
      ${byArea ? analysisTable(byArea, 'Syllabus area', areaLink) + `<details style="margin-top:14px"><summary>Topic-wise analysis (${byTopic.length} topics)</summary>${analysisTable(byTopic, 'Topic', topicLinks)}</details>` : analysisTable(byTopic, 'Topic', topicLinks)}`;
    last = {r, wrongQs, given: ans.slice(), list: qs};
    mount.innerHTML = `<div class="panel" ${meta.ur ? 'lang="ur"' : ''}>
      <p class="label">${timeUp ? 'Time is up. ' : ''}Your result: ${esc(meta.title)}</p>
      <div class="big">${netR}/${qs.length}</div>
      <p style="font-size:20px;font-weight:600;margin-top:6px">${pct}% · ${pct >= 80 ? 'Excellent work.' : pct >= 60 ? 'Good, keep practising.' : pct >= 40 ? 'Fair. Review the answers below.' : 'Keep going. Practice makes it stick.'}</p>
      <div class="stats"><div class="stat"><b style="color:var(--ok)">${correct}</b><span>Correct</span></div><div class="stat"><b style="color:var(--omr)">${wrong}</b><span>Wrong</span></div><div class="stat"><b>${skipped}</b><span>Skipped</span></div><div class="stat"><b>${fmtTime(secs)}</b><span>Time taken</span></div></div>
      ${meta.neg ? `<p class="negline">Exam-style score with negative marking: ${correct} correct − ${wrong} wrong × ${meta.neg} = ${correct - wrong * meta.neg < 0 ? `${Math.round((correct - wrong * meta.neg) * 100) / 100}, counted as <b>0/${qs.length} (0%)</b>` : `<b>${netR}/${qs.length} (${pct}%)</b>`}. Skipped questions lose nothing. Without negative marking: ${correct}/${qs.length} (${raw}%).</p>` : ''}
      ${meta.pass ? `<p class="negline">Qualifying mark ${meta.pass}%: <b class="${pct >= meta.pass ? 'c' : 'w'}">${pct >= meta.pass ? 'passed' : 'not yet'}</b>.</p>` : ''}
      <div data-mdw></div>
      <p class="note" id="saveMsg">Saving…</p>
      <div class="btns"><button type="button" class="btn red" data-r="again">New test</button>
      ${wrongQs.length ? `<button type="button" class="btn" data-r="mistakes">Retest ${wrongQs.length} wrong or skipped</button>` : ''}
      <button type="button" class="btn ghost" data-r="setup">Change settings</button></div>
      ${analysis}
      <h3 style="margin-top:26px">Review answers</h3>
      ${qs.map((q, i) => { const g = ans[i]; return `<div class="rv"><div class="qn"><span class="no">${i + 1}.</span><span dir="auto">${esc(q.q)}</span></div>${q.img ? `<img class="qimg" src="${esc(q.img)}" alt="Diagram for this question" loading="lazy">` : ''}
        <div dir="auto">${g < 0 ? `<span class="y">Not answered</span><br><span class="k">Correct: ${L[q.a]}) ${esc(q.o[q.a])}</span>` : g === q.a ? `<span class="k">✓ ${L[g]}) ${esc(q.o[g])}</span>` : `<span class="y">✗ Your answer: ${L[g]}) ${esc(q.o[g])}</span><br><span class="k">Correct: ${L[q.a]}) ${esc(q.o[q.a])}</span>`}${q.ex ? `<div class="note">Explanation: ${esc(q.ex)}</div>` : ''}${q.ref ? `<div class="note">Reference: ${esc(q.ref)}</div>` : ''}</div></div>`; }).join('')}
      </div>`;
    mount.scrollIntoView({block: 'start'});
    document.dispatchEvent(new CustomEvent('jj:testdone', {detail: {qs, ans, mount, title: meta.title, meta, r, secs, qt: qt.slice(), omr: opts.m, lvl: opts.l, fresh: nw, timeUp: !!timeUp}}));
    ga('test_complete', {test_type: ex ? (meta.practice ? 'mcq_practice' : 'mock') : 'topic_test', test_name: String(meta.title || '').slice(0, 100), questions: qs.length, answered: qs.length - skipped, score_pct: pct, time_up: timeUp ? 1 : 0});
    if (qs.length - skipped) ga('mcq_attempt', {mode: 'test', value: qs.length - skipped});
    const sm = $('#saveMsg', mount);
    if (Store.user) {
      try { await Store.save(r); sm.textContent = 'Saved to My results.'; sm.innerHTML += ` <a href="${ROOT}account.html">See all results</a>`; }
      catch (e) { sm.textContent = 'Could not save this result: ' + friendly(e); }
    } else {
      SS.set('jj_pending', JSON.stringify(r));
      sm.innerHTML = `<a href="${ROOT}login.html" class="jj-login">Log in or sign up</a> to save this result and track your progress.`;
    }
  }
  mount.addEventListener('click', e => {
    const b = e.target.closest('[data-r]'); if (!b || tick) return;
    if (b.dataset.r === 'again') start(pick(opts.n));
    if (b.dataset.r === 'mistakes' && last) start(shuffle(last.wrongQs));
    if (b.dataset.r === 'setup') { setup(); mount.scrollIntoView({block: 'start'}); }
  });
  mount.addEventListener('click', e => { if (e.target.closest('.jj-login')) { e.preventDefault(); goLogin(); } });
  setup();
}

const tm = $('#testmount');
if (tm) {
  const D = tm.dataset;
  const meta = {title: D.title, subject: D.subject, ur: D.ur === '1', mixed: !!D.src, path: D.path, practice: D.practice === '1', pnote: D.pnote || '', md: /^(mdcat\/|exams\/mdcat|mcqs\/mdcat)/.test(D.path || '')};
  const fail = () => { tm.innerHTML = '<p class="notice">Could not load the questions. Please check your internet connection and refresh the page.</p>'; };
  if (D.src) {
    tm.innerHTML = '<p class="note">Loading questions…</p>';
    fetch(D.src).then(r => r.json()).then(d => {
      if (d.areas) {  // exam mock: questions grouped by syllabus area
        Object.assign(meta, {areas: d.areas.map(a => ({name: a.name, n: a.n})), full: d.full, mins: d.mins, pace: Math.round(d.mins * 60 / d.full), neg: d.neg || 0, pass: d.pass || 0, seq: d.seq || 0, mix: d.mix || null, w: d.w || null});
        Test(tm, d.areas.flatMap(a => a.qs.map(([q, o, a2, ti, ex, ref, lv, keep, no, ty]) => { const t = d.topics[ti]; return {q, o, a: a2, ex: ex || '', ref: ref || '', lv: lv || 1, ty: ty || '', keep: keep || 0, no: no || 0, g: a.name, gid: a.id, t: t[0], tu: t[1], nu: t[2]}; })), meta);
      } else {
        Test(tm, d.topics.flatMap(t => { const tu = t.url || ('mcqs/' + d.slug + '/' + t.slug + '.html'); return t.qs.map(([q, o, a, img, ex, ref, keep]) => ({q, o, a, img: img ? ROOT + 'assets/img/maths/' + img : '', ex: ex || '', ref: ref || '', keep: keep || 0, t: t.name, tu, nu: t.notes ? tu.replace(/\.html$/, '-notes.html') : ''})); }), meta);
      }
    }).catch(fail);
  } else {
    const pool = $$('#qlist .mcq').map(m => ({lv: +m.dataset.lv || 1, ex: m.dataset.ex || '', ref: m.dataset.ref || '', img: ($('.qimg', m) || {}).src || '', q: $('.qn span[dir]', m).textContent, o: $$('.opt span[dir]', m).map(x => x.textContent), a: +m.dataset.a, t: m.dataset.t || D.topic, tu: m.dataset.tu || D.path, nu: D.notes || ''}));
    pool.length ? Test(tm, pool, meta) : fail();
  }
  $$('[data-open-test]').forEach(b => b.addEventListener('click', () => tm.scrollIntoView({block: 'start'})));
}

/* ---------- Login / sign up ---------- */
// Count sign-ups and log-ins in Google Analytics (Reports → Engagement → Events: sign_up, login). Only the event and
// the method are sent, never a name or email. Waits up to 0.8 s so the event leaves before the page changes.
const track = (ev, p) => new Promise(res => {
  if (typeof window.gtag !== 'function') return res();
  const t = setTimeout(res, 800);
  try { gtag('event', ev, Object.assign({transport_type: 'beacon', event_callback: () => { clearTimeout(t); res(); }}, p || {})); } catch (e) { res(); }
});
const lm = $('#loginmount');
if (lm) {
  let tab = 'in';
  const after = async () => {
    const p = SS.get('jj_pending');
    if (p) { try { await Store.save(JSON.parse(p)); } catch (e) {} SS.set('jj_pending', ''); }
    const back = SS.get('jj_return'); SS.set('jj_return', '');
    location.href = back && back.indexOf('login') < 0 ? back : ROOT + 'account.html';
  };
  const draw = () => {
    lm.innerHTML = `${previewNote()}${SS.get('jj_cf_go') ? '<p class="notice"><b>Your community post has not been sent yet.</b> Log in or register free, and it goes on by itself. What you wrote is kept.</p>' : ''}<div class="tabs" role="tablist"><button type="button" role="tab" data-t="in" aria-selected="${tab === 'in'}">Log in</button><button type="button" role="tab" data-t="up" aria-selected="${tab === 'up'}">Sign up</button></div>
      <form class="f" id="lf" novalidate>
        ${tab === 'up' ? '<label>Your name<input id="fName" autocomplete="name" required></label>' : ''}
        <label>Email<input id="fEmail" type="email" autocomplete="email" required></label>
        <label>Password<input id="fPw" type="password" autocomplete="${tab === 'up' ? 'new-password' : 'current-password'}" minlength="6" required></label>
        <p class="msg" id="fMsg" role="status"></p>
        <button class="btn red" type="submit">${tab === 'up' ? 'Create free account' : 'Log in'}</button>
        <button class="btn ghost" type="button" id="fGoogle">Continue with Google</button>
        ${tab === 'in' ? '<button class="btn ghost" type="button" id="fReset" style="border:0;text-decoration:underline">Forgot password?</button>' : ''}
      <p class="note">By signing up or logging in you accept our <a href="${ROOT}terms.html">terms and disclaimer</a> and <a href="${ROOT}privacy.html">privacy policy</a>.</p></form>`;
    const msg = (t, ok) => { const m = $('#fMsg'); m.textContent = t; m.classList.toggle('ok', !!ok); };
    $$('[data-t]', lm).forEach(b => b.onclick = () => { tab = b.dataset.t; draw(); });
    $('#lf').onsubmit = async e => {
      e.preventDefault();
      const em = $('#fEmail').value, pw = $('#fPw').value;
      if (!em || !pw) return msg('Please enter your email and password.');
      msg('Please wait…', true);
      try { tab === 'up' ? await Store.signUp($('#fName').value.trim(), em, pw) : await Store.signIn(em, pw); await track(tab === 'up' ? 'sign_up' : 'login', {method: 'email'}); after(); }
      catch (err) { msg(friendly(err)); }
    };
    $('#fGoogle').onclick = async () => { try { await Store.google(); await track('login', {method: 'Google'}); after(); } catch (err) { msg(friendly(err)); } };
    const r = $('#fReset');
    r && (r.onclick = async () => {
      const em = $('#fEmail').value; if (!em) return msg('Type your email above first, then tap Forgot password.');
      try { await Store.reset(em); msg('Password reset email sent. Please check your inbox.', true); } catch (err) { msg(friendly(err)); }
    });
  };
  draw();
  Store.onAuth(() => { if (fbFailed && !lm.querySelector('.notice')) lm.insertAdjacentHTML('afterbegin', previewNote()); });   // Firebase gave up after the form was drawn
  Store.onAuth(u => { if (u && !lm.dataset.busy) { lm.dataset.busy = 1; /* already logged in */ lm.insertAdjacentHTML('afterbegin', `<p class="notice">You are logged in as ${esc(u.name)}. <a href="${ROOT}account.html">Go to My results</a></p>`); } });
}

/* ---------- My results ---------- */
let confirmDelete = false;
async function deleteAccount() {
  if (Store.mode !== 'firebase' || !fb) { const u = Store.user; ['jj_res_', 'jj_eng_', 'jj_gre_', 'jj_mdp_', 'jj_career_'].forEach(k => localStorage.removeItem(k + u.uid)); ['jj_gre_p', 'jj_md_p', 'jj_md_seen', 'jj_mdcat', 'jj_career'].forEach(k => localStorage.removeItem(k)); await Store.signOut(); return; }
  const s = fb.fs, uid = fb.au.currentUser.uid;
  for (;;) {   // results in batches
    const snap = await s.getDocs(s.query(s.collection(fb.db, 'users', uid, 'results'), s.limit(200)));
    if (snap.empty) break;
    await Promise.all(snap.docs.map(d => s.deleteDoc(d.ref)));
  }
  await s.deleteDoc(s.doc(fb.db, 'users', uid, 'english', 'progress')).catch(() => {});
  await s.deleteDoc(s.doc(fb.db, 'users', uid, 'gre', 'progress')).catch(() => {}); localStorage.removeItem('jj_gre_p');
  await s.deleteDoc(s.doc(fb.db, 'users', uid, 'mdcat', 'progress')).catch(() => {}); ['jj_md_p', 'jj_md_seen', 'jj_mdcat'].forEach(k => localStorage.removeItem(k));
  await s.deleteDoc(s.doc(fb.db, 'alerts', uid)).catch(() => {});
  await s.deleteDoc(s.doc(fb.db, 'users', uid, 'career', 'profile')).catch(() => {}); await s.deleteDoc(s.doc(fb.db, 'jobalerts', uid)).catch(() => {}); localStorage.removeItem('jj_career');
  // Justujuu Community: follows, notifications, saved list and posts still waiting go; published posts stay under the username (see the privacy page)
  for (const c of ['cffollows', 'cfnotes', 'cfsubs']) { try { const d = await s.getDocs(s.query(s.collection(fb.db, c), s.where('uid', '==', uid))); await Promise.all(d.docs.map(x => s.deleteDoc(x.ref).catch(() => {}))); } catch (e) {} }
  await s.deleteDoc(s.doc(fb.db, 'users', uid, 'community', 'state')).catch(() => {});
  await s.deleteDoc(s.doc(fb.db, 'cfmembers', uid)).catch(() => {});
  await s.deleteDoc(s.doc(fb.db, 'users', uid)).catch(() => {});
  await fb.auth.deleteUser(fb.au.currentUser);
}
/* Dashboard (owner, 24 Dec 2026, item 11): syllabus completion by subject (topics tested, from data/syllabus.json),
   weak areas, revision targets for today and this week, and progress over time. */
async function dashboard(box, rs) {
  if (!box) return;
  const day = 864e5, now = Date.now(), wk = rs.filter(r => now - r.ts < 7 * day), pw = rs.filter(r => now - r.ts >= 7 * day && now - r.ts < 14 * day);
  const avg = a => a.length ? Math.round(a.reduce((x, r) => x + r.pct, 0) / a.length) : null;
  const rev = LS.get('jj_rev', {}), today = new Date().toISOString().slice(0, 10), due = Object.values(rev).filter(x => x.due && x.due <= today).length;
  const tp = new Map();
  rs.forEach(r => (r.topics || []).forEach(x => { const e = tp.get(x.t) || {name: x.t, c: 0, a: 0, u: x.u, s: x.s}; e.c += x.c; e.a += x.a == null ? x.n : x.a; tp.set(x.t, e); }));
  const weak = [...tp.values()].filter(x => x.a >= MINJ && x.c / x.a < 0.6).sort((a, b) => a.c / a.a - b.c / b.a).slice(0, 6);
  const last = rs.slice(0, 20).reverse();
  const trend = last.length >= 2 ? `<div class="spark" aria-label="Your last ${last.length} test scores, oldest first">${last.map(r => `<i style="height:${Math.max(4, r.pct)}%" title="${esc(fmtDate(r.ts))}: ${r.pct}%"></i>`).join('')}</div>` : '';
  const a1 = avg(rs.slice(0, 10)), a0 = avg(rs.slice(10, 20));
  let html = `<div class="dash"><div class="dcard"><h3>📅 This week</h3><p><b>${wk.length}</b> test${wk.length === 1 ? '' : 's'}${avg(wk) != null ? `, average <b>${avg(wk)}%</b>` : ''}${pw.length ? ` <span class="note">(last week: ${pw.length} test${pw.length === 1 ? '' : 's'}${avg(pw) != null ? ', ' + avg(pw) + '%' : ''})</span>` : ''}</p>
      <p class="note">Target: at least 5 tests a week, one of them a full mock.</p></div>
    <div class="dcard"><h3>🔁 Revise today</h3><p>${due ? `<b>${due}</b> question${due === 1 ? '' : 's'} from your mistakes ${due === 1 ? 'is' : 'are'} due.` : 'No mistakes are due today.'}</p><div class="btns"><a class="btn" href="${ROOT}revision.html">My revision</a></div></div>
    <div class="dcard"><h3>📈 Progress</h3>${a1 != null ? `<p>Last ${Math.min(10, rs.length)} tests: <b>${a1}%</b>${a0 != null ? ` (the 10 before: ${a0}% ${a1 > a0 ? '▲' : a1 < a0 ? '▼' : ''})` : ''}</p>` : '<p>Take a test to start tracking.</p>'}${trend}</div></div>`;
  html += weak.length ? `<h3 style="margin-top:24px">Weak areas to work on</h3><p class="note">Topics where you answered at least ${MINJ} questions and scored under 60%, weakest first.</p><ul class="weak">${weak.map(x => `<li><b>${esc(x.name)}</b> · ${Math.round(x.c / x.a * 100)}% ${x.u ? `<a href="${esc(ROOT + x.u)}">Practise</a>` : ''}${x.s ? ` · <a href="${esc(ROOT + x.s)}">Notes</a>` : ''}</li>`).join('')}</ul>` : '';
  box.innerHTML = html;
  try {
    const syl = await (await fetch(ROOT + 'data/syllabus.json')).json(), done = new Set();
    rs.forEach(r => (r.topics || []).forEach(x => { if (x.u) done.add(String(x.u).replace(/^\/+/, '').replace(/#.*/, '')); }));
    const rows = syl.map(([name, slug, paths]) => ({name, slug, n: paths.length, d: paths.filter(p => done.has(p)).length})).filter(x => x.d).sort((a, b) => b.d / b.n - a.d / a.n);
    if (rows.length) box.insertAdjacentHTML('beforeend', `<h3 style="margin-top:24px">Syllabus completion</h3><p class="note">Topics you have taken at least one test on, in each subject you have started.</p><div class="bars">${rows.map(x => { const p = Math.round(x.d / x.n * 100); return `<div class="bar"><span><a href="${ROOT}mcqs/${esc(x.slug)}.html">${esc(x.name)}</a></span><span class="tr"><i style="width:${p}%"></i></span><b>${x.d}/${x.n}</b></div>`; }).join('')}</div>`);
  } catch (e) {}
}
const am = $('#accountmount');
if (am) {
  Store.onAuth(async u => {
    if (!u) { am.innerHTML = `<p>Log in to see your saved test results.</p><div class="btns"><a class="btn red" href="${ROOT}login.html">Log in or sign up</a></div>`; return; }
    am.innerHTML = '<p class="note">Loading your results…</p>';
    let rs = [];
    try { rs = await Store.results(); } catch (e) { am.innerHTML = '<p class="notice">Could not load results: ' + esc(friendly(e)) + '</p>'; return; }
    const n = rs.length, done = r => r.total - (r.skipped || 0), qs = rs.reduce((s, r) => s + done(r), 0), cor = rs.reduce((s, r) => s + r.correct, 0);
    const best = n ? Math.max(...rs.map(r => r.pct)) : 0;
    const bySub = {};
    rs.forEach(r => { const b = bySub[r.subject] = bySub[r.subject] || {c: 0, t: 0}; b.c += r.correct; b.t += done(r); });
    am.innerHTML = `${previewNote()}<h2>Assalam-o-Alaikum, ${esc(u.name)}</h2><p class="note">${esc(u.email || '')}</p>
      <div class="stats"><div class="stat"><b>${n}</b><span>Tests taken</span></div><div class="stat"><b>${qs.toLocaleString()}</b><span>MCQs attempted</span></div>
      <div class="stat"><b>${qs ? Math.round(cor / qs * 100) : 0}%</b><span>Overall accuracy</span></div><div class="stat"><b>${best}%</b><span>Best score</span></div></div>
      <p class="cpnote">🧭 <a href="${ROOT}career.html"><b>My Career Profile</b></a>: your skills report and the government jobs that fit you.</p>
      <div id="dash"></div>
      ${n ? `<h3 style="margin-top:24px">Accuracy by subject</h3><div class="bars">${Object.entries(bySub).filter(([, b]) => b.t).sort((a, b) => b[1].t - a[1].t).map(([s, b]) => { const p = Math.round(b.c / b.t * 100); return `<div class="bar"><span>${esc(s)}</span><span class="tr"><i style="width:${p}%"></i></span><b>${p}%</b></div>`; }).join('')}</div>
      ${(() => {
        const tp = new Map();
        rs.forEach(r => (r.topics || []).forEach(x => { const e = tp.get(x.t) || {name: x.t, c: 0, n: 0, a: 0, tu: x.u, nu: x.s || ''}; e.c += x.c; e.n += x.n; e.a += x.a == null ? x.n : x.a; tp.set(x.t, e); }));
        const rows = sortAreas([...tp.values()]);
        return rows.length ? `<h3 style="margin-top:28px">Topic-wise performance</h3><p class="note">All your tests combined. ${focusNote(rows, 'topics')}</p>${analysisTable(rows, 'Topic', topicLinks)}` : '';
      })()}
      <h3 style="margin-top:28px">Test history</h3>
      <table class="stack"><thead><tr><th>Date</th><th>Test</th><th class="num">Score</th><th class="num">%</th><th class="num">Time</th></tr></thead>
      <tbody>${rs.map(r => `<tr><td data-l="Date">${fmtDate(r.ts)}</td><td data-l="Test"><a href="${esc(r.url ? (/^\//.test(r.url) ? r.url : ROOT + r.url) : '#')}">${esc(r.title)}</a></td><td class="num" data-l="Score">${r.net != null ? r.net : r.correct}/${r.total}</td><td class="num" data-l="Percent">${r.pct}%</td><td class="num" data-l="Time">${fmtTime(r.secs)}</td></tr>`).join('')}</tbody></table>`
      : `<p>You haven't taken a test yet. Pick a topic and tap <b>Take a test</b>.</p><div class="btns"><a class="btn red" href="${ROOT}mcqs.html">Browse MCQs</a></div>`}
      <div class="alertbox" data-alertbox="judicial"><h3>📩 Exam alerts</h3><p>Get an email when a judicial exam (Civil Judge, AD&amp;SJ, prosecutor) is announced.</p><div class="btns" data-alertui></div><p class="note" data-alertmsg></p></div>
      <h3 style="margin-top:28px">Your data</h3><p class="note">Download everything saved in your account, or delete your account and all its results and progress for good. Questions you asked on Ask Justujuu stay on the site under the first name you gave.</p>
      <div class="btns"><button class="btn ghost" type="button" id="mydata">⬇ Download my data</button><button class="btn ghost" type="button" id="delacc">Delete my account</button></div><p class="note" id="datamsg"></p>
      <div class="btns" style="margin-top:28px"><button class="btn ghost" type="button" id="logout">Log out</button></div>`;
    drawAlerts(am);
    dashboard($('#dash', am), rs);
    $('#mydata').onclick = async () => {
      const m = $('#datamsg'); m.textContent = 'Preparing…';
      try {
        const eng = await Store.engLoad().catch(() => null), gre = await Store.greLoad().catch(() => null);
        const com = {}; if (fb) for (const c of ['cfsubs', 'cffollows', 'cfnotes']) { try { com[c] = (await fb.fs.getDocs(fb.fs.query(fb.fs.collection(fb.db, c), fb.fs.where('uid', '==', u.uid)))).docs.map(d => ({id: d.id, ...d.data()})); } catch (e) {} }
        const blob = new Blob([JSON.stringify({account: {name: u.name, email: u.email}, community: com, results: rs, english: eng, gre: gre || LS.get('jj_gre_p', null), career: (await Store.careerLoad().catch(() => null)) || LS.get('jj_career', null), mdcat: (await Store.mdLoad().catch(() => null)) || LS.get('jj_md_p', null), revision: LS.get('jj_rev', {}), saved: LS.get('jj_saved', {}), exported: new Date().toISOString()}, null, 1)], {type: 'application/json'});
        const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'justujuu-my-data.json'; a.click(); m.textContent = 'Downloaded.';
      } catch (e) { m.textContent = 'Could not prepare the file: ' + friendly(e); }
    };
    $('#delacc').onclick = async () => {
      const m = $('#datamsg');
      if (!confirmDelete) { confirmDelete = true; m.innerHTML = '<b>This deletes your account, every saved result and your English progress. It cannot be undone.</b> Tap “Delete my account” again to confirm.'; return; }
      m.textContent = 'Deleting…';
      try { await deleteAccount(); m.textContent = 'Your account and data are deleted.'; setTimeout(() => { location.href = ROOT + 'index.html'; }, 1500); }
      catch (e) { m.textContent = e && e.code === 'auth/requires-recent-login' ? 'For your safety, please log out, log in again and then delete the account.' : 'Could not delete: ' + friendly(e); }
    };
    $('#logout').onclick = async () => { await Store.signOut(); location.href = ROOT + 'index.html'; };
  });
}

/* Error reports (owner's directions, 23 Dec 2026, item 9): saved in Firestore reports/ so the team sees them on the answer desk.
   revise.js also sends a copy to the Netlify form "report", so a report is never lost if Firebase is not reachable. */
async function fileReport(r) {
  for (let i = 0; i < 25 && !fb && !fbFailed && mode === 'firebase'; i++) await new Promise(ok => setTimeout(ok, 200));
  if (!fb) throw new Error('no-firebase');
  const s = fb.fs, cut = (x, n) => String(x || '').slice(0, n);
  await s.addDoc(s.collection(fb.db, 'reports'), {kind: r.kind === 'notes' ? 'notes' : 'mcq', q: cut(r.q, 1500), opts: cut(r.opts, 1500), ans: cut(r.ans, 500),
    page: cut(r.page, 300), ptitle: cut(r.ptitle, 200), topic: cut(r.topic, 200), problem: cut(r.problem, 1500), name: cut(r.name, 60), at: s.serverTimestamp(), status: 'open'});
}
window.JJ = {Store, LS, SS, esc, goLogin, ROOT, $, $$, fmtDate, previewNote, friendly, fileReport, drawAlerts: r => drawAlerts(r), ga, qid, get fb() { return fb; }, cf: {open: false, p: {}, q: {}}};

/* ---------- Universal search (owner, 24 Dec 2026, item 4): MCQs, notes and lessons, past papers, mock tests, lectures and pages.
   Indexes: data/search-mcq.json (every MCQ) and data/search-pages.json (every page, CSS paper PDF and lecture), made by build.py.
   Words in any order; "quotes" for an exact phrase; "Exact words" for whole words only; a question ID (JJ-…) finds that question;
   a misspelt word is corrected from the site's own vocabulary ("Showing results for …"). Filters: kind and subject. ---------- */
const sm = $('#searchmount');
if (sm) {
  const inp = $('#sq'), out = $('#sres'), form = $('#sform');
  const KINDS = [['', 'Everything'], ['m', 'MCQs'], ['n', 'Notes and lessons'], ['p', 'Past papers'], ['e', 'Mock tests'], ['t', 'Topic pages'], ['s', 'Practise by skill'], ['l', 'Lectures'], ['g', 'Other pages']].filter(([k]) => k !== 'l' || !document.body.dataset.nolect);   // audit J41: no Lectures filter until lectures are indexed
  const KN = {n: 'Notes', p: 'Past paper', e: 'Mock test', t: 'Topic', s: 'Skill practice', l: 'Lecture', g: 'Page'};
  const st = {k: '', s: '', x: false};
  const P0 = new URLSearchParams(location.search);
  if (P0.get('q')) inp.value = P0.get('q');
  if (P0.get('k')) st.k = P0.get('k');
  if (P0.get('x') === '1') st.x = true;
  const SLUG = {}, NAME = {};   // audit J43: the subject travels in the address as a stable slug
  sm.insertAdjacentHTML('afterbegin', `<div class="sfilt"><div class="choice" role="group" aria-label="What to search">${KINDS.map(([k, t]) => `<button type="button" data-sk="${k}" aria-pressed="${k === st.k}">${t}</button>`).join('')}</div>
    <label>Subject <select id="ssub"><option value="">All subjects</option></select></label>
    <label class="sx"><input type="checkbox" id="sexact"${st.x ? ' checked' : ''}> Exact words only</label></div>
    <p class="note">Tip: put words in "quotes" to find an exact phrase; type a question ID such as JJ-1A2B3C4D5E6 to find that question.</p>`);
  fetch(ROOT + 'data/syllabus.json').then(r => r.json()).then(d => {
    d.forEach(([n, sl]) => { SLUG[n] = sl; NAME[sl] = n; });
    $('#ssub').insertAdjacentHTML('beforeend', d.map(([n]) => `<option>${esc(n)}</option>`).join(''));
    const want = NAME[P0.get('s') || ''];
    if (want) { $('#ssub').value = want; st.s = want; if (inp.value.trim() && typeof run === 'function') run(); }
  }).catch(() => {});
  let M = null, PG = null, VOC = null, VM = false, mReady = false, anyway = false; const MS = {};
  const unpack = d => { const cnt = {}; return d.q.map(([ti, q, o, a]) => { const t = d.t[ti], n = cnt[ti] = (cnt[ti] || 0) + 1; return {q, o, a, s: d.s[t[0]], t: t[1], u: ROOT + t[2] + '#q' + n}; }); };
  const getJ = u => fetch(ROOT + u).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); });
  const loadM = () => M || (M = getJ('data/search-mcq.json').then(d => { mReady = true; return unpack(d); }).catch(e => { M = null; throw e; }));
  // QA of 1 Jan 2027: with a subject chosen only that subject's questions are loaded (a small file), not the whole bank
  const loadS = name => !name || mReady || !SLUG[name] ? loadM() : MS[name] || (MS[name] = getJ('data/search/' + SLUG[name] + '.json').then(unpack).catch(e => { delete MS[name]; throw e; }));
  const slowNet = () => { const c = navigator.connection; return !!c && (c.saveData || /2g|3g/.test(c.effectiveType || '')); };
  const loadP = () => PG || (PG = fetch(ROOT + 'data/search-pages.json').then(r => r.json()).then(d => d.map(([k, title, u, s, h, b]) => ({k, title, u: /^https?:/.test(u) ? u : ROOT + u, s, h, b}))).catch(e => { PG = null; throw e; }));
  const rx = w => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const STOP = new Set(['the', 'of', 'in', 'a', 'an', 'and', 'is', 'to', 'for', 'on', 'at', 'by', 'was', 'what', 'which', 'who', 'mcqs', 'mcq']);
  const fold = s => s.normalize('NFD').replace(/[\u0300-\u036f\u064b-\u0655\u0670\u200c\u200d]/g, '').replace(/[\u064a\u0649]/g, 'ی').replace(/\u0643/g, 'ک').replace(/\u0629/g, 'ہ').replace(/\u0647/g, 'ہ');
  // Urdu words for which most of our material is in English: used only when the Urdu word itself finds nothing
  const URDU = {'جرم': 'crime', 'جرائم': 'crime', 'مجرم': 'criminal', 'سزا': 'punishment', 'پولیس': 'police', 'عدالت': 'court', 'قانون': 'law', 'آئین': 'constitution', 'دستور': 'constitution', 'معیشت': 'economy', 'معاشیات': 'economics', 'تاریخ': 'history', 'جغرافیہ': 'geography', 'سائنس': 'science', 'ریاضی': 'mathematics', 'طبیعیات': 'physics', 'کیمیا': 'chemistry', 'حیاتیات': 'biology', 'نفسیات': 'psychology', 'سیاسیات': 'political science', 'فلسفہ': 'philosophy', 'عمرانیات': 'sociology', 'ماحول': 'environment', 'ماحولیات': 'environment', 'آلودگی': 'pollution', 'زراعت': 'agriculture', 'تجارت': 'trade', 'بجٹ': 'budget', 'ٹیکس': 'tax', 'انتخابات': 'elections', 'الیکشن': 'election', 'صدر': 'president', 'وزیراعظم': 'prime minister', 'پارلیمنٹ': 'parliament', 'کشمیر': 'kashmir', 'پاکستان': 'pakistan', 'بھارت': 'india', 'چین': 'china', 'دریا': 'river', 'پہاڑ': 'mountain', 'نوکری': 'jobs', 'نوکریاں': 'jobs', 'ملازمت': 'jobs', 'امتحان': 'exam', 'تعلیم': 'education', 'صحت': 'health', 'خواتین': 'women', 'کمپیوٹر': 'computer', 'انگریزی': 'english', 'اسلام': 'islam', 'زکوٰۃ': 'zakat', 'نماز': 'prayer', 'روزہ': 'fasting', 'حج': 'hajj', 'غزوہ': 'ghazwa', 'خلافت': 'caliphate', 'وراثت': 'inheritance', 'نکاح': 'marriage', 'طلاق': 'divorce'};
  const URD = {}; Object.keys(URDU).forEach(k => { URD[fold(k)] = URDU[k]; });
  const fromUrdu = ws => { const o = ws.map(w => URD[fold(w)]); return o.length && o.every(Boolean) ? o.join(' ') : ''; };
  function terms(raw) {
    const ph = raw.match(/^"(.+)"$/);
    if (ph) return {list: [ph[1].trim()], phrase: true};
    let ws = raw.split(/\s+/).filter(Boolean);
    const keep = ws.filter(w => !STOP.has(w.toLowerCase()));
    return {list: keep.length ? keep : ws, phrase: false};
  }
  // short words (UN, EU, GDP) and "Exact words" match whole words only
  const finder = (w, exact) => new RegExp((exact || w.length <= 3 ? '(^|[^\\p{L}\\p{N}])(' : '()(') + rx(fold(w)) + ')' + (exact || w.length <= 3 ? '(?![\\p{L}\\p{N}])' : ''), w.length <= 3 && w === w.toUpperCase() && !exact ? 'gu' : 'giu');
  const hl = (s, res) => {
    const marks = [];
    res.forEach(re => { const r = new RegExp(re.source, re.flags); let m; while ((m = r.exec(s))) { const at = m.index + m[1].length; if (m[2].length) marks.push([at, at + m[2].length]); else r.lastIndex++; } });
    if (!marks.length) return esc(s);
    marks.sort((a, b) => a[0] - b[0]); let o = '', last = 0;
    marks.forEach(([a, b]) => { if (a < last) return; o += esc(s.slice(last, a)) + '<mark>' + esc(s.slice(a, b)) + '</mark>'; last = b; });
    return o + esc(s.slice(last));
  };
  const qidOf = x => window.JJ.qid(x.q, x.o[x.a]);
  function vocab(ms, ps) {
    if (VOC && (VM || !ms.length)) return VOC;
    VOC = new Map(); VM = ms.length > 0;
    const add = s => { (fold(s).toLowerCase().match(/[a-z]{4,}/g) || []).forEach(w => VOC.set(w, (VOC.get(w) || 0) + 1)); };
    ms.forEach(x => { add(x.q); add(x.o[x.a]); }); ps.forEach(p => { add(p.title); add(p.h); });
    return VOC;
  }
  function dist(a, b, max) {   // Damerau-Levenshtein, stops early past max
    if (Math.abs(a.length - b.length) > max) return max + 1;
    let p2 = null, p = Array.from({length: b.length + 1}, (_, i) => i);
    for (let i = 1; i <= a.length; i++) {
      const c = [i]; let lo = i;
      for (let j = 1; j <= b.length; j++) {
        let v = Math.min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
        if (p2 && i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) v = Math.min(v, p2[j - 2] + 1);
        c.push(v); lo = Math.min(lo, v);
      }
      if (lo > max) return max + 1;
      p2 = p; p = c;
    }
    return p[b.length];
  }
  function correct(words, voc) {
    let changed = false;
    const fixed = words.map(w => {
      const lw = fold(w).toLowerCase();
      if (lw.length < 4 || !/^[a-z]+$/.test(lw) || voc.has(lw)) return w;
      const max = lw.length >= 7 ? 2 : 1; let best = null, bf = 0, bd = 9;
      for (const [v, f] of voc) { if (v[0] !== lw[0] && v[1] !== lw[1]) continue; const d = dist(lw, v, max); if (d <= max && (d < bd || (d === bd && f > bf))) { best = v; bf = f; bd = d; } }
      if (best) { changed = true; return best; }
      return w;
    });
    return changed ? fixed.join(' ') : '';
  }
  const PAGE = 40;
  let hits = [], pages = [], shown = 0, res = [], seq = 0, gaT = null, lastGA = '';
  const mcqCard = x => `<div class="hit"><small>${esc(x.s)} · ${esc(x.t)} · <span class="qt-id">ID ${qidOf(x)}</span></small><div class="qn" style="margin:4px 0"><span dir="auto">${hl(x.q, res)}</span></div>
      <div dir="auto" class="note">${x.o.map((o, i) => `${L[i]}) ${hl(o, res)}`).join(' &nbsp; ')}</div><div dir="auto" class="k" style="color:var(--ok);font-weight:600">Answer: ${L[x.a]}) ${esc(x.o[x.a])}</div><a href="${esc(x.u)}">Open this question in its topic</a></div>`;
  const pageCard = p => `<a class="hit phit" href="${esc(p.u)}"${/^https?:/.test(p.u) || /\.pdf$/.test(p.u) ? ' target="_blank" rel="noopener"' : ''}><small><span class="kchip k-${p.k}">${KN[p.k]}</span>${p.s ? ' ' + esc(p.s) : ''}</small><b dir="auto">${hl(p.title, res)}</b>${p.h ? `<span class="note" dir="auto">${hl(p.h.slice(0, 180), res)}</span>` : ''}</a>`;
  function more() {
    const box = $('#shits', out); if (!box) return;
    box.insertAdjacentHTML('beforeend', hits.slice(shown, shown + PAGE).map(mcqCard).join('')); shown = Math.min(hits.length, shown + PAGE);
    const b = $('#smore', out); if (b) { b.hidden = shown >= hits.length; b.textContent = `Show more MCQs (${hits.length - shown} left)`; }
  }
  function sendGA(w, n) {
    clearTimeout(gaT);
    gaT = setTimeout(() => { if (w === lastGA) return; lastGA = w; const id = /^JJ-?[0-9A-Z]{4,11}$/i.test(w.replace(/\s/g, '')), wc = w.trim().split(/\s+/).length;   // audit J52: no typed text goes to analytics, only its shape
      const sh = {query_kind: id ? 'question_id' : wc > 3 ? 'long' : wc > 1 ? 'words' : 'word', words: Math.min(wc, 20), results: n, kind: st.k || 'all'};
      ga('search', sh); if (!n) ga('search_no_results', sh); }, 1500);
  }
  async function run(forced) {
    const raw = (forced || inp.value).trim(), my = ++seq;
    try { history.replaceState(null, '', raw ? '?q=' + encodeURIComponent(raw) + (st.k ? '&k=' + st.k : '') + (st.s && SLUG[st.s] ? '&s=' + SLUG[st.s] : '') + (st.x ? '&x=1' : '') : location.pathname); } catch (e) {}
    if (raw.length < 2) { out.innerHTML = '<p class="note">Type at least 2 letters, for example "UN", "IMF", "Indus", "precis" or "Article 25".</p>'; return; }
    // QA of 1 Jan 2027: pages first (small file), then the questions; on a slow or metered connection the whole question bank
    // (about 3 MB, once) is loaded only when the student asks for it or chooses a subject.
    const idm = raw.replace(/\s/g, '').match(/^JJ-?([0-9A-Z]{4,11})$/i), fail = () => '<p class="notice">Could not load this part of the search. Please check your connection. <button type="button" class="btn ghost" data-sagain>Try again</button></p>';
    const wantP = !idm && st.k !== 'm', wantM = !!idm || !st.k || st.k === 'm';
    out.innerHTML = `<p class="note" id="sfixnote"></p><div id="spages">${wantP ? '<p class="note" role="status">Searching notes, papers and pages…</p>' : ''}</div><div id="smcqs">${wantM ? '<p class="note" role="status">Searching the questions…</p>' : ''}</div>`;
    const T = terms(raw), exact = st.x || T.phrase;
    res = idm ? [] : T.list.map(w => finder(w, exact)); hits = []; pages = []; shown = 0;
    const has = (x, re) => { re.lastIndex = 0; return re.test(fold(x)); }, all = x => res.every(re => has(x, re));
    let ps = [], ms = [], waiting = false, bad = false;
    if (wantP) {
      try { ps = await loadP(); } catch (e) { bad = true; }
      if (my !== seq) return;
      pages = ps.filter(p => (!st.k || p.k === st.k) && (!st.s || p.s === st.s) && all(p.title + ' ' + p.s + ' ' + p.h + ' ' + p.b))
        .map(p => ({p, r: all(p.title) ? 0 : all(p.h) ? 1 : 2})).sort((a, b) => a.r - b.r).map(x => x.p);
      $('#spages', out).innerHTML = bad ? fail() : pages.length ? `<h2 class="sh2">Notes, papers, tests and pages <small>(${pages.length})</small></h2><div class="phits">${pages.slice(0, 12).map(pageCard).join('')}</div>${pages.length > 12 ? `<details><summary>Show ${pages.length - 12} more pages</summary><div class="phits">${pages.slice(12, 200).map(pageCard).join('')}</div></details>` : ''}` : '';
    }
    const box = $('#smcqs', out);
    if (wantM && !idm && !st.k && !st.s && !mReady && !anyway && slowNet()) {
      waiting = true;
      box.innerHTML = '<h2 class="sh2">MCQs</h2><p class="note">Your connection is slow or set to save data. Searching every question needs about 3 MB, once. Choose a subject above to load much less.</p><p><button type="button" class="btn" data-sall>Search all the questions</button></p>';
    } else if (wantM) {
      try { ms = idm ? await loadM() : await loadS(st.s); } catch (e) { bad = true; if (my === seq) box.innerHTML = fail(); return; }
      if (my !== seq) return;
      if (idm) {   // a full ID (11 characters) or an older 7-character one, which is the first part of the new ID
        const id = idm[1].toUpperCase(), want = 'JJ-' + (id.length > 8 ? id : id.padStart(7, '0'));
        hits = ms.filter(x => id.length > 8 ? qidOf(x) === want : qidOf(x).slice(0, 10) === want);
      } else {
        ms.forEach((x, n) => {
          if (st.s && x.s !== st.s) return;
          if (!all(x.q + ' \n ' + x.o.join(' \n '))) return;
          const inQ = all(x.q), inA = res.some(re => has(x.o[x.a], re));
          hits.push({x, n, r: inQ && inA ? 0 : inQ ? 1 : inA ? 2 : 3});
        });
        hits.sort((p, q) => p.r - q.r || p.n - q.n); hits = hits.map(h => h.x);
      }
      box.innerHTML = hits.length ? `<h2 class="sh2">MCQs <small>(${hits.length})</small></h2><p class="note">Matches in the question or the correct answer come first.</p><div id="shits"></div><p style="margin-top:14px"><button type="button" class="btn" id="smore" hidden>Show more</button></p>` : '';
      if (hits.length) { more(); $('#smore', out).addEventListener('click', more); }
    }
    const n = hits.length + pages.length;
    if (!n && !bad && !idm && !forced && !T.phrase) {
      const ur = fromUrdu(T.list), fix = ur || correct(T.list, vocab(ms, ps));
      if (fix && my === seq) {
        await run(fix);
        const el = $('#sfixnote', out); if (el) el.innerHTML = `Showing results for <b>${esc(fix)}</b>. No results for “${esc(raw)}”.`;
        sendGA(raw, 0); return;
      }
    }
    if (!n && !bad && !waiting) box.innerHTML = `<p class="notice">Nothing found for “${esc(raw)}”${st.s ? ' in ' + esc(st.s) : ''}. Try fewer or shorter words${st.k || st.s ? ', or search everything' : ''}.</p>`;
    if (!forced && !waiting) sendGA(raw, n);
  }
  out.addEventListener('click', e => { if (e.target.closest('[data-sall]')) anyway = true; else if (!e.target.closest('[data-sagain]')) return; run(); });
  let timer;
  inp.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(() => run(), 300); });
  form.addEventListener('submit', e => { e.preventDefault(); run(); });
  sm.addEventListener('click', e => { const b = e.target.closest('[data-sk]'); if (!b) return; st.k = b.dataset.sk; $$('[data-sk]', sm).forEach(x => x.setAttribute('aria-pressed', x === b)); run(); });
  $('#ssub').addEventListener('change', e => { st.s = e.target.value; run(); });
  $('#sexact').addEventListener('change', e => { st.x = e.target.checked; run(); });
  run();
}

/* ---------- Ask Justujuu: students ask, the team approves and answers (Firestore: questions = private, qa = published) ----------
   #askmount on ask.html (form, my questions, all published Q&A); #deskmount on answer-desk.html (team only: staff/{uid});
   [data-qablock] at the foot of content pages (published Q&A asked from that page + an "Ask" link). */
{
  const CATS = {pms: 'PMS', css: 'CSS', jobs: 'Job tests and commissions', hec: 'LAW-GAT, LAT and HAT', study: 'Subjects and preparation', career: 'Career guidance', other: 'Other'};
  const pageKey = p => (p || '/').replace(/\.html$/, '').replace(/\/index$/, '/') || '/';
  const ms = t => !t ? 0 : t.toMillis ? t.toMillis() : +t;
  const when = t => { const m = ms(t); return m ? fmtDate(m) : ''; };
  /* Answers: links with or without https:// (justujuu.org/pms-gk, www.…) become links (the site's own open in the same tab),
     **bold** becomes bold, line breaks are kept. */
  const rich = s => esc(s || '')
    .replace(/\*\*([^*\n]+)\*\*/g, '<b>$1</b>')
    .replace(/(\bhttps?:\/\/[^\s<]*[^\s<.,;:!?)]|\bwww\.[^\s<]*[^\s<.,;:!?)]|\bjustujuu\.org(?:\/[^\s<]*[^\s<.,;:!?)])?)/gi, m => {
      const href = /^https?:/i.test(m) ? m : 'https://' + m, own = /^(https?:\/\/)?(www\.)?justujuu\.org/i.test(m);
      return `<a href="${href}"${own ? '' : ' target="_blank" rel="noopener"'}>${m}</a>`; })
    .replace(/\n/g, '<br>');
  const F = () => fb && fb.fs;
  const fsReady = () => new Promise(res => Store.onAuth(() => res(Store.mode === 'firebase' && !!fb)));
  const card = (x, opts = {}) => `<article class="qa" id="qa-${esc(x.id)}">
      <p class="qa-q" dir="auto"><b class="qa-tag">Q</b>${rich(x.q)}</p>
      <p class="qa-meta">${esc(x.name || 'A student')}${x.at ? ' · ' + when(x.at) : ''} · ${esc(CATS[x.cat] || 'Other')}${!opts.here && x.page && x.page !== '/ask' ? ` · from <a href="${esc(x.page)}">${esc(x.ptitle || 'a Justujuu page')}</a>` : ''}</p>
      ${x.ctx ? `<p class="qa-ctx" dir="auto">${esc(x.ctx)}</p>` : ''}
      ${x.a ? `<div class="qa-a" dir="auto"><b class="qa-tag">A</b><div>${rich(x.a)}<p class="qa-meta">${esc(x.aBy || 'Justujuu')}${x.aAt ? ' · ' + when(x.aAt) : ''}</p></div></div>` : '<p class="qa-wait">Answer coming soon</p>'}
    </article>`;
  const published = async (cons) => {
    const s = F(); const snap = await s.getDocs(s.query(s.collection(fb.db, 'qa'), ...cons));
    return snap.docs.map(d => ({id: d.id, ...d.data()}));
  };

  /* --- the block at the foot of content pages --- */
  const blk = $('[data-qablock]');
  if (blk) (async () => {
    const list = $('[data-qalist]', blk);
    if (!(await fsReady())) return;
    try {
      const xs = (await published([F().where('page', '==', pageKey(location.pathname))])).sort((a, b) => ms(b.pubAt) - ms(a.pubAt));
      if (xs.length) { list.innerHTML = xs.slice(0, 20).map(x => card(x, {here: true})).join(''); blk.classList.add('has'); }
    } catch (e) { console.warn('Q&A', e); }
  })();

  /* --- ask.html --- */
  const am = $('#askmount');
  if (am) (async () => {
    const P = new URLSearchParams(location.search);
    let from = P.get('from') || ''; if (!/^\/[\w\-\/.]{0,180}$/.test(from)) from = '';
    const ptitle = (P.get('t') || '').slice(0, 190), ctx = (P.get('about') || '').slice(0, 690);
    const form = $('#askform'), mine = $('#mine'), all = $('#allqa'), chips = $('#qachips');
    if (ctx || ptitle) $('#askabout').innerHTML = `<p class="qa-ctx" dir="auto">${ctx ? '<b>About this question:</b> ' + esc(ctx) : '<b>About:</b> ' + esc(ptitle)}</p>`;
    if (ctx || from) form.cat.value = 'study';
    const qbox = form.q, cnt = $('#qcount');
    const upd = () => { cnt.textContent = `${qbox.value.trim().length} / 1500`; };
    qbox.addEventListener('input', upd); upd();
    const ok = await fsReady();
    const u = Store.user;
    if (!ok) { $('#askstate').innerHTML = previewNote() || '<p class="notice">Questions can be sent only when the site is connected to Justujuu accounts. Please reload the page.</p>'; form.hidden = true; }
    else if (!u) { $('#askstate').innerHTML = '<p class="notice">Please <a href="" id="asklogin">log in or sign up (free)</a> to ask a question. It keeps the board free of spam, and you can see your answer here later.</p>'; $('#asklogin').onclick = e => { e.preventDefault(); goLogin(); }; form.hidden = true; }
    else form.name.value = (u.name || '').split(/\s+/)[0].slice(0, 40);
    form.addEventListener('submit', async ev => {
      ev.preventDefault();
      const msg = $('#askmsg'), q = qbox.value.trim(), btn = $('button[type=submit]', form);
      if (q.length < 10) { msg.innerHTML = '<p class="notice">Please write your question in a full sentence.</p>'; return; }
      if (/(\+?92|0)3\d{2}[\s-]?\d{7}|\b[\w.+-]+@[\w-]+\.\w/.test(q)) { msg.innerHTML = '<p class="notice">Please remove phone numbers and email addresses: questions and answers are shown publicly.</p>'; return; }
      const day = new Date().toISOString().slice(0, 10), cap = LS.get('jj_ask_day', {});
      if (cap.d === day && cap.n >= 5) { msg.innerHTML = '<p class="notice">You have sent five questions today. Please send more tomorrow.</p>'; return; }
      btn.disabled = true; btn.textContent = 'Sending…';
      try {
        const s = F(), now = s.serverTimestamp(), want = !!(form.notify && form.notify.checked && Store.user.email);
        const send = async mail => {
          const b = s.writeBatch(fb.db);
          b.set(s.doc(fb.db, 'askers', Store.user.uid), {last: now});
          b.set(s.doc(s.collection(fb.db, 'questions')), {uid: Store.user.uid, name: form.name.value.trim().slice(0, 40) || 'A student', q: q.slice(0, 1500), cat: form.cat.value,
            page: from ? pageKey(from) : '/ask', ptitle, ctx, at: now, status: 'pending', ...(mail ? {notify: true, email: Store.user.email} : {})});
          await b.commit();
        };
        /* If Firebase still has the older rules (without the email fields), send the question without them. */
        try { await send(want); } catch (e) { if (want && /permission/i.test(e.code || e.message || '')) await send(false); else throw e; }
        LS.set('jj_ask_day', {d: day, n: (cap.d === day ? cap.n : 0) + 1});
        qbox.value = ''; upd();
        msg.innerHTML = '<p class="okbox">Thank you. Your question has reached the Justujuu team. It will appear on the site after it is checked, and the answer will be shown under it. You can follow it below in <b>My questions</b>.</p>';
        try { gtag('event', 'ask_question', {category: form.cat.value}); } catch (e) {}
        loadMine();
      } catch (e) {
        console.warn(e);
        msg.innerHTML = `<p class="notice">${/permission/i.test(e.code || e.message || '') ? 'Please wait two minutes between questions, then try again.' : 'Could not send just now. Please check your connection and try again.'}</p>`;
      }
      btn.disabled = false; btn.textContent = 'Send my question';
    });
    async function loadMine() {
      if (!ok || !Store.user) return;
      try {
        const s = F(), snap = await s.getDocs(s.query(s.collection(fb.db, 'questions'), s.where('uid', '==', Store.user.uid)));
        const xs = snap.docs.map(d => ({id: d.id, ...d.data()})).sort((a, b) => ms(b.at) - ms(a.at));
        if (!xs.length) { mine.innerHTML = ''; return; }
        const pub = {};
        await Promise.all(xs.filter(x => x.status === 'published').map(async x => { try { const d = await s.getDoc(s.doc(fb.db, 'qa', x.id)); if (d.exists()) pub[x.id] = {id: x.id, ...d.data()}; } catch (e) {} }));
        mine.innerHTML = '<h2>My questions</h2>' + xs.map(x => pub[x.id] ? card(pub[x.id]) :
          `<article class="qa mine"><p class="qa-q" dir="auto"><b class="qa-tag">Q</b>${rich(x.q)}</p><p class="qa-meta">${when(x.at)} · ${x.status === 'declined' ? '<span class="qa-st no">Not published</span> (outside the site’s subjects, already answered, or not clear)' : '<span class="qa-st">Waiting for the team to check</span>'}</p></article>`).join('');
      } catch (e) { console.warn('my questions', e); }
    }
    loadMine();
    if (!ok) { all.innerHTML = ''; return; }
    let xs = [], cat = '', shown = 15;
    const draw = () => {
      const ys = xs.filter(x => !cat || x.cat === cat);
      all.innerHTML = ys.length ? ys.slice(0, shown).map(x => card(x)).join('') + (ys.length > shown ? '<p><button class="btn ghost" type="button" id="qamore">Show more</button></p>' : '')
        : '<p class="note">No questions in this group yet. Be the first to ask!</p>';
      const m = $('#qamore'); if (m) m.onclick = () => { shown += 15; draw(); };
    };
    chips.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; cat = b.dataset.cat; shown = 15; $$('button', chips).forEach(x => x.setAttribute('aria-pressed', x === b)); draw(); });
    try { xs = await published([F().orderBy('pubAt', 'desc'), F().limit(300)]); draw(); if (location.hash.startsWith('#qa-')) { const t = $(location.hash); if (t) t.scrollIntoView(); } }
    catch (e) { all.innerHTML = '<p class="notice">Could not load the questions just now. Please reload the page.</p>'; }
  })();

  /* --- answer-desk.html (the Justujuu team) --- */
  const dm = $('#deskmount');
  if (dm) (async () => {
    if (!(await fsReady())) { dm.innerHTML = previewNote() || '<p class="notice">Not connected to Justujuu accounts. Please reload.</p>'; return; }
    const u = Store.user;
    if (!u) { dm.innerHTML = '<p class="notice">Please <a href="" id="dlogin">log in</a> with your team account.</p>'; $('#dlogin').onclick = e => { e.preventDefault(); goLogin(); }; return; }
    const s = F();
    let me, err = '';
    try { me = await s.getDoc(s.doc(fb.db, 'staff', u.uid)); } catch (e) { me = null; err = e.code || e.message || 'error'; }
    if (err) {
      dm.innerHTML = `<p class="notice">Firebase did not allow this page to check the team list (${esc(err)}). This means the <b>new database rules are not published yet</b>: Firebase console → Firestore Database → <b>Rules</b> → replace everything with the new rules (they contain <code>match /staff</code> and <code>match /qa</code>) → <b>Publish</b>. Then reload this page.</p>
        <p>Your account ID is <code style="user-select:all;word-break:break-all">${esc(u.uid)}</code></p>`;
      return;
    }
    if (!me.exists()) {
      dm.innerHTML = `<p class="notice">The rules are working, but Firebase found no team entry with exactly this ID: <b>staff / ${esc(u.uid)}</b>. The Document ID in Firebase must match it letter for letter (capital O and zero 0 look alike), with no space before or after.</p>
        <p>Your account ID is <code style="user-select:all;word-break:break-all">${esc(u.uid)}</code> <button type="button" class="btn ghost" id="copyuid">Copy my ID</button> <span id="copied"></span></p>
        <p class="note">To add this account: Firebase console → Firestore Database → Data → <b>staff</b> collection → Add document → Document ID: the account ID above → field <b>name</b> (string): the name to show under answers, for example "Justujuu". Then reload this page.</p>`;
      $('#copyuid').onclick = async () => { try { await navigator.clipboard.writeText(u.uid); $('#copied').textContent = 'Copied. Now paste it in Firebase with Ctrl+V.'; } catch (e) { $('#copied').textContent = 'Select the ID and press Ctrl+C.'; } };
      return;
    }
    const staffName = (me.data().name || 'Justujuu').slice(0, 60);
    const catSel = c => `<select name="cat">${Object.entries(CATS).map(([k, v]) => `<option value="${k}"${k === c ? ' selected' : ''}>${v}</option>`).join('')}</select>`;
    const meta = x => `<p class="qa-meta">${esc(x.name || 'A student')} · ${when(x.at)}${x.page && x.page !== '/ask' ? ` · from <a href="${esc(x.page)}" target="_blank">${esc(x.ptitle || x.page)}</a>` : ''}</p>${x.ctx ? `<p class="qa-ctx" dir="auto">${esc(x.ctx)}</p>` : ''}`;
    const edit = (x, kind) => `<form class="qa desk" data-id="${esc(x.id)}" data-kind="${kind}">${meta(x)}
        <label>Question (you may correct spelling)<textarea name="q" rows="3" dir="auto">${esc(x.q)}</textarea></label>
        <label>Group ${catSel(x.cat)}</label>
        <label>Answer${kind === 'new' ? ' (optional now: you can publish first and answer later)' : ''}<textarea name="a" rows="5" dir="auto" placeholder="Write the answer. Links to Justujuu pages are fine.">${esc(x.a || '')}</textarea></label>
        <div class="btns">${kind === 'new' ? '<button class="btn red" data-do="publish">Approve and publish</button><button class="btn ghost" data-do="decline">Decline</button>'
          : kind === 'pub' ? `<button class="btn red" data-do="save">Save answer</button><a class="btn ghost" href="${ROOT}ask.html#qa-${esc(x.id)}" target="_blank">View on site</a><button class="btn ghost" data-do="unpublish">Remove from site</button>`
          : '<button class="btn ghost" data-do="restore">Move back to New</button>'}</div><p class="dmsg"></p></form>`;
    let N = [], W = [], A = [], D = [], REP = [], REPERR = '', SUBS = null, SUBM = null, SENDS = [], ALERR = '';
    /* Exam alerts: how many students asked for the judicial alert, the form to send one, and earlier sends (a send that hit
       the daily email limit can be continued the next day with "Send next batch"). */
    const sendItem = x => `<div class="qa desk" data-send="${esc(x.id)}"><p class="qa-meta">${when(x.at)} · ${esc(x.by || '')} · sent to ${x.sent || 0}${x.left ? ` · <b>${x.left} still to send</b>` : ''}</p><p><b>${esc(x.subject)}</b></p>
        ${x.left ? '<div class="btns"><button class="btn red" type="button" data-sendmore>Send next batch</button></div>' : ''}<p class="dmsg"></p></div>`;
    const alertForm = () => `<form class="qa desk" id="alertform"><p>Students who asked for an email: judicial exams <b>${SUBS == null ? '…' : SUBS}</b> · MDCAT and admissions <b>${SUBM == null ? '…' : SUBM}</b></p>
        <label>Subject<input name="subject" maxlength="120" required placeholder="For example: Judicial exam announced"></label>
        <label>Message (post, province, last date, where to apply)<textarea name="body" rows="5" required placeholder="For example: The Lahore High Court has advertised posts of Civil Judge-cum-Magistrate. Last date: … Apply at lhc.gov.pk/jobs."></textarea></label>
        <label>Link on Justujuu (optional)<input name="link" maxlength="200" placeholder="justujuu.org/judicial/civil-judge-punjab"></label>
        <label>Send to<select name="topic"><option value="judicial">Judicial exam alerts</option><option value="mdcat">MDCAT and admission alerts</option></select></label>
        <div class="btns"><button class="btn red" type="submit">Send to all of them</button></div><p class="dmsg"></p>
        <p class="note">One email per student. The free email plan sends about 300 emails a day (answer emails included), so a long list goes out in batches: press “Send next batch” below the next day.</p></form>`;
    async function sendAlert(id, msg) {
      try {
        const tok = await fb.au.currentUser.getIdToken();
        const r = await fetch('/api/exam-alert', {method: 'POST', headers: {'content-type': 'application/json', authorization: 'Bearer ' + tok}, body: JSON.stringify({id})});
        const j = await r.json().catch(() => ({}));
        if (j.reason === 'off') msg.textContent = 'Emails are not switched on yet in Netlify (BREVO_API_KEY and MAIL_FROM).';
        else if (r.ok) msg.textContent = `Sent to ${j.sent || 0}.` + (j.left ? ` ${j.left} still to send: press “Send next batch” tomorrow.` : ' All done.');
        else msg.textContent = 'Could not send: ' + (j.error || r.status);
      } catch (e) { msg.textContent = 'Could not send just now: ' + (e.message || e); }
    }
    const repItem = x => `<div class="qa desk rep" data-rep="${esc(x.id)}"><p class="qa-meta">${x.kind === 'notes' ? 'Study notes' : 'MCQ'} · ${esc(x.name || 'A student')} · ${when(x.at)}${x.page ? ` · <a href="${esc(x.page)}" target="_blank">${esc(x.ptitle || x.page)}</a>` : ''}${x.topic ? ` · ${esc(x.topic)}` : ''}</p>
        ${x.q ? `<p><b>${esc(x.q)}</b></p>` : ''}${x.opts ? `<p class="note">${esc(x.opts)}</p>` : ''}${x.ans ? `<p class="note">Answer given on the site: ${esc(x.ans)}</p>` : ''}
        <p class="qa-ctx" dir="auto">⚑ ${esc(x.problem)}</p>
        <div class="btns"><button class="btn red" type="button" data-repdo="resolved">Mark resolved</button><button class="btn ghost" type="button" data-repdo="dismissed">Not a mistake</button></div><p class="dmsg"></p></div>`;
    async function load() {
      dm.innerHTML = '<p class="note">Loading…</p>';
      try {
        const qs = (await s.getDocs(s.query(s.collection(fb.db, 'questions'), s.where('status', 'in', ['pending', 'declined'])))).docs.map(d => ({id: d.id, ...d.data()}));
        N = qs.filter(x => x.status === 'pending').sort((a, b) => ms(a.at) - ms(b.at));
        D = qs.filter(x => x.status === 'declined').sort((a, b) => ms(b.at) - ms(a.at)).slice(0, 30);
        const pub = await published([s.orderBy('pubAt', 'desc'), s.limit(300)]);
        W = pub.filter(x => !x.a).sort((a, b) => ms(a.pubAt) - ms(b.pubAt)); A = pub.filter(x => x.a);
        try { REP = (await s.getDocs(s.query(s.collection(fb.db, 'reports'), s.where('status', '==', 'open')))).docs.map(d => ({id: d.id, ...d.data()})).sort((a, b) => ms(a.at) - ms(b.at)); REPERR = ''; }
        catch (e) { REP = []; REPERR = e.code || e.message; }
        try {
          const aq = s.query(s.collection(fb.db, 'alerts'), s.where('topics', 'array-contains', 'judicial'));
          SUBS = s.getCountFromServer ? (await s.getCountFromServer(aq)).data().count : (await s.getDocs(aq)).size;
          const am = s.query(s.collection(fb.db, 'alerts'), s.where('topics', 'array-contains', 'mdcat')); SUBM = s.getCountFromServer ? (await s.getCountFromServer(am)).data().count : (await s.getDocs(am)).size;
          SENDS = (await s.getDocs(s.query(s.collection(fb.db, 'alertsends'), s.orderBy('at', 'desc'), s.limit(10)))).docs.map(d => ({id: d.id, ...d.data()}));
          ALERR = '';
        } catch (e) { SUBS = null; SENDS = []; ALERR = e.code || e.message; }
      } catch (e) { dm.innerHTML = `<p class="notice">Could not load: ${esc(e.code || e.message)}. Check that the new database rules are published in Firebase.</p>`; return; }
      dm.innerHTML = `<p>Signed in as <b>${esc(staffName)}</b>. Answers show “${esc(staffName)}” under them.</p>
        <nav class="chips deskchips"><a href="#d-new">New (${N.length})</a><a href="#d-wait">Waiting for an answer (${W.length})</a><a href="#d-ans">Answered (${A.length})</a><a href="#d-dec">Declined</a><a href="#d-rep">⚑ Reported errors (${REP.length})</a><a href="#d-alerts">📣 Exam alerts</a><a href="#d-career">🧭 Jobs by email</a><a href="#d-backup">💾 Backup</a><a href="/quality-desk">✅ Quality desk</a></nav>
        <h2 id="d-new">New questions</h2>${N.map(x => edit(x, 'new')).join('') || '<p class="note">No new questions.</p>'}
        <h2 id="d-wait">Published, waiting for an answer</h2>${W.map(x => edit(x, 'pub')).join('') || '<p class="note">None.</p>'}
        <h2 id="d-ans">Answered</h2>${A.map(x => edit(x, 'pub')).join('') || '<p class="note">None yet.</p>'}
        <h2 id="d-dec">Declined (last 30)</h2>${D.map(x => edit(x, 'dec')).join('') || '<p class="note">None.</p>'}
        <h2 id="d-rep">⚑ Reported errors, oldest first</h2><p class="note">Mistakes students reported on MCQs and study notes. Check each against a source, correct the question or note in the site's data (the developer rebuilds the site), then mark it resolved. Copies also arrive in Netlify → Forms → report.</p>
        ${REPERR ? `<p class="notice">Could not load the reports (${esc(REPERR)}). Publish the new database rules in Firebase (they include a "reports" section).</p>` : REP.map(repItem).join('') || '<p class="note">No open reports.</p>'}
        <h2 id="d-alerts">📣 Exam alerts</h2><p class="note">When an exam or an admission date is announced, choose the list, write a short message and send it to every student who asked for an email.</p>
        ${ALERR ? `<p class="notice">Could not load the alert list (${esc(ALERR)}). Publish the new database rules in Firebase (they include "alerts" and "alertsends").</p>` : alertForm() + (SENDS.length ? '<h3>Sent before</h3>' + SENDS.map(sendItem).join('') : '')}
        <h2 id="d-career">🧭 Jobs by email</h2><p class="note">After new government jobs are on the site, send each student one email with the jobs that fit his or her career profile. Nobody gets the same job twice. First press “Check”, then “Send”.</p>
        <div class="qa desk"><div class="btns"><button type="button" class="btn ghost" data-career="check">Check how many</button><button type="button" class="btn red" data-career="send" disabled>Send the emails</button></div><p class="dmsg" data-careermsg></p></div>
        <h2 id="d-backup">💾 Backup</h2><p class="note">Download a copy of the questions, answers, reports, alert list and team list (a JSON file). Keep it somewhere safe; do this once a week. Students' own results stay in their accounts (each student can download or delete them on My results).</p>
        <div class="btns"><button type="button" class="btn" data-backup>Download a backup</button></div><p class="note" data-backupmsg></p>`;
    }
    /* Tell the student by email that the answer is ready (Netlify function /api/answer-email; it sends only if the
       student asked for it, once per question, and only when the owner has switched email on in Netlify). */
    async function mailStudent(id) {
      try {
        const tok = await fb.au.currentUser.getIdToken();
        const r = await fetch('/api/answer-email', {method: 'POST', headers: {'content-type': 'application/json', authorization: 'Bearer ' + tok}, body: JSON.stringify({id})});
        const j = await r.json().catch(() => ({}));
        if (j.sent) return ' Email sent to the student.';
        return {'not-asked': ' (The student did not ask for an email.)', already: ' (The student was already emailed about this question.)',
          off: ' (Answer emails are not switched on yet in Netlify.)'}[j.reason] || (r.ok ? '' : ' (The email could not be sent just now.)');
      } catch (e) { return ' (The email could not be sent just now.)'; }
    }
    dm.addEventListener('submit', async ev => {
      const f = ev.target.closest('#alertform'); if (!f) return;
      ev.preventDefault();
      const msg = $('.dmsg', f), btn = $('button[type=submit]', f), subject = f.subject.value.trim(), body = f.body.value.trim(), link = f.link.value.trim();
      if (subject.length < 5 || body.length < 10) { msg.textContent = 'Please write a subject and a message.'; return; }
      if (!confirm(`Send this email to ${SUBS == null ? 'all subscribed' : SUBS} students?`)) return;
      btn.disabled = true; msg.textContent = 'Sending…';
      try {
        const ref = await s.addDoc(s.collection(fb.db, 'alertsends'), {topic: f.topic.value, subject: subject.slice(0, 120), body: body.slice(0, 3000), link: link.slice(0, 200), by: staffName, at: s.serverTimestamp(), done: [], sent: 0, left: 0});
        await sendAlert(ref.id, msg);
        setTimeout(load, 4000);
      } catch (e) { btn.disabled = false; msg.textContent = 'Could not save: ' + (e.code || e.message); }
    });
    dm.addEventListener('click', async ev => {
      const b = ev.target.closest('[data-career]'); if (!b) return;
      const m = $('[data-careermsg]', dm), snd = $('[data-career=send]', dm), dry = b.dataset.career === 'check';
      b.disabled = true; m.textContent = dry ? 'Checking…' : 'Sending… please keep this page open.';
      try {
        const tok = await fb.au.currentUser.getIdToken();
        const r = await fetch('/api/career-mail', {method: 'POST', headers: {'content-type': 'application/json', authorization: 'Bearer ' + tok}, body: JSON.stringify({dry})}), j = await r.json().catch(() => ({}));
        if (j.reason === 'off') m.textContent = 'Emails are not switched on yet in Netlify (BREVO_API_KEY and MAIL_FROM).';
        else if (!r.ok) m.textContent = (j.sent ? `Sent to ${j.sent}. ` : '') + 'Problem: ' + (j.error || r.status) + (/read the list/.test(j.error || '') ? '. Publish the new database rules in Firebase (they include "jobalerts" and "jobsends").' : '');
        else if (dry) { m.textContent = `${j.students} student${j.students === 1 ? '' : 's'} asked for job emails; ${j.todo} ${j.todo === 1 ? 'has' : 'have'} new matching jobs now.`; snd.disabled = !j.todo; }
        else { m.textContent = `Sent to ${j.sent || 0}.` + (j.left ? ` ${j.left} still to send: the free plan allows about 300 emails a day, so press “Check” and “Send” again tomorrow.` : ' All done.'); ga('job_email_sent', {value: j.sent || 0}); }
      } catch (e) { m.textContent = 'Could not reach the server just now: ' + (e.message || e); }
      if (dry) b.disabled = false;
    });
    dm.addEventListener('click', async ev => {
      if (!ev.target.closest('[data-backup]')) return;
      const m = $('[data-backupmsg]', dm), s2 = fb.fs, out = {at: new Date().toISOString()};
      const plain = v => v && typeof v.toMillis === 'function' ? new Date(v.toMillis()).toISOString() : Array.isArray(v) ? v.map(plain) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, plain(x)])) : v;
      m.textContent = 'Reading the database…';
      for (const c of ['questions', 'qa', 'reports', 'alerts', 'alertsends', 'staff']) {
        try { out[c] = (await s2.getDocs(s2.collection(fb.db, c))).docs.map(d => ({id: d.id, ...plain(d.data())})); }
        catch (e) { out[c] = 'not readable: ' + (e.code || e.message); }
      }
      const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(out, null, 1)], {type: 'application/json'}));
      a.download = 'justujuu-backup-' + out.at.slice(0, 10) + '.json'; a.click();
      m.textContent = 'Backup downloaded: ' + Object.entries(out).filter(([k]) => k !== 'at').map(([k, v]) => k + ' ' + (Array.isArray(v) ? v.length : '–')).join(', ') + '.';
    });
    dm.addEventListener('click', async ev => {
      const b = ev.target.closest('button[data-sendmore]'); if (!b) return;
      const box = b.closest('[data-send]'); b.disabled = true; const msg = $('.dmsg', box); msg.textContent = 'Sending…';
      await sendAlert(box.dataset.send, msg); setTimeout(load, 4000);
    });
    dm.addEventListener('click', async ev => {
      const rb = ev.target.closest('button[data-repdo]'); if (!rb) return;
      const box = rb.closest('[data-rep]'), msg = $('.dmsg', box); rb.disabled = true; msg.textContent = 'Saving…';
      try { await s.updateDoc(s.doc(fb.db, 'reports', box.dataset.rep), {status: rb.dataset.repdo, by: staffName, doneAt: s.serverTimestamp()}); box.remove(); REP = REP.filter(x => x.id !== box.dataset.rep); }
      catch (e) { rb.disabled = false; msg.textContent = 'Could not save: ' + (e.code || e.message); }
    });
    dm.addEventListener('click', async ev => {
      const b = ev.target.closest('button[data-do]'); if (!b) return;
      ev.preventDefault();
      const f = b.closest('form'), id = f.dataset.id, msg = $('.dmsg', f), q = f.q.value.trim(), a = f.a.value.trim(), act = b.dataset.do;
      const x = [...N, ...W, ...A, ...D].find(y => y.id === id) || {};
      if (act === 'decline' && !confirm('Decline this question? It will not be shown on the site.')) return;
      if (act === 'unpublish' && !confirm('Remove this question and its answer from the site? It goes back to New.')) return;
      b.disabled = true; msg.textContent = 'Saving…';
      try {
        const now = s.serverTimestamp(), qa = s.doc(fb.db, 'qa', id), qd = s.doc(fb.db, 'questions', id);
        if (act === 'publish') {
          const bt = s.writeBatch(fb.db);
          bt.set(qa, {name: x.name || 'A student', q, cat: f.cat.value, page: x.page || '/ask', ptitle: x.ptitle || '', ctx: x.ctx || '', at: x.at || now, pubAt: now,
            a, aBy: a ? staffName : '', aAt: a ? now : null});
          bt.update(qd, {status: 'published'});
          await bt.commit();
        } else if (act === 'save') {
          await s.updateDoc(qa, {q, cat: f.cat.value, a, aBy: a ? (x.aBy || staffName) : '', aAt: a ? (x.aAt || now) : null});
        } else if (act === 'unpublish') {
          const bt = s.writeBatch(fb.db); bt.delete(qa); bt.update(qd, {status: 'pending'}); await bt.commit();
        } else if (act === 'decline') await s.updateDoc(qd, {status: 'declined'});
        else if (act === 'restore') await s.updateDoc(qd, {status: 'pending'});
        let note = '';
        if (a && (act === 'publish' || act === 'save')) note = await mailStudent(id);
        msg.textContent = 'Done.' + note;
        setTimeout(load, note ? 2500 : 500);
      } catch (e) { b.disabled = false; msg.textContent = 'Could not save: ' + (e.code || e.message); }
    });
    load();
  })();
}

/* ---------- Justujuu Community on every page (owner, 29 Dec 2026) ----------
   /api/community/state (small, kept five minutes) says whether the community is open and how many discussions each page and MCQ has.
   Until the owner opens it nothing changes on the site: links marked [data-cf] stay hidden and "Ask about this" stays as it was. */
(async () => {
  if (/^\/(login|start|offline|answer-desk)/.test(location.pathname)) return;
  await new Promise(r => document.readyState === 'complete' ? r() : addEventListener('load', r));
  let st = null; try { st = JSON.parse(SS.get('jj_cf_state')); } catch (e) {}
  if (!st || Date.now() - st.t > 3e5) {
    try { const r = await fetch('/api/community/state'); if (!r.ok) return; st = Object.assign(await r.json(), {t: Date.now()}); SS.set('jj_cf_state', JSON.stringify(st)); } catch (e) { return; }
  }
  if (!st.open) return;
  Object.assign(window.JJ.cf, st); document.documentElement.classList.add('cfopen');
  $$('[data-cf]').forEach(x => { x.hidden = false; });
  document.dispatchEvent(new Event('jj:cf'));
  const blk = $('[data-qablock]');
  if (blk) {
    const pk = location.pathname.replace(/\.html$/, '').replace(/\/index$/, '/') || '/', n = st.p[pk] || 0, q = new URLSearchParams({from: pk, t: document.title.split('|')[0].trim().slice(0, 180), cat: blk.dataset.cfcat || ''});
    const a = document.createElement('div'); a.className = 'qaask'; a.innerHTML = `<p><b>Discuss this page</b> with other students. ${n ? `<b>${n}</b> discussion${n === 1 ? '' : 's'} so far.` : 'Start the first discussion.'}</p><button type="button" class="btn red">Discuss</button>`;
    $('button', a).onclick = () => { location.href = '/community-ask?' + q; };
    $('.qaask', blk).before(a);
    if (n) try { const d = await (await fetch('/api/community/page?p=' + encodeURIComponent(pk))).json();
      a.insertAdjacentHTML('beforebegin', `<h3>Discussions about this page</h3><ul class="cf-more">${d.list.slice(0, 8).map(x => `<li dir="auto"><a href="/community/${esc(x.id)}">${esc(x.t)}</a>${x.n ? ` (${x.n} answer${x.n === 1 ? '' : 's'})` : ''}</li>`).join('')}</ul>`); } catch (e) {}
  }
  // unread notifications: looked up at most every 30 minutes, and only for members of the community
  if (LS.get('jj_cf', 0)) Store.onAuth(async u => {
    const l = $('#authLink'); if (!u || !fb || !l) return;
    let c = LS.get('jj_cf_n', {t: 0, n: 0});
    if (Date.now() - c.t > 18e5) { try { const d = await fb.fs.getDocs(fb.fs.query(fb.fs.collection(fb.db, 'cfnotes'), fb.fs.where('uid', '==', u.uid), fb.fs.where('read', '==', false), fb.fs.limit(20))); c = {t: Date.now(), n: d.docs.length}; LS.set('jj_cf_n', c); } catch (e) { return; } }
    if (c.n && !$('.cf-bell')) { const b = document.createElement('a'); b.className = 'revlink cf-bell'; b.href = '/community-me'; b.setAttribute('aria-label', c.n + ' community notifications'); b.innerHTML = `🔔<b>${c.n}</b>`; l.before(b); }
  });
})();

/* ---------- Exam alerts (owner, 24 Dec 2026): a registered student asks for an email when an exam is announced.
   Firestore alerts/{uid} = {email (their sign-in address, checked by the rules), name, topics: ['judicial', ...], at}.
   Boxes: [data-alertbox="judicial"] on judicial.html, every judicial/<slug>.html and My results. "Register free" remembers
   the wish (jj_alert_want) so the alert is turned on as soon as the student comes back signed in.
   The team sends the email from answer-desk.html (#d-alerts) through /api/exam-alert (Brevo). ---------- */
const ALERT_TOPICS = {judicial: 'judicial exams (Civil Judge, AD&SJ and prosecutors)', mdcat: 'MDCAT dates and medical college admissions'};
const ALERT_BTN = {judicial: 'Email me when a judicial exam is announced', mdcat: 'Email me MDCAT and admission dates'};
async function drawAlerts(root) {
  const boxes = $$('[data-alertbox]', root || document); if (!boxes.length) return;
  await new Promise(res => Store.onAuth(() => res()));
  for (let i = 0; i < 25 && !fb && !fbFailed && mode === 'firebase'; i++) await new Promise(ok => setTimeout(ok, 200));
  const u = Store.user, s = fb && fb.fs;
  const draw = (box, html, msg) => { const ui = $('[data-alertui]', box); if (ui) ui.innerHTML = html; const m = $('[data-alertmsg]', box); if (m) m.innerHTML = msg || ''; };
  if (!s) { boxes.forEach(b => draw(b, `<a class="btn red" href="${ROOT}login.html">Register free</a>`, previewNote() ? 'Alerts need a connection to Justujuu accounts. Please reload the page.' : '')); return; }
  if (!u) {
    boxes.forEach(b => {
      draw(b, `<button class="btn red" type="button" data-alertgo>Register free and get alerts</button><button class="btn ghost" type="button" data-alertgo>Log in</button>`, 'After you register or log in, you come back here and the alert is turned on for you.');
      $$('[data-alertgo]', b).forEach(x => x.onclick = () => { LS.set('jj_alert_want', b.dataset.alertbox); goLogin(); });
    });
    return;
  }
  const ref = s.doc(fb.db, 'alerts', u.uid);
  let cur = null;
  try { const d = await s.getDoc(ref); cur = d.exists() ? d.data() : null; } catch (e) { cur = null; }
  const set = async (topic, on) => {
    const topics = new Set((cur && cur.topics) || []); on ? topics.add(topic) : topics.delete(topic);
    if (!topics.size) { await s.deleteDoc(ref); cur = null; }
    else { cur = {email: u.email || '', name: (u.name || '').slice(0, 60), topics: [...topics], at: s.serverTimestamp()}; await s.setDoc(ref, cur); }
  };
  const want = LS.get('jj_alert_want', '');
  if (want && ALERT_TOPICS[want] && u.email && !((cur && cur.topics) || []).includes(want)) {
    try { await set(want, true); try { gtag('event', 'exam_alert_on', {topic: want}); } catch (e) {} } catch (e) { console.warn('alert', e); }
  }
  if (want) LS.set('jj_alert_want', '');
  const paint = () => boxes.forEach(b => {
    const t = b.dataset.alertbox, on = ((cur && cur.topics) || []).includes(t);
    if (!u.email) { draw(b, '', 'Your account has no email address, so alerts cannot be sent to it.'); return; }
    draw(b, on ? `<span class="on">✓ Alerts are on</span><button class="btn ghost" type="button" data-alertset="0">Stop alerts</button>`
               : `<button class="btn red" type="button" data-alertset="1">${ALERT_BTN[t] || 'Email me'}</button>`,
      on ? `We will email <b>${esc(u.email)}</b> when ${esc(ALERT_TOPICS[t] || 'an exam')} are announced.` : `Signed in as ${esc(u.email)}.`);
    const btn = $('[data-alertset]', b);
    if (btn) btn.onclick = async () => {
      btn.disabled = true;
      try { await set(t, btn.dataset.alertset === '1'); if (btn.dataset.alertset === '1') { try { gtag('event', 'exam_alert_on', {topic: t}); } catch (e) {} } paint(); }
      catch (e) { btn.disabled = false; const m = $('[data-alertmsg]', b); if (m) m.textContent = /permission/i.test(e.code || e.message || '') ? 'Alerts are being set up. Please try again later.' : 'Could not save just now. Please check your connection and try again.'; }
    };
  });
  paint();
}
drawAlerts();

/* Page-type events: notes read, past papers seen, the installed app opened (once per session), PDF papers opened. */
{
  const path = location.pathname, h1 = (($('h1') || {}).textContent || '').trim().slice(0, 100);
  if ($('article.notes')) ga('notes_view', {notes_title: h1});
  if (/\/(css-)?past-papers(\/|\.html|$)/.test(path) || /^\/judicial\//.test(path) && $('#past')) ga('past_paper_view', {paper_page: h1});
  try {
    const app = matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
    if (app && !sessionStorage.getItem('jj_app_open')) { sessionStorage.setItem('jj_app_open', '1'); ga('app_open', {}); }
  } catch (e) {}
  document.addEventListener('click', ev => {
    const a = ev.target.closest('a[href$=".pdf"]'); if (!a) return;
    const f = a.getAttribute('href');
    if (/css-papers|judicial-papers|past-paper|CJ|QP|Papers|AD/i.test(f)) ga('past_paper_open', {file: f.split('/').pop().slice(0, 100)});
  });
}
}

// days-left countdowns (PMS GK etc.)
document.querySelectorAll('[data-countdown]').forEach(el => {
  const d = pkDays(el.dataset.countdown);   // calendar days, the same count as the key-dates board
  el.textContent = d > 1 ? d + ' days left' : d === 1 ? 'tomorrow' : d === 0 ? 'today' : 'date passed: check the official notice';
});

// Exam badges: "Applications open" turns into "Applications closed" after the last date (data-close="YYYY-MM-DD").
(function () {
  const now = Date.now();
  document.querySelectorAll('[data-close]').forEach(b => {
    if (!b.classList.contains('badge')) return;   // only a status label: never a card or any element with content (audit of 1 Jan 2027)
    if (endT(b.dataset.close) < now) {
      b.textContent = 'Applications closed · prepare for the test';
      b.classList.add('ok');
    }
  });
})();

// "More" menu in the header: close it when the visitor taps elsewhere or presses Escape.
document.addEventListener('click', ev => { document.querySelectorAll('details.navmore[open]').forEach(d => { if (!d.contains(ev.target)) d.open = false; }); });
document.addEventListener('keydown', ev => { if (ev.key === 'Escape') document.querySelectorAll('details.navmore[open]').forEach(d => { d.open = false; }); });

// ---------- Installable app: service worker, install button, "save for offline" ----------
(function () {
  const standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
  if (standalone) document.body.classList.add('standalone');
  if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost')) {
    addEventListener('load', () => navigator.serviceWorker.register('/sw.js').catch(() => {}));
  }
  // Install button (Android/desktop Chrome and Edge give us an install prompt; iPhone needs Share > Add to Home Screen).
  let prompt = null;
  const btns = () => document.querySelectorAll('[data-install]');
  const note = t => document.querySelectorAll('[data-install-note]').forEach(n => { n.textContent = t; });
  const ios = /iphone|ipad|ipod/i.test(navigator.userAgent);
  if (standalone) note('✓ You are using the installed Justujuu app.');
  else if (ios) note('On iPhone: tap Share, then "Add to Home Screen".');
  addEventListener('beforeinstallprompt', ev => {
    ev.preventDefault(); prompt = ev;
    btns().forEach(b => { b.hidden = false; });
    document.querySelectorAll('[data-install-alt]').forEach(a => { a.hidden = true; });
  });
  document.addEventListener('click', async ev => {
    const b = ev.target.closest('[data-install]'); if (!b || !prompt) return;
    prompt.prompt(); const r = await prompt.userChoice; prompt = null;
    btns().forEach(x => { x.hidden = true; });
    if (r && r.outcome === 'accepted') note('✓ Installed. Find Justujuu with your other apps.');
  });
  document.addEventListener('click', ev => {
    if (!ev.target.closest('[data-appbar-close]')) return;
    document.documentElement.classList.add('noappbar');
    try { localStorage.setItem('jj_appbar_x', Date.now() + 3 * 864e5); } catch (e) {}
  });
  document.addEventListener('click', ev => {
    if (!ev.target.closest('[data-askbar-close]')) return;
    document.documentElement.classList.add('noaskbar');
    try { localStorage.setItem('jj_askbar_x', Date.now() + 3 * 864e5); } catch (e) {}
  });
  addEventListener('appinstalled', () => { ga('pwa_install', {where: location.pathname}); });
  addEventListener('appinstalled', () => { btns().forEach(x => { x.hidden = true; }); note('✓ Installed. Find Justujuu with your other apps.'); });

  const verify = async L => { let miss = 0; for (const u of L) { try { if (!(await caches.match(u))) miss++; } catch (e) { miss++; } } return miss; };
  // app.html: says whether the basic app files are on this phone, by looking for them
  // My Career on the front (owner, 1 Jan 2027): it blinks until this student has made a profile
  try {
    if ((JSON.parse(localStorage.getItem('jj_career')) || {}).p) {
      document.documentElement.classList.add('cpdone');
      document.querySelectorAll('[data-cpgo]').forEach(a => { a.textContent = 'See my report and jobs'; a.href = a.getAttribute('href') + '#jobs'; });
    }
  } catch (e) {}
  const or = document.querySelector('[data-offline-ready]');
  if (or) (async () => {
    if (!('serviceWorker' in navigator) || !('caches' in window)) { or.textContent = 'This browser cannot keep pages for offline use. Use Chrome on Android or Safari on iPhone.'; return; }
    for (let i = 0; i < 20; i++) {
      const r = await navigator.serviceWorker.getRegistration().catch(() => null), core = ['/start.html', '/offline.html', '/pms-gk.html'].map(x => location.origin + x);
      if (r && r.active && !(await verify(core))) { or.textContent = '✓ Ready offline: the app’s main screens are saved on this phone. Save the PMS GK pack as well for its notes and mocks.'; return; }
      or.textContent = 'Saving the app’s main screens on this phone…'; await new Promise(z => setTimeout(z, 3000));
    }
    or.textContent = 'Not ready offline yet. Keep this page open with the internet on, or reload it.';
  })();
  // "Save for offline": saves this page and every page linked in the chosen area (with the test data they load).
  document.addEventListener('click', async ev => {
    const b = ev.target.closest('[data-offline-pack]'); if (!b) return;
    const out = b.closest('section').querySelector('[data-offline-status]') || b;
    const say = t => { out.textContent = t; };
    if (!('serviceWorker' in navigator) || !('caches' in window)) return say('This browser cannot save pages for offline use. Try Chrome.');
    if (!navigator.onLine) return say('You are offline. Connect to the internet to save the pack.');
    say('Getting ready…');   // .ready never answers while the first installation is unfinished: wait 20 seconds at most (QA of 1 Jan 2027)
    const reg = await Promise.race([navigator.serviceWorker.ready.catch(() => null), new Promise(r => setTimeout(() => r(null), 20000))]);
    if (!reg || !reg.active) return say('Not ready yet: the app files are still being saved on this phone. Stay on this page with the internet on, then tap again in a minute.');
    const area = document.querySelector(b.dataset.offlinePack) || document.body;
    const urls = [location.href.split('#')[0].split('?')[0]];
    area.querySelectorAll('a[href]').forEach(a => {
      const u = new URL(a.getAttribute('href'), location.href);
      if (u.origin === location.origin && (/\.html$/.test(u.pathname) || !/\.[a-z0-9]+$/i.test(u.pathname)) && !/login|account|feedback|answer-desk|quality-desk/.test(u.pathname)) urls.push(u.origin + u.pathname);   // the host may serve links without .html (audit J21)
    });
    b.disabled = true; say('Saving… 0%');
    const ch = new MessageChannel();
    ch.port1.onmessage = m => {
      const d = m.data; if (!d.end) return say(`Saving… ${Math.round(100 * d.done / d.total)}%`);
      b.disabled = false;
      verify([...new Set(urls)]).then(miss => {   // "ready" only after every page is found again in the phone's storage
        const ok = !d.failed && !miss;
        say(ok ? '✓ Ready offline. Every page of the pack was checked on this phone.' : `Not complete: ${Math.max(d.failed, miss)} item(s) could not be saved. Tap again on a better connection.`);
        try { if (ok) localStorage.setItem('jj_offline_' + location.pathname, Date.now()); else localStorage.removeItem('jj_offline_' + location.pathname); } catch (e) {}
      });
    };
    reg.active.postMessage({ type: 'save', urls: [...new Set(urls)] }, [ch.port2]);
  });
  try {
    const t = localStorage.getItem('jj_offline_' + location.pathname);
    if (t && 'caches' in window) verify([location.origin + location.pathname]).then(miss => document.querySelectorAll('[data-offline-status]').forEach(n => { n.textContent = miss ? 'The saved pack is no longer on this phone (the browser cleared it). Save it again.' : '✓ Saved on this phone on ' + new Date(+t).toLocaleDateString() + '. Tap again to refresh it.'; }));
  } catch (e) {}
})();

// Inside the installed app: the logo goes to the icon home screen, and the bottom tab for this page is lit.
(function () {
  const root = document.body.dataset.root || '';
  if (matchMedia('(display-mode: standalone)').matches || navigator.standalone === true) {
    const b = document.querySelector('header.top .brand'); if (b) b.href = root + 'start.html';
  }
  const here = location.pathname.replace(/\/$/, '/start.html').replace(/start-(exams|more)\.html$/, 'start.html');
  document.querySelectorAll('.tabbar a').forEach(a => {
    const p = new URL(a.href).pathname, dir = p.replace('.html', '/');
    if (here === p || here.startsWith(dir) || (p.endsWith('/exams.html') && here.includes('/exams/'))) a.classList.add('on');
  });
  const l2 = document.getElementById('authLink2'), l1 = document.getElementById('authLink');
  if (l2 && l1) setTimeout(() => { l2.href = l1.href; }, 600);
})();

// App home screen: greeting by time of day, days-left number, streak chip; inside the app "Home" in breadcrumbs goes to the app home.
(function () {
  const g = document.querySelector('[data-greet]');
  if (g) { const h = new Date().getHours(); g.textContent = h < 5 ? 'Studying late' : h < 12 ? 'Good morning' : h < 17 ? 'Good afternoon' : h < 21 ? 'Good evening' : 'Assalam-o-Alaikum'; }
  document.querySelectorAll('[data-days]').forEach(el => {
    const d = pkDays(el.dataset.days);   // calendar days, the same count as the key-dates board
    const box = el.closest('.adays');
    if (d > 0) el.textContent = d; else if (box) box.innerHTML = '<span style="font-size:22px;font-weight:700;padding:8px 0">' + (d === 0 ? 'The GK paper is today. Best of luck!' : 'The date has passed: check PPSC for the paper and the result') + '</span>';
  });
  try {
    const s = JSON.parse(localStorage.getItem('jj_daily') || '{}'), chip = document.querySelector('[data-streak]');
    if (chip && s.streak > 0) { chip.querySelector('b').textContent = s.streak; chip.hidden = false; }
  } catch (e) {}
  if (matchMedia('(display-mode: standalone)').matches || navigator.standalone === true) {
    const root = document.body.dataset.root || '';
    document.querySelectorAll('.crumb a').forEach(a => { if (/(^|\/)index\.html$/.test(a.getAttribute('href'))) a.href = root + 'start.html'; });
  }
})();

// Copy-link buttons (app promo page)
document.addEventListener('click', async ev => {
  const b = ev.target.closest('[data-copy]'); if (!b) return;
  const old = b.textContent;
  try { await navigator.clipboard.writeText(b.dataset.copy); b.textContent = '✓ Link copied'; } catch (e) { prompt('Copy this link:', b.dataset.copy); }
  setTimeout(() => { b.textContent = old; }, 2000);
});

/* ---------- Download notes as PDF (owner, 17 Dec 2026): the browser's print dialog, "Save as PDF" ---------- */
(() => {
  const art = [...document.querySelectorAll('main article.notes')].find(a => !a.closest('#guide'));
  if (!art) return;
  const h1 = document.querySelector('main h1');
  const b = document.createElement('button');
  b.type = 'button'; b.className = 'btn ghost pdfbtn'; b.textContent = '⬇ Download PDF';
  b.title = 'Opens the print window: choose "Save as PDF" as the printer';
  const host = document.querySelector('.pagehead .btns');
  if (host) host.appendChild(b);
  else {
    const d = document.createElement('div'); d.className = 'btns'; d.appendChild(b);
    const ph = document.querySelector('.pagehead .wrap');
    ph ? ph.appendChild(d) : art.before(d);
  }
  const hint = document.createElement('p'); hint.className = 'note pdfhint';
  hint.textContent = 'Download PDF opens the print window. Choose “Save as PDF” as the printer, then Save.';
  b.closest('.btns').after(hint);
  const foot = document.createElement('p'); foot.className = 'pfoot';
  foot.textContent = 'From Justujuu (justujuu.org), free notes and MCQs for PMS, CSS and job tests. ' + location.href.split('#')[0].split('?')[0];
  art.after(foot);
  b.addEventListener('click', () => {
    const t0 = document.title;
    if (h1) document.title = h1.textContent.trim() + ' - Justujuu';
    document.documentElement.classList.add('pnotes');
    try { if (typeof gtag === 'function') gtag('event', 'notes_pdf', {page_path: location.pathname}); } catch (e) {}
    const done = () => { document.documentElement.classList.remove('pnotes'); document.title = t0; removeEventListener('afterprint', done); };
    addEventListener('afterprint', done);
    setTimeout(() => window.print(), 50);
  });
})();

/* ---------- English performance-review reminder (Stage 3, 23 Dec 2026) ----------
   english.js saves a small summary (jj_engrev_<uid>: start, last review, last activity, redo due times) in this browser.
   This bar shows it on every page of the site and the app, at most once a day (✕ hides it until tomorrow), with no
   database read. It stays quiet for students who never used the English module, and after 60 days without practice. */
(() => {
const {Store, LS, ROOT} = window.JJ || {}; if (!Store) return;
Store.onAuth(u => {
  if (!u || document.getElementById('engprog') || document.getElementById('engsum')) return;
  const c = LS.get('jj_engrev_' + u.uid, null); if (!c || !c.start) return;
  const now = Date.now(), D = 864e5, t = new Date(now + 5 * 3600e3).toISOString().slice(0, 10);
  if (LS.get('jj_engrem_hide', '') === t) return;
  const redo = (c.redo || []).filter(x => x <= now).length, idle = Math.floor((now - (c.act || c.start)) / D), due = now - (c.rev || c.start) >= 7 * D;
  if (idle > 60 || (!redo && !due && idle < 3)) return;
  const main = document.querySelector('main'); if (!main) return;
  const parts = [];
  if (idle >= 3) parts.push(`You have not practised English for <b>${idle} days</b>.`);
  if (due) parts.push('Your <b>weekly English review</b> is ready.');
  if (redo) parts.push(`<b>${redo}</b> English exercise${redo > 1 ? 's are' : ' is'} due for a redo.`);
  const bar = document.createElement('div');
  bar.className = 'revbar engrem';
  bar.innerHTML = `<div class="wrap"><span>📊 ${parts.join(' ')}</span><a class="btn red" href="${ROOT}english/my-progress.html#review">See my review</a><button type="button" aria-label="Hide until tomorrow">✕</button></div>`;
  bar.querySelector('button').addEventListener('click', () => { LS.set('jj_engrem_hide', t); bar.remove(); });
  main.prepend(bar);
  try { if (window.gtag) gtag('event', 'eng_reminder_shown', {kind: idle >= 3 ? 'idle' : due ? 'review' : 'redo'}); } catch (e) {}
});
})();

// Job-advertisement pages (owner, 24 Dec 2026, item 5): the closing bar counts the days left and turns into
// "Applications closed" by itself after the last date, even before the site is rebuilt.
(function () {
  document.querySelectorAll('[data-closebar]').forEach(bar => {
    const d = pkDays(bar.dataset.closebar), root = document.body.dataset.root || '';
    if (endT(bar.dataset.closebar) < Date.now()) { bar.classList.add('closed'); bar.querySelector('.wrap').innerHTML = `<b>Applications closed on ${bar.dataset.closetext}.</b> This page stays up so that you can prepare for the test; it is updated when the commission announces the test. <a href="${root}job-tests.html">Jobs open now</a>`; return; }
    const s = bar.querySelector('[data-dleft]'); if (s) s.textContent = d === 0 ? (bar.dataset.closebar.length > 10 ? `Today is the last day (until ${bar.dataset.closebar.slice(11)}, Pakistan time).` : 'Today is the last day.') : `${d} day${d === 1 ? '' : 's'} left.`;
  });
})();

// Lectures on topic pages (item 10): the YouTube player loads only when the student taps the picture.
document.addEventListener('click', ev => {
  const b = ev.target.closest('.vidbox'); if (!b) return;
  const f = document.createElement('iframe');
  f.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(b.dataset.vid) + '?autoplay=1&rel=0';
  f.title = b.getAttribute('aria-label') || 'Lecture'; f.allow = 'autoplay; encrypted-media; picture-in-picture'; f.allowFullscreen = true; f.className = 'vidframe';
  b.replaceWith(f);
  if (window.JJ) window.JJ.ga('lecture_play', {video_id: b.dataset.vid});
});

// Notes read to the end (item 15): a learning signal for Analytics, once per page view.
(function () {
  const art = document.querySelector('article.notes'); if (!art || !window.IntersectionObserver) return;
  const end = document.createElement('span'); end.setAttribute('aria-hidden', 'true'); art.appendChild(end);
  const io = new IntersectionObserver(es => { if (es.some(x => x.isIntersecting)) { io.disconnect(); if (window.JJ) window.JJ.ga('notes_read_end', {page_title: document.title.split('|')[0].trim().slice(0, 100)}); } });
  io.observe(end);
})();

// Running line of urgent items (owner, 1 Jan 2027): shows what is current today, then moves; the button, a finger or the mouse stops it
document.querySelectorAll('.newsline').forEach(function (n) {
  var pk = function (x) { return new Date(Date.now() + 18e6 + x * 864e5).toISOString().slice(0, 10); };   // Pakistan's date
  var T = pk(0), M = pk(1), ul = n.querySelector('ul'), jobs = 0;
  [].slice.call(ul.children).forEach(function (li) {
    var U = li.dataset.until.slice(0, 10), ok = li.dataset.from <= T && endT(li.dataset.until) >= Date.now();
    if (ok && li.hasAttribute('data-job')) ok = ++jobs <= 7;
    if (!ok) { li.remove(); return; }
    li.hidden = false;
    var b = li.querySelector('[data-lastday]');
    if (b && U === T) b.textContent = 'last date TODAY' + (li.dataset.until.length > 10 ? ', until ' + clock(li.dataset.until) : ''); else if (b && U === M) b.textContent = 'last date TOMORROW';
  });
  if (!ul.children.length) { n.remove(); return; }
  var btn = n.querySelector('.nl-btn');
  var set = function (stop) { n.classList.toggle('stop', stop); btn.textContent = stop ? '\u25B6' : '\u275A\u275A'; btn.setAttribute('aria-label', stop ? 'Start the moving line' : 'Stop the moving line'); };
  try { if (localStorage.getItem('jj_nlstop')) set(true); } catch (e) {}
  btn.onclick = function () { var s = !n.classList.contains('stop'); set(s); try { if (s) localStorage.setItem('jj_nlstop', '1'); else localStorage.removeItem('jj_nlstop'); } catch (e) {} };
  // phones and laptops with animations switched off: one item at a time, changed every five seconds without any sliding
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var li = ul.children, at = 0; n.classList.add('flip'); li[0].classList.add('on');
    setInterval(function () { if (n.classList.contains('stop') || (matchMedia('(hover: hover)').matches && ul.matches(':hover')) || ul.contains(document.activeElement)) return; li[at].classList.remove('on'); at = (at + 1) % li.length; li[at].classList.add('on'); }, 5000);
    return;
  }
  var one = ul.scrollWidth, times = Math.max(1, Math.ceil(n.clientWidth / one)), base = [].slice.call(ul.children);
  for (var k = 1; k < times * 2; k++) base.forEach(function (li) { var c = li.cloneNode(true); c.setAttribute('aria-hidden', 'true'); var a = c.querySelector('a'); if (a) a.tabIndex = -1; ul.appendChild(c); });
  n.style.setProperty('--nl', Math.round(one * times / 65) + 's');
  n.classList.add('run');
});

// Wide tables scroll inside their own box: give that box keyboard focus and a name, but only while it really scrolls (audit of 1 Jan 2027).
(function () {
  const set = el => {
    const wide = el.scrollWidth > el.clientWidth + 1 || (el.scrollHeight > el.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(el).overflowY));
    if (wide && !el.hasAttribute('tabindex')) {
      let h = el; while (h && !/^H[1-6]$/.test(h.tagName)) h = h.previousElementSibling || (h.parentElement && h.parentElement.tagName !== 'MAIN' ? h.parentElement : null);
      el.tabIndex = 0; el.setAttribute('role', 'region'); el.dataset.sc = '1';
      el.setAttribute('aria-label', 'Table' + (h ? ': ' + h.textContent.trim().slice(0, 80) : '') + ' (scroll sideways to see all of it)');
    } else if (!wide && el.dataset.sc && el !== document.activeElement) ['tabindex', 'role', 'aria-label', 'data-sc'].forEach(a => el.removeAttribute(a));
  };
  const all = document.querySelectorAll('.scroll, .tscroll, .gtbl'); if (!all.length || !window.ResizeObserver) return;
  const ro = new ResizeObserver(es => es.forEach(x => set(x.target))); all.forEach(el => ro.observe(el));
})();
