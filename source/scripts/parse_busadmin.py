"""Business Administration for CSS (FPSC optional Group III, one paper, 100 marks) from the owner's two Word files (24 Dec 2026):
inputs/busadmin/notes.docx and inputs/busadmin/mcqs.docx (sections I.. in FPSC syllabus order; [CSS year] tags for past questions).
Writes source/data/busadmin.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'busadmin')
OUT = os.path.join(HERE, '..', 'data', 'busadmin.json')
SUBJECT = 'Business Administration for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['The Paper; Organisation and Management; Functions, Roles and Skills; the Evolution of Management Thought; the Environment; Ethics and Social Responsibility', 'Planning, Goal Setting, Decision Making and Strategic Management', 'Organisational Structure and Design; Adaptive Organisations; Change and Innovation', 'Leadership and Motivation', 'Human Resource Management I: Strategic Role, Job Analysis, Workforce Planning, Recruitment, Selection, Training and High-Performance Work Systems', 'Human Resource Management II: Appraisal, Compensation and Benefits, Ethics and Fair Treatment, Labour Relations', 'Financial Management I: Goals, Agency, Financial Markets, Financial Statements and Their Analysis', 'Financial Management II: the Time Value of Money', 'Financial Management III: Risk and Return, CAPM, Valuation, Cost of Capital, WACC and Capital Structure', 'Financial Management IV: Cash Flows, Capital Budgeting, Capital Rationing and Working Capital Management', 'Operations Management I: Operations and Productivity, Operations Strategy, Process Strategy, Quality and Forecasting', 'Operations Management II: Capacity, Location, Layout, Inventory, Lean Operations and Project Management', 'Supply Chain Management', 'Marketing I: Concept, Strategy and Plans, Environment, Information, Consumer Behaviour, Segmentation, Targeting and Positioning', 'Marketing II: Products, Services, Branding, the Product Life Cycle and Pricing', 'Marketing III: Distribution Channels, Integrated Marketing Communications, Green Marketing and International Business']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked 24 Dec 2026: see the comment below each fix.
# Every key checked 24 Dec 2026 and every numerical recomputed (TVM, bonds, Gordon, WACC, CAPM, EOQ, PERT, break-even): all right. The
# number of DISCOs changed when HAZECO was split from PESCO, so the stem names examples instead of a count.
QFIX = {
    'The ten state-owned electricity distribution companies of Pakistan are known as:': {'q': 'The state-owned electricity distribution companies of Pakistan, such as LESCO and IESCO, are known as:'},
}
NOTE_FIX = {}
PREP_FIX = [
]
EX_ADD = {}
DROP = set()
P.QFIX = QFIX
P.NOTE_FIX = NOTE_FIX
# Notes as written end each section with "Not checked against a source:" (the author's list of points given in paraphrase or summary);
# on the site it reads as advice to the student. A named answer site in the notes is replaced by plain words (owner's rule).
def _prep(h):
    h = h.replace('<p><strong>Not checked against a source:</strong></p>', '<p><strong>Check these points in the bare text or the report before you quote them:</strong></p>')
    for a, b in PREP_FIX:
        n = len(re.findall(a, h))
        if not n: print('WARNING: PREP_FIX matched nothing:', a[:60])
        h = re.sub(a, b, h)
    if 'cssprep' in h: print('WARNING: a named answer site is left in the notes')
    return h
P.PREP_HTML = _prep

# questions about the CSS paper itself: never borrowed by other exams
LOCAL = re.compile(r'\b(CSS|FPSC|syllabus|the paper|examiner)\b', re.I)

def main():
    qs = P.mcqs()
    guide, nt = P.notes()
    alln = ''.join(nt.values())
    for k, v in NOTE_FIX.items():
        if v not in alln: print('WARNING: NOTE_FIX not applied:', k[:70])
    for k in list(QFIX) + list(DROP) + list(EX_ADD):
        if not any(q['q'] == k for v in qs.values() for q in v): print('WARNING: QFIX matches nothing:', k[:70])
    topics = []
    for i, name in enumerate(TOPICS):
        items = []
        for q in qs.get(i, []):
            if q['q'] in DROP: continue
            q.update(QFIX.get(q['q'], {}))
            ex, seen = [], set()
            for sent in re.split(r'(?<=[.!?])\s+', q['why'] + ' ' + q['other']):
                k = sent.strip().lower()
                if k and k not in seen: seen.add(k); ex.append(sent.strip())
            it = {'q': q['q'], 'o': q['o'], 'a': q['a'], 'ex': ' '.join(ex) + EX_ADD.get(q['q'], '')}
            if q['src']: it['src'] = P.src_label(q['src'])
            if LOCAL.search(q['q']): it['local'] = True
            items.append(it)
        topics.append({'num': ROMAN[i], 'name': name, 'notes': nt.get(i, ''), 'qs': items})
    json.dump({'subject': SUBJECT, 'guide': guide, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(SUBJECT + ':', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
