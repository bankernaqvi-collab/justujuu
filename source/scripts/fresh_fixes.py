"""Last pass over the whole question bank (owner's "Fresh Directions", 2 Jan 2027); build.py calls run() after the facts pass.

1. REPEATS. source/data/repeat_drop.json lists questions that ask a fact another question of the same subject already asks
   (pairs found by machine, each read before it was listed). Repeats that follow a pattern are left out by rule: one country's
   capital or currency asked once per organisation, one office problem told for three offices, one sentence with three subjects.
2. TEMPLATES. Sums and puzzles made from one sentence with other numbers: at most CAP of each (an even spread is kept).
3. LAW. An explanation that only names a section now quotes the words of the section (statute.py), or gives the rule in a
   sentence written by hand (source/data/fresh_ex.json). A question that cites a section without naming the Act gets the Act's
   name in front, "[Stamp Act, 1899] Under s.5 ...", because in a mixed test the page title is not there. The name is not part
   of the question's ID (app.js qid, revise.js, qa_check.py leave it out), so saved lists keep working.
4. STATUS. Every question gets a check status for the team's dashboard (qa_status.py).
A list entry that matches nothing prints FRESH WARNING.
"""
import collections, json, os, re
import statute as T

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
_j = lambda f: json.load(open(os.path.join(DATA, f), encoding='utf-8'))
ans = lambda q: str(q['o'][q['a']])
words = lambda s: re.findall(r'[^\W_]+', (s or '').lower())
past = lambda q: str(q.get('src', '')).startswith(('Past paper', 'Adapted')) or bool(q.get('fixo'))

CAP = 12
CAPS = (('Find the next term', 40), ('Find the missing term', 20), ('Five people sit in a row', 30))
CAP_SUBJ = {'Basic Mathematics', 'Quantitative and Numerical Reasoning', 'Logical and Analytical Reasoning', 'Problem-Solving and Decision-Making',
            'Accounting, Auditing and Public Finance'}
_NAMES = 'Ali|Sana|Hina|Raza|Zain|Maryam|Imran|Nida|Salman|Ahmed|Saad|Farah|Asad|Omar|Ayesha|Bilal|Hamza|Sara|Usman|Fatima|Kamran|Noor|Tariq'
def template(q):
    """The sentence with its numbers and names taken out."""
    s = re.sub(r'[\d.,/½¼¾⅓]+', '#', q)
    s = re.sub(r'(?<![.?!:] )(?<!^)\b[A-Z][a-z]+\b', 'N', s)
    s = re.sub(r'(?:(?<=[.;#] )|^)(' + _NAMES + r')\b', 'N', s)
    return re.sub(r'\s+', ' ', s).strip()
def cap_of(q): return next((n for k, n in CAPS if q.startswith(k)), CAP)
def computed(s, q): return s in CAP_SUBJ and (s != 'Accounting, Auditing and Public Finance' or 'audit risk model' in q or re.search(r'Rs|%', q)) and bool(re.search(r'\d.*\d', q) or 'N' in template(q).split())

def pattern_key(s, q):
    """Two questions with the same key and the same answer ask the same thing."""
    if s == 'International Organizations':
        m = re.search(r'\b(capital|currency)\b', q)
        if m:
            x = re.sub(r'\b(?:the )?[A-Z][A-Za-z-]{2,} member\b', 'country', q); x = re.sub(r'\b(used (?:by|in)|the|country|which|what|is|national|of|has|as|its)\b', ' ', x, flags=re.I)
            return 'io ' + ' '.join(sorted(words(x)))
    if s == 'Problem-Solving and Decision-Making': 
        x = re.sub(r'^In a (?:district administration|municipal service office|public-sector field unit), ', '', q)
        if x != q: return 'ps ' + ' '.join(words(x))
    if s.startswith('HAT Verbal'):
        x = re.sub(r'\bThe (?:committee|director|supervisor|manager|teacher|officer)\b', 'The person', q)
        if x != q: return 'hv ' + ' '.join(words(x))
    if s == 'English' and re.match(r'There are two \w+\. ___ one is yours\?', q): return 'en two'
    return None

