"""Owner's Pre-Partition History material (Dec 2026) -> source/data/prepartition.json

inputs/prepartition/notes.pdf  : owner's notes (144 pages, Word export), converted to HTML by layout:
                                 chapter titles (36 pt) -> h2, 27/20 pt bold -> h3, bold lines -> h4, bullets -> lists.
inputs/prepartition/mcqs.docx  : 400 explained MCQs in nine sections (question, A-D options, "Answer X. explanation").

Run: pdftohtml -xml -i -q source/inputs/prepartition/notes.pdf /tmp/pp_notes && python3 source/scripts/parse_prepartition.py
"""
import re, json, html, os, sys, subprocess, collections
import docx

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
INP = os.path.join(ROOT, 'inputs', 'prepartition')
OUT = os.path.join(ROOT, 'data', 'prepartition.json')
SUBJECT = 'Pre-Partition History'

# doc section -> site topic name
TOPICS = [
    ('Ideology and Muslim political thought', 'Ideology of Pakistan and Muslim Political Thought'),
    ('Early Muslim rule', 'Early Muslim Rule: Arabs in Sindh, Ghaznavids and Ghurids'),
    ('Delhi Sultanate', 'The Delhi Sultanate (1206–1526)'),
    ('Mughals and regional powers', 'The Mughal Empire and Regional Powers'),
    ('Companies, conquest and colonial administration', 'European Companies, the War of 1857 and Colonial Rule'),
    ('Education, language and organised politics', 'Aligarh, Hindi-Urdu Controversy and the Muslim League (1857–1909)'),
    ('Constitutional reform and mass politics', 'Constitutional Reforms and Mass Politics (1909–1939)'),
    ('The Pakistan demand and the transfer of power', 'The Pakistan Demand and the Transfer of Power (1940–1947)'),
    ('Chronology review', 'Chronology Review: What Came First?'),
]
# notes chapter title (start) -> topic index; past-paper answers go to the topic they belong to
CHAP = [('Ideology', 0), ('Arab Rule', 1), ('Mahmud of Ghazni', 1), ('Muhammad Ghori', 1), ('The Delhi Sultanate', 2), ('The Khilji', 2), ('The Tughlaq', 2),
        ('The Sayyid', 2), ('The Lodhi', 2), ('The Mughal Empire', 3), ('Rise of European Companies', 4), ('Company Rule', 4), ('War of Independence', 4),
        ('Government of India Act 1858', 4), ('Major Events in India', 4), ('Aligarh Movement', 5), ('Hindi-Urdu', 5), ('Indian Councils Act', 5),
        ('Partition of Bengal', 5), ('Shimla Deputation', 5), ('Formation of All India Muslim League', 5), ('Government of India Act, 1909', 5),
        ('Lucknow Pact', 6), ('Montagu-Chelmsford', 6), ('The Khilafat Movement', 6), ('Nehru Report', 6), ('Fourteen Points', 6),
        ('Allama Iqbal’s Presidential Address', 6), ('The Congress Ministries', 6), ('The Lahore Resolution', 7), ('Cripps Mission', 7),
        ('Shimla Conference', 7), ('The Cabinet Mission', 7), ('Partition Process', 7), ('RedCliffe Award', 7),
        ('PAST PAPERS', None)]
ESSAYS = [('Iqbal', 0), ('3rd June Plan', 7), ('Muslim Separate identity', 0), ('charismatic leadership', 7), ('Congress Ministries', 6)]
# obvious slips in the owner's headings (dates checked: Simla Conference June-July 1945; Congress ministries 1937-39)
HEAD_FIX = {'Shimla Conference 1946': 'Simla Conference 1945', 'RedCliffe Award': 'Radcliffe Award', 'Shimla Deputation': 'Simla Deputation (1906)',
            'Congress Ministries of 1973': 'Congress Ministries of 1937', 'June Paln': 'June Plan', 'Mohammad All Jinnah': 'Mohammad Ali Jinnah',
            'itpaved': 'it paved', 'Jinnah. the leader': 'Jinnah, the leader', 'Rowlett Act': 'Rowlatt Act'}

