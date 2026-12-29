#!/usr/bin/env python3
"""MDCAT past papers -> source/data/mdcat_papers.json  (run after parse_mdcat.py; needs scikit-learn)

Input (git-ignored, owner's originals): source/inputs/mdcat/papers_lines.json = {paper: {page: [text blocks]}},
the text of MDCAT_Editable_2000-2026.docx, plus source/data/mdcat/nums2026.txt (typed from the page photographs).
Only the exam questions, their options and the key LETTERS are used: nothing of the compilers' names, adverts,
contact numbers or written explanations. Every paper says how its key was obtained (KEYS).
Hand corrections of keys: source/data/mdcat/key_fixes.json {paper slug: {number: [letter, why]}}."""
import json, re, os, collections, html, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); DATA = os.path.join(ROOT, 'data')
P = json.load(open(os.path.join(ROOT, 'inputs', 'mdcat', 'papers_lines.json')))
SUBJ = {'biology': 'Biology', 'zoology': 'Biology', 'botany': 'Biology', 'chemistry': 'Chemistry', 'physics': 'Physics', 'english': 'English',
        'logical reasoning': 'Logical Reasoning', 'logical': 'Logical Reasoning', 'mathematics': 'Physics'}
FOOT = re.compile(r'^(DANIMEDICO|DaniMedico \||Page \d+ of|MDCAT .{2,40}PAST PAPER|Making Quality|MDCAT MCQs Bank|Conducting Authority)', re.I)
def lines(n):
    out = []
    for k, v in P[n].items():
        for blk in v:
            for l in blk.split('\n'):
                l = re.sub(r'\s+', ' ', l).strip()
                if l: out.append((int(k), l))
    return out
def parse(n):
    L = [x for x in lines(n) if not FOOT.match(x[1])]
    secs = []; cur = None; q = None; keys = {}; mode = ''; prov = ''
    restart = 0
    start = next((j for j, x in enumerate(L) if x[1] == '1.' and not re.match(r'^\d', L[j + 1][1])), None)
    i = 0
    while i < len(L):
        pg, l = L[i]; nx = L[i + 1][1] if i + 1 < len(L) else ''
        if l == 'Keys' and mode == 'q': mode = 'k'; i += 1; continue
        if l.startswith('Thank You!'): mode = 'end'
        if mode in ('', 'q'):
            m = re.match(r'^Questions? (\d+)(?:[–-](\d+))?\b.*\b(MCQs?|questions?)\b', nx)
            if m and len(l) < 60 and not re.match(r'^\d+\.', l):
                if cur and int(m.group(1)) <= (cur['qs'][-1]['n'] if cur['qs'] else 0): restart += 1
                cur = {'name': l, 'qs': [], 'first': int(m.group(1)), 'part': restart}; secs.append(cur); mode = 'q'; q = None; i += 2; continue
            if mode == '' and i == start and cur is None:
                cur = {'name': 'Mixed', 'qs': [], 'first': 1, 'part': 0}; secs.append(cur); mode = 'q'
        if mode == 'q':
            want = q['n'] + 1 if q else cur['first']
            m = re.match(r'^(\d{1,3})\.(?: (.+))?$', l)
            if m:
                k = int(m.group(1))
                if not m.group(2): ok = k == want or (q and 0 < k - q['n'] < 6 and len(q['o']) >= 2) or (q is None and abs(k - want) < 4)
                else: ok = k == want and (q is None or len(q['o']) >= 2)
                if ok:
                    q = {'n': k, 'q': [m.group(2)] if m.group(2) else [], 'o': []}; cur['qs'].append(q); i += 1; continue
            m = re.match(r'^([A-Ea-e]) ?[\).] ?(.*)$', l)
            if q is not None and m and ord(m.group(1).upper()) - 65 == len(q['o']): q['o'].append([m.group(2)]); i += 1; continue
            if q is not None: (q['o'][-1] if q['o'] else q['q']).append(l)
        elif mode == 'k':
            m = re.match(r'^(\d{1,3})$', l)
            if m and re.match(r'^([A-EXa-e]|[—-]|.{1,14})$', nx) and not re.match(r'^\d+$', nx):
                keys.setdefault(int(m.group(1)), []).append(nx); i += 2; continue
        i += 1
    for s in secs:
        for q in s['qs']:
            k = keys.get(q['n'], []); q['k'] = k[s['part']] if s['part'] < len(k) else (k[0] if k and not s['part'] else '')
            q['q'] = ' '.join(q['q']); q['o'] = [' '.join(o) for o in q['o']]
    return secs
