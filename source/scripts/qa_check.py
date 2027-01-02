"""Quality gate, run by build.sh after every build (owner, 24 Dec 2026, item 14).
Stops the build (exit 1) on: an answer that is not one of its options, two identical options, a link inside the site that
leads nowhere, a sitemap entry with no page, the name of another preparation website, a mock-test section with too few
questions or a repeated question. Warns on: questions without an explanation, exact repeats within a subject, figures that
disagree with the central list of key facts (source/data/facts.json), duplicate page titles, "Applications open" after the
last date, long paragraphs repeated within a notes page. The full report goes to qa-report.txt (not published)."""
import json, re, os, sys, glob, collections, html, datetime
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
PUB = os.path.join(OUT, 'public'); DATA = os.path.join(PUB, 'data')
hard, warn, rep = [], [], []
def H(msg): hard.append(msg)
def W(msg): warn.append(msg)
norm = lambda s: re.sub(r'\s+', ' ', str(s).strip().lower()).rstrip('.')
# ---- questions
subs = [f for f in glob.glob(DATA + '/*.json') if not re.search(r'/(exam-|skill-|english|search-|syllabus|daily|mdcat-(paper|q-|sample|diagnostic|nums-paper))', f)]
seen = collections.Counter(); noex = collections.Counter(); texts = []
for f in subs:
    d = json.load(open(f, encoding='utf-8'))
    for t in d.get('topics', []):
        for i, q in enumerate(t['qs']):
            where = f"{d['name']} | {t['name']} | Q{i+1}"
            o, a = q[1], q[2]
            if not (isinstance(a, int) and 0 <= a < len(o)): H(f'answer not among the options: {where}')
            if len(set(map(str.strip, o))) < len(o): H(f'two identical options: {where}: {o}')
            if (len(q) < 5 or not q[4]) and d['slug'] != 'past-papers': noex[d['name']] += 1   # past-paper explanations are on the pages
            seen[(d['name'], norm(q[0]), norm(o[a]) if 0 <= a < len(o) else '')] += 1
            texts.append((where, q[0] + ' ' + (o[a] if 0 <= a < len(o) else '') + ' ' + (q[4] if len(q) > 4 else '')))
for s, n in noex.items(): W(f'{n} question(s) without an explanation in {s}')
dups = [k for k, v in seen.items() if v > 1]
if dups: W(f'{len(dups)} question(s) repeated within their subject, e.g. {dups[0][0]}: {dups[0][1][:70]}')
# ---- question IDs (review of 25 Dec 2026): two different questions must never share an ID (same hash as app.js qid)
_LAWPRE = re.compile(r'^\[[^\]]*(?:Act|Ordinance|Order|Code|Constitution|laws)\b[^\]]*\] ')      # the Act's name in front of a law question is not part of its ID
def _qid(q, a):
    q = _LAWPRE.sub('', q)
    b = (q + '|' + a).encode('utf-16-le'); h, f = 5381, 0x811c9dc5
    for i in range(0, len(b), 2):
        c = b[i] | (b[i + 1] << 8); h = (h * 33 + c) & 0xffffffff; f = ((f ^ c) * 0x01000193) & 0xffffffff
    def b36(n, w):
        d = ''
        while n: n, r = divmod(n, 36); d = '0123456789abcdefghijklmnopqrstuvwxyz'[r] + d
        return d.rjust(w, '0')
    return 'JJ-' + (b36(h, 7) + b36(f & 0xfffff, 4)).upper()
_ids = {}
for f in subs:
    d = json.load(open(f, encoding='utf-8'))
    for t in d.get('topics', []):
        for q in t['qs']:
            if not (0 <= q[2] < len(q[1])): continue
            k = (q[0], str(q[1][q[2]])); i = _qid(*k)
            if _ids.setdefault(i, k) != k: H(f'two questions share the ID {i}: {k[0][:50]} / {_ids[i][0][:50]}')
