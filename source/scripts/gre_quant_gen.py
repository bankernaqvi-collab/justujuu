"""Quantitative practice questions made by computation (GRE audit, 28 Dec 2026: 'expand the bank'; 'step-by-step solutions').

Each family below writes one kind of GRE question from chosen numbers, computes the answer in Python, builds wrong options from
the usual mistakes, and writes a worked solution with the same numbers. variants() -> practice items in the gre_items format
(t: mc / ma / qc / ne). The numbers differ from variant to variant; the mocks' questions are never used here (parse_gre checks).
"""
import random
from fractions import Fraction as F
from math import comb, factorial, gcd, pi, sqrt

QC = ['Quantity A is greater.', 'Quantity B is greater.', 'The two quantities are equal.',
      'The relationship cannot be determined from the information given.']


def fm(x):
    """number -> text: 1,250 · 2.5 · 3/4 · −2"""
    if isinstance(x, F):
        if x.denominator == 1: x = x.numerator
        else: return f'{"−" if x < 0 else ""}{abs(x.numerator)}/{x.denominator}'
    if isinstance(x, float):
        if abs(x - round(x)) < 1e-9: x = int(round(x))
        else: s = f'{x:.4f}'.rstrip('0').rstrip('.'); return s.replace('-', '−')
    s = f'{abs(x):,}'
    return ('−' if x < 0 else '') + s


SUP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')
sup = lambda n: str(n).translate(SUP)
ordn = lambda n: f'{n}' + ('th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th'))


def fpi(x):
    x = F(x)
    if x == 1: return 'π'
    if x.denominator == 1: return f'{x.numerator}π'
    return f'{x.numerator if x.numerator != 1 else ""}π/{x.denominator}'


def ne_val(x, frac=False):
    if isinstance(x, F) and x.denominator != 1 and not frac and 10 ** 4 % x.denominator == 0: return f'{float(x):.4f}'.rstrip('0').rstrip('.')
    if isinstance(x, F): return f'{x.numerator}/{x.denominator}' if x.denominator != 1 else str(x.numerator)
    if isinstance(x, float) and abs(x - round(x)) > 1e-9: return f'{x:.4f}'.rstrip('0').rstrip('.')
    return str(int(round(x)))


def opts(ans, wrong, rnd, n=5, key=None):
    """the answer plus distinct wrong options (common mistakes first, then near values), sorted when numeric"""
    out = [ans]
    for w in wrong:
        if w not in out and len(out) < n: out.append(w)
    k = 1
    while len(out) < n:
        for c in (ans + k, ans - k) if isinstance(ans, (int, F)) else (ans * (1 + 0.1 * k), ans * (1 - 0.1 * k)):
            if c not in out and len(out) < n and (not isinstance(c, (int, F)) or c > 0 or ans <= 0): out.append(c)
        k += 1
    try: out.sort(key=key or (lambda v: float(v)))
    except TypeError: rnd.shuffle(out)
    return out


def MC(s, ans, wrong, ex, cat, lv, rnd, f=fm, key=None):
    o = opts(ans, wrong, rnd, key=key)
    so = [f(x) for x in o]
    assert len(set(so)) == len(so), (s, so)
    return {'t': 'mc', 'm': 'Q', 's': s, 'o': so, 'a': [o.index(ans)], 'ex': ex, 'cat': cat, 'lv': lv}


def NE(s, ans, ex, cat, lv, unit=''):
    it = {'t': 'ne', 'm': 'Q', 's': s, 'a': ne_val(ans, 'fraction' in s), 'ex': ex, 'cat': cat, 'lv': lv}
    if unit: it['unit'] = unit
    return it


def QCi(pre, a, b, va, vb, ex, cat, lv, d=False):
    ans = 3 if d else (0 if va > vb else 1 if vb > va else 2)
    return {'t': 'qc', 'm': 'Q', 's': pre, 'qa': a, 'qb': b, 'o': QC, 'a': [ans], 'ex': ex, 'cat': cat, 'lv': lv}


FAM = []


def fam(n):
    def deco(f): FAM.append((f.__name__, f, n)); return f
    return deco


# ------------------------------------------------------------------ arithmetic
@fam(7)
def percent_of(r):
    p = r.choice([15, 20, 25, 30, 35, 40, 45, 60, 75]); v = p * r.randint(2, 12) // 5 * 5 // 5
    num = F(v * 100, p)
    if num.denominator != 1 or v == 0: return None
    q = r.choice([x for x in (10, 30, 40, 55, 65, 70, 80, 90, 120, 150) if x != p])
    ans = num * q / 100
    return NE(f'If {p}% of a number is {fm(v)}, what is {q}% of the number?', ans if ans.denominator > 1 else int(ans),
              f'Step 1: the number is {fm(v)} ÷ {p/100:g} = {fm(num)}. Step 2: {q}% of {fm(num)} = {q/100:g} × {fm(num)} = {fm(ans)}. Shortcut: multiply {fm(v)} by {q}/{p}.', 'arith', 1)


