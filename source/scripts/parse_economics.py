"""Economics for CSS (FPSC optional Group I, two papers, 200 marks) from the owner's two Word files (17 Dec 2026):
inputs/economics/notes.docx (the 16 FPSC syllabus topics, headings "Paper I, I. Micro Economics" ... "Paper II, X. Major Issues in
the Economy of Pakistan") and inputs/economics/mcqs.docx (692 MCQs, 113 from past CSS papers with [CSS year] tags).
Sub- and superscripts in the MCQ file are turned into plain text the same way as parse_chemistry.py (digits and signs as Unicode).
Writes source/data/economics.json: {subject, guide, topics: [{num, paper, name, notes, qs}]}. Reuses the converters of parse_polsci.py.
Run: python3 -I source/scripts/parse_economics.py"""
import os, re, sys, json, tempfile
import docx
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'economics')
OUT = os.path.join(HERE, '..', 'data', 'economics.json')
SUBJECT = 'Economics for CSS'
TOPICS = [('I', 'I', 'Microeconomics'), ('I', 'II', 'Macroeconomics'), ('I', 'III', 'Money and Banking'), ('I', 'IV', 'Public Finance'),
          ('I', 'V', 'International Trade'), ('I', 'VI', 'Economic Development'),
          ('II', 'I', 'Definition and Measurement of Development'), ('II', 'II', 'Planning Experience of Pakistan'),
          ('II', 'III', 'Agricultural Development in Pakistan'), ('II', 'IV', 'Industrial Development in Pakistan'),
          ('II', 'V', 'Role of Foreign Trade and Aid in Economic Development'), ('II', 'VI', 'Privatization, Denationalization and Deregulation'),
          ('II', 'VII', 'Interest-Free Banking in Pakistan'), ('II', 'VIII', 'Energy Policy of Pakistan'),
          ('II', 'IX', 'Social Sector Development in Pakistan'), ('II', 'X', 'Major Issues in the Economy of Pakistan')]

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
# Checked by search 17 Dec 2026: fiscal deficit FY26 2.6% of GDP (Rs3,313bn) and primary surplus 2.9% (Finance Ministry, Aug 2026);
# remittances FY26 $41.6bn (SBP); LFS 2024-25 unemployment 7.1%, youth 12.9%, female 10.5% (PBS); poverty 2024-25 28.9%, rural 36.2,
# urban 17.4, Balochistan 47.0, Punjab 23.3, Gini 32.7 (Economic Survey 2025-26); total debt and liabilities Rs98.88tr Sept 2026 (SBP);
# Islamic banking Sept 2026 assets Rs17.3tr, deposits 13.2tr, financing 6.1tr, 8,422 branches, 25.8% of assets (SBP bulletin);
# 17 Dec 2026 (owner's statistics sheet of Nov 2026, checked): the current account was revised to a $391m deficit (Finance Division,
# Monthly Economic Update Oct 2026); net FDI is $1,636.8m (SBP summary, FY26 provisional, −34%): the earlier 'revised to $1.08bn' was
# wrong and is undone; LSM 5.01% in the October 2026 revision of the national accounts.
# IMF fourth EFF review completed 11 Dec 2026. Changed: the FY26 current account (SBP reported a $139m deficit on 17 July 2026; the
# file's second question said $0.65bn), FDI (first reported $1.6bn, down 34%; revised to about $1.08bn, down 49%), public debt (68.3% of
# GDP in FY26 per Finance Ministry data, not 68.5/68.6), LSM (PBS full year FY26 4.98%; 6.5% was July–March). Also matched: agriculture
# 2.89%, wheat 29.61 Mt, cotton 7.05m bales, per capita $1,901 (Economic Survey 2025-26).
CA = 'A small deficit (about $0.4 billion)'
CA_WHY = 'First reported by the SBP at $139 million in July 2026, the full-year deficit was revised to $391 million (Finance Division, October 2026), after a surplus of $1.84 billion in FY2025.'
QFIX = {   # question text -> fields to change (after fact-checking)
    'The current account of Pakistan in FY2026 showed:': {'o': ['Exact balance', 'A deficit of $17 billion', 'A surplus of $1.84 billion', CA],
        'atext': CA, 'why': CA_WHY, 'other': 'Record remittances of $41.6 billion covered most of the trade gap.'},
    'The current account balance of Pakistan in FY2026 was:': {'o': ['A surplus of $1.8 billion', CA, 'A deficit of $17 billion', 'Exactly zero'],
        'atext': CA, 'why': CA_WHY, 'other': 'Remittances financed most of the trade gap.'},
    'FDI inflows to Pakistan remain low due to:': {'why': 'Net FDI fell 34 percent in FY2026, to $1.64 billion from $2.48 billion (SBP), as inflows fell and outflows rose.',
        'other': 'Energy costs and tax disputes add to the problem.'},
    'The largest source of FDI in Pakistan in FY2026 was:': {'why': 'China remained the largest source, mainly through investment in power projects.', 'other': 'Total net FDI fell 34 percent to $1.64 billion (SBP).'},
    'Public debt of Pakistan in FY2026 was about:': {'o': ['35 percent of GDP', '68 percent of GDP', '120 percent of GDP', '100 percent of GDP'], 'atext': '68 percent of GDP',
        'why': 'Gross public debt was about 68.3 percent of GDP at the end of FY2026, down from 75.2 percent in FY2023.', 'other': '(CSS 2017 descriptive) Interest is the largest federal expense.'},
    'Gross public debt of Pakistan in 2026 was about what share of GDP?': {'o': ['68 percent', '55 percent', '90 percent', '40 percent'], 'atext': '68 percent',
        'why': 'About 68.3 percent of GDP at the end of FY2026, down from 75.2 percent in FY2023.', 'other': 'Interest is the largest expenditure.'},
    'Large-scale manufacturing grew in FY2026 by about:': {'o': ['10 percent', '3.7 percent', '1.5 percent', '5 percent'], 'atext': '5 percent',
        'why': 'The revised national accounts (PBS, October 2026) put full-year growth at 5.01 percent, after a contraction of 0.69 percent in FY2025; the Economic Survey had reported 6.5 percent for July–March.',
        'other': 'Manufacturing as a whole grew 6.6 percent in the Survey estimate.'},
    'Industrial growth of Pakistan in FY2022-23 was:': {'other': 'Industry recovered later; LSM grew about 5 percent in FY2026.'},
}
NOTE_FIX = {   # exact substring in notes HTML -> replacement (all occurrences; longer strings first)
    'the current account ended with a small deficit of <strong>$649 million</strong> (a surplus the year before)':
        'the current account ended with a small deficit, first reported at $139 million and revised to <strong>$391 million</strong> (a surplus the year before; $649 million was the deficit of June alone)',
    'current account deficit <strong>$649 million</strong>': 'current account deficit <strong>$391 million</strong> (revised; first reported at $139 million)',
    'CAD $649 million': 'CAD $391 million (revised)',
    '−$0.65 billion': '−$0.39 billion (revised)',
    '(about 0.1 percent of GDP)': '(under 0.1 percent of GDP)',
    'Net FDI fell 34 percent to <strong>$1.6 billion</strong> in FY2026, under 0.5 percent of GDP; China remained the largest source ($862 million), mainly in power.':
        'Net FDI fell 34 percent to <strong>$1.64 billion</strong> in FY2026 (SBP), under 0.5 percent of GDP; China remained the largest source, mainly in power.',
    'Net FDI fell 34 percent to <strong>$1.6 billion</strong>.': 'Net FDI fell 34 percent to <strong>$1.64 billion</strong>.',
    'FDI $1.6 bn (−34 percent); China $862 m;': 'FDI $1.64 bn (−34 percent); China the largest source;',
    '<th>$1.6 billion</th>\n<th>−34 percent</th>': '<th>$1.64 billion</th>\n<th>−34 percent</th>',
    'FDI <strong>$1.6 billion</strong>': 'FDI <strong>$1.64 billion</strong>',
    'FDI $1.6 billion': 'FDI $1.64 billion',
    'current account deficit of $139 million</strong>': 'current account deficit of $391 million</strong> (revised; first reported at $139 million)',
    '2026: current account deficit $139 million;': '2026: current account deficit $391 million (revised);',
    'current account deficit of $139 million, its finance': 'current account deficit of $391 million (revised), its finance',
    '68.5 percent': '68.3 percent', '68.6 percent': '68.3 percent',
    # LSM: 6.5 percent was July–March in the Economic Survey; PBS put the full year (July–June 2025-26) at 4.98 percent
    'and LSM <strong>6.5 percent</strong> in FY2026': 'and LSM about <strong>5 percent</strong> in FY2026 (5.01 percent in the revised full-year data; 6.5 percent in July–March)',
    '<strong>LSM grew 6.5 percent</strong>': '<strong>LSM grew about 5 percent</strong> (5.01 percent in the revised full-year data; 6.5 percent in July–March)',
    'FY2026: LSM +6.5 percent;': 'FY2026: LSM about +5 percent (+6.5 in July–March);',
    # third edition (27 Dec 2026): the same figures in its own words, and the fiscal deficit put in the wrong year
    'large-scale manufacturing growth 6.1%': 'large-scale manufacturing growth about 5% (5.01% in the revised full-year data)',
    '<strong>LSM grew 6.1%</strong> in FY26 (July to March, Survey 2025-26)': '<strong>LSM grew about 5%</strong> in FY26 (5.01% in the revised full-year data)',
    'LSM 6.1% in July to March FY26': 'LSM about 5% in FY26 (revised)',
    '(debt-to-GDP 68.5% in 2025-26 by the Survey)': '(public debt about 68.3% of GDP in 2025-26)',
    '(68.5% in 2025-26 by the Economic Survey)': '(68.3% in 2025-26)',
    '<strong>current account ended FY26 with a deficit of $139 million</strong> after': '<strong>current account ended FY26 with a deficit of $391 million</strong> (revised; first reported at $139 million) after',
    'FDI fell to about $1.6bn.': 'Net FDI fell 34% to about $1.64bn (SBP).',
    '(3.18% in 2024-25, revised; −0.2% in 2022-23)': '(−0.2% in 2022-23; the revised national accounts of 19 October 2026 give 3.65% for 2025-26 and 3.11% for 2024-25, Rs126.36 trillion, US$450.4 billion and US$1,896 per head)',
    'GDP growth 3.7% in FY26 (provisional)': 'GDP growth 3.65% in FY26 (revised, October 2026)',
    '(the fiscal deficit fell to about 2.6% of GDP in 2024-25 and was reported at about 0.7% of GDP in the period covered by the Survey 2025-26; the budget 2026-27 targets 3.6%)':
        '(the fiscal deficit fell from about 5.4% of GDP in 2024-25 to about 2.6% in 2025-26, with a primary surplus of about 2.9%; the budget 2026-27 targets 3.6%)',
    'The deficit figure of about 0.7% of GDP reported with the Survey 2025-26 appears to cover part of the year; check the final figure.': 'The fiscal deficit of 2025-26 is the Finance Ministry’s full-year figure (August 2026).',
}
TEXTFIX = {}   # broken sub/superscript runs: substring -> replacement in stems, options and explanations
EXFIX = {}   # slips in explanations: substring -> replacement
P.QFIX = QFIX
P.NOTE_FIX = NOTE_FIX
LOCAL = re.compile(r'\b(CSS|FPSC|syllabus|the paper|examiner)\b', re.I)

