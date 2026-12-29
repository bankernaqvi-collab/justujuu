"""GRE technical review (29 Dec 2026, third audit): regression tests on real clocks.
Run: python3 -m http.server 8765 -d public, then python3 source/scripts/gre_tests/test_review.py
Optional: /tmp/gretech/gre_old.js (the engine before this review) shows the timing fault that was corrected."""
import asyncio, json, os, sys, time
from playwright.async_api import async_playwright

BASE = 'http://localhost:8765/'; ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
MOCKS = json.load(open(os.path.join(ROOT, 'public/data/gre-sim.json')))['mocks']; OUT = '/tmp/gretech'; os.makedirs(OUT, exist_ok=True)
OLD = OUT + '/gre_old.js'; RES = []
def check(n, ok, ev=''):
    RES.append((n, bool(ok), str(ev))); print(('PASS ' if ok else 'FAIL ') + n + (f' :: {ev}' if ev != '' else ''), flush=True)
SK, PK = 'jj_gre_sim', 'jj_gre_p'
get = lambda pg, k: pg.evaluate("k => JSON.parse(localStorage.getItem(k) || 'null')", k)
async def seed(pg, **kv):
    await pg.goto(BASE + 'robots.txt')
    await pg.evaluate("o => { localStorage.clear(); for (const k in o) localStorage.setItem(k, JSON.stringify(o[k])); }", kv)
def ans(it, ok=True):
    t = it['t']
    if t == 'ne': return str(it['a']) if ok else '987654'
    if ok: return it['a']
    if t == 'tc': return [(a + 1) % len(it['b'][i]) for i, a in enumerate(it['a'])]
    if t == 'sip': return [(it['a'][0] + 1) % len(it['o'])]
    w = [i for i in range(len(it['o'])) if i not in it['a']]; return w[:max(1, len(it['a']))]
