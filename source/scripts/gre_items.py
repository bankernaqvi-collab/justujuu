"""GRE questions in every GRE format (owner, 28 Dec 2026: audit of the GRE corner).

items(text_part, answers_part, src, measure_hint) -> list of items for the GRE simulator and the format practice page:
  {id, t, m, cat, s, psg?, tbl?, o?, b?, a, ex, src, lv}
  t: mc (one answer) · qc (quantitative comparison) · ma (select all / choose two in Quant) · se (sentence equivalence:
     six options, two right) · tc (text completion with 2 or 3 blanks; b = options per blank, a = index in each blank) ·
     ne (numeric entry; a = '28' or '25/36') · sip (select in passage; o = the passage's sentences)
  m: V or Q · cat: area key (tc, se, rc, arg, arith, alg, geo, data) · lv: 1 easier, 2 medium, 3 harder
Scoring follows ETS: a question with several parts or answers counts only when every part is right.
"""
import hashlib, re

QC_OPTS = ['Quantity A is greater.', 'Quantity B is greater.', 'The two quantities are equal.',
           'The relationship cannot be determined from the information given.']
ROMAN = ['i', 'ii', 'iii']


def iid(s, a):
    return 'G' + hashlib.md5((s + '|' + str(a)).encode()).hexdigest()[:9].upper()


def norm(s):
    # every character counts (superscripts and signs too: 8⁹¹ and 8²³ are different questions)
    return ' '.join(s.lower().split())


def area(s, m, t):
    """area of a question for the analysis (Quant by its wording)"""
    if m == 'V':
        return t
    x = s.lower().replace('perfect square', 'perfect-sq')
    if re.search(r'mean|median|mode\b|average of|standard deviation|range of|percent of the (values|students)|probabilit|chosen|choose|arrangement|committee|ways|table|enrol|survey|dice|die\b|coin|toss|quartile|distribution|frequency|sales|p\(|data set|value in a data|values in a', x): return 'data'
    if re.search(r'triangle|circle|square|rectangle|angle|polygon|perimeter|area|radius|diameter|cylinder|cube|box|hexagon|sector|arc|hypotenuse|slope|line passes|intercept|coordinate|\(\d+, ?-?\d+\)|parallel|perpendicular|\bline\b|centre', x): return 'geo'
    if re.search(r'\b[xyzabnkpq]\b ?[=<>≤≥²³+−-]|[=<>≤≥] ?\b[xyzabnk]\b|f\(|function|equation|root|solve|sequence|inequalit|\b[xyn]²|integer k|value of [xyn]', x): return 'alg'
    return 'arith'


def table_html(block):
    """a pandoc plain-text simple table (dashed lines, columns split by 2+ spaces) -> HTML"""
    rows = []
    for line in block.split('\n'):
        if not line.strip() or set(line.strip()) <= set('- '): continue
        cells = [c.strip() for c in re.split(r'\s{2,}', line.strip()) if c.strip()]
        if cells: rows.append(cells)
    if not rows: return ''
    h = '<table><thead><tr>' + ''.join(f'<th>{c}</th>' for c in rows[0]) + '</tr></thead><tbody>'
    for r in rows[1:]: h += '<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>'
    return h + '</tbody></table>'


def sentences(p):
    out = re.split(r'(?<=[.!?”])\s+(?=[“A-Z\[])', p.strip())
    return [x.strip() for x in out if x.strip()]


def paras(t):
    return [p for p in re.split(r'\n\s*\n', t) if p.strip()]


LV = {}


