// Copy of source/assets/career-match.js, written on every build. Do not edit.
/* Justujuu, My Career Profile (owner, 1 Jan 2027): compares a student's profile with the eligibility rules of a job.
   Pure functions, used by the page (career.js) and by the email function (netlify/lib/career-match.mjs is a copy, written on every build).
   Profile: {dob 'YYYY-MM-DD', sex 'm'|'f', prov, dist, q: ['minority','disabled'], edu: [{l level, f field, d division 1|2|3|0}], exp years,
             reg: [...], lic 'ltv'|'', ty, sh, ht inches, minb}. Post rules: see source/scripts/jobrules.py.
   Result per post: {v: 'yes' | 'check' | 'no', why: [what fails], chk: [what to check]}. It never says more than "you appear eligible". */
(function (g) {
const LV = {0: 'able to read and write', 5: 'Primary', 8: 'Middle', 10: 'Matric', 12: 'Intermediate or a three-year diploma', 14: 'a bachelor’s degree', 16: '16 years of education (BS or master’s)', 18: 'MS or MPhil', 20: 'PhD'};
const DV = {1: 'first division (60%)', 2: 'second division'};
function ageOn(dob, day) {
  const a = String(dob).split('-').map(Number), b = String(day).slice(0, 10).split('-').map(Number);
  let y = b[0] - a[0]; if (b[1] < a[1] || (b[1] === a[1] && b[2] < a[2])) y--;
  // "up to 25" in a notice means 25 years and not a day more: exact says whether the birthday has passed
  return {y, exact: b[1] === a[1] && b[2] === a[2]};
}
function eduTest(edu, alts, NAMES) {
  let best = null; const rank = {yes: 2, check: 1, no: 0};
  for (const [lv, fs, dv, loose] of alts) {
    const up = edu.filter(x => x.l >= lv); let t;
    if (!up.length) { if (lv <= 0) t = {v: 'yes'}; else t = {v: 'no', m: 'Needs ' + LV[lv] + (fs.length ? ' in ' + names(fs, NAMES) : '')}; }
    else {
      const hit = fs.length ? up.filter(x => fs.includes(x.f)) : up;
      if (!hit.length) t = {v: 'no', m: 'Needs ' + LV[lv] + ' in ' + names(fs, NAMES)};
      else {
        t = {v: 'yes'};
        if (dv) {   // the division asked for belongs to the degree asked for
          const same = hit.filter(x => x.l === lv || (lv === 14 && x.l === 16)), pool = same.length ? same : hit;
          if (pool.some(x => x.d && x.d <= dv && same.length)) t = {v: 'yes'};
          else if (same.length && same.every(x => x.d > dv)) t = {v: 'no', m: 'Needs at least ' + DV[dv]};
          else t = {v: 'check', m: 'At least ' + DV[dv] + ' in ' + LV[lv]};
        }
        if (loose && t.v === 'yes') t = {v: 'check', m: fs.length ? 'Whether your subject is accepted' : 'Whether your qualification is accepted'};
      }
    }
    if (!best || rank[t.v] > rank[best.v]) best = t;
  }
  return best || {v: 'yes'};
}
const names = (fs, N) => { const a = fs.map(f => (N && N[f]) || f); return a.length > 4 ? a.slice(0, 4).join('; ') + ' or a related subject' : a.join('; '); };
const QN = {women: 'women', minority: 'non-Muslim minorities', disabled: 'persons with disabilities'};
function post(pr, r, job, cfg) {
  const why = [], chk = [], N = cfg && cfg.fields, R = (cfg && cfg.regs) || {};
  if (r.sex && pr.sex !== r.sex) why.push(r.sex === 'f' ? 'For women only' : 'For men only');
  if (r.q && !r.q.some(q => q === 'women' ? pr.sex === 'f' : (pr.q || []).includes(q))) why.push('Seats only for ' + r.q.map(q => QN[q]).join(', '));
  const lim = pr.sex === 'f' && r.af ? r.af : r.a;
  if (lim) {
    const {y, exact} = ageOn(pr.dob, r.ad || job.close), over = y > lim[1] || (y === lim[1] && !exact);
    if (y < lim[0]) why.push('You must be at least ' + lim[0]);
    else if (over) {
      if (y === lim[1]) chk.push('Your age: you have passed your ' + lim[1] + 'th birthday and the limit is ' + lim[1]);
      else if (!r.nr && y - lim[1] <= 5) chk.push('You are ' + y + ' and the limit is ' + lim[1] + ': apply only if the notice gives you age relaxation');
      else why.push('The age limit is ' + lim[1]);
    }
  } else chk.push('The age limit: it is not in our record');
  if (r.dist) { if (!r.dist.includes(pr.dist)) why.push('Domicile of ' + (r.dist.length > 3 ? 'one of the ' + r.dist.length + ' districts in the notice' : r.dist.join(' or '))); }
  else if (r.dom) { if (!r.dom.includes(pr.prov)) why.push('Domicile of ' + r.dom.join(' or ')); }
  else if (job.region && job.region !== 'Federal' && job.region !== 'Islamabad' && job.region !== pr.prov) chk.push('Whether a domicile outside ' + job.region + ' is accepted');
  const ed = eduTest(pr.edu || [], r.e, N); if (ed.v === 'no') why.push(ed.m); else if (ed.v === 'check') chk.push(ed.m);
  if (r.x) { if ((pr.exp || 0) < r.x) why.push('Needs ' + r.x + ' year' + (r.x > 1 ? 's' : '') + ' of experience'); else chk.push('That at least ' + r.x + ' year' + (r.x > 1 ? 's' : '') + ' of your experience is in this field'); }
  if (r.reg && !r.reg.some(x => (pr.reg || []).includes(x))) (r.reg.includes('marine') ? why : chk).push('Registration or membership: ' + r.reg.map(x => R[x] || x).join(' or '));
  if (r.lic && pr.lic !== r.lic) why.push('Needs an LTV driving licence');
  if (r.sh && (pr.sh || 0) < r.sh) why.push('Needs shorthand at ' + r.sh + ' words a minute');
  if (r.ty && (pr.ty || 0) < r.ty) chk.push('Typing at ' + r.ty + ' words a minute');
  if (r.h) { const need = pr.sex === 'f' ? r.h[1] : r.h[0], t = Math.floor(need / 12) + ' ft ' + (need % 12) + ' in'; if (pr.ht && pr.ht < need) why.push('Height at least ' + t); else if (!pr.ht && need) chk.push('Height at least ' + t); }
  if (r.n) chk.push(r.n);
  return {p: r.p, ...(r.g ? {g: 1} : {}), b: r.b || 0, s: r.s || 0, v: why.length ? 'no' : chk.length ? 'check' : 'yes', why, chk};
}
/* jobs: [{id, title, org, region, close, posts: [...]}]. Returns open jobs with their posts judged; v of a job = its best post. */
const endOf = c => Date.parse(c.length > 10 ? c + ':00+05:00' : c + 'T23:59:59+05:00');
function match(pr, jobs, cfg, now) {
  const out = [], rank = {yes: 2, check: 1, no: 0}, top = Math.max(0, ...(pr.edu || []).map(x => x.l));
  // minb -1 (the default): posts that suit the education: a graduate is not shown posts that ask only for reading and writing
  const suits = r => pr.minb !== -1 || Math.max(...r.e.map(a => a[0])) >= (top >= 14 ? 10 : top >= 12 ? 8 : 0);
  for (const j of jobs) {
    if (endOf(j.close) < (now || Date.now())) continue;
    const ps = j.posts.filter(suits).map(r => post(pr, r, j, cfg)).filter(p => !(pr.minb && pr.minb > 0 && p.b && p.b < pr.minb));
    if (!ps.length) continue;
    ps.sort((a, b) => rank[b.v] - rank[a.v]);
    out.push({job: j, v: ps[0].v, posts: ps});
  }
  return out.sort((a, b) => rank[b.v] - rank[a.v] || (a.job.close < b.job.close ? -1 : 1));
}
const ready = p => !!(p && /^\d{4}-\d\d-\d\d$/.test(p.dob || '') && p.sex && p.prov && p.dist && (p.edu || []).length);
g.CareerMatch = {match, post, ageOn, ready, endOf, LV};
})(typeof globalThis !== 'undefined' ? globalThis : window);
export default globalThis.CareerMatch;
