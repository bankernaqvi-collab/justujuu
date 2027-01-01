"""Last pass over the question bank, run by bank_audit.run() after every other fix (owner's review list, 18 Dec 2026).

1. Percentages (Basic Mathematics): the template sums had wrong options such as 3,740 or 935 for "85% of 220"; every
   template now gets close, believable wrong options worked out from the numbers (e.g. 176, 193, 198 for 187), and the
   "rises by p% then falls by p%" answers read as decimals (1.69, not 169/100), with a worked explanation.
2. Repeated questions: Countries and Capitals, Rivers and Waterfalls and the computer shortcuts asked each fact twice,
   once each way round, with the same explanation. One direction is kept.
3. Explanations and stems corrected by hand (EX_FIX, STEM_FIX), e.g. kilobyte (1,000 bytes, decimal) and kibibyte (1,024, binary).
4. Answer letters: in some topics the right answer sat mostly at B, or never at D. The options of each question are put
   in a new order so that, topic by topic, the right answer falls about evenly on every letter. Options that point to
   other options ("None of these", "All of the above", "Both A and B") keep their place at the end, and a question is
   left as it is if its explanation names an option by letter, if it has a diagram, or if it is in Urdu, Punjabi or Pashto.
   The order depends only on the question text, so it is the same on every build.
"""
import collections, hashlib, json, os, re

STAT = collections.Counter()

# ---------- 1. Percentages ----------
def _n(x):
    """A tidy number for an option: whole numbers without decimals, others to two places."""
    x = round(x, 2)
    return str(int(x)) if x == int(x) else f'{x:.2f}'.rstrip('0').rstrip('.')

def _opts(ans, cands):
    """The answer plus the first three candidates that are positive, different and not the answer."""
    out, seen = [ans], {ans}
    for c in cands:
        c = _n(c) if not isinstance(c, str) else c
        if c in seen or c.startswith('-') or c == '0' and ans != '0' and '.' not in ans: continue
        if '.' in c and '.' not in ans: continue                  # whole-number answers get whole-number wrong options
        out.append(c); seen.add(c)
        if len(out) == 4: break
    return out if len(out) == 4 else None

def _pct_pair(p, lo=1, hi=100):
    """Two or three nearby percentages for wrong options."""
    c = [p - 5, p + 5, p + 10, p - 10, p + 3, p - 3]
    return [x for x in c if lo <= x <= hi and x != p]

def percent_fix(q):
    s = re.sub(r'(?<=\d),(?=\d)', '', q['q'])
    a = q['o'][q['a']]
    m = re.match(r'What is (\d+)% of (\d+)\?', s)
    if m:
        p, y = map(int, m.groups()); v = y * p / 100
        alt = [y * x / 100 for x in _pct_pair(p, 1, 100)[:2]] + [v + max(1, round(v * 0.03))]
        return _opts(_n(v), alt)
    m = re.match(r'(\d+) is what percentage of (\d+)\?', s)
    if m:
        x, y = map(int, m.groups()); p = round(100 * x / y)
        return _opts(str(p), _pct_pair(p, 1, 100))
    m = re.match(r'(Increase|Decrease) (\d+) by (\d+)%\.', s)
    if m:
        d, n, p = m.group(1), int(m.group(2)), int(m.group(3)); sg = 1 if d == 'Increase' else -1
        v = n * (1 + sg * p / 100)
        return _opts(_n(v), [n * (1 + sg * x / 100) for x in _pct_pair(p, 1, 99)] + [n * (1 - sg * p / 100)])
    m = re.match(r'After a (\d+)% increase, a value is (\d+)\. Find its original value\.', s)
    if m:
        p, v = map(int, m.groups()); o = v / (1 + p / 100)
        return _opts(_n(o), [v * (1 - p / 100), o * 0.95, o * 1.05, o * 0.9, o * 1.1])
    m = re.match(r'A price rises from Rs\. (\d+) to Rs\. (\d+)\. Find the percentage increase\.', s)
    if m:
        x, y = map(int, m.groups()); p = round(100 * (y - x) / x)
        return _opts(str(p), [round(100 * (y - x) / y)] + _pct_pair(p, 1, 200))
    m = re.match(r'A price of Rs\. (\d+) rises by (\d+)% and then falls by (\d+)%\. Find the net percentage decrease\.', s)
    if m:
        p = int(m.group(2)); v = p * p / 100
        q['ex'] = (f'A rise of {p}% and then a fall of {p}% leave (1 + {p}/100) × (1 − {p}/100) = 1 − ({p}/100)² of the price, '
                   f'a net fall of {p}²/100 = {_n(v)} percent. The fall is taken on the larger price, so the two changes do not cancel.')
        return _opts(_n(v), ['0', 2 * v, p * p / 10, p])
    m = re.match(r'A student scores (\d+) marks out of (\d+)\. What percentage is this\?', s)
    if m:
        x, y = map(int, m.groups()); p = round(100 * x / y)
        return _opts(str(p), _pct_pair(p, 1, 100))
    m = re.match(r'A town of (\d+) people grows by (\d+)%\. What is the new population\?', s)
    if m:
        n, p = map(int, m.groups())
        return _opts(_n(n * (1 + p / 100)), [n * (1 - p / 100), n * (1 + 2 * p / 100), n * (1 + p / 100) + n / 100])
    m = re.match(r'A person earns Rs\. (\d+) and spends (\d+)%\. How much is saved in rupees\?', s)
    if m:
        e, p = map(int, m.groups())
        return _opts(_n(e * (1 - p / 100)), [e * p / 100] + [e * (1 - x / 100) for x in _pct_pair(p, 1, 99)])
    return None