# ---------- law ----------
REF = re.compile(r'\b(s\.|ss\.|[Ss]ections?|r\.|[Rr]ules? \d|O\.|Order [IVXL]+|Art\.|Arts\.|[Aa]rticles?|[Ss]chedule|(?:the|this) (?:Act|Ordinance|Order|Code|Court may|Committee|Tribunal|Authority|Board|Controller|Registrar|Ombuds))')
NAMED = re.compile(r'\b(PPC|CPC|CrPC|Cr\.?P\.?C|QSO|MFLO|SRA|TPA|CNSA|AMLA|ATA|PECA|GWA|DMMA|JJSA|IRRO|SRPO|PSMA|PTPA|KP|CRRA|Limitation Act|Contract Act|Evidence|Constitution|Act,? (?:of )?\d{4}|\d{4} Act|Ordinance,? (?:of )?\d{4}|[A-Z][a-z]+(?: [A-Z]?[a-z]+){0,4} (?:Act|Ordinance|Order|Code|Rules))\b')
LAWPRE = re.compile(r'^\[[^\]]*(?:Act|Ordinance|Order|Code|Constitution|laws)\b[^\]]*\] ')      # same pattern in app.js, revise.js and qa_check.py
def bare(q): return LAWPRE.sub('', q)
def unnamed(q): return bool(REF.search(q)) and not NAMED.search(q) and not LAWPRE.match(q)

def quote(S, topic, q, force=False):
    """A fuller explanation from the words of the section, or None."""
    r = T.find(S, topic, q)
    if not r: return None
    act, k, e = r; sh, fig = T.support(q, e); a = ans(q)
    num = bool(re.match(r"(?:s\.|ss\.|Section|Art|O\.|Order|r\.)", a))
    if not force and (not (sh >= .5 or num) or fig and not num or re.search(r'\bv\.? ', q['q'])): return None
    aw = T.words(a) - T.words(q['q']); an = T.nums(T.CITE.sub(' ', a)) - T.nums(q['q']); qw = T.words(q['q'])
    def ok(x, strict=True):
        """Whole enough to quote, carries the answer, and says more than the question."""
        if len(x.split()) < 5 or re.search(r'\b(if|when|where|that|and|or|of|the|to|by|a|an|must|then|is|as|for|in|following|namely|given)\W*$', x): return False
        xw, xn = T.words(x), T.nums(re.sub(r'\(\w{1,4}\)', ' ', x))
        if strict and not num and (an and not an & xn or aw and len(aw & xw) / len(aw) < .34): return False
        return bool(num or an or aw - xw != aw or len(qw & xw) < .9 * len(xw))
    x = ''
    for lim, st in ((58, True), (85, True)) + (((58, False),) if force else ()):
        x, sc = T.excerpt(q, e, lim, lambda y: ok(y, st))
        if x: break
    if not x: return None
    old = (q.get('ex') or '').strip(); left = T.CITE.sub(' ', old); left = re.sub(r'\(\w{1,4}\)', ' ', left)
    extra = '' if len([w for w in words(left) if len(w) > 2 and w not in ('sub', 'para', 'and', 'proviso', 'act', 'the', 'section')]) < 2 or len(words(old)) < 3 else ' ' + old.rstrip('.') + '.'
    h = e['h'].strip(' .'); h = T.clean(h)
    return f'{T.cite(topic, act, k)}, {T.name(topic, act)}' + (f' ({h})' if 2 < len(h) < 90 else '') + (f', in substance: {x.rstrip(".")}.' if topic.startswith(T.SOFT) else f': “{x.rstrip(".")}.”') + extra

def no_distractor(ex):
    """'1703 and 1805 are distractors.' tells a student nothing: such clauses are cut (never the whole explanation)."""
    out = []
    for x in re.split(r'(?<=[.!?])\s+', ex):
        if 'distractor' in x:
            x = '; '.join(c.strip() for c in x.rstrip('.').split(';') if 'distractor' not in c)
            if not x: continue
            x = x[0].upper() + x[1:] + '.'
        out.append(x)
    return ' '.join(out) or ex
