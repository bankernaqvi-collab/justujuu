"""Add the Nov-29 material to the MCQ bank and notes.

Usage: python3 parse_new.py <inputs dir> <mcqs2.json> <notes.json> <out mcqs3.json> <out notes3.json> <image dir>
Inputs: Constitutional-Law-Summaries-and-MCQs.docx, International_Organizations_1600_MCQs.docx,
        Mathematics_3200_MCQs.docx, Pakistan_Studies_400_MCQs_Four_Leaders.docx
"""
import json, os, re, sys, html
from docx import Document

INP, BANK, NOTES, OUT_BANK, OUT_NOTES, IMGDIR = sys.argv[1:7]
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
L = 'ABCD'
e = lambda s: html.escape(s, quote=False)
problems = []

def body_items(doc):
    """Yield ('p', style, text, element) or ('t', table) in document order."""
    tables = {t._tbl: t for t in doc.tables}
    paras = {p._p: p for p in doc.paragraphs}
    for el in doc.element.body.iterchildren():
        if el in paras:
            p = paras[el]; yield ('p', p.style.name, p.text, p)
        elif el in tables:
            yield ('t', tables[el])

def check(q, where):
    ok = len(q['o']) == 4 and q['a'] is not None and q['q']
    if not ok: problems.append((where, q))
    return ok

# ---------------- Constitutional Law: notes + MCQs ----------------
def conlaw(path):
    doc = Document(path)
    ps = [(p.style.name, p.text.strip()) for p in doc.paragraphs]
    chapters = []; cur = None; mode = None; q = None
    for s, t in ps:
        if s == 'Heading 1':
            if t.startswith('Chapter'):
                cur = {'roman': t.split()[1], 'title': '', 'html': '', 'qs': []}; chapters.append(cur); mode = 'title'
            else:
                cur = None; mode = 'key' if t == 'Answer key' else None
                if mode == 'key': key_ch = None
            continue
        if mode == 'key':
            if s == 'Heading 2': key_ch = next(c for c in chapters if c['roman'] == t.split()[1]); continue
            m = re.match(r'^(\d+)\.\s+([A-D])\s+—\s+(.*)$', t)
            if m and key_ch is not None:
                qq = next(x for x in key_ch['qs'] if x['n'] == int(m.group(1)))
                qq['a'] = L.index(m.group(2))
                if qq['o'][qq['a']].strip() != m.group(3).strip(): problems.append(('conlaw key mismatch', qq['n'], m.group(3)))
            continue
        if cur is None: continue
        if s == 'Heading 2':
            if mode == 'title': cur['title'] = t; mode = 'notes'; continue
            if t == 'Chapter summary': cur['html'] += '<h2>Chapter summary</h2>'; continue
            if t == 'Main topics and examples': cur['html'] += '<h2>Main topics and examples</h2>'; continue
            if t == 'Multiple choice questions': mode = 'mcq'; continue
        if s == 'Heading 3' and mode == 'notes':
            t2 = re.sub(r'^(\d+) (\d+) ', r'\1.\2 ', t); cur['html'] += f'<h3>{e(t2)}</h3>'; continue
        if mode == 'notes' and t:
            m = re.match(r'^Example\s+(.*)$', t, re.S)
            cur['html'] += f'<p class="ex"><strong>Example:</strong> {e(m.group(1))}</p>' if m else f'<p>{e(t)}</p>'
        elif mode == 'mcq' and t:
            m = re.match(r'^(\d+)\.\s+(.*)$', t, re.S)
            if m: q = {'n': int(m.group(1)), 'q': m.group(2).strip(), 'o': [], 'a': None}; cur['qs'].append(q); continue
            m = re.match(r'^([A-D])\.\s+(.*)$', t, re.S)
            if m and q: q['o'].append(m.group(2).strip())
    for c in chapters:
        c['qs'] = [x for x in c['qs'] if check(x, 'conlaw ' + c['roman'])]
    return chapters

# ---------------- International Organizations ----------------
def intorg(path):
    doc = Document(path); topics = []; cur = None
    for it in body_items(doc):
        if it[0] == 't':
            keys = {}
            for row in it[1].rows:
                for c in row.cells:
                    m = re.match(r'^(\d+)\.\s*([A-D])$', c.text.strip())
                    if m: keys[int(m.group(1))] = L.index(m.group(2))
            for x in cur['qs']: x['a'] = keys.get(x['n'])
            continue
        _, s, t, p = it
        if s == 'Title':
            name = re.sub(r'^\d+\.\s*', '', t.strip()); cur = {'name': name, 'qs': []}; topics.append(cur); continue
        m = re.match(r'^(\d+)\.\s+(.*?)\nA\.\s+(.*?)(?:\s{3,}|\n)B\.\s+(.*?)(?:\s{3,}|\n)C\.\s+(.*?)(?:\s{3,}|\n)D\.\s+(.*)$', t.strip(), re.S)
        if m and cur is not None:
            cur['qs'].append({'n': int(m.group(1)), 'q': m.group(2).strip(), 'o': [m.group(i).strip() for i in range(3, 7)], 'a': None})
    for c in topics:
        c['qs'] = [x for x in c['qs'] if check(x, 'intorg ' + c['name'])]
    return topics