# stems written against "the notes" are reworded so they stand alone in mocks (Justujuu, Dec 2026)
QFIX = {
 'What lesson do the notes draw from the later separation of East Pakistan?': {'q': 'What lesson about national ideology is often drawn from the separation of East Pakistan in 1971?',
   'ex': 'The events of 1971 are often used as a later test of the link between shared beliefs, regional grievances and democratic inclusion: a common faith did not hold the state together without political justice.'},
 'Which year marks the colonial Age of Consent Act discussed in the notes?': {'q': 'In which year was the Age of Consent Act passed in British India?'},
 'Which conclusion is most consistent with the Urdu writers listed in the notes?': {'q': 'The many Hindu and Sikh writers of Urdu, such as Premchand and Firaq Gorakhpuri, support which conclusion?'},
 'According to the notes, how many Muslim representatives comprised the Simla Deputation?': {'q': 'How many Muslim representatives are usually counted in the Simla Deputation of 1906?'},
 'Which slogan expressed the League’s response to Quit India in the notes?': {'q': 'Which slogan expressed the Muslim League’s response to the Quit India movement of 1942?',
   'o': ['Back to the Vedas', 'Do or die', 'Swaraj is my birthright', 'Divide and Quit'],
   'ex': 'Jinnah answered Gandhi’s “Quit India” with “Divide and Quit”: the British should settle partition before leaving, so that power did not pass to a single Congress-led centre. “Do or die” was Gandhi’s own call.'},
}
EXFIX = [('The notes describe ships from Ceylon', 'The traditional account describes ships from Ceylon'), (' discussed in the notes', '')]
# a few dates in the owner's notes corrected
BODY_FIX = {'In the beginning of 1946, political tension': 'By the middle of 1945, political tension',
            'Jinnah opposed and left the Congress on 13th April 1923, because': 'Jinnah opposed it and soon left the Congress, because'}

def fix(s):
    for a, b in BODY_FIX.items(): s = s.replace(a, b)
    for a, b in HEAD_FIX.items(): s = s.replace(a, b)
    return s

# ---------------- notes ----------------
def notes_blocks(xmlpath):
    x = open(xmlpath, encoding='utf-8').read()
    sizes = {m.group(1): int(m.group(2)) for m in re.finditer(r'<fontspec id="(\d+)" size="(\d+)"', x)}
    fams = {m.group(1): m.group(2) for m in re.finditer(r'<fontspec id="(\d+)" size="\d+" family="([^"]+)"', x)}
    blocks = []   # (kind, html, page)
    for pg in re.split(r'(?=<page number=)', x)[1:]:
        pno = int(re.match(r'<page number="(\d+)"', pg).group(1))
        segs = []
        for m in re.finditer(r'<text top="(\d+)" left="(\d+)" width="(\d+)" height="(\d+)" font="(\d+)">(.*?)</text>', pg):
            top, left, w, h, f, t = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5), m.group(6)
            if top < 70 or top > 1150: continue                       # running header / page number
            segs.append([top, left, f, t, w])
        # group into lines (same top within 5 px)
        lines = []
        for s in sorted(segs, key=lambda s: (s[0], s[1])):
            if lines and abs(lines[-1]['top'] - s[0]) <= 5: lines[-1]['segs'].append(s)
            else: lines.append({'top': s[0], 'segs': [s]})
        for ln in lines:
            ss = sorted(ln['segs'], key=lambda s: s[1])
            texts = [s for s in ss if re.sub(r'<[^>]+>', '', s[3]).strip()]
            if not texts: continue
            first = re.sub(r'<[^>]+>', '', texts[0][3]).strip()
            bullet = first in ('•', '·', '', '', '▪', 'o', '➢', '', '-', '–') and len(texts) > 1 or bool(re.match(r'^[•·▪]\s', first))
            if bullet and first in ('•', '·', '', '', '▪', 'o', '➢', '', '-', '–'): texts = texts[1:]
            raw = ''
            for j, sg in enumerate(texts):          # put a space between pieces that are apart on the line
                if j and sg[1] > texts[j - 1][1] + texts[j - 1][4] + 1 and not raw.endswith(' ') and not sg[3].startswith(' '): raw += ' '
                raw += sg[3]
            plain = html.unescape(re.sub(r'<[^>]+>', '', raw)).strip()
            plain = re.sub(r'^[•·▪]\s*', '', plain) if bullet else plain
            size = max(sizes[s[2]] for s in texts)
            allbold = all('<b>' in s[3] for s in texts)
            left = texts[0][1]
            ln['top'] = max(s[0] for s in texts)
            ln.update(plain=plain, raw=raw, size=size, allbold=allbold, bullet=bullet, left=left, fonts={s[2] for s in texts},
                      endmark=any(not re.sub(r'<[^>]+>', '', s[3]).strip() for s in ss if s[1] > texts[-1][1]))
            ln['page'] = pno
            blocks.append(ln)
    return blocks

