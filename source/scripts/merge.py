import json, sys, random, openpyxl, re
exp = json.load(open(sys.argv[1], encoding='utf-8'))
wb = openpyxl.load_workbook(sys.argv[2], read_only=True)
key = {}
for r in list(wb['Answer Key'].iter_rows(values_only=True))[2:]:
    if r and r[0] and r[1]: key[(r[0], int(r[1]))] = (r[2], r[3])
xl = {}
for ws in wb.worksheets:
    if ws.title in ('Contents', 'Answer Key'): continue
    qs = []
    for r in list(ws.iter_rows(values_only=True))[2:]:
        if not r or not isinstance(r[0], (int, float)): continue
        n = int(r[0]); opts = [str(x).strip() for x in r[2:6]]
        letter, ans = key[(ws.title, n)]
        a = 'ABCD'.index(letter.strip())
        assert opts[a].strip() == str(ans).strip(), (ws.title, n, opts, ans)
        qs.append({'q': str(r[1]).strip(), 'o': opts, 'a': a})
    xl[ws.title] = qs
print({k: len(v) for k, v in xl.items()}, file=sys.stderr)
subj = {s['name']: s for s in exp}
def add_topic(sname, tname, qs, new=False):
    if sname not in subj:
        s = {'name': sname, 'topics': [], 'new': True}; exp.append(s); subj[sname] = s
    subj[sname]['topics'].append({'name': tname, 'qs': qs, 'xl': True})
M = [('Pakistan Studies', 'Pakistan Studies', 'Pakistan Studies'),
     ('Current Affairs', 'Current Affairs', 'Mixed Current Affairs'),
     ('Islamic Studies', 'Islamic Studies', 'Mixed Islamic Studies'),
     ('General Knowledge', 'General', 'General Knowledge'),
     ('Geography', 'Geography', 'Geography'),
     ('Basic Mathematics', 'Basic Mathematics', 'Mixed Mathematics'),
     ('English', 'English', 'Mixed English'),
     ('Urdu', 'Urdu', 'Mixed Urdu'),
     ('Everyday Science', 'Everyday Science', 'Everyday Science'),
     ('Basic Computer Studies', 'Computer Science and Information Technology', 'Basic Computer Studies')]
for sheet, s, t in M: add_topic(s, t, xl[sheet])
# de-duplicate identical MCQs (same question and options) within each topic
dropped = 0
for s in exp:
    for t in s['topics']:
        seen = set(); out = []
        for q in t['qs']:
            k = (q['q'].strip().lower(), tuple(sorted(o.strip().lower() for o in q['o'])))
            if k in seen: dropped += 1; continue
            seen.add(k); out.append(q)
        t['qs'] = out
order = ['Current Affairs', 'Pakistan Studies', 'Physical Sciences', 'Biological Sciences', 'Everyday Science', 'Environment Studies', 'Food Sciences',
         'Computer Science and Information Technology', 'Basic Mathematics', 'General', 'Geography', 'English', 'Urdu', 'Islamic Studies']
exp.sort(key=lambda s: order.index(s['name']))
print('dropped dupes', dropped, 'total', sum(len(t['qs']) for s in exp for t in s['topics']), 'topics', sum(len(s['topics']) for s in exp), file=sys.stderr)
json.dump(exp, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
# spot-check sample
random.seed(3)
allx = [(k, q) for k, v in xl.items() for q in v]
for k, q in random.sample(allx, 24):
    print(k, '|', q['q'], '->', q['o'][q['a']])
