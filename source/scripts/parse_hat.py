"""HEC HAT practice bank -> source/data/hat.json

Usage: python3 parse_hat.py <inputs/hat dir> <out hat.json>
Input: bank.docx (owner's "HEC HAT Practice Bank": Verbal, Analytical and Quantitative Reasoning, each numbered 1-1500 with
an answer key after it; passages / logic sets / argument sets are a Heading 2 followed by a stem paragraph).
A passage or set stem is put before its question, separated by a blank line (shown as a line break on the site).
Every question whose answer can be worked out is checked: arithmetic, algebra, sequences, geometry, complex numbers,
probability (Quantitative), ordering puzzles by trying all orders and argument sets (Analytical), passage figures (Verbal).
Questions that fail a check are left out and listed.
"""
import json, os, re, sys, itertools, math
from fractions import Fraction
import docx

INP, OUT = sys.argv[1], sys.argv[2]
P = [p for p in docx.Document(os.path.join(INP, 'bank.docx')).paragraphs]
CATS = ['Verbal Reasoning', 'Analytical Reasoning', 'Quantitative Reasoning']

def split_opts(t):
    parts = [x.strip() for x in re.split(r'\s{3,}|\t+', t.strip()) if x.strip()]
    if len(parts) == 4 and all(x.startswith(L + '. ') for x, L in zip(parts, 'ABCD')): return [x[3:].strip() for x in parts]
    m = re.match(r'^A\.\s(.*?)\sB\.\s(.*?)\sC\.\s(.*?)\sD\.\s(.*)$', t.strip())
    return [g.strip() for g in m.groups()] if m else None

cat, stem, inkey, Q, KEY = None, '', False, {c: {} for c in CATS}, {c: {} for c in CATS}
i = 0
while i < len(P):
    t, s = P[i].text.strip(), P[i].style.name
    if s == 'Title' and t in CATS: cat, stem, inkey = t, '', False; i += 1; continue
    if s.startswith('Heading 1'):
        inkey = t.startswith('Answer key'); stem = ''; i += 1; continue
    if s.startswith('Heading 2'):
        stem = P[i + 1].text.strip(); i += 2; continue
    if cat and inkey:
        for n, l in re.findall(r'(\d+)\.\s*([A-D])', t): KEY[cat][int(n)] = 'ABCD'.index(l)
        i += 1; continue
    m = re.match(r'^(\d+)\.\s+(.*)$', t)
    if cat and m and i + 1 < len(P):
        o = split_opts(P[i + 1].text)
        if o:
            Q[cat][int(m.group(1))] = {'q': m.group(2).strip(), 'o': o, 'stem': stem}; i += 2; continue
    if cat and t and not m and s == 'Normal' and not t.startswith('A. '):
        pass
    i += 1
for c in CATS:
    assert sorted(Q[c]) == list(range(1, 1501)), (c, len(Q[c]))
    assert sorted(KEY[c]) == list(range(1, 1501)), (c, len(KEY[c]))

# ------------------------------------------------------------------ checks
def num(x):
    x = x.replace('−', '-').replace(',', '').strip()
    try: return Fraction(x)
    except Exception: return None
def cplx(x):
    x = x.replace('−', '-').replace(' ', '')
    m = re.fullmatch(r'(-?\d+)([+-]\d*)i', x)
    if not m: return None
    im = m.group(2); im = 1 if im == '+' else -1 if im == '-' else int(im)
    return complex(int(m.group(1)), im)
def mul(a, b): return a * b
def parse_c(s):   # "(3 + 2i)" -> complex
    s = s.replace('−', '-').replace(' ', '')
    m = re.fullmatch(r'\((-?\d+)([+-]\d*)i\)', s)
    if not m: return None
    im = m.group(2); im = 1 if im == '+' else -1 if im == '-' else int(im)
    return complex(int(m.group(1)), im)

