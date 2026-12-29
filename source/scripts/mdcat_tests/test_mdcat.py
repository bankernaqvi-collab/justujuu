"""MDCAT corner regression test at phone width. Run `python3 -m http.server 8765` in public/, then: python3 source/scripts/mdcat_tests/test_mdcat.py [screenshot folder]"""
import sys, json, re
from playwright.sync_api import sync_playwright
B = 'http://localhost:8765/'; SH = sys.argv[1] if len(sys.argv) > 1 else ''; ok = bad = 0
def T(name, c):
    global ok, bad
    ok += bool(c); bad += not c; print('PASS' if c else 'FAIL', name)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); c = b.new_context(viewport={'width': 360, 'height': 740}); pg = c.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    def go(u, shot=''):
        pg.goto(B + u, wait_until='domcontentloaded'); pg.wait_for_timeout(500)
        w = pg.evaluate('document.documentElement.scrollWidth'); T(f'{u}: no sideways scroll ({w})', w <= 361)
        if SH and shot: pg.screenshot(path=f'{SH}/{shot}.png', full_page=False)
    go('mdcat.html', 'hub'); T('63 units on the hub', pg.locator('.mdu').count() == 63); T('menu tab lit', pg.locator('nav a[aria-current=page]', has_text='MDCAT').count() >= 1)
    if SH: pg.screenshot(path=f'{SH}/hub_full.png', full_page=True)
    pg.locator('#s-bio .mdu input').first.check(); T('next step shown', 'Next:' in pg.locator('#mdnow').inner_text()); pg.reload(); pg.wait_for_timeout(300); T('tick remembered', pg.locator('#s-bio .mdu input').first.is_checked())
    go('mdcat/study-plan.html', 'plan'); T('tick shared with the plan', pg.locator('input[data-mk=bio-1]').first.is_checked())
    for pid in ('p24', 'p12', 'p6'): T(f'{pid} covers all units', pg.evaluate(f"new Set([...document.querySelectorAll('#{pid} input[data-mk]')].map(x=>x.dataset.mk).filter(k=>/^(bio|chem|phy|eng|lr)-\\d+$/.test(k))).size") == 63)
    go('mdcat/guide.html', 'guide'); go('mdcat/past-papers.html', 'papers'); go('mdcat/questions.html'); go('mdcat/sample-papers.html', 'samples'); go('mdcat/quick-revision-physics.html', 'quick')
    go('mdcat/aggregate-calculator.html')
    for i, v in (('m1', '990'), ('f1', '968'), ('t1', '153'), ('w1', '90')): pg.fill('#' + i, v)
    T('aggregate 90/88/85 = 86.70', '86.70%' in pg.locator('#aggo').inner_text()); T('needed marks', '165 of 180' in pg.locator('#aggw').inner_text()); pg.fill('#t1', '200'); T('too many marks refused', 'cannot be more' in pg.locator('#aggn').inner_text())
    def take(url, data, full, answer=.8):
        go(url); d = json.loads(pg.evaluate(f"fetch('{B}data/{data}').then(r=>r.text())")); Q = sorted([(q, a['name']) for a in d['areas'] for q in a['qs']], key=lambda x: x[0][8])
        pg.wait_for_selector('#tStart'); T(f'{url}: full paper offered', str(d['full']) + ' (full paper)' in pg.locator('#testmount').inner_text()); pg.click('#tStart'); pg.wait_for_selector('#testmount .opt')
        pg.uncheck('[data-auto]'); good = 0
        for i, (q, s) in enumerate(Q):
            if i in (0, 1, len(Q) - 1): T(f'{url}: question {i+1} in order', pg.locator('#testmount .qn span[dir]').inner_text().split()[:6] == q[0].split()[:6])
            if i < len(Q) * answer:
                t = q[1][q[2]] if i % 3 else q[1][(q[2] + 1) % len(q[1])]; good += t == q[1][q[2]]
                j = pg.evaluate("t=>[...document.querySelectorAll('#testmount .opt span[dir]')].findIndex(x=>x.textContent===t)", t); pg.evaluate("j=>document.querySelectorAll('#testmount .opt')[j].click()", j)
            if i == 0 and SH: pg.screenshot(path=f'{SH}/q.png')
            if i < len(Q) - 1: pg.evaluate("document.querySelector('#testmount [data-act=next]').click()")
        pg.click('[data-act=submit]')
        if pg.locator('[data-act=yes]').count(): pg.click('[data-act=yes]')
        pg.wait_for_selector('#testmount .big'); T(f'{url}: score {good}/{d["full"]}', pg.locator('#testmount .big').inner_text() == f'{good}/{d["full"]}')
        T(f'{url}: subject analysis', all(s in pg.locator('#testmount').inner_text() for s in {x[1] for x in Q}))
        if SH: pg.screenshot(path=f'{SH}/result.png', full_page=False)
    take('mdcat/papers/punjab-2025.html', 'mdcat-paper-punjab-2025.json', 180); take('mdcat/papers/kp-2022.html', 'mdcat-paper-kp-2022.json', 200); take('mdcat/sample-paper-1.html', 'mdcat-sample-1.json', 180); take('mdcat/diagnostic.html', 'mdcat-diagnostic-a.json', 63, 1)
    go('mdcat/papers/nums-2026.html', 'paper'); T('answers hidden first', not pg.locator('.mpa').first.is_visible()); pg.click('#mpt'); T('answers shown', pg.locator('.mpa').first.is_visible())
    if SH: pg.locator('#read').scroll_into_view_if_needed(); pg.screenshot(path=f'{SH}/read.png')
    rel = pg.goto(B + 'mdcat/questions.html') and pg.locator('.topic a.t').first.get_attribute('href'); go('mdcat/' + rel, 'uq'); pg.wait_for_selector('#tStart'); T('unit test loads', True)
    go('mcqs/mdcat-biology.html', 'subj'); go('mcqs/mdcat-physics/vectors-and-equilibrium-notes.html', 'notes'); pg.wait_for_timeout(500)
    pg.locator('.mdfig img').first.scroll_into_view_if_needed(); pg.wait_for_timeout(700); T('figure loads', pg.evaluate("document.querySelector('.mdfig img').naturalWidth") > 100)
    if SH: pg.screenshot(path=f'{SH}/fig.png')
    # audit of 29 Dec 2026
    go('mdcat/nums.html', 'nums'); go('mdcat/syllabus.html', 'syl'); go('mdcat/questions/english-prepositions.html', 'engq'); go('mdcat/questions/logical-reasoning-series-and-patterns.html'); go('mdcat/quick-revision-english.html', 'qeng'); go('mdcat/quick-revision-logical-reasoning.html')
    take('mdcat/nums-paper-1.html', 'mdcat-nums-paper-1.json', 150); take('mdcat/nums-paper-2.html', 'mdcat-nums-paper-2.json', 50)
    go('mcqs/mdcat-nums-extra/photosynthesis-notes.html', 'photo'); go('mcqs/mdcat-nums-extra/photosynthesis.html'); go('mcqs/mdcat-biology/enzymes.html', 'enz')
    pg.click('[data-tyf=A]'); pg.click('[data-lvf="2"]'); T('kind and level filters work together', pg.evaluate("[...document.querySelectorAll('#qlist .mcq')].filter(m=>m.offsetParent).every(m=>m.dataset.ty==='A'&&m.dataset.lv==='2') && [...document.querySelectorAll('#qlist .mcq')].some(m=>m.offsetParent)"))
    if SH: pg.locator('.lvbar').first.scroll_into_view_if_needed(); pg.screenshot(path=f'{SH}/filter.png')
    go('exams/mdcat-mock-test.html', 'mock'); pg.wait_for_selector('#tStart'); T('mock offers 180', '180 (full mock)' in pg.locator('#testmount').inner_text()); go('exams/mdcat-nums-mock-test.html'); go('index.html', 'home'); go('start-exams.html')
    T('no script errors ' + str(errs[:2]), not errs); b.close()
print(ok, 'passed,', bad, 'failed'); sys.exit(bad > 0)
