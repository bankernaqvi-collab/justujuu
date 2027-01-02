"""MDCAT technical audit (owner, 29 Dec 2026, fifteen items): separate question banks, three diagnostic versions, paper badges,
the student's own dashboard and plan (drawn by source/assets/mdcat.js), the admission tracker and four province pages.
Called by mdcat_pages.build(G) with its locals in L.

Banks (item 4): PMDC mock = questions of the 63 units (mdcat.json + bank/); NUMS mock = 'MDCAT NUMS Extra' + NUMS past questions
of 2025 and 2026 that carry an explanation; diagnostic = diag/*.txt. qa_check.py stops the build if two banks share a question.
Admission dates: ADM below. Each date has its source kind: 'o' read on the body's own website, 'n' from news reports.
Update ADM (and CHECKED) whenever a body announces something; a date disappears from the page by itself when it has passed."""
import collections, json, re
import mdcat_more as MM

CHECKED = '2 January 2027'
CHECK_NOTE = 'On that day we could not open the admission pages of Khyber Pakhtunkhwa, Balochistan, Islamabad and Gilgit-Baltistan, so those entries are from our check of 31 December 2026; the newest Azad Jammu and Kashmir list is from our check of 1 January. '   # '' when every site was opened
MIX = {'mdcat': [15, 70, 15], 'nums': [20, 60, 20]}   # official shares of easy, moderate and difficult questions
W = {'Biology': 81, 'Chemistry': 45, 'Physics': 36, 'English': 9, 'Logical Reasoning': 9}
BADGE = {'full': ('ok', 'Complete'), 'part': ('no', 'Incomplete'), 'unk': ('mid', 'Full size not known'), 'rec': ('no', 'Recalled by candidates'), 'official': ('ok', 'Official key'),
         'printed': ('mid', 'Key printed with our copy'), 'worked': ('no', 'No official key'), 'read': ('ok', 'Answers read through'), 'expl': ('ok', 'Every answer explained')}


def status(p, read):
    """What the badges of a past paper say: [codes], questions here, questions in the original (or None)."""
    here = sum(len(s['qs']) for s in p['secs']); exp = MM.expected(p)
    c = ['rec', 'part'] if p['slug'] in MM.RECALLED else ['unk'] if exp is None else ['full'] if here >= exp else ['part']
    return c + [p['key']] + (['read'] if p['slug'] in read else []) + (['expl'] if p['slug'] in MM.EXPLAINED else []), here, exp


def badges(p, read): return '<span class="pbs">' + ''.join(f'<i class="pb {BADGE[c][0]}">{BADGE[c][1]}</i>' for c in status(p, read)[0]) + '</span>'


def paper_table(ps, read, e, up=''):
    rows = ''
    for p in ps:
        c, here, exp = status(p, read); t = p['full']
        rows += (f'<tr data-pbs="{" ".join(c)}"><td data-l="Paper"><a href="{up}papers/{p["slug"]}.html"><b>{e(p["title"])}</b></a></td><td data-l="Questions here">{here} of {exp if exp else "?"}</td>'
                 f'<td data-l="In the timed test">{t}</td><td data-l="Status">{badges(p, read)}</td></tr>')
    return f'<table class="stack ptab"><thead><tr><th>Paper</th><th>Questions here</th><th>In the timed test</th><th>Status</th></tr></thead><tbody>{rows}</tbody></table>'