# ---- NUMS papers (another layout) ----
NF = re.compile(r"mdcatguide|mbbs\.com|^Page \d+|Pakistan's #1|WhatsApp|^NUMS 20\d\d —|YouTube Facebook|ORDER FORM|ORDER:|^\d\. (Name|Mobile|Address)|^_+$|FREE Delivery|^Delivery$|STUDY GROUP|Free PDF|Download more|NUMS Past Papers|NUMS Entry Test Book|Cash on", re.I)
def nums(L):
    d = next(i for i, x in enumerate(L) if 'COMPLETE ANSWER KEY WITH' in x[1]); g = next((i for i, x in enumerate(L) if x[1].startswith('QUICK ANSWER')), d)
    secs = []; cur = q = None
    for pg, l in L[:min(d, g)]:
        if NF.search(l): continue
        m = re.match(r'^SECTION \d+ — (\w+)', l)
        if m:
            nm = m.group(1).capitalize()
            if not cur or cur['name'] != nm: cur = {'name': nm, 'qs': []}; secs.append(cur)
            q = None; continue
        m = re.match(r'^Q(\d+)(?: (\D.+))?$', l)
        if m and cur is not None: q = {'n': int(m.group(1)), 'q': [m.group(2)] if m.group(2) else [], 'o': []}; cur['qs'].append(q); continue
        if q is None: continue
        m = re.match(r'^([A-D])(?: (.*))?$', l)
        if m and ord(m.group(1)) - 65 == len(q['o']) and q['q']: q['o'].append([m.group(2)] if m.group(2) else []); continue
        (q['o'][-1] if q['o'] else q['q']).append(l)
    K = {}; n = None
    for pg, l in L[d:]:
        m = re.match(r'^Q(\d+)\. ', l)
        if m: n = int(m.group(1)); continue
        m = re.match(r'^(?:Correct Answer: )?([A-D])[.)] ?', l)
        if m and n and n not in K: K[n] = m.group(1)
    for s in secs:
        for q in s['qs']: q['q'] = ' '.join(q['q']); q['o'] = [' '.join(o) for o in q['o']]; q['k'] = K.get(q['n'], '')
    return secs
def nums26():
    secs = []; n = 0
    for l in open(os.path.join(DATA, 'mdcat', 'nums2026.txt')):
        l = l.strip()
        if l.startswith('#'): secs.append({'name': l[1:], 'qs': []}); continue
        if l: n += 1; f = l.split('|'); secs[-1]['qs'].append({'n': n, 'q': f[0], 'o': f[1:-1], 'k': f[-1]})
    return secs
# ---- list of papers: slug, title, group, year, source name, key type, note ----
OFF, PRN, WRK = 'official', 'printed', 'worked'
L_ = []
def add(slug, title, group, year, src, key, by='', note='', old=0): L_.append(dict(slug=slug, title=title, group=group, year=year, src=src, key=key, by=by, note=note, old=old))
UHS = 'University of Health Sciences (UHS), Lahore'
for y in (2026, 2025, 2024, 2023, 2022, 2020, 2019, 2018, 2017, 2016, 2015, 2014, 2013, 2012, 2011, 2010, 2009, 2008):
    k = WRK if y in (2026, 2023, 2020, 2019) else OFF
    nt = {2023: 'Our copy begins at question 16.', 2019: 'The last question is incomplete in our copy.', 2017: 'Our copy has no Chemistry section.', 2020: 'The 2020 test was one national paper; this is the edition used in Punjab, with a few questions missing from our copy.'}.get(y, '')
    add(f'punjab-{y}', f'Punjab MDCAT {y}', 'Punjab', y, f'{y} Punjab MDCAT Past Paper', k, UHS if y != 2020 else 'Pakistan Medical Commission (national test)', nt)
