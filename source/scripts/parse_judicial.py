"""Judicial and legal exams (owner, 23 Dec 2026: "add this to the judicial / legal corner, list the exams like Civil Judge
Punjab, Civil Judge KP, then all the syllabus and the MCQ bank").

Reads the owner's three files in source/inputs/judicial/ (git-ignored):
  notes.docx   "Judicial Examinations: Complete Consolidated Notes" (13 parts, about 1.9 million words): six volumes of
               topic notes (228 topics), 54 law-by-law exam packages (notes in chapters, past papers with model answers,
               MCQs), and three mock examinations with model answers.
  bank.xlsx    "All MCQs and Past Questions Bank": 4,867 MCQs (an earlier bank of 970 on topics D01-D97 + one bank per
               law) and 620 past and practice written questions.
  syllabi.docx "Judicial Service: Syllabi & Past Papers" (KP, Sindh, Balochistan, ICT, AJ&K, GB), with KPPSC's own scans
               of the KP Civil Judge papers 2017-2026.
Writes source/data/judicial.json (books, MCQ topics, written questions) and the KPPSC scans as one PDF per year in
source/assets/files/judicial-papers/. The exam list and syllabi (our words) are in judicial_exams.py.

The notes file is too large for pandoc in one go, so it is cut into its 13 parts first (cache in inputs/judicial/cache).
Cleaning: the notes often point to the owner's working files (companion "deep notes" D01-D97, .docx/.xlsx files, a
workbook) that students do not have; those references are removed (phrases, then whole sentences, then empty blocks and
footnotes). The MCQ part of each law package is not used: the same questions come from bank.xlsx.
"""
import os, re, json, zipfile, subprocess, collections, html as H
from bs4 import BeautifulSoup
from lxml import etree
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INP = os.path.join(ROOT, 'inputs', 'judicial')
CACHE = os.path.join(INP, 'cache')
OUT = os.path.join(ROOT, 'data', 'judicial.json')
PDFDIR = os.path.join(ROOT, 'assets', 'files', 'judicial-papers')
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'


def slug(s, n=70):
    s = re.sub(r'[^a-z0-9]+', '-', H.unescape(s).lower().replace('&', ' and ')).strip('-')
    return s[:n].rstrip('-')


# ---------------------------------------------------------------- 1. cut the notes into parts and convert them
def parts():
    os.makedirs(CACHE, exist_ok=True)
    have = sorted(f for f in os.listdir(CACHE) if re.match(r'p\d\d\.html$', f))
    if len(have) == 14:
        return [os.path.join(CACHE, f) for f in have]
    src = os.path.join(INP, 'notes.docx')
    z = zipfile.ZipFile(src)
    styles = etree.fromstring(z.read('word/styles.xml'))
    sty = {s.get(W + 'styleId'): (s.find(W + 'name').get(W + 'val') if s.find(W + 'name') is not None else '') for s in styles.iter(W + 'style')}
    tree = etree.fromstring(z.read('word/document.xml'))
    body = tree.find(W + 'body')
    kids = list(body)
    sect = kids[-1] if kids[-1].tag == W + 'sectPr' else None
    cuts = [i for i, k in enumerate(kids) if k.tag == W + 'p' and k.find(W + 'pPr/' + W + 'pStyle') is not None
            and sty.get(k.find(W + 'pPr/' + W + 'pStyle').get(W + 'val')) == 'Heading 1']
    bounds = cuts + [len(kids) - (1 if sect is not None else 0)]
    names = z.namelist()
    out = []
    for n, (a, b) in enumerate(zip(bounds, bounds[1:])):
        for k in list(body): body.remove(k)
        for k in kids[a:b]: body.append(k)
        if sect is not None: body.append(sect)
        data = etree.tostring(tree, xml_declaration=True, encoding='UTF-8', standalone=True)
        dp = os.path.join(CACHE, f'p{n:02d}.docx')
        with zipfile.ZipFile(dp, 'w', zipfile.ZIP_DEFLATED) as zo:
            for nm in names: zo.writestr(nm, data if nm == 'word/document.xml' else z.read(nm))
        hp = dp[:-5] + '.html'
        subprocess.run(['pandoc', dp, '-f', 'docx', '-t', 'html5', '--wrap=none', '-o', hp], check=True)
        os.remove(dp)
        out.append(hp)
    return out


