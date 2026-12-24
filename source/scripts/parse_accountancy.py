"""Accountancy and Auditing for CSS (FPSC optional Group I) from the owner's two Word files (24 Dec 2026):
inputs/accountancy/notes.docx and inputs/accountancy/mcqs.docx (sections I.. in FPSC syllabus order; [CSS year] tags for past questions).
Writes source/data/accountancy.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'accountancy')
OUT = os.path.join(HERE, '..', 'data', 'accountancy.json')
SUBJECT = 'Accountancy and Auditing for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['The Paper; the Conceptual Framework: Principles, Concepts, Conventions and Qualitative Characteristics; Users of Accounting Information', 'The Accounting Cycle I: Transactions, Double Entry, Journal, Ledger, Trial Balance, Errors and Suspense Accounts, Bank Reconciliation', 'The Accounting Cycle II: Adjusting Entries, the Work Sheet, Closing and Reversing Entries', 'Financial Statements under IAS 1, IAS 7 and the Companies Act 2017', 'Sole Proprietorships and Partnerships', 'Joint Stock Companies and Banking Companies: Share Capital, Reserves, Debentures and Earnings per Share', 'Non-Current Assets: IAS 16, Depreciation, Revaluation and Disposal; Intangibles, Investment Property, Government Grants and Provisions', 'Selected Standards and Group Accounts: IAS 10, IAS 37, IFRS 5, IFRS 9, IFRS 15, IAS 28, IFRS 3 and IFRS 10', 'Not-for-Profit and Public Sector Accounting', 'Financial Statement Analysis: Horizontal, Vertical and Ratio Analysis; Technical and Industry Analysis', 'Cost Accounting I: Nature and Scope, Cost Concepts and Classification, Materials and Inventory Control', 'Cost Accounting II: Labour and Factory Overheads', 'Job Order, Batch and Process Costing', 'Marginal Costing, Cost-Volume-Profit Analysis and Relevant Costs for Decisions', 'Budgeting, Standard Costing and Variance Analysis', 'Auditing I: Nature, Objectives and Principles; Assertions, Evidence, Materiality, Audit Risk and CAATs', 'Auditing II: Internal Control, Internal Audit, Planning, Vouching and Verification, Working Papers, Fraud, Going Concern and Corporate Governance', 'Auditing III: the Auditor under the Companies Act 2017, Ethics and Independence, Audit Reports and Opinions, Kinds of Audit and Public Sector Audit', 'Business Taxation I: the Tax Structure of Pakistan, Basic Concepts of the Income Tax Ordinance 2001, Residence, Salary and Property Income', 'Business Taxation II: Business Income, Capital Gains, Other Sources, Tax Credits, Withholding and Final Taxes; Sales Tax', 'Business Studies: Nature and Scope of Business, Forms of Business Organisation, Business Combinations, the Business Cycle and Information Technology', 'Finance: Financial Management, Financial Markets and Institutions of Pakistan, Time Value of Money, Cost of Capital and Capital Budgeting']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked 24 Dec 2026: see the comment below each fix.
# Every key checked 24 Dec 2026 and every numerical recomputed (errors, provisions, profit, EPS, depreciation, goodwill, unrealised profit,
# ratios, high-low, EOQ, FIFO, overheads, Halsey, process costing, CVP, variances, tax slab 2024, TVM): all right except the defective
# 2025 break-even item, whose printed options had no exact answer.
QFIX = {
    'Fixed costs are $200,000, variable cost $20 a unit and price $50. Break-even units are:': {
        'o': ['6,667', '7,000', '6,000', '10,000'], 'a': 0, 'other': '',
        'why': 'Break-even units = fixed costs ÷ contribution per unit = 200,000 ÷ (50 − 20) = 6,667 units (6,666.7 rounded up). The printed 2025 paper gave 8,000, 7,000, 6,000 and 10,000, none of them exact; the exact figure is given here so that the question has one right answer.'},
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