add('punjab-2017-retake', 'Punjab MDCAT 2017 (second test)', 'Punjab', 2017, '2017 Reconduct Punjab MDCAT Past Paper', WRK, UHS, 'Our copy ends at question 209.')
SB = {2026: 'SIBA Testing Services (STS), Sukkur', 2025: 'SIBA Testing Services (STS), Sukkur', 2024: 'Dow University of Health Sciences, Karachi', 2023: 'Jinnah Sindh Medical University, Karachi', 2022: 'Dow University of Health Sciences, Karachi', 2020: 'Pakistan Medical Commission (national test)'}
for y in (2026, 2025, 2023, 2022, 2020) + tuple(range(2019, 2000, -1)):
    k = OFF if y in (2025, 2023, 2022) else WRK if y in (2026, 2020) else PRN
    add(f'sindh-{y}', f'Sindh MDCAT {y}', 'Sindh', y, f'Sindh MDCAT Past Paper {y}', k, SB.get(y, ''), {2026: 'No official copy of this paper was released: these are the questions candidates recalled.', 2020: 'The 2020 test was one national paper; this is the edition used in Sindh.'}.get(y, ''))
add('sindh-2024-first', 'Sindh MDCAT 2024 (first test)', 'Sindh', 2024, 'Sindh MDCAT Past Paper 2024 First Test', WRK, SB[2024], 'This test was later held again; see the retake.')
add('sindh-2024-retake', 'Sindh MDCAT 2024 (retake)', 'Sindh', 2024, 'Sindh MDCAT Past Paper 2024 Retake', OFF, 'SIBA Testing Services (STS), Sukkur', 'Part of the paper only: our copy does not have every question.')
add('sindh-2000', 'Sindh medical entry test 2000', 'Sindh', 2000, 'Sindh 2000 - Evergreen edition', WRK)
KM = 'Khyber Medical University (KMU), Peshawar'; ET = 'Educational Testing and Evaluation Agency (ETEA), Peshawar'
for y in (2026, 2025, 2024, 2023, 2022) + (2019,) + tuple(range(2017, 2004, -1)):
    add(f'kp-{y}', f'KP MDCAT {y}', 'Khyber Pakhtunkhwa', y, f'{y} Kpk MDCAT Past Paper', OFF if y >= 2024 else PRN if y in (2019, 2018) else WRK, KM if y >= 2024 or y == 2022 else ET, {2023: 'Our copy has about two thirds of the paper. This test was later held again.', 2011: 'The last question is missing from our copy.'}.get(y, ''))
add('kp-2023-retake', 'KP MDCAT 2023 (retake)', 'Khyber Pakhtunkhwa', 2023, '2023 Reconduct Kpk MDCAT Past Paper', WRK, KM)
BU = 'Bolan University of Medical and Health Sciences (BUMHS), Quetta'
for y in (2026, 2025, 2024, 2023, 2022) + tuple(range(2019, 2008, -1)) + (2007, 2006, 2005, 2004, 2003, 2002):
    add(f'balochistan-{y}', f'Balochistan MDCAT {y}', 'Balochistan', y, f'{y} Balochistan MDCAT Past Paper', OFF if 2022 <= y <= 2025 or y == 2019 else WRK if y == 2009 else PRN, BU if y >= 2022 else '', {2026: 'Five answers in the key that came with the paper were wrong and are corrected here.', 2025: 'Four answers of the official key are corrected here, and five questions with no single right answer have no key.'}.get(y, 'A few questions are missing from our copy.' if y in (2023, 2022, 2017, 2016, 2014) else ''))
SZ = 'Shaheed Zulfiqar Ali Bhutto Medical University (SZABMU), Islamabad'
for y in (2026, 2025, 2024, 2023, 2022, 2015, 2012):
    add(f'islamabad-{y}', f'Islamabad (SZABMU) MDCAT {y}' if y > 2015 else f'Islamabad medical entry test {y}', 'Islamabad, AJK and Gilgit-Baltistan', y, f'{y} SZABMU MDCAT Past Paper', {2024: WRK, 2023: WRK, 2015: WRK, 2012: PRN}.get(y, OFF), SZ, 'Part of the paper only.' if y < 2020 else '')