# ---------------------------------------------------------------- 2. cleaning the references to the owner's files
REF = r'D\d{2}'
BAD = re.compile(r'\b' + REF + r'\b|deep note|deep folder|companion note|tabular companion|\.xlsx|\.docx|\bworkbook\b|sources folder|\bExcel\b|project’s sources', re.I)
SUBS = [
    # the later rent-law package points to topic notes of its own series
    (re.compile(r'\(see Topic 110\)'), '(see the Sindh rent law, Law 47)'),
    (re.compile(r'Topic 110 of this series'), 'the Sindh rent law notes (Law 47)'),
    # second QA, 24 Dec 2026: an author's note on how a quotation was written
    (re.compile(r'; its exact wording is stated here from memory and was not checked against an official source\.'), '; check its exact wording in an official text before quoting it.'),
    # any bracket that names a D-note or a file
    (re.compile(r'\s*\([^()]*?(?:\b' + REF + r'\b|deep note|companion note|\.xlsx|\.docx|workbook)[^()]*\)', re.I), ''),
    # "as summarised in the companion note D18, section 3", "both as cited in D18"
    (re.compile(r',?\s*(?:both\s+)?(?:as |which (?:is )?)?(?:summarised|quoted|cited|reproduced|stated|given|listed|set out|described)\s+(?:in|from|by)\s+(?:the\s+)?(?:companion\s+|deep\s+|tabular\s+)?(?:notes?\s+)?' + REF + r'(?:’s|\'s)?(?:\s+(?:deep|companion)\s+note)?(?:,?\s+(?:section|s\.|part|chapter|para)\s+[\w.()]+)?(?:,?\s+and\s+' + REF + r'(?:,?\s+section\s+[\w.]+)?)*', re.I), ''),
    (re.compile(r';\s*(?:see\s+|and\s+|cf\.\s+)?(?:also\s+)?(?:the\s+)?(?:companion\s+|deep\s+)?(?:notes?\s+)?' + REF + r'(?:’s|\'s)?(?:,?\s+(?:section|part)\s+[\w.]+)?(?=\s*[.;]|\s*$)', re.I), ''),
    (re.compile(r',?\s*(?:per|see|following|adapting|expanding|abridged from)\s+' + REF + r'(?:’s|\'s)?(?:\s+(?:model|pattern|outline|summary))?', re.I), ''),
]
# Author's working notes left in the text (QA, 23 Dec 2026): sentences about how the notes were written ("the table is my own",
# "my inference", "not stated in the package", "from memory of the Indian Act") are dropped. Model judgments written in the first
# person ("I have heard the arguments") are not touched.
META = re.compile(r"\b(?:is|are) (?:my|our) own\b(?! knowledge)|^\W*My own\b|\bmy (?:own )?(?:inference|summary|reading|arrangement|additions?|statement|grouping|note|comment|correction|comparison)\b"
                  r"|\bnot (?:text )?(?:stated )?(?:from|in) (?:the|either) (?:\w+ )?packages?\b|\bthe (?:\w+ )?packages? do(?:es)? not (?:discuss|say|state|give)\b"
                  r"|\bI have not been able to\b|\bfrom memory of\b|\bthe sources give no authority\b", re.I)
SENT = re.compile(r'(?<=[.!?…])(\s+|(?=<sup))(?=(?:<[^>]+>)*\s*[A-Z“"(‘\'0-9])')
TAIL = re.compile(r'(?:\s|<sup>.*?</sup>|<a [^>]*class="footnote-ref"[^>]*>.*?</a>)*$', re.S)


def clean_str(s, cell=False):
    if not cell and META.search(re.sub(r'<[^>]+>', '', s)):
        bits = re.split(r'(?<=[.!?])\s+(?=(?:<[^>]+>)*[A-Z“"(‘])', s)
        s = ' '.join(b for b in bits if not META.search(re.sub(r'<[^>]+>', '', b)))
        if not BAD.search(s): return re.sub(r'[ \t]{2,}', ' ', s).strip()
    if not BAD.search(s): return s
    for rx, rep in SUBS: s = rx.sub(rep, s)
    if BAD.search(s):
        if cell:
            s = re.sub(r'\b(?:in |per |see |the )?' + REF + r'(?:’s|\'s)?(?: (?:deep|companion) note)?\b:?', '', s)
            s = re.sub(r'(?:the )?(?:companion|deep) notes?', '', s, flags=re.I)
        else:
            bits = re.split(r'(?<=[.!?])\s+(?=(?:<[^>]+>)*[A-Z“"(‘])', s)
            s = ' '.join(b for b in bits if not BAD.search(re.sub(r'<[^>]+>', '', b)))
    s = re.sub(r'\s+([,.;:])', r'\1', s)
    s = re.sub(r'\(\s*\)|\[\s*\]', '', s)
    s = re.sub(r'[ \t]{2,}', ' ', s).strip()
    s = re.sub(r'^[,;:]\s*', '', s)
    return s


def words(soup_el):
    return len(re.sub(r'\s+', ' ', soup_el.get_text(' ')).split())


def clean_tree(box):
    n = 0
    for el in box.find_all(['p', 'td', 'th', 'li', 'dt', 'dd', 'figcaption', 'h3', 'h4', 'h5', 'h6']):
        if el.name == 'li' and el.find(['p', 'ul', 'ol', 'table']): continue
        if el.name in ('td', 'th') and el.find(['p', 'ul', 'ol']): continue
        s = el.decode_contents()
        if not BAD.search(s) and not META.search(re.sub(r'<[^>]+>', '', s)): continue
        cell = el.name in ('td', 'th') or el.find_parent(['td', 'th']) is not None
        t = clean_str(s, cell)
        n += 1
        if not re.sub(r'<[^>]+>|\s|[.,;:]', '', re.sub(r'<sup>.*?</sup>|<a [^>]*footnote-ref[^>]*>.*?</a>', '', t, flags=re.S)) and not cell:
            el.decompose(); continue
        el.clear()
        el.append(BeautifulSoup(t, 'html.parser'))
    for el in box.find_all(['li', 'ul', 'ol', 'blockquote']):
        if not el.get_text(strip=True) and not el.find(['img', 'table']): el.decompose()
    return n



