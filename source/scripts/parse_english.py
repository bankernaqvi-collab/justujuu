"""CSS English module: turn the owner's Word notes (Essay + Precis & Composition, with exercises and answer key)
into source/data/english.json for build.py.

Usage: python3 source/scripts/parse_english.py source/inputs/english/notes.docx source/data/english.json
"""
import json, re, subprocess, sys, html as H
from bs4 import BeautifulSoup, NavigableString, Tag

src, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(['pandoc', src, '-t', 'html5', '--wrap=none'], capture_output=True, text=True, check=True).stdout
soup = BeautifulSoup(raw, 'html.parser')
for t in soup.find_all(['h1', 'h2', 'h3']):
    t.string = re.sub(r'\s+', ' ', t.get_text(' ', strip=True))
for t in soup.find_all(True):
    for a in ('id', 'class', 'style', 'width'):
        if a in t.attrs and t.name not in ('span',): del t[a]
for col in soup.find_all(['colgroup']): col.decompose()

def txt(el): return re.sub(r'\s+', ' ', el.get_text(' ', strip=True) if isinstance(el, Tag) else str(el)).strip()
def inner(el): return ''.join(str(c) for c in el.contents).strip()
def slugify(s): return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', s.lower())).strip('-')

AREA = [('PR', 'Grammar'), ('PU', 'Grammar'), ('PV', 'Vocabulary'), ('PW', 'Vocabulary'), ('CJ', 'Grammar'), ('VO', 'Grammar'), ('NA', 'Grammar'),
        ('MG', 'Grammar'), ('ID', 'Vocabulary'), ('OW', 'Vocabulary'), ('SC', 'Correction'), ('TR', 'Translation'),
        ('E', 'Essay'), ('P', 'Precis'), ('C', 'Comprehension'), ('T', 'Grammar'), ('A', 'Grammar'), ('V', 'Vocabulary')]
def area(i): return next(a for p, a in AREA if re.match(p + r'\d', i))

# ---------------- answer key ----------------
body = list(soup.children)
els = [e for e in body if isinstance(e, Tag)]
ak = next(i for i, e in enumerate(els) if e.name == 'h2' and txt(e).startswith('19. Answer key'))
notes_els, key_els = els[:ak], els[ak:]
ID = r'(P1, Passage [AB]|[A-Z]{1,2}\d{1,2}|Q\.\d)'
KEY, cur = {}, None
def keyid(s):
    m = re.match(r'P1, Passage ([AB])', s)
    return 'P1' + m.group(1) if m else s
for e in key_els:
    if e.name in ('h2',): cur = None; continue
    if e.name == 'h3':
        t = txt(e); m = re.search(r'(?:^|\s)([A-Z]{1,2}\d{1,2})$', t)
        mm = re.match(r'Mock Paper (\d): answer key', t)
        cur = ('MOCK' + mm.group(1)) if mm else (m.group(1) if m and not re.search(r'\d-[A-Z]', t) else None)
        if cur: KEY[cur] = []
        continue
    # paragraphs that start new IDs with <strong>ID...</strong>
    strongs = [s for s in e.find_all('strong', recursive=False) if re.match(ID + r'\b', txt(s))] if e.name == 'p' else []
    if strongs and not (cur or '').startswith('MOCK'):
        parts, buf, bid = [], [], None
        for c in e.contents:
            if isinstance(c, Tag) and c in strongs:
                if bid: parts.append((bid, buf))
                bid, buf = keyid(re.match(ID, txt(c)).group(1)), []
            else: buf.append(c)
        parts.append((bid, buf))
        pre = [c for c in e.contents[:e.contents.index(strongs[0])]]
        for bid, cs in parts:
            h = ''.join(str(c) for c in cs).strip().lstrip(':.').strip()
            KEY[bid] = [('p', h)] if h else []
            cur = bid
        continue
    if cur: KEY[cur].append((e.name, str(e) if e.name != 'p' else inner(e)))

def key_html(k):
    return ''.join(f'<p>{h}</p>' if n == 'p' else h for n, h in KEY.get(k, []))

