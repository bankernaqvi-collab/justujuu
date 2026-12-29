#!/usr/bin/env python3
"""GRE preparation (owner, 28 Dec 2026): inputs/gre/notes.docx -> source/data/gre.json + pictures in assets/img/gre/.

The owner's file has eleven parts (notes, foundations, vocabulary bank, practice bank, word problems, reading practice,
model essays, two mock tests, drills, planner). Each part becomes one chapter page (the long notes part one page per
section). Single-answer questions with printed options (text completion with one blank, reading and argument questions,
quantitative comparison, multiple choice with one answer, the vocabulary drill) also go to the site's MCQ engine, with
the explanation from the file's answer key; every answer letter is checked against its key. Questions with two or
more answers (sentence equivalence, two- and three-blank completion, select all, numeric entry) stay on the chapter
pages with their answers. The vocabulary bank also gives one meaning question per word: wrong options are meanings of
other words in the bank, never one from the same word group (notes 9.1) or, where WordNet is installed, a synonym.

Usage: python3 source/scripts/parse_gre.py   (needs pandoc; nltk + WordNet optional, for the synonym check)
"""
import hashlib, json, os, re, shutil, subprocess, sys, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gre_items as GI

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = os.path.join(ROOT, 'inputs', 'gre', 'notes.docx')
OUT = os.path.join(ROOT, 'data', 'gre.json')
MOCKS = os.path.join(ROOT, 'inputs', 'gre', 'mocks.docx')   # owner's 'GRE mock tests' (28 Dec 2026): four full mocks; replaces the notes' two
IMG = os.path.join(ROOT, 'assets', 'img', 'gre')

# chapters: (H1 tab, H2 section or None for the whole tab, slug, title)
CHAP = [
    ('GRE complete notes', 'GRE guidelines', 'how-to-apply', 'What the GRE Is and How to Apply'),
    ('GRE complete notes', '1. Test overview', 'test-overview', 'Test Overview and Strategy'),
    ('GRE complete notes', '2. Arithmetic', 'arithmetic', 'Arithmetic'),
    ('GRE complete notes', '3. Algebra', 'algebra', 'Algebra'),
    ('GRE complete notes', '4. Geometry', 'geometry', 'Geometry'),
    ('GRE complete notes', '5. Data analysis', 'data-analysis', 'Data Analysis'),
    ('GRE complete notes', '6. Quantitative question types', 'quantitative-question-types', 'Quantitative Question Types and Traps'),
    ('GRE complete notes', '7. Reading Comprehension', 'reading-comprehension', 'Reading Comprehension'),
    ('GRE complete notes', '8. Text Completion', 'text-completion-sentence-equivalence', 'Text Completion and Sentence Equivalence'),
    ('GRE complete notes', '9. Vocabulary', 'vocabulary', 'Vocabulary: Word Groups, Roots and Confusables'),
    ('GRE complete notes', '10. Analytical Writing', 'analytical-writing', 'Analytical Writing'),
    ('GRE complete notes', '11. Practice questions', 'practice-questions', 'Practice Questions with Solutions'),
    ('GRE complete notes', '12. Study plan', 'study-plan', 'Study Plan and Final Review'),
    ('Foundations', None, 'foundations', 'Foundations: Maths and English from the Beginning'),
    ('Vocabulary bank', None, 'vocabulary-bank', 'Vocabulary Bank'),
    ('Practice bank', None, 'practice-bank', 'Practice Bank: Questions by Topic'),
    ('Word problems and data sets', None, 'word-problems', 'Word Problems and Data Sets'),
    ('Reading practice', None, 'reading-practice', 'Reading Practice'),
    ('Hard maths', None, 'hard-maths', 'Hard Maths: Questions for a High Quantitative Score'),
    ('Data and maths bank 1', None, 'data-and-maths-1', 'Data and Maths Bank 1'),
    ('Maths bank 2', None, 'maths-bank-2', 'Maths Bank 2'),
    ('Data and maths 3', None, 'data-and-maths-3', 'Data and Maths Bank 3'),
    ('Data and maths 4', None, 'data-and-maths-4', 'Data and Maths Bank 4'),
    ('Data and maths 5', None, 'data-and-maths-5', 'Data and Maths Bank 5'),
    ('Data and maths 6', None, 'data-and-maths-6', 'Data and Maths Bank 6'),
    ('Data and maths 7', None, 'data-and-maths-7', 'Data and Maths Bank 7'),
    ('Data and maths 8', None, 'data-and-maths-8', 'Data and Maths Bank 8'),
    ('Data and maths 9', None, 'data-and-maths-9', 'Data and Maths Bank 9'),
    ('Critical reasoning and arguments', None, 'critical-reasoning', 'Critical Reasoning and Arguments'),
    ('Verbal bank 1', None, 'verbal-bank-1', 'Verbal Bank 1'),
    ('Verbal bank 2', None, 'verbal-bank-2', 'Verbal Bank 2'),
    ('Verbal bank 3', None, 'verbal-bank-3', 'Verbal Bank 3'),
    ('Verbal bank 4', None, 'verbal-bank-4', 'Verbal Bank 4'),
    ('Verbal bank 5', None, 'verbal-bank-5', 'Verbal Bank 5'),
    ('Verbal bank 6', None, 'verbal-bank-6', 'Verbal Bank 6'),
    ('Verbal bank 7', None, 'verbal-bank-7', 'Verbal Bank 7'),
    ('Verbal bank 8', None, 'verbal-bank-8', 'Verbal Bank 8'),
    ('Verbal bank 9', None, 'verbal-bank-9', 'Verbal Bank 9'),
    ('Model essays', None, 'model-essays', 'Model Essays'),
    ('Mock test', None, 'mock-test-1', 'Mock Test 1'),
    ('Mock test 2', None, 'mock-test-2', 'Mock Test 2'),
    ('Drills', None, 'drills', 'Drills'),
    ('Planner and formulas', None, 'planner-and-formulas', 'Planner, Formula Sheet and Trackers'),
]
REF = {'1': 'foundations', '2': 'planner-and-formulas', '3': 'vocabulary-bank', '4': 'practice-bank', '5': 'word-problems',
       '6': 'reading-practice', '7': 'model-essays', '8': 'mock-test-1', '9': 'mock-test-2', '10': 'drills',
       '11': 'mock-test-3', '12': 'mock-test-4', '13': 'critical-reasoning'}

