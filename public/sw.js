/* Justujuu service worker: offline practice. Written by build.py from source/assets/sw.template.js; do not edit public/sw.js by hand. */
const VERSION = '20261218144810';
const PRE = 'jj-pre-' + VERSION;          // app shell, replaced on every build
const RUN = 'jj-run';                      // pages and data the student opened or saved; kept across builds
const PRECACHE = ["/", "/index.html", "/start.html", "/start-exams.html", "/start-more.html", "/pms-gk.html", "/pms.html", "/css-corner.html", "/job-tests.html", "/hec-tests.html", "/revision.html", "/offline.html", "/app.html", "/assets/style.css", "/assets/app.js", "/assets/revise.js", "/assets/firebase-config.js", "/assets/favicon.svg", "/assets/icons/icon-192.png", "/manifest.webmanifest", "/data/daily/2027-01.json", "/data/daily/2026-12.json"];
const MAX_RUN = 900;                       // keeps the phone's storage in check

self.addEventListener('install', ev => {
  ev.waitUntil(caches.open(PRE).then(c => c.addAll(PRECACHE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', ev => {
  ev.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k.startsWith('jj-pre-') && k !== PRE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

const sameOrigin = url => url.origin === self.location.origin;
const clean = req => { const u = new URL(req.url); u.searchParams.delete('source'); return u.href; };   // "?source=app" shares the saved page

async function trim() {
  const c = await caches.open(RUN); const keys = await c.keys();
  for (let i = 0; i < keys.length - MAX_RUN; i++) await c.delete(keys[i]);
}
async function put(key, res) {
  if (!res || !res.ok || res.redirected) return;
  const c = await caches.open(RUN); await c.put(key, res); trim();
}
async function fromCache(key) {
  return (await caches.match(key)) || (await caches.match(key.split('?')[0]));
}

// Pages: network first (fresh content); if slow or offline, the saved copy; else the offline page.
// A slow connection with no saved copy keeps waiting for the network (up to 30 s) instead of showing the offline page.
async function page(req) {
  const key = clean(req);
  const netP = fetch(req);
  netP.catch(() => {});
  try {
    const net = await Promise.race([netP, new Promise((_, no) => setTimeout(() => no(new Error('slow')), 6000))]);
    put(key, net.clone()); return net;
  } catch (e) {
    const u = key.split('?')[0];
    const saved = (await fromCache(u)) || (await fromCache(u.endsWith('/') ? u + 'index.html' : u + '.html'));
    if (saved) return saved;
    try {
      const net = await Promise.race([netP, new Promise((_, no) => setTimeout(() => no(new Error('slow')), 30000))]);
      put(key, net.clone()); return net;
    } catch (e2) { return caches.match('/offline.html'); }
  }
}
// Data, styles, scripts, pictures and fonts: the saved copy at once, refreshed in the background.
async function asset(req) {
  const key = clean(req);
  const hit = await fromCache(key);
  const net = fetch(req).then(res => { put(key, res.clone()); return res; }).catch(() => null);
  return hit || (await net) || new Response('', { status: 504, statusText: 'offline' });
}

// The site's own code and styles: network first, so a new version (e.g. the Firebase switch, 13 Dec 2026) works on the
// very next visit; the saved copy only when offline or slow.
async function code(req) {
  const key = clean(req);
  try {
    const net = await Promise.race([fetch(req, { cache: 'no-cache' }), new Promise((_, no) => setTimeout(() => no(new Error('slow')), 5000))]);
    if (net.ok) { put(key, net.clone()); return net; }
  } catch (e) {}
  return (await fromCache(key)) || fetch(req);
}

self.addEventListener('fetch', ev => {
  const req = ev.request; if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (sameOrigin(url)) {
    if (url.pathname.startsWith('/api/') || url.pathname === '/sw.js') return;
    if (req.mode === 'navigate') return ev.respondWith(page(req));
    if (/^\/assets\/[^/]+\.(js|css)$/.test(url.pathname)) return ev.respondWith(code(req));
    return ev.respondWith(asset(req));
  }
  if (/^fonts\.(googleapis|gstatic)\.com$/.test(url.hostname)) return ev.respondWith(asset(req));
});

// "Save for offline": the page sends a list of addresses; each page and the test data it loads (data-src) are saved.
self.addEventListener('message', ev => {
  const msg = ev.data || {}; const port = ev.ports && ev.ports[0];
  if (msg.type !== 'save' || !port) return;
  ev.waitUntil((async () => {
    const c = await caches.open(RUN); let done = 0, failed = 0;
    const urls = [...new Set(msg.urls)];
    for (const u of urls) {
      try {
        const res = await fetch(u, { cache: 'no-cache' });
        if (!res.ok) throw new Error(res.status);
        const copy = res.clone(); await c.put(u, res);
        if ((copy.headers.get('content-type') || '').includes('html')) {
          const html = await copy.text();
          for (const m of html.matchAll(/data-src="([^"]+)"/g)) {
            const d = new URL(m[1], u).href;
            try { const r = await fetch(d, { cache: 'no-cache' }); if (r.ok) await c.put(d, r); else failed++; } catch (e) { failed++; }
          }
        }
      } catch (e) { failed++; }
      done++; port.postMessage({ done, total: urls.length, failed });
    }
    port.postMessage({ done, total: urls.length, failed, end: true });
  })());
});
