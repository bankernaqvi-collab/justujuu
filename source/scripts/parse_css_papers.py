"""CSS past papers 2016-2026 (FPSC Competitive Examination), all subjects.

Input: source/inputs/csspapers/all.pdf (a compilation the owner sent, Dec 2026; git-ignored).
Output: source/assets/files/css-papers/<subject-slug>-<year>.pdf (one clean file per paper) and
        source/data/css_papers.json (groups, subjects, years, file, pages).

Only the FPSC question paper is kept (owner's instruction): the compiler's cover pages, adverts,
website footers, added headings and link annotations are removed, and blank pages are dropped.
Pages that carried such text are re-drawn as images with that text painted out.
"""
import json, os, re, subprocess, sys, tempfile, io
import pdfplumber, pymupdf   # pip install pymupdf fonttools pdfplumber
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INP = os.path.join(ROOT, 'source', 'inputs', 'csspapers', 'all.pdf')
OUTD = os.path.join(ROOT, 'source', 'assets', 'files', 'css-papers')
OUTJ = os.path.join(ROOT, 'source', 'data', 'css_papers.json')

GROUPS = [
 ('Compulsory subjects', ['English Essay', 'English (Precis and Composition)', 'General Science and Ability', 'Current Affairs', 'Pakistan Affairs', 'Islamic Studies', 'Comparative Study of Major Religions']),
 ('Optional Group I', ['Accountancy and Auditing', 'Economics', 'Computer Science', 'Political Science', 'International Relations']),
 ('Optional Group II', ['Physics', 'Chemistry', 'Applied Mathematics', 'Pure Mathematics', 'Statistics', 'Geology']),
 ('Optional Group III', ['Business Administration', 'Public Administration', 'Governance and Public Policies', 'Town Planning and Urban Management']),
 ('Optional Group IV', ['History of Pakistan and India', 'Islamic History and Culture', 'British History', 'European History', 'History of USA']),
 ('Optional Group V', ['Gender Studies', 'Environmental Sciences', 'Agriculture and Forestry', 'Botany', 'Zoology', 'English Literature', 'Urdu Literature']),
 ('Optional Group VI', ['Law', 'Constitutional Law', 'International Law', 'Muslim Law and Jurisprudence', 'Mercantile Law', 'Criminology', 'Philosophy']),
 ('Optional Group VII', ['Journalism and Mass Communication', 'Psychology', 'Geography', 'Sociology', 'Anthropology', 'Punjabi', 'Sindhi', 'Pashto', 'Balochi', 'Persian', 'Arabic']),
]
ORDER = [s for _, ss in GROUPS for s in ss]   # same order as the compilation's contents page

# papers filed under the wrong year in the compilation (checked against the paper's own heading)
WRONG_YEAR = {('Political Science', '2025')}   # is the 2024 Paper II again; 2025 is not in the compilation

# Papers left out because the copy in the compilation carries another website's logo or stamp inside the photo or as an
# overlay (owner, 11 Dec 2026: "with logos drop"; the owner will send clean copies). Found by colour, photographed pages
# and full-page overlay images, then checked by eye. Add a clean copy under inputs/csspapers/clean/<slug>-<year>.pdf.
LOGO = {
 'English (Precis and Composition)': ['2026'],
 'General Science and Ability': ['2026'],
 'Current Affairs': ['2026'],
 'Pakistan Affairs': ['2026'],
 'Islamic Studies': ['2026'],
 'Comparative Study of Major Religions': ['2024'],
 'Accountancy and Auditing': ['2024', '2026'],
 'Economics': ['2026'],
 'Computer Science': ['2025', '2026'],
 'Political Science': ['2024', '2026'],
 'International Relations': ['2026'],
 'Physics': ['2024', '2025', '2026'],
 'Chemistry': ['2024', '2025', '2026'],
 'Applied Mathematics': ['2024', '2025', '2026'],
 'Pure Mathematics': ['2024', '2025', '2026'],
 'Statistics': ['2024', '2025', '2026'],
 'Geology': ['2024', '2025', '2026'],
 'Business Administration': ['2024', '2025', '2026'],
 'Public Administration': ['2024', '2025', '2026'],
 'Governance and Public Policies': ['2025', '2026'],
 'Town Planning and Urban Management': ['2024', '2025', '2026'],
 'History of Pakistan and India': ['2025', '2026'],
 'Islamic History and Culture': ['2025', '2026'],
 'British History': ['2024', '2025', '2026'],
 'European History': ['2025', '2026'],
 'History of USA': ['2026'],
 'Gender Studies': ['2026'],
 'Environmental Sciences': ['2026'],
 'Agriculture and Forestry': ['2025', '2026'],
 'Botany': ['2024', '2025', '2026'],
 'Zoology': ['2024', '2025', '2026'],
 'English Literature': ['2025', '2026'],
 'Urdu Literature': ['2024', '2025', '2026'],
 'Constitutional Law': ['2025', '2026'],
 'International Law': ['2025', '2026'],
 'Muslim Law and Jurisprudence': ['2025', '2026'],
 'Mercantile Law': ['2024', '2025', '2026'],
 'Criminology': ['2026'],
 'Philosophy': ['2025', '2026'],
 'Journalism and Mass Communication': ['2026'],
 'Psychology': ['2026'],
 'Geography': ['2025', '2026'],
 'Sociology': ['2024', '2025', '2026'],
 'Anthropology': ['2024', '2025', '2026'],
 'Punjabi': ['2024', '2025', '2026'],
 'Sindhi': ['2021', '2024', '2025', '2026'],
 'Pashto': ['2025', '2026'],
 'Balochi': ['2025', '2026'],
 'Persian': ['2021'],
 'Arabic': ['2022']
}

