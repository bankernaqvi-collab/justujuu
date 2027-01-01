"""Checks for the website audit of 1 January 2027 (job closing times, closed cards, Analogies, feedback address, phone width, keyboard).
Run after ./build.sh with `python3 -m http.server 8765` in public/."""
import json, datetime as dt
from playwright.sync_api import sync_playwright
U = 'http://localhost:8765/'; ok = bad = 0
def T(n, c, x=''):
    global ok, bad
    if c: ok += 1
    else: bad += 1; print('FAIL', n, x)
with sync_playwright() as p:
    b = p.chromium.launch()
    def at(iso, tz='Asia/Karachi', url='govt-jobs.html', w=360):
        c = b.new_context(viewport={'width': w, 'height': 740}, timezone_id=tz, service_workers='block')
        c.route('**/*', lambda r: r.continue_() if 'localhost' in r.request.url else r.abort())
        g = c.new_page(); g.clock.install(time=dt.datetime.fromisoformat(iso)); g.goto(U + url); return g
    card = lambda g, i: g.evaluate("i=>{const a=document.getElementById(i);return {past:!!a.closest('#past'),left:a.querySelector('[data-gjleft]').textContent,h:(a.querySelector('h3')||{}).textContent,links:a.querySelectorAll('a').length}}", i)
    g = at('2027-01-04T10:00:00+05:00')
    timed = g.evaluate("[...document.querySelectorAll('.gjob')].filter(a=>a.dataset.last.startsWith('2027-01-04T14')).map(a=>a.id)[0]")
    dated = g.evaluate("[...document.querySelectorAll('.gjob')].filter(a=>a.dataset.last==='2027-01-04'||a.dataset.last==='2027-01-05').map(a=>[a.id,a.dataset.last])[0]")
    T('a timed job exists', timed); T('a date-only job exists', dated)
    for tz in ('Asia/Karachi', 'America/New_York', 'Pacific/Auckland'):
        x = card(at('2027-01-04T13:59:00+05:00', tz), timed); T(f'open a minute before, {tz}', not x['past'] and x['left'] == 'Last day today: until 2 pm', x)
        x = card(at('2027-01-04T14:01:00+05:00', tz), timed); T(f'closed a minute after, {tz}', x['past'] and x['left'] == 'Closed' and x['h'] and x['links'] > 1, x)
        x = card(at(dated[1] + 'T23:58:00+05:00', tz), dated[0]); T(f'date only, open at 23:58, {tz}', not x['past'] and x['left'] == 'Last day today', x)
        n = (dt.date.fromisoformat(dated[1]) + dt.timedelta(1)).isoformat()
        x = card(at(n + 'T00:01:00+05:00', tz), dated[0]); T(f'date only, closed after midnight, {tz}', x['past'], x)
    g = at('2027-01-04T13:59:30+05:00'); g.clock.run_for(61000); T('closes while the page is open', card(g, timed)['past'])
    g = at('2027-01-01T18:30:00+05:00', url='govt-jobs.html#ayub-college-of-dentistry'); x = card(g, 'ayub-college-of-dentistry'); T('Ayub closed at 6:30 pm', x['past'] and x['h'], x)
    T('bookmark opens the card', g.evaluate("document.getElementById('ayub-college-of-dentistry').classList.contains('gjhit')"))
    x = card(at('2027-01-01T18:30:00+05:00'), 'air-university-2026-12-31'); T('archived card keeps its text', x['h'] and x['links'] > 1, x)
    T('no card was emptied', g.evaluate("[...document.querySelectorAll('.gjob')].every(a=>a.querySelector('h3')&&a.querySelector('.gj-org'))"))
    g.fill('#gjq', 'air university'); T('search finds closed jobs', g.evaluate("[...document.querySelectorAll('#past .gjob:not([hidden])')].length") > 0)
    g = at('2027-01-04T13:00:00+05:00'); u = g.evaluate("[...document.querySelectorAll('.newsline li[data-job]')].map(l=>[l.dataset.until,l.querySelector('a').getAttribute('href')]).filter(x=>x[0].length>10)[0]")
    if u:
        end = dt.datetime.fromisoformat(u[0] + ':00+05:00'); has = lambda g: g.evaluate("h=>[...document.querySelectorAll('.newsline a')].some(a=>a.getAttribute('href')===h)", u[1])
        T('running line: gone a minute after', not has(at((end + dt.timedelta(minutes=1)).isoformat())), u)
    T('running line: nothing past its time', g.evaluate("[...document.querySelectorAll('.newsline li[data-job]')].every(l=>endT(l.dataset.until)>=Date.now())"))
    # feedback follows the address
    g = at('2027-01-02T10:00:00+05:00', url='feedback.html'); g.check('[name=may_publish]'); g.evaluate("location.hash='private'"); g.wait_for_timeout(200)
    T('private by address', g.evaluate("document.getElementById('fbkind').value==='privacy'&&!document.querySelector('[name=may_publish]').checked&&document.getElementById('fbpub').hidden"))
    g.evaluate("location.hash='copyright'"); g.wait_for_timeout(200); T('copyright by address', g.input_value('#fbkind') == 'copyright')
    g.go_back(); g.wait_for_timeout(200); T('back button', g.input_value('#fbkind') == 'privacy')
    d = json.load(open('public/data/skill-analogies.json')); T('Analogies: relationship questions only', all('::' in q[0] for t in d['topics'] if t['name'] == 'Mental Abilities' for q in t['qs']))
    for w in (320, 360, 390, 768):
        for u in ('exams.html', 'notes/judicial-law-code-of-criminal-procedure-1898/chapter-11-evidence-in-the-absence-of-the-accused-and-court-witnesses.html', 'mcqs/law-gat/civil-procedure-code-1908-notes.html',
                  'notes/judicial-notes-criminal-law/topic-150-suspension-remission-and-commutation-of-sentences-ss-401-402.html'):
            g = at('2027-01-02T10:00:00+05:00', url=u, w=w); T(f'{w}px {u[:40]}', g.evaluate('document.documentElement.scrollWidth') <= w)
    g = at('2027-01-02T10:00:00+05:00', url='english/start-here.html'); g.clock.run_for(500); g.wait_for_timeout(300)
    r = g.evaluate("(()=>{const a=[...document.querySelectorAll('.scroll')].filter(x=>x.scrollWidth>x.clientWidth+1&&x.offsetParent);return [a.length,a.every(x=>x.tabIndex===0&&x.getAttribute('aria-label'))]})()"); T('scrolling tables take the keyboard', r[1], r)
    if r[0]:
        g.evaluate("[...document.querySelectorAll('.scroll')].find(x=>x.scrollWidth>x.clientWidth+1&&x.offsetParent).focus()"); g.evaluate('window.__b=document.activeElement'); g.keyboard.press('ArrowRight'); g.clock.run_for(500); g.wait_for_timeout(400)
        T('arrow key scrolls', g.evaluate('document.activeElement.scrollLeft') > 0); g.keyboard.press('Tab'); T('Tab leaves', g.evaluate("window.__b!==document.activeElement"))
    b.close()
print(ok, 'passed,', bad, 'failed')
