"""Pakistan's economy in numbers, FY2025-26 against FY2024-25, from the owner's statistics sheet
(inputs/econstats/stats.docx, "Pakistan Economic Statistics", dated 10 November 2026, with official sources).
Writes source/data/econ_stats.json: {date, intro, parts: [{title, sections: [{title, cols, rows, refs, notes}]}], sources}.
build.py turns it into pakistan-economy-statistics.html and the highlighted boxes that link to it.

Checked 17 Dec 2026 against the cited releases: the Finance Division's Monthly Economic Update of October 2026 gives the same
current account (-$391m, revised from the SBP's first -$139m), remittances, trade, LSM and reserves. Its FDI figure, $1,790.7m,
is the SBP's FY2025 FDI outflow, not FY2026 net FDI: the SBP's own summary gives net FDI $1,636.8m for FY2026 (provisional),
so FIX below uses the SBP figure and source [12].
Run: python3 -I source/scripts/parse_econstats.py"""
import os, re, json, html, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
INP = os.path.join(HERE, '..', 'inputs', 'econstats', 'stats.docx')
OUT = os.path.join(HERE, '..', 'data', 'econ_stats.json')

PART_FIX = {'Remittances Trade and External Accounts': 'Remittances, Trade and External Accounts'}
FIRST_PART = 'Growth, Output and Prices'
# (section title, indicator) -> new values / note
FIX = {
    ('Annual Balance of Payments', 'Net foreign direct investment in Pakistan (US$ million)'):
        {'vals': ['1,636.8', '2,477.3'], 'refs': [12],
         'note': 'Net FDI is the State Bank’s figure (provisional): it fell 34 percent, as inflows dropped to $3.57 billion and outflows rose to $1.93 billion.'},
}
EXTRA_NOTES = {
    'Annual Balance of Payments': 'The current account deficit was first reported by the State Bank at $139 million in July 2026; the revised figure is $391 million.',
}
EXTRA_SOURCES = {12: {'text': 'State Bank of Pakistan. Summary of Foreign Investment in Pakistan, FY2025 and FY2026 (provisional). Direct investment: inflow, outflow and net.',
                      'url': 'https://www.sbp.org.pk/assets/document/NetinflowSummary.pdf'}}


def text(s):
    s = re.sub(r'<br\s*/?>', ' ', s)
    s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def main():
    h = subprocess.run(['pandoc', '-t', 'html', INP], capture_output=True, text=True, check=True).stdout
    toks = re.findall(r'<(h1|h2|p|table)\b[^>]*>(.*?)</\1>', h, re.S)
    date, intro, parts, sources = '', [], [], {}
    part = sec = None
    in_refs = False
    for tag, body in toks:
        t = text(body)
        if tag == 'h1':
            if t.lower() == 'references': in_refs = True; continue
            part = {'title': PART_FIX.get(t, t), 'sections': []}; parts.append(part); sec = None
        elif tag == 'h2':
            if part is None: part = {'title': FIRST_PART, 'sections': []}; parts.append(part)
            sec = {'title': t, 'cols': [], 'rows': [], 'refs': [], 'notes': []}; part['sections'].append(sec)
        elif tag == 'table':
            heads = [text(x) for x in re.findall(r'<th[^>]*>(.*?)</th>', body, re.S)]
            sec['cols'] = [re.sub(r'^Financial Year ', 'FY', c).replace(' At 30 June', ' (30 June)') for c in heads]
            for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', body, re.S):
                cells = [text(x) for x in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
                if cells: sec['rows'].append(cells)
        elif tag == 'p':
            if in_refs:
                m = re.match(r'\[(\d+)\]\s*(.*)', t)
                if m:
                    url = re.search(r'href="(https?://[^"]+)"', body)
                    sources[int(m.group(1))] = {'text': re.sub(r'\s*Official (PDF|workbook|chapter PDF)\s*$', '', m.group(2)).strip(),
                                                'url': url.group(1) if url else ''}
                continue
            if t.startswith('Date:'): date = t[5:].strip(); continue
            if re.match(r'References? \[', t):
                sec['refs'] = [int(x) for x in re.findall(r'\[(\d+)\]', t)]; continue
            if sec is None: intro.append(t)
            else: sec['notes'].append(t)
    for p in parts:
        for s in p['sections']:
            for r in s['rows']:
                f = FIX.get((s['title'], r[0]))
                if f:
                    r[1:] = f['vals']; s['refs'] = sorted(set(s['refs'] + f['refs'])); s['notes'].append(f['note'])
            if s['title'] in EXTRA_NOTES: s['notes'].append(EXTRA_NOTES[s['title']])
    for (st, ind) in FIX:
        assert any(r[0] == ind for p in parts for s in p['sections'] if s['title'] == st for r in s['rows']), ('FIX matches nothing', st, ind)
    sources.update(EXTRA_SOURCES)
    out = {'date': date, 'intro': intro, 'parts': parts, 'sources': {str(k): v for k, v in sorted(sources.items())}}
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('econ_stats:', len(parts), 'parts,', sum(len(p['sections']) for p in parts), 'tables,',
          sum(len(s['rows']) for p in parts for s in p['sections']), 'rows,', len(sources), 'sources; date', date)


if __name__ == '__main__':
    main()
