"""My Career Profile (owner, 1 Jan 2027: a form with the student's details, a basic skills test on the subjects that every government
job test shares, a report on what to prepare, and matching jobs by email). Page career.html; code in source/assets/career.js,
matching in source/assets/career-match.js, eligibility of each job in jobrules.py, emails in netlify/functions/career-mail.mjs.

Test: source/data/career_test.json = ten questions x four versions in each subject, chosen by hand from the bank (q + right answer; the
options, explanation and topic come from the bank at build time) with a few of our own (w = wrong options, x = explanation).
A bank question that was reworded or removed since is reported as CAREER WARNING: choose another in the same version.
"""
import json, os
import jobrules as JR

SUBJ = [  # key, name, short line, practice page, notes page, how to prepare
 ('en', 'English', 'Grammar, vocabulary and usage', 'mcqs/english.html', 'english/foundation-corner.html', 'Do one grammar topic a day and learn ten words with their opposites. If grammar feels new, begin with “Learn English from Zero”.'),
 ('ur', 'Urdu', 'Grammar, idioms and literature', 'mcqs/urdu.html', 'mcqs/urdu.html', 'Revise idioms, opposites and singular and plural first: most clerical and PPSC tests ask these. Then learn the main writers and their books.'),
 ('is', 'Islamic Studies', 'Quran, Seerah and history', 'mcqs/islamic-studies.html', 'islamic-studies-css-pms.html', 'Learn the facts of the Seerah, the four Caliphs and the pillars with their dates and numbers. Many tests repeat the same questions.'),
 ('et', 'Ethics', 'In place of Islamic Studies', 'pms-ethics.html', 'pms-ethics.html', 'Read the notes on moral theories and on the teachings of the religions, then practise the MCQs of each topic.'),
 ('ps', 'Pakistan Studies', 'History, Constitution, geography', 'mcqs/pakistan-studies.html', 'mcqs/pre-partition-history.html', 'Learn the years from 1857 to 1947 on one sheet, then the constitutions and the main treaties and leaders.'),
 ('ca', 'Current Affairs', 'Pakistan and the world', 'gk-current-affairs.html', 'international-events.html', 'Spend 15 minutes a day: read one event page, then ten MCQs. A little every day works better than one long sitting.'),
 ('gk', 'General Knowledge', 'World facts and geography', 'mcqs/general.html', 'mcqs/geography.html', 'Take one list a day (capitals, inventions, books, days, organisations) and test yourself the same evening.'),
 ('sc', 'Everyday Science', 'Body, diseases, physics, space', 'mcqs/everyday-science.html', 'mcqs/biological-sciences.html', 'Start with vitamins and diseases, the human body, units and the Solar System: these come most often.'),
 ('ma', 'Basic Mathematics', 'Percentage, ratio, averages', 'mcqs/basic-mathematics.html', 'mcqs/basic-mathematics.html', 'Do 15 sums a day by hand, without a calculator: percentage, ratio, averages, work and speed.'),
 ('co', 'Computer', 'Basics, MS Office, internet', 'mcqs/computer-science-and-information-technology.html', 'mcqs/computer-science-and-information-technology.html', 'Learn the shortcuts of Word and Excel at a keyboard, then the basic terms. Almost every clerical test asks them.'),
]
GRADES = [(-1, 'Posts that suit my education'), (0, 'Any post'), (5, 'BPS-5 and above'), (7, 'BPS-7 and above'), (11, 'BPS-11 and above'), (14, 'BPS-14 and above'), (16, 'BPS-16 and above'), (17, 'BPS-17 and above')]


def body(wa_band):
    return f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="govt-jobs.html">Government jobs</a> › My Career Profile</p>