# Citations the notes themselves flagged as doubtful ("as commonly cited", "check before quoting", "not in a verified
# table"), QA of 23 Dec 2026. CITE_OK: confirmed by search (e.g. PLD 1984 SC 289 Siddique Khan v Abdul Shakur Khan; PLD 2006 SC 432
# Niaz v Abdul Sattar; PLD 2023 SC 265 FIA v Syed Hamid Ali Shah; 1994 SCMR 798 State v Asif Ali Zardari; AIR 1962 SC 779 B.K. Mondal) or well-known landmarks; the author's hedge is removed. CITE_UNCONFIRMED: the hedge is replaced by
# "(citation not confirmed)" at the first mention in a page. Move a citation to CITE_OK once it has been checked.
CITE_OK = ['1991 SCMR 2063', 'AIR 1970 SC 1955', 'AIR 1962 SC 779', 'PLD 1986 SC 360', 'PLD 2007 SC 302', 'PLD 1984 SC 289', 'PLD 1967 SC 97', 'PLD 2004 SC 219', 'PLD 1997 Lah 301', 'PLD 2000 FSC 1', 'PLD 1994 SC 693', 'PLD 2006 SC 432', 'PLD 2021 SC 488', 'AIR 1961 SC 1698', 'AIR 2005 SC 3820', 'PLD 2019 SC 64', 'PLD 2016 SC 17', 'PLD 1989 SC 633', 'AIR 1965 SC 942', 'PLD 2020 SC 61', 'PLD 1997 Lahore 301', 'PLD 2016 SC 581', 'PLD 2005 Lahore 470', 'PLD 2018 SC 595', 'PLD 2007 SC 539', 'PLD 2023 SC 265', '1994 SCMR 798', 'AIR 1940 PC 176', 'PLD 2019 SC 527', 'AIR 1978 SC 1675', 'PLD 2010 SC 661', 'PLD 2016 SC 769', '2016 SCMR 1931', 'PLD 2024 SC 1152', '2017 SCMR 2022']
CITE_UNCONFIRMED = ['PLD 1963 SC 163', '1997 SCMR 1508', 'PLD 1991 SC 546', 'AIR 1942 Bom 302', 'PLD 2019 Sindh 363', 'PLD 1990 SC 1', 'AIR 1964 SC 1563', 'AIR 1975 SC 1674', '1993 SCMR 1718', '2024 SCMR 1596', 'PLD 2022 Lahore 559', '2024 SCMR 985', 'PLD 1956 FC 43', '2012 SCMR 1137', '2024 SCMR 775', '2019 SCMR 2004', '2024 SCMR 1408', '2006 SCMR 276', '1993 SCMR 187', '1997 SCMR 304', '2003 SCMR 862', '1987 MLD 1536', 'PLD 2003 SC 704', 'PLD 1981 SC 246', 'PLD 2007 SC 31', 'PLD 2014 SC 241', '2016 SCMR 2057', 'PLD 1999 SC 1063', 'AIR 1957 SC 637', '2025 SCMR 1679', 'PLD 1989 SC 347', 'PLD 2009 SC 427', 'PLD 2001 SC 607', '2022 SCMR 1950', '2024 PCr.LJ 937', 'PLD 2022 SC 253', 'PLD 2024 SC 838', '2000 SCMR 122', 'PLD 2024 SC 273', 'PLD 2013 SC 401', '2018 SCMR 71', '2015 SCMR 1002', '2021 SCMR 363', '2024 SCMR 1437', '2020 SCMR 1422', '1995 SCMR 1345', '2018 SCMR 1328', '2018 SCMR 1444', 'PLD 2010 SC 691', '2021 SCMR 468', '2010 SCMR 1925', '2018 YLR 329', 'PLD 2011 SC 799', '2025 SCMR 1099', 'PLD 2002 SC 687', 'PLD 1969 SC 89', 'PLD 1985 SC 62', 'PLD 2011 SC 554']
HEDGE = re.compile(r",?\s*as commonly (?:cited|quoted)(?: in the textbooks)?(?:;\s*check (?:the report|it|them) before quoting)?"
                   r"|\s*\((?:principle and phrase )?as (?:commonly )?cited[^()]{0,30}?\)"
                   r"|,\s*as cited(?=[).;,])"
                   r"|;?\s*check (?:the report|the citations?|it|them|the reported judgment|this decision)(?: before (?:quoting|relying on it|stating[^.;]{0,40}))(?: them)?"
                   r"|,?\s*(?:but )?(?:that case |it )?is not in a verified (?:case-law )?table"
                   r"|,?\s*not in a verified (?:case-law )?table"
                   r"|\s*\(\u201ccheck the citations\u201d\)|,\s*which itself marks the holding \u201ccheck before quoting\u201d"
                   r"|,\s*but mark the citation \u201ccheck\u201d: treat it as unverified", re.I)

GRID_MARK = re.compile(r'\s*\|?\s*(?:</strong>)?\s*<br/>\s*[=+]{6,}\s*<br/>\s*')
def _cell_parts(x):
    x = re.sub(r'</?strong>', '', x).strip()
    return re.sub(r'^<p>|</p>$', '', x.strip()).strip()
