"""Quality desk (team page) with a stand-in database, and the Report a mistake button on every kind of question page. Server on 8765."""
import json, sys
from playwright.sync_api import sync_playwright
B = 'http://localhost:8765'; ok = bad = 0
def T(n, c, x=''):
    global ok, bad
    if c: ok += 1
    else: bad += 1; print('FAIL', n, x)
STUB = """(() => { const DB = window.__DB = {qareview: {}}; const staff = !/nostaff/.test(location.hash);
const fs = {doc: (d, c, i) => ({c, i}), collection: (d, c) => ({c}), query: (c) => c, where: () => 0, serverTimestamp: () => 1,
 getDoc: async r => ({exists: () => r.c === 'staff' && staff, data: () => ({name: 'Test teacher'})}), getDocs: async r => ({docs: Object.entries(DB[r.c] || {}).map(([id, v]) => ({id, data: () => v})), size: 3}),
 getCountFromServer: async () => ({data: () => ({count: 4})}), setDoc: async (r, v) => { DB[r.c][r.i] = v; }};
const qid = (q, a) => { const s = q.replace(/^\\[[^\\]]*(?:Act|Ordinance|Order|Code|Constitution|laws)\\b[^\\]]*\\] /, '') + '|' + a; let h = 0; for (const c of s) h = (h * 31 + c.charCodeAt(0)) >>> 0; return 'JJ-' + h; };
window.JJ = {esc: s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c])), LS: {get: () => null, set() {}}, qid, goLogin() {}, fb: {fs, db: {}}, Store: {onAuth: f => f(/nolog/.test(location.hash) ? null : {uid: 'u1'})}}; })();"""
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={'width': 360, 'height': 740}, service_workers='block'); pg = c.new_page(); er = []
    pg.on('pageerror', lambda e: er.append(str(e))); c.route('**/app.js*', lambda r: r.fulfill(body=STUB, content_type='text/javascript'))
    c.route('**/*', lambda r: r.fallback() if 'localhost' in r.request.url else r.abort())
    pg.goto(B + '/quality-desk.html#nolog'); pg.wait_for_timeout(500); T('asks to log in', 'log in' in pg.inner_text('#qualmount').lower()); T('no figures before login', 'Pending' not in pg.inner_text('#qualmount'))
    pg.goto('about:blank'); pg.goto(B + '/quality-desk.html#nostaff'); pg.wait_for_timeout(500); T('students see nothing', 'not in the team' in pg.inner_text('#qualmount'))
    pg.goto('about:blank'); pg.goto(B + '/quality-desk.html'); pg.wait_for_selector('table.data'); t = pg.inner_text('#qualmount'); T('tiles', all(x in t for x in ('Pending', 'Flagged', 'Corrected', 'Open student reports')))
    T('noindex', pg.locator('meta[name=robots][content*=noindex]').count() > 0); T('page not wider than the phone', pg.evaluate('document.documentElement.scrollWidth') <= 361)
    pg.locator('[data-l="judicial-exams|L"]').click(); pg.wait_for_selector('[data-v]'); T('twenty questions', pg.locator('[data-n]').count() == 20)
    f = pg.locator('[data-n]').first; f.locator('[data-v=wrong]').click(); T('a doubt needs a note', 'write' in f.locator('.dmsg').inner_text().lower()); f.locator('input').fill('Wrong section, see s.5'); f.locator('[data-v=wrong]').click(); pg.wait_for_timeout(200)
    T('doubt saved', pg.evaluate("Object.values(__DB.qareview)[0].v") == 'wrong'); pg.click('#qb'); pg.wait_for_selector('#bgo'); T('doubt counted', '⚑' in pg.inner_text('table.data'))
    pg.click('#bgo'); pg.wait_for_selector('form.qa input[type=radio]'); T('key not shown in the blind test', '✓' not in pg.inner_text('form.qa')); pg.locator('form.qa input[type=radio]').first.check(); pg.locator('form.qa [type=submit]').click(); pg.wait_for_timeout(300)
    v = pg.evaluate("Object.values(__DB.qareview).filter(x=>x.mode==='blind')[0]"); T('blind answer saved', v and v['v'] in ('right', 'wrong'), v); T('key shown after', 'key' in pg.inner_text('form.qa .dmsg').lower()); T('no script errors', not er, er); c.close()
    c = b.new_context(viewport={'width': 360, 'height': 740}, service_workers='block'); pg = c.new_page(); c.route('**/*', lambda r: r.fallback() if 'localhost' in r.request.url else r.abort())
    import glob, re
    for u in ('mcqs/judicial-exams/stamp-act-1899.html', 'mcqs/geography/countries-and-capitals.html', 'past-papers/ecp-aec-2025.html', 'mcqs/urdu/mixed-urdu.html'):
        r = pg.goto(f'{B}/{u}'); 
        if r.status != 200: T('page ' + u, False, r.status); continue
        pg.wait_for_timeout(700); n = pg.locator('.q, li.q, .mcq').count(); m = pg.get_by_text('Report a mistake').count(); print(u, n, 'questions', m, 'report buttons'); T('report on every question: ' + u, m > 0 and m >= n, (n, m))
    b.close()
print(ok, 'passed,', bad, 'failed'); sys.exit(1 if bad else 0)
