#!/usr/bin/env python3
"""Chemistry for CSS (FPSC optional Group II, two papers, 200 marks) from the owner's two Word files (15 Dec 2026):
inputs/chemistry/notes.docx (the 20 FPSC syllabus topics, headings "Paper I, I. Atomic Structure and Quantum Chemistry" ...
"Paper II, X. Chemical Industries") and inputs/chemistry/mcqs.docx (861 MCQs, 134 from past CSS papers with [CSS year] tags).
Sub- and superscripts in the MCQ file are formatting (H<sub>2</sub>O), which the site shows as plain text, so they are turned
into Unicode characters where all of them exist (H₂O, Fe³⁺) and otherwise written inline or as ^(...) (same code as parse_physics.py).
Writes source/data/chemistry.json: {subject, guide, topics: [{num, paper, name, notes, qs}]}. Reuses the converters of parse_polsci.py.
Run: python3 -I source/scripts/parse_chemistry.py"""
import os, re, sys, json, tempfile
import docx
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'chemistry')
OUT = os.path.join(HERE, '..', 'data', 'chemistry.json')
SUBJECT = 'Chemistry for CSS'
TOPICS = [('I', 'I', 'Atomic Structure and Quantum Chemistry'), ('I', 'II', 'Electrochemistry'), ('I', 'III', 'Thermodynamics'),
          ('I', 'IV', 'Chemical Kinetics'), ('I', 'V', 'Surface Chemistry and Catalysis'), ('I', 'VI', 'Fundamentals of Chemometrics'),
          ('I', 'VII', 'Separation Methods'), ('I', 'VIII', 'Basic Inorganic Chemistry'), ('I', 'IX', 'Acids and Bases'),
          ('I', 'X', 'Chemistry of d- and f-Block Elements'),
          ('II', 'I', 'Basic Concepts of Organic Chemistry'), ('II', 'II', 'Saturated and Unsaturated Hydrocarbons'), ('II', 'III', 'Aromatic Compounds'),
          ('II', 'IV', 'Functional Groups'), ('II', 'V', 'Aliphatic Nucleophilic Substitution and Elimination'), ('II', 'VI', 'Stereochemistry'),
          ('II', 'VII', 'Organic Spectroscopy'), ('II', 'VIII', 'Biomolecules'), ('II', 'IX', 'Metabolism'), ('II', 'X', 'Chemical Industries')]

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
# Chemistry: letter subscripts stay inline (Ka, Kb, Kw, Ksp: Unicode has no subscript b, w or c), so the same symbol reads the same everywhere;
# digits and charges still become Unicode (H₂SO₄, Fe³⁺).
SUB = {k: v for k, v in SUB.items() if k in '0123456789+−=()'}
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

# Checked 15 Dec 2026: every numerical answer recomputed (all right); Pakistan's industries by search: cement FY2024-25 46.2 Mt
# (local 37.0, export 9.2; APCMA, July 2025), urea capacity about 7 Mt and demand 6.5-7 Mt (Ministry of National Food Security, March 2026),
# FFC/Engro/Fatima/FFBL capacities, the 717,000-tonne Thar coal urea plant, PSMA's 7.7 Mt of sugar in 2025-26. One update: the notes and
# one explanation gave only the first four months of 2025-26 for cement; the full year is now known (50.5 Mt, local 41.5, export 9.0; APCMA, July 2026).
QFIX = {   # question text -> fields to change (after fact-checking)
    "Pakistan's total cement despatches in FY 2024-25 were about:": {'why': 'About 37 Mt were sold locally and 9 Mt exported (APCMA).',
         'other': 'Local demand fell for a second year; in 2025-26 despatches recovered to about 50.5 Mt.'},
}
NOTE_FIX = {   # exact substring in notes HTML -> replacement
    'Demand then recovered: despatches in the first four months of 2025-26 were <strong>17.3 Mt</strong>, about 15 percent above the same period of the year before.':
        'Demand then recovered: in 2025-26 total despatches rose about 7 percent to <strong>50.5 Mt</strong>, as local sales grew 9.5 percent to 41.5 Mt and exports eased to 9.0 Mt (APCMA, July 2026).',
}
TEXTFIX = {'E_{a)/RT}': 'Ea/RT)'}   # broken sub/superscript runs: substring -> replacement in stems, options and explanations
EXFIX = {}   # slips in explanations: substring -> replacement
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
            for k, v in TEXTFIX.items():
                if k in ex or k in q['q'] or any(k in o for o in q['o']):
                    ex = ex.replace(k, v); q['q'] = q['q'].replace(k, v); q['o'] = [o.replace(k, v) for o in q['o']]; used.add(k)
            for k, v in EXFIX.items():
                if k in ex: ex = ex.replace(k, v); used.add(k)
            it = {'q': q['q'], 'o': q['o'], 'a': q['a'], 'ex': ex}
            if q['src']: it['src'] = P.src_label(q['src'])
            if LOCAL.search(q['q']): it['local'] = True
            items.append(it)
        topics.append({'num': num, 'paper': paper, 'name': name, 'notes': nt.get(i, ''), 'qs': items})
    for k in list(EXFIX) + list(TEXTFIX):
        if k not in used: print('WARNING: EXFIX not applied:', k)
    json.dump({'subject': SUBJECT, 'guide': guide, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('chemistry:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['paper']}.{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