PCT_TOPICS = {('Basic Mathematics', 'Percentages')}

# ---------- 2. One direction of each repeated pair ----------
def _drop_reverse(tname, qs):
    """Return the questions to keep: the reverse-worded copy of a fact is left out when its partner is there."""
    if tname == 'Countries and Capitals':
        have = {q['o'][q['a']] for q in qs if q['q'].startswith('What is the capital of')}
        return [q for q in qs if not (re.match(r'Which country has the capital (.+)\?$', q['q'])
                                      and re.match(r'Which country has the capital (.+)\?$', q['q']).group(1) in have)]
    if tname == 'World Geography: Rivers and Waterfalls':
        have = {q['o'][q['a']] for q in qs if q['q'].startswith('Which river or waterfall')}
        def rev(q):
            m = re.match(r'Which of these correctly describes or locates (?:the )?(.+?)(?: River)?\?$', q['q'])
            return m and (m.group(1) in have or m.group(1) + ' River' in have)
        return [q for q in qs if not rev(q)]
    if tname == 'Computer Abbreviations, Shortcuts and Units':
        have = {q['o'][q['a']] for q in qs if re.search(r'which keyboard shortcut is used to', q['q'])}
        return [q for q in qs if not (re.search(r'what does the shortcut (.+) do\?$', q['q'])
                                      and re.search(r'what does the shortcut (.+) do\?$', q['q']).group(1) in have)]
    return qs

# ---------- 3. Hand corrections (question text as built -> new text / explanation) ----------
STEM_FIX = {
    'In the binary system used for memory, one kilobyte equals how many bytes?':
        'In the binary system used for computer memory, one kilobyte (strictly, one kibibyte, KiB) equals how many bytes?',
}
EX_FIX = {
    'In the binary system used for computer memory, one kilobyte (strictly, one kibibyte, KiB) equals how many bytes?':
        'In binary units, 1 kibibyte (KiB) = 2¹⁰ = 1,024 bytes. Under the decimal (SI) standard, 1 kilobyte (kB) = 1,000 bytes, '
        'which is how disk and flash-drive makers count; memory and Windows have long used “KB” for 1,024 bytes.',
    'One byte is equal to:':
        'A byte is 8 bits, enough for one ASCII character. A kilobyte is 1,000 bytes in decimal units, or 1,024 bytes in binary units (a kibibyte, KiB).',
    'The correct ascending order of storage units is:':
        'The ascending order is kilobyte, megabyte, gigabyte, terabyte. Each is 1,000 times the last in decimal units, '
        'or 1,024 times in binary units (KiB, MiB, GiB, TiB).',
    'Which of these units of storage is the largest?':
        'Each step up is 1,000 times bigger in decimal units (1,024 times in binary units): kilobyte, megabyte, gigabyte, terabyte, then petabyte.',
}

# ---------- 3b. "None of these" made the right answer (owner, 18 Dec 2026) ----------
# In the FPSC-style CSS files "None of these" (option D) was almost never right, so students could ignore it.
# source/data/none_fixes/*.json: [{"q": question as built, "a": right answer, "w": a wrong option written by hand}];
# the right answer is replaced by w, "None of these" becomes the answer and the explanation starts by naming the answer.
import glob, json, os
NONE_FIX = {}
for _f in sorted(glob.glob(os.path.join(os.path.dirname(__file__), '..', 'data', 'none_fixes', '*.json'))):
    for _x in json.load(open(_f, encoding='utf-8')): NONE_FIX[(_x['q'], _x['a'])] = _x['w']
