"""Helpers for writing CSS English lessons and exercises in plain Python (used by english_extra_*.py)."""
import re, html as H

AREA = {'FG': 'Grammar', 'FT': 'Grammar', 'FV': 'Vocabulary', 'FR': 'Comprehension', 'FW': 'Essay', 'FC': 'Correction', 'PS': 'Grammar', 'SS': 'Grammar', 'SV': 'Grammar', 'PA': 'Grammar', 'CE': 'Correction', 'WB': 'Vocabulary', 'SA': 'Vocabulary',
        'WS': 'Essay', 'BP': 'Essay', 'CT': 'Essay', 'TH': 'Essay', 'MO': 'Essay'}
def _area(i): return AREA[re.match(r'[A-Z]+', i).group(0)]
def _p(t): return t if t.lstrip().startswith('<') else f'<p>{t}</p>'
def _base(i, title, ins, kind, **kw):
    d = {'id': i, 'title': title, 'area': _area(i), 'ins': _p(ins) if ins else '', 'passage': '', 'items': [], 'kind': kind}
    d.update(kw); return d

def fill(i, title, ins, rows):
    return _base(i, title, ins, 'items', mode='fill', items=[_p(q) for q, a, alt in rows], answers=[a for q, a, alt in rows],
                 accept=[[a] + list(alt) for q, a, alt in rows], max=len(rows))

GRP = re.compile(r'\(([^()]*?\s/\s[^()]*?)\)')
def pick(i, title, ins, rows):
    iopts = []
    for q, a in rows:
        g = [[x.strip() for x in m.split(' / ')] for m in GRP.findall(H.unescape(re.sub('<[^>]+>', '', q)))]
        assert g and any(a in grp for grp in g) or ' ' in a, (i, q, a)
        iopts.append(g)
    return _base(i, title, ins, 'items', mode='pick', items=[_p(q) for q, a in rows], answers=[a for q, a in rows],
                 accept=[[a] for q, a in rows], iopts=iopts, max=len(rows))

def mcq(i, title, ins, rows, shuffle=True):
    import random
    L = 'abcd'
    if shuffle:
        rnd = random.Random(i); out = []
        for q, opts, r in rows:
            o = list(opts); right = o[r]; rnd.shuffle(o); out.append((q, o, o.index(right)))
        rows = out
    items = [_p(f'{q}: ' + ' '.join(f'({L[k]}) {o}' for k, o in enumerate(opts))) for q, opts, r in rows]
    return _base(i, title, ins, 'items', mode='letter', items=items, iopts=[opts for q, opts, r in rows],
                 answers=[L[r] for q, opts, r in rows], accept=[[L[r]] for q, opts, r in rows], max=len(rows))

def write(i, title, ins, rows, selfmark=False, strict=False):
    d = _base(i, title, ins, 'items', mode='write', items=[_p(q) for q, m, acc in rows], answers=[_p(m) for q, m, acc in rows],
              accept=[list(acc) for q, m, acc in rows], max=len(rows))
    if selfmark: d['selfmark'] = True
    if strict: d['strict'] = True
    return d

def written(i, title, ins, model, mx, items=None, passage=''):
    return _base(i, title, ins, 'written', model=model, max=mx, items=[_p(x) for x in (items or [])], passage=passage)

def practice(i, title, ins, model='', items=None):
    return _base(i, title, ins, 'practice', model=model, items=[_p(x) for x in (items or [])], max=0)

def group(i, title, words, pairs, sim=True):
    return _base(i, title, '', 'group', words=words, pairs=pairs, sim=sim, max=len(pairs))

def chapter(slug, title, html, exercises):
    ids = re.findall(r'<!--EX:([A-Z]+\d+)-->', html)
    assert ids == [x['id'] for x in exercises], (slug, ids)
    for x in exercises: x['chapter'] = slug
    return {'slug': slug, 'title': title, 'html': html.strip(), 'exercises': exercises}
