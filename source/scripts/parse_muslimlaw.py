"""Muslim Law and Jurisprudence for CSS (FPSC optional Group VI, one paper, 100 marks) from the owner's two Word files (24 Dec 2026):
inputs/muslimlaw/notes.docx and inputs/muslimlaw/mcqs.docx (sections I.. in FPSC syllabus order; [CSS year] tags for past questions).
Writes source/data/muslimlaw.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'muslimlaw')
OUT = os.path.join(HERE, '..', 'data', 'muslimlaw.json')
SUBJECT = 'Muslim Law and Jurisprudence for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['The Paper; Shariah, Fiqh and Usul al-Fiqh; the Hukm', 'The Quran as the First Source', 'The Sunnah and the Hadith', 'Ijma and Qiyas', 'Ijtihad and the Subsidiary Sources', 'Interpretation of Texts and the Schools of Law', 'Criminal Law I: Punishment, Hudud and Tawbah', 'Criminal Law II: Qisas, Diyat and Tazir', 'Family Law I: Marriage, Dower and Spousal Rights', 'Family Law II: Talaq, Khul, Faskh, Iddat, Custody and Maintenance', 'The DMMA 1939, the MFLO 1961 and the Family Courts', 'Succession: Faraid, Wills and Waqf', 'Contract, Property and Commerce', 'Riba, Islamic Banking and Takaful', 'Islamic International Law, Human Rights and the State']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked 24 Dec 2026: see the comment below each fix.
QFIX = {
    '“Couples are made in heaven” is a quotation of:': {'a': 3,
        'why': 'The saying is a popular proverb. No hadith with these words is found in the major collections, and it is not a verse of the Quran (which speaks of the creation of mates for tranquillity, 30:21) or a line of al-Hidayah, the Hanafi manual of al-Marghinani. Some published answers to this 2024 MCQ treat it as a hadith; that is not supported.', 'other': ''},
    'The term “Khabar Wahid” is used for a hadith:': {'o': ['Which is narrated by a single narrator', 'In which Tawhid is stated', 'Which is Mutawatir', 'Which is recorded only by al-Bukhari'],
        'why': 'Khabar wahid (the solitary report, ahad) is a hadith narrated by one or a few narrators at some stage of its chain, short of the number needed for tawatur. Ahad reports yield probable knowledge and are binding in practice, under conditions, in all four schools. Where a hadith appears in a collection has nothing to do with the term.', 'other': ''},
    'In the view of the Mutazila, the Will of Allah can be traced:': {'o': ['Only by reason (aql)', 'Only through mystical insight (kashf)', 'Only by revelation (wahi)', 'None of these'],
        'why': 'The Mutazila held that reason by itself can know good and evil, so the Will of Allah on basic moral questions can be known through reason, and a person is answerable for what reason shows even before revelation; revelation confirms and adds detail. The Asharis held that good and evil are known only through revelation; the Maturidis took a middle view.', 'other': ''},
    'A fired at his enemy with intent to kill, but the shot killed another person by accident. A is liable for:': {
        'q': 'In the classical Hanafi view, A fires at his enemy with intent to kill, but the shot kills another person by accident. A is liable for:'},
    # Majority (Hanafi, Maliki, later Shafii): khul is an irrevocable talaq; Hanbalis and the old Shafii view: faskh.
    'The majority of jurists consider that Khul is:': {'a': 0,
        'why': 'The Hanafis, the Malikis and al-Shafii in his later view treat khul as an irrevocable talaq (talaq bain), which counts among the three talaqs; the Hanbalis, al-Shafii in his old view and Ibn Abbas treat it as a dissolution (faskh). Some published answers to this 2024 MCQ give "faskh", which is the minority view. Under section 10(4) of the Family Courts Act 1964 the court decrees khul if reconciliation fails.', 'other': ''},
    # Art. 124 QSO: death presumed after seven years unheard of; four years is the DMMA ground for the wife, not a rule of succession.
    'An absent person (mafqud) is presumed dead, for succession, after how many years?': {'a': 3,
        'why': 'Under Article 124 of the Qanun-e-Shahadat Order 1984, a person not heard of for seven years by those who would naturally have heard of him is presumed dead, and Pakistani courts apply this in succession matters. The classical Hanafi view waited until the peers of the absent person would have died (often put at 90 years of age). Four years is the Maliki period adopted for the wife in section 2(i) of the DMMA 1939, a ground of dissolution, not of succession.', 'other': ''},
    'In the Shariah, the root sense of haqq is:': {
        'why': 'In its root sense haqq means that which is established and proven (thabit, sabut); in law it means a right. Marriage and preemption are examples of rights, not the meaning of the word.', 'other': ''},
}
NOTE_FIX = {}
PREP_FIX = [
    (r'The\s+cssprep key for the MCQ of 2024 gives qatl-i-khata\.', 'The usual answer to the MCQ of 2024 is qatl-i-khata.'),
    (r'\s*The key followed by cssprep is noted in the MCQ file\.', ''),
    (r', the majority view\s+in the cssprep key to the MCQ of 2024\.', '. The majority (Hanafis, Malikis and al-Shafii in his later view) treat khul as talaq bain.'),
    (r'\(the cssprep key to the MCQ of 2025, all of these,\s+is doubtful\)', '(so the answer "all of these" to the MCQ of 2025 is doubtful)'),
    (r'\(the majority view in the MCQ of 2024\)', '(a minority view; the majority treat khul as talaq bain)'),
]
# A decree under the DMMA: when it takes effect is disputed (decree, iddat, or 90 days under the old FCA s.21), so the question is left out.
EX_ADD = {}
DROP = {'A decree for dissolution of marriage under the DMMA takes effect:'}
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
    print('muslimlaw:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
