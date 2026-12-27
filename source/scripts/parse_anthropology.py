"""Anthropology for CSS (FPSC optional Group VII, one paper, 100 marks) from the owner's two Word files (18 Dec 2026):
inputs/anthropology/notes.docx (the 12 FPSC syllabus sections, headings "I. Anthropology: Definition, ..." ... "XII. Research Methods in Anthropology")
and inputs/anthropology/mcqs.docx (MCQs, some from past CSS papers with [CSS year] tags).
Writes source/data/anthropology.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'anthropology')
OUT = os.path.join(HERE, '..', 'data', 'anthropology.json')
SUBJECT = 'Anthropology for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['Anthropology: Definition, Development, Subfields and Trends', 'Culture', 'Family, Marriage, Kinship and Social Organization',
          'Economic Organization', 'Political Organization', 'Religion and Magic', 'Contemporary Human Problems', 'Urban Anthropology',
          'Socio-Cultural Change', 'Ethnicity, Race and Stratification', 'Anthropological Theories and Thinkers', 'Research Methods in Anthropology']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked by search 18 Dec 2026: Economic Survey 2025-26 (agriculture 23.4% of GDP, livestock 62.4% of agricultural value
# added), HIES 2024-25 poverty 28.9% (rural 36.2%, urban 17.4%; 21.9% in 2018-19), Census 2023 (241.49m, 2.55%, urban
# 93.88m about 39%, urban growth 3.67%, rural 1.88%; mother tongues Punjabi about 37%, Pashto about 18%, Urdu about 9%),
# GTI 2026 (Pakistan first, 1,139 deaths), FATA merger 2018. No errors; EX_ADD gives the WEF 2026 rank.
QFIX = {}
EX_ADD = {
    'In the Global Gender Gap Report 2025, Pakistan ranked:': ' In the 2026 edition Pakistan rose to 143rd of 145, with parity of 59.5 per cent.',
}
DROP = set()
NOTE_FIX = {   # checked 27 Dec 2026: WEF Global Gender Gap ranks of Pakistan
 'around 142nd of 146 countries in 2023 and 2024': '142nd of 146 countries in 2023, 145th of 146 in 2024, last of 148 in 2025 and 143rd of 145 in 2026'}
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
    print('anthropology:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