def answer_key(apart):
    """number -> (answer text, explanation); levels (Easy/Medium/Hard) go to LV"""
    k = {}; LV.clear()
    for p in paras(apart):
        m = re.match(r'^\s*(\d+)\.\s+(.*)$', p.strip(), re.S)
        if not m: continue
        n, body = int(m.group(1)), ' '.join(m.group(2).split())
        lvm = re.search(r'^\S+(?:,\s*[A-I])*\s*\((Easy|Medium|Hard)\)\.?\s*', body)
        lvl = {'Easy': 1, 'Medium': 2, 'Hard': 3}[lvm.group(1)] if lvm else None
        if lvm: body = re.sub(r'\s*\((Easy|Medium|Hard)\)\.?', '.', body, count=1)
        LV[n] = lvl
        lm = re.match(r'^([A-I](?:,\s*[A-I])*)(?:\.\s*|\s+(?=\S))(.*)$', body)
        if lm: k[n] = ('L', re.findall('[A-I]', lm.group(1)), lm.group(2)); continue
        vm = re.match(r'^(?:After |About )?(\$)?(−?[\d,]+(?:\.\d+)?(?:/\d+)?)(%| hours?| minutes?| days?| km/h| km| litres| cm²?| metres| seconds| years?)?(?:\.\s*|\s+(?=\S))(.*)$', body)
        if vm and not body.startswith('About '):
            unit = '$' if vm.group(1) else (vm.group(3) or '').strip()
            k[n] = ('V', vm.group(2).replace(',', '').replace('−', '-'), vm.group(4), unit); continue
        k[n] = ('T', body, '')
    return k


def split_opts(text):
    """'stem\n(A) x\n(B) y' or 'stem (A) x (B) y' -> stem, [options]"""
    parts = (re.split(r'\n\(([A-I])\)\s+', text + ' ') if re.search(r'\n\(A\) ', text) else re.split(r'\s*\(([A-I])\)\s+', ' ' + text + ' '))
    stem = parts[0].strip(); L = parts[1::2]; o = [x.strip() for x in parts[2::2]]
    if not L or L != [chr(65 + i) for i in range(len(L))]: return text.strip(), []
    return stem, o


def blanks(text):
    """'Blank (i): (A) a (B) b (C) c' lines or '(i) A a, B b, C c. (ii) D …' -> stem, [[…],[…]]"""
    if 'Blank (i)' in text:
        stem, _, rest = text.partition('Blank (i)')
        bs = []
        for seg in re.split(r'Blank \((?:i|ii|iii)\):', 'Blank (i)' + rest)[1:]:
            bs.append([x.strip() for x in re.split(r'\s*\([A-I]\)\s+', ' ' + seg.strip())[1:]])
        return stem.strip(), bs
    m = re.search(r'\s\(i\)\s+A ', text)
    if not m: return text, []
    stem, rest = text[:m.start()].strip(), text[m.start():]
    bs = []
    for seg in re.split(r'\((?:i|ii|iii)\)\s+', rest)[1:]:
        seg = seg.strip().rstrip('.')
        bs.append([re.sub(r'^[A-I] ', '', x.strip()) for x in re.split(r',\s+(?=[A-I] )', seg)])
    return stem, bs


def bold_parts(s):
    """[1] sentence … [2] sentence: the GRE's bold parts"""
    return re.sub(r'\[(\d)\]\s*([^.]*\.)', r'<b>[\1] \2</b>', s)


def join_tables(t):
    """pandoc's plain simple tables have blank lines between rows; keep each table in one paragraph"""
    out, inside = [], False
    for line in t.split('\n'):
        st = line.strip()
        if re.fullmatch(r'-{8,}', st):
            inside = not inside; out.append(line); continue
        if inside and not st: continue
        out.append(line)
    return '\n'.join(out)


def read_levels(t):
    """'Easy (13): 1, 2, 19–21. Hard (8): …. The other 33 are Medium.', 'All 25 questions are Easy' or a Level table -> ({number: level}, default)"""
    L = {'Easy': 1, 'Medium': 2, 'Hard': 3}; out = {}; dflt = None
    def put(name, nums):
        for a, b in re.findall(r'(\d+)(?:[–-](\d+))?', nums):
            for n in range(int(a), int(b or a) + 1): out[n] = L[name]
    for m in re.finditer(r'\b(Easy|Medium|Hard)(?: \(\d+\))?:\s*([\d][\d–,\s-]*)', t): put(m.group(1), m.group(2))
    for m in re.finditer(r'^\s*(Easy|Medium|Hard)\s{2,}([\dN][^\n]*)$', t, re.M): put(m.group(1), m.group(2))
    m = re.search(r'(?:The other \d+|All \d+ questions) are (Easy|Medium|Hard)', t)
    if m: dflt = L[m.group(1)]
    return out, dflt


