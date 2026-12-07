"""Justujuu question-bank audit, run by build.py on every build (Dec 2026, owner's audit request).

Passes, in order, over every subject (and the past papers):
  1. audit_fixes.json  - hand corrections: edit a question, drop it, or add new ones (dated facts that changed).
  2. grammar           - rewrites of machine-made question templates into plain English.
  3. clarify           - the same question asked with answers of different kinds (a year in one, a place in
                         another) gets "which year" / "where" so the question has one right answer.
  4. dedupe            - within a subject, the same fact asked twice (same answer, near-identical wording)
                         is kept once.
  5. explanations      - a one-line explanation for template questions whose answer can be stated as a fact
                         sentence safely (former names, abbreviations, capitals, founding years...).
  6. references        - questions that quote a named report or census get that source as their reference.
  7. levels            - every question gets a level: 1 Basic, 2 Intermediate, 3 Advanced (rule-based estimate,
                         to be refined with students' scores when accounts move to Firebase).
Each pass counts what it did; build.py prints the counts.
"""
import json, os, re, collections

HERE = os.path.dirname(os.path.abspath(__file__))
STAT = collections.Counter()
YEAR = re.compile(r'^(1[0-9]{3}|20[0-9]{2})$')
NUM = re.compile(r'^[-+]?[\d,]*\.?\d+\s*(%|m|km|kg|years?|days?|members?|judges)?$', re.I)


def norm(x):
    return re.sub(r'\s+', ' ', re.sub(r'[^\w\s]', ' ', str(x).lower())).strip()


# ---------- 2. grammar: machine-made templates ----------
GRAMMAR = [
    (re.compile(r'^In current economic reporting, what does (.+?) refer to\?$'), r'What does \1 stand for?'),
    (re.compile(r'^Which (?:fact|date or number|location or number) is associated with (.+?)\?$'), r'\1:'),
    (re.compile(r'^Who is associated with (.+?)\?$'), r'Identify the person: \1.'),
    (re.compile(r'^Which function is associated with (.+?)\?$'), r'What is the main function of \1?'),
    (re.compile(r'^Which development concept is described by (.+?)\?$'), r'Which development concept means: \1?'),
    (re.compile(r'^What is the year of origin of (.+?)\?$'), r'In which year was \1 founded?'),
    (re.compile(r'^In which year did this event take place: (.+?)\?$'), r'In which year did this happen: \1?'),
    (re.compile(r'^In which year did (?!this )(.+?) take place\?$'), r'In which year did this happen: \1?'),
    # wrong ordinals such as "61th", "62th", "63th" (keep 11th, 12th, 13th)
    (re.compile(r'\b(\d*[02-9]|)1th\b'), r'\g<1>1st'),
    (re.compile(r'\b(\d*[02-9]|)2th\b'), r'\g<1>2nd'),
    (re.compile(r'\b(\d*[02-9]|)3th\b'), r'\g<1>3rd'),
    # "A office" / "A archive" in the HAT passage templates
    (re.compile(r'^A (office|archive)\b'), r'An \1'),
]


def grammar(q):
    for rx, rep in GRAMMAR:
        new = rx.sub(rep, q['q'])
        if new != q['q']:
            new = new[0].upper() + new[1:]
            q['q'] = new
            STAT['grammar: template rewritten'] += 1
            return