add('national-2020', 'National MDCAT 2020', 'National test 2020', 2020, '2020 SZABMU MDCAT Past Paper', PRN, 'Pakistan Medical Commission', 'One paper for the whole country. This edition was used in Islamabad and Balochistan, and nearly the same one in KP.')
# Left out on purpose: NUMS 2012-2019 (keys often wrong or not matching the questions; NUMS itself dates from 2015), KP 2018 (formulas lost),
# Sindh 2023 second test (no options), Islamabad 2013 and 2016 (fragments), the 2021 and 2020 'unit-wise' compilations (not papers).
NU = 'National University of Medical Sciences (NUMS), Rawalpindi'
add('nums-2026', 'NUMS MDCAT 2026', 'NUMS (Army medical colleges)', 2026, '*nums26', OFF, NU, 'Paper I only (Paper II is a psychological test).')
for y in range(2025, 2019, -1): add(f'nums-{y}', f'NUMS entry test {y}', 'NUMS (Army medical colleges)', y, f'*nums{y}', PRN, NU)
NST = {2020: 1, 2019: 27, 2018: 52, 2017: 67, 2016: 84, 2015: 107}
# ---- cleaning ----
BANNED = re.compile(r'dani ?medico|mdcat ?guide|perfect ?24|pak learning|mbbs\.com|whatsapp|03\d\d-?\d{7}|fraz mallick|\bPTS\b|grand test|linktr', re.I)
GAP = re.compile(r'(question|stem|options?|figure|diagram|graph)[^\]]{0,60}(missing|not visible|not included|illegible|cut off|not readable)|\[(partially )?(illegible|obscured|missing|redacted|cut)|XXXXX|as printed|\[option|not legible|partially obscured', re.I)
def tidy(t):
    t = t.replace('\u00ad', '').replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('¡s', 'is').replace('¡n', 'in')
    t = re.sub(r'^\s*(LEGEND:|MCQ:)\s*$', '', t); t = re.sub(r'\s+([,;:?.!])(?=\s|$)', r'\1', t)
    t = re.sub(r'\s*(--- CHEMIST|I QUICK FACT|QUICK FACT|CE TEST).*$', '', t)
    t = re.sub(r'\s*(YouTube|Facebook|Instagram)\b.{0,60}Mdcat Guide.*$', '', t, flags=re.I); t = edge(t)
    t = re.sub(r'\^\(?([-−–+]?\d{1,3}[-−+]?)\)?(?!\d)', lambda m: m.group(1).translate(SUPT), t)
    t = re.sub(r'\s+', ' ', t).strip()
    return t
# letters lost at the page edge of the Islamabad 2022/2023/2025 copies, completed by us: text before the gap -> text put there
EDGE = [('pseudopo', 'dia'), ('temperature at which', ':'), ('substrate fro', 'm'), ('and hypo', 'dermic'), ('structures exc', 'ept:'), ('third part', 'y'), ('of active an', 'd'), ('circular motion of', 'a'),
        ('motor if it r', 'otates at'), ('system remai', 'ns'), ('kmh⁻¹ an', 'd'), ('increase in K.E', 'is:'), ('into direc', 't'), ('wave rectifie', 'r'), ('called rectificatio', 'n'), ('22920 yea', 'rs?'),
        ('choose the', 'correct'), ('spread of Islam', 'in the'), ('smalles', 't'), ('Then decid', 'e'), ('are wort', 'h'), ('things ar', 'e'), ('given only th', 'e'), ('cube due t', 'o:'), ('reaction in whic', 'h'),
        ('down the grou', 'p?'), ('well as peroxid', 'e?'), ('types namely', ':'), ('from one atom', 'to another'), ('exactly:', ''), ('in the presence', 'of ether'), ('alcohol, wa', 'ter and'), ('of heavy rai', 'ns.'),
        ('photons are arra', 'nged'), ('with vel', 'ocity 2'), ('called its', ':'), ('reaction when th', 'e'), ('presence of concen', 'trated'), ('centromere at the ce', 'ntre is'), ('lattice is built', 'up'), ('at same poin', 't in')]