def split_items(k, n):
    """Per-item answer HTML for key k with n items, or None."""
    blocks = KEY.get(k, [])
    ols = [BeautifulSoup(h, 'html.parser').find(['ol']) for nme, h in blocks if nme == 'ol']
    if len(ols) == 1 and len(ols[0].find_all('li', recursive=False)) == n:
        return [inner(li) for li in ols[0].find_all('li', recursive=False)]
    if len(ols) == 1 and len(ols[0].find_all('li', recursive=False)) == 1 and n > 1:
        text = '1. ' + inner(ols[0].find('li'))
    else:
        ps = [h for nme, h in blocks if nme == 'p']
        if not ps: return None
        text = ps[0]
    res, pos = [], 0
    starts = []
    for i in range(1, n + 1):
        m = re.compile(r'(?:^|(?<=[;,.!?])\s+|(?<=\.)\s*)' + str(i) + r'(?:\.\s+|\s+)').search(text, pos)
        if not m: return None
        starts.append((m.start(), m.end())); pos = m.end()
    for j, (s, e) in enumerate(starts):
        end = starts[j + 1][0] if j + 1 < n else len(text)
        res.append(text[e:end].strip().rstrip(';,').strip())
    res[-1] = re.sub(r'\.$', '', res[-1]) if not re.search(r'\w\.\s*$', res[-1]) or len(res[-1].split()) < 4 else res[-1]
    return res

# ---------------- chapters and exercises ----------------
CH, EX = [], {}
part = ''
chap = None
def new_chap(title, part):
    m = re.match(r'(\d+[A-Z]?)\.\s*(.*)', title)
    num, name = (m.group(1), m.group(2)) if m else ('', title)
    return {'num': num, 'title': name, 'part': part, 'els': []}
for e in notes_els:
    if e.name == 'h1':
        t = txt(e)
        part = 'Essay' if t.startswith('PART A') else 'Precis & Composition' if t.startswith('PART B') else 'Exam practice' if t.startswith('PART C') else ''
        continue
    if e.name == 'h2':
        chap = new_chap(txt(e), part); CH.append(chap); continue
    if chap is not None: chap['els'].append(e)

CH[0].update(title='Start here: the two papers and a 10-week plan', num='', part='Start')
CH = [c for c in CH if c['num'] != '18E']   # the website's progress page replaces the printed logs

FILL_WORDS = ('Fill', 'Complete', 'Add question', 'Give one word', 'Name the', 'Identify', 'Gerund', 'Choose', 'Replace the words in bold')
PRACTICE = {'E5', 'E6', 'E15', 'PV2', 'ID1', 'PW2', 'PW4'}

def opts_of(item_text):
    m = re.search(r'\(a\)\s*(.+?)\s*\(b\)\s*(.+?)\s*\(c\)\s*(.+?)(?:\s*\(d\)\s*(.+?))?\s*$', item_text)
    if m: return 'letter', [x for x in m.groups() if x]
    g = re.findall(r'\(([^()]*?\s/\s[^()]*?)\)', item_text)
    if g: return 'pick', [[x.strip() for x in grp.split(' / ')] for grp in g]
    return None, None

def plain(h): return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', h))).strip()
def variants(t):
    # optional words in brackets inside a sentence, e.g. "built (by them)." -> with and without
    m = re.search(r'\s?\(([^()]{1,25})\)', t)
    if not m: return [t]
    return variants(t[:m.start()] + t[m.end():]) + variants(t[:m.start()] + ' ' + m.group(1) + t[m.end():])
def accept(a, mode, eid):
    t = plain(a)
    if not t: return []
    alts = re.findall(r'\(also ([^)]+)\)', t)
    t = re.sub(r'\(also [^)]+\)', '', t)
    if eid == 'A1':
        t = re.sub(r'\([^)]*\)', '', t)
        return [' '.join(w for w in re.findall(r"[A-Za-z]+", t.lower()) if w in ('a', 'an', 'the', 'x'))]
    if mode in ('fill', 'pick', 'letter'):
        t = re.sub(r'\([^)]*\)', '', t)
        out = [x.strip().rstrip('.').strip() for x in re.split(r'\s+/\s+', t)] + alts
        return [x for x in out if x]
    t = re.sub(r'([.!?"])\s*\([^)]*\)\s*$', r'\1', t)           # trailing explanatory note
    parts = re.split(r'\s+/\s+', t)
    if len(parts) > 1 and all(re.match(r'[A-Z"]', x) and re.search(r'[.!?"]$', x) for x in parts): pass
    else: parts = [t] if len(parts) == 1 else []                     # partial alternatives: let the student mark it
    return [v for x in parts for v in variants(x)]