# wording for the site (the file was written as one document with tabs); third-party preparation sites are not named
FIX = [
    ('Verbal and Quantitative percentiles are as reported from ETS data by <a href="https://cleveracademy.vn/en/blog/complete-guide-on-gre-percentiles/">Clever Academy</a> and <a href="https://katalystprep.com/gre/guides/gre-score-percentiles/">Katalyst</a>.',
     'Verbal and Quantitative percentiles are from ETS data, as reported for 2026.'),
    ('I wrote the passages for practice', 'The passages were written for practice'),
    ('go straight to the Notes tab', 'go straight to the notes, starting with <a href="how-to-apply.html">What the GRE is and how to apply</a>'),
    ('Study that tab if', 'Study it if'),
    # no question counts on the site (owner's rule); exam formats such as "54 questions in 1 hour 58 minutes" stay
    ('These 20 original questions cover Quantitative and Verbal, and do not repeat the ten in your study guide. Allow about 32 minutes',
     'These original questions cover Quantitative and Verbal. Allow about 32 minutes'),
    ('100 more questions by topic: ', 'More questions by topic: '), ('100 short skill exercises: ', 'Short skill exercises: '),
    ('These 100 original questions are grouped by topic: 60 Quantitative and 40 Verbal. ', 'These original questions are grouped by topic, Quantitative first, then Verbal. '),
    ('These 50 problems cover', 'These problems cover'),
    ('Six passages with 24 questions cover the subject areas ETS uses.', 'Six passages cover the subject areas ETS uses.'),
    ('These 100 short exercises each train one skill.', 'These short exercises each train one skill.'),
    ('Check your work in the Answers tab.', 'Check your work against the answers below.'),
    ('It has one essay and 54 original questions, and takes', 'Like the real test, it has one essay and 54 questions, and takes'),
]
FIX_USED = set()


def pandoc(fmt, media=None, src=None):
    cmd = ['pandoc', src or SRC, '-t', fmt, '--wrap=none']
    if media: cmd += ['--extract-media', media]
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout


def tabs_html(h):
    """{H1 title: html after it}"""
    out, parts = {}, re.split(r'<h1[^>]*>(.*?)</h1>', h, flags=re.S)
    for i in range(1, len(parts), 2):
        out[re.sub('<[^>]+>', '', parts[i]).strip()] = parts[i + 1]
    return out


def split_h2(h):
    parts = re.split(r'(<h2[^>]*>.*?</h2>)', h, flags=re.S)
    secs = [('', parts[0])]
    for i in range(1, len(parts), 2):
        secs.append((re.sub('<[^>]+>', '', parts[i]).replace('\n', ' ').strip(), parts[i] + parts[i + 1]))
    return secs


ANS_H2 = re.compile(r'^(Solutions|Answers)\b')


COUNT_RE = [   # no question counts on the site (owner's rule), whatever the edition of the notes
    (r'\b(Easy|Medium|Hard) \(\d+\):', r'\1:'), (r'\bThe other \d+ are (Easy|Medium|Hard)\b', r'The others are \1'),
    (r'\bAll \d+ questions are (Easy|Medium|Hard)\b', r'These questions are \1'), (r'\bThese are my judgments\b', 'These are our judgments'),
    (r'\bthe writer(’|&#8217;|\')s judgment\b', 'our judgment'),
    (r'\bThese \d+ (original |graded |new )?(questions|problems)', r'These \1\2'),
    (r'\b\d+ words to learn\b', 'Words to learn'), (r'\b\d+ questions by topic\b', 'Questions by topic'),
    (r'\b\d+ applied problems and data sets\b', 'Applied problems and data sets'),
    (r'\bSixty graded argument questions\b', 'Graded argument questions'),
    (r'All ten mock tests, including tests 5 to 10, are in a separate document:.*?Verbal banks 1 to 9\.',
     'All ten mock tests are in the <a href="simulator.html">GRE simulator</a>, and each also has its own page. For more practice once you know the basics, there are the <a href="hard-maths.html">hard maths</a>, the <a href="data-and-maths-1.html">data and maths banks</a> and the <a href="verbal-bank-1.html">verbal banks</a>.'),
]


