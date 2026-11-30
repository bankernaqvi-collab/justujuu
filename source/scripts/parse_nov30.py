"""Add the Nov-30 material.

Usage: python3 parse_nov30.py <inputs dir> <mcqs3.json> <notes3.json> <out mcqs4.json> <out notes4.json> <out books.json> <assets dir>
- Pakistan_Economy_Study_Notes_and_1000_MCQs.docx -> new subject "Pakistan Economy and Development" (16 chapters, notes + MCQs)
- Constitutional_Case_Notes_All_18_Chronological.docx -> notes book of 18 leading cases (Law)
- Urdu_Zaban_o_Adab_Expanded.pdf -> notes book of page images (its text layer is garbled) + the PDF itself
"""
import json, os, re, sys, html, subprocess, tempfile, shutil
from docx import Document

INP, BANK, NOTES, OUT_BANK, OUT_NOTES, OUT_BOOKS, ASSETS = sys.argv[1:8]
e = lambda s: html.escape(s, quote=False)
L = 'ABCD'
problems = []

def slugify(s, n=60):
    s = re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
    return s[:n].rsplit('-', 1)[0] if len(s) > n else s

# ---------------- Pakistan Economy and Development ----------------
def economy(path):
    doc = Document(path)
    tables = {t._tbl: t for t in doc.tables}
    paras = {p._p: p for p in doc.paragraphs}
    chapters = []; cur = None; mode = None; q = None; ul = False
    def close_ul():
        nonlocal ul
        if ul: cur['html'] += '</ul>'; ul = False
    for el in doc.element.body.iterchildren():
        if el in tables:
            t = tables[el]
            if mode == 'key' and cur:
                for r in t.rows[1:]:
                    c = [x.text.strip() for x in r.cells]
                    if len(c) >= 3 and c[0].isdigit():
                        x = cur['qmap'].get(int(c[0]))
                        if x:
                            x['a'] = L.index(c[1])
                            if x['o'][x['a']].strip() != c[2].strip(): problems.append(('econ key mismatch', cur['num'], c))
            continue
        if el not in paras: continue
        p = paras[el]; s, t = p.style.name, p.text.strip()
        if s == 'Heading 1':
            m = re.match(r'^Chapter (\d+)\n(.*)$', t)
            if m:
                if cur and cur['num'] == int(m.group(1)): continue  # repeated chapter title
                cur = {'num': int(m.group(1)), 'title': m.group(2).strip(), 'html': '', 'qs': [], 'qmap': {}}; chapters.append(cur); mode = 'notes'; continue
            if re.match(r'^Chapter \d+ MCQs$', t): close_ul(); mode = 'mcq'; continue
            if re.match(r'^Chapter \d+ Answer Key$', t): mode = 'key'; continue
            mode = None; continue
        if cur is None or not t: continue
        if mode == 'notes':
            if s == 'Subtitle': continue
            if s == 'Heading 2':
                close_ul(); h = re.sub(r'^([A-Z]?\d*)\s{2,}', lambda m: (m.group(1) + ' ') if m.group(1) else '', t)
                cur['html'] += f'<h2>{e(h)}</h2>'
            elif s == 'Study Bullet':
                if not ul: cur['html'] += '<ul>'; ul = True
                cur['html'] += f'<li>{e(re.sub(r"^[•·]\s*", "", t))}</li>'
            else:
                close_ul(); cur['html'] += f'<p>{e(t)}</p>'
        elif mode == 'mcq':
            if s == 'Question Stem':
                m = re.match(r'^(\d+)\.\s+(.*)$', t, re.S)
                q = {'n': int(m.group(1)), 'q': m.group(2).strip(), 'o': [], 'a': None}; cur['qs'].append(q); cur['qmap'][q['n']] = q
            elif s == 'Question Option' and q:
                m = re.match(r'^([A-D])\.\s+(.*)$', t, re.S); q['o'].append(m.group(2).strip())
        elif mode == 'key' and s == 'Calculation Working':
            m = re.match(r'^(\d+)\.\s+(.*)$', t, re.S)
            if m and int(m.group(1)) in cur['qmap']: cur['qmap'][int(m.group(1))]['ex'] = m.group(2).strip()
    for c in chapters:
        c['qs'] = [x for x in c['qs'] if len(x['o']) == 4 and x['a'] is not None or problems.append(('econ q', c['num'], x))]
    return chapters

