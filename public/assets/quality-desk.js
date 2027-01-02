/* Justujuu: the quality desk (quality-desk.html, team only: staff/{uid}). Table of check statuses by subject (data/quality.json,
   written by qa_status.py on every build), lists of questions by status, and two ways for a teacher to check:
   "Mark" (sees the key) and "Blind test" (answers without the key). Results: Firestore qareview/{question ID}
   {s, t, q, v: right|wrong|unclear, mode: open|blind, pick, note, by, uid, at}; firestore.rules lets only the team read or write them. */
(() => {
const box = document.getElementById('qualmount'); if (!box) return;
const boot = () => { const J = window.JJ; if (!J) return setTimeout(boot, 100); const {Store, LS, esc} = J;
  const LET = 'ABCDEF', num = n => n.toLocaleString('en-GB'); let s, U, ME, Q, REV = {}, REP = null, RULES = true, cache = {};
  const strip = q => J.qid(q[0], q[1][q[2]]);
  const file = async slug => cache[slug] || (cache[slug] = await (await fetch('/data/' + slug + '.json')).json());
  Store.onAuth(async u => {
    if (!u) { box.innerHTML = '<p class="notice">This page is for the Justujuu team. Please log in first.</p><p><button class="btn red" type="button" id="qlog">Log in</button></p>'; document.getElementById('qlog').onclick = () => J.goLogin(); return; }
    U = u; if (!J.fb) { box.innerHTML = '<p class="notice">Accounts are not connected just now. Please reload the page.</p>'; return; }
    s = J.fb.fs; let me = null; try { const d = await s.getDoc(s.doc(J.fb.db, 'staff', u.uid)); me = d.exists() ? d.data() : null; } catch (e) {}
    if (!me) { box.innerHTML = '<p class="notice">This account is not in the team list. The <a href="/answer-desk">Answer desk</a> shows how to add one.</p>'; return; }
    ME = (me.name || 'Justujuu').slice(0, 60); box.innerHTML = '<p class="note">Loading…</p>';
    try { Q = await (await fetch('/data/quality.json')).json(); } catch (e) { box.innerHTML = '<p class="notice">Could not load the list. Please reload.</p>'; return; }
    try { (await s.getDocs(s.collection(J.fb.db, 'qareview'))).docs.forEach(d => REV[d.id] = d.data()); } catch (e) { RULES = false; }
    try { const rq = s.query(s.collection(J.fb.db, 'reports'), s.where('status', '==', 'open')); REP = s.getCountFromServer ? (await s.getCountFromServer(rq)).data().count : (await s.getDocs(rq)).size; } catch (e) {}
    home();
  });
  /* the lowest share of right answers that the sample supports, 95% sure (Wilson, one side; no mistake at all: 0.05^(1/n)) */
  const floor95 = (k, n) => { if (!n) return 0; if (k === n) return Math.pow(.05, 1 / n); const z = 1.645, p = k / n; return (p + z * z / (2 * n) - z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n); };
  const pc = x => (Math.floor(x * 1000) / 10) + '%';
  function home() {
    const keys = ['L', 'N', 'B', 'S', 'K', 'C', 'F', 'P'], T = {}; let all = 0;
    const rows = Q.s.map(([n, slug, ts]) => { const c = {}; let t = 0; ts.forEach(x => { for (const k of x[2]) { c[k] = (c[k] || 0) + 1; t++; } }); keys.forEach(k => T[k] = (T[k] || 0) + (c[k] || 0)); all += t;
      const r = Object.values(REV).filter(v => v.s === n); return {n, slug, c, t, r: r.length, bad: r.filter(v => v.v !== 'right').length}; });
    const R = Object.values(REV), B = R.filter(v => v.mode === 'blind'), ok = B.filter(v => v.v === 'right').length, bad = R.filter(v => v.v !== 'right').length;
    box.innerHTML = `${RULES ? '' : '<p class="notice">Teachers’ checks cannot be saved yet: the new database rules are not published (Firebase console → Firestore Database → Rules). The table below works without them.</p>'}
    <p class="note">State of the question bank on ${esc(Q.date)} (the past-papers archive, which keeps the papers as set, is not in this table). “Checked with the law text”, “Sum recalculated”, “Blind check agreed” and “Key read once” are checks by software or AI. <b>Only the column “Teacher” is independent validation.</b></p>
    <div style="display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(148px,1fr));margin:14px 0">${[['Questions', all], ...keys.map(k => [Q.names[k], T[k]]), ['Checked by a teacher', R.length], ['Teacher’s doubts', bad], ['Open student reports', REP == null ? '?' : REP]].map(x => `<div class="card" style="padding:12px 14px;margin:0"><b style="font-size:1.35rem">${typeof x[1] === 'number' ? num(x[1]) : x[1]}</b><br><small>${esc(x[0])}</small></div>`).join('')}</div>
    <div class="card" style="padding:16px;margin:16px 0"><h2 style="margin-top:0">Blind test by a teacher</h2><p>The teacher answers without seeing our key. For a claim of 99% accuracy with 95% certainty, about 300 questions taken at random must all agree with the key (or about 475 with one mistake).</p>
      <p><b>So far: ${B.length} answered, ${ok} agree${B.length ? ` (${pc(ok / B.length)}). With 95% certainty at least ${pc(floor95(ok, B.length))} of the keys are right.` : '.'}</b></p>
      <div class="btns"><select id="bsub" aria-label="Subject"><option value="">Whole bank, at random</option>${rows.map(r => `<option value="${r.slug}">${esc(r.n)}</option>`).join('')}</select> <button class="btn red" type="button" id="bgo"${RULES ? '' : ' disabled'}>Start</button></div></div>
    <h2>By subject</h2><p class="note">Tap a number to see those questions.</p>
    <div class="scroll" tabindex="0" role="region" aria-label="Check status by subject"><table class="data"><thead><tr><th>Subject</th><th>All</th>${keys.map(k => `<th>${esc(Q.names[k])}</th>`).join('')}<th>Teacher</th></tr></thead><tbody>${rows.map(r => `<tr><td>${esc(r.n)}</td><td>${num(r.t)}</td>${keys.map(k => `<td>${r.c[k] ? `<button type="button" class="linkbtn" data-l="${r.slug}|${k}">${num(r.c[k])}</button>` : '–'}</td>`).join('')}<td>${r.r ? `<button type="button" class="linkbtn" data-l="${r.slug}|T">${r.r}${r.bad ? ` (${r.bad} ⚑)` : ''}</button>` : '–'}</td></tr>`).join('')}</tbody></table></div>
    <p><button class="btn ghost" type="button" id="qcsv">Download teachers’ checks (CSV)</button> <a class="btn ghost" href="/answer-desk#d-rep">Open student reports</a></p>`;
    box.querySelectorAll('[data-l]').forEach(b => b.onclick = () => { const [a, k] = b.dataset.l.split('|'); list(a, k, 0); });
    document.getElementById('bgo').onclick = () => blind(document.getElementById('bsub').value);
    document.getElementById('qcsv').onclick = () => { const c = x => '"' + String(x == null ? '' : x).replace(/"/g, '""').replace(/^([=+\-@])/, "'$1") + '"';
      const t = '\ufeff' + ['ID,Subject,Topic,Question,Result,Mode,Chosen,Note,By'].concat(Object.entries(REV).map(([id, v]) => [id, v.s, v.t, v.q, v.v, v.mode, v.pick, v.note, v.by].map(c).join(','))).join('\r\n'), a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([t], {type: 'text/csv'})); a.download = 'justujuu-teacher-checks.csv'; a.click(); };
  }
  async function save(id, v) { const d = Object.assign({note: '', pick: ''}, v, {q: v.q.slice(0, 1500), by: ME, uid: U.uid, at: s.serverTimestamp()}); await s.setDoc(s.doc(J.fb.db, 'qareview', id), d); REV[id] = d; }
  const flat = async slug => { const d = await file(slug), m = Q.s.find(x => x[1] === slug), out = []; d.topics.forEach((t, i) => t.qs.forEach((q, j) => out.push({q, t: t.name, p: t.slug, s: d.name, slug, st: (m[2][i] && m[2][i][2][j]) || 'P', id: strip(q)}))); return out; };
  async function list(slug, k, at) {
    box.innerHTML = '<p class="note">Loading…</p>'; const A = (await flat(slug)).filter(x => k === 'T' ? REV[x.id] : x.st === k), P = A.slice(at, at + 20), nm = (Q.s.find(x => x[1] === slug) || [''])[0];
    box.innerHTML = `<p><button class="btn ghost" type="button" id="qb">← Back</button></p><h2>${esc(nm)}: ${k === 'T' ? 'Checked by a teacher' : esc(Q.names[k])} <small>(${num(A.length)})</small></h2>` + P.map((x, n) => { const r = REV[x.id];
      return `<div class="qa desk" data-n="${n}"><p class="qa-meta">${esc(x.t)} · ID ${x.id}${r ? ` · <b>${esc(r.v)}</b> by ${esc(r.by || '')}` : ''}</p><p dir="auto" style="white-space:pre-line"><b>${esc(x.q[0])}</b></p>${x.q[3] ? `<img src="/${esc(x.q[3])}" alt="" style="max-width:100%">` : ''}<ul>${x.q[1].map((o, i) => `<li dir="auto">${LET[i]}. ${esc(o)}${i === x.q[2] ? ' ✓' : ''}</li>`).join('')}</ul>${x.q[4] ? `<p class="note" dir="auto">${esc(x.q[4])}</p>` : ''}${x.q[5] ? `<p class="note">Source: ${esc(x.q[5])}</p>` : ''}
        <label>Note (needed for a doubt)<input type="text" maxlength="500" value="${esc((r && r.note) || '')}"></label><div class="btns"><button class="btn red" type="button" data-v="right">Key is right</button><button class="btn ghost" type="button" data-v="wrong">⚑ Key is wrong</button><button class="btn ghost" type="button" data-v="unclear">⚑ Unclear</button></div><p class="dmsg" role="status"></p></div>`; }).join('') +
      `<div class="btns">${at ? '<button class="btn ghost" type="button" id="qp">← Earlier</button>' : ''}${at + 20 < A.length ? '<button class="btn ghost" type="button" id="qn">Next 20 →</button>' : ''}</div>`;
    const g = (i, f) => { const e = document.getElementById(i); if (e) e.onclick = f; }; g('qb', home); g('qp', () => list(slug, k, at - 20)); g('qn', () => list(slug, k, at + 20)); scrollTo(0, box.offsetTop - 80);
    box.querySelectorAll('[data-v]').forEach(b => b.onclick = async () => { const c = b.closest('[data-n]'), x = P[+c.dataset.n], m = c.querySelector('.dmsg'), note = c.querySelector('input').value.trim(), v = b.dataset.v;
      if (v !== 'right' && note.length < 3) { m.textContent = 'Please write what is wrong and the source.'; return; } m.textContent = 'Saving…';
      try { await save(x.id, {s: x.s, t: x.t, q: x.q[0], v, mode: 'open', note}); m.textContent = 'Saved.'; } catch (e) { m.textContent = 'Could not save: ' + (e.code || e.message); } });
  }
  async function blind(slug) {
    box.innerHTML = '<p class="note">Choosing a question…</p>'; let sub = slug;
    if (!sub) { const W = Q.s.map(x => [x[1], x[2].reduce((a, t) => a + t[2].length, 0)]); let r = Math.random() * W.reduce((a, w) => a + w[1], 0); for (const w of W) { r -= w[1]; if (r < 0) { sub = w[0]; break; } } }
    const A = (await flat(sub)).filter(x => !REV[x.id]); if (!A.length) { box.innerHTML = '<p class="notice">Every question here has been checked.</p>'; setTimeout(home, 1500); return; }
    const x = A[Math.floor(Math.random() * A.length)], f = document.createElement('form'); f.className = 'qa desk';
    f.innerHTML = `<p class="qa-meta">${esc(x.s)} · ${esc(x.t)}</p><p dir="auto" style="white-space:pre-line"><b>${esc(x.q[0])}</b></p>${x.q[3] ? `<img src="/${esc(x.q[3])}" alt="" style="max-width:100%">` : ''}<fieldset style="border:0;padding:0;margin:0"><legend class="note">Your answer</legend>${x.q[1].map((o, i) => `<label style="display:block;padding:8px 0" dir="auto"><input type="radio" name="p" value="${i}"> ${LET[i]}. ${esc(o)}</label>`).join('')}<label style="display:block;padding:8px 0"><input type="radio" name="p" value="x"> None, or more than one, is right (unclear)</label></fieldset>
      <label>Note (optional)<input type="text" name="note" maxlength="500"></label><div class="btns"><button class="btn red" type="submit">Save my answer</button><button class="btn ghost" type="button" data-skip>Skip: not my subject</button><button class="btn ghost" type="button" data-end>Finish</button></div><p class="dmsg" role="status"></p>`;
    box.replaceChildren(f); const m = f.querySelector('.dmsg'); f.querySelector('[data-end]').onclick = home; f.querySelector('[data-skip]').onclick = () => blind(slug);
    f.onsubmit = async e => { e.preventDefault(); const p = f.p.value; if (p === '') { m.textContent = 'Choose an answer first.'; return; } const v = p === 'x' ? 'unclear' : +p === x.q[2] ? 'right' : 'wrong'; f.querySelectorAll('button,input').forEach(b => b.disabled = true); m.textContent = 'Saving…';
      try { await save(x.id, {s: x.s, t: x.t, q: x.q[0], v, mode: 'blind', pick: p === 'x' ? 'unclear' : x.q[1][+p], note: f.note.value.trim()}); } catch (er) { m.textContent = 'Could not save: ' + (er.code || er.message); f.querySelectorAll('button,input').forEach(b => b.disabled = false); return; }
      m.innerHTML = `${v === 'right' ? '✓ Your answer agrees with our key.' : `⚑ Our key says: <b dir="auto">${esc(x.q[1][x.q[2]])}</b>.`} ${x.q[4] ? `<br><span class="note" dir="auto">${esc(x.q[4])}</span>` : ''}<br><button class="btn red" type="button">Next question</button>`; m.querySelector('button').onclick = () => blind(slug); };
  }
};
boot();
})();
