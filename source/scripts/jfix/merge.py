"""Merge the batch files jfix/bNNN.py (new wrong options, by index into inputs/judicial/tofix_20261223.json) into
source/data/judicial_fixes.json. Checks: three distinct options, none equal to the answer; reports answers still much longer."""
import json, os, glob, importlib.util, re
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(H)))
TF = json.load(open(os.path.join(ROOT, 'source', 'inputs', 'judicial', 'tofix_20261223.json'), encoding='utf-8'))
OUTF = os.path.join(ROOT, 'source', 'data', 'judicial_fixes.json')
out = {}
for f in sorted(glob.glob(os.path.join(H, 'b*.py'))):
    sp = importlib.util.spec_from_file_location('b', f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    for i, ws in m.W.items():
        r = TF[i]; ent = {'q': r['q'], 'a': r['a']}
        if ws == 'drop': ent['drop'] = True
        elif isinstance(ws, dict): ent.update(ws)
        else: ent['w'] = ws
        w = ent.get('w')
        if w:
            assert len(w) == 3 and len({x.lower() for x in w + [ent.get('na', r['a'])]}) == 4, (f, i, w)
            A = ent.get('na', r['a'])
            if len(A) > 1.5 * max(map(len, w)) and len(A) > 25: print('still long', os.path.basename(f), i, A[:50])
        out[(r['q'], r['a'])] = ent
# questions outside the to-fix list: explanations and drops by stem (answer taken from the bank)
import openpyxl
sp = importlib.util.spec_from_file_location('extra', os.path.join(H, 'extra.py')); X = importlib.util.module_from_spec(sp); sp.loader.exec_module(X)
wb = openpyxl.load_workbook(os.path.join(ROOT, 'source', 'inputs', 'judicial', 'bank.xlsx'), read_only=True)
for r in list(wb['MCQ Bank'].iter_rows(values_only=True))[1:]:
    q = re.sub(r'\s+', ' ', str(r[3])).strip(); o = [str(x).strip() for x in r[4:8]]; a = o['ABCD'.index(r[8].strip())]
    if q in X.EX: out.setdefault((q, a), {'q': q, 'a': a}); out[(q, a)]['ex'] = X.EX[q]
    if q in X.DROP: out[(q, a)] = {'q': q, 'a': a, 'drop': True}
miss = [q for q in list(X.EX) + X.DROP if not any(k[0] == q for k in out)]
if miss: print('extra.py matched nothing:', miss)
json.dump(list(out.values()), open(OUTF, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('fixes', len(out))