def inline(raw):
    t = html.unescape(raw)
    t = re.sub(r'<i>\s*<b>|<b>\s*<i>', '<b>', t); t = re.sub(r'</b>\s*</i>|</i>\s*</b>', '</b>', t)
    t = re.sub(r'</?i>', '', t)
    t = html.escape(re.sub(r'<[^>]+>', lambda m: '\x00' + m.group(0) + '\x01', t), quote=False)
    t = re.sub(r'\x00(.*?)\x01', lambda m: '<b>' if m.group(1) == '<b>' else '</b>' if m.group(1) == '</b>' else '', t)
    t = re.sub(r'\s+', ' ', t).replace('<b> ', ' <b>').replace(' </b>', '</b> ')
    t = re.sub(r'<b>\s*</b>', '', t)
    return t.strip()

def to_items(lines):
    """Turn layout lines into (kind, text, page) items: h2/h3/h4 headings, p paragraphs, li bullets."""
    items = []
    cur = None
    def close():
        nonlocal cur
        if cur: items.append(cur); cur = None
    prev = None
    for ln in lines:
        p, s = ln['plain'], ln['size']
        if not p: continue
        cont = cur and cur[0] in ('p', 'li') and prev is not None and not prev.get('endmark') \
            and (ln['page'] != prev['page'] or ln['top'] - prev['top'] < 35) and not ln['bullet'] \
            and not re.match(r'^(\d+[\.\)]|[ivx]+\)|[a-h]\))\s', p) and not (cur[0] == 'li' and ln['left'] < cur[3] - 10) \
            and not re.search(r'[.:;?]["”’]?$', prev['plain'])
        if s >= 30: kind = 'h2'
        elif cont and s < 20: kind = None
        elif s >= 20 and ln['allbold']: kind = 'h3'
        elif ln['allbold'] and len(p) < 95 and not ln['bullet']: kind = 'h4'
        else: kind = None
        if kind:
            # a heading continues over the next line when the same size/kind follows directly
            if cur and cur[0] == kind and prev is not None and ln['top'] - prev['top'] < 60 and ln['page'] == prev['page'] and not prev['plain'].endswith(':'):
                cur[1] += ' ' + inline(ln['raw'])
            else:
                close(); cur = [kind, inline(ln['raw']), ln['page']]
            prev = ln; continue
        body = inline(ln['raw'])
        if ln['bullet']:
            close(); cur = ['li', re.sub(r'^[•·▪]\s*', '', body), ln['page'], ln['left']]
        elif cont:
            cur[1] += ' ' + body
        else:
            close(); cur = ['p', body, ln['page'], ln['left']]
        prev = ln
    close()
    return [(k, fix(t), pg) for k, t, pg, *rest in items]

def render(items):
    out, inlist = [], False
    for k, t, pg in items:
        if k == 'li':
            if not inlist: out.append('<ul>'); inlist = True
            out.append(f'<li>{t}</li>')
            continue
        if inlist: out.append('</ul>'); inlist = False
        if k == 'p':
            m = re.match(r'^(\d+)[\.\)]\s+(.*)$', t)
            out.append(f'<p>{t}</p>')
        else:
            tag = {'h2': 'h2', 'h3': 'h3', 'h4': 'h4'}[k]
            out.append(f'<{tag}>{re.sub(r"</?b>", "", t)}</{tag}>')
    if inlist: out.append('</ul>')
    return '\n'.join(out)