# ---------- 5. explanations from safe templates ----------
def _fact(q):
    s, a = q['q'].strip(), str(q['o'][q['a']]).strip()
    rules = [
        (r'^What is the present name of the (?:country|city) formerly called (.+)\?$', lambda m: f'{m[1]} is now called {a}.'),
        (r'^What (?:does|did) (.+?) stand for(?: in the .+ context)?\?$', lambda m: f'{m[1]} stands for {a}.'),
        (r'^What is the full name of (.+)\?$', lambda m: f'{m[1]} stands for {a}.'),
        (r'^What is the short form of (.+)\?$', lambda m: f'{a} is the short form of {m[1]}.'),
        (r'^Which abbreviation (?:denotes|stands for|refers to) (.+)\?$', lambda m: f'{a} is the abbreviation of {m[1]}.'),
        (r'^What is the capital of (.+)\?$', lambda m: f'{a} is the capital of {m[1]}.'),
        (r'^What is the currency of (.+)\?$', lambda m: f'The currency of {m[1]} is: {a}.'),
        (r'^Where is (.+) headquartered\?$', lambda m: f'{m[1]} is headquartered in {a}.'),
        (r'^Where is the headquarters(?: or secretariat)? of (.+)\?$', lambda m: f'The headquarters of {m[1]}: {a}.'),
        (r'^In which year was (.+) founded\?$', lambda m: f'{m[1]} was founded in {a}.'),
        (r'^What is the chemical formula or symbol for (.+)\?$', lambda m: f'The chemical symbol or formula for {m[1]} is {a}.'),
        (r'^What is the SI unit of (.+)\?$', lambda m: f'The SI unit of {m[1][0].lower() + m[1][1:]} is the {a.lower()}.'),
        (r'^On which date is (.+) observed(?: annually)?\?$', lambda m: f'{m[1]} is observed on {a}.'),
        (r'^Which work was authored by (.+)\?$', lambda m: f'{a} is a work by {m[1]}.'),
        (r'^Who wrote (.+)\?$', lambda m: f'{m[1]} was written by {a}.'),
        (r'^Choose the (?:closest )?synonym of ([A-Z][A-Za-z-]+)[.:]?$', lambda m: f'{m[1].capitalize()} and {a.lower()} have nearly the same meaning.'),
        (r'^Choose the word most nearly SIMILAR to ([A-Z][A-Za-z-]+)\.?$', lambda m: f'{m[1].capitalize()} and {a.lower()} have nearly the same meaning.'),
        (r'^Choose the (?:closest )?antonym of ([A-Z][A-Za-z-]+)[.:]?$', lambda m: f'{a.capitalize()} is the opposite of {m[1].lower()}.'),
        (r'^Choose the word most nearly OPPOSITE to ([A-Z][A-Za-z-]+)\.?$', lambda m: f'{a.capitalize()} is the opposite of {m[1].lower()}.'),
    ]
    for rx, f in rules:
        m = re.match(rx, s)
        if m: return f(m)
    return None


def explain(q):
    if q.get('ex') or not isinstance(q.get('o'), list) or re.search(r'[؀-ۿ]', q['q']): return
    f = _fact(q)
    if f:
        q['ex'] = f; STAT['explanations: fact sentence added'] += 1


# ---------- 6. references for named reports and official data ----------
REFS = [
    (r'Census 2023|2023 census', 'Pakistan Bureau of Statistics, 7th Population and Housing Census 2023 (pbs.gov.pk)'),
    (r'Global Hunger Index', 'Global Hunger Index report for the year named (globalhungerindex.org)'),
    (r'Global Gender Gap', 'World Economic Forum, Global Gender Gap Report for the year named (weforum.org)'),
    (r'Human Development Report|Human Development Index', 'UNDP, Human Development Report (hdr.undp.org)'),
    (r'Corruption Perceptions Index', 'Transparency International, Corruption Perceptions Index (transparency.org)'),
    (r'IQAir', 'IQAir, World Air Quality Report for the year named (iqair.com)'),
    (r'Climate Risk Index', 'Germanwatch, Climate Risk Index (germanwatch.org)'),
    (r'Economic Survey', 'Finance Division, Pakistan Economic Survey for the year named (finance.gov.pk)'),
    (r'SDG Index', 'Sustainable Development Report, SDG Index (dashboards.sdgindex.org)'),
    (r'Aqueduct', 'World Resources Institute, Aqueduct Water Risk Atlas (wri.org)'),
    (r'(?:IT|ICT)(?: and IT-enabled services)? exports.*FY20', 'State Bank of Pakistan, balance of payments data (sbp.org.pk)'),
    (r'remittances.*FY20|FY20.*remittances', 'State Bank of Pakistan, workers’ remittances data (sbp.org.pk)'),
    (r'policy rate', 'State Bank of Pakistan, monetary policy statements (sbp.org.pk)'),
    (r'current account.*FY20|FY20.*current account', 'State Bank of Pakistan, balance of payments data (sbp.org.pk)'),
    (r'World Heritage', 'UNESCO World Heritage List (whc.unesco.org)'),
    (r'Nobel', 'The Nobel Prize, official site (nobelprize.org)'),
    (r'Article \d+[A-Z]*\b.*Constitution|Constitution.*Article \d+', 'Constitution of the Islamic Republic of Pakistan, 1973 (na.gov.pk)'),
    (r'\bWHO guideline', 'World Health Organization guidelines (who.int)'),
]
REFS = [(re.compile(r, re.I), t) for r, t in REFS]