SUPT = str.maketrans('0123456789+-−–', '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁻')
def edge(t):
    for a, b in EDGE:
        j = '' if b and (b[0] in ':?.' or (a[-1].isalpha() and not a.split()[-1] in ('which', 'of', 'choose', 'Islam', 'the', 'atom', 'presence', 'its', 'built', 'K.E', 'system'))) else ' '
        t = t.replace(a + '[not legible in scan]', a + j + b).replace(a + ' [not legible in scan]', a + j + b)
    return t
WC = collections.Counter()
SHORT = set('a of is in to at on by as an or be no if the and for are not has its all may can but ion one two dna rna low'.split())
KNOWN = {'aldehyde', 'thalassemia', 'objections', 'domeshaped', 'artioventricularvalves', 'artioventricular', 'spindle'}
REPAIR = [('thecontext', 'the context'), ('reactionofanelementary', 'reaction of an elementary'), ('ringedstructures', 'ringed structures'), ('moredomeshaped', 'more dome shaped'), ('claimsthat', 'claims that'), ('Warmingup', 'Warming up'), ('Artioventricularvalves', 'Atrioventricular valves'), ('digestscarbohydrates', 'digests carbohydrates'), ('&intercostal', '& intercostal'), ('tree.This', 'tree. This'), ('MetaphaseI', 'Metaphase I'), ('stretchingofnecks', 'stretching of necks'), ('preventsthem', 'prevents them'), ('Infectingand', 'Infecting and'), ("'sequation", "'s equation"), (')of ', ') of '), ('Blockingaerobic', 'Blocking aerobic'), ('longneckgiraffes', 'long neck giraffes'), ('Itonlyoccurs', 'It only occurs'), ('Itmakesthem', 'It makes them'), ('Zymogencells', 'Zymogen cells'), ('Oxynticcells', 'Oxyntic cells'), ('Xchromosome', 'X chromosome'), ('EitherXorYchromosomes', 'Either X or Y chromosomes'), ('Secondaryconstriction', 'Secondary constriction'), ('Proteinfolding', 'Protein folding'), ('redwave', 'red wave'), ('aninsulator', 'an insulator'), ('Currentisstead', 'Current is stead'), ('Isuggestedthat', 'I suggested that'), ('Isuggestthatyou', 'I suggest that you'), ('Ifanumberisdivisible', 'If a number is divisible'), ('Thegroundiswet', 'The ground is wet'), ('TheEiffelTower', 'The Eiffel Tower'), ('Frequentconduction', 'Frequent conduction'), ('toadmit', 'to admit'), ('rightsofothers', 'rights of others'), ('BothLHandFSH', 'Both LH and FSH'), ('theair', 'the air'), ('Inthenasopharynx', 'In the nasopharynx'), ('Enzymesthatcut', 'Enzymes that cut'), ('AcetylCo', 'Acetyl Co'), ('pibondsinacetylene', 'pi bonds in acetylene'), ('Butadieneismorestable', 'Butadiene is more stable'), ('presenceofmercuricsulphateandsulfuricacid', 'presence of mercuric sulphate and sulfuric acid'), ('catalyzedaddition', 'catalyzed addition'), ('Hotadhesives', 'Hot adhesives'), ('Idealgas', 'Ideal gas'), ('gasequation', 'gas equation'), ('InSHM', 'In SHM'), ('adisk', 'a disk'), ('derivingBernoulli', 'deriving Bernoulli'), ('setupinalong', 'set up in a long'), ('thegas', 'the gas'), ('Apassenger', 'A passenger'), ('secondlaw', 'second law'), ('Lawofgravitation', 'Law of gravitation'), ('twoscalars', 'two scalars'), ('typeofbiasing', 'type of biasing'), ('hydrogengas', 'hydrogen gas'), ('gasatoms', 'gas atoms'), ('sealedsample', 'sealed sample'), ('Hewalked', 'He walked'), ('helive', 'he live'), ('silencetasted', 'silence tasted'), ('youwork', 'you work'), ('deducedfrom', 'deduced from'), ('youdon', 'you don'), ('Hiretemporarystaff', 'Hire temporary staff'), ('socialbehavior', 'social behavior'), ('isolationamong', 'isolation among'), ('Itiscarriedonly', 'It is carried only'), ('Suitablecourse', 'Suitable course')]
def spaces(t):
    """'Whichofthefollowing' -> 'Which of the following' (two 2026 copies lost many spaces)."""
    for a, b in REPAIR: t = re.sub(r'(?<![A-Za-z])' + re.escape(a) if a[0].isalpha() else re.escape(a), b, t)
    def split(w):
        lw = w.lower()
        if lw in KNOWN: return w
        if WC[lw] > 2 or len(w) < 5: return w
        n = len(w); best = [(0, [])] + [None] * n
        for i in range(1, n + 1):
            for j in range(max(0, i - 18), i):
                x = lw[j:i]
                if len(x) < 4 and x not in SHORT: continue
                if best[j] is None or WC[x] < (8 if len(x) > 3 else 60 if len(x) > 1 else 10**9) and x != 'a': continue
                if len(x) == 1 and x != 'a': continue
                c = best[j][0] + 9 + (6 if len(x) < 3 else 0) - math.log(WC[x] + 1)
                if best[i] is None or c < best[i][0]: best[i] = (c, best[j][1] + [w[j:i]])
        r = best[n]
        return ' '.join(r[1]) if r and len(r[1]) < 7 else w
    t = re.sub(r'[A-Za-z]{5,}', lambda m: split(m.group(0)), t)
    return re.sub(r'(?<=[a-z]),(?=[A-Za-z])', ', ', t)