# Third edition of the notes (owner, 27 Dec 2026): 18 chapters "I. ..." to "XVIII. ..." instead of the 16 FPSC headings. econ3() maps
# them onto the 16 topics before the notes are split, so the questions and page addresses stay as they are: several chapters join one
# topic (micro I-V, macro VI-VII), and chapters XV, XVII and XVIII are divided by their numbered sections among the Paper II headings.
_E3 = {  # topic heading (as topic_of reads it) -> list of (chapter numeral, sections or None for the whole chapter)
 'Paper I, I. Microeconomics': [('I', None), ('II', None), ('III', None), ('IV', None), ('V', None)],
 'Paper I, II. Macroeconomics': [('VI', None), ('VII', None)],
 'Paper I, III. Money and Banking': [('VIII', None)], 'Paper I, IV. Public Finance': [('IX', None)],
 'Paper I, V. International Trade': [('X', None)], 'Paper I, VI. Economic Development': [('XI', None)],
 'Paper II, I. Definition and Measurement of Development': [('XII', None)], 'Paper II, II. Planning Experience of Pakistan': [('XIII', None)],
 'Paper II, III. Agricultural Development in Pakistan': [('XIV', None)],
 'Paper II, IV. Industrial Development in Pakistan': [('XV', ['head', 'Introduction', 'Central Points', '1', '2', '3', '4', '6', '7', '9', '10', '11', 'Past'])],
 'Paper II, V. Role of Foreign Trade and Aid in Economic Development': [('XVI', None)],
 'Paper II, VI. Privatization, Denationalization and Deregulation': [('XV', ['5', '8'])],
 'Paper II, VII. Interest-Free Banking in Pakistan': [('XVII', ['5', '9', '10'])],
 'Paper II, VIII. Energy Policy of Pakistan': [('XVIII', ['1', '2', '3', '4', '11', '12'])],
 'Paper II, IX. Social Sector Development in Pakistan': [('XVIII', ['5', '13'])],
 'Paper II, X. Major Issues in the Economy of Pakistan': [('XVIII', ['head', 'Introduction', 'Central Points', '6', '7', '8', '9', '10', '14', '15', 'Past']),
                                                          ('XVII', ['head', 'Introduction', 'Central Points', '1', '2', '3', '4', '6', '7', '8', '11', 'Past'])],
}
def econ3(h):
    if re.search(r'<h1[^>]*>Paper I, I\.', h): return h          # the second edition already uses the FPSC headings
    first = h.find('<h1'); pre, body = h[:first], h[first:]
    chaps = {}
    for m in re.finditer(r'<h1[^>]*>(.*?)</h1>(.*?)(?=<h1|\Z)', body, re.S):
        title = re.sub(r'<[^>]+>', '', m.group(1)).strip(); num = title.split('.')[0]
        secs = [('head', '')]
        for part in re.split(r'(?=<h3)', m.group(2)):
            hm = re.match(r'<h3[^>]*>(.*?)</h3>', part, re.S)
            if not hm: secs[0] = ('head', secs[0][1] + part); continue
            t = re.sub(r'<[^>]+>', '', hm.group(1)).strip()
            key = t.split('.')[0] if re.match(r'\d+\.', t) else ('Past' if t.startswith('Past') else t)
            secs.append((key, part))
        chaps[num] = (re.sub(r'^[IVX]+\.\s*', '', title), secs)
    used = set(); out = pre
    for head, parts in _E3.items():
        out += f'<h1>{head}</h1>'
        many = len(parts) > 1
        for num, want in parts:
            title, secs = chaps[num]
            for k, html_ in secs:
                if want is not None and k not in want: continue
                if k == 'head' and many: html_ = re.sub(r'<h2[^>]*>.*?</h2>', f'<h2>{title}</h2>', html_, count=1, flags=re.S)
                elif k == 'head' and want is None: pass
                out += html_; used.add((num, k))
            if want is not None and 'head' not in want and not many:
                out = out.replace(f'<h1>{head}</h1>', f'<h1>{head}</h1><p class="note">From the chapter “{title}”.</p>', 1)
    left = [(n, k) for n, (_, secs) in chaps.items() for k, _ in secs if (n, k) not in used and k != 'head']
    if left: print('WARNING: econ3: sections not placed:', left)
    return h if not chaps else out
