"""MDCAT academic audit (owner, 29 Dec 2026): corrections and additions laid over mdcat.json and mdcat_papers.json at build time.

The parsers that made those two files need the owner's originals, so nothing here is written back into them. Data, all in source/data/mdcat/:
  explain/units_*.txt    B1.3|A2|explanation   one line per question of mdcat.json (subject letter, unit, place); '=' keeps the old explanation
  explain/papers_*.txt   pu25.112|C2|explanation   past-paper questions (province, year, number); all sample-paper questions have one
  paper_fixes.json       typing slips in our copies of the papers; key_fixes.json: corrected answers ('-' = no single right answer)
  bank/*.txt             new Justujuu questions: unit¦type+level¦stem¦RIGHT¦wrong¦wrong¦wrong¦explanation  (right answer first; the build spreads it)
  nums/notes.txt, nums/q_*.txt    the subject 'MDCAT NUMS Extra' (what NUMS asks and PMDC does not; exclusive practice; Paper II)
  extra/units.txt        per unit: x|wrong idea|right idea, s|problem|solution, t|title|head;head|cell;cell, f|diagram file|caption (mdcat_figs.py)
  extra/quick.txt        revision sheets for English and Logical Reasoning
  sample_picks.json      the six sample papers, fixed: [paper, subject, slug, number]
  diag/<subject>.txt     the diagnostic bank: three questions a unit, one for each version (A, B, C); used nowhere else on the site
  figs.json              past questions whose picture our copy lacks
  outcomes.txt           every PMDC and NUMS outcome with words that must appear in our notes (check in mdcat_pages.py)
Type letters: R recall, C understanding of a concept, A application. Levels 1 easy, 2 moderate, 3 difficult."""
import collections, glob, html as H, json, math, os, re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'mdcat')
AB = {'B': 'Biology', 'C': 'Chemistry', 'P': 'Physics', 'E': 'English', 'L': 'Logical Reasoning'}
PROV = {'na': 'national', 'pu': 'punjab', 'si': 'sindh', 'kp': 'kp', 'ba': 'balochistan', 'is': 'islamabad', 'nu': 'nums'}
TYNAME = {'R': 'Recall', 'C': 'Concept', 'A': 'Application'}
NUMS = 'NUMS Extra'
NUMS_CHECKED = '29 December 2026'
rd = lambda *p: open(os.path.join(D, *p), encoding='utf-8').read()
js = lambda *p: json.loads(rd(*p))
e = H.escape


def bank_line(l, where):
    p = l.split('¦'); assert len(p) == 8 and re.match('[RCA][123]$', p[1]) and len({x.strip() for x in p[3:7]}) == 4, (where, l[:90])
    return int(p[0]), {'q': p[2], 'o': p[3:7], 'a': 0, 'ex': p[7], 'ty': p[1][0], 'lv0': int(p[1][1])}


# ---------- light markup -> the notes' HTML ----------
def inline(s):
    s = e(s, quote=False)
    s = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s); s = re.sub(r'(?<![\w*])\*([^*]+)\*(?![\w*])', r'<em>\1</em>', s)
    return re.sub(r'[\u0600-\u06ff][\u0600-\u06ff\s،۔/()-]*[\u0600-\u06ff۔]|[\u0600-\u06ff]+', lambda m: f'<span dir="rtl" lang="ur">{m[0]}</span>', s) if re.search('[\u0600-\u06ff]', s) else s


