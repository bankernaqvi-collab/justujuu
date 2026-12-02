"""LAW-GAT material (HEC Law Graduate Assessment Test) -> source/data/gat.json

Usage: python3 parse_gat.py <inputs/gat dir> <out gat.json>
Inputs: bank2000.docx (2,000-MCQ bank, 7 parts with answer keys and legal references), past.docx (past-paper revision bank,
grouped by reported sitting), and six study-notes files (constitution, jurisprudence, cpc, criminal, evidence, ethics).
"""
import json, os, re, sys, subprocess
from bs4 import BeautifulSoup

INP, OUT = sys.argv[1], sys.argv[2]
def plain(f): return subprocess.run(['pandoc', os.path.join(INP, f), '-t', 'plain', '--wrap=none'], capture_output=True, text=True, check=True).stdout

# ---------------------------------------------------------------- helpers
QSTART = re.compile(r'^\s*(\d{1,3})\.\s+(\S.*)$')
OPTLINE = re.compile(r'^\s*A\.\s')
def split_opts(s):
    """'A. x B. y C. z D. w' (any line breaks) -> [x, y, z, w], searching the letters in order."""
    s = ' ' + re.sub(r'\s+', ' ', s).strip()
    pos, out = [], []
    start = 0
    for L in 'ABCD':
        m = re.compile(r'(?:^|\s)' + L + r'\.\s').search(s, start)
        if not m: return None
        pos.append((m.start(), m.end())); start = m.end()
    for k, (a, b) in enumerate(pos):
        out.append(s[b:pos[k + 1][0] if k < 3 else len(s)].strip())
    return out if all(out) else None

KEYENT = re.compile(r'(?<![\d.\w])(\d{1,3})\.\s+([A-D])(?=\s|$)(.*?)(?=(?<![\d.\w])\d{1,3}\.\s+[A-D](?:\s|$)|$)')
def ref_of(rest, answer_text):
    r = rest.strip().lstrip('—-:|').strip()
    if not r: return ''
    m = re.search(r'\[([^\]]+)\]\s*$', r)
    if m: return m.group(1)
    m = re.search(r'\((s\.|ss\.|Art\.|Article|Section|Rule|Order|O\.)[^)]*\)\s*$', r)
    if m: return m.group(0).strip('() ')
    if rest.strip().startswith('|'): return 'Article ' + r
    m = re.match(r'(Rule\s+[\dA-Z-]+(?:\([^)]*\))?)\s*:', r)
    if m: return m.group(1)
    if re.match(r'(PLD|Article|Art\.|Section|Order|UN Charter|ICJ|Statute|Constitution|Rule|Sections?)', r): return r
    return ''

def parse_part(lines, label):
    qs, key, mode, i, n = {}, {}, 'q', 0, len(lines)
    while i < n:
        ln = lines[i]
        if re.match(r'^\s*(Answer key|ANSWER KEY|Answer Key)\b', ln): mode = 'key'; i += 1; continue
        m = QSTART.match(ln)
        if m:
            j = i + 1; qtext = [m.group(2)]
            while j < n and not lines[j].strip(): j += 1
            # question text may run onto further lines before the options
            k = j
            while k < n and lines[k].strip() and not OPTLINE.match(lines[k]) and not QSTART.match(lines[k]) and k - j < 3: k += 1
            if k < n and OPTLINE.match(lines[k]):
                qtext += [lines[x].strip() for x in range(j, k) if lines[x].strip()]
                o_lines, k2 = [], k
                while k2 < n:
                    t = lines[k2]
                    if not t.strip():
                        # options may be separated by blank lines; continue if next nonblank starts with B./C./D.
                        nx = k2 + 1
                        while nx < n and not lines[nx].strip(): nx += 1
                        if nx < n and re.match(r'^\s*[BCD]\.\s', lines[nx]) and len(o_lines) < 4: k2 = nx; continue
                        break
                    if QSTART.match(t) and not re.match(r'^\s*[A-D]\.\s', t): break
                    o_lines.append(t); k2 += 1
                opts = split_opts(' '.join(o_lines))
                if opts:
                    mode = 'q'; num = int(m.group(1))
                    if num in qs: raise SystemExit(f'{label}: duplicate question {num}')
                    qs[num] = {'q': ' '.join(qtext).strip(), 'o': opts}
                    i = k2; continue
        if mode == 'key':
            for km in KEYENT.finditer(ln):
                key[int(km.group(1))] = (km.group(2), km.group(3))
        i += 1
    out = []
    for num in sorted(qs):
        if num not in key: raise SystemExit(f'{label}: no answer for Q{num}')
        L, rest = key[num]; a = 'ABCD'.index(L); q = qs[num]
        item = {'n': num, 'q': q['q'], 'o': q['o'], 'a': a}
        rf = ref_of(rest, q['o'][a])
        if rf and rf.lower() != q['o'][a].lower(): item['ref'] = rf
        out.append(item)
    extra = sorted(set(key) - set(qs))
    if extra: print(f'  {label}: {len(extra)} key entries without a question, e.g. {extra[:5]}')
    return out