P.PREP_HTML = econ3

# Four Paper II headings are shorter in the third edition than in the second: their second-edition notes (kept in
# data/economics_ed2_keep.json) come first, and the third edition's sections follow under their own heading.
KEEP2 = os.path.join(HERE, '..', 'data', 'economics_ed2_keep.json')
def keep2(nt):
    if not os.path.exists(KEEP2): return nt
    k = json.load(open(KEEP2, encoding='utf-8'))
    for i, (_, _, name) in enumerate(TOPICS):
        if name in k and nt.get(i):
            new = re.sub(r'^<nav class="toc">.*?</nav>', '', nt[i], flags=re.S).replace('<p class="note">From the chapter', '<p class="note">These sections come from the chapter')
            new = re.sub(r'<h2 id="sources">Sources and notes</h2><ol class="fns">.*$', '', new, flags=re.S)   # footnote numbers would clash
            new = re.sub(r'<sup><a href="#fn\d+" id="fr\d+">\d+</a></sup>', '', new)
            nt[i] = k[name] + '<h2 id="more-third-edition">More on this heading (third edition of the notes)</h2>' + new
    return nt
def notes_only():
    d = json.load(open(OUT, encoding='utf-8')); _, nt = P.notes(); nt = keep2(nt)
    for i, t in enumerate(d['topics']):
        if nt.get(i): t['notes'] = nt[i]
    json.dump(d, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('economics notes:', ', '.join(f"{len(t['notes']) // 1000}k" for t in d['topics']))

def main():
    if '--notes-only' in sys.argv: return notes_only()
    tmp = os.path.join(tempfile.mkdtemp(), 'mcqs.docx')
    run(os.path.join(P.INP, 'mcqs.docx'), tmp)
    P.MCQ_FILE = tmp
    qs = P.mcqs()
    guide, nt = P.notes(); nt = keep2(nt)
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
    print('economics:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['paper']}.{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
