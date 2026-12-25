"""Applied Mathematics for CSS (FPSC optional) from the owner's two Word files (25 Dec 2026):
inputs/appliedmaths/notes.docx and inputs/appliedmaths/mcqs.docx (sections I.. in FPSC syllabus order; [CSS year] tags for past questions).
Writes source/data/appliedmaths.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P
import tempfile
import parse_physics as PHX   # its run() turns Word super/subscripts into text (x², e^(∫P dx)); imported first, our settings below override its own

P.INP = os.path.join(HERE, '..', 'inputs', 'appliedmaths')
OUT = os.path.join(HERE, '..', 'data', 'appliedmaths.json')
SUBJECT = 'Applied Mathematics for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['The Paper and Vector Algebra', 'Vector Differential Calculus', 'Line, Surface and Volume Integrals; the Theorems of Green, Stokes and Gauss', 'Statics: Forces, Moments, Couples and Equilibrium', 'Statics: Centre of Mass and Centre of Gravity', 'Dynamics: Laws of Motion, Rectilinear Motion, Simple Harmonic Motion and Projectiles', 'Dynamics: Components of Velocity and Acceleration, Central Forces and Planetary Orbits', 'First-Order Ordinary Differential Equations and Their Applications', 'Higher-Order Linear Differential Equations', 'Series Solutions; the Bessel and Legendre Equations', 'Fourier Series', 'Partial Differential Equations of the First and Second Order', 'Boundary Value Problems: the Wave, Heat and Laplace Equations', 'Numerical Methods I: Solution of Nonlinear Equations', 'Numerical Methods II: Linear Systems, Interpolation, Numerical Differentiation and Integration', 'Numerical Methods III: Numerical Solution of Ordinary Differential Equations']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Every key checked 25 Dec 2026 and every numerical recomputed (vectors, Green/Stokes/Gauss, statics, centroids incl. the paraboloid and
# cardioid surfaces, dynamics, ODE solutions by substitution, Fourier coefficients, PDE canonical form, bisection/Newton/secant roots,
# Gauss–Seidel, numerical derivatives and integrals, Euler/Heun/RK2): no errors. Questions that leaned on the one before them now carry
# their own data (tests shuffle questions); "as printed"/"as read" notes cut; the bomb-problem item gave no data and is left out.
QFIX = {
    'In the same square problem, the total moment about A is:': {'q': 'For forces P, 2P, 3P, 4P along AB, BC, CD, DA of a square of side a and 8√2 P along BD and AC, the total moment about A is:'},
    'The same shell fired straight up would rise:': {'q': 'A shell with muzzle velocity 1 mile/s (g = 32 ft/s², no air) fired straight up would rise:'},
    'In the same motion, the transverse acceleration at t = 1 is:': {'q': 'For r = at + bt² and θ = ct^(3/2), the transverse acceleration at t = 1 is:'},
    'The largest speed in that motion is:': {'q': 'For r = a cos nt i + b sin nt j (a > b), the largest speed is:'},
    'The series of that function at x = 0 converges to:': {'q': 'For f = x on (−π, 0) and π − x on (0, π), the Fourier series at x = 0 converges to:'},
    'That integral surface is:': {'q': 'The integral surface x² + y² − z² − 2x + 4z = 0 is:'},
    'With ξ = y − x and η = 4y − x, the canonical form of that equation is:': {'q': 'With ξ = y − x and η = 4y − x, the canonical form of 4u_xx + 5u_xy + u_yy + u_x + u_y = 2 is:'},
    'With u_x = 0 on x = 0 and x = a, the x-factors are:': {'q': 'For Laplace equation in a rectangle with u_x = 0 on x = 0 and x = a, the x-factors are:'},
    'In that problem, the constant term A₀ equals:': {'q': 'For Laplace equation in 0 < x < a, 0 < y < b with u_x = 0 on x = 0 and x = a, u = 0 on y = 0 and u = f(x) on y = b, the term A₀y/b of the solution has A₀ equal to:'},
    'The same method gives, at t = 2:': {'q': 'Euler method for y′ = 1 + y/t, y(1) = 2, h = 0.25 gives at t = 2:'},
    'The same method gives at t = 2:': {'q': 'Modified Euler for y′ = y − t² + 1, y(0) = 0.5, h = 0.5 gives at t = 2:'},
    'In that RK4 step, the first slope for v at (y, v) = (1, 0) is:': {'q': 'For y″ − 0.1(1 − y²)y′ + y = 0 written as y′ = v, v′ = 0.1(1 − y²)v − y, the first RK4 slope for v at (y, v) = (1, 0) is:'},
    'In the papers, “modified Euler” follows the convention of:': {'q': 'In CSS Applied Mathematics papers, “modified Euler” follows the convention of:'},
    "For u_xx = (1/2)u_tt as printed, the wave speed c in the d'Alembert formula is:": {'q': "For u_xx = (1/2)u_tt, the wave speed c in the d'Alembert formula is:"},
    'The real root of 4x + cos x + 2 = 0 (as read) is:': {'q': 'The real root of 4x + cos x + 2 = 0 is:'},
    'The system 3x₁ − x₂ + x₃ = −1, −x₁ + 3x₂ − x₃ = 7, x₁ + x₂ − 3x₃ = −7 (as read) has solution:': {'q': 'The system 3x₁ − x₂ + x₃ = −1, −x₁ + 3x₂ − x₃ = 7, x₁ + x₂ − 3x₃ = −7 has solution:'},
    'For 3x₁ + 4x₂ − x₃ = 8, 5x₁ + 3x₂ + 2x₃ = 17, −x₁ + x₂ − 3x₃ = −8 in the printed order, Gauss–Seidel:': {'q': 'For 3x₁ + 4x₂ − x₃ = 8, 5x₁ + 3x₂ + 2x₃ = 17, −x₁ + x₂ − 3x₃ = −8, taken in this order without rearranging, Gauss–Seidel:'},
}
NOTE_FIX = {}
PREP_FIX = [
]
EX_ADD = {}
DROP = {
    'In the bomb problem, K = h + ga²/(2v0²) and the release height Y satisfies:',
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
