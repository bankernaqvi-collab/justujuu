#!/usr/bin/env python3
"""Islamic Studies for CSS (FPSC compulsory paper, 100 marks) from the owner's two Word files (14 Dec 2026, same layout as
the Pakistan Affairs files): inputs/islcss/notes.docx (the 7 FPSC syllabus topics, headings "I. Introduction to Islam" ...)
and inputs/islcss/mcqs.docx (215 MCQs, 107 from past CSS papers with [CSS year] tags).
Writes source/data/islcss.json: {subject, guide, topics: [{num, name, notes, qs}]}. Reuses the converters of parse_polsci.py.
Run: python3 -I source/scripts/parse_islcss.py"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'islcss')
OUT = os.path.join(HERE, '..', 'data', 'islcss.json')
SUBJECT = 'Islamic Studies for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['Introduction to Islam', 'Study of Sirah of the Prophet (PBUH) as Role Model', 'Human Rights and Status of Women in Islam',
          'Islamic Civilization and Culture', 'Islam and the World', 'Public Administration and Governance in Islam', 'Islamic Code of Life']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked 14 Dec 2026: Pew 2025 (2.0 billion Muslims in 2020), 15 March (UNGA 2022), Amman Message, Paigham-e-Pakistan 2018,
# Gaza ceasefire 10 Oct 2025 and its stalled first year, FSC 1980, riba (FSC 28 Apr 2022; 26th Amendment Art. 38(f), before
# 1 Jan 2028; Finance Division "Post-2027 Financial System" strategy, June 2026: new loans Shariah-compliant from 1 Jan 2028).
QFIX = {       # question text -> fields to change (after fact-checking)
 'The Federal Shariat Court of Pakistan was set up in:': {'other': 'The Council of Islamic Ideology began as the Advisory Council of Islamic Ideology under the Constitution of 1962 and continues under Article 228 of the 1973 Constitution.'},
}
NOTE_FIX = {'135th of 180 countries in 2024': '135th of 180 countries in 2024 and 136th of 182 in 2025'}   # CPI 2025, checked 27 Dec 2026   # exact substring in notes HTML -> replacement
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
    print('islcss:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
