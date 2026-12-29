#!/usr/bin/env python3
"""MDCAT notes (owner's five Word files, git-ignored source/inputs/mdcat/) -> source/data/mdcat.json + figures.
   python3 source/scripts/parse_mdcat.py   (needs pandoc and pillow)"""
import re, json, os, subprocess, html, sys, shutil
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
INP = os.path.join(ROOT, 'inputs', 'mdcat'); IMG = os.path.join(ROOT, 'assets', 'img', 'mdcat'); TMP = '/tmp/mdcat_media'
FILES = [('Biology', 'Biology'), ('Chemistry', 'Chemistry'), ('Physics', 'Physics'), ('English', 'English'), ('Logical Reasoning', 'Logical_Reasoning')]
SUP = str.maketrans('0123456789+-−=()nixabcdefghjklmoprstuvwyz', '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁼⁽⁾ⁿⁱˣᵃᵇᶜᵈᵉᶠᵍʰʲᵏˡᵐᵒᵖʳˢᵗᵘᵛʷʸᶻ')
SUB = str.maketrans('0123456789+-−=()aeioruvxhklmnpst', '₀₁₂₃₄₅₆₇₈₉₊₋₋₌₍₎ₐₑᵢₒᵣᵤᵥₓₕₖₗₘₙₚₛₜ')
def plain(h):
    """HTML -> text; sub/superscripts become Unicode where every character exists."""
    def su(m):
        t = html.unescape(re.sub('<[^>]+>', '', m.group(1))); u = t.translate(SUP)
        return u if all(ord(c) in SUP or c == ' ' for c in t) else '^(' + t + ')'
    def sb(m):
        t = html.unescape(re.sub('<[^>]+>', '', m.group(1)))
        return t.translate(SUB) if all(ord(c) in SUB for c in t) else t
    h = re.sub(r'<sup>(.*?)</sup>', su, h); h = re.sub(r'<sub>(.*?)</sub>', sb, h)
    return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', h))).strip()
def figures(h, subj, warn):
    def f(m):
        src = re.search(r'src="([^"]+)"', m.group(0)).group(1)
        name = subj.lower().replace(' ', '-') + '-' + re.sub(r'\D', '', os.path.basename(src)) + '.webp'
        im = Image.open(src).convert('RGB')
        if im.width > 1000: im = im.resize((1000, round(im.height * 1000 / im.width)), Image.LANCZOS)
        os.makedirs(IMG, exist_ok=True); im.save(os.path.join(IMG, name), 'WEBP', quality=82, method=6)
        return f'<img src="@UP@assets/img/mdcat/{name}" width="{im.width}" height="{im.height}" loading="lazy" alt="@ALT@">'
    h = re.sub(r'<img [^>]*?/?>', f, h)
    # picture paragraph followed by its caption
    def cap(m):
        c = m.group(2) or ''; t = plain(c)
        if c and len(t) < 330: return f'<figure class="mdfig">{m.group(1).replace("@ALT@", html.escape(t[:180], quote=True))}<figcaption>{re.sub("^<p>|</p>$", "", c.strip())}</figcaption></figure>'
        return f'<figure class="mdfig">{m.group(1).replace("@ALT@", subj + " diagram")}</figure>{c}'
    h = re.sub(r'<p>(<img [^>]+>)</p>\s*(<p>.*?</p>)?', cap, h, flags=re.S)
    return h.replace('@ALT@', subj + ' diagram')
def body(h, subj, warn):
    h = re.sub(r'<colgroup>.*?</colgroup>', '', h, flags=re.S)
    h = re.sub(r' class="(odd|even|header)"', '', h); h = re.sub(r' id="[^"]*"', '', h)
    h = h.replace('<span dir="rtl">', '<span dir="rtl" lang="ur">')
    h = re.sub(r'<li><p>(.*?)</p></li>', r'<li>\1</li>', h, flags=re.S)
    return figures(h, subj, warn).strip()