NONE_USED = set()

PAST_SRC = re.compile(r'^Past paper', re.I)
ADAPTED = set(json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', 'past_adapted.json'), encoding='utf-8'))['stems'])
PRINTED = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', 'past_adapted.json'), encoding='utf-8')).get('printed', {})
ADAPTED_USED = set()

def past_label(q):
    """Review of 25 Dec 2026: a past-paper question whose FPSC wording or options we had to change is labelled
    'Adapted from past paper', so no changed question is shown as the paper's own."""
    if q['q'] in ADAPTED and PAST_SRC.match(q.get('src') or ''):
        q['src'] = 'Adapted from p' + q['src'][1:]; ADAPTED_USED.add(q['q'])
        q['ex'] = (q.get('ex') or '').rstrip() + ' (Adapted: the wording or options differ from the printed paper so that the question has one clear answer.)' + (f" As printed in the CSS {PRINTED[q['q']]['year']} paper: “{PRINTED[q['q']]['text']}”" if q['q'] in PRINTED else ''); STAT['past-paper questions labelled adapted'] += 1

def none_fix(q):
    o = [str(x) for x in q['o']]
    k = (q['q'], o[q['a']])
    if k in NONE_FIX and PAST_SRC.match(q.get('src') or ''):   # review of 25 Dec 2026: past papers keep FPSC's options
        NONE_USED.add(k); STAT['"None of these": past-paper question left as set'] += 1; return
    if k not in NONE_FIX or o[-1].lower() != 'none of these' or q['a'] == len(o) - 1: return
    w = NONE_FIX[k]; NONE_USED.add(k)
    ans = o[q['a']]
    q['o'] = o[:q['a']] + [w] + o[q['a'] + 1:]
    q['a'] = len(o) - 1
    q['ex'] = f'None of the options given is right: the answer is {ans}. ' + (q.get('ex') or '')
    STAT['"None of these" made the answer'] += 1

# ---------- 4. Spread the answer letters ----------
FIXED = re.compile(r'^\s*(all|none|both|neither)\b|\b(of the above|of these|above options)\b|\([a-d]\)|\b[A-D] and [A-D]\b|\b[A-D], [A-D]\b', re.I)
LETTER_EX = re.compile(r'\(([A-D])\)|\b[Oo]ptions? \(?[A-D]\)?(?![a-z])|\b(first|second|third|fourth|last) option\b|\b[A-D]\) ')
LETTER_Q = re.compile(r'\b(option|choice)s? \(?[A-D]\)?(?![a-z])|\([A-D]\)')
RTL = re.compile(r'[\u0600-\u06ff]')

def _h(s):
    return int(hashlib.md5(s.encode('utf-8')).hexdigest()[:8], 16)

def spread(qs):
    used = collections.Counter()
    for q in qs:
        if not isinstance(q, dict) or q.get('img') or len(q['o']) < 2: continue
        if PAST_SRC.match(q.get('src') or '') or q.get('fixo'): continue          # past papers keep FPSC's order (review, 25 Dec 2026); GRE comparisons keep the four fixed answers
        if RTL.search(q['q'] + ''.join(map(str, q['o']))) or LETTER_EX.search(q.get('ex', '')) or LETTER_Q.search(q['q']): continue
        o = list(map(str, q['o'])); n = len(o)
        k = n
        while k > 0 and FIXED.search(o[k - 1]): k -= 1          # options that point to others stay at the end
        if any(FIXED.search(x) for x in o[:k]): continue         # ... and if one sits before the end, leave the question alone
        if q['a'] >= k:                                         # the answer is "None of these" or similar: it stays
            used[q['a']] += 1; continue
        if k < 2: continue
        ans = q['o'][q['a']]
        others = [x for i, x in enumerate(q['o'][:k]) if i != q['a']]
        hv = _h(q['q'] + '|' + str(ans))
        others.sort(key=lambda x: _h(str(x) + str(hv)))          # wrong options in a fixed, question-specific order
        pos = min(range(k), key=lambda i: (used[i], (i + hv) % k))
        new = others[:pos] + [ans] + others[pos:]
        if pos != q['a'] or new != q['o'][:k]: STAT['answer letters spread: options reordered'] += 1
        q['o'] = new + q['o'][k:]; q['a'] = pos; used[pos] += 1


# ---- Quality audit of 18 Dec 2026 (second list) ----
# source/data/late_hand_fixes.json: hand fixes keyed by the published stem + its answer text: new stem (nq), new
# options (o, with the right one named in ans) and/or a new explanation (ex). Also a relabel map for event names
# used as options in the six "Pakistan Current Affairs 2026" topics.
_HF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'late_hand_fixes.json'), encoding='utf-8'))
HAND = {(e['q'], e['a']): e for e in _HF['fixes']}
HAND_USED = set()