def tidy(h, slug):
    for a, b in FIX:
        if a in h: h = h.replace(a, b); FIX_USED.add(a)
    for a, b in COUNT_RE: h = re.sub(a, b, h, flags=re.S)
    h = re.sub(r'<a href="#_Ref0*(\d+)">', lambda m: f'<a href="{REF[m.group(1)]}.html">', h)
    h = re.sub(r'<img src="[^"]*?/(image\d+\.\w+)"\s*style="[^"]*"', r'<img src="../assets/img/gre/\1" loading="lazy"', h)
    h = re.sub(r'<col(group)?[^>]*>|</colgroup>', '', h)
    h = re.sub(r' class="(odd|even|header)"', '', h)
    h = h.replace('Notes (this tab)', 'Notes').replace('<th>Tab</th>', '<th>Chapter</th>')
    h = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', h)
    # answer keys fold away, so a student can work the questions first
    secs = split_h2(h); out = secs[0][1]
    for name, body in secs[1:]:
        if ANS_H2.match(name):
            b = re.sub(r'^<h2[^>]*>.*?</h2>', '', body, flags=re.S)
            out += f'<details class="greans"><summary>{H.escape(name)}: show</summary>{b}</details>'
        else: out += body
    h = out
    h = re.sub(r'\n{2,}', '\n', h).strip()
    return h


def h2_toc(h):
    ids = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', h, flags=re.S)
    if len(ids) < 3: return h
    li = ''.join(f'<li><a href="#{i}">{re.sub("<[^>]+>", "", t)}</a></li>' for i, t in ids)
    return f'<nav class="toc"><p><b>In this chapter</b></p><ul>{li}</ul></nav>' + h


def chapters(h):
    tabs = tabs_html(h); out = []
    main = split_h2(tabs['GRE complete notes'])
    start = next(b for n, b in main if n == 'Start here')
    for tab, sec, slug, title in CHAP:
        if sec:
            body = next((b for n, b in main if n.startswith(sec)), None)
            if body is None: print('GRE WARNING: no section', sec); continue
            body = re.sub(r'^<h2[^>]*>.*?</h2>', '', body, flags=re.S)
            # within one section the h3 headings become h2
            body = re.sub(r'<(/?)h3', r'<\1h2', re.sub(r'<(/?)h4', r'<\1h3', body))
        else:
            body = tabs[tab]
        out.append({'slug': slug, 'title': title, 'html': h2_toc(tidy(body, slug))})
    return out, tidy(start, 'start')


MOCK_TITLES = {n: f'Mock Test {n}' for n in range(1, 11)}; MOCK_TITLES[4] = 'Mock Test 4 (Hard)'


def mock_chapters(h):
    """one page per mock: the test, then its answers and essay outline folded, then the score record"""
    tabs = tabs_html(h)
    ans, record = {}, ''
    for tname, tbody in tabs.items():
        if not tname.startswith('Answers'): continue
        for name, body in split_h2(tbody)[1:]:
            m = re.match(r'Mock test (\d+)', name)
            if m: ans[int(m.group(1))] = re.sub(r'^<h2[^>]*>.*?</h2>', '', body, flags=re.S)
            if name == 'Score record' and not record: record = body
    out = []
    for n in sorted(ans):
        t = next(b for k, b in tabs.items() if re.match(rf'Mock test {n}\b', k) and not k.startswith('Answers'))
        a = ans[n]
        if 'Essay outline to compare' in a:      # the essay outline folds separately from the answer key
            i = a.index('<h3'); j = a.find('<h3', a.index('Essay outline to compare') - 60)
            key_, essay = a[:j], a[j:]
        else: key_, essay = a, ''
        body = (t + f'<details class="greans"><summary>Answers: show</summary>{key_}</details>'
                + (f'<details class="greans"><summary>Essay outline to compare: show</summary>{re.sub(r"^<h3[^>]*>.*?</h3>", "", essay, flags=re.S)}</details>' if essay else '')
                + record.replace('<h2', '<h2', 1))
        out.append({'slug': f'mock-test-{n}', 'title': MOCK_TITLES[n], 'html': h2_toc(tidy(body, f'mock-test-{n}'))})
    return out


# ---------------- questions ----------------
OPT = re.compile(r'\s\(([A-F])\)\s')
QC_OPTS = ['Quantity A is greater.', 'Quantity B is greater.', 'The two quantities are equal.',
           'The relationship cannot be determined from the information given.']
MULTI = re.compile(r'Choose two|Select all|Select in passage|\(i\)|bold (parts?|statements?|sentences?)\b|in bold', re.I)   # 'bold' parts are lost in plain text


TAB_ORDER = []   # the notes file's part headings (h1) in order; set in main()


def tab_text(txt, name, nxt=None):
    """one part of the notes: from its heading to the next part's heading (the nxt argument is ignored when the part order is
    known, so new parts added between old ones never leak into a slice)"""
    i = txt.rindex('\n' + name + '\n') if name != 'GRE complete notes' else txt.index('\n' + name + '\n')
    if TAB_ORDER and name in TAB_ORDER:
        k = TAB_ORDER.index(name)
        nxt = TAB_ORDER[k + 1] if k + 1 < len(TAB_ORDER) else None
    j = txt.index('\n' + nxt + '\n', i + 1) if nxt else len(txt)
    return txt[i:j]


def blocks(t):
    """paragraphs of a tab's plain text, with kind: q (numbered), p (indented passage), h (other line)"""
    out = []
    for para in re.split(r'\n\s*\n', t):
        if not para.strip(): continue
        m = re.match(r'^(\d+)\.\s+(.*)$', para.strip(), re.S)
        if m: out.append(('q', int(m.group(1)), ' '.join(m.group(2).split())))
        elif para.startswith('  ') and not para.lstrip().startswith('-') and len(para.split()) > 12 and '---' not in para:
            out.append(('p', 0, ' '.join(para.split())))
        else: out.append(('h', 0, ' '.join(para.split())))
    return out


