// Justujuu: emails each student the government jobs that fit his or her profile (owner, 1 Jan 2027, My Career Profile).
//
// answer-desk.html (team only, section "Jobs by email") calls POST /api/career-mail {dry: true|false} with the team member's Firebase
// sign-in token. As in exam-alert.mjs the function never decides who is on the team: it reads Firestore (REST) WITH that token, so the
// rules check every read and write (staff/{uid}, jobalerts, jobsends are for the team). Students who asked are in jobalerts/{uid}
// = {email, name, m: matching facts as text, at}; jobsends/{uid} = {ids: [jobs already emailed], at}. Each student gets ONE email with
// every new open job that fits (career-match.js, the same code as the page), never the same job twice. At most ALERT_BATCH emails a call
// (default 250: Brevo's free plan allows about 300 a day in all). Each group of 50 is recorded before the next is sent.
// OFF until Netlify has BREVO_API_KEY and MAIL_FROM.
import CareerMatch from '../lib/career-match.mjs';
import { CFG, JOBS } from '../lib/career-jobs.mjs';

export const config = { path: '/api/career-mail', rateLimit: { windowLimit: 10, windowSize: 60, aggregateBy: ['ip', 'domain'] } };

const DB = 'projects/justujuu-df48f/databases/(default)';
const FS = `https://firestore.googleapis.com/v1/${DB}/documents`;
const SITE = 'https://justujuu.org';
// posts that the source lists without any conditions are left out of emails (they would reach almost everybody)
const MAILJOBS = JOBS.map(j => ({ ...j, posts: j.posts.filter(p => !p.g) })).filter(j => j.posts.length);
const MAX_JOBS = 12;   // in one email; the rest come with the next send
const ORIGIN_OK = /^https:\/\/([a-z0-9-]+\.)*(justujuu\.org|netlify\.app)$|^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/;
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });
const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const val = v => !v ? undefined : 'stringValue' in v ? v.stringValue : 'arrayValue' in v ? (v.arrayValue.values || []).map(val) : undefined;
const plain = doc => Object.fromEntries(Object.entries(doc.fields || {}).map(([k, v]) => [k, val(v)]));
const uidOf = t => { try { return JSON.parse(Buffer.from(t.split('.')[1], 'base64url').toString()).user_id || null; } catch (e) { return null; } };
const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const day = c => `${+c.slice(8, 10)} ${MON[+c.slice(5, 7) - 1]} ${c.slice(0, 4)}`;
const url = j => `${SITE}/${(j.on || 'govt-jobs.html#' + j.id).replace('.html', '')}`;

async function all(name, token) {
  const r = await fetch(`${FS}:runQuery`, { method: 'POST', headers: { authorization: `Bearer ${token}`, 'content-type': 'application/json' },
    body: JSON.stringify({ structuredQuery: { from: [{ collectionId: name }], limit: 20000 } }) });
  if (!r.ok) throw new Error(name);
  return (await r.json()).filter(x => x.document).map(x => ({ uid: x.document.name.split('/').pop(), ...plain(x.document) }));
}

export function choose(st, sent, now) {
  let p; try { p = JSON.parse(st.m); } catch (e) { return []; }
  if (!CareerMatch.ready(p)) return [];
  const old = new Set(sent || []);
  try { return CareerMatch.match(p, MAILJOBS, CFG, now).filter(x => x.v !== 'no' && !old.has(x.job.id)).slice(0, MAX_JOBS); } catch (e) { return []; }
}

export function letter(st, list, by) {
  const line = x => x.posts.filter(p => p.v !== 'no').slice(0, 4);
  const say = p => p.v === 'yes' ? 'you appear eligible' : 'check: ' + p.chk.slice(0, 3).map(c => c.replace(/\.$/, '')).join('; ');
  const html = `<div style="font-family:Arial,Helvetica,sans-serif;font-size:15px;line-height:1.5;color:#141a3e;max-width:600px">
<p>Dear ${esc(st.name || 'student')},</p>
<p>${list.length === 1 ? 'This government job may suit' : `These ${list.length} government jobs may suit`} the profile you saved on Justujuu. For each post we say what to check first.</p>
${list.map(x => `<div style="border:1px solid #d6dcec;border-left:5px solid ${x.v === 'yes' ? '#17794a' : '#c98a00'};border-radius:8px;padding:10px 14px;margin:12px 0"><b><a href="${esc(url(x.job))}" style="color:#141a3e">${esc(x.job.title)}</a></b><br>${esc(x.job.org)}<br><b style="color:#a3122c">Last date: ${esc(day(x.job.close))}</b>
<ul style="margin:8px 0;padding-left:20px">${line(x).map(p => `<li>${esc(p.p)}: ${esc(say(p))}</li>`).join('')}</ul></div>`).join('\n')}
<p><a href="${SITE}/career#jobs" style="display:inline-block;background:#d6455d;color:#fff;padding:10px 16px;border-radius:8px;text-decoration:none">See all my matching jobs</a></p>
<p><b>Before you apply:</b> read the official advertisement, because it decides who is eligible, and apply only through its link. No one can get you a government job for money.</p>
<p>Best of luck,<br>${esc(by || 'Justujuu')}<br><a href="${SITE}">justujuu.org</a></p>
<p style="font-size:12px;color:#556">You get this email because you asked Justujuu for jobs that fit your profile. To change your details or stop these emails, log in at <a href="${SITE}/career#email">justujuu.org/career</a>. Please do not reply to this email.</p></div>`;
  const text = `Dear ${st.name || 'student'},\n\nGovernment jobs that may suit the profile you saved on Justujuu:\n\n${list.map(x => `${x.job.title}\n${x.job.org}\nLast date: ${day(x.job.close)}\n${line(x).map(p => `- ${p.p}: ${say(p)}`).join('\n')}\n${url(x.job)}`).join('\n\n')}\n\nBefore you apply, read the official advertisement: it decides who is eligible. No one can get you a government job for money.\n\n${by || 'Justujuu'}\n${SITE}\n\nTo change your details or stop these emails, log in at ${SITE}/career#email`;
  const a = list[0].job;
  return { subject: list.length === 1 ? `Job for you: last date ${day(a.close)}` : `${list.length} government jobs that may suit you`, html, text };
}

