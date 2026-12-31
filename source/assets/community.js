/* Justujuu Community, the student side: feed filters and search, voting, replying, asking, saving, following, notifications.
   Nothing here publishes anything: every post goes to cfsubs/ as "pending" (firestore.rules) until a moderator approves it. */
(() => {
const C = window.CF, J = window.JJ; if (!C || !J) return;
const {Store, LS, SS, $, $$, esc, ga} = J;
const feed = $('#cffeed'), thr = $('#cfthread'), askp = $('#cfask'), mep = $('#cfme');
if (!feed && !thr && !askp && !mep) return;
const ready = new Promise(r => Store.onAuth(() => r()));
const db = () => J.fb && J.fb.db, s = () => J.fb && J.fb.fs, me = () => Store.user;
const ms = t => !t ? 0 : t.toMillis ? t.toMillis() : +t;
const err = e => /permission/i.test((e && (e.code || e.message)) || '') ? 'Justujuu did not accept this. You may be posting too quickly or have reached today’s limit; please wait a minute and try again.' : 'Could not reach Justujuu just now. Please check your connection and try again.';
let idx = null; const index = () => idx || (idx = fetch('/api/community/index').then(r => r.json()).then(d => { d.st = C.settings(d.st); return d; }).catch(() => { idx = null; return {open: false, st: C.settings(), list: [], fail: 1}; }));
let member; const loadMember = async () => { if (member !== undefined) return member; if (!me() || !db()) return null; const d = await s().getDoc(s().doc(db(), 'cfmembers', me().uid)); return (member = d.exists() ? d.data() : null); };
const login = () => { try { SS.set('jj_return', location.href); } catch (e) {} J.goLogin(); };
/* A student who is not logged in leaves for the login page in the middle of sending. What was written is kept, and the sending goes on by itself after login. */
let resumed = false; const goSave = o => { try { SS.set('jj_cf_go', JSON.stringify({p: location.pathname, at: Date.now(), ...o})); } catch (e) {} };
const goTake = () => { let g = null; try { g = JSON.parse(SS.get('jj_cf_go') || 'null'); } catch (e) {} if (!g || g.p !== location.pathname || Date.now() - g.at > 36e5 || !me()) return null; try { SS.set('jj_cf_go', ''); } catch (e) {} return (resumed = true, g); };
const NOTSENT = 'Your post has NOT been sent yet. ';

/* A username is chosen once, at the first post or vote. The real name and email are never shown. */
function sheet(html) { const d = document.createElement('dialog'); d.className = 'cf-dialog'; d.innerHTML = html; document.body.appendChild(d); d.addEventListener('close', () => d.remove()); d.showModal(); return d; }
async function need() {
  await ready; if (!me()) { login(); return false; }
  if (!db()) { alertBox('Accounts could not be reached. Please reload the page.'); return false; }
  let m; try { m = await loadMember(); } catch (e) { alertBox(err(e)); return false; }
  if (m) {
    if (m.status === 'banned') { alertBox('This account can no longer post in the community.'); return false; }
    if (m.status === 'suspended' && ms(m.until) > Date.now()) { alertBox(`Your posting is suspended until ${C.day(ms(m.until))}.${m.why ? ' Reason: ' + m.why : ''}`); return false; }
    return m;
  }
  return new Promise(res => {
    const sug = ((me().name || '').replace(/[^A-Za-z]/g, '').slice(0, 10) || 'student') + Math.floor(100 + Math.random() * 900);
    const d = sheet(`<form class="askform"><h2>One last step: choose your username</h2><p><b>Your post is not sent until you press Save here.</b> This is the only name other people see. Do not use your phone number or full name. It cannot be changed later.</p><label>Username<input name="u" maxlength="20" autocomplete="off" value="${esc(sug)}"></label>
      <label class="chkline"><input type="checkbox" name="r"> <span>I have read the <a href="/community-rules" target="_blank">community rules</a>.</span></label><p class="cf-msg" role="alert"></p><div class="btns"><button class="btn red" type="submit">Save and continue</button><button class="btn ghost" type="button" data-x>Cancel</button></div></form>`);
    let done = false; d.addEventListener('close', () => { if (!done) res(false); }); $('[data-x]', d).onclick = () => d.close();
    $('form', d).onsubmit = async ev => {
      ev.preventDefault(); const f = ev.target, n = f.u.value.trim(), msg = $('.cf-msg', d);
      if (!/^[A-Za-z][A-Za-z0-9_]{2,19}$/.test(n)) { msg.textContent = 'Use 3 to 20 letters, numbers or _ and start with a letter.'; return; }
      if (!f.r.checked) { msg.textContent = 'Please read and accept the rules.'; return; }
      const b = s().writeBatch(db()), m2 = {name: n, role: 'member', status: 'ok', expert: '', until: null, joined: s().serverTimestamp()};
      b.set(s().doc(db(), 'cfmembers', me().uid), m2); b.set(s().doc(db(), 'cfnames', n.toLowerCase()), {uid: me().uid});
      try { await b.commit(); member = m2; LS.set('jj_cf', 1); done = true; d.close(); ga('community_join', {}); res(m2); }
      catch (e) { ga('community_error', {step: 'username', code: String(e.code || e.message).slice(0, 60)}); msg.textContent = NOTSENT + (/permission/i.test(e.code || e.message || '') ? 'That username is taken or not allowed. Please try another.' : err(e)) + ` (${e.code || 'error'})`; }
    };
  });
}
function alertBox(t) { const d = sheet(`<p>${esc(t)}</p><div class="btns"><button class="btn" type="button">OK</button></div>`); $('button', d).onclick = () => d.close(); }

/* ---------- sending a post ---------- */
const born = Date.now();
async function suspicious(form) {   // a small human check, shown only when something looks automatic
  if (form && form.website && form.website.value) return 'no';
  const n = LS.get('jj_cf_times', []).filter(t => t > Date.now() - 36e5).length;
  if ((resumed || Date.now() - born > 6000) && n < 4) return '';
  const a = 2 + Math.floor(Math.random() * 7), b = 2 + Math.floor(Math.random() * 7);
  return new Promise(res => { const d = sheet(`<form class="askform"><h2>Quick check</h2><label>What is ${a} plus ${b}?<input name="v" inputmode="numeric" autocomplete="off"></label><div class="btns"><button class="btn red">Continue</button></div></form>`); let ok = 'no';
    d.addEventListener('close', () => res(ok)); $('form', d).onsubmit = ev => { ev.preventDefault(); if (+ev.target.v.value === a + b) ok = 'fast'; d.close(); }; });
}
async function submit(x, form) {
  await ready; if (!me()) goSave({kind: x.kind, parent: x.parent || '', body: x.kind === 'thread' ? '' : (form && form.body.value) || '', src: x.kind === 'thread' ? '' : (form && form.src && form.src.value) || ''});
  const m = await need(); if (!m) { if (me()) throw {show: NOTSENT + 'Press the red button again and choose a username.'}; return null; }
  const {st, list} = await index(), mine = LS.get('jj_cf_sent', []);
  const c0 = C.check(x.title || '', x.body, {kind: x.kind, src: x.src, words: st.words});
  if (c0.block.length) throw {show: c0.block.join(' ')};
  if (x.body.length > st.maxBody) throw {show: `Please keep it under ${st.maxBody} characters.`};
  const h = await suspicious(form); if (h === 'no') throw {show: 'The check was not completed, so nothing was sent.'};
  const c = C.check(x.title || '', x.body, {kind: x.kind, src: x.src, words: st.words, list, mine, fast: h === 'fast'});
  const now = s().serverTimestamp(), q = s().doc(db(), 'cfquota', me().uid), id = x.kind === 'thread' ? C.threadId(x.title, x.cat) : x.kind[0] + '-' + C.rnd(12);
  const old = await s().getDoc(q), o = old.exists() ? old.data() : null, sameDay = o && new Date(ms(o.last)).toISOString().slice(0, 10) === new Date().toISOString().slice(0, 10);
  const since = o ? Date.now() - ms(o.last) : 9e9;   // below zero: the phone's clock is wrong, so leave it to the server
  if (since >= 0 && since < st.gap * 1000) throw {show: 'Please wait a minute between posts, then send it again.'};
  if (sameDay && o.n >= (m.role === 'member' ? st.daily : st.dailyTrusted)) throw {show: `You have reached today’s limit of ${m.role === 'member' ? st.daily : st.dailyTrusted} posts. Please come back tomorrow.`};
  const mail = !!(x.notify && me().email), tok = await J.fb.au.currentUser.getIdTokenResult(), b = s().writeBatch(db());
  b.set(q, {last: now, n: sameDay ? o.n + 1 : 1});
  b.set(s().doc(db(), 'cfsubs', id), {uid: me().uid, name: m.name, kind: x.kind, type: x.type || '', thread: x.thread || '', parent: x.parent || '', target: x.target || '', tk: x.tk || '', title: x.title || '', body: x.body, cat: x.cat || '',
    page: x.page || '', ptitle: x.ptitle || '', topic: x.topic || '', qid: x.qid || '', ctx: x.ctx || '', lang: C.langOf((x.title || '') + x.body), src: x.src || '', flags: c.flags, notify: mail, email: mail ? me().email : '', ev: tok.claims.email_verified === true, at: now, status: 'pending'});
  if (x.kind === 'thread') b.set(s().doc(db(), 'cffollows', me().uid + '_' + id), {uid: me().uid, t: id, mail, email: mail ? me().email : '', at: now});
  try { await b.commit(); } catch (e) { ga('community_error', {step: 'send', code: String(e.code || e.message).slice(0, 60)}); throw {show: NOTSENT + err(e) + ` (${e.code || 'error'})`}; }
  LS.set('jj_cf_sent', [(x.title || '') + ' ' + x.body.slice(0, 400), ...mine].slice(0, 6)); LS.set('jj_cf_times', [Date.now(), ...LS.get('jj_cf_times', [])].slice(0, 20));
  ga('community_submit', {kind: x.kind, category: x.cat || ''});
  J.fb.au.currentUser.getIdToken().then(t => fetch('/api/community-mail', {method: 'POST', headers: {'content-type': 'application/json', authorization: 'Bearer ' + t}, body: JSON.stringify({alert: id})})).catch(() => {});
  return id;
}
const thanks = 'Thank you. Your post has reached the Justujuu team and appears after it is checked. You can follow it in <a href="/community-me">My discussions</a>.';
function replyForm(box, kind, parent, label) {
  if ($('form', box)) { $('form', box).remove(); return; }
  const f = document.createElement('form'); f.className = 'askform cf-form';
  f.innerHTML = `<label>${label}<textarea name="body" rows="${kind === 'answer' ? 6 : 3}" dir="auto" required placeholder="${kind === 'answer' ? 'Explain your answer and say how you know. English, Urdu or Roman Urdu.' : 'Add a short comment.'}"></textarea></label>
    ${kind === 'answer' ? '<label>Source (optional, but it helps)<input name="src" maxlength="400" placeholder="Book and page, law and section, or an official website"></label>' : ''}<input name="website" tabindex="-1" autocomplete="off" class="cf-hp" aria-hidden="true">
    <label class="chkline"><input type="checkbox" name="notify" checked> Email me when it is checked</label><p class="cf-msg" role="alert"></p><div class="btns"><button class="btn red" type="submit">Send ${kind}</button></div>`;
  f.onsubmit = async ev => { ev.preventDefault(); const btn = $('button', f), msg = $('.cf-msg', f), body = f.body.value.trim(); if (body.length < 3) return; btn.disabled = true; msg.textContent = '';
    try { const src = f.src ? f.src.value.trim() : ''; const id = await submit({kind, thread: thr.dataset.id, parent, body: body + (src ? '\n\nSource: ' + src : ''), notify: f.notify.checked, cat: thr.dataset.cat}, f); if (id) f.outerHTML = `<p class="okbox">${thanks}</p>`; else btn.disabled = false; }
    catch (e) { btn.disabled = false; msg.textContent = e.show || err(e); } };
  box.appendChild(f); if (kind !== 'answer') f.body.focus(); return f;
}

/* ---------- a discussion ---------- */
if (thr) (async () => {
  const T = thr.dataset.id, shut = thr.dataset.shut === '1', post = $('.cf-post .cf-acts', thr);
  ga('community_view', {discussion: T, category: thr.dataset.cat});
  if (!shut) replyForm($('#cfreply'), 'answer', '', 'Your answer');
  thr.addEventListener('click', async ev => {
    const b = ev.target.closest('button[data-a]'); if (!b) return;
    const box = b.closest('.cf-acts'), id = box.dataset.t, k = box.dataset.k, a = b.dataset.a;
    if (a === 'comment') return replyForm(box.parentNode === thr || box.parentNode.matches('article') ? box.parentNode : box.parentNode, 'comment', id, 'Your comment');
    if (a === 'share') { const url = location.origin + '/community/' + T; try { if (navigator.share) await navigator.share({title: document.title, url}); else { await navigator.clipboard.writeText(url); b.textContent = 'Link copied'; } } catch (e) {} return; }
    if (!(await need())) return;
    b.disabled = true;
    try {
      if (a === 'vote') {
        const on = b.getAttribute('aria-pressed') === 'true', w = s().writeBatch(db()), v = s().doc(db(), 'cfvotes', me().uid + '_' + id);
        if (on) w.delete(v); else w.set(v, {uid: me().uid, t: id, k, th: T});
        w.update(s().doc(db(), k === 't' ? 'cfthreads' : 'cfreplies', id), {up: s().increment(on ? -1 : 1)});
        await w.commit(); const n = $('b', b); n.textContent = Math.max(0, +n.textContent + (on ? -1 : 1)); b.setAttribute('aria-pressed', !on);
      } else if (a === 'save' || a === 'follow') {
        const on = b.getAttribute('aria-pressed') === 'true';
        if (a === 'save') { const r = s().doc(db(), 'users', me().uid, 'community', 'state'), d = await s().getDoc(r), v = (d.exists() && d.data().saved) || []; await s().setDoc(r, {saved: on ? v.filter(x => x !== T) : [T, ...v.filter(x => x !== T)].slice(0, 300)}); }
        else await follow(T, !on);
        b.setAttribute('aria-pressed', !on); b.textContent = a === 'save' ? (on ? 'Save' : 'Saved') : (on ? 'Follow' : 'Following');
      } else if (a === 'accept') {
        const on = thr.dataset.accepted === id; await s().updateDoc(s().doc(db(), 'cfthreads', T), {accepted: on ? '' : id}); thr.dataset.accepted = on ? '' : id;
        $$('[data-a=accept]', thr).forEach(x => { x.textContent = x.closest('.cf-acts').dataset.t === thr.dataset.accepted ? '✓ Accepted' : 'Accept this answer'; });
      } else if (a === 'report') report(id, k, T);
    } catch (e) { alertBox(a === 'vote' && /permission/i.test(e.code || e.message || '') ? 'You cannot mark your own post, and each post can be marked once.' : err(e)); }
    b.disabled = false;
  });
  await ready; if (!me() || !db()) return;
  const go = goTake(); if (go && go.body) {
    const at = go.parent && $(`.cf-acts[data-t="${CSS.escape(go.parent)}"]`, thr), f = go.kind === 'answer' ? $('#cfreply form') : at && replyForm(at.parentNode, 'comment', go.parent, 'Your comment');
    if (f) { f.body.value = go.body; if (f.src) f.src.value = go.src || ''; f.scrollIntoView({block: 'center'}); f.requestSubmit(); }
  }
  try {
    const u = me().uid, [vs, st, fo, own] = await Promise.all([s().getDocs(s().query(s().collection(db(), 'cfvotes'), s().where('uid', '==', u), s().where('th', '==', T))), s().getDoc(s().doc(db(), 'users', u, 'community', 'state')),
      s().getDocs(s().query(s().collection(db(), 'cffollows'), s().where('uid', '==', u), s().where('t', '==', T))), s().getDocs(s().query(s().collection(db(), 'cfsubs'), s().where('uid', '==', u)))]);
    vs.docs.forEach(d => { const b = $(`.cf-acts[data-t="${d.data().t}"] [data-a=vote]`, thr); if (b) b.setAttribute('aria-pressed', 'true'); });
    if (st.exists() && (st.data().saved || []).includes(T)) { const b = $('[data-a=save]', post); b.setAttribute('aria-pressed', 'true'); b.textContent = 'Saved'; }
    if (fo.docs.length) { const b = $('[data-a=follow]', post); b.setAttribute('aria-pressed', 'true'); b.textContent = 'Following'; }
    const ids = own.docs.map(d => d.id);
    if (ids.includes(T)) $$('.cf-ans > .cf-c > .cf-acts', thr).forEach(a => { const b = document.createElement('button'); b.type = 'button'; b.dataset.a = 'accept'; b.textContent = a.dataset.t === thr.dataset.accepted ? '✓ Accepted' : 'Accept this answer'; a.prepend(b); });
    $$('.cf-acts', thr).forEach(a => { if (ids.includes(a.dataset.t)) { const v = $('[data-a=vote]', a); v.disabled = true; $('[data-a=report]', a).remove(); const l = document.createElement('a'); l.href = '/community-me#' + a.dataset.t; l.textContent = 'Edit or withdraw'; a.append(l); } });
  } catch (e) { console.warn('community', e); }
})();
async function follow(t, on) {
  const r = s().doc(db(), 'cffollows', me().uid + '_' + t); if (!on) return s().deleteDoc(r);
  const mail = !t.startsWith('cat:') && !!me().email; return s().setDoc(r, {uid: me().uid, t, mail, email: mail ? me().email : '', at: s().serverTimestamp()});
}
function report(t, k, th) {
  const W = ['Wrong or misleading', 'Rude or abusive', 'Advertisement or spam', 'Personal information', 'Political campaigning or sectarian', 'Leaked paper, cheating or pirated material', 'Something else'];
  const d = sheet(`<form class="askform"><h2>Report this post</h2><label>What is wrong?<select name="why">${W.map(w => `<option>${w}</option>`).join('')}</select></label><label>Tell us more (optional)<textarea name="text" rows="3" maxlength="900" dir="auto"></textarea></label><p class="cf-msg" role="alert"></p><div class="btns"><button class="btn red">Send report</button><button class="btn ghost" type="button" data-x>Cancel</button></div></form>`);
  $('[data-x]', d).onclick = () => d.close();
  $('form', d).onsubmit = async ev => { ev.preventDefault(); const f = ev.target;
    try { await s().setDoc(s().doc(db(), 'cfreports', me().uid + '_' + t), {uid: me().uid, name: member.name, t, k, th, why: f.why.value, text: f.text.value.trim(), at: s().serverTimestamp(), status: 'open'}); d.innerHTML = '<p>Thank you. The team will look at it.</p><div class="btns"><button class="btn" type="button">Close</button></div>'; $('button', d).onclick = () => d.close(); }
    catch (e) { $('.cf-msg', d).textContent = /permission/i.test(e.code || e.message || '') ? 'You have already reported this post.' : err(e); } };
}

/* ---------- the feed ---------- */
if (feed) (async () => {
  const cat = feed.dataset.cat, box = $('#cflist'), P = new URLSearchParams(location.search); let f = 'latest', q = P.get('q') || '', shown = 30, O = {follow: [], mine: []};
  const form = $('.cf-search', feed); form.q.value = q;
  async function draw() {
    const d = await index(); if (d.fail) { box.insertAdjacentHTML('afterbegin', '<p class="notice">Could not load the list just now. Please reload the page.</p>'); return; }
    if (['following', 'mine'].includes(f)) {
      await ready; if (!me()) { box.innerHTML = '<p class="notice">Please <a href="/login">log in</a> to see this list.</p>'; return; }
      try { const u = me().uid, [a, b] = await Promise.all([s().getDocs(s().query(s().collection(db(), 'cffollows'), s().where('uid', '==', u))), s().getDocs(s().query(s().collection(db(), 'cfsubs'), s().where('uid', '==', u)))]);
        O = {follow: a.docs.map(x => x.data().t), mine: b.docs.map(x => { const y = x.data(); return y.kind === 'thread' ? x.id : y.thread; })}; } catch (e) { box.innerHTML = `<p class="notice">${err(e)}</p>`; return; }
    }
    let L = cat ? d.list.filter(x => x.c === cat) : d.list; L = q ? C.find(L, q) : C.arrange(L, f, Date.now(), {...O, cat});
    box.innerHTML = (q ? `<p class="note">${L.length ? 'Results' : 'Nothing found'} for “${esc(q)}”. <button type="button" class="cf-link" data-clear>Clear search</button></p>` : f === 'mine' ? '<p class="note">Posts still waiting for approval are in <a href="/community-me">My discussions</a>.</p>' : '')
      + (L.slice(0, shown).map(x => C.card(x, d.st)).join('') || (q ? '<p><a class="btn red" href="/community-ask">Ask this question</a></p>' : '<p class="note">Nothing here yet.</p>')) + (L.length > shown ? '<p><button type="button" class="btn ghost" data-more>Show more</button></p>' : '');
  }
  form.onsubmit = ev => { ev.preventDefault(); q = form.q.value.trim(); shown = 30; draw(); ga('community_search', {}); };
  feed.addEventListener('click', ev => { const b = ev.target.closest('button'); if (!b) return;
    if (b.dataset.f) { f = b.dataset.f; q = ''; form.q.value = ''; shown = 30; $$('[data-f]', feed).forEach(x => x.setAttribute('aria-pressed', x === b)); draw(); }
    if ('more' in b.dataset) { shown += 30; draw(); } if ('clear' in b.dataset) { q = ''; form.q.value = ''; draw(); } });
  if (q) draw(); else if ($$('.cf-card', box).length >= 30) draw();
  if (cat) { await ready; if (!me() || !db()) return;
    const b = document.createElement('button'); b.type = 'button'; b.className = 'btn ghost'; let on = false; const t = 'cat:' + cat;
    try { on = (await s().getDocs(s().query(s().collection(db(), 'cffollows'), s().where('uid', '==', me().uid), s().where('t', '==', t)))).docs.length > 0; } catch (e) { return; }
    const lab = () => { b.textContent = on ? 'Following this category' : 'Follow this category'; }; lab(); $('.cf-head .btns').append(b);
    b.onclick = async () => { if (!(await need())) return; try { await follow(t, !on); on = !on; lab(); } catch (e) { alertBox(err(e)); } }; }
})();

/* ---------- ask / start a discussion / challenge an answer ---------- */
if (askp) (async () => {
  const P = new URLSearchParams(location.search), g = k => (P.get(k) || '').trim(), page = /^\/[\w\-/.]{0,190}$/.test(g('from')) ? C.pageKey(g('from')) : '', ch = g('ch') === '1' && g('about');
  const x0 = {page, ptitle: g('t').slice(0, 190), topic: g('topic').slice(0, 190), qid: /^JJ-[\w]{5,14}$/.test(g('qid')) ? g('qid') : '', ctx: g('about').slice(0, 880)}, d = await index(); await ready;
  if (!d.open) { askp.innerHTML = '<p class="notice">Justujuu Community is not open yet. You can <a href="/ask">ask the Justujuu team</a> now.</p>'; return; }
  const draft = LS.get('jj_cf_draft', null) || {}, cats = d.st.cats.filter(c => c.on !== false), cat = cats.some(c => c.id === g('cat')) ? g('cat') : '';
  if (ch) $('h1').textContent = 'Challenge an answer';
  askp.innerHTML = `${!me() ? '<p class="notice">You can write now; you will be asked to <a href="/login" data-li>log in or register free</a> before it is sent. Your draft is kept.</p>' : ''}
  <form class="askform card cf-form" style="padding:18px">${x0.ctx || x0.page ? `<div class="cf-ref"><b>About:</b> ${esc(x0.topic || x0.ptitle)}${x0.qid ? ' (ID ' + esc(x0.qid) + ')' : ''}${x0.ctx ? `<p dir="auto">${esc(x0.ctx)}</p>` : ''}</div>` : ''}
  ${ch ? '' : `<label>What is it?<select name="type"><option value="question">A question</option><option value="experience">My exam or interview experience</option><option value="discussion">A topic to discuss</option></select></label>`}
  <label>${ch ? 'What is wrong, in one line' : 'Title'}<input name="title" maxlength="140" dir="auto" required placeholder="${ch ? 'For example: The answer should be B, Article 63A' : 'For example: How many hours a day are enough for CSS Pakistan Affairs?'}"></label><div id="cfsim" aria-live="polite"></div>
  <label>${ch ? 'Your reasons' : 'Details'}<textarea name="body" rows="7" dir="auto" required placeholder="${ch ? 'Which option do you think is right, and why?' : 'Give the details others need. English, Urdu or Roman Urdu.'}"></textarea></label><small class="note" id="cfcount"></small>
  <label>${ch ? 'Your source' : 'Source (optional)'}<input name="src" maxlength="400" ${ch ? 'required' : ''} placeholder="Book and page, law and section, or an official website"></label>
  <label>Category<select name="cat" required><option value="">Choose…</option>${cats.map(c => `<option value="${c.id}"${c.id === cat ? ' selected' : ''}>${esc(c.name)}</option>`).join('')}</select></label>
  <input name="website" tabindex="-1" autocomplete="off" class="cf-hp" aria-hidden="true"><label class="chkline"><input type="checkbox" name="notify" checked> <span>Email me when it is checked and when someone answers</span></label>
  <p class="note">Everyone can read it once it is approved. No phone numbers, emails, adverts or leaked papers. <a href="/community-rules" target="_blank">Rules</a></p><p class="cf-msg" role="alert"></p>
  <div class="btns"><button class="btn red" type="submit">${ch ? 'Send challenge' : 'Send for approval'}</button><button class="btn ghost" type="button" data-pre>Preview</button></div><div id="cfpre"></div></form>`;
  const f = $('form', askp), sim = $('#cfsim'), li = $('[data-li]', askp); let seen = false; if (li) li.onclick = ev => { ev.preventDefault(); login(); };
  if (draft.k === (x0.qid || x0.page) && !f.title.value) { f.title.value = draft.title || ''; f.body.value = draft.body || ''; f.src.value = draft.src || ''; if (draft.cat) f.cat.value = draft.cat; if (draft.type && f.type) f.type.value = draft.type; }
  const close = () => C.similar(f.title.value + (x0.qid ? '' : ''), d.list).concat(x0.qid ? d.list.filter(y => y.q === x0.qid).map(x => ({x, s: 1})) : []).filter((y, i, a) => a.findIndex(z => z.x.id === y.x.id) === i);
  const look = () => { const L = f.title.value.trim().length > 7 || x0.qid ? close() : []; sim.innerHTML = L.length ? `<div class="cf-sim"><b>Already discussed? Please look first.</b><ul>${L.map(y => `<li dir="auto"><a href="/community/${y.x.id}" target="_blank">${esc(y.x.t)}</a>${y.x.n ? ' (' + C.plural(y.x.n, 'answer') + ')' : ''}</li>`).join('')}</ul></div>` : ''; return L; };
  const keep = () => { LS.set('jj_cf_draft', {k: x0.qid || x0.page, title: f.title.value, body: f.body.value, src: f.src.value, cat: f.cat.value, type: f.type ? f.type.value : ''}); $('#cfcount').textContent = `${f.body.value.length} / ${d.st.maxBody}`; };
  let tm; f.addEventListener('input', () => { keep(); clearTimeout(tm); tm = setTimeout(look, 350); }); keep(); look();
  $('[data-pre]', f).onclick = () => { $('#cfpre').innerHTML = `<div class="cf-post"><h3 dir="auto">${esc(f.title.value)}</h3><div class="cf-b">${C.rich(f.body.value)}</div></div>`; };
  f.onsubmit = async ev => {
    ev.preventDefault(); const msg = $('.cf-msg', f), btn = $('button[type=submit]', f); msg.textContent = '';
    if (f.title.value.trim().length < 10) { msg.textContent = 'Please write a fuller title.'; return; }
    if (!seen && look().some(y => y.s >= 0.6)) { seen = true; msg.textContent = 'A very similar discussion exists (see above). If yours is different, press Send again.'; sim.scrollIntoView({block: 'center'}); return; }
    btn.disabled = true;
    try { const id = await submit({...x0, kind: 'thread', type: ch ? 'challenge' : f.type.value, title: f.title.value.trim(), body: f.body.value.trim(), src: f.src.value.trim(), cat: f.cat.value, notify: f.notify.checked}, f);
      if (id) { LS.set('jj_cf_draft', null); askp.innerHTML = `<p class="okbox">${thanks}</p><p><a class="btn" href="/community">Back to the community</a></p>`; } else btn.disabled = false; }
    catch (e) { btn.disabled = false; msg.textContent = e.show || err(e); }
  };
  if (goTake() && f.title.value && f.body.value) { seen = true; f.scrollIntoView({block: 'end'}); f.requestSubmit(); }
})();

/* ---------- my discussions, saved, following, notifications ---------- */
if (mep) (async () => {
  await ready; if (!me()) { mep.innerHTML = '<p class="notice">Please <a href="/login">log in or register free</a> to see your posts, saved discussions and notifications.</p>'; return; }
  if (!db()) { mep.innerHTML = J.previewNote(); return; }
  try {
    const u = me().uid, get = (c, ...w) => s().getDocs(s().query(s().collection(db(), c), s().where('uid', '==', u), ...w)).then(r => r.docs.map(d => ({id: d.id, ...d.data()})));
    const [m, subs, fol, notes, st, d] = await Promise.all([loadMember(), get('cfsubs'), get('cffollows'), get('cfnotes'), s().getDoc(s().doc(db(), 'users', u, 'community', 'state')), index()]);
    const T = Object.fromEntries(d.list.map(x => [x.id, x])), saved = ((st.exists() && st.data().saved) || []).map(i => T[i]).filter(Boolean), by = (a, b) => ms(b.at) - ms(a.at);
    subs.sort(by); notes.sort(by); LS.set('jj_cf_n', {t: Date.now(), n: 0});
    const ST = {pending: 'Waiting to be checked', published: 'Published', rejected: 'Not published', withdrawn: 'Withdrawn', removed: 'Removed'}, KD = {thread: 'Discussion', answer: 'Answer', comment: 'Comment', edit: 'Edit', withdraw: 'Request to withdraw'};
    const link = x => '/community/' + (x.kind === 'thread' ? x.id : x.thread + '#' + x.id);
    mep.innerHTML = `${m ? `<p>Your username: <b>${esc(m.name)}</b>${m.expert ? ` <span class="cf-lab ex">Verified expert: ${esc(m.expert)}</span>` : ''}</p>${m.status !== 'ok' ? `<p class="notice">${m.status === 'warned' ? 'You have received a warning.' : m.status === 'suspended' && ms(m.until) > Date.now() ? 'Your posting is suspended until ' + C.day(ms(m.until)) + '.' : m.status === 'banned' ? 'This account can no longer post.' : 'Your suspension is over.'} ${esc(m.why || '')}</p>` : ''}` : '<p class="note">You will choose a username when you first post or mark something as useful.</p>'}
      <h2>Notifications</h2>${notes.slice(0, 40).map(n => `<p class="cf-note${n.read ? '' : ' new'}"><a href="${esc(n.link)}">${esc(n.text)}</a> <small>${C.day(ms(n.at))}</small></p>`).join('') || '<p class="note">None yet.</p>'}
      <h2>My posts</h2>${subs.map(x => `<div class="cf-card" id="${esc(x.id)}"><p class="cf-meta">${KD[x.kind]} · ${C.day(ms(x.at))} · <b class="st-${x.status}">${ST[x.status] || x.status}</b></p>${x.title ? `<h3 dir="auto">${esc(x.title)}</h3>` : ''}<p dir="auto">${esc(C.excerpt(x.body, 260))}</p>${x.reason && x.status !== 'published' ? `<p class="notice">Reason: ${esc(x.reason)}</p>` : ''}
        <div class="cf-acts" data-id="${esc(x.id)}">${x.status === 'published' && ['thread', 'answer', 'comment'].includes(x.kind) ? `<a href="${link(x)}">Open</a><button type="button" data-m="edit">Edit</button><button type="button" data-m="withdraw">Withdraw</button>` : x.status === 'pending' ? '<button type="button" data-m="cancel">Withdraw</button>' : ''}</div></div>`).join('') || '<p class="note">You have not posted yet. <a href="/community-ask">Ask a question</a></p>'}
      <h2>Saved</h2>${saved.map(x => C.card(x, d.st)).join('') || '<p class="note">Tap Save on a discussion to keep it here.</p>'}
      <h2>Following</h2>${fol.filter(x => x.t.startsWith('cat:') || T[x.t]).map(x => `<div class="cf-fol" data-t="${esc(x.t)}"><a href="/community/${x.t.startsWith('cat:') ? 'c/' + x.t.slice(4) : x.t}" dir="auto">${esc(x.t.startsWith('cat:') ? C.catName(d.st, x.t.slice(4)) : T[x.t].t)}</a>${x.t.startsWith('cat:') ? '' : `<label><input type="checkbox" data-mail${x.mail ? ' checked' : ''}> Email</label>`}<button type="button" class="cf-link" data-un>Stop following</button></div>`).join('') || '<p class="note">Discussions you start or follow are listed here.</p>'}`;
    if (location.hash) { const el = document.getElementById(decodeURIComponent(location.hash.slice(1))); if (el) el.scrollIntoView(); }
    notes.filter(n => !n.read).slice(0, 40).forEach(n => s().updateDoc(s().doc(db(), 'cfnotes', n.id), {read: true}).catch(() => {}));
    mep.addEventListener('change', async ev => { if (!('mail' in ev.target.dataset)) return; const t = ev.target.closest('.cf-fol').dataset.t, on = ev.target.checked; try { await s().setDoc(s().doc(db(), 'cffollows', u + '_' + t), {uid: u, t, mail: on, email: on ? me().email : '', at: s().serverTimestamp()}); } catch (e) { ev.target.checked = !on; } });
    mep.addEventListener('click', async ev => {
      const b = ev.target.closest('button'); if (!b) return;
      if ('un' in b.dataset) { const r = b.closest('.cf-fol'); try { await follow(r.dataset.t, false); r.remove(); } catch (e) { alertBox(err(e)); } return; }
      const a = b.closest('.cf-acts'), x = a && subs.find(y => y.id === a.dataset.id); if (!x || !b.dataset.m) return;
      if (b.dataset.m === 'cancel') { try { await s().updateDoc(s().doc(db(), 'cfsubs', x.id), {status: 'withdrawn'}); $('b[class^=st-]', a.parentNode).textContent = 'Withdrawn'; a.innerHTML = ''; } catch (e) { alertBox(err(e)); } return; }
      const w = b.dataset.m === 'withdraw', dl = sheet(`<form class="askform"><h2>${w ? 'Withdraw this post' : 'Edit this post'}</h2><p class="note">The team checks ${w ? 'the request' : 'your change'} before anything changes on the site.</p>${!w && x.kind === 'thread' ? `<label>Title<input name="title" maxlength="140" dir="auto" value="${esc(x.title)}"></label>` : ''}<label>${w ? 'Why?' : 'Text'}<textarea name="body" rows="${w ? 3 : 9}" dir="auto" required>${w ? '' : esc(x.body)}</textarea></label><p class="cf-msg" role="alert"></p><div class="btns"><button class="btn red">Send</button><button class="btn ghost" type="button" data-x>Cancel</button></div></form>`);
      $('[data-x]', dl).onclick = () => dl.close();
      $('form', dl).onsubmit = async e2 => { e2.preventDefault(); const f = e2.target; try { await submit({kind: w ? 'withdraw' : 'edit', target: x.id, tk: x.kind === 'thread' ? 't' : 'r', thread: x.kind === 'thread' ? x.id : x.thread, title: f.title && f.title.value ? f.title.value.trim() : '', body: f.body.value.trim(), cat: x.cat, notify: false}); dl.innerHTML = `<p>${thanks}</p><div class="btns"><button class="btn" type="button">Close</button></div>`; $('button', dl).onclick = () => dl.close(); } catch (e) { $('.cf-msg', dl).textContent = e.show || err(e); } };
    });
  } catch (e) { console.warn(e); mep.innerHTML = `<p class="notice">${err(e)}</p>`; }
})();
})();
