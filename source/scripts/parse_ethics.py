#!/usr/bin/env python3
"""Ethics for non-Muslim candidates: PPSC CCE Paper VI (the alternative to Islamic Studies; 100 marks, objective + subjective)
from the owner's two Word files (11 Dec 2026, same layout as the Political Science files): inputs/ethics/notes.docx (the paper's
pattern and plan + six syllabus chapters) and inputs/ethics/mcqs.docx (topics 1-5, 6 (i) and 6 (ii)). Notes chapter 6 is cut at
"Hinduism" through parse_polsci's PREP_HTML hook, so the two halves of topic 6 each get a notes page.
Writes source/data/ethics.json. Run: python3 -I source/scripts/parse_ethics.py
"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'ethics')
OUT = os.path.join(HERE, '..', 'data', 'ethics.json')
SUBJECT = 'Ethics for Non-Muslim Candidates'
TOPICS = ['Meaning, Definition and Scope of Ethics',
          'Relation of Ethics with Religion, Law, Society and Science',
          'The Development of Human Moral Conduct',
          'Moral Theories',
          'Moral Ethics and Society',
          'Moral Teachings of Judaism, Christianity, Islam and Zoroastrianism',
          'Moral Teachings of Hinduism, Buddhism and Sikhism']

def topic_of(h1):
    h1 = h1.strip()
    if h1.startswith('SPLIT6B'): return 6
    m = re.match(r'(?:Topic )?(\d+)(?: \((i{1,2})\))?\.', h1)
    if not m: return None
    n = int(m.group(1))
    if n == 6: return 6 if m.group(2) == 'ii' else 5
    return n - 1 if 1 <= n <= 5 else None

def prep_html(h):
    """Start a new chapter (topic 6 (ii)) at the "Hinduism" section of notes chapter 6."""
    m = re.search(r'<h2[^>]*>\s*Hinduism\s*</h2>', h)
    if not m: raise SystemExit('notes: no "Hinduism" heading to split chapter 6')
    return h[:m.start()] + '<h1>SPLIT6B</h1>' + h[m.start():]

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.PREP_HTML = prep_html
P.GUIDE = ('About These MCQs', 'The PPSC Paper')   # the notes' first chapter ("The PPSC Paper: Pattern and Plan") is the hub's guide
# questions about the PPSC paper itself: other exams do not borrow them
LOCAL = re.compile(r'\b(CSS|FPSC|PPSC|PMS|CCE|[Ss]yllabus|the paper|examiner|examination|candidates?)\b')
QFIX = {}       # question text -> fields to change (after fact-checking)
NOTE_FIX = {}   # exact substring in notes HTML -> replacement
P.QFIX, P.NOTE_FIX = QFIX, NOTE_FIX

def main():
    qs = P.mcqs()
    guide, nt = P.notes()
    topics = []
    for i, name in enumerate(TOPICS):
        items = []
        for q in qs[i]:
            q.update(QFIX.get(q['q'], {}))
            ex, seen = [], set()
            for sent in re.split(r'(?<=[.!?])\s+', q['why'] + ' ' + q['other']):
                k = sent.strip().lower()
                if k and k not in seen: seen.add(k); ex.append(sent.strip())
            it = {'q': q['q'], 'o': q['o'], 'a': q['a'], 'ex': ' '.join(ex)}
            if q['src']: it['src'] = P.src_label(q['src'])
            if LOCAL.search(q['q']): it['local'] = True
            items.append(it)
        topics.append({'name': name, 'notes': nt.get(i, ''), 'qs': items})
    json.dump({'subject': SUBJECT, 'guide': guide or '', 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('ethics:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics), '; guide', len(guide or '') // 1000, 'k')

if __name__ == '__main__':
    main()