def key(t):
    """answer key: number -> (letters, explanation) from lines 'N. X. text' or 'N. X, Y. text'"""
    k = {}
    for m in re.finditer(r'(?<![\w.])(\d+)\) ([A-F](?:, [A-F])*)\.', t):   # drills: 'Set 4: 61) B. 62) A.'
        k[int(m.group(1))] = (re.findall('[A-F]', m.group(2)), '')
    for kind, n, s in blocks(t):
        if kind != 'q': continue
        m = re.match(r'^([A-I](?:,\s*[A-I])*)\.\s*(.*)$', s)
        if m: k[n] = (re.findall('[A-I]', m.group(1)), m.group(2).strip())
        else: k[n] = (None, s)
    return k


def options(s):
    parts = OPT.split(' ' + s + ' ')
    stem = parts[0].strip(); letters = parts[1::2]; opts = [x.strip() for x in parts[2::2]]
    if not letters or letters != [chr(65 + i) for i in range(len(letters))]: return None, None
    return stem, opts


def clean_ex(ex, opts):
    """the explanation names options by letter; give their words instead, since tests shuffle options"""
    def sub(m):
        L = m.group(1); i = ord(L) - 65
        return f'“{opts[i]}”' if i < len(opts) else m.group(0)
    def pair(m):
        a, b = ord(m.group(1)) - 65, ord(m.group(2)) - 65
        return f'“{opts[a]}” and “{opts[b]}”' if max(a, b) < len(opts) else m.group(0)
    ex = re.sub(r'(?<![\w“(])([A-E]) and ([A-E])(?= (?:go|are)\b)', pair, ex)
    return re.sub(r'(?<![\w“(])([B-E])(?= (?:is|goes|says|would|does|has|claims|confuses|reverses|overstates|contradicts|fits|only|adds|ignores|misses|mixes|states|describes|names|repeats|uses|matches|reads|treats)\b)', sub, ex)


def from_tab(txt, tab, nxt, ans_heads, src, qc_ok=True):
    t = tab_text(txt, tab, nxt)
    # questions part = text before the first answers heading; answers part = after
    cut = min((t.find('\n' + a + '\n') for a in ans_heads if '\n' + a + '\n' in t), default=-1)
    qpart, apart = (t[:cut], t[cut:]) if cut > 0 else (t, '')
    return from_text(qpart, apart, src, qc_ok)


def from_text(qpart, apart, src, qc_ok=True):
    qpart = re.sub(r'Quantity ([AB]):', r'\1:', qpart)          # mock-test file: "Quantity A: … Quantity B: …" on their own lines
    k = key(apart)
    qs, passage, qc_sec, seen_nums, rng, prev = [], None, False, set(), None, None
    for kind, n, s in blocks(qpart):
        if kind == 'h':
            if re.match(r'^(Passage \d+|Questions \d+)', s) or re.match(r'^Section \d', s) or re.match(r'^(Set \d|Use this|Reading Comprehension|Text Completion|Sentence|Arithmetic|Algebra|Geometry|Data analysis|Choose)', s): passage = None
            m = re.search(r'[Qq]uestions (\d+)[–-](\d+)', s)
            if m: rng = (int(m.group(1)), int(m.group(2)))
            elif re.match(r'^(Section|Set) \d|^(Text Completion|Sentence|Arithmetic|Algebra|Geometry|Data analysis)$', s): rng = None
            if re.search(r'answer A greater, B greater', s, re.I): qc_sec = True
            if re.match(r'^(Section \d+: Verbal|Set [14569]|Text Completion|Sentence|Reading)', s): qc_sec = False
            if re.match(r'^Use this', s) or '-----' in s: passage = ('TABLE', s)
            continue
        if kind == 'p':
            s = re.sub(r'^[A-H]\. (?=[A-Z])', '', s)                # short-argument labels 'A.' 'B.'
            passage = passage + '\n' + s if isinstance(passage, str) and prev == 'p' else s
            prev = 'p'; continue
        prev = 'q'
        if n in seen_nums: continue
        seen_nums.add(n)
        if isinstance(passage, tuple) and rng and n > rng[1]: passage = None
        if isinstance(passage, tuple): continue        # questions on a table stay on the page
        if rng and not rng[0] <= n <= rng[1] and isinstance(passage, str) and not passage.startswith('TABLE'): passage = None
        letters, ex = k.get(n, (None, None))
        if not letters or len(letters) != 1 or MULTI.search(s): continue
        L = letters[0]
        if re.match(r'^(Compare|Given|A:|For |An? |Two |The |Three |In |If )', s) and re.search(r'\bA: .*\bB: ', s) and qc_ok and (qc_sec or s.startswith('Compare')):
            if L not in 'ABCD': print('GRE WARNING: QC answer', src, n, L); continue
            body = re.sub(r'^Compare[.,]?\s*', '', s)
            pre, _, rest = body.partition('A: ')
            qa, _, qb = rest.partition(' B: ')
            pre = pre.strip()
            if re.match(r'(given|for|an?|the|two|three|in|if)\b', pre): pre = pre[0].upper() + pre[1:]   # not a variable such as x
            if pre and not pre.endswith('.'): pre += '.'
            qa = qa.strip().rstrip('.'); qb = qb.strip().rstrip('.')
            q = ('Compare the two quantities. ' + pre).strip() + f'\nQuantity A: {qa}\nQuantity B: {qb}'
            qs.append({'kind': 'qc', 'q': q, 'o': QC_OPTS, 'a': 'ABCD'.index(L), 'ex': ex, 'fixo': 1, 'src': f'{src}, question {n}'})
            continue
        stem, opts = options(s)
        if not stem or len(opts) < 4: continue
        if ord(L) - 65 >= len(opts): print('GRE WARNING: answer letter outside options', src, n); continue
        if len(set(o.lower() for o in opts)) != len(opts): print('GRE WARNING: repeated option', src, n); continue
        stem = stem.strip()
        kind2 = 'tc' if '____' in stem else ('vocab' if re.match(r'^[a-z]+:$', stem) else ('rc' if passage else ('arg' if stem.startswith('“') else 'ps')))
        if kind2 == 'vocab': stem = f'Choose the closest meaning of “{stem[:-1]}”.'
        q = (passage + '\n\n' + stem) if passage and kind2 == 'rc' else stem
        qs.append({'kind': kind2, 'q': q, 'o': opts, 'a': ord(L) - 65, 'ex': clean_ex(ex, opts), 'src': f'{src}, question {n}'})
    return qs


