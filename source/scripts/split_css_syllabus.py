"""Split FPSC's "Syllabus for CE-2016 and onwards" (owner's copy, inputs/csssyllabus/syllabus.pdf)
into one PDF per CSS subject: source/assets/files/css-syllabus/<slug>.pdf, plus the scheme and the whole file.
Pages come from the PDF's own index (printed page N = PDF page N + 3). Writes source/data/css_syllabus.json.
Slugs match css_papers.json so subject pages can link their syllabus."""
import json, os, re, sys
import pymupdf as fitz
ROOT = os.path.join(os.path.dirname(__file__), '..')
INP = os.path.join(ROOT, 'inputs', 'csssyllabus', 'syllabus.pdf')
OUT = os.path.join(ROOT, 'assets', 'files', 'css-syllabus')
OFF = 3
NAMES = {'Environmental Science': 'Environmental Sciences', 'OR Comparative Study of Major Religions (For non Muslims)': 'Comparative Study of Major Religions',
         'Revised Scheme of CSS Competitive Examination': 'Scheme of the examination'}
def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

src = fitz.open(INP)
rows, cur = [], None
for ln in (l.strip() for i in (1, 2) for l in src[i].get_text().split('\n')):
    if re.fullmatch(r'\d+\.', ln): cur = []
    elif cur is not None and (m := re.fullmatch(r'(\d+)(?:-(\d+))?', ln)):
        rows.append((' '.join(cur), m[1], m[2])); cur = None
    elif cur is not None: cur.append(ln)
os.makedirs(OUT, exist_ok=True)
out = {}
def save(doc, path):
    doc.set_metadata({'title': '', 'author': '', 'subject': '', 'keywords': '', 'creator': '', 'producer': ''})
    doc.save(path, garbage=4, deflate=True)
for raw, a, b in rows:
    name = re.sub(r'\s+', ' ', raw).strip().replace(' & ', ' and ')
    name = NAMES.get(name, name)
    a, b = int(a), int(b or a)
    s = 'scheme' if name.startswith('Scheme') else slug(name)
    d = fitz.open(); d.insert_pdf(src, from_page=a - 1 + OFF, to_page=b - 1 + OFF)
    save(d, os.path.join(OUT, s + '.pdf'))
    out[s] = {'name': name, 'file': s + '.pdf', 'pages': b - a + 1}
d = fitz.open(); d.insert_pdf(src); save(d, os.path.join(OUT, 'fpsc-css-syllabus-ce-2016.pdf'))
json.dump({'updated': '7 July 2015', 'full': 'fpsc-css-syllabus-ce-2016.pdf', 'subjects': out}, open(os.path.join(ROOT, 'data', 'css_syllabus.json'), 'w'), indent=1, ensure_ascii=False)
assert len(out) == 53, len(out)
print('css syllabus:', len(out), 'files,', sum(v['pages'] for v in out.values()), 'pages')
