// Justujuu Community emails (Brevo; the same BREVO_API_KEY and MAIL_FROM as the answer emails; off without them).
//  POST {id}: a moderator has just decided a submission. The author hears the decision (if they ticked "Email me") and, for a
//    published answer or comment, everyone who follows that discussion with email on. Each submission is mailed once (field "mailed").
//    Everything is read with the moderator's own sign-in token, so Firestore's rules decide who may do this.
//  POST {alert: id}: a member has just sent a submission. If COMMUNITY_ALERT_TO is set in Netlify, the owner gets "posts are waiting",
//    at most about one email every 30 minutes.
export const config = { path: '/api/community-mail', rateLimit: { windowLimit: 60, windowSize: 60, aggregateBy: ['ip', 'domain'] } };
const FS = 'https://firestore.googleapis.com/v1/projects/justujuu-df48f/databases/(default)/documents', SITE = 'https://justujuu.org';
const ORIGIN_OK = /^https:\/\/([a-z0-9-]+\.)*(justujuu\.org|netlify\.app)$|^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/;
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });
const esc = s => String(s || '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const val = v => 'stringValue' in v ? v.stringValue : 'booleanValue' in v ? v.booleanValue : 'integerValue' in v ? Number(v.integerValue) : 'timestampValue' in v ? v.timestampValue : null;
const plain = d => Object.fromEntries(Object.entries(d.fields || {}).map(([k, v]) => [k, val(v)]));
let lastAlert = 0;

async function send(key, from, to, subject, intro, quote, link, foot) {
  const inner = `<div style="font-family:Arial,Helvetica,sans-serif;font-size:15px;line-height:1.55;color:#141a3e;max-width:560px"><p>${esc(intro)}</p>${quote ? `<p style="background:#f4f6fb;border-left:4px solid #141a3e;padding:10px 12px">${esc(quote).replace(/\n/g, '<br>')}</p>` : ''}
<p><a href="${link}" style="display:inline-block;background:#d6455d;color:#fff;padding:10px 16px;border-radius:8px;text-decoration:none">Open on Justujuu</a></p><p style="font-size:12px;color:#667">${esc(foot)} Please do not reply to this email.</p></div>`;
  const r = await fetch('https://api.brevo.com/v3/smtp/email', { method: 'POST', headers: { 'api-key': key, 'content-type': 'application/json', accept: 'application/json' },
    body: JSON.stringify({ sender: { name: process.env.MAIL_NAME || 'Justujuu', email: from }, subject, htmlContent: inner, textContent: `${intro}\n\n${quote || ''}\n\n${link}\n\n${foot}`,
      messageVersions: to.map(email => ({ to: [{ email }] })) }) });
  if (!r.ok) throw new Error('brevo ' + r.status);
}
export default async (req) => {
  if (req.method !== 'POST') return json({ error: 'POST only' }, 405);
  if (!ORIGIN_OK.test(req.headers.get('origin') || '')) return json({ error: 'Not allowed' }, 403);
  const key = process.env.BREVO_API_KEY, from = process.env.MAIL_FROM;
  if (!key || !from) return json({ sent: 0, reason: 'off' });
  const token = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, ''), auth = { authorization: `Bearer ${token}` };
  let b = {}; try { b = await req.json(); } catch (e) {}
  const id = String(b.id || b.alert || '');
  if (!token || !/^[a-z0-9-]{8,90}$/.test(id)) return json({ error: 'Bad request' }, 400);
  const r = await fetch(`${FS}/cfsubs/${id}`, { headers: auth }); if (!r.ok) return json({ error: 'Not allowed' }, 403);
  const s = plain(await r.json());

  if (b.alert) {
    const to = process.env.COMMUNITY_ALERT_TO;
    if (!to) return json({ sent: 0, reason: 'off' });
    if (s.status !== 'pending' || Date.now() - Date.parse(s.at) > 6e5 || Date.now() - lastAlert < 18e5) return json({ sent: 0, reason: 'later' });
    lastAlert = Date.now();
    try { await send(key, from, [to], 'Justujuu Community: posts are waiting for approval', 'A new post is waiting on the moderation desk.', '', SITE + '/community-desk', 'You get this because COMMUNITY_ALERT_TO is set.'); } catch (e) { return json({ sent: 0, reason: 'mail-error' }, 502); }
    return json({ sent: 1 });
  }
  // Only a moderator may read a member record that is not their own.
  const uid = (() => { try { return JSON.parse(Buffer.from(token.split('.')[1], 'base64url').toString()).user_id; } catch (e) { return ''; } })();
  if (uid === s.uid) return json({ sent: 0, reason: 'own' });
  if (!(await fetch(`${FS}/cfmembers/${s.uid}`, { headers: auth })).ok) return json({ error: 'Not a moderator' }, 403);
  if (!['published', 'rejected'].includes(s.status)) return json({ sent: 0, reason: 'not-decided' });
  if (s.mailed) return json({ sent: 0, reason: 'already' });
  // Mark first: a second click must never send the same emails again.
  const mk = await fetch(`${FS}/cfsubs/${id}?updateMask.fieldPaths=mailed`, { method: 'PATCH', headers: { ...auth, 'content-type': 'application/json' }, body: JSON.stringify({ fields: { mailed: { timestampValue: new Date().toISOString() } } }) });
  if (!mk.ok) return json({ error: 'Not a moderator' }, 403);
  const link = `${SITE}/community/${s.kind === 'thread' ? id : s.thread}`; let sent = 0;
  try {
    if (s.notify && s.email) {
      const ok = s.status === 'published';
      await send(key, from, [s.email], ok ? 'Your post is on Justujuu Community' : 'Your Justujuu Community post was not published',
        ok ? 'The Justujuu team has approved your post.' : `The Justujuu team did not publish your post.${s.reason ? ' Reason: ' + s.reason : ''} You are welcome to correct it and send it again.`,
        s.title || String(s.body || '').slice(0, 300), ok ? link : SITE + '/community-me', 'You ticked “Email me” when you sent this post.'); sent++;
    }
    if (s.status === 'published' && ['answer', 'comment'].includes(s.kind)) {
      const q = await fetch(`${FS}:runQuery`, { method: 'POST', headers: { ...auth, 'content-type': 'application/json' }, body: JSON.stringify({ structuredQuery: { from: [{ collectionId: 'cffollows' }], limit: 200,
        where: { compositeFilter: { op: 'AND', filters: [['t', { stringValue: s.thread }], ['mail', { booleanValue: true }]].map(([f, v]) => ({ fieldFilter: { field: { fieldPath: f }, op: 'EQUAL', value: v } })) } } } }) });
      const to = q.ok ? (await q.json()).filter(x => x.document).map(x => plain(x.document)).filter(f => f.uid !== s.uid && f.email).map(f => f.email) : [];
      if (to.length) { await send(key, from, [...new Set(to)], `New ${s.kind} in a discussion you follow`, `There is a new ${s.kind} in a discussion you follow on Justujuu Community.`, String(s.body || '').slice(0, 400), link + '#' + id, 'To stop these emails, open the discussion and tap Following.'); sent += to.length; }
    }
  } catch (e) { console.warn(e.message); return json({ sent, reason: 'mail-error' }, 502); }
  return json({ sent });
};
