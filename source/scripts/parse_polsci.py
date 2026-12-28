#!/usr/bin/env python3
"""Political Science (CSS optional, Group I, 200 marks; PMS Paper XI optional) from the owner's two Word files
(Dec 2026): inputs/polsci/notes.docx (notes on the full FPSC syllabus, Paper I and II) and inputs/polsci/mcqs.docx
(MCQs in the FPSC pattern for the sixteen syllabus topics, each with 'Why' and 'Other options' explanations).
Writes source/data/polsci.json: {subject, guide (HTML), topics: [{name, paper, notes, qs: [{q, o, a, ex, src?}]}]}.
Run: python3 -I source/scripts/parse_polsci.py
"""
import os, re, sys, json, subprocess, html
import docx
from bs4 import BeautifulSoup

HERE = os.path.dirname(os.path.abspath(__file__))
INP = os.path.join(HERE, '..', 'inputs', 'polsci')
OUT = os.path.join(HERE, '..', 'data', 'polsci.json')
SUBJECT = 'Political Science'

# heading in both files -> (site topic name, paper)
TOPICS = [('I. Western Political Thought', 'Western Political Thought', 'I'),
          ('II. Muslim Political Thought', 'Muslim Political Thought', 'I'),
          ('III. State System', 'State System', 'I'),
          ('IV. Political Concepts (Western and Islamic)', 'Political Concepts (Western and Islamic)', 'I'),
          ('V. Comparative Politics', 'Comparative Politics', 'I'),
          ('VI. Political Participation', 'Political Participation', 'I'),
          ('VII. Political Institutions and Role of Government', 'Political Institutions and Role of Government', 'I'),
          ('VIII. Forms of Government', 'Forms of Government', 'I'),
          ('IX. Political Ideologies', 'Political Ideologies', 'I'),
          ('X. Local Self Government', 'Local Self-Government', 'I'),
          ('Paper II, A-I. Political Systems of USA, UK, France and Germany', 'Political Systems of the USA, UK, France and Germany', 'II'),
          ('Paper II, A-II. Global and Regional Integration', 'Global and Regional Integration', 'II'),
          ('Paper II, B-III. Political Systems of Turkey, Iran, Malaysia, India and China', 'Political Systems of Turkey, Iran, Malaysia, India and China', 'II'),
          ('Paper II, B-IV. Political Movements in India (Colonial Period)', 'Political Movements in India (Colonial Period)', 'II'),
          ('Paper II, B-V. Government and Politics in Pakistan', 'Government and Politics in Pakistan', 'II'),
          ('Paper II, B-VI. International Relations', 'International Relations', 'II')]
KEY = {h: i for i, (h, _, _) in enumerate(TOPICS)}
def topic_of(h1):
    h = re.sub(r'^Paper II, ', '', h1)
    return next((i for i, (k, _, _) in enumerate(TOPICS) if re.sub(r'^Paper II, ', '', k) == h), None)

# corrections after checking (Justujuu, Dec 2026): question text -> fields to change
GUIDE = ('Exam Guide',)   # chapter(s) of the notes file that become the guide page, not a topic
QFIX = {
 # sources differ on India's 2026 HDI rank (130 or 127), so the India clause is left out
 'The rank of Pakistan in the UNDP Human Development Index of 2026 is:': {'other': '158 and 172 are distractors. Pakistan was 168th in the previous report, so the 2026 report moved it up two places and into the medium category.'},
}
NOTE_FIX = {
    # fourth edition (27 Dec 2026): Article 140A was not changed in 2025; the notes quote its 18th Amendment text
    '(the current text, with the 2025 changes, is extracted in the local government section)': '(its text is extracted in the local government section)',
    'Article 140A changes of 2025 should be checked against the current text.': 'Check Article 140A against the current text of the Constitution.',}     # exact substring in a topic's notes HTML -> replacement

def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