# ---------------- Mathematics (with diagrams) ----------------
def maths(path):
    doc = Document(path); topics = []; cur = None; keymode = False; shared = None
    os.makedirs(IMGDIR, exist_ok=True)
    def save(p, fn):
        blips = p._p.findall('.//' + A + 'blip')
        if not blips: return None
        open(os.path.join(IMGDIR, fn), 'wb').write(doc.part.related_parts[blips[0].get(R + 'embed')].blob); return fn
    for p in doc.paragraphs:
        s, t = p.style.name, p.text.strip()
        if s.startswith('Heading'): shared = None
        if s == 'Heading 2' and cur is not None: chart_title = t
        if not t and cur is not None and not keymode:  # a chart shared by the questions that follow
            shared = save(p, f'{len(topics)}-chart-{len(cur["qs"]) + 1}.png') or shared
            continue
        if s == 'Heading 1':
            m = re.match(r'^(\d+)\.\s+(.*)$', t)
            if m: cur = {'name': m.group(2).strip(), 'qs': []}; topics.append(cur); keymode = False
            elif 'Answer key' in t: keymode = True
            continue
        if cur is None or not t: continue
        if keymode:
            for part in t.split('\t'):
                m = re.match(r'^(\d+)\.\s+([A-D])\s+—\s+(.*)$', part.strip())
                if m:
                    x = next((x for x in cur['qs'] if x['n'] == int(m.group(1))), None)
                    if x: x['a'] = L.index(m.group(2)); x['_k'] = m.group(3).strip()
            continue
        m = re.match(r'^(\d+)\.\s+(.*?)\n\s*\tA\.\s*(.*?)\tB\.\s*(.*?)\tC\.\s*(.*?)\tD\.\s*(.*)$', t, re.S)
        if not m: continue
        q = {'n': int(m.group(1)), 'q': m.group(2).strip(), 'o': [m.group(i).strip() for i in range(3, 7)], 'a': None}
        own = save(p, f'{len(topics)}-{q["n"]}.png')
        if own or shared: q['img'] = own or shared
        cur['qs'].append(q)
    for c in topics:
        for x in c['qs']:
            k = x.pop('_k', None)
            if k is not None and x['o'][x['a']].replace(' ', '') != k.replace(' ', ''): problems.append(('maths key mismatch', c['name'], x['n'], x['o'], k))
        c['qs'] = [x for x in c['qs'] if check(x, 'maths ' + c['name'])]
    return topics

# ---------------- Pakistan Studies: four leaders ----------------
def leaders(path):
    doc = Document(path); topics = []; cur = None; q = None; key = False
    for it in body_items(doc):
        if it[0] == 't':
            tb = it[1]; cells = [c.text.strip() for r in tb.rows for c in r.cells]
            if key:
                for c in cells:
                    m = re.match(r'^(\d+)\.\s*([A-D])$', c)
                    if m:
                        x = next((x for x in cur['qs'] if x['n'] == int(m.group(1))), None)
                        if x: x['a'] = L.index(m.group(2))
            elif q is not None:
                opts = {}
                for c in cells:
                    m = re.match(r'^([A-D])\.\s+(.*)$', c, re.S)
                    if m: opts[m.group(1)] = m.group(2).strip()
                q['o'] = [opts.get(k, '') for k in L]
            continue
        _, s, t, p = it; t = t.strip()
        if s == 'Heading 1':
            m = re.match(r'^(\d+)\.\s+(.*)$', t)
            if m: cur = {'name': m.group(2), 'qs': []}; topics.append(cur); key = False
            elif t.startswith('Answer Key'): key = True
            else: key = False; cur = None if 'Reference' in t else cur
            continue
        m = re.match(r'^(\d+)\.\s+(.*)$', t, re.S)
        if m and cur is not None and not key and s == 'Normal':
            q = {'n': int(m.group(1)), 'q': m.group(2).strip(), 'o': [], 'a': None}; cur['qs'].append(q)
    for c in topics:
        c['qs'] = [x for x in c['qs'] if check(x, 'leaders ' + c['name'])]
    return topics

f = lambda name: os.path.join(INP, name)
CL = conlaw(f('Constitutional-Law-Summaries-and-MCQs.docx'))
IO = intorg(f('International_Organizations_1600_MCQs.docx'))
MA = maths(f('Mathematics_3200_MCQs.docx'))
LE = leaders(f('Pakistan_Studies_400_MCQs_Four_Leaders.docx'))

bank = json.load(open(BANK, encoding='utf-8')); notes = json.load(open(NOTES, encoding='utf-8'))
S = {s['name']: s for s in bank}
strip = lambda qs: [{k: v for k, v in x.items() if k != 'n'} for x in qs]
for t in MA: S['Basic Mathematics']['topics'].append({'name': t['name'], 'qs': strip(t['qs']), 'xl': True})
for t in LE: S['Pakistan Studies']['topics'].append({'name': t['name'], 'qs': strip(t['qs']), 'xl': True})
io = {'name': 'International Organizations', 'topics': [{'name': t['name'], 'qs': strip(t['qs']), 'xl': True} for t in IO]}
bank.insert([s['name'] for s in bank].index('Current Affairs') + 1, io)
cl = {'name': 'Constitutional Law', 'law': True, 'topics': []}
for c in CL:
    cl['topics'].append({'name': c['title'], 'qs': strip(c['qs']), 'chapter': c['roman']})
    notes[f'Constitutional Law|{c["title"]}'] = {'title': c['title'], 'html': c['html']}
bank.append(cl)
json.dump(bank, open(OUT_BANK, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump(notes, open(OUT_NOTES, 'w', encoding='utf-8'), ensure_ascii=False)
for name, ts in [('Constitutional Law', [{'name': c['title'], 'qs': c['qs']} for c in CL]), ('International Organizations', IO), ('Mathematics', MA), ('Four leaders', LE)]:
    print(name, len(ts), 'topics', sum(len(t['qs']) for t in ts), 'MCQs', [len(t['qs']) for t in ts], file=sys.stderr)
print('images', len(os.listdir(IMGDIR)), 'problems', len(problems), file=sys.stderr)
for p in problems[:12]: print('  ', p, file=sys.stderr)
print('total MCQs now', sum(len(t['qs']) for s in bank for t in s['topics']), file=sys.stderr)
