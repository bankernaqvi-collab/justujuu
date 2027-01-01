"""My Career Profile in a real browser, phone width. First: node source/scripts/community_tests/dev.mjs (port 8799); then this file [screenshot folder]."""
import json, sys, os, re, urllib.request
from playwright.sync_api import sync_playwright
B = 'http://localhost:8799'; SH = sys.argv[1] if len(sys.argv) > 1 else ''; res = []
HERE = os.path.dirname(os.path.abspath(__file__)); FB = open(os.path.join(HERE, '..', 'community_tests', 'fakefb.js')).read()
def ctl(**k): return json.load(urllib.request.urlopen(urllib.request.Request(B + '/__ctl', json.dumps(k).encode())))
def ok(n, c, d=''): res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + n + ('' if c else ' :: ' + str(d)[:500]))
TEST = json.load(open(os.path.join(HERE, '..', '..', '..', 'public', 'data', 'career-test.json')))
ok('test data: nine subjects and Ethics, four versions of ten, no question twice', len(TEST['s']) == 10 and all(len(v) == 4 and all(len(x) == 10 for x in v) and len({(q[0], q[1][q[2]]) for x in v for q in x}) == 40 for v in TEST['s'].values()))
with sync_playwright() as p:
    br = p.chromium.launch(); errs = []
    def who(u=None, w=360):
        c = br.new_context(viewport={'width': w, 'height': 780}, service_workers='block')
        def rt(r):
            x = r.request.url
            if x.startswith(B): r.continue_()
            elif 'firebasejs' in x: r.fulfill(status=200, content_type='text/javascript', headers={'access-control-allow-origin': '*'}, body=FB)
            else: r.abort()
        c.route('**/*', rt); pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
        if u: as_user(pg, u)
        return pg
    def as_user(pg, u):
        ctl(user={'uid': u, 'token': {'email': u + '@x.com', 'email_verified': True}})
        pg.goto(B + '/privacy'); pg.evaluate("u=>localStorage.setItem('fakeuser',JSON.stringify({uid:u,name:'Test '+u,email:u+'@x.com'}))", u)
    wide = lambda pg: pg.evaluate('document.documentElement.scrollWidth-innerWidth')
    def shot(pg, n):
        if SH: pg.screenshot(path=f'{SH}/c_{n}.png', full_page=True)
    def form(pg, prov='Punjab', dist='Lahore', dob='2004-03-02', sex='m', minority=False):
        pg.fill('[name=name]', 'Ahmed Ali'); pg.fill('[name=dob]', dob); pg.select_option('[name=sex]', sex); pg.select_option('[name=prov]', prov); pg.select_option('[name=dist]', dist)
        r = pg.locator('[data-edu]').first; r.locator('[data-e=l]').select_option('10'); r.locator('[data-e=f]').select_option('matsci'); r.locator('[data-e=d]').select_option('1')
        pg.click('[data-add=edu]'); r = pg.locator('[data-edu]').nth(1); r.locator('[data-e=l]').select_option('16'); r.locator('[data-e=f]').select_option('com'); r.locator('[data-e=d]').select_option('1')
        pg.click('[data-add=exp]'); pg.locator('[data-exp] [data-e=w]').first.fill('Accounts assistant'); pg.locator('[data-exp] [data-e=n]').first.fill('3')
        if minority: pg.check('[value=minority]')
        pg.fill('[name=ft]', '5'); pg.fill('[name=inch]', '9'); pg.click('#cpf [type=submit]')
    def subject(pg, k, right, skip=0):
        for i in range(10):
            pg.wait_for_function('n=>document.querySelector(".cptop span").textContent.startsWith("Question "+n+" ")', arg=i + 1)
            r = json.loads(pg.evaluate("localStorage.getItem('jj_career')"))['run']; q = TEST['s'][k][r['v']][r['ids'][i]]
            if i < 10 - skip: pg.click(f'[data-o="{q[2] if i < right else (q[2] + 1) % 4}"]')
            elif i < 9: pg.click('[data-n]')
        pg.click('[data-f]')
        if skip: pg.click('[data-f]')
        pg.wait_for_selector('#cpres')
    ctl(reset=1); ctl(put={'staff/u_boss': {'name': 'Justujuu'}})
    # ---- a visitor without an account
    v = who(); v.goto(B + '/career'); v.wait_for_selector('#cpf'); ok('visitor: the form opens, no sideways scroll', wide(v) <= 0, wide(v)); shot(v, 'form')
    v.click('#cpf [type=submit]'); ok('an empty form says what is missing', 'date of birth' in v.inner_text('.cperr') and 'qualification' in v.inner_text('.cperr'), v.inner_text('.cperr'))
    form(v); v.wait_for_selector('.cpsubs'); ok('after the details: the test, with Islamic Studies', v.locator('.cpsub').count() == 9 and 'Islamic Studies' in v.inner_text('.cpsubs') and 'Ethics' not in v.inner_text('.cpsubs')); shot(v, 'test')
    v.click('[data-go=en]'); v.wait_for_selector('.cpq'); ok('question screen fits the phone', wide(v) <= 0); shot(v, 'question')
    v.click('[data-o="0"]'); v.wait_for_timeout(400); v.click('[data-n]'); v.reload(); v.wait_for_selector('.cptop'); ok('an unfinished subject goes on after a reload', 'Question 3' in v.inner_text('.cptop'), v.inner_text('.cptop'))
    v.click('[data-b]'); v.click('[data-b]'); ok('the answer given is kept', v.locator('[data-o="0"]').get_attribute('aria-checked') == 'true'); subject(v, 'en', 3, 2)
    ok('result: 3 of 10, weak, with the answers', '3 of 10' in v.inner_text('#cpres') and 'Weak' in v.inner_text('#cpres') and v.locator('.cprev li').count() == 10 and 'Not answered' in v.inner_text('.cprev')); shot(v, 'result')
    for k, n in (('ur', 8), ('is', 9), ('ps', 6), ('ca', 4), ('gk', 7), ('sc', 5), ('ma', 10), ('co', 2)):
        v.click('[data-x]'); v.wait_for_selector('.cptop'); subject(v, k, n)
    v.click('[data-rep]'); v.wait_for_selector('.cpplan'); t = v.inner_text('#cpview'); shot(v, 'report')
    ok('report: total, 4 strong, 2 average, 3 weak', '54/90' in t and [v.locator('.stat b').nth(i).inner_text() for i in (1, 2, 3)] == ['4', '2', '3'], t[:300])
    ok('the weakest subject comes first', v.locator('.cpplan li').first.inner_text().startswith('Computer'), v.locator('.cpplan li').first.inner_text()[:60])
    hrs = v.locator('.cph').all_inner_texts(); mins = [int((re.search(r'(\d+) h', h) or [0, 0])[1]) * 60 + int((re.search(r'(\d+) min', h) or [0, 0])[1]) for h in hrs]; ok('the hours add up to about the 14 given, weak more than strong', 750 <= sum(mins) <= 930 and mins[0] > mins[-1], hrs)
    bad = [h for h in v.eval_on_selector_all('#cpview a', 'a=>a.map(x=>x.getAttribute("href"))') if not os.path.exists(os.path.join(HERE, '../../../public', h.split('#')[0]))]; ok('every link of the report opens a page', not bad, bad)
    v.click('[data-j]'); v.wait_for_selector('.cpjob'); t = v.inner_text('#cpview'); ok('jobs: a commerce graduate gets Bank of Khyber and accounts posts; why others do not fit', 'Bank of Khyber' in t and 'Accounts' in t and v.locator('.cpno li').count() > 3 and wide(v) <= 0); shot(v, 'jobs')
    bad = [h for h in v.eval_on_selector_all('#cpview a', 'a=>a.map(x=>x.getAttribute("href"))') if h.startswith('govt-jobs.html#') and f'id="{h.split("#")[1]}"' not in open(os.path.join(HERE, '../../../public/govt-jobs.html')).read()]; ok('every job link finds its card', not bad, bad)
    # ---- the visitor registers from the email button
    v.click('[data-mail=login]'); v.wait_for_url('**/login*'); as_user(v, 'u_ali'); v.goto(B + '/career'); v.wait_for_selector('.cpon'); d = {**ctl(dump='users/')['db'], **ctl(dump='jobalerts')['db']}
    ok('after login: emails on, profile and results in the account', 'jobalerts/u_ali' in d and len(json.loads(d['users/u_ali/career/profile']['j'])['t']) == 9, list(d))
    m = json.loads(d['jobalerts/u_ali']['m']); ok('the copy for emails holds only the matching facts', set(m) == {'dob', 'sex', 'prov', 'dist', 'q', 'edu', 'exp', 'reg', 'lic', 'ty', 'sh', 'ht', 'minb'} and 'Accounts assistant' not in json.dumps(d['jobalerts/u_ali']), m)
    # ---- another phone, same account; then a second student on the first phone
    w = who('u_ali'); w.goto(B + '/career#report'); w.wait_for_selector('.cpplan'); ok('the same report on another device', '54/90' in w.inner_text('#cpview'))
    w.click('[data-tab=test]'); w.click('[data-go=en]'); w.wait_for_selector('.cptop'); r = json.loads(w.evaluate("localStorage.getItem('jj_career')"))['run']; ok('a second test has other questions', r['v'] == 1); subject(w, 'en', 8); w.wait_for_timeout(300)
    w.click('[data-rep]'); w.wait_for_selector('.cpplan'); ok('progress is shown', '▲ 5 since the first test' in w.inner_text('#cpview')); v.reload(); v.click('[data-tab=report]'); v.wait_for_selector('.cpplan'); ok('the first device has the new result too', '59/90' in v.inner_text('#cpview'))
    v.click('[data-tab=profile]'); v.fill('[name=dob]', '1990-01-01'); v.click('#cpf [type=submit]'); v.wait_for_timeout(500); ok('changed details reach the emails', json.loads(ctl(dump='jobalerts')['db']['jobalerts/u_ali']['m'])['dob'] == '1990-01-01')
    v.fill('[name=dob]', '2004-03-02') if v.locator('[name=dob]').count() else (v.click('[data-tab=profile]'), v.fill('[name=dob]', '2004-03-02')); v.click('#cpf [type=submit]'); v.wait_for_timeout(500)
    v.evaluate("localStorage.removeItem('fakeuser')"); v.reload(); v.wait_for_selector('[data-fresh]'); ok('logged out: the profile is not shown', 'Ahmed' not in v.inner_text('#careermount'))
    as_user(v, 'u_sara'); v.goto(B + '/career'); v.wait_for_selector('#cpf'); ok('another student on this phone starts empty', v.input_value('[name=dob]') == '' and 'users/u_sara/career/profile' not in ctl(dump='users/u_sara')['db'])
    form(v, sex='f', minority=True); v.wait_for_selector('.cpsubs'); ok('non-Muslim student: Ethics in place of Islamic Studies', 'Ethics' in v.inner_text('.cpsubs') and 'Islamic Studies' not in v.locator('.cpsub > b').all_inner_texts())
    # ---- the team sends
    b = who('u_boss', 1200); b.goto(B + '/answer-desk'); b.wait_for_selector('[data-career=check]'); b.click('[data-career=check]'); b.wait_for_function('document.querySelector("[data-careermsg]").textContent.includes("asked")'); t = b.inner_text('[data-careermsg]'); ok('desk: one student waits for jobs', '1 student asked' in t and '1 has new' in t, t)
    b.click('[data-career=send]'); b.wait_for_function('document.querySelector("[data-careermsg]").textContent.startsWith("Sent")'); M = ctl()['mails']; ok('one email, to that student only', len(M) == 1 and [x['to'][0]['email'] for x in M[0]['messageVersions']] == ['u_ali@x.com'] and M[0]['messageVersions'][0]['htmlContent'].count('Last date') >= 5, M)
    if SH: open(SH + '/mail.html', 'w').write('<meta charset=utf-8>' + M[0]['messageVersions'][0]['htmlContent'])
    b.click('[data-career=check]'); b.wait_for_function('document.querySelector("[data-careermsg]").textContent.includes("asked")'); t1 = b.inner_text('[data-careermsg]'); sent = ctl(dump='jobsends')['db']['jobsends/u_ali']['ids']; ok('what was sent is recorded', 0 < len(sent) <= 12 and len(set(sent)) == len(sent), sent)
    for _ in range(4):
        if b.locator('[data-career=send]').is_disabled(): break
        b.click('[data-career=send]'); b.wait_for_function('document.querySelector("[data-careermsg]").textContent.startsWith("Sent")'); b.click('[data-career=check]'); b.wait_for_function('document.querySelector("[data-careermsg]").textContent.includes("asked")')
    sent = ctl(dump='jobsends')['db']['jobsends/u_ali']['ids']; ok('further sends bring only new jobs, then nothing', len(set(sent)) == len(sent) and '0 have new' in b.inner_text('[data-careermsg]'), b.inner_text('[data-careermsg]'))
    def post(uid, body):
        import base64; tok = 'x.' + base64.urlsafe_b64encode(json.dumps({'user_id': uid}).encode()).decode().rstrip('=') + '.x'
        try: return urllib.request.urlopen(urllib.request.Request(B + '/api/career-mail', json.dumps(body).encode(), {'authorization': 'Bearer ' + tok})).status
        except urllib.error.HTTPError as e: return e.code
    ok('a student cannot press Send', post('u_ali', {'dry': False}) == 403)
    # ---- stop, and delete the account
    w.goto(B + '/career#jobs'); w.wait_for_selector('.cpon'); w.click('[data-mail="0"]'); w.wait_for_selector('[data-mail="1"]'); ok('stopping the emails deletes the copy', 'jobalerts/u_ali' not in ctl(dump='jobalerts')['db'])
    w.goto(B + '/account'); w.wait_for_selector('#delacc'); w.click('#delacc'); w.click('#delacc'); w.wait_for_timeout(900); ok('deleting the account deletes the profile', 'users/u_ali/career/profile' not in ctl(dump='users/')['db'], list(ctl(dump='users/')['db']))
    # ---- before the owner publishes the new rules, and with no internet to the accounts
    x = who(w=1200); x.goto(B + '/career'); x.wait_for_selector('#cpf'); ok('laptop: no sideways scroll', wide(x) <= 0); shot(x, 'form_wide')
    for pth in ('/', '/govt-jobs', '/job-tests', '/start-more', '/start-exams'):
        x.goto(B + pth); ok(f'{pth}: link to the profile', x.locator('main a[href="career.html"], .app a[href="career.html"], a.atile[href="career.html"]').count() >= 1)
    ok('no script errors', not errs, errs)
print(f'{sum(res)} of {len(res)} passed'); sys.exit(0 if all(res) else 1)