# ---- question bank review of 1 Jan 2027: an explanation must say more than the answer (the judicial bank had 93 that only repeated it)
_nz = lambda s: re.sub(r'[^a-z0-9]+', ' ', str(s).lower()).strip()
_echo = [(os.path.basename(f), q[0]) for f in glob.glob(DATA + '/judicial-exams.json') for t in json.load(open(f, encoding='utf-8'))['topics'] for q in t['qs']
         if len(q) > 4 and _nz(q[4]) and _nz(q[4]) in _nz(q[1][q[2]])]
if _echo: W(f'{len(_echo)} explanation(s) that only repeat the answer, e.g. {_echo[0][0]}: {_echo[0][1][:70]}')
# the computed GRE interest questions are worked out again here with exact fractions (one key had lost its 50 cents)
from fractions import Fraction as _Fr
_gi = 0
for m in re.finditer(r'\$([\d,]+) is invested for 2 years at (\d+)% a year\. How many dollars more[^"]*", "a": ?"([\d.]+)"', json.dumps(json.load(open(DATA + '/gre-formats.json', encoding='utf-8')))):
    _gi += 1
    if _Fr(m.group(3)) != int(m.group(1).replace(',', '')) * _Fr(int(m.group(2)), 100) ** 2: H(f'GRE interest answer wrong: {m.group(0)[:70]} -> {m.group(3)}')
if not _gi: W('GRE interest check found no questions: has their wording changed?')
# ---- MDCAT papers, unit questions, sample papers, diagnostic (29 Dec 2026)
_samp = {}
for f in glob.glob(DATA + '/mdcat-paper-*.json') + glob.glob(DATA + '/mdcat-q-*.json') + glob.glob(DATA + '/mdcat-sample-*.json') + glob.glob(DATA + '/mdcat-nums-paper-*.json') + glob.glob(DATA + '/mdcat-diagnostic-*.json'):
    d = json.load(open(f, encoding='utf-8')); b = os.path.basename(f); qq = [q for a in d.get('areas', d['topics'] if 'areas' not in d else []) for q in a['qs']]
    for q in qq:
        if not (isinstance(q[2], int) and 0 <= q[2] < len(q[1])) or not q[0].strip() or not all(str(o).strip() for o in q[1]): H(f'MDCAT question invalid: {b} | {q[0][:60]}')
    if 'areas' in d and (len(qq) != d['full'] or [q[8] for q in sorted(qq, key=lambda q: q[8])] != sorted({q[8] for q in qq})): H(f'MDCAT paper order or count wrong: {b}')
    if 'sample' in b:
        for q in qq:
            if len(q[1]) != 4 or len(str(q[4]).split()) < 6: H(f'MDCAT sample question without four options or a full explanation: {b} | {q[0][:60]}')
        if [len(a['qs']) for a in d['areas']] != [81, 45, 36, 9, 9]: H(f'MDCAT sample paper weights wrong: {b}')
        for q in qq:
            if norm(q[0]) in _samp: H(f'MDCAT question in two sample papers: {b}, {_samp[norm(q[0])]} | {q[0][:60]}')
            _samp[norm(q[0])] = b
# the NUMS practice papers must share nothing with the PMDC units, the past papers or the sample papers (audit of 29 Dec 2026)
_pm = {}
for f in [x for s in ('biology', 'chemistry', 'physics', 'english', 'logical-reasoning') for x in glob.glob(DATA + f'/mdcat-{s}.json')] + glob.glob(DATA + '/mdcat-paper-*.json'):
    d = json.load(open(f, encoding='utf-8'))
    for a in d.get('areas') or d['topics']:
        for q in a['qs']: _pm[norm(q[0]) + '|' + norm(q[1][q[2]])] = os.path.basename(f)
for f in glob.glob(DATA + '/mdcat-nums-paper-*.json'):
    for a in json.load(open(f, encoding='utf-8'))['areas']:
        for q in a['qs']:
            k = norm(q[0]) + '|' + norm(q[1][q[2]])
            if k in _pm: H(f'NUMS paper repeats a question of {_pm[k]}: {q[0][:70]}')