def reference(q):
    if q.get('ref') or not isinstance(q.get('o'), list): return
    for rx, t in REFS:
        if rx.search(q['q']):
            q['ref'] = t; STAT['references: source added'] += 1; return


# ---------- 7. difficulty levels ----------
BASE = {'Everyday Science': 0, 'Islamic Studies': 0, 'General': 1, 'Geography': 1, 'Pakistan Studies': 1, 'Current Affairs': 1,
        'International Organizations': 1, 'English': 1, 'Urdu': 1, 'Basic Mathematics': 1, 'Biological Sciences': 1,
        'Physical Sciences': 1, 'Environment Studies': 1, 'Food Sciences': 1, 'Computer Science and Information Technology': 1,
        'Accounting, Auditing and Public Finance': 2, 'LAW-GAT': 2, 'Pakistan Economy and Development': 2, 'Constitutional Law': 2,
        'Supreme Court Jobs': 1, 'LAT Past Questions': 1}
EASY = re.compile(r'^(What is the capital of|What is the SI unit|What does .{1,12} stand for|What is the full name of|What is the short form of'
                  r'|Which country has .+ as its capital|What is the currency of|Choose the (closest )?(synonym|antonym)|The SI unit of)', re.I)
HARD = re.compile(r'\b(NOT|EXCEPT|incorrect|correctly matched|in that order|both|neither|least likely|most likely|strengthens|weakens|assumption)\b')
DETAIL = re.compile(r'\b(how many votes|which round|lasted|scored|margin|per cent|percent|%|million|billion|crore|lakh|km|metres|\d{1,2} (January|February|March|April|May|June|July|August|September|October|November|December))\b', re.I)


def level(q, subj):
    s = q['q']; o = [str(x) for x in q['o']]; a = o[q['a']]
    sc = BASE.get(subj, 1)
    if subj.startswith(('HAT', 'Mental')) or subj in ('Logical and Analytical Reasoning', 'Reading and Verbal Comprehension',
                                                      'Quantitative and Numerical Processing', 'Problem-Solving and Decision-Making'):
        sc = 1
    if EASY.search(s): sc -= 1
    if HARD.search(s): sc += 1
    if len(s) > 100: sc += 1
    if len(s) > 220 or '\n' in s: sc += 1
    if DETAIL.search(s + ' ' + a): sc += 1
    if YEAR.match(a.strip()):
        yrs = [int(x) for x in o if YEAR.match(x.strip())]
        if len(yrs) == len(o) and max(yrs) - min(yrs) <= 12: sc += 1
    elif len(a) > 2 and sum(1 for x in o if x != a and (a.lower() in x.lower() or x.lower() in a.lower() or a.split()[0] == x.split()[0])) >= 1:
        sc += 1                                              # a wrong option that looks very like the answer
    if q.get('src') and 'PMS' in str(q.get('src')): sc += 1
    if len(re.findall(r'\d+(?:\.\d+)?', s)) >= 3: sc += 1          # several figures: a calculation
    q['lv'] = 1 if sc <= 1 else 2 if sc == 2 else 3
    STAT[f'level {q["lv"]}'] += 1


