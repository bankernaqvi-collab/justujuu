"""Supreme Court of Pakistan jobs 2026 material -> source/data/scp.json

Usage: python3 parse_scp.py <inputs/scp dir> <out scp.json>
Input: ja.docx (owner's "Judicial Assistant Study Notes and MCQ Bank 2026": 14 notes sections, 15 MCQ sections
numbered 1-383 with one answer key, descriptive/essay preparation). Adds the Justujuu-written topics for the
other posts (office procedure, protocol and business communication, security, caretaker) from scp_extra.py.
"""
import json, os, re, sys, subprocess, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scp_extra

INP, OUT = sys.argv[1], sys.argv[2]
txt = subprocess.run(['pandoc', os.path.join(INP, 'ja.docx'), '-t', 'plain', '--wrap=none'], capture_output=True, text=True, check=True).stdout
L = txt.split('\n')
e = lambda s: html.escape(s, quote=False)

def find(pat, start=0):
    for i in range(start, len(L)):
        if re.match(pat, L[i]): return i
    raise SystemExit('not found: ' + pat)

# ---------------------------------------------------------------- notes (Part I)
p1 = find(r'^Part I — Study notes', 0) if any(x.startswith('Part I — Study notes') for x in L) else 0
mcq0 = find(r'^MCQs — ')
heads = [i for i in range(mcq0) if re.match(r'^(\d{1,2})\. \S', L[i])]
# the contents list repeats the headings: keep the last run (1..14) before the MCQs
starts = {}
for i in heads:
    n = int(L[i].split('.')[0]); starts[n] = i
NOTES = {}
for n in range(1, 15):
    a = starts[n]; b = starts.get(n + 1, mcq0)
    body = [x.strip() for x in L[a + 1:b] if x.strip()]
    body = [x for x in body if not re.match(r'^(Part (II|III)|Legal answer outlines|.* — \d+ questions$)', x)]
    out, rows = [], []
    def flush():
        if rows:
            out.append('<div class="scroll"><table><thead><tr><th>Provision or term</th><th>What to remember</th></tr></thead><tbody>' +
                       ''.join(f'<tr><td><b>{e(k)}</b></td><td>{e(v)}</td></tr>' for k, v in rows) + '</tbody></table></div>')
            rows.clear()
    for x in body:
        if x == 'Key provisions and concepts': flush(); out.append('<h2>Key provisions and concepts</h2>'); continue
        m = re.match(r'^(.{1,70}?) — (.+)$', x)
        if m: rows.append((m.group(1), m.group(2))); continue
        flush(); out.append(f'<p>{e(x)}</p>')
    flush()
    NOTES[n] = (L[a].split('. ', 1)[1].strip(), ''.join(out))

# ---------------------------------------------------------------- descriptive and essay preparation
d0 = find(r'^Descriptive law preparation'); e0 = find(r'^Essay and practical computer preparation'); k0 = find(r'^Answer key')
def block(a, b):
    lines = [x.strip() for x in L[a:b] if x.strip()]
    return lines
desc = block(d0 + 1, e0)
DESC = {}   # outline title -> html
desc_intro = desc[0]
k = 1
while k < len(desc):
    DESC[desc[k]] = desc[k + 1]; k += 2
ess = block(e0 + 1, k0)
ess_html, ul = '', []
for x in ess:
    if x.startswith('- '):
        ul.append(x[2:].strip()); continue
    if ul: ess_html += '<ul>' + ''.join(f'<li>{e(y)}</li>' for y in ul) + '</ul>'; ul = []
    if x in ('Suggested essay topics', 'Practical exercises', 'Revision sequence') or x.startswith('Sample essay outline'):
        ess_html += f'<h3>{e(x)}</h3>'
    else:
        m = re.match(r'^(MS Word|MS Excel|PowerPoint|Email) — (.+)$', x)
        ess_html += f'<p><b>{e(m.group(1))}:</b> {e(m.group(2))}</p>' if m else f'<p>{e(x)}</p>'
if ul: ess_html += '<ul>' + ''.join(f'<li>{e(y)}</li>' for y in ul) + '</ul>'

# ---------------------------------------------------------------- MCQs (Part II) and the answer key
def split_opts(s):
    s = ' ' + re.sub(r'\s+', ' ', s).strip()
    pos, start = [], 0
    for Lt in 'ABCD':
        m = re.compile(r'(?:^|\s)' + Lt + r'\.\s').search(s, start)
        if not m: return None
        pos.append((m.start(), m.end())); start = m.end()
    out = [s[b:pos[k + 1][0] if k < 3 else len(s)].strip() for k, (a, b) in enumerate(pos)]
    return out if all(out) else None

# options are tab-separated in the Word file ("A. x<TAB>B. y" / "C. z<TAB>D. w"); pandoc's plain text loses the tabs,
# which matters when an option itself contains "B." etc., so take the options from the .docx directly.
import docx
DOCX_OPTS, _paras = {}, [p.text for p in docx.Document(os.path.join(INP, 'ja.docx')).paragraphs]
_inq = False
for k, ptxt in enumerate(_paras):
    if ptxt.startswith('Answer key'): break
    if ptxt.startswith('MCQs — '): _inq = True
    m = re.match(r'^(\d{1,3})\. ', ptxt)
    if _inq and m and k + 1 < len(_paras) and _paras[k + 1].startswith('A. '):
        parts = [x.strip() for x in re.split(r'[\t\n]+', _paras[k + 1]) if x.strip()]
        if len(parts) == 4 and all(x.startswith(Lt + '. ') for x, Lt in zip(parts, 'ABCD')):
            DOCX_OPTS[int(m.group(1))] = [x[3:].strip() for x in parts]
