#!/usr/bin/env python3
"""International Relations for CSS (FPSC optional, Group I, two papers, 200 marks) from the owner's two Word files
(Dec 2026, same layout as the Political Science files): inputs/ir/notes.docx and inputs/ir/mcqs.docx, 16 syllabus topics
(Paper I: topics 1-8, Paper II: topics 9-16). Writes source/data/ir.json: {subject, topics: [{name, paper, notes, qs}]}.
Reuses the converters of parse_polsci.py. Run: python3 -I source/scripts/parse_ir.py
"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'ir')
OUT = os.path.join(HERE, '..', 'data', 'ir.json')
SUBJECT = 'International Relations'

TOPICS = [  # (topic number, name on the site, paper)
 (1, 'Introduction: Definition, Scope, Nation-State System and International Society', 'I'),
 (2, 'Theories and Approaches', 'I'),
 (3, 'International Political Security: Security, Power, Balance of Power, Foreign Policy and Sovereignty', 'I'),
 (4, 'Strategic Approach: War, Strategic Culture and Deterrence', 'I'),
 (5, 'International Political Economy', 'I'),
 (6, 'International Political Community: Nationalism, Internationalism and Globalization', 'I'),
 (7, 'Approaches to Peace: Diplomacy, International Law, Arms Control and Non-Proliferation', 'I'),
 (8, 'International Political Institutions: United Nations, IMF, World Bank and ICJ', 'I'),
 (9, 'International Relations between the Two World Wars', 'II'),
 (10, 'The Cold War', 'II'),
 (11, 'The Post-Cold War Era', 'II'),
 (12, 'International and Regional Organizations and Their Reform', 'II'),
 (13, 'Foreign Policy of Selected Countries', 'II'),
 (14, 'South Asia: Peace Processes, India-Pakistan Relations and Afghanistan', 'II'),
 (15, 'Weapons of Mass Destruction', 'II'),
 (16, 'Contemporary Issues: Great Power Policies, Kashmir and Palestine', 'II')]

def topic_of(h1):
    m = re.match(r'Topic (\d+)\.', h1.strip())
    return next((i for i, t in enumerate(TOPICS) if m and t[0] == int(m.group(1))), None)

P.TOPICS = [(n, n, p) for _, n, p in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
QFIX = {}
NOTE_FIX = {}
P.QFIX = QFIX
P.NOTE_FIX = NOTE_FIX

def main():
    if '--notes-only' in sys.argv: return P.notes_only(OUT, guide_too=False)
    qs = P.mcqs()
    _, nt = P.notes()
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
            items.append(it)
        topics.append({'name': name, 'paper': paper, 'notes': nt.get(i, ''), 'qs': items})
    json.dump({'subject': SUBJECT, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('ir:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics))

if __name__ == '__main__':
    main()