def banks(G, L):
    """The PMDC mock, the NUMS mock and the three diagnostic versions."""
    MD, TOPIC, slugify, dump, tp, topic_list = G['MDCAT'], G['TOPIC'], G['slugify'], L['dump'], L['tp'], L['topic_list']
    ex = {x['slug']: x for x in G['EXAMS']}
    row = lambda q, ti, ref='', keep=0, no=0: [q['q'], q['o'], q['a'], ti, q.get('ex') or q.get('why', ''), ref, q.get('lv') or q.get('lv0') or 1, keep, no, q.get('ty') or '']
    T, get = topic_list(); ar = []; bank = {}
    for s in MD:
        qs = []
        for u in s['units']:
            for q in tp(s['name'], u['num'])['qs']:
                if q.get('img'): continue
                qs.append(row(q, get(s['name'], u['num']))); bank[L['nk'](q['q'])] = 'PMDC'
        ar.append({'name': s['name'], 'id': slugify(s['name']), 'n': W[s['name']], 'qs': qs})
    x = ex['mdcat-mock-test']; dump('exam-mdcat-mock-test.json', {'name': x['title'], 'full': 180, 'mins': 180, 'pass': 55, 'mix': MIX['mdcat'], 'areas': ar, 'topics': T})
    # NUMS
    N = G['MDCAT_NUMS']; nt = {u['num']: TOPIC[('MDCAT ' + N['name'], u['name'])][1] for u in N['units']}; T, get = topic_list(); own = {}
    for u in N['units'][:9]: own[u['num']] = len(T); T.append([f'NUMS: {u["name"]}', nt[u['num']]['path'], nt[u['num']]['npath'] if u['notes'] else ''])
    past = collections.defaultdict(list); seen = set()
    for p in L['PAP']:
        if p['slug'] in ('nums-2026', 'nums-2025'):
            for s in p['secs']:
                for q in s['qs']:
                    k = L['nk'](q['q'])
                    if q['a'] < 0 or not q.get('why') or q.get('nofig') or len(q['o']) != 4 or k in bank or k in seen or re.search(r'\[', q['q']): continue
                    seen.add(k); past[s['name']].append((q, f'Asked in the NUMS MDCAT {p["year"]}'))
    pl = [(s, i, q) for s in past for i, (q, _) in enumerate(past[s])]          # two NUMS papers can ask the same thing: the mock keeps one
    pk = {(x[2], x[3]) for x in MM.js('sample_picks.json')}
    ref = [(q['q'], q['o'][q['a']]) for V in MM.diag(MD) for L2 in V.values() for _, q in L2] + [(q['q'], q['o'][q['a']]) for p in L['PAP'] for s in p['secs'] for q in s['qs'] if (p['slug'], q['n']) in pk]
    rep = {pl[b - len(ref)][:2] for _, _, b in MM.repeats(ref + [(q['q'], q['o'][q['a']]) for _, _, q in pl], .5) if b >= len(ref)}
    for s in past: past[s] = [x for i, x in enumerate(past[s]) if (s, i) not in rep]
    ar = []
    for s, n, us in (('Biology', 55, range(1, 7)), ('Chemistry', 40, [7]), ('Physics', 40, [8]), ('English', 15, [9])):
        qs = [row(q, own[u]) for u in us for q in nt[u]['qs']] + [row(q, get(s, q.get('u', 0)), r, 1) for q, r in past[s]]
        ar.append({'name': s, 'id': slugify(s), 'n': n, 'qs': qs})
    x = ex['mdcat-nums-mock-test']; dump('exam-mdcat-nums-mock-test.json', {'name': x['title'], 'full': 150, 'mins': 165, 'pass': 55, 'mix': MIX['nums'], 'areas': ar, 'topics': T})
    # diagnostic
    import random
    for vi, V in enumerate(MM.diag(MD)):
        T, get = topic_list(); ar = []; no = 0; r = random.Random(630 + vi)
        for s, L2 in V.items():
            qs = []
            for u, q in L2:
                no += 1; o = q['o'][:]; r.shuffle(o); qs.append(row({**q, 'o': o, 'a': o.index(q['o'][0]), 'lv': q['lv0']}, get(s, u), '', 0, no))
            ar.append({'name': s, 'id': slugify(s), 'n': len(qs), 'qs': qs})
        dump(f'mdcat-diagnostic-{"abc"[vi]}.json', {'name': f'MDCAT Diagnostic Test, version {"ABC"[vi]}', 'full': no, 'mins': no, 'seq': 1, 'w': W, 'areas': ar, 'topics': T})
    return no


