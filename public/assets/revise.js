/* Justujuu: revision tools.
   - Save (bookmark) any question; "Report a mistake" on every question (Netlify form "report").
   - Mistakes bank: every question answered wrongly in practice or a test is kept and comes back for
     revision after 1, 3, 7 and 14 days (spaced revision); answered right four times in a row, it is learnt.
   - Daily challenge: the same 10 PMS GK questions for everyone each day, with a streak.
   Everything is kept in this browser (localStorage) until accounts move to Firebase. */
(function () {
  const ROOT = document.body.dataset.root || '';
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
  const LS = {
    get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };
  const L = 'ABCDE';
  const GAP = [1, 3, 7, 14];                       // days until the next revision, by box
  const pad = n => String(n).padStart(2, '0');
  const iso = d => d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
  const today = () => iso(new Date());
  const plus = (s, n) => { const d = new Date(s + 'T12:00:00'); d.setDate(d.getDate() + n); return iso(d); };
  // Question ID (review of 25 Dec 2026): djb2 (7 base-36 characters, the old ID) + 20 bits of FNV-1a (4 more), so two
  // different questions no longer share an ID. Same as app.js qid(). Old revision lists are re-keyed once (migrate()).
  const hash = s => { let h = 5381, f = 0x811c9dc5; for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i); h = ((h << 5) + h + c) | 0; f = Math.imul(f ^ c, 0x01000193); }
    return 'q' + (h >>> 0).toString(36).padStart(7, '0') + ((f >>> 0) & 0xfffff).toString(36).padStart(4, '0'); };
  const keyOf = q => hash(String(q.q).replace(/^\[[^\]]*(?:Act|Ordinance|Order|Code|Constitution|laws)\b[^\]]*\] /, '') + '|' + q.o[q.a]);   // without the Act's name in front, as app.js qid()
  const qidOf = q => 'JJ-' + keyOf(q).slice(1).toUpperCase();   // the question's ID, as app.js qid()
  (function migrate() {
    if (LS.get('jj_keys', 0) >= 2) return;
    ['jj_rev', 'jj_saved'].forEach(name => { const o = LS.get(name, {}), n = {}; Object.values(o).forEach(x => { if (x && x.q && x.o) n[keyOf(x)] = x; }); LS.set(name, n); });
    LS.set('jj_keys', 2);
  })();

  const Rev = {
    all() { return LS.get('jj_rev', {}); },
    put(o) { LS.set('jj_rev', o); badge(); },
    miss(q) {                                       // answered wrongly: back to box 0, due tomorrow
      const o = this.all(), k = keyOf(q), old = o[k] || {};
      o[k] = {q: q.q, o: q.o, a: q.a, ex: q.ex || '', ref: q.ref || '', t: q.t || '', u: q.u || '', img: q.img || '', box: 0, due: plus(today(), 1), n: (old.n || 0) + 1, ts: Date.now()};
      this.put(o);
    },
    result(k, right) {                              // answered in revision
      const o = this.all(), x = o[k]; if (!x) return;
      if (right) { x.box++; if (x.box >= GAP.length) { delete o[k]; } else x.due = plus(today(), GAP[x.box]); }
      else { x.box = 0; x.due = plus(today(), 1); x.n = (x.n || 0) + 1; }
      this.put(o);
    },
    due() { const t = today(); return Object.entries(this.all()).filter(([, x]) => x.due <= t); }
  };
  const Saved = {
    all() { return LS.get('jj_saved', {}); },
    has(q) { return !!this.all()[keyOf(q)]; },
    toggle(q) {
      const o = this.all(), k = keyOf(q);
      if (o[k]) delete o[k]; else o[k] = {q: q.q, o: q.o, a: q.a, ex: q.ex || '', ref: q.ref || '', t: q.t || '', u: q.u || '', img: q.img || '', ts: Date.now()};
      LS.set('jj_saved', o); return !!o[k];
    }
  };

  function badge() {
    const b = $('#revCount'); if (!b) return;
    const n = Rev.due().length;
    b.hidden = !n; b.textContent = n > 99 ? '99+' : n;
  }

  /* ---------- toolbar under a question: Save · Report a mistake ---------- */
  function tools(q) {
    const d = document.createElement('div');
    d.className = 'qtools';
    const on = Saved.has(q);
    const id = qidOf(q);
    d.innerHTML = `<span class="qt-id" title="Question ID: quote it when you report a mistake">ID ${id}</span><button type="button" class="qt-save" aria-pressed="${on}">${on ? '★ Saved' : '☆ Save'}</button><button type="button" class="qt-rep">⚑ Report a mistake</button><a class="qt-ask" href="${askHref(q)}">❓ Ask about this</a><button type="button" class="qt-dis">💬 Discuss</button><button type="button" class="qt-chal">⚖ Challenge answer</button>`;
    const lab = () => { const n = window.JJ && window.JJ.cf && window.JJ.cf.q[id]; if (n) $('.qt-dis', d).textContent = `💬 Discuss (${n})`; }; lab(); document.addEventListener('jj:cf', lab);
    d.addEventListener('click', ev => {
      const b = ev.target.closest('button'); if (!b) return;
      ev.stopPropagation();
      if (b.classList.contains('qt-dis') || b.classList.contains('qt-chal')) { location.href = talkHref(q, b.classList.contains('qt-chal')); return; }
      if (b.classList.contains('qt-save')) {
        const now = Saved.toggle(q);
        b.textContent = now ? '★ Saved' : '☆ Save'; b.setAttribute('aria-pressed', now);
        if (now) note(d, `Saved. Find it any time in <a href="${ROOT}revision.html#saved">My revision</a>.`);
      } else report(d, q);
    });
    return d;
  }
  // Justujuu Community (shown only while it is open): the discussion form with this MCQ's ID, text, topic and page filled in.
  // The answer is included only in a challenge, so a discussion opened during practice does not give it away.
  function talkHref(q, ch) {
    const about = (q.q + '  ' + q.o.map((o, i) => L[i] + ') ' + o).join('  ') + (ch ? '  Answer on the site: ' + L[q.a] + ') ' + q.o[q.a] : '')).slice(0, 880), bl = $('[data-qablock]');
    return '/community-ask?' + new URLSearchParams({about, qid: qidOf(q), from: location.pathname, t: document.title.split('|')[0].trim().slice(0, 180), topic: (q.t || '').slice(0, 180), cat: (bl && bl.dataset.cfcat) || '', ...(ch ? {ch: 1} : {})});
  }
  // "Ask about this": opens Ask Justujuu with the question (and its options) attached, so the answer appears under this page too.
  function askHref(q) {
    const about = (q.q + '  ' + q.o.map((o, i) => L[i] + ') ' + o).join('  ')).slice(0, 680);
    return ROOT + 'ask.html?' + new URLSearchParams({about, from: location.pathname, t: (q.t || document.title.split('|')[0].trim()).slice(0, 180)});
  }
  function note(d, html) {
    let p = $('.qt-note', d);
    if (!p) { p = document.createElement('p'); p.className = 'qt-note'; d.appendChild(p); }
    p.innerHTML = html;
  }
  function report(d, q, kind) {
    if ($('form', d)) { $('form', d).remove(); return; }
    const notes = kind === 'notes';
    const f = document.createElement('form');
    f.className = 'qt-form';
    f.innerHTML = `<label>${notes ? 'What is wrong in these notes? Copy the sentence and say what should change.' : 'What is wrong with this question?'}<textarea name="problem" rows="3" required placeholder="${notes ? 'For example: the notes say 57.5%, but the share was 56% in 2010–11… (a source helps us check)' : 'For example: the answer should be B, because… (a source helps us check)'}"></textarea></label>
      <label>Your name (optional)<input name="name" autocomplete="name"></label>
      <div class="btns"><button class="btn red" type="submit">Send report</button><button class="btn ghost" type="button" data-x>Cancel</button></div>`;
    f.addEventListener('click', ev => { if (ev.target.closest('[data-x]')) f.remove(); });
    f.addEventListener('submit', async ev => {
      ev.preventDefault();
      const opts = notes ? '' : q.o.map((o, i) => L[i] + ') ' + o).join(' | '), ans = notes ? '' : L[q.a] + ') ' + q.o[q.a];
      const body = new URLSearchParams({'form-name': 'report', question: q.q, options: opts,
        answer: ans, page: location.href, topic: (notes ? '' : 'ID ' + qidOf(q) + ' · ') + (q.t || ''), problem: f.problem.value, name: f.name.value});
      const btn = $('button[type=submit]', f); btn.disabled = true; btn.textContent = 'Sending…';
      try {
        // two copies: the team's answer desk (Firestore) and Netlify Forms; the report counts as sent if either one arrives
        const a = window.JJ && window.JJ.fileReport ? window.JJ.fileReport({kind: notes ? 'notes' : 'mcq', q: q.q, opts, ans, page: location.pathname,
          ptitle: document.title.split('|')[0].trim(), topic: ((notes ? '' : 'ID ' + qidOf(q) + ' · ') + (q.t || '')).slice(0, 200), problem: f.problem.value, name: f.name.value}) : Promise.reject();
        const b = fetch('/', {method: 'POST', headers: {'Content-Type': 'application/x-www-form-urlencoded'}, body}).then(r => { if (!r.ok) throw new Error(r.status); });
        const got = await Promise.allSettled([a, b]);
        if (!got.some(x => x.status === 'fulfilled')) throw new Error('not sent');
        f.remove(); note(d, `Thank you. Your report has reached the Justujuu team; we check every report against a source and correct the ${notes ? 'notes' : 'question'}.`);
      } catch (e) {
        btn.disabled = false; btn.textContent = 'Send report';
        note(d, `Could not send just now. Please try again, or write to us on the <a href="${ROOT}feedback.html">Feedback page</a>.`);
      }
    });
    d.appendChild(f);
    f.problem.focus();
  }

  /* ---------- practice pages (#qlist .mcq) ---------- */
  const list = $('#qlist');
  if (list) {
    const tm = $('#testmount'), D = tm ? tm.dataset : {};
    const qOf = m => ({q: $('.qn span[dir]', m).textContent, o: $$('.opt span[dir]', m).map(x => x.textContent), a: +m.dataset.a,
      ex: m.dataset.ex || '', ref: m.dataset.ref || '', t: m.dataset.t || D.topic || D.subject || document.title.split('|')[0].trim(),
      u: location.pathname + '#' + m.id, img: ($('img.qimg', m) || {}).src || ''});
    $$('.mcq', list).forEach(m => m.appendChild(tools(qOf(m))));
    list.addEventListener('click', e => {           // runs after the practice handler has marked the answer
      const b = e.target.closest('.opt'); if (!b) return;
      const m = b.closest('.mcq');
      if (b.classList.contains('wrong') && !m.dataset.logged) { m.dataset.logged = 1; Rev.miss(qOf(m)); }
    });
  }

  /* ---------- level filter (Basic / Intermediate / Advanced, estimated by the bank audit) ---------- */
  if (list && $('.mcq[data-lv]', list)) {
    const bar = document.createElement('div');
    bar.className = 'lvbar'; bar.setAttribute('role', 'group'); bar.setAttribute('aria-label', 'Show questions by level');
    const n = k => $$(k ? `.mcq[data-lv="${k}"]` : '.mcq', list).length;
    bar.innerHTML = '<span>Level:</span>' + [['', 'All'], ['1', 'Basic'], ['2', 'Intermediate'], ['3', 'Advanced']]
      .filter(([k]) => !k || n(k)).map(([k, t]) => `<button type="button" data-lvf="${k}" aria-pressed="${!k}">${t}</button>`).join('') +
      '<small style="flex-basis:100%;opacity:.8">Basic: a well-known fact · Intermediate: a precise detail · Advanced: reasoning, a calculation or judging between statements</small>';
    bar.addEventListener('click', ev => {
      const b = ev.target.closest('[data-lvf]'); if (!b) return;
      $$('[data-lvf]', bar).forEach(x => x.setAttribute('aria-pressed', x === b));
      const k = b.dataset.lvf;
      list.dataset.flv = k; shut();
    });
    const shut = () => $$('.mcq', list).forEach(m => m.classList.toggle('lvoff', !!(list.dataset.flv && m.dataset.lv !== list.dataset.flv) || !!(list.dataset.fty && m.dataset.ty !== list.dataset.fty)));
    list.before(bar);
    /* kind of question: recall, concept, application (MDCAT audit, 29 Dec 2026) */
    if ($('.mcq[data-ty]', list)) {
      const kb = document.createElement('div');
      kb.className = 'lvbar'; kb.setAttribute('role', 'group'); kb.setAttribute('aria-label', 'Show questions by kind');
      kb.innerHTML = '<span>Kind:</span>' + [['', 'All'], ['R', 'Recall'], ['C', 'Concept'], ['A', 'Application']].filter(([k]) => !k || $(`.mcq[data-ty="${k}"]`, list))
        .map(([k, t]) => `<button type="button" data-tyf="${k}" aria-pressed="${!k}">${t}</button>`).join('') +
        '<small style="flex-basis:100%;opacity:.8">Recall: remember a fact · Concept: know why or how · Application: use it in a new case or a sum</small>';
      kb.addEventListener('click', ev => { const b = ev.target.closest('[data-tyf]'); if (!b) return; $$('[data-tyf]', kb).forEach(x => x.setAttribute('aria-pressed', x === b)); list.dataset.fty = b.dataset.tyf; shut(); });
      list.before(kb);
    }
  }

  /* ---------- tests: wrong or skipped answers go to the mistakes bank; tools on every reviewed answer ---------- */
  document.addEventListener('jj:testdone', ev => {
    const {qs, ans, mount} = ev.detail;
    const rows = $$('.rv', mount);
    let n = 0;
    qs.forEach((x, i) => {
      const q = {q: x.q, o: x.o, a: x.a, ex: x.ex || '', ref: x.ref || '', t: x.t || '', u: x.tu || '', img: x.img || ''};
      if (ans[i] >= 0 && ans[i] !== x.a) { Rev.miss(q); n++; }
      if (rows[i]) rows[i].appendChild(tools(q));
    });
    if (n) {
      const p = document.createElement('p');
      p.className = 'note revnote';
      p.innerHTML = `📌 Your ${n} wrong answer${n > 1 ? 's have' : ' has'} been added to <a href="${ROOT}revision.html">My revision</a>. They come back tomorrow, then after 3, 7 and 14 days, until you have them right.`;
      const h = [...$$('h3', mount)].find(x => /Review answers/.test(x.textContent));
      h ? h.before(p) : mount.appendChild(p);
    }
  });

  /* ---------- reminder: questions due today (shown once a day, not on the revision page) ---------- */
  function reminder() {
    if ($('#revmount')) return;
    const n = Rev.due().length, t = today();
    if (!n || LS.get('jj_rev_hide', '') === t) return;
    const main = $('main'); if (!main) return;
    const bar = document.createElement('div');
    bar.className = 'revbar';
    bar.innerHTML = `<div class="wrap"><span>📌 <b>${n}</b> question${n > 1 ? 's' : ''} from your past mistakes ${n > 1 ? 'are' : 'is'} due for revision today.</span>
      <a class="btn red" href="${ROOT}revision.html#due">Revise now</a><button type="button" aria-label="Hide until tomorrow">✕</button></div>`;
    $('button', bar).addEventListener('click', () => { LS.set('jj_rev_hide', t); bar.remove(); });
    main.prepend(bar);
  }

  /* ---------- the revision page ---------- */
  const mount = $('#revmount');
  if (mount) {
    const daily = () => LS.get('jj_daily', {streak: 0, best: 0, last: '', done: {}});
    function home() {
      const due = Rev.due(), all = Object.keys(Rev.all()).length, sv = Object.values(Saved.all()), d = daily(), t = today();
      const doneToday = d.done[t];
      const live = d.last === t || d.last === plus(t, -1) ? d.streak : 0;
      mount.innerHTML = `
        <div class="revgrid">
          <section class="revcard daily" id="daily"><p class="label">Daily challenge · ${new Date().toLocaleDateString(undefined, {weekday: 'long', day: 'numeric', month: 'long'})}</p>
            <h2>Today's 10 PMS GK questions</h2>
            <p>The same ten questions for every Justujuu student today. A new set every day at midnight.</p>
            <p class="streak">🔥 Streak: <b>${live}</b> day${live === 1 ? '' : 's'} · Best: <b>${d.best || 0}</b></p>
            ${doneToday ? `<p class="done">Done today: <b>${doneToday}/10</b>. Come back tomorrow to keep your streak.</p><div class="btns"><button class="btn ghost" data-go="daily">Try today's set again</button></div>`
                        : `<div class="btns"><button class="btn red" data-go="daily">Start today's challenge</button></div>`}
          </section>
          <section class="revcard" id="due"><p class="label">Mistakes to revise</p>
            <h2>${due.length ? `${due.length} due today` : 'Nothing due today'}</h2>
            <p>Every question you get wrong in practice or a test is kept here. It comes back after 1, 3, 7 and 14 days; get it right four times and it is learnt.</p>
            <p class="streak">In your mistakes bank: <b>${all}</b></p>
            <div class="btns">${due.length ? `<button class="btn red" data-go="due">Revise now</button>` : ''}${all ? `<button class="btn ghost" data-go="allrev">Revise all my mistakes</button>` : ''}</div>
          </section>
          <section class="revcard" id="saved"><p class="label">Saved questions</p>
            <h2>${sv.length ? `${sv.length} saved` : 'No saved questions yet'}</h2>
            <p>Tap <b>☆ Save</b> under any question to keep it here.</p>
            <div class="btns">${sv.length ? `<button class="btn red" data-go="saved">Test me on saved questions</button><button class="btn ghost" data-go="list">See the list</button>` : `<a class="btn ghost" href="${ROOT}mcqs.html">Go to MCQs</a>`}</div>
          </section>
        </div>
        <p class="note">Your revision is kept in this browser on this device. Clearing the browser's data removes it.</p>`;
      if (location.hash === '#daily' || location.hash === '#due' || location.hash === '#saved') { const el = $(location.hash, mount); el && el.classList.add('flash'); }
    }
    function savedList() {
      const sv = Object.entries(Saved.all()).sort((a, b) => b[1].ts - a[1].ts);
      mount.innerHTML = `<div class="btns"><button class="btn ghost" data-go="home">‹ Back</button></div><h2>Saved questions</h2>` +
        sv.map(([k, x]) => `<div class="rv"><div class="qn"><span dir="auto">${esc(x.q)}</span></div>${x.img ? `<img class="qimg" src="${esc(x.img)}" alt="Diagram for this question" loading="lazy">` : ''}${x.upd ? `<p class="note">${esc(x.upd)}</p>` : ''}<div dir="auto"><span class="k">${L[x.a]}) ${esc(x.o[x.a])}</span></div>
          ${x.ex ? `<div class="note">Explanation: ${esc(x.ex)}</div>` : ''}<p class="src">${x.u ? `<a href="${esc(x.u)}">${esc(x.t || 'Open topic')}</a> · ` : ''}<button type="button" class="linkbtn" data-del="${k}">Remove</button></p></div>`).join('');
    }
    function quiz(items, kind) {
      let i = 0, right = 0;
      const show = () => {
        if (i >= items.length) return end();
        const x = items[i];
        mount.innerHTML = `<div class="panel revq"><p class="label">${kind === 'daily' ? 'Daily challenge' : kind === 'saved' ? 'Saved questions' : 'Revision'} · question ${i + 1} of ${items.length}</p>
          <div class="qn"><span dir="auto">${esc(x.q)}</span></div>${x.img ? `<img class="qimg" src="${esc(x.img)}" alt="Diagram for this question">` : ''}
          ${x.upd ? `<p class="note">${esc(x.upd)}</p>` : ''}
          <div class="opts">${x.o.map((o, j) => `<button type="button" class="opt" data-i="${j}"><span class="bub">${L[j]}</span><span dir="auto">${esc(o)}</span></button>`).join('')}</div>
          <div class="after" hidden></div></div>`;
        const box = $('.revq', mount);
        box.addEventListener('click', ev => {
          const b = ev.target.closest('.opt'); if (!b || box.classList.contains('done')) return;
          box.classList.add('done');
          const g = +b.dataset.i, ok = g === x.a;
          $$('.opt', box)[x.a].classList.add('right'); if (!ok) b.classList.add('wrong');
          if (ok) right++;
          try { if (typeof gtag === 'function') gtag('event', 'mcq_attempt', {mode: kind === 'daily' ? 'daily_challenge' : 'revision', correct: ok ? 1 : 0, value: 1}); } catch (e) {}
          if (kind === 'rev') Rev.result(x.k, ok); else if (!ok) Rev.miss(x);
          const af = $('.after', box); af.hidden = false;
          af.innerHTML = `<p class="${ok ? 'c' : 'w'}"><b>${ok ? 'Right.' : 'Not quite.'}</b> Answer: ${L[x.a]}) ${esc(x.o[x.a])}</p>${x.ex ? `<p class="note">Explanation: ${esc(x.ex)}</p>` : ''}${x.ref ? `<p class="note">Reference: ${esc(x.ref)}</p>` : ''}
            ${x.u ? `<p class="src">Topic: <a href="${esc(x.u.startsWith('/') ? x.u : ROOT + x.u)}">${esc(x.t || 'study the topic')}</a></p>` : ''}
            <div class="btns"><button type="button" class="btn red" data-next>${i + 1 < items.length ? 'Next question' : 'See my score'}</button></div>`;
          af.appendChild(tools(x));
          $('[data-next]', af).addEventListener('click', () => { i++; show(); });
        });
      };
      const end = () => {
        let extra = '';
        if (kind === 'daily') {
          const d = daily(), t = today();
          if (!d.done[t]) {
            d.streak = d.last === plus(t, -1) ? d.streak + 1 : (d.last === t ? d.streak : 1);
            d.last = t; d.best = Math.max(d.best || 0, d.streak);
          }
          d.done[t] = Math.max(d.done[t] || 0, right);
          LS.set('jj_daily', d);
          const msg = `I scored ${right}/10 in today's Justujuu PMS GK daily challenge. Can you beat it? ${location.origin}${location.pathname}`;
          extra = `<p class="streak">🔥 Streak: <b>${d.streak}</b> day${d.streak === 1 ? '' : 's'} · Best: <b>${d.best}</b></p>
            <div class="btns"><a class="btn wa" href="https://wa.me/?text=${encodeURIComponent(msg)}" target="_blank" rel="noopener">Challenge a friend on WhatsApp</a></div>`;
        }
        const wrong = items.length - right;
        mount.innerHTML = `<div class="panel"><p class="label">Your score</p><h2>${right} out of ${items.length}</h2>${extra}
          <p>${kind === 'rev' ? 'Right answers move to a later revision day; wrong ones come back tomorrow.' : wrong ? `Your ${wrong} wrong answer${wrong > 1 ? 's are' : ' is'} now in your mistakes bank for revision.` : 'All right. Well done.'}</p>
          <div class="btns"><button class="btn" data-go="home">Back to My revision</button></div></div>`;
        window.scrollTo({top: 0});
      };
      show();
    }
    async function startDaily() {
      const t = today();
      mount.innerHTML = '<p class="note">Loading today\'s questions…</p>';
      try {
        const r = await fetch(ROOT + 'data/daily/' + t.slice(0, 7) + '.json');
        const m = await r.json(), set = m[t];
        if (!set) throw new Error('none');
        quiz(set.map(x => ({q: x[0], o: x[1], a: x[2], ex: x[3], ref: x[4], t: x[5], u: x[6]})), 'daily');
      } catch (e) { mount.innerHTML = `<p class="note">Today's set could not be loaded. Please check your connection and try again.</p><button class="btn" data-go="home">Back</button>`; }
    }
    const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
    mount.addEventListener('click', ev => {
      const del = ev.target.closest('[data-del]');
      if (del) { const o = Saved.all(); delete o[del.dataset.del]; LS.set('jj_saved', o); return savedList(); }
      const b = ev.target.closest('[data-go]'); if (!b) return;
      const g = b.dataset.go;
      if (g === 'home') home();
      else if (g === 'daily') startDaily();
      else if (g === 'list') savedList();
      else if (g === 'saved') quiz(shuffle(Object.values(Saved.all())).slice(0, 20), 'saved');
      else {
        const src = g === 'due' ? Rev.due() : Object.entries(Rev.all());
        quiz(shuffle(src.map(([k, x]) => Object.assign({k}, x))).slice(0, 20), 'rev');
      }
      window.scrollTo({top: mount.getBoundingClientRect().top + scrollY - 90});
    });
    home();
    refresh().then(n => { if (n && $('.revgrid', mount)) home(); });
  }

  /* Saved and mistake copies are refreshed from the current question bank once a day (review of 25 Dec 2026), so a
     question corrected after it was saved shows its corrected options, answer and explanation, with a note. */
  async function refresh() {
    if (LS.get('jj_refreshed', '') === today()) return 0;
    const lists = {jj_rev: Rev.all(), jj_saved: Saved.all()}, slugs = new Set();
    const sub = x => ((x.u || '').match(/mcqs\/([a-z0-9-]+)\//) || [])[1];
    Object.values(lists).forEach(o => Object.values(o).forEach(x => { const s = sub(x); s && slugs.add(s); }));
    if (!slugs.size) { LS.set('jj_refreshed', today()); return 0; }
    const bank = {};
    for (const s of [...slugs].slice(0, 12)) {
      try { const d = await (await fetch(ROOT + 'data/' + s + '.json')).json(); const m = bank[s] = new Map(); d.topics.forEach(t => t.qs.forEach(r => m.set(r[0], r))); } catch (e) { return 0; }
    }
    let changed = 0;
    Object.entries(lists).forEach(([name, o]) => {
      const n = {};
      Object.entries(o).forEach(([k, x]) => {
        const m = bank[sub(x)], r = m && m.get(x.q);
        if (m && !r) { if (!x.upd) { x.upd = 'This question has been reworded or removed since you saved it; see the topic page for the current version.'; changed++; } n[k] = x; return; }
        if (r) {
          const same = JSON.stringify(r[1]) === JSON.stringify(x.o) && r[2] === x.a || r[1][r[2]] === x.o[x.a] && r[1].length === x.o.length && r[1].every(v => x.o.includes(v));
          if (!same) { x.o = r[1]; x.a = r[2]; x.upd = 'This question was corrected after you saved it: the options and answer shown are the current ones.'; changed++; }
          if (r[4] !== undefined && (r[4] || '') !== (x.ex || '')) { x.ex = r[4] || ''; x.ref = r[5] || ''; changed++; }
          if (r[3] && !x.img) x.img = ROOT + 'assets/img/maths/' + r[3];
        }
        n[keyOf(x)] = x;
      });
      LS.set(name, n);
    });
    LS.set('jj_refreshed', today()); badge();
    return changed;
  }

  badge();
  reminder();

  /* ---------- "Report an error" under every study note (owner's directions, 23 Dec 2026, item 9) ---------- */
  $$('article.notes').forEach(art => {
    const d = document.createElement('div'); d.className = 'qtools ntools';
    d.innerHTML = '<button type="button" class="qt-rep">⚑ Report an error in these notes</button>';
    const h1 = $('h1'), q = {q: 'Study notes: ' + (h1 ? h1.textContent.trim() : document.title.split('|')[0].trim()), o: [], a: -1, t: ''};
    d.addEventListener('click', ev => { if (ev.target.closest('.qt-rep')) { ev.preventDefault(); report(d, q, 'notes'); } });
    art.appendChild(d);
  });
})();
