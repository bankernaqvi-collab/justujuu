#!/usr/bin/env python3
"""General Science and Ability for CSS (FPSC compulsory General Knowledge Paper I, 100 marks: 20 MCQs + 80 written)
from the owner's two Word files (Dec 2026, same layout as the Political Science files): inputs/gsa/notes.docx and
inputs/gsa/mcqs.docx (22 syllabus topics, Part I sciences 1-19, Part II general ability 20-22). Topics are matched by
their number ("Topic N."), because a few headings differ between the two files.
Writes source/data/gsa.json: {subject, topics: [{name, area, notes, qs}]}. Reuses the converters of parse_polsci.py.
Run: python3 -I source/scripts/parse_gsa.py
"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'gsa')
OUT = os.path.join(HERE, '..', 'data', 'gsa.json')
SUBJECT = 'General Science and Ability for CSS'

# (site name, area) in syllabus order
TOPICS = [('Constituents and Structure of the Universe', 'Physical Sciences'), ('Processes of Nature and Weather', 'Physical Sciences'),
          ('Natural Hazards, Disasters and Their Management', 'Physical Sciences'), ('Energy Resources', 'Physical Sciences'),
          ('Atomic Structure, Chemical Bonds and Electromagnetic Radiation', 'Physical Sciences'), ('Modern Materials and Chemicals', 'Physical Sciences'),
          ('The Cell', 'Biological Sciences'), ('Biomolecules', 'Biological Sciences'), ('Plant and Animal Kingdoms', 'Biological Sciences'),
          ('Human Physiology', 'Biological Sciences'), ('Common Diseases and Epidemics', 'Biological Sciences'), ('Biofuels', 'Biological Sciences'),
          ('Four Spheres of the Environment', 'Environmental Science'), ('Atmospheric Pollution', 'Environmental Science'),
          ('Water Pollution', 'Environmental Science'), ('Land Pollution, Remote Sensing and GIS, and Population Planning', 'Environmental Science'),
          ('Food Science', 'Food Science'),
          ('Computers, Networks, Software and Artificial Intelligence', 'Information Technology'), ('Telecommunications', 'Information Technology'),
          ('Quantitative Ability and Reasoning', 'General Ability'), ('Logical and Analytical Reasoning', 'General Ability'), ('Mental Abilities', 'General Ability')]

def topic_of(h1):
    m = re.match(r'^Topic (\d+)\.', h1)
    return int(m.group(1)) - 1 if m and 0 < int(m.group(1)) <= len(TOPICS) else None

P.TOPICS = [(n, n, a) for n, a in TOPICS]
P.topic_of = topic_of
# corrections after checking (Justujuu, 10 Dec 2026). All other dated figures were confirmed by search:
# Shenzhou-24, IQAir 2025, 5G auction, GHI 2026, ozone hole, polio, malaria 1.8m (WHO), dengue 33,394 (NIH),
# HCV 9m (WHO 2026), IUCN 50,633 (3 Dec 2026), B50, Ember 33.8%, WMO 426.8 ppm, ethanol 760m L (S&P), DataReportal 94.1m, PTA 210.6m
P.QFIX = {
 # the national programme was announced in 2025 (PM's World Hepatitis Day message, 2026); its Islamabad phase began in May 2026
 'The Prime Minister National Programme for the Elimination of Hepatitis C, launched in 2026, aims to eliminate the disease as a public health threat by:':
     {'q': "The Prime Minister's National Programme for the Elimination of Hepatitis C aims to eliminate the disease as a public health threat by:"},
}
P.NOTE_FIX = {}

def main():
    qs = P.mcqs()
    guide, nt = P.notes()
    topics = []
    for i, (name, area) in enumerate(TOPICS):
        items = []
        for q in qs[i]:
            q.update(P.QFIX.get(q['q'], {}))
            ex, seen = [], set()
            for sent in re.split(r'(?<=[.!?])\s+', q['why'] + ' ' + q['other']):
                k = sent.strip().lower()
                if k and k not in seen: seen.add(k); ex.append(sent.strip())
            it = {'q': q['q'], 'o': q['o'], 'a': q['a'], 'ex': ' '.join(ex)}
            if q['src']: it['src'] = P.src_label(q['src'])
            items.append(it)
        topics.append({'name': name, 'area': area, 'notes': nt.get(i, ''), 'qs': items})
    json.dump({'subject': SUBJECT, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('gsa:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics))

if __name__ == '__main__':
    main()
