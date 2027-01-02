"""Check status of every question, for the team's quality desk (quality-desk.html; owner's "Fresh Directions", 2 Jan 2027).

One letter per question, the strongest that applies:
  F  flagged        listed in source/data/flagged.json (a doubt that is still open; student reports are added live on the desk)
  C  corrected      the question, its options, key or explanation were changed by hand after a check
  L  law text       the words of the section in our law packages carry the answer, and every figure of the answer stands there
  N  recalculated   every step of the worked sum was computed again on this build and is right (sums.py)
  B  blind check    answered without seeing the key (source/data/blind_checked.json) and the answer was the same
  S  source named   the question carries a reference to its source
  K  key read       the answer keys of the subject were read through once on a recorded date (REVIEWED in build.py)
  P  pending        none of these yet
All of this is checking by machine or by AI. It is NOT independent validation: only the teachers' answers on the desk
(Firestore qareview/{question ID}) count as that.
"""
import collections, json, os, re
import statute as T, sums, fresh_fixes as F
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
_j = lambda f: json.load(open(os.path.join(DATA, f), encoding='utf-8'))
NAMES = {'F': 'Flagged', 'C': 'Corrected', 'L': 'Checked with the law text', 'N': 'Sum recalculated', 'B': 'Blind check agreed', 'S': 'Source named', 'K': 'Key read once', 'P': 'Pending'}

def statuses(data, J, reviewed):
    S = T.index(J); fl = {tuple(x[:2]) for x in _j('flagged.json')}; bl = {tuple(x) for x in _j('blind_checked.json')}; hf = set()
    for x in _j('late_hand_fixes.json')['fixes']: hf.add((x.get('nq') or x['q'], x.get('ans') or x['a']))
    for x in _j('fresh_edits.json'): hf.add((x.get('nq') or x['q'], x.get('ans') or x['a']))
    out, tot = [], collections.Counter()
    for s in data:
        ts = []
        for t in s['topics']:
            c = ''
            for q in t['qs']:
                b = F.bare(q['q']); k = (b, str(q['o'][q['a']]))
                if k in fl: x = 'F'
                elif q.get('_st') == 'corrected' or k in hf: x = 'C'
                else:
                    x = ''
                    if s['name'] == 'Judicial Exams':
                        q2 = dict(q, q=b); r = T.find(S, t['name'], q2)
                        if r and ' v. ' not in b:
                            sh, fig = T.support(q2, r[2])
                            if sh >= .6 and not fig: x = 'L'
                    x = x or ('N' if sums.check(q) is True else 'B' if k in bl else 'S' if q.get('ref') else 'K' if s['name'] in reviewed else 'P')
                c += x; tot[x] += 1
            ts.append([t['name'], t['slug'], c])
        out.append([s['name'], s['slug'], ts])
    return out, tot