secs = [i for i in range(mcq0, k0) if L[i].startswith('MCQs — ')] + [find(r'^Descriptive law preparation')]
QS = {}
SECQ = []
for si in range(len(secs) - 1):
    name = L[secs[si]][len('MCQs — '):].strip()
    nums = []
    i = secs[si] + 1
    while i < secs[si + 1]:
        m = re.match(r'^(\d{1,3})\. (\S.*)$', L[i])
        if m:
            j = i + 1; qt = [m.group(2)]
            while j < secs[si + 1] and not re.match(r'^A\. ', L[j]):
                if L[j].strip(): qt.append(L[j].strip())
                j += 1
            ol = []
            while j < secs[si + 1] and (L[j].strip() == '' or re.match(r'^[A-D]\. ', L[j])):
                if L[j].strip(): ol.append(L[j])
                if L[j].strip() and re.search(r'(^|\s)D\. ', L[j]): j += 1; break
                j += 1
            o = DOCX_OPTS.get(int(m.group(1))) or split_opts(' '.join(ol))
            if not o: raise SystemExit(f'options not parsed for Q{m.group(1)}: {ol}')
            n = int(m.group(1))
            if n in QS: raise SystemExit(f'duplicate Q{n}')
            QS[n] = {'q': ' '.join(qt), 'o': o}; nums.append(n)
            i = j; continue
        i += 1
    SECQ.append((name, nums))
KEY = {}
for x in L[k0:find(r'^References and verification')]:
    m = re.match(r'^(\d{1,3})\. ([A-D]) — (.+)$', x.strip())
    if m: KEY[int(m.group(1))] = ('ABCD'.index(m.group(2)), m.group(3).strip())
assert sorted(QS) == list(range(1, 384)), (len(QS), set(range(1, 384)) - set(QS))
assert sorted(KEY) == list(range(1, 384)), set(range(1, 384)) - set(KEY)
bad = [n for n in QS if QS[n]['o'][KEY[n][0]].rstrip('.') != KEY[n][1].rstrip('.')]
if bad: raise SystemExit(f'key text does not match option for {bad[:10]}')

# ---------------------------------------------------------------- topics
NAME = {  # MCQ section -> (site topic name, notes section no., descriptive outlines to append)
    'Principles of criminal law': ('Principles of Criminal Law', 1, []),
    'English jurisprudence': ('English Jurisprudence', 2, []),
    'Pakistan Penal Code, 1860': ('Pakistan Penal Code, 1860', 3, ['Joint criminal liability']),
    'Constitution of Pakistan, 1973': ('Constitution of Pakistan, 1973 (after the 26th and 27th Amendments)', 4, ['Constitutional jurisdiction']),
    'Law of contract, Contract Act, 1872': ('Contract Act, 1872', 5, ['Essentials of a valid contract']),
    'Code of Civil Procedure, 1908': ('Code of Civil Procedure, 1908', 6, ['Res judicata and res sub judice']),
    'Code of Criminal Procedure, 1898': ('Code of Criminal Procedure, 1898', 7, ['FIR and investigation']),
    'Qanun-e-Shahadat Order, 1984': ('Qanun-e-Shahadat Order, 1984', 8, ['Confession and discovery']),
    'Limitation Act, 1908': ('Limitation Act, 1908', 9, ['Limitation']),
    'Arbitration Act, 1940': ('Arbitration Act, 1940', 10, ['Arbitration award']),
    'Court Fees Act, 1870': ('Court Fees Act, 1870', 11, []),
    'Applied legal questions': ('Applied Legal Questions and Descriptive Answers', None, None),
    'English language': ('English for the Judicial Assistant Test', 12, []),
    'MS Office, internet and email': ('MS Office, Internet and Email', 13, []),
    'Analytical reasoning': ('Analytical Reasoning', 14, []),
}
topics = []
for sec, nums in SECQ:
    nm, nn, outl = NAME[sec]
    qs = [{'q': QS[n]['q'], 'o': QS[n]['o'], 'a': KEY[n][0]} for n in nums]
    if nn:
        h = NOTES[nn][1]
        if outl:
            h += '<h2>Descriptive answer outline (5 marks)</h2>' + ''.join(f'<h3>{e(t)}</h3><p>{e(DESC[t])}</p>' for t in outl)
            h += f'<p class="note">{e(desc_intro)}</p>'
        if nn == 13:
            h += '<h2>Practical computer test: practice tasks</h2>' + re.search(r'<h3>Practical exercises</h3>(.*?)(?=<h3>|$)', ess_html, re.S).group(1)
    else:
        h = (f'<p>{e(desc_intro)}</p><h2>Answer outlines for likely descriptive questions</h2>' +
             ''.join(f'<h3>{e(t)}</h3><p>{e(v)}</p>' for t, v in DESC.items()) + '<h2>Essay and practical computer test</h2>' + ess_html)
    topics.append({'key': sec, 'name': nm, 'qs': qs, 'notes': h, 'post': 'ja'})
assert sum(len(t['qs']) for t in topics) == 383

for t in scp_extra.TOPICS:
    topics.append(t)

json.dump({'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
print('topics', len(topics), 'MCQs', sum(len(t['qs']) for t in topics))
for t in topics: print(f"  {len(t['qs']):3d}  {t['name']}")