@fam(8)
def successive(r):
    a = r.choice([10, 20, 25, 30, 40, 50]); b = r.choice([10, 20, 25, 30, 40]); up = r.random() < 0.5
    f1, f2 = (1 + F(a, 100), 1 - F(b, 100)) if up else (1 - F(a, 100), 1 + F(b, 100))
    tot = f1 * f2 - 1
    w = (F(a - b, 100) if up else F(b - a, 100))
    word = f'rises by {a}% and then falls by {b}%' if up else f'falls by {a}% and then rises by {b}%'
    ans = tot * 100
    if ans.denominator != 1 or ans == w * 100: return None
    return MC(f'A price {word}. What is the overall percent change?', ans, [w * 100, -ans, F(a + b), F(-(a + b))],
              f'Multiply the factors: {fm(f1)} × {fm(f2)} = {fm(f1 * f2)}. That is {"an increase" if tot > 0 else "a decrease" if tot < 0 else "no change"} of {fm(abs(ans))}%. (Adding the percents gives {fm(w * 100)}%, the usual mistake: the second change is taken on a different amount.)',
              'arith', 2, r, f=lambda x: (fm(x) + '%') if x != 0 else '0%')


@fam(7)
def reverse_percent(r):
    d = r.choice([10, 15, 20, 25, 30, 40]); orig = r.choice(range(40, 400, 20))
    price = F(orig * (100 - d), 100)
    if price.denominator != 1: return None
    wrong = [price * (1 + F(d, 100)), price + d, F(orig) + 10, F(orig) - 10]
    return MC(f'After a discount of {d}%, a coat costs ${fm(price)}. What was the price before the discount?', F(orig), wrong,
              f'The sale price is {100 - d}% of the original, so original = {fm(price)} ÷ {(100 - d)/100:g} = {orig}. (Adding {d}% to the sale price gives {fm(float(wrong[0]))}, which is wrong because the {d}% was of the original price.)', 'arith', 2, r, f=lambda x: '$' + fm(float(x)))


@fam(7)
def ratio_chain(r):
    a, b = r.randint(2, 7), r.randint(2, 7); c, d = r.randint(2, 7), r.randint(2, 7)
    if gcd(a, b) != 1 or gcd(c, d) != 1 or b == c: return None
    x, z = a * c, b * d; g = gcd(x, z); ans = f'{x // g} : {z // g}'
    wrong = [f'{a} : {d}', f'{a + c} : {b + d}', f'{a * d // gcd(a * d, b * c)} : {b * c // gcd(a * d, b * c)}', f'{z // g} : {x // g}']
    o = list(dict.fromkeys([ans] + [w for w in wrong if w != ans and w.split(' : ')[0] != w.split(' : ')[1]]))[:5]
    while len(o) < 5: o.append(f'{x // g + len(o)} : {z // g}')
    r.shuffle(o)
    return {'t': 'mc', 'm': 'Q', 's': f'If a : b = {a} : {b} and b : c = {c} : {d}, what is a : c?', 'o': o, 'a': [o.index(ans)], 'cat': 'arith', 'lv': 2,
            'ex': f'Make b the same in both ratios. Multiply the first by {c} and the second by {b}: a : b = {a * c} : {b * c} and b : c = {b * c} : {b * d}. So a : c = {a * c} : {b * d} = {ans}.'}


@fam(8)
def work_together(r):
    a, b = r.sample([2, 3, 4, 5, 6, 8, 9, 10, 12, 15], 2)
    t = F(a * b, a + b)
    return NE(f'Pipe A alone fills a tank in {a} hours and pipe B alone in {b} hours. How many hours do they take to fill it together? Give your answer as a fraction or a whole number.', t,
              f'Add the rates: 1/{a} + 1/{b} = {fm(F(1, a) + F(1, b))} of the tank an hour. Time = 1 ÷ {fm(F(1, a) + F(1, b))} = {fm(t)} hours. Check with the shortcut ab/(a + b) = {a * b}/{a + b} = {fm(t)}. Averaging the two times is the usual mistake.', 'arith', 2)


@fam(7)
def avg_speed(r):
    a, b = r.sample([30, 40, 45, 48, 50, 60, 72, 80, 90, 120], 2)
    v = F(2 * a * b, a + b)
    if v.denominator != 1: return None
    return MC(f'A car drives from town X to town Y at {a} km/h and returns along the same road at {b} km/h. What is its average speed for the whole trip, in km/h?', v, [F(a + b, 2)],
              f'Let the distance be d. Time = d/{a} + d/{b}. Average speed = 2d ÷ (d/{a} + d/{b}) = 2 × {a} × {b}/({a} + {b}) = {fm(v)}. It is less than {fm(F(a + b, 2))}, the average of the two speeds, because the car spends longer at the slower speed.', 'arith', 2, r)


@fam(7)
def remainder_mult(r):
    d = r.choice([6, 7, 8, 9, 11, 12, 13]); rem = r.randint(2, d - 1); k = r.randint(2, 7)
    ans = (k * rem) % d
    return NE(f'When the integer n is divided by {d}, the remainder is {rem}. What is the remainder when {k}n is divided by {d}?', ans,
              f'Write n = {d}q + {rem}. Then {k}n = {k * d}q + {k * rem}. The first part is a multiple of {d}, so only {k * rem} matters: {k * rem} = {d} × {k * rem // d} + {ans}. The remainder is {ans}. Check with n = {rem}: {k * rem} ÷ {d} leaves {ans}.', 'arith', 2)


@fam(7)
def units_digit(r):
    b = r.choice([2, 3, 7, 8, 4, 9]); n = r.randint(23, 99)
    cyc = []
    x = b % 10
    while x not in cyc: cyc.append(x); x = (x * b) % 10
    ans = pow(b, n, 10)
    k = n % len(cyc) or len(cyc)
    return NE(f'What is the units digit of {b}{sup(n)}?', ans,
              f'Units digits of powers of {b} repeat: {", ".join(map(str, cyc))}, a cycle of {len(cyc)}. {n} ÷ {len(cyc)} leaves {n % len(cyc)}, so take place {k} in the cycle: {ans}.', 'arith', 2)


