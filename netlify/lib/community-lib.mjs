// Copy of source/assets/community-lib.js, written on every build. Do not edit.
/* Justujuu Community: code shared by the pages, the moderation desk and the server (netlify/functions/community.mjs).
   Pure functions only: text to HTML, cards, checks before submission, similar discussions, analytics. */
(function (g) {
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const CATS = [['css', 'CSS'], ['pms', 'PMS'], ['jobs', 'Government Jobs and Recruitment'], ['law', 'Judiciary and Law'], ['english', 'English Language'],
  ['gre', 'GRE and International Examinations'], ['mdcat', 'MDCAT and Other Entry Tests'], ['scholarships', 'Scholarships and Career Guidance'],
  ['interviews', 'Interview and Examination Experiences'], ['expert', 'Ask an Expert'], ['general', 'General Academic Discussions']];
const PERMS = {approve: 'Approve, reject and edit submissions', delete: 'Remove published posts', threads: 'Pin, lock, close and merge discussions', review: 'Decide disputed answers',
  official: 'Write Official Justujuu Responses', members: 'Warn, suspend and ban members', roles: 'Give and remove roles (not Administrator)', experts: 'Verify experts', settings: 'Change settings and categories'};
const DEFAULTS = {open: false, cats: CATS.map(([id, name]) => ({id, name, on: true})), catIds: CATS.map(c => c[0]), daily: 5, dailyTrusted: 15, gap: 60, maxBody: 5000,
  perms: {moderator: ['approve', 'threads', 'review'], admin: Object.keys(PERMS).filter(p => p !== 'roles')}, words: [], reviewers: {}, notice: ''};
const settings = s => Object.assign({}, DEFAULTS, s || {});
const catName = (st, id) => ((st.cats || []).find(c => c.id === id) || {}).name || 'General Academic Discussions';
const isUr = s => { const a = (String(s).match(/[\u0600-\u06ff]/g) || []).length; return a > 8 && a > (String(s).match(/[A-Za-z]/g) || []).length; };
const langOf = s => isUr(s) ? 'ur' : 'en';

/* Links: Justujuu's own pages and official or reference sites open; any other address stays plain text. */
const SAFE = /(^|\.)(justujuu\.org|gov\.pk|gop\.pk|gob\.pk|gok\.pk|edu\.pk|nts\.org\.pk|pmdc\.pk|sbp\.org\.pk|ets\.org|un\.org|who\.int|worldbank\.org|imf\.org|unesco\.org|wikipedia\.org|britannica\.com|dawn\.com|app\.com\.pk|radio\.gov\.pk)$/i;
const URLRE = /\bhttps?:\/\/[^\s<>"']+|\b(?:www\.)?[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|org|net|pk|edu|gov|info|io|co|xyz|me|ly|gl|shop|online|site|link|app|int)\b(?:\/[^\s<>"']*)?/gi;
const trimUrl = u => u.replace(/[.,;:!?)\]]+$/, '');
const hostOf = u => { try { return new URL(/^https?:/i.test(u) ? u : 'https://' + u).hostname; } catch (e) { return ''; } };
const links = s => (String(s).match(URLRE) || []).map(trimUrl);
const rich = s => {
  let out = '', pos = 0; const t = String(s || '');
  const plain = x => esc(x).replace(/\*\*([^*\n]+)\*\*/g, '<b>$1</b>').replace(/\n{2,}/g, '</p><p dir="auto">').replace(/\n/g, '<br>');
  for (const m of t.matchAll(URLRE)) {
    const u = trimUrl(m[0]), h = hostOf(u); if (!h) continue;
    out += plain(t.slice(pos, m.index)); pos = m.index + u.length;
    const own = /(^|\.)justujuu\.org$/i.test(h);
    out += SAFE.test(h) ? `<a href="${esc(/^https?:/i.test(u) ? u : 'https://' + u)}"${own ? '' : ' target="_blank" rel="nofollow ugc noopener"'}>${esc(u)}</a>` : `<span class="cf-nolink">${esc(u)}</span>`;
  }
  return '<p dir="auto">' + out + plain(t.slice(pos)) + '</p>';
};
const excerpt = (s, n = 180) => { const t = String(s || '').replace(/\*\*/g, '').replace(/\s+/g, ' ').trim(); return t.length > n ? t.slice(0, n).replace(/\s+\S*$/, '') + '…' : t; };
const rnd = n => { const a = new Uint8Array(n); g.crypto.getRandomValues(a); return [...a].map(x => 'abcdefghijkmnpqrstuvwxyz23456789'[x % 32]).join(''); };
const slug = s => String(s).toLowerCase().normalize('NFKD').replace(/[^a-z0-9\s-]/g, ' ').trim().split(/[\s-]+/).filter(Boolean).join('-').slice(0, 64).replace(/-+[^-]*$/, m => m.length < 14 && String(s).length > 64 ? '' : m).replace(/^-+|-+$/g, '');
const threadId = (title, cat) => ((slug(title).length >= 6 ? slug(title) : (cat || 'general') + '-discussion') + '-' + rnd(6));
const day = t => t ? new Date(t).toLocaleDateString('en-GB', {day: 'numeric', month: 'short', year: 'numeric', timeZone: 'Asia/Karachi'}) : '';

/* ---------- similar discussions ---------- */
const STOP = new Set('a an the is are was were be to of in on for and or with how what which who when where why do does did can could should would i my me we you your it its this that these those from by as at about please tell any best kindly sir help need want ka ki ke ko se mein main kya kaise hai hain ho aur ya kaun kon konsi please bhi'.split(' '));
const words = s => [...new Set(String(s).toLowerCase().replace(/[^\p{L}\p{N}\s]/gu, ' ').split(/\s+/).filter(w => w.length > 1 && !STOP.has(w)).map(w => /^[a-z]+$/.test(w) && w.length > 4 ? w.replace(/(ations?|ing|ies|es|s|ed)$/, '') : w))];
const grams = s => { const t = ' ' + String(s).toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim() + ' ', o = new Set(); for (let i = 0; i < t.length - 2; i++) o.add(t.slice(i, i + 3)); return o; };
const jac = (a, b) => { const B = new Set(b); let n = 0; for (const x of new Set(a)) if (B.has(x)) n++; const u = new Set([...a, ...b]).size; return u ? n / u : 0; };
const score = (a, b) => { const x = words(a), y = words(b); if (!x.length || !y.length) return 0;
  const c = x.filter(w => y.includes(w)).length / Math.min(x.length, y.length);
  return Math.max(jac(x, y), Math.min(x.length, y.length) >= 3 ? c * 0.8 : 0, jac([...grams(a)], [...grams(b)])); };
/* The team's own welcome post of a category has the fixed address welcome-<category>. */
const isWelcome = x => x.id === 'welcome-' + (x.c || x.cat);
const similar = (title, list, min = 0.34, not = '') => list.filter(x => x.id !== not && !isWelcome(x)).map(x => ({x, s: score(title, x.t)})).filter(y => y.s >= min).sort((a, b) => b.s - a.s).slice(0, 5);

/* ---------- checks before submission (the desk runs them again; they only help the moderator, except "block") ---------- */
const dec = s => (g.atob ? decodeURIComponent(escape(g.atob(s))) : s);
let BAD = null;
const bad = () => BAD || (BAD = dec('ZnVja3xzaGl0fGJpdGNofGJhc3RhcmR8YXNzaG9sZXx3aG9yZXxzbHV0fGRpY2toZWFkfGNodXRpeWF8Y2h1dGl5YXxiaG9zZGl8bWFkYXJjaG9kfGJlaGVuY2hvZHxnYW5kdXxoYXJhbWl8aGFyYW16YWRhfGthbWluYXxrYW5qYXJ8cmFuZGl8a3V0dGF8a3V0aXlh').split('|'));
const RX = {
  phone: /(\+?92|0092|0)[\s.-]?3\d{2}[\s.-]?\d{3}[\s.-]?\d{4}/, email: /[\w.+-]+\s?(@|\(at\)|\[at\])\s?[\w-]+\s?(\.|\(dot\))\s?[a-z]{2,}/i, cnic: /\b\d{5}[- ]?\d{7}[- ]?\d\b/,
  social: /\b(whats\s?app (me|group|number)|telegram|join (my|our|this) (group|channel)|dm me|inbox me|follow me)\b/i,
  promo: /\b(our academy|join our|admissions? open|discount|limited seats|enrol+ now|fee only|online classes? available|contact (us|me)|buy now|for sale)\b/i,
  leak: /\b(leaked?|out of exam|paper out|guess paper sure|100% sure paper|solved paper before|cheat(ing)? (material|sheet))\b/i,
  piracy: /\b(free pdf (of|download)|pirated|libgen|z-?library|download (the )?book)\b/i,
  politics: /\b(vote for|murdabad|zindabad|chor (hai|hain)|imported (government|hakumat)|establishment ne)\b/i,
  sect: /\b(kafir|kaafir|wajib[- ]ul[- ]qatl|mushrik|gustakh)\b/i,
  claim: /\b(confirmed (date|news)|100 ?% (sure|confirmed)|guaranteed|breaking news|according to sources|secret list|bribe|sifarish|merit (was )?changed)\b/i,
  ai: /\b(as an ai|language model|in conclusion, it is important to note|delve into|in today's fast-paced|let me know if you (need|would like))\b/i};
function check(title, body, o = {}) {
  const t = (title + '\n' + body + '\n' + (o.src || '')), low = t.toLowerCase(), block = [], flags = [];
  if (RX.phone.test(t)) block.push('Please remove the phone number. Discussions are public.');
  if (RX.email.test(t)) block.push('Please remove the email address. Discussions are public.');
  if (RX.cnic.test(t)) block.push('Please remove the CNIC number. Discussions are public.');
  const L = links(t).map(hostOf).filter(h => h && !SAFE.test(h));
  if (L.length) flags.push('Outside link: ' + [...new Set(L)].slice(0, 3).join(', '));
  const bw = [...bad(), ...(o.words || [])].filter(w => w && new RegExp('(^|[^\\p{L}])' + w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '($|[^\\p{L}])', 'iu').test(low));
  if (bw.length) flags.push('Offensive or listed word');
  if (RX.social.test(t)) flags.push('Asks to contact or join elsewhere');
  if (RX.promo.test(t)) flags.push('Looks like an advertisement');
  if (RX.leak.test(t)) flags.push('May be about leaked papers or cheating');
  if (RX.piracy.test(t)) flags.push('May share copyrighted books');
  if (RX.politics.test(t)) flags.push('May be political campaigning');
  if (RX.sect.test(t)) flags.push('May be sectarian');
  if (RX.claim.test(t)) flags.push('Unverified claim: check it');
  const ws = low.split(/\s+/).filter(Boolean);
  if (/(.)\1{7,}/u.test(t) || (ws.length > 12 && new Set(ws).size / ws.length < 0.35)) flags.push('Repeated text');
  const letters = t.replace(/[^A-Za-z]/g, ''); if (letters.length > 40 && letters.replace(/[^A-Z]/g, '').length / letters.length > 0.7) flags.push('Mostly capital letters');
  if (RX.ai.test(t) || (body.length > 1400 && (body.match(/^\s*(#{1,4} |[-*•] |\d+\. )/gm) || []).length > 9)) flags.push('May be written by AI');
  if (o.kind === 'thread' && ws.length < 9) flags.push('Very short');
  if (o.list && title) { const s = similar(title, o.list, 0.72, o.id)[0]; if (s) flags.push('Close to: ' + s.x.t.slice(0, 80)); }
  if (o.mine && o.mine.some(m => m && score(m, title + ' ' + body) > 0.85)) flags.push('Same text sent before');
  if (o.fast) flags.push('Sent unusually fast');
  return {block, flags: flags.slice(0, 12)};
}

/* ---------- lists ---------- */
const DAY = 864e5;
const trend = (x, now) => (2 * (x.n || 0) + (x.nc || 0) + 2 * (x.u || 0) + 1) / Math.pow(Math.max(0, now - (x.la || x.at)) / DAY + 2, 1.4);
const FILTERS = [['latest', 'Latest'], ['trending', 'Trending'], ['unanswered', 'Unanswered'], ['helpful', 'Most helpful'], ['expert', 'Expert answers'], ['following', 'Following'], ['mine', 'My discussions']];
function arrange(list, f, now = Date.now(), o = {}) {
  let a = list.slice(); const byLast = (x, y) => (y.la || y.at) - (x.la || x.at);
  if (f === 'trending') a.sort((x, y) => trend(y, now) - trend(x, now));
  else if (f === 'unanswered') a = a.filter(x => !x.n && !x.lk && !isWelcome(x)).sort((x, y) => y.at - x.at);
  else if (f === 'helpful') a = a.filter(x => x.u > 0 || x.ac).sort((x, y) => (y.u + (y.ac ? 2 : 0)) - (x.u + (x.ac ? 2 : 0)) || byLast(x, y));
  else if (f === 'expert') a = a.filter(x => x.ex || x.of).sort(byLast);
  else if (f === 'following') a = a.filter(x => (o.follow || []).includes(x.id) || (o.follow || []).includes('cat:' + x.c)).sort(byLast);
  else if (f === 'mine') a = a.filter(x => (o.mine || []).includes(x.id)).sort(byLast);
  else { const top = x => x.pin ? 2 : o.cat && isWelcome(x) ? 1 : 0; a.sort((x, y) => top(y) - top(x) || byLast(x, y)); }
  return a;
}
const find = (list, q) => { const w = words(q); if (!w.length) return []; return list.map(x => { const T = ' ' + words(x.t).join(' ') + ' ', B = ' ' + words([x.x, x.tp, x.pt, x.by].join(' ')).join(' ') + ' ';
  let s = 0, all = true; for (const k of w) { const a = T.includes(' ' + k), b = B.includes(' ' + k); if (!a && !b) all = false; s += a ? 3 : b ? 1 : 0; } return {x, s: s + (all ? 5 : 0)}; }).filter(y => y.s > 2 || (w.length === 1 && y.s)).sort((a, b) => b.s - a.s).map(y => y.x); };
const LABEL = {official: ['Official Justujuu Response', 'of'], expert: ['Expert answer', 'ex'], trusted: ['Trusted contributor', 'tr']};
const TYPE = {question: 'Question', discussion: 'Discussion', experience: 'Experience', challenge: 'Disputed answer'};
const VERDICT = {open: 'Under review', corrected: 'Answer corrected', stands: 'Answer stands'};
const plural = (n, w) => w === 'reply' ? `${n} repl${n === 1 ? 'y' : 'ies'}` : `${n} ${w}${n === 1 ? '' : w.endsWith('y') ? '' : 's'}`;
const card = (x, st) => `<article class="cf-card"><h3 dir="auto"${isUr(x.t) ? ' lang="ur"' : ''}>${x.pin ? '<span class="cf-pin">Pinned</span> ' : ''}<a href="/community/${esc(x.id)}">${esc(x.t)}</a></h3>
<p class="cf-x" dir="auto"${isUr(x.x) ? ' lang="ur"' : ''}>${esc(x.x || '')}</p>
<p class="cf-meta"><a href="/community/c/${esc(x.c)}">${esc(catName(st, x.c))}</a> · ${esc(x.by)} · ${day(x.la || x.at)}${x.ty === 'challenge' ? ` · <b class="cf-v">${VERDICT[x.v] || 'Disputed answer'}</b>` : x.ty === 'experience' ? ' · Experience' : ''}</p>
<p class="cf-nums"><span class="${x.n ? 'has' : ''}">${x.n ? plural(x.n, isWelcome(x) ? 'reply' : 'answer') : isWelcome(x) ? 'Be the first to reply' : 'No answer yet'}</span>${x.ac ? '<span class="ok">✓ Accepted</span>' : ''}${x.of ? '<span class="of">Official response</span>' : x.ex ? '<span class="ex">Expert answer</span>' : ''}${x.u ? `<span>${x.u} found this useful</span>` : ''}</p></article>`;

/* ---------- a discussion ---------- */
const tag = r => r.label && LABEL[r.label] ? `<span class="cf-lab ${LABEL[r.label][1]}">${LABEL[r.label][0]}${r.label === 'expert' && r.xt ? ': ' + esc(r.xt) : ''}</span>` : '';
const fixes = r => (r.fixes || []).length ? `<p class="cf-fix">${r.fixes.map(f => `Corrected ${day(f.at)}: ${esc(f.why)}`).join('<br>')}</p>` : r.edited ? `<p class="cf-fix">Edited ${day(r.edited)}</p>` : '';
const acts = (id, k, up, extra = '') => `<div class="cf-acts" data-t="${esc(id)}" data-k="${k}"><button type="button" data-a="vote" aria-pressed="false" aria-label="Useful">▲ Useful <b>${up || 0}</b></button>${extra}<button type="button" data-a="report">Report</button></div>`;
const reply = (r, kids, shut) => `<div class="cf-c" id="${esc(r.id)}"><p class="cf-meta"><b>${esc(r.by)}</b> ${tag(r)} · ${day(r.at)}</p><div class="cf-b"${isUr(r.body) ? ' lang="ur"' : ''}>${rich(r.body)}</div>${fixes(r)}${acts(r.id, 'r', r.up, shut ? '' : '<button type="button" data-a="comment">Reply</button>')}${kids}</div>`;
function threadHtml(t, rs, st) {
  if (!okPage(t.page)) t = {...t, page: ''};
  const shut = t.locked || t.closed, kids = {}; rs.filter(r => r.kind === 'comment').forEach(r => (kids[r.parent] = kids[r.parent] || []).push(r));
  const tree = (id, d = 0) => { const k = (kids[id] || []).sort((a, b) => a.at - b.at); return k.length ? `<div class="cf-kids${d > 2 ? ' flat' : ''}">${k.map(r => reply(r, tree(r.id, d + 1), shut)).join('')}</div>` : ''; };
  const A = rs.filter(r => r.kind === 'answer').sort((a, b) => (b.id === t.accepted) - (a.id === t.accepted) || (b.label === 'official') - (a.label === 'official') || (b.label === 'expert') - (a.label === 'expert') || b.up - a.up || a.at - b.at);
  const ur = isUr(t.title);
  return `<section class="band pagehead cf-head"><div class="wrap cf-w"><p class="crumb"><a href="/index.html">Home</a> › <a href="/community">Community</a> › <a href="/community/c/${esc(t.cat)}">${esc(catName(st, t.cat))}</a></p>
<h1 dir="auto"${ur ? ' lang="ur"' : ''}>${esc(t.title)}</h1><p class="cf-meta">${TYPE[t.type] || 'Discussion'} by <b>${esc(t.by)}</b> ${t.label === 'official' ? '<span class="cf-lab of">Justujuu team</span>' : tag(t)} · ${day(t.at)} · ${plural(A.length, isWelcome(t) ? 'reply' : 'answer')}</p></div></section>
<section class="band"><div class="wrap cf-w" id="cfthread" data-id="${esc(t.id)}" data-shut="${shut ? 1 : 0}" data-cat="${esc(t.cat)}" data-accepted="${esc(t.accepted || '')}">
${t.type === 'challenge' ? `<div class="cf-verdict ${esc(t.verdict || 'open')}"><b>${VERDICT[t.verdict] || VERDICT.open}</b><p>${t.vnote ? esc(t.vnote) : 'A student disputes this answer. The Justujuu team is checking it against a source.'}</p></div>` : ''}
${t.ctx ? `<div class="cf-ref"><b>About this MCQ${t.qid ? ' (ID ' + esc(t.qid) + ')' : ''}</b><p dir="auto">${esc(t.ctx)}</p>${t.page ? `<a href="${esc(t.page)}">Open the page: ${esc(t.ptitle || t.topic || 'Justujuu')}</a>` : ''}</div>`
    : t.page ? `<div class="cf-ref"><b>About:</b> <a href="${esc(t.page)}">${esc(t.ptitle || t.topic || 'a Justujuu page')}</a></div>` : ''}
<article class="cf-post"><div class="cf-b"${isUr(t.body) ? ' lang="ur"' : ''}>${rich(t.body)}</div>${t.src ? `<p class="cf-src"><b>Source given:</b> ${rich(t.src).replace(/<\/?p[^>]*>/g, '')}</p>` : ''}${fixes(t)}
${acts(t.id, 't', t.up, `${shut ? '' : '<button type="button" data-a="comment">Comment</button>'}<button type="button" data-a="save" aria-pressed="false">Save</button><button type="button" data-a="follow" aria-pressed="false">Follow</button><button type="button" data-a="share">Share</button>`)}${tree(t.id)}</article>
<h2>${isWelcome(t) ? (A.length ? plural(A.length, 'reply') : 'Be the first to reply') : A.length ? plural(A.length, 'answer') : 'No answer yet'}</h2>
${A.map(r => `<article class="cf-ans${r.id === t.accepted ? ' acc' : ''}">${r.id === t.accepted ? '<p class="cf-acc">✓ Accepted by the person who asked</p>' : ''}${reply(r, tree(r.id), shut)}</article>`).join('')}
<p class="note">Answers without a label are students’ own opinions, checked for good conduct but not for accuracy. <a href="/community-rules">What the labels mean</a></p>
${shut ? `<p class="notice">This discussion is ${t.closed ? 'closed' : 'locked'}. You can still read it.</p>` : '<div id="cfreply"></div>'}
</div></section>`;
}
/* Structured data. A question with at least one answer is a QAPage; everything else is a DiscussionForumPosting. */
function jsonld(t, rs, url) {
  const iso = x => new Date(x || Date.now()).toISOString(), P = n => ({'@type': 'Person', name: n || 'Member'});
  const who = r => r.label === 'official' ? {'@type': 'Organization', name: 'Justujuu', url: 'https://justujuu.org'} : P(r.by);
  const A = rs.filter(r => r.kind === 'answer'), an = r => ({'@type': 'Answer', text: r.body, dateCreated: iso(r.at), upvoteCount: r.up || 0, url: url + '#' + r.id, author: who(r)});
  const like = n => ({'@type': 'InteractionCounter', interactionType: 'https://schema.org/LikeAction', userInteractionCount: n || 0});
  if ((t.type === 'question' || t.type === 'challenge') && A.length) {
    const q = {'@type': 'Question', name: t.title, text: t.body, answerCount: A.length, upvoteCount: t.up || 0, dateCreated: iso(t.at), author: who(t)}, acc = A.find(r => r.id === t.accepted) || A.find(r => r.label === 'official');
    if (acc) q.acceptedAnswer = an(acc);
    const sug = A.filter(r => r !== acc); if (sug.length) q.suggestedAnswer = sug.map(an);
    return {'@context': 'https://schema.org', '@type': 'QAPage', mainEntity: q};
  }
  return {'@context': 'https://schema.org', '@type': 'DiscussionForumPosting', headline: t.title, text: t.body, url, datePublished: iso(t.at), author: who(t), interactionStatistic: like(t.up),
    comment: rs.map(r => ({'@type': 'Comment', text: r.body, datePublished: iso(r.at), author: who(r), url: url + '#' + r.id}))};
}
/* Only useful pages go to Google: an answered question, or a post with real substance. */
const worth = t => !t.into && !t.hide && ((t.n || 0) > 0 || (t.len || (t.body || '').length) >= 400);
const okPage = p => /^\/[\w-][\w\/.-]*$/.test(p || '');   // a page of this site, nothing else
const pageKey = p => ((p || '/').split(/[?#]/)[0].replace(/\.html$/, '').replace(/\/index$/, '/') || '/').slice(0, 200);
/* One line of the index (cfindex/main) for a published discussion. */
const row = t => ({id: t.id, t: t.title, c: t.cat, ty: t.type, by: t.by, x: excerpt(t.body), at: t.at, la: t.la || t.at, n: t.n || 0, nc: t.nc || 0, u: t.up || 0, len: (t.body || '').length,
  ...(t.accepted ? {ac: 1} : {}), ...(t.pinned ? {pin: 1} : {}), ...(t.locked || t.closed ? {lk: 1} : {}), ...(t.hasEx ? {ex: 1} : {}), ...(t.hasOf ? {of: 1} : {}), ...(t.hide ? {hide: 1} : {}),
  ...(t.page ? {p: pageKey(t.page), pt: t.ptitle} : {}), ...(t.topic ? {tp: t.topic} : {}), ...(t.qid ? {q: t.qid} : {}), ...(t.type === 'challenge' ? {v: t.verdict || 'open'} : {})});

/* ---------- desk figures ---------- */
function stats(subs, now = Date.now()) {
  const S = subs.filter(s => s.uid && s.at), within = d => S.filter(s => s.at >= now - d * DAY), ppl = a => new Set(a.map(s => s.uid)).size;
  const first = {}, days = {}; S.forEach(s => { first[s.uid] = Math.min(first[s.uid] || 9e15, s.at); (days[s.uid] = days[s.uid] || new Set()).add(Math.floor((s.at + 18e6) / DAY)); });
  const done = S.filter(s => s.doneAt && ['published', 'rejected', 'removed'].includes(s.status)), avg = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : null;
  const T = S.filter(s => s.kind === 'thread' && s.status === 'published'), ans = S.filter(s => s.kind === 'answer' && s.status === 'published');
  const resp = T.map(t => { const a = ans.filter(r => r.thread === t.id).map(r => r.doneAt || r.at); return a.length ? Math.max(0, Math.min(...a) - (t.doneAt || t.at)) : null; }).filter(x => x != null);
  const tally = (a, k) => Object.entries(a.reduce((o, s) => (o[s[k]] = (o[s[k]] || 0) + 1, o), {})).sort((x, y) => y[1] - x[1]);
  const week = within(7), U = Object.keys(first);
  return {day: ppl(within(1)), week: ppl(week), month: ppl(within(30)), newWeek: U.filter(u => first[u] >= now - 7 * DAY).length, backWeek: [...new Set(week.map(s => s.uid))].filter(u => first[u] < now - 7 * DAY).length,
    contributors: U.length, returning: U.filter(u => days[u].size > 1).length, questions: T.length, answers: ans.length, comments: S.filter(s => s.kind === 'comment' && s.status === 'published').length,
    unanswered: T.filter(t => !ans.some(r => r.thread === t.id)).length, pending: S.filter(s => s.status === 'pending').length,
    approved: done.filter(s => s.status !== 'rejected').length, rejected: done.filter(s => s.status === 'rejected').length, modTime: avg(done.map(s => s.doneAt - s.at)), respTime: avg(resp), subjects: tally(T, 'cat').slice(0, 8)};
}
g.CF = {isWelcome, esc, CATS, PERMS, DEFAULTS, settings, catName, isUr, langOf, SAFE, links, rich, excerpt, rnd, slug, threadId, day, similar, score, check, FILTERS, arrange, find, card, threadHtml, jsonld, worth, okPage, pageKey, row, stats, plural, TYPE, VERDICT, LABEL};
})(typeof window !== 'undefined' ? window : globalThis);
