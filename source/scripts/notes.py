import json, re, sys, subprocess, html as H
from html.parser import HTMLParser
src, mcq, out = sys.argv[1:4]
raw = subprocess.run(['pandoc', src, '-t', 'html', '--wrap=none'], capture_output=True, text=True, check=True).stdout
raw = re.sub(r'<img[^>]*>', '', raw)
raw = re.sub(r'<(script|style|iframe)[^>]*>.*?</\1>', '', raw, flags=re.S)
raw = re.sub(r'\s(on\w+|style|class|id|width|height)="[^"]*"', '', raw)
raw = re.sub(r'<colgroup>.*?</colgroup>', '', raw, flags=re.S)
# split on h1/h2
parts = re.split(r'(<h[12][^>]*>.*?</h[12]>)', raw, flags=re.S)
subjects = []  # [{name, sections:[{title, html}]}]
cur = None; sec = None
txt = lambda h: H.unescape(re.sub(r'<[^>]+>', '', h)).strip()
for p in parts:
    m = re.match(r'<h([12])[^>]*>(.*?)</h\1>', p, re.S)
    if m:
        lvl, t = m.group(1), txt(m.group(2))
        if lvl == '1':
            if 'Study Notes' in t:
                name = re.sub(r'^[a-k]\.\s*', '', t.split('—')[0]).strip()
                cur = {'name': name, 'sections': []}; subjects.append(cur); sec = None
            else:
                sec = None  # tab title, skip until next notes H1
        else:
            if cur is not None:
                sec = {'title': t, 'html': ''}; cur['sections'].append(sec)
    elif sec is not None:
        sec['html'] += p
# map to MCQ topics
data = json.load(open(mcq, encoding='utf-8'))
alias = {'Computer Science and IT': 'Computer Science and Information Technology', 'Computer Science & IT': 'Computer Science and Information Technology'}
res = {}
for ns in subjects:
    sname = alias.get(ns['name'], ns['name'])
    s = next(x for x in data if x['name'] == sname)
    docs = [t for t in s['topics'] if not t.get('xl')]
    secs = ns['sections']
    if len(docs) == 1 and len(secs) > 1:  # English, Urdu, Islamic Studies: one notes page with sections
        body = ''.join(f'<h2>{H.escape(x["title"])}</h2>{x["html"]}' for x in secs)
        res[f'{sname}|{docs[0]["name"]}'] = {'title': docs[0]['name'], 'html': body}
    else:
        assert len(docs) == len(secs), (sname, len(docs), len(secs))
        for t, x in zip(docs, secs):
            res[f'{sname}|{t["name"]}'] = {'title': re.sub(r'^[ivx]+(\([a-z]\))?\.\s*', '', x['title']), 'html': x['html']}
    print(sname, len(secs), '->', len(docs), file=sys.stderr)
for k, v in list(res.items())[:62]:
    pass
print('notes pages', len(res), 'avg KB', sum(len(v['html']) for v in res.values()) // len(res) // 1000, file=sys.stderr)
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
