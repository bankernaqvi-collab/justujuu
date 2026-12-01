/* Justujuu — CSS English module: interactive exercises, self-marking, saved progress and the weak-areas report. */
{
const {Store, LS, SS, esc, goLogin, ROOT, $, $$, fmtDate, previewNote, friendly} = window.JJ;
const SSJ = {get(k) { try { return JSON.parse(SS.get(k) || 'null'); } catch (e) { return null; } }, set(k, v) { SS.set(k, v == null ? '' : JSON.stringify(v)); }};
const DATA = (() => { try { return JSON.parse($('#engdata').textContent); } catch (e) { return null; } })();
const AREAS = ['Essay', 'Precis', 'Comprehension', 'Grammar', 'Vocabulary', 'Correction', 'Translation'];
const AREA_HOME = {Essay: 'essay-exercises', Precis: 'precis-writing', Comprehension: 'reading-comprehension', Grammar: 'tenses', Vocabulary: 'vocabulary-grouping', Correction: 'sentence-correction', Translation: 'translation'};
const MOCK_HELP = {Q1: 'precis-writing', Q2: 'reading-comprehension', Q3: 'tenses', Q4: 'sentence-correction', Q5: 'vocabulary-grouping', Q6: 'pairs-of-words', Q7: 'translation'};
const PLAN = [['Tenses and articles', 'Read about the Essay paper and topic analysis'], ['Prepositions and conjunctions', 'Outline making: make 5 outlines'],
  ['Punctuation and sentence correction', 'Introductions and thesis statements: write 5 introductions'], ['Phrasal verbs and pairs of words (first half)', 'First full essay, timed (3 hours)'],
  ['Pairs of words (second half) and grouping of words', 'Body paragraphs, evidence, counter-arguments'], ['Precis method: 3 precis a week from now on', 'Second full essay; get it checked'],
  ['Reading comprehension: 3 passages a week', 'Style, transitions, common mistakes'], ['Translation and idioms', 'Third and fourth essays'],
  ['Mixed revision of all exercises', 'Fifth essay; current-affairs topics'], ['Two full mock papers (3 hours each)', 'Two full mock essays']];
const PREFILL = /^(T2|A2|PR2|CJ2|PU1|PU2|SC\d|E4|T5|PU3)$/;
const chURL = slug => ROOT + 'english/' + slug + '.html';
const pct = (s, m) => m ? Math.round(s / m * 100) : 0;
const plain = h => { const d = document.createElement('div'); d.innerHTML = h; return d.textContent.replace(/\s+/g, ' ').trim(); };
const words = t => (t.trim().match(/\S+/g) || []).length;
const norm = (s, strict) => {
  s = String(s || '').replace(/[‘’`´]/g, "'").replace(/[“”]/g, '"').replace(/\.\.\.|…/g, ' ').replace(/\s+/g, ' ').trim();
  if (strict) return s.replace(/\s+([,.;:!?])/g, '$1');
  return s.toLowerCase().replace(/[.,;:!?"]/g, '').replace(/\s+/g, ' ').trim();
};

/* ---------- saved progress ---------- */
let P = null;
const blank = () => ({v: 1, start: 0, read: {}, ex: {}, done: {}, essays: [], precis: [], mocks: [], errs: []});
async function getP() {
  if (!Store.user) return null;
  if (!P) { P = Object.assign(blank(), (await Store.engLoad()) || {}); }
  return P;
}
async function putP() { await Store.engSave(P); }
const waitAuth = () => new Promise(r => Store.onAuth(r));
function exStat(id) {
  const a = (P && P.ex[id]) || [];
  if (!a.length) return {st: 'Not started', best: null, last: null, n: 0};
  const ps = a.map(x => pct(x.s, x.m)), best = Math.max(...ps), last2 = ps.slice(-2);
  return {st: a.length >= 2 && last2.every(p => p >= 80) ? 'Mastered' : best >= 60 ? 'Developing' : 'Learning', best, last: ps[ps.length - 1], n: a.length};
}
const stTag = st => `<span class="tag ${st === 'Mastered' ? 'good' : st === 'Learning' ? 'bad' : ''}">${esc(st)}</span>`;

/* Every save goes through here. Without an account, the work is parked and saved right after logging in. */
async function record(rec) {
  if (!Store.user) { SSJ.set('jj_eng_pending', rec); goLogin(); return false; }
  await getP();
  const now = Date.now();
  if (rec.ex) { const a = P.ex[rec.ex] = P.ex[rec.ex] || []; a.push({s: rec.s, m: rec.m, ts: now}); if (a.length > 20) a.splice(0, a.length - 20); }
  if (rec.done) P.done[rec.done] = now;
  if (rec.read) { if (rec.unread) delete P.read[rec.read]; else P.read[rec.read] = now; }
  if (rec.errs) { rec.errs.forEach(x => P.errs.unshift(Object.assign({ts: now, fixed: false}, x))); P.errs = P.errs.slice(0, 300); }
  if (rec.precis) P.precis.push(Object.assign({ts: now}, rec.precis));
  if (rec.essay) P.essays.push(Object.assign({ts: now}, rec.essay));
  if (rec.mock) P.mocks.push(Object.assign({ts: now}, rec.mock));
  if (!P.start) P.start = now;
  try { await putP(); } catch (e) { alert('Could not save: ' + friendly(e)); return false; }
  refreshBar();
  return true;
}
Store.onAuth(async u => {
  const pend = SSJ.get('jj_eng_pending');
  if (u && pend) { SSJ.set('jj_eng_pending', null); if (await record(pend)) toast('Your work has been saved to your progress.'); }
});
function toast(msg) {
  const t = document.createElement('div'); t.className = 'eng-toast'; t.textContent = msg; document.body.appendChild(t);
  setTimeout(() => t.remove(), 3500);
}
const saveRow = (label = 'Save to my progress') => `<div class="btns eng-save"><button type="button" class="btn red" data-act="save">${label}</button>${Store.user ? '' : '<span class="note">You will be asked to log in or sign up (free). Your work is kept.</span>'}</div>`;

/* ---------- exercise widgets ---------- */
function head(x, el) {
  const s = exStat(x.id);
  return `<div class="ex-head"><h3>Exercise ${esc(x.id)}: ${esc(x.title)}</h3><span class="ex-st">${Store.user && x.kind !== 'practice' ? (s.n ? stTag(s.st) + ` <span class="note">best ${s.best}%</span>` : stTag('Not started')) : ''}</span></div>`;
}
const draftKey = id => 'jj_engdraft_' + id;

function ItemsEx(el, x) {
  const n = x.items.length;
  const blankRe = /_{3,}|\\_(?:\\_)+/g;
  const row = (h, i) => {
    let body = h, ctl = '';
    if (x.mode === 'fill') {
      if (blankRe.test(h)) { blankRe.lastIndex = 0; body = h.replace(blankRe, () => `<input class="blank" type="text" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="Answer for ${i + 1}">`); }
      else ctl = `<input class="blank wide" type="text" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="${esc(x.hint || 'Your answer')}" aria-label="Answer for ${i + 1}">`;
    } else if (x.mode === 'pick') {
      const groups = x.iopts[i];
      const sel = g => `<select class="pick" aria-label="Choose for ${i + 1}"><option value="">choose</option>${g.map(o => `<option>${esc(o)}</option>`).join('')}</select>`;
      let k = 0;
      if (groups.length === 1 && blankRe.test(h)) { blankRe.lastIndex = 0; body = h.replace(/\s*\(([^()<>]*?\s\/\s[^()<>]*?)\)/, '').replace(blankRe, () => sel(groups[0])); }
      else body = h.replace(/\(([^()<>]*?\s\/\s[^()<>]*?)\)/g, () => sel(groups[k++] || []));
    } else if (x.mode === 'letter') {
      body = h.replace(/\s*\(a\)[\s\S]*$/, '');
      ctl = `<div class="lopts" role="group">${x.iopts[i].map((o, j) => `<button type="button" class="lopt" data-l="${'abcd'[j]}"><b>${'abcd'[j]}</b> ${esc(o)}</button>`).join('')}</div>`;
    } else {
      const pre = PREFILL.test(x.id) ? esc(plain(h)) : '';
      ctl = `<textarea rows="2" dir="auto" aria-label="Your answer for ${i + 1}" placeholder="${/^TR/.test(x.id) ? 'Write the English translation' : 'Write your answer'}">${pre}</textarea>`;
    }
    return `<li class="it" data-i="${i}"><div class="q" dir="auto">${body}</div>${ctl}<div class="mk" hidden></div></li>`;
  };
  const draw = () => {
    el.innerHTML = head(x, el) + x.ins + x.passage + `<ol class="items">${x.items.map(row).join('')}</ol>${x.after || ''}
      <div class="btns"><button type="button" class="btn" data-act="check">Check my answers</button></div><div class="ex-out"></div>`;
    $$('.lopts', el).forEach(g => g.addEventListener('click', e => { const b = e.target.closest('.lopt'); if (!b || el.dataset.checked) return; $$('.lopt', g).forEach(o => o.classList.toggle('on', o === b)); }));
    $('[data-act=check]', el).onclick = check;
  };
  const answerOf = li => {
    if (x.mode === 'letter') { const b = $('.lopt.on', li); return b ? b.dataset.l : ''; }
    if (x.mode === 'write') return $('textarea', li).value;
    return $$('input,select', li).map(c => c.value.trim()).join(' ');
  };
  const marks = [];
  // words printed between two blanks (e.g. "___ it ___") may appear in the key but not in the student's inputs
  const between = x.items.map(h => { if (x.mode !== 'fill') return null; const t = plain(h).split(/_{3,}/); return t.length > 2 ? t.slice(1, -1).join(' ').toLowerCase().match(/[a-z']+/g) : null; });
  const dropWords = (v, ws) => { const rest = ws.slice(); return norm(v).split(' ').filter(w => { const k = rest.indexOf(w); if (k >= 0) { rest.splice(k, 1); return false; } return true; }).join(' '); };
  function check() {
    el.dataset.checked = 1;
    $$('.it', el).forEach((li, i) => {
      const a = answerOf(li), acc = (x.accept && x.accept[i]) || [], model = x.answers[i] || '';
      const strict = !!x.strict && x.mode === 'write';
      let m = null;
      if (!a.trim()) m = 0;
      else if (x.mode === 'letter') m = a === model ? 1 : 0;
      else if (acc.some(v => norm(v, strict) === norm(a, strict) || (between[i] && norm(dropWords(v, between[i])) === norm(a)))) m = 1;
      else if ((x.mode === 'fill' || x.mode === 'pick') && !x.selfmark) m = 0;
      marks[i] = m;
      const shown = x.mode === 'letter' ? `(${model}) ${esc(x.iopts[i]['abcd'.indexOf(model)] || '')}` : model ? model : '<i>No model answer for this one: check it against the notes above.</i>';
      const mk = $('.mk', li); mk.hidden = false;
      mk.innerHTML = `<div class="model" dir="auto"><span>Answer:</span> ${shown}</div><div class="judge"><span class="auto"></span><button type="button" data-m="1">✓ Right</button><button type="button" data-m="0">✗ Wrong</button></div>`;
      paint(li, i);
      mk.addEventListener('click', ev => { const b = ev.target.closest('[data-m]'); if (!b) return; marks[i] = +b.dataset.m; paint(li, i); score(); });
      $$('input,select,textarea,.lopt', li).forEach(c => c.disabled = true);
    });
    $('[data-act=check]', el).parentElement.remove();
    score();
  }
  function paint(li, i) {
    const m = marks[i], au = $('.auto', li);
    li.classList.toggle('right', m === 1); li.classList.toggle('wrong', m === 0); li.classList.toggle('ask', m === null);
    au.textContent = m === null ? 'Compare with the answer and mark yourself:' : m ? 'Right' : 'Wrong';
    $$('[data-m]', li).forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.m === m)));
  }
  function score() {
    const got = marks.filter(m => m === 1).length, left = marks.filter(m => m === null).length;
    const out = $('.ex-out', el);
    out.innerHTML = `<div class="ex-score"><b>${got} / ${n}</b> <span class="note">${left ? `${left} still to mark` : pct(got, n) + '%'}</span></div>
      ${left ? '' : saveRow()}<div class="btns"><button type="button" class="btn ghost" data-act="again">Try again</button></div>`;
    $('[data-act=again]', out).onclick = () => { delete el.dataset.checked; marks.length = 0; draw(); };
    const sv = $('[data-act=save]', out);
    if (sv) sv.onclick = async () => {
      const errs = [];
      $$('.it', el).forEach((li, i) => { if (marks[i] === 0) errs.push({ex: x.id, area: x.area, q: plain(x.items[i]).slice(0, 220), a: answerOf(li).slice(0, 220), c: x.mode === 'letter' ? x.iopts[i]['abcd'.indexOf(x.answers[i])] || x.answers[i] : plain(x.answers[i] || '').slice(0, 220)}); });
      sv.disabled = true;
      if (await record({ex: x.id, s: got, m: n, errs})) done(el, x, got, n);
      else sv.disabled = false;
    };
  }
  draw();
}

function done(el, x, s, m) {
  const st = exStat(x.id), p = pct(s, m);
  const tip = st.st === 'Mastered' ? 'Mastered: revise it once a fortnight.' : p >= 80 ? 'Well done. Do it once more in a few days; two scores of 80% or more count as mastered.' : p >= 60 ? 'Getting there. Look at your mistakes, then redo it after a few days.' : 'Re-read the rules above, then redo this exercise after 3 days.';
  $('.ex-out', el).insertAdjacentHTML('afterbegin', `<p class="notice">Saved: ${s}/${m} (${p}%). ${stTag(st.st)} ${esc(tip)} <a href="${ROOT}english/my-progress.html">My progress</a></p>`);
  const sv = $('.eng-save', el); if (sv) sv.remove();
  const hs = $('.ex-st', el); if (hs) hs.innerHTML = stTag(st.st) + ` <span class="note">best ${st.best}%</span>`;
}

function GroupEx(el, x) {
  let pairs = [], pick = null;
  const draw = () => {
    const used = new Set(pairs.flat());
    el.innerHTML = head(x, el) + `<p>Tap two words that are ${x.sim ? 'similar' : 'opposite'} in meaning to pair them. Tap a pair to undo it.</p>
      <div class="gwords">${x.words.filter(w => !used.has(w)).map(w => `<button type="button" class="gw${w === pick ? ' on' : ''}" data-w="${esc(w)}">${esc(w)}</button>`).join('')}</div>
      <div class="gpairs">${pairs.map((p, i) => `<button type="button" class="gp" data-p="${i}">${esc(p[0])} ${x.sim ? '=' : '×'} ${esc(p[1])}</button>`).join('')}</div>
      <div class="btns"><button type="button" class="btn" data-act="check" ${pairs.length ? '' : 'disabled'}>Check my pairs</button></div><div class="ex-out"></div>`;
    $$('.gw', el).forEach(b => b.onclick = () => { const w = b.dataset.w; if (!pick) pick = w; else if (pick === w) pick = null; else { pairs.push([pick, w]); pick = null; } draw(); });
    $$('.gp', el).forEach(b => b.onclick = () => { pairs.splice(+b.dataset.p, 1); draw(); });
    $('[data-act=check]', el).onclick = check;
  };
  const key = new Set(x.pairs.map(p => p.slice().sort().join('|')));
  function check() {
    const ok = pairs.map(p => key.has(p.slice().sort().join('|'))), got = ok.filter(Boolean).length, n = x.pairs.length;
    $$('.gw', el).forEach(b => b.disabled = true);
    $$('.gp', el).forEach((b, i) => { b.disabled = true; b.classList.add(ok[i] ? 'right' : 'wrong'); });
    $('[data-act=check]', el).parentElement.remove();
    const out = $('.ex-out', el);
    out.innerHTML = `<div class="ex-score"><b>${got} / ${n}</b> <span class="note">${pct(got, n)}%</span></div><div class="model"><span>Correct pairs:</span> ${x.pairs.map(p => esc(p.join(x.sim ? ' = ' : ' × '))).join('; ')}</div>${saveRow()}<div class="btns"><button type="button" class="btn ghost" data-act="again">Try again</button></div>`;
    $('[data-act=again]', out).onclick = () => { pairs = []; pick = null; draw(); };
    $('[data-act=save]', out).onclick = async ev => {
      ev.target.disabled = true;
      const errs = x.pairs.filter(p => !pairs.some(q => q.slice().sort().join('|') === p.slice().sort().join('|'))).map(p => ({ex: x.id, area: x.area, q: (x.sim ? 'Similar: ' : 'Opposite: ') + p[0], a: (pairs.find(q => q.includes(p[0])) || []).filter(w => w !== p[0])[0] || '(not paired)', c: p[1]}));
      if (await record({ex: x.id, s: got, m: n, errs})) done(el, x, got, n); else ev.target.disabled = false;
    };
  }
  draw();
}

function OrderEx(el, x) {
  const draw = () => {
    el.innerHTML = head(x, el) + x.ins + `<ul class="items plainlist">${x.items.map(i => `<li>${i}</li>`).join('')}</ul>
      <div class="order">${x.labels.map((l, i) => `<label>${i + 1}. ${esc(l)} <select data-i="${i}"><option value="">choose</option>${'abcd'.split('').map(c => `<option value="${c}">(${c})</option>`).join('')}</select></label>`).join('')}</div>
      <div class="btns"><button type="button" class="btn" data-act="check">Check</button></div><div class="ex-out"></div>`;
    $('[data-act=check]', el).onclick = () => {
      const sel = $$('.order select', el), got = sel.filter((s, i) => s.value === x.answers[i]).length;
      sel.forEach((s, i) => { s.disabled = true; s.parentElement.classList.add(s.value === x.answers[i] ? 'right' : 'wrong'); });
      $('[data-act=check]', el).parentElement.remove();
      const out = $('.ex-out', el);
      out.innerHTML = `<div class="ex-score"><b>${got} / 4</b></div><div class="model"><span>Answer:</span> ${x.model}</div>${saveRow()}<div class="btns"><button type="button" class="btn ghost" data-act="again">Try again</button></div>`;
      $('[data-act=again]', out).onclick = draw;
      $('[data-act=save]', out).onclick = async ev => { ev.target.disabled = true; if (await record({ex: x.id, s: got, m: 4})) done(el, x, got, 4); else ev.target.disabled = false; };
    };
  };
  draw();
}

const scorePick = (name, max) => `<div class="spick" data-name="${name}" role="group">${Array.from({length: max + 1}, (_, i) => `<button type="button" data-v="${i}">${i}</button>`).join('')}</div>`;
const bindPicks = el => $$('.spick', el).forEach(g => g.addEventListener('click', e => { const b = e.target.closest('[data-v]'); if (!b) return; $$('button', g).forEach(o => o.setAttribute('aria-pressed', String(o === b))); g.dataset.v = b.dataset.v; g.dispatchEvent(new Event('change', {bubbles: true})); }));
const pickVal = (el, name) => { const g = $(`.spick[data-name="${name}"]`, el); return g && g.dataset.v !== undefined ? +g.dataset.v : null; };

function WrittenEx(el, x) {
  const pre = PREFILL.test(x.id) ? plain(x.passage) : '';
  const draw = () => {
    const d = LS.get(draftKey(x.id), null);
    el.innerHTML = head(x, el) + x.ins + x.passage + (x.items.length ? `<ol>${x.items.map(i => `<li>${i}</li>`).join('')}</ol>` : '') + (x.after || '') +
      `<label class="lbl">Your answer</label><textarea class="big" rows="8" dir="auto">${esc(d != null ? d : pre)}</textarea>
      <div class="btns"><button type="button" class="btn" data-act="show">Show the model answer</button></div><div class="ex-out"></div>`;
    const ta = $('textarea', el); ta.addEventListener('input', () => LS.set(draftKey(x.id), ta.value));
    $('[data-act=show]', el).onclick = () => {
      $('[data-act=show]', el).parentElement.remove();
      const out = $('.ex-out', el);
      out.innerHTML = `<div class="model block"><span>Model answer</span>${x.model}</div><p><b>How many did you get right?</b> (out of ${x.max})</p>${scorePick('s', x.max)}<div class="eng-savewrap"></div>`;
      bindPicks(out);
      out.addEventListener('change', () => {
        const s = pickVal(out, 's'), w = $('.eng-savewrap', out); if (s === null || w.innerHTML) return;
        w.innerHTML = saveRow();
        $('[data-act=save]', w).onclick = async ev => { ev.target.disabled = true; if (await record({ex: x.id, s: pickVal(out, 's'), m: x.max})) { LS.set(draftKey(x.id), null); done(el, x, pickVal(out, 's'), x.max); } else ev.target.disabled = false; };
      });
    };
  };
  draw();
}

function PrecisEx(el, x) {
  const lo = Math.round(x.target * 0.9), hi = Math.round(x.target * 1.1);
  const draw = () => {
    const d = LS.get(draftKey(x.id), {t: '', p: ''});
    el.innerHTML = head(x, el) + x.ins + x.passage + `<p class="note">Write the precis in your own words in about one-third of the passage: about ${x.target} words (${lo} to ${hi} is ideal). Time yourself: 35 minutes.</p>
      <label class="lbl">Title</label><input type="text" class="ttl" value="${esc(d.t)}" placeholder="Your title">
      <label class="lbl">Precis</label><textarea class="big" rows="8">${esc(d.p)}</textarea><p class="wc note"></p>
      <div class="btns"><button type="button" class="btn" data-act="show">Show the model precis</button></div><div class="ex-out"></div>`;
    const ta = $('textarea', el), tt = $('.ttl', el), wc = $('.wc', el);
    const upd = () => { const n = words(ta.value); wc.innerHTML = `<b>${n}</b> words · target about ${x.target}` + (n ? (n < lo ? ' · <span class="bad">too short</span>' : n > hi ? ' · <span class="bad">too long</span>' : ' · <span class="good">good length</span>') : ''); LS.set(draftKey(x.id), {t: tt.value, p: ta.value}); };
    ta.addEventListener('input', upd); tt.addEventListener('input', upd); upd();
    $('[data-act=show]', el).onclick = () => {
      const n = words(ta.value);
      $('[data-act=show]', el).parentElement.remove();
      const out = $('.ex-out', el);
      out.innerHTML = `<div class="model block"><span>Model answer</span>${x.model}</div>
        <h4>Mark your precis</h4><p class="note">Be honest: compare the main idea, the length, your own wording and the title with the model.</p>
        <p><b>Precis</b> (out of 15)</p>${scorePick('p', 15)}<p><b>Title</b> (out of 5)</p>${scorePick('t', 5)}
        <label class="chk"><input type="checkbox" class="idea"> I caught the central idea</label><label class="chk"><input type="checkbox" class="copied"> I copied whole phrases from the passage</label>
        <p class="note">Your precis: ${n} words (target about ${x.target}).</p><div class="eng-savewrap"></div>`;
      bindPicks(out);
      out.addEventListener('change', () => {
        const p = pickVal(out, 'p'), t = pickVal(out, 't'), w = $('.eng-savewrap', out); if (p === null || t === null || w.innerHTML) return;
        w.innerHTML = saveRow();
        $('[data-act=save]', w).onclick = async ev => {
          ev.target.disabled = true;
          const p = pickVal(out, 'p'), t = pickVal(out, 't');
          const ok = await record({ex: x.id, s: p + t, m: 20, precis: {id: x.id, target: x.target, words: n, p, t, idea: $('.idea', out).checked, copied: $('.copied', out).checked}});
          if (ok) { LS.set(draftKey(x.id), null); done(el, x, p + t, 20); } else ev.target.disabled = false;
        };
      });
    };
  };
  draw();
}

function CompEx(el, x) {
  const draw = () => {
    const d = LS.get(draftKey(x.id), []);
    el.innerHTML = head(x, el) + x.ins + x.passage + `<p class="note">Answer in your own words. Each question carries 4 marks.</p><ol class="items">${x.items.map((q, i) => `<li class="it" data-i="${i}"><div class="q">${q}</div><textarea rows="3">${esc(d[i] || '')}</textarea><div class="mk" hidden></div></li>`).join('')}</ol>
      <div class="btns"><button type="button" class="btn" data-act="show">Show the model answers</button></div><div class="ex-out"></div>`;
    $$('textarea', el).forEach(t => t.addEventListener('input', () => LS.set(draftKey(x.id), $$('textarea', el).map(z => z.value))));
    $('[data-act=show]', el).onclick = () => {
      $('[data-act=show]', el).parentElement.remove();
      $$('.it', el).forEach((li, i) => { const mk = $('.mk', li); mk.hidden = false; mk.innerHTML = `<div class="model"><span>Model answer:</span> ${x.answers[i] || ''}</div><p class="note">Your mark (out of 4):</p>${scorePick('q' + i, 4)}`; });
      bindPicks(el);
      const out = $('.ex-out', el);
      el.addEventListener('change', () => {
        const v = x.items.map((_, i) => pickVal(el, 'q' + i)); if (v.some(z => z === null)) return;
        const s = v.reduce((a, b) => a + b, 0);
        out.innerHTML = `<div class="ex-score"><b>${s} / ${x.max}</b> <span class="note">${pct(s, x.max)}%</span></div>${saveRow()}`;
        $('[data-act=save]', out).onclick = async ev => {
          ev.target.disabled = true;
          const errs = v.map((z, i) => z <= 2 ? {ex: x.id, area: x.area, q: plain(x.items[i]).slice(0, 220), a: ($$('textarea', el)[i].value || '').slice(0, 220), c: plain(x.answers[i] || '').slice(0, 220)} : null).filter(Boolean);
          if (await record({ex: x.id, s, m: x.max, errs})) { LS.set(draftKey(x.id), null); done(el, x, s, x.max); } else ev.target.disabled = false;
        };
      });
    };
  };
  draw();
}

function PracticeEx(el, x) {
  const isDone = () => P && P.done[x.id];
  const draw = () => {
    el.innerHTML = head(x, el) + x.ins + x.passage + (x.items.length ? `<ol>${x.items.map(i => `<li>${i}</li>`).join('')}</ol>` : '') + (x.after || '') +
      (x.model ? `<details class="model block"><summary>Show the sample answers</summary>${x.model}</details>` : '') +
      (x.id === 'E6' || x.id === 'E15' ? `<p class="note">Wrote a full essay? Mark it with the rubric and log it on the <a href="${chURL('mock-essays')}#essay-log">mock essays page</a>.</p>` : '') +
      `<div class="btns">${isDone() ? `<span class="tag good">Done on ${fmtDate(P.done[x.id])}</span>` : `<button type="button" class="btn" data-act="done">Mark as done</button>`}</div>`;
    const b = $('[data-act=done]', el);
    if (b) b.onclick = async () => { b.disabled = true; if (await record({done: x.id})) draw(); else b.disabled = false; };
  };
  draw();
}

const KINDS = {items: ItemsEx, group: GroupEx, order: OrderEx, written: WrittenEx, precis: PrecisEx, comp: CompEx, practice: PracticeEx};

/* ---------- chapter page ---------- */
function refreshBar() {
  const bar = $('#engbar'); if (!bar || !DATA) return;
  if (!Store.user) { bar.innerHTML = '<p class="notice" style="margin:16px 0 0">Log in or sign up free to save your exercise scores and see your weak areas. <a href="#" id="englogin">Log in</a></p>'; const a = $('#englogin'); if (a) a.onclick = e => { e.preventDefault(); goLogin(); }; return; }
  if (!P) return;
  const ids = Object.keys(DATA.exercises).filter(k => DATA.exercises[k].kind !== 'practice');
  const tried = ids.filter(k => (P.ex[k] || []).length).length, mast = ids.filter(k => exStat(k).st === 'Mastered').length;
  bar.innerHTML = `<p class="eng-bar">${P.read[DATA.chapter] ? '<span class="tag good">Chapter studied</span>' : '<span class="tag">Not marked as studied</span>'}${ids.length ? ` <span class="note">Exercises tried: ${tried} of ${ids.length} · mastered: ${mast}</span>` : ''}</p>`;
}
function chapterButton() {
  const m = $('#engchap'); if (!m || !DATA) return;
  const slug = m.dataset.ch, on = P && P.read[slug];
  m.innerHTML = `<div class="eng-chap">${on ? `<p><span class="tag good">Studied on ${fmtDate(P.read[slug])}</span></p><button type="button" class="btn ghost" data-act="unread">Mark as not studied</button>` : `<p><b>Finished reading this chapter?</b></p><button type="button" class="btn red" data-act="read">Mark this chapter as studied</button>`}</div>`;
  const b = $('button', m);
  b.onclick = async () => { b.disabled = true; if (await record({read: slug, unread: !!on})) chapterButton(); else b.disabled = false; };
}

function MockPaper(mount) {
  const {mock, qs, answer} = DATA;
  const draw = () => {
    mount.innerHTML = `<section class="eng-mock"><h2>Mark your paper</h2><p>Sit the paper above in 3 hours on paper or in a notebook, without looking at anything. Then open the answer key and give yourself marks for each question.</p>
      <details class="model block"><summary>Open the answer key</summary>${answer}</details>
      <div class="mockq">${qs.map(([id, lab, mx]) => `<label>${id}. ${esc(lab)} <span class="note">/ ${mx}</span><input type="number" min="0" max="${mx}" step="1" inputmode="numeric" data-q="${id}" data-max="${mx}"></label>`).join('')}</div>
      <p class="ex-score">Total: <b class="mtot">0</b> / 100</p>${saveRow()}<div class="mock-out"></div></section>`;
    const ins = $$('input', mount), tot = () => ins.reduce((s, i) => s + Math.min(+i.dataset.max, Math.max(0, +i.value || 0)), 0);
    ins.forEach(i => i.addEventListener('input', () => { $('.mtot', mount).textContent = tot(); }));
    $('[data-act=save]', mount).onclick = async ev => {
      if (ins.some(i => i.value === '')) { alert('Enter a mark for every question (0 if you left it).'); return; }
      ev.target.disabled = true;
      const scores = ins.map(i => Math.min(+i.dataset.max, Math.max(0, +i.value || 0))), total = tot();
      if (await record({mock: {id: mock, scores, total}})) {
        const weak = qs.map(([id, lab, mx], k) => ({id, lab, p: pct(scores[k], mx)})).sort((a, b) => a.p - b.p).slice(0, 2);
        $('.mock-out', mount).innerHTML = `<p class="notice">Saved: ${total}/100, ${total >= 40 ? 'above' : 'below'} the pass mark of 40. Weakest: ${weak.map(w => `<a href="${chURL(MOCK_HELP[w.id])}">${esc(w.lab)} (${w.p}%)</a>`).join(' and ')}. <a href="${ROOT}english/my-progress.html">My progress</a></p>`;
        $('.eng-save', mount).remove();
      } else ev.target.disabled = false;
    };
  };
  draw();
}

function EssayLog(mount) {
  const {sets, rubric} = DATA;
  let t0 = 0, tick = null;
  const d = LS.get('jj_engdraft_essay', {topic: '', text: ''});
  mount.innerHTML = `<section class="eng-mock" id="essay-log"><h2>Write and mark an essay</h2>
    <p>Pick a topic from a set above (or type your own), write for 3 hours, then mark the essay with the rubric. Ideally ask a teacher to mark at least two essays.</p>
    <label class="lbl">Topic</label><select class="etopic"><option value="">Choose a topic</option>${sets.map(s => `<optgroup label="${esc(s.name)}">${s.topics.map(t => `<option>${esc(t)}</option>`).join('')}</optgroup>`).join('')}<option value="__own">My own topic…</option></select>
    <input type="text" class="eown" placeholder="Type your topic" hidden value="">
    <details class="model block"><summary>Write here (optional)</summary><p class="note">You can write the essay here; it is kept in this browser only. In the real exam you write by hand, so practise on paper too.</p>
    <div class="btns"><button type="button" class="btn ghost" data-act="timer">Start 3-hour timer</button><span class="etime note"></span></div>
    <textarea class="big" rows="16">${esc(d.text)}</textarea><p class="wc note"></p></details>
    <h3>Mark with the rubric</h3><div class="mockq">${rubric.map(([c, mx], k) => `<label>${esc(c)} <span class="note">/ ${mx}</span><input type="number" min="0" max="${mx}" inputmode="numeric" data-k="${k}" data-max="${mx}"></label>`).join('')}
    <label>Language errors on one page <input type="number" min="0" max="99" inputmode="numeric" class="eerr"></label><label>Minutes taken <input type="number" min="0" max="400" inputmode="numeric" class="emin"></label></div>
    <p class="ex-score">Total: <b class="etot">0</b> / 100</p>${saveRow('Save this essay to my progress')}<div class="essay-out"></div></section>`;
  const sel = $('.etopic', mount), own = $('.eown', mount), ta = $('textarea', mount), wc = $('.wc', mount);
  sel.onchange = () => { own.hidden = sel.value !== '__own'; };
  const upd = () => { wc.textContent = words(ta.value) + ' words (CSS essays usually run 2,500 to 3,500 words)'; LS.set('jj_engdraft_essay', {text: ta.value}); };
  ta.addEventListener('input', upd); upd();
  $('[data-act=timer]', mount).onclick = ev => {
    if (tick) { clearInterval(tick); tick = null; ev.target.textContent = 'Start 3-hour timer'; $('.etime', mount).textContent = ''; return; }
    t0 = Date.now(); ev.target.textContent = 'Stop timer';
    tick = setInterval(() => { const left = 3 * 3600 - (Date.now() - t0) / 1000; const m = Math.max(0, Math.floor(left / 60)); $('.etime', mount).textContent = left > 0 ? `${Math.floor(m / 60)}h ${m % 60}m left` : 'Time is up'; $('.emin', mount).value = Math.round((Date.now() - t0) / 60000); }, 1000);
  };
  const ins = $$('[data-k]', mount), tot = () => ins.reduce((s, i) => s + Math.min(+i.dataset.max, Math.max(0, +i.value || 0)), 0);
  ins.forEach(i => i.addEventListener('input', () => { $('.etot', mount).textContent = tot(); }));
  $('[data-act=save]', mount).onclick = async ev => {
    const topic = sel.value === '__own' ? own.value.trim() : sel.value;
    if (!topic) { alert('Choose or type the essay topic first.'); return; }
    if (ins.some(i => i.value === '')) { alert('Give a mark for every rubric line.'); return; }
    ev.target.disabled = true;
    const scores = ins.map(i => Math.min(+i.dataset.max, Math.max(0, +i.value || 0)));
    const essay = {topic, scores, total: tot(), errs: +$('.eerr', mount).value || null, mins: +$('.emin', mount).value || null, words: words(ta.value) || null};
    if (await record({essay})) {
      const weak = rubric.map(([c, mx], k) => ({c, p: pct(scores[k], mx)})).sort((a, b) => a.p - b.p)[0];
      $('.essay-out', mount).innerHTML = `<p class="notice">Saved: ${essay.total}/100. Your weakest part was <b>${esc(weak.c)}</b> (${weak.p}%). Rewrite your weakest paragraph using the PEEL method. <a href="${ROOT}english/my-progress.html">My progress</a></p>`;
      $('.eng-save', mount).remove();
    } else ev.target.disabled = false;
  };
}

if (DATA) {
  // render the static exercise blocks as interactive widgets
  const boot = () => {
    $$('.ex[data-ex]').forEach(el => { const x = DATA.exercises[el.dataset.ex]; if (x && KINDS[x.kind]) { el.classList.add('live', 'k-' + x.kind); KINDS[x.kind](el, x); } });
    if ($('#engmock')) MockPaper($('#engmock'));
    if ($('#engessay')) EssayLog($('#engessay'));
    chapterButton(); refreshBar();
  };
  waitAuth().then(async u => { if (u) { try { await getP(); } catch (e) { console.warn(e); } } boot(); });
}

/* ---------- progress report (shared by the hub summary and the full report) ---------- */
let IDX = null;
const loadIdx = () => IDX || (IDX = fetch(ROOT + 'data/english-index.json').then(r => r.json()));
function analyse(ix) {
  const exs = Object.values(ix.exercises), scored = exs.filter(x => x.kind !== 'practice');
  const st = Object.fromEntries(scored.map(x => [x.id, exStat(x.id)]));
  const areas = AREAS.map(a => {
    const list = scored.filter(x => x.area === a), tried = list.filter(x => st[x.id].n);
    const avg = tried.length ? Math.round(tried.reduce((s, x) => s + st[x.id].best, 0) / tried.length) : null;
    return {a, total: list.length, tried: tried.length, mast: list.filter(x => st[x.id].st === 'Mastered').length, avg};
  });
  const chap = Object.fromEntries(ix.chapters.map(c => [c.slug, c]));
  const weak = [];
  const learn = scored.filter(x => st[x.id].st === 'Learning').sort((a, b) => st[a.id].best - st[b.id].best);
  learn.slice(0, 6).forEach(x => weak.push({lvl: 3, html: `<b>${esc(x.id)} ${esc(x.title)}</b>: best ${st[x.id].best}%. Re-read <a href="${chURL(x.chapter)}">${esc(chap[x.chapter].title)}</a> and redo it after 3 days.`}));
  areas.filter(r => r.tried >= 2 && r.avg < 60).forEach(r => weak.push({lvl: 3, html: `<b>${r.a}</b> needs work overall: your average best score across ${r.tried} exercises is ${r.avg}%.`}));
  if (P.essays.length) {
    const avgs = ix.rubric.map(([c, mx], k) => ({c, mx, p: pct(P.essays.reduce((s, e) => s + e.scores[k], 0) / P.essays.length, mx)})).sort((a, b) => a.p - b.p);
    if (avgs[0].p < 70) weak.push({lvl: 2, html: `<b>Essay: ${esc(avgs[0].c)}</b> is your weakest rubric line (average ${avgs[0].p}%). Study <a href="${chURL(ix.rubric_help[avgs[0].c])}">this chapter</a> and focus on it in your next essay.`});
    const last = P.essays[P.essays.length - 1];
    if (last.total < 40) weak.push({lvl: 3, html: `Your latest essay scored <b>${last.total}/100</b>, below the pass mark of 40.`});
  } else weak.push({lvl: 1, html: `You have not logged an essay yet. Write one and mark it on the <a href="${chURL('mock-essays')}#essay-log">mock essays page</a>.`});
  if (P.precis.length) {
    const diff = Math.round(P.precis.reduce((s, x) => s + (x.words - x.target), 0) / P.precis.length);
    if (Math.abs(diff) >= 8) weak.push({lvl: 2, html: `<b>Precis length:</b> yours run about ${Math.abs(diff)} words too ${diff > 0 ? 'long' : 'short'} on average. Aim for one-third of the passage.`});
    const tAvg = P.precis.reduce((s, x) => s + x.t, 0) / P.precis.length;
    if (tAvg < 3) weak.push({lvl: 2, html: `<b>Precis titles</b> average ${tAvg.toFixed(1)}/5. A title should state the central idea, not an example. See <a href="${chURL('precis-writing')}">Choosing the title</a>.`});
    const miss = P.precis.filter(x => !x.idea).length, cop = P.precis.filter(x => x.copied).length;
    if (miss) weak.push({lvl: 2, html: `You missed the central idea in <b>${miss}</b> of ${P.precis.length} precis. Read the passage twice and write its idea in one line before you start.`});
    if (cop) weak.push({lvl: 1, html: `You copied phrases from the passage in <b>${cop}</b> precis. Examiners want your own words.`});
  }
  if (P.mocks.length) {
    const qs = ix.mocks[0].qs, avg = qs.map(([id, lab, mx], k) => ({id, lab, p: pct(P.mocks.reduce((s, m) => s + m.scores[k], 0) / P.mocks.length, mx)})).sort((a, b) => a.p - b.p);
    if (avg[0].p < 60) weak.push({lvl: 2, html: `In your mock papers, <b>${esc(avg[0].lab)}</b> is the weakest question (average ${avg[0].p}%). <a href="${chURL(MOCK_HELP[avg[0].id])}">Practise it</a>.`});
  }
  const open = P.errs.filter(e => !e.fixed), byArea = {};
  open.forEach(e => { byArea[e.area] = (byArea[e.area] || 0) + 1; });
  const top = Object.entries(byArea).sort((a, b) => b[1] - a[1])[0];
  if (top && top[1] >= 5) weak.push({lvl: 2, html: `You have <b>${top[1]} open mistakes in ${esc(top[0])}</b>. Go through <a href="#mistakes">your mistake list</a> and mark the ones you have fixed.`});
  areas.filter(r => !r.tried).forEach(r => weak.push({lvl: 1, html: `You have not tried any <b>${r.a}</b> exercises yet. <a href="${chURL(AREA_HOME[r.a])}">Start here</a>.`}));
  const close = scored.filter(x => st[x.id].st === 'Developing' && st[x.id].best >= 80);
  if (close.length) weak.push({lvl: 0, html: `Close to mastery: ${close.slice(0, 8).map(x => `<a href="${chURL(x.chapter)}#ex-${x.id}">${esc(x.id)}</a>`).join(', ')}. Redo each once more, a few days later.`});
  weak.sort((a, b) => b.lvl - a.lvl);
  return {scored, st, areas, weak, chap, open};
}
const week = () => P.start ? Math.min(10, Math.floor((Date.now() - P.start) / 6048e5) + 1) : 1;
const planBox = () => { const w = week(), p = PLAN[w - 1]; return `<div class="eng-plan"><p class="label">Week ${w} of your 10-week plan</p><p><b>Precis and Composition:</b> ${esc(p[0])}<br><b>Essay:</b> ${esc(p[1])}</p><p class="note">Daily habit: read one quality editorial, note 10 new words with a sentence each, and write one paragraph by hand.</p></div>`; };
const lvlTag = l => l >= 3 ? '<span class="tag bad">Fix first</span>' : l === 2 ? '<span class="tag bad">Weak spot</span>' : l === 1 ? '<span class="tag">To do</span>' : '<span class="tag good">Nearly there</span>';

// Hub: start button, summary, chapter statuses
const startBtn = $('#engstart');
if (startBtn) startBtn.onclick = async () => {
  if (!Store.user) { SSJ.set('jj_eng_go', 1); goLogin(); return; }
  await getP(); if (!P.start) await record({});
  location.href = chURL('start-here');
};
const sum = $('#engsum');
if (sum) waitAuth().then(async u => {
  if (u && SSJ.get('jj_eng_go')) { SSJ.set('jj_eng_go', null); await getP(); if (!P.start) await record({}); location.href = chURL('start-here'); return; }
  if (!u) { sum.innerHTML = `<div class="eng-cta"><h2>Register free and start</h2><p>Make a free account so the site can save your scores, keep a list of your mistakes and point out your weak areas.</p><div class="btns"><a class="btn red" href="${ROOT}login.html" id="engreg">Sign up or log in</a></div></div>`; $('#engreg').onclick = e => { e.preventDefault(); goLogin(); }; return; }
  let ix; try { await getP(); ix = await loadIdx(); } catch (e) { sum.innerHTML = '<p class="notice">Could not load your progress: ' + esc(friendly(e)) + '</p>'; return; }
  const r = analyse(ix);
  $$('.st[data-ch]').forEach(s => {
    const c = r.chap[s.dataset.ch]; if (!c) return;
    const sc = c.ex.filter(id => r.st[id]), tried = sc.filter(id => r.st[id].n), m = sc.filter(id => r.st[id].st === 'Mastered').length, l = sc.filter(id => r.st[id].st === 'Learning').length;
    s.innerHTML = (P.read[c.slug] ? '<span class="tag good">Studied</span> ' : '') + (sc.length && m === sc.length ? '<span class="tag good">Mastered</span>' : l ? '<span class="tag bad">Needs work</span>' : tried.length ? `<span class="tag">${tried.length}/${sc.length} tried</span>` : '');
  });
  const tried = r.scored.filter(x => r.st[x.id].n).length, mast = r.scored.filter(x => r.st[x.id].st === 'Mastered').length, studied = Object.keys(P.read).length;
  sum.innerHTML = `${previewNote()}<div class="eng-cta"><h2>Welcome back, ${esc(u.name)}</h2>
    <div class="stats"><div class="stat"><b>${studied}/${ix.chapters.length}</b><span>Chapters studied</span></div><div class="stat"><b>${tried}/${r.scored.length}</b><span>Exercises tried</span></div><div class="stat"><b>${mast}</b><span>Mastered</span></div><div class="stat"><b>${P.essays.length}</b><span>Essays marked</span></div></div>
    ${planBox()}${r.weak.length ? `<h3>Work on these next</h3><ul class="weak">${r.weak.slice(0, 3).map(w => `<li>${lvlTag(w.lvl)} ${w.html}</li>`).join('')}</ul>` : ''}
    <div class="btns"><a class="btn red" href="${ROOT}english/my-progress.html">Full progress report</a></div></div>`;
});

// Full report
const prog = $('#engprog');
if (prog) waitAuth().then(async u => {
  if (!u) { prog.innerHTML = `<p>Log in to see your CSS English progress.</p><div class="btns"><button class="btn red" type="button" id="engli">Log in or sign up</button></div>`; $('#engli').onclick = goLogin; return; }
  let ix; try { await getP(); ix = await loadIdx(); } catch (e) { prog.innerHTML = '<p class="notice">Could not load your progress: ' + esc(friendly(e)) + '</p>'; return; }
  const draw = () => {
    const r = analyse(ix);
    const tried = r.scored.filter(x => r.st[x.id].n).length, mast = r.scored.filter(x => r.st[x.id].st === 'Mastered').length;
    const bestMock = P.mocks.length ? Math.max(...P.mocks.map(m => m.total)) : null, lastEssay = P.essays.length ? P.essays[P.essays.length - 1].total : null;
    const avgAll = tried ? Math.round(r.scored.filter(x => r.st[x.id].n).reduce((s, x) => s + r.st[x.id].best, 0) / tried) : null;
    const exRows = AREAS.map(a => {
      const list = r.scored.filter(x => x.area === a);
      return `<tr class="grp"><td colspan="5">${a}</td></tr>` + list.map(x => { const s = r.st[x.id]; return `<tr><td data-l="Exercise"><a href="${chURL(x.chapter)}#ex-${x.id}">${esc(x.id)} ${esc(x.title)}</a></td><td class="num" data-l="Attempts">${s.n || '–'}</td><td class="num" data-l="Last">${s.n ? s.last + '%' : '–'}</td><td class="num" data-l="Best">${s.n ? s.best + '%' : '–'}</td><td data-l="Status">${stTag(s.st)}</td></tr>`; }).join('');
    }).join('');
    const rub = ix.rubric;
    prog.innerHTML = `${previewNote()}<h2>Assalam-o-Alaikum, ${esc(u.name)}</h2>
      <div class="stats"><div class="stat"><b>${Object.keys(P.read).length}/${ix.chapters.length}</b><span>Chapters studied</span></div><div class="stat"><b>${tried}/${r.scored.length}</b><span>Exercises tried</span></div>
      <div class="stat"><b>${mast}</b><span>Mastered</span></div><div class="stat"><b>${avgAll === null ? '–' : avgAll + '%'}</b><span>Average best score</span></div>
      <div class="stat"><b>${lastEssay === null ? '–' : lastEssay}</b><span>Latest essay /100</span></div><div class="stat"><b>${bestMock === null ? '–' : bestMock}</b><span>Best mock paper /100</span></div></div>
      ${planBox()}
      <h2 style="margin-top:28px">Your weak areas and what to do</h2>
      ${r.weak.length ? `<ul class="weak">${r.weak.slice(0, 8).map(w => `<li>${lvlTag(w.lvl)} ${w.html}</li>`).join('')}</ul>${r.weak.length > 8 ? `<details class="more"><summary>Show ${r.weak.length - 8} more</summary><ul class="weak">${r.weak.slice(8).map(w => `<li>${lvlTag(w.lvl)} ${w.html}</li>`).join('')}</ul></details>` : ''}` : '<p>No weak areas found yet. Keep going!</p>'}
      <h2 style="margin-top:28px">Scores by area</h2>
      <table class="stack an"><thead><tr><th>Area</th><th class="num">Tried</th><th class="num">Mastered</th><th>Average best score</th></tr></thead><tbody>${r.areas.map(x => `<tr><td data-l="Area"><a href="${chURL(AREA_HOME[x.a])}">${x.a}</a></td><td class="num" data-l="Tried">${x.tried}/${x.total}</td><td class="num" data-l="Mastered">${x.mast}</td><td data-l="Average">${x.avg === null ? '<span class="note">Not started</span>' : `<span class="mini"><i style="width:${x.avg}%"></i></span> <b>${x.avg}%</b> ${x.avg >= 80 ? '<span class="tag good">Strong</span>' : x.avg >= 60 ? '<span class="tag">Developing</span>' : '<span class="tag bad">Needs work</span>'}`}</td></tr>`).join('')}</tbody></table>
      <p class="note">Mastered = two attempts in a row at 80% or more. Developing = best score 60 to 79%. Learning = below 60%.</p>
      <h2 style="margin-top:28px" id="mistakes">My mistakes</h2>
      ${r.open.length ? `<p class="note">Wrong answers from your saved exercises. Read the correct version, then tap “Fixed” once you have learnt it.</p><div class="mist">${P.errs.map((e, i) => [e, i]).filter(([e]) => !e.fixed).map(([e, i], k) => (k === 10 ? `<details class="more"><summary>Show ${r.open.length - 10} more mistakes</summary><div class="mist">` : '') + `<div class="mi"><small>${esc(e.ex)} · ${esc(e.area)} · ${fmtDate(e.ts)}</small><div dir="auto">${esc(e.q)}</div><div class="bad" dir="auto">Yours: ${esc(e.a || '(blank)')}</div><div class="good" dir="auto">Correct: ${esc(e.c)}</div><button type="button" class="btn ghost" data-fix="${i}">Fixed</button></div>`).join('')}${r.open.length > 10 ? '</div></details>' : ''}</div>` : '<p class="note">No open mistakes. Wrong answers you save will appear here.</p>'}
      ${P.errs.some(e => e.fixed) ? `<p class="note">${P.errs.filter(e => e.fixed).length} mistakes marked as fixed.</p>` : ''}
      <h2 style="margin-top:28px">Essay log</h2>
      ${P.essays.length ? `<div class="bars">${rub.map(([c, mx], k) => { const p = pct(P.essays.reduce((s, e) => s + e.scores[k], 0) / P.essays.length, mx); return `<div class="bar"><span>${esc(c)}</span><span class="tr"><i style="width:${p}%"></i></span><b>${p}%</b></div>`; }).join('')}</div>
        <table class="stack" style="margin-top:16px"><thead><tr><th>Date</th><th>Topic</th><th class="num">Total</th><th class="num">Errors/page</th><th class="num">Minutes</th></tr></thead><tbody>${P.essays.slice().reverse().map(e => `<tr><td data-l="Date">${fmtDate(e.ts)}</td><td data-l="Topic">${esc(e.topic)}</td><td class="num" data-l="Total">${e.total}</td><td class="num" data-l="Errors">${e.errs ?? '–'}</td><td class="num" data-l="Minutes">${e.mins ?? '–'}</td></tr>`).join('')}</tbody></table>`
        : `<p class="note">No essays yet. <a href="${chURL('mock-essays')}#essay-log">Write and mark one</a>.</p>`}
      <h2 style="margin-top:28px">Precis log</h2>
      ${P.precis.length ? `<table class="stack"><thead><tr><th>Date</th><th>Passage</th><th class="num">Words / target</th><th class="num">Precis /15</th><th class="num">Title /5</th><th>Central idea</th></tr></thead><tbody>${P.precis.slice().reverse().map(x => `<tr><td data-l="Date">${fmtDate(x.ts)}</td><td data-l="Passage">${esc(x.id)}</td><td class="num" data-l="Words">${x.words} / ${x.target}</td><td class="num" data-l="Precis">${x.p}</td><td class="num" data-l="Title">${x.t}</td><td data-l="Idea">${x.idea ? 'Yes' : '<span class="bad">No</span>'}</td></tr>`).join('')}</tbody></table>` : `<p class="note">No precis yet. <a href="${chURL('precis-writing')}">Start with Precis writing</a>.</p>`}
      <h2 style="margin-top:28px">Mock papers</h2>
      ${P.mocks.length ? `<table class="stack"><thead><tr><th>Date</th><th>Paper</th>${ix.mocks[0].qs.map(([id]) => `<th class="num">${id}</th>`).join('')}<th class="num">Total</th></tr></thead><tbody>${P.mocks.slice().reverse().map(m => `<tr><td data-l="Date">${fmtDate(m.ts)}</td><td data-l="Paper">${m.id === 'MOCK1' ? 'Mock Paper 1' : 'Mock Paper 2'}</td>${m.scores.map((s, k) => `<td class="num" data-l="${ix.mocks[0].qs[k][0]}">${s}</td>`).join('')}<td class="num" data-l="Total"><b>${m.total}</b></td></tr>`).join('')}</tbody></table>` : `<p class="note">No mock papers yet. Try <a href="${chURL('mock-paper-1')}">Mock Paper 1</a> in week 10 of your plan.</p>`}
      <details class="more" style="margin-top:28px"><summary><h2 style="display:inline">All exercises</h2></summary>
      <table class="stack an"><thead><tr><th>Exercise</th><th class="num">Attempts</th><th class="num">Last</th><th class="num">Best</th><th>Status</th></tr></thead><tbody>${exRows}</tbody></table></details>
      <div class="btns" style="margin-top:28px"><a class="btn" href="${ROOT}english.html">All chapters</a><a class="btn ghost" href="${ROOT}account.html">My MCQ results</a></div>`;
    $$('[data-fix]', prog).forEach(b => b.onclick = async () => { b.disabled = true; P.errs[+b.dataset.fix].fixed = true; try { await putP(); draw(); } catch (e) { alert(friendly(e)); b.disabled = false; } });
  };
  draw();
});
}