def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

AD_TEXT = ("Do you want the Solved CSS Past Papers Booklet? With both Objective (MCQ's) and Subjective answered from the year 2016 "
           "to the last one? Visit our website (CSSAspirants.Pk) or call us at 0336 0535622 and get Solved CSS Past Papers Booklet "
           "at your home address with FREE delivery!")
AD_VOCAB = set(re.findall(r"[a-z0-9']+", AD_TEXT.lower()))
UNWANTED = re.compile(r'cssaspirants|0336\s?0535622|csshub|legalversity|world\s?times|^CSS .+ Past Paper \d{4}$|Solved CSS Past Papers', re.I)

def is_unwanted(line):
    if UNWANTED.search(line): return True
    ws = re.findall(r"[a-z0-9']+", line.lower())
    return len(ws) >= 2 and sum(w in AD_VOCAB for w in ws) / len(ws) >= 0.85 and any(w in ('solved', 'booklet', 'delivery', 'subjective', 'objective', 'website') for w in ws)

def lines_of(page):
    rows = {}
    for w in page.extract_words(keep_blank_chars=False, use_text_flow=True):
        k = round(w['top'] / 3)
        r = rows.setdefault(k, {'text': [], 'top': w['top'], 'bottom': w['bottom']})
        r['text'].append(w['text']); r['top'] = min(r['top'], w['top']); r['bottom'] = max(r['bottom'], w['bottom'])
    return [dict(r, text=' '.join(r['text'])) for _, r in sorted(rows.items())]

def ink(img):
    g = img.convert('L').point(lambda v: 255 if v < 215 else 0)
    return sum(g.histogram()[255:]) / (img.width * img.height)

def render(i, dpi, tmp):
    base = os.path.join(tmp, f'r{i}')
    subprocess.run(['pdftoppm', '-r', str(dpi), '-f', str(i + 1), '-l', str(i + 1), '-singlefile', '-png', INP, base], check=True)
    im = Image.open(base + '.png'); im.load(); os.remove(base + '.png'); return im

REMOVED = []
DROPPED = []