# ---------- admissions 2026-27: (region, id, body, official site, [(ISO date or date-time in Pakistan, what, 'apply' or 'list', source kind)], text) ----------
ADM = [
 ('Punjab', 'punjab', 'University of Health Sciences (UHS), Lahore', [('https://publicbds.uhs.edu.pk', 'Public BDS portal'), ('https://privatebds.uhs.edu.pk', 'Private BDS portal'), ('https://publicmbbs.uhs.edu.pk', 'Public MBBS portal'), ('https://privatembbs.uhs.edu.pk', 'Private MBBS portal')],
  [('2027-01-12T17:00', 'Last date to apply: BDS quota seats for other provinces and regions', 'apply', 'o'), ('2027-01-14T17:00', 'Last date to apply: public BDS', 'apply', 'o'), ('2027-01-15T17:00', 'Last date to apply: private BDS', 'apply', 'o'),
   ('2027-01-18', 'Medical Board for BDS applicants with disabilities, UHS City Campus (to 20 January)', 'list', 'o'),
   ('2027-01-20', 'Provisional merit list: BDS quota seats', 'list', 'o'), ('2027-01-22', 'Provisional merit list: public BDS. Final merit list: BDS quota seats', 'list', 'o'), ('2027-01-25', 'Final merit list: public BDS. Provisional merit list: private BDS', 'list', 'o'),
   ('2027-01-27', 'First selection list: public BDS. Final merit list: private BDS', 'list', 'o'), ('2027-01-28', 'First selection list: BDS quota seats', 'list', 'o'), ('2027-01-29', 'First selection list: private BDS', 'list', 'o'), ('2027-02-01', 'Second selection list: public BDS and quota seats. MBBS classes also begin (this date is from press reports)', 'list', 'o'),
   ('2027-02-03', 'Second selection list: private BDS', 'list', 'o'), ('2027-02-04', 'Third selection list: public BDS and quota seats', 'list', 'o'), ('2027-02-09', 'Third selection list: private BDS', 'list', 'o')],
  '<b>BDS applications are open, and UHS has extended them.</b> The new last dates are 12 January (quota seats for other provinces and regions), 14 January (public colleges) and 15 January 2027 (private colleges), each at 5 pm. These dates are from the university’s own notice. The earlier dates of 28 December, 30 December and 1 January no longer apply, and the merit lists have moved to later days as well. MBBS applications are closed: public on 30 October, private on 6 November and quota seats on 9 November 2026. <b>The fifth selection list for public MBBS is dated 29 December 2026</b> on the UHS portal. The pages we could read do not give the last date for joining, so open the list on the public MBBS portal today if you are waiting for a seat. UHS has also put up a notice on seats for foreign students in private medical and dental colleges. We could not read its dates, so open the private BDS portal if it concerns you.'),
 ('Sindh', 'sindh', 'Sindh Health Department, through Jinnah Sindh Medical University (JSMU), Karachi, with LUMHS and SMBBMU for their districts', [('https://jsmu.edu.pk', 'JSMU'), ('https://lumhs.edu.pk', 'LUMHS')], [],
  'Applications are closed: public colleges on 26 October and private colleges on 24 November 2026. The final public lists came on 6 November (MBBS) and 14 November (BDS), and JSMU put up the merit list of all private colleges on 12 December. Watch the university of your district for upgradation lists and vacant seats.'),
 ('Khyber Pakhtunkhwa', 'kp', 'Khyber Medical University (KMU), Peshawar', [('https://cas.kmu.edu.pk', 'Public colleges (CAS)'), ('https://caspr.kmu.edu.pk', 'Private colleges (CASPR)')], [('2027-01-04', 'Third round of placement in private colleges begins (to 7 January)', 'list', 'n')],
  'Applications are closed: public colleges on 21 October, private colleges on 9 November, and the seats for former FATA and Balochistan on 4 December 2026. For private colleges the third round of placement on vacant seats is from 4 to 7 January 2027. For public colleges the third round was reported postponed, with a new date still to come: check the portal every day if you are on the list.'),
 ('Balochistan', 'balochistan', 'Bolan Medical College (BMC), Quetta, for all government medical colleges of the province', [('https://bmc.edu.pk', 'BMC'), ('https://www.bmcqta.com', 'Online form')], [],
  '<b>Applications are open.</b> BMC published its admission notice on 23 December 2026 and its website links the online form. The notice is a picture that we could not read. One listing website gives 27 December 2026 as the last date, but BMC’s own site still showed admissions as open when we last looked (31 December), and its prospectus gives no date. Do not wait: open bmc.edu.pk or ring the college today. Last year the forms were open for about two weeks.'),
 ('Islamabad (federal colleges)', 'islamabad', 'Shaheed Zulfiqar Ali Bhutto Medical University (SZABMU), Islamabad', [('https://admission.szabmu.edu.pk', 'Admission portal'), ('https://www.szabmu.edu.pk', 'Merit lists')], [],
  'Applications are closed: public colleges on 30 October, private MBBS on 27 November and private BDS on 15 December 2026. New merit lists were still coming on 28 December 2026, each with its own last date for the fee, so look at the site every day. The 14th MBBS list for Shaikh Khalifa Bin Zayed Medical College (SKZMDC), Lahore, dated 28 December, had 31 December, 2 pm, as its last date for the fee, so a further list may follow.'),
 ('Azad Jammu and Kashmir', 'ajk', 'Joint Admission Committee, Government of AJK', [('https://jac.ajk.gov.pk', 'Joint Admission Committee')], [],
  'Applications closed on 16 November 2026. The fourth provisional college-wise list for MBBS (open merit) is dated 21 December 2026; its last date for reporting at the college and paying the fee was 24 December. For self-finance MBBS seats the fourth provisional list is dated 29 December 2026: open it on the committee’s website for its last date, which we have not confirmed. Watch the site for the next lists: students had only three days after the open merit list.'),
 ('Gilgit-Baltistan', 'gb', 'Directorate of Education (Colleges), Gilgit-Baltistan', [('https://doecgb.gov.pk', 'Directorate')], [],
  'Seats in other provinces are filled by nomination on merit. The fourth selection list for 2026-27 was dated 21 December 2026. Check the downloads page for later lists and for the undertaking you must sign.'),
 ('NUMS (Army and affiliated colleges)', 'nums', 'National University of Medical Sciences (NUMS), Rawalpindi', [('https://numspak.edu.pk', 'NUMS'), ('https://mbbsbdsadmissions.numspak.edu.pk', 'Form for overseas candidates')],
  [('2027-01-07', 'First selection list: BDS', 'list', 'o'), ('2027-01-08', 'Last date to apply: MBBS and BDS seats for overseas Pakistani, dual national and foreign candidates only', 'apply', 'o'), ('2027-02-15', 'MBBS classes begin (tentative)', 'list', 'o'), ('2027-03-15', 'BDS classes begin (tentative)', 'list', 'o')],
  '<b>Overseas Pakistani, dual national and foreign candidates can still apply until 8 January 2027</b>, as the NUMS website says. For everyone else applications closed on 11 November 2026, and with late fee on 25 November. MBBS selection lists have been coming since 3 December 2026.'),
]
PMDC_END = [('2027-01-15', 'Public MBBS admissions must be complete'), ('2027-02-28', 'Private MBBS admissions must be complete'), ('2027-03-02', 'Public BDS admissions must be complete'), ('2027-03-31', 'Private BDS admissions must be complete')]