def cut_levels(t):
    """the question text without the closing note on levels (it is not part of the last question)"""
    return re.split(r'\n\s*(?:Difficulty levels\s*\n|Levels\. (?:Easy|Medium|Hard))', t)[0]


def items(qpart, apart, src, measure=None, lv=2, warn=True, levels=None):
    lvs, dflt = levels or read_levels(qpart[len(cut_levels(qpart)):] + '\n' + apart[:len(apart) if '\nLevels.' in apart or '\nDifficulty levels' in apart else 0])
    qpart = join_tables(cut_levels(qpart))
    key = answer_key(apart)
    out, psg, tbl, rng, m, qc_sec = [], None, None, None, measure, False
    ps = paras(qpart)
    i = 0
    while i < len(ps):
        p = ps[i]; s1 = ' '.join(p.split()); i += 1
        sec = re.match(r'^Section \d+: (Verbal|Quantitative|Writing)', s1)
        if sec:
            m = {'Verbal': 'V', 'Quantitative': 'Q', 'Writing': None}[sec.group(1)]; psg = tbl = rng = None; qc_sec = False
            continue
        if re.match(r'^(Arithmetic|Algebra|Geometry|Data analysis|Text Completion|Sentence Equivalence|Reading Comprehension|Set \d)', s1):
            psg = tbl = rng = None
            if re.match(r'^(Arithmetic|Algebra|Geometry|Data analysis|Set [123])', s1) and not measure: m = 'Q'
            if re.match(r'^(Text|Sentence|Reading|Set [4-9])', s1) and not measure: m = 'V'
            continue
        if re.search(r'answer A greater, B greater', s1, re.I): qc_sec = True; continue
        r = re.search(r'[Qq]uestions (\d+)[–-](\d+)', s1)
        if r and not re.match(r'^\d+\.', s1):
            rng = (int(r.group(1)), int(r.group(2))); psg = None; tbl = None
            if '----' in p: tbl = table_html(p[p.index('-'):])
            continue
        if '-----' in p and not re.match(r'^\s*\d+\.', p):
            tbl = table_html(p); continue
        if p.startswith('  ') and not p.lstrip().startswith('-') and not re.match(r'^\s*\d+\.', p):
            txt = s1
            psg = (psg + '\n\n' + txt) if (psg and rng) else txt
            continue
        qm = re.match(r'^\s*(\d+)\.\s+(.*)$', p, re.S)
        if not qm: continue
        n = int(qm.group(1)); body = qm.group(2).strip()
        if rng and not rng[0] <= n <= rng[1]: psg = tbl = rng = None
        k = key.get(n)
        if not k:
            if warn: print('GRE ITEMS WARNING: no answer for', src, n)
            continue
        flat = ' '.join(body.split())
        it = None
        # quantitative comparison
        if re.search(r'Quantity A:|\bA: .+ B: ', flat) and (qc_sec or flat.startswith('Compare') or m == 'Q') and k[0] == 'L':
            pre, qa, qb = None, None, None
            mm = re.match(r'^(.*?)Quantity A:\s*(.*?)\s*Quantity B:\s*(.*)$', flat) or re.match(r'^(.*?)\bA:\s*(.*?)\.?\s+B:\s*(.*)$', flat)
            if mm:
                pre, qa, qb = mm.group(1), mm.group(2).rstrip('.'), mm.group(3).rstrip('.')
                pre = re.sub(r'^Compare[.,]?\s*', '', pre).strip()
                if re.match(r'(given|for|an?|the|two|three|in|if)\b', pre): pre = pre[0].upper() + pre[1:]
                if pre and not pre.endswith('.'): pre += '.'
                it = {'t': 'qc', 'm': 'Q', 's': pre, 'qa': qa, 'qb': qb, 'o': QC_OPTS, 'a': ['ABCD'.index(k[1][0])]}
        if not it and re.match(r'^Numeric entry\.', flat):
            if k[0] != 'V': print('GRE ITEMS WARNING: numeric answer not a number', src, n, k[1]); continue
            it = {'t': 'ne', 'm': 'Q', 's': re.sub(r'^Numeric entry\.\s*', '', flat), 'a': k[1], 'u': k[3]}
        if not it and re.match(r'^Select in passage', flat):
            if not psg or k[0] != 'T': continue
            sents = sentences(psg)
            target = k[1]
            q = re.search(r'“([^”]{8,})', target)
            beg = re.search(r'beginning “([^”]+)”', target)
            idx = None
            for j, se_ in enumerate(sents):
                if (beg and se_.lstrip('“').startswith(beg.group(1))) or (q and not beg and q.group(1).rstrip('.') in se_):
                    idx = j; break
            if idx is None:
                w = {'first': 0, 'second': 1, 'third': 2, 'fourth': 3, 'fifth': 4, 'last': len(sents) - 1}
                wm = re.search(r'\b(first|second|third|fourth|fifth|last) sentence', target)
                idx = w[wm.group(1)] if wm else None
            if idx is None: print('GRE ITEMS WARNING: select-in-passage answer not found', src, n); continue
            it = {'t': 'sip', 'm': 'V', 's': re.sub(r'^Select in passage:\s*', '', flat).rstrip('?') + '?', 'o': sents, 'a': [idx], 'ex_pre': ''}
        if not it and ('Blank (i)' in body or re.search(r'\s\(i\)\s+A ', flat)):
            stem, bs = blanks(body if 'Blank (i)' in body else flat)
            if k[0] != 'L' or len(k[1]) != len(bs) or not all(len(b) == 3 for b in bs): print('GRE ITEMS WARNING: blanks', src, n); continue
            a = []
            for bi, L in enumerate(k[1]):
                j = ord(L) - 65 - 3 * bi
                if not 0 <= j < 3: print('GRE ITEMS WARNING: blank letter', src, n); a = None; break
                a.append(j)
            if a is None: continue
            it = {'t': 'tc', 'm': 'V', 's': ' '.join(stem.split()), 'b': bs, 'a': a}
        if not it:
            stem, o = split_opts(body)
            stem = ' '.join(stem.split())
            if not o:
                if k[0] == 'V' and (m == 'Q' or measure == 'Q'):
                    it = {'t': 'ne', 'm': 'Q', 's': stem, 'a': k[1], 'u': k[3]}
                else:
                    continue
            elif k[0] == 'L':
                idx = [ord(L) - 65 for L in k[1]]
                if max(idx) >= len(o): print('GRE ITEMS WARNING: letter outside options', src, n); continue
                if re.match(r'^Choose two\.', stem) or (len(o) == 6 and len(idx) == 2 and m == 'V' and '____' in stem):
                    it = {'t': 'se', 'm': 'V', 's': re.sub(r'^Choose two\.\s*', '', stem), 'o': o, 'a': idx}
                elif re.match(r'^Select all', stem) or len(idx) > 1:
                    it = {'t': 'ma', 'm': m or 'V', 's': stem, 'o': o, 'a': idx}
                else:
                    it = {'t': 'mc', 'm': m or ('V' if '____' in stem else 'Q'), 's': stem, 'o': o, 'a': idx}
            else:
                continue
        if it['t'] == 'ne':
            u = it.pop('u', '')
            hint = {'$': 'Give the answer in dollars.', '%': 'Give the answer as a percent.'}.get(u, f'Give the answer in {u}.' if u else '')
            if hint and hint.lower()[:-1] not in it['s'].lower(): it['s'] += ' ' + hint
            if u == '%': it['unit'] = '%'
            if u == '$': it['unit'] = '$'
        it['m'] = it['m'] or m or 'V'
        if psg and it['m'] == 'V' and it['t'] != 'sip': it['psg'] = psg
        if psg and it['t'] == 'sip': it['psg'] = psg
        if tbl and it['m'] == 'Q': it['tbl'] = tbl
        if psg and it['m'] == 'Q': it['psg'] = psg
        s = it['s']
        if it['m'] == 'V':
            cat = 'tc' if it['t'] == 'tc' or (it['t'] == 'mc' and '____' in s and not it.get('psg')) else 'se' if it['t'] == 'se' else 'rc' if it.get('psg') or it['t'] == 'sip' else 'arg' if s.startswith('“') else 'rc'
            if cat == 'arg' and '[1]' in s: it['s'] = bold_parts(s)
        else:
            cat = area(s + ' ' + it.get('qa', '') + ' ' + it.get('qb', '') + (' table' if it.get('tbl') else ''), 'Q', it['t'])
        it['cat'] = cat
        it['ex'] = (k[2] if k[0] != 'T' else k[1]).strip()
        it['src'] = f'{src}, question {n}'
        it['lv'] = LV.get(n) or lvs.get(n) or dflt or lv
        it['id'] = iid(norm(s + it.get('qa', '') + it.get('psg', '')[:60]), it['a'])
        it.pop('ex_pre', None)
        out.append(it)
    return out