@fam(7)
def inc_exc(r):
    p, q = r.sample([3, 4, 5, 6, 7], 2); N = r.choice([100, 120, 150, 200, 250, 300])
    l = p * q // gcd(p, q)
    ans = N // p + N // q - N // l
    return NE(f'How many integers from 1 to {N} inclusive are divisible by {p} or by {q}?', ans,
              f'Multiples of {p}: {N} ÷ {p} → {N // p}. Multiples of {q}: {N // q}. Those counted twice are multiples of both, that is of {l} (the LCM): {N // l}. Total = {N // p} + {N // q} − {N // l} = {ans}.', 'arith', 2)


@fam(7)
def num_factors(r):
    a, b, c = r.randint(1, 5), r.randint(0, 3), r.randint(0, 2)
    n = 2 ** a * 3 ** b * 5 ** c
    if n < 40: return None
    ans = (a + 1) * (b + 1) * (c + 1)
    parts = [f'2{sup(a)}'] + ([f'3{sup(b)}'] if b else []) + ([f'5{sup(c)}'] if c else [])
    return NE(f'How many positive factors does {fm(n)} have?', ans,
              f'Prime factorisation: {fm(n)} = {" × ".join(parts)}. A factor chooses each exponent from 0 up to its power, so the count is {" × ".join(str(e + 1) for e in [a] + ([b] if b else []) + ([c] if c else []))} = {ans}.', 'arith', 2)


@fam(6)
def interest_diff(r):
    P = r.choice([1000, 2000, 4000, 5000, 8000, 10000]); rt = r.choice([5, 10, 20])
    si = F(P * rt * 2, 100); ci = F(P * (100 + rt) ** 2, 10000) - P   # exact: whole-number division had cut $12.50 to $12 (review of 1 Jan 2027)
    money = lambda x: fm(int(x)) if F(x).denominator == 1 else f'{float(x):,.2f}'
    return NE(f'${fm(P)} is invested for 2 years at {rt}% a year. How many dollars more does compound interest (compounded yearly) earn than simple interest?', ci - si,
              f'Simple interest: {fm(P)} × {rt/100:g} × 2 = {money(si)}. Compound: {fm(P)} × {1 + rt/100:g}² = {money(P + ci)}, interest {money(ci)}. Difference = {money(ci - si)}: the interest on the first year’s interest ({money(F(P * rt, 100))} × {rt/100:g}).', 'arith', 2, unit='$')


@fam(7)
def mixture(r):
    x, y = r.choice([10, 20, 30, 40]), r.choice([10, 20, 30, 60])
    a, b = r.choice([10, 20, 30, 40]), r.choice([50, 60, 70, 80])
    v = F(x * a + y * b, x + y)
    if v.denominator != 1: return None
    return NE(f'{x} litres of a {a}% salt solution are mixed with {y} litres of a {b}% salt solution. What percent of the mixture is salt?', v,
              f'Salt: {x} × {a/100:g} = {fm(F(x * a, 100))} litres and {y} × {b/100:g} = {fm(F(y * b, 100))} litres, {fm(F(x * a + y * b, 100))} in all. Total volume {x + y} litres. Percent = {fm(F(x * a + y * b, 100))} ÷ {x + y} × 100 = {fm(v)}%.', 'arith', 2, unit='%')


@fam(8)
def qc_fractions(r):
    a, b, c, d = r.randint(2, 9), r.randint(5, 13), r.randint(2, 9), r.randint(5, 13)
    if a >= b or c >= d or F(a, b) == F(c, d): return None
    return QCi('', f'{a}/{b}', f'{c}/{d}', F(a, b), F(c, d),
               f'Cross-multiply: compare {a} × {d} = {a * d} with {c} × {b} = {c * b}. {"A" if a * d > c * b else "B"} is greater. (As decimals: {a/b:.3f} and {c/d:.3f}.)', 'arith', 1)


@fam(6)
def lcm_lights(r):
    a, b = r.sample([6, 8, 9, 10, 12, 15, 16, 18, 20], 2)
    l = a * b // gcd(a, b)
    return NE(f'Two lights flash together at 9:00. One flashes every {a} seconds and the other every {b} seconds. After how many seconds do they next flash together?', l,
              f'They flash together at common multiples of {a} and {b}. The least common multiple: {a} = {"×".join(map(str, factors(a)))}, {b} = {"×".join(map(str, factors(b)))}, LCM = {l}. ({a} × {b} = {a * b} is a common multiple but not the least.)', 'arith', 2)


def fac(p):
    return f'(x − {p})' if p > 0 else f'(x + {-p})' if p < 0 else 'x'


def pos(v, k):
    return f'{v} is the mean' if k == 0 else f'{v} is {abs(k)} standard deviation' + ('s' if abs(k) > 1 else '') + (' above' if k > 0 else ' below') + ' the mean'


def factors(n):
    out, p = [], 2
    while n > 1:
        while n % p == 0: out.append(p); n //= p
        p += 1
    return out


