#!/usr/bin/env python3
"""Islamic Studies for CSS (FPSC compulsory paper, 100 marks) and PMS (PPSC Paper VI) from the owner's two Word files
(Dec 2026, same layout as the Political Science files): inputs/islamiat/notes.docx (one combined syllabus of nine topics,
with a first chapter explaining how the two syllabi are combined, used as the guide) and inputs/islamiat/mcqs.docx.
Writes source/data/islamiat.json: {subject, guide, topics: [{name, notes, qs}]}. Reuses the converters of parse_polsci.py.
Run: python3 -I source/scripts/parse_islamiat.py
"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'islamiat')
OUT = os.path.join(HERE, '..', 'data', 'islamiat.json')
SUBJECT = 'Islamic Studies for CSS and PMS'

TOPICS = [(t, t, '') for t in [
    'Introduction to Islam', 'Seerat-un-Nabi (PBUH)', 'Early Islamic History and Governance under the Pious Khilafat',
    'Human Rights, Status of Women, Minorities and Maqasid al-Sharia', 'Islamic Civilization and Culture', 'Islam and the World',
    'Public Administration and Governance in Islam', 'Islamic Code of Life', 'Sources of Islamic Law, Ijma and Ijtihad']]

def topic_of(h1):
    h = re.sub(r'^\d+\.\s*', '', h1).strip().lower()
    return next((i for i, (k, _, _) in enumerate(TOPICS) if k.lower() == h), None)

P.TOPICS = TOPICS
P.topic_of = topic_of
P.GUIDE = ('Combined Syllabus',)
P.QFIX = {}
P.NOTE_FIX = {}

def main():
    qs = P.mcqs()
    guide, nt = P.notes()
    topics = []
    for i, (h, name, _) in enumerate(TOPICS):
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
        topics.append({'name': name, 'notes': nt.get(i, ''), 'qs': items})
    json.dump({'subject': SUBJECT, 'guide': guide, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('islamiat:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics), '; guide', len(guide or '') // 1000, 'k')

if __name__ == '__main__':
    main()