for f in glob.glob(DATA + '/mdcat-*.json'):
    if re.search('mdcat-(biology|chemistry|physics|english|logical-reasoning|nums-extra)', f):
        for t in json.load(open(f, encoding='utf-8'))['topics']:
            for q in t['qs']:
                if len(str(q[4] if len(q) > 4 else '').split()) < 5: W(f'MDCAT explanation under five words: {t["name"]} | {q[0][:60]}')
# ---- MDCAT technical audit (29 Dec 2026, items 3, 4 and 6): repeated questions, repeated options, invalid answers, missing explanations,
# missing pictures, separate banks and the official difficulty mix. The figures go to qa-report.txt under "MDCAT bank".
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mdcat_more as _MM
_mq = lambda t: re.sub(r'[^a-z0-9²³⁰-⁹₀-₉⁺⁻+=αβγθλπ.\-/]', '', re.sub(r'<[^>]+>', '', t.lower()))
_opt = lambda o: re.sub(r'\s+', ' ', str(o)).strip().rstrip('.')
_grams = lambda t: {t[i:i + 4] for i in range(len(t) - 3)}
_banks = {}; _rep = collections.Counter()
def _load(name, files, key='areas'):
    L = []
    for f in files:
        d = json.load(open(f, encoding='utf-8'))
        for a in d.get('areas') or d['topics']:
            for q in a['qs']: L.append((os.path.basename(f), a.get('name', ''), q))
    _banks[name] = L
_load('PMDC mock', [DATA + '/exam-mdcat-mock-test.json']); _load('NUMS mock', [DATA + '/exam-mdcat-nums-mock-test.json']); _load('diagnostic', sorted(glob.glob(DATA + '/mdcat-diagnostic-*.json')))
_load('units', [DATA + f'/mdcat-{s}.json' for s in ('biology', 'chemistry', 'physics', 'english', 'logical-reasoning')]); _load('NUMS units', [DATA + '/mdcat-nums-extra.json']); _load('sample papers', sorted(glob.glob(DATA + '/mdcat-sample-*.json'))); _load('past papers', sorted(glob.glob(DATA + '/mdcat-paper-*.json')))
for n, L in _banks.items():
    seen = {}
    for f, a, q in L:
        _rep[n + ': questions'] += 1; where = f'{n} | {f} | {q[0][:70]}'; o = [_opt(x) for x in q[1]]
        if not (isinstance(q[2], int) and 0 <= q[2] < len(q[1])): H('MDCAT invalid answer: ' + where)
        if len(set(o)) < len(o): H('MDCAT option given twice: ' + where)
        if n != 'past papers' and len(o) != 4: H('MDCAT question without four options: ' + where)
        ex = str(q[4] if len(q) > 4 else '')
        if len(ex.split()) < 4:
            _rep[n + ': without an explanation'] += 1
            if n != 'past papers': H('MDCAT question without an explanation: ' + where)
        k = _mq(q[0]) + '|' + '|'.join(sorted(_mq(x) for x in o)); k = (f if n == 'past papers' else '') + k
        if k in seen: H('MDCAT question twice in one bank: ' + where)
        seen[k] = 1
        if n != 'past papers' and _MM.FIGW.search(q[0]) and '[' not in q[0] and not (len(q) > 3 and isinstance(q[3], str) and q[3]): H('MDCAT question speaks of a picture that is not there: ' + where)
        if n in ('units', 'NUMS units') and len(q) > 3 and q[3] and not os.path.exists(os.path.join(PUB, 'assets/img/maths', q[3])): H('MDCAT picture file missing: ' + where)
