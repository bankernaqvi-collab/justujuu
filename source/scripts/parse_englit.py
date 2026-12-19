"""English Literature for CSS (FPSC optional Group V, one paper, 100 marks) from the owner's two Word files (19 Dec 2026):
inputs/englit/notes.docx (twelve sections following the FPSC syllabus author by author, headings "I. Essays: Russell, Orwell and Emerson" ...
"XII. Literary Theory II: ...") and inputs/englit/mcqs.docx (480 MCQs in the same sections; [CSS year] tags for past questions).
Writes source/data/englit.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'englit')
OUT = os.path.join(HERE, '..', 'data', 'englit.json')
SUBJECT = 'English Literature for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['Essays: Russell, Orwell and Emerson', 'Short Stories: Maugham, Chesterton and O. Henry', 'Poetry I: Wordsworth and Keats',
          'Poetry II: Tennyson and Yeats', 'Poetry III: Eliot, Larkin, and Whitman or Stevens', 'Drama I: Shakespeare',
          'Drama II: Congreve and Shaw', "Drama III: Pinter, Beckett and O'Neill", 'Novels I: Hardy, Lawrence and Orwell',
          'Novels II: Joyce, Murdoch, and Hawthorne or Faulkner', 'Literary Theory I: Structuralism, Marxism and Deconstruction',
          'Literary Theory II: Psychoanalytic, Feminist and Postcolonial Criticism']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked 19 Dec 2026: all 480 keys against the texts and standard references (dates of publication and premieres, Nobel years:
# Russell 1950, Yeats 1923, Shaw 1925, O'Neill 1936, Eliot 1948, Faulkner 1949, Beckett 1969, Pinter 2005; Emerson's "Saadi" 1842,
# PEN Areopagitica conference 1944, Maugham and Chesterton both 1874, Wordsworth Laureate 1843, Tennyson 1850, Ulysses 1833,
# Second Coming 1919 and 22 lines, Prufrock epigraph eighth circle, Stevens' Pulitzer, Twelfth Night at the Middle Temple 1602,
# Edgar's last lines in the Folio, Heartbreak House New York 1920, Long Day's Journey Stockholm 1956, Mercier's 'nothing happens, twice',
# Hester's A as 'Able', Todorov and narratology, Kristeva and intertextuality). No errors.
# none_fixes/english-literature.json (23): None of these made the answer in every third non-past question that had it as option D.
QFIX = {}
EX_ADD = {}
DROP = set()
NOTE_FIX = {}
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
    for k in list(QFIX) + list(DROP) + list(EX_ADD):
        if not any(q['q'] == k for v in qs.values() for q in v): print('WARNING: QFIX matches nothing:', k[:70])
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
            it = {'q': q['q'], 'o': q['o'], 'a': q['a'], 'ex': ' '.join(ex) + EX_ADD.get(q['q'], '')}
            if q['src']: it['src'] = P.src_label(q['src'])
            if LOCAL.search(q['q']): it['local'] = True
            items.append(it)
        topics.append({'num': ROMAN[i], 'name': name, 'notes': nt.get(i, ''), 'qs': items})
    json.dump({'subject': SUBJECT, 'guide': guide, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('englit:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