def when(d):
    import datetime as dt
    x = dt.date.fromisoformat(d[:10]); return f'{x:%a} {x.day} {x:%B %Y}' + (', ' + dt.datetime.strptime(d[11:], '%H:%M').strftime('%I %p').lstrip('0').lower() if 'T' in d else '')


def admissions(G, L):
    e, page, write, tbl = (G[k] for k in ('e', 'page', 'write', 'tbl')); head, MC, band = L['head'], L['MC'], L['band']
    item = lambda d, t, k, src, reg: (f'<li class="adi" data-adm="{d}" data-kind="{k}" data-id="{reg}-{d[:10]}"><span class="add">{when(d)}</span><span class="adt"><b>{e(reg_n[reg])}:</b> {e(t)}<small>{"From the official website" if src == "o" else "As reported in the press: confirm on the portal"}</small></span>'
                                      f'<span class="adl"></span><button type="button" class="btn ghost" data-rem>Remind me</button><button type="button" class="btn ghost" data-ics>Add to calendar</button></li>')
    reg_n = {i: r for r, i, *_ in ADM}; reg_n['pmdc'] = 'All colleges'
    allx = sorted([(d, t, k, s, i) for r, i, b, ln, it, tx in ADM for d, t, k, s in it] + [(d, t, 'list', 'n', 'pmdc') for d, t in PMDC_END])
    b = head('../', MC + 'Admission tracker', 'MBBS and BDS Admissions 2026-27: Dates by Province', 'Which province is still taking applications, which lists come next, and the official website for each. Dates that have passed disappear by themselves.',
             '<a class="btn red" href="#dates">Coming dates</a>' + ''.join(f'<a class="btn ghost" href="#{i}">{e(r.split(" (")[0])}</a>' for r, i, *_ in ADM))
    b += band(f'<h2>Coming dates, nearest first</h2><p class="note">“Remind me” shows a notice on the MDCAT pages in this browser from three days before the date. “Add to calendar” makes your phone remind you even when Justujuu is closed.</p><p id="admnone" hidden>No date is left in this list. New dates are added when they are announced.</p><ul class="adlist">{"".join(item(*x) for x in allx)}</ul>', False, 'dates')
    b += band('<div class="alertbox" id="alerts" data-alertbox="mdcat"><h3>📩 Get an email when a date is announced</h3><p>MDCAT 2027 registration, new last dates and admission notices. Free, with a Justujuu account.</p><div class="btns" data-alertui></div><p class="note" data-alertmsg></p></div>', True)
    for n, (r, i, body, ln, it, tx) in enumerate(ADM):
        op = i in ('punjab', 'balochistan')
        b += band(f'<h2>{e(r)}</h2><p><b>{e(body)}</b></p><p>{tx}</p><div class="btns">' + ''.join(f'<a class="btn{" red" if j == 0 and op else " ghost"}" href="{u}" target="_blank" rel="noopener" data-adsite="{i}">{e(t)} ↗</a>' for j, (u, t) in enumerate(ln)) + '</div>', n % 2 == 0, i)
    b += band('<h2>Before you apply</h2><ul><li>Work out your merit in the <a href="aggregate-calculator.html">aggregate calculator</a>: matric 10%, FSc 40%, MDCAT 50%.</li><li>MBBS and BDS usually need separate forms, and public and private colleges have separate portals.</li><li>If you pass 55% you can apply for MBBS, and with 50% for BDS. The last merit of public colleges is much higher.</li>'
              '<li>After each list there are only a few days for the fee and the documents. If you miss them, the seat goes to the next student.</li><li>Pay only through the challan or account named on the official portal. Nobody can sell a seat.</li></ul>'
              f'<p class="note">Checked on {CHECKED}. {CHECK_NOTE}Dates change, so the official portal decides. PMDC’s final dates and their sources are on the <a href="guide.html#dates">guide page</a>.</p>', True, 'how')
    write('mdcat/admissions.html', page('mdcat/admissions.html', 'MBBS and BDS Admissions 2026-27: Last Dates, Merit Lists and Portals by Province | Justujuu', 'MBBS and BDS admissions 2026-27 in Punjab, Sindh, KP, Balochistan, Islamabad, AJK, Gilgit-Baltistan and NUMS: coming last dates, selection lists and official portals, with reminders.', b + L['wa'](), 'mdcat'))