# ---------------- Constitutional case notes ----------------
def cases(path):
    doc = Document(path); out = []; cur = None
    for p in doc.paragraphs:
        s, t = p.style.name, p.text.strip()
        if not t: continue
        kind = s.split(' ', 1)[1] if s.startswith('Case') and ' ' in s else s
        if kind in ('Title', 'CaseTitle'):
            m = re.match(r'^(.*?)\s*\((.*)\)\s*$', t)
            name, cite = (m.group(1).strip(), m.group(2).strip()) if m else (t, '')
            cite = re.sub(r'\s*\|\s*', '; ', cite)
            yr = re.search(r'PLD (\d{4})', cite)
            cur = {'title': name, 'cite': cite, 'year': yr.group(1) if yr else '', 'html': ''}; out.append(cur); continue
        if cur is None: continue
        if kind in ('Heading1', 'CaseHead', 'HeadCase'): cur['html'] += f'<h2>{e(t)}</h2>'
        elif kind == 'Heading2': cur['html'] += f'<h3>{e(t)}</h3>'
        elif kind in ('JudicialExcerpt', 'JudgmentExcerpt', 'CaseQuote') or (t.startswith('“') and t.endswith(('”', '”.'))):
            cur['html'] += f'<blockquote>{e(t)}</blockquote>'
        elif kind == 'Rule':
            a, _, b = t.partition(' — ')
            cur['html'] += f'<p class="rule"><strong>{e(a)}</strong>' + (f' — {e(b)}' if b else '') + '</p>'
        else: cur['html'] += f'<p>{e(t)}</p>'
    for c in out:
        c['slug'] = slugify(c['title'] + ' ' + c['year'])
    return out

# ---------------- Urdu Zaban o Adab (PDF -> page images) ----------------
def urdu(path):
    from pypdf import PdfReader
    from PIL import Image
    r = PdfReader(path); n = len(r.pages)
    tops = [(r.get_destination_page_number(o) + 1, o.title) for o in r.outline if not isinstance(o, list)]
    tops = [x for x in tops if x[1] not in ('فہرست ابواب', 'ضمیمے')]
    imgdir = os.path.join(ASSETS, 'img', 'urdu'); os.makedirs(imgdir, exist_ok=True)
    tmp = tempfile.mkdtemp()
    subprocess.run(['pdftoppm', '-r', '120', '-png', path, os.path.join(tmp, 'p')], check=True)
    for f in sorted(os.listdir(tmp)):
        k = int(re.findall(r'\d+', f)[-1])
        Image.open(os.path.join(tmp, f)).convert('L').save(os.path.join(imgdir, f'p{k:02d}.webp'), 'WEBP', quality=60)
    shutil.rmtree(tmp)
    os.makedirs(os.path.join(ASSETS, 'files'), exist_ok=True)
    shutil.copy(path, os.path.join(ASSETS, 'files', 'urdu-zaban-o-adab.pdf'))
    chs = []
    for i, (start, title) in enumerate(tops):
        end = (tops[i + 1][0] - 1) if i + 1 < len(tops) else n
        if title.startswith('مآخذ'): chs[-1]['pages'] += list(range(start, end + 1)); chs[-1]['extra'] = title; continue
        chs.append({'title': title, 'pages': list(range(start, end + 1))})
    chs[0]['pages'] = [1] + chs[0]['pages']  # the contents page goes with chapter 1
    for i, c in enumerate(chs): c['slug'] = f'part-{i + 1}'
    return chs

f = lambda name: os.path.join(INP, name)
EC = economy(f('Pakistan_Economy_Study_Notes_and_1000_MCQs.docx'))
CA = cases(f('Constitutional_Case_Notes_All_18_Chronological.docx'))
UR = urdu(f('Urdu_Zaban_o_Adab_Expanded.pdf'))

