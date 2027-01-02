"""The words of the law under law questions, and a check of every key against them (owner's "Fresh Directions", 2 Jan 2027).

The judicial law packages (source/data/judicial.json) print the sections of each Act word for word. This module
  index()          reads them: topic -> Act -> section number -> {'h': heading, 'p': [paragraphs]}
  find(t, q, ...)  finds the section a question cites (in its explanation, stem or answer)
  explain(...)     writes an explanation that quotes the words of the section that settle the question
  support(...)     measures how much of the right answer stands in that section, and lists figures of the answer (days, years,
                   rupees) that do NOT stand in it: those keys must be looked at by a person (qa_status.py)
Nothing is invented here: if the section is not in the packages, the question is left as it is and counted as pending.
"""
import collections, html, re

_txt = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<sup.*?</sup>|<[^>]+>', ' ', s, flags=re.S))).strip()
HEAD = re.compile(r'<(p|h[2-5])[^>]*>((?:(?!</?(?:p|h[2-5]|blockquote)\b).)*?)</\1>\s*<blockquote>(.*?)</blockquote>', re.S)
_REF = re.compile(r'^(?P<act>.*?)[,.]?\s*\b(?:(?P<o>O)(?:rder)?\.?\s*(?P<on>[IVXL]+(?:-?[A-Z])?)[,.]?\s*r(?:ule)?\.?\s*(?P<or>\d+(?:-?[A-Z]{1,2})?)|(?:ss?|[Ss]ections?|Arts?|Articles?)\.?\s*(?P<n>\d+(?:-?[A-Z]{1,5})?))\b[.,:)]?\s*(?P<t>.*)$')

_ACT = re.compile(r'\bAct\b|\bOrd|MFLO|DMMA|SRPO|CRRA|IRRO|PTPA|PSMA|Constitution|\bFCA\b|\bPPC\b|\bCPC\b|\bCrPC\b|\bQSO\b')

def clean(s):
    """Editor's marks of the official print (substitution brackets, asterisks, footnote numbers) out of a quotation."""
    s = re.sub(r'(?:\b\d{1,2}\s*)?\[?\*(?:\s*\*)+\]?', ' ', s); s = re.sub(r'(?<=[a-z])- (?=[a-z]+\b)', '-', s)
    s = re.sub(r'(?<![\w.])\d{1,2}\s*(?=\[)', '', s).replace('[', '').replace(']', '')
    s = re.sub(r'\.\s*_+', '.', s); s = re.sub(r'_{2,}|—\s*—', '—', s)
    return re.sub(r'\s+([,;:.)])', r'\1', re.sub(r'\s+', ' ', s)).strip(' —')

def index(J):
    S = collections.defaultdict(lambda: collections.defaultdict(dict))
    for b in J['books']:
        if b.get('kind') != 'law': continue
        for c in b['chapters']:
            for m in HEAD.finditer(c['html']):
                h = _txt(m[2]); ps = [_txt(p) for p in re.findall(r'<(?:p|li)[^>]*>(.*?)</(?:p|li)>', m[3], re.S)]
                if re.search(r'paraphras|in substance', h, re.I): continue
                r = _REF.match(h[:220])
                if r and len(r['act']) < 60 and (not r['act'].strip(' ,.') or (_ACT.search(r['act']) and not re.match(r'[\d(]|.*[:(]$', r['act'].strip()))):
                    k = (f'O{r["on"]}r{r["or"]}' if r['o'] else r['n']).replace('-', '')
                    _add(S[b['short']][r['act'].strip(' ,.')], k, r['t'].strip(' .,:'), ps)
                elif 'verbatim' in h.lower():                       # Police Order, Punjab Rented Premises: "12. Title.— text"
                    k = None
                    for p in ps:
                        r = re.match(r'(\d{1,3}[A-Z]?)\.\s+([A-Z][^.—]{3,120})[.—]+\s*(.*)$', p)
                        if r: k = r[1]; _add(S[b['short']][''], k, r[2], [r[3]] if r[3] else [])
                        elif k: _add(S[b['short']][''], k, '', [p])
    return S

def _add(d, k, title, ps):
    e = d.setdefault(k, {'h': title, 'p': []})
    for p in ps:
        if p and p not in e['p']: e['p'].append(p)

CITE = re.compile(r'\b(?:(?P<o>O)(?:rder)?\.?\s*(?P<on>[IVXL]+(?:-[A-Z])?)\b[,.]?\s*(?:r|rule)\.?\s*(?P<or>\d+(?:-[A-Z]{1,2})?)|(?:ss?|[Ss]ections?|Arts?|Articles?)\.?\s*(?P<n>\d{1,3}(?:-?[A-Z]{1,4})?)(?![\w]))')
SOFT = ('Pre-emption (Punjab',)          # packages whose sections are a close paraphrase, not the official words: never in quotation marks
_KIND = {'Qanun-e-Shahadat Order, 1984': 'Article', 'Constitution of Pakistan, 1973 (Fundamental Rights and the Judiciary)': 'Article', 'Police Order, 2002': 'Article'}

