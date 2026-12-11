#!/usr/bin/env python3
"""English for PMS (PPSC CCE Paper IV: precis, comprehension, grammar, vocabulary, correction, idioms and translation; 100 marks)
from the owner's two Word files (11 Dec 2026, same layout as the Political Science files): inputs/pmsenglish/notes.docx and
inputs/pmsenglish/mcqs.docx, 14 topics. Writes source/data/pmsenglish.json. Reuses the converters of parse_polsci.py.
Run: python3 -I source/scripts/parse_pmsenglish.py
"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'pmsenglish')
OUT = os.path.join(HERE, '..', 'data', 'pmsenglish.json')
SUBJECT = 'English for PMS'

TOPICS = [  # (topic number, name on the site, part)
 (1, 'Precis Writing', ''),
 (2, 'Reading Comprehension', ''),
 (3, 'Tenses and Subject-Verb Agreement', ''),
 (4, 'Verbs', ''),
 (5, 'Articles and Determiners', ''),
 (6, 'Prepositions', ''),
 (7, 'Conjunctions and Sentence Structure', ''),
 (8, 'Punctuation', ''),
 (9, 'Vocabulary: Synonyms and Antonyms', ''),
 (10, 'Sentence Correction', ''),
 (11, 'Grouping of Words', ''),
 (12, 'Pairs of Words', ''),
 (13, 'Phrasal Verbs, Idioms and Proverbs', ''),
 (14, 'Translation from Urdu into English', '')]

def topic_of(h1):
    m = re.match(r'Topic (\d+)\.', h1.strip())
    return next((i for i, t in enumerate(TOPICS) if m and t[0] == int(m.group(1))), None)

P.TOPICS = [(n, n, p) for _, n, p in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs', 'The PPSC Paper')   # the notes' first chapter becomes the guide on the hub page
# Questions about the CSS paper or its syllabus (not general English): other exams do not borrow them.
LOCAL = re.compile(r'\b(CSS|FPSC|PPSC|PMS|CCE|[Ss]yllabus|the paper|examiner|examination|candidates?)\b')
QFIX = {}
NOTE_FIX = {}
P.QFIX = QFIX
P.NOTE_FIX = NOTE_FIX

def main():
    qs = P.mcqs()
    guide, nt = P.notes()
    topics = []
    for i, (_, name, paper) in enumerate(TOPICS):
        items = []
        for q in qs[i]:
            q.update(QFIX.get(q['q'], {}))
            ex, seen = [], set()
            for sent in re.split(r'(?<=[.!?])\s+', q['why'] + ' ' + q['other']):
                k = sent.strip().lower()
                if k and k not in seen: seen.add(k); ex.append(sent.strip())
            it = {'q': q['q'], 'o': q['o'], 'a': q['a'], 'ex': ' '.join(ex)}
            if q['src']: it['src'] = P.src_label(q['src'])
            if LOCAL.search(q['q']): it['local'] = True   # about the CSS paper itself: kept out of other exams' mocks and skill tests
            items.append(it)
        topics.append({'name': name, 'paper': paper, 'notes': nt.get(i, ''), 'qs': items})
    json.dump({'subject': SUBJECT, 'guide': guide or '', 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('pmsenglish:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics))

if __name__ == '__main__':
    main()