def vocab(h):
    """word, meaning, example from the vocabulary bank tables; groups from notes 9.1"""
    tabs = tabs_html(h); words = []
    for name, body in split_h2(tabs['Vocabulary bank'])[1:]:
        for row in re.findall(r'<tr[^>]*>(.*?)</tr>', body, flags=re.S):
            cells = [H.unescape(re.sub('<[^>]+>', '', c)).strip() for c in re.findall(r'<td>(.*?)</td>', row, flags=re.S)]
            if len(cells) >= 2 and re.match(r'^[a-z][a-z -]*$', cells[0]):
                words.append({'w': cells[0], 'm': cells[1], 'u': cells[2] if len(cells) > 2 else ''})
    grp = {}
    sec91 = re.search(r'9\.1 Word groups(.*?)9\.2 ', h, flags=re.S).group(1)
    for row in re.findall(r'<tr[^>]*>(.*?)</tr>', sec91, flags=re.S):
        cells = [H.unescape(re.sub('<[^>]+>', '', c)).strip() for c in re.findall(r'<td>(.*?)</td>', row, flags=re.S)]
        if len(cells) == 2:
            for w in re.findall(r'[a-z]+', re.sub(r'\([^)]*\)', '', cells[1])): grp.setdefault(w, set()).add(cells[0])
    return words, grp


# words the bank defines in another part of speech than their commonest use
POS_FIX = {'derivative': 'a', 'insolvent': 'a', 'itinerant': 'a', 'partisan': 'a', 'prodigal': 'a', 'transient': 'a', 'cavalier': 'a',
           'consummate': 'a', 'contingent': 'a', 'countenance': 'v', 'rebuke': 'n', 'surfeit': 'n', 'stoic': 'a', 'harangue': 'n'}
NOT_WITH = {('acerbic', 'strident'), ('gratuitous', 'superfluous'), ('deride', 'denigrate'), ('confound', 'refute'),
            ('acrimony', 'enmity'), ('acrimony', 'animosity'), ('capitulate', 'acquiesce'), ('quell', 'abate'), ('quell', 'preclude'),
            ('rarefied', 'sparse'), ('taciturn', 'furtive'), ('abate', 'pacify'), ('undermine', 'hinder'), ('concede', 'jettison'),
            ('innate', 'indigenous'), ('obfuscate', 'belie')}   # pairs of bank words too close in meaning to be options together (hand-checked 28 Dec 2026)
STOP = set('a an the of to or and in on for with by as at from be is are being that which who what something someone someone\'s one make made very too not no its it into out up'.split())


def content(m): return {w[:4] for w in re.findall(r'[a-z]+', m.lower()) if w not in STOP and len(w) > 2}


def vocab_qs(words, grp):
    try:
        from nltk.corpus import wordnet as wn
        wn.synsets('dog')
        def syn(a, b):
            la = {l.name().lower() for s in wn.synsets(a) for l in s.lemmas()} | {l.name().lower() for s in wn.synsets(a) for t in s.similar_tos() + s.also_sees() for l in t.lemmas()}
            if b in la: return True
            sa, sb = wn.synsets(a), wn.synsets(b)          # close in meaning (a short path in WordNet)
            return any((x.path_similarity(y) or 0) >= 0.2 for x in sa[:4] for y in sb[:4] if x.pos() == y.pos() and x.pos() in 'nv')   # adjectives have no tree
        def wpos(w):   # the part of speech the word is most used in (WordNet counts), or as the bank defines it
            if w in POS_FIX: return POS_FIX[w]
            c = {}
            w2 = re.sub(r'is(e|ing|ed)$', r'iz\1', w)
            for ss in wn.synsets(w) or wn.synsets(w2):
                p = 'a' if ss.pos() == 's' else ss.pos()
                for l in ss.lemmas():
                    if l.name().lower() in (w, w2): c[p] = c.get(p, 0) + l.count() + 0.5
            return max(c, key=c.get) if c else None
    except Exception:
        print('GRE NOTE: WordNet not installed: synonym check uses the word groups only')
        syn = lambda a, b: False; wpos = lambda w: None
    seen, qs = set(), []
    for w in words:
        if w['w'] in seen: continue
        seen.add(w['w'])
        hv = int(hashlib.md5(w['w'].encode()).hexdigest(), 16)
        pool = sorted((x for x in words if x['w'] != w['w']), key=lambda x: hashlib.md5((w['w'] + x['w']).encode()).hexdigest())
        cm = content(w['m'])
        def ok(x, dis, strict):
            if x['m'] == w['m'] or content(x['m']) & cm or any(content(d['m']) & content(x['m']) for d in dis): return False
            if grp.get(w['w'], set()) & grp.get(x['w'], set()): return False
            if syn(w['w'], x['w']) or syn(x['w'], w['w']): return False
            if (w['w'], x['w']) in NOT_WITH or (x['w'], w['w']) in NOT_WITH: return False
            if strict >= 1 and wpos(w['w']) and wpos(x['w']) and wpos(w['w']) != wpos(x['w']): return False   # same part of speech
            if strict >= 2 and abs(len(x['m']) - len(w['m'])) > max(14, len(w['m'])): return False
            return True
        dis = []
        for strict in (2, 1):
            for x in pool:
                if len(dis) == 3: break
                if x not in dis and ok(x, dis, strict): dis.append(x)
        assert len(dis) == 3, w
        o = [d['m'] for d in dis]; pos = hv % 4; o.insert(pos, w['m'])
        ex = f'“{w["w"].capitalize()}” means {w["m"]}.' + (f' Example: {w["u"]}.' if w['u'] else '')
        qs.append({'kind': 'word', 'q': f'What does “{w["w"]}” mean?', 'o': o, 'a': pos, 'ex': ex, 'src': 'Vocabulary bank', 'w': w['w']})
    return qs


