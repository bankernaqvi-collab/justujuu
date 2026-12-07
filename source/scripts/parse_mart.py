"""PMS Paper II: Mental Ability and Reasoning Test (PPSC CCE, new scheme).
Reads the owner's files in source/inputs/mart/ (git-ignored):
  logical.docx, quant.docx, verbal.docx, problem.docx  (1,000 MCQs each, 10 units, answer + explanation, unit answer keys)
  guide.docx                                            (study guide: four parts, exam strategy, four-week plan)
and writes source/data/mart.json: {"sections": [{name, key, intro, tips, topics: [{name, qs: [{q, o, a, ex}]}]}], "guide": [...]}.
Checks: answer letter = answer text = unit answer key; four different options; arithmetic written in explanations
("a + b = c", "a × b/100 = c") recomputed; numeric answers must appear in their explanation. Failures are dropped and listed.
Reading passages are put before their questions with a blank line (shown as in HAT)."""
import html, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'inputs', 'mart')
OUT = os.path.join(HERE, '..', 'data', 'mart.json')
SECTIONS = [('logical', 'Logical and Analytical Reasoning'), ('quant', 'Quantitative and Numerical Processing'),
            ('verbal', 'Reading and Verbal Comprehension'), ('problem', 'Problem-Solving and Decision-Making')]

def lines(name):
    t = subprocess.run(['pandoc', os.path.join(SRC, name), '-t', 'plain', '--wrap=none'], capture_output=True, text=True, check=True).stdout
    return [l.strip() for l in t.split('\n')]

def split_opts(s):
    s, pos, st = ' ' + s, [], 0
    for x in 'ABCD':
        m = re.compile(r'(?:^|\s)' + x + r'\.\s').search(s, st)
        if not m: return None
        pos.append(m.start()); st = m.end()
    pos.append(len(s))
    return [s[pos[k]:pos[k + 1]].strip()[2:].strip() for k in range(4)]

NUM = r'-?\d[\d,]*(?:\.\d+)?'
def num(x): return float(x.replace(',', ''))
def arith_ok(ex):
    """Recompute simple 'expression = value' steps written in an explanation; return a list of failures."""
    bad = []
    for m in re.finditer(r'((?:\(\s*)?(?:' + NUM + r')(?:\s*\)?\s*[-+−×x÷/*]\s*\(?\s*(?:' + NUM + r')\s*\)?)+)\s*=\s*(' + NUM + r'(?:\s*/\s*' + NUM + r')?)(?!\d|[.,]\d)(?!\s*[-+×÷*]\s*\d)', ex):
        if re.search(r'[\d)]\s*[-+−×x÷/*]?\s*$', ex[:m.start()]): continue      # only the tail of a longer expression
        expr = m[1].replace('−', '-').replace('×', '*').replace('÷', '/').replace(',', '')
        if expr.count('(') != expr.count(')'): continue
        expr = re.sub(r'(?<=\d)\s*x\s*(?=\d)', '*', expr)
        try: v = eval(expr, {'__builtins__': {}})
        except Exception: continue
        r = eval(m[2].replace(',', ''), {'__builtins__': {}})
        if abs(v - r) > max(0.011, abs(r) * 0.006) and not ('/' in expr and r == int(v) and '/' not in m[2] and re.search(r'whole|remainder|maximum|complete|full', ex, re.I)):
            bad.append(f'{m[0]} (= {round(v, 3)})')
    return bad

# Vocabulary units reuse one word list; a few wrong options were also fair answers. Replace them (checked by hand, Dec 2026).
SYN_UNITS, ANT_UNITS = ('Synonyms', 'Vocabulary substitution', 'Vocabulary discrimination'), ('Antonyms', 'Verbal analogies')
REPL_SYN = {'arduous': ('formidable', 'lucid'), 'difficult': ('formidable', 'lucid'), 'rigorous': ('arduous', 'candid'), 'prudent': ('deliberate', 'tangible')}
REPL_ANT = {'vigilant': ('complacent', 'eminent'), 'dubious': ('genuine', 'lucid')}
def fix_vocab(unit, q, o):
    m = re.search(r'"([^"]+)"', q) or re.search(r' as (\w+) is to', q)
    rep = (REPL_SYN if unit in SYN_UNITS else REPL_ANT if unit in ANT_UNITS else {}).get(m[1] if m else '')
    if not rep: return o
    bad, new = rep
    return [x.replace(bad, new) if (x == bad or x.endswith(' / ' + bad)) else x for x in o]