def fix_grid(html, stats):
    """A few tables in the notes kept a markdown grid line (=====+) in their first row, so the header and the first
    data row were run together in one or two cells. Rebuild a proper header row and first row from them."""
    def one(m):
        t = m.group(0)
        if not re.search(r'[=]{6,}\+', t): return t
        fr = re.search(r'<tr>(.*?)</tr>', t, re.S)
        cells = re.findall(r'<t[dh]>(.*?)</t[dh]>', fr.group(1), re.S)
        heads, data = [], []
        for c in cells:
            if re.search(r'[=]{6,}\+', c):
                before, after = GRID_MARK.split(c, 1) if GRID_MARK.search(c) else (c, '')
                heads += [_cell_parts(h) for h in re.sub(r'</?strong>', '', before).split('|') if _cell_parts(h)]
                parts = [_cell_parts(d) for d in re.sub(r'</?strong>', '', after).split(' | ' if ' | ' in after else '|')]
                while parts and not re.sub(r'<[^>]+>|\s|\|', '', parts[-1]): parts.pop()
                data += [p.rstrip(' |') for p in parts]
            else:
                h = re.search(r'<h1>(.*?)</h1>', c, re.S)
                if h:
                    heads.append(_cell_parts(h.group(1))); data.append(_cell_parts(re.sub(r'<h1>.*?</h1>', '', c, flags=re.S)))
                else:
                    data.append(_cell_parts(c))
        if not heads or len(heads) != len(data):
            stats['grid_skip'] += 1; return t
        n = len(heads)
        rows = []
        for r in re.findall(r'<tr>(.*?)</tr>', t[fr.end():], re.S):
            cs = re.findall(r'<t[dh]>.*?</t[dh]>', r, re.S)
            if not cs: continue
            while len(cs) > n and re.fullmatch(r'<td>\s*</td>', cs[-1]): cs.pop()
            rows.append('<tr>' + ''.join(cs) + '</tr>')
        stats['grid_fixed'] += 1
        return ('<table><thead><tr>' + ''.join('<th>%s</th>' % h for h in heads) + '</tr></thead><tbody><tr>'
                + ''.join('<td>%s</td>' % d for d in data) + '</tr>' + ''.join(rows) + '</tbody></table>')
    html = re.sub(r'<table>.*?</table>', one, html, flags=re.S)
    # one-row grid tables had been turned into summary boxes: make them tables again
    html = re.sub(r'<div class="sumbox">((?:(?!</div>).)*?[=]{6,}\+.*?)</div>',
                  lambda m: one(re.match(r'.*', '<table><tbody><tr><td>' + m.group(1) + '</td></tr></tbody></table>', re.S)), html, flags=re.S)
    # stray markdown bold: **text** -> <strong>; a short paragraph opened with a lone ** -> bold paragraph
    html = re.sub(r'\*\*([^*<>]{1,200}?)\*\*', r'<strong>\1</strong>', html)
    html = re.sub(r'<p>\*\*([^*<]{1,120})</p>', r'<p><strong>\1</strong></p>', html)
    stats['stray_bold_left'] += html.count('**')
    html = re.sub(r'<p>#{2,4} ([^<]{1,160})</p>', r'<h3>\1</h3>', html)
    html = re.sub(r'<br/>\s*#{2,4} ([^<]{1,160})</p>', r'</p><h3>\1</h3>', html)
    html = re.sub(r'\\([*\[\]_#|])', r'\1', html)
    return html.replace('**', '')

def cite_hedges(html):
    """Remove the author's citation hedges; tag each unconfirmed flagged citation once per page."""
    h = HEDGE.sub('', html)
    for c in CITE_UNCONFIRMED:
        pat = re.escape(c).replace('\\ ', r'\s+')
        m = re.search(pat + r'(?!\s*\(citation not confirmed\)|; citation not confirmed)', h)
        if m: h = h[:m.end()] + ('; citation not confirmed' if h[m.end():m.end()+1] == ')' else ' (citation not confirmed)') + h[m.end():]
    return h


# ---------------------------------------------------------------- 3. one page of notes
def render(els, shift, fns, stats):
    box = BeautifulSoup('<div></div>', 'html.parser').div
    for el in els: box.append(el)
    for hr in box.find_all('hr'): hr.decompose()
    stats['cleaned'] += clean_tree(box)
    # stray markdown heading marks
    for p in box.find_all('p'):
        t = p.get_text()
        m = re.match(r'\s*#{2,4}\s+(.*)', t)
        if m:
            p.name = f'h{max(2, 3 - shift + 1) if shift else 3}'; p.string = m.group(1).strip()
    # one-cell tables are boxes
    for tb in box.find_all('table'):
        cells = tb.find_all(['td', 'th'])
        if len(cells) == 1:
            d = BeautifulSoup('<div class="sumbox"></div>', 'html.parser').div
            for c in list(cells[0].contents): d.append(c)
            tb.replace_with(d)
    for tb in box.find_all('table'):
        for cg in tb.find_all('colgroup'): cg.decompose()
    for tag in box.find_all(True):
        keep = ('class',) if tag.name == 'div' else ()
        if tag.name == 'a': keep = ('href', 'class')
        for a in list(tag.attrs):
            if a not in keep: del tag[a]
    for c in box.find_all(['td', 'th', 'li']):
        ps = c.find_all('p', recursive=False)
        if len(ps) == 1 and len([x for x in c.contents if str(x).strip()]) == 1: ps[0].unwrap()
    # headings move up so the page title is h1
    for lv in range(2, 7):
        for hh in box.find_all(f'h{lv}'):
            hh.name = f'h{max(2, min(6, lv - shift))}'
    toc = []
    for hh in box.find_all('h2'):
        t = hh.get_text(' ', strip=True)
        if not t: hh.decompose(); continue
        a = slug(t, 60) or f's{len(toc)}'
        while any(a == x for x, _ in toc): a += '-'
        hh['id'] = a; toc.append((a, t))
    # footnotes, numbered per page; empty ones (only a file reference) go
    n, out_notes = 0, []
    for a in box.find_all('a', class_='footnote-ref'):
        fid = (a.get('href') or '').lstrip('#')
        body = fns.get(fid, '')
        if not re.sub(r'<[^>]+>|\s', '', body):
            a.decompose(); stats['fn_dropped'] += 1; continue
        n += 1
        sup = BeautifulSoup(f'<sup><a href="#fn{n}" id="fr{n}">{n}</a></sup>', 'html.parser')
        a.replace_with(sup)
        out_notes.append(f'<li id="fn{n}">{re.sub(r"^<p>(.*)</p>$", r"\1", body, flags=re.S)} <a href="#fr{n}" aria-label="Back">↩</a></li>')
    s = str(box)[5:-6]
    s = re.sub(r'<p>\s*</p>', '', s)
    s = re.sub(r'\s*\([^()<>]*?\b' + REF + r'\b[^()<>]*\)', '', s)   # a bracket split by tags above
    if len(toc) > 3:
        s = '<nav class="toc"><b>On this page</b><ol>' + ''.join(f'<li><a href="#{a}">{H.escape(t)}</a></li>' for a, t in toc) + '</ol></nav>' + s
    if out_notes:
        s += '<h2 id="sources">Sources and notes</h2><ol class="fns">' + ''.join(out_notes) + '</ol>'
    stats['refs_left'] += len(BAD.findall(re.sub(r'<[^>]+>', ' ', s)))
    s2 = cite_hedges(fix_grid(s, stats)); stats['cite_hedges'] += s != s2
    s2 = re.sub(r'\(see Topic 110\)', '(see the Sindh rent law, Law 47)', s2).replace('Topic 110 of this series', 'the Sindh rent law notes (Law 47)').replace('; its exact wording is stated here from memory and was not checked against an official source.', '; check its exact wording in an official text before quoting it.')
    return s2


