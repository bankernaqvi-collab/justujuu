// Justujuu: emails a student when the team answers the question they asked on ask.html ("Ask Justujuu").
//
// Called by answer-desk.html after a team member saves an answer: POST /api/answer-email {id}, with the team member's
// Firebase sign-in token. The function never decides who is on the team itself: it reads Firestore (REST) WITH that
// token, so Firestore's own rules check it. It reads staff/{uid} (only a team member's own entry is readable),
// questions/{id} (private: only the student and the team), and qa/{id} (the published answer). It sends one email only
// when the student ticked "Email me" (notify: true, email = their sign-in address, checked by the rules) and no email
// was sent before (mailed), then marks the question mailed.
//
// It stays OFF until the owner adds, in Netlify (Project configuration > Environment variables):
//   BREVO_API_KEY  the API key from Brevo (brevo.com, free plan: 300 emails a day)
//   MAIL_FROM      the sender address verified in Brevo, for example answers@justujuu.org
// Optional: MAIL_NAME (default "Justujuu").

export const config = {
  path: '/api/answer-email',
  rateLimit: { windowLimit: 30, windowSize: 60, aggregateBy: ['ip', 'domain'] },
};

const PROJECT = 'justujuu-df48f';
const FS = `https://firestore.googleapis.com/v1/projects/${PROJECT}/databases/(default)/documents`;
const SITE = 'https://justujuu.org';
const ORIGIN_OK = /^https:\/\/([a-z0-9-]+\.)*(justujuu\.org|netlify\.app)$|^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/;
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

// Firestore REST values -> plain JS
const val = v => !v ? undefined : 'stringValue' in v ? v.stringValue : 'booleanValue' in v ? v.booleanValue
  : 'timestampValue' in v ? v.timestampValue : 'integerValue' in v ? Number(v.integerValue) : 'nullValue' in v ? null : undefined;
const plain = doc => Object.fromEntries(Object.entries(doc.fields || {}).map(([k, v]) => [k, val(v)]));

async function get(path, token) {
  const r = await fetch(`${FS}/${path}`, { headers: { authorization: `Bearer ${token}` } });
  return { status: r.status, doc: r.ok ? plain(await r.json()) : null };
}

// The sign-in token's payload names the caller (uid). It is not trusted on its own: Firestore checks the token on every read.
function uidOf(token) {
  try { return JSON.parse(Buffer.from(token.split('.')[1], 'base64url').toString()).user_id || null; } catch (e) { return null; }
}

// Answer text as simple email HTML: links (with or without https://), **bold**, line breaks.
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
  if (!key || !from) return json({ sent: false, reason: 'off' });

  const token = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, '');
  const uid = uidOf(token);
  let id = '';
  try { id = String((await req.json()).id || ''); } catch (e) {}
  if (!token || !uid || !/^[A-Za-z0-9]{10,40}$/.test(id)) return json({ error: 'Bad request' }, 400);

  // 1. The caller must be on the team (Firestore refuses the read otherwise).
  const staff = await get(`staff/${uid}`, token);
  if (!staff.doc) return json({ error: 'Not a team account' }, 403);

  // 2. The private question: did the student ask for an email, and has one gone already?
  const q = await get(`questions/${id}`, token);
  if (!q.doc) return json({ error: 'Question not found' }, 404);
  if (!q.doc.notify || !q.doc.email) return json({ sent: false, reason: 'not-asked' });
  if (q.doc.mailed) return json({ sent: false, reason: 'already' });

  // 3. The published answer.
  const pub = await get(`qa/${id}`, token);
  if (!pub.doc || !pub.doc.a) return json({ sent: false, reason: 'no-answer' });

  const name = (q.doc.name || 'there').split(/\s+/)[0];
  const link = `${SITE}/ask#qa-${id}`;
  const html = `<div style="font-family:Arial,Helvetica,sans-serif;font-size:15px;line-height:1.55;color:#141a3e;max-width:560px">
<p>Dear ${esc(name)},</p>
<p>The Justujuu team has answered the question you asked on Justujuu.</p>
<p style="background:#f4f6fb;border-left:4px solid #141a3e;padding:10px 12px;margin:14px 0"><b>Your question</b><br>${esc(pub.doc.q || q.doc.q || '')}</p>
<p style="background:#fff8e1;border-left:4px solid #d6455d;padding:10px 12px;margin:14px 0"><b>Answer</b><br>${richHtml(pub.doc.a)}</p>
<p><a href="${link}" style="display:inline-block;background:#d6455d;color:#fff;padding:10px 16px;border-radius:8px;text-decoration:none">See it on Justujuu</a></p>
<p>Best of luck with your preparation,<br>${esc(pub.doc.aBy || 'Justujuu')}<br><a href="${SITE}">justujuu.org</a></p>
<p style="font-size:12px;color:#667">You get this email because you ticked “Email me when my question is answered” when you asked. We send one email per question and nothing else. Please do not reply to this email: to ask more, use ${SITE}/ask.</p>
</div>`;
  const text = `Dear ${name},\n\nThe Justujuu team has answered the question you asked on Justujuu.\n\nYour question:\n${pub.doc.q || q.doc.q || ''}\n\nAnswer:\n${pub.doc.a}\n\nSee it on Justujuu: ${link}\n\nBest of luck with your preparation,\n${pub.doc.aBy || 'Justujuu'}\n\nYou get this email because you ticked "Email me when my question is answered". We send one email per question and nothing else.`;

  const r = await fetch('https://api.brevo.com/v3/smtp/email', {
    method: 'POST',
    headers: { 'api-key': key, 'content-type': 'application/json', accept: 'application/json' },
    body: JSON.stringify({
      sender: { name: process.env.MAIL_NAME || 'Justujuu', email: from },
      to: [{ email: q.doc.email, name: q.doc.name || undefined }],
      subject: 'Your question on Justujuu has been answered',
      htmlContent: html, textContent: text,
    }),
  });
  if (!r.ok) { console.warn('brevo', r.status, (await r.text()).slice(0, 300)); return json({ sent: false, reason: 'mail-error' }, 502); }

  // 4. Mark it, so the student gets one email per question (the team may edit the answer later).
  await fetch(`${FS}/questions/${id}?updateMask.fieldPaths=mailed`, {
    method: 'PATCH', headers: { authorization: `Bearer ${token}`, 'content-type': 'application/json' },
    body: JSON.stringify({ fields: { mailed: { timestampValue: new Date().toISOString() } } }),
  });
  return json({ sent: true });
};