def student_pages(G, L):
    page, write, slugify = G['page'], G['write'], G['slugify']; head, MC, band, tp, dump = (L[k] for k in ('head', 'MC', 'band', 'tp', 'dump'))
    U = []
    for s in G['MDCAT']:
        for u in s['units']:
            t = tp(s['name'], u['num']); q = L['has_uq'].get((s['name'], u['num'])); U.append([L['ukey'](s['name'], u['num']), s['name'], u['num'], u['name'], t['path'], t['npath'], f'mdcat/{q}' if q else ''])
    P = {p['slug']: p['title'] for p in L['PAP']}
    papers = [['s1', 'Sample Paper 1', 'mdcat/sample-paper-1.html'], ['s2', 'Sample Paper 2', 'mdcat/sample-paper-2.html']] + [[x, P[x], f'mdcat/papers/{x}.html'] for x in ('punjab-2025', 'sindh-2025', 'kp-2025', 'islamabad-2025', 'balochistan-2025', 'punjab-2026', 'kp-2026', 'islamabad-2026', 'balochistan-2026')] + [[f's{i}', f'Sample Paper {i}', f'mdcat/sample-paper-{i}.html'] for i in (3, 4, 5, 6)]
    adm = [[d, f'{r.split(" (")[0]}: {t}', f'{i}-{d[:10]}'] for r, i, b, ln, it, tx in ADM for d, t, k, s in it]
    dump('mdcat-units.json', {'units': U, 'order': [L['ukey'](*x) for x in L['merged']], 'papers': papers, 'quick': [[n, f'mdcat/{sl}.html'] for n, sl in L['qr']], 'w': W, 'adm': adm})
    wait = '<noscript><p class="notice">This page needs JavaScript.</p></noscript><p class="note">Loading your work…</p>'
    b = head('../', MC + 'My progress', 'My MDCAT Progress', 'Your syllabus, accuracy, weak units, mock results, target and revision in one place. It fills itself as you use the tests.', '<a class="btn red" href="my-plan.html">My plan for today</a><a class="btn ghost" href="diagnostic.html">Diagnostic test</a>')
    write('mdcat/my-progress.html', page('mdcat/my-progress.html', 'My MDCAT Progress | Justujuu', 'Your own MDCAT dashboard: syllabus completion, accuracy by subject and unit, weak areas, mock history, target score and revision due.', b + band(f'<div id="mdprogress">{wait}</div>'), 'mdcat'))
    b = head('../', MC + 'My plan', 'My MDCAT Plan: What to Do Today', 'Give a date and your free hours. You get a list for each day. What you miss moves to the next days, and units where you score badly come back.', '<a class="btn red" href="#mdplanapp">My plan</a><a class="btn ghost" href="my-progress.html">My progress</a><a class="btn ghost" href="study-plan.html">Fixed 24, 12 and 6-week plans</a>')
    write('mdcat/my-plan.html', page('mdcat/my-plan.html', 'My MDCAT Plan: Daily Targets That Adjust | Justujuu', 'An MDCAT study plan that adjusts to you: daily targets, countdown, and missed tasks moved forward by themselves.', b + band(f'<div id="mdplanapp">{wait}</div>'), 'mdcat'))