def essay_head(plain):
    q = re.sub(r'^Q\.?\s*(No\.?)?\s*\d+\.?\s*', '', plain).strip()
    m = re.search(r'\s*\((\d{4})\)\s*\.?$', q)
    if not m: return 'Past CSS question: ' + q
    body = q[:m.start()].rstrip()
    return f'Past CSS question ({m.group(1)}): ' + body + ('' if body.endswith(('.', '?')) else '.')

def notes():
    xmlp = '/tmp/pp_notes.xml'
    if not os.path.exists(xmlp):
        subprocess.run(['pdftohtml', '-xml', '-i', '-q', os.path.join(INP, 'notes.pdf'), '/tmp/pp_notes'], check=True)
    items = to_items(notes_blocks(xmlp))
    per = collections.defaultdict(list)
    cur, essay_mode, essay_t = 0, False, None
    for k, t, pg in items:
        plain = re.sub('<[^>]+>', '', t)
        if k == 'h2':
            hit = next((ti for c, ti in CHAP if plain.replace('  ', ' ').startswith(c) or plain.startswith('The ' + c)), 'none')
            if plain.upper().startswith('PAST PAPERS'):
                essay_mode = True; continue
            if essay_mode and re.match(r'^Q', plain):
                essay_t = next((ti for c, ti in ESSAYS if c.lower() in plain.lower()), 0)
                per[essay_t].append(('h2', essay_head(plain), pg)); continue
            if hit != 'none' and hit is not None and not essay_mode: cur = hit
        if essay_mode:
            if k in ('h3', 'h4') and re.match(r'^Q\.?\s*No', plain):      # an essay question set in a smaller heading
                essay_t = next((ti for c, ti in ESSAYS if c.lower() in plain.lower()), 0)
                per[essay_t].append(('h2', essay_head(plain), pg)); continue
            if essay_t is None: continue
            per[essay_t].append((k if k != 'h2' else 'h3', t, pg))
        else:
            per[cur].append((k, t, pg))
    # past-paper sections come after the topic's own chapters
    return {i: render(v) for i, v in per.items()}

# ---------------- MCQs ----------------
def mcqs():
    d = docx.Document(os.path.join(INP, 'mcqs.docx'))
    sec, out, q = None, collections.defaultdict(list), None
    names = {a: i for i, (a, b) in enumerate(TOPICS)}
    for p in d.paragraphs:
        t = p.text.strip()
        if p.style.name == 'Heading 1': sec = names[t]; continue
        if sec is None or not t: continue
        m = re.match(r'^(\d+)\.\s+(.+)$', t)
        if m and q is None:
            q = {'n': int(m.group(1)), 'q': m.group(2).strip()}; continue
        if q is not None and 'o' not in q and t.startswith('A.'):
            opts = re.findall(r'^[A-D]\.\s+(.+)$', t, re.M)
            assert len(opts) == 4, (q, t)
            q['o'] = [o.strip() for o in opts]; continue
        m = re.match(r'^Answer ([A-D])\.\s+(.+)$', t)
        if m and q is not None and 'o' in q:
            q['a'] = 'ABCD'.index(m.group(1)); q['ex'] = m.group(2).strip()
            q.update(QFIX.get(q['q'], {}))
            for a_, b_ in EXFIX: q['ex'] = q['ex'].replace(a_, b_)
            out[sec].append(q); q = None; continue
        if q is not None: raise SystemExit(f'unexpected line after Q{q["n"]}: {t[:80]}')
    return out

def main():
    qs, nt = mcqs(), notes()
    n = sum(len(v) for v in qs.values())
    nums = sorted(x['n'] for v in qs.values() for x in v)
    assert nums == list(range(1, 401)), 'questions missing or repeated'
    topics = []
    for i, (_, name) in enumerate(TOPICS):
        items = qs[i]
        for x in items:
            assert len(set(x['o'])) == 4, x
        topics.append({'name': name, 'qs': [{'q': x['q'], 'o': x['o'], 'a': x['a'], 'ex': x['ex']} for x in items],
                       'notes': nt.get(i, '')})
    json.dump({'subject': SUBJECT, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'prepartition: {n} questions in {len(topics)} topics;', ', '.join(f'{len(t["qs"])}/{len(t["notes"]) // 1000}k' for t in topics))

if __name__ == '__main__':
    main()