# (a past question that speaks of a picture must be in figs.json: mdcat_more.papers() stops the build)
for m in _MM.paper_faults(_MM.papers(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'mdcat_papers.json'), encoding='utf-8')))): H('MDCAT past paper: ' + m)
# separate banks: no question of one in another, not even reworded slightly
_key = lambda q: _mq(q[0]) + '|' + _mq(q[1][q[2]])
for x, y in (('PMDC mock', 'NUMS mock'), ('PMDC mock', 'diagnostic'), ('NUMS mock', 'diagnostic'), ('units', 'NUMS mock'), ('units', 'diagnostic'), ('sample papers', 'NUMS mock'), ('sample papers', 'diagnostic'), ('sample papers', 'PMDC mock'), ('past papers', 'diagnostic')):
    A = {_key(q): q for _, _, q in _banks[x]}; ga = [(_grams(_mq(q[0])), _mq(q[1][q[2]]), q) for q in A.values() if len(_mq(q[0])) > 24]
    ix = collections.defaultdict(list)
    for i, (_, an, _) in enumerate(ga): ix[an].append(i)
    for _, _, q in _banks[y]:
        if _key(q) in A: H(f'MDCAT banks not separate: {x} and {y} share | {q[0][:80]}'); continue
        g = _grams(_mq(q[0]))
        for i in ix.get(_mq(q[1][q[2]]), []):
            b = ga[i][0]
            if len(g) > 20 and len(g & b) / len(g | b) >= .72: H(f'MDCAT banks: nearly the same question in {x} and {y} | {q[0][:80]} / {ga[i][2][0][:80]}')
# near repeats inside a bank
for n in ('PMDC mock', 'NUMS mock', 'diagnostic'):
    ix = collections.defaultdict(list)
    for _, _, q in _banks[n]:
        g = _grams(_mq(q[0])); an = _mq(q[1][q[2]])
        for b, q2 in ix[an]:
            if len(g) > 20 and len(g & b) / len(g | b) >= .8: H(f'MDCAT near repeat inside {n}: {q[0][:80]} / {q2[0][:80]}')
        ix[an].append((g, q))
# the same idea in other words, options in another order or not (audit of 29 Dec 2026, item 6): one question per idea across the mocks, the diagnostic and the sample papers
_all = [(n, q) for n in ('diagnostic', 'sample papers', 'NUMS mock', 'PMDC mock') for _, _, q in _banks[n]]
for sc, i, j in _MM.repeats([(q[0], q[1][q[2]]) for _, q in _all]):
    a, b = _all[i], _all[j]
    if a[0] == b[0] == 'sample papers': continue        # real past questions; qa above stops exact repeats
    H(f'MDCAT same idea twice ({sc}): {a[0]} | {a[1][0][:80]} / {b[0]} | {b[1][0][:80]}')