def provinces(G, L):
    """Four landing pages. Everything on them is computed from the papers: what was asked most, by unit, and what each paper on the site holds."""
    e, page, write, tbl = (G[k] for k in ('e', 'page', 'write', 'tbl')); head, MC, band, units, tp = (L[k] for k in ('head', 'MC', 'band', 'units', 'tp')); out = []
    for g, sl, name, title, who in (
        ('Punjab', 'uhs-punjab-past-papers', 'Punjab (UHS)', 'UHS MDCAT Past Papers: Punjab', 'The University of Health Sciences, Lahore, has held the test in Punjab since the days when it was called the entry test. The national paper of 2020 was the one exception.'),
        ('Sindh', 'sindh-mdcat-past-papers', 'Sindh', 'Sindh MDCAT Past Papers', 'The test in Sindh has changed hands several times: NTS, Dow and Jinnah Sindh universities, and in 2025 and 2026 Sukkur IBA.'),
        ('Khyber Pakhtunkhwa', 'kp-etea-kmu-past-papers', 'KP (ETEA and KMU)', 'KP MDCAT Past Papers: ETEA and KMU', 'ETEA held the test in Khyber Pakhtunkhwa for many years. Khyber Medical University has held it since 2024.'),
        ('Balochistan', 'balochistan-mdcat-past-papers', 'Balochistan (BUMHS)', 'Balochistan MDCAT Past Papers: BUMHS', 'Bolan University of Medical and Health Sciences, Quetta, holds the test in Balochistan.')):
        ps = L['bygrp'][g]; c = collections.defaultdict(collections.Counter); used = [p for p in ps if p['year'] >= 2022]
        for p in used:
            for s in p['secs']:
                for q in s['qs']:
                    sub = q.get('s', s['name'])
                    if q.get('u') and (sub, q['u']) in units: c[sub][q['u']] += 1
        t = ''
        for sub in ('Biology', 'Chemistry', 'Physics'):
            tot = sum(c[sub].values()); top = c[sub].most_common(6)
            t += f'<h3>{sub}</h3>' + tbl(['Unit', 'Share of the questions', 'Prepare'], [[f'{n}. {e(units[(sub, n)]["name"])}', f'about {round(100 * k / tot)}%', f'<a href="../{tp(sub, n)["npath"]}">Notes</a> · <a href="../{tp(sub, n)["path"]}#testmount">Test</a>' + (f' · <a href="{L["has_uq"][(sub, n)]}">Past questions</a>' if (sub, n) in L['has_uq'] else '')] for n, k in top])
        low = [f'{e(units[(sub, u)]["name"])} ({sub})' for sub in ('Biology', 'Chemistry', 'Physics') for u, k in c[sub].most_common()[-2:]]
        b = head('../', MC + f'<a href="past-papers.html">Past papers</a> › {e(name)}', title, who, f'<a class="btn red" href="papers/{ps[0]["slug"]}.html">{e(ps[0]["title"])}</a><a class="btn ghost" href="#units">What is asked most</a><a class="btn ghost" href="admissions.html#{L["GID"][g]}">Admissions in {e(g)}</a>')
        b += band(f'<h2>All papers of {e(g)}</h2><p class="note">“Questions here” compares our copy with the size of the real paper. Questions without a safe answer, or whose picture is missing, are shown but not counted in the timed test.</p>' + paper_table(ps, L['READ'], e))
        b += band(f'<h2>What {e(name)} asks most</h2><p>We sorted the questions of the papers of {min(p["year"] for p in used)} to {max(p["year"] for p in used)} into the units of today’s syllabus. These units came most often. The sorting is done by a computer program and is right about nine times in ten, so read the shares as a guide.</p>{t}<p>Asked least in the same papers: {", ".join(low)}. They are still in the syllabus, so do them last but do not skip them.</p>', True, 'units')
        b += band(f'<h2>How to use these papers</h2><ol class="mdol"><li>Study the units in the tables above first and take their tests.</li><li>Sit the newest paper of {e(g)} in one go: 180 questions in 3 hours, like the papers of 2025 and 2026.</li><li>Every province follows the same PMDC syllabus, so when these are finished, take the <a href="past-papers.html">papers of the other provinces</a>.</li><li>See your weak units on <a href="my-progress.html">My progress</a>.</li></ol>')
        write(f'mdcat/{sl}.html', page(f'mdcat/{sl}.html', f'{title} with Answers and Most Asked Topics | Justujuu', f'{title}, year by year, with answers and timed tests, the units asked most in recent papers, and how complete each copy is.', b + L['yt'](), 'mdcat')); out.append((g, sl, title))
    return out
