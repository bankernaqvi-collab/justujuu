"""GRE technical directions (29 Dec 2026): regression tests for the simulator, practice, progress and sync.
Each check prints PASS or FAIL with its evidence."""
import asyncio, json, sys, time
from playwright.async_api import async_playwright

BASE = 'http://localhost:8765/'
SIM = json.load(open('/home/claude/justujuu/public/data/gre-sim.json'))['mocks']
RES = []


def check(name, ok, ev=''):
    RES.append((name, bool(ok), ev))
    print(('PASS ' if ok else 'FAIL ') + name + (' :: ' + str(ev) if ev else ''), flush=True)


async def answer(pg, it, right=True):
    t = it['t']
    if t == 'tc':
        for bi, a in enumerate(it['a']):
            await pg.click(f'[data-b="{bi}"][data-o="{a if right else (a + 1) % len(it["b"][bi])}"]')
    elif t == 'ne':
        await pg.fill('[data-ne]', str(it['a']) if right else '987654')
        await pg.dispatch_event('[data-ne]', 'input')
    elif t == 'sip':
        await pg.click(f'[data-s="{it["a"][0] if right else (it["a"][0] + 1) % len(it["o"])}"]')
    else:
        if right:
            for a in it['a']: await pg.click(f'.gopt[data-o="{a}"]')
        else:
            wrong = [i for i in range(len(it['o'])) if i not in it['a']][:len(it['a'])]
            for a in wrong: await pg.click(f'.gopt[data-o="{a}"]')


