"""Islamic History and Culture for CSS (FPSC optional Group IV, one paper, 100 marks) from the owner's two Word files (17 Dec 2026):
inputs/islhist/notes.docx (the 12 FPSC syllabus sections, headings "I. Pre-Islamic Near East: An Overview" ... "XII. Islam and Modernity
in the Contemporary World") and inputs/islhist/mcqs.docx (505 MCQs, 80 from past CSS papers with [CSS year] tags).
Writes source/data/islhist.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'islhist')
OUT = os.path.join(HERE, '..', 'data', 'islhist.json')
SUBJECT = 'Islamic History and Culture for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['Pre-Islamic Near East', 'The Prophetic Age (570–632)', 'The Pious Caliphate (632–660)',
          'Political System under the Prophet (PBUH) and the Pious Caliphate', 'Institutional Development in Early Islam (622–660)',
          'The Umayyads in Power (660–749)', 'The Abbasids of Baghdad (749–1258)', 'Spain under Muslim Rule (711–1492)', 'The Crusades (1092–1228)',
          'The Ottoman Empire (1299–1923)', 'Sufism as an Institution', 'Islam and Modernity in the Contemporary World']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked 17 Dec 2026: dated items (Paigham-e-Pakistan 2018, 15 March / 2022 resolution, FSC riba ruling 2022 with the 2027 deadline,
# Amman Message 2004) and a sample from every section; answers that were "None of these"/"All of these" read one by one.
# Fixed: the "Spanish Islam" question printed book titles as options for an author question (now authors; Dozy).
# Dropped: the Siffin army-size question (the sources range from about 70,000 to 120,000, so no option is safely right).
QFIX = {
    'Who was the writer of “Spanish Islam”?': {'o': ['Reinhart Dozy', 'Ameer Ali', 'Philip K. Hitti', 'Stanley Lane-Poole'], 'a': 0,
        'why': 'Spanish Islam is the English translation (1913) of the Dutch orientalist Reinhart Dozy’s history of the Muslims of Spain (1861).',
        'other': 'Ameer Ali wrote The Spirit of Islam; Philip Hitti wrote History of the Arabs; Stanley Lane-Poole wrote The Moors in Spain.'},
}
DROP = {'What was the size of the army of Muawiyah at Siffin?'}
NOTE_FIX = {}   # exact substring in notes HTML -> replacement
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
    for k in list(QFIX) + list(DROP):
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
            it = {'q': q['q'], 'o': q['o'], 'a': q['a'], 'ex': ' '.join(ex)}
            if q['src']: it['src'] = P.src_label(q['src'])
            if LOCAL.search(q['q']): it['local'] = True
            items.append(it)
        topics.append({'num': ROMAN[i], 'name': name, 'notes': nt.get(i, ''), 'qs': items})
    json.dump({'subject': SUBJECT, 'guide': guide, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('islhist:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