def mock_parts(mt):
    """the mock-test file's plain text -> {n: (questions text, answers text, essay prompt)}"""
    ai = mt.index('\nAnswers\n')
    res = {}
    for n in range(1, 11):
        head = f'Mock test {n}' + (' (hard)' if n == 4 else '')
        if '\n' + head + '\n' not in mt[:ai]: continue
        a = mt.index('\n' + head + '\n'); b = min([x for x in (mt.find('\nMock test ', a + 5), ai) if x > 0])
        ka = mt.index(f'\nMock test {n}\n', ai)
        nx = re.search(r'\nMock test \d+\n', mt[ka + 5:])
        kb = min([x for x in [ka + 5 + nx.start() if nx else -1] + [mt.find(e, ka + 5) for e in ('\nScore record\n', '\nLevels in each test\n', '\nAnswers: ')] if x > 0] or [len(mt)])
        q = mt[a:b]; ans = mt[ka:kb]
        w = re.search(r'Section 1: Writing \(30 minutes\)\n(.*?)\nSection 2', q, re.S)
        prompt = [' '.join(x.split()) for x in paras(w.group(1))] if w else []
        ol = re.search(r'Essay outline to compare\n(.*)$', ans, re.S)
        outline = [re.sub(r'^-\s+', '', ' '.join(x.split())) for x in paras(ol.group(1))] if ol else []
        secs = []
        for sm in re.finditer(r'\nSection (\d): (Verbal|Quantitative) \((\d+) minutes\)\n', q):
            secs.append((int(sm.group(1)), sm.group(2)[0], int(sm.group(3)), sm.start()))
        res[n] = {'q': q, 'a': ans, 'prompt': prompt, 'outline': outline, 'secs': secs}
    return res