_NUMW = {w: str(i) for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
_NUMW.update({'thirty': '30', 'forty': '40', 'fifty': '50', 'sixty': '60', 'seventy': '70', 'eighty': '80', 'ninety': '90', 'half': '1/2', 'hundred': '100', 'fourteenth': '14'})
def nums(s):
    s = re.sub(r'(?<=\d),(?=\d)', '', s.lower().replace('[', '').replace(']', ''))
    s = re.sub(r'(?<!one )(?<!two )(?<!three )(?<!four )(?<!five )(?<!six )(?<!seven )(?<!eight )(?<!nine )(?<!ten )\bhundred (?=thousand)', 'one hundred ', s)
    s = re.sub(r'\b(one|two|three) hundred and (ten|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)\b', lambda m: str(int(_NUMW[m[1]]) * 100 + int(_NUMW[m[2]])), s); s = re.sub(r'\b(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)[- ](one|two|three|four|five|six|seven|eight|nine)\b', lambda m: str(int(_NUMW[m[1]]) + int(_NUMW[m[2]])), s)
    for a, b in (('crore', 10000000), ('million', 1000000), ('lakh', 100000), ('lac', 100000), ('thousand', 1000)):
        s = re.sub(r'\b(one|two|three|four|five|six|seven|eight|nine|ten|fifteen|twenty|twenty-five|thirty|fifty|\d+(?:\.\d+)?)(?: hundred)? ' + a + r's?\b',
                   lambda m, b=b: str(int(float(_NUMW.get(m[1], m[1]) if m[1] in _NUMW or re.match(r'[\d.]+$', m[1]) else 25) * b * (100 if 'hundred' in m[0] else 1))), s)
    s = re.sub(r'\b(one|two|three|four|five|six|seven|eight|nine) hundred\b', lambda m: str(int(_NUMW[m[1]]) * 100), s)
    return {_NUMW.get(w, w) for w in re.findall(r'\d+(?:\.\d+)?|[a-z]+', s) if w in _NUMW or w[0].isdigit()}

_STOP = set('a an the of in on at to for and or is are was were be been being by with from as that which what who whom whose this these those it its into how when where does do did has have had not no any such shall may must can under section s art article act order rule court he his him she her they their them if but only than then there up also other one'.split())
def words(s):
    out = set()
    for w in re.findall(r"[a-z]{3,}", s.lower()):
        if w in _STOP: continue
        for suf in ('ations', 'ation', 'ings', 'ing', 'ies', 'ied', 'ers', 'ed', 'es', 's', 'er', 'ly', 'e', 'y'):
            if w.endswith(suf) and len(w) - len(suf) >= 4: w = w[:-len(suf)]; break
        out.add(w)
    return out

def _acts(S, topic): return S.get(topic) or {}

def find(S, topic, q):
    """(act, section key, entry) of the section the question cites, the best match when several are cited; or None."""
    acts = _acts(S, topic); best = None
    if not acts: return None
    ans = str(q['o'][q['a']]); need = words(q['q']) | words(ans); full = f'{q["q"]} {ans} {q.get("ex", "")}'.lower()
    for w, src in ((3, q.get('ex', '')), (2, q['q']), (1, ans)):
        for m in CITE.finditer(src):
            k = (f'O{m["on"]}r{m["or"]}' if m['o'] else m['n']).replace('-', '')
            for act, secs in acts.items():
                e = secs.get(k)
                if not e or not e['p']: continue
                body = words(e['h'] + ' ' + ' '.join(e['p']))
                sc = len(need & body) / max(1, len(need)) + w * .05 + (.35 if act and act.lower().rstrip('0123456789 ')[:12] in full else 0)
                if best is None or sc > best[0]: best = (sc, act, k, e)
    return best and best[1:]

def support(q, e):
    """(share of the answer's words that stand in the section, figures of the answer that do not)"""
    ans = str(q['o'][q['a']]); body = e['h'] + ' ' + ' '.join(e['p']); aw = words(ans)
    have = words(body) | words(q['q'])
    fig = nums(re.sub(CITE, ' ', ans)) - nums(body) - nums(q['q'])
    return (len(aw & have) / len(aw) if aw else 1.0), fig

def _split(p):
    return [x for x in re.split(r'(?<=[;:])\s+|(?<=[a-z)”"]\.)\s+(?=[A-Z(“])', p) if x]

def excerpt(q, e, limit=58, ok=None):
    """The words of the section that say most about this question, whole clauses, at most `limit` words."""
    ans = str(q['o'][q['a']]); aw, qw = words(ans), words(q['q']); an = nums(ans)
    best, text = -1, ''
    for p in e['p']:
        if re.match(r'(Illustrations?|Explanation)\b.{0,4}$', p): continue
        seg = _split(clean(p))
        for i in range(len(seg)):
            s = ''
            for j in range(i, len(seg)):
                s = (s + ' ' + seg[j]).strip(); n = len(s.split())
                if n > limit: 
                    if j > i: break
                    w = s.split(); s, cut = ' '.join(w[:limit]), True
                    c = max(s.rfind(','), s.rfind(';'))
                    if c > len(s) * .6: s = s[:c]
                    s += ' …'
                x = words(s); sc = 2.2 * len(aw & x) + len(qw & x) + 2.5 * len(an & nums(re.sub(r'\(\w{1,4}\)', ' ', s))) - .035 * len(s.split()) - (1.5 if s.startswith(('Provided', 'A ', '(')) and j == i and len(s.split()) < 8 else 0)
                if sc > best and (ok is None or ok(re.sub(r'^(?:(?:s|Art)\.\s*)?\d+[A-Z]*\.\s+(?=[A-Z(])', '', s).strip(' ;:,—'))): best, text = sc, s
                if n > limit: break
    text = re.sub(r'^(?:(?:s|Art)\.\s*)?\d+[A-Z]*\.\s+(?=[A-Z(])', '', text)
    return text.strip(' ;:,—'), best

def name(topic, act):
    """How the Act is called in an explanation."""
    full = {'MFLO': 'Muslim Family Laws Ordinance, 1961', 'DMMA': 'Dissolution of Muslim Marriages Act, 1939', 'SRPO': 'Sindh Rented Premises Ordinance, 1979', 'CRRA': 'Cantonments Rent Restriction Act, 1963',
            'IRRO': 'Islamabad Rent Restriction Ordinance, 2001', 'PTPA': 'Prevention of Trafficking in Persons Act, 2018', 'PSMA': 'Prevention of Smuggling of Migrants Act, 2018', 'Constitution': 'Constitution of Pakistan', 'Encroachment Act 2010': 'Sindh Public Property (Removal of Encroachment) Act, 2010',
            'KP Pre-emption Act 1987': 'Khyber Pakhtunkhwa Pre-emption Act, 1987', 'Urban Rent Restriction Ordinance 1959 (KP)': 'Urban Rent Restriction Ordinance, 1959', 'Shariat Act 1962': 'Muslim Personal Law (Shariat) Application Act, 1962',
            'KP Rented Buildings (Security) Act 2014': 'Khyber Pakhtunkhwa Rented Buildings (Security) Act, 2014', 'Zina Ord': 'Offence of Zina (Enforcement of Hudood) Ordinance, 1979', 'Qazf Ord': 'Offence of Qazf (Enforcement of Hadd) Ordinance, 1979',
            'Property Ord': 'Offences Against Property (Enforcement of Hudood) Ordinance, 1979', 'Prohibition Order': 'Prohibition (Enforcement of Hadd) Order, 1979'}
    full.update({'Defamation Ordinance': 'Defamation Ordinance, 2002', 'Partition Act': 'Partition Act, 1893', 'Court Fees Act': 'Court Fees Act, 1870', 'Court Fees Act, Sch. II': 'Court Fees Act, 1870 (Schedule II)', 'Suits Valuation Act': 'Suits Valuation Act, 1887',
                 'Wakf Validating Act': 'Mussalman Wakf Validating Act, 1913', 'PPC': 'Pakistan Penal Code, 1860', 'CrPC': 'Code of Criminal Procedure, 1898', 'CPC': 'Code of Civil Procedure, 1908', 'Constitution of Pakistan 1973': 'Constitution of Pakistan',
                 'Domestic Violence Act 2013 (Sindh)': 'Sindh Domestic Violence Act, 2013'})
    if topic.startswith(SOFT): return 'Punjab Pre-emption Act, 1991'
    if act and act not in full: act = re.sub(r'(?<=[a-z]) (?=(?:18|19|20)\d\d$)', ', ', act)
    return full.get(act) or act or re.sub(r'^The |\s*\(.*\)$', '', topic)

def cite(topic, act, k):
    m = re.match(r'O([IVXL]+[A-Z]?)r(\d+)([A-Z]*)$', k)
    if m: return f'Order {m[1]}, Rule {m[2]}' + (f'-{m[3]}' if m[3] else '')
    k = re.sub(r'(\d)([A-Z])', r'\1-\2', k)
    return ('Article ' if topic in _KIND or act == 'Constitution' else 'Section ') + k