def bank(key):
    L = lines(key + '.docx')
    units, cur_u, cur_q, passage, inkey, keymap, fails = [], None, None, None, False, {}, []
    for l in L:
        if not l: continue
        m = re.match(r'^Unit (\d+): (.+)$', l)
        if m:
            cur_u = {'n': int(m[1]), 'name': m[2], 'qs': []}; units.append(cur_u); inkey = False; passage = None; continue
        if l == 'Answer key': inkey = True; continue
        if inkey:
            for a, b in re.findall(r'(\d+): ([A-D])', l): keymap[int(a)] = b
            continue
        if cur_u is None: continue
        m = re.match(r'^Passage (\d+) — (.+)$', l)
        if m: passage = f'Passage {m[1]}: {m[2]}'; continue
        m = re.match(r'^(\d+)\.\s+(.+)$', l)
        if m and not re.match(r'^[A-D]\.\s', l):
            cur_q = {'n': int(m[1]), 'q': m[2], 'opt': '', 'p': passage}; cur_u['qs'].append(cur_q); continue
        if cur_q and l.startswith('Answer:'):
            m = re.match(r'^Answer:\s*([A-D])\.\s*(.*?)\s*\|\s*Explanation:\s*(.*)$', l)
            cur_q['al'], cur_q['at'], cur_q['ex'] = m[1], m[2], m[3]; continue
        if cur_q and re.match(r'^[A-D]\.\s', l): cur_q['opt'] += ' ' + l; continue
        if cur_q and 'al' not in cur_q and not cur_q['opt']: cur_q['q'] += ' ' + l   # question continues on the next line
    out = []
    for u in units:
        qs = []
        for c in u['qs']:
            o = split_opts(c['opt']); why = []
            if o and key == 'verbal': o = fix_vocab(u['name'], c['q'], o)
            if not o or len(set(o)) < 4: why.append('options')
            elif o['ABCD'.index(c['al'])] != c['at']: why.append('answer text')
            if keymap.get(c['n']) != c['al']: why.append(f"key {keymap.get(c['n'])}")
            why += arith_ok(c['ex'])
            at = c['at']
            if re.fullmatch(NUM + r'%?', at.replace('Rs ', '').replace(' ', '')) and at.replace('Rs ', '').rstrip('%') not in c['ex'].replace(',', '') and at not in c['ex']:
                why.append('answer not in explanation')
            if why: fails.append((key, c['n'], c['q'][:90], why)); continue
            q = re.sub(r'^Passage \d+:\s*', '', c['q'])
            if c['p']: q = c['p'] + '\n\n' + q
            qs.append({'q': q, 'o': o, 'a': 'ABCD'.index(c['al']), 'ex': c['ex']})
        out.append({'name': u['name'][0].upper() + u['name'][1:], 'qs': qs})
    after = lambda h: next((x for x in L[L.index(h) + 1:] if x), '') if h in L else ''
    intro, tips = after('Introduction'), after('Preparation guidelines')
    return out, intro, tips, fails

def guide():
    """Study guide as a list of parts: {title, kicker, html}. Tables become <table>; examples keep answer and reason."""
    t = subprocess.run(['pandoc', os.path.join(SRC, 'guide.docx'), '-t', 'html', '--wrap=none'], capture_output=True, text=True, check=True).stdout
    t = re.sub(r'\s(?:id|class|style|width)="[^"]*"', '', t)
    t = re.sub(r'<colgroup>.*?</colgroup>', '', t, flags=re.S)
    t = re.sub(r'</?(?:span|div|blockquote)>', '', t)
    return t

if __name__ == '__main__':
    res, allfail = {'sections': []}, []
    for key, name in SECTIONS:
        topics, intro, tips, fails = bank(key)
        allfail += fails
        res['sections'].append({'key': key, 'name': name, 'intro': intro, 'tips': tips, 'topics': topics})
        print(name, [len(t['qs']) for t in topics])
    res['guide'] = guide()
    for f in allfail: print('DROP', f)
    print('dropped', len(allfail))
    json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