def near_dups(a_items, b_items, th=0.8):
    """pairs (x, y) whose wording (numbers and symbols included) is th or more alike: Jaccard on character 3-grams of
    stem + quantities + options (a QC's four fixed options left out; passages ignored)"""
    def grams(it):
        o = [] if (it.get('o') or [None])[0] == QC_OPTS[0] else (it.get('o') or [])
        s = re.sub(r'^Compare the two quantities\.\s*', '', it.get('s', ''))
        t = re.sub(r'\s+', ' ', (s + ' | ' + it.get('qa', '') + ' | ' + it.get('qb', '') + ' | ' + ' | '.join(o)).lower())
        return {t[i:i + 3] for i in range(len(t) - 2)}
    bt = [(y, grams(y)) for y in b_items]
    out = []
    for x in a_items:
        gx = grams(x)
        if len(gx) < 12: continue
        for y, gy in bt:
            if x is y or len(gy) < 12: continue
            j = len(gx & gy) / len(gx | gy)
            if j >= th: out.append((x, y, round(j, 2)))
    return out


# ---- duplicate detection (GRE technical directions, 29 Dec 2026, item 6) ----
NUM_RE = re.compile(r'\d+(?:[.,]\d+)*')
_SUP = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉', '01234567890123456789')
STOP = set('a an the of to in on at by for from with and or is are was were be been do does did have has had there their '
           'it its this that these those what which how many much who whom whose when where why than then as if so'.split())


def _n(t):
    t = re.sub(r'[⁰¹²³⁴⁵⁶⁷⁸⁹]+', lambda m: '^' + m.group(0).translate(_SUP), t)
    t = re.sub(r'[₀₁₂₃₄₅₆₇₈₉]+', lambda m: '_' + m.group(0).translate(_SUP), t)
    return re.sub(r'\s+', ' ', t.lower()).strip()


