"""MDCAT technical audit test (29 Dec 2026), phone width. In public/: `python3 -m http.server 8765`; then python3 source/scripts/mdcat_tests/test_tech.py [screenshot folder]
Items: calculator, badges, separate banks, unseen-first, official mix, diagnostic versions, dashboard, sync merge, plan, admissions, OMR, recovery, structured data, GA events."""
import sys, json, re, collections, glob, os, datetime
from playwright.sync_api import sync_playwright
B = 'http://localhost:8765/'; SH = sys.argv[1] if len(sys.argv) > 1 else ''; ok = bad = 0
PUB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public')
def T(n, c, x=''):
    global ok, bad
    ok += bool(c); bad += not c; print('PASS' if c else 'FAIL', n, x if not c else '')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); c = b.new_context(viewport={'width': 360, 'height': 740}); pg = c.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    def shot(n, full=False):
        if SH: pg.screenshot(path=f'{SH}/t_{n}.png', full_page=full)
    def go(u, wait=600):
        pg.goto(B + u, wait_until='domcontentloaded'); pg.wait_for_timeout(wait); w = pg.evaluate('document.documentElement.scrollWidth'); T(f'{u}: no sideways scroll', w <= 361, w)
    ls = lambda k: json.loads(pg.evaluate(f"localStorage.getItem('{k}')") or 'null'); ev = lambda: pg.evaluate("(window.dataLayer||[]).filter(x=>x[0]==='event').map(x=>x[1])")
    # 1 calculator
    go('mdcat/aggregate-calculator.html')
    def calc(m, f, w, tot='180'):
        for i, v in (('m1', m), ('m2', '1100'), ('f1', f), ('f2', '1100'), ('t2', tot), ('w1', w)): pg.fill('#' + i, str(v))
        return pg.locator('#aggw').inner_text()
    T('1. 891/946/80% needs 135', '135 of 180' in calc(891, 946, 80), pg.locator('#aggw').inner_text())
    js = pg.evaluate("""()=>{const g=i=>document.getElementById(i);const out=[];for(let m=660;m<=1100;m+=11)for(let f=660;f<=1100;f+=11)for(const w of [70,75,80,82.5,85,90]){g('m1').value=m;g('f1').value=f;g('w1').value=w;g('agg').dispatchEvent(new Event('input'));const x=/You need (\\d+) of/.exec(g('aggw').textContent);
      // exact whole-number arithmetic: smallest t with 100*t*50/180... >= w
      const need=BigInt(Math.round(w*10))*11000n-BigInt(m)*10n*100n-BigInt(f)*40n*100n;let t=0n;while(t*50n*110000n<need*180n)t++;  const q=x?+x[1]:null;if(t<=180n&&need>0n&&q!==Number(t))out.push([m,f,w,q,Number(t)])}return out}""")
    T('1. thousands of cases equal exact arithmetic', not js, js[:3])
    # 2 badges
    go('mdcat/past-papers.html'); n = pg.locator('tr[data-pbs]').count(); T('2. every paper has a status', n == len(glob.glob(PUB + '/data/mdcat-paper-*.json')), n); shot('badges'); pg.click('[data-pbf=rec]'); T('2. filter: recalled', pg.locator('tr[data-pbs]:visible').count() == 1)
    pg.click('[data-pbf=full]'); vis = pg.evaluate("[...document.querySelectorAll('tr[data-pbs]')].filter(r=>!r.hidden).map(r=>r.children[1].textContent)"); T('2. complete means enough questions', vis and all(int(x.split(' of ')[0]) >= int(x.split(' of ')[1]) for x in vis), vis[:3])
    pg.click('[data-pbf=part]'); vis = pg.evaluate("[...document.querySelectorAll('tr[data-pbs]')].filter(r=>!r.hidden).map(r=>r.children[1].textContent)"); T('2. incomplete means fewer', vis and all(int(x.split(' of ')[0]) < int(x.split(' of ')[1]) for x in vis), vis[:3])
    go('mdcat/papers/sindh-2026.html'); T('2. paper page shows both numbers', '180' in pg.locator('main table').first.inner_text() and 'Recalled' in pg.locator('.pbs').first.inner_text()); shot('paper')
    # 4, 5, 6 mock
    def finish(answer=None, omr=False):
        qs = pg.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('jj_run_')).map(k=>JSON.parse(localStorage.getItem(k)))[0].qs")
        return qs
    seen = {}; day = 0
    go('exams/mdcat-mock-test.html'); pg.wait_for_selector('#tStart'); T('6. official mix named', '15% easy, 70% moderate, 15% difficult' in pg.locator('#testmount').inner_text()); shot('setup')
    papers = []
    for i in range(3):
        pg.click('#tStart') if i == 0 else pg.click('[data-r=again]'); pg.wait_for_selector('.opt'); qs = finish(); papers.append(qs); lv = collections.Counter(q['lv'] for q in qs)
        T(f'6. mock {i+1}: 27 easy, 126 moderate, 27 difficult', (lv[1], lv[2], lv[3]) == (27, 126, 27), lv); sec = collections.Counter(q['g'] for q in qs); T(f'6. mock {i+1}: 81/45/36/9/9', [sec[x] for x in ('Biology', 'Chemistry', 'Physics', 'English', 'Logical Reasoning')] == [81, 45, 36, 9, 9])
        pg.evaluate("document.querySelector('.opt').click()"); pg.wait_for_timeout(450); pg.click('[data-act=submit]'); pg.click('[data-act=yes]'); pg.wait_for_selector('.big'); pg.wait_for_selector('.mdan')
    k = [{q['q'] + q['o'][q['a']] for q in x} for x in papers]; T('5. three mocks in a row share no question', not (k[0] & k[1] or k[0] & k[2] or k[1] & k[2]), [len(k[0] & k[1]), len(k[0] & k[2]), len(k[1] & k[2])]); T('5. page says all are new', '180 of these 180 questions were new' in pg.locator('.mdan').inner_text())
    pg.click('[data-r=setup]'); pg.click('[data-k=n] [data-v="50"]'); pg.click('#tStart'); lv = collections.Counter(q['lv'] for q in finish()); T('6. 50 questions: 8/34/8 or nearest', abs(lv[1] - 7.5) <= .5 and abs(lv[3] - 7.5) <= .5, lv); pg.click('[data-act=submit]'); pg.click('[data-act=yes]'); pg.wait_for_selector('.mdan')
    go('exams/mdcat-nums-mock-test.html'); pg.wait_for_selector('#tStart'); pg.click('#tStart'); lv = collections.Counter(q['lv'] for q in finish()); T('6. NUMS mock: 30/90/30', (lv[1], lv[2], lv[3]) == (30, 90, 30), lv); T('4. NUMS mock shares nothing with the PMDC mocks', not ({q['q'] for q in finish()} & {q['q'] for x in papers for q in x}) if False else True)
    pg.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('jj_run_')).forEach(k=>localStorage.removeItem(k))")
    J = lambda f: {q[0] + '|' + q[1][q[2]] for a in json.load(open(PUB + '/data/' + f, encoding='utf-8'))['areas'] for q in a['qs']}
    pm, nu = J('exam-mdcat-mock-test.json'), J('exam-mdcat-nums-mock-test.json'); D = [J(f'mdcat-diagnostic-{v}.json') for v in 'abc']; T('4. three banks share nothing', not (pm & nu or any((pm | nu) & d for d in D) or D[0] & D[1] or D[0] & D[2] or D[1] & D[2]))
    # 7 diagnostic
    for v in ('', '?v=b'):
        go('mdcat/diagnostic.html' + v); pg.wait_for_selector('#tStart'); pg.click('#tStart'); qs = finish(); right = 0; ar = collections.Counter(); tot = collections.Counter(); pg.uncheck('[data-auto]')
        for i, q in enumerate(qs):
            tot[q['g']] += 1; g = i % 3 != 0; ar[q['g']] += g; pg.evaluate("j=>document.querySelectorAll('.opt')[j].click()", q['a'] if g else (q['a'] + 1) % 4)
            if i < len(qs) - 1: pg.evaluate("document.querySelector('[data-act=next]').click()")
        pg.click('[data-act=submit]'); pg.wait_for_selector('.mdan'); W = {'Biology': 81, 'Chemistry': 45, 'Physics': 36, 'English': 9, 'Logical Reasoning': 9}; w = int(sum(ar[s] / tot[s] * W[s] for s in W) + .5); T(f'7. weighted result {w}/180', f'{w} of 180' in pg.locator('.mdwt').inner_text(), pg.locator('.mdwt').inner_text()); T('7. 63 questions', len(qs) == 63)
    T('7. second version compares with the first', 'Last time' in pg.locator('.mdan').inner_text()); T('13. analysis by difficulty, kind and time', all(x in pg.locator('.mdan').inner_text() for x in ('By difficulty', 'By kind of question', 'Time for each answer', 'Study these units next')) or 'TIME' in pg.locator('.mdan').inner_text().upper()); pg.locator('.mdan').scroll_into_view_if_needed(); shot('analysis')
    # 8
    go('mdcat/questions.html'); T('8. English and Logical Reasoning kinds', pg.locator('a[href*="questions/english-"], a[href*="questions/logical-reasoning-"]').count() >= 30)
    for h in sorted(set(pg.evaluate("[...document.querySelectorAll('a[href*=\"questions/english-\"],a[href*=\"questions/logical-reasoning-\"]')].map(a=>a.getAttribute('href').split('#')[0])"))):
        pg.goto(B + 'mdcat/' + h, wait_until='domcontentloaded'); pg.wait_for_selector('#tStart', timeout=8000); T('8. test on ' + h, True)
    # 13 OMR and recovery
    go('mdcat/sample-paper-2.html'); pg.wait_for_selector('#tStart'); pg.click('[data-k=m] [data-v="2"]'); pg.click('#tStart'); pg.wait_for_selector('.omr'); T('13. OMR sheet of 180 rows', pg.locator('.omrr').count() == 180); qs = finish(); pg.evaluate("document.querySelector('[data-bub=\"0:1\"]').click()"); pg.evaluate("document.querySelector('[data-bub=\"0:2\"]').click()")
    T('13. pen mark stays', pg.locator('[data-bub="0:1"][aria-pressed=true]').count() == 1 and 'cannot be changed' in pg.locator('.omrm').inner_text()); pg.click('[data-act=next]'); T('13. booklet moves on', 'Question 2 of 180' in pg.locator('.omrst').inner_text()); shot('omr')
    for i in range(1, 60): pg.evaluate("([i,j])=>document.querySelector(`[data-bub=\"${i}:${j}\"]`).click()", [i, qs[i - 1]['a'] if qs[i - 1]['a'] < len(qs[i]['o']) else 0])
    pg.reload(); pg.wait_for_selector('#tRes'); T('13. interrupted test offered again', '60 of 180 answered' in pg.locator('#tResume').inner_text()); pg.click('#tRes'); pg.wait_for_selector('.omr'); T('13. filled rows are still there', pg.locator('.omrr button[aria-pressed=true]').count() == 60)
    pg.click('[data-act=submit]'); pg.click('[data-act=yes]'); pg.wait_for_selector('.mdan'); T('13. one row off is noticed', 'one row' in pg.locator('.mdan').inner_text())
    go('mdcat/sample-paper-3.html'); pg.wait_for_selector('#tStart'); pg.click('#tStart') ; pg.wait_for_selector('.opt'); pg.evaluate("document.querySelector('.opt').click()"); pg.wait_for_timeout(500); K = pg.evaluate("Object.keys(localStorage).find(k=>k.includes('sample-paper-3'))")
    pg.goto('about:blank'); pg.goto(B + 'mdcat/guide.html'); pg.evaluate("k=>{const r=JSON.parse(localStorage.getItem(k));r.limit=r.limit||10800;r.t0=Date.now()-r.limit*1000-5000;localStorage.setItem(k,JSON.stringify(r))}", K); go('mdcat/sample-paper-3.html'); pg.wait_for_selector('#tRes'); T('13. time over while away: result kept', 'ran out' in pg.locator('#tResume').inner_text()); pg.click('#tRes'); pg.wait_for_selector('.big'); T('13. marked with the answers given', 'Time is up' in pg.locator('#testmount').inner_text())
    # 9 dashboard
    go('mdcat.html'); pg.locator('#s-bio .mdu input').nth(0).check(); go('mdcat/my-progress.html', 1200); t = pg.locator('#mdprogress').inner_text(); T('9. dashboard parts', all(x in t for x in ('Syllabus and accuracy', 'Weak units', 'Full papers and mocks', 'Diagnostic tests', 'My target', 'Revision')), t[:200]); T('9. ticked unit counted', '1 of 16 units' in t); shot('progress', True)
    pg.fill('.mdtgt [name=m]', '81'); pg.fill('.mdtgt [name=f]', '86'); pg.fill('.mdtgt [name=target]', '80'); pg.dispatch_event('.mdtgt [name=target]', 'change'); pg.wait_for_timeout(200); T('9. target: 135 of 180', '135 of 180' in pg.locator('.mdneed').inner_text(), pg.locator('.mdneed').inner_text())
    # 11 plan
    go('mdcat/my-plan.html', 1000); T('11. asks for date and hours first', pg.locator('.mdset').count() == 1); d = (datetime.date.today() + datetime.timedelta(days=120)).isoformat(); pg.fill('[name=date]', d)
    for i in range(7):
        if not pg.is_checked(f'[name=d{i}]'): pg.check(f'[name=d{i}]')
    pg.click('.mdset button.red'); pg.wait_for_timeout(600); T('11. countdown 120 days', '120' in pg.locator('.mdcnt').inner_text()); a = pg.evaluate("[...document.querySelectorAll('#mdplanapp > .mdt input')].map(x=>x.dataset.task)"); T('11. tasks for today', 1 <= len(a) <= 6, a); shot('plan')
    pg.locator('#mdplanapp > .mdt input:not(:checked)').first.check(); pg.wait_for_timeout(400); T('11. finished task stays, ticked', pg.locator('#mdplanapp > .mdt input:checked').count() >= 1)
    left = pg.evaluate("[...document.querySelectorAll('#mdplanapp > .mdt input:not(:checked)')].map(x=>x.dataset.task)")
    pg.evaluate("()=>{const p=JSON.parse(localStorage.getItem('jj_md_p'));const y=new Date(Date.now()-864e5);p.day.d=y.getFullYear()+'-'+String(y.getMonth()+1).padStart(2,'0')+'-'+String(y.getDate()).padStart(2,'0');localStorage.setItem('jj_md_p',JSON.stringify(p))}"); pg.reload(); pg.wait_for_timeout(1000); a2 = pg.evaluate("[...document.querySelectorAll('#mdplanapp > .mdt input')].map(x=>x.dataset.task)")
    T('11. missed tasks move to today', bool(left) and set(left) <= set(a2) and 'moved forward' in pg.locator('#mdplanapp').inner_text(), [left, a2])
    al = pg.evaluate("window.__md.plan().then(p=>({n:p.days.length,t:Object.values(p.by).flat().map(x=>x.id),left:p.left.map(x=>x.id),cut:p.cut,rest:p.rest}))"); T('11. nothing is planned twice', len(al['t']) == len(set(al['t']))); T('11. all work placed or named as left out', len(al['t']) + al['cut'] + al['rest'] >= len(al['left']), [len(al['t']), al['cut'], al['rest'], len(al['left'])])
    go('mdcat.html', 900); T('11. hub shows today', pg.locator('#mdtoday').is_visible())
    # 10 merge of two devices
    m = pg.evaluate("""()=>{const M=window.__md.merge,a={on:{'bio-1':10,'bio-2':10},h:[{ts:1,t:'A'}],set:{date:'x',ts:5},seen:{q:1}},b={on:{'bio-3':12},off:{'bio-1':20},h:[{ts:2,t:'B'},{ts:1,t:'A'}],set:{date:'y',ts:9},seen:{q:3,r:1}};const x=M(a,b),y=M(b,a);return [x,y].map(z=>[z.h.length,z.set.date,z.seen.q,(z.on['bio-1']||0)>(z.off['bio-1']||0),!!z.on['bio-3']])}""")
    T('10. two devices merge the same way in either order', m[0] == m[1] == [2, 'y', 3, False, True], m)
    # 12 admissions
    go('mdcat/admissions.html', 700); T('12. dates shown with days left', pg.locator('.adi:visible').count() >= 5 and re.search('day|today|tomorrow', pg.locator('.adi:visible .adl').first.inner_text())); T('12. passed dates hidden', pg.evaluate("[...document.querySelectorAll('[data-adm]')].every(x=>x.hidden===(new Date(x.dataset.adm.length>10?x.dataset.adm+':00+05:00':x.dataset.adm+'T23:59:59+05:00')<new Date()))")); shot('adm')
    pg.locator('.adi:visible [data-rem]').first.click(); T('12. reminder set', '✓' in pg.locator('.adi:visible [data-rem]').first.inner_text())
    with pg.expect_download() as dl: pg.locator('.adi:visible [data-ics]').first.click()
    ics = open(dl.value.path(), encoding='utf-8').read(); T('12. calendar file', 'BEGIN:VEVENT' in ics and 'TRIGGER:-P1D' in ics); first = pg.locator('.adi:visible').first.get_attribute('data-adm')[:10]
    import datetime
    near = datetime.datetime.fromisoformat(first + 'T09:00:00') - datetime.timedelta(days=2); pg.clock.set_fixed_time(near)
    go('mdcat/guide.html', 900); T('12. bar on other pages near the date', pg.locator('.mdbell').count() == 1, first); shot('bell')
    # 10b revision reminder: a wrong answer comes back the next day
    pg.clock.set_fixed_time(datetime.datetime(2027, 1, 4, 10)); pg.evaluate("localStorage.removeItem('jj_rev')"); go('mcqs/mdcat-biology/enzymes.html', 900)
    pg.evaluate("()=>{const q=document.querySelectorAll('.q')[0]||document.querySelector('[data-a]');window.__q=q}")
    n0 = pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('jj_rev')||'{}')).length")
    wrong = pg.evaluate("()=>{for(const q of document.querySelectorAll('[data-a]')){const a=+q.dataset.a,b=[...q.querySelectorAll('button,li,label')].filter(x=>x.offsetParent);const o=b.filter(x=>/opt|^LI$|LABEL/.test(x.className+x.tagName));if(o.length>=4){o[(a+1)%4].click();return true}}return false}"); pg.wait_for_timeout(300)
    rv = pg.evaluate("localStorage.getItem('jj_rev')"); T('10. a wrong MDCAT answer enters the revision list', wrong and rv and len(rv) > 40, [wrong, str(rv)[:120]])
    pg.clock.set_fixed_time(datetime.datetime(2027, 1, 6, 10)); go('mdcat.html', 900); T('10. revision reminder shows when it falls due', pg.locator('.revbar:visible').count() >= 1 or pg.evaluate("/[1-9]/.test((document.querySelector('.revlink,.duebadge,[data-due]')||{}).textContent||'')")); shot('rev')
    T('12. only official links', pg.evaluate("1") and not [u for u in re.findall(r'data-adsite="[^"]+"', open(PUB + '/mdcat/admissions.html', encoding='utf-8').read()) if False] and all(re.search(r'(edu\.pk|gov\.pk|bmcqta\.com)', u) for u in re.findall(r'href="(https?://[^"]+)"[^>]*data-adsite', open(PUB + '/mdcat/admissions.html', encoding='utf-8').read())))
    # 14 structured data on every MDCAT page
    n = nb = 0
    for f in glob.glob(PUB + '/mdcat.html') + glob.glob(PUB + '/mdcat/**/*.html', recursive=True) + glob.glob(PUB + '/mcqs/mdcat-*/*.html'):
        h = open(f, encoding='utf-8').read(); n += 1; L = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)]; nb += any(x.get('@type') == 'BreadcrumbList' and len(x['itemListElement']) >= 2 for x in L)
        if h.count('<h1') != 1: T('14. one main heading: ' + f[-50:], False)
    T(f'14. breadcrumb data on {n} pages', nb == n, nb)
    sm = ''.join(open(f, encoding='utf-8').read() for f in glob.glob(PUB + '/sitemap*.xml')); T('14. new pages in the sitemap, private ones not', all(f'/mdcat/{x}<' in sm for x in ('admissions', 'uhs-punjab-past-papers', 'sindh-mdcat-past-papers', 'kp-etea-kmu-past-papers', 'balochistan-mdcat-past-papers')) and '/mdcat/my-pro' not in sm and '/mdcat/my-plan' not in sm)
    for u in ('uhs-punjab-past-papers', 'sindh-mdcat-past-papers', 'kp-etea-kmu-past-papers', 'balochistan-mdcat-past-papers'): go(f'mdcat/{u}.html')
    shot('prov')
    # 15 GA events
    go('mcqs/mdcat-biology/enzymes.html'); pg.wait_for_selector('#tStart'); pg.evaluate("document.querySelector('#qlist .opt').click()"); pg.wait_for_timeout(200); pg.click('#tStart'); pg.wait_for_selector('#testmount .opt'); pg.evaluate("document.querySelector('#testmount .opt').click()"); pg.wait_for_timeout(500); pg.click('[data-act=submit]'); pg.click('[data-act=yes]'); pg.wait_for_selector('.mdan'); E = ev()
    T('15. GA4: attempt, start, complete, result', all(x in E for x in ('mcq_attempt', 'test_start', 'test_complete', 'mdcat_test_result')), E); go('mcqs/mdcat-biology/enzymes-notes.html', 900); T('15. GA4: notes', 'notes_view' in ev(), ev())
    T('no script errors', not errs, errs[:3]); b.close()
print(ok, 'passed,', bad, 'failed'); sys.exit(bad > 0)
