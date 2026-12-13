#!/usr/bin/env python3
"""Pakistan Affairs for CSS (FPSC compulsory, General Knowledge Paper III, 100 marks) from the owner's two Word files
(12 Dec 2026, same layout as the Political Science files): inputs/pakaffairs/notes.docx (all 28 FPSC syllabus topics,
headings "I. Ideology of Pakistan" ...) and inputs/pakaffairs/mcqs.docx (topics I-XXIV so far; [CSS year] tags).
Writes source/data/pakaffairs.json: {subject, topics: [{num, name, notes, qs}]}; topics without MCQs keep their notes
(build.py shows them as notes with "MCQs coming soon"). Reuses the converters of parse_polsci.py.
Run: python3 -I source/scripts/parse_pakaffairs.py
"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'pakaffairs')
OUT = os.path.join(HERE, '..', 'data', 'pakaffairs.json')
SUBJECT = 'Pakistan Affairs'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = [
 'Ideology of Pakistan', 'Land and People of Pakistan', 'Pakistan and the Changing Regional Apparatus',
 'Nuclear Programme of Pakistan: Safety, Security and International Concerns', 'Regional Cooperation Organizations (SAARC, ECO, SCO) and the Role of Pakistan',
 'Civil-Military Relations in Pakistan', 'Economic Challenges in Pakistan', 'Non-Traditional Security Threats: Role of Non-State Actors',
 'Role of Pakistan in the Region', 'The Palestine Issue', 'Changing Security Dynamics: Challenges to National Security', 'Political Evolution Since 1971',
 'Pakistan and the US War on Terror', 'Foreign Policy of Pakistan after 9/11', 'Evolution of the Democratic System in Pakistan',
 'Ethnic Issues and National Integration', 'Hydro-Politics: Water Issues in the Domestic and Regional Context', 'National Interest of Pakistan',
 'Challenges to Sovereignty', 'Energy Problems of Pakistan and Their Effects', 'Relations of Pakistan with Neighbours (excluding India)',
 'Pakistan and India Relations Since 1947', 'The Kashmir Issue', 'The War in Afghanistan since 1979: Impact and Challenges for Pakistan',
 'Proxy Wars: Role of External Elements', 'Economic Conditions: Economic Survey, Budgets and Major Sectors',
 'Recent Constitutional and Legal Debates, Amendments, Legislation and the Role of Courts', 'Prevailing Social Problems: Poverty, Education, Health and Sanitation']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
QFIX = {       # question text -> fields to change (after fact-checking by search, 12 Dec 2026)
 'Interest payments in the federal budget for FY2026-27 are about:': {'why': 'Markup takes Rs8.054 trillion, the largest single item and about 43 percent of the federal budget of Rs18.771 trillion.', 'other': 'Defence gets about Rs3 trillion.'},
 'Since the Pahalgam attack of April 2025, Pakistan and India have:': {'why': 'The closure began in April 2025 and has been extended month by month ever since, most recently into late December 2026.'},
}
NOTE_FIX = {   # exact substring in notes HTML -> replacement (topics without MCQs are a notes-only book, so notes_fixes.json cannot reach them)
 'polio (74 cases in 2024, 31 in 2025, 10 in 2026 by late November)': 'polio (74 cases in 2024, 31 in 2025, 12 in 2026 by early December: 10 in Khyber Pakhtunkhwa, 2 in Sindh)',
}
P.QFIX = QFIX
P.NOTE_FIX = NOTE_FIX
# questions about the CSS paper itself: never borrowed by other exams
LOCAL = re.compile(r'\b(CSS|FPSC|syllabus|the paper|examiner)\b', re.I)

def main():
    qs = P.mcqs()
    _, nt = P.notes()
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
    json.dump({'subject': SUBJECT, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('pakaffairs:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