def segs(els, tag):
    """Split a flat list of elements at headings <tag>: returns (preface, [(heading, [elements])])."""
    pre, out = [], []
    for el in els:
        if getattr(el, 'name', None) == tag:
            out.append((el, [])); continue
        if not getattr(el, 'name', None): continue
        (out[-1][1] if out else pre).append(el)
    return pre, out


def nwords(els): return sum(words(e) for e in els)


def load(hp):
    soup = BeautifulSoup(open(hp, encoding='utf-8').read(), 'html.parser')
    fns = {}
    sec = soup.find(['section', 'aside'], class_='footnotes')
    if sec:
        for li in sec.find_all('li'):
            for a in li.find_all('a', class_='footnote-back'): a.decompose()
            b = BeautifulSoup('<div></div>', 'html.parser').div
            for c in list(li.contents): b.append(c)
            clean_tree(b)
            fns[li.get('id')] = b.decode_contents().strip()
        sec.decompose()
    for hh in soup.find_all(['h2', 'h3', 'h4', 'h5']):   # the notes' own 'Footnotes' headings (the notes move to each page's foot)
        if re.fullmatch(r'\s*(Footnotes|Notes)\s*', hh.get_text()): hh.decompose()
    body = soup.body or soup
    return [c for c in body.children if getattr(c, 'name', None)], fns


def title_of(h): return re.sub(r'\s+', ' ', h.get_text(' ', strip=True))


# ---------------------------------------------------------------- 4. books
def build_books(stats):
    files = parts()
    books = []
    used = set()
    def uslug(b, s):
        s = s or 'page'
        k = s; i = 2
        while (b, k) in used: k = f'{s}-{i}'; i += 1
        used.add((b, k)); return k
    for i, hp in enumerate(files):
        if i == 0: continue
        els, fns = load(hp)
        h1 = next((e for e in els if e.name == 'h1'), None)
        h1t = title_of(h1) if h1 else ''
        els = [e for e in els if e is not h1]
        if 1 <= i <= 6:   # topic notes
            m = re.match(r'Part \d+\. Judicial Exam Topic Notes, Volume (\d): (.*)', h1t)
            vol, name = m.group(1), m.group(2)
            bslug = 'judicial-notes-' + slug(re.sub(r'\(.*?\)', '', name), 50)
            b = {'slug': bslug, 'kind': 'topics', 'vol': int(vol), 'title': f'Judicial Exams: {name}', 'short': re.sub(r'\s*\(.*?\)', '', name),
                 'intro': f'Topic notes for the Civil Judge, Additional District & Sessions Judge and other judicial and legal exams: {name}. Each topic starts from the basic idea, then gives the law, the case law and the views of the courts, and ends with exam preparation.', 'chapters': []}
            _, ss = segs(els, 'h2')
            for hh, body in ss:
                t = title_of(hh)
                sub = ''
                if body and body[0].name == 'p' and '|' in body[0].get_text() and len(body[0].get_text()) < 260:
                    sub = re.sub(r'\s+', ' ', body[0].get_text(' ', strip=True)); body = body[1:]
                b['chapters'].append({'slug': uslug(bslug, slug(t)), 'title': t, 'sub': sub, 'html': render(body, 1, fns, stats)})
            books.append(b)
        elif 7 <= i <= 12:   # law-by-law packages
            _, ss = segs(els, 'h2')
            for hh, body in ss:
                t = title_of(hh)
                short = re.sub(r':\s*Complete Exam Package\s*$', '', t)
                bslug = 'judicial-law-' + slug(short, 50)
                b = {'slug': bslug, 'kind': 'law', 'title': t, 'short': short, 'chapters': [], 'past_words': 0,
                     'intro': f'{short}: the whole law for the judicial and legal exams, chapter by chapter: the text of the sections most often examined, commentary, checked case law, the past-paper questions on each chapter and model answers.'}
                pre, chs = segs(body, 'h3')
                for ch, cb in chs:
                    ct = title_of(ch)
                    if re.match(r'PART I:', ct, re.I): continue
                    if re.match(r'PART III', ct, re.I): continue   # MCQs: from bank.xlsx
                    if re.match(r'PART II', ct, re.I):
                        ipre, papers = segs(cb, 'h4')
                        chunk, cw, first = [], 0, True
                        def flush(chunk, first):
                            names = [title_of(p) for p, _ in chunk]
                            rng = names[0] if len(names) == 1 else f'{names[0]} to {names[-1]}'
                            els2 = (ipre if first else [])
                            for p, pb in chunk: els2 = els2 + [p] + pb
                            b['chapters'].append({'slug': uslug(bslug, 'past-papers-' + slug(rng, 50)), 'title': f'Past papers with model answers: {rng}', 'sub': 'Questions from the collected papers, each with a model answer outline', 'html': render(els2, 2, fns, stats), 'past': True})
                        for p, pb in papers:
                            w = nwords(pb) + 5
                            if chunk and cw + w > 9000:
                                flush(chunk, first); first = False; chunk, cw = [], 0
                            chunk.append((p, pb)); cw += w
                            b['past_words'] += w
                        if chunk: flush(chunk, first)
                        continue
                    if re.match(r'How to use this package', ct, re.I):
                        ct = 'About this law: what the package covers and where the text comes from'
                    b['chapters'].append({'slug': uslug(bslug, slug(re.sub(r'^Chapter (\d+)\.', r'chapter \1', ct))), 'title': ct, 'sub': '', 'html': render(cb, 2, fns, stats)})
                books.append(b)
        elif i == 13:   # mocks
            b = {'slug': 'judicial-mock-examinations', 'kind': 'mock', 'title': 'Judicial Exams: Mock Papers with Model Answers', 'short': 'Mock papers with model answers',
                 'intro': 'Full mock examinations for the KP and Sindh Civil Judge exams: the question papers first, then a model answer for every question, paper by paper. Sit a paper in three hours before you read its answers.', 'chapters': []}
            _, ss = segs(els, 'h2')
            for hh, body in ss:
                t = title_of(hh)
                if 'Question Papers' in t:
                    b['chapters'].append({'slug': uslug(b['slug'], slug(t)), 'title': t, 'sub': 'All papers of the mock; time yourself, three hours a paper', 'html': render(body, 1, fns, stats)})
                else:
                    pre, ps = segs(body, 'h3')
                    base = re.sub(r':\s*Model Answers', '', t)
                    for k, (p, pb) in enumerate(ps):
                        pt = title_of(p)
                        b['chapters'].append({'slug': uslug(b['slug'], slug(f'{base} answers {pt}')), 'title': f'{base}, model answers: {pt}', 'sub': '', 'html': render((pre if k == 0 else []) + pb, 2, fns, stats)})
            books.append(b)
    return books