# the official mix must be possible in every section of a full mock
for f in ('exam-mdcat-mock-test', 'exam-mdcat-nums-mock-test'):
    d = json.load(open(DATA + f'/{f}.json', encoding='utf-8')); cum = e0 = h0 = 0
    for a in d['areas']:
        cum += a['n']; e1 = int(cum * d['mix'][0] / 100 + .5) - e0; h1 = int(cum * d['mix'][2] / 100 + .5) - h0; e0 += e1; h0 += h1; c = collections.Counter(q[6] for q in a['qs']); w = {1: e1, 2: a['n'] - e1 - h1, 3: h1}
        for lv in (1, 2, 3):
            if c[lv] < w[lv]: H(f"MDCAT mix: {f} {a['name']} level {lv}: {c[lv]} in the bank, {w[lv]} needed")
        _rep[f"{f[5:]} {a['name']}: full papers before a repeat"] = min(c[lv] // w[lv] for lv in w if w[lv])
MDREP = [f'{k}: {v}' for k, v in _rep.items()]
# ---- mocks
for f in glob.glob(DATA + '/exam-*.json'):
    d = json.load(open(f, encoding='utf-8')); used = set()
    for a in d['areas']:
        qs = a.get('qs', [])
        if len(qs) < a.get('n', 0): H(f"mock section too small: {os.path.basename(f)} | {a.get('name')} has {len(qs)} of {a['n']}")
        for q in qs:
            k = (q[0], q[1][q[2]] if 0 <= q[2] < len(q[1]) else '')
            if k in used: H(f'question repeated in a mock: {os.path.basename(f)} | {q[0][:60]}')
            used.add(k)
# ---- GRE simulator and format practice (GRE audit, 28 Dec 2026): mock questions never in the practice banks, no repeat across
#      mocks, every answer valid in its format, the ETS section sizes
def _gkey(it): return norm(re.sub(r'<[^>]+>', '', it.get('s', '')) + ' | ' + it.get('qa', '') + ' | ' + it.get('qb', '') + ' | ' + ' | '.join(o for o in (it.get('o') or []) if not o.startswith('Quantity ') and not o.startswith('The relationship') and not o.startswith('The two quantities')))
def _gok(it, where):
    t = it.get('t'); o = it.get('o') or []; a = it.get('a')
    if t in ('mc', 'qc', 'sip') and not (isinstance(a, list) and len(a) == 1 and 0 <= a[0] < len(o)): H(f'GRE answer not among the options: {where}')
    if t == 'ma' and not (a and all(0 <= x < len(o) for x in a)): H(f'GRE select-all answer invalid: {where}')
    if t == 'se' and not (len(o) == 6 and len(a) == 2 and all(0 <= x < 6 for x in a)): H(f'GRE sentence equivalence needs six options and two answers: {where}')
    if t == 'tc' and not (len(a) == len(it.get('b', [])) and all(0 <= x < len(b) for x, b in zip(a, it['b']))): H(f'GRE text completion answer invalid: {where}')
    if t == 'ne':
        try: float(eval(str(a).replace('−', '-'), {'__builtins__': {}}))
        except Exception: H(f'GRE numeric answer not a number: {where}: {a}')
    if o and len(set(map(norm, o))) < len(o): H(f'GRE two identical options: {where}')
    if not it.get('ex'): W(f'GRE question without an explanation: {where}')
_gs, _gp = os.path.join(DATA, 'gre-sim.json'), os.path.join(DATA, 'gre-formats.json')
if os.path.exists(_gs) and os.path.exists(_gp):
    _mocks = json.load(open(_gs, encoding='utf-8'))['mocks']; _prac = json.load(open(_gp, encoding='utf-8'))['items']
    _mk, _ids = {}, collections.Counter()
    for m in _mocks:
        for k, sec in m['sec'].items():
            for var in ('std', 'hard'):
                if var not in sec: continue
                want = 12 if k.endswith('1') else 15
                if len(sec[var]) != want: H(f'GRE {m["title"]} section {k} ({var}) has {len(sec[var])} questions, not {want}')
                for it in sec[var]:
                    _gok(it, it['src']); _ids[it['id']] += 1
                    kk = _gkey(it)
                    if kk in _mk and _mk[kk] != m['n']: H(f'GRE question in two mocks: {it["src"]}')
                    _mk.setdefault(kk, m['n'])
            if k.endswith('2') and not ('std' in sec and 'hard' in sec): H(f'GRE {m["title"]} section {k} lacks its standard or harder version')
    _pk = set()
    for it in _prac:
        _gok(it, it['src']); _ids[it['id']] += 1; _pk.add(_gkey(it))
    for f in glob.glob(DATA + '/gre-practice*.json'): pass
    _gre_mcq = []
    for f in subs:
        d = json.load(open(f, encoding='utf-8'))
        if d.get('name') == 'GRE Practice':
            for t in d.get('topics', []):
                for q in t['qs']:
                    stem = q[0].split('\n\n')[-1]
                    m2 = re.match(r'^Compare the two quantities\.\s*(.*?)\nQuantity A: (.*)\nQuantity B: (.*)$', stem, re.S)
                    _gre_mcq.append(_gkey({'s': m2.group(1), 'qa': m2.group(2), 'qb': m2.group(3)}) if m2 else _gkey({'s': stem, 'o': q[1]}))
    _bad = [k for k in _mk if k in _pk or k in set(_gre_mcq)]
    for k in _bad: H(f'GRE mock question also in the practice banks: {k[:90]}')
    for i, n in _ids.items():
        if n > 1: H(f'GRE question ID used twice: {i}')
    # automated duplicate and near-duplicate check (GRE technical directions, 29 Dec 2026, item 6): the same question
    # twice in the practice banks, inside or across the mocks, or between a mock and the banks stops the build
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gre_items as _GI
    _mall = [it for m in _mocks for sec in m['sec'].values() for var in ('std', 'hard') for it in sec.get(var, [])]
    _nd = 0
    for x, y, j, why in _GI.dup_pairs(_prac): H(f'GRE duplicate in the practice banks ({why}): {x["src"]} / {y["src"]}'); _nd += 1
    for x, y, j, why in _GI.dup_pairs(_mall): H(f'GRE duplicate in the mock tests ({why}): {x["src"]} / {y["src"]}'); _nd += 1
    for x, y, j, why in _GI.dup_pairs(_mall, others=_prac): H(f'GRE mock question also in practice ({why}): {x["src"]} / {y["src"]}'); _nd += 1
    _fam = len({it['fam'] for it in _prac if it.get('fam')})
    rep.append(f'GRE: {len(_mk)} mock questions in {len(_mocks)} mocks, {len(_prac)} practice questions, {len(_gre_mcq)} topic-page questions; {len(_bad)} mock questions found in practice; duplicate scan: {_nd} duplicates, {_fam} number-template families (one per practice set)')
# ---- pages: links, titles, banned names, expired badges, repeated paragraphs
files = set()
for r, _, fs in os.walk(PUB):
    for fn in fs: files.add(os.path.relpath(os.path.join(r, fn), PUB).replace(os.sep, '/'))
titles = collections.defaultdict(list); broken = collections.Counter(); BANNED = re.compile(r'cssprep|csshub|css ?forum|ilmkidunya|pakmcqs|testpoint|dani ?medico|mdcat ?guide|perfect ?24 ?u|pak learning spot|mbbs\.com\.pk|5-Year Topic Overlap|MDCAT Past Papers Book', re.I)
today = datetime.date.today().isoformat()
notes_texts = []
for rel in sorted(x for x in files if x.endswith('.html')):
    h = open(os.path.join(PUB, rel), encoding='utf-8').read()
    m = re.search(r'<title>(.*?)</title>', h, re.S)
    if m and 'noindex' not in h: titles[html.unescape(m.group(1))].append(rel)
    if BANNED.search(re.sub(r'<script.*?</script>', '', h, flags=re.S)): H(f'name of another preparation website on {rel}: {BANNED.search(h).group(0)}')
    if re.search(r'project-files|judicial-notes/sources|the project’s \w', h): H(f'working-file note of the author left on {rel}')
    if re.search(r'<(?:article|section|div|li)\b[^>]*\sdata-close=', h): H(f'data-close on a whole card ({rel}): only a badge may carry it, its text is replaced after the date')
    if rel == 'govt-jobs.html' and re.search(r"</b> \[(?:'|&#x27;|&#39;|&quot;)", h): H('a list printed raw (with brackets) on the jobs board')
    for c, txt in re.findall(r'data-close="([0-9-]+)"[^>]*>([^<]*)<', h):
        if c < today and 'Applications open' in txt: W(f'"Applications open" shown after the last date ({c}) on {rel}')
    base = os.path.dirname(rel)
    for href in re.findall(r'<[a-zA-Z][^<>]*?\s(?:href|src)="([^"#?]+)', h):   # real tags only, not escaped code samples (&lt;a href=...)
        if href.startswith(('http:', 'https:', 'mailto:', 'tel:', 'data:', 'javascript:', '//', 'whatsapp:')) or href.startswith('/api/'): continue
        if '{' in href or '$' in href or "'" in href or '+' in href: continue
        if href == '/community' or href.startswith('/community/'): continue   # built by netlify/functions/community.mjs
        p = os.path.normpath(href.lstrip('/') if href.startswith('/') else os.path.join(base, href)).replace(os.sep, '/')
        if p in files or p + '.html' in files or p + '/index.html' in files or p == '.' : continue
        broken[(rel, href)] += 1
    am = re.search(r'<article class="notes[^>]*>(.*?)</article>', h, re.S)
    if am:
        seenp = set()
        for para in re.findall(r'<p\b[^>]*>(.*?)</p>', am.group(1), re.S):
            k = re.sub(r'\W+', ' ', re.sub(r'<[^>]+>', '', para)).strip().lower()
            if len(k) >= 200:
                if k in seenp: rep.append(f'repeated paragraph on {rel}: {k[:90]}')
                seenp.add(k)
        notes_texts.append((rel, re.sub(r'<[^>]+>', ' ', am.group(1))))
for (rel, href), n in list(broken.items())[:200]: H(f'broken link on {rel}: {href}')
if len(broken) > 200: H(f'... and {len(broken) - 200} more broken links')
for t, ps in titles.items():
    if len(ps) > 1: W(f'{len(ps)} pages share the title "{t[:80]}": {", ".join(ps[:3])}')
# ---- sitemap
smi = open(os.path.join(PUB, 'sitemap.xml'), encoding='utf-8').read()
sm = ''.join(open(os.path.join(PUB, x), encoding='utf-8').read() for x in re.findall(r'<loc>https://justujuu\.org/(sitemap-[^<]+)</loc>', smi) if x != 'sitemap-community.xml')   # that one is made by the community function
if 'sitemap-community.xml' not in smi: H('the community sitemap is missing from sitemap.xml')
sml = [u for u in re.findall(r'<loc>https://justujuu\.org/?([^<]*)</loc>', sm)]
if len(sml) < 1000: H(f'sitemaps list only {len(sml)} pages')
if len(sml) != len(set(sml)): H('a page is listed twice in the sitemaps')
# search visibility (29 Dec 2026): robots.txt must not block a listed page; a listed page must be its own canonical and carry no
# noindex; every page that may be listed must be in a sitemap
dis = [x.strip() for x in re.findall(r'^Disallow:(.*)$', open(os.path.join(PUB, 'robots.txt'), encoding='utf-8').read(), re.M) if x.strip()]
smset = set(sml)
for u in sml:
    if u and u + '.html' not in files: H(f'sitemap lists a missing page: /{u}'); continue
    if any(('/' + u).startswith(d) for d in dis): H(f'robots.txt blocks a page in the sitemap: /{u}')
nx = 0
for r_, _, fs_ in os.walk(PUB):
    for f_ in fs_:
        if not f_.endswith('.html'): continue
        rel_ = os.path.relpath(os.path.join(r_, f_), PUB).replace(os.sep, '/'); u_ = '' if rel_ == 'index.html' else rel_[:-5]
        h_ = open(os.path.join(r_, f_), encoding='utf-8').read(20000)
        ni_ = bool(re.search(r'<meta name="robots" content="[^"]*noindex', h_)); nx += ni_
        c_ = re.search(r'<link rel="canonical" href="https://justujuu\.org/([^"]*)"', h_)
        c_ = c_.group(1) if c_ else None
        if c_ is None: H(f'no canonical address on {rel_}')
        elif c_ != u_ and c_ not in smset: H(f'canonical of {rel_} is not a listed page: /{c_}')
        if u_ in smset and (ni_ or c_ != u_): H(f'sitemap lists a page Google is told not to index: /{u_}')
        if u_ not in smset and not ni_ and c_ == u_: H(f'page is in no sitemap: /{u_}')
if nx > 20: H(f'{nx} pages carry noindex: more than expected')
# ---- central facts
facts = json.load(open(os.path.join(OUT, 'source', 'data', 'facts.json'), encoding='utf-8'))
conf = collections.Counter()
for fct in facts:
    rx = re.compile(fct['re'])
    acc = {a.replace(',', '') for a in fct['accept']}
    for where, t in texts + notes_texts:
        for m in rx.finditer(t):
            v = next((g for g in m.groups() if g), '').replace(',', '').rstrip('.')
            if v and v not in acc:
                conf[fct['id']] += 1
                if conf[fct['id']] <= 5: W(f"fact '{fct['what']}' reads {v} (central list: {fct['accept'][0]}) in {where[:90]}: …{t[max(0, m.start()-40):m.end()+20].strip()[:160]}…")
# ---- report
lines = [f'Justujuu quality check, {datetime.datetime.now():%d %B %Y %H:%M}', f'Stops: {len(hard)}', *hard, '', f'Warnings: {len(warn)}', *warn, '', f'Repeated paragraphs in notes: {len(rep)}', *rep]
lines += ['', '== MDCAT bank'] + MDREP
open(os.path.join(OUT, 'qa-report.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print(f'quality check: {len(hard)} stop(s), {len(warn)} warning(s), {len(rep)} repeated note paragraph(s); details in qa-report.txt')

# ---- permanent checks for every upload (owner's "Fresh Directions", 2 Jan 2027)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sums as _sums, statute as _T, fresh_fixes as _F
_SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'); _okj = json.load(open(os.path.join(_SRC, 'qa_allowed.json'), encoding='utf-8'))
_J = _T.index(json.load(open(os.path.join(_SRC, 'judicial.json'), encoding='utf-8'))); _cnt = collections.Counter(); _fam = collections.Counter(); _pk = collections.Counter(); _bad = collections.defaultdict(list)
for f in subs:
    d = json.load(open(f, encoding='utf-8')); sn = d.get('name') or ''
    for t in d.get('topics', []):
        for r in t['qs']:
            q = dict(q=r[0], o=r[1], a=r[2], ex=(r[4] if len(r) > 4 else '') or '', ref=(r[5] if len(r) > 5 else '') or ''); pa = len(r) > 6 and r[6] == 1; a = str(q['o'][q['a']]); b = _F.bare(q['q'])
            c = _sums.check(q)                                                       # 1. every sum is worked out again
            if c is True: _cnt['sums'] += 1
            elif c: _bad['sum'].append((b, a, c))
            if sn == 'Judicial Exams':
                x = _T.find(_J, t['name'], dict(q, q=b))                             # 2. figures of a legal answer stand in the section it cites
                if x:
                    _cnt['law'] += 1; sh, fig = _T.support(dict(q, q=b), x[2])
                    if fig: _bad['law'].append((b, a, 'not in ' + _T.cite(t['name'], x[0], x[1]) + ': ' + ', '.join(sorted(fig))))
                if _F.unnamed(q['q']) and _F.act_for(t['name'], q['q']) != '-': _bad['act'].append((b, a, 'cites a section without naming the law'))
            if not pa:
                if _F.computed(sn, q['q']): _fam[(sn, t['name'], _F.template(q['q']), _F.cap_of(q['q']))] += 1
                p = _F.pattern_key(sn, q['q'])
                if p: _pk[(sn, p, a.lower())] += 1
            w = len(re.findall(r'[^\W_]+', q['ex']))                                # 3. a bare citation is not an explanation
            if w <= 4 and d.get('slug') != 'past-papers' and not re.search(r'[=×÷−+]', q['ex']): _bad['short'].append((b, a, q['ex']))
for k, v in _fam.items():
    if v > k[3] + 3: H(f'{v} questions from one template in {k[0]} / {k[1]} (at most {k[3]}): {k[2][:60]}')
for k, v in _pk.items():
    if v > 1: H(f'the same question {v} times in {k[0]}: {k[1][:60]}')
for kind, L in _bad.items():
    L = [x for x in L if x[0] + '|' + x[1] not in _okj.get(kind, {})]; _cnt[kind + ' to read'] = len(L)
    for x in L[:8]: (H if kind in ('sum', 'law') else W)(f'{kind}: {x[0][:80]} => {x[1][:40]} [{x[2][:60]}]')
    if len(L) > 8: (H if kind in ('sum', 'law') else W)(f'{kind}: {len(L)} in all (read them; if the answer is right, add the key to source/data/qa_allowed.json with the reason)')
NEWCHK = dict(_cnt); print('  sums worked out again', _cnt['sums'], '· legal answers compared with the law text', _cnt['law'])
json.dump({k: [list(x) for x in v] for k, v in _bad.items()}, open('/tmp/qa_bad.json', 'w'), ensure_ascii=False) if os.path.isdir('/tmp') else None
for x in hard[:15]: print('  STOP:', x)
sys.exit(1 if hard else 0)