# ---------------- MCQs ----------------
MCQ_FILE = 'mcqs.docx'   # a subject's parser may point this at a second MCQ file
def mcqs():
    d = docx.Document(os.path.join(INP, MCQ_FILE))
    out = {i: [] for i in range(len(TOPICS))}
    ti, part, pend, cur, ans = None, None, {}, None, None
    for p in d.paragraphs:
        t = p.text.replace('\xa0', ' ').strip()
        st = p.style.name
        if st == 'Heading 1':
            ti = topic_of(t); part = None; continue
        if st == 'Heading 2':
            part = 'q' if t == 'Questions' else 'a' if t.startswith('Answers and Explanations') else None
            if part == 'q': pend = {}
            continue
        if ti is None or not t or part is None: continue
        if part == 'q':
            m = re.match(r'^(\d+)\.\s+(.*?)(?:\s+\[([^\]]*(?:CSS|PMS|PPSC|\d{4})[^\]]*)\])?$', t)   # a past-paper tag, not a bracket in the text such as [H+]
            if m and not t.startswith('('):
                cur = {'n': int(m.group(1)), 'q': m.group(2).strip(), 'src': m.group(3) or '', 'o': {}}
                pend[cur['n']] = cur; continue
            found = re.findall(r'\(([A-D])\)\s*(.*?)(?=\t*\([A-D]\)|$)', t)
            if any(not x.strip() for _, x in found) or [L for L, _ in found] != sorted(L for L, _ in found):
                # an option that names others, e.g. "(D) Both (A) and (B)": split only where a tab or the line start comes before the letter
                found = re.findall(r'(?:^|\t+)\(([A-D])\)\s*(.*?)(?=\t+\([A-D]\)|$)', t)
            for L, txt in found:
                cur['o'][L] = txt.strip()
            continue
        # answers
        m = re.match(r'^(\d+)\.\s+\(([A-D])\)\s+(.*?)(?:\s+\[([^\]]*(?:CSS|PMS|PPSC|\d{4})[^\]]*)\])?$', t)
        if m:
            ans = pend[int(m.group(1))]
            ans['a'] = 'ABCD'.index(m.group(2)); ans['atext'] = m.group(3).strip(); ans['why'] = ''; ans['other'] = ''
            continue
        if t.startswith('Why:'): ans['why'] = t[4:].strip(); continue
        if t.startswith('Other options and related facts:'):
            ans['other'] = t.split(':', 1)[1].strip()
            out[ti].append(ans); continue
        raise SystemExit(f'unexpected line in answers of topic {ti}: {t[:90]}')
    for i, qs in out.items():
        for q in qs:
            o = [q['o'][L] for L in 'ABCD']
            assert len(o) == 4 and all(o), q
            assert o[q['a']] == q['atext'], (q['n'], o[q['a']], q['atext'])
            assert len(set(o)) == 4, q
            q['o'] = o
    return out

def src_label(s):
    if not s: return ''
    if 'theme' in s: return 'Theme of a past CSS question (' + s.replace(' theme', '') + ')'
    return 'Past paper: ' + s

PREP_HTML = None   # optional function: notes HTML -> notes HTML, set by a subject's parser
# ---------------- notes ----------------
def notes():
    h = subprocess.run(['pandoc', os.path.join(INP, 'notes.docx'), '-t', 'html5', '--wrap=none'], capture_output=True, text=True, check=True).stdout
    if PREP_HTML: h = PREP_HTML(h)   # a subject may reshape the notes (e.g. move chapter breaks) before they are split
    soup = BeautifulSoup(h, 'html.parser')
    fns = {}
    sec = soup.find(['section', 'aside'], class_='footnotes') or soup.find(['section', 'aside'], id='footnotes')
    if sec:
        for li in sec.find_all('li'):
            for a in li.find_all('a', class_='footnote-back'): a.decompose()
            fns[li['id']] = ''.join(str(c) for c in li.contents).strip()
        sec.decompose()
    for hr in soup.find_all('hr'): hr.decompose()
    # split by h1
    parts, cur = {}, None
    for el in list(soup.children):
        if getattr(el, 'name', None) == 'h1':
            cur = el.get_text(' ', strip=True); parts[cur] = []; continue
        if cur is not None and getattr(el, 'name', None): parts[cur].append(el)
    def render(els, tidx):
        box = BeautifulSoup('<div></div>', 'html.parser').div
        for el in els: box.append(el)
        # summary boxes: one-cell tables
        for tb in box.find_all('table'):
            cells = tb.find_all(['td', 'th'])
            if len(cells) == 1:
                d = soup.new_tag('div', attrs={'class': 'sumbox'})
                for c in list(cells[0].contents): d.append(c)
                tb.replace_with(d)
        for tb in box.find_all('table'):
            for cg in tb.find_all('colgroup'): cg.decompose()
            for tr in tb.find_all('tr'): tr.attrs = {}
            # first row as header when pandoc put it in tbody
            if not tb.find('thead'):
                first = tb.find('tr')
                if first and all(c.find('strong') and c.get_text(strip=True) == c.find('strong').get_text(strip=True) for c in first.find_all('td')):
                    for c in first.find_all('td'): c.name = 'th'; c.string = c.get_text(' ', strip=True)
        for tag in box.find_all(True):
            for a in ('style', 'class', 'id') if tag.name not in ('div', 'a', 'sup') else ('style',):
                if a in tag.attrs and not (a == 'class' and tag.name == 'div'): del tag[a]
        # unwrap single <p> in table cells and list items
        for c in box.find_all(['td', 'th', 'li']):
            ps = c.find_all('p', recursive=False)
            if len(ps) == 1 and len([x for x in c.contents if str(x).strip()]) == 1: ps[0].unwrap()
        # headings: h2 get anchors, deeper ones shift
        toc = []
        for hh in box.find_all('h2'):
            t = hh.get_text(' ', strip=True); a = slug(t)[:60]; hh['id'] = a; toc.append((a, t))
        # footnotes, numbered per page
        n, notes_out = 0, []
        for a in box.find_all('a', class_='footnote-ref'):
            fid = a['href'].lstrip('#'); n += 1
            sup = soup.new_tag('sup'); link = soup.new_tag('a', href=f'#fn{n}', id=f'fr{n}'); link.string = str(n); sup.append(link)
            a.replace_with(sup)
            body = re.sub(r'^<p>(.*)</p>$', r'\1', fns.get(fid, ''), flags=re.S)
            notes_out.append(f'<li id="fn{n}">{body} <a href="#fr{n}" aria-label="Back">↩</a></li>')
        out = str(box)[5:-6]
        out = re.sub(r'<p>\s*</p>', '', out)
        if len(toc) > 2:
            out = '<nav class="toc"><b>In this chapter</b><ol>' + ''.join(f'<li><a href="#{a}">{html.escape(t)}</a></li>' for a, t in toc) + '</ol></nav>' + out
        if notes_out: out += '<h2 id="sources">Sources and notes</h2><ol class="fns">' + ''.join(notes_out) + '</ol>'
        if tidx is not None:
            for a_, b_ in NOTE_FIX.items():
                out = out.replace(a_, b_)
        return tidy_author(out)
    guide = None; per = {}
    for h1, els in parts.items():
        ti = topic_of(h1)
        if ti is None:
            if h1.startswith(GUIDE): guide = render(els, None)
            else: raise SystemExit('unmatched chapter: ' + h1)
        else: per[ti] = render(els, ti)
    return guide, per

