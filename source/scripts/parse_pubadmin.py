"""Public Administration for CSS (FPSC optional Group III, one paper, 100 marks) from the owner's two Word files (17 Dec 2026):
inputs/pubadmin/notes.docx (the 12 FPSC syllabus sections, headings "I. Public Administration: Concepts, Approaches and Context" ...
"XII. Public Administration and Development") and inputs/pubadmin/mcqs.docx (484 MCQs, 40 from past CSS papers with [CSS year] tags).
Writes source/data/pubadmin.json: {subject, guide, topics: [{num, name, notes, qs}]}. Reuses the converters of parse_polsci.py.
Run: python3 -I source/scripts/parse_pubadmin.py"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'pubadmin')
OUT = os.path.join(HERE, '..', 'data', 'pubadmin.json')
SUBJECT = 'Public Administration for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['Public Administration: Concepts, Approaches and Context', 'Classical and Contemporary Theories and Concepts',
          'Public Policy Planning, Implementation and Evaluation', 'Budgeting and Financial Management', 'Managing Human Resources',
          'Administrative Law', 'Public Management Skills', 'The Civil Service of Pakistan', 'Organization of Provincial and Local Government',
          'Governance and Administrative Reforms', 'Public Administration Accountability and Control', 'Public Administration and Development']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked by search 17 Dec 2026: CSS 2025 result (12,792 appeared, 355 passed, 170 recommended: 84 men, 86 women), Punjab LG Act 2025
# (passed 13 Oct 2025; UC of nine general + four reserved members; district councils and Lahore Metropolitan Corporation abolished),
# Punjab LG polls phase 1 on 7 Feb 2027 (21 districts, 3,161 UCs; last polls 2015, councils' term ended 31 Dec 2021), Islamabad LG polls
# 20 Dec 2026 under the 2015 Act, KP LG terms ended 14 March and 19 June 2026 (amendment act July 2026), budget 2026-27 (outlay Rs18.771tr,
# FBR Rs15.264tr, deficit 3.6%, primary surplus 2%, PSDP Rs1tr, BISP Rs838bn), Batch-I DISCOs (FESCO, GEPCO, IESCO; EOIs May 2026),
# contributory pension (10% + 12%, appointed on or after 1 July 2024), CPI 2025, HDR 2026, PIA sale.
# Fixed: interest Rs8,054bn (budget documents; the speech said 8,045, as on the rest of the site), privatisation proceeds about Rs161bn
# (budget financing table), and the pension rules were notified in October 2025 (not August; the August 2024 order had set 20 percent).
QFIX = {
    'The contributory pension scheme for federal civil employees applies to those appointed on or after:':
        {'why': 'Current employees stay under the old pension system. The scheme was announced in August 2024; the final rules, notified in October 2025, set the government share at 12 percent (the 2024 order had said 20 percent).', 'other': ''},
    'The privatization proceeds target in the federal budget for 2026-27 is about:':
        {'o': ['Rs86 billion', 'Rs500 billion', 'Rs40 billion', 'Rs161 billion'], 'why': 'The budget’s financing table puts privatisation proceeds at about Rs161 billion, expected mainly from the sale of power distribution companies. Past targets were often missed.', 'other': ''},
    'The total outlay of the federal budget of Pakistan for 2026-27 is about:':
        {'why': 'The budget presented on 12 June 2026 has an outlay of Rs18.771 trillion. About Rs8,054 billion of it goes to interest.', 'other': ''},
    'The largest single item of current expenditure in the budget of Pakistan is:':
        {'why': 'Markup of Rs8,054 billion is over 40 percent of the 2026-27 outlay. Defence is about Rs3 trillion.', 'other': ''},
}
NOTE_FIX = {'Rs8,045 billion': 'Rs8,054 billion', 'Rs160.5 billion': 'Rs161 billion',
            '<strong>135th of 180</strong> countries in its Corruption Perceptions Index for 2024': '<strong>136th of 182</strong> countries in its Corruption Perceptions Index for 2025 (score 28; 135th of 180 in 2024)'}
P.QFIX = QFIX
P.NOTE_FIX = NOTE_FIX
# questions about the CSS paper itself: never borrowed by other exams
LOCAL = re.compile(r'\b(CSS|FPSC|syllabus|the paper|examiner)\b', re.I)

def main():
    qs = P.mcqs()
    guide, nt = P.notes()
    alln = ''.join(nt.values())
    for k, v in NOTE_FIX.items():
        if v not in alln: print('WARNING: NOTE_FIX not applied:', k[:70])
    for k in QFIX:
        if not any(q['q'] == k for v in qs.values() for q in v): print('WARNING: QFIX matches nothing:', k[:70])
    topics = []
    for i, name in enumerate(TOPICS):
        items = []
        for q in qs.get(i, []):
            q.update(QFIX.get(q['q'], {}))
            ex, seen = [], set()
            for sent in re.split(r'(?<=[.!?])\s+', q['why'] + ' ' + q['other']):
                k = sent.strip().lower()
                if k and k not in seen: seen.add(k); ex.append(sent.strip())
            it = {'q': q['q'], 'o': q['o'], 'a': q['a'], 'ex': ' '.join(ex)}
            if q['src']: it['src'] = P.src_label(q['src'])
            if LOCAL.search(q['q']): it['local'] = True
            items.append(it)
        topics.append({'num': ROMAN[i], 'name': name, 'notes': nt.get(i, ''), 'qs': items})
    json.dump({'subject': SUBJECT, 'guide': guide, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('pubadmin:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
