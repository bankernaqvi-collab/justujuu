"""MDCAT corner (owner, 29 Dec 2026): mdcat.html and everything under mdcat/. Called by build.py as build(globals()).

Data: mdcat.json (notes and unit questions, parse_mdcat.py) and mdcat_papers.json (past papers, parse_mdcat_papers.py).
Pages: hub, guide, study plan, diagnostic, aggregate calculator, quick-revision sheets, past papers (index, one page per paper),
past questions by unit, sample papers. Facts checked 29 December 2026 (PMDC notice of MDCAT 2026, PMDC curriculum, news reports).
Update FACTS when PMDC announces MDCAT 2027."""
import json, os, re, random, collections, html as H
import mdcat_more as MM
import mdcat_tools as MT

FACTS = {
 'next': 'PMDC has not announced the date of MDCAT 2027 yet. In March 2026 the health minister said that from 2027 the test would be held soon after the FSc examinations, so do not wait for the date: prepare together with your FSc.',
 'last': 'MDCAT 2026 was held on Sunday 20 September 2026.',
}
SUBS = [('Biology', 81, 'bio'), ('Chemistry', 45, 'chem'), ('Physics', 36, 'phy'), ('English', 9, 'eng'), ('Logical Reasoning', 9, 'lr')]
KEYNOTE = {
 'official': 'The answers follow the official key{by}.',
 'printed': 'The answers follow the key that came with our copy of the paper; we could not compare it with an official key.',
 'worked': 'We have no official key for this paper. The answers were worked out unofficially, so a few may be wrong.'}
# papers whose answers were read through one by one by Justujuu on 29 December 2026 (also the source of the sample papers)
READ = ['sindh-2007', 'balochistan-2007', 'sindh-2006', 'balochistan-2006', 'sindh-2005', 'balochistan-2005', 'sindh-2004', 'balochistan-2004', 'sindh-2003', 'balochistan-2003', 'sindh-2002', 'balochistan-2002', 'sindh-2001', 'sindh-2000', 'kp-2007', 'kp-2006', 'kp-2005', 'sindh-2009', 'balochistan-2009', 'punjab-2009', 'kp-2009', 'sindh-2008', 'punjab-2008', 'kp-2008', 'punjab-2011', 'sindh-2011', 'kp-2011', 'balochistan-2011', 'punjab-2010', 'sindh-2010', 'kp-2010', 'balochistan-2010', 'punjab-2012', 'sindh-2012', 'kp-2012', 'balochistan-2012', 'islamabad-2012', 'punjab-2013', 'sindh-2013', 'kp-2013', 'balochistan-2013', 'punjab-2014', 'sindh-2014', 'kp-2014', 'balochistan-2014', 'punjab-2015', 'sindh-2015', 'kp-2015', 'balochistan-2015', 'islamabad-2015', 'punjab-2016', 'sindh-2016', 'kp-2016', 'balochistan-2016', 'kp-2017', 'punjab-2017-retake', 'punjab-2018', 'sindh-2018', 'balochistan-2018', 'punjab-2017', 'sindh-2017', 'balochistan-2017', 'punjab-2026', 'punjab-2025', 'sindh-2026', 'sindh-2025', 'kp-2026', 'kp-2025', 'balochistan-2026', 'balochistan-2025', 'islamabad-2026', 'islamabad-2025', 'nums-2026', 'nums-2025', 'punjab-2024', 'kp-2024', 'balochistan-2024', 'islamabad-2024', 'sindh-2024-first', 'sindh-2024-retake', 'nums-2024', 'sindh-2023', 'punjab-2023', 'kp-2023', 'kp-2023-retake', 'balochistan-2023', 'islamabad-2023', 'nums-2023', 'punjab-2022', 'sindh-2022', 'kp-2022', 'balochistan-2022', 'islamabad-2022', 'nums-2022', 'nums-2021', 'nums-2020', 'national-2020', 'punjab-2020', 'sindh-2020', 'punjab-2019', 'sindh-2019', 'kp-2019', 'balochistan-2019']
GROUPS = ['Punjab', 'Sindh', 'Khyber Pakhtunkhwa', 'Balochistan', 'Islamabad, AJK and Gilgit-Baltistan', 'National test 2020', 'NUMS (Army medical colleges)']
GID = {g: i for g, i in zip(GROUPS, ['punjab', 'sindh', 'kp', 'balochistan', 'islamabad', 'national', 'nums'])}
GWHO = {'Punjab': 'University of Health Sciences (UHS), Lahore', 'Sindh': 'in 2026, Sukkur IBA (STS); earlier Dow, Jinnah Sindh and NTS', 'Khyber Pakhtunkhwa': 'Khyber Medical University (KMU), Peshawar; ETEA before 2024',
        'Balochistan': 'Bolan University of Medical and Health Sciences (BUMHS), Quetta', 'Islamabad, AJK and Gilgit-Baltistan': 'Shaheed Zulfiqar Ali Bhutto Medical University (SZABMU), Islamabad',
        'National test 2020': 'one national paper', 'NUMS (Army medical colleges)': 'National University of Medical Sciences, Rawalpindi'}
nk = lambda t: re.sub(r'[^a-z0-9]', '', t.lower())
PROVP = {'Punjab': 'uhs-punjab-past-papers', 'Sindh': 'sindh-mdcat-past-papers', 'Khyber Pakhtunkhwa': 'kp-etea-kmu-past-papers', 'Balochistan': 'balochistan-mdcat-past-papers'}


