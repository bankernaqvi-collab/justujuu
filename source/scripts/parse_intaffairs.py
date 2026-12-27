#!/usr/bin/env python3
"""International Affairs for PMS (PPSC CCE Paper IX: 25 MCQs + 75 written, 100 marks) from the owner's two Word files
(11 Dec 2026, same layout as the Political Science files): inputs/intaffairs/notes.docx (notes on all 30 topics of PPSC's
syllabus in three parts) and inputs/intaffairs/mcqs.docx (MCQs grouped by part only: Part A and Part B so far; Part C
to follow). Each question is placed in the syllabus topic of its part whose notes it matches best (word weights by how
rare a word is across the part's topics); MOVE corrects placements checked by hand. Topic pages and the topic-wise
analysis then work as for other subjects; topics still without questions keep their notes.
Writes source/data/intaffairs.json: {subject, topics: [{name, part, notes, qs}]}. Run: python3 -I source/scripts/parse_intaffairs.py
"""
import os, re, sys, json, math, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'intaffairs')
OUT = os.path.join(HERE, '..', 'data', 'intaffairs.json')
SUBJECT = 'International Affairs for PMS'
PARTS = {'A': 'Part A: International Affairs', 'B': 'Part B: Foreign Policy of Pakistan', 'C': 'Part C: National Security'}

TOPICS = [  # (number, name on the site, part)
 (1, 'Evolution of the Global Geopolitical Order and Changing Power Structures', 'A'),
 (2, 'Contemporary Global Order, Multipolarity and Great Power Competition', 'A'),
 (3, 'Geopolitical and Geostrategic Dynamics of South Asia', 'A'),
 (4, 'Globalization, Digital Diplomacy and Strategic Communication', 'A'),
 (5, 'Climate Change, Emerging Technologies, Artificial Intelligence and Cyber Security', 'A'),
 (6, 'International Political and Economic Institutions and Their Reform', 'A'),
 (7, 'Geopolitics of Energy, Maritime Chokepoints and Global Strategic Resources', 'A'),
 (8, 'Global Power Transitions, Sanctions and International Economic Leverage', 'A'),
 (9, 'Emerging Challenges to the Multilateral International Order', 'A'),
 (10, 'Geostrategic and Geoeconomic Significance of Pakistan', 'B'),
 (11, 'Determinants, Objectives and Evolution of the Foreign Policy of Pakistan', 'B'),
 (12, 'Relations with Neighbouring and Regional Countries', 'B'),
 (13, 'Relations with the Muslim World and Islamic Organizations', 'B'),
 (14, 'Relations with Major Global Powers and Emerging Power Centres', 'B'),
 (15, 'Role of Pakistan in Regional and International Organizations', 'B'),
 (16, 'Contemporary Global and Regional Issues Affecting Pakistan', 'B'),
 (17, 'Security, Kashmir, Water, Economic, Trade and Maritime Diplomacy', 'B'),
 (18, 'Future Prospects and Emerging Challenges for the Foreign Policy of Pakistan', 'B'),
 (19, 'Concept, Evolution and Dimensions of National Security', 'C'),
 (20, 'External Security Environment, Strategic Position and Defence Doctrine', 'C'),
 (21, 'Armed Forces of Pakistan and Civil-Military Dimensions of National Security', 'C'),
 (22, 'Internal Security: Extremism, Terrorism, Sectarianism, Crime and Civil Unrest', 'C'),
 (23, 'National Response to Extremism and Terrorism', 'C'),
 (24, 'National Action Plan, Paigham-e-Pakistan, NACTA and Countering Violent Extremism', 'C'),
 (25, 'Economic, Energy, Water and Food Security', 'C'),
 (26, 'Human, Environmental, Climate and Health Security', 'C'),
 (27, 'Nuclear Deterrence and Strategic Stability', 'C'),
 (28, 'Hybrid, Grey-Zone, Information and Emerging Forms of Warfare', 'C'),
 (29, 'Artificial Intelligence, Cyber Security and Emerging Technologies', 'C'),
 (30, 'Future and Non-Traditional Security Challenges', 'C')]