def _parts(it):
    o = [] if (it.get('o') or [None])[0] == QC_OPTS[0] else (it.get('o') or [])
    s = re.sub(r'<[^>]+>', '', re.sub(r'^Compare the two quantities\.\s*', '', it.get('s', '')))
    return [_n(s), _n(it.get('qa', '')), _n(it.get('qb', '')), _n(' ¦ '.join(o))]


def _text(it): return ' ¦ '.join(_parts(it))


def skeleton(it):
    """the question (without its options) with every number replaced by #: questions sharing it form one template family"""
    p = _parts(it)
    return NUM_RE.sub('#', ' ¦ '.join(p[:3]))


def _words(t): return set(re.findall(r'[a-z]+', t))


def dup_pairs(items, th=0.75, others=None):
    """(x, y, j, why) for every pair that is the same question. Two rules:
    (1) wording at least th alike (character 3-grams, numbers included) with the same numbers (perhaps in another order)
        and no difference in words other than small function words;
    (2) quantitative comparison with the same given, one quantity the same and the other differing only in a number.
    Template families (same wording, different numbers or a different word such as ASSESS/SUCCESS) are not duplicates;
    practice sets take at most one question per family instead. With others, x comes from items and y from others;
    otherwise pairs inside items. Compares only within a measure and grams of similar size, so it is fast."""
    import bisect

    def prep(it):
        parts = _parts(it); t = ' ¦ '.join(parts)
        return {'it': it, 't': t, 'g': {t[i:i + 3] for i in range(len(t) - 2)}, 'n': sorted(NUM_RE.findall(t)),
                'w': _words(t), 'm': it.get('m', ''), 'qc': it.get('t') == 'qc', 'p': parts}
    A = [prep(x) for x in items]
    B = A if others is None else [prep(y) for y in others]
    out = []
    # rule 2: the same given (not empty), one quantity the same and the other differing only in its numbers
    sk = lambda t: NUM_RE.sub('#', t)
    idx = {}
    for b in B:
        if b['qc'] and b['p'][0].strip(): idx.setdefault(b['p'][0], []).append(b)
    for a in A:
        if not a['qc'] or not a['p'][0].strip(): continue
        for b in idx.get(a['p'][0], []):
            if b is a or (others is None and id(b['it']) <= id(a['it'])): continue
            (a1, a2), (b1, b2) = a['p'][1:3], b['p'][1:3]
            if (a1 == b1 and sk(a2) == sk(b2)) or (a2 == b2 and sk(a1) == sk(b1)):
                out.append((a['it'], b['it'], 1.0, 'same wording and numbers' if (a1, a2) == (b1, b2) else 'same comparison with one number changed'))
    Bs = sorted([b for b in B if len(b['g']) >= 12], key=lambda b: len(b['g']))
    sizes = [len(b['g']) for b in Bs]
    for a in A:
        ga = a['g']
        if len(ga) < 12: continue
        lo, hi = bisect.bisect_left(sizes, len(ga) * th), bisect.bisect_right(sizes, len(ga) / th)
        for b in Bs[lo:hi]:
            if b is a or b['m'] != a['m'] or (others is None and id(b['it']) <= id(a['it'])): continue
            if a['qc'] and b['qc'] and a['p'][0].strip() and a['p'][0] == b['p'][0] and a['p'][1:3] == b['p'][1:3]: continue  # rule 2 has it
            gb = b['g']; inter = len(ga & gb); j = inter / (len(ga) + len(gb) - inter)
            if j < th or a['n'] != b['n'] or (a['w'] ^ b['w']) - STOP: continue
            out.append((a['it'], b['it'], round(j, 2), 'same wording and numbers' if a['t'] == b['t'] else 'same question in other words' if NUM_RE.findall(a['t']) == NUM_RE.findall(b['t']) else 'same numbers in another order'))
    return out


def families(items):
    """template family key for each item id (only for families of two or more)"""
    k = {}
    for it in items: k.setdefault((it.get('m'), skeleton(it)), []).append(it)
    return {it['id']: hashlib.md5(repr(key).encode()).hexdigest()[:6] for key, v in k.items() if len(v) > 1 for it in v}