def hand_fix(q):
    k = (q['q'], str(q['o'][q['a']]))
    e = HAND.get(k)
    if not e: return
    HAND_USED.add(k)
    if 'o' in e:
        q['o'] = list(e['o']); q['a'] = e['o'].index(e['ans'])
    if 'nq' in e: q['q'] = e['nq']
    if 'ex' in e: q['ex'] = e['ex']
    if 'ref' in e: q['ref'] = e['ref']
    STAT['hand fixes: audit of 18 Dec'] += 1

# Mathematics: where the right answer is the only fraction among whole numbers, give the wrong options the same
# denominator (values about 10 to 30 per cent away, never whole numbers), so the form no longer gives it away.
FRAC_TOPICS = {('Basic Mathematics', 'Averages and Age Problems'), ('Basic Mathematics', 'Time and Work'),
               ('Basic Mathematics', 'Speed, Distance, Time and Directions')}
_FR = re.compile(r'\d+\s*/\s*\d+|\d+\.\d+|[½¼¾⅓⅔]')
_PQ = re.compile(r'^(\d+)/(\d+)$')

def frac_fix(q):
    o = [str(x) for x in q['o']]
    fr = [bool(_FR.search(x)) for x in o]
    if sum(fr) != 1 or not fr[q['a']]: return
    m = _PQ.match(o[q['a']].strip())
    if not m: return
    p, d = int(m.group(1)), int(m.group(2))
    import math, hashlib
    seed = int(hashlib.md5(q['q'].encode()).hexdigest(), 16)
    plans = [(-0.22, 0.12, 0.28), (-0.15, -0.3, 0.2), (0.14, 0.27, -0.18), (-0.12, 0.25, 0.4)]
    used, out = {p}, []
    for f in plans[seed % 4]:
        n = max(1, round(p * (1 + f)))
        step = 1 if f > 0 else -1
        while n in used or math.gcd(n, d) != 1 or n % d == 0 or n <= 0:
            n += step
            if n <= 0: step, n = 1, p + 1
        used.add(n); out.append(f'{n}/{d}')
    q['o'] = [o[q['a']]] + out; q['a'] = 0
    STAT['maths: fractional wrong options'] += 1

def run(data):
    for s in data:
        for t in s['topics']:
            qs = t['qs']
            if (s['name'], t['name']) in PCT_TOPICS:
                for q in qs:
                    if not isinstance(q, dict): continue
                    o = percent_fix(q)
                    if o and o[0] == str(q['o'][q['a']]) or (o and 'net percentage decrease' in q['q']):
                        q['o'], q['a'] = o, 0; STAT['percentages: realistic options'] += 1
                    elif o is None:
                        STAT['percentages: template not recognised'] += 1
                    else:
                        print('LATE WARNING: percentage answer mismatch:', q['q'], q['o'][q['a']], o[0])
            n = len(qs)
            qs = _drop_reverse(t['name'], [q for q in qs if isinstance(q, dict)]) + [q for q in qs if not isinstance(q, dict)]
            if len(qs) < n: STAT['reverse-worded repeats left out'] += n - len(qs)
            for q in qs:
                if not isinstance(q, dict): continue
                if q['q'] in STEM_FIX: q['q'] = STEM_FIX[q['q']]; STAT['hand fixes: stems'] += 1
                if q['q'] in EX_FIX: q['ex'] = EX_FIX[q['q']]; STAT['hand fixes: explanations'] += 1
                hand_fix(q)
                if t['name'].startswith(_HF['relabel_topics']):
                    q['o'] = [_HF['relabel'].get(str(x), x) for x in q['o']]
                if (s['name'], t['name']) in FRAC_TOPICS: frac_fix(q)
                none_fix(q)
                past_label(q)
            spread(qs)
            t['qs'] = qs
    for k in set(HAND) - HAND_USED: print('LATE WARNING: hand fix matched nothing:', k[0][:70], '|', k[1])
    for k in ADAPTED - ADAPTED_USED: print('LATE WARNING: adapted past-paper stem matched nothing:', k[:80])
    for k in set(NONE_FIX) - NONE_USED: print('LATE WARNING: "None of these" fix matched nothing:', k[0][:70], '|', k[1])
    return STAT
