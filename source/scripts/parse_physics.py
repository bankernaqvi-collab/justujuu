#!/usr/bin/env python3
"""Physics for CSS (FPSC optional Group III, two papers, 200 marks) from the owner's two Word files (15 Dec 2026):
inputs/physics/notes.docx (the 8 FPSC syllabus topics, headings "Paper I, I. Mechanics" ... "Paper II, IV. Nuclear Physics")
and inputs/physics/mcqs.docx (342 MCQs, 101 from past CSS papers with [CSS year] tags).
Sub- and superscripts in the MCQ file are formatting (v<sub>0</sub>), which the site shows as plain text, so they are turned
into Unicode characters where all of them exist (p₀, x², λₘₐₓ) and otherwise written inline (Tc, VCE) or as ^(...) for exponents.
Writes source/data/physics.json: {subject, guide, topics: [{num, paper, name, notes, qs}]}. Reuses the converters of parse_polsci.py.
Run: python3 -I source/scripts/parse_physics.py"""
import os, re, sys, json, tempfile
import docx
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'physics')
OUT = os.path.join(HERE, '..', 'data', 'physics.json')
SUBJECT = 'Physics for CSS'
TOPICS = [('I', 'I', 'Mechanics'), ('I', 'II', 'Fluid Mechanics'), ('I', 'III', 'Waves and Oscillations, Optics'),
          ('I', 'IV', 'Heat and Thermodynamics'), ('II', 'I', 'Electricity and Magnetism'), ('II', 'II', 'Modern and Quantum Physics'),
          ('II', 'III', 'Solid State Physics'), ('II', 'IV', 'Nuclear Physics')]

def topic_of(h1):
    m = re.match(r'Paper (I|II), ([IVX]+)\.\s', h1.strip())
    if not m: return None
    for i, (p, n, _) in enumerate(TOPICS):
        if (p, n) == m.groups(): return i
    return None

P.TOPICS = [(n, n, '') for _, _, n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)

# ---- sub/superscripts in the MCQ file ----
SUB = dict(zip('0123456789+−=()aehijklmnoprstuvxβγρφχ', '₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓᵦᵧᵨᵩᵪ'))
SUP = dict(zip('0123456789+−=()abcdefghijklmnoprstuvwxyzABDEGHIJKLMNOPRTUVWβγδθφχ', '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ᵃᵇᶜᵈᵉᶠᵍʰⁱʲᵏˡᵐⁿᵒᵖʳˢᵗᵘᵛʷˣʸᶻᴬᴮᴰᴱᴳᴴᴵᴶᴷᴸᴹᴺᴼᴾᴿᵀᵁⱽᵂᵝᵞᵟᶿᵠᵡ'))
def conv(t, kind):
    m = SUB if kind == 'sub' else SUP
    if all(c in m for c in t): return ''.join(m[c] for c in t)
    if kind == 'sub': return t if len(t) < 2 or '/' not in t else '_(' + t + ')'
    return '^' + t if re.fullmatch(r'[\w.]+', t) else '^(' + t + ')'
def fix_par(p, log):
    runs, groups = p.runs, []
    for r in runs:
        k = 'sup' if r.font.superscript else 'sub' if r.font.subscript else None
        if groups and groups[-1][0] == k and k: groups[-1][1].append(r)
        else: groups.append([k, [r]])
    ch = False
    plain_sub = any(k == 'sub' and not all(c in SUB for c in ''.join(r.text for r in rs)) for k, rs in groups)
    for k, rs in groups:
        if not k: continue
        t = ''.join(r.text for r in rs)
        new = t if (k == 'sub' and plain_sub and not t.isdigit()) else conv(t, k)
        rs[0].text = new
        for r in rs[1:]: r.text = ''
        for r in rs: r.font.superscript = None; r.font.subscript = None
        ch = True
        if new.startswith(('^', '_(')): log.append((t, new))
    return ch