# ------------------------------------------------------------------ algebra
@fam(8)
def lin_system(r):
    x, y = r.randint(-5, 9), r.randint(-5, 9)
    a, b, d, e = r.randint(1, 5), r.randint(1, 5), r.randint(1, 5), r.randint(-4, 4)
    if a * e - b * d == 0 or e == 0 or x == y: return None
    c, f = a * x + b * y, d * x + e * y
    ask = r.choice(['x + y', 'x − y', 'xy'])
    ans = {'x + y': x + y, 'x − y': x - y, 'xy': x * y}[ask]
    sg = lambda k: f'+ {k}y' if k > 0 else f'− {-k}y'
    return MC(f'If {a}x {sg(b)} = {fm(c)} and {d}x {sg(e)} = {fm(f)}, what is {ask}?', ans, [x, y, x * y + 1, x + y + 2, -ans],
              f'Solve the pair: eliminating one variable gives x = {fm(x)} and y = {fm(y)}. Check: {a}({fm(x)}) + {b}({fm(y)}) = {fm(c)} and {d}({fm(x)}) {'+' if e > 0 else '−'} {abs(e)}({fm(y)}) = {fm(f)}. So {ask} = {fm(ans)}.', 'alg', 2, r)


@fam(8)
def roots(r):
    p, q = r.sample([-7, -6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 8], 2)
    b, c = -(p + q), p * q
    ask = r.choice(['sum', 'product', 'positive difference'])
    ans = {'sum': p + q, 'product': p * q, 'positive difference': abs(p - q)}[ask]
    sb = f'{"+" if b > 0 else "−"} {abs(b)}x' if b else ''
    sc = f'{"+" if c > 0 else "−"} {abs(c)}'
    return MC(f'What is the {ask} of the roots of x² {sb} {sc} = 0?'.replace('  ', ' '), ans, [-ans, p + q + 1, abs(p) + abs(q), p * q * -1],
              f'Factor: (x {"−" if p > 0 else "+"} {abs(p)})(x {"−" if q > 0 else "+"} {abs(q)}) = 0, so the roots are {fm(p)} and {fm(q)}. Their {ask} is {fm(ans)}. (For any quadratic x² + bx + c, the roots add to −b and multiply to c.)', 'alg', 1 if ask == 'sum' else 2, r)


@fam(7)
def expo(r):
    k = r.choice([2, 3, 4]); n = r.randint(3, 9); base = 2
    # 2^(x+k) − 2^x = (2^k − 1) 2^x = v
    v = (2 ** k - 1) * 2 ** n
    return NE(f'If 2ˣ⁺{sup(k)} − 2ˣ = {fm(v)}, what is x?', n,
              f'Factor out 2ˣ: 2ˣ(2{sup(k)} − 1) = {2 ** k - 1} × 2ˣ = {fm(v)}. So 2ˣ = {fm(v)} ÷ {2 ** k - 1} = {2 ** n} = 2{sup(n)}, and x = {n}.', 'alg', 2)


@fam(7)
def compose(r):
    a, b = r.randint(2, 5), r.randint(-5, 5); c = r.randint(1, 4); n = r.randint(-3, 4)
    g = n * n - c; ans = a * g + b
    return NE(f'If f(x) = {a}x {"+" if b >= 0 else "−"} {abs(b)} and g(x) = x² − {c}, what is f(g({n}))?', ans,
              f'Work from the inside: g({n}) = {n}² − {c} = {g}. Then f({g}) = {a} × {g} {"+" if b >= 0 else "−"} {abs(b)} = {ans}. (f(g(x)) is not the same as g(f(x)).)', 'alg', 1)


@fam(7)
def arith_seq(r):
    a1, d, n = r.randint(-5, 12), r.randint(2, 9), r.randint(12, 40)
    an = a1 + (n - 1) * d; S = n * (a1 + an) // 2
    if (n * (a1 + an)) % 2: return None
    ask = r.choice(['term', 'sum'])
    if ask == 'term':
        return NE(f'An arithmetic sequence begins {fm(a1)}, {fm(a1 + d)}, {fm(a1 + 2 * d)}, … What is its {ordn(n)} term?', an,
                  f'The common difference is {d}. The nth term is a₁ + (n − 1)d = {a1} + {n - 1} × {d} = {an}. (Using n × d instead of (n − 1) × d is the usual slip.)', 'alg', 1)
    return NE(f'An arithmetic sequence begins {fm(a1)}, {fm(a1 + d)}, {fm(a1 + 2 * d)}, … What is the sum of its first {n} terms?', S,
              f'The {ordn(n)} term is {a1} + {n - 1} × {d} = {an}. Sum = n × (first + last)/2 = {n} × ({a1} + {an})/2 = {fm(S)}.', 'alg', 2)


@fam(7)
def ineq_count(r):
    a = r.randint(2, 5); c = r.randint(-6, 6); lo, hi = r.randint(-20, 0), r.randint(5, 30)
    xs = [x for x in range(-100, 100) if lo < a * x + c < hi]
    if not xs: return None
    return NE(f'How many integers x satisfy {fm(lo)} < {a}x {"+" if c >= 0 else "−"} {abs(c)} < {hi}?', len(xs),
              f'{("Subtract " + str(c) + " from") if c >= 0 else ("Add " + str(-c) + " to")} each part: {fm(lo - c)} < {a}x < {hi - c}. Divide by {a}: {fm(F(lo - c, a))} < x < {fm(F(hi - c, a))}. The integers are {fm(xs[0])} to {fm(xs[-1])}, that is {len(xs)} of them (the inequalities are strict, so check the ends).', 'alg', 2)