def main():
    os.makedirs(OUTD, exist_ok=True)
    src = pymupdf.open(INP)
    plumb = pdfplumber.open(INP)
    n = len(plumb.pages)
    # 1. covers: the LAST "Subject:/Year:" pair on the page is the real one (later covers reuse an old template)
    covers = []
    for i in range(1, n):
        t = plumb.pages[i].extract_text() or ''
        if 'Subject:' in t and 'CSS Past Papers' in t:
            covers.append((i, re.findall(r'Year:\s*(\d{4})', t)[-1]))
    # 2. subject of each cover: the contents page gives each subject's first page (1-based), in ORDER
    toc = plumb.pages[0].extract_text()
    starts = []
    for name in ORDER:
        key = {'English (Precis and Composition)': 'English Precis and Composition', 'General Science and Ability': 'General Science & Ability'}.get(name, name).replace(' and ', r' (?:and|&) ')
        m = re.search(key + r'\s+(\d+)', toc)
        assert m, name
        starts.append((int(m.group(1)) - 1, name))
    starts.sort()
    tmp = tempfile.mkdtemp()
    out = {}
    report = {'papers': 0, 'pages kept': 0, 'blank dropped': 0, 'cleaned': 0, 'emptied by cleaning': 0}
    for k, (ci, year) in enumerate(covers):
        subj = [s for p, s in starts if p <= ci][-1]
        if (subj, year) in WRONG_YEAR or year in LOGO.get(subj, ()): continue
        end = covers[k + 1][0] if k + 1 < len(covers) else n
        pdf = pymupdf.open()
        kept = 0
        for i in range(ci + 1, end):
            lines = lines_of(plumb.pages[i])
            flag = [is_unwanted(l['text']) for l in lines]
            for j in range(1, len(lines)):   # short tails of an advert ("the last one?", "FREE delivery!")
                ws = re.findall(r"[a-z0-9']+", lines[j]['text'].lower())
                if not flag[j] and flag[j - 1] and lines[j]['top'] - lines[j - 1]['bottom'] < 30 and ws and all(w in AD_VOCAB for w in ws):
                    flag[j] = True
            bad = []
            for j, l in enumerate(lines):   # paint from just above the advert (its dotted rule) without touching the paper's last line
                if flag[j]:
                    prev = max([lines[q]['bottom'] for q in range(j) if not flag[q]] or [0])
                    bad.append(dict(l, top=max(l['top'] - 24, prev + 2) + 16))
            if bad:
                dpi = 170
                im = render(i, dpi, tmp).convert('RGB')
                sc = dpi / 72
                from PIL import ImageDraw
                d = ImageDraw.Draw(im)
                for l in bad:
                    d.rectangle([0, (l['top'] - 16) * sc, im.width, (l['bottom'] + 4) * sc], fill='white')
                report['cleaned'] += 1
                REMOVED.extend(f'{subj} {year} p{i+1}: {l["text"]}' for l in bad)
                if ink(im.resize((im.width // 8, im.height // 8))) < 0.002:
                    report['emptied by cleaning'] += 1; DROPPED.append((subj, year, i + 1, 'only adverts')); continue
                buf = io.BytesIO(); im.save(buf, 'JPEG', quality=72)
                r = src[i].rect
                pdf.new_page(width=r.width, height=r.height).insert_image(r, stream=buf.getvalue())
            else:
                v = ink(render(i, 36, tmp))
                if v < 0.0015:
                    report['blank dropped'] += 1; DROPPED.append((subj, year, i + 1, round(v, 4))); continue
                pdf.insert_pdf(src, from_page=i, to_page=i, links=False, annots=False)   # no links to other websites
            kept += 1
        if not kept: print('WARNING: empty paper', subj, year); continue
        fn = f'{slug(subj)}-{year}.pdf'
        pdf.subset_fonts()     # the compilation embeds whole fonts in every paper: keep only the letters used
        pdf.set_metadata({'title': f'CSS {year}: {subj}', 'producer': '', 'creator': ''})
        pdf.save(os.path.join(OUTD, fn), garbage=4, deflate=True, clean=True); pdf.close()
        out.setdefault(subj, {})[year] = {'file': fn, 'pages': kept}
        report['papers'] += 1; report['pages kept'] += kept
    # clean copies sent later by the owner: inputs/csspapers/clean/<subject-slug>-<year>.pdf
    cdir = os.path.join(os.path.dirname(INP), 'clean')
    names = {slug(x): x for x in ORDER}
    for f in sorted(os.listdir(cdir)) if os.path.isdir(cdir) else []:
        m = re.match(r'(.+)-(\d{4})\.pdf$', f)
        if not m or m.group(1) not in names: print('WARNING: clean copy not matched to a subject:', f); continue
        doc = pymupdf.open(os.path.join(cdir, f))
        for k in reversed(range(len(doc))):   # near-empty pages ("Page 4 of 4" only)
            pm = doc[k].get_pixmap(dpi=36)
            if len(doc) > 1 and ink(Image.frombytes('RGB', (pm.width, pm.height), pm.samples)) < 0.0015: doc.delete_page(k)
        doc.subset_fonts()
        doc.set_metadata({'title': f'CSS {m.group(2)}: {names[m.group(1)]}', 'producer': '', 'creator': ''})
        out.setdefault(names[m.group(1)], {})[m.group(2)] = {'file': f, 'pages': len(doc)}
        doc.save(os.path.join(OUTD, f), garbage=4, deflate=True, clean=True); doc.close()
        report['clean copies'] = report.get('clean copies', 0) + 1
    data = {'groups': [{'name': g, 'subjects': [{'name': s, 'slug': slug(s), 'years': dict(sorted(out.get(s, {}).items()))} for s in ss]} for g, ss in GROUPS]}
    json.dump(data, open(OUTJ, 'w'), indent=1)
    print('css papers:', report)
    for d in DROPPED: print('  blank page dropped:', *d)
    open(os.path.join(tempfile.gettempdir(), 'css_removed.txt'), 'w').write('\n'.join(REMOVED))

if __name__ == '__main__':
    main()
