#!/usr/bin/env python3
"""Pakistan Studies II (PPSC PMS Paper VIII: society, culture, geography, climate change and disaster risk management)
from the owner's two Word files (Dec 2026, same layout as the Political Science files): inputs/pakstudies2/notes.docx and
inputs/pakstudies2/mcqs.docx. The owner sends the syllabus topic by topic; topics not yet in the files are skipped, and a
new topic appears on the site as soon as its chapter is in the files (re-run this script, then ./build.sh).
Writes source/data/pakstudies2.json: {subject, topics: [{name, part, notes, qs}]}. Reuses the converters of parse_polsci.py.
Run: python3 -I source/scripts/parse_pakstudies2.py
"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'pakstudies2')
OUT = os.path.join(HERE, '..', 'data', 'pakstudies2.json')
SUBJECT = 'Pakistan Studies II'

# PPSC syllabus order: (title in the files after "Part X, I.n.", site name, part)
TOPICS = [('Pakistani Society', 'Pakistani Society', 'A'),
          ('Pakistani Culture', 'Pakistani Culture', 'A'),
          ('Modernization and Its Impact on Society', 'Modernization and Its Impact on Society', 'A'),
          ('Social Problems', 'Social Problems of Pakistan', 'A'),
          ('National Identity', 'National Identity', 'A'),
          ('Physical Geography of Pakistan', 'Physical Geography of Pakistan', 'B'),
          ('Human Geography of Pakistan', 'Human Geography of Pakistan', 'B'),
          ('Economic and Commercial Geography of Pakistan', 'Economic and Commercial Geography of Pakistan', 'B'),
          ('Climatic Change', 'Climate Change', 'B'),
          ('Disaster Risk Management in Pakistan', 'Disaster Risk Management in Pakistan', 'B')]

def topic_of(h1):
    h = re.sub(r'^Part [AB],\s*[IVX]+\.\d+\.\s*', '', h1).strip().lower()
    return next((i for i, (k, _, _) in enumerate(TOPICS) if k.lower() == h), None)

P.TOPICS = TOPICS
P.topic_of = topic_of
# corrections after checking (Justujuu, 10 Dec 2026)
P.QFIX = {
 # the first phase was launched by PM Imran Khan on 16 August 2021 (Dawn, Tribune, Radio Pakistan)
 'The Single National Curriculum was launched in:': {'o': ['2018', '2021', '2020', 'None of these'], 'a': 1,
     'why': 'Prime Minister Imran Khan launched its first phase, for grades 1 to 5, on 16 August 2021. It sought a common core for public, private and madrasa schools.',
     'other': 'It responded to the three-track system of education. Grades 6 to 8 were to follow in 2022 to 2023.'},
 # the first Economic Census (part of the 2023 census, released August 2025) counted about 600,000 mosques
 'The Census of 2023 counted about how many mosques in Pakistan?': {'o': ['600,000', '300,000', '900,000', 'None of these'], 'a': 0,
     'why': 'The first Economic Census, taken with the 2023 census and released in August 2025, counted about 600,000 mosques and more than 36,000 madrassas.',
     'other': 'It found only about 23,000 factories. The mosque is the centre of community life.'},
 # Pakistan's record is 53.7 degrees at Turbat (28 May 2017, accepted by the WMO); Mohenjo-daro's 53.5 (2010) is second
 'The highest temperature recorded in Pakistan, 53.5 degrees Celsius, was at:': {
     'q': 'A temperature of 53.5 degrees Celsius, one of the highest ever recorded in Asia, was measured in May 2010 at:',
     'why': 'Mohenjo-daro in Sindh recorded 53.5 degrees Celsius on 26 May 2010.',
     'other': "Pakistan's record is 53.7 degrees at Turbat, Balochistan, on 28 May 2017. Jacobabad is also among the hottest cities on Earth."},
}
P.NOTE_FIX = {'Single National Curriculum, launched in 2020,': 'Single National Curriculum, launched in August 2021,',
              'The Census of 2023 counted about 611,000 mosques.': 'The first Economic Census, taken with the 2023 census, counted about 600,000 mosques.',
              'SNC 2020': 'SNC 2021', ', 611,000 mosques,': ', about 600,000 mosques,',
              'record 53.5 degrees at Mohenjo-daro (2010);': '53.5 degrees at Mohenjo-daro (2010) and a record 53.7 at Turbat (2017);',
              '53.5 degrees Celsius at Mohenjo-daro in May 2010, one of the highest temperatures ever recorded in Asia.': '53.5 degrees Celsius at Mohenjo-daro in May 2010, one of the highest temperatures ever recorded in Asia; the national record is 53.7 degrees at Turbat on 28 May 2017.'}

def main():
    qs = P.mcqs()
    guide, nt = P.notes()
    topics = []
    for i, (h, name, part) in enumerate(TOPICS):
        if not qs[i] and not nt.get(i): continue
        items = []
        for q in qs[i]:
            q.update(P.QFIX.get(q['q'], {}))
            ex, seen = [], set()
            for sent in re.split(r'(?<=[.!?])\s+', q['why'] + ' ' + q['other']):
                k = sent.strip().lower()
                if k and k not in seen: seen.add(k); ex.append(sent.strip())
            it = {'q': q['q'], 'o': q['o'], 'a': q['a'], 'ex': ' '.join(ex)}
            if q['src']: it['src'] = P.src_label(q['src']).replace('CSS question', 'question')
            items.append(it)
        topics.append({'name': name, 'part': part, 'notes': nt.get(i, ''), 'qs': items})
    json.dump({'subject': SUBJECT, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('pakstudies2:', ', '.join(f"{t['name']} {len(t['qs'])}q/{len(t['notes'])//1000}k" for t in topics))

if __name__ == '__main__':
    main()
