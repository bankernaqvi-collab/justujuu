"""Checks for the website QA report of 1 January 2027 (GRE diagnostic, automatic advance, search, offline, MDCAT result, feedback, home).
Run after ./build.sh with `python3 -m http.server 8765` in public/. AXE=/path/axe.min.js also runs the accessibility scan of the home page."""
import os, re, json, time
from playwright.sync_api import sync_playwright
U = 'http://localhost:8765/'; ok = bad = 0
def T(n, c, x=''):
    global ok, bad
    if c: ok += 1
    else: bad += 1; print('FAIL', n, x)
with sync_playwright() as p:
    b = p.chromium.launch()
    def ctx(w=360, block=True, **k):
        c = b.new_context(viewport={'width': w, 'height': 740}, **k); c.set_default_timeout(15000)
        if block: c.route('**/*', lambda r: r.continue_() if 'localhost' in r.request.url else r.abort())
        return c
    c = ctx(service_workers='block'); pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    # ---- GRE diagnostic
    def gre(ans):
        pg.goto(U + 'gre/diagnostic.html'); pg.evaluate("localStorage.removeItem('jj_gre_diag')"); pg.reload(); pg.click('#gdgo')
        for n in ans: pg.evaluate(f"document.querySelector('input[name=q{n}]').checked=true")
        pg.click('#gdform button[type=submit]'); pg.click('#gdform button[type=submit]') if pg.is_visible('#gdform') else None
        return pg.inner_text('#gdreport') if pg.is_visible('#gdreport') else ''
    t = gre([]); T('GRE 0: no report', t == '' and 'Insufficient answers' in pg.inner_text('#gdwarn')); T('GRE 0: nothing stored', pg.evaluate("localStorage.getItem('jj_gre_diag')") is None)
    L = re.compile('Beginner|Developing\n|Intermediate|Advanced')
    t = gre([1]); T('GRE 1: no level', not re.search('Beginner|Intermediate|Advanced', t.split('Area by area')[0]) and t.count('Insufficient answers:') == 2, t[:300]); T('GRE 1: no estimate', 'How long will' not in t and not pg.query_selector('#gdtv')); T('GRE 1: no claim', 'no area is weak;' not in t and 'foundations' not in t.split('Your strategy')[0])
    pg.goto(U + 'gre.html'); T('hub: unfinished', 'not finished: 1 of 16' in pg.inner_text('#gdhublast'))
    pg.goto(U + 'gre/diagnostic.html'); pg.click('#gdshow'); pg.click('#gdresume'); T('GRE resume keeps the answer', pg.evaluate("document.querySelectorAll('#gdform input:checked').length") == 1 and pg.is_visible('#gq2'))
    for n in range(2, 33): pg.evaluate(f"document.querySelector('input[name=q{n}]').checked=true")
    pg.click('#gdform button[type=submit]'); t = pg.inner_text('#gdreport'); T('GRE resumed to full', 'weeks' in t and 'Insufficient' not in t)
    t = gre(range(1, 17)); T('GRE one section', t.count('Insufficient answers:') == 1 and '/16' in t and 'How long will' not in t, t[:300])
    t = gre(range(1, 33)); T('GRE both', 'Insufficient' not in t and 'How long will' in t and pg.query_selector('#gdresume') is None)
    pg.goto(U + 'gre/my-progress.html'); pg.wait_for_timeout(500)
    # ---- automatic advance
    pg.goto(U + 'mdcat/diagnostic.html'); pg.wait_for_selector('#testmount button'); 
    pg.click('#testmount >> text=/^10$/') if pg.query_selector('#testmount >> text=/^10$/') else None
    pg.click('#testmount .btn.red'); pg.wait_for_selector('.opt')
    st = lambda: pg.inner_text('.tbar [role=status]').split(' of')[0]
    pg.click('.opt >> nth=0'); pg.wait_for_timeout(600); T('advance still works', st() == 'Question 2', st())
    pg.click('.opt >> nth=1'); pg.click('[data-act=prev]'); pg.wait_for_timeout(1200); T('Previous stays', st() == 'Question 1', st()); T('Q1 kept', pg.get_attribute('.opt >> nth=0', 'aria-pressed') == 'true')
    pg.click('[data-act=next]'); T('Q2 kept', pg.get_attribute('.opt >> nth=1', 'aria-pressed') == 'true')
    pg.click('.opt >> nth=2'); pg.click('[data-act=next]'); pg.wait_for_timeout(900); T('Next moves one', st() == 'Question 3', st())
    pg.click('.opt >> nth=2'); pg.click('[data-auto]'); pg.wait_for_timeout(900); T('switch off cancels', st() == 'Question 3', st()); pg.click('[data-auto]')
    pg.click('summary:has-text("Jump to a question")'); pg.evaluate("document.querySelector('.opt').click();document.querySelector('[data-go=\"7\"]').click()"); pg.wait_for_timeout(900); T('jump stays', st() == 'Question 8', st())
    pg.evaluate("document.querySelector('.opt').click();document.querySelectorAll('.opt')[2].click()"); pg.wait_for_timeout(900); T('two quick answers: one step', st() == 'Question 9', st())
    pg.evaluate("document.querySelector('.opt').click();document.querySelector('[data-act=submit]').click()"); pg.wait_for_timeout(900); T('submit not disturbed', st() == 'Question 9'); pg.click('[data-act=yes]')
    pg.wait_for_selector('.mdan'); t = pg.inner_text('[data-mdw]'); T('raw and weighted together', 'Raw result' in t and 'of 180' in t, t); n0 = pg.evaluate("JSON.parse(localStorage.jj_md_p).h.length")
    # ---- MDCAT result when the unit list cannot load
    pg.route('**/mdcat-units.json*', lambda r: r.abort()); pg.goto(U + 'mdcat/diagnostic.html'); pg.wait_for_selector('#testmount .btn.red'); pg.click('#testmount .btn.red'); pg.wait_for_selector('.opt'); pg.click('.opt >> nth=0'); pg.wait_for_timeout(500)
    pg.click('[data-act=submit]'); pg.click('[data-act=yes]'); pg.wait_for_selector('[data-mdretry]'); T('raw stays', 'Raw result' in pg.inner_text('[data-mdw]'))
    pg.unroute('**/mdcat-units.json*'); pg.click('[data-mdretry]'); pg.wait_for_selector('text=Study these units next'); T('retry works, stored once', pg.evaluate("JSON.parse(localStorage.jj_md_p).h.length") == n0 + 1); T('one analysis box', len(pg.query_selector_all('.mdan')) == 1); T('units stored after retry', pg.evaluate("Object.keys(JSON.parse(localStorage.jj_md_p).h[0].un).length") > 5)
    # ---- search
    req = []; pg.on('request', lambda r: req.append(r.url))
    def S(q, extra=''):
        req.clear(); pg.goto(U + 'search.html?q=' + q + extra); pg.wait_for_function("!/Searching (notes|the questions)/.test(document.querySelector('#sres').innerText)", timeout=40000); return pg.inner_text('#sres')
    t = S('Indus Waters Treaty'); T('search both', 'MCQs' in t and 'Notes, papers' in t)
    t = S('criminlogy'); T('spelling', 'Showing results for criminology' in t, t[:200]); t = S('جرم'); T('Urdu word', 'Showing results for crime' in t and 'MCQs' in t, t[:200])
    t = S('zzqqxx'); T('no match', 'Nothing found' in t)
    t = S('probation', '&s=criminology-for-css'); pg.wait_for_timeout(1500); T('subject search is small', any('search/criminology-for-css.json' in x for x in req) , [x for x in req if 'data/' in x]); T('subject search result', 'male offender' in pg.inner_text('#sres') or 'Probation of Offenders' in pg.inner_text('#sres'))
    qi = re.search(r'JJ-[0-9A-Z]{11}', pg.inner_text('#sres')).group(0); T('exact ID', qi in S(qi) and 'MCQs (1)' in pg.inner_text('#sres')); T('QA question ID kept', 'section 392' in S('JJ-1Q3QHFH6VQP'))
    pg.route('**/search-mcq.json', lambda r: r.abort()); t = S('Indus'); T('pages stay when MCQs fail', 'Notes, papers' in t and 'Try again' in t); pg.unroute('**/search-mcq.json'); pg.click('[data-sagain]'); pg.wait_for_selector('#shits .hit'); T('try again works', True)
    pg.add_init_script("Object.defineProperty(navigator,'connection',{value:{saveData:true,effectiveType:'3g'}})"); t = S('Indus'); T('slow: whole bank not loaded', 'Search all the questions' in t and not any('search-mcq' in x for x in req)); pg.click('[data-sall]'); pg.wait_for_selector('#shits .hit'); T('slow: on request', True)
    # ---- law, feedback, home
    pg.goto(U + 'mcqs/criminology-for-css/the-criminal-justice-system-notes.html'); t = pg.inner_text('article.notes'); T('notes: women', 'only where the offence is punishable with death' in t and 'repealed it in the provinces' in t)
    for h, hid in [('#private', True), ('', False), ('#copyright', True)]:
        pg.goto('about:blank'); pg.goto(U + 'feedback.html' + h); T('feedback ' + h, all(pg.is_hidden(s) == hid for s in ['[name=section]', '[name=rating]', '[name=may_publish]']) and pg.is_visible('[name=reply_email]') == hid)
    for w in (360, 390, 1366):
        pg.set_viewport_size({'width': w, 'height': 740}); pg.goto(U); y = pg.evaluate("[...document.querySelectorAll('.exnav a')].map(a=>a.getBoundingClientRect().bottom)"); T(f'home {w}: exams in the first screen', max(y) < 560, max(y)); print('home', w, 'exam buttons end at', round(max(y)), 'px'); T(f'home {w}: no sideways scroll', pg.evaluate('document.documentElement.scrollWidth<=innerWidth'))
        pg.screenshot(path=f'/tmp/home{w}.png')
    if os.environ.get('AXE'):
        pg.set_viewport_size({'width': 390, 'height': 740}); 
        for u in ['', 'search.html?q=indus', 'feedback.html', 'gre/diagnostic.html']:
            pg.goto(U + u); pg.wait_for_timeout(800); pg.add_script_tag(path=os.environ['AXE'])
            r = pg.evaluate("axe.run(document,{resultTypes:['violations','incomplete']}).then(r=>({v:r.violations.map(x=>[x.id,x.impact,x.nodes.slice(0,3).map(n=>n.html.slice(0,140))]),i:r.incomplete.map(x=>[x.id,x.nodes.length])}))"); print('axe', u or 'home', json.dumps(r, ensure_ascii=False))
    T('no page errors', not errs, errs[:3]); c.close()
    # ---- offline (fresh storage)
    c = ctx(390, False); c.route('**/*', lambda r: r.continue_() if 'localhost' in r.request.url else r.abort()); pg = c.new_page(); pg.goto(U + 'app.html')
    pg.wait_for_function("/✓ Ready offline/.test(document.querySelector('[data-offline-ready]').textContent)", timeout=60000); T('app page says ready', True)
    pg.goto(U + 'pms-gk.html'); pg.click('[data-offline-pack]'); pg.wait_for_function("/✓ Ready offline|Not complete/.test(document.querySelector('[data-offline-status]').textContent)", timeout=120000); T('pack verified', 'Ready offline' in pg.inner_text('[data-offline-status]'), pg.inner_text('[data-offline-status]'))
    c.set_offline(True)
    for u in ['', 'css-corner.html', 'pms-gk.html', 'start.html']:
        pg.goto(U + u); T('offline ' + (u or 'home'), 'You are offline' not in pg.inner_text('h1, .atop') and pg.evaluate("getComputedStyle(document.body).fontFamily.length>0"))
    pg.goto(U + 'exams/ppsc-pms-general-knowledge.html'); pg.wait_for_selector('#exammount .btn.red, #testmount .btn.red'); pg.click('#exammount .btn.red, #testmount .btn.red'); pg.wait_for_selector('.opt'); T('offline quiz starts', True)
    pg.goto(U + 'gre/glossary-never-opened.html'); T('unknown page offline', 'You are offline' in pg.inner_text('h1'))
    b.close()
print(ok, 'passed,', bad, 'failed')
