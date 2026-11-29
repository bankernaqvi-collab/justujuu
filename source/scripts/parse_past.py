import re, json, sys
from docx import Document
from collections import Counter
d = Document(sys.argv[1])
subj = None; out = []; q = None; bad = []
for p in d.paragraphs:
    s, t = p.style.name, p.text.strip()
    if not t: continue
    if s == 'Heading 1':
        m = re.match(r'^\d+\.\s+(.*)$', t)
        subj = {'name': m.group(1), 'qs': []} if m else None
        if subj: out.append(subj)
    elif s == 'Question' and subj:
        m = re.match(r'^(\d+)\.\s+(.*)$', t, re.S)
        q = {'n': int(m.group(1)), 'q': m.group(2).strip(), 'o': [], 'a': None, 'src': ''}
        subj['qs'].append(q)
    elif s == 'Options' and q:
        for part in re.split(r'\t+', t):
            m = re.match(r'^([A-E])\)\s*(.*)$', part.strip(), re.S)
            if m: q['o'].append(m.group(2).strip())
            elif part.strip(): bad.append(('opt', q['n'], part))
    elif s == 'Answer' and q:
        m = re.match(r'^Answer:\s*([A-E])\.\s*(.*?)\s*\|\s*(.*?)\s*(\[S\d+\])?\s*$', t)
        if not m: bad.append(('ans', q['n'], t)); continue
        q['a'] = 'ABCDE'.index(m.group(1)); ans_text = m.group(2); q['src'] = m.group(3).strip()
        if q['a'] >= len(q['o']) or q['o'][q['a']].strip().lower() != ans_text.strip().lower():
            bad.append(('mismatch', q['n'], q['o'], ans_text))
tot = sum(len(s['qs']) for s in out)
print('subjects', len(out), 'questions', tot, file=sys.stderr)
for s in out: print(' ', s['name'], len(s['qs']), Counter(len(q['o']) for q in s['qs']), file=sys.stderr)
print('problems', len(bad), file=sys.stderr); [print('  ', b, file=sys.stderr) for b in bad[:15]]
c = Counter(q['src'] for s in out for q in s['qs'])
print('exam labels', len(c), file=sys.stderr)
for k, v in sorted(c.items(), key=lambda x: -x[1]): print(f'   {v:4} {k}', file=sys.stderr)
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