bank = json.load(open(BANK, encoding='utf-8')); notes = json.load(open(NOTES, encoding='utf-8'))
econ = {'name': 'Pakistan Economy and Development', 'compulsory': True,
        'notes_intro': 'Concise study notes for the PMS compulsory paper Pakistan Economy and Development. Read them, then test yourself on this chapter.',
        'topics': []}
for c in EC:
    econ['topics'].append({'name': c['title'], 'chapter': str(c['num']), 'qs': [{k: v for k, v in x.items() if k != 'n'} for x in c['qs']]})
    notes[f'{econ["name"]}|{c["title"]}'] = {'title': c['title'], 'html': c['html']}
bank.insert([s['name'] for s in bank].index('Pakistan Studies') + 1, econ)
# The Constitutional Law chapter "Constitutional Cases" now uses the uploaded case notes (replacing its old summaries).
def opening(h, limit=420):
    m = re.search(r'<p>(.*?)</p>', h, re.S); t = html.unescape(m.group(1)) if m else ''
    if len(t) <= limit: return t
    cut = t[:limit]; k = cut.rfind('. ')
    return (cut[:k + 1] if k > 150 else cut.rsplit(' ', 1)[0] + '…')
idx = ('<p>Notes on the 18 landmark constitutional cases of Pakistan, in chronological order. Each case has its own page '
       'with the background, facts, questions, arguments, the court\'s reasoning and its significance.</p>')
for i, c in enumerate(CA, 1):
    idx += (f'<h3>{i}. {e(c["title"])}</h3><p class="note">{e(c["cite"])}</p><p>{e(opening(c["html"]))}</p>'
            f'<p><a href="../../notes/constitutional-cases/{c["slug"]}.html">Read the full case notes ›</a></p>')
assert 'Constitutional Law|Constitutional Cases' in notes
notes['Constitutional Law|Constitutional Cases'] = {'title': 'Constitutional Cases', 'html': idx}
books = [
    {'slug': 'constitutional-cases', 'title': 'Leading Constitutional Cases', 'short': 'Constitutional cases', 'subject': 'Constitutional Law', 'section': 'law', 'lang': 'en',
     'intro': 'Case notes on the 18 landmark constitutional cases of Pakistan, in chronological order: background, facts, questions, arguments, reasoning and significance.',
     'chapters': [{'slug': c['slug'], 'title': c['title'], 'sub': c['cite'], 'html': c['html']} for c in CA]},
    {'slug': 'urdu-zaban-o-adab', 'title': 'اردو زبان و ادب: فہم اور اظہار', 'short': 'Urdu Zaban o Adab', 'subject': 'Urdu', 'section': 'notes', 'lang': 'ur',
     'intro': 'PMS compulsory Urdu notes: grammar, correct usage, idioms and proverbs, literary history, prose and poetry, letters, essays and précis.',
     'pdf': 'assets/files/urdu-zaban-o-adab.pdf',
     'chapters': [{'slug': c['slug'], 'title': c['title'], 'pages': c['pages']} for c in UR]},
]
json.dump(bank, open(OUT_BANK, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump(notes, open(OUT_NOTES, 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(books, open(OUT_BOOKS, 'w', encoding='utf-8'), ensure_ascii=False)
print('economy', len(EC), 'chapters', sum(len(c['qs']) for c in EC), 'MCQs', [len(c['qs']) for c in EC],
      'explanations', sum(1 for c in EC for x in c['qs'] if x.get('ex')), file=sys.stderr)
print('cases', len(CA), [c['year'] for c in CA], file=sys.stderr)
print('urdu parts', [(c['title'], c['pages'][0], c['pages'][-1]) for c in UR], file=sys.stderr)
print('problems', len(problems), problems[:8], file=sys.stderr)
print('total MCQs', sum(len(t['qs']) for s in bank for t in s['topics']), 'notes', len(notes), file=sys.stderr)
