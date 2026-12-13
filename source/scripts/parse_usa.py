#!/usr/bin/env python3
"""History of USA for CSS (FPSC optional, Group IV, 100 marks) from the owner's two Word files (13 Dec 2026, same
layout as the Pakistan Affairs files): inputs/usa/notes.docx (all 21 FPSC syllabus topics, headings "I. Introduction ..."
...) and inputs/usa/mcqs.docx (623 MCQs, 188 from past CSS papers with [CSS year] tags).
Writes source/data/usa.json: {subject, guide, topics: [{num, name, notes, qs}]}. Reuses the converters of parse_polsci.py.
Run: python3 -I source/scripts/parse_usa.py
"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'usa')
OUT = os.path.join(HERE, '..', 'data', 'usa.json')
SUBJECT = 'History of USA'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = [
 'Introduction: From Ancient Times to 1606', 'USA as a British Colony (1606 to 1783)', 'USA as an Independent Country (1783 to 1819)',
 'Expansion of USA: From 13 to 50 States (1820 to 1949)', 'Constitution of the USA: Salient Features',
 'Civil War between the North and the South (1850 to 1869)', 'Industrialization and Emergence as a World Power (1870 to 1916)',
 'Role of the USA in the Two World Wars (1914 to 1918 and 1939 to 1945)', 'Post-1945 World and the Emergence of the USA and USSR as the Two World Powers',
 'American Role in the UN and International Organizations (1945 to 2012)', 'American Role in the Cold War and Emergence as the Sole Super Power (1945 to 1990)',
 'International Concerns of the USA: An Overview', 'The War on Terror: The Role of Pakistan and the USA (2001 to 2012)', 'Global Perceptions of the USA',
 'The Progressive Era: Theodore Roosevelt and Woodrow Wilson', 'The Great Depression and the New Deal', 'The Civil Rights Movement',
 'The Role of the USA in International Conflicts', 'The US Presidential Election', 'The US Congress: Role and Functions', 'Separation of Powers: Checks and Balances']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Dated facts checked by search on 13 Dec 2026: Maduro captured 3 Jan 2026 (Delcy Rodriguez interim), Islamabad Talks 11-12 Apr 2026
# led by Vance, Board of Peace charter signed at Davos 22 Jan 2026 with Pakistan, NSS 4 Dec 2025 "Trump Corollary", New START expired
# 5 Feb 2026, Busan truce extended to 10 Jan 2027 (and on 10 Dec 2026 Trump said it would be extended again), Quad Manila 17 Nov 2026,
# Pew spring 2026 (36 countries: US favourable 37 / unfavourable 57, confidence in Trump 23, Israel 81, Pakistan reliable partner
# US 36 / China 84, Mexico 29 -> 40, the only rise). Two details not found in the sources were replaced (QFIX).
QFIX = {       # question text -> fields to change (after fact-checking)
 'The US-China trade truce agreed in October 2025 at Busan was later extended to:': {'other': 'At the peak in April 2025 American tariffs on China reached 145 percent. On 10 December 2026 Trump said the truce would be extended again.'},
 'In the Pew survey of 2026, the median share with confidence in President Trump on world affairs was:': {'why': 'Confidence in Trump slipped in many countries, and about two-thirds of adults had little or no confidence in him.'},
 'In the Pew survey of 2026, the country with the most favourable view of the USA was:': {'other': 'Seven of the 36 countries rated the USA favourably by a majority; some of the lowest ratings came from Malaysia, Pakistan and Turkey.'},
}
NOTE_FIX = {   # exact substring in notes HTML -> replacement
 'extended in November 2026 to 10 January 2027': 'extended in September 2026 to 10 January 2027 (on 10 December 2026 Trump said it would be extended again)',
}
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
    print('usa:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
