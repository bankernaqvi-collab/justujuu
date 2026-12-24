"""Geography for CSS (FPSC optional Group VII, one paper, 100 marks) from the owner's two Word files (24 Dec 2026):
inputs/geography/notes.docx and inputs/geography/mcqs.docx (sections I.. in FPSC syllabus order; [CSS year] tags for past questions).
Writes source/data/geography.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'geography')
OUT = os.path.join(HERE, '..', 'data', 'geography.json')
SUBJECT = 'Geography for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['The Paper; Nature and Scope of Geography; the Earth in Space; Maps, GIS and Remote Sensing', 'The Earth: Interior, Rocks, Geological Time, Continental Drift, Plate Tectonics, Isostasy and Sea-Floor Spreading', 'Endogenic and Exogenic Forces; Folds, Faults and Mountain Building; Volcanism; Earthquakes', 'Weathering, Mass Wasting, the Geomorphic Cycle and Fluvial Landforms', 'Glacial, Periglacial, Arid, Coastal and Karst Landforms; Groundwater', 'Soils: Formation, Profiles, Classification and the Soils of Pakistan', 'The Atmosphere: Composition, Structure, Insolation, Heat Budget, Temperature, Lapse Rates and Inversion', 'Atmospheric Pressure, Winds and the General Circulation; Monsoon and Local Winds', 'Humidity, Condensation and Precipitation; Air Masses, Fronts and Cyclones; Climatic Classification and the Climate of Pakistan', 'Oceanography I: Origin and Relief of the Ocean Floor, Composition, Temperature, Salinity, Deposits and Coral Reefs', 'Oceanography II: Ocean Currents, Gyres, Waves and Tides', 'Environmental Change: Climate Change, Pollution, Hazards and the Vulnerability of Pakistan', 'Cultural Geography and Development: Culture, Diffusion, Language, Religion, Ethnicity, Conflict, Development and Trade', 'Economic Geography: Agriculture, Industry and Resources', 'Population Geography: Growth, Distribution, Structure, Transition, Migration and Food Security', 'Settlement and Urban Geography: Rural Settlements, Central Places, City Structure, Urbanisation and Urban Problems', 'Political, Tourism and Medical Geography']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked 24 Dec 2026: see the comment below each fix.
# Every key checked 24 Dec 2026: all right. Two stems made exact: convergent boundaries also have shallow earthquakes (the 2024 key
# 'divergent' holds only for boundaries with no deeper ones), and COVID-19 entered the WHO top three in 2020-21.
QFIX = {
    'Shallow earthquakes (under about 20 km) are mainly associated with:': {'q': 'Boundaries at which earthquakes are only shallow (under about 20 km), with no intermediate or deep ones, are:'},
    'The leading causes of death in the world in the WHO estimates are:': {'q': 'The leading causes of death in the world in the WHO estimates for 2019 are:'},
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
