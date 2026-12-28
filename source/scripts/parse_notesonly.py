"""CSS optional subjects that come as notes only, with no MCQ file yet (owner, 27 Dec 2026):
Arabic (inputs/arabic/notes.docx, in Arabic), Sindhi (inputs/sindhi/notes.docx, in Sindhi), Journalism and Mass Communication
(inputs/journalism/notes.docx) and History of Pakistan and India (inputs/indopak/notes.docx). Each file has one Heading 1 per
FPSC section, "I. ...", "II. ...". Writes source/data/notes_<key>.json: {subject, lang, topics: [{num, name, nat, notes}]}.
`name` is the English name (used for page addresses); `nat` the heading as written, for Arabic and Sindhi.
Usage: python3 parse_notesonly.py arabic sindhi journalism indopak   (no argument: all four).
When the MCQ file of one of them arrives, give it its own parser (copy of parse_englit.py) and a CSL_CFG entry in build.py."""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX']
SUBJ = {
 'arabic': ('Arabic for CSS', 'ar', [
    'Introduction: the Arabic Language, Its Sciences and the Sources of Literary Study', 'The Pre-Islamic Age: Poetry, Fairs, Themes and Religious Life',
    'The Mu‘allaqat and Their Poets', 'Early Islam: the Quran, Hadith and Islamic Poetry', 'The Umayyad Age: Naqa’id, Ghazal and Oratory',
    'The Abbasid Age: Poetry and Poets', 'The Abbasid Age: Prose, Its Styles and Books', 'Andalusian Literature: Ibn Zaydun and the Muwashshahat',
    'Modern Arabic Literature: Poetry, Drama, the Novel and the Short Story', 'Literary Criticism and Oratory to the Fourth Century AH',
    'Arabic Literature in the Subcontinent', 'The Prescribed Poems: Explanation and Analysis', 'Grammar (Nahw): the Sentence, the Noun and I‘rab',
    'Morphology (Sarf): Derivation, Simple and Augmented Verbs, Intransitive and Transitive', 'Rhetoric (Balagha), Prosody (‘Arud) and How to Answer'],
    ('في هذا الفصل', 'المصادر والملاحظات')),
 'persian': ('Persian for CSS', 'fa', [
    'The Languages of Pre-Islamic Iran and the Paper', 'The Rise of Dari Persian, Pure Persian and Loanwords',
    'Persian Literature from the Tahirids to the Seljuqs', 'Persian Literature from the Mongols to the Constitutional Era',
    'The Four Styles: Khurasani, Iraqi, Indian and the Return', 'The Constitutional Era and Modern Literature: New Poetry and Fiction',
    'Persian in Iran, Afghanistan, Tajikistan and the Subcontinent', 'Grammar I: Noun, Pronoun, Adjective, Adverb, Particle and Interjection',
    'Grammar II: the Verb and the Sentence', 'The Prescribed Prose Texts', 'The Prescribed Poetry I: Firdausi and Rumi',
    'The Prescribed Poetry II: Amir Khusrau, Hafiz and Ghalib', 'Allama Iqbal and the Philosophy of Khudi',
    'The Prescribed New Poetry: Nima, Shamlu, Forugh and Shafiei Kadkani', 'Composition, Translation and How to Answer'],
    ('در این فصل', 'منابع و یادداشت‌ها')),
 'sindhi': ('Sindhi for CSS', 'sd', [
    'The Antiquity and Origin of Sindhi, and the Paper', 'Dialects and Linguistic Geography of Sindhi', 'Sindhi Folk Literature', 'Periods of Sindhi Literature',
    'Classical Poets: from Qazi Qadan to Sami', 'Shah Abdul Latif Bhittai', 'Classical and Modern Genres of Poetry', 'Modern Poets and Resistance Literature',
    'Sindhi Prose and Prose Writers', 'The Novel, Short Story, Drama and Travelogue', 'Criticism, Translation and How to Answer'],
    ('هن باب ۾', 'حوالا ۽ نوٽس')),
 'journalism': ('Journalism and Mass Communication for CSS', 'en', [
    'Introduction to Communication', 'Models of Communication', 'Theories I: Eras of Theory and Normative Theories of the Press',
    'Theories II: Media Effects and Audience Theories', 'Global and International Communication', 'Media and Society',
    'Mass Media in Pakistan I: The Press', 'Mass Media in Pakistan II: Electronic and Digital Media', 'Development Support Communication',
    'Public Relations', 'Media Laws in Pakistan', 'Media Ethics and Self-regulation'], None),
 'intlaw': ('International Law for CSS', 'en', [
    'Nature, Origin and Basis of International Law', 'Sources; International Law and Municipal Law', 'Subjects, Statehood and Recognition', 'The Law of Treaties',
    'State Territory and the Law of the Sea', 'State Jurisdiction, Immunities and Extradition', 'State Responsibility and State Succession',
    'The State, the Individual and the Economic Interest', 'Diplomatic and Consular Relations', 'Settlement of Disputes and International Institutions',
    'The Use of Force', 'International Humanitarian Law, War and Neutrality'], None),
 'britain': ('British History for CSS', 'en', [
    'The Glorious Revolution (1688)', 'The Hanoverian Era (1714–1790)', 'The Union of England and Scotland', 'The Union of England and Ireland',
    'The Old Colonial System', 'The French Revolution and the Napoleonic Wars', 'The Industrial and Agricultural Revolution', 'Robert Peel and the Return of the Tories',
    'The Victorian Era (1837–1901)', 'The Edwardian Era (1901–1910)', 'Britain, World War I and Its Aftermath', 'Britain, World War II and Its Aftermath',
    'Great Britain and the Cold War', 'Thatcherism to Cameron (1979–2012)'], None),
 'balochi': ('Balochi for CSS', 'bal', [
    'The Paper, the Origin of Balochi and Its Dialects', 'Balochi Writing, Script and Grammar', 'Folk Literature and Baloch Customs',
    'Classical Poetry: the Age of the Rinds and Lasharis', 'Balochi Romantic Epics', 'The Mullah Age, the Kalat Age and the Early Twentieth Century',
    'Modern Balochi Poetry', 'Prose: the Novel, Short Story, Satire and Drama', 'Research, Institutions, Translation and How to Answer'],
    ('فہرست', 'حوالہ')),
 'indopak': ('History of Pakistan and India for CSS', 'en', [
    'Muslim Rule and Heritage in India (712 to 1857)', 'British Rule in India (1857 to 1947)', 'Constitutional and Political Reforms (1858 to 1947)',
    'Muslim Struggle for Independence', 'The Pakistan Movement', 'History of Pakistan (1947 to Date): Early Challenges',
    'Military in Politics', 'Separation of East Pakistan: Causes and Effects', 'Working of Democracy in Pakistan', 'Foreign Policy of Pakistan (1947 to 1999)'], None),
}
NOTE_FIX = {   # key -> {exact substring in notes HTML: replacement}, after checking (27 Dec 2026)
 # FPSC's Sindhi syllabus (assets/files/css-syllabus/sindhi.pdf) lists eleven heads and gives no marks for them; the marks in the
 # notes came from another website and are left out.
 'sindhi': {'<strong>نصاب</strong> ست حصن تي ٻڌل آهي: ٻوليءَ جي قدامت (15)، لوڪ ادب (15)، ادب جا دور (15)، ڪلاسيڪي شاعر (15)، جديد شاعريءَ جون صنفون (10)، ڪلاسيڪي صنفون (10)، جديد شاعر (20)؛':
            '<strong>نصاب</strong> جا مکيه حصا هي آهن: ٻوليءَ جي قدامت، لوڪ ادب، ادب جا دور، ڪلاسيڪي شاعر، جديد شاعريءَ جون صنفون، ڪلاسيڪي صنفون، جديد شاعر ۽ نثر نگار؛',
            '<th><strong><span dir="rtl">مارڪون (نصاب موجب)</span></strong></th>\n': '',
            '<p><span dir="rtl">2024 کان 2026 جا سنڌي</span> <span dir="ltr">MCQs cssprep\u200e</span> <span dir="rtl">تي موجود نه آهن، پر 2001 کان 2013 جا سوال ڏيکارين ٿا ته گهڻو ڪري هي پڇيو وڃي ٿو:</span></p>':
            '<p><span dir="rtl">پراڻن پرچن (2001 کان 2013) جا معروضي سوال ڏيکارين ٿا ته گهڻو ڪري هي پڇيو وڃي ٿو:</span></p>'},
 'arabic': {'؛ منقول من الذاكرة.</span>': '؛ يراجع في الديوان.</span>'},
 'persian': {'(متن این بخش در این یادداشت با منبع تطبیق داده نشده و نقل نشده است.)': '(متن این بخش اینجا نقل نشده است؛ آن را در شاهنامه بخوانید.)'},
}
# The writer's list of points not checked against a source (end of each chapter, with the name of another website in places):
# students get one line telling them what to check instead.
UNCHECKED = {'ar': ('أمور لم يُتحقق منها من مصدر', 'قبل الامتحان راجع التواريخ والأبيات والأقوال المقتبسة في كتاب معتمد من كتب تاريخ الأدب.'),
             'bal': ('ہما گپ کہ گوں منبعءَ چارگ نہ بوتگ اَنت', 'امتحانءَ پیسر تاریخ، شعر ءُ حوالہاں گوں معتبریں کتابے ءَ بچار.'),
             'fa': ('مواردی که با منبع تطبیق داده نشده است', 'پیش از امتحان، تاریخ‌ها، ابیات و نقل‌قول‌ها را در یک کتاب معتبر بررسی کنید.'),
             'sd': ('جن ڳالهين جي ڪنهن ماخذ سان تصديق نه ڪئي وئي', 'امتحان کان اڳ تاريخون، شعر ۽ حوالا ڪنهن معتبر ڪتاب مان ڀيٽي ڏسو.')}