def kt(q, o):
    k = q['k'].strip().upper()
    return o[ord(k) - 65] if re.match('^[A-E]$', k) and ord(k) - 65 < len(o) else None
def mostly_text(o): return sum(len(x) for x in o) / max(1, len(o))
def main():
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline, make_union
    fixf = os.path.join(DATA, 'mdcat', 'key_fixes.json'); FIX = json.load(open(fixf)) if os.path.exists(fixf) else {}
    A = lines('2012-2020 NUMS'); out = []; W = []
    for n in P:
        if '2026 SZABMU' in n or '2026 Balochistan' in n or 'Key' in n: continue
        for _, l in lines(n): WC.update(re.findall(r'[a-z]+', l.lower()))
    for u in json.load(open(os.path.join(DATA, 'mdcat.json'))):
        for x in u['units']: WC.update(re.findall(r'[a-z]+', re.sub('<[^>]+>', ' ', x['notes']).lower()))
    for p in L_:
        s = p['src']
        if s == '*nums26': secs = nums26()
        elif s.startswith('*nums'):
            y = p['year']
            secs = nums([x for x in A if NST[y] + 2 <= x[0] < NST[y - 1] + 2] if y <= 2020 else lines(f'{y} NUMS'))
        else: secs = parse(s)
        S = []; drop = 0
        if p['slug'] == 'punjab-2025':   # the copy puts the nine Logical Reasoning questions (172-180) under English
            en = next(x for x in secs if x['name'] == 'English'); i = next(i for i, q in enumerate(en['qs']) if q['n'] == 172)
            secs.append({'name': 'Logical Reasoning', 'qs': en['qs'][i:]}); en['qs'] = en['qs'][:i]
        if p['slug'] in ('islamabad-2026', 'balochistan-2026'):
            for sec in secs:
                for q in sec['qs']: q['q'] = spaces(q['q']); q['o'] = [spaces(x) for x in q['o']]
        for sec in secs:
            nm = SUBJ.get(sec['name'].lower(), sec['name'] if sec['name'] == 'Mixed' else None)
            if nm is None: W.append(f"{p['slug']}: section {sec['name']}"); nm = 'English'
            Q = []
            for q in sec['qs']:
                t = tidy(q['q']); o = [tidy(x) for x in q['o']]
                if GAP.search(t) or any(GAP.search(x) for x in o) or BANNED.search(t + ' '.join(o)) or len(o) < 3 or not all(o) or (len(set(o)) < len(o) and (len(set(o)) < 3 or o.count(kt(q, o)) != 1)): drop += 1; continue
                if not t or t.lower() in ('mcq:', ':'):
                    if mostly_text(o) < 18: drop += 1; continue
                    t = 'Choose the correct sentence.'
                if re.match(r'(is|are) (named|called)', t): drop += 1; continue   # the structure it asks about is lost
                k = q['k'].strip().upper(); k = ord(k) - 65 if re.match('^[A-E]$', k) and ord(k) - 65 < len(o) else -1
                r = {'n': q['n'], 'q': t, 'o': o, 'a': k}
                f = FIX.get(p['slug'], {}).get(str(q['n']))
                if f: r['p'] = k; r['a'] = ord(f[0]) - 65 if f[0] != '-' else -1; r['why'] = f[1]
                Q.append(r)
            if S and S[-1]['name'] == nm: S[-1]['qs'] += Q
            elif Q: S.append({'name': nm, 'qs': Q})
        out.append({k: p[k] for k in ('slug', 'title', 'group', 'year', 'key', 'by', 'note')} | {'secs': S, 'drop': drop})
        n = sum(len(x['qs']) for x in S); print(f"{p['slug']:22} {p['key']:8} {n:4} q, {sum(q['a'] < 0 for x in S for q in x['qs']):3} no key, {drop:3} left out", {x['name'][:4]: len(x['qs']) for x in S})
    for f in FIX:
        if f not in {p['slug'] for p in out}: W.append('fix for unknown paper ' + f)
    # ---- classifiers: subject (for KP papers in mixed order) and syllabus unit ----
    def model(X, Y): return make_pipeline(make_union(TfidfVectorizer(sublinear_tf=True, stop_words='english'), TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), sublinear_tf=True, min_df=2)), LogisticRegression(C=20, max_iter=3000, class_weight='balanced')).fit(X, Y)
    txt = lambda q: q['q'] + ' ' + ' '.join(q['o']) + (' ' + q['o'][q['a']] if q['a'] >= 0 else '')
    N = json.load(open(os.path.join(DATA, 'mdcat.json')))
    X = [txt(q) for p in out if not p['slug'].startswith('nums-201') for s in p['secs'] if s['name'] != 'Mixed' for q in s['qs']]; Y = [s['name'] for p in out if not p['slug'].startswith('nums-201') for s in p['secs'] if s['name'] != 'Mixed' for q in s['qs']]
    ms = model(X, Y)
    ORDER = ['Biology', 'Chemistry', 'Physics', 'English', 'Logical Reasoning']
    for p in out:
        if any(s['name'] == 'Mixed' for s in p['secs']) or p['slug'].startswith('nums-201'):
            Q = [q for s in p['secs'] for q in s['qs']]; pr = ms.predict([txt(q) for q in Q])
            for q, c in zip(Q, pr): q['s'] = c
            p['mixed'] = 1; p['secs'] = [{'name': 'Mixed', 'qs': Q}]
    st = lambda h: html.unescape(re.sub('<[^>]+>', ' ', h)); U = {}
    for s in N[:3]:
        X = []; Y = []
        for u in s['units']:
            for para in re.findall(r'<(?:p|li|tr|h3|figcaption)>(.*?)</(?:p|li|tr|h3|figcaption)>', u['notes'].split('<h2>References')[0], re.S):
                para = st(para).strip()
                if len(para) > 8: X.append(para); Y.append(u['num'])
            X += [u['name']] * 5; Y += [u['num']] * 5
            for q in u['qs']: X += [txt(q)] * 2; Y += [u['num']] * 2
        U[s['name']] = model(X, Y)
    for name, m in U.items():
        Q = [q for p in out for s in p['secs'] for q in s['qs'] if q.get('s', s['name']) == name]
        pb = m.predict_proba([txt(q) for q in Q])
        for q, r in zip(Q, pb):
            i = r.argmax()
            if r[i] > .45: q['u'] = int(m.classes_[i])
        print(name, len(Q), 'sorted by unit:', sum('u' in q for q in Q))
    json.dump(out, open(os.path.join(DATA, 'mdcat_papers.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    for w in W: print('WARN', w)
    print(len(out), 'papers')
if __name__ == '__main__': main()
