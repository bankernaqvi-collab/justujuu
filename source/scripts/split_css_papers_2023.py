"""Second source for CSS past papers (owner, 11 Dec 2026): inputs/csspapers/2023-2026.pdf, a compilation of FPSC's own
2023-2026 question papers (229 papers; its contents pages list "Subject [Paper N] | year  start page").
Every paper in it is a clean FPSC PDF (text, no logos or stamps; checked by colour, overlay images, web addresses and
the year in each paper's heading). For each subject and year that parse_css_papers.py does not already produce from
the main compilation, this writes inputs/csspapers/clean/<subject-slug>-<year>.pdf (Paper 1 then Paper 2), which
parse_css_papers.py then adds. Run this first, then parse_css_papers.py."""
import json, os, re, sys
import pymupdf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import parse_css_papers as C

INP = os.path.join(os.path.dirname(C.INP), '2023-2026.pdf')
OUT = os.path.join(os.path.dirname(C.INP), 'clean')

def norm(s): return re.sub(r'[^a-z]', '', re.sub(r'\b(and|paper\s*\d)\b', '', s.lower().replace('&', ' ')))

def main():
    os.makedirs(OUT, exist_ok=True)
    src = pymupdf.open(INP)
    toc = ''.join(src[i].get_text() for i in range(1, 8))
    items = [(m.group(1).strip(), m.group(2), int(m.group(3))) for m in re.finditer(r'^\s*(.+?)\s*\|\s*(\d{4})\s*\n?\s*(\d+)\s*$', toc, re.M)]
    if len(items) < 200:   # layout-mode fallback
        import subprocess
        t = subprocess.run(['pdftotext', '-layout', '-f', '2', '-l', '7', INP, '-'], capture_output=True, text=True).stdout
        items = [(m.group(1), m.group(2), int(m.group(3))) for m in (re.match(r'\s*(.+?)\s*\|\s*(\d{4})\s+(\d+)\s*$', l) for l in t.splitlines()) if m]
    names = {norm(n): n for n in C.ORDER}; names[norm('Environmental Science')] = 'Environmental Sciences'
    have = json.load(open(C.OUTJ))
    have = {(s['name'], y) for g in have['groups'] for s in g['subjects'] for y, v in s['years'].items() }
    starts = [i[2] for i in items] + [len(src) + 1]
    parts = {}
    for k, (n, y, st) in enumerate(items):
        subj = names[norm(n)]
        if (subj, y) in have: continue
        num = int((re.search(r'Paper\s*(\d)', n) or [0, 1])[1])
        parts.setdefault((subj, y), []).append((num, st - 1, starts[k + 1] - 2))
    for (subj, y), ps in sorted(parts.items()):
        doc = pymupdf.open()
        for _, a, b in sorted(ps): doc.insert_pdf(src, from_page=a, to_page=b, links=False, annots=False)
        doc.set_toc([]); doc.save(os.path.join(OUT, f'{C.slug(subj)}-{y}.pdf'), garbage=4, deflate=True)
    print('clean copies written:', len(parts))

if __name__ == '__main__':
    main()
