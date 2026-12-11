#!/usr/bin/env python3
"""Urdu (compulsory) for PMS: PPSC CCE Paper V (100 marks, 3 hours, written) from the owner's two Word files (11 Dec 2026), both in Urdu:
inputs/pmsurdu/mcqs.docx (nine topics "موضوع ۱۔ …", options (الف)–(د), an answer grid and "وجہ / مزید" explanations per topic)
and inputs/pmsurdu/notes.docx (four chapters: the paper's outline, essay, precis and grammar, translation). The notes are cut at
the sections that match the nine MCQ topics (SPLIT) through parse_polsci's PREP_HTML hook, so each topic gets its own notes page;
the paper outline and the final whole-paper checklist become the guide on the hub page.
Every answer is checked three ways: the answer grid, the letter in the explanation's heading, and the option text it repeats.
Writes source/data/pmsurdu.json. Run: python3 -I source/scripts/parse_pmsurdu.py
"""
import os, re, sys, json
from bs4 import BeautifulSoup
import subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'pmsurdu')
OUT = os.path.join(HERE, '..', 'data', 'pmsurdu.json')
SUBJECT = 'Urdu for PMS'
# (site name in English, for page addresses; Urdu title shown on the pages)
TOPICS = [('Urdu Essay', 'اردو مضمون'),
          ('Precis and Comprehension', 'تلخیص نویسی اور فہمِ عبارت'),
          ('Tenses and Verbs', 'زمانے اور افعال'),
          ('Particles and Punctuation', 'حروف اور علاماتِ ترقیم'),
          ('Nouns, Gender, Number and Spelling', 'اسم، تذکیر و تانیث، واحد جمع اور املا'),
          ('Sentence Correction', 'جملوں کی اصلاح'),
          ('Antonyms, Synonyms and Grouping of Words', 'متضاد و مترادف الفاظ اور الفاظ کی درجہ بندی'),
          ('Idioms and Proverbs', 'روزمرہ، محاورات اور ضرب الامثال'),
          ('Translation from English into Urdu', 'ترجمہ')]
# where each topic's notes begin (start of an h1 or h2 heading, spaces ignored); the guide begins at the first chapter
SPLIT = [(0, '۱۔ اردو مضمون'), (1, 'تلخیص نویسی: تعریف اور اصول'), (2, 'زمانے: شناخت'), (3, 'حروف: جار'),
         (4, 'قواعدِ زبان کے دیگر پہلو'), (5, 'جملوں کی اصلاح: اصول'), (6, 'الفاظ کی درجہ بندی'),
         (7, 'روزمرہ، محاورہ اور ضرب المثل'), (8, '۳۔ ترجمہ')]
GUIDE_END = 'آخری دہرائی'   # the whole-paper checklist at the very end goes to the guide
QFIX = {}       # question text -> fields to change
# questions about the PPSC paper or its syllabus: other exams do not borrow them (build.py skips 'local' when borrowing)
LOCAL = re.compile(r'نصاب|پرچ[ےہ]|پی پی ایس سی|امتحان|امیدوار')
NOTE_FIX = {}   # exact substring in notes HTML -> replacement
P.NOTE_FIX = NOTE_FIX
UD = str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')
LET = {'الف': 0, 'ب': 1, 'ج': 2, 'د': 3}
sp = lambda x: re.sub(r'\s+', ' ', x).strip()