# ---------------------------------------------------------------- 4b. law packages sent later (inputs/judicial/extra/*.docx)
# Same layout as the packages in notes.docx but one level up: Heading 1 = the law ("…: Complete Exam Package", its first line
# says "Law NN of the law-by-law series"), Heading 2 = About / Part I / chapters / Part II model answers / Part III MCQs.
# Unlike notes.docx these files carry their MCQs in Part III (numbered questions, options as a lettered list, an answer key
# table after each set), so the MCQs are read from the file. First file: Police Order 2002 (Law 55) and Punjab Rented
# Premises Act 2009 (Law 56), owner, 24 Dec 2026.
EXTRA = os.path.join(INP, 'extra')
def extra_packages(stats):
    books, topics = [], []
    if not os.path.isdir(EXTRA): return books, topics
    for fn in sorted(f for f in os.listdir(EXTRA) if f.endswith('.docx')):
        src = os.path.join(EXTRA, fn)
        hp = os.path.join(CACHE, 'extra-' + fn[:-5] + '.html')
        if not os.path.exists(hp) or os.path.getmtime(hp) < os.path.getmtime(src):
            subprocess.run(['pandoc', src, '-f', 'docx', '-t', 'html5', '--wrap=none', '-o', hp], check=True)
        els, fns = load(hp)
        pre, pk = segs(els, 'h1')
        for h1, body in pk:
            t = title_of(h1)
            if not re.search(r'Complete Exam Package', t): continue
            short = re.sub(r':\s*Complete Exam Package\s*$', '', t)
            lead = body[0].get_text(' ', strip=True) if body and body[0].name == 'p' else ''
            m = re.match(r'Law (\d+) of the law-by-law series', lead)
            assert m, (fn, t, lead[:80])
            n = int(m.group(1))
            bslug = 'judicial-law-' + slug(short, 50)
            b = {'slug': bslug, 'kind': 'law', 'title': t, 'short': short, 'chapters': [], 'past_words': 0,
                 'intro': f'{short}: the whole law for the judicial and legal exams, chapter by chapter: the text of the sections most often examined, commentary, checked case law, practice questions and model answers.'}
            used = set()
            def uslug(x):
                k, i = x or 'page', 2
                while k in used: k = f'{x}-{i}'; i += 1
                used.add(k); return k
            tp = {'n': n, 'name': short, 'book': bslug, 'qs': []}
            _, chs = segs(body, 'h2')
            for ch, cb in chs:
                ct = title_of(ch)
                if re.match(r'PART I:', ct, re.I): continue
                if re.match(r'PART III', ct, re.I):
                    tp['qs'] = extra_mcqs(cb, short, stats); continue
                if re.match(r'PART II', ct, re.I):
                    b['chapters'].append({'slug': uslug('practice-questions-with-model-answers'), 'title': 'Practice questions with model answers',
                                          'sub': 'Exam-style questions on every chapter, each with a model answer outline', 'html': render(cb, 2, fns, stats)})
                    continue
                if re.match(r'How to use this package', ct, re.I):
                    ct = 'About this law: what the package covers and where the text comes from'
                b['chapters'].append({'slug': uslug(slug(re.sub(r'^Chapter (\d+)\.', r'chapter \1', ct))), 'title': ct, 'sub': '', 'html': render(cb, 1, fns, stats)})
            assert tp['qs'], (fn, short)
            books.append(b); topics.append(tp)
    return books, topics


