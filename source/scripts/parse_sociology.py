"""Sociology for CSS (FPSC optional Group VII, one paper, 100 marks) from the owner's two Word files (18 Dec 2026):
inputs/sociology/notes.docx (the 12 FPSC syllabus sections, headings "I. Sociology and the Individual" ... "XII. Methods of Sociological Research")
and inputs/sociology/mcqs.docx (482 MCQs, 63 from past CSS papers with [CSS year] tags).
Writes source/data/sociology.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'sociology')
OUT = os.path.join(HERE, '..', 'data', 'sociology.json')
SUBJECT = 'Sociology for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['Sociology and the Individual', 'Culture and Socialization', 'Society, Social Evolution and the Individual',
          'Social Interaction and Stratification', 'Social Control, Deviance, Anomie and Alienation',
          'Social and Cultural Change and Social Policy', 'Public Opinion and Collective Behaviour', 'Community: Rural and Urban',
          'Social Institutions', 'Social Problems in Pakistan', 'Sociological Theory and Thinkers', 'Methods of Sociological Research']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked by search 18 Dec 2026: Census 2023 (urban 38.8%, 93.8m of 241.5m; Sindh about 54%, KP about 15%; Karachi division 20.4m;
# growth 2.55%; literacy 60.6%), Agriculture Census 2024 (11.7m farms, 97% under 12.5 acres, average 5.1 acres from 6.4 in 2010),
# Bureau of Emigration (727,381 in 2024, 762,499 in 2025), PIE out-of-school 25.37m (GESTR 2023-24), Economic Survey 2025-26
# (literacy 63%, out-of-school 28% in 2025), remittances FY25 $38.3bn, World Bank poverty 25.3% (2023-24). No errors; two
# explanations gain the latest edition (EX_ADD).
QFIX = {}       # question text -> fields to change (after fact-checking)
EX_ADD = {      # question text -> sentence added to the explanation
    'In the Global Gender Gap Report 2025 of the World Economic Forum, Pakistan ranked:': ' In the 2026 edition Pakistan rose to 143rd of 145, with parity of 59.5 per cent.',
    'According to the World Bank (2025), the national poverty rate of Pakistan in 2023-24 was about:': ' The government’s Household Integrated Economic Survey 2024-25 later put poverty at 28.9 per cent.',
}
DROP = set()    # question texts to leave out
NOTE_FIX = {}   # exact substring in notes HTML -> replacement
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
    print('sociology:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
