// Justujuu: emails every student who asked for an exam alert (owner, 24 Dec 2026: "once an exam is announced they will receive a mail").
//
// answer-desk.html (team only) saves the alert in Firestore alertsends/{id} = {topic, subject, body, link, by, at, done: [], sent, left}
// and calls POST /api/exam-alert {id} with the team member's Firebase sign-in token. As in answer-email.mjs, the function never
// decides who is on the team: it reads Firestore (REST) WITH that token, so Firestore's rules check every read and write
// (staff/{uid}, alerts, alertsends are team-only). It lists the students whose alerts/{uid}.topics contain the topic, leaves out
// those already emailed (done), sends one email each through Brevo, at most ALERT_BATCH per call (default 250, because Brevo's
// free plan allows 300 emails a day in all), then records who was emailed. The rest go with "Send next batch" the next day.
//
// OFF until Netlify has BREVO_API_KEY and MAIL_FROM (the same settings as the answer emails). Optional: MAIL_NAME, ALERT_BATCH.

export const config = {
  path: '/api/exam-alert',
  rateLimit: { windowLimit: 10, windowSize: 60, aggregateBy: ['ip', 'domain'] },
};

const PROJECT = 'justujuu-df48f';
const FS = `https://firestore.googleapis.com/v1/projects/${PROJECT}/databases/(default)/documents`;
const SITE = 'https://justujuu.org';
const ORIGIN_OK = /^https:\/\/([a-z0-9-]+\.)*(justujuu\.org|netlify\.app)$|^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/;
const TOPIC_NAME = { judicial: 'judicial exams', pms: 'PMS', css: 'CSS', jobs: 'job tests', hec: 'LAW-GAT, LAT and HAT', mdcat: 'MDCAT and medical college admissions' };
const TOPIC_PAGE = { judicial: '/judicial#alerts', pms: '/pms', css: '/css-corner', jobs: '/job-tests', hec: '/hec-tests', mdcat: '/mdcat/admissions' };
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

const val = v => !v ? undefined : 'stringValue' in v ? v.stringValue : 'booleanValue' in v ? v.booleanValue
  : 'timestampValue' in v ? v.timestampValue : 'integerValue' in v ? Number(v.integerValue) : 'nullValue' in v ? null
  : 'arrayValue' in v ? (v.arrayValue.values || []).map(val) : undefined;
const plain = doc => Object.fromEntries(Object.entries(doc.fields || {}).map(([k, v]) => [k, val(v)]));

async function get(path, token) {
  const r = await fetch(`${FS}/${path}`, { headers: { authorization: `Bearer ${token}` } });
  return r.ok ? plain(await r.json()) : null;
}
function uidOf(token) {
  try { return JSON.parse(Buffer.from(token.split('.')[1], 'base64url').toString()).user_id || null; } catch (e) { return null; }
}
function richHtml(s) {
  return esc(s || '')
    .replace(/\*\*([^*\n]+)\*\*/g, '<b>$1</b>')
    .replace(/(\bhttps?:\/\/[^\s<]*[^\s<.,;:!?)]|\bwww\.[^\s<]*[^\s<.,;:!?)]|\bjustujuu\.org(?:\/[^\s<]*[^\s<.,;:!?)])?)/gi,
      m => `<a href="${/^https?:/i.test(m) ? m : 'https://' + m}">${m}</a>`)
    .replace(/\n/g, '<br>');
}

