#!/usr/bin/env python3
"""Islamic Studies for CSS (FPSC compulsory paper, 100 marks) from the owner's two Word files (14 Dec 2026, same layout as
the Pakistan Affairs files): inputs/envsci/notes.docx (the 8 FPSC syllabus topics, headings "I. History of Environmental Thought" ...)
and inputs/envsci/mcqs.docx (248 MCQs, 18 from past CSS papers with [CSS year] tags). Owner's files, 14 Dec 2026.
Writes source/data/envsci.json: {subject, guide, topics: [{num, name, notes, qs}]}. Reuses the converters of parse_polsci.py.
Run: python3 -I source/scripts/parse_envsci.py"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'envsci')
OUT = os.path.join(HERE, '..', 'data', 'envsci.json')
SUBJECT = 'Environmental Science for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['History of Environmental Thought', 'Sustainable Development Issues', 'Interdisciplinary Nature of Environmental Science',
          'Environmental Pollution', 'Climate Change', 'Environmental Governance', 'Global Environmental Initiatives',
          'Environmental Assessment and Management']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked by search 15 Dec 2026: IQAir 2025 (Pakistan 67.3 µg/m³, most polluted), FAO 2024 salt-affected soils (6.67m ha of 22m ha),
# ISO 14001:2026 (15 April 2026), plus WPP 2024, Census 2023, World Bank $3.00 line, LPR 2024, SOFI 2025, Overshoot Day 2025,
# WMO 2024 warmest year, US Paris exit 27 Jan 2026, CITES CoP20 Samarkand, PRSC-EO1 17 Jan 2025; no errors.
QFIX = {}       # question text -> fields to change (after fact-checking)
NOTE_FIX = {}   # exact substring in notes HTML -> replacement
P.QFIX = QFIX
P.NOTE_FIX = NOTE_FIX
# questions about the CSS paper itself: never borrowed by other exams
LOCAL = re.compile(r'\b(CSS|FPSC|syllabus|the paper|examiner)\b', re.I)

def main():
    qs = P.mcqs()
    guide, nt = P.notes()
    alln = ''.join(nt.values())
    for k, v in NOTE_FIX.items():
        if v not in alln: print('WARNING: NOTE_FIX not applied:', k[:70])
    for k in QFIX:
        if not any(q['q'] == k for v in qs.values() for q in v): print('WARNING: QFIX matches nothing:', k[:70])
    topics = []
    for i, name in enumerate(TOPICS):
        items = []
        for q in qs.get(i, []):
            q.update(QFIX.get(q['q'], {}))
            ex, seen = [], set()
            for sent in re.split(r'(?<=[.!?])\s+', q['why'] + ' ' + q['other']):
                k = sent.strip().lower()
                if k and k not in seen: seen.add(k); ex.append(sent.strip())
            it = {'q': q['q'], 'o': q['o'], 'a': q['a'], 'ex': ' '.join(ex)}
            if q['src']: it['src'] = P.src_label(q['src'])
            if LOCAL.search(q['q']): it['local'] = True
            items.append(it)
        topics.append({'num': ROMAN[i], 'name': name, 'notes': nt.get(i, ''), 'qs': items})
    json.dump({'subject': SUBJECT, 'guide': guide, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('envsci:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