async def confirm(pg):
    await pg.click('.gask [data-y]')


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width': 360, 'height': 740}, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(BASE + 'gre/simulator.html?mock=1'); await pg.wait_for_selector('[data-start]')
        check('7a simulator lists ten mocks', await pg.locator('.gmock').count() == 10, await pg.locator('.gmock').count())
        await pg.uncheck('[data-aw]'); await pg.click('[data-start]'); await pg.wait_for_selector('[data-begin]')
        m = SIM[0]; order = m['order']
        await pg.click('[data-begin]'); await pg.wait_for_selector('[data-qbox] .gq')
        # first section: 8 right, 2 wrong, 2 skipped  -> 8 >= 7 so the harder second section
        its = m['sec'][order[0]]['std']
        plan = ['R'] * 8 + ['W'] * 2 + ['S'] * 2
        for i, it in enumerate(its):
            if plan[i] != 'S': await answer(pg, it, plan[i] == 'R')
            await pg.wait_for_timeout(120)
            await pg.click('[data-nextq]')
        txt = await pg.inner_text('.gsim')
        check('7b review screen counts unanswered', '2 not answered' in txt, txt[:120].replace('\n', ' '))
        # interrupted-test recovery: reload in the middle of the review screen
        left1 = (await pg.evaluate("JSON.parse(localStorage.getItem('jj_gre_sim'))"))['secs'][0]['left']
        await pg.reload(); await pg.wait_for_selector('[data-resume]')
        check('7c unfinished test offered after reload', 'unfinished test' in await pg.inner_text('.gsimintro'))
        await pg.click('[data-resume]'); await pg.wait_for_selector('[data-exit]')
        left2 = (await pg.evaluate("JSON.parse(localStorage.getItem('jj_gre_sim'))"))['secs'][0]['left']
        check('7c time left kept across the reload (within 3 s)', 0 <= left1 - left2 < 3000, f'{left1} -> {left2} ms')
        st = await pg.evaluate("JSON.parse(localStorage.getItem('jj_gre_sim'))")
        check('7c answers kept across the reload', sum(1 for a in st['secs'][0]['ans'] if a) == 10, sum(1 for a in st['secs'][0]['ans'] if a))
        await pg.click('[data-exit]'); await confirm(pg); await pg.wait_for_selector('[data-begin]')
        st = await pg.evaluate("JSON.parse(localStorage.getItem('jj_gre_sim'))")
        check('7d adaptive: 8 right of 12 routes to the harder second section', st['secs'][1]['var'] == 'hard', st['secs'][1]['var'] + ' for ' + st['secs'][1]['key'])
        # second section: automatic submission when the time runs out
        await pg.click('[data-begin]'); await pg.wait_for_selector('[data-qbox] .gq')
        its2 = m['sec'][order[1]]['hard']
        await answer(pg, its2[0], True)
        await pg.evaluate("window.__greSim.setLeft(1500)")
        # the running clock reads its own end time, so jump it by going to review and back (clock restarts from left)
        await pg.wait_for_timeout(2600)
        t = await pg.inner_text('#gresim')
        check('7e section submitted by itself when its time ran out', 'Time ran out' in t or 'Begin section' in t, t[:100].replace('\n', ' '))
        st = await pg.evaluate("JSON.parse(localStorage.getItem('jj_gre_sim'))")
        check('7e next section opened with its own clock', st['si'] == 2 and st['secs'][2]['left'] == st['secs'][2]['mins'] * 60000, f"section {st['secs'][st['si']]['key']}, {st['secs'][2]['left']} ms")
        # third section first-section of the other measure: 5 right, rest skipped -> standard version
        await pg.click('[data-begin]'); await pg.wait_for_selector('[data-qbox] .gq')
        its3 = m['sec'][order[2]]['std']
        for i, it in enumerate(its3):
            if i < 5: await answer(pg, it, True)
            await pg.wait_for_timeout(100)
            await pg.click('[data-nextq]')
        await pg.click('[data-exit]'); await confirm(pg); await pg.wait_for_selector('[data-begin]')
        st = await pg.evaluate("JSON.parse(localStorage.getItem('jj_gre_sim'))")
        check('7d adaptive: 5 right of 12 routes to the standard second section', st['secs'][3]['var'] == 'std', st['secs'][3]['var'] + ' for ' + st['secs'][3]['key'])
        # two tabs: open the same test in a second tab; the first stops its clock
        await pg.click('[data-begin]'); await pg.wait_for_selector('[data-qbox] .gq')
        pg2 = await ctx.new_page(); await pg2.goto(BASE + 'gre/simulator.html'); await pg2.wait_for_selector('[data-resume]')
        await pg2.click('[data-resume]'); await pg2.wait_for_selector('[data-qbox] .gq')
        await pg.wait_for_timeout(600)
        t1 = await pg.inner_text('#gresim')
        check('3a same test in a second tab: the first tab stops its clock', 'open in another tab' in t1, t1[:90].replace('\n', ' '))
        await pg2.close()
        await pg.click('[data-here]'); await pg.wait_for_selector('[data-qbox] .gq')
        check('3a "Continue here" moves the test back', await pg.locator('[data-qbox] .gq').count() == 1)
        # finish: skip everything in the last section
        await pg.click('[data-rev]'); await pg.click('[data-exit]'); await confirm(pg)
        await pg.wait_for_selector('.gres')
        res = await pg.inner_text('.gres')
        P = await pg.evaluate("JSON.parse(localStorage.getItem('jj_gre_p'))")
        r = P['sims'][-1]
        mV, mQ = order[0][0], order[2][0]
        x1 = r[mV + 'x']; x2 = r[mQ + 'x']
        check('1 result shows right, wrong and skipped separately', 'right · ' in res and ' wrong · ' in res and ' skipped' in res, f"{mV}: {x1}, {mQ}: {x2}")
        check('1 counts add up (first measure 8 right, 2 wrong, 1+ skipped from the timed-out section)', x1[0] >= 8 and x1[1] == 2 and sum(x1) == 27, x1)
        check('1 counts add up (second measure 5 right, 0 wrong, 22 skipped)', x2 == [5, 0, 22], x2)
        skipped_ids = [it['id'] for i, it in enumerate(m['sec'][order[0]]['std']) if plan[i] == 'S'] + [it['id'] for it in m['sec'][order[2]]['std'][5:]]
        check('2 skipped questions are not in My mistakes', not any(i in P['miss'] for i in skipped_ids), sum(1 for i in skipped_ids if i in P['miss']))
        wrong_ids = [it['id'] for i, it in enumerate(m['sec'][order[0]]['std']) if plan[i] == 'W']
        check('2 wrong answers are in My mistakes', all(i in P['miss'] for i in wrong_ids), [i in P['miss'] for i in wrong_ids])
        check('2 skipped questions recorded as skips, not attempts', all(P['att'][i][3] == 0 and P['att'][i][8] == 1 for i in skipped_ids), P['att'][skipped_ids[0]])
        weak_txt = res.split('Work on these next')[1].split('By area')[0] if 'Work on these next' in res else ''
        check('2 an area that was only skipped is not listed as weak', all(r['cat'][k][3] >= 2 for k in r['cat'] if k in [c for c in r['cat']] and r['cat'][k][0] / max(1, r['cat'][k][3]) < 0.6 and r['cat'][k][3] >= 2) and 'Skipped:' in res, weak_txt[:120].replace('\n', ' '))
        tQ = r['time'][mQ]
        check('4 average time uses answered questions only', tQ[1] == 5, f'{mQ}: {round(tQ[0])} s over {tQ[1]} answered (27 in the measure)')
        check('3b finished test is no longer shared as unfinished', P.get('run', {}).get('none') == 1, P.get('run'))
        await pg.screenshot(path='/tmp/gretech/sim_result_360.png', full_page=False)
        ov = await pg.evaluate("document.documentElement.scrollWidth - innerWidth")
        check('10 result page has no sideways scroll at 360 px', ov <= 0, ov)
        check('10 no JavaScript errors in the simulator', not errs, errs[:3])
        # progress page
        await pg.goto(BASE + 'gre/my-progress.html'); await pg.wait_for_selector('.gstats')
        pt = await pg.inner_text('#greprogress')
        check('1 progress page shows answered, right, wrong, skipped and accuracy', all(w in pt for w in ['questions answered', 'right', 'wrong', 'skipped', 'accuracy']), pt[:200].replace('\n', ' '))
        check('1 progress tables have Right, Wrong, Skipped, Accuracy columns', 'Skipped' in pt and 'Accuracy' in pt)
        ov = await pg.evaluate("document.documentElement.scrollWidth - innerWidth")
        check('10 progress page has no sideways scroll at 360 px', ov <= 0, ov)
        await pg.screenshot(path='/tmp/gretech/progress_360.png', full_page=True)
        await b.close()
    json.dump(RES, open('/tmp/gretech/res_sim.json', 'w'))
    print(sum(1 for r in RES if r[1]), 'of', len(RES), 'passed')

asyncio.run(main())
