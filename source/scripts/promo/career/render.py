"""Advertisement for My Career Profile (owner, 1 Jan 2027). Copy poster.html, the promo fonts and icon-512.png into /tmp/cad, serve public/ on
port 8765, then run this: it photographs a sample report at phone size and writes career-ad-feed.jpg and career-ad-story.jpg."""
import json, time
from PIL import Image
from playwright.sync_api import sync_playwright
T = json.load(open('/home/claude/justujuu/public/data/career-test.json')); now = int(time.time() * 1000)
def sub(k, c): L = {'c': c, 'sk': 0, 'q': [[i, q[2] if i < c else (q[2] + 1) % 4] for i, q in enumerate(T['s'][k][0])], 'v': 0, 'secs': 400, 'ts': now}; return {'n': 1, 'first': {'c': c, 'ts': now}, 'last': L, 'hist': [{'c': c, 'ts': now}]}
rec = {'uid': '', 'ts': now, 'pts': now, 'run': None, 'p': {'name': '', 'dob': '2003-05-04', 'sex': 'm', 'prov': 'Punjab', 'dist': 'Lahore', 'q': [], 'edu': [{'l': 16, 'f': 'com', 'd': 1}], 'jobs': [], 'exp': 0, 'reg': [], 'hrs': 14, 'minb': -1},
       't': {k: sub(k, c) for k, c in dict(en=8, ur=7, **{'is': 9}, ps=6, ca=4, gk=6, sc=5, ma=3, co=8).items()}}
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={'width': 364, 'height': 900}, device_scale_factor=3, service_workers='block'); pg = c.new_page()
    pg.goto('http://localhost:8765/privacy.html'); pg.evaluate("r=>localStorage.setItem('jj_career',r)", json.dumps(rec)); pg.goto('http://localhost:8765/career.html#report'); pg.wait_for_selector('.cpplan', timeout=60000)
    pg.add_style_tag(content='header,.appbar,.notice,.fbfloat{display:none!important}#cpview h2:first-child{margin-top:0}'); pg.wait_for_timeout(600)
    pg.evaluate("document.querySelector('#cpview h2').textContent='Your skills report'")
    y = pg.evaluate("document.querySelector('.cptabs').getBoundingClientRect().top+scrollY-22"); pg.screenshot(path='shot.png', full_page=True, clip={'x': 0, 'y': y, 'width': 364, 'height': 620})
    q = b.new_page(viewport={'width': 1080, 'height': 3400}); q.goto('file:///tmp/cad/poster.html'); q.wait_for_timeout(1200)
    for i in ('feed', 'story'): q.locator('#' + i).screenshot(path=i + '.png'); Image.open(i + '.png').convert('RGB').save(f'career-ad-{i}.jpg', quality=92)