def build(G):
    e, page, write, tbl, TOPIC, PUB = (G[k] for k in ('e', 'page', 'write', 'tbl', 'TOPIC', 'PUB'))
    slugify, wa, yt, NOW = G['slugify'], G['wa_band'], G['yt_band'], G['_TODAY']
    MD = G['MDCAT']; PAP = MM.papers(json.load(open(os.path.join(os.path.dirname(G['SRC_JSON']), 'mdcat_papers.json'), encoding='utf-8')))
    dump = lambda f, o: open(os.path.join(PUB, 'data', f), 'w', encoding='utf-8').write(json.dumps(o, ensure_ascii=False, separators=(',', ':')))
    units = {(s['name'], u['num']): u for s in MD for u in s['units']}
    def tp(sub, num): return TOPIC[('MDCAT ' + sub, units[(sub, num)]['name'])][1]
    short = {n: k for n, _, k in SUBS}
    def ukey(sub, num): return f'{short[sub]}-{num}'
    # ---------- unit entry used in test reports: [name, test url, notes url] ----------
    def topic_list():
        L, ix = [], {}
        def get(sub, num):
            k = (sub, num)
            if k not in ix:
                ix[k] = len(L)
                if num: t = tp(sub, num); L.append([f'{sub}: {units[k]["name"]}', t['path'], t['npath']])
                else: L.append([sub if sub in ('English', 'Logical Reasoning') else f'{sub}: other topics', 'mcqs/' + slugify('MDCAT ' + sub) + '.html', ''])
            return ix[k]
        return L, get
    head = lambda up, crumb, h1, intro, btns: (f'<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="{up}index.html">Home</a> › {crumb}</p><h1>{h1}</h1><p>{intro}</p><div class="btns">{btns}</div></div></section>')
    MC = '<a href="../mdcat.html">MDCAT</a> › '
    band = lambda inner, soft=False, id_='': f'<section class="band{" soft" if soft else ""}"{f" id=\"{id_}\"" if id_ else ""}><div class="wrap">{inner}</div></section>'

    # ---------- past papers: one page and one data file each ----------
    bygrp = {g: sorted([p for p in PAP if p['group'] == g], key=lambda p: (-p['year'], p['slug'])) for g in GROUPS}
    assert sum(map(len, bygrp.values())) == len(PAP)
    LVN = {1: 'Easy', 2: 'Moderate', 3: 'Difficult'}
    tag = lambda q: f' <span class="mpk">{MM.TYNAME[q["ty"]]} · {LVN[q["lv"]]}</span>' if q.get('ty') else ''
    trusted = []; seen_multi = collections.defaultdict(list); unitq = collections.defaultdict(list)
    LET = 'ABCDE'
    FIG = re.compile(r'figure|diagram|graph|picture|shown (?:above|below|in)|following structure|given structure|\[|image|underlined', re.I)
    for g, ps in bygrp.items():
        for pi, p in enumerate(ps):
            T, get = topic_list(); areas = collections.OrderedDict(); no = 0; rows = ''; nkey = nfig = 0
            for s in p['secs']:
                if len(p['secs']) > 1: rows += f'<h3>{e(s["name"])}</h3>'
                for q in s['qs']:
                    no += 1; sub = q.get('s', s['name']); a = q['a']
                    ex = q.get('why', '')
                    keyd = ''
                    if 'why' in q:
                        was = f'The key with this paper says {LET[q["p"]]}. ' if q.get('p', -1) >= 0 and q['p'] != a else ''
                        ex = ex + (' ' + was.strip() if was else '')
                    nkey += a < 0; nfig += a >= 0 and bool(q.get('nofig'))
                    if a >= 0 and not q.get('nofig'):
                        areas.setdefault(sub, []).append([q['q'], q['o'], a, get(sub, q.get('u', 0)), ex, '', q.get('lv', 1), 1, no, q.get('ty', '')])
                    ops = ''.join(f'<li{" class=k" if i == a else ""}>{e(o)}</li>' for i, o in enumerate(q['o']))
                    ans = f'Answer: {LET[a]}' if a >= 0 else 'No agreed answer: this question is left out of the test'
                    if q.get('nofig'): ans += '. The picture for this question is missing in our copy, so it is left out of the test'
                    onote = 'This copy prints one choice twice; it is shown once.' if q.get('dup') else 'One option cannot be read in this copy.' if q.get('hid') else 'This copy gives only three options.' if q.get('few') else ''
                    if onote: ops += f'</ol><p class="mps">{onote}</p><ol hidden>'
                    rows += f'<div class="mpq"><p><b>{q["n"]}.</b> {e(q["q"])}{tag(q)}</p><ol type="A">{ops}</ol><p class="mpa">{ans}{". " + e(ex) if ex else ""}</p></div>'
                    if a >= 0 and not q.get('nofig'):
                        k = nk(q['q']) + '|' + nk(q['o'][a]); seen_multi[k].append((p['slug'], q, sub, p))
                        if q.get('u') and sub in ('Biology', 'Chemistry', 'Physics'): unitq[(sub, q['u'])].append((p, q))
            order = [s for s, _, _ in SUBS if s in areas] if p.get('mixed') else [s['name'] for s in p['secs'] if s['name'] in areas]
            order = list(dict.fromkeys(order)); full = sum(len(areas[s]) for s in order)
            y = p['year']; rate = 1.1 if g.startswith('NUMS') else 1.0 if y >= 2025 else 1.05 if y >= 2022 else 1.0
            mins = max(5, round(full * rate / 5) * 5) if full not in (180,) else 180
            if g.startswith('NUMS') and full == 150: mins = 165
            dump(f'mdcat-paper-{p["slug"]}.json', {'name': p['title'], 'full': full, 'mins': mins, 'seq': 1, 'areas': [{'name': s, 'id': slugify(s), 'n': len(areas[s]), 'qs': areas[s]} for s in order], 'topics': T, **({'pass': 55} if y >= 2022 else {})})
            p['full'] = full
            by = f' of {p["by"]}' if p['by'] and p['key'] == 'official' else ''
            kn = KEYNOTE[p['key']].format(by=by) + (' Justujuu read through every answer on 29 December 2026; where we are sure the key is wrong, our answer is given with the reason.' if p['slug'] in READ else '')
            old = ('This paper is from before the present PMDC pattern: it has other weights, and some questions (plants, animal groups, ecology and a few physics topics) are outside today’s syllabus. Use it for extra practice after the papers of 2022 to 2026.' if y < 2022 else '')
            prev = ps[pi + 1] if pi + 1 < len(ps) else None; nxt = ps[pi - 1] if pi else None
            nav = '<div class="navrow">' + (f'<a class="btn ghost" href="{prev["slug"]}.html">‹ {e(prev["title"])}</a>' if prev else '<span></span>') + (f'<a class="btn" href="{nxt["slug"]}.html">{e(nxt["title"])} ›</a>' if nxt else f'<a class="btn" href="../past-papers.html">All past papers ›</a>') + '</div>'
            secs = ', '.join(s for s in order)
            body = head('../../', f'<a href="../../mdcat.html">MDCAT</a> › <a href="../past-papers.html#{GID[g]}">Past papers</a> › {e(p["title"])}', f'{e(p["title"])}: Past Paper with Answers',
                        f'{"Conducted by " + e(p["by"]) + ". " if p["by"] else ""}Take it as a timed test with a report by subject and unit, or read the questions first and open the answers when you are ready.',
                        '<a class="btn red" href="#testmount">Take this paper</a><a class="btn ghost" href="#read">Read the questions</a>')
            _c, here, exp = MT.status(p, READ)
            cnt = [['Questions in the real paper', str(exp) if exp else 'Not known to us'], ['Questions on this page', str(here)]] + ([['Without a safe answer: shown, not counted', str(nkey)]] if nkey else []) + ([['Picture missing: shown, not counted', str(nfig)]] if nfig else []) + [['Questions in the timed test', str(full)]]
            body += band(f'<p>{MT.badges(p, READ)}</p>' + tbl(['This paper', 'Number'], cnt) + (f'<p class="note">Our copy had {p["twice"]} question{"s" if p["twice"] > 1 else ""} typed twice. We kept one of each.</p>' if p.get('twice') else '')
                         + f'<div class="notice"><p><b>About this copy.</b> {e(kn)} {e(p["note"])} This is an unofficial copy typed from the paper, so small printing slips are possible.</p>{f"<p>{e(old)}</p>" if old else ""}</div>'
                         f'<div id="testmount" data-src="../../data/mdcat-paper-{p["slug"]}.json" data-title="{e(p["title"])}" data-subject="MDCAT past papers" data-path="mdcat/papers/{p["slug"]}.html" data-ur="0" data-pnote="The full paper keeps its own order{"" if not p.get("mixed") else " (subjects mixed, as printed)"}. {mins} minutes is {"the time of the real test" if y >= 2025 and full in (180, 150) else "our time limit for the questions we have"}. There is no negative marking."></div>', True)
            body += band(f'<h2>The questions</h2><p class="note">Sections: {e(secs)}. Answers are hidden so that you can try first.</p><p><button type="button" class="btn" id="mpt" aria-pressed="false">Show answers</button></p><div class="mplist hideans" id="mplist">{rows}</div>{nav}'
                         '<p class="note">Found a mistake? <a href="../../feedback.html">Tell us</a> the paper and the question number.</p>', False, 'read') + SHOWJS
            write(f'mdcat/papers/{p["slug"]}.html', page(f'mdcat/papers/{p["slug"]}.html', f'{p["title"]} Past Paper with Answers: Solved MCQs | Justujuu',
                  f'{p["title"]} past paper: the questions in the order of the paper, with answers and a free timed test that reports your result by subject and unit.', body, 'mdcat', head_extra='<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@type': 'LearningResource', 'name': p['title'] + ' past paper with answers', 'learningResourceType': 'Past examination paper', 'educationalLevel': 'HSSC / FSc Pre-Medical', 'inLanguage': 'en', 'isAccessibleForFree': True,
                  'url': f'https://justujuu.org/mdcat/papers/{p["slug"]}', 'about': [{'@type': 'Thing', 'name': x} for x in ['MDCAT', *order]], 'provider': {'@type': 'Organization', 'name': 'Justujuu', 'url': 'https://justujuu.org/'}}, ensure_ascii=False) + '</script>'))

    # ---------- past papers index ----------
    chips = lambda ps, up='': ''.join(f'<a href="{up}papers/{p["slug"]}.html">{e(re.sub(r"^(Punjab|Sindh|KP|Balochistan|Islamabad .SZABMU.|National|NUMS) (MDCAT|entry test|medical entry test) |^Islamabad medical entry test |^Sindh medical entry test ", "", p["title"]))}</a>' for p in ps)
    idx = head('../', MC + 'Past papers', 'MDCAT Past Papers with Answers, All Provinces', 'Papers of Punjab, Sindh, Khyber Pakhtunkhwa, Balochistan, Islamabad and NUMS, year by year. Each one opens as a timed test in its own order, with your result by subject and unit.',
               '<a class="btn red" href="#order">Which paper first?</a><a class="btn ghost" href="questions.html">Past questions by topic</a><a class="btn ghost" href="sample-papers.html">Sample papers</a>')
    idx += band('<h2>Which paper first?</h2><ol class="mdol"><li><b>Study first.</b> Finish at least half the units before you spend a full paper. Until then use <a href="questions.html">past questions by topic</a>.</li>'
                '<li><b>Then the papers of 2025 and 2026.</b> They have today’s pattern: 180 questions, 81 of them Biology. Take your own province’s first, then the others: all provinces follow the same syllabus.</li>'
                '<li><b>Then 2022 to 2024.</b> These had 200 questions, with more Physics and Chemistry, on nearly the same syllabus.</li><li><b>Older papers last.</b> They are good practice for Physics, Chemistry and English, but part of their Biology is no longer in the syllabus.</li>'
                '<li><b>After every paper</b>, read the notes of each unit where you lost marks, then redo the wrong questions with “Retest wrong or skipped”.</li></ol>', False, 'order')
    st = [MT.status(p, READ)[0] for p in PAP]
    idx += band('<h2>What the badges mean</h2><div class="chips pbf" role="group" aria-label="Show papers">' + '<button type="button" aria-pressed="true" data-pbf="">All</button>' + ''.join(f'<button type="button" aria-pressed="false" data-pbf="{c}">{MT.BADGE[c][1]}</button>' for c in ('full', 'part', 'rec', 'official', 'read', 'expl')) + '</div>'
                + tbl(['Badge', 'Meaning'], [['Complete', 'Our copy has as many questions as the real paper.'], ['Incomplete', 'Some questions are missing. The table shows how many we have.'], ['Full size not known', 'An old paper: we do not know how many questions it had.'], ['Recalled by candidates', 'No copy of the paper was released. Candidates remembered the questions.'], ['Official key', 'The answers follow the key of the university that held the test.'], ['Key printed with our copy', 'The key came with the paper and we could not compare it with an official one.'], ['No official key', 'The answers were worked out unofficially.'], ['Answers read through', 'Justujuu checked every answer one by one in December 2026.'], ['Every answer explained', 'Each question of the paper has an explanation. In other papers some questions have one; we add more in batches.']])
                + '<p id="pbn" class="note" role="status"></p>', True, 'badges')
    for i, g in enumerate(GROUPS):
        ps = bygrp[g]; new = [p for p in ps if p['year'] >= 2022]; oldp = [p for p in ps if p['year'] < 2022]
        idx += band(f'<h2>{e(g)}</h2><p class="note">{e(GWHO[g][:1].upper() + GWHO[g][1:])}.</p>' + (f'<h3>Present syllabus: 2022 to 2026</h3>{MT.paper_table(new, READ, e)}' if new else '') + (f'<details{"" if new else " open"}><summary><b>{"Older papers" if new else "Paper"}</b></summary>{MT.paper_table(oldp, READ, e)}</details>' if oldp else '') + (f'<p><a class="btn ghost" href="{PROVP[g]}.html">{e(g)}: what is asked most</a></p>' if g in PROVP else ''), i % 2 == 0, GID[g])
    idx += band('<h2>How reliable are the answers?</h2><p>Every paper’s page says where its answers come from: the official key, a key printed with the paper, or answers worked out without a key. We compared papers that share questions and read through the papers of 2000 to 2026 one by one; where a key is clearly wrong, the page gives our answer and the reason. Some copies lack a few questions, and the page says so.</p>'
                '<p>Not here: papers whose copies were too damaged to use, such as KP 2018, Sindh’s second test of 2023 and the older NUMS papers.</p>', False)
    write('mdcat/past-papers.html', page('mdcat/past-papers.html', 'MDCAT Past Papers with Answers: Punjab, Sindh, KP, Balochistan, Islamabad, NUMS | Justujuu',
          'Free MDCAT past papers up to 2026 for every province and NUMS, with answers, as timed online tests with a report by subject and unit.', idx + yt() + PBFJS, 'mdcat'))

    # ---------- past questions by unit ----------
    rnk = {'official': 0, 'printed': 1, 'worked': 1}
    has_uq = {}
    for (sub, num), L in unitq.items():
        seen = {}; stems = collections.defaultdict(set)
        for p, q in L: stems[nk(q['q'])].add(nk(q['o'][q['a']]))
        for p, q in sorted(L, key=lambda x: (0 if x[0]['slug'] in READ else 1, -x[0]['year'], rnk[x[0]['key']])):
            k = nk(q['q'])
            if len(stems[k]) > 1 and p['slug'] not in READ: continue      # two papers disagree on the answer
            if FIG.search(q['q']): continue
            if k in seen: seen[k][2].append(p['title']); continue
            seen[k] = (p, q, [p['title']])
        items = list(seen.values())[:100]
        if len(items) < 8: continue
        u = units[(sub, num)]; t = tp(sub, num); sl = f'{slugify(sub)}-{slugify(u["name"])}'; has_uq[(sub, num)] = f'questions/{sl}.html'
    for (sub, num), rel in has_uq.items():
        seen = {}; L = unitq[(sub, num)]; stems = collections.defaultdict(set)
        for p, q in L: stems[nk(q['q'])].add(nk(q['o'][q['a']]))
        for p, q in sorted(L, key=lambda x: (0 if x[0]['slug'] in READ else 1, -x[0]['year'], rnk[x[0]['key']])):
            k = nk(q['q'])
            if (len(stems[k]) > 1 and p['slug'] not in READ) or FIG.search(q['q']): continue
            if k in seen: seen[k][2].append(p['title']); continue
            seen[k] = (p, q, [p['title']])
        items = list(seen.values())[:100]; u = units[(sub, num)]; t = tp(sub, num); sl = rel[10:-5]
        dump(f'mdcat-q-{sl}.json', {'name': u['name'], 'slug': 'mdcat', 'topics': [{'name': f'{sub}: {u["name"]}', 'slug': '', 'url': t['path'], 'notes': True,
             'qs': [[q['q'], q['o'], q['a'], '', q.get('why', ''), 'Asked in: ' + ', '.join(dict.fromkeys(ts[:3])), 1] for p, q, ts in items]}]})
        rows = ''.join(f'<div class="mpq"><p><b>{i}.</b> {e(q["q"])}</p><ol type="A">{"".join(f"<li{chr(32) + chr(99) + "lass=k" if j == q["a"] else ""}>{e(o)}</li>" for j, o in enumerate(q["o"]))}</ol><p class="mpa">Answer: {LET[q["a"]]}. {e(q.get("why", ""))}</p><p class="mps">{e(", ".join(dict.fromkeys(ts[:3])))}</p></div>' for i, (p, q, ts) in enumerate(items, 1))
        ks = [k for k in sorted(has_uq, key=lambda x: ([a for a, _, _ in SUBS].index(x[0]), x[1]))]; ii = ks.index((sub, num))
        nav = '<div class="navrow">' + (f'<a class="btn ghost" href="{has_uq[ks[ii-1]][10:]}">‹ {e(units[ks[ii-1]]["name"][:36])}</a>' if ii else '<span></span>') + (f'<a class="btn" href="{has_uq[ks[ii+1]][10:]}">{e(units[ks[ii+1]]["name"][:36])} ›</a>' if ii + 1 < len(ks) else '<a class="btn" href="../questions.html">All topics ›</a>') + '</div>'
        body = head('../../', f'<a href="../../mdcat.html">MDCAT</a> › <a href="../questions.html">Past questions by topic</a> › {e(sub)}', f'MDCAT Past Questions: {e(u["name"])}', f'Questions on this {e(sub)} unit asked in MDCAT and earlier medical entry tests, newest first, with the papers they came from.',
                    f'<a class="btn red" href="#testmount">Take a test</a><a class="btn ghost" href="../../{t["npath"]}">Read the notes first</a><a class="btn ghost" href="../../{t["path"]}">Practice with explanations</a>')
        body += band(f'<div id="testmount" data-src="../../data/mdcat-q-{sl}.json" data-title="Past questions: {e(u["name"])}" data-subject="MDCAT past questions" data-path="mdcat/{rel}" data-ur="0"></div>', True)
        body += band(f'<h2>The questions</h2><p class="note">Sorted into units by a computer program, so now and then one may belong to a neighbouring unit. Answers follow the key of the paper.</p><p><button type="button" class="btn" id="mpt" aria-pressed="false">Show answers</button></p><div class="mplist hideans" id="mplist">{rows}</div>{nav}', False, 'read') + SHOWJS
        write('mdcat/' + rel, page('mdcat/' + rel, f'{u["name"]}: MDCAT {sub} Past Questions with Answers | Justujuu', f'MDCAT past questions on {u["name"]} ({sub}) from the papers of all provinces, with answers and a free test.', body, 'mdcat'))
    # English and Logical Reasoning: by kind of question (audit item 9)
    KU = {'Tenses and verb forms': 2, 'Prepositions': 3, 'Punctuation and spelling': 3, 'Active and passive voice': 4, 'Direct and indirect speech': 4, 'Finding the error': 5, 'Choosing the correct sentence': 5}
    LRD = {'Cause and effect': 'Which event explains the other?', 'Course of action': 'Which step should be taken?', 'Series and patterns': 'What comes next?', 'Deductions': 'What follows from the statements?', 'Relations, order and seating': 'Families, rows, directions and places.', 'Arithmetic and quantity': 'Short sums in words.'}
    kinds = collections.defaultdict(list)
    for p in PAP:
        for s in p['secs']:
            for q in s['qs']:
                sub = q.get('s', s['name'])
                if q['a'] < 0 or FIG.search(q['q']) and sub == 'English': continue
                k = MM.eng_kind(q) if sub == 'English' else MM.lr_kind(q) if sub == 'Logical Reasoning' else None
                if k: kinds[(sub, k)].append((p, q))
    KP = [('English', k, d) for k, d in MM.ENG] + [('Logical Reasoning', k, d) for k, d in LRD.items()]
    kpages = []
    for sub, k, d in KP:
        seen = {}; L = kinds[(sub, k)]; stems = collections.defaultdict(set); kk = lambda q: nk(q['q']) + ('|' + '|'.join(sorted(map(nk, q['o']))) if len(nk(q['q'])) < 60 else '')
        for p, q in L: stems[kk(q)].add(nk(q['o'][q['a']]))
        for p, q in sorted(L, key=lambda x: (0 if x[0]['slug'] in READ else 1, -x[0]['year'], rnk[x[0]['key']])):
            if len(stems[kk(q)]) > 1 and p['slug'] not in READ: continue
            if kk(q) in seen: seen[kk(q)][2].append(p['title'])
            else: seen[kk(q)] = (p, q, [p['title']])
        items = list(seen.values())[:100]; assert len(items) >= 5, (sub, k, len(items)); kpages.append((sub, k, d, f'{slugify(sub)}-{slugify(k)}', items))
    for i, (sub, k, d, sl, items) in enumerate(kpages):
        num = MM.LRT[k] if sub != 'English' else KU.get(k, 1); tq = tp(sub, num)
        dump(f'mdcat-q-{sl}.json', {'name': k, 'slug': 'mdcat', 'topics': [{'name': f'{sub}: {k}', 'slug': '', 'url': tq['path'], 'notes': True, 'qs': [[q['q'], q['o'], q['a'], '', q.get('why', ''), 'Asked in: ' + ', '.join(dict.fromkeys(ts[:3])), 1] for p, q, ts in items]}]})
        rows = ''.join(f'<div class="mpq"><p><b>{j}.</b> {e(q["q"])}{tag(q)}</p><ol type="A">' + ''.join(f'<li{" class=k" if x == q["a"] else ""}>{e(o)}</li>' for x, o in enumerate(q['o'])) + f'</ol><p class="mpa">Answer: {LET[q["a"]]}. {e(q.get("why", ""))}</p><p class="mps">{e(", ".join(dict.fromkeys(ts[:3])))}</p></div>' for j, (p, q, ts) in enumerate(items, 1))
        nx = kpages[i + 1] if i + 1 < len(kpages) else None
        body = head('../../', f'<a href="../../mdcat.html">MDCAT</a> › <a href="../questions.html">Past questions by topic</a> › {e(sub)}', f'MDCAT {e(sub)} Past Questions: {e(k)}', f'{e(d)} Real questions from MDCAT and earlier medical entry tests, newest first, with the papers they came from.',
                    f'<a class="btn red" href="#testmount">Take a test</a><a class="btn ghost" href="../../{tq["npath"]}">Read the notes first</a><a class="btn ghost" href="../../{tq["path"]}">Practice with explanations</a>')
        body += band(f'<div id="testmount" data-src="../../data/mdcat-q-{sl}.json" data-title="{e(sub)}: {e(k)}" data-subject="MDCAT past questions" data-path="mdcat/questions/{sl}.html" data-ur="0"></div>', True)
        body += band('<h2>The questions</h2><p class="note">Sorted by a computer program, so now and then one may belong to another kind. Answers follow the key of the paper. Questions from 2000 to 2026 were read through by Justujuu, and each of them has an explanation or a note.</p><p><button type="button" class="btn" id="mpt" aria-pressed="false">Show answers</button></p>'
                     f'<div class="mplist hideans" id="mplist">{rows}</div><div class="navrow"><a class="btn ghost" href="../questions.html#{slugify(sub)}">All {e(sub)} kinds</a>' + (f'<a class="btn" href="{nx[3]}.html">{e(nx[1])} ›</a>' if nx else '<a class="btn" href="../questions.html">All topics ›</a>') + '</div>', False, 'read') + SHOWJS
        write(f'mdcat/questions/{sl}.html', page(f'mdcat/questions/{sl}.html', f'MDCAT {sub}: {k}, Past Questions with Answers | Justujuu', f'MDCAT {sub} past questions of one kind, {k.lower()}, from the papers of all provinces, with answers and a free test.', body, 'mdcat'))
    qb = head('../', MC + 'Past questions by topic', 'MDCAT Past Questions by Topic', 'Real questions from the past papers, sorted by syllabus unit. Read a unit’s notes, try its past questions, and you see at once how it is asked.', '<a class="btn red" href="#Biology">Biology</a><a class="btn ghost" href="#Chemistry">Chemistry</a><a class="btn ghost" href="#Physics">Physics</a><a class="btn ghost" href="#english">English</a><a class="btn ghost" href="#logical-reasoning">Logical Reasoning</a><a class="btn ghost" href="past-papers.html">Full papers</a>')
    for i, s in enumerate(('Biology', 'Chemistry', 'Physics')):
        qb += band(f'<h2>{s}</h2>' + ''.join(f'<div class="topic"><a class="t" href="{has_uq[(s, u["num"])]}">{u["num"]}. {e(u["name"])}</a><a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{has_uq[(s, u["num"])]}#testmount">Test</a></div>' for x in MD if x['name'] == s for u in x['units'] if (s, u['num']) in has_uq), i % 2 == 0, s)
    for j, sub in enumerate(('English', 'Logical Reasoning')):
        qb += band(f'<h2>{sub}</h2><p class="note">Sorted by kind of question.</p>' + ''.join(f'<div class="topic"><a class="t" href="questions/{sl}.html">{e(k)}</a><a class="btn ghost" style="min-height:40px;padding:6px 14px" href="questions/{sl}.html#testmount">Test</a></div>' for s2, k, d, sl, _ in kpages if s2 == sub), j % 2 == 1, slugify(sub))
    write('mdcat/questions.html', page('mdcat/questions.html', 'MDCAT Past Questions by Topic: All Five Subjects | Justujuu', 'MDCAT past questions sorted by topic for Biology, Chemistry, Physics, English and Logical Reasoning, with answers and free tests.', qb + yt(), 'mdcat'))

    # ---------- sample papers: past questions of the read-through papers, mixed across provinces, in the official pattern ----------
    byq = {(p['slug'], q['n']): (p, q) for p in PAP for s in p['secs'] for q in s['qs']}   # fixed list since the audit of 29 Dec 2026
    NS = 6; dealt = []
    for i in range(1, NS + 1):
        pk = [x for x in MM.js('sample_picks.json') if x[0] == i]; dealt.append([(s, [byq[(sl, n)] for _, s2, sl, n in pk if s2 == s]) for s, _, _ in SUBS])
        for (s, part), (_, n, _) in zip(dealt[-1], SUBS):
            assert len(part) == n, (i, s, len(part))
            for p, q in part: assert q['a'] >= 0 and len(q['o']) == 4 and q.get('why') and q.get('ty'), ('sample question without an answer or explanation', p['slug'], q['n'])
    allk = [nk(q['q']) for d in dealt for _, part in d for _, q in part]; assert len(allk) == len(set(allk)), 'sample papers share a question'
    sp = ''
    for i, d in enumerate(dealt, 1):
        T, get = topic_list(); ar = []; no = 0
        for s, part in d:
            qs = []
            for p, q in part: no += 1; qs.append([q['q'], q['o'], q['a'], get(s, q.get('u', 0)), q.get('why', ''), f'{p["title"]}, question {q["n"]}', q['lv'], 1, no, q['ty']])
            ar.append({'name': s, 'id': slugify(s), 'n': len(qs), 'qs': qs})
        dump(f'mdcat-sample-{i}.json', {'name': f'MDCAT Sample Paper {i}', 'full': 180, 'mins': 180, 'pass': 55, 'seq': 1, 'areas': ar, 'topics': T})
        nav = '<div class="navrow">' + (f'<a class="btn ghost" href="sample-paper-{i-1}.html">‹ Sample Paper {i-1}</a>' if i > 1 else '<span></span>') + (f'<a class="btn" href="sample-paper-{i+1}.html">Sample Paper {i+1} ›</a>' if i < NS else '<a class="btn" href="sample-papers.html">All sample papers ›</a>') + '</div>'
        b = head('../', MC + f'<a href="sample-papers.html">Sample papers</a> › Paper {i}', f'MDCAT Sample Paper {i}', '180 MCQs in 3 hours, in PMDC’s pattern: Biology 81, Chemistry 45, Physics 36, English 9 and Logical Reasoning 9. No negative marking.', '<a class="btn red" href="#testmount">Start the paper</a><a class="btn ghost" href="sample-papers.html">All sample papers</a>')
        b += band(f'<div id="testmount" data-src="../data/mdcat-sample-{i}.json" data-title="MDCAT Sample Paper {i}" data-subject="MDCAT sample papers" data-path="mdcat/sample-paper-{i}.html" data-ur="0" data-pnote="A fixed paper: everyone gets the same 180 questions. Sit it in one go, with no book and no phone calls. If you must stop, this browser keeps your answers, but the clock goes on."></div>', True)
        b += band(f'<h2>After the paper</h2><ol class="mdol"><li>Look at your marks by subject: 99 of 180 (55%) is the pass mark for MBBS. Admission needs much more, so aim for 85% and above.</li><li>Open “Topic-wise analysis” and note the units with wrong answers.</li><li>Read those units’ notes the same day, then use “Retest wrong or skipped”.</li></ol>{nav}')
        write(f'mdcat/sample-paper-{i}.html', page(f'mdcat/sample-paper-{i}.html', f'MDCAT Sample Paper {i}: 180 MCQs in the PMDC Pattern | Justujuu', f'Free MDCAT Sample Paper {i}: 180 real past questions from all provinces in the PMDC pattern, timed, with a report by subject and unit.', b, 'mdcat'))
        sp += f'<a class="gtool" href="sample-paper-{i}.html"><b>Sample Paper {i}</b><span>180 MCQs · 3 hours · fixed paper</span></a>'
    b = head('../', MC + 'Sample papers', 'MDCAT Sample Papers', 'Full-length papers in PMDC’s pattern, made of real questions from the papers of 2025 and 2026, mixed across the provinces. No question comes twice, and every answer has an explanation.', '<a class="btn red" href="sample-paper-1.html">Start Sample Paper 1</a><a class="btn ghost" href="../exams/mdcat-mock-test.html">Unlimited mock tests</a>')
    b += band(f'<div class="gtools4">{sp}</div>') + band('<h2>Which test should I take?</h2>' + tbl(['Test', 'What it is', 'Best time'], [
        ['<a href="diagnostic.html">Diagnostic test</a>', 'One question from every unit', 'On the first day'],
        ['Unit tests', 'Ten or more questions on one unit, with explanations', 'The day you finish a unit'],
        ['<a href="../exams/mdcat-mock-test.html">Mock test</a>', 'A new 180-question paper each time, every answer explained; shorter lengths too', 'Every two weeks, then every week'],
        ['<a href="sample-paper-1.html">Sample papers</a>', 'Fixed papers of real past questions', 'In the last month, one or two a week'],
        ['<a href="past-papers.html">Past papers</a>', 'The papers as they were held', 'In the last six weeks'],
        ['<a href="nums.html">NUMS practice papers</a>', 'Paper I and Paper II in the NUMS pattern', 'If you also apply to NUMS']]) + '<p class="note">The sample papers use questions that also appear in the past papers of 2025 and 2026. If you want them to be new to you, sit the sample papers first.</p>', True)
    write('mdcat/sample-papers.html', page('mdcat/sample-papers.html', 'MDCAT Sample Papers: Free Full-Length Tests in the PMDC Pattern | Justujuu', 'Free full-length MDCAT sample papers in the PMDC pattern of 180 MCQs, timed, with answers and a report by unit.', b + yt(), 'mdcat'))

    # ---------- question banks and the diagnostic (three versions, own questions) ----------
    no = MT.banks(G, {**globals(), **locals()})
    b = head('../', MC + 'Diagnostic test', 'MDCAT Diagnostic Test: Where Do You Stand?', 'One question from every unit of the PMDC syllabus, about one hour. Your result is weighted like the real paper and lists the units to study first, with links to their notes.', '<a class="btn red" href="#testmount">Start the diagnostic</a><a class="btn ghost" href="study-plan.html">Study plans</a>')
    b += band('<h2>Three versions</h2><p>Version A is for your first day. Take B in the middle of your preparation and C about six weeks before the test. The three have no question in common, and none of their questions is used in our mocks, so a better result means that you have really learnt more.</p>'
              '<div class="chips dvs" role="group" aria-label="Version"><a href="diagnostic.html" data-dv="a">Version A: first day</a><a href="diagnostic.html?v=b" data-dv="b">Version B: halfway</a><a href="diagnostic.html?v=c" data-dv="c">Version C: near the test</a></div>'
              '<div id="testmount" data-src="../data/mdcat-diagnostic-a.json" data-title="MDCAT Diagnostic Test A" data-subject="MDCAT" data-path="mdcat/diagnostic.html" data-ur="0" data-pnote="One question from every unit, in syllabus order. Do not look anything up. If you have not studied a unit, skip it: a skipped question tells you the same thing as a wrong one."></div>' + DVJS, True)
    b += band('<h2>How to read your result</h2>' + tbl(['Weighted result', 'What it means', 'What to do'], [
        ['Below 40%', 'The basics are not firm yet. That is normal at the start of FSc.', 'Take the long plan. In every unit begin with “Start here: explained from zero”.'],
        ['40% to 60%', 'You know part of each subject.', 'Take the 12-week plan. Start with the units you got wrong or skipped.'],
        ['60% to 80%', 'A good base.', 'Study only the weak units, then move to past papers early.'],
        ['Above 80%', 'You are close to a merit score.', 'Go straight to <a href="past-papers.html">past papers</a> and <a href="sample-papers.html">sample papers</a>, and polish the units where you slip.']])
        + '<p><b>How the result is weighted.</b> In the real paper Biology gives 45% of the marks, Chemistry 25%, Physics 20%, English 5% and Logical Reasoning 5%. The diagnostic has one question for each unit, so we multiply your share in each subject by the real marks of that subject. The answer is a mark out of 180. It is an estimate, not a promise.</p><p class="note">One question cannot prove that you know a unit. Treat a right answer as “probably fine” and a wrong or skipped one as “study this”.</p>')
    write('mdcat/diagnostic.html', page('mdcat/diagnostic.html', 'MDCAT Diagnostic Test: Free, One Question from Every Unit | Justujuu', 'Free MDCAT diagnostic test: one question from every unit of the PMDC syllabus, with your level in each subject and the units to study first.', b, 'mdcat'))

    # ---------- quick-revision sheets ----------
    qr = []
    for s in MD:
        if not s['quick']: continue
        sl = f'quick-revision-{slugify(s["name"])}'; qr.append((s['name'], sl))
        b = head('../', MC + 'Quick revision', f'MDCAT {s["name"]}: Quick Revision', {'Biology': 'The numbers and names that MDCAT asks for again and again, on one page.', 'Chemistry': 'Formulas, reagents and tests on one page.', 'Physics': 'Formulas, units and constants on one page.', 'English': 'Grammar rules, prepositions and figures of speech on one page.', 'Logical Reasoning': 'Rules for series, deductions, puzzles and causes on one page.'}[s['name']] + ' Read it in the last weeks and on the evening before the test.', f'<a class="btn red" href="../mcqs/mdcat-{slugify(s["name"])}.html#testmount">Mixed {s["name"]} test</a><a class="btn ghost" href="../mdcat.html#course">All units</a>')
        b += band(f'<article class="notes prose">{re.sub(r"(<table>.*?</table>)", r"<div class=scroll>\1</div>", s["quick"], flags=re.S).replace("@UP@", "../")}</article>')
        write(f'mdcat/{sl}.html', page(f'mdcat/{sl}.html', f'MDCAT {s["name"]} Quick Revision: { {"Biology": "Numbers and Names", "Physics": "Formulas and Units", "Chemistry": "Formulas, Reagents and Tests", "English": "Grammar Rules"}.get(s["name"], "Rules and Methods") } | Justujuu', f'One-page MDCAT {s["name"]} revision sheet on the PMDC syllabus.', b + yt(), 'mdcat'))

    # ---------- study plans ----------
    seqs = {s['name']: [(s['name'], u['num']) for u in s['units']] for s in MD}
    merged = sorted(((i + .5) / len(v), k, x) for k, v in seqs.items() for i, x in enumerate(v)); merged = [x for _, _, x in merged]
    def ulink(x):
        t = tp(*x); q = has_uq.get(x)
        return (f'<b>{e(x[0])} {x[1]}:</b> <a href="../{t["npath"]}">{e(units[x]["name"])}</a> · <a href="../{t["path"]}#testmount">test</a>' + (f' · <a href="{q}">past questions</a>' if q else ''))
    def plan(pid, title, who, nw, study, last):
        out = f'<h2>{title}</h2><p>{who}</p>'; per = [merged[round(i * len(merged) / study):round((i + 1) * len(merged) / study)] for i in range(study)]
        assert sum(per, []) == merged
        for w in range(1, nw + 1):
            items = []
            if w == 1: items.append(('diag', '<a href="diagnostic.html">Diagnostic test</a>, and read the <a href="guide.html">guide to MDCAT</a>'))
            if w <= study:
                items += [(ukey(*x), ulink(x)) for x in per[w - 1]]
                items.append((f'{pid}-w{w}-m', 'Redo the week’s mistakes on <a href="../revision.html">My revision</a>'))
                if w % (2 if nw < 20 else 4) == 0: items.append((f'{pid}-w{w}-t', '<a href="../exams/mdcat-mock-test.html">Mock test</a>, 50 questions, exam timing'))
            else: items += [(f'{pid}-w{w}-{i}', x) for i, x in enumerate(last[w - study - 1])]
            out += f'<details class="mdw"{" open" if w == 1 else ""}><summary><b>Week {w}</b> <span class="mdwc"></span></summary>' + ''.join(f'<label class="mdt"><input type="checkbox" data-mk="{k}"><span>{x}</span></label>' for k, x in items) + '</details>'
        return f'<div class="mdplan" id="{pid}">{out}</div>'
    P = lambda sl: f'<a href="papers/{sl}.html">{e(next(p["title"] for p in PAP if p["slug"] == sl))}</a>'
    S = lambda i: f'<a href="sample-paper-{i}.html">Sample Paper {i}</a>'
    REV = 'Quick-revision sheets: ' + ', '.join(f'<a href="{sl}.html">{n}</a>' for n, sl in qr)
    WEAK = 'Read again the notes of the units where you lost marks this week'
    long_last = [[S(1), S(2), WEAK], [P('punjab-2025'), P('sindh-2025'), WEAK], [P('kp-2025'), P('islamabad-2025'), REV, WEAK], [P('balochistan-2025'), S(min(3, NS)), WEAK], [P('punjab-2026'), P('kp-2026'), REV, WEAK], [P('islamabad-2026'), 'Your own province’s 2026 paper, if you have not sat it', REV, 'Two light days before the test: only the revision sheets and your mistake list']]
    mid_last = [[S(1), P('punjab-2025'), P('kp-2025'), WEAK], [S(2), P('sindh-2025'), P('islamabad-2025'), REV, WEAK], [P('punjab-2026'), P('kp-2026'), P('islamabad-2026'), REV, 'Two light days before the test: only the revision sheets and your mistake list']]
    fast_last = [[S(1), S(2), P('punjab-2025'), REV, WEAK], [P('punjab-2026'), P('kp-2026'), P('islamabad-2026'), REV, 'Two light days before the test: only the revision sheets and your mistake list']]
    b = head('../', MC + 'Study plans', 'MDCAT Study Plans: Week by Week', 'Pick the plan that fits your time. Every plan covers all units of the PMDC syllabus, then turns to sample and past papers. Tick what you finish: this browser remembers it, and the MDCAT page shows your next step.',
             '<a class="btn red" href="#p24">24 weeks, with FSc</a><a class="btn ghost" href="#p12">12 weeks</a><a class="btn ghost" href="#p6">6 weeks</a>')
    b += band('<div class="notice"><p><b>Do you miss days?</b> Then use <a href="my-plan.html">My plan</a>. You give a date and your free hours, and it moves unfinished work forward by itself. The three plans on this page stay the same for everyone.</p></div><h2>How to study one unit</h2><ol class="mdol"><li><b>Read “Start here: explained from zero”.</b> It gives the idea in plain words, with a short Urdu summary.</li><li><b>Learn the difficult words.</b> Each unit has a table with Urdu meanings.</li><li><b>Read the detailed notes</b> with your textbook open, and write one page of your own.</li>'
              '<li><b>Take the unit test.</b> Below 70%? Read the explanations, then test again the next day.</li><li><b>Try the unit’s past questions</b> to see how it is asked.</li><li><b>Come back.</b> Wrong answers return by themselves on <a href="../revision.html">My revision</a> after 1, 3, 7 and 14 days.</li></ol>'
              '<p><b>Where the marks are:</b> Biology 45%, Chemistry 25%, Physics 20%, English 5%, Logical Reasoning 5%. Give Biology nearly half your time, but do not leave out the small parts: 18 easy marks can decide a seat.</p>')
    b += band(plan('p24', '24 weeks, alongside FSc', 'About two hours a day beside college. Best if you are in second year now. Three or four units a week for eighteen weeks, then six weeks of papers.', 24, 18, long_last), True)
    b += band(plan('p12', '12 weeks', 'Four to five hours a day, for students whose FSc papers are over or who are repeating. Seven units a week, then three weeks of papers.', 12, 9, mid_last))
    b += band(plan('p6', '6 weeks: fast revision', 'Six or more hours a day, for students who have studied everything once. If much of it is new, use this plan for the units you find easy and give the time to Biology first.', 6, 4, fast_last), True) + TICKJS
    write('mdcat/study-plan.html', page('mdcat/study-plan.html', 'MDCAT Study Plan: 24, 12 and 6 Weeks, Unit by Unit | Justujuu', 'Free MDCAT study plans for 24, 12 and 6 weeks: every unit of the PMDC syllabus with notes, tests and past papers, and boxes to tick.', b + yt(), 'mdcat'))

    # ---------- guide ----------
    pat = tbl(['Subject', 'MCQs', 'Share'], [[f'<a href="../mcqs/mdcat-{slugify(s)}.html">{s}</a>', str(n), f'{round(n / 1.8)}%'] for s, n, _ in SUBS] + [['<b>Total</b>', '<b>180</b>', '3 hours']])
    faq = [('Is there negative marking in MDCAT?', 'No. Answer every question, even if you must guess.'),
           ('How many marks do I need to pass?', '55% for MBBS (99 of 180) and 50% for BDS (90 of 180). Passing only makes you eligible; seats go by merit, and the last merit of public colleges is far higher.'),
           ('Is the syllabus the same in every province?', 'Yes. PMDC sets one curriculum for the whole country. Each province’s university sets its own paper from it.'),
           ('Which books should I use?', 'Your own board’s FSc textbooks of Biology, Chemistry and Physics come first. Use the units here to know what is in the syllabus and to test yourself.'),
           ('Can I take the test in another province?', 'No, with one exception. For 2026 PMDC said that you sit the test in the province or region of your domicile. Candidates with a Sindh domicile could also choose Islamabad. A centre cannot be changed after you choose it.'),
           ('How long is an MDCAT result valid?', 'Three years under the PMDC Act. In November 2026 a National Assembly committee recommended one year from the next academic year, so check PMDC’s notice before you rely on an old result.'),
           ('Do I need a separate test for the Army medical colleges?', 'Yes. NUMS holds its own MDCAT for the Army Medical College and its other colleges. The syllabus is close, so you can prepare for both together.'),
           ('When will MDCAT 2027 be held?', FACTS['next']),
           ('Is everything here free?', 'Yes: notes, tests, past papers and plans. You can use them without an account; a free account keeps your results.')]
    b = head('../', MC + 'Complete guide', 'What Is MDCAT? The Complete Guide for Beginners', 'The Medical and Dental College Admission Test, held once a year under the Pakistan Medical and Dental Council (PMDC), is the test you must pass to enter an MBBS or BDS college in Pakistan. Everything a new student needs is on this page.',
             '<a class="btn red" href="diagnostic.html">Take the diagnostic test</a><a class="btn ghost" href="study-plan.html">Choose a study plan</a><a class="btn ghost" href="aggregate-calculator.html">Aggregate calculator</a>')
    b += band(f'<div class="notice"><p><b>Next test.</b> {e(FACTS["next"])} {e(FACTS["last"])} Watch <a href="https://pmdc.pk" target="_blank" rel="noopener">pmdc.pk</a> for the notice.</p></div><h2>The paper</h2>{pat}'
              '<ul><li>Paper-based, in English, all multiple choice, four options each.</li><li>One mark for a right answer. No negative marking.</li><li>PMDC’s difficulty mix: 15% easy, 70% moderate, 15% difficult.</li><li>Every unit of the curriculum can be asked: see <a href="../mdcat.html#course">all units</a>.</li></ul>'
              '<p class="note">This is the pattern of 2025 and 2026. PMDC may change it for 2027.</p>')
    b += band('<h2>Who can apply</h2><ul><li>FSc Pre-Medical (HSSC) passed, or second-year result awaited; or an equivalent such as A levels with an IBCC equivalence certificate.</li><li>For admission in 2026-27 PMDC’s rules ask for at least 60% in HSSC for open-merit seats, with Biology, Chemistry, and Physics or Mathematics.</li></ul>'
              '<h2>Who holds the test</h2>' + tbl(['Area', 'University in 2026'], [['Punjab', 'University of Health Sciences (UHS), Lahore'], ['Sindh', 'Sukkur IBA University'], ['Khyber Pakhtunkhwa', 'Khyber Medical University (KMU), Peshawar'], ['Balochistan', 'Bolan University of Medical and Health Sciences (BUMHS), Quetta'], ['Islamabad, AJK, Gilgit-Baltistan and overseas (Riyadh)', 'Shaheed Zulfiqar Ali Bhutto Medical University (SZABMU), Islamabad']]), True)
    b += band('<h2>From registration to admission</h2><ol class="mdol"><li><b>PMDC’s notice.</b> It gives the dates, fee and pattern. In 2026 registration opened on 22 June. The normal period was extended from 8 to 13 July, and the late period from 13 to 18 July. When the test was moved from 16 August to 20 September, registration opened again from 17 to 21 August.</li><li><b>Register online</b> on PMDC’s portal (mdcat.pmdc.pk in 2026). Keep ready: CNIC, B-form or passport, domicile, matric and FSc details, a recent photograph, your own mobile number and email. In 2026 the fee was Rs 9,000, or Rs 13,000 in the late period (Rs 45,000 and Rs 55,000 for the centre in Riyadh). It is not returned.</li><li><b>Roll number slip.</b> Download and print it; check your centre the day before.</li>'
              '<li><b>The test.</b> Three hours, on paper.</li><li><b>Result.</b> The university publishes it; in 2026 Punjab’s came four days after the test.</li><li><b>Apply for admission</b> to the provincial admitting body for public colleges, and to private colleges as their notices say. See the dates below.</li></ol>'
              '<h2 id="dates">Last dates for admissions 2026-27</h2>' + tbl(['College', 'First date in PMDC’s regulations', 'Extended date'], [['Public medical (MBBS)', '31 December 2026', '<b>15 January 2027</b>'], ['Private medical (MBBS)', '31 January 2027', '<b>28 February 2027</b>'], ['Public dental (BDS)', '15 February 2027', '<b>2 March 2027</b>'], ['Private dental (BDS)', '28 February 2027', '<b>31 March 2027</b>']])
              + '<p>These are the days by which <b>colleges must finish admissions</b>. They are not the last days to apply. The admitting body of your province closes its applications weeks earlier, so follow its notice. PMDC’s extension is dated 24 December 2026 and is described as a one-time step. We have it from news reports, not from PMDC’s own page, so confirm it on <a href="https://pmdc.pk" target="_blank" rel="noopener">pmdc.pk</a>.</p>'
              '<h2 id="domicile">Domicile: where you sit the test and where you can study</h2><ul><li><b>The test.</b> You sit it in the province or region of your domicile. A Sindh domicile could also choose Islamabad in 2026.</li><li><b>Islamabad (SZABMU)</b> takes candidates of Islamabad, AJK, Gilgit-Baltistan and the overseas centre.</li><li><b>Public seats.</b> Each province gives its open-merit seats to its own domicile holders and keeps some seats for other regions. These rules are made by the provinces, not by PMDC, so read the prospectus of the admitting body.</li><li><b>NUMS</b> stated no domicile rule for its test in 2026. You choose two cities in order of preference.</li></ul>'
              '<h2 id="overseas">Overseas and self-finance seats</h2><p>PMDC’s 2026 regulations allow up to 15% of seats in private colleges for expatriate and self-finance students. They may use a foreign test in place of MDCAT: SAT-II with at least 550 in each subject, a foreign MCAT, or UCAT.</p>'
              '<h2>How merit is made</h2>' + tbl(['Part', 'Weight'], [['MDCAT', '50%'], ['FSc (HSSC) or equivalent', '40%'], ['Matric (SSC) or equivalent', '10%']]) + '<p>Example: matric 90%, FSc 88%, MDCAT 85% gives 9 + 35.2 + 42.5 = <b>86.7%</b>. Try yours in the <a href="aggregate-calculator.html">aggregate calculator</a>.</p>')
    b += band('<h2>Three hours in the hall</h2><ol class="mdol"><li><b>Biology first, about 70 minutes.</b> Most of it is recall: under a minute each.</li><li><b>Chemistry, about 45 minutes.</b></li><li><b>Physics, about 40 minutes.</b> Mark the long numericals and come back to them.</li><li><b>English and Logical Reasoning, about 15 minutes.</b></li><li><b>Last ten minutes:</b> fill every empty bubble. A guess costs nothing.</li></ol><p>Fill the bubbles page by page, not all at the end, and check the question number each time you turn a page.</p>'
              '<h2>Mistakes that cost seats</h2><ul><li>Reading only, without tests. Marks come from practice.</li><li>Leaving English and Logical Reasoning for the last week.</li><li>Learning facts outside the syllabus while units inside it are weak.</li><li>Sitting paper after paper without studying the mistakes.</li><li>Waiting for the date before starting.</li></ul>', True)
    b += band('<h2>NUMS: the Army medical colleges</h2><p>The National University of Medical Sciences holds a separate MDCAT. In 2026 it was advertised for 23 August and held on Sunday 13 September. Registration ran from 18 May to 8 June, with a late period to 15 June. The fee was Rs 7,500, or Rs 8,500 late. Paper I has 150 MCQs in 2 hours 45 minutes: Biology 55, Chemistry 40, Physics 40, English 15. Paper II has 50 psychological questions in 15 minutes. There is no negative marking, and the pass marks are 55% (MBBS) and 50% (BDS).</p><p>A NUMS result counts only for NUMS colleges and only for that year.</p><p><a class="btn" href="nums.html">NUMS section: syllabus, notes and practice papers</a> <a class="btn ghost" href="../exams/mdcat-nums-mock-test.html">NUMS mock test</a> <a class="btn ghost" href="past-papers.html#nums">NUMS past papers</a></p>', False, 'nums')
    b += band('<h2>Common questions</h2>' + ''.join(f'<details><summary><b>{e(q)}</b></summary><p>{e(a)}</p></details>' for q, a in faq) + '<p class="note">Checked on 29 December 2026 against PMDC’s notice of MDCAT 2026 and its curriculum, NUMS’s website and news reports. Rules change every year: the notice on <a href="https://pmdc.pk" target="_blank" rel="noopener">pmdc.pk</a> is final. Official syllabus: <a href="https://www.pmdc.pk/Documents/Syllabus/Uniform%20Curriculum%20MDCAT-2025%20%20Final%20(26-05-2025).pdf" target="_blank" rel="noopener">PMDC’s MDCAT curriculum (PDF)</a>, used for 2025 and 2026.</p>', True, 'faq')
    X = lambda u, x: f'<a href="{u}" target="_blank" rel="noopener">{x}</a>'
    b += band('<h2>Sources for the facts on this page</h2><p class="note">All read on 29 December 2026.</p>' + tbl(['Fact', 'Source', 'Kind'], [
        ['Who can apply, merit 50-40-10, first last dates, overseas seats', X('https://pmdc.pk/Documents/law/PM&amp;DC%20(ADMISSIONS,%20CURRICULUM%20AND%20CONDUCT)%20POLICY%20AND%20REGULATIONS%202026.pdf', 'PMDC Admissions Regulations 2026 (PDF)'), 'Official'],
        ['Syllabus and weights', X('https://www.pmdc.pk/Documents/Syllabus/Uniform%20Curriculum%20MDCAT-2025%20%20Final%20(26-05-2025).pdf', 'PMDC Uniform Curriculum (PDF)'), 'Official'],
        ['NUMS dates, fee, papers', X('https://numspak.edu.pk/upload/media/2026-Advertisement-for-NUMS-MDCAT-2026_1779075470.pdf', 'NUMS MDCAT 2026 advertisement (PDF)'), 'Official'],
        ['NUMS syllabus', X('https://numspak.edu.pk/upload/media/2026-NUMS-Updated-MDCAT-TOS-2026_1779075557.pdf', 'NUMS MDCAT syllabus 2026 (PDF)'), 'Official'],
        ['Fee and domicile rule', X('https://propakistani.pk/2026/06/19/mdcat-2026-date-registration-fees-and-test-centers-announced/', 'ProPakistani, 19 June 2026'), 'News report of PMDC’s notice'],
        ['Registration opened again in August', X('https://thepakistanconnect.com/mdcat-2026-registration-reopens/', 'The Pakistan Connect, August 2026'), 'News report of PMDC’s notice'],
        ['Extended admission dates', X('https://dailycapital.pk/news/pmdc-mbbs-bds-admission-last-dates-extended-2026-27/', 'Daily Capital, December 2026'), 'News report of PMDC’s notice']]), False, 'sources')
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}, ensure_ascii=False)
    write('mdcat/guide.html', page('mdcat/guide.html', 'What Is MDCAT? Pattern, Syllabus, Eligibility, Fee, Merit and How to Prepare | Justujuu', 'MDCAT explained for beginners: paper pattern, pass marks, eligibility, registration, fee, merit formula, NUMS, test-day plan and common questions.', b + wa(), 'mdcat', head_extra=f'<script type="application/ld+json">{ld}</script>'))

    # ---------- aggregate calculator ----------
    b = head('../', MC + 'Aggregate calculator', 'MDCAT Aggregate Calculator', 'Your merit for MBBS and BDS: matric 10%, FSc 40%, MDCAT 50%. Type your marks and see the aggregate at once.', '<a class="btn ghost" href="guide.html">How merit works</a>')
    b += band('''<form id="agg" class="panel" style="max-width:560px"><div class="aggr"><label>Matric marks <input type="number" id="m1" inputmode="decimal" min="0" step="any" placeholder="1020"></label><label>out of <input type="number" id="m2" inputmode="decimal" min="1" step="any" value="1100"></label></div>
<div class="aggr"><label>FSc marks <input type="number" id="f1" inputmode="decimal" min="0" step="any" placeholder="980"></label><label>out of <input type="number" id="f2" inputmode="decimal" min="1" step="any" value="1100"></label></div>
<div class="aggr"><label>MDCAT marks <input type="number" id="t1" inputmode="decimal" min="0" step="any" placeholder="150"></label><label>out of <input type="number" id="t2" inputmode="decimal" min="1" step="any" value="180"></label></div>
<p id="aggo" role="status" class="big" style="font-size:26px"></p><p id="aggn" class="note"></p>
<div class="aggr"><label>I want an aggregate of <input type="number" id="w1" inputmode="decimal" min="0" max="100" step="any" placeholder="90"> %</label></div><p id="aggw" role="status"></p></form>
<p class="note">Formula in PMDC’s rules for admissions 2026-27. Hafiz-e-Quran marks, equivalence and each province’s own rules are not included; the admitting body’s calculation is final. The last merit changes every year and from college to college.</p>
<script>(function(){var g=function(i){return parseFloat(document.getElementById(i).value)},o=function(i,t){document.getElementById(i).textContent=t};
function run(){var m=g('m1')/g('m2'),f=g('f1')/g('f2'),t=g('t1')/g('t2'),bad=[m,f,t].some(function(x){return x>1||x<0});
if(bad){o('aggo','');o('aggn','Marks cannot be more than the total. Please check.');o('aggw','');return}
if(m>=0&&f>=0&&t>=0){o('aggo','Aggregate: '+(m*10+f*40+t*50).toFixed(2)+'%');o('aggn','Matric gives '+(m*10).toFixed(2)+', FSc '+(f*40).toFixed(2)+', MDCAT '+(t*50).toFixed(2)+'. '+(t>=.55?'Your MDCAT marks pass for MBBS and BDS.':t>=.5?'Your MDCAT marks pass for BDS (50%) but not for MBBS (55%).':'Your MDCAT marks are below the pass mark (50% BDS, 55% MBBS).'))}else{o('aggo','');o('aggn','')}
var w=g('w1');if(w>0&&m>=0&&f>=0){var n=(w-m*10-f*40)/50,tt=g('t2')||180;o('aggw',n>1+1e-9?'With these matric and FSc marks, '+w+'% cannot be reached: the highest possible is '+(m*10+f*40+50).toFixed(2)+'%.':n<=1e-9?'You already have that much from matric and FSc.':'You need '+Math.ceil(n*tt-1e-6)+' of '+tt+' in MDCAT ('+(n*100).toFixed(1)+'%).')}else o('aggw','')}
document.getElementById('agg').addEventListener('input',run);document.getElementById('agg').addEventListener('submit',function(e){e.preventDefault()})})();</script>''')
    write('mdcat/aggregate-calculator.html', page('mdcat/aggregate-calculator.html', 'MDCAT Aggregate Calculator: MBBS and BDS Merit | Justujuu', 'Free MDCAT aggregate calculator for MBBS and BDS merit: matric 10%, FSc 40%, MDCAT 50%, and the MDCAT marks you need for a target aggregate.', b, 'mdcat'))

    nums_pages(G, locals()); syllabus_page(G, locals()); MT.admissions(G, {**globals(), **locals()}); MT.student_pages(G, {**globals(), **locals()}); MT.provinces(G, {**globals(), **locals()})
    # ---------- hub ----------
    def urow(s, u):
        t = tp(s, u['num']); q = has_uq.get((s, u['num']))
        return (f'<div class="mdu"><label><input type="checkbox" data-mk="{ukey(s, u["num"])}" data-next="{t["npath"]}" aria-label="Done: {e(s)} unit {u["num"]}"></label><a class="t" href="{t["npath"]}">{u["num"]}. {e(u["name"])}</a>'
                f'<span class="mdl"><a href="{t["npath"]}">Notes</a><a href="{t["path"]}#testmount">Test</a>{f"<a href=\"mdcat/{q}\">Past questions</a>" if q else ""}</span></div>')
    course = ''
    for x, (s, n, k) in zip(MD, SUBS):
        course += (f'<details class="mds" id="s-{k}"{" open" if k == "bio" else ""}><summary><b>{e(s)}</b><span>{n} of 180 marks</span></summary>' + ''.join(urow(s, u) for u in x['units'])
                   + f'<p class="btns" style="margin-top:10px"><a class="btn ghost" href="mcqs/mdcat-{slugify(s)}.html#testmount">Mixed {e(s)} test</a>' + ''.join(f'<a class="btn ghost" href="mdcat/{sl}.html">Quick revision sheet</a>' for a, sl in qr if a == s) + '</p></details>')
    tool = lambda h, t, d: f'<a class="gtool" href="{h}"><b>{t}</b><span>{d}</span></a>'
    b = head('', 'MDCAT', 'MDCAT Preparation: From Zero to the Medical College Merit List', 'Everything for the Medical and Dental College Admission Test in one place, free: what the test is, notes on every unit of the PMDC syllabus with Urdu help, tests with explanations, past papers of every province, sample papers and a week-by-week plan.',
             '<a class="btn red" href="#start">New here? Start with step 1</a><a class="btn ghost" href="#course">All units</a><a class="btn ghost" href="mdcat/past-papers.html">Past papers</a><a class="btn ghost" href="mdcat/sample-papers.html">Sample papers</a>')
    b += band(f'<div id="mdtoday" class="notice" hidden></div><div id="mdnow" class="notice" hidden></div><h2>Start here: five steps</h2><ol class="mdsteps">'
              '<li><b>Know the test (10 minutes).</b><span>180 MCQs in 3 hours, no negative marking, 55% to pass for MBBS. The <a href="mdcat/guide.html">complete guide</a> explains the pattern, who can apply, fees, merit and dates.</span></li>'
              '<li><b>Find your level (1 hour).</b><span>The <a href="mdcat/diagnostic.html">diagnostic test</a> asks one question from every unit and shows where to begin.</span></li>'
              '<li><b>Choose a plan.</b><span><a href="mdcat/my-plan.html">My plan</a> gives you a list for each day and adjusts when you miss one. Or follow a fixed plan: <a href="mdcat/study-plan.html#p24">24 weeks beside FSc</a>, <a href="mdcat/study-plan.html#p12">12 weeks</a> or <a href="mdcat/study-plan.html#p6">6 weeks</a>, with a box to tick.</span></li>'
              '<li><b>Study unit by unit.</b><span>For each unit below: notes, then the test, then past questions. Tick it when you score 70% or more.</span></li>'
              '<li><b>Sit full papers.</b><span><a href="exams/mdcat-mock-test.html">Mock tests</a>, <a href="mdcat/sample-papers.html">sample papers</a>, then <a href="mdcat/past-papers.html">past papers</a>. After each one, go back to the units where you lost marks.</span></li></ol>', False, 'start')
    b += band(f'<div class="notice"><p><b>MDCAT 2027.</b> {e(FACTS["next"])}</p></div><div class="facts"><div class="fact"><span>Questions</span><b>180 MCQs</b></div><div class="fact"><span>Time</span><b>3 hours</b></div><div class="fact"><span>Negative marking</span><b>None</b></div><div class="fact"><span>To pass</span><b>55% MBBS, 50% BDS</b></div><div class="fact"><span>Merit</span><b>MDCAT 50, FSc 40, matric 10</b></div></div>'
              '<h2>Your tools</h2><div class="gtools4">' + tool('mdcat/my-plan.html', '📅 My plan', 'Today’s tasks for your date and hours. Missed work moves forward by itself.') + tool('mdcat/my-progress.html', '📈 My progress', 'Syllabus done, accuracy, weak units, mocks, target and revision.') + tool('mdcat/admissions.html', '🏛 Admission tracker', 'Last dates, merit lists and official portals of every province.') + tool('mdcat/guide.html', '📘 Complete guide', 'Pattern, eligibility, registration, fee, merit, test day and common questions.') + tool('mdcat/diagnostic.html', '🩺 Diagnostic test', 'One question from every unit, in three versions, weighted like the real paper.') + tool('mdcat/study-plan.html', '🗓 Study plans', '24, 12 or 6 weeks, with boxes to tick.')
              + tool('mdcat/questions.html', '🎯 Past questions by topic', 'Real questions sorted by unit, with the papers they came from.') + tool('exams/mdcat-mock-test.html', '⏱ Full mock test', 'A new 180-question paper every time, with explanations.') + tool('mdcat/sample-papers.html', '📝 Sample papers', 'Fixed full papers of real questions in PMDC’s pattern.')
              + tool('mdcat/past-papers.html', '🗂 Past papers', 'Punjab, Sindh, KP, Balochistan, Islamabad and NUMS, up to 2026.') + tool('mdcat/nums.html', '🎖 NUMS section', 'For the Army medical colleges: its own syllabus, notes, practice papers and Paper II.') + tool('mdcat/syllabus.html', '✅ Syllabus checklist', 'Every PMDC and NUMS learning outcome, with its notes and practice.') + tool('mdcat/aggregate-calculator.html', '🧮 Aggregate calculator', 'Your merit, and the MDCAT marks you need.')
              + tool('revision.html', '🔁 My mistakes', 'Every wrong answer comes back after 1, 3, 7 and 14 days.') + '</div>', True)
    b += band(f'<h2>The course: every unit of the syllabus</h2><p class="note">Open a subject. Each unit’s notes begin from zero and give Urdu meanings of the difficult words. Tick a unit when you have finished it.</p><p id="mdprog" role="status"></p>{course}', False, 'course')
    b += band('<h2>Past papers</h2><p>By province, with the topics asked most: ' + ', '.join(f'<a href="mdcat/{v}.html">{e(k)}</a>' for k, v in PROVP.items()) + '.</p>' + ''.join(f'<h3><a href="mdcat/past-papers.html#{GID[g]}">{e(g)}</a></h3><div class="chips">{chips([p for p in bygrp[g] if p["year"] >= 2020][:8], "mdcat/")}</div>' for g in GROUPS) + '<p><a class="btn" href="mdcat/past-papers.html">All papers, back to 2000</a></p>', True)
    b += band('<h2>How this section was made</h2><p>The notes, unit questions and explanations are Justujuu’s own, written for PMDC’s curriculum with references to the textbooks at the end of each unit. The past papers are unofficial copies, and each page says where its answers come from. The facts about the test were checked on 29 December 2026. On 29 December 2026 we also checked the section against an outside academic audit: see <a href="mdcat/syllabus.html#audit">what was corrected</a>. Justujuu is independent of PMDC, NUMS and the universities. If you find a mistake, use “Report a mistake” under the question or the <a href="feedback.html">feedback page</a>.</p>') + TICKJS
    write('mdcat.html', page('mdcat.html', 'MDCAT Preparation Free: Notes, Past Papers, Sample Papers and Mock Tests | Justujuu', 'Free MDCAT preparation from zero: notes on every PMDC unit with Urdu help, MCQs with explanations, past papers of all provinces, sample papers, mocks and study plans.', b + wa('MDCAT dates, registration and results: get them first on the Justujuu WhatsApp channel. Free, one tap to follow.') + yt(), 'mdcat', head_extra='<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@type': 'Course', 'name': 'MDCAT preparation: complete free course', 'description': 'Notes, tests, past papers, mocks and study plans on the PMDC syllabus for the Medical and Dental College Admission Test.', 'url': 'https://justujuu.org/mdcat', 'inLanguage': ['en', 'ur'], 'isAccessibleForFree': True,
          'provider': {'@type': 'Organization', 'name': 'Justujuu', 'url': 'https://justujuu.org/'}, 'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'PKR', 'category': 'Free'}, 'hasCourseInstance': {'@type': 'CourseInstance', 'courseMode': 'online', 'courseWorkload': 'PT240H'}}, ensure_ascii=False) + '</script>'))
    print('mdcat pages:', len(PAP), 'papers,', len(has_uq), 'units with past questions,', NS, 'sample papers')


def nums_pages(G, L):
    """NUMS section: hub, the exclusive Paper I (no question from the PMDC units) and Paper II practice."""
    e, page, write, tbl, TOPIC, slugify = (G[k] for k in ('e', 'page', 'write', 'tbl', 'TOPIC', 'slugify')); head, MC, band, dump = (L[k] for k in ('head', 'MC', 'band', 'dump'))
    N = G['MDCAT_NUMS']; T = {u['num']: TOPIC[('MDCAT ' + N['name'], u['name'])][1] for u in N['units']}; Q = {n: T[n]['qs'] for n in T}
    topics = [[f'NUMS: {u["name"]}', T[u['num']]['path'], T[u['num']]['npath'] if u['notes'] else ''] for u in N['units']]
    rnd = random.Random(150)
    def draw(spec):
        out = []
        for nums, n in spec:
            by = {k: rnd.sample(Q[k], len(Q[k])) for k in nums}; pick = []
            while len(pick) < n:
                for k in nums:
                    if by[k] and len(pick) < n: pick.append((k, by[k].pop()))
                assert any(by.values()) or len(pick) == n, ('NUMS paper short', nums)
            rnd.shuffle(pick); out.append(pick)
        return out
    def paper(sl, title, mins, secs, spec, intro, pnote, after, desc):
        no = 0; ar = []
        for (nm, _), pick in zip(secs, draw(spec)):
            qs = []
            for k, q in pick: no += 1; qs.append([q['q'], q['o'], q['a'], k - 1, q['ex'], '', q['lv'], 0, no])
            ar.append({'name': nm, 'id': slugify(nm), 'n': len(qs), 'qs': qs})
        dump(f'mdcat-{sl}.json', {'name': title, 'full': no, 'mins': mins, 'pass': 55, 'seq': 1, 'areas': ar, 'topics': topics})
        b = head('../', MC + f'<a href="nums.html">NUMS</a> › {e(title)}', e(title), intro, '<a class="btn red" href="#testmount">Start the paper</a><a class="btn ghost" href="nums.html">NUMS section</a>')
        b += band(f'<div id="testmount" data-src="../data/mdcat-{sl}.json" data-title="{e(title)}" data-subject="NUMS" data-path="mdcat/{sl}.html" data-ur="0" data-pnote="{e(pnote)}"></div>', True) + band(after)
        write(f'mdcat/{sl}.html', page(f'mdcat/{sl}.html', f'{title}: Free Online Test with Explanations | Justujuu', desc, b, 'mdcat'))
    paper('nums-paper-1', 'NUMS Practice Paper I', 165, [('Biology', 55), ('Chemistry', 40), ('Physics', 40), ('English', 15)], [((1, 2, 3, 4, 5, 6), 55), ((7,), 40), ((8,), 40), ((9,), 15)],
          '150 MCQs in 2 hours 45 minutes, in the pattern of NUMS Paper I. None of these questions is in our PMDC units, mocks or past papers.', 'Biology 55, Chemistry 40, Physics 40 and English 15. Most questions ask you to recall a fact, as in the NUMS syllabus. No negative marking.',
          '<h2>After the paper</h2><p>Open “Topic-wise analysis”. For Biology it points to the NUMS notes. For Chemistry and Physics, read the matching <a href="../mdcat.html#course">PMDC units</a>. Then take the <a href="../exams/mdcat-nums-mock-test.html">NUMS mock</a>, which gives a new paper each time.</p>', 'A free NUMS MDCAT practice Paper I: 150 original MCQs in 165 minutes, in the 2026 pattern, with explanations. No question is repeated from the PMDC units.')
    paper('nums-paper-2', 'NUMS Practice Paper II', 15, [('Aptitude and situations', 50)], [((10,), 50)], '50 aptitude and situation questions in 15 minutes: 18 seconds each. NUMS gives no syllabus for Paper II, so the choice of questions is ours.',
          'Work fast. If a question takes more than 25 seconds, guess and go on. No negative marking.', f'<h2>What about questions on personality?</h2><p>They ask whether you agree with a statement about yourself. They have no right answer, so they cannot be marked here. <a href="../{T[10]["npath"]}">How to answer them</a>.</p>',
          'Free practice for NUMS Paper II: 50 aptitude and situation questions in 15 minutes, with explanations and advice on personality statements.')
    UL = lambda s, a: ', '.join(f'<a href="../{TOPIC[("MDCAT " + s, u["name"])][1]["npath"]}">{u["num"]}</a>' for x in G['MDCAT'] if x['name'] == s for u in x['units'] if u['num'] in a)
    row = lambda u: f'<div class="topic"><a class="t" href="../{T[u["num"]]["path"]}">{e(u["name"])}</a>' + (f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="../{T[u["num"]]["npath"]}">Notes</a>' if u['notes'] else '') + f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="../{T[u["num"]]["path"]}#testmount">Test</a></div>'
    b = head('../', MC + 'NUMS', 'NUMS MDCAT: Syllabus, Notes and Practice Papers', 'The National University of Medical Sciences holds its own MDCAT for the Army Medical College and its other colleges. Most of its syllabus is the same as PMDC’s. This page shows what is different and gives you practice made only for NUMS.',
             '<a class="btn red" href="nums-paper-1.html">Practice Paper I</a><a class="btn ghost" href="nums-paper-2.html">Practice Paper II</a><a class="btn ghost" href="../exams/mdcat-nums-mock-test.html">Mock test</a><a class="btn ghost" href="past-papers.html#nums">Past papers</a>')
    b += band('<h2>The papers in 2026</h2>' + tbl(['Paper', 'What', 'Time'], [['Paper I', '150 MCQs: Biology 55, Chemistry 40, Physics 40, English 15', '2 hours 45 minutes'], ['Paper II', '50 questions on aptitude and mental robustness', '15 minutes']])
              + '<ul><li>No negative marking. To pass: 55% for MBBS, 50% for BDS.</li><li>NUMS asks for about 70% recall and 30% application, with 20% easy, 60% moderate and 20% difficult questions.</li><li>There is no Logical Reasoning part in Paper I.</li></ul><p class="note">From the <a href="https://numspak.edu.pk/upload/media/2026-NUMS-Updated-MDCAT-TOS-2026_1779075557.pdf" target="_blank" rel="noopener">NUMS syllabus 2026 (PDF)</a> and its advertisement, read on 29 December 2026. The pattern for 2027 is not announced.</p>')
    b += band('<h2>Only in NUMS: study these as extra</h2>' + ''.join(row(u) for u in N['units'][:5]), True)
    b += band('<h2>Shared with PMDC: use our unit notes</h2>' + tbl(['Subject', 'PMDC units to study for NUMS', 'Units NUMS leaves out'], [['Biology', UL('Biology', range(1, 15)), '15 (homeostasis), 16 (biotechnology)'], ['Chemistry', UL('Chemistry', range(1, 20)), '20 (industrial chemistry)'],
              ['Physics', UL('Physics', [n for n in range(1, 17) if n not in (1, 5, 12)]), '1 (vectors), 5 (fluids), 12 (alternating current)'], ['English', UL('English', range(1, 6)), 'None']]) + '<h3>Extra practice written for NUMS</h3>' + ''.join(row(u) for u in N['units'][5:9]))
    b += band('<h2>Paper II</h2>' + row(N['units'][9]) + '<p>Start with the notes: they show the kinds of question and how to save time.</p>', True)
    write('mdcat/nums.html', page('mdcat/nums.html', 'NUMS MDCAT Preparation: Syllabus, Notes, Paper I and Paper II Practice | Justujuu', 'Free NUMS MDCAT preparation: how it differs from the PMDC test, notes on the extra topics, a practice Paper I and Paper II, a mock test and past papers.', b, 'mdcat'))


def syllabus_page(G, L):
    """Every learning outcome of PMDC and NUMS against our notes and questions (audit item 8), and the record of the audit."""
    e, page, write, tbl, TOPIC = (G[k] for k in ('e', 'page', 'write', 'tbl', 'TOPIC')); head, MC, band = (L[k] for k in ('head', 'MC', 'band'))
    S = {x['name']: x for x in G['MDCAT']}; S['NUMS'] = G['MDCAT_NUMS']; cur = None; R = collections.OrderedDict()
    for l in MM.rd('outcomes.txt').strip().split('\n'):
        if l[0] == '@': s, n = l[1:].rsplit(' ', 1); cur = (s, int(n)); R[cur] = []; continue
        c, t, *k = l.split('|'); R[cur].append((c, t, re.compile('|'.join(k), re.I)))
    sec = collections.OrderedDict(); gaps = 0
    for (s, n), rows in R.items():
        u = next(x for x in S[s]['units'] if x['num'] == n); t = TOPIC[('MDCAT ' + S[s]['name'], u['name'])][1]; txt = re.sub(r'<[^>]+>', ' ', t['note']['html'])
        for c, d, k in rows:
            nn = len(k.findall(txt)); q = sum(bool(k.search(' '.join([x['q'], *x['o'], x.get('ex', '')]))) for x in t['qs'])
            if not nn or not q: gaps += 1; print('MDCAT OUTCOME WARNING: no', 'notes' if not nn else 'question', 'for', s, n, c, d)
        sec.setdefault(s, []).append(f'<details class="mds"><summary><b>{n}. {e(u["name"])}</b></summary>' + tbl(['Code', 'What you must know'], [[c, e(d)] for c, d, _ in rows]) + f'<p class="btns"><a class="btn ghost" href="../{t["npath"]}">Notes</a><a class="btn ghost" href="../{t["path"]}#testmount">Test</a></p></details>')
    b = head('../', MC + 'Syllabus checklist', 'MDCAT Syllabus Checklist: Every Learning Outcome', 'PMDC’s curriculum lists what each unit must teach. Here is every outcome in short words, with the notes and the test that cover it. The points that only NUMS asks for are at the end.', '<a class="btn red" href="#Biology">Biology</a>' + ''.join(f'<a class="btn ghost" href="#{x.replace(" ", "-")}">{x}</a>' for x in ('Chemistry', 'Physics', 'English', 'Logical Reasoning', 'NUMS')))
    b += band('<p>Codes follow the curriculum. Wording is ours, shortened. We compared every outcome with our notes and questions on 29 December 2026: each has a passage in the notes and at least one practice question. Official text: <a href="https://www.pmdc.pk/Documents/Syllabus/Uniform%20Curriculum%20MDCAT-2025%20%20Final%20(26-05-2025).pdf" target="_blank" rel="noopener">PMDC curriculum (PDF)</a> and <a href="https://numspak.edu.pk/upload/media/2026-NUMS-Updated-MDCAT-TOS-2026_1779075557.pdf" target="_blank" rel="noopener">NUMS syllabus (PDF)</a>.</p>')
    for i, (s, x) in enumerate(sec.items()): b += band(f'<h2>{"Only in NUMS" if s == "NUMS" else s}</h2>' + ''.join(x), i % 2 == 0, s.replace(' ', '-'))
    b += band('<h2>What the audit of 29 December 2026 changed</h2><ul><li><b>Admissions.</b> Last dates, fees, registration periods and domicile rules corrected, with sources on the <a href="guide.html#sources">guide page</a>.</li><li><b>Past papers.</b> Typing slips and repeated options corrected. Where a question has two right answers or none, it no longer counts in the test, and the page gives the reason.</li>'
              '<li><b>Sample papers.</b> Every question has an explanation. Ten questions without a safe answer were replaced.</li><li><b>Unit questions.</b> Explanations rewritten where they were too short. Each question is marked recall, concept or application, with its level.</li><li><b>New.</b> The <a href="nums.html">NUMS section</a>, <a href="questions.html#english">English</a> and <a href="questions.html#logical-reasoning">Logical Reasoning</a> past questions by kind, revision sheets, misconception tables and more practice questions.</li></ul>'
              '<h3>How the checking was done</h3><p>The answers of the sample papers and of all unit questions were worked out again without looking at the key, by Justujuu with the help of AI (Claude), and compared. Sums were recalculated. The papers of 2000 to 2026 were read through once. The papers before 2010 are old copies with more slips, so an error there is more likely; where an answer was doubtful, the question is marked and left out of the tests. <b>No subject teacher has signed off this section yet.</b> If you teach one of these subjects and would like to review a unit, write to us through the <a href="../feedback.html">feedback page</a>.</p><h3>Still missing</h3><ul><li>Some older copies lack a few questions; each paper’s page names them. If you have a full copy, please send it.</li><li>Sindh 2026: the university did not release the question paper, so a full paper is not available to anyone.</li></ul>', False, 'audit')
    write('mdcat/syllabus.html', page('mdcat/syllabus.html', 'MDCAT Syllabus Checklist 2026: Every PMDC and NUMS Learning Outcome | Justujuu', 'The PMDC MDCAT syllabus outcome by outcome for Biology, Chemistry, Physics, English and Logical Reasoning, with notes and practice for each, plus the extra NUMS topics.', b, 'mdcat'))
    print('mdcat outcomes checked:', sum(map(len, R.values())), 'gaps:', gaps)


PBFJS = '''<script>(function(){var B=[].slice.call(document.querySelectorAll('[data-pbf]')),R=[].slice.call(document.querySelectorAll('[data-pbs]'));B.forEach(function(b){b.addEventListener('click',function(){var f=b.dataset.pbf,n=0;B.forEach(function(x){x.setAttribute('aria-pressed',String(x===b))});R.forEach(function(r){var s=!f||(' '+r.dataset.pbs+' ').indexOf(' '+f+' ')>=0;r.hidden=!s;if(s)n++});if(f)document.querySelectorAll('details').forEach(function(d){if(d.querySelector('[data-pbs]'))d.open=true});document.getElementById('pbn').textContent=f?'Showing papers with “'+b.textContent+'” below.':''})})})();</script>'''
DVJS = '''<script>(function(){var v=(location.search.match(/[?&]v=([abc])/)||[])[1]||'a',t=document.getElementById('testmount');t.dataset.src='../data/mdcat-diagnostic-'+v+'.json';t.dataset.title='MDCAT Diagnostic Test '+v.toUpperCase();document.querySelectorAll('[data-dv]').forEach(function(a){if(a.dataset.dv===v)a.setAttribute('aria-current','true')})})();</script>'''
SHOWJS = '''<script>(function(){var b=document.getElementById('mpt'),l=document.getElementById('mplist');b.addEventListener('click',function(){var h=l.classList.toggle('hideans');b.textContent=h?'Show answers':'Hide answers';b.setAttribute('aria-pressed',String(!h))})})();</script>'''
TICKJS = '''<script>(function(){var K='jj_mdcat',d={};function load(){try{d=JSON.parse(localStorage.getItem(K)||'{}')||{}}catch(e){d={}}}load();
var A=[].slice.call(document.querySelectorAll('input[data-mk]'));
function paint(){A.forEach(function(x){x.checked=!!d[x.dataset.mk]});
document.querySelectorAll('.mdw').forEach(function(w){var c=w.querySelectorAll('input'),n=w.querySelectorAll('input:checked').length;w.querySelector('.mdwc').textContent=n===c.length?'✓ done':n?n+' of '+c.length+' done':''});
var p=document.getElementById('mdprog'),N=document.getElementById('mdnow');if(!p)return;var done=A.filter(function(x){return x.checked}).length;p.textContent=done?done+' of '+A.length+' units done.':'';
if(N&&done){var nx=null,best=9;document.querySelectorAll('.mds').forEach(function(s){var c=[].slice.call(s.querySelectorAll('input')),k=c.filter(function(x){return x.checked}).length/c.length,f=c.find(function(x){return !x.checked});if(f&&k<best){best=k;nx=f}});
N.hidden=false;N.textContent='';var t=document.createElement('p');if(nx){var a=nx.closest('.mdu').querySelector('.t');t.innerHTML='<b>Welcome back.</b> '+done+' of '+A.length+' units done. Next: ';var l=document.createElement('a');l.href=nx.dataset.next;l.textContent=nx.closest('.mds').querySelector('summary b').textContent+' '+a.textContent;t.appendChild(l)}else t.innerHTML='<b>All units done.</b> Now sit the <a href="'+'mdcat/'+'sample-papers.html">sample papers</a> and <a href="'+'mdcat/'+'past-papers.html">past papers</a>.';N.appendChild(t)}}
document.addEventListener('change',function(e){var x=e.target;if(!x.dataset||!x.dataset.mk)return;load();if(x.checked)d[x.dataset.mk]=Date.now();else delete d[x.dataset.mk];try{localStorage.setItem(K,JSON.stringify(d))}catch(z){}paint()});paint();
addEventListener('pageshow',function(){load();paint()})})();</script>'''
