"""Statistics for CSS (FPSC optional Group II) from the owner's two Word files (24 Dec 2026):
inputs/statistics/notes.docx and inputs/statistics/mcqs.docx (sections I.. in FPSC syllabus order; [CSS year] tags for past questions).
Writes source/data/statistics.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'statistics')
OUT = os.path.join(HERE, '..', 'data', 'statistics.json')
SUBJECT = 'Statistics for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['The Paper; Nature and Scope of Statistics; Data, Classification and Presentation', 'Measures of Central Tendency and Location', 'Dispersion, Moments, Skewness and Kurtosis', 'Probability: Concepts, Laws, Conditional Probability, Independence and Bayes Theorem', 'Random Variables, Mathematical Expectation and Generating Functions', 'Probability Distributions: Binomial, Poisson, Hypergeometric, Normal and Others', 'Regression and Correlation: Simple, Multiple and Partial', 'Non-Parametric Methods', 'Sampling and Sampling Distributions', 'Statistical Estimation', 'Tests of Hypotheses: Means, Proportions, Chi-Square and F', 'Analysis of Variance and Design of Experiments: CRD, RCBD and Latin Square', 'Population Analysis and Vital Statistics', 'Official Statistics in Pakistan, National Income and Index Numbers']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked 24 Dec 2026: see the comment below each fix.
# Every key checked 24 Dec 2026 and every numerical recomputed (median, means, SD, moments, Bayes, urns, normal and lognormal areas,
# r, sign test, intervals, sample sizes, z and t, F, vital rates): all right. GDP size checked by search (NAC 13 May and
# 19 Oct 2026). Three past questions made exact; the 2026 repeat of the 2025 'Statistics deals with' question left out.
QFIX = {
    'Data from a five-point Likert scale are:': {
        'q': 'On the four scales of measurement, data from a five-point Likert scale are:',
        'o': ['Interval', 'Ordinal', 'Ratio', 'All of these'], 'a': 1, 'other': '',
        'why': 'Likert responses (strongly disagree to strongly agree) are ordered categories whose gaps are not known to be equal, so they are on the ordinal scale. Interval data need equal gaps and ratio data a true zero.'},
    'The sample mean is called a:': {
        'o': ['Parameter', 'Variable', 'Constant', 'Statistic'], 'a': 3, 'other': '',
        'why': 'Any quantity computed from a sample is a statistic; used to estimate μ it is an estimator, and its numerical value an estimate. A parameter describes the population.'},
    'The probability that the 5th success occurs on a given trial follows the:': {
        'o': ['Negative binomial distribution', 'Poisson distribution', 'Uniform distribution', 'Normal distribution'], 'a': 0, 'other': '',
        'why': 'The number of trials needed for the r-th success follows the negative binomial (Pascal) distribution: P(X = x) = (x − 1)C(r − 1) p^r q^(x − r). For example, P(5th head on the 8th toss) = 7C4 (0.5)^8 = 0.1367. (The 2026 paper offered the binomial in its place.)'},
    'The provisional size of the economy of Pakistan for FY 2025–26 (May 2026) was about:': {
        'why': 'The National Accounts Committee estimated it on 13 May 2026 at Rs 126.9 trillion, or US$452.1 billion, against US$408.2 billion a year earlier, with per capita income of US$1,901. Its update of 19 October 2026 revised the size to US$450.4 billion (per capita US$1,896).', 'other': ''},
}
DROP_PAIR = {('Statistics deals with:', 'Aggregate facts')}   # the 2026 copy of the 2025 question
NOTE_FIX = {}
PREP_FIX = [
    (r'from the FPSC and\s+cssprep copies', 'from the FPSC copies and other published copies'),
    (r'as given in the\s+cssprep copy', 'as given in a published copy'),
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
            if q['q'] in DROP or (q['q'], q['o'][q['a']]) in DROP_PAIR: continue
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