export default async (req) => {
  if (req.method !== 'POST') return json({ error: 'POST only' }, 405);
  if (!ORIGIN_OK.test(req.headers.get('origin') || '')) return json({ error: 'Not allowed' }, 403);
  const token = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, ''), uid = uidOf(token);
  let dry = true; try { dry = (await req.json()).dry !== false; } catch (e) {}
  if (!token || !uid) return json({ error: 'Bad request' }, 400);
  const s = await fetch(`${FS}/staff/${uid}`, { headers: { authorization: `Bearer ${token}` } });
  if (!s.ok) return json({ error: 'Not a team account' }, 403);
  const by = plain(await s.json()).name;
  let st, sends;
  try { [st, sends] = await Promise.all([all('jobalerts', token), all('jobsends', token)]); } catch (e) { return json({ error: 'Could not read the list of students' }, 502); }
  const had = new Map(sends.map(x => [x.uid, x.ids || []]));
  const todo = st.filter(x => x.email && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(x.email)).map(x => ({ x, list: choose(x, had.get(x.uid)) })).filter(t => t.list.length);
  if (dry) return json({ students: st.length, todo: todo.length, jobs: new Set(todo.flatMap(t => t.list.map(l => l.job.id))).size });
  const key = process.env.BREVO_API_KEY, from = process.env.MAIL_FROM;
  if (!key || !from) return json({ sent: 0, reason: 'off' });
  const batch = Math.max(1, Math.min(1000, parseInt(process.env.ALERT_BATCH || '250', 10) || 250)), now = todo.slice(0, batch);
  let sent = 0;
  for (let i = 0; i < now.length; i += 50) {
    const part = now.slice(i, i + 50).map(t => ({ ...t, l: letter(t.x, t.list, by) }));
    const m = await fetch('https://api.brevo.com/v3/smtp/email', { method: 'POST', headers: { 'api-key': key, 'content-type': 'application/json', accept: 'application/json' },
      body: JSON.stringify({ sender: { name: process.env.MAIL_NAME || 'Justujuu', email: from }, subject: part[0].l.subject, htmlContent: '<p>Government jobs that fit your profile: <a href="https://justujuu.org/career">justujuu.org/career</a></p>', textContent: 'Government jobs that fit your profile: https://justujuu.org/career',
        messageVersions: part.map(t => ({ to: [{ email: t.x.email, name: t.x.name || undefined }], subject: t.l.subject, htmlContent: t.l.html, textContent: t.l.text })) }) });
    if (!m.ok) { console.warn('brevo', m.status, (await m.text()).slice(0, 300)); return json({ sent, left: todo.length - sent, error: 'The email service refused the send' }, 502); }
    sent += part.length;
    // recorded at once, so nobody gets the same job twice even if a later group fails (only the last 400 jobs are kept)
    const w = await fetch(`${FS}:commit`, { method: 'POST', headers: { authorization: `Bearer ${token}`, 'content-type': 'application/json' }, body: JSON.stringify({ writes: part.map(t => ({ update: { name: `${DB}/documents/jobsends/${t.x.uid}`, fields: {
      ids: { arrayValue: { values: [...(had.get(t.x.uid) || []), ...t.list.map(l => l.job.id)].slice(-400).map(v => ({ stringValue: v })) } }, at: { timestampValue: new Date().toISOString() } } } })) }) });
    if (!w.ok) return json({ sent, left: todo.length - sent, error: 'Sent, but the record could not be saved. Please stop and tell the developer before sending again.' }, 502);
  }
  return json({ sent, left: todo.length - sent });
};