<h1>My Career Profile</h1><p>Tell us about yourself once. Test your basic skills. See what to prepare, which government jobs fit you, and get new ones by email. Free.</p>
<p class="ur" lang="ur" dir="rtl">ایک بار اپنی معلومات دیں، بنیادی مہارت کا ٹیسٹ دیں، جانیں کہ کیا تیاری کرنی ہے، اور اپنے لیے موزوں سرکاری نوکریوں کی اطلاع ای میل پر پائیں۔</p></div></section>
<section class="band" id="cpband"><div class="wrap"><div id="careermount"><p class="note">Loading…</p><noscript><p class="notice">This page needs JavaScript.</p></noscript></div></div></section>
<section class="band soft" id="how"><div class="wrap prose"><h2>How it works</h2>
<h3>The skills test</h3><p>Nine subjects come up again and again in PPSC, FPSC, NTS, ETEA and departmental tests: English, Urdu, Islamic Studies (Ethics for non-Muslim candidates), Pakistan Studies, current affairs, general knowledge, everyday science, basic mathematics and computer. The test has ten questions on each, 90 in all. You can do one subject now and another tomorrow: each is saved when you finish it. There are four versions, so you can test yourself again after a month.</p>
<p>Seven or more right out of ten is marked <b>strong</b>, five or six <b>average</b>, fewer than five <b>weak</b>. Ten questions give a first idea, not a verdict: use the result to decide where to begin.</p>
<h3>The matching jobs</h3><p>We compare your profile with the age, education, domicile, experience and other conditions of each job on our <a href="govt-jobs.html">government jobs board</a>. “You appear eligible” means that nothing in our record rules you out. It is guidance, not a decision: the official advertisement and the department always decide. The list covers the jobs we have checked, not every government job in Pakistan.</p>
<h3>Your privacy</h3><p>We never ask for your CNIC, phone number, home address or documents, and no form on this page needs them. Your profile is kept in this browser and, if you log in, in your own account, where only you can read it. If you ask for job emails, a copy of the facts that decide a match (date of birth, domicile, education, experience and the like) is kept with your email address, so that our system can find your jobs; the Justujuu team can see that copy. Press “Stop the emails” and it is deleted. <a href="privacy.html#career">Privacy policy</a></p>
</div></section>
{wa_band}"""


def data_files(pub, lib, src, jobs, data, today):
    """data/career-test.json, data/career-jobs.json and the copies for the email function. Returns what was written."""
    C = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', 'career_test.json'), encoding='utf-8'))
    idx = {}
    for s in data:
        for t in s['topics']:
            for q in t['qs']:
                if not q.get('img'): idx.setdefault((q['q'], q['o'][q['a']]), (q, t))
    out, miss = {'tp': [], 's': {}}, []
    tp = {}
    for k, vs in C.items():
        out['s'][k] = []
        for v in vs:
            L = []
            for it in v:
                if 'w' in it: L.append([it['q'], [it['a']] + it['w'], 0, it['x'], -1]); continue
                hit = idx.get((it['q'], it['a']))
                if not hit: miss.append((k, it['q'][:70])); continue
                q, t = hit
                if t['path'] not in tp: tp[t['path']] = len(tp); out['tp'].append([t['name'], t['path'], t.get('npath') or ''])
                L.append([q['q'], q['o'], q['a'], q.get('ex', ''), tp[t['path']]])
            assert len({x[0] for x in L}) == len(L) and all(len(set(x[1])) == len(x[1]) for x in L), k
            out['s'][k].append(L)
        assert sum(map(len, out['s'][k])) >= 36, (k, 'too many questions of the career test are gone')
    for m in miss: print('CAREER WARNING: test question not found in the bank', m)
    open(os.path.join(pub, 'data', 'career-test.json'), 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
    JR.check(jobs)
    J = [{'id': j['id'], 'title': j['title'], 'org': j['org'], 'region': j['region'], 'close': j['close'], 'added': j['added'], **({'on': j['onsite'][0]} if j.get('onsite') else {}),
          **({'prep': [list(x) for x in j['prep'][:3]]} if j.get('prep') else {}), 'posts': JR.RULES[j['id']]} for j in jobs if j['id'] in JR.RULES and not j.get('confirm') and j['close'][:10] >= today]
    cfg = {'fields': {c: n for c, n, _ in JR.FIELDS}, 'regs': dict(JR.REGS)}
    full = {'cfg': cfg, 'jobs': J, 'fgroups': [[c, n, g] for c, n, g in JR.FIELDS], 'districts': {p: d.split(',') for p, d in JR.DISTRICTS.items()}, 'grades': GRADES,
            'subj': [dict(zip(('k', 'n', 'd', 'mcq', 'notes', 'how'), s)) for s in SUBJ]}
    open(os.path.join(pub, 'data', 'career-jobs.json'), 'w', encoding='utf-8').write(json.dumps(full, ensure_ascii=False, separators=(',', ':')))
    os.makedirs(lib, exist_ok=True)
    open(os.path.join(lib, 'career-match.mjs'), 'w', encoding='utf-8').write('// Copy of source/assets/career-match.js, written on every build. Do not edit.\n' + open(os.path.join(src, 'career-match.js'), encoding='utf-8').read() + 'export default globalThis.CareerMatch;\n')
    open(os.path.join(lib, 'career-jobs.mjs'), 'w', encoding='utf-8').write('// Written by source/scripts/career_page.py on every build. Do not edit.\nexport const CFG = ' + json.dumps(cfg, ensure_ascii=False) + ';\nexport const JOBS = ' + json.dumps(J, ensure_ascii=False, separators=(',', ':')) + ';\n')
    return len(J), sum(len(j['posts']) for j in J), len(miss)
