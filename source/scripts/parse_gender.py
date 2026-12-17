"""Gender Studies for CSS (FPSC optional Group V, one paper, 100 marks) from the owner's two Word files (17 Dec 2026):
inputs/gender/notes.docx (the 9 FPSC syllabus sections, headings "I. Introduction to Gender Studies" ... "IX. Case Studies")
and inputs/gender/mcqs.docx (353 MCQs, 82 from past CSS papers with [CSS year] tags).
Writes source/data/gender.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'gender')
OUT = os.path.join(HERE, '..', 'data', 'gender.json')
SUBJECT = 'Gender Studies for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['Introduction to Gender Studies', 'Social Construction of Gender', 'Feminist Theories and Practice', 'Feminist Movements',
          'Gender and Development', 'Status of Women in Pakistan', 'Gender and Governance', 'Gender-Based Violence',
          'Case Studies: Mukhtaran Mai, Malala Yousafzai, Sharmeen Obaid-Chinoy']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked by search 17 Dec 2026: WEF Global Gender Gap 2023/2024/2025 ranks and the 2025 sub-indices (Dawn); WEF 2026 edition
# (Pakistan 143rd of 145, parity 59.5%, education 91.7% / 130th, economy 36.4% / 144th, politics 107th: Tribune, Dawn, ProPakistani);
# HRCP 2024 (405 honour killings, 4,175 rapes; 490 in 2023, 590 in 2022); IPU 27.5% women MPs on 1 Jan 2026 (27.2% in 2025);
# GESTR 2023-24 (PIE with Malala Fund, Feb 2026: 26.2m out of school, 13.4m girls; official PES 25.1m); FAFEN voter gender gap 9.9m
# in 2024 (12.4m in 2018). No errors; the 2025-ranking questions stay (they name their year) and gain a line on the 2026 edition.
QFIX = {}       # question text -> fields to change (after fact-checking)
GGG26 = ' In the 2026 edition Pakistan rose to 143rd of 145, with parity of 59.5 per cent, its best yearly gain in a decade.'
EX_ADD = {      # question text -> sentence added to the explanation
    'In the WEF Global Gender Gap Report 2025, Pakistan ranked:': GGG26,
    'In the Global Gender Gap Report 2025, the only sub-index in which Pakistan improved was:': ' In the 2026 edition educational parity reached a record 91.7 per cent (130th), and Pakistan ranked first for parity in tertiary enrolment.',
    'In the Global Gender Gap Report 2025, Pakistan ranked 147th of 148 in:': ' In the 2026 edition it rose to 144th, with parity of 36.4 per cent; it remains the weakest sub-index.',
    'In the WEF Global Gender Gap Report 2023, Pakistan ranked (out of 146):': GGG26,
}
DROP = set()    # question texts to leave out
NOTE_FIX = {   # exact substring in notes HTML -> replacement
    'Pakistan ranked last of 148 countries in the Global Gender Gap Report 2025 of the World Economic Forum.':
    'Pakistan ranked last of 148 countries in the Global Gender Gap Report 2025 of the World Economic Forum, and 143rd of 145 in the 2026 edition.',
    '<p>Earlier ranks: 142 of 146 in 2023 (a 2024 MCQ) and 145 of 146 in 2024.</p>':
    '<p>Earlier ranks: 142 of 146 in 2023 (a 2024 MCQ) and 145 of 146 in 2024.</p><p><strong>Update, 2026 edition:</strong> Pakistan rose to 143rd of 145 with parity of 59.5 per cent, up 2.8 points: its strongest yearly gain in a decade, driven by education. Educational attainment reached a record 91.7 per cent (130th), and Pakistan ranked first in the world for parity in tertiary enrolment. Economic participation stayed the weakest sub-index (36.4 per cent, 144th); political empowerment rose to 107th. Pakistan still ranked last in South Asia.</p>',
}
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
    print('gender:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