# ---------- 1. hand fixes ----------
def load_fixes():
    p = os.path.join(HERE, '..', 'data', 'audit_fixes.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'edit': [], 'drop': [], 'add': []}


def run(data, past):
    F = load_fixes()
    edits = {x['match']: x for x in F.get('edit', [])}
    drops = set(F.get('drop', []))
    used = set()
    for s in data:
        for t in s['topics']:
            keep = []
            for q in t['qs']:
                if not isinstance(q, dict): keep.append(q); continue
                if q['q'] in drops: STAT['hand fixes: dropped'] += 1; used.add(q['q']); continue
                x = edits.get(q['q'])
                if x:
                    used.add(q['q'])
                    for k in ('q', 'o', 'a', 'ex', 'ref'):
                        if k in x: q[k] = x[k]
                    STAT['hand fixes: corrected'] += 1
                keep.append(q)
            t['qs'] = keep
    for x in F.get('add', []):
        s = next((s for s in data if s['name'] == x['subject']), None)
        t = s and next((t for t in s['topics'] if t['name'] == x['topic']), None)
        if not t: print('AUDIT WARNING: no topic for added question', x['subject'], '|', x['topic']); continue
        t['qs'].append({k: x[k] for k in ('q', 'o', 'a', 'ex', 'ref') if k in x}); STAT['hand fixes: added'] += 1
    for m in set(edits) | drops:
        if m not in used: print('AUDIT WARNING: fix matched nothing:', m[:90])

    bx = os.path.join(HERE, '..', 'data', 'explanations.json')
    BX = json.load(open(bx, encoding='utf-8')) if os.path.exists(bx) else {}
    for s in data:
        qs = [q for t in s['topics'] for q in t['qs'] if isinstance(q, dict)]
        for q in qs: grammar(q)
        # 3. clarify: one question text, answers of different kinds
        by = collections.defaultdict(list)
        for q in qs: by[norm(q['q'])].append(q)
        for k, grp in by.items():
            kinds = {('year' if YEAR.match(str(q['o'][q['a']]).strip()) else 'other') for q in grp}
            if len(grp) > 1 and len(kinds) > 1 and re.search(r'\bin:?$', grp[0]['q'].strip()):
                for q in grp:
                    a_ = str(q['o'][q['a']]).strip()
                    how = 'in which year?' if YEAR.match(a_) else 'in which month and year?' if re.search(r'\b(1[0-9]{3}|20[0-9]{2})\b', a_) else 'in which place?'
                    q['q'] = re.sub(r'\bin:?$', how, q['q'].strip())
                    STAT['clarified: same question, different kind of answer'] += 1
        # 4. dedupe within the subject
        seen = collections.defaultdict(list)
        for t in s['topics']:
            keep = []
            for q in t['qs']:
                if not isinstance(q, dict) or 'correctly matched' in q['q'] or q.get('img'): keep.append(q); continue
                toks = set(norm(q['q']).split()); ans = norm(q['o'][q['a']]); digs = tuple(re.findall(r'\d+', q['q']))
                dup = False
                for toks2, ans2, digs2 in seen[ans[:24]]:
                    if digs == digs2 and (ans == ans2 or (len(ans) > 3 and (ans in ans2 or ans2 in ans))) and toks and \
                       len(toks & toks2) / len(toks | toks2) >= 0.8:
                        dup = True; break
                if dup: STAT['duplicates removed (same fact, same subject)'] += 1; continue
                seen[ans[:24]].append((toks, ans, digs)); keep.append(q)
            t['qs'] = keep
        for t in s['topics']:
            for q in t['qs']:
                if not isinstance(q, dict): continue
                x = BX.get(f"{q['q']}|{q['o'][q['a']]}")
                if x and not q.get('ex'): q['ex'] = x; STAT['explanations: written for bank questions'] += 1
                explain(q); reference(q); level(q, s['name'])
    px = os.path.join(HERE, '..', 'data', 'past_explanations.json')
    PX = json.load(open(px, encoding='utf-8')) if os.path.exists(px) else {}
    for s in past:
        for q in s['qs']:
            grammar(q)
            x = PX.get(f"{q.get('src', '')}|{q['q']}")
            if x and not q.get('ex'): q['ex'] = x; STAT['explanations: written for past-paper questions'] += 1
            explain(q); reference(q); level(q, s.get('name', ''))
    return STAT