def quant(q):
    Rq = q.replace('−', '-')
    pats = [
     (r'A bag contains (\d+) red and (\d+) blue balls\. What is the probability of drawing a red ball\?', lambda r, b: Fraction(int(r), int(r) + int(b))),
     (r'Find the probability of drawing a red ball from a bag with (\d+) red and (\d+) blue balls\.', lambda r, b: Fraction(int(r), int(r) + int(b))),
     (r'A buyer purchases (\d+) notebooks at Rs\. (\d+) each and (\d+) pens at Rs\. (\d+) each\. What is the change from Rs\. (\d+)\?', lambda a, b, c, d, e: int(e) - int(a) * int(b) - int(c) * int(d)),
     (r'A price of Rs\. (\d+) is reduced by (\d+)%\. Find the new price\.', lambda p, r: Fraction(int(p) * (100 - int(r)), 100)),
     (r'A shop sells (\d+) books at Rs\. (\d+) each and (\d+) pens at Rs\. (\d+) each\. Find the total cost\.', lambda a, b, c, d: int(a) * int(b) + int(c) * int(d)),
     (r'A vehicle travels (\d+) km in (\d+) hours\. Find its average speed in km/h\.', lambda d, t: Fraction(int(d), int(t))),
     (r'Evaluate (\d+)\^(\d+) - (\d+)\^(\d+) \+ (\d+)\.', lambda a, b, c, d, e: int(a) ** int(b) - int(c) ** int(d) + int(e)),
     (r'Evaluate \((\d+)/(\d+) \+ (\d+)/(\d+)\) × (\d+)\.', lambda a, b, c, d, e: (Fraction(int(a), int(b)) + Fraction(int(c), int(d))) * int(e)),
     (r'Evaluate log base (\d+) of \((\d+)\^(\d+) × (\d+)\^(\d+)\)\.', lambda b, x, m, y, n: Fraction(int(m) + int(n)) if b == x == y else None),
     (r'Find (\d+)% of (\d+)\.', lambda p, x: Fraction(int(p) * int(x), 100)),
     (r'Find term (\d+) of an arithmetic progression with first term (-?\d+) and difference (-?\d+)\.', lambda n, a, d: int(a) + (int(n) - 1) * int(d)),
     (r'Find term (\d+) of the arithmetic progression with first term (-?\d+) and common difference (-?\d+)\.', lambda n, a, d: int(a) + (int(n) - 1) * int(d)),
     (r'Find the area of a triangle with base (\d+) and height (\d+)\.', lambda b, h: Fraction(int(b) * int(h), 2)),
     (r'Find the larger root of \(x - (\d+)\)\(x \+ (\d+)\) = 0\.', lambda a, b: int(a)),
     (r'Find the least common multiple of (\d+) and (\d+)\.', lambda a, b: int(a) * int(b) // math.gcd(int(a), int(b))),
     (r'Find the mean of (\d+), (\d+), and (\d+)\.', lambda a, b, c: Fraction(int(a) + int(b) + int(c), 3)),
     (r'Find the perimeter of a rectangle with sides (\d+) and (\d+)\.', lambda a, b: 2 * (int(a) + int(b))),
     (r'Find the simple interest on Rs\. (\d+) at (\d+)% per year for (\d+) years\.', lambda p, r, t: Fraction(int(p) * int(r) * int(t), 100)),
     (r'Find the smaller angle in degrees between clock hands at (\d+):(\d\d)\.', lambda h, m: min(abs(30 * (int(h) % 12) - Fraction(11, 2) * int(m)), 360 - abs(30 * (int(h) % 12) - Fraction(11, 2) * int(m)))),
     (r'Find the sum of the first (\d+) terms of an arithmetic progression with first term (-?\d+) and difference (-?\d+)\.', lambda n, a, d: Fraction(int(n) * (2 * int(a) + (int(n) - 1) * int(d)), 2)),
     (r'Find the volume of a cuboid with dimensions (\d+), (\d+), (\d+)\.', lambda a, b, c: int(a) * int(b) * int(c)),
     (r'Solve for x: (\d+)x \+ (\d+) = (\d+)\.', lambda a, b, c: Fraction(int(c) - int(b), int(a))),
     (r'Solve for x: (\d+)x - (\d+) = (\d+)\.', lambda a, b, c: Fraction(int(c) + int(b), int(a))),
     (r'Find the next term: (-?\d+), (-?\d+), (-?\d+), (-?\d+), \.\.\.', lambda a, b, c, d: (int(d) + (int(d) - int(c))) if int(b) - int(a) == int(c) - int(b) == int(d) - int(c) else (Fraction(int(d)) * Fraction(int(d), int(c)) if int(a) and Fraction(int(b), int(a)) == Fraction(int(c), int(b)) == Fraction(int(d), int(c)) else None)),
    ]
    for pat, f in pats:
        m = re.fullmatch(pat, Rq)
        if m: return ('num', f(*m.groups()))
    m = re.fullmatch(r'Find the degree of (?:the polynomial )?(.+)\.', Rq)
    if m:
        best = 0
        for term in m.group(1).split('+'):
            dg = 0
            for v, e in re.findall(r'([a-z])(?:\^(\d+))?', term.strip()): dg += int(e or 1)
            best = max(best, dg)
        return ('num', best)
    m = re.fullmatch(r'Find the (real part|imaginary coefficient|conjugate) of (\(.+?\))\s*([+(].*)', Rq)
    if m:
        a = parse_c(m.group(2)); rest = m.group(3).strip().rstrip('.')
        if rest.startswith('+'): b = parse_c(rest[1:].strip()); z = a + b if b is not None else None
        else: b = parse_c(rest); z = a * b if b is not None else None
        if z is None: return None
        if m.group(1) == 'real part': return ('num', int(z.real))
        if m.group(1) == 'imaginary coefficient': return ('num', int(z.imag))
        return ('cplx', complex(z.real, -z.imag))
    return None

def check_quant(q, o, a):
    r = quant(q['q'])
    if r is None: return None
    kind, val = r
    if val is None: return None
    if kind == 'cplx':
        got = [cplx(x) for x in o]
        return got[a] == val and got.count(val) == 1
    got = [num(x) for x in o]
    return got[a] == val and got.count(val) == 1

def order_constraints(stem):
    m = re.match(r'Six \w+ \(([A-Z](?:, [A-Z]){5})\) occupy positions 1–6, once each\.\s*(.*)$', stem)
    if not m: return None
    L = m.group(1).split(', '); rules = []
    for cl in re.split(r'[;.]\s*', m.group(2)):
        cl = cl.strip()
        if not cl: continue
        mm = re.fullmatch(r'([A-Z]) precedes ([A-Z])(?: and ([A-Z]))?', cl)
        if mm:
            rules += [('<', mm.group(1), y) for y in mm.groups()[1:] if y]; continue
        mm = re.fullmatch(r'([A-Z]) and ([A-Z]) (?:occupy consecutive positions|are consecutive)', cl)
        if mm: rules.append(('adj', mm.group(1), mm.group(2))); continue
        return None
    return L, rules
def ok(order, rules):
    pos = {x: i for i, x in enumerate(order)}
    return all((pos[a] < pos[b]) if k == '<' else abs(pos[a] - pos[b]) == 1 for k, a, b in rules)
def check_order(q, o, a):
    c = order_constraints(q['stem'])
    if not c: return None
    L, rules = c; text = q['q']
    if text in ('Which order is acceptable?', 'Which order is NOT acceptable?'):
        good = [ok([x.strip() for x in opt.split(',')], rules) for opt in o]
        want = text == 'Which order is acceptable?'
        return good[a] == want and good.count(want) == 1
    m = re.fullmatch(r'If ([A-Z]) is in position (\d), (?:which|what) is the complete list of possible positions for ([A-Z])\?', text)
    if m:
        x, p, y = m.group(1), int(m.group(2)) - 1, m.group(3)
        poss = sorted({perm.index(y) + 1 for perm in itertools.permutations(L) if perm.index(x) == p and ok(perm, rules)})
        got = [sorted(int(v) for v in re.findall(r'\d', opt)) for opt in o]
        return got[a] == poss and got.count(poss) == 1
    return None
ARG = {'Which fact most weakens the claim?': 'Comparable sites without the policy saw the same proportional rise',
       'Which fact most strengthens the claim?': 'Comparable sites without the policy showed no rise, with other conditions similar',
       'Which assumption is required by the claim?': 'No other factor accounted for any of the increase'}
def check_arg(q, o, a):
    if q['q'] in ARG: return o[a] == ARG[q['q']]
    if q['q'].startswith('Which conclusion follows directly from the figures?'):
        m = re.search(r'Recorded (\w+) rose from (\d+) to (\d+)', q['stem'])
        return bool(m) and o[a] == f'Recorded {m.group(1)} increased by {int(m.group(3)) - int(m.group(2))}'
    return None
def check_passage(q, o, a):
    st, text = q['stem'], q['q']
    m = re.search(r'first (?:audit recorded|month,) (\d+) (?:incidents|reports were received); (?:the next recorded|in the second month,) (\d+)', st)
    if not m: return None
    x, y = int(m.group(1)), int(m.group(2))
    if text.startswith('By how many') or text.startswith('How did the recorded incidents'):
        return str(y - x) in o[a]
    sl = st.lower()
    def only(words):   # the key option, and no other option, is supported by the passage
        hits = [any(w in sl for w in words(x)) for x in o]
        return hits[a] and hits.count(True) == 1
    if text in ('What prompted the new system?', 'What prompted the introduction of the register?'):
        return only(lambda x: [x.lower()])
    if text == 'What was the purpose of the register?':
        return only(lambda x: [x.lower().replace('to ', '', 1)])
    if text in ('What possible explanation was offered?', 'What explanation did the supervisor offer?'):
        return only(lambda x: [x.lower()] if x.lower().split()[0] in ('improved', 'easier') else [x.lower()])
    if text in ('What was proposed before changing policy?', 'What did the supervisor recommend?'):
        return only(lambda x: [w for w in x.lower().split() if w in ('audit', 'review')])
    if text.startswith('How many reports were received'):
        return (str(y) if 'second' in text else str(x)) in o[a] if ('second' in text or 'first' in text) else None
    return None

out, fails, checked, SENT = {}, [], 0, {}
TOPIC_OF = {}
def vtopic(q):
    t = q['q']
    if q['stem']: return 'Reading comprehension'
    if t.startswith('Choose the word most nearly'): return 'Synonyms and antonyms'
    if t.startswith('Analogy:'): return 'Analogies'
    return 'Sentence completion and correction'
def atopic(q):
    return 'Critical reasoning: arguments' if q['q'] in ARG or q['q'].startswith('Which conclusion') else 'Ordering and conditional logic'
def qtopic(q):
    t = q['q']
    if re.search(r'complex|real part|imaginary|conjugate', t): return 'Complex numbers'
    if re.search(r'probability|mean of', t): return 'Probability and statistics'
    if re.search(r'term|next term|progression', t): return 'Sequences and series'
    if re.search(r'triangle|rectangle|cuboid|clock', t): return 'Geometry and measurement'
    if re.search(r'Solve for x|root|degree|log base|\^', t): return 'Algebra, logarithms and polynomials'
    return 'Arithmetic: percentages, profit, interest and speed'
for c in CATS:
    for n in range(1, 1501):
        q, a = Q[c][n], KEY[c][n]
        if c == 'Quantitative Reasoning': r = check_quant(q, q['o'], a); tp = qtopic(q)
        elif c == 'Analytical Reasoning': r = check_order(q, q['o'], a) if not (q['q'] in ARG or q['q'].startswith('Which conclusion')) else check_arg(q, q['o'], a); tp = atopic(q)
        else:
            tp = vtopic(q)
            if q['stem']: r = check_passage(q, q['o'], a)
            elif tp == 'Analogies':
                words = set(re.findall(r'[A-Z]+', q['q'].split(':', 1)[1]))
                fresh = [x.upper() not in words for x in q['o']]
                r = fresh[a] and fresh.count(True) == 1
            elif tp == 'Sentence completion and correction':
                # the same sentence pattern (whoever its subject) must always have the same answer
                k = re.sub(r'^Complete: The \w+ ', 'Complete: The X ', q['q'])
                SENT.setdefault(k, set()).add(q['o'][a]); r = None
            else: r = None
        if r is not None: checked += 1
        if r is False: fails.append((c, n, q['q'][:90], q['o'], 'ABCD'[a])); continue
        if len(set(q['o'])) < 4 and c != 'Verbal Reasoning': fails.append((c, n, 'duplicate options', q['o'], 'ABCD'[a])); continue
        text = (q['stem'] + '\n\n' + q['q']) if q['stem'] else q['q']
        out.setdefault(c, {}).setdefault(tp, []).append({'q': text, 'o': q['o'], 'a': a})
bad_sent = {k: v for k, v in SENT.items() if len(v) > 1}
print('sentence patterns:', len(SENT), 'inconsistent:', len(bad_sent)); [print('  INCONSISTENT', k, v) for k, v in list(bad_sent.items())[:10]]
# ------------------------------------------------------------------ trim repetition (owner's choice, 3 Dec 2026)
# The bank repeats each pattern many times with different names or numbers. Keep a varied sample of each pattern
# (spread evenly through the bank) so the practice stays varied and every topic fits on one page.
def spread(items, k):
    if len(items) <= k: return items
    return [items[round(i * (len(items) - 1) / (k - 1))] for i in range(k)] if k > 1 else items[:1]
def by_stem(qs):   # groups of questions sharing one passage or puzzle, in order
    groups, cur, last = [], [], None
    for q in qs:
        st = q['q'].split('\n\n')[0]
        if cur and st != last: groups.append(cur); cur = []
        cur.append(q); last = st
    if cur: groups.append(cur)
    return groups
def keep_groups(qs, fam, plan):   # plan: family -> number of passages/puzzles to keep
    gs = by_stem(qs); out_ = []
    for f, k in plan.items(): out_ += [q for g in spread([g for g in gs if fam(g[0]['q']) == f], k) for q in g]
    return out_
def keep_patterns(qs, key, k):    # same pattern, different names/numbers: keep k of each
    pats = {}
    for q in qs: pats.setdefault(key(q['q']), []).append(q)
    return [q for v in pats.values() for q in spread(v, k)]
before = sum(len(v) for c in out.values() for v in c.values())
V, A, Qn = out['Verbal Reasoning'], out['Analytical Reasoning'], out['Quantitative Reasoning']
V['Reading comprehension'] = keep_groups(V['Reading comprehension'], lambda t: 'register' in t.split('\n\n')[0], {True: 10, False: 10})
V['Sentence completion and correction'] = keep_patterns(V['Sentence completion and correction'], lambda t: re.sub(r'^Complete: The \w+ ', '', t), 3)
A['Ordering and conditional logic'] = keep_groups(A['Ordering and conditional logic'], lambda t: bool(re.search(r'precedes [A-Z] and [A-Z]', t)), {True: 15, False: 20})
A['Critical reasoning: arguments'] = keep_groups(A['Critical reasoning: arguments'], lambda t: 1, {1: 10})
for tn in list(Qn): Qn[tn] = keep_patterns(Qn[tn], lambda t: re.sub(r'-?\d+(\.\d+)?', '#', t.replace('−', '-')), 10)
print('kept', sum(len(v) for c in out.values() for v in c.values()), 'of', before, 'after trimming repetition')
ORDER = {'Verbal Reasoning': ['Synonyms and antonyms', 'Analogies', 'Sentence completion and correction', 'Reading comprehension'],
         'Analytical Reasoning': ['Ordering and conditional logic', 'Critical reasoning: arguments'],
         'Quantitative Reasoning': ['Arithmetic: percentages, profit, interest and speed', 'Algebra, logarithms and polynomials', 'Sequences and series', 'Geometry and measurement', 'Probability and statistics', 'Complex numbers']}
res = {'categories': [{'name': c, 'topics': [{'name': t, 'qs': out[c][t]} for t in ORDER[c] if t in out[c]]} for c in CATS]}
assert all(t in ORDER[c] for c in CATS for t in out[c]), {c: list(out[c]) for c in CATS}
json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
print('checked automatically:', checked, 'of 4500; failed and left out:', len(fails))
for f in fails[:40]: print('  FAIL', f)
for c in res['categories']: print(c['name'], [(t['name'], len(t['qs'])) for t in c['topics']])