def mcqs():
    h = subprocess.run(['pandoc', os.path.join(P.INP, 'mcqs.docx'), '-t', 'html5', '--wrap=none'], capture_output=True, text=True, check=True).stdout
    soup = BeautifulSoup(h, 'html.parser')
    topics, cur, mode, pending = [], None, None, None
    for el in soup.find_all(['h1', 'h2', 'p', 'table', 'blockquote']):
        if el.find_parent(['table', 'blockquote']) and el.name != 'table': continue
        t = sp(el.get_text(' '))
        if el.name in ('h1', 'h2'):
            m = re.match(r'(جوابات اور وضاحت: )?موضوع ([۰-۹]+)۔', t)
            if m:
                n = int(m.group(2).translate(UD)) - 1
                if m.group(1): mode = 'ans'; cur = topics[n]
                else: topics.append({'qs': [], 'key': {}, 'exp': {}}); cur = topics[-1]; mode = 'q'
                assert len(topics) - 1 >= n
            continue
        if cur is None: continue
        if mode == 'q':
            if el.name == 'p':
                m = re.match(r'([۰-۹]+)۔ (.+)', t)
                if m: pending = {'n': int(m.group(1).translate(UD)), 'q': m.group(2), 'o': None}; cur['qs'].append(pending)
            elif el.name == 'table' and pending and pending['o'] is None:
                opts = {}
                for c in el.find_all(['td', 'th']):
                    m = re.match(r'\((الف|ب|ج|د)\)\s*(.+)', sp(c.get_text(' ')))
                    if m: opts[LET[m.group(1)]] = m.group(2)
                assert sorted(opts) == [0, 1, 2, 3], (pending['n'], opts)
                pending['o'] = [opts[i] for i in range(4)]
        else:
            if el.name == 'table':
                for c in el.find_all(['td', 'th']):
                    m = re.match(r'([۰-۹]+)۔ (الف|ب|ج|د)$', sp(c.get_text(' ')))
                    if m: cur['key'][int(m.group(1).translate(UD))] = LET[m.group(2)]
            elif el.name == 'p':
                m = re.match(r'([۰-۹]+)۔ \((الف|ب|ج|د)\) (.+)', t)
                if m: pending = int(m.group(1).translate(UD)); cur['exp'][pending] = {'a': LET[m.group(2)], 'txt': m.group(3), 'why': '', 'more': ''}
            elif el.name == 'blockquote' and pending in cur['exp']:
                for p in el.find_all('p'):
                    x = sp(p.get_text(' '))
                    if x.startswith('وجہ:'): cur['exp'][pending]['why'] = x[4:].strip()
                    elif x.startswith('مزید:'): cur['exp'][pending]['more'] = x[5:].strip()
    out, bad = [], 0
    for ti, tp in enumerate(topics):
        items = []
        for q in tp['qs']:
            k, x = tp['key'].get(q['n']), tp['exp'].get(q['n'])
            if k is None or x is None or k != x['a'] or sp(q['o'][k]) != sp(x['txt']) or len(set(q['o'])) < 4:
                bad += 1; print('CHECK FAILED, left out:', ti + 1, q['n'], q['q'][:60]); continue
            q.update(QFIX.get(q['q'], {}))
            ex = ' '.join(s for s in (x['why'], x['more']) if s)
            it = {'q': q['q'], 'o': q['o'], 'a': k, 'ex': ex}
            if LOCAL.search(q['q']): it['local'] = True
            items.append(it)
        out.append(items)
    return out, bad

def prep_html(h):
    """Turn the matching h1/h2 headings into chapter breaks (h1) for the nine topics; move the final checklist to the guide."""
    soup = BeautifulSoup(h, 'html.parser')
    heads = [x for x in soup.find_all(['h1', 'h2'])]
    norm = lambda x: sp(x.get_text(' '))
    # the checklist section: from its h2 to the end, moved after the guide chapter's content
    chk = next((x for x in heads if norm(x).startswith(GUIDE_END)), None)
    moved = []
    if chk:
        el = chk
        while el is not None:
            nxt = el.next_sibling; moved.append(el.extract()); el = nxt
    found = set()
    for x in heads:
        t = norm(x)
        hit = next((n for n, start in SPLIT if t.startswith(start)), None)
        if x.name == 'h1':
            if hit is None and x is heads[0]:
                x.string = 'GUIDE ' + t       # the paper's outline: the guide
            elif hit is None:
                x.decompose()                 # a part heading (e.g. "۲۔ اردو تلخیص اور قواعد"): its sections start the next topics
            else:
                x.string = f'TOPIC{hit}'; found.add(hit)
        elif hit is not None:
            new = soup.new_tag('h1'); new.string = f'TOPIC{hit}'; x.insert_before(new); found.add(hit)
    for n, start in SPLIT:
        if n not in found: raise SystemExit('notes: no heading starts with ' + start)
    if moved:
        g = soup.find('h1', string=re.compile('^GUIDE'))
        nxt = g.find_next('h1', string=re.compile('^TOPIC'))
        for el in moved: nxt.insert_before(el)
    return str(soup)

def main():
    byt, bad = mcqs()
    assert len(byt) == len(TOPICS), len(byt)
    P.PREP_HTML = prep_html
    P.GUIDE = ('GUIDE',)
    P.topic_of = lambda h1: int(h1[5:]) if h1.startswith('TOPIC') else None
    guide, nt = P.notes()
    loc = lambda s: s.replace('<b>In this chapter</b>', '<b>اس باب میں</b>').replace('>Sources and notes</h2>', '>حوالہ جات</h2>')
    topics = [{'name': n, 'ur': u, 'notes': loc(nt.get(i, '')), 'qs': byt[i]} for i, (n, u) in enumerate(TOPICS)]
    json.dump({'subject': SUBJECT, 'guide': loc(guide or ''), 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('pmsurdu:', sum(len(t['qs']) for t in topics), 'questions;', bad, 'failed checks;', ' '.join(f"{i+1}:{len(t['qs'])}/{len(t['notes'])//1000}k" for i, t in enumerate(topics)), '; guide', len(guide or '') // 1000, 'k')

if __name__ == '__main__':
    main()
