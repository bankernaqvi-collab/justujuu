"""Add the Dec-1 material (for the FPSC Senior Auditor test).

Usage: python3 parse_dec1.py <inputs/auditor dir> <mcqs4.json> <notes4.json> <out mcqs5.json> <out notes5.json>
- English_600_MCQs.docx (english600.docx) -> three new English topics: Vocabulary, Grammar, Sentence Structure and Correction
- Professional_Test_Complete_2800_MCQs.docx (prof2800.docx) -> new subject "Accounting, Auditing and Public Finance" (14 topics)
- Professional_Test_Recovered_Study_Notes.docx (profnotes.docx) -> study notes for topics 1, 7 and 8 of that subject
"""
import json, os, re, sys, subprocess
from bs4 import BeautifulSoup

INP, BANK, NOTES, OUT_BANK, OUT_NOTES = sys.argv[1:6]
L = 'ABCD'
def plain(path): return subprocess.run(['pandoc', path, '-t', 'plain', '--wrap=none'], capture_output=True, text=True, check=True).stdout

def parse_block(text, opt_re):
    """Questions 'N. text' followed by option lines; returns {n: (q, [4 options])}."""
    qs, cur = {}, None
    for line in text.split('\n'):
        line = line.strip()
        if not line: continue
        m = re.match(r'^(\d+)\.\s+(.*)$', line)
        if m and not re.match(r'^[A-D][.)]\s', line):
            cur = int(m.group(1)); qs[cur] = [m.group(2), []]; continue
        if cur is not None and re.match(r'^[A-D][.)]\s', line):
            parts = re.split(opt_re, ' ' + line)
            for k in range(1, len(parts) - 1, 2): qs[cur][1].append(parts[k + 1].strip().rstrip('|').strip())
        elif cur is not None and not qs[cur][1]:
            qs[cur][0] += ' ' + line
    return qs

def parse_key(text):
    return {int(n): L.index(a) for n, a in re.findall(r'(\d+)\.\s*([A-D])\b', text)}

def build(qs, key, label):
    out = []
    for n in sorted(qs):
        q, o = qs[n]
        if len(o) != 4: raise SystemExit(f'{label} Q{n}: {len(o)} options: {o}')
        if n not in key: raise SystemExit(f'{label} Q{n}: no answer')
        if len(set(x.lower() for x in o)) < 4: print('  duplicate options', label, n, o)
        out.append({'q': q.strip(), 'o': o, 'a': key[n]})
    if len(key) != len(qs): raise SystemExit(f'{label}: {len(qs)} questions but {len(key)} answers')
    return out

bank = json.load(open(BANK, encoding='utf-8'))
notes = json.load(open(NOTES, encoding='utf-8'))

# ---------------- English 600 ----------------
t = plain(os.path.join(INP, 'english600.docx'))
parts = re.split(r'^Part (\d): (.+)$', t, flags=re.M)
ENG_NAMES = {'1': 'Vocabulary: Synonyms and Antonyms', '2': 'English Grammar', '3': 'Sentence Structure and Correction'}
eng_topics = []
for k in range(1, len(parts), 3):
    num, body = parts[k], parts[k + 2]
    qtext, ktext = re.split(r'^Answer key [-—–]+ Part \d\s*$', body, flags=re.M)
    qs = parse_block(qtext, r'\s([A-D])\)\s')
    eng_topics.append({'name': ENG_NAMES[num], 'qs': build(qs, parse_key(ktext), 'English part ' + num)})
eng = next(s for s in bank if s['name'] == 'English')
names = {x['name'] for x in eng['topics']}
for x in eng_topics:
    assert x['name'] not in names
eng['topics'] = eng_topics + eng['topics']

# ---------------- Professional test 2800 ----------------
t = plain(os.path.join(INP, 'prof2800.docx'))
chunks = re.split(r'^Topic (\d\d): (.+)$', t, flags=re.M)
acc = {'name': 'Accounting, Auditing and Public Finance', 'new': True, 'professional': True,
       'notes_intro': 'Study notes for the professional (accounting and auditing) part of FPSC tests such as Senior Auditor. Read them, then test yourself on this topic.', 'topics': []}
seen = set()
for k in range(1, len(chunks), 3):
    num, title, body = chunks[k], chunks[k + 1].strip(), chunks[k + 2]
    if num in seen: continue            # the contents list repeats titles without a body
    if 'Answer Key' not in body: continue
    seen.add(num)
    qtext, rest = re.split(r'^Topic \d\d [-—–]+ Answer Key\s*$', body, flags=re.M)
    ktext = re.split(r'^Reference framework\s*$', rest, flags=re.M)[0]
    qtext = re.sub(r'^200 multiple-choice questions\. Choose the best answer\.\s*$', '', qtext, flags=re.M)
    qs = parse_block(qtext, r'(?:^|\s\|\s|\s)([A-D])\.\s')
    acc['topics'].append({'name': title, 'chapter': str(int(num)), 'qs': build(qs, parse_key(ktext), 'Topic ' + num)})
assert len(acc['topics']) == 14, len(acc['topics'])
bank.append(acc)

# ---------------- Study notes (topics 1, 7, 8) ----------------
h = subprocess.run(['pandoc', os.path.join(INP, 'profnotes.docx'), '-t', 'html5', '--wrap=none'], capture_output=True, text=True, check=True).stdout
soup = BeautifulSoup(h, 'html.parser')
for tag in soup.find_all(True):
    for a in ('id', 'class', 'style', 'width'): tag.attrs.pop(a, None)
for c in soup.find_all('colgroup'): c.decompose()
els = [x for x in soup.children if getattr(x, 'name', None)]
sections, cur = {}, None
for x in els:
    if x.name == 'h1':
        m = re.match(r'Topic (\d+):', x.get_text(' ', strip=True))
        cur = int(m.group(1)) if m else None
        if cur: sections[cur] = []
        continue
    if cur: sections[cur].append(x)
def clean(xs, n):
    out = []
    for x in xs:
        tx = x.get_text(' ', strip=True)
        if x.name == 'p' and tx in ('Comprehensive Study Notes for Professional and', 'Competitive Examinations', 'Constitutional Status, Functions, Powers,', 'Appointment and Responsibilities'): continue
        if n == 8 and x.name == 'h2' and tx.startswith('PART VIII'): break   # the source is cut off here
        if '[text cut off in source]' in tx or 'The supplied PDF ends' in tx: break
        out.append(str(x))
    hh = '\n'.join(out)
    hh = re.sub(r'(<table>.*?</table>)', r'<div class="scroll">\1</div>', hh, flags=re.S)
    hh = hh.replace('<h2>', '<h2>').replace('<h3>', '<h3>')
    return hh
topic_by_num = {int(x['chapter']): x['name'] for x in acc['topics']}
for n, xs in sections.items():
    hh = clean(xs, n)
    if n == 8: hh += '<p class="note">These notes cover the constitutional framework and the Auditor General\'s functions and powers. Notes on the Controller General of Accounts will be added later.</p>'
    notes[f'{acc["name"]}|{topic_by_num[n]}'] = {'title': topic_by_num[n], 'html': hh}

json.dump(bank, open(OUT_BANK, 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(notes, open(OUT_NOTES, 'w', encoding='utf-8'), ensure_ascii=False)
print('English topics:', [(x['name'], len(x['qs'])) for x in eng_topics])
print('Accounting topics:', [(x['chapter'], x['name'][:40], len(x['qs'])) for x in acc['topics']])
print('Notes added for topics', sorted(sections))
print('Total MCQs:', sum(len(t['qs']) for s in bank for t in s['topics']))