def make_ex(eid, title, chunk, slug):
    ins, items, passage, extra = [], [], [], []
    for e in chunk:
        if e.name in ('ol', 'ul') and not items and e.name == 'ol' or (e.name == 'ul' and eid == 'E10'):
            items = [inner(li) for li in e.find_all('li', recursive=False)]
        elif e.name == 'blockquote': passage.append(str(e))
        elif e.name == 'table': passage.append(str(e))
        elif items: extra.append(str(e))
        else: ins.append(str(e))
    x = {'id': eid, 'title': title, 'area': area(eid), 'chapter': slug, 'ins': ''.join(ins), 'passage': ''.join(passage), 'items': items}
    n = len(items)
    if eid in PRACTICE:
        x['kind'] = 'practice'; x['model'] = key_html(eid)
    elif re.match(r'P\d', eid) and eid != 'P2':
        x['kind'] = 'precis'
        m = re.search(r'aim for about (\d+)', title) or re.search(r'target about (\d+)', key_html(eid))
        x['target'] = int(m.group(1)) if m else 75
        x['model'] = key_html(eid)
    elif eid == 'P2':
        t = txt(BeautifulSoup(x['ins'], 'html.parser'))
        m = re.search(r'\(a\)\s*(.+?)\s*\(b\)\s*(.+?)\s*\(c\)\s*(.+?)\s*\(d\)\s*(.+?)$', t)
        x.update(kind='items', mode='letter', items=[t[:m.start()].strip()], ins='', iopts=[list(m.groups())],
                 answers=[re.search(r'\(([a-d])\)', key_html('P2')).group(1)], model=key_html('P2'))
    elif re.match(r'C\d', eid):
        x.update(kind='comp', answers=split_items(eid, n), qmax=4)
    elif eid == 'E2':
        k = txt(BeautifulSoup(key_html('E2'), 'html.parser'))
        x.update(kind='items', mode='fill', answers=re.findall(r'\b\d ([WS])\b', k)[:n], model=key_html('E2'), hint='Type W or S'); x['accept'] = [[a] for a in x['answers']]
    elif eid == 'E10':
        k = txt(BeautifulSoup(key_html('E10'), 'html.parser'))
        x.update(kind='order', answers=re.findall(r'\(([a-d])\)', k), labels=['Point', 'Evidence', 'Explanation', 'Link'], model=key_html('E10'))
    elif eid in ('E12', 'E13', 'T5', 'PU3'):
        x.update(kind='written', max={'E12': 5, 'E13': 6, 'T5': 9, 'PU3': 10}[eid], model=key_html(eid))
    elif re.match(r'V\d', eid) and not items:
        words = [w.strip() for w in txt(BeautifulSoup(x['ins'], 'html.parser')).split(',')]
        k = txt(BeautifulSoup(key_html(eid), 'html.parser'))
        pairs = [re.split(r'\s+(?:=|x)\s+', p.strip().rstrip('.')) for p in k.split(';') if p.strip()]
        x.update(kind='group', words=words, pairs=pairs, ins='', sim='OPPOSITE' not in title.upper())
    else:
        ans = split_items(eid, n) if n else None
        if eid == 'A3':
            ans = split_items(eid, 10); x['items'] = [f'Blank ({i})' for i in range(1, 11)]; n = 10
        if ans is None and eid in ('E3', 'E11'):
            got = split_items(eid, 2) if eid == 'E11' else split_items(eid, n)
            ans = (got or []) + [''] * (n - len(got or []))
        if ans is None: raise SystemExit(f'No per-item answers for {eid} ({n} items): {key_html(eid)[:300]}')
        mode = 'fill' if title.startswith(FILL_WORDS) or eid in ('A3', 'PV1', 'ID2', 'E7', 'E9', 'E1', 'MG2', 'T3') else 'write'
        x.update(kind='items', mode=mode, answers=ans)
        if eid in ('E1', 'E3', 'E8', 'E11', 'E14', 'E4'): x['selfmark'] = True
        io = [opts_of(txt(BeautifulSoup(i, 'html.parser'))) for i in x['items']]
        if mode == 'fill' and all(k for k, _ in io) and len({k for k, _ in io}) == 1:
            x['mode'] = io[0][0]; x['iopts'] = [o for _, o in io]
        if re.match(r'(PU|SC)\d', eid): x['strict'] = True
        x['accept'] = [accept(a, x['mode'], eid) for a in ans]
    x['max'] = x.get('max') or (len(x.get('pairs', [])) if x['kind'] == 'group' else 20 if x['kind'] in ('precis', 'comp') else 4 if x['kind'] == 'order' else len(x['items']) if x['kind'] == 'items' else 0)
    if x['kind'] == 'comp': x['max'] = 4 * n
    if extra: x['after'] = ''.join(extra)
    for f in ('ins', 'after'):
        if x.get(f): x[f] = x[f].replace('Tick each one in the tracker.', 'Mark the exercise as done when you have finished all of them.')
    return x