def unchecked(h, lang):
    if lang not in UNCHECKED: return h
    head, line = UNCHECKED[lang]
    h = re.sub(r'<p><strong><span dir="rtl">' + re.escape(head) + r'(?: \([^)<]*\))?:?</span></strong></p>\s*<blockquote>.*?</blockquote>',
                  f'<p class="note"><span dir="rtl">{line}</span></p>', h, flags=re.S)
    note = f'<p class="note"><span dir="rtl">{line}</span></p>'
    while h.count(note) > 1: h = h.replace(note, '', 1)   # one line per chapter, at the end
    return h

def topic_of(h1):
    m = re.match(r'([IVX]+)\.', h1.strip().replace('\u200e', '').replace('\u200f', ''))
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

def run(key):
    subject, lang, names, local = SUBJ[key]
    P.INP = os.path.join(HERE, '..', 'inputs', key)
    P.TOPICS = [(n, n, '') for n in names]
    P.topic_of = topic_of
    P.GUIDE = ('About These Notes',)
    P.NOTE_FIX = NOTE_FIX.get(key, {})
    # the headings as written (Arabic, Sindhi): read from the file itself
    import subprocess
    h = subprocess.run(['pandoc', os.path.join(P.INP, 'notes.docx'), '-t', 'html5', '--wrap=none'], capture_output=True, text=True, check=True).stdout
    nat = {}
    for m in re.finditer(r'<h1[^>]*>(.*?)</h1>', h, re.S):
        t = re.sub(r'<[^>]+>', '', m.group(1)).strip()
        i = topic_of(t)
        if i is not None: nat[i] = re.sub(r'^[IVX]+\.[\u200e\u200f\s]*', '', t)
    _, nt = P.notes()
    topics = []
    for i, n in enumerate(names):
        x = unchecked(nt.get(i, ''), lang)
        if key == 'sindhi' and i == 0: x = re.sub(r'(<tr>\s*<th><span dir="rtl">[^<]*</span></th>\s*)<th>\d+</th>\s*', r'\1', x)
        if local:   # "In this chapter" and "Sources and notes" in the language of the notes
            x = x.replace('<b>In this chapter</b>', f'<b>{local[0]}</b>').replace('>Sources and notes</h2>', f'>{local[1]}</h2>')
        topics.append({'num': ROMAN[i], 'name': n, 'nat': nat.get(i, '') if lang != 'en' else '', 'notes': x})
    missing = [t['num'] for t in topics if not t['notes']]
    if missing: print(f'WARNING: {key}: no notes for section(s)', ', '.join(missing))
    out = os.path.join(HERE, '..', 'data', f'notes_{key}.json')
    json.dump({'subject': subject, 'lang': lang, 'fslug': None, 'topics': topics}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'{key}:', ', '.join(f"{t['num']} {len(t['notes']) // 1000}k" for t in topics))

if __name__ == '__main__':
    for k in sys.argv[1:] or SUBJ: run(k)
