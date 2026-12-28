import asyncio, json, re
from playwright.async_api import async_playwright

BASE = 'http://localhost:8765/'
FMT = json.load(open('/home/claude/justujuu/public/data/gre-formats.json'))['items']
RES = []


def check(name, ok, ev=''):
    RES.append((name, bool(ok), ev))
    print(('PASS ' if ok else 'FAIL ') + name + (' :: ' + str(ev) if ev else ''), flush=True)


SSE = ''.join('event: content_block_delta\ndata: ' + json.dumps({'type': 'content_block_delta', 'delta': {'type': 'text_delta', 'text': ch}}) + '\n\n'
              for ch in [json.dumps({'scores': [{'criterion': 'Position and the task instruction', 'score': 1.5, 'max': 2, 'comment': 'Clear.'},
                                                 {'criterion': 'Development', 'score': 1, 'max': 2, 'comment': 'Needs examples.'},
                                                 {'criterion': 'Organisation', 'score': 0.5, 'max': 1, 'comment': 'OK.'},
                                                 {'criterion': 'Language', 'score': 0.5, 'max': 1, 'comment': 'OK.'}],
                                      'summary': 'A fair essay.', 'strengths': ['clear thesis'], 'improvements': ['add examples'], 'errors': [], 'better': ''})[i:i + 40] for i in range(0, 900, 40)])


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width': 360, 'height': 740}, is_mobile=True, has_touch=True)
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        # ---------- 5 critical reasoning module
        await pg.goto(BASE + 'gre.html')
        check('5 GRE hub has a Critical reasoning tool', await pg.locator('a.gtool[href="gre/practice.html?set=arg"]').count() == 1)
        await pg.goto(BASE + 'gre/critical-reasoning.html')
        check('5 critical reasoning chapter links its practice set', await pg.locator('a[href="practice.html?set=arg"]').count() >= 1)
        await pg.goto(BASE + 'gre/practice.html?set=arg'); await pg.wait_for_selector('[data-go]')
        pressed = await pg.locator('[data-set="arg"][aria-pressed="true"]').inner_text()
        check('5 practice page opens on Critical reasoning', 'Critical reasoning' in pressed and 'soon' not in pressed, pressed)
        await pg.click('[data-go]'); await pg.wait_for_selector('[data-qbox] .gq')
        stem = await pg.inner_text('[data-qbox]')
        check('5 a critical reasoning question is shown', len(stem) > 80, stem[:100].replace('\n', ' '))
        # answer 3 (first right if we can find it), skip the rest; learn mode
        n = 0; ids = []
        for i in range(10):
            s0 = (await pg.inner_text('.gstem'))[:60]
            it = next((x for x in FMT if x['cat'] == 'arg' and x['s'].replace('<b>', '').replace('</b>', '')[:30] in s0.replace('\n', ' ')), None)
            ids.append(it['id'] if it else None)
            if i < 3 and it:
                await pg.click(f'.gopt[data-o="{it["a"][0]}"]'); n += 1
            await pg.click('[data-check]'); await pg.click('[data-nxt]')
        await pg.wait_for_selector('.gres')
        rt = await pg.inner_text('.gres')
        check('1 practice result shows right, wrong and skipped', 'RIGHT' in rt.upper() and 'WRONG' in rt.upper() and 'SKIPPED' in rt.upper() and 'Accuracy on the 3 questions you answered: 100%' in rt, rt[:160].replace('\n', ' '))
        P = await pg.evaluate("JSON.parse(localStorage.getItem('jj_gre_p'))")
        pr = P['prac'][-1]
        check('1/4 practice record keeps right/wrong/skipped; time over answered only', (pr['c'], pr['w'], pr['s']) == (3, 0, 7), pr)
        sk = [i for i in ids[3:] if i]
        check('2 skipped practice questions are not mistakes', not any(i in P['miss'] for i in sk) and all(P['att'][i][8] >= 1 and P['att'][i][3] == 0 for i in sk), len(sk))
        rv = await pg.locator('.grev.skip').count()
        check('2 review marks skipped questions as skipped, not wrong', rv == 7, rv)
        # ---------- 6 one question per template family in a set
        await pg.goto(BASE + 'gre/practice.html?set=ne'); await pg.click('[data-v="20"]'); await pg.click('[data-go]'); await pg.wait_for_selector('[data-qbox] .gq')
        fams = []
        for i in range(20):
            s0 = (await pg.inner_text('.gstem'))[:50]
            it = next((x for x in FMT if x['t'] == 'ne' and x['s'][:30] == s0[:30]), None)
            if it and it.get('fam'): fams.append(it['fam'])
            await pg.click('[data-check]'); await pg.click('[data-nxt]')
            if await pg.locator('.gres').count(): break
        check('6 a 20-question set never repeats a number template', len(fams) == len(set(fams)), f'{len(fams)} template questions, {len(set(fams))} families')
        # ---------- 8 notation: superscripts drawn with <sup>
        sup = next(x for x in FMT if 'ˣ' in x['s'])
        await pg.goto(BASE + 'gre/practice.html?set=' + ('ps' if sup['m'] == 'Q' else 'mixV'))
        html = await pg.evaluate("""() => { const it = %s; const d = document.createElement('div'); return window.JJGRE.math(it.s.replace(/&/g,'&amp;').replace(/</g,'&lt;')); }""" % json.dumps(sup))
        check('8 Unicode powers become <sup> (e.g. 2ˣ⁺³)', '<sup>' in html and 'ˣ' not in html, re.search(r'.{0,12}<sup>[^<]*</sup>.{0,6}', html).group(0))
        await pg.goto(BASE + 'gre/algebra.html')
        cnt = await pg.evaluate("[document.querySelectorAll('article.notes sup').length, /[²³⁴ˣ]/.test(document.querySelector('article.notes').textContent)]")
        check('8 chapter pages draw powers with <sup> and keep no Unicode powers', cnt[0] > 10 and not cnt[1], cnt)
        # ---------- 8 tables: a data question with a table at 360 px
        tq = next(x for x in FMT if x.get('tbl'))
        await pg.goto(BASE + 'gre/practice.html?set=data'); await pg.click('[data-v="20"]'); await pg.click('[data-go]'); await pg.wait_for_selector('[data-qbox] .gq')
        found = False
        for i in range(20):
            if await pg.locator('.gtbl table').count():
                found = True; break
            await pg.click('[data-check]'); await pg.click('[data-nxt]')
            if await pg.locator('.gres').count(): break
        if found:
            w = await pg.evaluate("[document.documentElement.scrollWidth - innerWidth, document.querySelector('.gtbl').scrollWidth > document.querySelector('.gtbl').clientWidth ? 'table scrolls in its box' : 'table fits']")
            await pg.screenshot(path='/tmp/gretech/table_360.png')
            check('8 a data table never widens the page at 360 px', w[0] <= 0, w)
        else:
            check('8 a data table never widens the page at 360 px', False, 'no table met in 20 questions')
        # ---------- 9 writing studio: autosave, word count, rubric, AI feedback (service mocked)
        await pg.route('**/api/essay-feedback', lambda r: r.fulfill(status=200, content_type='application/json', body='{"on":true}') if r.request.method == 'GET'
                       else r.fulfill(status=200, content_type='text/event-stream', body=SSE))
        await pg.goto(BASE + 'gre/writing.html'); await pg.wait_for_selector('[data-p]')
        await pg.click('[data-p]'); await pg.wait_for_selector('.gessay')
        essay = 'Technology helps students. ' * 40
        await pg.fill('.gessay', essay); await pg.dispatch_event('.gessay', 'input'); await pg.wait_for_timeout(1300)
        wc = await pg.inner_text('[data-wc]')
        check('9 live word count', wc == '120', wc)
        await pg.reload(); await pg.wait_for_selector('[data-p]')
        lab = await pg.locator('[data-p]').first.inner_text()
        await pg.click('[data-p]'); await pg.wait_for_selector('.gessay')
        kept = await pg.input_value('.gessay')
        check('9 draft saved automatically and back after a reload', kept.strip() == essay.strip() and 'draft, 120 words' in lab, lab.split('\n')[-1])
        await pg.click('[data-score]'); await pg.wait_for_selector('.grub')
        for i in range(6): await pg.check(f'[data-c="{i}"]')
        est = await pg.inner_text('[data-est]')
        check('9 rubric self-check gives a level from the ticks', '6 of 8 ticked' in est and 'middle levels' in est, est[:80])
        await pg.click('[data-self] [data-v="4"]')
        await pg.click('[data-ai]'); await pg.wait_for_selector('[data-aiout] h4', timeout=8000)
        ai = await pg.inner_text('[data-aiout]')
        check('9 AI feedback is read from the stream and shown as an estimate', 'Estimated score: 3.5 of 6' in ai and 'not an ETS score' in ai, ai[:90].replace('\n', ' '))
        P = await pg.evaluate("JSON.parse(localStorage.getItem('jj_gre_p'))")
        e = [v for v in P['essays'].values() if v.get('words') == 120][0]
        check('9 essay, self-score and AI estimate saved in the progress record', e.get('self') == 4 and e.get('ai') == 3.5, {k: e[k] for k in ('words', 'self', 'ai')})
        # AI off: the button is hidden
        await pg.unroute('**/api/essay-feedback')
        await pg.goto(BASE + 'gre/writing.html'); await pg.wait_for_selector('[data-p]'); await pg.click('[data-p]'); await pg.click('[data-score]')
        check('9 with AI marking switched off, no AI button is shown', await pg.locator('[data-ai]').count() == 0)
        # simulator essay autosave
        await pg.goto(BASE + 'gre/simulator.html?mock=3'); await pg.wait_for_selector('[data-start]')
        if await pg.locator('[data-discard]').count(): await pg.click('[data-discard]')
        await pg.click('[data-start]'); await pg.click('[data-begin]'); await pg.wait_for_selector('.gessay')
        await pg.fill('.gessay', 'one two three four five'); await pg.dispatch_event('.gessay', 'input'); await pg.wait_for_timeout(2400)
        await pg.reload(); await pg.click('[data-resume]'); await pg.wait_for_selector('.gessay')
        check('9 simulator essay kept after a reload, with its word count', await pg.input_value('.gessay') == 'one two three four five' and await pg.inner_text('[data-wc]') == '5')
        await pg.click('[data-next]'); await pg.click('.gask [data-y]'); await pg.wait_for_selector('[data-begin]')
        # ---------- 3 sync: browser copy + account copy merged, not overwritten
        await pg.goto(BASE + 'gre/my-progress.html'); await pg.wait_for_selector('.gstats')
        out = await pg.evaluate("""async () => {
          const J = window.JJ; let remote = {v: 2, sims: [{ts: 111, mock: 7, title: 'Mock test 7', V: [20, 27], Q: [18, 27], Vx: [20, 5, 2], Qx: [18, 6, 3], route: {V: 'hard', Q: 'std'}, words: 0}],
            prac: [], att: {'Gremote': [1, Date.now() + 5000, 50, 1, 1, 'alg', 2, 'Q', 0]}, miss: {}, essays: {}, plan: {'p8-w1-0': [1, Date.now() + 5000]}, ts: Date.now() + 5000};
          J.Store = {user: {uid: 'test'}, greLoad: async () => JSON.parse(JSON.stringify(remote)), greSave: async p => { remote = JSON.parse(JSON.stringify(p)); }, onAuth: () => {}};
          const P = window.JJGRE.P(); P.att['Glocal'] = [0, Date.now(), 40, 1, 0, 'geo', 2, 'Q', 0];
          window.JJGRE.save();   // a save on this device: after 1.5 s push() reads the account copy, merges and writes
          await new Promise(r => setTimeout(r, 2600));
          return {remoteSims: remote.sims.map(s => s.mock), remoteAtt: Object.keys(remote.att).filter(k => k === 'Gremote' || k === 'Glocal'), plan: Object.keys(remote.plan),
                  local: Object.keys(JSON.parse(localStorage.getItem('jj_gre_p')).att).filter(k => k === 'Gremote' || k === 'Glocal')};
        }""")
        check('3c account copy keeps both devices’ work (merge, not overwrite)', 7 in out['remoteSims'] and set(out['remoteAtt']) >= {'Gremote', 'Glocal'} and 'p8-w1-0' in out['plan'], out)
        check('3c browser copy receives the other device’s work', set(out['local']) == {'Gremote', 'Glocal'}, out['local'])
        txt = await pg.inner_text('#greprogress')
        check('3c progress page redraws with the merged mock (Mock test 7)', 'Mock test 7' in txt)
        # two tabs of the progress record: a save in tab B arrives in tab A without a reload
        pgB = await ctx.new_page(); await pgB.goto(BASE + 'gre/practice.html'); await pgB.wait_for_selector('[data-go]')
        await pgB.evaluate("""() => { const P = JSON.parse(localStorage.getItem('jj_gre_p')); P.att['Gtab'] = [1, Date.now(), 30, 1, 1, 'tc', 2, 'V', 0]; P.ts = Date.now(); localStorage.setItem('jj_gre_p', JSON.stringify(P)); }""")
        await pg.wait_for_timeout(500)
        has = await pg.evaluate("'Gtab' in window.JJGRE.P().att")
        check('3d a save in another tab reaches this tab at once (storage event)', has)
        # unfinished mock shared through the progress record
        P = await pg.evaluate("JSON.parse(localStorage.getItem('jj_gre_p'))")
        check('3b unfinished mock saved into the progress record at a section boundary', bool(P.get('run') and P['run'].get('S') and P['run']['S']['mock'] == 3), (P.get('run') or {}).get('S', {}).get('stage'))
        # a second device: fresh browser context with only the progress record (as if loaded from the account)
        ctx2 = await b.new_context(viewport={'width': 360, 'height': 740})
        q = await ctx2.new_page(); await q.goto(BASE + 'gre/practice.html')
        await q.evaluate("p => localStorage.setItem('jj_gre_p', JSON.stringify(p))", P)
        await q.goto(BASE + 'gre/simulator.html'); await q.wait_for_selector('.gsimintro')
        it = await q.inner_text('.gsimintro')
        check('3b another device offers to resume the unfinished mock', 'unfinished test (saved from another device or tab)' in it and 'Mock Test 3' in it.replace('Mock test', 'Mock Test'), it[:110].replace('\n', ' '))
        await q.click('[data-resume]'); await q.wait_for_selector('[data-begin], [data-qbox]')
        check('3b it resumes at the same section', 'Section 2 of 5' in await q.inner_text('#gresim'))
        await ctx2.close()
        # ---------- diagnostic: skipped questions not weaknesses
        await pg.goto(BASE + 'gre/diagnostic.html'); await pg.click('#gdgo')
        names = await pg.evaluate("[...new Set([...document.querySelectorAll('#gdform input[type=radio]')].map(x => x.name))]")
        for nm in names[:4]: await pg.check(f'input[name="{nm}"] >> nth=0')
        await pg.click('#gdform [type=submit]'); await pg.click('#gdform [type=submit]'); await pg.wait_for_selector('#gdreport h2')
        rep = await pg.inner_text('#gdreport')
        check('2 diagnostic: skipped questions shown apart, untried areas "Not judged", not weak', 'Skipped' in rep and 'Not judged' in rep and 'You skipped 28 questions' in rep, re.search(r'Work on first:[^\n]*', rep).group(0)[:120])
        # ---------- 10 mobile: every GRE tool page, no sideways scroll, no errors
        for u in ['gre.html', 'gre/diagnostic.html', 'gre/simulator.html', 'gre/practice.html', 'gre/writing.html', 'gre/my-progress.html', 'gre/study-plan.html',
                  'gre/critical-reasoning.html', 'gre/hard-maths.html', 'gre/data-and-maths-3.html', 'gre/verbal-bank-5.html', 'gre/mock-test-9.html', 'gre/planner-and-formulas.html',
                  'gre-preparation-pakistan.html', 'mcqs/gre-practice/critical-reasoning-arguments.html']:
            r = await pg.goto(BASE + u); await pg.wait_for_timeout(500)
            ov = await pg.evaluate("document.documentElement.scrollWidth - innerWidth")
            check(f'10 {u} loads ({r.status}) with no sideways scroll at 360 px', r.status == 200 and ov <= 0, ov)
        # every link on the hub works
        await pg.goto(BASE + 'gre.html')
        links = await pg.evaluate("[...new Set([...document.querySelectorAll('main a[href]')].map(a => a.getAttribute('href')).filter(h => !/^(https?:|#|mailto:|javascript:)/.test(h)))]")
        bad = []
        for h in links:
            r = await pg.request.get(BASE + h.split('#')[0].split('?')[0])
            if r.status != 200: bad.append((h, r.status))
        check(f'10 every link on the GRE hub opens ({len(links)} links)', not bad, bad[:5])
        check('10 no JavaScript errors on these pages', not errs, errs[:3])
        await b.close()
    json.dump(RES, open('/tmp/gretech/res_more.json', 'w'))
    print(sum(1 for r in RES if r[1]), 'of', len(RES), 'passed')

asyncio.run(main())