def run(data, J, STAT=None):
    C = collections.Counter(); S = T.index(J)
    drop = {(d['s'], d['q'], d['a']): d for d in _j('repeat_drop.json')}; hand = _j('fresh_ex.json'); edit = {(d['q'], d['a']): d for d in _j('fresh_edits.json')}
    ct = _j('career_test.json'); prot = set()                                                # questions of the career test stay; the other copy goes
    def walk(x):
        if isinstance(x, str): prot.add(x)
        elif isinstance(x, (list, dict)): [walk(y) for y in (x.values() if isinstance(x, dict) else x)]
    walk(ct)
    for k in [k for k in drop if k[1] in prot]:
        d = drop.pop(k); m = next((ans(q) for s in data if s['name'] == k[0] for t in s['topics'] for q in t['qs'] if q['q'] == d['keep'] and not past(q)), None)
        if m and d['keep'] not in prot: drop[(k[0], d['keep'], m)] = d
    force = set(_j('fresh_quote.json')); usedd, usedh, usede = set(), set(), set()
    for s in data:
        sn = s['name']; seen = set(); fam = collections.defaultdict(list)
        for t in s['topics']:
            keep = []
            for q in t['qs']:
                k = (sn, q['q'], ans(q))
                if k in drop: usedd.add(k); C['repeat'] += 1; continue
                e = edit.get(k[1:])
                if e:
                    usede.add(k[1:]); C['edited'] += 1
                    if 'nq' in e: q['q'] = e['nq']
                    if 'o' in e: q['o'] = list(e['o']); q['a'] = e['o'].index(e['ans'])
                    if 'ex' in e: q['ex'] = e['ex']
                    q['_st'] = 'corrected'
                p = None if past(q) else pattern_key(sn, q['q'])
                if p:
                    p = (p, ans(q).lower())
                    if p in seen and q['q'] not in prot: C['pattern'] += 1; continue
                    seen.add(p)
                keep.append(q)
                if not past(q) and computed(sn, q['q']): fam[(t['name'], template(q['q']))].append(q)
            t['qs'] = keep
        gone = set()
        for (tn, tp), L in fam.items():
            n = cap_of(L[0]['q'])
            if len(L) > n:
                ok = {round(i * (len(L) - 1) / (n - 1)) for i in range(n)}
                gone |= {id(q) for i, q in enumerate(L) if i not in ok and q['q'] not in prot}; C['templates'] += 1
        for t in s['topics']:
            n = len(t['qs']); t['qs'] = [q for q in t['qs'] if id(q) not in gone]; C['capped'] += n - len(t['qs'])
        for t in s['topics']:
            for q in t['qs']:
                key = bare(q['q']) + '|' + ans(q)
                if key in hand: q['ex'] = hand[key]; usedh.add(key); C['explained by hand'] += 1; q['_st'] = q.get('_st') or 'explained'
                if sn != 'Judicial Exams': continue
                tn = t['name']; r = T.find(S, tn, q)
                if r:
                    q['_law'] = True; act0 = r[0]
                if key not in hand and (len(words(q.get('ex'))) <= 4 or key in force):
                    x = quote(S, tn, q, key in force)
                    if x: q['ex'] = x; C['quoted'] += 1; q['_st'] = q.get('_st') or 'explained'
                    elif key in force: print('FRESH WARNING: no quotation found:', key[:90])
                if unnamed(q['q']):
                    act = None
                    m = next((m for m in T.CITE.finditer(q['q'])), None)
                    if m and r:
                        k = (f'O{m["on"]}r{m["or"]}' if m['o'] else m['n']).replace('-', ''); hit = [(a, d[k]) for a, d in S[tn].items() if k in d]
                        need = T.words(T.CITE.sub(' ', q['q']) + ' ' + ans(q)) - T.words(tn)
                        best = max(((len(need & T.words(e['h'] + ' ' + ' '.join(e['p']))) / max(1, len(need)), a) for a, e in hit), default=(0, ''))
                        if best[0] >= .4: act = T.name(tn, best[1])
                    fixed = next((v for k2, v in STEMS if q['q'].startswith(k2)), None); act = fixed or act or act_for(tn, q['q'])
                    if re.search(r'\bv\.? ', q['q']): act = '-'
                    if act == '-': continue
                    if act: q['q'] = f'[{act}] {q["q"]}'; C['named'] += 1
                    else: C['unnamed left'] += 1; LEFT.append((tn, q['q'], ans(q), q.get('ex', '')))
    for s in data:
        for t in s['topics']:
            for q in t['qs']:
                if 'distractor' in str(q.get('ex') or '') and 'distractor' not in q['q']: q['ex'] = no_distractor(q['ex']); C['distractor remark cut'] += 1
    for k in set(drop) - usedd: print('FRESH WARNING: repeat_drop matched nothing:', k[0], '|', k[1][:80])
    for k in set(hand) - usedh: print('FRESH WARNING: fresh_ex matched nothing:', k[:100])
    for k in set(edit) - usede: print('FRESH WARNING: fresh_edits matched nothing:', k[0][:100])
    print('fresh pass:', dict(C)); return C