def mcqs(h, where, warn):
    a, _, b = h.partition('Answers</h3>')
    qs = []
    a = re.sub(r'<h3[^>]*>[^<]*$', '', a)
    for m in re.finditer(r'<p><strong>(\d+)\.\s*(.*?)</strong>(.*?)</p>(.*?)(?=<p><strong>\d+\.|\Z)', a, re.S):
        n = int(m.group(1)); stem = m.group(2) + m.group(3); rest = m.group(4)
        k = rest.find('<blockquote>'); extra = rest[:k] if k > 0 else ''
        opts = [plain(x) for x in re.split(r'<strong>\s*[A-E]\s*</strong>', re.sub(r'</p>\s*<p>', ' ', rest[k:]))[1:]]
        qs.append({'n': n, 'q': plain(stem + ' ' + extra), 'o': opts, 'raw': extra})
    ans = {}
    for m in re.finditer(r'<p><strong>(\d+)\.\s*([A-E])\b\.?\s*(.*?)</strong>(.*?)</p>', b, re.S):
        ans[int(m.group(1))] = (m.group(2), plain(m.group(3) + m.group(4)))
    out = []
    for q in qs:
        if q['n'] not in ans: warn(f'{where} Q{q["n"]}: no answer'); continue
        L, ex = ans[q['n']]
        if len(q['o']) < 4 or len(set(q['o'])) < len(q['o']) or ord(L) - 65 >= len(q['o']) or not q['q']: warn(f'{where} Q{q["n"]}: options {q["o"]}'); continue
        out.append({'q': q['q'], 'o': q['o'], 'a': ord(L) - 65, 'ex': ex[:1].upper() + ex[1:] if re.match(r'[a-z]{2,}[ ,:]|a (?!=)', ex) and not re.match(r'(cos|sin|tan|log|ln|mv|emf|mgh) ', ex) else ex})
    if len(out) != len(ans): warn(f'{where}: {len(out)} of {len(ans)}')
    return out
def main():
    W = []; warn = lambda s: (W.append(s), print('WARN', s)); D = []
    for subj, f in FILES:
        src = os.path.join(INP, f'MDCAT_{f}_Notes.docx'); med = os.path.join(TMP, f)
        shutil.rmtree(med, ignore_errors=True)
        h = subprocess.run(['pandoc', src, '-t', 'html', '--wrap=none', '--extract-media=' + med], capture_output=True, text=True, check=True).stdout
        parts = re.split(r'<h1 [^>]*>(.*?)</h1>', h)
        units = []; quick = ''
        for t, x in zip(parts[1::2], parts[2::2]):
            t = plain(t)
            if t.startswith('Quick revision'): quick = body(x, subj, warn); continue
            m = re.match(r'(\d+)\.\s*(.*)', t); num = int(m.group(1)); name = m.group(2)
            out = re.search(r'<p>[^<]*unit \d+ · ([^<]*)</p>', x)
            x = re.sub(r'<p>[^<]*unit \d+ · [^<]*</p>', '', x, count=1)
            i = re.search(r'<h2[^>]*>MCQs</h2>', x)
            qs = mcqs(x[i.end():], f'{subj} {num}', warn)
            notes = body(x[:i.start()], subj, warn)
            if subj == 'English' and num == 1:   # comprehension questions carry their passage (tests shuffle questions)
                ps = [plain(t) for t in re.findall(r'<h3>(?:Practice|Second practice) passage</h3>\s*<p>(.*?)</p>', notes, re.S)]
                assert len(ps) == 2
                for i, k in ((1, 0), (3, 0), (4, 0), (8, 1), (9, 1), (10, 1), (11, 1)): qs[i - 1]['q'] = 'Read the passage: “' + ps[k] + '”\n\n' + qs[i - 1]['q']
            units.append({'num': num, 'name': name, 'outcomes': out.group(1) if out else '', 'notes': notes, 'qs': qs})
        D.append({'name': subj, 'units': units, 'quick': quick})
        print(subj, len(units), 'units', sum(len(u['qs']) for u in units), 'questions', 'quick' if quick else '')
    json.dump(D, open(os.path.join(ROOT, 'data', 'mdcat.json'), 'w'), ensure_ascii=False, indent=0)
    print(len(W), 'warnings')
if __name__ == '__main__': main()
