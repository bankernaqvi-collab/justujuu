"""Law for CSS (FPSC optional Group VI, one paper, 100 marks) from the owner's two Word files (24 Dec 2026):
inputs/law/notes.docx and inputs/law/mcqs.docx (sections I.. in FPSC syllabus order; [CSS year] tags for past questions).
Writes source/data/law.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'law')
OUT = os.path.join(HERE, '..', 'data', 'law.json')
SUBJECT = 'Law for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['The Paper; Crime: Concept, Definitions and Elements; the PPC: General Explanations and Punishments', 'PPC II: General Exceptions and the Right of Private Defence', 'PPC III: Abetment, Conspiracy, Attempt, and Offences against the State and Public Tranquillity', 'PPC IV: Offences Affecting the Human Body: Qatl, Hurt, Kidnapping, Restraint', 'PPC V: Offences against Property, Criminal Intimidation and Defamation', 'CrPC I: Courts, Justices of the Peace, Arrest, FIR, Investigation and Confessions', 'CrPC II: Cognizance, Complaint, Charge, Trial, Bail, Appeal and Revision', 'CPC I: Jurisdiction, Res Sub Judice, Res Judicata, Parties, Pleadings and Issues', 'CPC II: Special Suits, Interim Relief, Judgment, Appeals, Review, Revision and Execution', 'QSO I: Definitions, Competence of Witnesses, Privilege, Relevancy, Admissions, Confessions and Dying Declarations', 'QSO II: Oral and Documentary Evidence, Burden of Proof, Estoppel and Examination of Witnesses', 'Arbitration and the West Pakistan Civil Courts Ordinance 1962']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked 24 Dec 2026: see the comment below each fix.
QFIX = {
    # Khizer Hayat (LHC FB 2005) called the Justice of the Peace's functions administrative and ministerial; the Supreme Court in
    # Younas Abbas (PLD 2016 SC 581) held them quasi-judicial (checked 24 Dec 2026: SHC judgments quoting Younas Abbas; Dawn report).
    'In Khizer Hayat v. IG Police (PLD 2005 Lahore 470), the full bench held that the functions of a Justice of the Peace are:': {
        'q': 'In Younas Abbas v. Additional Sessions Judge, Chakwal (PLD 2016 SC 581), the Supreme Court held that the functions of an ex-officio Justice of the Peace under section 22-A(6) CrPC are:',
        'why': 'The larger bench held that he entertains applications, examines the record, hears the parties and passes reasoned orders, so his functions are quasi-judicial; they complement the work of the police and do not interfere with investigation. It disagreed with the Lahore High Court full bench in Khizer Hayat (PLD 2005 Lahore 470), which had called them administrative and ministerial. He may direct the police to register a case but cannot register it or investigate himself.', 'other': ''},
    # Oaths Act 1873, s.13: no omission to take an oath invalidates a proceeding or renders inadmissible any evidence (checked 24 Dec 2026).
    'Evidence recorded without oath is:': {
        'o': ['Admissible', 'Inadmissible', 'Admissible only with the consent of both parties', 'None of these'], 'a': 0,
        'why': 'Section 13 of the Oaths Act 1873: no omission to take an oath or make an affirmation, and no irregularity in its form, invalidates any proceeding or renders inadmissible any evidence. The courts have applied it (for example Mauj Khan v. The State, 1974 PCrLJ 237). Evidence should be taken on oath, but its omission goes to weight, not admissibility. Some published answers to this 2024 MCQ give "inadmissible"; the text of section 13 supports "admissible".', 'other': ''},
    'Hearsay evidence is:': {'o': ['No evidence at all', 'Not admissible', 'Admissible in every case', 'None of these']},
}
NOTE_FIX = {}
PREP_FIX = [
    (r'a full bench of the Lahore High Court held that these\s+functions are quasi-judicial, that the Justice of the Peace cannot\s+himself register',
     'a full bench of the Lahore High Court described these functions as administrative and ministerial; the Supreme Court later held them to be quasi-judicial in <strong>Younas Abbas v. Additional Sessions Judge, Chakwal</strong> (PLD 2016 SC 581). The Justice of the Peace cannot himself register'),
    (r'Khizer Hayat\s+\(PLD 2005 Lahore 470\)\.</p>', 'Khizer Hayat (PLD 2005 Lahore 470); Younas Abbas (PLD 2016 SC 581).</p>'),
    (r'The cssprep key to the\s+MCQ of 2024 is', 'The usual answer to the MCQ of 2024 is'),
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
    print('law:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