P.GUIDE = ('About These',)
QFIX = {       # question text -> fields to change (after fact-checking, 11 Dec 2026); stems that said "the notes" reworded
 'Which factor most limits the freedom of choice of Pakistan abroad, in the view of the notes?': {'q': 'Which factor most limits the freedom of choice of Pakistan in foreign policy?'},
 'The main threat to Pakistan from Afghanistan, as the notes list it, is:': {'q': 'What is the main threat to Pakistan from Afghanistan?'},
 'The second phase of CPEC is linked in the notes with which opportunity?': {'q': 'The second phase of CPEC is linked with which opportunity for the foreign policy of Pakistan?'},
 'The notes advise conflict management with India through:': {'q': 'Which approach to managing conflict with India is commonly advised?'},
 'Which of these is NOT in the way forward for the foreign policy of Pakistan in the notes?': {'q': 'Which of these is NOT part of a sound way forward for the foreign policy of Pakistan?', 'why': 'Balance with all great powers is advised instead.'},
 'The notes give the size of the active Pakistan Army as about:': {'q': 'The active strength of the Pakistan Army is about:'},
 'The notes put the public debt of Pakistan near:': {'q': 'The public debt of Pakistan is near:'},
 'Which definition of food security is used in the notes?': {'q': 'Which is the standard definition of food security?'},
 'The notes name the first defence against hybrid war as:': {'q': 'What is often called the first defence against hybrid war?'},
 'The Indian move to hold the Indus Waters Treaty in abeyance is cited in the notes as an example of:': {'q': 'The Indian move to hold the Indus Waters Treaty in abeyance is often cited as an example of:'},
 'Which risk of AI in nuclear systems is stressed in the notes?': {'q': 'Which risk of AI in nuclear systems is most often stressed?'},
 'Which of these is listed as a global challenge in the notes?': {'q': 'Which of these is a global non-traditional security challenge?'},
 'Abroad, the notes advise Pakistan to address non-traditional threats through:': {'q': 'Abroad, Pakistan is advised to address non-traditional threats through:'},
 # dated figures corrected by search, 11 Dec 2026
 'Circular debt in the power sector of Pakistan is over:': {'q': 'At the end of June 2026 the circular debt of the power sector of Pakistan stood at about:',
     'o': ['Rs1.7 billion', 'Rs1.7 trillion', 'Rs170 million', 'Rs17 trillion'], 'a': 1,
     'why': 'The Power Division gave Rs1.675 trillion on 30 June 2026 (rechecked 12 Dec 2026), Rs61 billion more than a year earlier and above the Rs1.614 trillion ceiling agreed with the IMF. Capacity payments, losses and weak recoveries feed it.'},
 'The number of forcibly displaced people in the world now exceeds:': {'q': 'UNHCR counted about how many forcibly displaced people in the world at the end of 2025?',
     'o': ['118 million', '500 million', '12 million', '50 million'], 'a': 0,
     'why': 'Its Global Trends report (June 2026) gave 117.8 million, down from 123.2 million at the end of 2024 as many returned home. War, persecution and disasters are the causes.'},
}
NOTE_FIX = {    # exact substring in notes HTML -> replacement
 'circular debt of over two trillion rupees in the power sector': 'power-sector circular debt of about Rs1.7 trillion (June 2026)',
 'circular debt over two trillion rupees': 'circular debt about Rs1.7 trillion',
 'over 120 million people are forcibly displaced': 'about 118 million people are forcibly displaced (UNHCR, end of 2025)',
 'displacement (over 120 million)': 'displacement (about 118 million)',
 'New START due to expire in 2026': 'the expiry of New START in February 2026',   # expired 5 Feb 2026
}
P.QFIX, P.NOTE_FIX = QFIX, NOTE_FIX
# checked by hand, 11 Dec 2026: question text (start) -> topic number, where the automatic placement was wrong
MOVE = [('Cricket diplomacy began when General Zia', 12), ('In An Agenda for Peace (1992)', 4), ('On 31 August 2026 the Court of Arbitration held', 17),
        ('In Politics Among Nations, Morgenthau described', 8), ('The definition of the balance of power as a disposition', 8),
        ('The peace campaign launched in 2010 by the Jang Group', 12), ('The US raid that killed Osama bin Laden', 14)]
# second copies of a fact already asked (the first copy stays); exact repeats of a stem are dropped automatically
DROP = ['Russia and China declared a partnership without limits', 'Putin attacked US unipolarity in a famous speech',
        'Which country became the first to formally recognise the Taliban government after 2021', 'The China-Pakistan Economic Corridor was launched in',
        'How many times has Pakistan been elected a non-permanent member', 'The Appellate Body of the WTO has been unable to function since',
        'Pakistan-Afghanistan border clashes of October 2025 were followed by a ceasefire', 'Pakistan signed a Strategic Mutual Defence Agreement with Saudi Arabia on',
        'Under the trade deal of 2025, US tariffs on most Pakistani goods', 'In its advisory opinion of July 2025, the ICJ found that',
        'In the US-Iran war of 2026, Pakistan:', 'The U-2 spy plane shot down over the USSR in 1960 had taken off from',
        'Intra-regional trade in South Asia is roughly what share']

def words(s):
    return [w for w in re.findall(r"[a-z][a-z'\-]+|\d{3,4}", s.lower()) if len(w) > 2]