# ---------------------------------------------------------------- the 2,000-MCQ bank
T = plain('bank2000.docx').split('\n')
def find(pat, after=0):
    for k in range(after, len(T)):
        if re.match(pat, T[k].strip()): return k
    raise SystemExit('anchor not found: ' + pat)
a1 = find(r'^CONSTITUTIONAL & INTERNATIONAL LAW$', 30)
a2 = find(r'^Part 2 of the subject-wise LAW-GAT practice bank', a1)
a3 = find(r'^LAW-GAT / MCQ BANK', a2)
a4 = find(r'^PAKISTAN PENAL CODE, 1860$', a3)
a5 = find(r'^Code of Criminal Procedure, 1898$', a4)
a6 = find(r'^Law of Evidence$', a5)
a7 = find(r'^Professional Ethics$', a6)
parts = {'const': T[a1:a2], 'juris': T[a2:a3], 'cpc': T[a3:a4], 'ppc': T[a4:a5], 'crpc': T[a5:a6], 'evid': T[a6:a7], 'ethics': T[a7:]}
P = {k: parse_part(v, k) for k, v in parts.items()}
for k, v in P.items(): print(f'{k}: {len(v)} questions, {sum(1 for q in v if "ref" in q)} with references')
EXPECT = {'const': 400, 'juris': 200, 'cpc': 400, 'ppc': 200, 'crpc': 200, 'evid': 400, 'ethics': 200}
for k, v in EXPECT.items(): assert len(P[k]) == v, (k, len(P[k]), v)

def rng(lst, lo, hi): return [q for q in lst if lo <= q['n'] <= hi]
TOPICS = [
    ('Constitutional History: Leading Cases', 'cases', rng(P['const'], 1, 100)),
    ('Constitution of Pakistan, 1973', 'constitution', rng(P['const'], 101, 300)),
    ('International Law: UN Charter and ICJ', 'intl', rng(P['const'], 301, 400)),
    ('English Jurisprudence (Salmond)', 'eng-juris', rng(P['juris'], 1, 100)),
    ('Islamic Jurisprudence (Nyazee)', 'isl-juris', rng(P['juris'], 101, 200)),
    ('Civil Procedure Code, 1908', 'cpc', P['cpc']),
    ('Pakistan Penal Code, 1860', 'ppc', P['ppc']),
    ('Code of Criminal Procedure, 1898', 'crpc', P['crpc']),
    ('Law of Evidence: Qanun-e-Shahadat Order, 1984', 'evidence', P['evid']),
    ('Professional Ethics', 'ethics', P['ethics']),
]

# ---------------------------------------------------------------- past-paper revision bank
T2 = plain('past.docx').split('\n')
past, cur, i = [], None, 0
DATE = re.compile(r'^(\d{2} [A-Z][a-z]+ 20\d\d|20\d\d \(exact sitting not established\))$')
SUBJ = re.compile(r'^(Constitution|Constitutional|International|Jurisprudence|English jurisprudence|Islamic jurisprudence|Civil Procedure|CPC|Pakistan Penal|PPC|Criminal Procedure|CrPC|Code of Criminal|Law of Evidence|Evidence|Qanun|Professional Ethics|Ethics)\b.*$')
start2 = next(k for k, l in enumerate(T2) if l.strip() == '09 August 2026' and k > 100)
part2 = next((k for k, l in enumerate(T2) if l.strip().startswith('Part II')), len(T2))
part3 = next((k for k, l in enumerate(T2) if l.strip().startswith('Part III')), len(T2))
i = start2
while i < part3:
    l = T2[i].strip()
    if DATE.match(l): cur = l
    elif i > part2 and SUBJ.match(l) and len(l) < 70 and not QSTART.match(T2[i]): cur = cur  # Part II keeps sitting-free subject headings
    m = QSTART.match(T2[i])
    if m:
        j = i + 1
        while j < len(T2) and not T2[j].strip(): j += 1
        if j < len(T2) and OPTLINE.match(T2[j]):
            o_lines, k = [], j
            while k < len(T2) and T2[k].strip() and not T2[k].strip().startswith('Answer:'): o_lines.append(T2[k]); k += 1
            while k < len(T2) and not T2[k].strip().startswith('Answer:'):
                if T2[k].strip(): o_lines.append(T2[k])
                k += 1
            opts = split_opts(' '.join(o_lines)); ans = T2[k].strip() if k < len(T2) else ''
            am = re.match(r'Answer:\s*([A-D])\.\s*(.*?)(?:\s*\|\s*(.*))?$', ans)
            if opts and am:
                area, _, rf = (am.group(3) or '').partition('•')
                past.append({'q': m.group(2).strip(), 'o': opts, 'a': 'ABCD'.index(am.group(1)), 'src': ('LAW-GAT ' + cur) if i < part2 and cur else 'LAW-GAT revision',
                             'area': area.strip(), 'ref': rf.strip()})
                i = k + 1; continue
    i += 1
