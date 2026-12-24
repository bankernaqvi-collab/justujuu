"""Town Planning and Urban Management for CSS (FPSC optional Group III) from the owner's two Word files (24 Dec 2026):
inputs/townplanning/notes.docx and inputs/townplanning/mcqs.docx (sections I.. in FPSC syllabus order; [CSS year] tags for past questions).
Writes source/data/townplanning.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'townplanning')
OUT = os.path.join(HERE, '..', 'data', 'townplanning.json')
SUBJECT = 'Town Planning and Urban Management for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['The Paper; Definition, Goals and Objectives of Town Planning; Planning as a Multidisciplinary and Transdisciplinary Field; Relation with Other Professions', 'Historical Perspective I: Planned Towns of Mesopotamia, the Nile Valley, Greece, Rome and Medieval and Renaissance Europe', 'Historical Perspective II: the Indus Valley Civilization (Mohenjodaro, Harappa, Kot Diji, Mehrgarh) and Gandhara', 'Modern Planning Thought and Theory: the Industrial City, the Garden City, the City Beautiful, Modernism, Planning Theories and Land Use Theories', 'Urban and Rural Settlements, the Settlement Hierarchy and Urbanization in Pakistan', 'Planning History of Pakistan: Five-Year Plans, Regional Plans, Master Plans, Institutions and Rural Development Programmes', 'Managing Urbanization I: Land Use Classification, Zoning, Building and Development Control, Planning Law and Encroachments', 'Managing Urbanization II: Transport Planning, Traffic Engineering and Intelligent Transport Systems', 'Housing, Community and Economic Development', 'Public Policy and Urban Design Management: Urban Economics, Policy Analysis, Urban Politics and Urban Design', 'Sustainability and Environmental Policy: SDGs, Climate Change, Disaster Risk, Resilient Cities and Natural Resources', 'Urban Information Systems: GIS, Remote Sensing, Surveys, SPSS, Smart Cities and the Planning Process']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked 24 Dec 2026: see the comment below each fix.
# Every key checked 24 Dec 2026: all right. The urban share is 38.82 percent in PBS's Census 2023 results (the option said 38.9).
QFIX = {
    'In the 2023 census, the urban share of the population of Pakistan was about:': {
        'o': ['25 per cent', '38.8 per cent', '55 per cent', 'None of these'], 'a': 1, 'other': '',
        'why': 'The census counted 93.75 million urban dwellers out of 241.49 million, or 38.82 per cent (PBS). The share was 36.4 per cent in 2017.'},
}
NOTE_FIX = {}
PREP_FIX = [
]
EX_ADD = {}
DROP = set()
P.QFIX = QFIX
P.NOTE_FIX = NOTE_FIX
# Notes as written end each section with "Not checked against a source:" (the author's list of points given in paraphrase or summary);
# on the site it reads as advice to the student. A named answer site in the notes is replaced by plain words (owner's rule).
def _prep(h):
    h = h.replace('<p><strong>Not checked against a source:</strong></p>', '<p><strong>Check these points in the bare text or the report before you quote them:</strong></p>')
    for a, b in PREP_FIX:
        n = len(re.findall(a, h))
        if not n: print('WARNING: PREP_FIX matched nothing:', a[:60])
        h = re.sub(a, b, h)
    if 'cssprep' in h: print('WARNING: a named answer site is left in the notes')
    return h
P.PREP_HTML = _prep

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
    print(SUBJECT + ':', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