def extra_mcqs(els, law, stats):
    out, sub, cur, keys = [], '', None, {}
    for el in els:
        if el.name == 'h3': sub = title_of(el); continue
        if el.name == 'p':
            tx = el.get_text(' ', strip=True)
            m = re.match(r'(\d+)\.\s+(.*)', tx, re.S)
            if m and el.find('strong') is not None and el.find('strong').get_text(strip=True) == m.group(1) + '.':
                cur = {'k': int(m.group(1)), 'q': re.sub(r'\s+', ' ', m.group(2)).strip(), 'sub': sub}
                continue
        if el.name == 'ol' and cur is not None and 'q' in cur and 'o' not in cur:
            cur['o'] = [re.sub(r'\s+', ' ', li.get_text(' ', strip=True)) for li in el.find_all('li', recursive=False)]
            out.append(cur); cur = None; continue
        if el.name == 'table':
            for tr in el.find_all('tr'):
                td = [c.get_text(' ', strip=True) for c in tr.find_all('td')]
                if len(td) == 3 and td[0].isdigit():
                    mm = re.fullmatch(r'\(([a-d])\)', td[1]); assert mm, td
                    keys[int(td[0])] = ('abcd'.index(mm.group(1)), td[2])
    res = []
    for x in out:
        assert len(x['o']) == 4 and x['k'] in keys, (law, x['k'])
        a, ex = keys.pop(x['k'])
        q = {'q': x['q'], 'o': x['o'], 'a': a, 'sub': x['sub']}
        if ex: q['ex'] = clean_str(ex)
        fx = JFIX_X.get((q['q'], q['o'][a]))
        if fx:
            JUSED_X.add((q['q'], q['o'][a]))
            ws = list(fx['w']); assert len(ws) == 3 and fx.get('na', q['o'][a]) not in ws, fx
            q['o'] = [q['o'][a] if i == a else ws.pop(0) for i in range(4)]
            if fx.get('na'): q['o'][a] = fx['na']
            if fx.get('ex'): q['ex'] = fx['ex']
            stats['mcq_extra_fixed'] += 1
        res.append(q)
    assert not keys, (law, sorted(keys))
    stats['mcq_extra'] += len(res)
    return res

# ---------------------------------------------------------------- 5. MCQs and written questions
D_MAP = {  # earlier bank topics D01-D97 -> law number (names that match a law bank's topic are mapped automatically)
    'D03': 3, 'D08': 13, 'D11': 2, 'D29': 3, 'D35': 1, 'D46': 6,
    'D17': 54, 'D32': 0, 'D38': 18, 'D41': 5, 'D44': 11, 'D49': 46, 'D50': 25, 'D51': 20, 'D58': 54, 'D60': 19, 'D62': 9,
    'D66': 2, 'D73': 54, 'D74': 54, 'D75': 54, 'D79': 48, 'D83': 13, 'D84': 8, 'D89': 1, 'D95': 23, 'D96': 3, 'D97': 54,
}


# Hand fixes to the MCQ bank (QA from 23 Dec 2026): source/data/judicial_fixes.json, a list of
# {"q": stem as in bank.xlsx, "a": right answer as in bank.xlsx, then any of "w": [three new wrong options], "na": new right answer,
#  "nq": new stem, "ex": new explanation, "drop": true}. Wrong options are rewritten mainly so that the right answer is not the
# longest option (it was in 69% of the bank). The parser warns about any fix that matches nothing.
_JF = os.path.join(os.path.dirname(OUT), 'judicial_fixes.json')
JFIX = {}
for _f in (json.load(open(_JF, encoding='utf-8')) if os.path.exists(_JF) else []):
    assert (_f['q'], _f['a']) not in JFIX, _f['q']
    JFIX[(_f['q'], _f['a'])] = _f
JUSED = set()
# fixes for the MCQs of the later packages (inputs/judicial/extra), same format, keyed by stem + answer as in the file
_JFX = os.path.join(os.path.dirname(OUT), 'judicial_fixes_extra.json')
JFIX_X = {(f['q'], f['a']): f for f in (json.load(open(_JFX, encoding='utf-8')) if os.path.exists(_JFX) else [])}
JUSED_X = set()