print('past questions:', len(past), '| by sitting:', len({p['src'] for p in past}))

# ---------------------------------------------------------------- study notes
def notes_html(f):
    h = subprocess.run(['pandoc', os.path.join(INP, f), '-t', 'html5', '--wrap=none'], capture_output=True, text=True, check=True).stdout
    s = BeautifulSoup(h, 'html.parser')
    for t in s.find_all(True):
        for a in ('id', 'class', 'style', 'width'): t.attrs.pop(a, None)
    for c in s.find_all('colgroup'): c.decompose()
    for a in s.find_all('a'):
        if not (a.get('href') or '').startswith('http'): a.unwrap()
        else: a['target'] = '_blank'; a['rel'] = 'noopener'
    return [x for x in s.children if getattr(x, 'name', None)]
def txt(x): return re.sub(r'\s+', ' ', x.get_text(' ', strip=True))
def sections(els, level='h1'):
    """split elements at headings of the given level -> [(heading text, [elements])]"""
    out, cur = [], ('', [])
    for x in els:
        if x.name == level: out.append(cur); cur = (txt(x), [])
        else: cur[1].append(x)
    out.append(cur); return out
def to_html(els):
    h = '\n'.join(str(x) for x in els)
    h = re.sub(r'<h3>', '<h4>', h); h = re.sub(r'</h3>', '</h4>', h)
    h = re.sub(r'<h2>', '<h3>', h); h = re.sub(r'</h2>', '</h3>', h)
    h = re.sub(r'<h1>', '<h2>', h); h = re.sub(r'</h1>', '</h2>', h)
    return re.sub(r'(<table>.*?</table>)', r'<div class="scroll">\1</div>', h, flags=re.S)
def drop_practice(secs):
    return [(t, e) for t, e in secs if not re.match(r'^(?:[IVX]+\.\s*|\d+\.\s*)?(Practice MCQs|Answer key|Contents)\b', t, re.I)]
def join(secs): return [x for t, e in secs for x in ([BeautifulSoup(f'<h1>{t}</h1>', 'html.parser').h1] if t else []) + e]

NOTES = {}
c = sections(notes_html('constitution.docx'))
byh = {t.split('.')[0]: (t, e) for t, e in c}
cases_secs = sections(byh['2'][1], 'h2')
NOTES['cases_extra'] = {t: to_html(e) for t, e in cases_secs if t}
NOTES['constitution'] = to_html(join([byh['1'], byh['3'], byh['4'], byh['5'], byh['7']]))
NOTES['intl'] = to_html(join([byh['6']]))
j = sections(notes_html('jurisprudence.docx'))
k_isl = next(k for k, (t, e) in enumerate(j) if 'ISLAMIC' in t.upper())
NOTES['eng-juris'] = to_html(join(drop_practice(j[1:k_isl])))
NOTES['isl-juris'] = to_html(join(drop_practice(j[k_isl:])))
NOTES['cpc'] = to_html(join(drop_practice(sections(notes_html('cpc.docx')))))
cr = drop_practice(sections(notes_html('criminal.docx')))
k_cr = next(k for k, (t, e) in enumerate(cr) if 'Criminal Procedure' in t)
k_rev = next((k for k, (t, e) in enumerate(cr) if 'Examination revision' in t), len(cr))
NOTES['ppc'] = to_html(join(cr[:k_cr]))
NOTES['crpc'] = to_html(join(cr[k_cr:k_rev]))
NOTES['criminal-revision'] = to_html(join(cr[k_rev:]))
NOTES['evidence'] = to_html(join(drop_practice(sections(notes_html('evidence.docx')))))
NOTES['ethics'] = to_html(join(drop_practice(sections(notes_html('ethics.docx')))))
for k, v in NOTES.items():
    if isinstance(v, str): print(f'notes {k}: {len(re.sub("<[^>]+>", " ", v).split())} words')
print('case sections in GAT notes:', list(NOTES['cases_extra']))

json.dump({'topics': [{'name': n, 'key': k, 'qs': q} for n, k, q in TOPICS], 'past': past, 'notes': NOTES}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
