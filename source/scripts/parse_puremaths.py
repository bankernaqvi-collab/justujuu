"""Pure Mathematics for CSS (FPSC optional) from the owner's two Word files (25 Dec 2026):
inputs/puremaths/notes.docx and inputs/puremaths/mcqs.docx (sections I.. in FPSC syllabus order; [CSS year] tags for past questions).
Writes source/data/puremaths.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P
import tempfile
import parse_physics as PHX   # its run() turns Word super/subscripts into text (x², e^(∫P dx)); imported first, our settings below override its own

P.INP = os.path.join(HERE, '..', 'inputs', 'puremaths')
OUT = os.path.join(HERE, '..', 'data', 'puremaths.json')
SUBJECT = 'Pure Mathematics for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['The Paper; Groups, Subgroups and Lagrange Theorem', 'Cyclic, Normal and Quotient Groups; Homomorphisms and Isomorphism Theorems; Automorphisms and Conjugacy', 'Rings, Integral Domains and Fields', 'Vector Spaces: Subspaces, Linear Independence, Basis and Dimension', 'Matrices, Determinants, Linear Transformations and Systems of Equations', 'Real Numbers, Sequences, Limits and Continuity', 'Differentiation, Mean Value Theorems, Taylor Series and Indeterminate Forms', 'Integration: Techniques, Definite and Improper Integrals, Areas, Beta and Gamma Functions', 'Functions of Several Variables: Partial Derivatives, Extrema and Multiple Integrals', 'Plane Analytic Geometry: Conic Sections, Polar Coordinates and Curve Tracing', 'Three-Dimensional Geometry: Coordinates, Lines, Planes, Spheres and Quadric Surfaces', 'Complex Numbers, De Moivre Theorem and Analytic Functions', 'Complex Integration: Cauchy Theorem, Integral Formula, Series, Singularities and Residues', 'Fourier Series and Fourier Transforms; Green Theorem']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Every key checked 25 Dec 2026 and every numerical recomputed (group orders, areas, Beta function, extrema, conics, the 2026 sphere,
# residues, Green 1/30): no errors. The 2024 system is written out from FPSC's paper (assets/files/css-papers/pure-mathematics-2024.pdf);
# three questions about papers the site does not hold (2026 Q.2(b), SCE 2023 Q.2(b) and Q.4(a)) gave no data and are left out;
# the reversed-integral options are written in words because their limits were superscripts.
QFIX = {
    'For the 2024 system with parameter a, there are infinitely many solutions when a equals:':
        {'q': 'For the system x + 2y − 3z = 4, 3x − y + 5z = 2, 4x + y + (a² − 14)z = a + 2, there are infinitely many solutions when a equals:'},
    'With the order reversed, ∫₀²∫₀^(√x) f dy dx becomes:':
        {'q': 'With the order reversed, ∫₀²∫₀^(√x) f dy dx becomes ∫∫ f dx dy with the limits:',
         'o': ['y from 0 to √2, x from 0 to y²', 'y from 0 to √2, x from y² to 2', 'y from 0 to 2, x from 0 to y²', 'None of these'], 'a': 1},
    'The printed u = eˣ(x sin y − y cos y) is:': {'q': 'The function u = eˣ(x sin y − y cos y) is:'},
}
NOTE_FIX = {}
PREP_FIX = [
]
EX_ADD = {}
DROP = {
    'In the 2026 advertisement budget problem solved by Gauss–Jordan elimination, the value of the third unknown t was:',
    'The homogeneous system of SCE 2023 Q.2(b) has non-trivial solutions for λ equal to:',
    'In the SCE 2023 continuity question, the constants that made the function continuous were:',
}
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
    tmp = os.path.join(tempfile.mkdtemp(), 'mcqs.docx')
    log = PHX.run(os.path.join(P.INP, 'mcqs.docx'), tmp)
    P.MCQ_FILE = tmp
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