def table(rows):
    hd, *bd = rows
    return ('<table>\n<thead>\n<tr>' + ''.join(f'<th>{inline(c)}</th>' for c in hd) + '</tr>\n</thead>\n<tbody>\n'
            + ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>\n' for r in bd) + '</tbody>\n</table>')


def markup(t):
    out, L, i = [], t.strip().split('\n'), 0
    while i < len(L):
        l = L[i]
        if l.startswith('!|'):
            _, f, cap = l.split('|'); w, h = re.search(r'width="(\d+)" height="(\d+)"', open(os.path.join(D, '..', '..', 'assets', 'img', 'mdcat', f), encoding='utf-8').read()).groups()
            out.append(f'<figure class="mdfig"><img src="@UP@assets/img/mdcat/{f}" width="{w}" height="{h}" loading="lazy" alt="{e(cap)}"><figcaption>{e(cap)}</figcaption></figure>'); i += 1
        elif l.startswith('|'):
            r = []
            while i < len(L) and L[i].startswith('|'): r.append([c.strip() for c in L[i].strip().strip('|').split('|')]); i += 1
            assert len({len(x) for x in r}) == 1, r
            out.append(table(r))
        elif l.startswith('- '):
            r = []
            while i < len(L) and L[i].startswith('- '): r.append(f'<li>{inline(L[i][2:])}</li>'); i += 1
            out.append('<ul>\n' + '\n'.join(r) + '\n</ul>')
        elif l.startswith('### '): out.append(f'<h3>{inline(l[4:])}</h3>'); i += 1
        elif l.startswith('## '): out.append(f'<h2>{inline(l[3:])}</h2>'); i += 1
        elif l.startswith('@ur '): out.append(f'<p><span dir="rtl" lang="ur">{e(l[4:])}</span></p>'); i += 1
        else:
            if l.strip(): out.append(f'<p>{inline(l)}</p>')
            i += 1
    return '\n'.join(out)


# ---------- the same question in other words ----------
# Two questions ask the same thing when their stems share most of their important words (rare words count more), the right answers
# agree and the numbers are the same. The order of the options and small words do not matter. qa_check.py uses the same test.
_SW = set('a an the of in on to is are was were be been by for with from and or as at it its this that these those which what who whom whose when where how why following one called known name correct statement given does do did has have had not can will would may into than then there their they them his her he she you your we our if true best most main mainly option choose select identify during between each other some any all only both also such per about same'.split())
_GR = str.maketrans({'μ': 'µ'})


def words(t):
    out = []
    for w in re.findall(r'[a-z0-9²³⁰-⁹₀-₉⁺⁻]+', re.sub(r'<[^>]+>', '', str(t).translate(_GR).lower())):
        if w in _SW: continue
        for x in ('ations', 'ation', 'ings', 'ing', 'ies', 'ied', 'ers', 'es', 'ed', 'ly', 's'):
            if w.endswith(x) and len(w) - len(x) >= 4: w = w[:-len(x)]; break
        out.append(w)
    return frozenset(out)


def repeats(Q, cut=.55):
    """Q: [(stem, right answer), ...] -> [(score, earlier index, later index)] of questions that ask the same thing."""
    T = [(words(q), words(a)) for q, a in Q]; df = collections.Counter(w for s, a in T for w in s | a); n = len(T) + 1
    w = {k: math.log(n / v) ** 2 for k, v in df.items()}; size = lambda s: math.sqrt(sum(w[t] for t in s)) or 1
    nums = [re.findall(r'\d+\.?\d*', q) for q, _ in Q]; ix = collections.defaultdict(list); R = []
    for i, (s, a) in enumerate(T):
        c = collections.Counter()
        for t in s:
            for j in ix[t]: c[j] += w[t]
            ix[t].append(i)
        if len(s) < 3: continue
        for j, v in c.items():
            if nums[i] != nums[j]: continue
            b = T[j][1]; ca = sum(w[t] for t in a & b) / (size(a) * size(b))
            if ca >= .6 and v / (size(s) * size(T[j][0])) >= .55 and ca * v / (size(s) * size(T[j][0])) >= cut: R.append((round(ca * v / (size(s) * size(T[j][0])), 2), j, i))
    return sorted(R, reverse=True)


# ---------- unit questions, notes and the NUMS subject ----------
def units(MD):
    """Lay the audit's explanations, tags, new questions and note sections over MD (mdcat.json); return the NUMS subject."""
    ab = {v: k for k, v in AB.items()}; U = {f'{ab[s["name"]]}{u["num"]}': u for s in MD for u in s['units']}
    seen = 0
    for f in sorted(glob.glob(os.path.join(D, 'explain', 'units_*.txt'))):
        for l in open(f, encoding='utf-8'):
            if not l.strip(): continue
            k, t, x = l.rstrip('\n').split('|', 2); un, i = k.split('.'); q = U[un]['qs'][int(i) - 1]
            assert 'ty' not in q, ('two explanations', k)
            q['ty'], q['lv0'] = t[0], int(t[1]); seen += 1
            if x != '=': q['ex'] = x
    assert seen == sum(len(u['qs']) for u in U.values()), 'a unit question has no explanation line'
    held = []                                       # shared Biology questions kept for NUMS only
    for f in sorted(glob.glob(os.path.join(D, 'bank', '*.txt'))):
        nm = re.sub(r'\d', '', os.path.basename(f)[:-4]); sub = {'biology': 'B', 'chemistry': 'C', 'physics': 'P', 'english': 'E', 'logicalreasoning': 'L'}[nm]; cnt = collections.Counter()
        for l in open(f, encoding='utf-8'):
            if not l.strip(): continue
            n, q = bank_line(l.rstrip('\n'), f); cnt[n] += 1
            if sub == 'B' and n <= 14 and cnt[n] in (3, 4): held.append(q)
            else: U[f'{sub}{n}']['qs'].append(q)
    for b in re.split(r'^@', rd('extra', 'units.txt'), flags=re.M)[1:]:
        k, *L = b.strip().split('\n'); X = [l.split('|') for l in L]; add = ''
        for x in X:
            if x[0] == 't': add += f'<h3>{inline(x[1])}</h3>' + table([c.split(';') for c in x[2:]])
        sv = [x for x in X if x[0] == 's']
        if sv: add += '<h3>Solved step by step</h3>' + ''.join(f'<p><strong>{inline(q)}</strong></p><p>{inline(a)}</p>' for _, q, a in sv)
        ms = [x[1:] for x in X if x[0] == 'x']
        if ms: add += '<h3>Common misconceptions</h3>' + table([['Many students think', 'In fact']] + ms)
        add = ''.join(markup(f'!|{x[1]}|{x[2]}') for x in X if x[0] == 'f') + add
        u = U[k]; i = u['notes'].rfind('<h2>References</h2>'); assert i > 0, k
        u['notes'] = u['notes'][:i] + add + '\n' + u['notes'][i:]
    qk = dict((b.split('\n', 1)[0].strip(), b.split('\n', 1)[1]) for b in re.split(r'^#(?=\w)', rd('extra', 'quick.txt'), flags=re.M)[1:])
    for s in MD:
        if s['name'] in qk: s['quick'] = markup(qk[s['name']])
    # NUMS
    un = []
    for b in re.split(r'^#(?=\d)', rd('nums', 'notes.txt'), flags=re.M)[1:]:
        hd, body = b.split('\n', 1); n, name, oc = hd.split('|'); un.append({'num': int(n), 'name': name, 'outcomes': oc, 'notes': markup(body), 'qs': []})
    for n, name, oc in [(6, 'Biology practice for NUMS: shared units', 'Units that NUMS and PMDC share'), (7, 'Chemistry practice for NUMS', 'NUMS Chemistry syllabus, mostly recall'), (8, 'Physics practice for NUMS', 'NUMS Physics syllabus, mostly recall'), (9, 'English practice for NUMS', 'NUMS English syllabus')]:
        un.append({'num': n, 'name': name, 'outcomes': oc, 'notes': '', 'qs': []})
    un.append({'num': 10, 'name': 'Paper II: aptitude and situations', 'outcomes': 'NUMS Paper II: aptitude and mental robustness', 'notes': markup(rd('nums', 'paper2.txt')), 'qs': []})
    un[5]['qs'] = held
    for f, sh in (('q_bio', 0), ('q_chem', 1), ('q_phys', 1), ('q_eng', 1), ('q_psy', 1)):
        for l in rd('nums', f + '.txt').strip().split('\n'):
            n, q = bank_line(l, f); un[n - 1 + sh]['qs'].append(q)
    for q in un[9]['qs']: q['local'] = True
    # one idea, one question: the diagnostic and the sample papers come first, then NUMS, then the units (audit of 29 Dec 2026, item 6)
    first = [(q['q'], q['o'][q['a']]) for v in diag(MD) for L in v.values() for _, q in L]
    pk = {(x[2], x[3]) for x in js('sample_picks.json')}
    for p in json.load(open(os.path.join(D, '..', 'mdcat_papers.json'))):
        first += [(q['q'], q['o'][q['a']]) for s in p['secs'] for q in s['qs'] if q['a'] >= 0 and ((p['slug'], q['n']) in pk or p['slug'] in ('nums-2025', 'nums-2026'))]
    own = [(u, q) for u in un for q in u['qs']] + [(u, q) for s in MD for u in s['units'] for q in u['qs']]
    away = {i for _, j, i in repeats(first + [(q['q'], q['o'][q['a']]) for _, q in own], .5) if i >= len(first)}
    bad = {l.strip() for l in rd('drop.txt').split('\n') if l.strip()}; hit = set()
    for i, (u, q) in enumerate(own):
        if q['q'] in bad: hit.add(q['q']); away.add(i + len(first))
    assert bad == hit, ('drop.txt: no such question', bad - hit)
    gone = {id(own[i - len(first)][1]) for i in away}
    for u in un + [u for s in MD for u in s['units']]: u['qs'] = [q for q in u['qs'] if id(q) not in gone]
    print('mdcat: questions that asked the same thing as another, left out:', len(gone))
    return {'name': NUMS, 'quick': '', 'units': un}


def diag(MD):
    """The diagnostic bank: [version A, version B, version C], each {subject: [(unit, question), ...]} with one question per unit, in syllabus order."""
    V = [collections.OrderedDict() for _ in range(3)]
    for s in MD:
        by = collections.defaultdict(list)
        for l in rd('diag', s['name'].lower().replace(' ', '') + '.txt').strip().split('\n'): n, q = bank_line(l, 'diag ' + s['name']); by[n].append(q)
        for u in s['units']:
            assert len(by[u['num']]) == 3, ('diagnostic bank', s['name'], u['num'])
            for v, q in zip(V, by[u['num']]): v.setdefault(s['name'], []).append((u['num'], q))
    return V


# ---------- past papers ----------
# What a full paper had, by year. None: not known to us, so the page does not claim that the copy is complete.
def expected(p):
    g, y, sl = p['group'], p['year'], p['slug']
    if g.startswith('NUMS'): return 200 if y == 2020 else None if y == 2021 else 150          # our copy of 2021 is numbered up to 154
    if g == 'National test 2020' or y == 2020: return 200
    if y >= 2025: return 180
    if 2022 <= y <= 2024 or y == 2019: return 200
    if g == 'Punjab': return 220
    if g == 'Khyber Pakhtunkhwa': return 200 if y >= 2010 else None
    if g in ('Sindh', 'Balochistan'): return 100 if sl not in ('sindh-2005', 'sindh-2006') else None
    return None
RECALLED = {'sindh-2026': 'The questions of this paper were remembered by candidates.'}
FIGW = re.compile(r'(shown|given|mentioned|depicted|illustrated|below|above|following|this|the|refer to the) (?:\w+ ){0,2}?(figure|diagram|picture|sketch)s?\b(?! of speech)|(figure|diagram|picture)s? (shown|given|below|above|mentioned)|(structure|compound|molecule)s? (shown|given) (below|above)|as shown\b', re.I)
TYPO = [l.split('→') for l in '''meiolecital→meiolecithal|leutinizing→luteinizing|hormonic→harmonic|corticufrotric→corticotropic|isopotes→isotopes|brachett→Brackett|plathehelminthes→Platyhelminthes|plylum→phylum|chatlier→Chatelier|chatleir→Chatelier|quardruple→quadruple|venome→venom|chordae tendinae→chordae tendineae|ammonical→ammoniacal|schwan→Schwann|erypsin→erepsin|tolcene→toluene|toulene→toluene|forfollowing→for following|xaxis→x-axis|baucher→Gaucher|ventrical→ventricle|flow of bood→flow of blood|friedal→Friedel|carbonn→carbon|traches→trachea|fabceae→Fabaceae|lamark→Lamarck|meosis→meiosis|nocireceptors→nociceptors|phylakoid→thylakoid|progesteron→progesterone|comparision→comparison|lusaac→Lussac|dysentry→dysentery|flourine→fluorine|stearic hindrance→steric hindrance|principle quantum→principal quantum|ferridoxin→ferredoxin|plastocyanine→plastocyanin|poxivirus→poxvirus|picornovirus→picornavirus|gonorrhaeae→gonorrhoeae|its one sale→it is on sale|on-viscous→non-viscous|of of→of|the the→the|nost basic→most basic|intro benzene→into benzene|non planner→non-planar|plannar→planar|trigonal planner→trigonal planar|secretary cells→secretory cells|if5→If 5|c andd→C and D|ishemophiliac→is hemophiliac|monohyderic→monohydric|dihyderic→dihydric|aldosteron→aldosterone|krebs's→Krebs|plank's→Planck's|lh secretin→LH secretion'''.split('|')]
TYPO1 = {('sindh-2023', 50): ('Nost', 'Nostoc'), ('sindh-2023', 172): ('streat', 'stretched'), ('punjab-2025', 150): ('canon', 'cannon')}
_T = [(re.compile(r'(?<![\w-])' + re.escape(a) + r'(?!\w)', re.I), b) for a, b in TYPO]


NOTE = {
 'sindh-2001': 'The key of our copy was wrong in many places, so on 30 December 2026 we worked out every answer again and give the reason for each change.',
 'sindh-2000': 'Some questions of our copy have no answer marked, and question 39 is missing. The answers were worked out and checked on 30 December 2026.',
 'sindh-2005': 'Our copy ends at question 90, and we do not know how many questions the real paper had.',
 'sindh-2006': 'Our copy ends at question 95 and lacks question 52, and we do not know how many questions the real paper had.',
 'kp-2007': 'Question 105 is missing in our copy. No official key is known, so the answers were worked out and checked.',
 'kp-2006': 'Our copy ends at question 170 and lacks questions 49, 91, 98, 115, 141 and 147. Many questions came again in 2007. No official key is known, so the answers were worked out and checked.',
 'kp-2005': 'Our copy ends at question 189. Questions 14, 22, 27, 34, 80, 152, 155, 157, 166, 175 and 180 are missing in it, and in place of questions 55 to 67 it repeats earlier ones. No official key is known, so the answers were worked out and checked.',
 'kp-2009': 'Our copy ends at question 177. Questions 22, 27, 43, 157 and 159 are missing or run into others in it, and the options of question 21 cannot be read. No official key is known, so the answers were worked out and checked.',
 'kp-2008': 'Twenty-one of the 200 questions are blank in our copy. No official key is known, so the answers were worked out and checked.',
 'balochistan-2009': 'This paper is not the same as the Sindh paper of 2009. Questions 50 to 53 need a drawing of a cell that our copy does not have. No official key is known, so the answers were worked out and checked.',
 'punjab-2017-retake': 'The key of our copy was often wrong in Biology, so on 29 December 2026 we worked out every answer again. Many of the first 54 questions are simpler than UHS questions usually are, and we could not confirm that they were in the real test.',
 'sindh-2011': 'Sindh and Balochistan used the same paper in 2011, in the same order. We compared both copies question by question and corrected slips of one from the other.',
 'balochistan-2011': 'Balochistan and Sindh used the same paper in 2011, in the same order. We compared both copies question by question and corrected slips of one from the other. Questions 25 and 27 were missing here and come from the Sindh copy.',
 'sindh-2010': 'Sindh and Balochistan used the same paper in 2010, in the same order. We compared both copies question by question and corrected slips of one from the other.',
 'balochistan-2010': 'Balochistan and Sindh used the same paper in 2010, in the same order. We compared both copies question by question and corrected slips of one from the other.',
 'sindh-2012': 'Sindh and Balochistan used the same paper in 2012, in the same order. We compared both copies question by question and corrected slips of one from the other.',
 'balochistan-2012': 'Balochistan and Sindh used the same paper in 2012, in the same order. We compared both copies question by question and corrected slips of one from the other.',
 'islamabad-2012': 'This is only a part of the paper, written down from memory by candidates. We completed words where the meaning was clear and left out questions without options.',
 'sindh-2013': 'Sindh and Balochistan used the same paper in 2013, in the same order. We compared both copies question by question and corrected slips of one from the other.',
 'balochistan-2013': 'Balochistan and Sindh used the same paper in 2013, in the same order. We compared both copies question by question and corrected slips of one from the other.',
 'punjab-2013': 'Fifteen answers of the printed key are corrected here. The reason stands under each question.',
 'sindh-2014': 'Sindh and Balochistan used the same paper in 2014, in the same order. We compared both copies question by question and corrected slips of one from the other. Questions 34 and 82 to 85 are missing in both.',
 'balochistan-2014': 'Balochistan and Sindh used the same paper in 2014, in the same order. We compared both copies question by question and corrected slips of one from the other. Questions 34 and 82 to 85 are missing in both.',
 'sindh-2015': 'Sindh and Balochistan used the same paper in 2015, in the same order. We compared both copies question by question and corrected slips of one from the other.',
 'balochistan-2015': 'Balochistan and Sindh used the same paper in 2015, in the same order. We compared both copies question by question; questions 85 and 91 were missing here and come from the Sindh copy.',
 'sindh-2016': 'Sindh and Balochistan used the same paper in 2016, with its parts in another order. We compared both copies question by question and corrected slips of one from the other.',
 'balochistan-2016': 'Balochistan and Sindh used the same paper in 2016, with its parts in another order. We compared both copies question by question and corrected slips of one from the other.',
 'sindh-2018': 'Sindh and Balochistan used the same paper in 2018, with its parts in another order. We compared both copies question by question and corrected slips of one from the other.',
 'balochistan-2018': 'Balochistan and Sindh used the same paper in 2018, with its parts in another order. We compared both copies question by question and corrected slips of one from the other.',
 'sindh-2017': 'Sindh and Balochistan used the same paper in 2017, with its parts in another order. We compared both copies question by question and corrected slips of one from the other.',
 'balochistan-2017': 'Balochistan and Sindh used the same paper in 2017, with its parts in another order. We compared both copies question by question and corrected slips of one from the other.',
 'sindh-2019': 'Sindh and Balochistan used the same paper in 2019, with its parts in another order. We compared both copies question by question; slips in this one were corrected from the Balochistan copy, which carries the official key.',
 'balochistan-2019': 'Balochistan and Sindh used the same paper in 2019, with its parts in another order. We compared both copies question by question.',
 'punjab-2020': 'This is the national MDCAT of 29 November 2020. We hold three copies of it, and they agree question by question. Questions 93 to 101 were missing in this copy and come from the others; the unclear start of questions 36 and 120 was read from them too.',
 'sindh-2020': 'This is the national MDCAT of 29 November 2020, with its parts in another order. Questions 104 and 196 were missing in this copy and come from the other two copies of the same paper.',
 'national-2020': 'This is the national MDCAT of 29 November 2020. We hold three copies of it, and they agree question by question, so typing slips in this copy were corrected from the clearest one. Question 116 was missing here and comes from there.',
 'punjab-2025': 'All 180 questions are here. In questions 22 and 130 the original paper itself prints one choice twice (“Cerebellum” and “9.8 m/s²”, each as two options), so there is no other fourth option to give, and you see the choice once.',
 'sindh-2026': 'This paper is not complete, and it cannot be made complete honestly. The question paper was not given to candidates in 2026: they kept only a carbon copy of the answer sheet, and the university published answer keys without the questions. The questions here were remembered by candidates, so some of the 180 are missing (nearly all of English and most of Logical Reasoning), and those without an agreed answer are left out of the test.'}


# Papers whose every question carries an explanation: qa_check.py stops the build if one of them loses it. Add a paper here when its last explanation is written.
EXPLAINED = ['sindh-2007', 'balochistan-2007', 'sindh-2006', 'balochistan-2006', 'sindh-2005', 'balochistan-2005', 'sindh-2004', 'balochistan-2004', 'sindh-2003', 'balochistan-2003', 'sindh-2002', 'balochistan-2002', 'sindh-2001', 'sindh-2000', 'kp-2007', 'kp-2006', 'kp-2005', 'sindh-2009', 'balochistan-2009', 'punjab-2009', 'kp-2009', 'sindh-2008', 'punjab-2008', 'kp-2008', 'punjab-2011', 'sindh-2011', 'kp-2011', 'balochistan-2011', 'punjab-2010', 'sindh-2010', 'kp-2010', 'balochistan-2010', 'punjab-2012', 'sindh-2012', 'kp-2012', 'balochistan-2012', 'islamabad-2012', 'punjab-2013', 'sindh-2013', 'kp-2013', 'balochistan-2013', 'punjab-2014', 'sindh-2014', 'kp-2014', 'balochistan-2014', 'punjab-2015', 'sindh-2015', 'kp-2015', 'balochistan-2015', 'islamabad-2015', 'punjab-2016', 'sindh-2016', 'kp-2016', 'balochistan-2016', 'kp-2017', 'punjab-2017-retake', 'punjab-2018', 'sindh-2018', 'balochistan-2018', 'punjab-2017', 'sindh-2017', 'balochistan-2017', 'punjab-2026', 'punjab-2025', 'sindh-2026', 'sindh-2025', 'kp-2026', 'kp-2025', 'balochistan-2026', 'balochistan-2025', 'islamabad-2026', 'islamabad-2025', 'nums-2026', 'nums-2025', 'punjab-2024', 'kp-2024', 'balochistan-2024', 'islamabad-2024', 'sindh-2024-first', 'sindh-2024-retake', 'nums-2024', 'sindh-2023', 'punjab-2023', 'kp-2023', 'kp-2023-retake', 'balochistan-2023', 'islamabad-2023', 'nums-2023', 'punjab-2022', 'sindh-2022', 'kp-2022', 'balochistan-2022', 'islamabad-2022', 'nums-2022', 'nums-2021', 'nums-2020', 'national-2020', 'punjab-2020', 'sindh-2020', 'punjab-2019', 'sindh-2019', 'kp-2019', 'balochistan-2019']
_AD = re.compile(r'\s*(?:Mechanics & Circular Motion Based on|FASTEST WAY|Based on 5-Year|ALSO PREPARING FOR|MDCAT Past Papers Book|See source PDF|\+?92 ?3\d\d ?\d{7}).*$', re.S)
_JUNK = re.compile(r'not printed|illegible|glyph|not visible|x{5}|-{6}|Solvent Vapour|source scan|courier|for delivery|book name \(|5-Year Topic|combined resources|past papers book|\+?92 ?\d{3} ?\d{7}|\b0?3\d\d[ -]\d{7}\b|[a-z] \d{2,3}\. .{20,}A\) ', re.I)


def paper_faults(PAP):
    """What must never be published in a past paper (audit of 29 Dec 2026, items 2, 3, 4 and 12): a list of messages, empty when all is well."""
    F = []
    for p in PAP:
        Q = [q for s in p['secs'] for q in s['qs']]; ns = [q['n'] for q in Q]; exp = expected(p); w = p['slug']
        if exp and len(Q) > exp: F.append(f'{w}: {len(Q)} questions, but the real paper had {exp}')
        if exp and w in EXPLAINED and w not in RECALLED and len(Q) < exp and w not in SHORT: F.append(f'{w}: only {len(Q)} of {exp} questions')
        for q in Q:
            t = f"{w} question {q['n']}"; o = [re.sub(r'\s+', ' ', x).strip() for x in q['o']]
            if not -1 <= q['a'] < len(o): F.append(t + ': the answer is not one of the options')
            if len(set(o)) < len(o): F.append(t + ': an option given twice')
            if any(not x for x in o) or not q['q'].strip(): F.append(t + ': empty stem or option')
            if _JUNK.search(' '.join([q['q'], *o])): F.append(t + ': text that is not part of the question')
            if len(o) < 4 and not (q.get('dup') or q.get('hid') or q.get('few')): F.append(t + ': fewer than four options and no note that says why')
            if q.get('p', q['a']) != q['a'] and len(q.get('why', '')) < 12: F.append(t + ': the answer differs from the key and no reason is given')
            if w in EXPLAINED and len(q.get('why', '')) < 12: F.append(t + ': no explanation')
    return F


SHORT = {'balochistan-2006': 'question 95 is missing in our copy', 'balochistan-2004': 'question 4 is missing in our copy', 'balochistan-2003': 'question 75 is missing in our copy', 'sindh-2003': 'question 92 is missing in our copy', 'sindh-2000': 'question 39 is missing in our copy', 'punjab-2009': 'questions 44, 64 and 76 are missing: the first two lost their formulas in our copy, and UHS cancelled the third', 'punjab-2008': 'question 220 repeats question 184, so it is shown once', 'sindh-2008': 'question 69 lost the signs of its options in our copy', 'kp-2011': 'questions 12, 24 and 102 are missing or have damaged options in our copy', 'kp-2010': 'questions 21, 108, 167, 189 and 193 are missing or have damaged options in our copy', 'punjab-2010': 'question 55 is missing in our copy', 'punjab-2013': 'questions 1, 12, 27, 28 and 112 are missing or lost their options in our copy', 'kp-2013': 'questions 18, 46, 59, 72, 102 and 103 lost their options in our copy', 'punjab-2014': 'question 67 is missing in our copy', 'kp-2014': 'question 111 is missing in our copy', 'sindh-2014': 'questions 34 and 82 to 85 are missing in both our copies', 'balochistan-2014': 'questions 34 and 82 to 85 are missing in both our copies', 'punjab-2015': 'questions 33, 34 and 112 are missing in our copy', 'islamabad-2015': 'questions 1 to 18 are missing in our copy, and it ends at question 104', 'punjab-2016': 'questions 6, 29, 86 and 220 are missing in our copy', 'kp-2016': 'questions 5, 29, 42, 43, 68, 103 and 199 are missing in our copy', 'kp-2017': 'questions 107 and 187 are missing in our copy', 'punjab-2017-retake': 'questions 87, 139, 146 and 190 are missing in our copy', 'punjab-2017': 'the Chemistry part (questions 45 to 102) and questions 115 and 214 are missing in our copy', 'kp-2024': 'question 12: only one of its options is printed in our copy', 'punjab-2023': 'questions 1 to 15, 189 and 190 are missing in our copy', 'sindh-2024-first': 'question 184 is missing in our copy', 'sindh-2024-retake': 'our copy has only part of the paper', 'sindh-2022': 'questions 83, 137, 167 and 180 are missing in our copy', 'kp-2023': 'our copy ends at question 132', 'kp-2022': 'question 136 is missing in our copy', 'balochistan-2023': 'questions 48, 144, 166 to 176, 180 and 195 to 197 are missing in our copy', 'balochistan-2022': 'questions 177, 180 and 198 to 200 are missing in our copy', 'islamabad-2023': 'question 90 is missing in our copy', 'islamabad-2022': 'questions 123 and 191 are missing in our copy', 'nums-2023': 'questions 15, 40 and 105 are missing in our copy', 'nums-2022': 'questions 40, 80 and 149 are missing in our copy', 'nums-2021': 'questions 40, 81 and 107 are missing in our copy', 'nums-2020': 'questions 34 and 89 are missing in our copy', 'punjab-2019': 'questions 18, 199 and 200 are missing in our copy', 'kp-2019': 'question 200 is missing in our copy'}      # papers in EXPLAINED that are known to be incomplete: {slug: why}


def _typo(s):
    for r, b in _T: s = r.sub(lambda m: b[0].upper() + b[1:] if m[0][0].isupper() else b, s)
    return s


def papers(PAP):
    fx = js('paper_fixes.json'); kf = js('key_fixes.json'); EX = {}; st = collections.Counter()
    for f in sorted(glob.glob(os.path.join(D, 'explain', 'papers_*.txt'))):
        for l in open(f, encoding='utf-8'):
            if not l.strip(): continue
            k, t, x = l.rstrip('\n').split('|', 2); y = k.split('.'); k = (f'{PROV[y[0][:2]]}-20{y[0][2:4]}' + {'': '', 'f': '-first', 'r': '-retake'}[y[0][4:]], int(y[1])); assert k not in EX, k; EX[k] = (t, x)
    A = js('paper_add.json')
    for p in PAP:
        if p['slug'] == 'punjab-2017' and max(q['n'] for t in p['secs'] for q in t['qs']) < 100:       # our copy counts each subject from 1: back to the numbers of the booklet (Physics 1-44, Chemistry 45-102, English 103-132, Biology 133-220)
            for t in p['secs']:
                for q in t['qs']: q['n'] += {'Physics': 0, 'English': 102, 'Biology': 132}[t['name']]
            p['secs'].sort(key=lambda t: t['qs'][0]['n'])
        for sec, n, t, o, a, sub, nt in A.get(p['slug'], []):          # questions the parser had to leave out, put back by hand
            s = next(x for x in p['secs'] if x['name'].lower() == sec.lower()); assert n not in [q['n'] for q in s['qs']], (p['slug'], n)
            r = {'n': n, 'q': t, 'o': list(o), 'a': a}
            if sub: r['s'] = sub
            if nt: r[nt] = 1
            s['qs'].insert(next((i for i, q in enumerate(s['qs']) if q['n'] > n), len(s['qs'])), r); st['put back'] += 1
    assert set(A) - {'_note'} <= {p['slug'] for p in PAP}
    for p in PAP:
        for s in p['secs']:
            keep = []
            for q in s['qs']:
                q['o'] = [_AD.sub('', x).strip() for x in q['o']]          # adverts that a compiler printed between the questions
                if p['slug'] == 'islamabad-2012': q['q'], *q['o'] = [re.sub(r'(?<=[a-z])0|0(?=[a-z])', 'o', x) for x in (q['q'], *q['o'])]   # the copy types 0 for the letter o
                q['q'], *q['o'] = [re.sub(r'\s*-{6,}\s*', ' ______ ', x).strip() if re.search('[a-z]', x) else x for x in (q['q'], *q['o'])]
                k = (p['slug'], q['n']); F = fx.get(p['slug'], {}).get(str(q['n']))
                if F and 'q' in F: q['q'] = F['q']; st['text'] += 1
                if F and 'o' in F: q['o'] = F['o']; st['options'] += 1
                q['q'], *q['o'] = [re.sub(r'(?<=\d)( ?)ms-([12])(?![\d-])|\bms-([12])(?![\d-])', lambda m: (m[1] or '') + 'ms⁻' + '⁰¹²'[int(m[2] or m[3])], x) for x in (q['q'], *q['o'])]          # powers that lost their raised form
                if not re.search('spel', q['q'], re.I):
                    old = [q['q'], *q['o']]; q['q'], *q['o'] = map(_typo, old); st['typing slips'] += old != [q['q'], *q['o']]
                if k in TYPO1: a, b = TYPO1[k]; r = re.compile(rf'\b{a}\b', re.I); q['q'] = r.sub(b, q['q']); q['o'] = [r.sub(b, o) for o in q['o']]
                K = kf.get(p['slug'], {}).get(str(q['n']))
                if K:
                    a = -1 if K[0] == '-' else 'ABCDE'.index(K[0])
                    if a != q['a']: q.setdefault('p', q['a']); q['a'] = a; st['keys'] += 1
                    q['why'] = K[1]
                if k in EX:
                    q['ty'], q['lv'] = EX[k][0][0], int(EX[k][0][1])
                    if q['a'] >= 0 and not (K and len(K[1]) > len(EX[k][1])): q['why'] = EX[k][1]
                # an option printed twice in our copy: keep one (the keyed one)
                sn = {}; drop = []
                for i, o in enumerate(q['o']):
                    o2 = o.strip().rstrip('.')
                    if o2 in sn: drop.append(sn[o2] if i == q['a'] else i); sn[o2] = i if i == q['a'] else sn[o2]
                    else: sn[o2] = i
                if drop:
                    keepi = [i for i in range(len(q['o'])) if i not in drop]; q['o'] = [q['o'][i] for i in keepi]
                    q['a'] = keepi.index(q['a']) if q['a'] in keepi else -1
                    if q.get('p', -1) >= 0: q['p'] = keepi.index(q['p']) if q['p'] in keepi else -1
                    q['dup'] = 1; st['repeated options'] += 1
                bl = [i for i, o in enumerate(q['o']) if (not re.sub(r'[-\s_.]', '', o) or re.match(r'\[(?:not (?:printed|visible)|illegible)', o, re.I)) and k != ('islamabad-2024', 184)]       # an option our copy left blank
                if bl and q['a'] not in bl:
                    keepi = [i for i in range(len(q['o'])) if i not in bl]; q['o'] = [q['o'][i] for i in keepi]
                    q['a'] = keepi.index(q['a']) if q['a'] >= 0 else -1
                    if q.get('p', -1) >= 0: q['p'] = keepi.index(q['p']) if q['p'] in keepi else -1
                    q['hid'] = 1
                if len(q['o']) == 3 and not q.get('dup') and not q.get('hid'): q['few'] = 1
                if len(q['o']) < 2: st['unusable'] += 1; continue
                keep.append(q)
            s['qs'] = keep
    # audit of 29 Dec 2026 (item 3): a question copied twice into one paper is kept once; a missing picture is marked; an explanation serves every copy of the same question
    nk = lambda t: re.sub(r'[^a-z0-9]', '', t.lower()); miss = js('figs.json')['missing']; okf = js('figs.json')['ok']; WHY = {}
    for p in PAP:
        sn = set(); p['twice'] = 0
        for s in p['secs']:
            keep = []
            for q in s['qs']:
                k = nk(q['q']) + '|' + '|'.join(sorted(map(nk, q['o'])))
                if k in sn: p['twice'] += 1; st['copied twice'] += 1; continue
                sn.add(k); keep.append(q)
                if q['n'] in miss.get(p['slug'], []): q['nofig'] = 1; st['picture missing'] += 1
                elif FIGW.search(q['q']) and '[' not in q['q'] + ' '.join(q['o']): assert q['n'] in okf.get(p['slug'], []), ('a past question speaks of a picture: read it and add it to figs.json', p['slug'], q['n'], q['q'][:90])
                if q['a'] >= 0 and q.get('why'): WHY.setdefault((nk(q['q']), nk(q['o'][q['a']])), (q['why'], q.get('ty'), q.get('lv')))
            s['qs'] = keep
    for p in PAP:
        for s in p['secs']:
            for q in s['qs']:
                if q['a'] >= 0 and not q.get('why') and len(nk(q['q'])) > 14 and (nk(q['q']), nk(q['o'][q['a']])) in WHY and not re.search(r'\b[A-D]\)|\boption [A-D]\b', WHY[(nk(q['q']), nk(q['o'][q['a']]))][0]):
                    w = WHY[(nk(q['q']), nk(q['o'][q['a']]))]; q['why'] = w[0]; st['explained from another paper'] += 1
                    if w[1] and not q.get('ty'): q['ty'], q['lv'] = w[1], w[2]
    for p in PAP: p['note'] = (p['note'] + ' ' + NOTE.get(p['slug'], '')).strip()
    slugs = {p['slug'] for p in PAP}; assert {k[0] for k in EX} <= slugs
    print('mdcat papers corrected:', dict(st)); return PAP


# ---------- kinds of past questions in English and Logical Reasoning ----------
def _kind(rules, text):
    return next((k for k, r in rules if re.search(r, text, re.I | re.S)), None)


ENG = [('Synonyms and meanings', 'Choose the word nearest in meaning.'), ('Antonyms', 'Choose the word opposite in meaning.'), ('Idioms and phrases', 'What does the expression mean?'), ('Prepositions', 'Fill the gap with the right preposition.'),
       ('Tenses and verb forms', 'Fill the gap with the right form of the verb.'), ('Active and passive voice', 'Change the voice.'), ('Direct and indirect speech', 'Change the narration.'), ('Punctuation and spelling', 'Commas, apostrophes, capitals and spelling.'),
       ('Finding the error', 'Which part of the sentence is wrong?'), ('Choosing the correct sentence', 'Grammar, order and style in one question.'), ('Words in a sentence', 'Fill the gap with the word that fits.')]
SCI = re.compile(r'\b(mole|atom|molecule|spin|ion|volt|cell|enzyme|DNA|sheep|water is expanded|wavelength|velocity|acid|gene|plant|virus|bacteria|protein|kidney|electron|current|angle|bond|organ|hormone|blood)s?\b')
PREP = {'in', 'on', 'at', 'to', 'of', 'for', 'from', 'with', 'by', 'after', 'about', 'over', 'into', 'upon', 'against', 'towards', 'toward', 'across', 'beyond', 'before', 'until', 'under', 'through', 'since', 'off', 'up', 'down', 'between', 'among', 'without', 'within', 'behind', 'around', 'along', 'than', 'out', 'above', 'below', 'beside', 'besides', 'onto', 'during', 'as', 'no preposition', 'none', 'none of these'}
AUX = {'is', 'are', 'was', 'were', 'am', 'has', 'have', 'had', 'will', 'would', 'shall', 'should', 'been', 'being', 'be', 'do', 'does', 'did', 'may', 'might', 'can', 'could', 'must', 'to', 'has been', 'have been', 'had been', 'will have', 'would have'}


def eng_kind(q):
    t = q['q']; O = [o.strip().strip('.').lower() for o in q['o']]; T = t.lower()
    if re.search(r'passage|\[figure|underlined', T): return None
    if re.search(r'antonym|opposite', T): return 'Antonyms'
    if 'capitalized one' in T or 'prefix' in T: return 'Synonyms and meanings'
    if re.search(r'indirect|reported speech|narration', T): return 'Direct and indirect speech'
    if re.search(r'passive|active voice|change (?:of |the )?voice', T): return 'Active and passive voice'
    if re.search(r'punctuat|spelling|spelt|spelled', T): return 'Punctuation and spelling'
    if re.search(r'idiom|phrasal|expression', T): return 'Idioms and phrases'
    gap = re.search(r'_{2,}|\.{4,}|…|-{4,}', t)
    if gap and sum(o in PREP for o in O) >= len(O) - 1 and sum(o in AUX for o in O) < len(O) - 1 or 'preposition' in T and gap: return 'Prepositions'
    if re.search(r'identify the (?:error|word or phrase|part)|find the error|spot the error|which part|contains? (?:an? )?error|no error', T) or any('no error' == o for o in O): return 'Finding the error'
    if re.search(r'synonym|similar in meaning|nearest in meaning|closest in meaning|same meaning|\bmeans\b|meaning of|the meaning|\bmeans?:?$', T): return None if SCI.search(t) else 'Idioms and phrases' if len(re.findall(r'\w+', re.sub(r'means?.*|meaning.*|the |of ', '', T))) > 2 and not gap else 'Synonyms and meanings'
    if re.fullmatch(r'[A-Z][A-Z\s-]{2,}[:.]?', t.strip()): return 'Synonyms and meanings'
    if re.search(r'(correct|right|following) (?:\w+ )?(sentence|statement|option)|correct one|correctly structured|sentences? (?:is|are) correct', T) and not gap and all(len(o.split()) >= 4 for o in O): return 'Choosing the correct sentence'
    if gap and not SCI.search(t):
        base = [set(re.sub(r'(ing|ed|en|es|s|d|t)$', '', w) for w in re.findall(r'[a-z]+', o)) for o in O]
        if all(any(w in AUX for w in o.split()) for o in O) or len(O) > 2 and set.intersection(*[{w[:3] for w in b if w not in AUX} or {''} for b in base]) - {''}: return 'Tenses and verb forms'
        if all(len(o.split()) <= 3 for o in O): return 'Words in a sentence'
    return None


LRK = [('Cause and effect', r'cause|(?:statement )?\(?I+\)?.*effect'), ('Course of action', r'course of action|courses of action|suggested courses|first course|most appropriate (?:approach|action|response)|no-parking|complaint about|should be the|how can schools'),
       ('Series and patterns', r'series|sequence|comes? next|next number|missing (?:term|place|alphabets)|observe the pattern|odd one|M, N, P|the missing|1, 3, |coded|pattern'), ('Deductions', r'conclusion|deduced|all \w+ are|some \w+ are|syllog|third statement|assumption|argument|a>b|in light of'),
       ('Arithmetic and quantity', r'weigh|lit(?:er|re)s?\b|\bcosts?\b|price|percent|\bRs\b|discount|twice his'), ('Relations, order and seating', r'daughter|\bson\b|mother|father|brother|sister|related|older|younger|taller|faster|boxes|seated|ranks?\b|in a row|\bstand in|five friends|wore|wearing|east|north|turned|cousin|cities'), ('Arithmetic and quantity', r'\d')]
LRT = {'Cause and effect': 6, 'Course of action': 5, 'Series and patterns': 2, 'Deductions': 3, 'Relations, order and seating': 4, 'Arithmetic and quantity': 4}


def lr_kind(q):
    return None if re.search(r'\[figure|symbols|picture|sequence of shapes|triangle|■|passage', q['q'], re.I) else _kind(LRK, q['q'])