def place(qs, cand, notes):
    """Put each question of a part in the topic whose notes it matches best."""
    docs = {i: collections.Counter(words(re.sub('<[^>]+>', ' ', notes.get(i, '')))) for i in cand}
    df = collections.Counter(w for c in docs.values() for w in c)
    N = len(cand)
    def score(q, i):
        ws = set(words(q['q'] + ' ' + q['o'][q['a']] + ' ' + q['why']))
        c = docs[i]; tot = sum(c.values()) or 1
        return sum(math.log(1 + 1000 * c[w] / tot) * math.log(1 + N / df[w]) for w in ws if c[w])
    S = [[score(q, i) for i in cand] for q in qs]
    return [cand[max(range(len(cand)), key=lambda j: row[j])] for row in S], S

EXAM_H2 = '<h2 id="likely-exam-questions-international-affairs">'
def split_exam(d):
    """The second edition (27 Dec 2026) ends topic 30 with likely questions and full model answers for all three parts:
    they go to d['exam'] (their own page) and out of topic 30 and its contents list."""
    t = d['topics'][-1]; i = t['notes'].find(EXAM_H2)
    if i < 0: return
    d['exam'] = t['notes'][i:]; t['notes'] = t['notes'][:i]
    t['notes'] = re.sub(r'<li><a href="#(likely-exam-questions|full-model-answers)-international-affairs">.*?</li>', '', t['notes'])

def notes_only():
    P.TOPICS = [(n, n, p) for _, n, p in TOPICS]
    P.topic_of = lambda h: (int(re.match(r'Part [ABC], Topic (\d+)\.', h.strip()).group(1)) - 1) if re.match(r'Part [ABC], Topic (\d+)\.', h.strip()) else None
    P.notes_only(OUT, guide_too=False)
    d = json.load(open(OUT, encoding='utf-8')); split_exam(d)
    json.dump(d, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

def main():
    if '--notes-only' in sys.argv: return notes_only()
    # MCQs: headings are parts ("Part A. International Affairs")
    P.TOPICS = [(k, v, k) for k, v in PARTS.items()]
    P.topic_of = lambda h: next((i for i, k in enumerate(PARTS) if h.strip().startswith(f'Part {k}.')), None)
    byp = P.mcqs()
    # notes: headings are topics ("Part A, Topic 1. ...")
    P.TOPICS = [(n, n, p) for _, n, p in TOPICS]
    def topic_of(h1):
        m = re.match(r'Part [ABC], Topic (\d+)\.', h1.strip())
        return int(m.group(1)) - 1 if m else None
    P.topic_of = topic_of
    _, nt = P.notes()
    per = {i: [] for i in range(len(TOPICS))}
    for pi, k in enumerate(PARTS):
        qs = byp[pi]
        if not qs: continue
        cand = [i for i, t in enumerate(TOPICS) if t[2] == k]
        where, _ = place(qs, cand, nt)
        for q, i in zip(qs, where):
            if any(q['q'].startswith(p) for p in DROP) or any(q['q'] == x['q'] for v in per.values() for x in v): continue
            i = next((n - 1 for p, n in MOVE if q['q'].startswith(p)), i)
            per[i].append(q)
    # second file (11 Dec 2026): MCQs for topic 18 and Part C, grouped by topic ("Part C, Topic 19. ...")
    if os.path.exists(os.path.join(P.INP, 'mcqs_c.docx')):
        P.MCQ_FILE = 'mcqs_c.docx'
        byt = P.mcqs()
        P.MCQ_FILE = 'mcqs.docx'
        for i, qs in byt.items():
            for q in qs:
                if any(q['q'] == x['q'] for v in per.values() for x in v): continue
                per[i].append(q)
    for k in QFIX:
        if not any(q['q'] == k for v in per.values() for q in v): print('WARNING: QFIX matches nothing:', k[:70])
    for p in DROP + [m for m, _ in MOVE]:
        if not any(q['q'].startswith(p) for qs in byp.values() for q in qs): print('WARNING: DROP/MOVE matches nothing:', p)
    topics = []
    for i, (_, name, part) in enumerate(TOPICS):
        items = []
        for q in per[i]:
            q.update(QFIX.get(q['q'], {}))
            ex, seen = [], set()
            for sent in re.split(r'(?<=[.!?])\s+', q['why'] + ' ' + q['other']):
                kk = sent.strip().lower()
                if kk and kk not in seen: seen.add(kk); ex.append(sent.strip())
            it = {'q': q['q'], 'o': q['o'], 'a': q['a'], 'ex': ' '.join(ex)}
            if q['src']: it['src'] = P.src_label(q['src'])
            items.append(it)
        topics.append({'name': name, 'part': part, 'notes': nt.get(i, ''), 'qs': items})
    d = {'subject': SUBJECT, 'parts': PARTS, 'topics': topics}; split_exam(d)
    json.dump(d, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('intaffairs:', sum(len(t['qs']) for t in topics), 'questions;', ' '.join(f"{i+1}:{len(t['qs'])}/{len(t['notes'])//1000}k" for i, t in enumerate(topics)))

if __name__ == '__main__':
    main()