def mcqs(books, stats):
    wb = openpyxl.load_workbook(os.path.join(INP, 'bank.xlsx'), read_only=True)
    rows = list(wb['MCQ Bank'].iter_rows(values_only=True))[1:]
    laws = [b for b in books if b['kind'] == 'law']
    assert len(laws) == 54, len(laws)
    name_to_law = collections.defaultdict(set)
    for r in rows:
        m = re.match(r'Law (\d+):', r[1])
        if m: name_to_law[re.sub(r'^.*?· ', '', r[2])].add(int(m.group(1)))
    topics = {n: {'n': n, 'name': laws[n - 1]['short'], 'book': laws[n - 1]['slug'], 'qs': []} for n in range(1, 55)}
    topics[0] = {'n': 0, 'name': 'English, General Knowledge and Everyday Science for Judicial Exams', 'book': None, 'qs': []}
    seen = set()
    for r in rows:
        src, top, q, A, B, C, D, ans, ex = r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9]
        m = re.match(r'Law (\d+):', src)
        if m: n = int(m.group(1))
        else:
            code = top.split(' ·')[0]
            nm = top.split('· ', 1)[1]
            n = D_MAP.get(code)
            if n is None:
                c = name_to_law.get(nm)
                assert c and len(c) == 1, (code, nm, c)
                n = next(iter(c))
        o = [str(x).strip() for x in (A, B, C, D)]
        a = 'ABCD'.index(ans.strip())
        q = re.sub(r'\s+', ' ', str(q)).strip()
        key = (q.lower(), o[a].lower())
        if key in seen or (n, q.lower()) in seen: stats['mcq_dup'] += 1; continue   # second QA (24 Dec 2026): same stem in one law = a repeat
        if len({x.lower() for x in o}) < 4: stats['mcq_sameopt'] += 1; continue
        seen.add(key); seen.add((n, q.lower()))
        qq = {'q': q, 'o': o, 'a': a}
        if ex: qq['ex'] = clean_str(re.sub(r'\s+', ' ', str(ex)).strip())
        fx = JFIX.get((q, o[a]))
        if fx:
            JUSED.add((q, o[a]))
            if fx.get('drop'): stats['mcq_fix_drop'] += 1; continue
            if fx.get('w'):
                ws = list(fx['w']); assert len(ws) == 3 and fx.get('na', o[a]) not in ws, fx
                qq['o'] = [o[a] if i == a else ws.pop(0) for i in range(4)]
            if fx.get('na'): qq['o'][a] = fx['na']
            if fx.get('nq'): qq['q'] = fx['nq']
            if fx.get('ex'): qq['ex'] = fx['ex']
            stats['mcq_fixed'] += 1
        # an answer that alone ends in a bracketed legal reference, e.g. "(s.53)" or "(Art.129 QSO)", gives itself away:
        # the reference moves to the start of the explanation
        _o = qq['o']; _a = qq['a']
        _m = re.search(r'\s*\(((?:s|ss|Art|Arts|O|r|rr|Order|Section|Article|Explanation|proviso)\b[^()]{0,40})\)\s*$', _o[_a])
        if _m and not any('(' in x for i, x in enumerate(_o) if i != _a) and len(_o[_a][:_m.start()]) > 8:
            _o[_a] = _o[_a][:_m.start()]
            qq['ex'] = f"({_m.group(1)}) " + qq.get('ex', '')
            stats['mcq_ref_moved'] += 1
        sub = re.sub(r'^[A-Za-z]+-[AB] · ', '', top) if m else top.split('· ', 1)[1]
        if re.match(r'.*Bare text', sub): sub = 'The text of the law'
        qq['sub'] = sub
        topics[n]['qs'].append(qq)
    stats['mcq'] = sum(len(t['qs']) for t in topics.values())
    for k in JFIX:
        if k not in JUSED: print('JUDICIAL FIX WARNING: matched nothing:', k[0][:90])
    rows = list(wb['Past and Practice Qs'].iter_rows(values_only=True))[1:]
    written, seen = [], set()
    for r in rows:
        src, qn, paper, origin, q, chap = r[1], r[2], r[3], r[4], r[5], r[6]
        m = re.match(r'Law (\d+):', src or '')
        q = re.sub(r'\s+', ' ', str(q)).strip()
        k = (paper, q.lower())
        if k in seen: continue
        seen.add(k)
        written.append({'law': int(m.group(1)) if m else 0, 'paper': str(paper).strip(), 'origin': str(origin).strip(), 'q': q, 'chapters': str(chap or '').strip()})
    return [topics[n] for n in list(range(1, 55)) + [0]], written


# ---------------------------------------------------------------- 6. KPPSC scans of the KP Civil Judge papers
def scans():
    z = zipfile.ZipFile(os.path.join(INP, 'syllabi.docx'))
    rels = etree.fromstring(z.read('word/_rels/document.xml.rels'))
    rid = {r.get('Id'): r.get('Target') for r in rels}
    doc = etree.fromstring(z.read('word/document.xml'))
    year, out = None, collections.OrderedDict()
    for p in doc.iter(W + 'p'):
        t = ''.join(x.text or '' for x in p.iter(W + 't'))
        m = re.match(r'Civil Judge past papers\s*\|\s*(\d{4})', t)
        if m: year = m.group(1); out[year] = []; continue
        if re.match(r'\d+ Sindh', t): year = None
        if year:
            for bl in p.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}blip'):
                r = bl.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                out[year].append('word/' + rid[r])
    import img2pdf
    os.makedirs(PDFDIR, exist_ok=True)
    res = {}
    for y, imgs in out.items():
        fn = f'kp-civil-judge-{y}.pdf'
        path = os.path.join(PDFDIR, fn)
        if not os.path.exists(path):
            data = [z.read(i) for i in imgs]
            with open(path, 'wb') as f:
                f.write(img2pdf.convert(data, title=f'KPPSC Civil Judge / Judicial Magistrate examination {y}', author='Khyber Pakhtunkhwa Public Service Commission', creator='', producer=''))
        res[y] = {'file': f'assets/files/judicial-papers/{fn}', 'pages': len(imgs), 'kb': os.path.getsize(path) // 1024}
    return res


def gap_practice():
    """Section 7 of the syllabi file: practice prompts written for exams with no public past paper."""
    z = zipfile.ZipFile(os.path.join(INP, 'syllabi.docx'))
    doc = etree.fromstring(z.read('word/document.xml'))
    on, cur, out = False, None, collections.OrderedDict()
    for p in doc.iter(W + 'p'):
        t = re.sub(r'\s+', ' ', ''.join(x.text or '' for x in p.iter(W + 't'))).strip()
        if not t: continue
        if re.match(r'7 Additional practice', t): on = True; continue
        if not on: continue
        if t.startswith('End of collection'): break
        if ' | ' in t and len(t) < 90: cur = t; out[cur] = []; continue
        if cur: out[cur].append(re.sub(r'^\d+\.\s*', '', t))
    return out


if __name__ == '__main__':
    st = collections.Counter()
    books = build_books(st)
    topics, written = mcqs(books, st)
    xb, xt = extra_packages(st)
    have = {t['n'] for t in topics}
    for t in xt: assert t['n'] not in have, t['n']
    books += xb
    topics = topics[:-1] + sorted(xt, key=lambda t: t['n']) + topics[-1:]
    st['mcq'] += st['mcq_extra']
    for k in JFIX_X:
        if k not in JUSED_X: print('JUDICIAL FIX WARNING (extra): matched nothing:', k[0][:90])
    sc = scans()
    gp = gap_practice()
    json.dump({'books': books, 'topics': topics, 'written': written, 'kp_scans': sc, 'gap_practice': gp}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
    print('books', len(books), 'chapters', sum(len(b['chapters']) for b in books), 'MCQs', st['mcq'], 'written', len(written), 'scans', {y: v['pages'] for y, v in sc.items()})
    print(dict(st))
    print('json MB', os.path.getsize(OUT) // 1048576)