def bank_items(txt):
    """the notes' question banks added in the December 2026 edition (hard maths, data and maths banks, critical reasoning, verbal
    banks), in every GRE format; levels come from the answer keys (Easy/Medium/Hard), hard maths is all Hard"""
    out = []
    for tab in TAB_ORDER:
        if not re.match(r'(Hard maths|Data and maths|Maths bank|Critical reasoning|Verbal bank)', tab): continue
        t = tab_text(txt, tab)
        hm = re.search(r'\n(Answers and working|Answers and explanations|Answers)\n', t)
        if not hm: print('GRE WARNING: no answers in', tab); continue
        m = 'V' if re.match(r'(Critical|Verbal)', tab) else 'Q'
        its = GI.items(t[:hm.start()], t[hm.start():], tab, measure=m, lv=3 if tab == 'Hard maths' else 2)
        if tab.startswith('Critical'):
            for it in its: it['cat'] = 'arg'
        qn = len(set(re.findall(r'\n\s*(\d+)\.\s', t[:hm.start()])))
        if len(its) < qn: print(f'GRE: {tab}: {qn - len(its)} questions not read (format)')
        out += its
    return out


def reserve(bank, mocks_n, avoid=()):
    """harder second sections for the mocks that have no written variant: hard questions from the banks, taken out of practice
    (each used once). Quant: 5 comparison, 6 one-answer, 2 select-all, 2 numeric entry. Verbal: 2 one-blank and 3 two-/three-
    blank completions, 4 sentence equivalence, one reading passage with its questions, arguments to make 15."""
    import hashlib
    order = lambda it: hashlib.md5(it['id'].encode()).hexdigest()
    near = {id(y) for x, y, j in GI.near_dups(list(avoid), bank, 0.5)}   # nothing close to a question already in a mock
    pool = sorted([it for it in bank if not it.get('tbl') and id(it) not in near], key=order)
    used, out = set(), {}
    def take(f, k, lv=3):
        got = [it for it in pool if id(it) not in used and f(it) and it['lv'] >= lv][:k]
        if len(got) < k: got += [it for it in pool if id(it) not in used and f(it) and it not in got and it['lv'] == 2][:k - len(got)]
        for it in got: used.add(id(it))
        return got
    groups = {}
    for it in pool:
        if it.get('psg') and it['cat'] == 'rc': groups.setdefault(it['psg'], []).append(it)
    gl = sorted([g for g in groups.values() if 3 <= len(g) <= 4 and sum(x['lv'] == 3 for x in g) >= 2], key=lambda g: order(g[0]))
    for n in mocks_n:
        q = take(lambda x: x['t'] == 'qc', 5) + take(lambda x: x['t'] == 'mc' and x['m'] == 'Q' and not x.get('psg'), 6) + take(lambda x: x['t'] == 'ma' and x['m'] == 'Q', 2) + take(lambda x: x['t'] == 'ne', 2)
        v = take(lambda x: x['t'] == 'mc' and x['cat'] == 'tc', 2) + take(lambda x: x['t'] == 'tc' and len(x['b']) == 2, 2) + take(lambda x: x['t'] == 'tc' and len(x['b']) == 3, 1) + take(lambda x: x['t'] == 'se', 4)
        if len(q) < 15: q += take(lambda x: x['m'] == 'Q' and x['t'] in ('mc', 'qc', 'ne') and not x.get('psg'), 15 - len(q))
        g = next((g for g in gl if not any(id(x) in used for x in g)), [])
        for x in g: used.add(id(x))
        v += g + take(lambda x: x['cat'] == 'arg', 15 - len(v) - len(g), lv=2)
        if len(q) != 15 or len(v) != 15: print(f'GRE WARNING: reserve for mock {n}: {len(v)} verbal, {len(q)} quant')
        out[n] = {'V': v, 'Q': q, 'kind': 'harder'}
    bank[:] = [it for it in bank if id(it) not in used]
    return out