@fam(6)
def abs_eq(r):
    a = r.randint(1, 9); b = r.randint(2, 12)
    s1, s2 = a + b, a - b
    return NE(f'What is the sum of all solutions of |x − {a}| = {b}?', s1 + s2,
              f'|x − {a}| = {b} means x − {a} = {b} or x − {a} = −{b}. So x = {s1} or x = {fm(s2)}. Their sum is {fm(s1 + s2)} (always twice {a}: the solutions sit symmetrically about {a}).', 'alg', 1)


@fam(7)
def qc_square_vs(r):
    lo, hi = r.choice([(0, 1), (1, 5), (-1, 0), (-3, -1)])
    rng = {(0, 1): '0 < x < 1', (1, 5): '1 < x < 5', (-1, 0): '−1 < x < 0', (-3, -1): '−3 < x < −1'}[(lo, hi)]
    which = r.choice(['x² and x', 'x³ and x²', '1/x and x'])
    A, B = which.split(' and ')
    f = {'x²': lambda t: t * t, 'x³': lambda t: t ** 3, 'x': lambda t: t, '1/x': lambda t: 1 / t}
    vals = [lo + (hi - lo) * k / 10 for k in range(1, 10)]
    sg = {1 if f[A](t) > f[B](t) else -1 if f[A](t) < f[B](t) else 0 for t in vals}
    if len(sg) > 1:
        t1 = next(t for t in vals if f[A](t) > f[B](t)); t2 = next(t for t in vals if f[A](t) < f[B](t))
        return QCi(f'Given {rng}.', A, B, 0, 0, f'Try values in the range. x = {fm(float(t1))}: {A} = {fm(float(f"{f[A](t1):.3g}"))} and {B} = {fm(float(f"{f[B](t1):.3g}"))}, so A is greater. x = {fm(float(t2))}: {A} = {fm(float(f"{f[A](t2):.3g}"))} and {B} = {fm(float(f"{f[B](t2):.3g}"))}, so B is greater. Cannot be determined.', 'alg', 3, d=True)
    t = vals[4]
    ex = f'Test a value inside the range, for example x = {fm(float(t))}: {A} = {fm(float(f"{f[A](t):.3g}"))} and {B} = {fm(float(f"{f[B](t):.3g}"))}. The same holds for every x with {rng} (check the ends: the order never changes inside the range), so {"A" if sg == {1} else "B"} is greater.'
    return QCi(f'Given {rng}.', A, B, f[A](t), f[B](t), ex, 'alg', 2)


@fam(7)
def qc_sum_sq(r):
    a, b = r.sample(range(1, 10), 2); s, p = a + b, a * b; v = s * s - 2 * p
    off = r.choice([-1, 0, 1])
    return QCi(f'Given x + y = {s} and xy = {p}.', 'x² + y²', str(v + off), v, v + off,
               f'(x + y)² = x² + 2xy + y², so x² + y² = {s}² − 2 × {p} = {s * s} − {2 * p} = {v}. Compare with {v + off}.', 'alg', 2)


