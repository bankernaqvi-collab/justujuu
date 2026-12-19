"""Philosophy for CSS (FPSC optional Group VI, one paper, 100 marks) from the owner's two Word files (19 Dec 2026):
inputs/philosophy/notes.docx (twelve sections following the FPSC syllabus, headings "I. Introduction; Socratic and Inductive Methods" ...;
first edition: sections I-IV done, V-XII to follow) and inputs/philosophy/mcqs.docx (same sections; [CSS year] tags for past questions).
Only sections already in the files get data; send the full updated files later and re-run.
Writes source/data/philosophy.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'philosophy')
OUT = os.path.join(HERE, '..', 'data', 'philosophy.json')
SUBJECT = 'Philosophy for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['Introduction; Socratic and Inductive Methods', 'Deductive, Dialectical and Fallibilist Methods',
          'Epistemology I: Rationalism', 'Epistemology II: Empiricism', 'Epistemology III: Kant and Bergson',
          'Ontology: Idealism, Representative Realism and Materialism', 'Ethics I: Morality, Relativism, Religion and Egoism',
          'Ethics II: Virtue, Duty, Utility and Social Contract', 'Muslim Thinkers I: Al-Farabi, Ibn Sina and Al-Ghazali',
          'Muslim Thinkers II: Ibn Rushd, Ibn Khaldun, Shah Waliullah and Iqbal', 'Contemporary I: Existentialism and Pragmatism',
          'Contemporary II: Neo-pragmatism and Postmodernism']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked 19 Dec 2026: every key of sections I-IV against the standard texts (Socrates 399 BC, Academy c. 387 BC, Novum Organum
# idols and the bee, Mill's methods and Neptune as residues, Mill on the syllogism as petitio principii, Bergson's open society,
# Peirce's fallibilism, Logik der Forschung 1934, the 1919 eclipse, Lakatos, Spinoza's lens grinding, Leibniz's monads and veined
# marble, Locke's Essay 1690 and mixed modes, Berkeley at Cloyne and New Theory of Vision 1709, Hume's missing shade of blue, fork,
# theatre and miracles, Kant's dogmatic slumber, Reid). No errors. Past-paper questions keep FPSC's own options, so no None of these fix.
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
    print('philosophy:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