LEFT = []
# the Act for a stem that cites a section without naming it: by the start of the stem, then by topic ('-' = leave the stem alone)
_DV, _CP, _SP = 'Sindh Domestic Violence Act, 2013', 'Sindh Consumer Protection Act, 2014', 'Offences Against Property (Enforcement of Hudood) Ordinance, 1979'
STEMS = (('Hadd is NOT imposed under s.10', _SP), ('Hadd is not enforced under s.11', _SP), ('A partnership at will under s.7', 'Partnership Act, 1932'),
         ('The limitation for a suit to cancel an instrument under Art.91', 'Limitation Act, 1908'), ('Under s.489-F', 'Pakistan Penal Code, 1860'),
         ('Under Article 227', 'Constitution of Pakistan'), ('The limitation for review of a Supreme Court judgment', 'Constitution of Pakistan'),
         ('The right to a clean and healthy', 'Constitution of Pakistan'), ('Sexual abuse under s.5(l)', _DV), ('Trespass under s.5(m)', _DV), ('Economic abuse under s.5(o)', _DV),
         ('A protection order under s.11', _DV), ('An appeal against conviction under s.15(1)', _DV), ('The Authority may fine a violator', _CP), ('An appeal against a fine imposed by the Authority', _CP),
         ('The "Authority" under the Act', _CP), ('A manufacturer infringing ss.4', _CP), ('The equivalent in Pakistan of the omitted', 'Specific Relief Act, 1877'),
         ('After the Twenty-seventh Amendment', '-'), ('Under the proviso to s.62(1)', 'Stamp Act, 1899'), ('Hizanat', '-'), ('The mischief rule', '-'))
_SKIP = ('Medical Jurisprudence', 'Law of Torts', 'Islamic Jurisprudence', 'Domestic Violence and Consumer', 'Everyday Science')
TOPICN = {'Muslim Family Laws': 'Muslim Family Laws Ordinance, 1961', 'Federal Rent Laws': 'Cantonment and Islamabad rent laws', 'The Hudood Ordinances': 'Offence of Zina (Enforcement of Hudood) Ordinance, 1979',
          'Court Fees Act': 'Court Fees Act, 1870', 'Partition Act': 'Partition Act, 1893', 'Defamation Ordinance': 'Defamation Ordinance, 2002', 'Khyber Pakhtunkhwa Rent Law': 'KP Urban Rent Restriction Ordinance, 1959',
          'Constitution of Pakistan': 'Constitution of Pakistan', 'Prevention of Trafficking': 'Trafficking in Persons and Smuggling of Migrants Acts, 2018', 'Muslim Personal Law': '-', 'Pre-emption': 'Khyber Pakhtunkhwa Pre-emption Act, 1987'}
def act_for(tn, q):
    for k, v in STEMS:
        if q.startswith(k): return v
    if re.search(r'\bv\.? |rule of interpretation|golden rule|SHC|PLD|SCMR', q) or tn.startswith(_SKIP): return '-'
    return next((v for k, v in TOPICN.items() if tn.startswith(k)), None) or re.sub(r'^The |\s*\([^()]*(?:with|Gift|Fundamental)[^()]*\)$', '', tn)