export default async (req) => {
  if (req.method !== 'POST') return json({ error: 'POST only' }, 405);
  if (!ORIGIN_OK.test(req.headers.get('origin') || '')) return json({ error: 'Not allowed' }, 403);
  const key = process.env.BREVO_API_KEY, from = process.env.MAIL_FROM;
  if (!key || !from) return json({ sent: 0, reason: 'off' });
  const batch = Math.max(1, Math.min(1000, parseInt(process.env.ALERT_BATCH || '250', 10) || 250));

  const token = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, '');
  const uid = uidOf(token);
  let id = '';
  try { id = String((await req.json()).id || ''); } catch (e) {}
  if (!token || !uid || !/^[A-Za-z0-9]{10,40}$/.test(id)) return json({ error: 'Bad request' }, 400);

  if (!(await get(`staff/${uid}`, token))) return json({ error: 'Not a team account' }, 403);
  const al = await get(`alertsends/${id}`, token);
  if (!al || !TOPIC_NAME[al.topic] || !al.subject || !al.body) return json({ error: 'Alert not found' }, 404);

  // Every student who asked for this topic (Firestore checks that the caller is on the team).
  const r = await fetch(`${FS}:runQuery`, {
    method: 'POST', headers: { authorization: `Bearer ${token}`, 'content-type': 'application/json' },
    body: JSON.stringify({ structuredQuery: { from: [{ collectionId: 'alerts' }],
      where: { fieldFilter: { field: { fieldPath: 'topics' }, op: 'ARRAY_CONTAINS', value: { stringValue: al.topic } } }, limit: 20000 } }),
  });
  if (!r.ok) return json({ error: 'Could not read the alert list' }, 502);
  const done = new Set(al.done || []);
  const all = (await r.json()).filter(x => x.document).map(x => ({ uid: x.document.name.split('/').pop(), ...plain(x.document) }))
    .filter(x => x.email && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(x.email));
  const todo = all.filter(x => !done.has(x.uid));
  const now = todo.slice(0, batch);

  if (now.length) {
    const link = al.link ? (/^https?:/i.test(al.link) ? al.link : 'https://' + al.link.replace(/^\/+/, '')) : SITE + (TOPIC_PAGE[al.topic] || '/');
    const stop = SITE + (TOPIC_PAGE[al.topic] || '/account');
    const html = `<div style="font-family:Arial,Helvetica,sans-serif;font-size:15px;line-height:1.55;color:#141a3e;max-width:560px">
<p>Dear student,</p>
<p style="background:#fff8e1;border-left:4px solid #d6455d;padding:10px 12px;margin:14px 0">${richHtml(al.body)}</p>
<p><a href="${esc(link)}" style="display:inline-block;background:#d6455d;color:#fff;padding:10px 16px;border-radius:8px;text-decoration:none">Prepare on Justujuu</a></p>
<p>Best of luck with your preparation,<br>${esc(al.by || 'Justujuu')}<br><a href="${SITE}">justujuu.org</a></p>
<p style="font-size:12px;color:#667">You get this email because you asked Justujuu to email you when ${esc(TOPIC_NAME[al.topic])} are announced. To stop these emails, log in and press “Stop alerts” at ${esc(stop)} or on My results. Please do not reply to this email.</p>
</div>`;
    const text = `Dear student,\n\n${al.body}\n\nPrepare on Justujuu: ${link}\n\nBest of luck with your preparation,\n${al.by || 'Justujuu'}\n\nYou get this email because you asked Justujuu to email you when ${TOPIC_NAME[al.topic]} are announced. To stop, log in and press "Stop alerts" at ${stop}.`;
    const m = await fetch('https://api.brevo.com/v3/smtp/email', {
      method: 'POST', headers: { 'api-key': key, 'content-type': 'application/json', accept: 'application/json' },
      body: JSON.stringify({
        sender: { name: process.env.MAIL_NAME || 'Justujuu', email: from },
        subject: al.subject, htmlContent: html, textContent: text,
        messageVersions: now.map(x => ({ to: [{ email: x.email, name: x.name || undefined }] })),
      }),
    });
    if (!m.ok) { console.warn('brevo', m.status, (await m.text()).slice(0, 300)); return json({ sent: 0, left: todo.length, error: 'The email service refused the send' }, 502); }
  }

  // Record who was emailed, so no one gets the same alert twice.
  const newDone = [...done, ...now.map(x => x.uid)];
  const left = todo.length - now.length;
  await fetch(`${FS}/alertsends/${id}?updateMask.fieldPaths=done&updateMask.fieldPaths=sent&updateMask.fieldPaths=left&updateMask.fieldPaths=lastAt`, {
    method: 'PATCH', headers: { authorization: `Bearer ${token}`, 'content-type': 'application/json' },
    body: JSON.stringify({ fields: {
      done: { arrayValue: { values: newDone.map(u => ({ stringValue: u })) } },
      sent: { integerValue: String((al.sent || 0) + now.length) }, left: { integerValue: String(left) },
      lastAt: { timestampValue: new Date().toISOString() } } }),
  });
  return json({ sent: now.length, left, total: all.length });
};