def build_mocks(mt, bank=None):
    """the four mocks for the simulator: essay prompt, sections V1/V2/Q1/Q2 in the file's order; V2 and Q2 have a standard
    and a harder version (section-level adaptivity, gre_adaptive.py)"""
    import gre_explain, gre_adaptive
    gre_adaptive.check()
    var = gre_adaptive.variants()
    parts = GI.mock_parts(mt)
    _own = [it for n, p in parts.items() for it in GI.items(p['q'], p['a'], f'Mock test {n}', lv=2, warn=False)]
    _own += [it for n in var for m in 'VQ' for it in var[n][m]]
    var.update(reserve(bank if bank is not None else [], [n for n in parts if n not in var], _own))
    out = []
    for n, p in parts.items():
        q = p['q']; secs = p['secs']; sec, order, seen = {}, [], {'V': 0, 'Q': 0}
        for i, (num, m, mins, at) in enumerate(secs):
            end = secs[i + 1][3] if i + 1 < len(secs) else len(q)
            its = GI.items(q[at:end], p['a'], f'Mock test {n}', measure=m, lv=3 if n == 4 else 2, levels=GI.read_levels(p['a']) if '\nLevels.' in p['a'] else None)
            for it in its:
                k = f'M{n}#' + it['src'].split()[-1]
                if k in gre_explain.EX: it['ex'] = gre_explain.EX[k]
                elif it['m'] == 'Q' and n <= 4: print('GRE WARNING: no step-by-step solution for', k)
            seen[m] += 1; key = f'{m}{seen[m]}'; order.append(key)
            if seen[m] == 1:
                if len(its) != 12: print('GRE WARNING: first section not 12 questions', n, key, len(its))
                sec[key] = {'m': m, 'mins': mins, 'std': its}
            else:
                v = var[n][m]
                for j, it in enumerate(v):
                    it['src'] = f'Mock test {n}, {"harder" if var[n]["kind"] == "harder" else "standard"} second {"Verbal" if m == "V" else "Quantitative"} section, question {j + 1}'
                    it['id'] = GI.iid(GI.norm(it['s'] + it.get('qa', '') + it.get('psg', '')[:60]), it['a'])
                    it['ex'] = it['ex'].strip()
                sec[key] = {'m': m, 'mins': mins, 'std': its if var[n]['kind'] == 'harder' else v, 'hard': v if var[n]['kind'] == 'harder' else its}
                if len(its) != 15: print('GRE WARNING: second section not 15 questions', n, key, len(its))
        out.append({'n': n, 'title': MOCK_TITLES[n], 'prompt': p['prompt'], 'outline': p['outline'], 'order': order, 'sec': sec})
    return out


def practice_items(txt):
    """every GRE format from the practice bank, reading practice, word problems and drills (format practice page)"""
    def part(tab, nxt, head):
        t = tab_text(txt, tab, nxt); c = t.index('\n' + head + '\n'); return t[:c], t[c:]
    out = []
    a, b = part('Practice bank', 'Word problems and data sets', 'Solutions: Quantitative'); out += GI.items(a, b, 'Practice bank')
    a, b = part('Word problems and data sets', 'Reading practice', 'Solutions'); out += GI.items(a, b, 'Word problems', measure='Q')
    a, b = part('Reading practice', 'Model essays', 'Answers'); out += GI.items(a, b, 'Reading practice', measure='V')
    a, b = part('Drills', 'Planner and formulas', 'Answers')
    for it in GI.items(a, b, 'Drills', warn=False):
        if '\nDifficulty levels' not in a + b and int(it['src'].split()[-1]) in range(41, 61): it['lv'] = 3
        out.append(it)
    return out


