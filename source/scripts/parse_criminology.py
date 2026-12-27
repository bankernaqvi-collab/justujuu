"""Criminology for CSS (FPSC optional Group VI, one paper of 100 marks) from the owner's two Word files (27 Dec 2026):
inputs/crim/notes.docx and inputs/crim/mcqs.docx (13 sections I.. in FPSC syllabus order; [CSS year] tags for past questions).
Written fresh for Justujuu: checked 27 Dec 2026 against the owner's NOA book (shared 8-word runs only for official titles and
well-known quotations), so nothing of the published book is used. Writes source/data/criminology.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'crim')
OUT = os.path.join(HERE, '..', 'data', 'criminology.json')
SUBJECT = 'Criminology for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['Paper Structure and Understanding Criminology', 'Crime and Criminals', 'Classical, Biological and Psychological Theories', 'Sociological Theories and the Islamic Perspective', 'Juvenile Delinquency', 'The Juvenile Justice System', 'The Criminal Justice System', 'Punitive and Reformative Treatment', 'Criminal Investigation and Forensic Science', 'Interviews, Interrogation and Legal Limits on Investigators', 'International Policing and Monitoring Bodies', 'Terrorism, Radicalisation, Cybercrime and the Media', 'Policing, Prevention, Financial Crime and the Federal Agencies']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
QFIX = {}
EXFIX = [  # explanations: facts checked 27 Dec 2026 and no answer site named
 ('About two thirds of prisoners await trial.', 'About three quarters await trial (75 per cent in the NCHR and Justice Project Pakistan report of October 2026).'),
 ('Article 117 bars a member of the force from other employment while in service.', 'Article 117 of the Police Order as made in 2002 bars a member of the force from other employment while in service (it is Article 118 in the text as amended in 2006).'),
]
def _clean(t):
    for a, b in EXFIX: t = t.replace(a, b)
    t = re.sub(r'[Tt]he cssprep key', 'The usual answer key', t)
    return t.replace('cssprep.com.pk', 'published').replace('cssprep', 'published')
NOTE_FIX = {}
# Checked 27 Dec 2026 (search): the death penalty for drug offences went in July 2023 (CNSA (Amendment) Act 2023), not 2022;
# three quarters of prisoners are under trial (NCHR and JPP prison report, Oct 2026: 75.09 per cent), not two thirds;
# "no other employment" is Article 117 of the Police Order as made in 2002 (Article 118 in the text as amended in 2006).
# A named answer site is replaced by plain words (owner's rule).
PREP_FIX = [
 (r'In 2022 Parliament removed the death penalty for some drug offences\.', 'In July 2023 Parliament removed the death penalty for drug offences under the Control of Narcotic Substances Act (the Amendment Act of 2023).'),
 (r', and the year 2022 for the removal of the death penalty for some drug offences', ''),
 (r'about two thirds of prisoners in Pakistan are under trial', 'about three quarters of prisoners in Pakistan are under trial (75 per cent in the report of the National Commission for Human Rights and Justice Project Pakistan, October 2026)'),
 (r' and about two thirds of prisoners under trial', ''),
 (r'(a member of the police may not engage in any other employment while in service)\.', r'\1 (Article 117 as the Order was made in 2002; Article 118 in the text as amended in 2006).'),
 (r', given in summary from the cssprep explanations of the 2025 MCQs', ', given in summary'),
 (r'The cssprep key for the 2024 MCQ on SARA', 'The usual key for the 2024 MCQ on SARA'),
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
            it = {'q': q['q'], 'o': q['o'], 'a': q['a'], 'ex': _clean(' '.join(ex) + EX_ADD.get(q['q'], ''))}
            if q['src']: it['src'] = P.src_label(q['src'])
            if LOCAL.search(q['q']): it['local'] = True
            items.append(it)
        topics.append({'num': ROMAN[i], 'name': name, 'notes': nt.get(i, ''), 'qs': items})
    json.dump({'subject': SUBJECT, 'guide': guide, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(SUBJECT + ':', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