def run(src, dst):
    d = docx.Document(src); log = []
    for p in d.paragraphs:
        fix_par(p, log)
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs: fix_par(p, log)
    d.save(dst); return log

# Checked 15 Dec 2026: every worked numerical in the MCQ file was recomputed (all right); Pakistan's nuclear power checked by search:
# KANUPP-1 shut down 1 Aug 2021 (WNA), six reactors of 3,530 MW (Economic Survey 2025-26), C-5 Hualong One 1,200 MW due Sept 2030
# (dome placed Nov 2026). The notes' "18.5 percent of the grid in 2025" had no source: WNISR 2026 gives a record 22.5 TWh in 2025,
# the Economic Survey 17.7% of generation in FY2025, the PM 16.6% (Nov 2026), so it now says "about one-sixth" (NOTE_FIX).
# Two past-paper items reworded: the coaxial-coil stem now names P and Q; the Bohr-model options no longer have two near-identical choices.
QFIX = {   # question text -> fields to change (after fact-checking)
    'Two coaxial coils carry equal currents in the same direction and are pushed toward each other. The currents:':
        {'q': 'Two coaxial coils, P and Q, carry equal currents in the same direction and are pushed toward each other. The currents:'},
    'The Bohr model of the atom is based on:':
        {'o': ['Classical theory alone', 'Einstein\'s special relativity', 'Planck\'s quantum theory alone', 'Both classical theory and Planck\'s quantum theory'], 'a': 3},
}
NOTE_FIX = {   # exact substring in notes HTML -> replacement
    'In 2025 the nuclear plants supplied about 18.5 percent of the electricity of the national grid.':
        'In 2025 they produced a record 22.5 TWh, about one-sixth of the electricity generated for the grid, although rooftop solar overtook nuclear output in the same year.',
}
EXFIX = {'e^(−E_{g)/2kT}': 'e^(−Eg/2kT)'}   # slips in explanations: substring -> replacement
P.QFIX = QFIX
P.NOTE_FIX = NOTE_FIX
# questions about the CSS paper itself: never borrowed by other exams
LOCAL = re.compile(r'\b(CSS|FPSC|syllabus|the paper|examiner)\b', re.I)

def main():
    tmp = os.path.join(tempfile.mkdtemp(), 'mcqs.docx')
    run(os.path.join(P.INP, 'mcqs.docx'), tmp)
    P.MCQ_FILE = tmp
    qs = P.mcqs()
    guide, nt = P.notes()
    alln = ''.join(nt.values())
    for k, v in NOTE_FIX.items():
        if v not in alln: print('WARNING: NOTE_FIX not applied:', k[:70])
    for k in QFIX:
        if not any(q['q'] == k for v in qs.values() for q in v): print('WARNING: QFIX matches nothing:', k[:70])
    topics, used = [], set()
    for i, (paper, num, name) in enumerate(TOPICS):
        items = []
        for q in qs.get(i, []):
            q.update(QFIX.get(q['q'], {}))
            ex, seen = [], set()
            for sent in re.split(r'(?<=[.!?])\s+', q['why'] + ' ' + q['other']):
                k = sent.strip().lower()
                if k and k not in seen: seen.add(k); ex.append(sent.strip())
            ex = ' '.join(ex)
            for k, v in EXFIX.items():
                if k in ex: ex = ex.replace(k, v); used.add(k)
            it = {'q': q['q'], 'o': q['o'], 'a': q['a'], 'ex': ex}
            if q['src']: it['src'] = P.src_label(q['src'])
            if LOCAL.search(q['q']): it['local'] = True
            items.append(it)
        topics.append({'num': num, 'paper': paper, 'name': name, 'notes': nt.get(i, ''), 'qs': items})
    for k in EXFIX:
        if k not in used: print('WARNING: EXFIX not applied:', k)
    json.dump({'subject': SUBJECT, 'guide': guide, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('physics:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['paper']}.{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