@fam(6)
def ma_between_roots(r):
    p, q = sorted(r.sample(range(-5, 8), 2))
    if q - p < 3: return None
    b, c = -(p + q), p * q
    o = sorted(set([p - 1, p, p + 1, (p + q) // 2, q - 1, q, q + 1]))[:6]
    ans = [x for x in o if p < x < q]
    if not ans or len(ans) == len(o): return None
    sb = f'{"+" if b > 0 else "−"} {abs(b)}x' if b else ''
    return {'t': 'ma', 'm': 'Q', 's': f'Select all integers x for which x² {sb} {"+" if c >= 0 else "−"} {abs(c)} < 0.'.replace('  ', ' '), 'o': [fm(x) for x in o], 'a': [o.index(x) for x in ans],
            'ex': f'Factor: {fac(p)}{fac(q)} < 0. A product of two factors is negative only between the roots, so {fm(p)} < x < {fm(q)}. The roots themselves give 0, which is not less than 0.', 'cat': 'alg', 'lv': 2}


@fam(6)
def ages(r):
    b = r.randint(5, 15); m = r.randint(2, 4); k = r.randint(2, 10)
    a = m * (b + k) - k
    if a <= b + 10: return None
    return MC(f'Ali is {a} years old and his son is {b}. In how many years will Ali be {m} times as old as his son?', k, [k + 1, k - 1, (a - b) // m, a // b],
              f'In k years: {a} + k = {m}({b} + k). So {a} + k = {m * b} + {m}k, giving {a - m * b} = {m - 1}k and k = {k}. Check: {a + k} = {m} × {b + k}.', 'alg', 2, r)


# ------------------------------------------------------------------ geometry
TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41)]


@fam(8)
def right_area(r):
    a, b, c = r.choice(TRIPLES); k = r.choice([1, 2, 3])
    a, b, c = a * k, b * k, c * k
    return NE(f'A right triangle has a hypotenuse of {c} and one leg of {a}. What is its area?', a * b // 2 if a * b % 2 == 0 else F(a * b, 2),
              f'The other leg is √({c}² − {a}²) = √({c * c} − {a * a}) = √{b * b} = {b}. The two legs are the base and height, so the area is ½ × {a} × {b} = {fm(F(a * b, 2))}.', 'geo', 1)


@fam(7)
def circ_area(r):
    rad = r.randint(2, 12)
    return MC(f'A circle has a circumference of {2 * rad}π. What is its area?', rad * rad, [2 * rad * rad, 4 * rad * rad, rad, 2 * rad],
              f'Circumference = 2πr = {2 * rad}π, so r = {rad}. Area = πr² = {rad * rad}π.', 'geo', 1, r, f=fpi)


@fam(7)
def sector(r):
    rad = r.choice([3, 4, 6, 8, 9, 10, 12]); ang = r.choice([30, 40, 45, 60, 72, 90, 120, 135, 150])
    ar = F(ang, 360) * rad * rad
    if ar.denominator not in (1, 2): return None
    return MC(f'A sector of a circle of radius {rad} has a central angle of {ang}°. What is its area?', ar, [F(ang, 360) * 2 * rad, ar * 2, F(ang, 180) * rad * rad, F(rad * rad)],
              f'A sector is a fraction of the circle: {ang}/360 = {fm(F(ang, 360))}. Area = {fm(F(ang, 360))} × π × {rad}² = {fpi(ar)}. (Using 2πr gives the arc length instead.)', 'geo', 2, r, f=fpi)


@fam(6)
def reg_poly(r):
    n = r.choice([5, 6, 8, 9, 10, 12, 15, 18, 20])
    return NE(f'What is the measure, in degrees, of each interior angle of a regular polygon with {n} sides?', F((n - 2) * 180, n),
              f'The interior angles add to (n − 2) × 180° = {n - 2} × 180° = {(n - 2) * 180}°. In a regular polygon they are equal: {(n - 2) * 180} ÷ {n} = {fm(F((n - 2) * 180, n))}°. (Each exterior angle is 360/{n} = {fm(F(360, n))}°, and interior + exterior = 180°.)', 'geo', 1)


@fam(6)
def rect_area(r):
    a, b, c = r.choice(TRIPLES); k = r.choice([1, 2])
    a, b, c = a * k, b * k, c * k
    return NE(f'A rectangle has a perimeter of {2 * (a + b)} and a diagonal of {c}. What is its area?', a * b,
              f'l + w = {a + b} and l² + w² = {c}² = {c * c}. Square the first: l² + 2lw + w² = {(a + b) ** 2}, so 2lw = {(a + b) ** 2} − {c * c} = {2 * a * b} and the area lw = {a * b}. (The sides are {a} and {b}.)', 'geo', 3)


@fam(7)
def perp_line(r):
    m = r.choice([F(1, 2), F(2), F(3), F(-2), F(2, 3), F(-3, 4), F(4, 3)]); b0 = r.randint(-6, 8)
    pm = -1 / m
    x0 = r.randint(-4, 4); y0 = r.randint(-5, 5)
    # perpendicular line through (x0, y0): y = pm(x − x0) + y0 ; x-intercept
    xi = x0 - y0 / pm
    if xi.denominator > 4: return None
    return MC(f'Line k passes through ({fm(x0)}, {fm(y0)}) and is perpendicular to y = {fm(m)}x {"+" if b0 >= 0 else "−"} {abs(b0)}. Where does k cross the x-axis? (Give the x-coordinate.)', xi, [x0 + y0 / pm, x0 - y0 * m, -xi, xi + 1],
              f'Perpendicular slopes multiply to −1, so k has slope {fm(pm)}. Its equation: y − {fm(y0)} = {fm(pm)}(x − {fm(x0)}). Put y = 0: x = {fm(x0)} − {fm(y0)}/({fm(pm)}) = {fm(xi)}.', 'geo', 2, r)


@fam(6)
def distance(r):
    a, b, c = r.choice(TRIPLES[:4]); x0, y0 = r.randint(-6, 6), r.randint(-6, 6)
    sx, sy = r.choice([1, -1]), r.choice([1, -1])
    x1, y1 = x0 + sx * a, y0 + sy * b
    return NE(f'What is the distance between the points ({fm(x0)}, {fm(y0)}) and ({fm(x1)}, {fm(y1)})?', c,
              f'The horizontal difference is {a} and the vertical difference is {b}. Distance = √({a}² + {b}²) = √{a * a + b * b} = {c}.', 'geo', 1)


@fam(6)
def cylinder(r):
    rad, h = r.randint(2, 7), r.randint(3, 12)
    return MC(f'A closed cylinder has a radius of {rad} and a height of {h}. What is its volume?', rad * rad * h, [2 * rad * h, 2 * rad * rad * h, rad * h * h, rad * rad * h * 2],
              f'Volume = πr²h = π × {rad}² × {h} = {rad * rad * h}π.', 'geo', 1, r, f=fpi)


@fam(6)
def ma_third_side(r):
    a, b = sorted(r.sample(range(3, 16), 2))
    cand = sorted(set([b - a - 1, b - a, b - a + 1, (a + b) // 2, a + b - 1, a + b, a + b + 1]))
    cand = [x for x in cand if x > 0][:6]
    ans = [x for x in cand if b - a < x < a + b]
    if not ans or len(ans) == len(cand): return None
    return {'t': 'ma', 'm': 'Q', 's': f'Two sides of a triangle are {a} and {b}. Select all possible lengths of the third side.', 'o': [str(x) for x in cand], 'a': [cand.index(x) for x in ans],
            'ex': f'Triangle inequality: the third side must be greater than {b} − {a} = {b - a} and less than {a} + {b} = {a + b}. So it lies strictly between {b - a} and {a + b}; the end values would make a flat triangle.', 'cat': 'geo', 'lv': 2}


@fam(6)
def similar(r):
    k = r.choice([F(2), F(3), F(3, 2), F(5, 2), F(4, 3)]); A = r.choice([8, 12, 18, 20, 27, 36])
    ar = A * k * k
    if ar.denominator != 1: return None
    return NE(f'Two triangles are similar, and each side of the larger is {fm(k)} times the matching side of the smaller. The smaller has an area of {A}. What is the area of the larger?', ar,
              f'Areas of similar figures scale with the square of the length ratio: ({fm(k)})² = {fm(k * k)}. Area = {A} × {fm(k * k)} = {fm(ar)}. (Multiplying by {fm(k)} alone is the usual mistake.)', 'geo', 2)


@fam(6)
def qc_square_circle(r):
    s = r.randint(4, 12)
    which = r.choice(['in', 'out'])
    if which == 'in':
        return QCi(f'A circle is inscribed in a square of side {s}.', 'the area of the circle', f'{fm(F(3 * s * s, 4))}',
                   pi * s * s / 4, 3 * s * s / 4, f'The inscribed circle has diameter {s}, radius {fm(F(s, 2))}, so its area is π × ({fm(F(s, 2))})² = {fm(F(s * s, 4))}π ≈ {pi * s * s / 4:.2f}. Quantity B is {fm(F(3 * s * s, 4))}. Since π > 3, A is greater.', 'geo', 2)
    return QCi(f'A square of side {s} is inscribed in a circle.', 'the area of the circle', f'{2 * s * s}',
               pi * s * s / 2, 2 * s * s, f'The square’s diagonal {s}√2 is the circle’s diameter, so the radius is {s}√2/2 and the area is π × {fm(F(s * s, 2))} = {fm(F(s * s, 2))}π ≈ {pi * s * s / 2:.2f}. Quantity B is {2 * s * s}, larger because π < 4.', 'geo', 2)


# ------------------------------------------------------------------ data analysis
@fam(7)
def new_mean(r):
    n, m = r.randint(4, 12), r.randint(10, 60); x = r.randint(m - 20, m + 40)
    v = F(n * m + x, n + 1)
    if v.denominator > 2: return None
    return NE(f'The average of {n} numbers is {m}. When one more number, {x}, is added, what is the new average?', v,
              f'Sum of the {n} numbers = {n} × {m} = {n * m}. New sum = {n * m} + {x} = {n * m + x}, over {n + 1} numbers. New average = {n * m + x} ÷ {n + 1} = {fm(v)}.', 'data', 1)


@fam(7)
def median(r):
    k = r.choice([6, 7, 8]); xs = r.sample(range(1, 60), k)
    s = sorted(xs)
    med = F(s[k // 2 - 1] + s[k // 2], 2) if k % 2 == 0 else F(s[k // 2])
    return NE(f'What is the median of {", ".join(map(str, xs))}?', med,
              f'Sort them: {", ".join(map(str, s))}. With {k} values the median is ' + (f'the average of the {k // 2}th and {k // 2 + 1}th: ({s[k // 2 - 1]} + {s[k // 2]})/2 = {fm(med)}.' if k % 2 == 0 else f'the {k // 2 + 1}th value, {fm(med)}.'), 'data', 1)


@fam(7)
def committee(r):
    n, k = r.randint(6, 12), r.randint(2, 5)
    if k >= n - 1: return None
    return NE(f'In how many ways can a committee of {k} be chosen from {n} people?', comb(n, k),
              f'Order does not matter, so use combinations: C({n}, {k}) = {n}!/({k}! × {n - k}!) = {comb(n, k)}. (Using permutations, {n}!/{n - k}! = {factorial(n) // factorial(n - k)}, counts each committee {factorial(k)} times.)', 'data', 1)


@fam(6)
def word_arr(r):
    w = r.choice(['LETTER', 'APPLE', 'COFFEE', 'BANANA', 'PEPPER', 'SUCCESS', 'DOLLAR', 'BALLOON', 'ASSESS', 'COMMITTEE'][:9])
    from collections import Counter
    c = Counter(w); den = 1
    for v in c.values(): den *= factorial(v)
    ans = factorial(len(w)) // den
    rep = ', '.join(f'{k} {v} times' for k, v in c.items() if v > 1)
    return NE(f'How many different arrangements of the letters of {w} are there?', ans,
              f'{len(w)} letters give {len(w)}! orders, but {rep}: swapping identical letters gives the same word. Divide: {len(w)}! / ({" × ".join(f"{v}!" for v in c.values() if v > 1)}) = {factorial(len(w))} / {den} = {fm(ans)}.', 'data', 2)


@fam(6)
def dice_sum(r):
    S = r.choice([3, 4, 5, 6, 8, 9, 10, 11])
    ways = [(a, b) for a in range(1, 7) for b in range(1, 7) if a + b == S]
    return NE(f'Two fair dice are rolled. What is the probability that the sum is {S}? Give a fraction.', F(len(ways), 36),
              f'There are 6 × 6 = 36 equally likely outcomes. A sum of {S}: {", ".join(f"({a},{b})" for a, b in ways)}, that is {len(ways)}. Probability = {len(ways)}/36 = {fm(F(len(ways), 36))}.', 'data', 1)


@fam(7)
def no_replace(r):
    a, b = r.randint(2, 7), r.randint(2, 7)
    pr = F(a, a + b) * F(a - 1, a + b - 1)
    return NE(f'A box holds {a} red and {b} blue balls. Two are taken out at random without replacement. What is the probability that both are red? Give a fraction.', pr,
              f'First red: {a}/{a + b}. Then {a - 1} red remain among {a + b - 1}: {a - 1}/{a + b - 1}. Multiply: {a}/{a + b} × {a - 1}/{a + b - 1} = {fm(pr)}. (Check: C({a}, 2)/C({a + b}, 2) = {comb(a, 2)}/{comb(a + b, 2)}.)', 'data', 2)


@fam(6)
def weighted(r):
    n1, m1, n2, m2 = r.randint(10, 40), r.randint(50, 80), r.randint(5, 30), r.randint(60, 95)
    if n1 == n2: return None
    v = F(n1 * m1 + n2 * m2, n1 + n2)
    if v.denominator > 2: return None
    return NE(f'In a class, {n1} boys have an average mark of {m1} and {n2} girls have an average mark of {m2}. What is the average mark of the whole class?', v,
              f'Total marks: {n1} × {m1} = {n1 * m1} and {n2} × {m2} = {n2 * m2}, together {n1 * m1 + n2 * m2}. Divide by {n1 + n2} students: {fm(v)}. (It is not ({m1} + {m2})/2: the larger group counts for more.)', 'data', 2)


@fam(6)
def qc_sd(r):
    xs = sorted(r.sample(range(1, 30), 4)); c = r.randint(2, 20); kind = r.choice(['add', 'mul'])
    if kind == 'add':
        return QCi(f'List P is {", ".join(map(str, xs))}. List Q is formed by adding {c} to every number in P.', 'the standard deviation of P', 'the standard deviation of Q', 0, 0,
                   f'Adding the same number to every value moves the whole list without changing the distances between the values or from the mean, so the standard deviation does not change. Equal.', 'data', 2)
    k = r.choice([2, 3])
    return QCi(f'List P is {", ".join(map(str, xs))}. List Q is formed by multiplying every number in P by {k}.', 'the standard deviation of P', 'the standard deviation of Q', 1, k,
               f'Multiplying every value by {k} multiplies every distance from the mean by {k}, so the standard deviation of Q is {k} times that of P. Since P’s values are not all equal, its standard deviation is positive, so B is greater.', 'data', 2)


@fam(6)
def normal_pct(r):
    mu, sd = r.choice([(50, 10), (100, 15), (500, 100), (70, 8), (200, 25)])
    lo_k, hi_k = r.choice([(-1, 1), (0, 1), (-2, 0), (1, 2), (-2, 2), (0, 2)])
    share = {(-1, 1): 68, (0, 1): 34, (-2, 0): 47.5, (1, 2): 13.5, (-2, 2): 95, (0, 2): 47.5}[(lo_k, hi_k)]
    o = [13.5, 16, 34, 47.5, 50, 68, 84, 95]
    o = sorted(set([share] + r.sample([x for x in o if x != share], 4)))
    return {'t': 'mc', 'm': 'Q', 's': f'Test scores are normally distributed with mean {mu} and standard deviation {sd}. About what percent of scores lie between {mu + lo_k * sd} and {mu + hi_k * sd}?',
            'o': [f'{x:g}%' for x in o], 'a': [o.index(share)], 'cat': 'data', 'lv': 2,
            'ex': f'{pos(mu + lo_k * sd, lo_k)}, and {pos(mu + hi_k * sd, hi_k)}. Using about 34% between the mean and 1 SD and 13.5% between 1 and 2 SD on each side, the share is about {share:g}%.'}


@fam(6)
def sets_overlap(r):
    T = r.choice([40, 50, 60, 80, 100, 120]); A = r.randint(T // 4, T * 3 // 4); B = r.randint(T // 4, T * 3 // 4)
    neither = r.randint(0, T // 5); both = A + B + neither - T
    if both <= 0 or both > min(A, B): return None
    return NE(f'Of {T} students, {A} study French, {B} study German and {neither} study neither. How many study both?', both,
              f'Total = French + German − both + neither, so {T} = {A} + {B} − both + {neither}. Both = {A} + {B} + {neither} − {T} = {both}. (French only: {A - both}; German only: {B - both}.)', 'data', 2)


def variants(seed=20261228):
    out, seen = [], set()
    for name, f, n in FAM:
        rnd = random.Random(f'{seed}-{name}')
        got, tries = 0, 0
        while got < n and tries < 400:
            tries += 1
            it = f(rnd)
            if not it: continue
            key = it['s'] + it.get('qa', '') + it.get('qb', '')
            if key in seen: continue
            seen.add(key)
            it['src'] = f'Justujuu practice, computed ({name.replace("_", " ")} {got + 1})'
            out.append(it); got += 1
        if got < n: print(f'GRE GEN WARNING: {name} made only {got} of {n}')
    return out


def check(items):
    for it in items:
        if it['t'] in ('mc', 'ma', 'qc'):
            assert len(set(it['o'])) == len(it['o']), it['s']
            assert all(0 <= a < len(it['o']) for a in it['a']), it['s']
        if it['t'] == 'mc': assert len(it['a']) == 1 and len(it['o']) >= 4, it['s']
    return True


if __name__ == '__main__':
    v = variants(); check(v)
    from collections import Counter
    print(len(v), Counter(i['t'] for i in v), Counter(i['cat'] for i in v))
    for i in v[:3] + v[-3:]: print(i['s'], i.get('o'), i['a'])
