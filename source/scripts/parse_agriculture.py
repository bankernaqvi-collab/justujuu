"""Agriculture and Forestry for CSS (FPSC optional) from the owner's two Word files (25 Dec 2026):
inputs/agriculture/notes.docx and inputs/agriculture/mcqs.docx (sections I.. in FPSC syllabus order; [CSS year] tags for past questions).
Writes source/data/agriculture.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'agriculture')
OUT = os.path.join(HERE, '..', 'data', 'agriculture.json')
SUBJECT = 'Agriculture and Forestry for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['The Paper; Integrated Agriculture and the Natural Resource Base', 'Agriculture in the National Economy: Scenario, Challenges, Institutions, Policies, Rural Development and Land Reforms', 'Climate and Crop Growth; Farming Systems; Climate Change and Agriculture', 'Soils I: Formation, Profile, Texture, Structure, Soil Life and Biological Nitrogen Fixation', 'Soils II: Fertility, Plant Nutrients, Fertilisers and Integrated Plant Nutrient Management', 'Soil Erosion and Conservation, Waterlogging and Salinity; Water and Irrigation', 'Field Crops I: Wheat, Rice, Maize and Sugarcane', 'Field Crops II: Cotton, Oilseeds and Pulses', 'Genetic Improvement, Biotechnology, GM Crops and Seed Production Technology', 'Horticulture, Floriculture and Landscaping; Pests, Diseases and Integrated Pest Management', 'Livestock, Dairy, Poultry, Fisheries and Cottage Industries', 'Rainfed and Irrigated Agriculture; Mechanisation, Precision and Organic Agriculture', 'Forests, Rangelands and Wildlife: Importance; Forest Types and Statistics', 'Silviculture, Forest Management, Biometrics, Protection and Utilisation', 'Rangeland Management; Wildlife Management, Protected Areas and Ecotourism', 'Agroforestry, Social Forestry, Watershed Management, Climate Change, Forest Laws and Policies']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Every key checked 25 Dec 2026 (figures against the Economic Survey 2024-25, FAO FRA 2025, Ramsar and the laws named): no errors.
QFIX = {
}
NOTE_FIX = {   # exact substring of the notes HTML -> replacement
    'record temperatures of 51 °C and above in 2017 and 2024': 'a national record of 53.7 °C at Turbat in 2017, and readings above 50 °C in Sindh and Balochistan in May 2024',
}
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
