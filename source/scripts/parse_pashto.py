#!/usr/bin/env python3
"""Pashto for CSS (FPSC optional subject, 100 marks) from the owner's two Word files (15 Dec 2026), both in Pashto:
inputs/pashto/mcqs.docx (the ten FPSC syllabus parts "I. …" to "X. …", options (الف)–(د) in a table, an answer grid per part
and "دلیل / نور" explanations) and inputs/pashto/notes.docx (the same ten parts as chapters). The MCQ file's opening chapter
("د دې پوښتنو په اړه") is not used; the hub guide is written in build.py. Same layout as parse_punjabi.py.
Every answer is checked three ways: the answer grid, the letter in the explanation's heading, and the option text it repeats.
Writes source/data/pashto.json. Run: python3 -I source/scripts/parse_pashto.py
"""
import os, re, sys, json, subprocess
from bs4 import BeautifulSoup
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'pashto')
OUT = os.path.join(HERE, '..', 'data', 'pashto.json')
SUBJECT = 'Pashto for CSS'
# (site name in English, for page addresses; Pashto title shown on the pages; FPSC gives no marks per part, so 0)
TOPICS = [('Origin, Dialects and Alphabet of Pashto', 'د پښتو ژبې اصل، لهجې او الفبې', 0),
          ('Pashto Grammar', 'د پښتو ګرامر', 0),
          ('History of Pashto Literature and Literary Movements', 'د پښتو ادب تاریخ او ادبي غورځنګونه', 0),
          ('Pashto Culture, Historical and Literary Personalities', 'د پښتو کلتور، تاریخي او ادبي شخصیتونه', 0),
          ('Translation from Pashto into English or Urdu', 'له پښتو څخه انګرېزي یا اردو ته ژباړه', 0),
          ('Translation from English or Urdu into Pashto', 'له انګرېزي یا اردو څخه پښتو ته ژباړه', 0),
          ('Evolution and Criticism of Pashto Prose and Poetry', 'د پښتو نثر او نظم ارتقا او تنقید', 0),
          ('Classical Pashto Poetry', 'کلاسیکه پښتو شاعري', 0),
          ('Modern Pashto Poetry', 'عصري پښتو شاعري', 0),
          ('Pashto Folk Literature and Proverbs', 'پښتو ولسي ادب او متلونه', 0)]
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']
# Checked by search 15 Dec 2026: Census 2023 (Pashto 18.15%), Pashto Academy 1955 and Maulana Abdul Qadir (Pabbaini 1905,
# died Rajshahi 22 Oct 1969, "Nan Paroon" from Delhi), Rahat Zakheli (Mah Rukh 1912, Kunda Jinai 1917), Majzoob (Lakki Marwat
# 1935 - Abbottabad 2021, kulliyat "Da Noor Zahooruna" 2017), Younas Khalil (major; "Lalazar" Peshawar 1946), Kamil and Makhfi
# as pioneers of revolutionary poetry; no errors. One explanation named Wikipedia as its source: replaced.
QFIX = {       # question text -> fields to change (after fact-checking)
 '"غوا که توره ده، شیدې یې سپینې دي" څه ښيي؟': {'more': 'ورته انګرېزي متل دی: Don\'t judge a book by its cover.\u200e'},
}
NOTE_FIX = {}   # exact substring in notes HTML -> replacement
P.NOTE_FIX = NOTE_FIX
# questions about the CSS paper or its syllabus: other exams do not borrow them
LOCAL = re.compile(r'نصاب|پرچ[هې]|سي ایس ایس|ازموینه')
UD = str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')
LET = {'الف': 0, 'ب': 1, 'ج': 2, 'د': 3}
sp = lambda x: re.sub(r'\s+', ' ', x).strip()

def part_of(t):
    m = re.match(r'(?:ځوابونه او تشریح: )?([IVX]+)\.', t.replace('\u200e', ''))
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

def mcqs():
    h = subprocess.run(['pandoc', os.path.join(P.INP, 'mcqs.docx'), '-t', 'html5', '--wrap=none'], capture_output=True, text=True, check=True).stdout
    soup = BeautifulSoup(h, 'html.parser')
    topics = [{'qs': [], 'key': {}, 'exp': {}} for _ in TOPICS]
    cur, mode, pending = None, None, None
    for el in soup.find_all(['h1', 'h2', 'p', 'table', 'blockquote']):
        if el.find_parent(['table', 'blockquote']) and el.name != 'table': continue
        t = sp(el.get_text(' '))
        if el.name in ('h1', 'h2'):
            n = part_of(t)
            if n is not None:
                cur = topics[n]; mode = 'ans' if t.startswith('ځوابونه') else 'q'
            elif el.name == 'h1': cur = None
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
                    if x.startswith('دلیل:'): cur['exp'][pending]['why'] = x[5:].strip()
                    elif x.startswith('نور:'): cur['exp'][pending]['more'] = x[4:].strip()
    for k in QFIX:
        if not any(q['q'] == k for tp in topics for q in tp['qs']): print('WARNING: QFIX matches nothing:', k[:70])
    out, bad = [], 0
    for ti, tp in enumerate(topics):
        items = []
        for q in tp['qs']:
            k, x = tp['key'].get(q['n']), tp['exp'].get(q['n'])
            if k is None or x is None or k != x['a'] or sp(q['o'][k]) != sp(x['txt']) or len(set(q['o'])) < 4 or not x['why']:
                bad += 1; print('CHECK FAILED, left out:', ti + 1, q['n'], q['q'][:60]); continue
            fx = QFIX.get(q['q'], {})
            if 'why' in fx: x['why'] = fx['why']
            if 'more' in fx: x['more'] = fx['more']
            q.update({k2: v for k2, v in fx.items() if k2 in ('q', 'o')})
            it = {'q': q['q'], 'o': q['o'], 'a': k, 'ex': ' '.join(s for s in (x['why'], x['more']) if s)}
            if LOCAL.search(q['q']): it['local'] = True
            items.append(it)
        out.append(items)
    return out, bad

def main():
    byt, bad = mcqs()
    P.GUIDE = ('NO GUIDE',)
    P.topic_of = part_of
    guide, nt = P.notes()
    alln = ''.join(nt.values())
    for k, v in NOTE_FIX.items():
        if v not in alln: print('WARNING: NOTE_FIX not applied:', k[:70])
    loc = lambda s: s.replace('<b>In this chapter</b>', '<b>په دې څپرکي کې</b>').replace('>Sources and notes</h2>', '>سرچینې</h2>')
    topics = [{'name': n, 'pa': u, 'marks': mk, 'notes': loc(nt.get(i, '')), 'qs': byt[i]} for i, (n, u, mk) in enumerate(TOPICS)]
    json.dump({'subject': SUBJECT, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('pashto:', sum(len(t['qs']) for t in topics), 'questions;', bad, 'failed checks;',
          ' '.join(f"{i+1}:{len(t['qs'])}/{len(t['notes'])//1000}k" for i, t in enumerate(topics)), '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