def main():
    if not os.path.exists(SRC): sys.exit(f'missing {SRC}')
    tmp = '/tmp/gre_media'; shutil.rmtree(tmp, ignore_errors=True)
    h = pandoc('html', tmp)
    os.makedirs(IMG, exist_ok=True)
    for root, _, fs in os.walk(tmp):
        for f in fs: shutil.copy(os.path.join(root, f), os.path.join(IMG, f))
    chaps, start = chapters(h)
    TAB_ORDER[:] = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<h1[^>]*>(.*?)</h1>', h, re.S)]
    txt = '\n' + pandoc('plain').replace('\r', '')
    qs = []
    qs += from_tab(txt, 'Practice bank', 'Word problems and data sets', ['Solutions: Quantitative'], 'Practice bank')
    qs += from_tab(txt, 'Reading practice', 'Model essays', ['Answers'], 'Reading practice')
    if os.path.exists(MOCKS):   # the mock-test file's four mocks (its Mock test 1 is the notes' own; Mock test 2 is a new edition)
        mh = pandoc('html', None, MOCKS)
        mc = mock_chapters(mh)
        chaps = [c for c in chaps if not c['slug'].startswith('mock-test-')]
        at = chaps.index(next(c for c in chaps if c['slug'] == 'drills'))
        chaps[at:at] = mc
        mt = '\n' + pandoc('plain', None, MOCKS).replace('\r', '')
        bank = bank_items(txt)
        mocks = build_mocks(mt, bank)
    else:
        sys.exit('GRE: the mock-test file inputs/gre/mocks.docx is needed (the simulator runs on it)')
    qs += from_tab(txt, 'Drills', 'Planner and formulas', ['Answers'], 'Drills')
    # GRE audit (28 Dec 2026): mock questions are no longer in the practice banks; the simulator alone uses them
    items = practice_items(txt) + bank
    for it in items:   # a follow-up question gets its facts back, because practice sets shuffle the questions
        if it['s'].startswith('Among the same guests, how many had salad but no soup'):
            it['s'] = 'Each of 60 guests had soup, salad or both. Twice as many had salad as had soup, and 12 had both. How many had salad but no soup?'
            it['ex'] = 'Let s have soup. Then s + 2s − 12 = 60, so s = 24 and 48 had salad. ' + it['ex']
    for it in bank:   # one-answer questions of the new banks also go to the topic pages (reading passages stay in format practice)
        if it.get('tbl') or it.get('psg') or it['t'] not in ('mc', 'qc'): continue
        if it['t'] == 'qc':
            qs.append({'kind': 'hq' if it['src'].startswith('Hard maths') else 'qc', 'q': ('Compare the two quantities. ' + it['s']).strip() + f"\nQuantity A: {it['qa']}\nQuantity B: {it['qb']}", 'o': QC_OPTS, 'a': it['a'][0], 'ex': it['ex'], 'fixo': 1, 'src': it['src']})
        else:
            kind = 'tc' if it['cat'] == 'tc' else 'cr' if it['cat'] == 'arg' else 'hq' if it['src'].startswith('Hard maths') else 'ps' if it['m'] == 'Q' else None
            if kind: qs.append({'kind': kind, 'q': it['s'], 'o': it['o'], 'a': it['a'][0], 'ex': it['ex'], 'src': it['src']})
    import gre_quant_gen
    gen = gre_quant_gen.variants(); gre_quant_gen.check(gen)
    for it in gen: it['id'] = GI.iid(GI.norm(it['s'] + it.get('qa', '')), it['a'])
    items += gen
    for it in gen:   # single-answer computed questions also go to the MCQ topic pages
        if it['t'] == 'qc':
            qs.append({'kind': 'qc', 'q': ('Compare the two quantities. ' + it['s']).strip() + f"\nQuantity A: {it['qa']}\nQuantity B: {it['qb']}", 'o': QC_OPTS, 'a': it['a'][0], 'ex': it['ex'], 'fixo': 1, 'src': it['src']})
        elif it['t'] == 'mc':
            qs.append({'kind': 'ps', 'q': it['s'], 'o': it['o'], 'a': it['a'][0], 'ex': it['ex'], 'src': it['src']})
    mock_all = [it for m in mocks for sec in m['sec'].values() for it in (sec['std'] + sec.get('hard', []) if isinstance(sec, dict) and 'std' in sec else sec)]
    as_items = [{'s': q['q'].split('\n\n')[-1], 'o': q['o'], '_q': q} for q in qs]
    drop = set()
    for x, y, j in GI.near_dups(mock_all, items + as_items, 0.75):
        drop.add(id(y.get('_q', y)))
        print(f'GRE: practice copy of a mock question left out ({j}): {(y.get("s") or "")[:70]}')
    qs = [q for q in qs if id(q) not in drop]; items = [it for it in items if id(it) not in drop]
    # duplicates inside the practice banks (same question, numbers in another order, or the same comparison with one
    # quantity changed): keep the owner's copy, else the first; template families stay but a set takes one of each
    gone = set()
    for x, y, j, why in GI.dup_pairs(items):
        if id(x) in gone or id(y) in gone: continue
        keep, lose = (y, x) if 'computed' in x['src'] and 'computed' not in y['src'] else (x, y)
        gone.add(id(lose)); print(f'GRE: duplicate practice question left out ({why}): {lose["src"]} = {keep["src"]}')
    lost = {it['src']: it['s'].strip()[:40] for it in items if id(it) in gone}
    items = [it for it in items if id(it) not in gone]
    qs = [q for q in qs if not (q.get('src') in lost and re.sub(r'^Compare the two quantities\.\s*', '', q['q'].split('\n\n')[-1]).startswith(lost[q['src']]))]
    fam = GI.families(items)
    for it in items:
        if it['id'] in fam: it['fam'] = fam[it['id']]
    for x, y, j, why in GI.dup_pairs(mock_all):
        print(f'GRE WARNING: duplicate inside the mock tests ({why}): {x["src"]} / {y["src"]}')
    seen = {}
    for x, y, j in GI.near_dups(mock_all, mock_all, 0.75):
        a, b = x['src'].split(',')[0], y['src'].split(',')[0]
        if a < b and (x['src'], y['src']) not in seen:
            seen[(x['src'], y['src'])] = 1; print(f'GRE WARNING: two mocks share a question ({j}): {x["src"]} / {y["src"]}')
    # the GRE notes' own worked questions (section 11) are on the Practice Questions page; tests use the banks above
    for a, _ in FIX:
        if a not in FIX_USED: print('GRE WARNING: fix matched nothing:', a[:60])
    words, grp = vocab(h)
    vq = vocab_qs(words, grp)
    bank = {w['w']: w for w in words}
    for q in qs:
        if q['kind'] == 'vocab' and not q['ex']:
            w = re.search(r'“([a-z]+)”', q['q']).group(1); ans = q['o'][q['a']]
            q['ex'] = (f'“{w.capitalize()}” means {bank[w]["m"]}' + (f' (as in “{bank[w]["u"]}”)' if bank[w]['u'] else '') + f', so the closest choice is “{ans}”.') if w in bank else f'The closest meaning of “{w}” is “{ans}”.'
    kinds = {}
    for q in qs: kinds[q['kind']] = kinds.get(q['kind'], 0) + 1
    print('GRE:', len(chaps), 'chapters ·', len(words), 'words ·', 'questions by kind', kinds, '· meaning questions', len(vq))
    import gre_plan
    gre_plan.revise_chapters(chaps)
    print('GRE simulator:', len(mocks), 'mocks ·', len(mock_all), 'mock questions · format practice', len(items))
    json.dump({'start': start, 'chapters': chaps, 'qs': qs, 'vocab': vq, 'mocks': mocks, 'items': items}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