SLUG = {'1': 'essay-paper', '2': 'choosing-the-topic', '2A': 'reading-research-notes', '3': 'outline', '4': 'writing-the-essay',
        '4A': 'paragraphs-hooks-sentences', '5': 'style-and-exam-technique', '5A': 'model-essay', '5B': 'essay-rubric', '6': 'essay-exercises',
        '7': 'precis-writing', '7A': 'precis-practice', '8': 'reading-comprehension', '8A': 'comprehension-practice', '9': 'tenses', '10': 'articles',
        '11': 'prepositions', '12': 'conjunctions', '13': 'punctuation', '13A': 'active-passive-voice', '13B': 'direct-indirect-narration',
        '13C': 'modals-gerunds-clauses-tags', '14': 'phrasal-verbs', '15': 'vocabulary-grouping', '15A': 'idioms-one-word-substitutes',
        '16': 'sentence-correction', '17': 'pairs-of-words', '18': 'translation', '18A': 'attempting-the-paper', '18B': 'mock-paper-1',
        '18C': 'mock-paper-2', '18D': 'mock-essays'}
chapters = []
for c in CH:
    slug = 'start-here' if c['part'] == 'Start' else SLUG[c['num']]
    out_html, exids, i, els_ = [], [], 0, c['els']
    while i < len(els_):
        e = els_[i]
        m = re.match(r'Exercise ([A-Z]{1,2}\d{1,2})\b:?\s*(.*)', txt(e)) if e.name == 'h3' else None
        if m:
            j = i + 1
            while j < len(els_) and els_[j].name not in ('h2', 'h3'): j += 1
            eid, title, chunk = m.group(1), m.group(2) or 'Answer the questions', els_[i + 1:j]
            if eid == 'P1':
                bqs = [k for k, x in enumerate(chunk) if x.name == 'blockquote']
                for lab, (a, b) in zip('AB', [(0, bqs[0] + 1), (bqs[0] + 1, len(chunk))]):
                    ex = make_ex('P1' + lab, f'Passage {lab}: write a precis and title', chunk[a:b], slug)
                    m2 = re.search(r'target about (\d+)', key_html('P1' + lab)); ex['target'] = int(m2.group(1)) if m2 else ex['target']
                    EX[ex['id']] = ex; exids.append(ex['id']); out_html.append(f'<!--EX:{ex["id"]}-->')
            else:
                ex = make_ex(eid, title, chunk, slug); EX[eid] = ex; exids.append(eid); out_html.append(f'<!--EX:{eid}-->')
            i = j; continue
        out_html.append(str(e)); i += 1
    h = '\n'.join(out_html)
    h = h.replace('answers are in the Answer Key at the end', 'answers appear when you check your work on this website')
    for old, new in [
        ('Record the total and each criterion in the tracker (Section 18E) so you can see which skill is holding you back.', 'Log each marked essay on the mock essays page; your progress report then shows which skill is holding you back.'),
        ('answers or model answers for Exercises E1, E2, E3 and E4 are in the Answer Key.', 'check each exercise on this page when you finish it.'),
        ('Model precis and titles are in Section 19A.', 'The model precis and title appear when you finish each passage.'),
        ('After each precis, record in the Precis Log (Section 18E):', 'When you save a precis, the website records'),
        ('Answers are in Section 19A.', 'Model answers appear when you finish each passage.'),
        ('then mark yourself with the key in Section 19A', 'then mark yourself with the answer key at the end of this page'),
        ('log scores in the tracker (Section 18E)', 'save the marks on the mock essays page'),
        ('(log them in the Error Log, Section 18E)', '(add them to your mistake list)'),
        ('Revise your Error Log (Section 18E), not new topics', 'Revise your mistake list on the My progress page, not new topics'),
        ('Record total score, time taken and word count in the Essay Log (Section 18E).', 'Save the marks with the form below; they go into your progress report.'),
        ('Tick each one in the tracker.', 'Mark the exercise as done when you have finished all of them.')]:
        h = h.replace(old, new)
    h = re.sub(r'<tr>\s*<td>Answers</td>.*?</tr>', '', h, flags=re.S)
    h = re.sub(r'\s*(?:and )?log (?:your|the) score in Section 18E', '', h)
    kind = 'mock' if c['num'] in ('18B', '18C') else 'essays' if c['num'] == '18D' else 'notes'
    ch = {'slug': slug, 'num': c['num'], 'title': c['title'], 'part': c['part'], 'kind': kind, 'html': h, 'exercises': exids}
    if kind == 'mock':
        ch['mock'] = 'MOCK' + ('1' if c['num'] == '18B' else '2')
        ch['answer'] = key_html(ch['mock'])
        ch['qs'] = [(f'Q{q}', lab, mx) for q, lab, mx in [(1, 'Precis', 20), (2, 'Comprehension', 20), (3, 'Grammar and vocabulary', 20), (4, 'Sentence correction', 10), (5, 'Grouping of words', 10), (6, 'Pairs of words', 10), (7, 'Translation', 10)]]
    if kind == 'essays':
        sets = []
        for k, e in enumerate(c['els']):
            if e.name == 'h3' and txt(e).startswith('Mock Essay Set'):
                ol = next(x for x in c['els'][k + 1:] if x.name == 'ol')
                sets.append({'name': txt(e), 'topics': [txt(li) for li in ol.find_all('li', recursive=False)]})
        ch['sets'] = sets
    chapters.append(ch)

RUBRIC = [('Outline', 10), ('Introduction and thesis', 10), ('Relevance to the question', 15), ('Argument and analysis', 20),
          ('Evidence', 15), ('Organisation and coherence', 10), ('Language accuracy', 15), ('Conclusion', 5)]
RUBRIC_HELP = {'Outline': 'outline', 'Introduction and thesis': 'writing-the-essay', 'Relevance to the question': 'choosing-the-topic',
               'Argument and analysis': 'paragraphs-hooks-sentences', 'Evidence': 'writing-the-essay',
               'Organisation and coherence': 'style-and-exam-technique', 'Language accuracy': 'sentence-correction', 'Conclusion': 'writing-the-essay'}
slugs = {c['slug'] for c in chapters}
for k, v in RUBRIC_HELP.items(): assert v in slugs, (k, v, sorted(slugs))
json.dump({'chapters': chapters, 'exercises': EX, 'rubric': RUBRIC, 'rubric_help': RUBRIC_HELP}, open(out, 'w'), ensure_ascii=False, indent=0)
print(len(chapters), 'chapters,', len(EX), 'exercises')
for c in chapters: print(f"{c['num']:>4} {c['slug']:<52} {c['kind']:<6} {' '.join(c['exercises'])}")
