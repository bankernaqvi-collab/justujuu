#!/usr/bin/env python3
"""CSS Current Affairs (FPSC compulsory, General Knowledge Paper II, 100 marks) from the owner's two Word files
(13 Dec 2026, same layout as the Political Science / Pakistan Affairs files): inputs/cssca/notes.docx (all 34 FPSC
syllabus topics, headings "1. Political Affairs of Pakistan" ...) and inputs/cssca/mcqs.docx (545 MCQs, [CSS year] tags).
Writes source/data/cssca.json: {subject, guide, topics: [{num, name, part, notes, qs}]}. Reuses parse_polsci.py.
Run: python3 -I source/scripts/parse_cssca.py
"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'cssca')
OUT = os.path.join(HERE, '..', 'data', 'cssca.json')
SUBJECT = 'CSS Current Affairs'
TOPICS = [
 'Political Affairs of Pakistan', 'Economic Affairs of Pakistan', 'Social Affairs of Pakistan',
 'Pakistan and India', 'Pakistan and China', 'Pakistan and Afghanistan', 'Pakistan and Russia', 'Pakistan and Iran', 'Pakistan and Saudi Arabia',
 'Pakistan and Indonesia', 'Pakistan and Turkey', 'Pakistan and the United States', 'Pakistan and the United Nations', 'Pakistan and SAARC',
 'Pakistan and ECO', 'Pakistan and the OIC', 'Pakistan and the WTO', 'Pakistan and the GCC',
 'International Security', 'International Political Economy', 'Human Rights', 'Environment: Global Warming, Kyoto Protocol, Copenhagen Accord',
 'Population: World Trends and Policies', 'Terrorism and Counter Terrorism', 'Global Energy Politics', 'Nuclear Proliferation and Nuclear Security',
 'Nuclear Politics in South Asia', 'International Trade: Doha Round and Bali Package', 'Arabian Sea, Indian and Pacific Oceans',
 'Millennium Development Goals: Current Status', 'Globalization', 'Middle East Crisis', 'Kashmir Issue', 'Palestine Issue']
PART = lambda i: 'A' if i < 3 else 'B' if i < 18 else 'C'   # FPSC: A domestic 20, B external 40, C global 40

def topic_of(h1):
    m = re.match(r'(\d+)\.\s', h1.strip())
    return int(m.group(1)) - 1 if m and 1 <= int(m.group(1)) <= len(TOPICS) else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked by search on 13 Dec 2026: KP governor rule 11 Oct 2026, Asim Iftikhar Foreign Secretary 12 Oct 2026 and Syed Haider
# Shah UN envoy, polio 12 in 2026 (31 in 2025), literacy 63%, remittances $41.6bn and November 2026 $3.69bn, GB 7 June 2026
# (PPP largest: nine seats in the first official results, PML-N six), AJK (PML-N 25 general seats, PPP 12; six of eight reserved),
# Russia IGC 23-25 Nov and PM visit 30 Nov-3 Dec 2026 ($5bn target), UNSC 2823 (23 June 2026, 153 co-sponsors), Hangor
# commissioned at Sanya 30 Apr 2026, Operation Ghazab lil-Haq (26-27 Feb 2026), SDR 2026 131st/167, HRCP 273 disappearances,
# Taftan/Gabd trade halt 17 Oct 2026. Interest is 42.9% of the FY27 outlay (Rs8.054tr of Rs18.771tr), so "43 percent".
# 17 Dec 2026: LSM FY26 growth 5.01% (PBS national accounts, October 2026 revision; owner's statistics sheet), not 6.1%.
# The December 2026 "swap of 3,404 prisoners" by Russia and Ukraine could not be confirmed: question dropped, note line cut.
QFIX = {       # question text -> fields to change
 'In the budget of FY2026-27, interest payments take about:': {'o': ['20 percent of the outlay', '10 percent of the outlay', '60 percent of the outlay', '43 percent of the outlay']},
 'The largest party in the Gilgit-Baltistan Assembly elections of 7 June 2026 was the:': {'why': 'The PPP won nine of the first 21 seats notified by the election commission and the PML-N six.', 'other': 'The polls were delayed from January 2026.'},
 'In the AJK Legislative Assembly elections of July and August 2026, the PML-N won:': {'why': 'The PPP won 12 general seats; the PML-N then took six of the eight reserved seats and formed the government.', 'other': 'Charges of fraud strained the federal coalition of the PML-N and the PPP.'},
 'The output of large-scale industry (LSM) grew in FY2025-26 by:': {'o': ['3.5 percent', '9.0 percent', '5 percent', '1.2 percent'],
     'why': 'In the revised full-year national accounts (PBS, October 2026) LSM grew 5.01 percent, after a fall of 0.69 percent in FY2024-25; industry as a whole grew 3.34 percent.', 'other': ''},
 'The number of polio cases in Pakistan in 2026 was:': {'o': ['12', '0', '74', '31'], 'why': 'As of 4 December 2026, ten cases came from Khyber Pakhtunkhwa and two from Sindh.', 'other': 'There were 74 cases in 2024 and 31 in 2025; Pakistan and Afghanistan are the only states where wild polio remains endemic.'},
}
DROP = {'In December 2026 Russia and Ukraine agreed on holiday ceasefires and a swap of:'}
NOTE_FIX = {   # exact substring in notes HTML -> replacement
 'PPP won ten general seats, PML-N six': 'PPP largest (nine general seats in the first official results), PML-N six',
 'PPP largest with ten general seats; PML-N six': 'PPP largest (nine general seats in the first official results); PML-N six',
 '(ten general seats against six for the PML-N)': '(nine general seats in the first official results against six for the PML-N)',
 'PML-N 25 general seats, PPP 12; with reserved seats PML-N holds 31 of 53 seats': 'PML-N 25 general seats, PPP 12; with six of the eight reserved seats the PML-N formed the government',
 'Interest about 42 percent of the outlay': 'Interest about 43 percent of the outlay',
 'About 42 percent of the budget': 'About 43 percent of the budget',
 'interest about Rs8.05 trillion (42 percent)': 'interest about Rs8.05 trillion (43 percent)',
 'interest about Rs8 trillion, 42 percent of the budget': 'interest about Rs8 trillion, 43 percent of the budget',
 'or about <strong>42 percent</strong> of the federal budget': 'or about <strong>43 percent</strong> of the federal budget',
 '74 in 2024; 30 in 2025': '74 in 2024; 31 in 2025',
 '30 in 2025 and 12 in 2026': '31 in 2025 and 12 in 2026',
 '; holiday ceasefires and a swap of 3,404 prisoners agreed in December 2026': '',
}
P.QFIX = QFIX
P.NOTE_FIX = NOTE_FIX
LOCAL = re.compile(r'\b(CSS|FPSC|syllabus|the paper|examiner)\b', re.I)

def main():
    qs = P.mcqs()
    guide, nt = P.notes()
    for k in list(QFIX) + list(DROP):
        if not any(q['q'] == k for v in qs.values() for q in v): print('WARNING: QFIX matches nothing:', k[:70])
    alln = ''.join(nt.values())
    for k, v in NOTE_FIX.items():
        if v not in alln: print('WARNING: NOTE_FIX not applied:', k[:70])
    topics = []
    for i, name in enumerate(TOPICS):
        items = []
        for q in qs.get(i, []):
            if q['q'] in DROP: continue
            q.update(QFIX.get(q['q'], {}))
            ex, seen = [], set()
            for sent in re.split(r'(?<=[.!?])\s+', q['why'] + ' ' + q['other']):
                k = sent.strip().lower()
                if k and k not in seen: seen.add(k); ex.append(sent.strip())
            it = {'q': q['q'], 'o': q['o'], 'a': q['a'], 'ex': ' '.join(ex)}
            if q['src']: it['src'] = P.src_label(q['src'])
            if LOCAL.search(q['q']): it['local'] = True
            items.append(it)
        topics.append({'num': i + 1, 'name': name, 'part': PART(i), 'notes': nt.get(i, ''), 'qs': items})
    json.dump({'subject': SUBJECT, 'guide': guide, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('cssca:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; past', sum(1 for t in topics for q in t['qs'] if q.get('src')), '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