# The writer's own working notes in the owner's later editions (Dec 2026): "Not checked against a source (model answers): ...",
# "from memory", "checked against my memory of ...". Students see a plain line telling them what to check instead.
_GENERIC = re.compile(r'<p>(?:<strong>)?Not checked against a source[^<]*?(?:</strong>)?[^<]*?(?:standard reference knowledge|line by line)[^<]*</p>')
_NOTHING = re.compile(r'<p>(?:<strong>)?Not checked against a source(?: \([^)<]*\))?:(?:</strong>)?\s*nothing;[^<]*</p>')
TIDY = [(r'<p><strong>Not checked against a source \(solved set\):</strong> the passages were written for these notes; ', '<p class="note">The practice passages were written for these notes; '),
        (r'(?:<strong>)?Not checked against a source(?: \([^)<]*\))?:(?:</strong>)?', 'Check these points in a standard textbook or the official source before you quote them:'),
        (r'is quoted from memory in the standard form of words', 'is given in its standard form of words'),
        (r'; the year is from memory', ''), (r',? (?:stated|quoted|given) from memory', ''), (r' (?:is|are) (?:given |stated |quoted )?from memory', ' should be checked'),
        (r' as we recall them', ''), (r',? stated (in broad terms|in outline) from memory', r' stated \1'), (r'\(from memory of the public-domain texts', '(paraphrased from the public-domain texts'), (r' paraphrased from memory of', ' paraphrased from'),
        (r' \(checked against my memory of the 1841 text, not against a printed copy\)', ''),
        (r'(follows [^.;<]{0,80}?) from memory', r'\1'), (r' (?:quoted|recalled) from memory(?:, not checked figures)?', '')]
def tidy_author(h):
    h = _GENERIC.sub('<p class="note">Before the exam, check the key dates, figures and references in these model answers against a standard textbook or the official source.</p>', h)
    h = _NOTHING.sub('', h)
    for a, b in TIDY: h = re.sub(a, b, h)
    return h

def notes_only(out, guide_too=True):
    """--notes-only: the owner sent new notes but not the MCQ file; keep the questions already in the data file."""
    d = json.load(open(out, encoding='utf-8'))
    guide, nt = notes()
    old = [len(t['notes']) for t in d['topics']]
    for i, t in enumerate(d['topics']):
        if nt.get(i): t['notes'] = nt[i]
    if guide_too and guide: d['guide'] = guide
    json.dump(d, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(os.path.basename(out), 'notes updated:', ', '.join(f"{a // 1000}k→{len(t['notes']) // 1000}k" for a, t in zip(old, d['topics'])))

def main():
    if '--notes-only' in sys.argv: return notes_only(OUT)
    qs, (guide, nt) = mcqs(), notes()
    topics = []
    for i, (h, name, paper) in enumerate(TOPICS):
        items = []
        for q in qs[i]:
            q.update(QFIX.get(q['q'], {}))
            ex, seen = [], set()      # 'Why' + 'Other options', without a sentence said twice
            for sent in re.split(r'(?<=[.!?])\s+', q['why'] + ' ' + q['other']):
                k = sent.strip().lower()
                if k and k not in seen: seen.add(k); ex.append(sent.strip())
            ex = ' '.join(ex)
            it = {'q': q['q'], 'o': q['o'], 'a': q['a'], 'ex': ex}
            if q['src']: it['src'] = src_label(q['src'])
            items.append(it)
        topics.append({'name': name, 'paper': paper, 'notes': nt.get(i, ''), 'qs': items})
    json.dump({'subject': SUBJECT, 'guide': guide, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('polsci:', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics), '; guide', len(guide or '') // 1000, 'k')

if __name__ == '__main__':
    main()
