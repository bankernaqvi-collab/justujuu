/* Justujuu service worker: offline practice. Written by build.py from source/assets/sw.template.js; do not edit public/sw.js by hand. */
const VERSION = '20270102213931';
const PRE = 'jj-pre-' + VERSION;          // app shell, replaced on every build
const RUN = 'jj-run';                      // pages and data the student opened or saved; kept across builds
const PRECACHE = ["/", "/index.html", "/start.html", "/start-exams.html", "/start-more.html", "/pms-gk.html", "/pms.html", "/css-corner.html", "/job-tests.html", "/hec-tests.html", "/revision.html", "/offline.html", "/app.html", "/assets/style.css", "/assets/app.js", "/assets/revise.js", "/assets/firebase-config.js", "/assets/favicon.svg", "/assets/icons/icon-192.png", "/manifest.webmanifest", "/data/daily/2027-01.json", "/data/daily/2027-02.json"];
const MAX_RUN = 900;                       // keeps the phone's storage in check

self.addEventListener('install', ev => {
  // Each file is tried three times. Only the files without which nothing works offline can stop the installation; one lost
  // picture or page no longer does (QA of 1 Jan 2027). A redirected answer is stored clean, because browsers refuse it for a page.
  const must = /^\/(offline\.html|start\.html|assets\/(style\.css|app\.js))$/;
  const one = async (c, u) => {
    for (let i = 0; i < 3; i++) {
      try {
        const r = await fetch(u, { cache: 'reload' });
        if (r.ok) { await c.put(u, r.redirected ? new Response(await r.blob(), { headers: r.headers }) : r); return; }
      } catch (e) {}
      await new Promise(z => setTimeout(z, 500 * (i + 1)));
    }
    if (must.test(u)) throw new Error('not saved: ' + u);
  };
  ev.waitUntil(caches.open(PRE).then(c => Promise.all(PRECACHE.map(u => one(c, u)))).then(() => self.skipWaiting()));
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

// "Save for offline": the page sends a list of addresses; each page is saved with everything it needs offline: the
// test data it loads (data-src), its scripts and styles (with their ?v= version) and its pictures, such as the diagrams of
// maths questions (review of 25 Dec 2026: diagrams and versioned scripts had been left out). Each fetch is tried twice.
self.addEventListener('message', ev => {
  const msg = ev.data || {}; const port = ev.ports && ev.ports[0];
  if (msg.type !== 'save' || !port) return;
  ev.waitUntil((async () => {
    const c = await caches.open(RUN); let done = 0, failed = 0;
    const got = new Set();
    const keep = async u => {
      if (got.has(u)) return true;
      for (let i = 0; i < 2; i++) {
        try { const r = await fetch(u, { cache: 'no-cache' }); if (r.ok) { await c.put(u, r.clone()); got.add(u); return r; } } catch (e) {}
      }
      return null;
    };
    const urls = [...new Set(msg.urls)];
    for (const u of urls) {
      const res = await keep(u);
      if (!res) failed++;
      else if (res !== true && (res.headers.get('content-type') || '').includes('html')) {
        const html = await res.text(), deps = new Set();
        for (const m of html.matchAll(/(?:data-src|src)="([^"]+)"|<link[^>]+href="([^"]+\.css[^"]*)"/g)) {
          const d = new URL(m[1] || m[2], u);
          if (d.origin === self.location.origin) deps.add(d.href);
        }
        for (const d of deps) if (!(await keep(d))) failed++;
      }
      done++; port.postMessage({ done, total: urls.length, failed });
    }
    port.postMessage({ done, total: urls.length, failed, end: true });
  })());
});
