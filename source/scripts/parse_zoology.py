"""Zoology for CSS (FPSC optional) from the owner's two Word files (25 Dec 2026):
inputs/zoology/notes.docx and inputs/zoology/mcqs.docx (sections I.. in FPSC syllabus order; [CSS year] tags for past questions).
Writes source/data/zoology.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'zoology')
OUT = os.path.join(HERE, '..', 'data', 'zoology.json')
SUBJECT = 'Zoology for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['The Paper; Animal Architecture, Taxonomy and Phylogeny', 'Protozoa: Animal-Like Protists', 'Porifera, Cnidaria and the Origin of Metazoa', 'Platyhelminthes and Nematodes', 'Annelids and Molluscs', 'Arthropods and Echinoderms', 'Hemichordates, Invertebrate Chordates and Fishes', 'Amphibians, Reptiles, Birds and Mammals', 'Chemical Basis of Life, the Cell and Tissues', 'Enzymes, Coenzymes and Energy Capture', 'Molecular Biology and Genetics', 'Evolution', 'Ecology, Biodiversity and the Environment', 'Form and Function I: Integument, Movement, Digestion, Blood, Circulation and Respiration', 'Form and Function II: Homeostasis, Nervous and Chemical Coordination and Behaviour']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Every key checked 25 Dec 2026: no errors. Two stems fixed: the author's note "(The printed options were unclear; reworded.)" is cut,
# and the smog question no longer calls Lahore's winter smog photochemical (it is dominated by fine particles).
QFIX = {
    'Why is countercurrent exchange in fish gills so efficient? (The printed options were unclear; reworded.)':
        {'q': 'Why is countercurrent exchange in fish gills so efficient?'},
    'Photochemical smog, such as that of Lahore in winter, contains mainly:': {'q': 'Photochemical smog contains mainly:', 'other': '',
        'why': 'Ozone and PAN form when nitrogen oxides and hydrocarbons from vehicles and industry react in sunlight. Lahore\'s winter smog also carries a heavy load of fine particles (PM₂.₅) from vehicles, industry and crop-residue fires trapped under temperature inversions, and these are the main threat to health. The classic London smog of 1952 was mainly sulphur dioxide and soot.'},
}
NOTE_FIX = {'The IUCN Red List (2024-2025) assesses over 160,000 species, of which more than 45,000 are threatened.': 'The IUCN Red List assesses well over 160,000 species; more than 50,000 were listed as threatened in its update of December 2026.'}   # checked 27 Dec 2026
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
