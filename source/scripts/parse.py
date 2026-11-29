import re, json, sys
from docx import Document
d = Document(sys.argv[1])
subjects = []  # {name, topics:[{name, qs:[]}]}
cur_subj = None; cur_topic = None; q = None
problems = []
def norm_subj(t):
    t = re.sub(r'\s*\((contd\.|continued)\)', '', t).strip()
    return t
subj_map = {}
def finish():
    global q
    if q is not None:
        if not q['o']:
            m = re.match(r'^(.*?)\s+-\s+A\)\s*(.*?)\s+-\s+B\)\s*(.*?)\s+-\s+C\)\s*(.*?)\s+-\s+D\)\s*(.*?)\s+-\s+Answer:\s*([A-D])\s*$', q['q'], re.S)
            if m:
                q = {'q': m.group(1), 'o': [m.group(i) for i in range(2,6)], 'a': 'ABCD'.index(m.group(6))}
        if len(q['o']) != 4 or q['a'] is None:
            problems.append(q)
        else:
            cur_topic['qs'].append(q)
    q = None
for p in d.paragraphs:
    s = p.style.name; t = p.text.strip()
    if not t: continue
    if s == 'Heading 1':
        finish()
        name = norm_subj(t)
        if name.startswith('Pakistan Affairs'): continue
        if name == 'f. Computer Science & IT': name = 'f. Computer Science and Information Technology'
        if name == 'f. Computer Science and Information Technology' and name in subj_map: continue
        if name not in subj_map:
            subj_map[name] = {'name': name, 'topics': []}; subjects.append(subj_map[name])
        cur_subj = subj_map[name]
    elif s == 'Heading 2':
        finish()
        name = re.sub(r'\s*\(Q1–\d+\)$', '', t)
        cur_topic = {'name': name, 'qs': []}; cur_subj['topics'].append(cur_topic)
    elif s == 'List Paragraph':
        m = re.match(r'^([A-D])\)\s*(.*)$', t, re.S)
        if m and q is not None and len(q['o']) < 4 and q['a'] is None:
            q['o'].append(m.group(2).strip()); continue
        m = re.match(r'^Answer:\s*([A-D])\b', t)
        if m and q is not None:
            q['a'] = 'ABCD'.index(m.group(1)); continue
        if q is not None and q['a'] is None and not q['o']:
            if re.search(r'\s-\s+Answer:\s*[A-D]\s*$', q['q']):
                finish(); q = {'q': t, 'o': [], 'a': None}; continue
            q['q'] += '\n' + t; continue  # multi-paragraph question
        if q is not None and q['a'] is not None and q['o']:
            finish()
        elif q is not None:
            problems.append(dict(q, extra=t)); q = None
        q = {'q': t, 'o': [], 'a': None}
    else:
        pass
finish()
print('subjects', len(subjects), 'topics', sum(len(s['topics']) for s in subjects),
      'questions', sum(len(t['qs']) for s in subjects for t in s['topics']), 'problems', len(problems), file=sys.stderr)
for s in subjects:
    print(s['name'], [len(t['qs']) for t in s['topics']], file=sys.stderr)
for pr in problems[:20]: print('PROB', pr, file=sys.stderr)
for sj in subjects:
    sj['name'] = re.sub(r'^[a-k]\.\s+', '', sj['name'])
    for tp in sj['topics']:
        n = re.sub(r'^Part [A-Z]:\s*', '', tp['name'])
        n = re.sub(r'^[a-k]\.[ivx]+\s+', '', n)
        n = re.sub(r'^[a-k]\.\s+(English|Urdu|Islamic Studies):\s*', '', n)
        tp['name'] = n
json.dump(subjects, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