def state(m, si, stage='run', done=None, **sec):
    """a saved, unfinished mock: done = {section index: [answers]}"""
    now = int(time.time() * 1000); secs = []
    for i, k in enumerate(m['order']):
        a = (done or {}).get(i, [])
        secs.append({'key': k, 'mins': m['sec'][k]['mins'], 'var': 'std', 'ans': a, 'mark': [], 'time': [], 'left': m['sec'][k]['mins'] * 60000, 'done': i < si, 'idx': 0, 'started': i <= si})
    secs[si].update(sec)
    return {'mock': m['n'], 'ts': now - 600000, 'showT': True, 'si': si, 'stage': stage, 'secs': secs, 'essay': '', 'at': now}

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        async def ctx(**k):
            c = await b.new_context(viewport={'width': 360, 'height': 740}, service_workers='block', **k)
            await c.route('**/*', lambda r: r.continue_() if 'localhost' in r.request.url else r.abort())
            pg = await c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); return c, pg

        # ---------------------------------------------------------------- 2 response time
        m = MOCKS[0]; its = m['sec'][m['order'][0]]['std']
        q1 = next(i for i, x in enumerate(its) if x['t'] == 'mc')
        async def timed(pg):
            """think 4 s, tap an answer, think 3 s, change it, 1 s, Next: about 8 s in all"""
            await seed(pg, **{SK: state(m, 0, idx=q1)}); await pg.goto(BASE + 'gre/simulator.html'); await pg.click('[data-resume]'); await pg.wait_for_selector('[data-qbox] .gopt')
            t = time.time(); await pg.wait_for_timeout(4000); await pg.click('.gopt[data-o="0"]'); await pg.wait_for_timeout(3000); await pg.click('.gopt[data-o="1"]'); await pg.wait_for_timeout(1000)
            await pg.click('[data-nextq]'); real = time.time() - t
            return real, (await get(pg, SK))['secs'][0]['time'][q1]
        if os.path.exists(OLD):
            c, pg = await ctx(); src = open(OLD).read()
            await c.route('**/gre.js*', lambda r: r.fulfill(body=src, content_type='text/javascript'))
            real, rec = await timed(pg); check('2 BEFORE this review: the fault is reproduced (only the time after the last tap was kept)', rec < 2, f'real {real:.1f} s, recorded {rec:.1f} s'); await c.close()
        c, pg = await ctx(); real, rec = await timed(pg)
        check('2 AFTER: the simulator records the whole time on a question', abs(real - rec) < 0.6, f'real {real:.1f} s, recorded {rec:.1f} s')
        # come back to the question: time adds up; a reload loses at most 2-3 s
        await pg.click('[data-back]'); await pg.wait_for_timeout(5000); await pg.reload(); await pg.click('[data-resume]'); await pg.wait_for_selector('[data-qbox] .gopt'); r2 = (await get(pg, SK))['secs'][0]['time'][q1]
        check('2 going back to a question adds to its time, also across a reload', 4.4 < r2 - rec < 6.5, f'+{r2 - rec:.1f} s of 5 s')
        # numeric entry, the format where each key press counts as an answer
        k = next(i for i, x in enumerate(m['order']) if x[0] == 'Q'); qs = m['sec'][m['order'][k]]['std']; ne = next(i for i, x in enumerate(qs) if x['t'] == 'ne' and '/' not in str(x['a']))
        await seed(pg, **{SK: state(m, k, idx=ne)}); await pg.goto(BASE + 'gre/simulator.html'); await pg.click('[data-resume]'); await pg.wait_for_selector('[data-ne]')
        t = time.time(); await pg.wait_for_timeout(3000); await pg.locator('[data-ne]').first.press_sequentially('125', delay=500); await pg.click('[data-rev]'); real = time.time() - t
        rec = (await get(pg, SK))['secs'][k]['time'][ne]; check('2 numeric entry: typing does not restart the clock', abs(real - rec) < 0.6, f'real {real:.1f} s, recorded {rec:.1f} s')
        # practice, Learn mode
        await seed(pg); await pg.goto(BASE + 'gre/practice.html?set=tc1'); await pg.click('[data-v="5"]'); await pg.click('[data-go]'); await pg.wait_for_selector('.gopt')
        await pg.wait_for_timeout(4000); await pg.click('.gopt[data-o="0"]'); await pg.click('[data-check]'); await pg.wait_for_timeout(5000); await pg.click('[data-nxt]')
        for _ in range(4): await pg.click('[data-check]'); await pg.click('[data-nxt]')
        await pg.wait_for_selector('.gres'); P = await get(pg, PK); pr = P['prac'][-1]
        check('2 practice: 4 s of thinking recorded, 5 s of reading the explanation left out', 3.5 <= pr['time'] <= 5, f"{pr['time']} s for 1 answered, {pr['s']} skipped")
        a = [x for x in P['att'].values() if x[3]][0]; check('2 progress keeps the time with one decimal and the number of timed attempts', 3.8 <= a[2] <= 5 and a[9] == 1, a)
        txt = await pg.inner_text('.gres'); check('2 result page shows that time', 'Average time: 4 s' in txt or 'Average time: 5 s' in txt, txt[txt.find('Average'):][:40])

        # ---------------------------------------------------------------- 1 historical records
        V1 = its; ids = [x['id'] for x in V1]; now = int(time.time() * 1000)
        def v1att(it, r, n=1, secs=1): return [1 if r else 0, now - 9e7, secs, n, r, it['cat'], it.get('lv') or 2, it['m']]
        extra = [f'Gold{i}' for i in range(12)]
        old = {'v': 1, 'prac': [{'ts': now - 9e7, 'set': 'tc1', 'n': 10, 'c': 3, 'cat': {}, 'time': 200, 'V': 10, 'Q': 0}], 'essays': {}, 'plan': {}, 'ts': now - 9e7,
               'sims': [{'ts': 111, 'mock': 9, 'title': 'Mock test 9', 'V': [5, 27], 'Q': [6, 27], 'route': {}, 'words': 0}],
               'att': {**{i: [1 if n < 3 else 0, now - 9e7, 1, 1, 1 if n < 3 else 0, 'geo', 2, 'Q'] for n, i in enumerate(extra)}},
               'miss': {i: {'ts': now - 9e7, 'due': now - 1000, 'k': 0} for i in extra[3:]}}
        await seed(pg, **{PK: old}); await pg.goto(BASE + 'gre/my-progress.html'); await pg.wait_for_selector('.gstats'); await pg.wait_for_timeout(400)
        t = await pg.inner_text('#greprogress'); await pg.screenshot(path=OUT + '/history.png', full_page=True)
        st = [x.split('\n') for x in await pg.locator('.gstats > div').all_inner_texts()]; g = {x[1]: x[0] for x in st}
        check('1 old skips no longer lower accuracy (was 3 of 12 = 25%)', g['accuracy'] == '–' and g['wrong'] == '0', {k: g[k] for k in ('questions answered', 'right', 'wrong', 'accuracy')})
        check('1 old results no longer make an area weak or give advice', 'is below 60%' not in t and 'Weak:' not in t and 'due for a second try' not in t)
        check('1 the page tells the student what was corrected', '3 right answers and 9 saved as “not right”' in t, t[t.find('Your older'):][:90])
        check('1 an old mock is shown as "wrong or skipped"', '22 wrong or skipped' in t and '21 wrong or skipped' in t)
        # exact recovery: an old finished mock whose answers are still saved
        full = state(m, 3, 'done'); right = {'V': 0, 'Q': 0}; exp = {'V': [0, 0, 0], 'Q': [0, 0, 0]}; att = {}; miss = {}
        for i, s in enumerate(full['secs']):
            sec = m['sec'][s['key']]['std']
            for j, it in enumerate(sec):
                r = 0 if j % 3 == 0 else 1 if j % 3 == 1 else 2     # right, wrong, skipped in turn
                s['ans'].append(ans(it, True) if r == 0 else ans(it, False) if r == 1 else None); exp[s['key'][0]][r] += 1; right[s['key'][0]] += r == 0
                att[it['id']] = v1att(it, 1 if r == 0 else 0)
                if r: miss[it['id']] = {'ts': now - 9e7, 'due': now + 9e6, 'k': 0}
        o2 = {**old, 'sims': [{'ts': full['ts'], 'mock': 1, 'title': 'Mock test 1', 'V': [right['V'], 27], 'Q': [right['Q'], 27], 'route': {}, 'words': 0}], 'att': att, 'miss': miss}
        await seed(pg, **{PK: o2, SK: full}); await pg.goto(BASE + 'gre/my-progress.html'); await pg.wait_for_timeout(1500); P = await get(pg, PK); s0 = P['sims'][0]
        check('1 exact recovery: right, wrong and skipped rebuilt from saved answers', s0.get('Vx') == exp['V'] and s0.get('Qx') == exp['Q'], f"V {s0.get('Vx')}, Q {s0.get('Qx')}")
        live = [k for k, v in P['miss'].items() if not v.get('done')]
        check('1 exact recovery: skipped questions leave My mistakes, wrong ones stay', len(live) == exp['V'][1] + exp['Q'][1], f"{len(miss)} -> {len(live)}")
        n = len(P['att']); check('1 exact recovery: cumulative totals', sum(a[3] for a in P['att'].values()) == sum(exp['V'][:2] + exp['Q'][:2]) and sum(a[8] for a in P['att'].values()) == exp['V'][2] + exp['Q'][2], f"{sum(a[3] for a in P['att'].values())} answered, {sum(a[8] for a in P['att'].values())} skipped of {n}")
        await pg.reload(); await pg.wait_for_timeout(700); P2 = await get(pg, PK); check('1 the correction is made once, not again at each visit', P2['att'] == P['att'] and P2['v'] == 3)
        # an old copy arriving from the account is corrected too, and corrected copies do not double
        out = await pg.evaluate("o => { const M = JJGRE.merge(JJGRE.mig(JSON.parse(JSON.stringify(o))), o); const s = k => Object.values(M.att).reduce((t, a) => t + (a[k] || 0), 0); return [s(3), s(10), s(11)]; }", old)
        check('1 an old copy coming from the account is corrected and not counted twice', out == [0, 3, 9], out)
        v2 = {**old, 'v': 2, 'legacy': 1, 'att': {'Gmix': [1, now, 1, 3, 1, 'geo', 2, 'Q', 0], 'Gnew': [0, now, 1, 1, 0, 'geo', 2, 'Q', 0]}, 'miss': {}}
        out = await pg.evaluate("o => JJGRE.mig(o).att.Gmix", v2); check('1 mixed row (two old results, one new right answer) keeps only the new one', out[3:5] == [1, 1] and out[10:] == [0, 2], out)
        v2n = {**old, 'v': 2, 'att': {'Gn': [0, now, 1, 4, 1, 'geo', 2, 'Q', 2]}, 'miss': {}}
        out = await pg.evaluate("o => JJGRE.mig(o).att.Gn", v2n); check('1 records that were already right keep all attempts; only the faulty time is dropped', out[3] == 4 and out[4] == 1 and out[8] == 2 and out[2] == 0, out)

        # ---------------------------------------------------------------- 4 adaptive difficulty, all ten mocks
        bad = []; n = 0; mean = lambda x: sum(i.get('lv') or 2 for i in x) / len(x)
        for mk in MOCKS:
            for ms in 'VQ':
                i = mk['order'].index(ms + '1'); j = mk['order'].index(ms + '2'); sec = mk['sec'][ms + '1']['std']
                for good in (12, 7, 6, 0):
                    a1 = [ans(x, q < good) for q, x in enumerate(sec)]
                    if j == i + 1: await seed(pg, **{SK: state(mk, i, 'review', {i: a1})}); steps = 1
                    else: await seed(pg, **{SK: state(mk, j - 1, 'review', {i: a1})}); steps = 1
                    await pg.goto(BASE + 'gre/simulator.html'); await pg.click('[data-resume]'); await pg.click('[data-exit]'); await pg.click('.gask [data-y]'); await pg.wait_for_selector('[data-begin]')
                    v = (await get(pg, SK))['secs'][j]; want = 'hard' if good >= 7 else 'std'; await pg.click('[data-begin]'); await pg.wait_for_selector('[data-qbox] .gq')
                    v2 = (await get(pg, SK))['secs'][j]; n += 1
                    if v['var'] != want or v2.get('ids') != [x['id'] for x in mk['sec'][ms + '2'][want]]: bad.append((mk['n'], ms, good, v['var']))
        check(f'4 adaptive routing: {n} cases (10 mocks, both measures, 12, 7, 6 and 0 right)', not bad, bad or '12 and 7 right -> harder section; 6 and 0 right -> standard section')
        lv = [(mk['n'], ms, mean(mk['sec'][ms + '2']['std']), mean(mk['sec'][ms + '2']['hard'])) for mk in MOCKS for ms in 'VQ']
        check('4 the harder section is really harder in every mock (mean level 1-3)', all(h > s + .15 for _, _, s, h in lv), 'standard %.2f, harder %.2f on average; smallest gap %.2f' % (sum(x[2] for x in lv) / 20, sum(x[3] for x in lv) / 20, min(x[3] - x[2] for x in lv)))
        check('4 the two versions share no question', all(not {x['id'] for x in mk['sec'][q]['std']} & {x['id'] for x in mk['sec'][q]['hard']} for mk in MOCKS for q in ('V2', 'Q2')))
        # whole tests: a strong and a weak student, to the result page
        for name, good, want in (('strong', 99, 'hard'), ('weak', 2, 'std')):
            d = {i: [ans(x, q < good) for q, x in enumerate(m['sec'][k]['std'])] for i, k in enumerate(m['order']) if k[1] == '1'}
            await seed(pg, **{SK: state(m, 0, 'review', d)}); await pg.goto(BASE + 'gre/simulator.html'); await pg.click('[data-resume]')
            for si in range(4):
                if si: await pg.click('[data-begin]'); await pg.wait_for_selector('[data-rev]'); await pg.click('[data-rev]')
                await pg.click('[data-exit]'); await pg.click('.gask [data-y]')
            await pg.wait_for_selector('.gres'); r = (await get(pg, PK))['sims'][-1]
            check(f'4 {name} student: whole test, both second sections', r['route'] == {'V': want, 'Q': want}, f"first sections {r['sV1'][0]}/12 and {r['sQ1'][0]}/12 -> {r['route']}")

        # ---------------------------------------------------------------- 3 automatic submission
        async def begin(st):
            await seed(pg, **{SK: st}); await pg.goto(BASE + 'gre/simulator.html'); await pg.click('[data-resume]')
        a3 = [ans(x) for x in its[:3]]
        await begin(state(m, 0, 'run', {0: a3}, left=2500)); await pg.wait_for_timeout(3600); s = await get(pg, SK)
        check('3 time runs out on a question: section submitted, answers kept', s['si'] == 1 and s['secs'][0]['done'] and s['secs'][0]['ans'][:3] == a3, f"section {s['si'] + 1}, {len(a3)} answers kept")
        await begin(state(m, 0, 'review', {0: a3}, left=2500)); await pg.wait_for_timeout(3600); s = await get(pg, SK); check('3 time runs out on the Review screen: submitted', s['si'] == 1)
        await begin(state(m, 0, 'review', {0: a3}, left=3500)); await pg.click('[data-exit]'); await pg.wait_for_selector('.gask'); await pg.wait_for_timeout(4300); s = await get(pg, SK)
        check('3 time runs out while "Exit section?" is open: box closes, only this section ends', s['si'] == 1 and not await pg.locator('.gask').count(), f"now at section {s['si'] + 1}, question box open: {await pg.locator('.gask').count()}")
        st = state(m, 0, 'essay'); st['secs'].insert(0, {'key': 'AW', 'mins': 30, 'var': 'std', 'ans': [], 'mark': [], 'time': [], 'left': 3000, 'done': False, 'idx': 0, 'started': True}); st['essay'] = 'one two'
        await begin(st); await pg.fill('.gessay', 'one two three four'); await pg.wait_for_timeout(4000); s = await get(pg, SK); check('3 essay time runs out: text saved, next section offered', s['si'] == 1 and s['essay'] == 'one two three four', s['essay'])
        d = {i: [ans(x) for x in m['sec'][k]['std'][:5]] for i, k in enumerate(m['order'])}
        await begin(state(m, 3, 'run', d, left=2500)); await pg.wait_for_selector('.gres', timeout=6000); P = await get(pg, PK); check('3 time runs out in the last section: the whole test is submitted and saved', len(P['sims']) == 1, f"{P['sims'][0]['Vx']} {P['sims'][0]['Qx']}")
        # a laptop that slept through the end of the section
        c2, pz = await ctx(); await pz.clock.install(); await seed(pz, **{SK: state(m, 0, 'run', {0: a3})}); 
        await pz.goto(BASE + 'gre/simulator.html'); await pz.click('[data-resume]'); await pz.wait_for_selector('[data-qbox] .gq'); await pz.clock.fast_forward(3 * 3600 * 1000); await pz.wait_for_selector('[data-begin]'); s = await get(pz, SK); tt = sum(x or 0 for x in s['secs'][0]['time'])
        check('3 computer asleep for 3 hours: section submitted on waking, next section not started', s['si'] == 1 and s['secs'][1]['left'] == s['secs'][1]['mins'] * 60000)
        check('2 the sleeping hours are not put on one question', tt <= m['sec'][m['order'][0]]['mins'] * 60 + 1, f'{tt / 60:.0f} min in a {s["secs"][0]["mins"]}-minute section'); await c2.close()
        c3, pt = await ctx(); await pt.clock.install(); await seed(pt); await pt.goto(BASE + 'gre/practice.html?set=tc1'); await pt.click('[data-v="5"]'); await pt.click('[data-v="timed"]'); await pt.click('[data-go]'); await pt.wait_for_selector('.gopt'); await pt.click('.gopt[data-o="0"]'); await pt.clock.fast_forward(460000); await pt.wait_for_selector('.gres')
        P = await get(pt, PK); check('3 timed practice set: submitted by itself, time of the open question kept', 'Time ran out' in await pt.inner_text('.gres') and P['prac'][-1]['time'] > 400, P['prac'][-1]['time']); await c3.close()

        # ---------------------------------------------------------------- 3 two devices, one account (account copy held by the test; the Firebase side is fire_test.mjs)
        acct = {'j': None}
        async def device():
            c, pg = await ctx()
            async def load(): return acct['j']
            async def store(j): acct['j'] = j
            await c.expose_function('acctLoad', load); await c.expose_function('acctSave', store)
            await pg.add_init_script("""(() => { let J; Object.defineProperty(window, 'JJ', {configurable: true, get: () => J, set: v => { J = v; if (J) J.Store = {user: {uid: 'u'}, onAuth: f => setTimeout(() => f({uid: 'u'}), 50),
              greLoad: async () => { const j = await acctLoad(); return j ? JSON.parse(j) : null; }, greSave: async p => { await acctSave(JSON.stringify(p)); }}; }}); })();""")
            return c, pg
        ca, A = await device(); cb, B = await device()
        await A.goto(BASE + 'gre/simulator.html?mock=1'); await A.uncheck('[data-aw]'); await A.click('[data-start]'); await A.click('[data-begin]'); await A.wait_for_selector('.gq')
        await A.evaluate("a => { const S = __greSim.state(); S.secs[0].ans = a; }", a3); await A.wait_for_timeout(2500)
        await A.evaluate("() => { Object.defineProperty(document, 'visibilityState', {configurable: true, get: () => 'hidden'}); document.dispatchEvent(new Event('visibilitychange')); }"); await A.wait_for_timeout(500)
        r = json.loads(acct['j'])['run']; check('3 device A put aside: the unfinished mock is in the account within half a second', r['S']['secs'][0]['ans'][:3] == a3, f"{len(a3)} answers, {round(r['S']['secs'][0]['left'] / 1000)} s left")
        await B.goto(BASE + 'gre/simulator.html'); await B.wait_for_selector('[data-resume]', timeout=5000); await B.click('[data-resume]'); await B.wait_for_selector('.gq'); s = await get(B, SK)
        check('3 device B resumes it with the same answers and clock', s['secs'][0]['ans'][:3] == a3 and abs(s['secs'][0]['left'] - r['S']['secs'][0]['left']) < 3000, f"{round(s['secs'][0]['left'] / 1000)} s left"); await B.wait_for_timeout(600)
        await A.evaluate("() => { Object.defineProperty(document, 'visibilityState', {configurable: true, get: () => 'visible'}); JJGRE.save(); }"); await A.wait_for_timeout(2300)
        t = await A.inner_text('#gresim'); check('3 device A then stops its own clock (never two clocks for one test)', 'open on another device' in t, t[:80])
        await B.click('[data-rev]'); await B.click('[data-exit]'); await B.click('.gask [data-y]'); await B.wait_for_timeout(1900)
        for _ in range(3): await B.click('[data-begin]'); await B.click('[data-rev]'); await B.click('[data-exit]'); await B.click('.gask [data-y]')
        await B.wait_for_selector('.gres'); await B.wait_for_timeout(1900); await A.goto(BASE + 'gre/my-progress.html'); await A.wait_for_timeout(900); t = await A.inner_text('#greprogress')
        P = json.loads(acct['j']); check('3 finished on B: the result reaches A, once', len(P['sims']) == 1 and 'Mock test 1' in t.replace('Mock Test', 'Mock test') and P['run'].get('none') == 1, P['sims'][0]['Vx'])
        await ca.close(); await cb.close()
        check('No JavaScript errors in the whole run', not errs, errs[:3])
        await b.close()
    json.dump(RES, open(OUT + '/res_review.json', 'w'), ensure_ascii=False)
    print(sum(r[1] for r in RES), 'of', len(RES), 'passed')
if __name__ == '__main__': asyncio.run(main())
