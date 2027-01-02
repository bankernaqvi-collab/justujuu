"""Recalculates the sums written in explanations (2 Jan 2027). check(q) -> None (no plain sum), True (every 'a = b' step is
right and the last value is the marked answer), or a string that says what is wrong. Only plain arithmetic is read."""
import re
from fractions import Fraction as F
_SUP = {c: str(i) for i, c in enumerate('⁰¹²³⁴⁵⁶⁷⁸⁹')}
_FR = {'½': '(1/2)', '¼': '(1/4)', '¾': '(3/4)', '⅓': '(1/3)', '⅔': '(2/3)', '⅕': '(1/5)', '⅛': '(1/8)'}
def _norm(s):
    s = re.sub(r'(?<=\d)[,  ](?=\d{3}\b)', '', s)
    s = re.sub('[' + ''.join(_SUP) + ']+', lambda m: '**' + ''.join(_SUP[c] for c in m[0]), s)
    for a, b in _FR.items(): s = s.replace(a, b)
    return s.replace('×', '*').replace('÷', '/').replace('−', '-').replace('–', '-').replace('·', '*')
_TOK = re.compile(r'\*\*|[-+*/()]|\d+(?:\.\d+)?%?')
def _val(e):
    """Exact value of a plain expression of numbers, or None."""
    e = e.strip()
    if not e or _TOK.sub('', e).strip() or not re.search(r'\d', e): return None
    t = _TOK.findall(e)
    if sum(x[0].isdigit() for x in t) > 30 or any(x == '**' and i + 1 < len(t) and t[i + 1].isdigit() and int(t[i + 1]) > 12 for i, x in enumerate(t)): return None
    p = [0]
    def atom():
        x = t[p[0]]; p[0] += 1
        if x == '(':
            v = add()
            if t[p[0]] != ')': raise ValueError
            p[0] += 1; return v
        if x == '-': return -pw()
        if x == '+': return pw()
        return F(x[:-1]) / 100 if x.endswith('%') else F(x)
    def pw():
        b = atom()
        if p[0] < len(t) and t[p[0]] == '**':
            p[0] += 1; n = atom(); return b ** int(n)
        return b
    def mul():
        v = pw()
        while p[0] < len(t) and t[p[0]] in '*/' and t[p[0]] != '**':
            o = t[p[0]]; p[0] += 1; w = pw(); v = v * w if o == '*' else v / w
        return v
    def add():
        v = mul()
        while p[0] < len(t) and t[p[0]] in '+-':
            o = t[p[0]]; p[0] += 1; w = mul(); v = v + w if o == '+' else v - w
        return v
    try:
        v = add(); return v if p[0] == len(t) else None
    except (ValueError, ZeroDivisionError, IndexError, OverflowError): return None
_UNIT = re.compile(r'(?:Rs\.?|PKR|US\$|\$)\s*|(?<=\d)\s*(?:cm|km|mm|m|g|kg|J|N|V|W|s|hours?|minutes?|days?|seconds?|units?|years?|marks?|books?|million|billion|percent|°|pages?|people|litres?|workers?|men|women)(?:[²³]|/h|/s)?(?![\w])')
def steps(ex):
    """[(left text, left value, right value)] of every 'plain sum = number' in the text."""
    out = []; s = _norm(_UNIT.sub('', ex))
    for part in re.split(r'(?<=[\w)%])[.;:]\s+|,\s+|\b(?:so|and|then|is|gives|of)\b', s):
        sides = part.split('=')
        for i in range(len(sides) - 1):
            l, r = sides[i].strip(), sides[i + 1].strip().rstrip('.')
            m = re.search(r'(?:^|[\s:])((?:[-(]*\d[\d.%]*\)*\s*(?:\*\*|[-+*/])\s*)+[-(]*\d[\d.%]*\)*(?:\s*(?:\*\*)\s*\d+)?)$', l); m2 = re.match(r'-?\(*\d+(?:\.\d+)?%?\)*(?:\s*(?:\*\*|[-+*/])\s*\(*-?\d+(?:\.\d+)?%?\)*)*(?:\s\d+/\d+)?(?=$|\s|\))', r)
            if not m or not m2: continue
            if m[1].count('(') != m[1].count(')') or re.search(r'[A-Za-z²π√^]\s*[-+*/]?\s*$', l[:m.start(1)]): continue
            left = re.sub(r'(?<=/) (\d+/\d+)$', r' (\1)', m[1]); right = re.sub(r'^(\d+) (\d+/\d+)$', r'\1 + \2', m2[0])
            v, w = _val(left), _val(right)
            if v is not None and w is not None and re.search(r'[-+*/]', m[1].lstrip('-')): out.append((m[1], v, w, right))
    return out
def near(v, w, shown):
    if re.search(r'[*/+]|(?<=\d)\s*-', shown): return abs(v - w) < F(1, 50)
    d = len(shown.rstrip('%').split('.')[1]) if '.' in shown else 0
    return abs(v - w) <= F(6, 10) / 10 ** d or (shown.endswith('%') and abs(v * 1 - w) <= F(6, 1000)) or (shown.endswith('%') and abs(v - w * 100) <= F(6, 10) / 10 ** d)
def check(q):
    st = steps(q.get('ex') or '')
    if not st: return None
    for l, v, w, sh in st:
        if not near(v, w, sh): return f'{l} = {float(v):g}, not {sh}'
    return True
