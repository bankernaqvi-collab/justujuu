"""Build the Justujuu static site from mcqs.json.
Usage: python3 build.py <mcqs.json> <src dir> <out project dir>
"""
import json, re, sys, os, shutil, html, random, itertools, collections

SRC_JSON, NOTES_JSON, SRC, OUT = sys.argv[1:5]
PAST = json.load(open(sys.argv[5], encoding='utf-8')) if len(sys.argv) > 5 else []
# Justujuu additions to the past-paper archive (past_extra.py): our wording and options, answers checked
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if PAST:
    import past_extra, hashlib
    _seen = {(q['src'], q['q']) for _s in PAST for q in _s['qs']}
    for _sn, _src, _q, _r, *_w in past_extra.PAST_EXTRA:
        _sj = next(x for x in PAST if x['name'] == _sn)
        if (_src, _q) in _seen: continue
        _o = [_r] + _w; random.Random(hashlib.md5(_q.encode()).hexdigest()).shuffle(_o)
        _sj['qs'].append({'n': len(_sj['qs']) + 1, 'q': _q, 'o': _o, 'a': _o.index(_r), 'src': _src})
    # ECP Assistant Election Commissioner 2025 paper (past_ecp.py, owner's screenshots, 15 Dec 2026): our wording, answers checked.
    # n = the question's number in the paper, so the paper page keeps its order; a subject the archive lacks (Elections Act 2017) is added.
    import past_ecp
    for _no, _sn, _q, _r, _w, _x, _ref in past_ecp.ECP_2025:
        _sj = next((x for x in PAST if x['name'] == _sn), None)
        if _sj is None: _sj = {'name': _sn, 'qs': []}; PAST.append(_sj)
        _o = [_r] + _w; random.Random(hashlib.md5(_q.encode()).hexdigest()).shuffle(_o)
        _it = {'n': _no, 'q': _q, 'o': _o, 'a': _o.index(_r), 'src': past_ecp.PAPER, 'ex': _x}
        if _ref: _it['ref'] = _ref
        _sj['qs'].append(_it)
# titles matched to what students search (Search Console, Dec 2026)
EN_SEO = {'precis-writing': 'Precis Writing for CSS: Rules, Steps and Solved Examples'}
BOOKS = json.load(open(sys.argv[6], encoding='utf-8')) if len(sys.argv) > 6 else []
for b in BOOKS:
    b['path'] = f'notes/{b["slug"]}.html'
    for c in b['chapters']: c['path'] = f'notes/{b["slug"]}/{c["slug"]}.html'
PUB = os.path.join(OUT, 'public')
DOMAIN = 'https://justujuu.org'
YT = 'https://www.youtube.com/@justuju601'
YT_SUB = YT + '?sub_confirmation=1'
WA = 'https://whatsapp.com/channel/0029VbBijRe7DAX7LRaiPl3O'   # owner's WhatsApp channel 'Justujuu'
WA_SVG = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.4.1-.2 0-.3 0-.5l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.1 5.1 0 0 0 1.1 2.7 11.6 11.6 0 0 0 4.4 3.9c1.6.7 2.3.8 3.1.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3z"/></svg>'
def wa_band(text='New jobs, exam announcements, test dates and results: get them first on the Justujuu WhatsApp channel. Free, one tap to follow.'):
    return f'<section class="band waband"><div class="wrap"><div><h2>Get alerts on WhatsApp</h2><p>{text}</p></div><a class="btn wabtn" href="{WA}" target="_blank" rel="noopener">{WA_SVG} Follow Justujuu on WhatsApp</a></div></section>'
YT_LIST = 'UU6ErSgx8nAHRRazR9GWM8ww'
YEAR = '2026'
e = lambda s: html.escape(str(s), quote=True)

data = json.load(open(SRC_JSON, encoding='utf-8'))
NOTES = json.load(open(NOTES_JSON, encoding='utf-8'))
# notes_extra.json: Justujuu-written sections added to the end of an existing notes page (key Subject|Topic), e.g. the in-depth FCC section.
_NX = os.path.join(os.path.dirname(NOTES_JSON), 'notes_extra.json')
if os.path.exists(_NX):
    for _k, _h in json.load(open(_NX, encoding='utf-8')).items():
        if _k in NOTES: NOTES[_k]['html'] += _h
        else: print('WARNING: notes_extra key not found:', _k)
# notes_fixes.json: corrections inside an existing notes page (list of {key, find, replace}); the build warns if a fix matches nothing.
_NF = os.path.join(os.path.dirname(NOTES_JSON), 'notes_fixes.json')
# (applied just before NOTE_COUNT, once every subject's notes are loaded)
GK26 = os.path.join(os.path.dirname(SRC_JSON), 'gk2026.json')
GK26_TOPICS = {}
_CA26_DROP = re.compile(r'^(Which pair of details goes with|Which 2026 event matches both|Where did this take place|Which name or detail goes with|Which 2026 event is linked to the place)')
def _ca26_trim(qs):
    """Keep the hand-written questions; of the template ones keep at most two per event: one on its date (only a real date, not a bare month)
    and one linking it to a name or detail. Options of the dropped types mixed people, places, scores and terms."""
    out, dated, named = [], set(), set()
    for q in qs:
        s = q['q']; ans = str(q['o'][q['a']])
        if _CA26_DROP.match(s): continue
        m = re.match(r'^When did this take place in 2026: (.+)\?$', s)
        if m:
            if not re.search(r'\d', ans) or m.group(1) in dated: continue
            dated.add(m.group(1))
        elif s.startswith('Which 2026 event is linked to the date'):
            if not re.search(r'\d', s.split('date', 1)[1]) or ans in dated: continue
            dated.add(ans)
        elif s.startswith('Which 2026 event is linked to'):
            if ans in named: continue
            named.add(ans)
        out.append(q)
    return out
# gk2026.json: owner's Dec 2026 banks (parse_gk2026.py); gk_extra.json: Justujuu-written gap topics from the PMS GK audit (make_gk_extra.py)
for _f in (GK26, os.path.join(os.path.dirname(SRC_JSON), 'gk_extra.json')):
    if not os.path.exists(_f): continue
    for _sn, _tps in json.load(open(_f, encoding='utf-8')).items():
        _sj = next(x for x in data if x['name'] == _sn)
        if _sn == 'Current Affairs':                         # site review, 8 Dec 2026: template questions repeated one fact and mixed option types
            for t in _tps: t['qs'] = _ca26_trim(t['qs'])
        _new = [{'name': t['name'], 'qs': t['qs'], 'xl': True, **({'notice': t['notice']} if t.get('notice') else {})} for t in _tps]
        for t in _tps:
            if t.get('notes'): NOTES[f"{_sn}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}
        _sj['topics'] = (_new + _sj['topics']) if _sn == 'Current Affairs' else (_sj['topics'] + _new)
        GK26_TOPICS.setdefault(_sn, []).extend(t['name'] for t in _tps)

# ---------- Pre-Partition History (owner's notes + 400 explained MCQs, Dec 2026; parse_prepartition.py -> prepartition.json) ----------
# PMS Paper VII (Pakistan Studies-I) and CSS Pakistan Affairs; placed right after Pakistan Studies in the subject list.
_PPF = os.path.join(os.path.dirname(SRC_JSON), 'prepartition.json')
PREP = json.load(open(_PPF, encoding='utf-8')) if os.path.exists(_PPF) else None
PREP_NAME = PREP['subject'] if PREP else None
if PREP:
    _i = next(i for i, x in enumerate(data) if x['name'] == 'Pakistan Studies')
    data.insert(_i + 1, {'name': PREP_NAME, 'prep': True, 'topics': [{'name': t['name'], 'qs': t['qs']} for t in PREP['topics']],
                         'notes_intro': 'History of the subcontinent before 1947, for PMS Paper VII (Pakistan Studies-I) and CSS Pakistan Affairs, with answers to past CSS questions. Read the chapter, then test yourself.'})
    for t in PREP['topics']:
        if t['notes']: NOTES[f"{PREP_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Pakistan Studies II (owner's PMS Paper VIII notes + MCQs, Dec 2026; parse_pakstudies2.py -> pakstudies2.json) ----------
# PMS Paper VIII (society, culture, geography, climate change, disasters) and CSS Pakistan Affairs; after Pre-Partition History.
# All ten syllabus topics (owner's complete files of 10 Dec 2026).
_P2F = os.path.join(os.path.dirname(SRC_JSON), 'pakstudies2.json')
PS2 = json.load(open(_P2F, encoding='utf-8')) if os.path.exists(_P2F) else None
PS2_NAME = PS2['subject'] if PS2 else None
PS2_NOTE = ('PMS Paper VIII (Pakistan Studies-II), Part {p}; also useful for CSS Pakistan Affairs. Figures are from the Census of 2023 and official surveys up to the Economic Survey 2025-26, checked in December 2026. '
            'As in the exam, “None of these” is sometimes the right answer.')
if PS2:
    _i = next((i for i, x in enumerate(data) if x['name'] == (PREP_NAME or 'Pakistan Studies')), len(data) - 1)
    data.insert(_i + 1, {'name': PS2_NAME, 'ps2': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': PS2_NOTE.format(p=t['part'])} for t in PS2['topics']],
                         'notes_intro': 'Notes for PMS Paper VIII (Pakistan Studies-II) and CSS Pakistan Affairs, following the PPSC syllabus, with extracts, summary boxes, the latest figures and likely exam questions. Read the chapter, then test yourself.'})
    for t in PS2['topics']:
        if t['notes']: NOTES[f"{PS2_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Pakistan Affairs for CSS (owner's notes on all 28 FPSC topics + MCQs for I-XXIV, 12 Dec 2026; parse_pakaffairs.py -> pakaffairs.json) ----------
# CSS compulsory General Knowledge Paper III. Topics with MCQs are ordinary topics; topics whose MCQs are still to come are a
# notes-only book (PAF_BOOK) and move to ordinary topics by themselves once their MCQs are in the file. Placed after Pakistan Studies II.
_PAFF = os.path.join(os.path.dirname(SRC_JSON), 'pakaffairs.json')
PAF = json.load(open(_PAFF, encoding='utf-8')) if os.path.exists(_PAFF) else None
PAF_NAME = PAF['subject'] if PAF else None
PAF_BOOK = None
PAF_NOTE = ('CSS Pakistan Affairs (General Knowledge Paper III), syllabus topic {n}. Written by Justujuu from FPSC’s syllabus; questions marked with a year '
            'are reworded from past CSS papers. Figures are as of December 2026, the dated ones checked against news reports.')
if PAF:
    _i = next((i for i, x in enumerate(data) if x['name'] == (PS2_NAME or PREP_NAME or 'Pakistan Studies')), len(data) - 1)
    data.insert(_i + 1, {'name': PAF_NAME, 'paf': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': PAF_NOTE.format(n=t['num'])} for t in PAF['topics'] if t['qs']],
                         'notes_intro': 'Notes for the CSS Pakistan Affairs paper on all 28 topics of the FPSC syllabus, from the Ideology of Pakistan to the social problems of today, with extracts, tables, summary boxes and model outlines. Read the chapter, then test yourself.'})
    for t in PAF['topics']:
        if t['qs'] and t['notes']: NOTES[f"{PAF_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}
    _paf_rest = [t for t in PAF['topics'] if not t['qs'] and t['notes']]
    if _paf_rest:
        _sl = lambda x: re.sub(r'[^a-z0-9]+', '-', x.lower()).strip('-')[:60].strip('-')
        PAF_BOOK = {'slug': 'css-pakistan-affairs-notes', 'title': 'Pakistan Affairs for CSS: Notes on the Remaining Syllabus Topics',
                    'short': 'Pakistan Affairs (more notes)', 'subject': PAF_NAME, 'section': 'notes', 'lang': 'en',
                    'intro': 'CSS Pakistan Affairs notes for the syllabus topics whose MCQs are coming soon.',
                    'chapters': [{'slug': _sl(t['name']), 'title': t['name'], 'sub': f'Syllabus topic {t["num"]}', 'html': t['notes']} for t in _paf_rest]}
        PAF_BOOK['path'] = f'notes/{PAF_BOOK["slug"]}.html'
        for c in PAF_BOOK['chapters']: c['path'] = f'notes/{PAF_BOOK["slug"]}/{c["slug"]}.html'
        BOOKS.append(PAF_BOOK)

# ---------- CSS Current Affairs (owner's notes + MCQs on all 34 FPSC heads, 13 Dec 2026; parse_cssca.py -> cssca.json) ----------
# CSS compulsory General Knowledge Paper II: Part I Pakistan's domestic affairs (20), Part II external affairs (40), Part III global issues (40).
# Placed after the general-knowledge Current Affairs subject, which stays for the PMS GK and job-test mocks.
_CSCAF = os.path.join(os.path.dirname(SRC_JSON), 'cssca.json')
CSCA = json.load(open(_CSCAF, encoding='utf-8')) if os.path.exists(_CSCAF) else None
CSCA_NAME = CSCA['subject'] if CSCA else None
CSCA_PARTS = {'A': "Part I: Pakistan's domestic affairs", 'B': "Part II: Pakistan's external affairs", 'C': 'Part III: Global issues'}
CSCA_NOTE = ('CSS Current Affairs (General Knowledge Paper II), {p}. Written by Justujuu from FPSC’s syllabus; questions marked with a year '
             'are reworded from past CSS papers. Figures are as of December 2026, the dated ones checked against news reports.')
if CSCA:
    _i = next((i for i, x in enumerate(data) if x['name'] == 'Current Affairs'), len(data) - 1)
    data.insert(_i + 1, {'name': CSCA_NAME, 'csca': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': CSCA_NOTE.format(p=CSCA_PARTS[t['part']])} for t in CSCA['topics'] if t['qs']],
                         'notes_intro': 'Notes for the CSS Current Affairs paper on all 34 heads of the FPSC syllabus: Pakistan at home, Pakistan and the world, and the global issues, with background, the latest facts, tables and model outlines. Read the chapter, then test yourself.'})
    for t in CSCA['topics']:
        if t['qs'] and t['notes']: NOTES[f"{CSCA_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Islamic Studies for CSS and PMS (owner's notes + 720 MCQs, Dec 2026; parse_islamiat.py -> islamiat.json) ----------
# CSS compulsory paper (100 marks: 20 MCQs + 80 written) and PMS Paper VI (25 MCQs + 75 written), one combined syllabus of
# nine topics; placed after the general Islamic Studies subject, with its own hub islamic-studies-css-pms.html.
_ISF = os.path.join(os.path.dirname(SRC_JSON), 'islamiat.json')
ISL = json.load(open(_ISF, encoding='utf-8')) if os.path.exists(_ISF) else None
ISL_NAME = ISL['subject'] if ISL else None
ISL_NOTE = ('CSS and PMS Islamic Studies (combined syllabus). Questions marked “Past paper” are from FPSC’s CSS papers, typed again (not an official key); '
            'the rest follow the same pattern. Quranic verses are quoted in Pickthall’s translation. As in the exam, “None of these” is sometimes the right answer.')
if ISL:
    _i = next((i for i, x in enumerate(data) if x['name'] == 'Islamic Studies'), len(data) - 1)
    data.insert(_i + 1, {'name': ISL_NAME, 'islcp': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': ISL_NOTE} for t in ISL['topics']],
                         'notes_intro': 'Notes for the CSS and PMS Islamic Studies papers on one combined syllabus, with Quranic and classical extracts, summary boxes, past questions and answer outlines. Read the chapter, then test yourself.'})
    for t in ISL['topics']:
        if t['notes']: NOTES[f"{ISL_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Islamic Studies for CSS (owner's CSS edition, 14 Dec 2026; parse_islcss.py -> islcss.json) ----------
# The 7 FPSC topics, with past CSS questions by year; the CSS practice uses these, the combined subject above stays for PMS.
_ICF = os.path.join(os.path.dirname(SRC_JSON), 'islcss.json')
ISLC = json.load(open(_ICF, encoding='utf-8')) if os.path.exists(_ICF) else None
ISLC_NAME = ISLC['subject'] if ISLC else None
ISLC_NOTE = ('CSS Islamic Studies (compulsory paper), FPSC syllabus topic {n}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again '
             '(not an official FPSC key). Quranic verses are quoted in Pickthall’s translation.')
if ISLC:
    _i = next((i for i, x in enumerate(data) if x['name'] == (ISL_NAME or 'Islamic Studies')), len(data) - 1)
    data.insert(_i + 1, {'name': ISLC_NAME, 'islc': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': ISLC_NOTE.format(n=t['num'])} for t in ISLC['topics'] if t['qs']],
                         'notes_intro': 'Notes for the CSS Islamic Studies paper on the seven topics of the FPSC syllabus, with Quran extracts, tables, past CSS questions, model outlines and summary boxes. Read the chapter, then test yourself.'})
    for t in ISLC['topics']:
        if t['qs'] and t['notes']: NOTES[f"{ISLC_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- General Science and Ability for CSS (owner's notes + MCQs, Dec 2026; parse_gsa.py -> gsa.json) ----------
# CSS compulsory paper (General Knowledge Paper I, 100 marks: 20 MCQs + 80 written); 22 topics in six areas of the FPSC
# syllabus; placed after Food Sciences, with its own hub general-science-ability.html.
_GSF = os.path.join(os.path.dirname(SRC_JSON), 'gsa.json')
GSA = json.load(open(_GSF, encoding='utf-8')) if os.path.exists(_GSF) else None
GSA_NAME = GSA['subject'] if GSA else None
GSA_NOTE = ('CSS General Science and Ability ({a}), following the FPSC syllabus. Questions marked “Past paper” are from FPSC’s CSS papers, typed again (not an official key); '
            'the rest follow the same pattern. Recent figures were checked in December 2026. As in the exam, “None of these” is sometimes the right answer.')
GSA_AREAS = ['Physical Sciences', 'Biological Sciences', 'Environmental Science', 'Food Science', 'Information Technology', 'General Ability']
if GSA:
    _i = next((i for i, x in enumerate(data) if x['name'] == 'Food Sciences'), len(data) - 1)
    data.insert(_i + 1, {'name': GSA_NAME, 'gsa': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': GSA_NOTE.format(a=t['area'])} for t in GSA['topics']],
                         'notes_intro': 'Notes for the CSS General Science and Ability paper on every topic of the FPSC syllabus, with tables, summary boxes, recent figures, past CSS questions and likely exam questions. Read the chapter, then test yourself.'})
    for t in GSA['topics']:
        if t['notes']: NOTES[f"{GSA_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Political Science (owner's CSS notes + MCQs, Dec 2026; parse_polsci.py -> polsci.json) ----------
# CSS optional Group I (two papers, 200 marks) and PMS Paper XI optional; placed after Constitutional Law.
_PSF = os.path.join(os.path.dirname(SRC_JSON), 'polsci.json')
POLSCI = json.load(open(_PSF, encoding='utf-8')) if os.path.exists(_PSF) else None
POLSCI_NAME = POLSCI['subject'] if POLSCI else None
POLSCI_NOTE = ('CSS Political Science, Paper {p}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again (not an official FPSC key); '
               '“Theme of a past CSS question” tests the same point in new words. As in the exam, “None of these” is often the right answer.')
if POLSCI:
    _i = next((i for i, x in enumerate(data) if x['name'] == 'Constitutional Law'), len(data) - 1)
    data.insert(_i + 1, {'name': POLSCI_NAME, 'polsci': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': POLSCI_NOTE.format(p=t['paper'])} for t in POLSCI['topics']],
                         'notes_intro': 'Notes for the CSS and PMS Political Science papers, following the FPSC syllabus, with extracts, summary boxes, past questions and answer outlines. Read the chapter, then test yourself.'})
    for t in POLSCI['topics']:
        if t['notes']: NOTES[f"{POLSCI_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- International Relations (owner's CSS notes + MCQs, Dec 2026; parse_ir.py -> ir.json) ----------
# CSS optional Group I (two papers, 200 marks); placed after Political Science.
_IRF = os.path.join(os.path.dirname(SRC_JSON), 'ir.json')
IR = json.load(open(_IRF, encoding='utf-8')) if os.path.exists(_IRF) else None
IR_NAME = IR['subject'] if IR else None
IR_NOTE = ('CSS International Relations, Paper {p}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again (not an official FPSC key); '
           '“Theme of a past CSS question” tests the same point in new words. Figures and events of 2025–26 were checked against news reports in December 2026.')
if IR:
    _i = next((i for i, x in enumerate(data) if x['name'] == (POLSCI_NAME or 'Constitutional Law')), len(data) - 1)
    data.insert(_i + 1, {'name': IR_NAME, 'ir': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': IR_NOTE.format(p=t['paper'])} for t in IR['topics']],
                         'notes_intro': 'Notes for the CSS International Relations papers, following the FPSC syllabus: theories, power and security, the world wars and the Cold War, organisations, foreign policies, South Asia and today’s issues, with past questions and answer outlines.'})
    for t in IR['topics']:
        if t['notes']: NOTES[f"{IR_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- History of USA (owner's CSS notes + MCQs, 13 Dec 2026; parse_usa.py -> usa.json) ----------
# CSS optional Group IV (one paper, 100 marks); placed after International Relations.
_USAF = os.path.join(os.path.dirname(SRC_JSON), 'usa.json')
USA = json.load(open(_USAF, encoding='utf-8')) if os.path.exists(_USAF) else None
USA_NAME = USA['subject'] if USA else None
USA_NOTE = ('CSS History of USA (optional Group IV), syllabus topic {n}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again '
            '(not an official FPSC key). Events of 2025–26 were checked against news reports in December 2026.')
if USA:
    _i = next((i for i, x in enumerate(data) if x['name'] == (IR_NAME or POLSCI_NAME or 'Constitutional Law')), len(data) - 1)
    data.insert(_i + 1, {'name': USA_NAME, 'usa': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': USA_NOTE.format(n=t['num'])} for t in USA['topics'] if t['qs']],
                         'notes_intro': 'Notes for the CSS History of USA paper on all 21 topics of the FPSC syllabus, from Native America and the colonies to the Cold War, the war on terror, Congress and the separation of powers, with timelines, past questions and model outlines.'})
    for t in USA['topics']:
        if t['qs'] and t['notes']: NOTES[f"{USA_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Environmental Science for CSS (owner's CSS notes + MCQs, 14 Dec 2026; parse_envsci.py -> envsci.json) ----------
# CSS optional Group V (one paper, 100 marks); placed after Environment Studies (the general-knowledge subject, which stays).
_ESF = os.path.join(os.path.dirname(SRC_JSON), 'envsci.json')
ENV = json.load(open(_ESF, encoding='utf-8')) if os.path.exists(_ESF) else None
ENV_NAME = ENV['subject'] if ENV else None
ENV_NOTE = ('CSS Environmental Science (optional Group V), syllabus topic {n}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again '
            '(not an official FPSC key). Figures from 2024–26 reports were checked in December 2026.')
if ENV:
    _i = next((i for i, x in enumerate(data) if x['name'] == 'Environment Studies'), len(data) - 1)
    data.insert(_i + 1, {'name': ENV_NAME, 'env': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': ENV_NOTE.format(n=t['num'])} for t in ENV['topics'] if t['qs']],
                         'notes_intro': 'Notes for the CSS Environmental Science paper on all eight topics of the FPSC syllabus: environmental thought, sustainable development, pollution, climate change, governance and law, global initiatives and environmental assessment, with Pakistan examples, past questions and model outlines.'})
    for t in ENV['topics']:
        if t['qs'] and t['notes']: NOTES[f"{ENV_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Gender Studies for CSS (owner's CSS notes + MCQs, 17 Dec 2026; parse_gender.py -> gender.json) ----------
# CSS optional Group V (one paper, 100 marks): the nine sections of the FPSC syllabus.
_GNF = os.path.join(os.path.dirname(SRC_JSON), 'gender.json')
GND = json.load(open(_GNF, encoding='utf-8')) if os.path.exists(_GNF) else None
GND_NAME = GND['subject'] if GND else None
GND_NOTE = ('CSS Gender Studies (optional Group V), syllabus section {n}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again '
            '(not an official FPSC key). Figures from 2023–26 reports were checked in December 2026.')
if GND:
    _i = next((i for i, x in enumerate(data) if x['name'] in (ENV_NAME, 'Environment Studies')), len(data) - 1)
    data.insert(_i + 1, {'name': GND_NAME, 'gnd': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': GND_NOTE.format(n=t['num'])} for t in GND['topics'] if t['qs']],
                         'notes_intro': 'Notes for the CSS Gender Studies paper on all nine sections of the FPSC syllabus: the field and its debates, the social construction of gender, feminist theories and movements, gender and development, the status of women in Pakistan, gender and governance, gender-based violence and the three case studies, with past questions and model outlines.'})
    for t in GND['topics']:
        if t['qs'] and t['notes']: NOTES[f"{GND_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Sociology for CSS (owner's CSS notes + MCQs, 18 Dec 2026; parse_sociology.py -> sociology.json) ----------
# CSS optional Group VII (one paper, 100 marks): the twelve sections of the FPSC syllabus.
_SCF = os.path.join(os.path.dirname(SRC_JSON), 'sociology.json')
SOC = json.load(open(_SCF, encoding='utf-8')) if os.path.exists(_SCF) else None
SOC_NAME = SOC['subject'] if SOC else None
SOC_NOTE = ('CSS Sociology (optional Group VII), syllabus section {n}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again '
            '(not an official FPSC key). Figures for Pakistan were checked in December 2026.')
if SOC:
    _i = next((i for i, x in enumerate(data) if x['name'] == GND_NAME), len(data) - 1)
    data.insert(_i + 1, {'name': SOC_NAME, 'soc': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': SOC_NOTE.format(n=t['num'])} for t in SOC['topics'] if t['qs']],
                         'notes_intro': 'Notes for the CSS Sociology paper on all twelve sections of the FPSC syllabus: sociology and the individual, culture and socialization, society, interaction and stratification, social control and deviance, social change, collective behaviour, rural and urban community, social institutions, social problems in Pakistan, sociological theory and research methods, with past questions and model outlines.'})
    for t in SOC['topics']:
        if t['qs'] and t['notes']: NOTES[f"{SOC_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Anthropology for CSS (owner's CSS notes + MCQs, 18 Dec 2026; parse_anthropology.py -> anthropology.json) ----------
# CSS optional Group VII (one paper, 100 marks): the twelve sections of the FPSC syllabus.
_ANF = os.path.join(os.path.dirname(SRC_JSON), 'anthropology.json')
ANT = json.load(open(_ANF, encoding='utf-8')) if os.path.exists(_ANF) else None
ANT_NAME = ANT['subject'] if ANT else None
ANT_NOTE = ('CSS Anthropology (optional Group VII), syllabus section {n}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again '
            '(not an official FPSC key). Figures for Pakistan were checked in December 2026.')
if ANT:
    _i = next((i for i, x in enumerate(data) if x['name'] == SOC_NAME), len(data) - 1)
    data.insert(_i + 1, {'name': ANT_NAME, 'ant': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': ANT_NOTE.format(n=t['num'])} for t in ANT['topics'] if t['qs']],
                         'notes_intro': 'Notes for the CSS Anthropology paper on all twelve sections of the FPSC syllabus: the discipline and its branches, culture, family, marriage and kinship, economic, political and religious organization, today’s human problems, urban anthropology, socio-cultural change, ethnicity and race, anthropological theories and research methods, with Pakistani examples, past questions and model outlines.'})
    for t in ANT['topics']:
        if t['qs'] and t['notes']: NOTES[f"{ANT_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Philosophy for CSS (owner's CSS notes + MCQs, 19 Dec 2026; parse_philosophy.py -> philosophy.json) ----------
# CSS optional Group VI (one paper, 100 marks): twelve sections following the FPSC syllabus. The owner's files come a few
# sections at a time; sections without MCQs show "coming soon" on the hub and join the subject when re-parsed.
_PHF = os.path.join(os.path.dirname(SRC_JSON), 'philosophy.json')
PHL = json.load(open(_PHF, encoding='utf-8')) if os.path.exists(_PHF) else None
PHL_NAME = PHL['subject'] if PHL else None
PHL_NOTE = ('CSS Philosophy (optional Group VI), syllabus section {n}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again '
            '(not an official FPSC key).')
PHL_BOOK = None
if PHL:
    _i = next((i for i, x in enumerate(data) if x['name'] == ANT_NAME), len(data) - 1)
    data.insert(_i + 1, {'name': PHL_NAME, 'phl': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': PHL_NOTE.format(n=t['num'])} for t in PHL['topics'] if t['qs']],
                         'notes_intro': 'Notes for the CSS Philosophy paper, section by section on the FPSC syllabus: the nature of philosophy and its methods, theories of knowledge, ontology, ethics, Muslim thinkers and contemporary movements, with public-domain extracts, summary boxes, past questions and model outlines.'})
    for t in PHL['topics']:
        if t['qs'] and t['notes']: NOTES[f"{PHL_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}
    _phl_rest = [t for t in PHL['topics'] if not t['qs'] and t['notes']]   # full notes came 27 Dec 2026; MCQs for V-XII to follow
    if _phl_rest:
        _sl = lambda x: re.sub(r'[^a-z0-9]+', '-', x.lower()).strip('-')[:60].strip('-')
        PHL_BOOK = {'slug': 'css-philosophy-notes', 'title': 'Philosophy for CSS: Notes on the Sections Whose MCQs Are Coming',
                    'short': 'Philosophy (more notes)', 'subject': PHL_NAME, 'section': 'notes', 'lang': 'en',
                    'intro': 'CSS Philosophy notes for the syllabus sections whose MCQs are coming soon.',
                    'chapters': [{'slug': _sl(t['name']), 'title': t['name'], 'sub': f'Syllabus section {t["num"]}', 'html': t['notes']} for t in _phl_rest]}
        PHL_BOOK['path'] = f'notes/{PHL_BOOK["slug"]}.html'
        for c in PHL_BOOK['chapters']: c['path'] = f'notes/{PHL_BOOK["slug"]}/{c["slug"]}.html'
        BOOKS.append(PHL_BOOK)

# ---------- English Literature for CSS (owner's CSS notes + MCQs, 19 Dec 2026; parse_englit.py -> englit.json) ----------
# CSS optional Group V (one paper, 100 marks): twelve sections following the FPSC syllabus author by author.
_ELF = os.path.join(os.path.dirname(SRC_JSON), 'englit.json')
ELT = json.load(open(_ELF, encoding='utf-8')) if os.path.exists(_ELF) else None
ELT_NAME = ELT['subject'] if ELT else None
ELT_NOTE = ('CSS English Literature (optional Group V), syllabus section {n}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again '
            '(not an official FPSC key).')
if ELT:
    _i = next((i for i, x in enumerate(data) if x['name'] == GND_NAME), len(data) - 1)
    data.insert(_i + 1, {'name': ELT_NAME, 'elt': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': ELT_NOTE.format(n=t['num'])} for t in ELT['topics'] if t['qs']],
                         'notes_intro': 'Notes for the CSS English Literature paper on all twelve sections of the FPSC syllabus: the prescribed essays and short stories, poetry from Wordsworth to Larkin, drama from Shakespeare to Beckett, novels from Hardy to Murdoch, and literary theory and criticism, with summaries, themes, characters, critical views, public-domain extracts, past questions and model outlines.'})
    for t in ELT['topics']:
        if t['qs'] and t['notes']: NOTES[f"{ELT_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- CSS law optionals (owner, 24 Dec 2026): Law, Mercantile Law, Muslim Law and Jurisprudence ----------
# Group VI (one paper of 100 marks each: 20 MCQs in 30 minutes, no negative mark, then 80 written). parse_law.py, parse_mercantile.py and
# parse_muslimlaw.py -> law.json, mercantile.json, muslimlaw.json. Each subject carries 'csl' (its settings below); one loop builds the hub,
# the MCQ practice and the links for all three.
CSL_CFG = [
 dict(file='law', fslug='law', hub='law-css.html', short='Law', exam='css-law', key='cslaw',
      w=[2, 2, 2, 2, 2, 2, 1, 2, 1, 2, 1, 1],
      groups=[('Criminal law: the Pakistan Penal Code', range(0, 5)), ('Criminal procedure', range(5, 7)), ('Civil procedure', range(7, 9)),
              ('The law of evidence: Qanun-e-Shahadat', range(9, 11)), ('Arbitration and the civil courts', range(11, 12))],
      desc='crime and the Pakistan Penal Code, the Code of Criminal Procedure, the Code of Civil Procedure, the Qanun-e-Shahadat Order, the Arbitration Act 1940 and the West Pakistan Civil Courts Ordinance 1962',
      card='One paper: crime and the PPC, the CrPC, the CPC, the Qanun-e-Shahadat Order, arbitration and the civil courts, section by section.',
      tips=['The paper names the main codes, so read the bare text of the sections you study; MCQs ask for section and Article numbers, definitions and leading cases.',
            'For written questions, state the provision, explain its ingredients, give an illustration and a leading case, and end with a short conclusion.'],
      also='<a href="judicial.html">Judicial exams</a> (notes on each law, in more depth), <a href="law-gat.html">LAW-GAT</a> and <a href="law.html">Constitutional Law</a>'),
 dict(file='mercantile', fslug='mercantile-law', hub='mercantile-law-css.html', short='Mercantile Law', exam='css-mercantile-law', key='csmerc',
      w=[2, 2, 1, 2, 2, 1, 2, 1, 1, 1, 1, 1, 1, 2],
      groups=[('The Contract Act 1872', range(0, 4)), ('Sale of goods, partnership and negotiable instruments', range(4, 7)), ('Companies and competition', range(7, 10)),
              ('Arbitration, electronic transactions, consumers and payments', range(10, 14))],
      desc='the Contract Act 1872, the Sale of Goods Act 1930, the Partnership Act 1932, the Negotiable Instruments Act 1881, the Companies Act 2017, the Competition Act 2010, the Arbitration Act 1940, the Electronic Transactions Ordinance 2002, consumer protection law and the Payment Systems and Electronic Fund Transfers Act 2007',
      card='One paper: contract, sale of goods, partnership, negotiable instruments, companies, competition, arbitration, electronic transactions, consumer protection and electronic payments.',
      tips=['FPSC’s outline still names the Companies Ordinance 1984; the notes follow the Companies Act 2017, which replaced it, so learn the 2017 section numbers.',
            'Contract law carries the most weight: learn the sections of the Contract Act with their illustrations and the leading English and Pakistani cases.'],
      also='<a href="judicial.html">Judicial exams</a> (contract, sale of goods, partnership and negotiable instruments in more depth) and <a href="economics-css.html">Economics</a>'),
 dict(file='muslimlaw', fslug='muslim-law-and-jurisprudence', hub='muslim-law-css.html', short='Muslim Law and Jurisprudence', exam='css-muslim-law', key='csmusl',
      w=[2, 1, 1, 2, 1, 1, 2, 2, 2, 1, 1, 1, 1, 1, 1],
      groups=[('Sources and principles of Islamic law', range(0, 6)), ('Criminal law', range(6, 8)), ('Family law and succession', range(8, 12)),
              ('Contract, banking and international law', range(12, 15))],
      desc='Shariah, fiqh and usul al-fiqh, the Quran, the Sunnah, ijma, qiyas and ijtihad, the schools of law, Islamic criminal law, marriage, divorce and the family laws of Pakistan, succession, contract, Islamic banking and Islamic international law',
      card='One paper: the sources and principles of Islamic law, criminal law, family law with the DMMA 1939 and the MFLO 1961, succession, contract, Islamic banking and international law.',
      tips=['Quote the Quranic verse or hadith on which a rule rests, give the views of the main schools where they differ, and then the law of Pakistan.',
            'Family law and the two statutes (the DMMA 1939 and the MFLO 1961) are asked every year; learn their sections and the leading cases.'],
      also='<a href="islamic-studies-css.html">Islamic Studies for CSS</a>, <a href="judicial.html">Judicial exams</a> (Muslim family laws and Islamic jurisprudence) and <a href="law-gat.html">LAW-GAT</a>'),
 # owner, 24 Dec 2026 (later): two more optionals on the same pattern; 'group' and 'what' override the law defaults
 dict(file='busadmin', fslug='business-administration', hub='business-administration-css.html', short='Business Administration', exam='css-business-administration', key='csbus',
      group='III', law=False, checked='every answer key checked and every numerical recomputed',
      what='models, formulas, worked numerical solutions, Pakistani cases, past CSS questions with model answers',
      w=[1, 1, 1, 2, 1, 1, 2, 1, 1, 2, 1, 1, 1, 2, 1, 1],
      groups=[('Management', range(0, 4)), ('Human resource management', range(4, 6)), ('Financial management', range(6, 10)),
              ('Operations and supply chain management', range(10, 13)), ('Marketing', range(13, 16))],
      desc='management, organisation and leadership, human resource management, financial management (statements, time value of money, risk and return, capital budgeting, working capital), operations and supply chain management, and marketing',
      card='One paper: management, human resources, financial management with its numericals, operations and supply chain, and marketing.',
      tips=['About a third of the paper is financial management: practise the numericals (time value of money, bond and share value, WACC, NPV and IRR, ratios) until you can do them quickly with a calculator.',
            'For theory questions, define the concept, name the author or model, draw the diagram where there is one, and give a Pakistani example.'],
      also='<a href="mcqs/accounting-auditing-and-public-finance.html">Accounting, Auditing and Public Finance</a>, <a href="economics-css.html">Economics</a> and <a href="public-administration-css.html">Public Administration</a>'),
 dict(file='geography', fslug='geography', hub='geography-css.html', short='Geography', exam='css-geography', key='csgeo',
      group='VII', law=False, checked='every answer key checked',
      what='explanations in words of the main diagrams, the Pakistan case, extracts from classic works, past CSS questions and model outlines',
      w=[2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 1, 2],
      groups=[('Landforms and the structure of the earth', range(0, 6)), ('Climate and the atmosphere', range(6, 9)), ('Oceanography and environmental change', range(9, 12)),
              ('Human geography: culture, economy and population', range(12, 15)), ('Settlements, political, tourism and medical geography', range(15, 17))],
      desc='physical geography (the earth, landforms, soils, the atmosphere and climate, the oceans and environmental change) and human geography (culture and development, economic, population, settlement, political, tourism and medical geography)',
      card='One paper: physical geography (landforms, climate, oceans, environmental change) and human geography (culture, economy, population, cities, political geography).',
      tips=['Learn the diagrams (plate boundaries, landforms, pressure belts, cyclones, city models) and draw them in written answers; examiners reward a clear labelled sketch.',
            'Bring in Pakistan at every step: the Himalaya and the Chaman Fault, the monsoon and western disturbances, the 2022 floods, Census 2023 and the growth of Karachi and Lahore.'],
      also='<a href="mcqs/geography.html">Geography for general knowledge</a>, <a href="environmental-science-css.html">Environmental Science</a> and <a href="mcqs/pakistan-studies-ii.html">Pakistan Studies II</a>'),
 # owner, 24 Dec 2026 (evening): four more optionals. 'papers' splits a 200-mark subject into Paper I and II, each with its own 20-MCQ practice
 dict(file='accountancy', fslug='accountancy-and-auditing', hub='accountancy-auditing-css.html', short='Accountancy and Auditing', exam='css-accountancy-auditing', key='csacc',
      group='I', law=False, checked='every answer key checked and every numerical recomputed',
      what='worked journal entries and numerical solutions, the standards and the law of Pakistan, past CSS questions with model answers',
      papers=[('Paper I', range(0, 15)), ('Paper II', range(15, 22))],
      w=[1, 2, 1, 2, 1, 1, 1, 1, 1, 2, 1, 1, 1, 2, 2,  3, 3, 3, 3, 3, 2, 3],
      groups=[('Paper I · Financial accounting', range(0, 10)), ('Paper I · Cost and management accounting', range(10, 15)), ('Paper II · Auditing', range(15, 18)),
              ('Paper II · Business taxation', range(18, 20)), ('Paper II · Business studies and finance', range(20, 22))],
      desc='financial accounting (the accounting cycle, financial statements, partnerships and companies, the IFRS standards, ratio analysis), cost and management accounting (Paper I), and auditing, business taxation, business studies and finance (Paper II)',
      card='Two papers: financial and cost accounting with their numericals (Paper I); auditing, income tax and sales tax, business studies and finance (Paper II).',
      tips=['Paper I is mostly numericals: practise journal entries, final accounts, partnership and company accounts, ratios, CVP, process costing and variances until they are quick and neat.',
            'For Paper II, learn the Companies Act 2017 sections on the auditor, the audit report forms (ISA 700, 705, 706, 570) and the Income Tax Ordinance 2001 terms; tax rates change every budget, so check the current Finance Act.'],
      also='<a href="mcqs/accounting-auditing-and-public-finance.html">Accounting, Auditing and Public Finance</a> (for the PPSC and FPSC accounts posts), <a href="business-administration-css.html">Business Administration</a> and <a href="economics-css.html">Economics</a>'),
 dict(file='compsci', fslug='computer-science', hub='computer-science-css.html', short='Computer Science', exam='css-computer-science', key='cscs',
      group='I', law=False, checked='every answer key checked and every numerical recomputed',
      what='code examples, worked numericals (number systems, scheduling, paging, subnetting), diagrams explained in words, past CSS questions with model answers',
      papers=[('Paper I', range(0, 7)), ('Paper II', range(7, 13))],
      w=[3, 3, 3, 3, 3, 3, 2,  4, 3, 4, 3, 3, 3],
      groups=[('Paper I · Computing, programming, algorithms and data structures', range(0, 5)), ('Paper I · Software engineering and compilers', range(5, 7)),
              ('Paper II · Architecture, networks and operating systems', range(7, 10)), ('Paper II · Databases, image processing and the web', range(10, 13))],
      desc='introduction to computing, programming in C and C++, object-oriented programming, algorithms, data structures, software engineering and compiler construction (Paper I), and computer architecture, networks, operating systems, databases, digital image processing and web engineering (Paper II)',
      card='Two papers: computing, C and C++, OOP, algorithms, data structures, software engineering and compilers (Paper I); architecture, networks, operating systems, databases, image processing and the web (Paper II).',
      tips=['Write and trace short programs by hand: the MCQs ask for the output of code, the complexity of an algorithm and the result of a stack, queue or tree operation.',
            'Practise the numericals (number conversions, CPU scheduling, page faults, subnetting, Amdahl’s law) and draw diagrams (layers, ER diagrams, pipelines) in written answers.'],
      also='<a href="mcqs/computer-science-and-information-technology.html">Computer Science and IT for general knowledge</a> and <a href="general-science-ability.html">General Science and Ability</a>'),
 dict(file='statistics', fslug='statistics', hub='statistics-css.html', short='Statistics', exam='css-statistics', key='csstat',
      group='II', law=False, checked='every answer key checked and every numerical recomputed',
      what='formulas, worked numerical solutions, tables, Pakistani official data, past CSS questions with model answers',
      w=[1, 2, 2, 2, 1, 2, 2, 1, 1, 1, 2, 1, 1, 1],
      groups=[('Data, averages and dispersion', range(0, 3)), ('Probability and distributions', range(3, 6)), ('Regression and non-parametric methods', range(6, 8)),
              ('Sampling, estimation and tests of hypotheses', range(8, 12)), ('Population, official statistics and index numbers', range(12, 14))],
      desc='data and their presentation, averages, dispersion, probability, random variables, probability distributions, regression and correlation, non-parametric methods, sampling, estimation, tests of hypotheses, analysis of variance and design of experiments, vital statistics and the official statistics of Pakistan',
      card='One paper: descriptive statistics, probability and distributions, regression, sampling, estimation and tests, design of experiments, vital and official statistics.',
      tips=['Most marks come from numericals: practise the mean, median, standard deviation, probability, binomial, Poisson and normal areas, regression lines, confidence intervals and t, chi-square and F tests with a calculator.',
            'Learn the official statistics of Pakistan (PBS, the census, the LFS and HIES, national accounts and the CPI) and give recent figures in written answers.'],
      also='<a href="mcqs/basic-mathematics.html">Basic Mathematics</a>, <a href="economics-css.html">Economics</a> and <a href="pakistan-economy-statistics.html">Pakistan’s economy in numbers</a>'),
 dict(file='townplanning', fslug='town-planning-and-urban-management', hub='town-planning-css.html', short='Town Planning and Urban Management', exam='css-town-planning', key='cstp',
      group='III', law=False, checked='every answer key checked',
      what='the planning law and institutions of Pakistan, case studies of Pakistani cities, the main models explained in words, past CSS questions and model outlines',
      w=[1, 2, 2, 2, 2, 2, 2, 1, 2, 1, 2, 1],
      groups=[('Planning, its history and theory', range(0, 4)), ('Settlements and planning in Pakistan', range(4, 6)), ('Managing urbanization: land use, transport and housing', range(6, 9)),
              ('Policy, urban design, sustainability and urban information systems', range(9, 12))],
      desc='the meaning and aims of town planning, planned towns from Mesopotamia and the Indus Valley to modern times, planning thought and theory, settlements and urbanization in Pakistan, its planning history, land use and zoning, transport, housing, urban policy and design, sustainability and GIS',
      card='One paper: planning history and theory, settlements and urbanization in Pakistan, land use and zoning, transport, housing, urban design, sustainability and GIS.',
      tips=['Learn the planners and their models (Howard, Le Corbusier, Burgess, Hoyt, Christaller, Lynch) and draw the diagrams in written answers.',
            'Bring in Pakistan: the master plans of Islamabad, Lahore and Karachi, the planning and building control laws, katchi abadis, the Orangi Pilot Project, transport projects and Census 2023 urban figures.'],
      also='<a href="geography-css.html">Geography</a>, <a href="environmental-science-css.html">Environmental Science</a>, <a href="public-administration-css.html">Public Administration</a> and <a href="mcqs/pre-partition-history.html">Pre-Partition History</a>'),
 # owner, 25 Dec 2026: six more optionals. 'nomcq' = FPSC's paper has no MCQ part (Pure and Applied Mathematics): the practice is a concept check;
 # 'paper' = the first line of the hub guide when it differs from the usual 20 MCQs + 80 written.
 dict(file='agriculture', fslug='agriculture-and-forestry', hub='agriculture-forestry-css.html', short='Agriculture and Forestry', exam='css-agriculture-forestry', key='csagr',
      group='V', law=False, checked='every answer key checked',
      what='figures from the Economic Survey and FAO, crop and soil tables, Pakistani laws and policies, past CSS questions and model outlines',
      w=[1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2],
      groups=[('Agriculture: the resource base, the economy and climate', range(0, 3)), ('Agriculture: soils, water and irrigation', range(3, 6)),
              ('Agriculture: crops, breeding, horticulture and plant protection', range(6, 10)), ('Agriculture: livestock and farming systems', range(10, 12)),
              ('Forestry, rangelands and wildlife', range(12, 16))],
      desc='agriculture in Pakistan’s economy, climate and crops, soils and plant nutrition, erosion, salinity and irrigation, field crops, breeding and seed, horticulture and plant protection, livestock and fisheries, rainfed, precision and organic farming (Agriculture, 50 marks), and forests, silviculture, rangelands, wildlife, agroforestry, watersheds and forest law (Forestry, 50 marks)',
      card='One paper in two halves: agriculture (soils, water, crops, livestock, farming systems) and forestry (forests, rangelands, wildlife, forest law).',
      tips=['Give Pakistani figures in written answers: crop output, yields, water and forest cover from the latest Economic Survey, and name the institutions (PARC, PASSCO, IRSA, provincial forest departments).',
            'Draw the diagrams the answers need: a soil profile, the nitrogen cycle, a silvicultural system, a rangeland grazing plan.'],
      also='<a href="environmental-science-css.html">Environmental Science</a>, <a href="botany-css.html">Botany</a>, <a href="economics-css.html">Economics</a> and <a href="pakistan-economy-statistics.html">Pakistan’s economy in numbers</a>'),
 dict(file='appliedmaths', fslug='applied-mathematics', hub='applied-mathematics-css.html', short='Applied Mathematics', exam='css-applied-mathematics', key='csamt',
      group='II', law=False, nomcq=True, checked='every answer key checked and every numerical recomputed',
      what='worked examples, formulas and theorems, past CSS questions with solutions',
      paper='One written paper of 100 marks in three hours, with no MCQ part: five of eight questions of 20 marks each, with no sections; a calculator is allowed. Syllabus weights: vector calculus, statics and dynamics 10 per cent each, ordinary differential equations 20, Fourier series and partial differential equations 20, numerical methods 30.',
      w=[1, 1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 2, 2, 2, 1],
      groups=[('Vector calculus', range(0, 3)), ('Statics', range(3, 5)), ('Dynamics', range(5, 7)), ('Ordinary differential equations', range(7, 10)),
              ('Fourier series and partial differential equations', range(10, 13)), ('Numerical methods', range(13, 16))],
      desc='vector algebra and calculus, line, surface and volume integrals, statics, dynamics and central orbits, ordinary differential equations and series solutions, Fourier series, partial differential equations and boundary value problems, and numerical methods',
      card='One written paper (no MCQ part): vector calculus, statics, dynamics, differential equations, Fourier series and numerical methods; these MCQs check the methods.',
      tips=['Numerical methods carry 30 per cent: practise bisection, Newton, secant, Gauss–Seidel, interpolation, Simpson and Runge–Kutta with a calculator, and set out every iteration in a table.',
            'Learn the standard results by heart (Green, Stokes and Gauss theorems, centroids, the d’Alembert solution, Fourier coefficients) so that the written working goes quickly.'],
      also='<a href="pure-mathematics-css.html">Pure Mathematics</a>, <a href="physics-css.html">Physics</a> and <a href="statistics-css.html">Statistics</a>'),
 dict(file='botany', fslug='botany', hub='botany-css.html', short='Botany', exam='css-botany', key='csbot',
      group='V', law=False, checked='every answer key checked',
      what='labelled descriptions of life cycles, tables, Pakistani examples, past CSS questions and model outlines',
      w=[1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 1, 1, 2, 1, 2],
      groups=[('Plant diversity: algae, fungi, bryophytes, pteridophytes and gymnosperms', range(0, 5)), ('Anatomy, embryology and taxonomy', range(5, 8)),
              ('Plant physiology and ecology', range(8, 11)), ('Cell, genetics, evolution and molecular biology', range(11, 15))],
      desc='algae, fungi, lichens and plant pathology, bryophytes, pteridophytes, gymnosperms, plant anatomy, embryology, taxonomy of flowering plants, plant physiology, photosynthesis and respiration, ecology and the environmental problems of Pakistan, cytology, genetics, evolution and molecular biology',
      card='One paper: plant diversity from algae to gymnosperms, anatomy, embryology, taxonomy, physiology, ecology, cell biology, genetics, evolution and genetic engineering.',
      tips=['Draw and label: life cycles (Spirogyra, Funaria, Pteris, Pinus), anatomy of root, stem and leaf, the embryo sac and the Calvin and Krebs cycles.',
            'Use Pakistani examples in written answers: Khaira of rice, cotton leaf curl, Kallar grass, the conifer forests of the north, the mangroves of the Indus delta.'],
      also='<a href="zoology-css.html">Zoology</a>, <a href="agriculture-forestry-css.html">Agriculture and Forestry</a>, <a href="environmental-science-css.html">Environmental Science</a> and <a href="general-science-ability.html">General Science and Ability</a>'),
 dict(file='geology', fslug='geology', hub='geology-css.html', short='Geology', exam='css-geology', key='csgeo',
      group='II', law=False, checked='every answer key checked',
      what='tables of minerals, rocks and fossils, the geology of Pakistan, past CSS questions and model outlines',
      w=[1, 1, 2, 1, 2, 1, 2, 2, 2, 1, 1, 2, 1, 1],
      groups=[('Part I: the earth, surface processes, stratigraphy and fossils', range(0, 4)), ('Part I: minerals, structures, plate tectonics and rocks', range(4, 9)),
              ('Part II: geophysics, sequence stratigraphy and petroleum', range(9, 12)), ('Part II: engineering geology, hazards and resources of Pakistan', range(12, 14))],
      desc='physical geology, weathering and the rock cycle, stratigraphy, palaeontology, mineralogy, crystallography and optical mineralogy, structural geology, plate tectonics and the tectonic framework of Pakistan, petrology (Part I), and geophysics, sequence stratigraphy, petroleum geology and the sedimentary basins of Pakistan, engineering and environmental geology, and the mineral and energy resources of Pakistan (Part II)',
      card='One paper: physical geology, stratigraphy, fossils, minerals, structures, plate tectonics and rocks (Part I); geophysics, petroleum, engineering geology and Pakistan’s resources (Part II).',
      tips=['Learn the geology of Pakistan well: the Salt Range section, the MMT and MKT, the Kohistan arc, the Chaman Fault, the Indus basins, Reko Diq, Thar coal and Sui gas.',
            'Draw cross-sections, fold and fault diagrams and Bowen’s reaction series in written answers.'],
      also='<a href="geography-css.html">Geography</a>, <a href="environmental-science-css.html">Environmental Science</a> and <a href="mcqs/geography.html">Geography for general knowledge</a>'),
 dict(file='puremaths', fslug='pure-mathematics', hub='pure-mathematics-css.html', short='Pure Mathematics', exam='css-pure-mathematics', key='cspmt',
      group='II', law=False, nomcq=True, checked='every answer key checked and every numerical recomputed',
      what='definitions, theorems with proofs in outline, worked examples and past CSS questions with solutions',
      paper='One written paper of 100 marks in three hours, with no MCQ part: five of eight questions of 20 marks each, two from Section A (modern and linear algebra, 40 marks), two from Section B (calculus and analytic geometry, 40) and one from Section C (complex variables, 20).',
      w=[2, 2, 1, 1, 2, 1, 1, 2, 1, 1, 1, 2, 2, 1],
      groups=[('Section A: modern algebra and linear algebra', range(0, 5)), ('Section B: calculus', range(5, 9)), ('Section B: analytic geometry', range(9, 11)),
              ('Section C: complex variables', range(11, 13)), ('Fourier series and Green’s theorem', range(13, 14))],
      desc='groups, subgroups, normal subgroups and homomorphisms, rings and fields, vector spaces, matrices and linear transformations (Section A), real numbers, limits, differentiation, integration, functions of several variables and plane and solid analytic geometry (Section B), complex numbers, analytic functions and complex integration (Section C), and Fourier series',
      card='One written paper (no MCQ part): modern and linear algebra, calculus and analytic geometry, complex variables; these MCQs check the definitions and results.',
      tips=['Learn the definitions and theorem statements exactly (Lagrange, the isomorphism theorems, rank–nullity, the mean value theorems, Cauchy’s theorem and the residue theorem): proofs in the written paper start from them.',
            'Practise the standard computations until they are quick: row reduction, eigenvalues, extrema with the second-derivative test, double integrals, conics and residues.'],
      also='<a href="applied-mathematics-css.html">Applied Mathematics</a>, <a href="statistics-css.html">Statistics</a> and <a href="mcqs/basic-mathematics.html">Basic Mathematics</a>'),
 dict(file='zoology', fslug='zoology', hub='zoology-css.html', short='Zoology', exam='css-zoology', key='cszoo',
      group='V', law=False, checked='every answer key checked',
      what='labelled descriptions of animal types and body systems, tables, Pakistani examples, past CSS questions and model outlines',
      w=[1, 1, 1, 1, 1, 2, 1, 2, 1, 1, 2, 1, 2, 1, 2],
      groups=[('Animal diversity: invertebrates', range(0, 6)), ('Animal diversity: chordates', range(6, 8)),
              ('The principles of animal life: cell, energy, genetics, evolution and ecology', range(8, 13)), ('Animal form and function', range(13, 15))],
      desc='animal architecture and classification, protozoa, sponges and cnidarians, worms, annelids and molluscs, arthropods and echinoderms, chordates from protochordates to mammals, the chemical basis of life, the cell, enzymes and energy, molecular biology and genetics, evolution, ecology and biodiversity, and animal form and function',
      card='One paper: animal diversity from protozoa to mammals, the cell, enzymes, genetics, evolution, ecology and the body systems of animals.',
      tips=['Draw and label type animals and life cycles (Plasmodium, Obelia, Fasciola, Taenia, the frog heart, the nephron) in written answers.',
            'Use Pakistani examples: malaria, dengue and leishmaniasis vectors, beta-thalassaemia, the Indus dolphin, the markhor, Pakicetus from the Eocene of Pakistan.'],
      also='<a href="botany-css.html">Botany</a>, <a href="environmental-science-css.html">Environmental Science</a>, <a href="psychology-css.html">Psychology</a> and <a href="general-science-ability.html">General Science and Ability</a>'),
 dict(file='criminology', fslug='criminology', hub='criminology-css.html', short='Criminology', exam='css-criminology', key='cscrim',
      group='VI', law=True, checked='every answer key checked',
      what='the theories explained with their authors and years, the Pakistani laws and institutions (PPC, CrPC, Police Order 2002, JJSA 2018, AMLA 2010, PECA 2016, NAB, FIA, ANF), tables, past CSS questions and model outlines',
      w=[1, 2, 2, 2, 1, 2, 2, 1, 2, 1, 1, 2, 1],
      groups=[('Crime, criminals and the theories of crime', range(0, 4)), ('Juvenile delinquency and juvenile justice', range(4, 6)),
              ('The criminal justice system and punishment', range(6, 8)), ('Criminal investigation and forensic science', range(8, 10)),
              ('International bodies, terrorism, cybercrime, policing and financial crime', range(10, 13))],
      desc='the meaning and scope of criminology, crime and criminals, classical, biological, psychological and sociological theories and the Islamic perspective, juvenile delinquency and juvenile justice, the criminal justice system, punishment and rehabilitation, criminal investigation and forensic science, interviews and interrogation, international policing bodies, terrorism, cybercrime and the media, and modern policing, prevention and financial crime',
      card='One paper: theories of crime, juvenile justice, the criminal justice system, punishment, investigation and forensics, international policing, terrorism, cybercrime and financial crime.',
      tips=['Learn each theory with its author and year (Beccaria 1764, Lombroso 1876, Merton 1938, Sutherland, Hirschi 1969, Becker 1963) and apply it to a Pakistani example in written answers.',
            'Know the Pakistani framework by section and article: PPC 82–83, CrPC 54, 154, 164, 167 and 173, Article 10 and 14(2) of the Constitution, the Police Order 2002, the JJSA 2018, the Torture and Custodial Death Act 2022, AMLA 2010 and PECA 2016.'],
      also='<a href="law-css.html">Law</a>, <a href="judicial.html">Judicial exams</a>, <a href="sociology-css.html">Sociology</a> and <a href="psychology-css.html">Psychology</a>'),
]
CSL = []
for _c in CSL_CFG:
    _f = os.path.join(os.path.dirname(SRC_JSON), _c['file'] + '.json')
    if not os.path.exists(_f): continue
    _c['data'] = json.load(open(_f, encoding='utf-8')); _c['name'] = _c['data']['subject']; CSL.append(_c)
# CSS optional subjects that have notes but no MCQs yet (owner, 27 Dec 2026; parse_notesonly.py -> notes_<key>.json). Each gets a hub
# with its sections, a notes page per section (RTL with a Naskh font for Arabic and Sindhi) and links from the CSS pages. When the
# MCQ file comes, give the subject its own parser and a CSL_CFG entry, and remove it here (the addresses then change: add redirects).
CSN_CFG = [
 dict(key='indopak', fslug='history-of-pakistan-and-india', hub='history-pakistan-india-css.html', short='History of Pakistan and India', group='IV',
      card='One paper: Muslim rule and heritage, British rule, reforms and the Muslim struggle, the Pakistan Movement, and Pakistan since 1947: military rule, 1971, democracy and foreign policy.',
      desc='Muslim rule in India from 712 to 1857, British rule and the reforms, the Muslim struggle and the Pakistan Movement, and the history of Pakistan from 1947: early challenges, military rule, the separation of East Pakistan, the working of democracy and foreign policy to 1999'),
 dict(key='journalism', fslug='journalism-and-mass-communication', hub='journalism-mass-communication-css.html', short='Journalism and Mass Communication', group='VII',
      card='One paper: communication models and theories, international communication, media and society, the press and electronic media in Pakistan, development communication, PR, media laws and ethics.',
      desc='communication and its models, normative, effects and audience theories, global communication, media and society, the press and electronic and digital media in Pakistan, development support communication, public relations, media laws and media ethics'),
 dict(key='intlaw', fslug='international-law', hub='international-law-css.html', short='International Law', group='VI',
      card='One paper: the nature and sources of international law, states and recognition, treaties, territory and the sea, jurisdiction, responsibility, diplomacy, disputes and the UN, the use of force and humanitarian law.',
      desc='the nature, sources and subjects of international law, statehood and recognition, the law of treaties, territory and the law of the sea, jurisdiction, immunities and extradition, state responsibility and succession, the individual and nationality, diplomatic and consular relations, the settlement of disputes and the UN, the use of force, and humanitarian law, war and neutrality'),
 dict(key='britain', fslug='british-history', hub='british-history-css.html', short='British History', group='IV',
      card='One paper: from the Glorious Revolution through the Hanoverians, the unions, the French wars, industrialisation and the Victorian age to the world wars, the Cold War and Thatcher to Cameron.',
      desc='the Glorious Revolution, the Hanoverian era, the unions with Scotland and Ireland, the old colonial system, the French Revolution and Napoleonic wars, the industrial and agricultural revolutions, Peel, the Victorian and Edwardian eras, Britain in the two world wars, the Cold War and decolonisation, and Thatcher to Cameron'),
 dict(key='arabic', fslug='arabic', hub='arabic-css.html', short='Arabic', group='VII', lang='ar',
      card='One paper, in Arabic: literature from the pre-Islamic age to modern times, criticism, Arabic in the subcontinent, the prescribed poems, grammar, morphology and rhetoric.',
      desc='the Arabic language and its sciences, literature from the pre-Islamic age and the Mu‘allaqat through the Umayyad, Abbasid and Andalusian ages to modern poetry, drama and fiction, criticism and oratory, Arabic in the subcontinent, the prescribed poems, grammar, morphology, rhetoric and prosody'),
 dict(key='balochi', fslug='balochi', hub='balochi-css.html', short='Balochi', group='VII', lang='bal',
      card='One paper, in Balochi: the language, its script and grammar, folk literature, classical poetry and romantic epics, the Mullah and Kalat ages, modern poetry and prose, research and translation.',
      desc='the origin and dialects of Balochi, its script and grammar, folk literature and Baloch customs, the classical poetry of the Rind and Lashari age, romantic epics, the Mullah and Kalat ages, modern poetry, prose (novel, short story, satire, drama), research, institutions and translation'),
 dict(key='persian', fslug='persian', hub='persian-css.html', short='Persian', group='VII', lang='fa',
      card='One paper, in Persian: the languages of Iran, the rise of Dari, literature from the Tahirids to modern times, the four styles, grammar, the prescribed prose and poetry (Firdausi, Rumi, Hafiz, Amir Khusrau, Ghalib, Iqbal, new poetry) and translation.',
      desc='the languages of pre-Islamic Iran, the rise of Dari Persian, literature from the Tahirids and Seljuqs through the Mongol and Safavid ages to the constitutional era and modern poetry and fiction, the four styles, Persian in the subcontinent, grammar, the prescribed prose and poetry (Firdausi, Rumi, Amir Khusrau, Hafiz, Ghalib, Iqbal and the new poets), composition and translation'),
 dict(key='sindhi', fslug='sindhi', hub='sindhi-css.html', short='Sindhi', group='VII', lang='sd',
      card='One paper, in Sindhi: the language and its dialects, folk literature, the periods of literature, classical and modern poets, Shah Abdul Latif, prose, fiction, criticism and translation.',
      desc='the antiquity, origin and dialects of Sindhi, folk literature, the periods of Sindhi literature, the classical poets and Shah Abdul Latif Bhittai, genres of poetry, modern poets and resistance literature, prose writers, the novel, short story, drama and travelogue, criticism and translation'),
]
CSN = []
for _c in CSN_CFG:
    _f = os.path.join(os.path.dirname(SRC_JSON), f'notes_{_c["key"]}.json')
    if not os.path.exists(_f): continue
    _c['data'] = json.load(open(_f, encoding='utf-8')); _c['name'] = _c['data']['subject']; _c.setdefault('lang', 'en')
    _c['dir'] = 'notes/' + _c['hub'].replace('.html', '')
    for _t in _c['data']['topics']: _t['path'] = f"{_c['dir']}/{re.sub(r'[^a-z0-9]+', '-', _t['name'].lower()).strip('-')[:60].strip('-')}.html"
    CSN.append(_c)
CSN_BY = {c['fslug']: c for c in CSN}
CSL_HUBS = tuple(c['hub'] for c in CSL) + tuple(c['hub'] for c in CSN)
def _cslk(hub, label):   # a subject name in the scheme tables, linked when its hub exists
    return f'<a href="{hub}">{label}</a>' if hub in CSL_HUBS else label
for _c in CSL:   # the MCQ practices of each subject: one, or one per paper ('papers'); weights 'w' run over all sections, 20 per practice
    _n = len(_c['data']['topics']); assert len(_c['w']) == _n, _c['short']
    _pp = _c.get('papers') or [('', range(0, _n))]
    _c['xs'] = [dict(slug=_c['exam'] + (f'-paper-{i + 1}' if lab else ''), label=lab, rng=r) for i, (lab, r) in enumerate(_pp)]
    for x in _c['xs']: assert sum(_c['w'][i] for i in x['rng']) == 20, (_c['short'], x['label'])
    _c['marks'] = 100 * len(_pp)
_after = PHL_NAME or ELT_NAME
for _c in CSL:
    _i = next((i for i, x in enumerate(data) if x['name'] == _after), len(data) - 1)
    _note = (f'CSS {_c["short"]} (optional Group {_c.get("group", "VI")}{{p}}), syllabus section {{n}}. '
             + ('The CSS paper has no MCQ part: these questions check the definitions, results and methods that the written answers need; those marked “Past paper” are built from questions of FPSC’s CSS papers'
                if _c.get('nomcq') else 'Questions marked “Past paper” are from FPSC’s CSS papers, typed again')
             + f' (not an official FPSC key); {_c.get("checked", "keys were checked against the statutes")} in December 2026.')
    data.insert(_i + 1, {'name': _c['name'], 'csl': _c, _c['key']: True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': _note.format(n=t['num'], p=next((', ' + x['label'] for x in _c['xs'] if x['label'] and _k in x['rng']), ''))} for _k, t in enumerate(_c['data']['topics']) if t['qs']],
                         'notes_intro': f'Notes for the CSS {_c["short"]} {"papers" if len(_c["xs"]) > 1 else "paper"} on every section of the FPSC syllabus: {_c["desc"]}, with {_c.get("what", "the text of the main provisions, leading cases, past CSS questions and model outlines")}.'})
    _after = _c['name']
    for t in _c['data']['topics']:
        if t['qs'] and t['notes']: NOTES[f"{_c['name']}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Physics for CSS (owner's CSS notes + MCQs, 15 Dec 2026; parse_physics.py -> physics.json) ----------
# CSS optional Group II (two papers, 200 marks: Paper I topics 1-4, Paper II topics 5-8); placed after Physical Sciences (GK subject, which stays).
_PHF = os.path.join(os.path.dirname(SRC_JSON), 'physics.json')
PHY = json.load(open(_PHF, encoding='utf-8')) if os.path.exists(_PHF) else None
PHY_NAME = PHY['subject'] if PHY else None
PHY_NOTE = ('CSS Physics (optional Group II), Paper {p}, syllabus topic {n}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again '
            '(not an official FPSC key); numerical answers were recomputed in December 2026.')
if PHY:
    _i = next((i for i, x in enumerate(data) if x['name'] == 'Physical Sciences'), len(data) - 1)
    data.insert(_i + 1, {'name': PHY_NAME, 'phy': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': PHY_NOTE.format(p=t['paper'], n=t['num'])} for t in PHY['topics'] if t['qs']],
                         'notes_intro': 'Notes for the two CSS Physics papers on all eight topics of the FPSC syllabus: mechanics, fluid mechanics, waves and optics, and heat and thermodynamics in Paper I; electricity and magnetism, modern and quantum physics, solid-state physics and nuclear physics in Paper II, with derivations, worked problems, past questions and model outlines.'})
    for t in PHY['topics']:
        if t['qs'] and t['notes']: NOTES[f"{PHY_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Chemistry for CSS (owner's CSS notes + MCQs, 15 Dec 2026; parse_chemistry.py -> chemistry.json) ----------
# CSS optional Group II (two papers, 200 marks: Paper I physical, analytical and inorganic topics I-X, Paper II organic, biochemistry and industries I-X).
_CHF = os.path.join(os.path.dirname(SRC_JSON), 'chemistry.json')
CHM = json.load(open(_CHF, encoding='utf-8')) if os.path.exists(_CHF) else None
CHM_NAME = CHM['subject'] if CHM else None
CHM_NOTE = ('CSS Chemistry (optional Group II), Paper {p}, syllabus topic {n}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again '
            '(not an official FPSC key); numerical answers were recomputed in December 2026.')
if CHM:
    _i = next((i for i, x in enumerate(data) if x['name'] == (PHY_NAME or 'Physical Sciences')), len(data) - 1)
    data.insert(_i + 1, {'name': CHM_NAME, 'chm': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': CHM_NOTE.format(p=t['paper'], n=t['num'])} for t in CHM['topics'] if t['qs']],
                         'notes_intro': 'Notes for the two CSS Chemistry papers on all twenty topics of the FPSC syllabus: physical, analytical and inorganic chemistry in Paper I, and organic chemistry, biochemistry and chemical industries in Paper II, with mechanisms, worked problems, past questions and model outlines.'})
    for t in CHM['topics']:
        if t['qs'] and t['notes']: NOTES[f"{CHM_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Economics for CSS (owner's CSS notes + MCQs, 17 Dec 2026; parse_economics.py -> economics.json) ----------
# CSS optional Group I (two papers, 200 marks: Paper I economic theory, topics I-VI; Paper II the economy of Pakistan, topics I-X).
_ECF = os.path.join(os.path.dirname(SRC_JSON), 'economics.json')
ECN = json.load(open(_ECF, encoding='utf-8')) if os.path.exists(_ECF) else None
ECN_NAME = ECN['subject'] if ECN else None
ECN_NOTE = ('CSS Economics (optional Group I), Paper {p}, syllabus topic {n}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again '
            '(not an official FPSC key); Pakistan’s figures were checked against official releases in December 2026.')
if ECN:
    _i = next((i for i, x in enumerate(data) if x['name'] == 'Pakistan Economy and Development'), len(data) - 1)
    data.insert(_i + 1, {'name': ECN_NAME, 'ecn': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': ECN_NOTE.format(p=t['paper'], n=t['num'])} for t in ECN['topics'] if t['qs']],
                         'notes_intro': 'Notes for the two CSS Economics papers on all sixteen topics of the FPSC syllabus: economic theory in Paper I (micro, macro, money and banking, public finance, trade and development) and the economy of Pakistan in Paper II, with diagrams explained in words, past questions, model outlines and the latest official figures.'})
    for t in ECN['topics']:
        if t['qs'] and t['notes']: NOTES[f"{ECN_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Governance and Public Policies for CSS (owner's CSS notes + MCQs, 17 Dec 2026; parse_governance.py -> governance.json) ----------
# CSS optional Group III (one paper, 100 marks): the 11 sections of the FPSC syllabus.
_GVF = os.path.join(os.path.dirname(SRC_JSON), 'governance.json')
GOV = json.load(open(_GVF, encoding='utf-8')) if os.path.exists(_GVF) else None
GOV_NAME = GOV['subject'] if GOV else None
GOV_NOTE = ('CSS Governance and Public Policies (optional Group III), syllabus section {n}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again '
            '(not an official FPSC key); figures and indices were checked in December 2026.')
if GOV:
    _i = next((i for i, x in enumerate(data) if x['name'] == (POLSCI['subject'] if POLSCI else 'Political Science')), len(data) - 1)
    data.insert(_i + 1, {'name': GOV_NAME, 'gov': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': GOV_NOTE.format(n=t['num'])} for t in GOV['topics'] if t['qs']],
                         'notes_intro': 'Notes for the CSS Governance and Public Policies paper on all eleven sections of the FPSC syllabus: concepts, theories and indicators of governance, planning institutions, accountability, bureaucracy, the policy process, multi-level governance and devolution in Pakistan, the citizen’s role and good governance in Islam, with Pakistan’s latest facts, past questions and model outlines.'})
    for t in GOV['topics']:
        if t['qs'] and t['notes']: NOTES[f"{GOV_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Public Administration for CSS (owner's CSS notes + MCQs, 17 Dec 2026; parse_pubadmin.py -> pubadmin.json) ----------
# CSS optional Group III (one paper, 100 marks): the 12 sections of the FPSC syllabus. Also a PMS optional subject.
_PDF2 = os.path.join(os.path.dirname(SRC_JSON), 'pubadmin.json')
PAD = json.load(open(_PDF2, encoding='utf-8')) if os.path.exists(_PDF2) else None
PAD_NAME = PAD['subject'] if PAD else None
PAD_NOTE = ('CSS Public Administration (optional Group III), syllabus section {n}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again '
            '(not an official FPSC key); figures were checked in December 2026.')
if PAD:
    _i = next((i for i, x in enumerate(data) if x['name'] in (GOV_NAME, POLSCI['subject'] if POLSCI else 'Political Science')), len(data) - 1)
    data.insert(_i + 1, {'name': PAD_NAME, 'pad': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': PAD_NOTE.format(n=t['num'])} for t in PAD['topics'] if t['qs']],
                         'notes_intro': 'Notes for the CSS Public Administration paper on all twelve sections of the FPSC syllabus: concepts and theories, policy, budgeting, human resources, administrative law, management skills, the civil service of Pakistan, provincial and local government, reforms, accountability and development administration, with Pakistan’s latest facts, past questions and model outlines.'})
    for t in PAD['topics']:
        if t['qs'] and t['notes']: NOTES[f"{PAD_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Pakistan's economy in numbers (owner's statistics sheet, Nov 2026; parse_econstats.py -> econ_stats.json) ----------
# One page, pakistan-economy-statistics.html, plus a highlighted box (econ_box) on the economy hubs, subject and notes pages,
# the PMS corner, the PMS GK plan, the notes corner and the economy exam pages.
_ESF = os.path.join(os.path.dirname(SRC_JSON), 'econ_stats.json')
ECS = json.load(open(_ESF, encoding='utf-8')) if os.path.exists(_ESF) else None
ECS_PAGE = 'pakistan-economy-statistics.html'
def _es(ind, col=1):
    for p in ECS['parts']:
        for sec in p['sections']:
            for r in sec['rows']:
                if r[0].startswith(ind): return r[col]
    raise KeyError(ind)
def econ_box(up='', wrap=True):
    if not ECS: return ''
    inner = (f'<a class="statbox" href="{up}{ECS_PAGE}"><span class="sbi" aria-hidden="true">📊</span><span class="sbt"><b><span class="new">NEW</span>Pakistan’s economy in numbers, 2025-26</b>'
             f'<span>GDP growth {_es("Real GDP growth")} · inflation {_es("Average national consumer price")} · remittances ${_es("Overseas worker remittances")} billion · '
             f'public debt {_es("Gross public debt as a share")} of GDP · poverty {_es("National poverty rate")}. Official figures with last year’s for comparison, updated November 2026.</span></span>'
             f'<span class="sbgo">See all the figures ›</span></a>')
    return f'<section class="band statband"><div class="wrap">{inner}</div></section>\n' if wrap else inner
def _with_econ(body, up='', after=1):
    if not ECS: return body
    i = -1
    for _ in range(after): i = body.find('</section>', i + 1)
    return body if i < 0 else body[:i + 10] + '\n' + econ_box(up) + body[i + 10:]
ECON_NOTES = {('Current Affairs', 'Economic Issues')}
def _econ_topic(sname, tname):
    if sname == 'Pakistan Economy and Development': return True
    if ECN and sname == ECN_NAME: return any(t['name'] == tname and t.get('paper') == 'II' for t in ECN['topics'])
    if PAF and sname == PAF_NAME: return tname.startswith(('Economic', 'Prevailing Social Problems'))
    if CSCA and sname == CSCA_NAME: return tname in ('Economic Affairs of Pakistan', 'Social Affairs of Pakistan')
    if PS2 and sname == PS2_NAME: return tname.startswith('Economic')
    return (sname, tname) in ECON_NOTES

# ---------- Islamic History and Culture for CSS (owner's CSS notes + MCQs, 17 Dec 2026; parse_islhist.py -> islhist.json) ----------
# CSS optional Group IV (one paper, 100 marks): the 12 sections of the FPSC syllabus.
_IHF = os.path.join(os.path.dirname(SRC_JSON), 'islhist.json')
IHC = json.load(open(_IHF, encoding='utf-8')) if os.path.exists(_IHF) else None
IHC_NAME = IHC['subject'] if IHC else None
IHC_NOTE = ('CSS Islamic History and Culture (optional Group IV), syllabus section {n}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again '
            '(not an official FPSC key).')
if IHC:
    _i = next((i for i, x in enumerate(data) if x['name'] == USA_NAME), next((i for i, x in enumerate(data) if x['name'] == 'Islamic Studies'), len(data) - 1))
    data.insert(_i + 1, {'name': IHC_NAME, 'ihc': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': IHC_NOTE.format(n=t['num'])} for t in IHC['topics'] if t['qs']],
                         'notes_intro': 'Notes for the CSS Islamic History and Culture paper on all twelve sections of the FPSC syllabus: the pre-Islamic Near East, the Prophetic age, the Pious Caliphate and its institutions, the Umayyads, the Abbasids, Muslim Spain, the Crusades, the Ottomans, Sufism and Islam in the modern world, with past questions and model outlines.'})
    for t in IHC['topics']:
        if t['qs'] and t['notes']: NOTES[f"{IHC_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- European History for CSS (owner's CSS notes + MCQs, 17 Dec 2026; parse_eurohist.py -> eurohist.json) ----------
# CSS optional Group IV (one paper, 100 marks): the 13 sections of the FPSC syllabus, 1789 to 2012.
_EHF = os.path.join(os.path.dirname(SRC_JSON), 'eurohist.json')
EUH = json.load(open(_EHF, encoding='utf-8')) if os.path.exists(_EHF) else None
EUH_NAME = EUH['subject'] if EUH else None
EUH_NOTE = ('CSS European History (optional Group IV), syllabus section {n}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again '
            '(not an official FPSC key).')
if EUH:
    _i = next((i for i, x in enumerate(data) if x['name'] in (IHC_NAME, USA_NAME)), len(data) - 1)
    data.insert(_i + 1, {'name': EUH_NAME, 'euh': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': EUH_NOTE.format(n=t['num'])} for t in EUH['topics'] if t['qs']],
                         'notes_intro': 'Notes for the CSS European History paper on all thirteen sections of the FPSC syllabus, from the French Revolution and Napoleon through the Concert of Europe, the Eastern Question, the unification of Italy and Germany, the two world wars and the dictators to the Cold War and Europe up to 2012, with past questions and model outlines.'})
    for t in EUH['topics']:
        if t['qs'] and t['notes']: NOTES[f"{EUH_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Psychology for CSS (owner's CSS notes + MCQs, 17 Dec 2026; parse_psychology.py -> psychology.json) ----------
# CSS optional Group VII (one paper, 100 marks): the 14 sections of the FPSC syllabus. Also a PMS optional subject.
_PYF = os.path.join(os.path.dirname(SRC_JSON), 'psychology.json')
PSY = json.load(open(_PYF, encoding='utf-8')) if os.path.exists(_PYF) else None
PSY_NAME = PSY['subject'] if PSY else None
PSY_NOTE = ('CSS Psychology (optional Group VII), syllabus section {n}. Questions marked “Past paper” are from FPSC’s CSS papers, typed again '
            '(not an official FPSC key).')
if PSY:
    _i = next((i for i, x in enumerate(data) if x['name'] in (EUH_NAME, IHC_NAME, USA_NAME)), len(data) - 1)
    data.insert(_i + 1, {'name': PSY_NAME, 'psy': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': PSY_NOTE.format(n=t['num'])} for t in PSY['topics'] if t['qs']],
                         'notes_intro': 'Notes for the CSS Psychology paper on all fourteen sections of the FPSC syllabus: the nature and methods of psychology, the brain and behaviour, perception, learning and memory, motivation and emotion, assessment, personality, intelligence, social, developmental, clinical, organizational, health and forensic psychology, with Pakistan’s context, past questions and model outlines.'})
    for t in PSY['topics']:
        if t['qs'] and t['notes']: NOTES[f"{PSY_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- International Affairs for PMS (owner's PPSC CCE Paper IX notes + MCQs, 11 Dec 2026; parse_intaffairs.py -> intaffairs.json) ----------
# 30 syllabus topics in three parts. Topics that have MCQs are ordinary topics; the others (Part C until its MCQs come) are a
# notes-only book, so they move to ordinary topics by themselves once their questions are in the file. Placed after International Relations.
_IAF = os.path.join(os.path.dirname(SRC_JSON), 'intaffairs.json')
IA = json.load(open(_IAF, encoding='utf-8')) if os.path.exists(_IAF) else None
IA_NAME = IA['subject'] if IA else None
IA_BOOK = None
IA_NOTE = ('PMS Paper IX (International Affairs), {p}. Written by Justujuu from PPSC’s CCE syllabus; facts and figures are as of December 2026 '
           '(the dated ones checked against news reports).')
if IA:
    _i = next((i for i, x in enumerate(data) if x['name'] == (IR_NAME or POLSCI_NAME or 'Constitutional Law')), len(data) - 1)
    data.insert(_i + 1, {'name': IA_NAME, 'ia': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': IA_NOTE.format(p=IA['parts'][t['part']])} for t in IA['topics'] if t['qs']],
                         'notes_intro': 'Notes for PMS Paper IX, International Affairs, following PPSC’s syllabus: the global order, Pakistan’s foreign policy and national security, with summary boxes, dates and the latest developments.'})
    for t in IA['topics']:
        if t['qs'] and t['notes']: NOTES[f"{IA_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}
    _ia_rest = [t for t in IA['topics'] if not t['qs'] and t['notes']]
    if _ia_rest:
        _sl = lambda x: re.sub(r'[^a-z0-9]+', '-', x.lower()).strip('-')[:60].strip('-')
        IA_BOOK = {'slug': 'pms-international-affairs-notes', 'title': 'International Affairs for PMS: Notes on Foreign Policy Prospects and National Security',
                   'short': 'International Affairs (more notes)', 'subject': IA_NAME, 'section': 'notes', 'lang': 'en',
                   'intro': 'PMS Paper IX notes for the topics whose MCQs are coming soon: the future of Pakistan’s foreign policy and Part C, national security.',
                   'chapters': [{'slug': _sl(t['name']), 'title': t['name'], 'sub': IA['parts'][t['part']], 'html': t['notes']} for t in _ia_rest]}
        IA_BOOK['path'] = f'notes/{IA_BOOK["slug"]}.html'
        for c in IA_BOOK['chapters']: c['path'] = f'notes/{IA_BOOK["slug"]}/{c["slug"]}.html'
        BOOKS.append(IA_BOOK)

# ---------- Ethics for non-Muslim candidates (owner's PPSC CCE Paper VI notes + MCQs, 11 Dec 2026; parse_ethics.py -> ethics.json) ----------
# The alternative to Islamic Studies in PMS Paper VI. Placed after Islamic Studies for CSS and PMS.
_ETF = os.path.join(os.path.dirname(SRC_JSON), 'ethics.json')
ETH = json.load(open(_ETF, encoding='utf-8')) if os.path.exists(_ETF) else None
ETH_NAME = ETH['subject'] if ETH else None
if ETH:
    _i = next((i for i, x in enumerate(data) if x['name'] == (ISL_NAME or 'Islamic Studies')), len(data) - 1)
    data.insert(_i + 1, {'name': ETH_NAME, 'eth': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': 'PMS Paper VI, Ethics for non-Muslim candidates (instead of Islamic Studies). Written by Justujuu from PPSC’s CCE syllabus; Pakistan figures from the 2023 Census.'} for t in ETH['topics']],
                         'notes_intro': 'Notes for PMS Paper VI, Ethics for non-Muslim candidates, following PPSC’s six syllabus topics: what ethics is, its relation with religion, law, society and science, moral development, moral theories, ethics in society and the moral teachings of seven religions.'})
    for t in ETH['topics']:
        if t['notes']: NOTES[f"{ETH_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Elections Act 2017 (owner's study notes + 100 MCQs for the ECP AEC test, 13 Dec 2026; parse_elections.py -> elections.json) ----------
# Four topics with notes; every section number and figure checked against the Act (see parse_elections.py). Placed after Constitutional Law.
_ELF = os.path.join(os.path.dirname(SRC_JSON), 'elections.json')
ELA = json.load(open(_ELF, encoding='utf-8')) if os.path.exists(_ELF) else None
ELA_NAME = ELA['subject'] if ELA else None
if ELA:
    _i = next((i for i, x in enumerate(data) if x['name'] == 'Constitutional Law'), len(data) - 1)
    data.insert(_i + 1, {'name': ELA_NAME, 'ela': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': 'Elections Act 2017, for the ECP Assistant Election Commissioner test (20 of its 100 MCQ marks). Section numbers and figures checked against the Act as amended up to 2024.'} for t in ELA['topics']],
                         'notes_intro': 'Notes on Pakistan’s Elections Act 2017 in four parts, following an election from start to finish: the Election Commission, constituencies and voter lists; nomination, polling and results; the Senate, reserved seats, parties and money; and disputes, offences, caretakers, local government and amendments.'})
    for t in ELA['topics']:
        if t['notes']: NOTES[f"{ELA_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- Judicial and legal exams (owner, 23 Dec 2026; parse_judicial.py -> judicial.json, exam list in judicial_exams.py) ----------
# One MCQ subject with a topic per law (54 laws + everyday science); each law's notes page lists the chapters of its exam
# package (a book under notes/judicial-law-...) and the written questions asked on it. Six topic-note books, 54 law books and
# the mock papers are books with section 'judicial'.
_JUF = os.path.join(os.path.dirname(SRC_JSON), 'judicial.json')
JUD = json.load(open(_JUF, encoding='utf-8')) if os.path.exists(_JUF) else None
JUD_NAME = 'Judicial Exams'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import judicial_exams as JX
_JORIG = {'Verbatim': 'From the official paper', 'Restated': 'Restated from a reported copy', 'Practice': 'Practice question', 'Reported paper (restated)': 'Restated from a reported copy'}
def _jpaper(p):
    """(exam slug, year) for a written-question paper label in bank.xlsx, or (None, None) for general practice."""
    y = re.search(r'(19|20)\d\d', p); y = y.group(0) if y else ''
    if re.match(r'(KP|Khyber Pakhtunkhwa) Civil Judge', p): return 'civil-judge-kp', y
    if re.match(r'Sindh Civil Judge', p): return 'civil-judge-sindh', y
    if re.match(r'Sindh (AD&SJ|Additional|20)', p): return 'adsj-sindh', y
    if re.match(r'Balochistan (Civil Judge|CJ)', p): return 'civil-judge-balochistan', y
    if re.match(r'Balochistan AD&SJ', p): return 'adsj-balochistan', y
    if re.match(r'AJ&K Civil Judge', p): return 'civil-judge-ajk', y
    return None, None
if JUD:
    _i = next((i for i, x in enumerate(data) if x['name'] == ELA_NAME), len(data) - 1)
    _jbooks = {b['slug']: b for b in JUD['books']}
    for b in JUD['books']:
        b.update({'subject': JUD_NAME, 'section': 'judicial', 'lang': 'en', 'jud': True, 'path': f'notes/{b["slug"]}.html'})
        for c in b['chapters']: c['path'] = f'notes/{b["slug"]}/{c["slug"]}.html'
        BOOKS.append(b)
    _JNOTE = ('Judicial exams MCQs: {law}. Written for the Civil Judge, Additional District & Sessions Judge, prosecutor and other legal exams '
              'from the law itself (not past papers). Each answer has an explanation.')
    _JCF = os.path.join(os.path.dirname(SRC_JSON), 'judicial_cases.json')
    _JCASES = {k: v for k, v in (json.load(open(_JCF, encoding='utf-8')).items() if os.path.exists(_JCF) else []) if not k.startswith('_')}
    _JCASES_USED = set()
    _jt = []
    for t in JUD['topics']:
        if not t['qs']: continue
        name = t['name'] if t['n'] else 'Everyday Science for Judicial Exams'
        _jt.append({'name': name, 'qs': [{k: v for k, v in q.items() if k != 'sub'} for q in t['qs']], 'notice': _JNOTE.format(law=name), 'jlaw': t['n'], 'jbook': t['book']})
        if t['book']:
            b = _jbooks[t['book']]
            ch = [c for c in b['chapters'] if not c.get('past')]; pp = [c for c in b['chapters'] if c.get('past')]
            wq = [w for w in JUD['written'] if w['law'] == t['n']]
            byp = collections.OrderedDict()
            for w in sorted(wq, key=lambda w: (_jpaper(w['paper'])[0] is None, w['paper'])): byp.setdefault(w['paper'], []).append(w)
            wh = ''.join(f'<details class="more"><summary><b>{e(pn)}</b> ({len(ws)})</summary><ol>' + ''.join(f'<li>{e(w["q"])} <span class="note">· {_JORIG.get(w["origin"], w["origin"])}{" · chapters: " + e(w["chapters"]) if w["chapters"] else ""}</span></li>' for w in ws) + '</ol></details>' for pn, ws in byp.items())
            html_ = (f'<p>The complete notes on {e(name)} are in its exam package, chapter by chapter. Start with the chapters most often examined, then test yourself with the MCQs on this topic.</p>'
                     f'<h2 id="chapters">Chapters</h2><ol>' + ''.join(f'<li><a href="../../{c["path"]}">{e(c["title"])}</a></li>' for c in ch) + '</ol>'
                     + (f'<h2 id="past-papers">Past papers with model answers</h2><ul>' + ''.join(f'<li><a href="../../{c["path"]}">{e(c["title"])}</a></li>' for c in pp) + '</ul>' if pp else '')
                     + (f'<h2 id="written">Written questions asked on this law</h2><p class="note">Questions from the collected judicial papers, grouped by paper. "From the official paper" means the words of the commission’s own question paper; "restated" questions come from reported copies and are not official.</p>{wh}' if wh else ''))
            _lc = _JCASES.get(name)
            if _lc:
                _JCASES_USED.add(name)
                html_ = html_.replace('<h2 id="chapters">', '<h2 id="leading-cases">Leading cases</h2><p class="note">Each citation was checked by Justujuu on 23 December 2026 against the judgment, a later court judgment that quotes it, or a news report, or is a long-established leading case. What each case decided is given in our own words; quote the judgment itself in an exam answer only if you are sure of the wording.</p><div class="tblwrap"><table class="stack"><thead><tr><th>Case</th><th>Citation and court</th><th>What it decided</th></tr></thead><tbody>'
                    + ''.join(f'<tr><td data-l="Case"><em>{e(c["case"])}</em></td><td data-l="Citation and court">{e(c["cite"])}<br><span class="note">{e(c["court"])}</span></td><td data-l="What it decided">{e(c["point"])}</td></tr>' for c in _lc)
                    + '</tbody></table></div><h2 id="chapters">', 1)
            NOTES[f"{JUD_NAME}|{name}"] = {'title': f'{name}: notes, chapters and past questions', 'html': html_}
    for _k in set(_JCASES) - _JCASES_USED: print('WARNING: judicial_cases.json key matches no law topic:', _k)
    data.insert(_i + 1, {'name': JUD_NAME, 'jud': True, 'topics': _jt,
                         'notes_intro': 'Notes for the judicial and legal exams: every law in the Civil Judge, AD&SJ and prosecutor syllabi, chapter by chapter, with past papers and model answers.'})

# ---------- Urdu for PMS (owner's PPSC CCE Paper V notes + MCQs in Urdu, 11 Dec 2026; parse_pmsurdu.py -> pmsurdu.json) ----------
# Nine topics named "English (اردو)" so page addresses stay readable; pages are right-to-left (sj['ur']). Placed after Urdu.
_PUF = os.path.join(os.path.dirname(SRC_JSON), 'pmsurdu.json')
PMSU = json.load(open(_PUF, encoding='utf-8')) if os.path.exists(_PUF) else None
PMSU_NAME = PMSU['subject'] if PMSU else None
PMSU_TN = {t['name']: f"{t['name']} ({t['ur']})" for t in PMSU['topics']} if PMSU else {}
if PMSU:
    _i = next((i for i, x in enumerate(data) if x['name'] == 'Urdu'), len(data) - 1)
    data.insert(_i + 1, {'name': PMSU_NAME, 'pmsu': True,
                         'topics': [{'name': PMSU_TN[t['name']], 'qs': t['qs'], 'notice': 'PMS Paper V, Urdu (compulsory). Written by Justujuu from PPSC’s CCE syllabus; verses only from poets whose work is in the public domain.'} for t in PMSU['topics']],
                         'notes_intro': 'Notes in Urdu for PMS Paper V, Urdu (compulsory): essay, precis and comprehension, grammar, sentence correction, words, idioms and proverbs, and translation from English, with examples and summaries.'})
    for t in PMSU['topics']:
        if t['notes']: NOTES[f"{PMSU_NAME}|{PMSU_TN[t['name']]}"] = {'title': PMSU_TN[t['name']], 'html': t['notes']}
# ---------- Punjabi for CSS (owner's notes + MCQs in Punjabi (Shahmukhi), 14 Dec 2026; parse_punjabi.py -> punjabi.json) ----------
# Seven FPSC syllabus parts named "English (پنجابی)" so addresses stay readable; pages are right-to-left like Urdu (sj['ur']).
_PJF = os.path.join(os.path.dirname(SRC_JSON), 'punjabi.json')
PJ = json.load(open(_PJF, encoding='utf-8')) if os.path.exists(_PJF) else None
PJ_NAME = PJ['subject'] if PJ else None
PJ_TN = {t['name']: f"{t['name']} ({t['pa']})" for t in PJ['topics']} if PJ else {}
if PJ:
    _i = next((i for i, x in enumerate(data) if x['name'] == (PMSU_NAME or 'Urdu')), len(data) - 1)
    data.insert(_i + 1, {'name': PJ_NAME, 'pj': True,
                         'topics': [{'name': PJ_TN[t['name']], 'qs': t['qs'], 'notice': f'CSS Punjabi (optional subject, Group VII), FPSC syllabus part worth {t["marks"]} marks. Written by Justujuu; classical verses are in the public domain, modern writers are named only with their books and themes. Questions marked with a CSS year draw on that year\'s paper.'} for t in PJ['topics']],
                         'notes_intro': 'Notes in Punjabi (Shahmukhi) for the CSS Punjabi paper: the language and its history, classical and modern poetry, Islamic literature, creative prose, research and criticism, and genres and folk literature, with past CSS questions and model outlines.'})
    for t in PJ['topics']:
        if t['notes']: NOTES[f"{PJ_NAME}|{PJ_TN[t['name']]}"] = {'title': PJ_TN[t['name']], 'html': t['notes']}
# ---------- Pashto for CSS (owner's notes + MCQs in Pashto, 15 Dec 2026; parse_pashto.py -> pashto.json) ----------
# The ten FPSC syllabus parts named "English (پښتو)"; right-to-left pages like Urdu (sj['ur']).
_PSF = os.path.join(os.path.dirname(SRC_JSON), 'pashto.json')
PSH = json.load(open(_PSF, encoding='utf-8')) if os.path.exists(_PSF) else None
PSH_NAME = PSH['subject'] if PSH else None
PSH_TN = {t['name']: f"{t['name']} ({t['pa']})" for t in PSH['topics']} if PSH else {}
_ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']
if PSH:
    _i = next((i for i, x in enumerate(data) if x['name'] == (PJ_NAME or PMSU_NAME or 'Urdu')), len(data) - 1)
    data.insert(_i + 1, {'name': PSH_NAME, 'ps': True,
                         'topics': [{'name': PSH_TN[t['name']], 'qs': t['qs'], 'notice': f'CSS Pashto (optional subject, Group VII), FPSC syllabus part {_ROM[i]}. Written by Justujuu; classical verses are in the public domain, modern writers are named only with their books and themes. Questions marked with a CSS year draw on that year\'s paper.'} for i, t in enumerate(PSH['topics'])],
                         'notes_intro': 'Notes in Pashto for the CSS Pashto paper on all ten parts of the FPSC syllabus: the language, grammar, literary history and movements, culture and personalities, translation, prose and poetry criticism, classical and modern poets, and folk literature, with past CSS questions and model outlines.'})
    for t in PSH['topics']:
        if t['notes']: NOTES[f"{PSH_NAME}|{PSH_TN[t['name']]}"] = {'title': PSH_TN[t['name']], 'html': t['notes']}

# ---------- English Precis and Composition (owner's CSS notes + MCQs, 11 Dec 2026; parse_precis.py -> precis.json) ----------
# CSS compulsory paper (100 marks: 20 MCQs + 80 written); also the PMS English paper (Paper IV). Placed after the English subject.
_EPF = os.path.join(os.path.dirname(SRC_JSON), 'precis.json')
EPC = json.load(open(_EPF, encoding='utf-8')) if os.path.exists(_EPF) else None
EPC_NAME = EPC['subject'] if EPC else None
# The PMS edition of the same notes and MCQs (owner, 11 Dec 2026; parse_pmsenglish.py -> pmsenglish.json) is a superset: the same text plus a
# Verbs topic, proverbs, capital letters and two 20-mark translation passages, and a guide to the PPSC paper. It becomes the subject (its
# topic order and cross-references), with any CSS-edition questions it lacks added to the matching topic.
_PMF = os.path.join(os.path.dirname(SRC_JSON), 'pmsenglish.json')
EPC_PMS_GUIDE = ''
if EPC and os.path.exists(_PMF):
    _pm = json.load(open(_PMF, encoding='utf-8'))
    _css = {t['name']: t for t in EPC['topics']}
    _ren = {'Phrasal Verbs, Idioms and Proverbs': 'Phrasal Verbs and Idioms'}
    for t in _pm['topics']:
        old = _css.pop(_ren.get(t['name'], t['name']), None)
        if old:
            seen = {q['q'] for q in t['qs']}
            t['qs'] += [q for q in old['qs'] if q['q'] not in seen]
    assert not _css, f'CSS English topics with no PMS match: {list(_css)}'
    EPC = {'subject': EPC['subject'], 'topics': _pm['topics']}
    EPC_PMS_GUIDE = _pm.get('guide', '')
EPC_NOTE = ('For the CSS paper English (Precis and Composition) and PMS Paper IV (English: precis, comprehension and translation). Questions marked “Theme of a past CSS question” use words or patterns '
            'set in the CSS 2026 paper (checked against the paper itself).')
if EPC:
    _i = next((i for i, x in enumerate(data) if x['name'] == 'English'), len(data) - 1)
    data.insert(_i + 1, {'name': EPC_NAME, 'epc': True,
                         'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': EPC_NOTE} for t in EPC['topics']],
                         'notes_intro': 'Notes for the CSS English (Precis and Composition) paper and PMS Paper IV, following the FPSC and PPSC syllabi: precis, comprehension, vocabulary, grammar, punctuation, idioms, sentence correction, pairs and grouping of words, and translation from Urdu, with rules, word lists, worked examples and practice plans.'})
    for t in EPC['topics']:
        if t['notes']: NOTES[f"{EPC_NAME}|{t['name']}"] = {'title': t['name'], 'html': t['notes']}

# ---------- LAW-GAT (HEC Law Graduate Assessment Test) ----------
GAT = json.load(open(sys.argv[8], encoding='utf-8')) if len(sys.argv) > 8 else None
GAT_NAME = 'LAW-GAT'
GAT_PAST_NOTE = ('These questions are re-worded from facts reported in online reconstructions of LAW-GAT sittings (2018 to 2026). '
                 'They are not the official HEC booklets or answer keys; each question shows the sitting it is attributed to and the provision behind the answer.')
GAT_CASES = [  # the eight cases in the HEC syllabus -> the Leading Constitutional Cases notes already on the site (or the GAT notes section)
    ('Maulvi Tamiz-ud-Din Khan v. Federation of Pakistan', 'PLD 1955 FC 240', 'federation-of-pakistan-v-moulvi-tamizuddin-khan-1955', None),
    ('The State v. Dosso and another', 'PLD 1958 SC 533', 'the-state-v-dosso-and-others-1958', None),
    ('Miss Asma Jilani v. Government of the Punjab', 'PLD 1972 SC 139', 'asma-jilani-v-government-of-the-punjab-and-others-1972', None),
    ('Begum Nusrat Bhutto v. Chief of Army Staff', 'PLD 1977 SC 657', 'begum-nusrat-bhutto-v-chief-of-army-staff-and-federation-of', None),
    ('Muhammad Nawaz Sharif v. President of Pakistan', 'PLD 1993 SC 473', 'mian-muhammad-nawaz-sharif-v-president-of-pakistan-1993', None),
    ('Al-Jehad Trust v. Federation of Pakistan (Judges case)', 'PLD 1996 SC 324', None, '2.6'),
    ('Syed Zafar Ali Shah v. General Pervez Musharraf', 'PLD 2000 SC 869', 'syed-zafar-ali-shah-v-general-pervez-musharraf-2000', None),
    ('Khan Asfandyar Wali v. Federation of Pakistan', 'PLD 2001 SC 607', None, '2.8'),
]
if GAT:
    CASEBOOK = next((b for b in BOOKS if b['slug'] == 'constitutional-cases'), None)
    def _opening(h, limit=330):
        m = re.search(r'<p>(.*?)</p>', h or '', re.S); t = re.sub('<[^>]+>', '', html.unescape(m.group(1))) if m else ''
        if len(t) <= limit: return t
        cut = t[:limit]; k = cut.rfind('. ')
        return cut[:k + 1] if k > 120 else cut.rsplit(' ', 1)[0] + '…'
    N = GAT['notes']
    extra = N['cases_extra']
    def _sec(code): return next((v for k, v in extra.items() if k.startswith(code + ' ')), '')
    cases_html = ('<p>The HEC syllabus prescribes eight landmark cases on Pakistan\'s constitutional history (5 questions). Six of them are covered in full in the '
                  '<a href="../../notes/constitutional-cases.html">Leading Constitutional Cases</a> notes on this site; the other two are summarised below. '
                  'Learn each case\'s facts, the question before the court, the decision and the doctrine it stands for.</p>')
    for i, (name, cite, slug, code) in enumerate(GAT_CASES, 1):
        ch = next((c for c in CASEBOOK['chapters'] if c['slug'] == slug), None) if (CASEBOOK and slug) else None
        if ch:
            cases_html += (f'<h3>{i}. {e(name)}</h3><p class="note">{e(cite)}</p><p>{e(_opening(ch.get("html", "")))}</p>'
                           f'<p><a href="../../{ch["path"]}">Read the full case notes ›</a></p>')
        else:
            cases_html += f'<h3>{i}. {e(name)}</h3><p class="note">{e(cite)}</p>{_sec(code)}'
    cases_html += '<h3>Comparison of doctrines</h3>' + _sec('2.9')
    GNOTE = {'cases': cases_html, 'constitution': N['constitution'], 'intl': N['intl'], 'eng-juris': N['eng-juris'], 'isl-juris': N['isl-juris'],
             'cpc': N['cpc'], 'ppc': N['ppc'], 'crpc': N['crpc'] + '<h2>Revision: key distinctions and amendments</h2>' + N['criminal-revision'],
             'evidence': N['evidence'], 'ethics': N['ethics']}
    gt = [{'name': t['name'], 'qs': t['qs'], 'gkey': t['key']} for t in GAT['topics']]
    gt.append({'name': 'Past LAW-GAT Questions (2018–2026)', 'gkey': 'past', 'notice': GAT_PAST_NOTE,
               'qs': [{'q': x['q'], 'o': x['o'], 'a': x['a'], 'src': x['src'], 'ref': (', '.join(y for y in [x['area'], x['ref']] if y)) if x['ref'] else x['area']} for x in GAT['past']]})
    data.append({'name': GAT_NAME, 'gat': True, 'topics': gt,
                 'notes_intro': 'Study notes for the HEC Law Graduate Assessment Test (LAW-GAT), following the HEC syllabus. Read the unit, then test yourself.'})
    for t in gt:
        if t['gkey'] in GNOTE: NOTES[f'{GAT_NAME}|{t["name"]}'] = {'title': t['name'], 'html': GNOTE[t['gkey']]}
# ---------- Supreme Court of Pakistan jobs 2026 (owner's Judicial Assistant notes and MCQ bank + Justujuu notes for the other posts) ----------
SCP = json.load(open(sys.argv[9], encoding='utf-8')) if len(sys.argv) > 9 else None
SCP_NAME = 'Supreme Court Jobs'
SCP_NOTICE = {
    'ja': 'Original practice MCQs for the Supreme Court Judicial Assistant test 2026, not past-paper questions. Constitutional questions follow the 26th and 27th Amendments; check the latest bare acts before the test.',
    'ldc': 'Practice MCQs written by Justujuu for the Supreme Court 2026 test, based on the Federal Government\'s Secretariat Instructions (Edition 2021). They are not past-paper questions.',
    'protocol': 'Practice MCQs written by Justujuu for the Supreme Court 2026 Protocol and Junior Protocol Assistant test, from standard protocol, management, office and security practice. They are not past-paper questions.',
    'caretaker': 'Practice MCQs written by Justujuu for the Supreme Court 2026 Caretaker test, from standard record keeping, store, building and safety practice. They are not past-paper questions.'}
if SCP:
    st = [{'name': t['name'], 'qs': t['qs'], 'post': t['post'], 'notice': SCP_NOTICE[t['post']]} for t in SCP['topics']]
    data.append({'name': SCP_NAME, 'scp': True, 'topics': st,
                 'notes_intro': 'Study notes for the Supreme Court of Pakistan jobs 2026 (through ETC-HEC). Read the notes, then test yourself on the practice MCQs.'})
    for t in SCP['topics']: NOTES[f'{SCP_NAME}|{t["name"]}'] = {'title': t['name'], 'html': t['notes']}
# ---------- Social Work and Probation (Justujuu, 29 Dec 2026; text in social_work.py): PPSC Probation / Parole Officer and social welfare posts ----------
import social_work as _SWK
SWK_NAME = _SWK.SUBJECT
data.append({'name': SWK_NAME, 'swk': True, 'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': t['notice']} for t in _SWK.TOPICS],
             'notes_intro': 'Notes for the Social Work part of PPSC’s Probation / Parole Officer test, and on the probation and parole laws of the Punjab.'})
for t in _SWK.TOPICS: NOTES[f'{SWK_NAME}|{t["name"]}'] = {'title': t['name'], 'html': t['notes']}
# ---------- HEC Law Admission Test (LAT): recalled 2026 questions, by part ----------
LAT = json.load(open(sys.argv[10], encoding='utf-8')) if len(sys.argv) > 10 else None
LAT_NAME = 'LAT Past Questions'
LAT_NOTE = ('Recalled by candidates after the 2026 LAT sittings (25 January, 12 April, 21 June, 6 September and 15 November) and written as MCQs by Justujuu. '
            'These are not official HEC papers or answer keys: the wording is condensed and the options are ours. The sitting is shown with each question.')
if LAT:
    data.append({'name': LAT_NAME, 'lat': True, 'topics': [{'name': f"Past LAT Questions 2026: {a['area']}", 'qs': a['qs'], 'notice': LAT_NOTE} for a in LAT['areas']]})
# ---------- HEC HAT (Higher Education Aptitude Test): owner's practice bank, Verbal / Analytical / Quantitative ----------
HAT = json.load(open(sys.argv[11], encoding='utf-8')) if len(sys.argv) > 11 else None
HAT_NOTE = 'Original practice questions in the HAT format (Justujuu practice bank). They are not official HEC past papers. Where a question is based on a passage or a puzzle, it is shown above the question.'
HAT_SUBJ, HAT_PARTS = {}, {}   # section -> subject name; (section, topic) -> [topic names after splitting]
if HAT:
    for c in HAT['categories']:
        sname = f"HAT {c['name']}"; HAT_SUBJ[c['name']] = sname; tps = []
        for t in c['topics']:
            chunks, cur = [], []
            for q in t['qs']:   # keep each passage or puzzle with its questions; at most 300 questions a page
                stem = q['q'].split('\n\n')[0] if '\n\n' in q['q'] else None
                if len(cur) >= 300 and (stem is None or stem != (cur[-1]['q'].split('\n\n')[0] if '\n\n' in cur[-1]['q'] else None)): chunks.append(cur); cur = []
                cur.append(q)
            chunks.append(cur)
            names = [t['name'] if len(chunks) == 1 else f"{t['name']} ({k + 1})" for k in range(len(chunks))]
            HAT_PARTS[(c['name'], t['name'])] = names
            tps += [{'name': n, 'qs': ch, 'notice': HAT_NOTE} for n, ch in zip(names, chunks)]
        if c['name'] == 'Quantitative Reasoning':   # questions recalled from the 13 Dec 2026 paper (past_hat.py, our wording, answers worked again)
            import past_hat; tps.insert(0, past_hat.topic())
        data.append({'name': sname, 'hat': True, 'topics': tps})
# ---------- PMS Paper II: Mental Ability and Reasoning Test (owner's banks, parse_mart.py -> mart.json) ----------
MART = json.load(open(os.path.join(os.path.dirname(SRC_JSON), 'mart.json'), encoding='utf-8')) if os.path.exists(os.path.join(os.path.dirname(SRC_JSON), 'mart.json')) else None
MART_NOTE = ('Original practice questions for PPSC’s Mental Ability and Reasoning Test (PMS Paper II), each with an explanation. '
             'They are not past papers; PPSC has not published a detailed syllabus or sample paper for this test.')
MART_SUBJ = {}   # section key -> subject name
if MART:
    for sec in MART['sections']:
        MART_SUBJ[sec['key']] = sec['name']
        data.append({'name': sec['name'], 'mart': True, 'mkey': sec['key'], 'intro': sec['intro'], 'tips': sec['tips'],
                     'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': MART_NOTE} for t in sec['topics']]})
# ---------- GRE (owner, 28 Dec 2026): notes in chapters (gre.html, gre/<chapter>.html) + single-answer questions (parse_gre.py -> gre.json) ----------
_GRE_F = os.path.join(os.path.dirname(SRC_JSON), 'gre.json')
GRE = json.load(open(_GRE_F, encoding='utf-8')) if os.path.exists(_GRE_F) else None
GRE_NAME = 'GRE Practice'
GRE_NOTE = ('Original practice questions in the GRE format, from Justujuu’s GRE notes (practice bank, reading practice and drills) and questions computed by Justujuu, '
            'each with an explanation. The ten mock tests’ questions are kept apart for the GRE simulator. They are not ETS questions; for official practice use ETS’s free POWERPREP tests.')
GRE_TOPICS = []   # (topic name, what it is)
if GRE:
    _gq = lambda *k: [q for q in GRE['qs'] if q['kind'] in k]
    _gv = GRE['vocab'] + _gq('vocab')
    _gbands = [('A–C', 'abc'), ('D–F', 'def'), ('G–M', 'ghijklm'), ('N–R', 'nopqr'), ('S–Z', 'stuvwxyz')]
    _gtp = []
    for _b, _l in _gbands:
        _w = lambda q: (q.get('w') or re.search(r'“([a-z]+)”', q['q']).group(1))
        _gtp.append({'name': f'Vocabulary: Word Meanings {_b}', 'qs': sorted([q for q in _gv if _w(q)[0] in _l], key=_w),
                     'why': f'meanings of the GRE words {_b} in the vocabulary bank'})
    _gtp += [{'name': 'Text Completion: One Blank', 'qs': _gq('tc'), 'why': 'one-blank text completion, five choices'},
             {'name': 'Reading Comprehension and Arguments', 'qs': _gq('rc', 'arg'), 'why': 'passages and short arguments, one answer each'},
             {'name': 'Quantitative Comparison', 'qs': _gq('qc'), 'why': 'Quantity A against Quantity B, the four fixed answers'},
             {'name': 'Problem Solving: One Answer', 'qs': _gq('ps'), 'why': 'arithmetic, algebra, geometry and data, five choices'},
             {'name': 'Critical Reasoning: Arguments', 'qs': _gq('cr'), 'why': 'argument questions: assumptions, strengthen, weaken, evaluate, inferences and roles'},
             {'name': 'Hard Quantitative: One Answer', 'qs': _gq('hq'), 'why': 'harder Quantitative questions for a high score, one answer each'}]
    for _t in _gtp:
        for q in _t['qs']: q.pop('kind', None); q.pop('w', None)
        GRE_TOPICS.append((_t['name'], _t['why']))
    data.append({'name': GRE_NAME, 'gre': True, 'topics': [{'name': t['name'], 'qs': t['qs'], 'notice': GRE_NOTE} for t in _gtp]})
# ---------- MDCAT (owner, 29 Dec 2026): five subjects from the owner's notes (parse_mdcat.py -> mdcat.json); past papers and pages: mdcat_pages.py ----------
_MD_F = os.path.join(os.path.dirname(SRC_JSON), 'mdcat.json')
MDCAT = json.load(open(_MD_F, encoding='utf-8')) if os.path.exists(_MD_F) else None
if MDCAT:
    import mdcat_more   # academic audit of 29 Dec 2026: explanations, tags, new questions, NUMS subject
    MDCAT_NUMS = mdcat_more.units(MDCAT)
    for _ms in MDCAT + [MDCAT_NUMS]:
        _nu = _ms['name'] == mdcat_more.NUMS
        _mn = 'MDCAT ' + _ms['name']
        data.append({'name': _mn, 'mdcat': _ms['name'], 'topics': [{'name': u['name'], 'qs': u['qs'], 'num': u['num'], 'outcomes': u['outcomes'],
                     'notice': ('Practice for the NUMS MDCAT, written by Justujuu for the 2026 NUMS syllabus. These questions are not in our PMDC units or mock tests, and they are not past-paper questions.' if _nu else f'Practice questions on MDCAT {_ms["name"]}, unit {u["num"]}, written for the PMDC syllabus, each with an explanation. They are not past-paper questions: those are in the MDCAT past papers section.')} for u in _ms['units']],
                     'notes_intro': 'Notes for the NUMS MDCAT on points that the PMDC curriculum does not name. Start with the simple explanation, learn the difficult words with their Urdu meanings, then read the detailed notes.' if _nu else f'MDCAT {_ms["name"]} notes on the PMDC syllabus. Start with the simple explanation, learn the difficult words with their Urdu meanings, read the detailed notes, then test yourself.'})
        for u in [x for x in _ms['units'] if x['notes']]: NOTES[f"{_mn}|{u['name']}"] = {'title': u['name'], 'html': u['notes'].replace('@UP@', '../../')}
def SEC(sj, up):   # breadcrumb section and active nav tab for a subject
    if sj.get('mart'): return (up + 'pms-mental-ability.html', 'PMS Paper II: Mental Ability', 'pms')
    if sj.get('gre'): return (up + 'gre.html', 'GRE', 'gre')
    if sj.get('mdcat'): return (up + 'mdcat.html', 'MDCAT', 'mdcat')
    if sj.get('hat'): return (up + 'hat.html', 'HAT', 'gat')
    if sj.get('lat'): return (up + 'lat.html', 'LAT', 'gat')
    if sj.get('scp'): return (up + 'supreme-court.html', 'Supreme Court jobs', 'jobs')
    if sj.get('gat'): return (up + 'law-gat.html', 'LAW-GAT', 'gat')
    if sj.get('law'): return (up + 'law.html', 'Law', 'law')
    if sj.get('polsci'): return (up + 'political-science.html', 'Political Science', 'css')
    if sj.get('epc'): return (up + 'english-precis-composition.html', 'English Precis and Composition', 'english')
    if sj.get('eth'): return (up + 'pms-ethics.html', 'Ethics (PMS)', 'pms')
    if sj.get('swk'): return (up + 'job-tests.html', 'Other exams and job tests', 'jobs')
    if sj.get('ela'): return (up + 'elections-act-2017.html', 'Elections Act 2017', 'jobs')
    if sj.get('jud'): return (up + 'judicial.html', 'Judicial and legal exams', 'law')
    if sj.get('pmsu'): return (up + 'pms-urdu.html', 'Urdu (PMS)', 'pms')
    if sj.get('pj'): return (up + 'punjabi-css.html', 'Punjabi (CSS)', 'css')
    if sj.get('ps'): return (up + 'pashto-css.html', 'Pashto (CSS)', 'css')
    if sj.get('ia'): return (up + 'pms-international-affairs.html', 'International Affairs (PMS)', 'pms')
    if sj.get('paf'): return (up + 'pakistan-affairs.html', 'Pakistan Affairs (CSS)', 'css')
    if sj.get('csca'): return (up + 'css-current-affairs.html', 'Current Affairs (CSS)', 'css')
    if sj.get('ir'): return (up + 'international-relations.html', 'International Relations', 'css')
    if sj.get('usa'): return (up + 'history-of-usa.html', 'History of USA (CSS)', 'css')
    if sj.get('env'): return (up + 'environmental-science-css.html', 'Environmental Science (CSS)', 'css')
    if sj.get('gov'): return (up + 'governance-css.html', 'Governance and Public Policies (CSS)', 'css')
    if sj.get('pad'): return (up + 'public-administration-css.html', 'Public Administration (CSS)', 'css')
    if sj.get('ihc'): return (up + 'islamic-history-css.html', 'Islamic History and Culture (CSS)', 'css')
    if sj.get('euh'): return (up + 'european-history-css.html', 'European History (CSS)', 'css')
    if sj.get('psy'): return (up + 'psychology-css.html', 'Psychology (CSS)', 'css')
    if sj.get('gnd'): return (up + 'gender-studies-css.html', 'Gender Studies (CSS)', 'css')
    if sj.get('soc'): return (up + 'sociology-css.html', 'Sociology (CSS)', 'css')
    if sj.get('ant'): return (up + 'anthropology-css.html', 'Anthropology (CSS)', 'css')
    if sj.get('phl'): return (up + 'philosophy-css.html', 'Philosophy (CSS)', 'css')
    if sj.get('csl'): return (up + sj['csl']['hub'], sj['csl']['short'] + ' (CSS)', 'css')
    if sj.get('elt'): return (up + 'english-literature-css.html', 'English Literature (CSS)', 'css')
    if sj.get('phy'): return (up + 'physics-css.html', 'Physics (CSS)', 'css')
    if sj.get('chm'): return (up + 'chemistry-css.html', 'Chemistry (CSS)', 'css')
    if sj.get('ecn'): return (up + 'economics-css.html', 'Economics (CSS)', 'css')
    if sj.get('islc'): return (up + 'islamic-studies-css.html', 'Islamic Studies (CSS)', 'css')
    if sj.get('islcp'): return (up + 'islamic-studies-css-pms.html', 'Islamic Studies for CSS and PMS', 'css')
    if sj.get('gsa'): return (up + 'general-science-ability.html', 'General Science and Ability', 'css')
    return (up + 'mcqs.html', 'MCQs', 'mcqs')

def slugify(s, n=60):
    s = re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
    if len(s) > n:
        s = s[:n].rsplit('-', 1)[0]
    return s

for sj in data:
    sj['slug'] = slugify(sj['name'])
    seen = set()
    for t in sj['topics']:
        s = slugify(t['name'])
        while s in seen: s += '-2'
        seen.add(s); t['slug'] = s
    sj['count'] = sum(len(t['qs']) for t in sj['topics'])
    sj['ur'] = sj['name'] == 'Urdu' or bool(sj.get('pmsu')) or bool(sj.get('pj')) or bool(sj.get('ps'))
    for t in sj['topics']:
        t['path'] = f"mcqs/{sj['slug']}/{t['slug']}.html"
        t['note'] = NOTES.get(f"{sj['name']}|{t['name']}")
        t['npath'] = t['path'][:-5] + '-notes.html' if t['note'] else ''
        plain = t.get('xl') or t['name'] == sj['name'] or t['name'].startswith('Mixed ')
        t['title'] = f"{t['name']} MCQs" if plain or sj['name'] not in ('English', 'Urdu', 'Islamic Studies') else f"{sj['name']} MCQs: {t['name']}"
        if sj.get('compulsory'): t['title'] = f"{sj['name']} MCQs: {t['name']}"
        if sj.get('gat'): t['title'] = t['name'] if t['name'].startswith('Past LAW-GAT') else f"LAW-GAT MCQs: {t['name']}"
        if sj.get('scp'): t['title'] = f"Supreme Court Jobs MCQs: {t['name']}"
        if sj.get('jud'): t['title'] = f"Judicial Exams MCQs: {t['name']}"
        if sj.get('mdcat'): t['title'] = f"{sj['name']} MCQs: {t['name']}"
        if sj.get('mart'): t['title'] = f"Mental Ability MCQs: {t['name']}"
if os.path.exists(_NF):
    for _x in json.load(open(_NF, encoding='utf-8')):
        _n = NOTES.get(_x['key'])
        if _n and _x['find'] in _n['html']: _n['html'] = _n['html'].replace(_x['find'], _x['replace'])
        else: print('WARNING: notes_fixes matched nothing:', _x['key'], '|', _x['find'][:60])
# Seventh NFC Award (owner's directions, 23 Dec 2026, item 10): the provincial share was 56% in FY 2010-11 and 57.5% from
# FY 2011-12. Wherever a note gives 57.5 with no year near it, the year is added, so no note reads as if 57.5% applied from the start.
_NFC_RE = re.compile(r'(?<![\d.])57\.5\s?(percent|per cent|%)(?!\s*(?:from|in|after|\(56|,?\s*after))')
_nfc_n = 0
for _n in NOTES.values():
    _h = _n['html']
    if '57.5' not in _h or not re.search(r'NFC|Finance Commission', _h): continue
    def _nfc(m):
        global _nfc_n
        ctx = _h[max(0, m.start() - 500):m.end() + 250]
        if not re.search(r'NFC|Finance Commission|divisible', ctx) or re.search(r'(?<![\d.])56\s?(percent|per cent|%)|2010.{0,3}11|2011.{0,3}12', ctx): return m.group(0)
        _nfc_n += 1
        u = m.group(1)
        return f'{m.group(0)} from 2011–12 (56{"%" if u == "%" else " " + u} in the first year, 2010–11)'
    _n['html'] = _NFC_RE.sub(_nfc, _h)
print('NFC notes: years added in', _nfc_n, 'places')
# Owner's rule: never name the third-party sites whose counts or keys the owner's notes relied on (24 Dec 2026: four CSS subjects
# still said "by the count of cssprep"). Scrubbed here from every note and question, so a re-parsed file cannot bring it back.
_SCRUB = [(r',?\s*(?:by the count of|as listed by|according to)\s+cssprep\b', ''), (r'\bcssprep counts\b', 'past papers show'),
          (r'\bCssprep counts\b', 'Past papers show'), (r'\bthe cssprep key\b', 'the usual answer'), (r'\bcssprep\b', 'a past-paper compilation')]
def _scrub(x):
    if not isinstance(x, str) or 'ssprep' not in x: return x
    for a, b in _SCRUB: x = re.sub(a, b, x)
    return re.sub(r'(?i)cssprep', 'a past-paper compilation', x)
for _n in NOTES.values(): _n['html'] = _scrub(_n['html'])
for _s in data:
    for _t in _s['topics']:
        for _q in _t['qs']:
            for _k in ('q', 'a', 'ex', 'ref', 'src'): 
                if _k in _q: _q[_k] = _scrub(_q[_k])
            if 'o' in _q: _q['o'] = [_scrub(o) for o in _q['o']]
NOTE_COUNT = sum(1 for s in data for t in s['topics'] if t['note'])
# ---------- MCQ quality pass (Dec 2026, owner's assessment: no obvious wrong options) ----------
# 1) quality_fixes.json: better wrong options written by Justujuu for questions whose wrong options were
#    much shorter or plainly silly next to the right answer (kept by question text + answer text, so a
#    re-parse of the owner's files keeps the fix). 2) Rules: a date answer like "May 2024" among bare
#    years becomes "2024"; a lettered Article answer (10A) among plain numbers gets lettered neighbours.
QFIX = {(x['q'], x['a']): x['w'] for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'quality_fixes.json'), encoding='utf-8'))}
_YR = re.compile(r'^(1[0-9]{3}|20[0-9]{2})$')
_ART = ['2A', '10A', '19A', '25A', '63A', '140A', '175A', '203C', '270A']
QSTAT = collections.Counter()
def _qfix(q):
    o, a = q['o'], q['a']
    if re.match(r'Past paper', q.get('src') or ''): return    # review of 25 Dec 2026: past papers keep FPSC's options
    if not isinstance(o, list) or not (0 <= a < len(o)): return
    ans = o[a]
    w = QFIX.get((q['q'], ans))
    if w:
        it = iter(w); q['o'] = [ans if i == a else next(it, x) for i, x in enumerate(o)]; QSTAT['better wrong options'] += 1; return
    others = [x for i, x in enumerate(o) if i != a]
    m = re.search(r'\b(1[0-9]{3}|20[0-9]{2})\b', str(ans))
    if m and not _YR.match(str(ans).strip()) and others and all(_YR.match(str(x).strip()) for x in others) and m.group(1) not in others \
       and re.fullmatch(r'(?:(?:early|mid|late)\s+|(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+)?\d{4}', str(ans).strip()):
        o[a] = m.group(1); QSTAT['date answer made a bare year'] += 1; return
    if re.fullmatch(r'\d+[A-Z]', str(ans)) and others and all(re.fullmatch(r'\d+', str(x)) for x in others) and 'Article' in q['q']:
        pool = [x for x in _ART if x != ans and x not in o]
        k = 0
        for i in range(len(o)):
            if i != a and k < 2 and pool:
                o[i] = pool.pop(len(pool) // 2 if k else 0); k += 1
        QSTAT['lettered Article neighbours'] += 1
# 3) Questions that give their answer away in the question itself are left out (exact question text).
QDROP = {
    'Which option correctly describes Debt to equity denominator?',
    'Which concept, institution or provision matches this description? A federal investigation agency established under the FIA Act, 1974, for offences within its legal jurisdiction.',
    'ISSCR, the body that issues guidelines on stem-cell research, stands for the International Society for:',
    'The National Transmission and Despatch Company (NTDC) is responsible for electricity:',
    "Singapore's Protection from Online Falsehoods and Manipulation Act (POFMA) of 2019 mainly targets:",
    'Termez, the starting point of the planned Uzbekistan–Afghanistan–Pakistan railway, is in:',
    'In which city is Rawalpindi Cricket Stadium located?', 'In which city is Multan Cricket Stadium located?', 'In which city is Sheikhupura Stadium located?',
    'AFP (Agence France-Presse) is a news agency of which country?', 'APP (Associated Press of Pakistan) is a news agency of which country?', 'PTI (Press Trust of India) is a news agency of which country?',
    'Which country has Singapore as its capital?', 'Which country has Kuwait City as its capital?', 'What is the capital of Singapore?', 'Which country has Mexico City as its capital?',
    'Which description correctly matches Mount Kenya?', 'Which description correctly matches Mount Cameroon?', 'Which country has the capital Kuwait City?',
    'Which island or peninsula fits this description: shared by Indonesia and Papua New Guinea?',
    'Which Pakistani geographical feature or place fits this description: administrative capital of Gilgit-Baltistan?',
    'Which country is the capital city Kuwait City located in?', 'Which location or number is associated with Founding Bandung Conference city?',
    'What is the short form of BRICS forum?', 'What is the short form of Commonwealth of Nations?',
    'Which offence is punished under the ordinary dacoity penalty?', 'Which term denotes a magistrate\'s or court\'s inquiry other than a trial?',
    'Who must prove a fact especially within that person\'s own knowledge?', 'Where is Ziarat Residency located?', "What was Jauhar's pen name?",
    'At which conference were the Bretton Woods institutions conceived?',
}
for _s in data:
    for _t in _s['topics']:
        _n = len(_t['qs']); _t['qs'] = [q for q in _t['qs'] if not (isinstance(q, dict) and q['q'] in QDROP)]
        QSTAT['left out: answer in question'] += _n - len(_t['qs'])
        for _q in _t['qs']:
            if isinstance(_q, dict): _qfix(_q)
for _s in PAST:
    _n = len(_s['qs']); _s['qs'] = [q for q in _s['qs'] if q['q'] not in QDROP]; QSTAT['left out: answer in question'] += _n - len(_s['qs'])
for _s in PAST:
    for _q in _s['qs']: _qfix(_q)
print('quality pass:', dict(QSTAT))
import bank_audit
print('audit:', dict(bank_audit.run(data, PAST)))
# Quick-revision sheets (PMS GK review, 9 Dec 2026): a GK topic with no written notes gets a notes page listing every question
# with its answer and the explanation, built after the audit so the explanations are the final ones.
REV_SUBJ = {'Current Affairs', 'International Organizations', 'General', 'Geography', 'Computer Science and Information Technology', 'Everyday Science', 'Pakistan Studies', 'Islamic Studies'}
_nrev = 0
for sj in data:
    if sj['name'] not in REV_SUBJ: continue
    for t in sj['topics']:
        if t['note'] or t['name'].startswith('Mixed') or len(t['qs']) < 10: continue
        rows = ''.join(f'<tr><td>{e(q["q"])}</td><td><b>{e(q["o"][q["a"]])}</b>' + (f'<br><small>{e(q["ex"])}</small>' if q.get('ex') else '') + '</td></tr>'
                       for q in t['qs'] if not q.get('img'))
        t['note'] = {'title': t['name'], 'auto': True, 'html': '<p>Quick-revision sheet: every question in this topic with its answer and the key fact behind it. '
                     'Read it once, then test yourself.</p><div class="tscroll"><table class="qfacts"><tbody>' + rows + '</tbody></table></div>'}
        t['npath'] = t['path'][:-5] + '-notes.html'; _nrev += 1
print('quick-revision sheets:', _nrev)
if os.environ.get('JJ_DUMP'):
    json.dump({'data': data, 'past': PAST}, open(os.environ['JJ_DUMP'], 'w'), ensure_ascii=False, default=str)
# ---------- central question bank: labels on every topic (bank_labels.py) ----------
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bank_labels as BL, fnmatch
LBL = {k: [] for k in BL.LABELS}      # label -> [(subject, topic)]
for sj in data:
    for t in sj['topics']:
        t['labels'] = []
        for sn, pat, labs in BL.RULES:
            if sn == sj['name'] and (pat is None or re.search(pat, t['name'])):
                for l in labs:
                    assert l in BL.LABELS, f'unknown label {l}'
                    if l not in t['labels']: t['labels'].append(l)
        for l in t['labels']: LBL[l].append((sj['name'], t['name']))
        if not t['labels']: print(f'WARNING: topic without a label (add a RULES line in bank_labels.py): {sj["name"]} | {t["name"]}')
for l, ks in LBL.items():
    if not ks: print(f'WARNING: label with no topics: {l}')
def area_labels(ex, area):
    if len(area) > 3: return list(area[3])
    for pat, m in BL.AREA_LABELS.items():
        if fnmatch.fnmatch(ex['slug'], pat):
            for pre, labs in m.items():
                if area[0].startswith(pre): return labs
    return []
TOPIC = {(s['name'], t['name']): (s, t) for s in data for t in s['topics']}
# real past-paper questions join the bank (labels in BL.PAST_LABELS); each question shows its paper, e.g. [PMS GK 2016]
PAST_SUBJ = 'Past PPSC papers'
for _ps in PAST:
    _labs = BL.PAST_LABELS.get(_ps['name'], [])
    if not _labs: print(f'WARNING: past-paper subject without labels: {_ps["name"]}'); continue
    _slug = slugify(_ps['name'])
    _t = {'name': f'Past PPSC papers: {_ps["name"]}', 'slug': 'past-' + _slug, 'path': f'past-papers/{_slug}.html', 'npath': '', 'note': None, 'labels': _labs,
          'qs': [dict({'q': f'{q["q"]} [{q["src"]}]', 'o': q['o'], 'a': q['a'], 'pastp': 1}, **{k: q[k] for k in ('ex', 'ref', 'lv') if q.get(k)})
                 for q in _ps['qs']]}
    TOPIC[(PAST_SUBJ, _ps['name'])] = ({'name': PAST_SUBJ}, _t)
    for l in _labs: LBL[l].append((PAST_SUBJ, _ps['name']))
TOTAL = sum(s['count'] for s in data)
NTOP = sum(len(s['topics']) for s in data)
fmt = lambda n: f'{n:,}'

shutil.rmtree(PUB, ignore_errors=True)  # only the generated site folder is replaced
os.makedirs(os.path.join(PUB, 'assets')); os.makedirs(os.path.join(PUB, 'data')); os.makedirs(os.path.join(PUB, 'mcqs'))
urls = []

from urllib.parse import quote, urlencode
UR_MOTTO = 'تعلیم اور پیشہ ورانہ رہنمائی، سب کے لیے مفت'
ASK_UR = 'مقابلے کے امتحان، تیاری یا کیریئر کے بارے میں کوئی بھی سوال پوچھیں'
UR_TEXT = quote(''.join(sorted(set('جستجو' + UR_MOTTO.replace(' ', '') + ASK_UR.replace(' ', '')))))
LOGO = '''<svg width="34" height="34" viewBox="0 0 34 34" aria-hidden="true"><circle cx="14" cy="14" r="10.5" fill="none" stroke="#fff" stroke-width="2.6"/><circle cx="14" cy="14" r="5.2" fill="#d23f5a"/><path d="M21.8 21.8 30 30" stroke="#fff" stroke-width="3.4" stroke-linecap="round"/></svg>'''

def exam_cat(slug):
    """The corner an exam belongs to: (hub page, name, menu key)."""
    if slug.startswith('ppsc-pms'): return ('pms.html', 'PMS', 'pms')
    if slug.startswith('css-'): return ('css-corner.html', 'CSS', 'css')
    if slug.startswith('judicial-'): return ('judicial.html', 'Judicial and legal exams', 'law')
    if slug.startswith(('hec-law-gat', 'hec-lat', 'supreme-court-')) or slug == 'punjab-cnf-assistant-director-legal-2027': return ('law.html', 'Law and Judiciary', 'law')
    if slug.startswith('hec-'): return ('hec-tests.html', 'HEC tests: HAT', 'jobs')
    if slug.startswith('mdcat-'): return ('mdcat.html', 'MDCAT', 'mdcat')
    if slug.startswith('gre-'): return ('gre.html', 'GRE', 'jobs')   # listed with the other exams; menu tab GRE (_cat_active)
    return ('job-tests.html', 'Other exams and job tests', 'jobs')
def _cat_active(path):
    if path == 'govt-jobs.html': return 'govjobs'
    if path.startswith('exams/gre-'): return 'gre'
    if path.startswith('exams/'): return exam_cat(path[6:-5])[2]
    if path in ('pms.html', 'pms-syllabus.html', 'pms-mental-ability.html', 'pms-mental-ability-guide.html', 'pms-urdu.html', 'pms-ethics.html', 'pms-international-affairs.html'): return 'pms'
    if path in ('css-corner.html', 'css.html', 'css-syllabus.html', 'css-written.html', 'css-past-papers.html', 'css-current-affairs.html', 'history-of-usa.html', 'islamic-studies-css.html', 'punjabi-css.html', 'pashto-css.html', 'environmental-science-css.html', 'physics-css.html', 'chemistry-css.html', 'economics-css.html', 'governance-css.html', 'public-administration-css.html', 'islamic-history-css.html', 'european-history-css.html', 'psychology-css.html', 'gender-studies-css.html', 'sociology-css.html', 'anthropology-css.html', 'philosophy-css.html', 'english-literature-css.html') or path in CSL_HUBS or path.startswith('css-past-papers/'): return 'css'
    if path in ('law.html', 'lat.html', 'law-gat.html', 'supreme-court.html', 'elections-act-2017.html', 'judicial.html') or path.startswith(('mcqs/law-gat', 'mcqs/constitutional-law', 'mcqs/elections-act', 'notes/constitutional-cases', 'mcqs/supreme-court', 'judicial/', 'mcqs/judicial-exams', 'notes/judicial-')): return 'law'
    if path in ('gk-current-affairs.html', 'international-events.html', 'pakistan-economy-statistics.html') or path.startswith(('world/', 'mcqs/current-affairs', 'mcqs/general', 'mcqs/geography', 'mcqs/international-organizations')): return 'gk'
    if path == 'mdcat.html' or path.startswith(('mdcat/', 'mcqs/mdcat-')): return 'mdcat'
    if path == 'gre.html' or path.startswith(('gre/', 'mcqs/gre-')): return 'gre'
    if path in ('job-tests.html', 'hec-tests.html', 'hat.html', 'typing-test.html', 'ajk-education-jobs-2026.html', 'exam-calendar.html') or re.match(r'(kppsc|spsc|bpsc|ppsc)-jobs-|ecp-|punjab-cnf', path): return 'jobs'
    return ''
# Code version tag (13 Dec 2026): a phone with an old saved app.js or firebase-config.js ran in preview mode after the Firebase
# switch. Every page now carries the Firebase settings inline and links the code as file?v=<hash>, so a new build is always fresh.
import hashlib as _hl
_ASSET_V = _hl.md5(b''.join(open(os.path.join(SRC, f), 'rb').read() for f in ('app.js', 'revise.js', 'style.css', 'english.js', 'gre.js', 'mdcat.js', 'community-lib.js', 'community.js', 'community-desk.js', 'firebase-config.js') if os.path.exists(os.path.join(SRC, f)))).hexdigest()[:8]
_FC_SRC = os.path.join(SRC, 'firebase-config.js')
_FC_INLINE = re.sub(r'/\*.*?\*/', '', open(_FC_SRC).read(), flags=re.S).strip() if os.path.exists(_FC_SRC) else ''
JOB_CLOSE = {}   # job-advertisement page -> last date (ISO), filled from UPCOMING
_DESC_SEEN = {}   # SEO (24 Dec 2026): no two pages share a description
# Search visibility (owner, 29 Dec 2026). NOINDEX: tools, personal screens and app screens with no study text; Google may
# read them (never block them in robots.txt, or it cannot see the tag) but does not list them, and they stay out of the sitemap.
NOINDEX = {'login.html', 'account.html', '404.html', 'answer-desk.html', 'offline.html', 'start.html', 'start-exams.html', 'start-more.html',
           'search.html', 'revision.html', 'community-ask.html', 'community-me.html', 'community-desk.html', 'community-shell.html', 'english/my-progress.html', 'gre/my-progress.html', 'mdcat/my-progress.html', 'mdcat/my-plan.html', 'exams/supreme-court-ldc-protocol-2026.html'}
# CANON: a page that is over 90% the same text as another page names that page as the original (both stay open to students).
CANON = {'notes/judicial-law-specific-relief-act-1877/chapter-9-receivers.html': 'notes/judicial-law-code-of-civil-procedure-1908/chapter-11-interim-relief-arrest-and-attachment-before-judgment-injunc',
         'notes/judicial-law-code-of-criminal-procedure-1898/chapter-7-confessions-and-statements-of-the-accused.html': 'notes/judicial-law-qanun-e-shahadat-order-1984/chapter-5-confessions',
         'mcqs/international-affairs-for-pms/contemporary-global-and-regional-issues-affecting-pakistan-notes.html': 'mcqs/international-relations/contemporary-issues-great-power-policies-kashmir-and-notes'}
def page(path, title, desc, body, active='', urdu=False, head_extra='', og='assets/og.png'):
    depth = path.count('/')
    root = '/' if path in ('404.html', 'community-shell.html') else '../' * depth
    if re.match(r'(mdcat[./]|mcqs/mdcat|exams/mdcat)', path): body += f'<script src="{root}assets/mdcat.js?v={_ASSET_V}" defer></script>'
    if path.startswith(('mdcat', 'mcqs/mdcat', 'exams/mdcat')) and 'class="crumb"' in body:   # MDCAT technical audit, 29 Dec 2026 (item 14)
        _cr = re.search(r'<p class="crumb">(.*?)</p>', body, re.S).group(1); _it = []
        for _pt in _cr.split(' › '):
            _hm = re.search(r'href="([^"]+)"', _pt); _nm = html.unescape(re.sub(r'<[^>]+>', '', _pt)).strip()
            _u = DOMAIN + '/' + re.sub(r'(^|/)index$', '', re.sub(r'\.html(?=#|$)', '', os.path.normpath(os.path.join(os.path.dirname(path), _hm.group(1))))) if _hm else ''
            if _nm: _it.append({'@type': 'ListItem', 'position': len(_it) + 1, 'name': _nm, **({'item': _u} if _u else {})})
        head_extra += '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': _it}, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    canon = DOMAIN + '/' + ('' if path == 'index.html' else path[:-5])
    if path in CANON: canon = DOMAIN + '/' + CANON[path]
    elif path not in NOINDEX: urls.append(canon)
    if path in NOINDEX and 'name="robots"' not in head_extra: head_extra = '<meta name="robots" content="noindex">' + head_extra
    fonts = 'https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600;700&display=swap'
    ur_font = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Nastaliq+Urdu:wght@400;700&display=swap">' if urdu else
               '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Nastaliq+Urdu&display=swap&text=' + UR_TEXT + '">')
    def nav(href, label, key, ext=False):
        cur = ' aria-current="page"' if key == active else ''
        tgt = ' target="_blank" rel="noopener"' if ext else ''
        return f'<a href="{href}"{cur}{tgt}>{label}</a>'
    # SEO (owner, 24 Dec 2026, item 12): a description already used by another page gets this page's own title in front,
    # and only the page's first <h1> stays a main heading (notes converted from Word sometimes carry their own).
    if desc in _DESC_SEEN and _DESC_SEEN[desc] != path:
        desc = (title.split('|')[0].strip() + ': ' + desc)[:300]
    _DESC_SEEN.setdefault(desc, path)
    _h1 = body.find('<h1')
    if _h1 >= 0 and body.find('<h1', _h1 + 3) >= 0:
        _end = body.find('</h1>', _h1) + 5
        body = body[:_end] + re.sub(r'<(/?)h1\b', r'<\1h2', body[_end:])
    # audit J36/J37: blank and repeated element IDs, contents links that point to "#", and broken in-page links in notes
    if ' id="' in body:
        _n = [0]; _blank = []
        def _bid(m):
            _n[0] += 1; i = f'sec-{_n[0]}'; _blank.append(i); return f' id="{i}"'
        body = re.sub(r' id=""', _bid, body)
        if _blank:
            def _toc(m):
                it = iter(_blank)
                return re.sub(r'href="#"', lambda _m: f'href="#{next(it, "")}"', m.group(0))
            body = re.sub(r'<nav class="toc".*?</nav>', _toc, body, count=1, flags=re.S)
        _seen = collections.Counter()
        def _did(m):
            v = m.group(1); _seen[v] += 1
            return m.group(0) if _seen[v] == 1 else f' id="{v}-{_seen[v]}"'
        body = re.sub(r' id="([^"]+)"', _did, body)
        if path.startswith('notes/') or path.endswith('-notes.html'):
            _ids = set(re.findall(r' id="([^"]+)"', body)) | {'main', 'top', 'qablock', 'review', 'leading-cases'}
            body = re.sub(r'<a href="#([^"]+)">(.*?)</a>', lambda m: m.group(0) if m.group(1) in _ids else m.group(2), body)
    # audit J32: every table that is not a stacked (phone-friendly) table scrolls inside its own box, so it never widens the page
    if '<table' in body:
        body = re.sub(r'(?<!<div class="scroll">)(<table\b(?![^>]*class="[^"]*\bstack)[^>]*>.*?</table>)', r'<div class="scroll">\1</div>', body, flags=re.S)
    jc = JOB_CLOSE.get(path)
    closebar = ''
    if jc:
        _jd = _dt.date.fromisoformat(jc[:10]); _jf = f'{_jd.day} {_jd:%B %Y}' + (', ' + _dt.datetime.strptime(jc[11:16], '%H:%M').strftime('%I:%M %p').lstrip('0').lower().replace(':00 ', ' ') if 'T' in jc else '')
        if _jd < _dt.date.today():
            title = re.sub(r'Last Date [^|]+', 'Applications Closed ', title).replace('  ', ' ')
            closebar = (f'<div class="closebar closed"><div class="wrap"><b>Applications closed on {_jf}.</b> This page stays up so that you can prepare for the test; '
                        f'it is updated when the commission announces the test. <a href="{root}job-tests.html">Jobs open now</a></div></div>\n')
        else:
            closebar = (f'<div class="closebar" data-closebar="{jc}" data-closetext="{_jf}"><div class="wrap"><b>Last date to apply: {_jf}.</b> '
                        f'<span data-dleft="{jc}"></span> <a href="{root}job-tests.html">All jobs open now</a></div></div>\n')
    ca = _cat_active(path)
    _CFCAT = {'css': 'css', 'pms': 'pms', 'pmsgk': 'pms', 'jobs': 'jobs', 'govjobs': 'jobs', 'law': 'law', 'english': 'english', 'gre': 'gre', 'mdcat': 'mdcat', 'gk': 'general'}   # community category of a page
    if ca and active not in ('pmsgk', 'english', 'home'): active = ca
    # menu (owner's directions, 23 Dec 2026): the six main categories in the strip, then MCQs, Ask and Feedback; the rest under "More"
    main = [nav(root + 'index.html', 'Home', 'home'), nav(root + 'pms-gk.html', 'PMS GK', 'pmsgk'), nav(root + 'css-corner.html', 'CSS', 'css'), nav(root + 'pms.html', 'PMS', 'pms'), nav(root + 'mdcat.html', '🩺 MDCAT', 'mdcat'),
            nav(root + 'job-tests.html', 'Other exams and jobs', 'jobs'), nav(root + 'govt-jobs.html', '🏛️ Govt jobs', 'govjobs'), nav(root + 'law.html', 'Law and Judiciary', 'law'), nav(root + 'english.html', 'English', 'english'),
            nav(root + 'gk-current-affairs.html', 'GK and Current Affairs', 'gk'), nav(root + 'gre.html', 'GRE', 'gre'), nav(root + 'mcqs.html', 'MCQs', 'mcqs'), nav(root + 'ask.html', '🙋 Ask a question', 'ask'), nav(root + 'feedback.html', 'Feedback', 'feedback')]
    navs = ''.join(main[:11])   # MDCAT joined the strip 29 Dec 2026 (owner)   # Govt jobs board joined the strip 29 Dec 2026 (owner)   # GRE joined the strip 28 Dec 2026 (owner)   # owner, 24 Dec 2026 (simplify the menu): Home, PMS GK and the six categories; MCQs, Ask and Feedback are under More
    navs_all = '<a href="/community" data-cf hidden>💬 Community</a>' + ''.join(main[:11] + [nav(root + 'exam-calendar.html', '📅 Exam calendar', 'cal'), nav(root + 'exams.html', 'All exams and mocks', 'exams'), main[11],
                       nav(root + 'past-papers.html', 'Past Papers', 'past'), nav(root + 'notes.html', 'Notes', 'notes'), nav(root + ECS_PAGE, '📊 Economy in numbers', 'notes'),
                       nav(root + 'international-events.html', 'International Events', 'world'), nav(root + 'hec-tests.html', 'HEC tests: LAW-GAT, LAT, HAT', 'hec'),
                       nav(root + 'skills.html', 'Practise by skill', 'skills'), nav(root + 'revision.html', 'My revision', 'rev'),
                       nav(root + 'search.html', 'Search', 'search'), nav(root + 'app.html', 'Get the app', 'app'), main[12], main[13], nav(YT, 'YouTube', 'yt', True)])
    appbar = '' if path != 'index.html' else (f'<div class="appbar" role="region" aria-label="Justujuu app"><div class="wrap">'
              f'<img src="{root}assets/icons/icon-192.png" alt="" width="40" height="40">'
              f'<p><b>📲 Get the free Justujuu app</b><span>All MCQs, notes and mocks on your phone · practise without internet</span></p>'
              f'<button type="button" class="abtn" data-install hidden>Install now</button><a class="abtn" href="{root}app.html" data-install-alt>Get the app</a>'
              f'<button type="button" class="ax" data-appbar-close aria-label="Hide">✕</button></div></div>\n')
    # Ask Justujuu (owner, 16 Dec 2026): a banner under the header on every page (✕ hides it for 3 days), and at the foot of content pages
    # the questions students asked from that page + an "Ask" link (filled in by app.js from Firestore qa/).
    no_ask = path in ('ask.html', 'answer-desk.html', 'login.html', 'account.html', '404.html', 'offline.html') or path.startswith(('start', 'community'))
    # owner's directions, 23 Dec 2026 (item 1): this bar repeated the menu tab, the home-page box and the box at the foot of each page, so it is off.
    askbar = '' if True else (f'<div class="askbar" role="region" aria-label="Ask Justujuu"><div class="wrap"><i aria-hidden="true">🙋</i>'
              f'<p><b>New: Ask Justujuu</b><span>Ask any question about competitive exams, your preparation or your career. The Justujuu team answers.</span><span lang="ur">{ASK_UR}</span></p>'
              f'<a class="abtn" href="{root}ask.html">Ask a question</a><button type="button" class="ax" data-askbar-close aria-label="Hide">✕</button></div></div>\n')
    qa_block = '' if (no_ask or path in ('index.html', 'privacy.html', 'about.html', 'feedback.html', 'app.html', 'search.html', 'revision.html')) else (
        f'<section class="band qablock" data-qablock data-cfcat="{_CFCAT.get(ca or active, "")}"><div class="wrap"><h2>Questions from students</h2><div data-qalist></div>'
        f'<div class="qaask"><p><b>Have a question about this page, your exam or your career?</b> Ask the Justujuu team; the answer will appear here.</p>'
        f'<a class="btn" href="{root}ask.html?{e(urlencode({"from": "/" + path, "t": title.split("|")[0].strip()[:180]}))}">Ask a question</a></div></div></section>')
    eng_js = (f'\n<a class="fbfloat" href="{root}english.html#feedback">💬 Feedback</a>\n<script src="{root}assets/english.js?v={_ASSET_V}"></script>') if active == 'english' else ('' if active in ('feedback', 'community') else f'\n<a class="fbfloat" href="{root}feedback.html">💬 Feedback</a>')
    foot_subj = ''.join(f'<a href="{root}mcqs/{s["slug"]}.html">{e(s["name"])}</a>' for s in data[:8])
    foot_subj2 = ''.join(f'<a href="{root}mcqs/{s["slug"]}.html">{e(s["name"])}</a>' for s in data[6:])
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="google-site-verification" content="O2vsJPGBA8Wym576s4DJzFSBt_ttSa5kUs8Y2j0ErUU">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-STEM4RDFJD"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());(function(){{var a=false,d=false;try{{a=matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;d=/[?&]gadebug=1/.test(location.search)||sessionStorage.getItem('jj_gadebug')==='1';if(d)sessionStorage.setItem('jj_gadebug','1');}}catch(e){{}}gtag('set','user_properties',{{app_mode:a?'installed_app':'browser'}});var c={{app_mode:a?'installed_app':'browser'}};if(d)c.debug_mode=true;if(location.search&&/[?&]q=/.test(location.search))c.page_location=location.origin+location.pathname;gtag('config','G-STEM4RDFJD',c);}})();</script>
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canon}">
<meta property="og:site_name" content="Justujuu">
<meta property="og:image" content="{DOMAIN}/{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<script>try{{if(matchMedia('(display-mode: standalone)').matches||navigator.standalone||+localStorage.getItem('jj_appbar_x')>Date.now())document.documentElement.classList.add('noappbar');if(+localStorage.getItem('jj_askbar_x')>Date.now())document.documentElement.classList.add('noaskbar')}}catch(e){{}}</script>
<link rel="manifest" href="{root}manifest.webmanifest">
<link rel="apple-touch-icon" href="{root}assets/icons/apple-touch-icon.png">
<meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Justujuu">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{fonts}">
{ur_font}
<link rel="stylesheet" href="{root}assets/style.css?v={_ASSET_V}">
{head_extra}
</head>
<body data-root="{root}"{" data-nolect=\"1\"" if not VIDEOS else ""}>
<a class="skip" href="#main">Skip to main content</a>
{appbar}<header class="top"><div class="wrap">
<button type="button" class="appback" onclick="history.length>1?history.back():location.href='{root}start.html'" aria-label="Back">‹</button><a class="brand" href="{root}index.html" aria-label="Justujuu home">{LOGO}<span>Justujuu</span><small lang="ur">جستجو</small></a>
<nav class="nav" aria-label="Main">{navs}</nav><details class="navmore"><summary aria-label="More: all sections">More ▾</summary><div class="navpanel">{navs_all}</div></details><a class="revlink srchlink" href="{root}search.html" title="Search all MCQs" aria-label="Search">🔍<span>Search</span></a><a class="revlink" href="{root}revision.html" title="My revision: daily challenge, saved questions and mistakes">📌<span>Revise</span><b id="revCount" hidden></b></a><a class="cta" id="authLink" href="{root}login.html">Log in</a>
</div></header>
{askbar}<main id="main">
{closebar}{body}
{qa_block}
</main>
<footer class="band"><div class="wrap">
<div><h3>Justujuu <span lang="ur" style="font-family:'Noto Nastaliq Urdu',serif;font-weight:400">جستجو</span></h3><p class="motto-f">A completely free educational and professional resource<br><span lang="ur">تعلیم اور پیشہ ورانہ رہنمائی، سب کے لیے مفت</span></p><p>MCQs, study notes and mock tests for PPSC, PMS, CSS and other competitive exams in Pakistan. No fees, ever.</p><a href="{YT_SUB}" target="_blank" rel="noopener">Subscribe on YouTube</a><br><a href="{WA}" target="_blank" rel="noopener">Follow on WhatsApp</a></div>
<div><h3>Subjects</h3>{foot_subj}<a href="{root}mcqs.html"><b>All subjects ›</b></a></div>
<div><h3>Exams</h3><a href="{root}mdcat.html">MDCAT</a><a href="{root}pms.html">PMS</a><a href="{root}pms-gk.html">PMS GK guide and plan</a><a href="{root}pms-syllabus.html">PMS syllabus</a><a href="{root}css-corner.html">CSS</a><a href="{root}css-written.html">CSS 2027 written exam plan</a><a href="{root}css.html">CSS at a glance</a><a href="{root}css-syllabus.html">CSS syllabus</a><a href="{root}css-past-papers.html">CSS past papers</a><a href="{root}english.html">CSS English</a><a href="{root}job-tests.html">Job tests</a><a href="{root}hec-tests.html">LAW-GAT, LAT and HAT</a><a href="{root}exams.html">All exams and mock tests</a></div><div><h3>Site</h3><a href="{root}mcqs.html">All MCQs</a><a href="{root}past-papers.html">Past papers</a><a href="{root}notes.html">Study notes</a><a href="{root}skills.html">Practise by skill</a><a href="{root}international-events.html">International Events</a><a href="{root}search.html">Search MCQs</a><a href="{root}law.html">Law for CSS and PMS</a><a href="{root}app.html">Get the app</a><a href="{root}ask.html">Ask a question</a><a href="{root}feedback.html">Feedback</a><a href="{root}account.html">My results</a><a href="{root}editorial-policy.html">How we check content</a><a href="{root}about.html">About and contact</a><a href="{root}privacy.html">Privacy policy</a></div>
</div><div class="wrap"><p style="margin:18px 0 0;font-size:14px">© {YEAR} Justujuu. All rights reserved.</p></div></footer>
<nav class="tabbar" aria-label="App"><a href="{root}start.html"><i><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 10v9.5h13V10"/><path d="M10 19.5v-5h4v5"/></svg></i>Home</a><a href="{root}mcqs.html"><i><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z"/><path d="M4 20.5A2.5 2.5 0 0 0 6.5 21H20"/><path d="M9 8h6M9 12h4"/></svg></i>MCQs</a><a href="{root}exams.html"><i><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13.5" r="7.5"/><path d="M12 9.5v4l2.5 2M9.5 2.5h5"/></svg></i>Mocks</a><a href="{root}revision.html"><i><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12v18l-6-4.5L6 21z"/></svg></i>Revise</a><a href="{root}search.html"><i><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/></svg></i>Search</a></nav>
<script>{_FC_INLINE}</script>
<script src="{root}assets/app.js?v={_ASSET_V}"></script>
<script src="{root}assets/revise.js?v={_ASSET_V}"></script>{eng_js}
</body>
</html>
'''

def write(path, content):
    full = os.path.join(PUB, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(content)

def yt_band(compact=False):
    return f'''<section class="band soft"><div class="wrap yt">
<div><h2>Watch lectures on Justujuu <span lang="ur" style="font-family:'Noto Nastaliq Urdu',serif;font-weight:400">جستجو</span></h2>
<p>Free lectures on YouTube, free practice here. Our aim is simple: <b>a completely free educational and professional resource</b>. Watch the explanation, then practise the MCQs on this site.</p>
<div class="btns"><a class="btn red" href="{YT_SUB}" target="_blank" rel="noopener">Subscribe</a><a class="btn ghost" href="{YT}" target="_blank" rel="noopener">Open channel</a><a class="btn wabtn" href="{WA}" target="_blank" rel="noopener">{WA_SVG} WhatsApp channel</a></div></div>
<button type="button" class="ytbox" data-list="{YT_LIST}" aria-label="Play latest videos from Justujuu"><span><span class="play"><svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z" fill="#fff"/></svg></span>Play latest videos</span></button>
</div></section>'''

def jsonblob(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

# Final pass before the data files (owner, 24 Dec 2026, items 2 and 17):
# 1. facts.json "fix" lists: one place to bring a fact's wording into line everywhere it appears (questions, explanations, notes).
_FACTS = json.load(open(os.path.join(os.path.dirname(SRC_JSON), 'facts.json'), encoding='utf-8'))
_ffix = collections.Counter()
def _factfix(x):
    if not isinstance(x, str): return x
    for f in _FACTS:
        for a, b in f.get('fix', []):
            if a in x: x = x.replace(a, b); _ffix[f['id']] += 1; _fused.add(a)
    return x
_fused = set()
for _n in NOTES.values(): _n['html'] = _factfix(_n['html'])
# FY2025-26 national accounts in the December 2026 editions of three subjects' notes (owner's files, 27 Dec 2026): they give the June
# Economic Survey's first estimates in many new wordings that the exact facts.json pairs cannot reach. The NAC revision of 19 October
# 2026 (PBS) replaces them, except where the Survey is named just before (the Survey's own figure stays there).
_FY26_SUBJ = ('CSS Current Affairs', 'Pakistan Affairs', 'Economics for CSS')
_FY26 = [(r'three, four, six: growth 3\.7, services 4\.1, LSM 6\.1\.', 'growth 3.65, services 3.81, LSM 5.01 (revised national accounts, October 2026).'),
         (r'Rs ?126\.9 trillion', 'Rs126.36 trillion'), (r'(?:about )?(?:US)?\$ ?452(?:\.1)? billion', 'US$450.4 billion'),
         (r'(?:US)?\$ ?1,901', 'US$1,896'), (r'(?:US)?\$ ?1,751', 'US$1,753'),
         (r'(<th>)2\.89 percent(</th>)', r'\g<1>3.50 percent (Survey: 2.89)\2'), (r'(<th>)3\.51 percent(</th>)', r'\g<1>3.34 percent (Survey: 3.51)\2'),
         (r'(<th>)4\.09 percent(</th>)', r'\g<1>3.81 percent (Survey: 4.09)\2'),
         (r'[Aa]griculture 2\.89', lambda m: m.group(0)[0] + 'griculture 3.50'), (r'industry 3\.51', 'industry 3.34'), (r'services 4\.09', 'services 3.81'),
         (r'industry grew 3\.51 percent', 'industry grew 3.34 percent'), (r'LSM (?:grew )?6\.1( percent)?', lambda m: m.group(0).replace('6.1', '5.01')),
         (r'large-scale manufacture 6\.1', 'large-scale manufacture 5.01'), (r'FY2024-25 about 3\.2 percent', 'FY2024-25 3.11 percent (revised)'),
         (r'about 3\.2 per cent in FY2024-25', '3.11 per cent in FY2024-25 (revised)'), (r'\(3\.18% in 2024-25, revised', '(3.11% in 2024-25, revised')]
_G37 = re.compile(r'3\.7( ?(?:percent|per cent|%))')
_FY26CTX = re.compile(r'2025-26|FY ?2026|FY26|four years|target 4\.2|[Gg]rowth|grew')
_fy26n = collections.Counter()
def _fy26(h):
    out, pos = [], 0
    def keep(i):   # the Survey is named in the same sentence, list item or table row
        st = max(h.rfind(t, 0, i) for t in ('<li', '<tr', '. ', '<p', '<h'))
        en = min([x for x in (h.find(t, i) for t in ('</li>', '</tr>', '. ', '</p>')) if x >= 0] or [len(h)])
        return 'Survey' in h[max(st, 0):en]
    for a_, b_ in _FY26:
        def f(m, b_=b_):
            if keep(m.start()): return m.group(0)
            _fy26n['n'] += 1
            return b_(m) if callable(b_) else m.expand(b_)
        h = re.sub(a_, f, h)
    def g(m):
        if keep(m.start()) or not _FY26CTX.search(h[max(0, m.start() - 120):m.end() + 60]): return m.group(0)
        _fy26n['n'] += 1; return '3.65' + m.group(1)
    h = _G37.sub(g, h)
    def note(m):   # a list item or paragraph that keeps the Survey's figures: the revised ones beside them
        x = m.group(2)
        if 'Survey' in x and 'revised' not in x and re.search(r'452(?:\.1)? billion|1,901|126\.9 trillion|3\.7 ?(?:percent|per cent|%)', x):
            _fy26n['note'] += 1
            return f'<{m.group(1)}>{x} (Revised national accounts, 19 October 2026: growth 3.65 percent, US$450.4 billion, US$1,896 per head.)</{m.group(1)}>'
        return m.group(0)
    return re.sub(r'<(li|p)>((?:(?!</?(?:li|p)[ >]).)*?)</\1>', note, h, flags=re.S)
for _k, _n in NOTES.items():
    if _k.split('|')[0] in _FY26_SUBJ: _n['html'] = _fy26(_n['html'])
for _b in BOOKS:                       # notes-only books and judicial packages too (content audit, 25 Dec 2026)
    for _c in _b.get('chapters', []):
        if isinstance(_c.get('html'), str): _c['html'] = _factfix(_c['html'])
for _b in BOOKS:
    if _b.get('subject') in _FY26_SUBJ:
        for _c in _b.get('chapters', []): _c['html'] = _fy26(_c['html'])
print('FY2025-26 revised national accounts in the new notes:', _fy26n['n'], '· notes beside Survey figures', _fy26n['note'])
_dd = 0
for _s in data:
    _seen = set()
    for _t in _s['topics']:
        for _q in _t['qs']:
            for _k in ('q', 'ex'):
                if _k in _q: _q[_k] = _factfix(_q[_k])
            _q['o'] = [_factfix(o) for o in _q['o']]
        # 2. an exact repeat (same question and answer) inside one subject is left out, whatever fix made it identical
        _keep = []
        for _q in _t['qs']:
            _key = (re.sub(r'\s+', ' ', _q['q'].strip().lower()), str(_q['o'][_q['a']]).strip().lower())
            if _key in _seen: _dd += 1; continue
            _seen.add(_key); _keep.append(_q)
        _t['qs'] = _keep
print('final pass: facts brought into line', sum(_ffix.values()), '· exact repeats left out', _dd)
for _f in _FACTS:
    for _a, _b2 in _f.get('fix', []):
        if _a not in _fused: print('FACTS WARNING: fix matched nothing:', _f['id'], '|', _a[:80].replace('\n', ' '))
# topic names shared by two subjects get the subject in the page title (SEO: no duplicate titles)
# Review of 25 Dec 2026: a past-paper question keeps the paper's own option order in every test (flag 1 at the
# end of its row; app.js mixOpts leaves it alone). Topic rows: [q, o, a, img, ex, ref, 1]; mock rows: index 7.
_isp = lambda q: 1 if q.get('pastp') or q.get('fixo') or re.match(r'Past paper', q.get('src') or '') else 0
def _qrow(q):
    r = [q['q'], q['o'], q['a']]
    if _isp(q): return r + [q.get('img', ''), q.get('ex', ''), q.get('ref', ''), 1]
    return r + ([q.get('img', ''), q.get('ex', ''), q.get('ref', '')] if q.get('ex') or q.get('ref') else [q['img']] if q.get('img') else [])
_TTL_DUP = collections.Counter(t['title'] for _s in data for t in _s['topics'] if t.get('title'))
# ---------- data files ----------
for sj in data:
    d = {'name': sj['name'], 'slug': sj['slug'], 'topics': [{'name': t['name'], 'slug': t['slug'], 'notes': bool(t['note']), 'qs': [_qrow(q) for q in t['qs']]} for t in sj['topics']]}
    open(os.path.join(PUB, 'data', sj['slug'] + '.json'), 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, separators=(',', ':')))

# ---------- exams announced (syllabus covered on this site) ----------
ALL = None
def docs(sname): return [t['name'] for t in TOPIC_LIST(sname) if not t.get('xl')]
def TOPIC_LIST(sname): return next(x for x in data if x['name'] == sname)['topics']
def every(sname): return [(sname, t['name']) for t in TOPIC_LIST(sname)]
CA, PS, BS, ES, FS, CS = 'Current Affairs', 'Physical Sciences', 'Biological Sciences', 'Environment Studies', 'Food Sciences', 'Computer Science and Information Technology'
import datetime as _dt
LVNAME = {1: 'Basic', 2: 'Intermediate', 3: 'Advanced'}
def lvchip(q):
    """Estimated difficulty chip shown after the question (bank_audit.level)."""
    lv = q.get('lv')
    ty = q.get('ty')
    return (f'<span class="lv lvt" title="Kind of question">{_TYNAME[ty]}</span>' if ty else '') + (f'<span class="lv lv{lv}" title="Estimated level">{LVNAME[lv]}</span>' if lv else '')
_TYNAME = {'R': 'Recall', 'C': 'Concept', 'A': 'Application'}
def lvattr(q):
    return (f' data-lv="{q["lv"]}"' if q.get('lv') else '') + (f' data-ty="{q["ty"]}"' if q.get('ty') else '')
# ---------- Sources and review line on every topic and notes page (owner, 24 Dec 2026, item 8) ----------
# "Last updated" is the day the page's questions or notes last changed: source/data/content_dates.json keeps a fingerprint of
# each topic and the day it changed (updated by every build; commit it with the rest). REVIEWED records the day a subject's
# answer keys and dated facts were last checked against sources (the dates logged in CLAUDE.md); subjects not listed say nothing.
REVIEWED = {
 'GRE Practice': '28 December 2026', **{'MDCAT ' + x: '29 December 2026' for x in ('Biology', 'Chemistry', 'Physics', 'English', 'Logical Reasoning', 'NUMS Extra')},
 'Political Science': '10 December 2026', 'International Relations': '11 December 2026', 'English Precis and Composition': '11 December 2026',
 'Ethics for Non-Muslim Candidates': '11 December 2026', 'International Affairs for PMS': '11 December 2026', 'Pakistan Studies II': '10 December 2026',
 'Islamic Studies for CSS and PMS': '10 December 2026', 'Islamic Studies for CSS': '14 December 2026', 'General Science and Ability for CSS': '10 December 2026',
 'Pakistan Affairs': '12 December 2026', 'CSS Current Affairs': '13 December 2026', 'History of USA': '13 December 2026',
 'Environmental Science for CSS': '15 December 2026', 'Physics for CSS': '15 December 2026', 'Chemistry for CSS': '15 December 2026',
 'Economics for CSS': '17 December 2026', 'Governance and Public Policies for CSS': '17 December 2026', 'Public Administration for CSS': '17 December 2026',
 'Islamic History and Culture for CSS': '17 December 2026', 'European History for CSS': '17 December 2026', 'Psychology for CSS': '17 December 2026',
 'Gender Studies for CSS': '17 December 2026', 'Sociology for CSS': '18 December 2026', 'Anthropology for CSS': '18 December 2026',
 'Philosophy for CSS': '19 December 2026', 'English Literature for CSS': '19 December 2026', 'Law for CSS': '24 December 2026',
 'Mercantile Law for CSS': '24 December 2026', 'Muslim Law and Jurisprudence for CSS': '24 December 2026', 'Pre-Partition History': '9 December 2026',
 'Elections Act 2017': '13 December 2026', 'Social Work and Probation': '29 December 2026', 'Punjabi for CSS': '14 December 2026', 'Pashto for CSS': '15 December 2026', 'Urdu for PMS': '11 December 2026',
 'LAT Past Questions': '13 December 2026', 'Business Administration for CSS': '24 December 2026', 'Geography for CSS': '24 December 2026', 'Accountancy and Auditing for CSS': '24 December 2026', 'Computer Science for CSS': '24 December 2026', 'Statistics for CSS': '24 December 2026', 'Town Planning and Urban Management for CSS': '24 December 2026', 'Agriculture and Forestry for CSS': '25 December 2026', 'Applied Mathematics for CSS': '25 December 2026', 'Botany for CSS': '25 December 2026', 'Geology for CSS': '25 December 2026', 'Pure Mathematics for CSS': '25 December 2026', 'Zoology for CSS': '25 December 2026', 'Criminology for CSS': '27 December 2026',
}
_CD_FILE = os.path.join(os.path.dirname(SRC_JSON), 'content_dates.json')
CONTENT_DATES = json.load(open(_CD_FILE, encoding='utf-8')) if os.path.exists(_CD_FILE) else {}
_CD_NEW = {}
def _fmt_day(iso): d = _dt.date.fromisoformat(iso[:10]); return f'{d.day} {d:%B %Y}'
def content_date(s, t):
    key = s['name'] + '|' + t['name']
    if key in _CD_NEW: return _CD_NEW[key][1]
    fp = _hl.md5(json.dumps([[q['q'], q['o'], q['a'], q.get('ex', ''), q.get('ref', '')] for q in t['qs']], ensure_ascii=False).encode()
                 + ((t.get('note') or {}).get('html', '')).encode()).hexdigest()[:16]
    old = CONTENT_DATES.get(key)
    day = old[1] if old and old[0] == fp else _dt.date.today().isoformat()
    _CD_NEW[key] = [fp, day]
    return day
def review_line(s, t, up):
    chk = REVIEWED.get(s['name'])
    bits = [f'Last updated {_fmt_day(content_date(s, t))}']
    if chk: bits.append(f'answer keys and dated facts checked against sources on {chk}')
    _nr = sum(1 for q in t['qs'] if q.get('ref'))   # audit J14: say exactly how many answers carry a separate reference
    if _nr: bits.append('a separate source reference is given under every answer' if _nr == len(t['qs']) else 'a separate source reference is given under some answers only (mostly dated facts and legal rules); other explanations may name their source in the text')
    return (f'<p class="revline">{e("; ".join(bits))}. <a href="{up}editorial-policy.html">How we check content</a> · '
            f'Spotted a mistake? Use “Report a mistake” under the question; every question has its own ID.</p>')
# ---------- YouTube lectures by topic (owner, 24 Dec 2026, item 10) ----------
# source/data/videos.json: [{"id": "<YouTube video id>", "title": "...", "topics": ["Subject|Topic", "Subject"]}]. A video tagged with a
# topic shows on that topic's practice and notes pages; one tagged with a whole subject shows on every topic page of it (after topic videos).
_VF = os.path.join(os.path.dirname(SRC_JSON), 'videos.json')
VIDEOS = json.load(open(_VF, encoding='utf-8')) if os.path.exists(_VF) else []
def lecture_band(s, t):
    vs = [v for v in VIDEOS if s['name'] + '|' + t['name'] in v.get('topics', [])] + [v for v in VIDEOS if s['name'] in v.get('topics', [])]
    if not vs: return ''
    cards = ''.join(f'<button type="button" class="vidbox" data-vid="{e(v["id"])}" aria-label="Play: {e(v["title"])}"><img src="https://i.ytimg.com/vi/{e(v["id"])}/hqdefault.jpg" alt="" loading="lazy" width="480" height="360"><span class="play" aria-hidden="true">▶</span><b>{e(v["title"])}</b></button>' for v in vs[:3])
    return f'<section class="band soft"><div class="wrap"><h2>Watch the lecture</h2><p class="note">From the Justujuu YouTube channel. The video loads only when you tap it.</p><div class="vids">{cards}</div></div></section>\n'
def badge_text(ex):
    """The badge as it should read on the day the site is built, so the page is right even before the browser script runs."""
    if ex.get('badge') == 'Applications open' and ex.get('closing'):
        try:
            if _dt.datetime.strptime(ex['closing'], '%d %B %Y').date() < _dt.date.today(): return 'Applications closed · prepare for the test'
        except ValueError: pass
    return ex['badge']
def close_attr(ex):
    """Badges saying 'Applications open' switch to 'Applications closed' in the browser after the last date."""
    if ex.get('badge') != 'Applications open' or not ex.get('closing'): return ''
    try: d = _dt.datetime.strptime(ex['closing'], '%d %B %Y').date()
    except ValueError: return ''
    return f' data-close="{d.isoformat()}"'
_pu = lambda *names: [(PMSU_NAME, PMSU_TN[n]) for n in names if n in PMSU_TN and (PMSU_NAME, PMSU_TN[n]) in TOPIC]   # PMS Urdu topics by English name
EXAMS = [
 {'slug': 'ppsc-junior-patrol-officer-2026', 'short': 'Junior Patrol Officer (JPO)', 'org': 'PPSC',
  'title': 'PPSC Junior Patrol Officer (BS-11) 2026', 'badge': 'Applications open', 'closing': '07 December 2026',
  'intro': 'PPSC has advertised 187 posts of Junior Patrol Officer (JPO), BS-11, for the Punjab Ring Road Authority (C&W Department). The written test is a General Ability paper on ten subjects, and all ten are covered on this site.',
  'facts': [('Advertisement', 'No. 13/2026, case 07-RK/2026'), ('Posts', '187: Open merit 150, Women 28, Minority 9'), ('Scale', 'BS-11, contract for 3 years (extendable)'),
            ('Qualification', 'Graduation from a recognised university'), ('Age', '22 to 25 years, no relaxation'), ('Domicile', 'Punjab'),
            ('Written test', '100 MCQs, 100 marks, 90 minutes'), ('Marking', '0.25 off for each wrong answer; 40% to pass (PPSC Important Instructions)'), ('Last date to apply', '07 December 2026')],
  'extra': '<h3>Physical standard</h3><ul><li>Height: 5 ft 7 in for men, 5 ft 2 in for women</li><li>Chest (men only): 33 × 34.5 inches</li><li>Eyesight: distant vision 6/9 in each eye, with or without glasses; near vision not less than J-1</li></ul><p>Posting: Lahore, Rawalpindi and other places as directed.</p>',
  'neg': 0.25, 'pass': 40, 'full': 100, 'mins': 90,
  'areas': [('General Knowledge', 10, every('General')),
            ('Pakistan Studies', 10, every('Pakistan Studies') + [(CA, t) for t in ('Political Issues', 'Economic Issues', 'Social Issues', 'Regional Disparities', 'Water Scarcity')]),
            ('Current Affairs', 10, [(CA, t) for t in docs(CA) if t not in ('Political Issues', 'Economic Issues', 'Social Issues', 'Regional Disparities', 'Water Scarcity')] + [(CA, 'Mixed Current Affairs')] + [(CA, t) for t in GK26_TOPICS.get(CA, [])]),
            ('Islamic Studies', 10, every('Islamic Studies')),
            ('Geography', 10, every('Geography') + [(PS, 'Solar System, Galaxies and the Universe'), (PS, 'Natural Hazards, Disasters and Disaster Risk Management'), (PS, 'Minerals and Their Mining'), (ES, 'Ecosystem, Biodiversity, Climate Change, Water Cycle, Biosphere and Rock Types')]),
            ('Basic Mathematics', 10, every('Basic Mathematics')),
            ('English', 10, every('English')),
            ('Urdu', 10, every('Urdu')),
            ('Everyday Science', 10, every('Everyday Science') + [(PS, 'Energy Sources: Fossil Fuels, Renewables and Sustainable Use'), (PS, 'Basics of Physics and Chemistry: Atomic Structure, Bonding, Radiation, Laws and Principles'), (PS, 'Materials, Chemicals and Their Properties'),
                                                                 (BS, 'The Human Body: Parts, Organs and Their Functions'), (BS, 'Common Diseases, Prevention, Vitamins and Vaccines'), (BS, 'Plant and Animal Life'), (FS, 'Human Food and Diet; Essential Compounds in Food')]),
            ('Basic Computer Studies', 10, [(CS, 'Basic Computer Studies'), (CS, 'Computer Hardware and Software Fundamentals'), (CS, 'Data Processing; MS Word, MS Excel and MS PowerPoint'), (CS, 'Communication Technology: Networking, Email and Social Media'), (CS, 'Information Security and Privacy')])],
  'note': 'Islamic Studies is replaced by General Knowledge for non-Muslim candidates.'},
 {'slug': 'ppsc-junior-computer-operator-ctd-2026', 'short': 'Junior Computer Operator (CTD)', 'org': 'PPSC',
  'title': 'PPSC Junior Computer Operator (BS-12), CTD Punjab Police 2026', 'badge': 'Applications open', 'closing': '07 December 2026',
  'intro': 'PPSC has advertised 17 posts of Junior Computer Operator, BS-12, in the Counter Terrorism Department, Punjab Police. The written test is entirely MS Office and IT questions, covered by the Computer Science and IT section of this site.',
  'facts': [('Advertisement', 'No. 13/2026, case 18-RH/2026'), ('Posts', '17: Open merit 3, Women 11, Special persons 2, Minority 1'), ('Scale', 'BS-12, contract for 3 years'),
            ('Qualification', 'Intermediate (2nd division) with a 3-month MS Office diploma, or ICS (2nd division); English typing at 40 words per minute'),
            ('Age', '18 to 25 years, upper limit 30 for men and 33 for women with general relaxation'), ('Domicile', 'All Punjab basis'),
            ('Written test', '100 MCQs, 100 marks, 90 minutes'), ('Marking', '0.25 off for each wrong answer; 40% to pass (PPSC Important Instructions)'), ('Last date to apply', '07 December 2026')],
  'extra': '<p>Only candidates who pass the written test are called for the English typing test and proficiency test. This site covers the written test only.</p>',
  'neg': 0.25, 'pass': 40, 'full': 100, 'mins': 90,
  'areas': [('MS Word, Excel and PowerPoint', 40, [(CS, 'Data Processing; MS Word, MS Excel and MS PowerPoint')]),
            ('Computer basics', 25, [(CS, 'Basic Computer Studies'), (CS, 'Computer Hardware and Software Fundamentals')]),
            ('Internet, networking and email', 15, [(CS, 'Communication Technology: Networking, Email and Social Media'), (CS, 'Telecommunication: Telephone, Mobile, Satellite, GPS and Fibre Optics')]),
            ('Information security', 10, [(CS, 'Information Security and Privacy')]),
            ('Latest IT and AI', 10, [(CS, 'Artificial Intelligence'), (CS, 'Latest Developments in Computer Science and IT, 2024–26')])],
  'note': 'The syllabus in the advertisement says only "MS Office and IT related questions"; the split above is our practice guide, not an official breakdown.'},
 {'slug': 'ppsc-pms-general-knowledge', 'short': 'PMS General Knowledge', 'org': 'PPSC',
  'title': 'PPSC PMS 2026: General Knowledge Paper', 'badge': 'Phase I: Sun 10 Jan 2027 (tentative)', 'closing': '30 November 2026 (closed)',
  'intro': "PPSC will hold the Combined Competitive Examination 2026 (PMS, 48 BS-17 posts) in two phases. Phase I is this 100-MCQ General Knowledge paper, tentatively on Sunday 10 January 2027; only candidates who pass it sit the remaining papers. The paper covers sections (a) to (k) below, and every topic has its own MCQs and study notes on this site.",
  'facts': [('Advertisement', 'No. 12/2026, Combined Competitive Examination 2026'), ('Posts', '48 BS-17 posts'), ('Qualification', 'Graduate (Second Division)'), ('Age', '21 to 32 years on 1 January 2027 (one-time relaxation)'),
            ('Attempts', '4 (one-time relaxation)'), ('Domicile', 'Punjab'), ('General Knowledge paper', 'Paper I: objective (MCQs), 100 marks, 90 minutes (PPSC syllabus)'), ('GK paper date', 'Phase I: Sunday 10 January 2027 (tentative)'), ('Phase II', 'Remaining papers only for candidates who pass GK'), ('Applications', 'Closed on 30 November 2026')],
  'source': 'PPSC Advertisement No. 12/2026 (8 November 2026) and PPSC public notice of 4 December 2026 (two phases; GK paper tentatively on 10 January 2027).',
  'extra': '<p><a class="btn red" href="../pms-gk.html">PMS GK daily plan to 10 January</a> <a class="btn ghost" href="../pms-syllabus.html">See the full PMS syllabus (all 11 papers)</a></p>', 'full': 100, 'mins': 90, 'neg': 0.25,
  'areas': [], 'note': 'PPSC gives no marks for each section, so the mock follows the mix of recent PMS GK papers: General (section h, with world geography, books, history, days and firsts) is the largest part, then current and Pakistan affairs, sciences, English and the rest. Real questions from past PPSC papers are mixed in, marked with their paper. It is for practice; check the current paper pattern on the PPSC website.'},
]
pms_secs = ['Current Affairs', 'Physical Sciences', 'Biological Sciences', 'Environment Studies', 'Food Sciences', CS, 'Basic Mathematics', 'General', 'English', 'Urdu', 'Islamic Studies']
counts = [len(docs(x)) for x in pms_secs]; tot = sum(counts)
alloc = [max(2, round(100 * c / tot)) for c in counts]; alloc[0] += 100 - sum(alloc)
# Section weights for the GK mock: PPSC gives none for the eleven sections, so we follow the mix of recent PMS GK papers
# (general knowledge and geography about 40%, science about 20%, current and Pakistan affairs about 20%, English and Urdu about 10%).
PMS_GK_WEIGHTS = [20, 8, 8, 6, 4, 6, 6, 26, 8, 4, 4]
assert len(PMS_GK_WEIGHTS) == len(pms_secs) and sum(PMS_GK_WEIGHTS) == 100
alloc = PMS_GK_WEIGHTS
EXAMS[2]['areas'] = [(f"({'abcdefghijk'[i]}) {n if n != CS else 'Computer Science and IT'}", alloc[i], [(n, t) for t in docs(n)]) for i, n in enumerate(pms_secs)]
_G26 = GK26_TOPICS.get('Geography', [])
_EXTRA = {0: [(CA, t) for t in GK26_TOPICS.get('Current Affairs', [])] + [('International Organizations', t['name']) for t in next(x for x in data if x['name'] == 'International Organizations')['topics']],
          1: [('Geography', t) for t in _G26 if t in ('Solar System and Astronomy', 'Earth, Earthquakes and Volcanoes', 'Climate, Atmosphere and Winds')],
          7: [('Geography', t) for t in _G26 if t not in ('Solar System and Astronomy', 'Earth, Earthquakes and Volcanoes', 'Climate, Atmosphere and Winds')] + [('General', t) for t in GK26_TOPICS.get('General', [])]}
# every Justujuu-written or owner-bank topic (xl) of a section's own subject belongs to that section too (PMS GK review, 9 Dec 2026)
for _i, _n in enumerate(pms_secs):
    if _i in (0, 1, 7) or _n == 'Geography': continue
    _EXTRA.setdefault(_i, []).extend((_n, t) for t in GK26_TOPICS.get(_n, []) if (_n, t) not in _EXTRA.get(_i, []))
EXAMS[2]['areas'] = [(n, k, src + _EXTRA.get(i, [])) for i, (n, k, src) in enumerate(EXAMS[2]['areas'])]
# PMS compulsory papers added by PPSC's revised pattern: Pakistan Economy and Development, and Urdu.
PMS_FACTS = [('Advertisement', 'No. 12/2026, Combined Competitive Examination 2026'), ('Posts', '48 BS-17 posts'),
             ('Exam', 'Phase I: GK paper on 10 January 2027 (tentative); this paper is in Phase II, only for those who pass GK'), ('Applications', 'Closed on 30 November 2026')]
PMS_SRC = 'PPSC Advertisement No. 12/2026 (8 November 2026): ten compulsory papers and one optional paper of 100 marks each.'
PMS_SYL_LINK = '<p><a class="btn ghost" href="../pms-syllabus.html">See the full PMS syllabus (all 11 papers)</a></p>'
# PMS Paper II: Mental Ability and Reasoning Test (PPSC press release, Nov 2026: MCQs, 100 marks, 33% to qualify, negative marking)
if MART:
    EXAMS.append(
     {'slug': 'ppsc-pms-mental-ability', 'short': 'PMS Mental Ability (Paper II)', 'org': 'PPSC',
      'title': 'PPSC PMS: Mental Ability and Reasoning Test (Paper II)', 'badge': 'Phase II paper: dates awaited', 'closing': '30 November 2026 (closed)',
      'intro': ('Paper II of the new PMS scheme is the Mental Ability and Reasoning Test: an MCQ paper of 100 marks in four parts, logical and analytical reasoning, '
                'quantitative and numerical processing, reading and verbal comprehension, and problem-solving and decision-making. You need 33% to qualify, and wrong answers carry negative marking. '
                'This mock draws 25 questions from each part, and every question has an explanation.'),
      'facts': PMS_FACTS[:2] + [('Paper', 'Paper II, 100 marks, MCQs'), ('Qualifying marks', '33%, with negative marking'),
                                ('When', 'Phase II, for candidates who pass the GK paper (dates awaited)')] + PMS_FACTS[2:],
      'source': 'PPSC press release on the revised CCE syllabus (November 2026) and Advertisement No. 12/2026.',
      'extra': ('<p><a class="btn red" href="../pms-mental-ability.html">Paper II preparation page</a> <a class="btn" href="../pms-mental-ability-guide.html">Study guide</a> '
                '<a class="btn ghost" href="../pms-syllabus.html">Full PMS syllabus</a></p>'
                '<p class="note">PPSC has not announced the number of questions, the time allowed, the penalty for a wrong answer or the marks for each part. '
                'This mock uses 100 questions in 120 minutes, 25 from each part, and shows your score with a quarter mark taken off for each wrong answer as an illustration.</p>'),
      'full': 100, 'mins': 120, 'neg': 0.25, 'pass': 33,
      'areas': [(MART_SUBJ[k], 25, every(MART_SUBJ[k])) for k in ('logical', 'quant', 'verbal', 'problem')],
      'note': 'Equal weight for the four parts is our assumption until PPSC gives the split.'})
ECO = 'Pakistan Economy and Development'
eco_t = docs(ECO); eco_n = [100 // len(eco_t)] * len(eco_t)
for i in range(100 - sum(eco_n)): eco_n[i] += 1
EXAMS += [
 {'slug': 'ppsc-pms-pakistan-economy-and-development', 'short': 'PMS Economy and Development', 'org': 'PPSC', 'practice': True,
  'title': 'PPSC PMS 2026: Pakistan Economy and Development Paper', 'badge': 'Phase II paper: dates awaited', 'closing': '30 November 2026 (closed)',
  'intro': 'Economy and Development is Paper X of the new PMS pattern: 25 marks of MCQs and 75 marks of written answers. Every part of it below has its own MCQs and study notes on this site, and the MCQ practice test draws from all of them. It is MCQ practice, not a mock of Paper X, which is mostly written.',
  'facts': PMS_FACTS[:2] + [('Paper', 'Paper X, 100 marks: 25 marks MCQs + 75 marks written')] + PMS_FACTS[2:], 'source': PMS_SRC, 'extra': PMS_SYL_LINK, 'full': 100, 'mins': 100,
  'areas': [(t, eco_n[i], [(ECO, t)]) for i, t in enumerate(eco_t)],
  'note': 'The MCQ practice spreads 100 questions evenly across the parts of the syllabus to build the knowledge for both parts of Paper X. In the exam the MCQ part is 25 marks; the other 75 marks are written answers, so read the study notes for each part too.'},
 {'slug': 'ppsc-pms-urdu', 'short': 'PMS Urdu', 'org': 'PPSC', 'ur': True, 'practice': True,
  'title': 'PPSC PMS 2026: Urdu Paper', 'badge': 'Phase II paper: dates awaited', 'closing': '30 November 2026 (closed)',
  'intro': 'Urdu (compulsory) is Paper V of the new PMS pattern: 100 marks in three hours, all written (an essay of about 1,000 words, precis, comprehension, grammar and vocabulary, sentence correction, words, idioms and proverbs, and a translation from English). This practice drills the grammar, usage, idioms, proverbs and literary knowledge the paper needs.',
  'facts': PMS_FACTS[:2] + [('Paper', 'Paper V, 100 marks, written, 3 hours (essay, precis, comprehension, grammar, translation)')] + PMS_FACTS[2:], 'source': PMS_SRC,
  'extra': PMS_SYL_LINK + '<h3>Study notes</h3><p>Notes in Urdu on every part of the paper, topic by topic, with the PPSC paper’s outline, and the longer Urdu notes <span lang="ur">اردو زبان و ادب: فہم اور اظہار</span> on grammar, usage, literary history and prose and verse.</p><p><a class="btn" href="../pms-urdu.html">PMS Urdu: notes, MCQs and guide</a> <a class="btn ghost" href="../notes/urdu-zaban-o-adab.html">Urdu Zaban o Adab notes</a></p>',
  'full': 100, 'mins': 100,
  'areas': [('Grammar: tenses, verbs, particles, punctuation, nouns and spelling', 30, _pu('Tenses and Verbs', 'Particles and Punctuation', 'Nouns, Gender, Number and Spelling') + [('Urdu', 'Mixed Urdu')], ['urdu']),
            ('Sentence correction', 10, _pu('Sentence Correction'), []),
            ('Antonyms, synonyms and grouping of words', 10, _pu('Antonyms, Synonyms and Grouping of Words'), []),
            ('Idioms, proverbs and correct usage', 20, _pu('Idioms and Proverbs') + [('Urdu', 'Correct Usage, Grammar, Idioms, Proverbs and Literature')], []),
            ('Essay, precis, comprehension and translation', 10, _pu('Urdu Essay', 'Precis and Comprehension', 'Translation from English into Urdu'), []),
            ('Literature: genres, writers and works', 20, [k for k in [('Urdu', 'Urdu Literary Genres and Figures of Speech'), ('Urdu', 'Urdu Literature: Writers, Titles and Works')] if k in TOPIC], [])],
  'note': 'Paper V is a written paper, so this is MCQ practice, not a mock of the paper. The split between sections is our choice. It checks the grammar, correct usage, idioms, proverbs, literary terms and writers you need for it, with real Urdu questions from past PPSC papers mixed in; prepare the essay, précis, comprehension and translation from the Urdu notes.'},
]
if PREP:   # PMS Paper VII: Pakistan Studies-I (25 MCQs + 75 written): MCQ practice for the objective part
    _PT = [t['name'] for t in PREP['topics']]
    _pk = lambda *names: [k for k in names if k in TOPIC]
    EXAMS.append(
     {'slug': 'ppsc-pms-pakistan-studies-1', 'short': 'PMS Pakistan Studies-I', 'org': 'PPSC', 'practice': True,
      'title': 'PPSC PMS 2026: Pakistan Studies-I Paper (Paper VII)', 'badge': 'Phase II paper: dates awaited', 'closing': '30 November 2026 (closed)',
      'intro': 'Pakistan Studies-I is Paper VII of the new PMS pattern, with 25 marks of MCQs and 75 marks of written answers. PPSC’s syllabus has three parts: (A) the independence movement from 1857 to 1947 and the ideological foundations of Pakistan; (B) political and constitutional development since 1947; (C) the administrative and legal systems: Parliament, the executive, the courts (including the Federal Constitutional Court), constitutional institutions and governance reforms. This MCQ practice has 25 questions, like the objective part; for the written part read the pre-partition history notes and the past CSS answers in them.',
      'facts': PMS_FACTS[:2] + [('Paper', 'Paper VII, 100 marks: 25 marks MCQs + 75 marks written')] + PMS_FACTS[2:], 'source': PMS_SRC,
      'extra': PMS_SYL_LINK + f'<h3>Study notes</h3><p>Chapter-wise notes from Muslim rule to the Radcliffe Award, with answers to past CSS questions on Iqbal, the Congress ministries, the 3rd June Plan and Jinnah’s leadership.</p><p><a class="btn" href="../mcqs/{slugify(PREP_NAME)}.html">Pre-partition history: notes and MCQs</a></p>',
      'full': 25, 'mins': 30, 'neg': 0.25,
      'areas': [('Part A: Independence movement (1857–1947)', 9, [(PREP_NAME, t) for t in _PT[4:9]] + _pk(('Pakistan Studies', 'Maulana Muhammad Ali Jauhar')), []),
                ('Part A: Ideological foundations of Pakistan', 3, [(PREP_NAME, _PT[0])] + _pk(('Pakistan Studies', 'Quaid-e-Azam Muhammad Ali Jinnah'), ('Pakistan Studies', 'Allama Muhammad Iqbal')), []),
                ('Part B: Political and constitutional development since 1947', 7, _pk(('Constitutional Law', 'Constitutional History of Pakistan'), ('Constitutional Law', 'Recent Constitutional Debates'), ('Political Science', 'Government and Politics in Pakistan'), ('Pakistan Studies', 'Pakistan Studies'), ('Pakistan Studies', 'Liaquat Ali Khan')), ['pakistan-affairs', 'constitution']),
                ('Part C: State structure, institutions and governance', 6, _pk(('Constitutional Law', 'Constitution of Pakistan and Its Fundamental Principles'), ('Constitutional Law', 'Constitutional Cases'), ('Current Affairs', 'Political Issues')), ['constitution'])],
      'note': 'Paper VII has 25 marks of MCQs and 75 of written answers, so this is MCQ practice, not a mock of the whole paper. The sections follow PPSC’s three parts (A: independence movement and ideology, B: political and constitutional development, C: administrative and legal systems and institutions); the split between them is our estimate, as PPSC gives none.'})
if PS2:   # PMS Paper VIII: Pakistan Studies-II (25 MCQs + 75 written): MCQ practice for the objective part
    _pk = lambda *names: [k for k in names if k in TOPIC]
    _p2 = lambda part: [(PS2_NAME, t['name']) for t in PS2['topics'] if t['part'] == part]
    _p2n = lambda *names: [(PS2_NAME, n) for n in names if (PS2_NAME, n) in TOPIC]
    EXAMS.append(
     {'slug': 'ppsc-pms-pakistan-studies-2', 'short': 'PMS Pakistan Studies-II', 'org': 'PPSC', 'practice': True,
      'title': 'PPSC PMS 2026: Pakistan Studies-II Paper (Paper VIII)', 'badge': 'Phase II paper: dates awaited', 'closing': '30 November 2026 (closed)',
      'intro': 'Pakistan Studies-II is Paper VIII of the new PMS pattern: Pakistani society and culture, the land and people of Pakistan, climate change and disaster risk management, with 25 marks of MCQs and 75 marks of written answers. This MCQ practice has 25 questions, like the objective part; for the written part read the notes and their likely exam questions.',
      'facts': PMS_FACTS[:2] + [('Paper', 'Paper VIII, 100 marks: 25 marks MCQs + 75 marks written')] + PMS_FACTS[2:], 'source': PMS_SRC,
      'extra': PMS_SYL_LINK + f'<h3>Study notes</h3><p>Notes on all ten topics of the syllabus, from society and culture to geography, climate change and disaster management, with Census 2023 and Economic Survey figures, constitutional articles, extracts and likely exam questions.</p><p><a class="btn" href="../mcqs/{slugify(PS2_NAME)}.html">Pakistan Studies-II: notes and MCQs</a></p>',
      'full': 25, 'mins': 30, 'neg': 0.25,
      'areas': [('Part A: Pakistani society and culture', 10, _p2('A'), []),
                ('Part B: land and people of Pakistan', 10, _p2n('Physical Geography of Pakistan', 'Human Geography of Pakistan', 'Economic and Commercial Geography of Pakistan')
                    + _pk(('Geography', 'Geography of Pakistan'), ('Geography', 'Pakistan: Passes, Dams, Barrages, Lakes and National Parks')), []),
                ('Part B: climate change and disaster risk management', 5, _p2n('Climate Change', 'Disaster Risk Management in Pakistan')
                    + _pk(('Environment Studies', 'Sustainable Development Goals, Climate Adaptation and Mitigation'), ('Environment Studies', 'Ecosystem, Biodiversity, Climate Change, Water Cycle, Biosphere and Rock Types'), ('Geography', 'Climate, Atmosphere and Winds'), ('Geography', 'Earth, Earthquakes and Volcanoes')), [])],
      'note': 'Paper VIII has 25 marks of MCQs and 75 of written answers, so this is MCQ practice, not a mock of the whole paper. The split between the parts is our estimate; PPSC gives none.'})
if ISL:   # Islamic Studies: CSS (20 MCQs, 30 min, no negative mark) and PMS Paper VI (25 MCQs, quarter mark off)
    _IT = [t['name'] for t in ISL['topics']]
    _iarea = lambda ns: [('Introduction to Islam', ns[0], [(ISL_NAME, _IT[0])], []), ('Seerat-un-Nabi (PBUH)', ns[1], [(ISL_NAME, _IT[1])], []),
                         ('Pious Khilafat and its governance', ns[2], [(ISL_NAME, _IT[2])], []), ('Human rights, women and minorities', ns[3], [(ISL_NAME, _IT[3])], []),
                         ('Islamic civilization and culture', ns[4], [(ISL_NAME, _IT[4])], []), ('Islam and the world', ns[5], [(ISL_NAME, _IT[5])], []),
                         ('Public administration and governance', ns[6], [(ISL_NAME, _IT[6])], []), ('Islamic code of life', ns[7], [(ISL_NAME, _IT[7])], []),
                         ('Sources of Islamic law, ijma and ijtihad', ns[8], [(ISL_NAME, _IT[8])], [])]
    _ixtra = '<h3>Study notes and guide</h3><p>Notes on all nine topics of the combined CSS and PMS syllabus, with verses and references, summary boxes, past questions and answer outlines.</p><p><a class="btn" href="../islamic-studies-css-pms.html">Islamic Studies for CSS and PMS: guide, notes and MCQs</a></p>'
    EXAMS.append(
     {'slug': 'css-islamic-studies', 'short': 'CSS Islamic Studies', 'org': 'FPSC', 'practice': True,
      'title': 'CSS Islamic Studies: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'Islamic Studies is a compulsory CSS paper of 100 marks (Comparative Study of Major Religions for non-Muslim candidates). It opens with 20 MCQs in 30 minutes, followed by written questions for 80 marks, and a candidate needs 40 to pass. This practice has 20 MCQs in 30 minutes, like the objective part, with no negative marking.',
      'facts': [('Paper', 'Islamic Studies, 100 marks: 20 MCQs + 80 written'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking'), ('Pass mark', '40 out of 100')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for Islamic Studies.', 'extra': ('<h3>Study notes</h3><p>Notes on the seven topics of the FPSC syllabus, with Quran extracts, past CSS questions and model outlines.</p><p><a class="btn" href="../islamic-studies-css.html">Islamic Studies for CSS: notes, MCQs and guide</a> <a class="btn light" href="../islamic-studies-css-pms.html">Combined CSS and PMS notes</a></p>' if ISLC else _ixtra),
      'full': 20, 'mins': 30, 'areas': ([(t['name'], n, [(ISLC_NAME, t['name'])] + [(ISL_NAME, _IT[j]) for j in m], ['islamic-studies']) for t, n, m in zip(ISLC['topics'], [3, 3, 3, 3, 3, 3, 2], [[0], [1], [3], [4], [5], [2, 6], [7, 8]])] if ISLC else _iarea([3, 3, 2, 2, 2, 2, 2, 2, 2])),
      'note': 'The real paper has 20 MCQs and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between topics is our estimate; FPSC gives none.'})
    EXAMS.append(
     {'slug': 'ppsc-pms-islamic-studies', 'short': 'PMS Islamic Studies', 'org': 'PPSC', 'practice': True,
      'title': 'PPSC PMS 2026: Islamic Studies Paper (Paper VI)', 'badge': 'Phase II paper: dates awaited', 'closing': '30 November 2026 (closed)',
      'intro': 'Islamic Studies is Paper VI of the new PMS pattern (Ethics for non-Muslim candidates), with 25 marks of MCQs and 75 marks of written answers. This MCQ practice has 25 questions, like the objective part; for the written part read the notes, their past questions and answer outlines.',
      'facts': PMS_FACTS[:2] + [('Paper', 'Paper VI, 100 marks: 25 marks MCQs + 75 marks written')] + PMS_FACTS[2:], 'source': PMS_SRC,
      'extra': PMS_SYL_LINK + _ixtra, 'full': 25, 'mins': 30, 'neg': 0.25, 'areas': _iarea([3, 3, 3, 3, 3, 3, 2, 3, 2]),
      'note': 'Paper VI has 25 marks of MCQs and 75 of written answers, so this is MCQ practice, not a mock of the whole paper. The split between topics is our estimate; PPSC gives none.'})
if ETH:   # PMS Paper VI for non-Muslim candidates: Ethics (25 MCQs + 75 written)
    _et = lambda *nums: [(ETH_NAME, ETH['topics'][n - 1]['name']) for n in nums if (ETH_NAME, ETH['topics'][n - 1]['name']) in TOPIC]
    EXAMS.append(
     {'slug': 'ppsc-pms-ethics', 'short': 'PMS Ethics (non-Muslims)', 'org': 'PPSC', 'practice': True,
      'title': 'PPSC PMS 2026: Ethics for Non-Muslim Candidates (Paper VI)', 'badge': 'Phase II paper: dates awaited', 'closing': '30 November 2026 (closed)',
      'intro': 'Non-Muslim candidates take Ethics instead of Islamic Studies as Paper VI of the new PMS pattern: 100 marks, with 25 marks of MCQs and 75 of written answers. PPSC’s syllabus has six topics: the meaning and scope of ethics; its relation with religion, law, society and science; the development of moral conduct; moral theories (Mill, Green, Kant); ethics and society; and the moral teachings of seven religions. This MCQ practice has 25 questions, like the objective part.',
      'facts': PMS_FACTS[:2] + [('Paper', 'Paper VI, 100 marks: 25 marks MCQs + 75 marks written')] + PMS_FACTS[2:], 'source': PMS_SRC,
      'extra': PMS_SYL_LINK + '<h3>Study notes</h3><p>Notes on all six topics, with the PPSC paper’s pattern and a plan.</p><p><a class="btn" href="../pms-ethics.html">Ethics: notes, MCQs and guide</a></p>',
      'full': 25, 'mins': 30, 'neg': 0.25,
      'areas': [('Meaning and scope of ethics; ethics, religion, law, society and science', 7, _et(1, 2), []),
                ('Moral conduct and moral theories', 8, _et(3, 4), []),
                ('Ethics and society', 4, _et(5), []),
                ('Moral teachings of the religions', 6, _et(6, 7), [])],
      'note': 'Paper VI has 25 marks of MCQs and 75 of written answers, so this is MCQ practice, not a mock of the whole paper. The split between topics is our estimate; PPSC gives none.'})
if CSCA:   # CSS Current Affairs: 20 MCQs (20 marks, 30 minutes, no negative mark) open the paper
    _cs = lambda part: [(CSCA_NAME, t['name']) for t in CSCA['topics'] if t['part'] == part and (CSCA_NAME, t['name']) in TOPIC]
    EXAMS.append(
     {'slug': 'css-current-affairs', 'short': 'CSS Current Affairs', 'org': 'FPSC', 'practice': True,
      'title': 'CSS Current Affairs: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'Current Affairs is one of the three CSS General Knowledge papers: 100 marks, opening with 20 MCQs of one mark each, attempted in the first 30 minutes, with no negative marking. FPSC divides the syllabus into Pakistan’s domestic affairs (20 marks), Pakistan’s external affairs (40) and global issues (40). This MCQ practice has 20 questions in the same proportion; questions from past CSS papers show their year.',
      'facts': [('Paper', 'General Knowledge Paper II, compulsory, 100 marks'), ('MCQs', '20 MCQs, 20 marks, 30 minutes, no negative marking'),
                ('Pass mark', '120 out of 300 in the three General Knowledge papers together (General Science and Ability, Current Affairs and Pakistan Affairs)')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for Current Affairs.', 'extra': '<h3>Study notes</h3><p>Notes on all 34 heads of the syllabus, with the syllabus head by head.</p><p><a class="btn" href="../css-current-affairs.html">Current Affairs: notes, MCQs and guide</a> <a class="btn light" href="../international-events.html">International Events</a></p>',
      'full': 20, 'mins': 30,
      'areas': [("Pakistan's domestic affairs", 4, _cs('A'), []),
                ("Pakistan's external affairs", 8, _cs('B'), []),
                ('Global issues', 8, _cs('C'), [])],
      'note': 'The paper has 20 marks of MCQs and 80 of written answers, so this is MCQ practice, not a mock of the whole paper. The 4/8/8 split follows the marks of the three parts of the syllabus; FPSC does not say how the MCQs are divided.'})
if PAF:   # CSS Pakistan Affairs: 20 MCQs (20 marks, 30 minutes, no negative mark) open the paper
    _pf = lambda *nums: [(PAF_NAME, PAF['topics'][n - 1]['name']) for n in nums if (PAF_NAME, PAF['topics'][n - 1]['name']) in TOPIC]
    EXAMS.append(
     {'slug': 'css-pakistan-affairs', 'short': 'CSS Pakistan Affairs', 'org': 'FPSC', 'practice': True,
      'title': 'CSS Pakistan Affairs: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'Pakistan Affairs is one of the three CSS General Knowledge papers: 100 marks, opening with 20 MCQs of one mark each, attempted in the first 30 minutes, with no negative marking. The FPSC syllabus has 28 topics, from the Ideology of Pakistan to the economy, security, foreign relations and social problems. This MCQ practice has 20 questions like the objective part; questions from past CSS papers show their year.',
      'facts': [('Paper', 'General Knowledge Paper III, compulsory, 100 marks'), ('MCQs', '20 MCQs, 20 marks, 30 minutes, no negative marking'),
                ('Pass mark', '120 out of 300 in the three General Knowledge papers together (General Science and Ability, Current Affairs and Pakistan Affairs)')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for Pakistan Affairs.', 'extra': '<h3>Study notes</h3><p>Notes on all 28 syllabus topics, with the syllabus topic by topic.</p><p><a class="btn" href="../pakistan-affairs.html">Pakistan Affairs: notes, MCQs and guide</a></p>',
      'full': 20, 'mins': 30,
      'areas': [('History, ideology, politics and the Constitution', 6, _pf(1, 12, 15, 27), []),
                ('Land, people, economy and society', 4, _pf(2, 7, 16, 20, 26, 28), []),
                ('Foreign relations and the region', 6, _pf(3, 5, 9, 10, 13, 14, 17, 21, 22, 23, 24), []),
                ('Security and sovereignty', 4, _pf(4, 6, 8, 11, 18, 19, 25), [])],
      'note': 'The paper has 20 marks of MCQs and 80 of written answers, so this is MCQ practice, not a mock of the whole paper. The split between topics is our estimate; FPSC gives none.'})
if GSA:   # CSS General Science and Ability: 20 MCQs (20 marks, 30 minutes, no negative mark) open the paper
    _ga = lambda area: [(GSA_NAME, t['name']) for t in GSA['topics'] if t['area'] == area]
    EXAMS.append(
     {'slug': 'css-general-science-ability', 'short': 'CSS General Science', 'org': 'FPSC', 'practice': True,
      'title': 'CSS General Science and Ability: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'General Science and Ability (General Knowledge Paper I) is a compulsory CSS paper of 100 marks: General Science (physical, biological, environmental and food science, and information technology) for 60 marks and General Ability (quantitative, logical and mental ability) for 40. It opens with 20 MCQs in 30 minutes, followed by written questions for 80 marks. This practice has 20 MCQs in 30 minutes, like the objective part, with no negative marking.',
      'facts': [('Paper', 'General Science and Ability, 100 marks: 20 MCQs + 80 written'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking'),
                ('Pass mark', '120 out of 300 in the three General Knowledge papers together (this paper, Current Affairs and Pakistan Affairs)')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for General Science and Ability.',
      'extra': '<h3>Study notes and guide</h3><p>Notes on all 22 topics of the syllabus, from the universe and the human body to pollution, food, IT and reasoning, with recent figures, past questions and answer outlines.</p><p><a class="btn" href="../general-science-ability.html">General Science and Ability: guide, notes and MCQs</a></p>',
      'full': 20, 'mins': 30,
      'areas': [('Physical sciences', 5, _ga('Physical Sciences'), []), ('Biological sciences', 4, _ga('Biological Sciences'), []),
                ('Environmental science', 3, _ga('Environmental Science'), []), ('Food science', 1, _ga('Food Science'), []),
                ('Information technology', 2, _ga('Information Technology'), []), ('General ability: quantitative, logical and mental', 5, _ga('General Ability'), [])],
      'note': 'The real paper has 20 MCQs and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between areas follows the syllabus weights (science 60, ability 40) as our estimate; FPSC gives none.'})
if POLSCI:   # CSS Political Science: each paper opens with 20 MCQs (20 marks, 30 minutes, no negative mark)
    _P = lambda *names: [(POLSCI_NAME, n) for n in names]
    _CSS_PS = {'org': 'FPSC', 'practice': True, 'badge': 'CSS 2027: from 27 January', 'closing': '', 'full': 20, 'mins': 30,
               'source': 'FPSC scheme of the Competitive Examination and its syllabus for Political Science (optional Group I, two papers of 100 marks).',
               'extra': '<h3>Study notes and exam guide</h3><p>Notes on every syllabus topic, with extracts, summary boxes, past CSS questions and answer outlines, and a guide to how the papers are set.</p><p><a class="btn" href="../political-science.html">Political Science: guide, notes and MCQs</a></p>',
               'note': 'The real paper has 20 MCQs in the first 30 minutes and seven written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between topics is our estimate; FPSC gives none.'}
    EXAMS.append(dict(_CSS_PS, slug='css-political-science-paper-1', short='CSS Political Science I',
      title='CSS Political Science Paper I: MCQ Practice',
      intro='Political Science is a 200-mark optional subject in Group I of the CSS examination, in two papers. Paper I covers Western and Muslim political thought, the state, political concepts, comparative politics, participation, institutions, forms of government, ideologies and local government. This practice has 20 MCQs in 30 minutes, like the objective part of the paper, with no negative marking.',
      facts=[('Paper', 'Political Science Paper I: 100 marks (20 MCQs + 80 written)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking'), ('Subject', 'CSS optional Group I (200 marks); also a PMS optional (Paper XI)')],
      areas=[('Western political thought', 5, _P('Western Political Thought'), []),
             ('Muslim political thought', 3, _P('Muslim Political Thought'), []),
             ('State system and political concepts', 3, _P('State System', 'Political Concepts (Western and Islamic)'), []),
             ('Comparative politics and participation', 3, _P('Comparative Politics', 'Political Participation'), []),
             ('Institutions and forms of government', 3, _P('Political Institutions and Role of Government', 'Forms of Government'), []),
             ('Ideologies and local government', 3, _P('Political Ideologies', 'Local Self-Government'), [])]))
    EXAMS.append(dict(_CSS_PS, slug='css-political-science-paper-2', short='CSS Political Science II',
      title='CSS Political Science Paper II: MCQ Practice',
      intro='Paper II of CSS Political Science covers the political systems of the USA, UK, France and Germany, global and regional integration, the systems of Turkey, Iran, Malaysia, India and China, the political movements of colonial India, government and politics in Pakistan, and international relations. This practice has 20 MCQs in 30 minutes, like the objective part of the paper, with no negative marking.',
      facts=[('Paper', 'Political Science Paper II: 100 marks (20 MCQs + 80 written)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking'), ('Subject', 'CSS optional Group I (200 marks); also a PMS optional (Paper XI)')],
      areas=[('USA, UK, France and Germany', 3, _P('Political Systems of the USA, UK, France and Germany'), []),
             ('Global and regional integration', 3, _P('Global and Regional Integration'), []),
             ('Turkey, Iran, Malaysia, India and China', 3, _P('Political Systems of Turkey, Iran, Malaysia, India and China'), []),
             ('Political movements in colonial India', 3, _P('Political Movements in India (Colonial Period)'), []),
             ('Government and politics in Pakistan', 4, _P('Government and Politics in Pakistan'), []),
             ('International relations', 4, _P('International Relations'), [])]))
if EPC:   # CSS English (Precis and Composition): Part I has 20 MCQs (20 marks, 30 minutes, no negative mark)
    _P = lambda *names: [(EPC_NAME, n) for n in names if (EPC_NAME, n) in TOPIC]
    EXAMS.append({'slug': 'css-english-precis-composition', 'short': 'CSS English (Precis and Composition)', 'org': 'FPSC', 'practice': True,
      'title': 'CSS English (Precis and Composition): MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '', 'full': 20, 'mins': 30,
      'intro': 'English (Precis and Composition) is a compulsory 100-mark CSS paper. Part I has 20 MCQs in 30 minutes with no negative marking; in 2026 all twenty were synonyms and antonyms. Part II (80 marks) is written: precis, comprehension, sentence correction, punctuation and prepositions, pairs of words and translation from Urdu. This practice puts vocabulary first and adds grammar and usage from the written part.',
      'facts': [('Paper', 'English (Precis and Composition): 100 marks (20 MCQs + 80 written)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking'), ('Pass mark', '40%')],
      'source': 'FPSC scheme and syllabus of the Competitive Examination; the CSS 2026 paper of English (Precis and Composition).',
      'extra': '<h3>Notes and the written part</h3><p>Notes on every syllabus topic, and the CSS English module for timed precis, comprehension and translation practice.</p><p><a class="btn" href="../english-precis-composition.html">Precis and Composition: notes and MCQs</a> <a class="btn" href="../english/precis-corner.html">Precis and Composition corner</a></p>',
      'note': 'Twelve vocabulary questions keep the weight of the real Part I; the other eight come from grammar and usage. The split is our estimate; FPSC gives none.',
      'areas': [('Vocabulary: synonyms and antonyms', 12, _P('Vocabulary: Synonyms and Antonyms'), ['english-vocabulary']),
                ('Grammar: tenses, verbs, articles, prepositions and conjunctions', 4, _P('Tenses and Subject-Verb Agreement', 'Verbs', 'Articles and Determiners', 'Prepositions', 'Conjunctions and Sentence Structure'), []),
                ('Punctuation and sentence correction', 2, _P('Punctuation', 'Sentence Correction'), []),
                ('Idioms, pairs and grouping of words', 2, _P('Phrasal Verbs, Idioms and Proverbs', 'Pairs of Words', 'Grouping of Words'), [])]})
    EXAMS.append({'slug': 'ppsc-pms-english', 'short': 'PMS English (Paper IV)', 'org': 'PPSC', 'practice': True,
      'title': 'PPSC PMS 2026: English Paper (Paper IV)', 'badge': 'Phase II paper: dates awaited', 'closing': '30 November 2026 (closed)',
      'intro': 'English (precis, comprehension, grammar and translation) is Paper IV of PPSC’s Combined Competitive Examination: 100 marks in three hours, all written. It has a precis, a comprehension passage, grammar and vocabulary, sentence correction (including capital letters), grouping and pairs of words with idioms and proverbs, and a translation of an Urdu passage into English. This practice drills the grammar, vocabulary, idioms and proverbs that every part of the paper needs.',
      'facts': PMS_FACTS[:2] + [('Paper', 'Paper IV, 100 marks, written (3 hours)')] + PMS_FACTS[2:], 'source': PMS_SRC,
      'extra': PMS_SYL_LINK + '<h3>Notes and the written part</h3><p>Notes on every topic, with the PPSC paper’s pattern and a plan for the three hours, and timed precis and translation practice in the CSS English module (the skills are the same).</p><p><a class="btn" href="../english-precis-composition.html#pms">English: notes, MCQs and the PPSC paper</a> <a class="btn ghost" href="../english/precis-corner.html">Precis and Composition corner</a></p>',
      'full': 25, 'mins': 30,
      'areas': [('Grammar: tenses, verbs, articles, prepositions and conjunctions', 10, _P('Tenses and Subject-Verb Agreement', 'Verbs', 'Articles and Determiners', 'Prepositions', 'Conjunctions and Sentence Structure'), ['english-grammar']),
                ('Punctuation, capitals and sentence correction', 4, _P('Punctuation', 'Sentence Correction'), []),
                ('Vocabulary: synonyms and antonyms', 6, _P('Vocabulary: Synonyms and Antonyms'), ['english-vocabulary']),
                ('Idioms, proverbs, pairs and grouping of words', 5, _P('Phrasal Verbs, Idioms and Proverbs', 'Pairs of Words', 'Grouping of Words'), [])],
      'note': 'Paper IV is a written paper with no MCQ part, so this is practice for the grammar and vocabulary it tests, not a mock of the paper. The split is our choice.'})
if IA:   # PMS Paper IX: International Affairs (25 MCQs + 75 written): MCQ practice in PPSC's three parts
    _pk = lambda *names: [k for k in names if k in TOPIC]
    _ia = lambda *nums: _pk(*[(IA_NAME, IA['topics'][n - 1]['name']) for n in nums])
    _ir = lambda *names: _pk(*[(IR_NAME, n) for n in names]) if IR else []
    _ca = lambda *names: _pk(*[('Current Affairs', n) for n in names])
    _iac = _ia(*range(19, 31))   # Part C topics that already have MCQs
    EXAMS.append(
     {'slug': 'ppsc-pms-international-affairs', 'short': 'PMS International Affairs', 'org': 'PPSC', 'practice': True,
      'title': 'PPSC PMS 2026: International Affairs Paper (Paper IX)', 'badge': 'Phase II paper: dates awaited', 'closing': '30 November 2026 (closed)',
      'intro': 'International Affairs is Paper IX of the new PMS pattern, with 25 marks of MCQs and 75 marks of written answers. PPSC’s syllabus has three parts: (A) the global order, great-power competition, institutions, energy, technology and the challenges to multilateralism; (B) Pakistan’s foreign policy and relations; (C) national security, from terrorism and the National Action Plan to nuclear deterrence, cyber security and climate and food security. This MCQ practice has 25 questions, like the objective part.',
      'facts': PMS_FACTS[:2] + [('Paper', 'Paper IX, 100 marks: 25 marks MCQs + 75 marks written')] + PMS_FACTS[2:], 'source': PMS_SRC,
      'extra': PMS_SYL_LINK + '<h3>Study notes</h3><p>Notes on all thirty topics of PPSC’s syllabus, part by part, with MCQs for each topic.</p><p><a class="btn" href="../pms-international-affairs.html">International Affairs: notes, MCQs and guide</a> <a class="btn ghost" href="../international-events.html">International Events</a></p>',
      'full': 25, 'mins': 30, 'neg': 0.25,
      'areas': [('Part A: Global order, great powers and power transitions', 4, _ia(1, 2, 8), []),
                ('Part A: South Asia, globalization, climate and technology', 3, _ia(3, 4, 5), []),
                ('Part A: Institutions, energy and multilateralism', 2, _ia(6, 7, 9), []),
                ('Part B: Pakistan’s significance, foreign policy and neighbours', 4, _ia(10, 11, 12, 18), []),
                ('Part B: Muslim world, major powers and organizations', 3, _ia(13, 14, 15), []),
                ('Part B: Kashmir, Palestine, water, trade and maritime diplomacy', 2, _ia(16, 17), []),
                ('Part C: Concepts, defence, armed forces and internal security', 4, _ia(19, 20, 21, 22, 23, 24), []),
                ('Part C: Economic, human and nuclear security; new forms of warfare', 3, _ia(25, 26, 27, 28, 29, 30), [])],
      'note': 'Paper IX has 25 marks of MCQs and 75 of written answers, so this is MCQ practice, not a mock of the whole paper. The sections follow PPSC’s three parts; the split between them is our estimate, as PPSC gives none.'})
if USA:   # CSS History of USA: one paper, 20 MCQs (20 marks, 30 minutes, no negative mark)
    _U = lambda *nums: [(USA_NAME, USA['topics'][n - 1]['name']) for n in nums]
    EXAMS.append(
     {'slug': 'css-history-of-usa', 'short': 'CSS History of USA', 'org': 'FPSC', 'practice': True,
      'title': 'CSS History of USA: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'History of USA is a 100-mark optional subject in Group IV of the CSS examination. The paper opens with 20 MCQs of one mark each in the first 30 minutes, with no negative marking. This practice has 20 MCQs from all 21 syllabus topics, from Native America to the separation of powers; questions from past CSS papers show their year.',
      'facts': [('Subject', 'CSS optional Group IV: 100 marks (20 MCQs + 80 written)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for History of USA.',
      'extra': '<h3>Study notes</h3><p>Notes on all 21 topics of the syllabus, with timelines, past CSS questions and model outlines.</p><p><a class="btn" href="../history-of-usa.html">History of USA: notes, MCQs and guide</a></p>',
      'full': 20, 'mins': 30,
      'areas': [('Native America, the colonies and independence (to 1819)', 4, _U(1, 2, 3), []),
                ('Expansion, the Constitution and the Civil War', 4, _U(4, 5, 6), []),
                ('Industrial power and the world wars', 3, _U(7, 8, 15, 16), []),
                ('Cold War, the UN and world power', 3, _U(9, 10, 11), []),
                ('Civil rights, conflicts and the war on terror', 3, _U(12, 13, 14, 17, 18), []),
                ('Elections, Congress and the separation of powers', 3, _U(19, 20, 21), [])],
      'note': 'The real paper has 20 MCQs in the first 30 minutes and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between topics is our estimate; FPSC gives none.'})
if ENV:   # CSS Environmental Science: one paper, 20 MCQs (20 marks, 30 minutes, no negative mark)
    _EV = lambda *nums: [(ENV_NAME, ENV['topics'][n - 1]['name']) for n in nums]
    EXAMS.append(
     {'slug': 'css-environmental-science', 'short': 'CSS Environmental Science', 'org': 'FPSC', 'practice': True,
      'title': 'CSS Environmental Science: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'Environmental Science is a 100-mark optional subject in Group V of the CSS examination. The paper opens with 20 MCQs of one mark each in the first 30 minutes, with no negative marking. This practice has 20 MCQs from all eight syllabus topics, from the history of environmental thought to environmental assessment; questions from past CSS papers carry their year.',
      'facts': [('Subject', 'CSS optional Group V: 100 marks (20 MCQs + 80 written)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for Environmental Sciences.',
      'extra': '<h3>Study notes</h3><p>Notes on all eight topics of the syllabus, with Pakistan examples, past CSS questions and model outlines.</p><p><a class="btn" href="../environmental-science-css.html">Environmental Science: notes, MCQs and guide</a></p>',
      'full': 20, 'mins': 30,
      'areas': [(f"{t['num']}. {t['name']}", n, _EV(i + 1), ['environment']) for i, (t, n) in enumerate(zip(ENV['topics'], [2, 2, 2, 3, 3, 3, 3, 2]))],
      'note': 'The real paper has 20 MCQs in the first 30 minutes and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between topics is our estimate; FPSC gives none.'})
if GOV:   # CSS Governance and Public Policies: one paper, 20 MCQs (20 marks, 30 minutes, no negative mark)
    _GV = lambda n: [(GOV_NAME, GOV['topics'][n - 1]['name'])]
    EXAMS.append(
     {'slug': 'css-governance-public-policies', 'short': 'CSS Governance and Public Policies', 'org': 'FPSC', 'practice': True,
      'title': 'CSS Governance and Public Policies: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'Governance and Public Policies is a 100-mark optional subject in Group III of the CSS examination. The paper opens with 20 MCQs of one mark each in the first 30 minutes, with no negative marking. This practice has 20 MCQs from all eleven sections of the syllabus, from the basic concepts of governance to good governance in Islam; questions from past CSS papers carry their year.',
      'facts': [('Subject', 'CSS optional Group III: 100 marks (20 MCQs + 80 written)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for Governance and Public Policies.',
      'extra': '<h3>Study notes</h3><p>Notes on all eleven sections of the syllabus, with Pakistan’s institutions and latest facts, past CSS questions and model outlines.</p><p><a class="btn" href="../governance-css.html">Governance and Public Policies: notes, MCQs and guide</a></p>',
      'full': 20, 'mins': 30,
      'areas': [(f"{t['num']}. {t['name']}", n, _GV(i + 1), []) for i, (t, n) in enumerate(zip(GOV['topics'], [2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1]))],
      'note': 'The real paper has 20 MCQs in the first 30 minutes and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between sections is our estimate; FPSC gives none.'})
if PAD:   # CSS Public Administration: one paper, 20 MCQs (20 marks, 30 minutes, no negative mark)
    _PA2 = lambda n: [(PAD_NAME, PAD['topics'][n - 1]['name'])]
    EXAMS.append(
     {'slug': 'css-public-administration', 'short': 'CSS Public Administration', 'org': 'FPSC', 'practice': True,
      'title': 'CSS Public Administration: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'Public Administration is a 100-mark optional subject in Group III of the CSS examination. The paper opens with 20 MCQs of one mark each in the first 30 minutes, with no negative marking. This practice has 20 MCQs from all twelve sections of the syllabus, from the concepts of public administration to development administration; questions from past CSS papers carry their year.',
      'facts': [('Subject', 'CSS optional Group III: 100 marks (20 MCQs + 80 written)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for Public Administration.',
      'extra': '<h3>Study notes</h3><p>Notes on all twelve sections of the syllabus, with Pakistan’s institutions and latest facts, past CSS questions and model outlines.</p><p><a class="btn" href="../public-administration-css.html">Public Administration: notes, MCQs and guide</a></p>',
      'full': 20, 'mins': 30,
      'areas': [(f"{t['num']}. {t['name']}", n, _PA2(i + 1), []) for i, (t, n) in enumerate(zip(PAD['topics'], [2, 2, 2, 2, 2, 1, 1, 2, 2, 2, 1, 1]))],
      'note': 'The real paper has 20 MCQs in the first 30 minutes and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between sections is our estimate; FPSC gives none.'})
if IHC:   # CSS Islamic History and Culture: one paper, 20 MCQs (20 marks, 30 minutes, no negative mark)
    _IH = lambda n: [(IHC_NAME, IHC['topics'][n - 1]['name'])]
    EXAMS.append(
     {'slug': 'css-islamic-history-culture', 'short': 'CSS Islamic History and Culture', 'org': 'FPSC', 'practice': True,
      'title': 'CSS Islamic History and Culture: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'Islamic History and Culture is a 100-mark optional subject in Group IV of the CSS examination. The paper opens with 20 MCQs of one mark each in the first 30 minutes, with no negative marking. This practice has 20 MCQs from all twelve sections of the syllabus, from the pre-Islamic Near East to Islam in the modern world; questions from past CSS papers carry their year.',
      'facts': [('Subject', 'CSS optional Group IV: 100 marks (20 MCQs + 80 written)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for Islamic History and Culture.',
      'extra': '<h3>Study notes</h3><p>Notes on all twelve sections of the syllabus, with dates, people, institutions, past CSS questions and model outlines.</p><p><a class="btn" href="../islamic-history-css.html">Islamic History and Culture: notes, MCQs and guide</a></p>',
      'full': 20, 'mins': 30,
      'areas': [(f"{t['num']}. {t['name']}", n, _IH(i + 1), []) for i, (t, n) in enumerate(zip(IHC['topics'], [2, 2, 2, 1, 1, 2, 2, 2, 1, 2, 1, 2]))],
      'note': 'The real paper has 20 MCQs in the first 30 minutes and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between sections is our estimate; FPSC gives none.'})
if EUH:   # CSS European History: one paper, 20 MCQs (20 marks, 30 minutes, no negative mark)
    _EU = lambda n: [(EUH_NAME, EUH['topics'][n - 1]['name'])]
    EXAMS.append(
     {'slug': 'css-european-history', 'short': 'CSS European History', 'org': 'FPSC', 'practice': True,
      'title': 'CSS European History: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'European History is a 100-mark optional subject in Group IV of the CSS examination. The paper opens with 20 MCQs of one mark each in the first 30 minutes, with no negative marking. This practice has 20 MCQs from all thirteen sections of the syllabus, from the French Revolution to Europe in 2012; questions from past CSS papers carry their year.',
      'facts': [('Subject', 'CSS optional Group IV: 100 marks (20 MCQs + 80 written)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for European History.',
      'extra': '<h3>Study notes</h3><p>Notes on all thirteen sections of the syllabus, with dates, people, treaties, past CSS questions and model outlines.</p><p><a class="btn" href="../european-history-css.html">European History: notes, MCQs and guide</a></p>',
      'full': 20, 'mins': 30,
      'areas': [(f"{t['num']}. {t['name']}", n, _EU(i + 1), []) for i, (t, n) in enumerate(zip(EUH['topics'], [2, 1, 1, 2, 1, 2, 2, 2, 1, 2, 1, 2, 1]))],
      'note': 'The real paper has 20 MCQs in the first 30 minutes and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between sections is our estimate; FPSC gives none.'})
if ELT:   # CSS English Literature: one paper, 20 MCQs (20 marks, 30 minutes, no negative mark)
    _EL = lambda n: [(ELT_NAME, ELT['topics'][n - 1]['name'])]
    EXAMS.append(
     {'slug': 'css-english-literature', 'short': 'CSS English Literature', 'org': 'FPSC', 'practice': True,
      'title': 'CSS English Literature: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'English Literature is a 100-mark optional subject in Group V of the CSS examination. The paper opens with 20 MCQs of one mark each in the first 30 minutes, with no negative marking. This practice has 20 MCQs from all twelve sections of the syllabus, from the prescribed essays and stories to poetry, drama, novels and literary theory; questions from past CSS papers carry their year.',
      'facts': [('Subject', 'CSS optional Group V: 100 marks (20 MCQs + 80 written)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for English Literature.',
      'extra': '<h3>Study notes</h3><p>Notes on all twelve sections of the syllabus, author by author, with summaries, themes, characters, critical views, past CSS questions and model outlines.</p><p><a class="btn" href="../english-literature-css.html">English Literature: notes, MCQs and guide</a></p>',
      'full': 20, 'mins': 30,
      'areas': [(f"{t['num']}. {t['name']}", n, _EL(i + 1), []) for i, (t, n) in enumerate(zip(ELT['topics'], [1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1]))],
      'note': 'The real paper has 20 MCQs in the first 30 minutes and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between sections is our estimate; FPSC gives none.'})
for _c in CSL:   # the CSL optionals: one practice per paper, 20 MCQs (20 marks, 30 minutes, no negative mark)
    _ts = _c['data']['topics']; _two = len(_c['xs']) > 1
    _subj = (f'{_c["short"]} is a 200-mark optional subject in Group {_c.get("group", "VI")} of the CSS examination, in two papers of 100 marks. Each paper opens'
             if _two else f'{_c["short"]} is a 100-mark optional subject in Group {_c.get("group", "VI")} of the CSS examination. The paper opens')
    for x in _c['xs']:
        _xt = [_ts[i] for i in x['rng']]; _lab = (' ' + x['label']) if x['label'] else ''
        EXAMS.append(
         {'slug': x['slug'], 'short': 'CSS ' + _c['short'] + _lab, 'org': 'FPSC', 'practice': True,
          'title': f'CSS {_c["short"]}{_lab}: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
          'intro': (f'{_c["short"]} is a 100-mark optional subject in Group {_c.get("group", "VI")} of the CSS examination, in one written paper with no MCQ part. These MCQs check the definitions, theorems and methods that the written answers rely on, about one and a half minutes each. This practice has 20 of them from'
                    if _c.get('nomcq') else f'{_subj} with 20 MCQs of one mark each in the first 30 minutes, with no negative marking. This practice has 20 MCQs from') + f' {("the " + str(len(_xt)) + " sections of " + x["label"]) if _two else ("all " + str(len(_xt)) + " sections of the syllabus")}; questions from past CSS papers carry their year.',
          'facts': ([('Subject', f'CSS optional Group {_c.get("group", "VI")}: 100 marks, one written paper of three hours'), ('MCQ part', 'None: five of eight written questions of 20 marks each'), ('This practice', '20 concept MCQs in 30 minutes')]
                    if _c.get('nomcq') else [('Subject', f'CSS optional Group {_c.get("group", "VI")}: {_c["marks"]} marks' + (' in two papers (each 20 MCQs + 80 written)' if _two else ' (20 MCQs + 80 written)')), ('MCQ part', '20 MCQs, 30 minutes, no negative marking' + (' in each paper' if _two else ''))]),
          'source': f'FPSC scheme of the Competitive Examination and its syllabus for {_c["short"]}.',
          'extra': f'<h3>Study notes</h3><p>Notes on every section of the syllabus, with {_c.get("what", "the text of the main provisions, leading cases, past CSS questions and model outlines")}.</p>'
                   + (''.join(f'<p><a class="btn ghost" href="{y["slug"]}.html">{_c["short"]} {y["label"]}: MCQ practice</a></p>' for y in _c['xs'] if y is not x))
                   + f'<p><a class="btn" href="../{_c["hub"]}">{_c["short"]}: notes, MCQs and guide</a></p>',
          'full': 20, 'mins': 30,
          'areas': [(f"{t['num']}. {t['name']}", _c['w'][i], [(_c['name'], t['name'])], []) for i, t in zip(x['rng'], _xt)],
          'note': ('The real paper has no MCQ part, so this is a check of the facts and methods that the written answers need, not a mock of the paper. The split between sections follows the syllabus weights where FPSC gives them; otherwise it is our estimate.'
                   if _c.get('nomcq') else 'The real paper has 20 MCQs in the first 30 minutes and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between sections is our estimate; FPSC gives none.')})
if PHL:   # CSS Philosophy: one paper, 20 MCQs (20 marks, 30 minutes, no negative mark); split evenly over the sections on the site
    _phs = [t for t in PHL['topics'] if t['qs']]
    _phn = [20 // len(_phs) + (1 if i < 20 % len(_phs) else 0) for i in range(len(_phs))]
    EXAMS.append(
     {'slug': 'css-philosophy', 'short': 'CSS Philosophy', 'org': 'FPSC', 'practice': True,
      'title': 'CSS Philosophy: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'Philosophy is a 100-mark optional subject in Group VI of the CSS examination. The paper opens with 20 MCQs of one mark each in the first 30 minutes, with no negative marking. This practice has 20 MCQs from the sections of the syllabus now on the site; questions from past CSS papers carry their year. More sections are being added.',
      'facts': [('Subject', f'CSS optional Group {_c.get("group", "VI")}: 100 marks (20 MCQs + 80 written)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for Philosophy.',
      'extra': '<h3>Study notes</h3><p>Notes section by section, with thinkers, arguments and criticisms, public-domain extracts, past CSS questions and model outlines.</p><p><a class="btn" href="../philosophy-css.html">Philosophy: notes, MCQs and guide</a></p>',
      'full': 20, 'mins': 30,
      'areas': [(f"{t['num']}. {t['name']}", n, [(PHL_NAME, t['name'])], []) for t, n in zip(_phs, _phn)],
      'note': 'The real paper has 20 MCQs in the first 30 minutes and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between sections is our estimate; FPSC gives none.'})
if ANT:   # CSS Anthropology: one paper, 20 MCQs (20 marks, 30 minutes, no negative mark)
    _AN = lambda n: [(ANT_NAME, ANT['topics'][n - 1]['name'])]
    EXAMS.append(
     {'slug': 'css-anthropology', 'short': 'CSS Anthropology', 'org': 'FPSC', 'practice': True,
      'title': 'CSS Anthropology: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'Anthropology is a 100-mark optional subject in Group VII of the CSS examination. The paper opens with 20 MCQs of one mark each in the first 30 minutes, with no negative marking. This practice has 20 MCQs from all twelve sections of the syllabus, from culture and kinship to theory and research methods; questions from past CSS papers carry their year.',
      'facts': [('Subject', 'CSS optional Group VII: 100 marks (20 MCQs + 80 written)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for Anthropology.',
      'extra': '<h3>Study notes</h3><p>Notes on all twelve sections of the syllabus, with concepts, thinkers and ethnographies, Pakistani examples, past CSS questions and model outlines.</p><p><a class="btn" href="../anthropology-css.html">Anthropology: notes, MCQs and guide</a></p>',
      'full': 20, 'mins': 30,
      'areas': [(f"{t['num']}. {t['name']}", n, _AN(i + 1), []) for i, (t, n) in enumerate(zip(ANT['topics'], [2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 2, 2]))],
      'note': 'The real paper has 20 MCQs in the first 30 minutes and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between sections is our estimate; FPSC gives none.'})
if SOC:   # CSS Sociology: one paper, 20 MCQs (20 marks, 30 minutes, no negative mark)
    _SC = lambda n: [(SOC_NAME, SOC['topics'][n - 1]['name'])]
    EXAMS.append(
     {'slug': 'css-sociology', 'short': 'CSS Sociology', 'org': 'FPSC', 'practice': True,
      'title': 'CSS Sociology: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'Sociology is a 100-mark optional subject in Group VII of the CSS examination. The paper opens with 20 MCQs of one mark each in the first 30 minutes, with no negative marking. This practice has 20 MCQs from all twelve sections of the syllabus, from general sociology to theory and research methods; questions from past CSS papers carry their year.',
      'facts': [('Subject', 'CSS optional Group VII: 100 marks (20 MCQs + 80 written)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for Sociology.',
      'extra': '<h3>Study notes</h3><p>Notes on all twelve sections of the syllabus, with concepts, thinkers and books, Pakistani examples and figures, past CSS questions and model outlines.</p><p><a class="btn" href="../sociology-css.html">Sociology: notes, MCQs and guide</a></p>',
      'full': 20, 'mins': 30,
      'areas': [(f"{t['num']}. {t['name']}", n, _SC(i + 1), []) for i, (t, n) in enumerate(zip(SOC['topics'], [2, 2, 2, 2, 2, 1, 1, 1, 2, 1, 2, 2]))],
      'note': 'The real paper has 20 MCQs in the first 30 minutes and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between sections is our estimate, leaning on the sections recent papers asked most (thinkers, concepts and methods); FPSC gives none.'})
if GND:   # CSS Gender Studies: one paper, 20 MCQs (20 marks, 30 minutes, no negative mark)
    _GN = lambda n: [(GND_NAME, GND['topics'][n - 1]['name'])]
    EXAMS.append(
     {'slug': 'css-gender-studies', 'short': 'CSS Gender Studies', 'org': 'FPSC', 'practice': True,
      'title': 'CSS Gender Studies: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'Gender Studies is a 100-mark optional subject in Group V of the CSS examination. The paper opens with 20 MCQs of one mark each in the first 30 minutes, with no negative marking. This practice has 20 MCQs from all nine sections of the syllabus, from the field of gender studies to the case studies; questions from past CSS papers carry their year.',
      'facts': [('Subject', 'CSS optional Group V: 100 marks (20 MCQs + 80 written)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for Gender Studies.',
      'extra': '<h3>Study notes</h3><p>Notes on all nine sections of the syllabus, with concepts, thinkers and books, Pakistan’s laws and figures, past CSS questions and model outlines.</p><p><a class="btn" href="../gender-studies-css.html">Gender Studies: notes, MCQs and guide</a></p>',
      'full': 20, 'mins': 30,
      'areas': [(f"{t['num']}. {t['name']}", n, _GN(i + 1), []) for i, (t, n) in enumerate(zip(GND['topics'], [2, 3, 3, 2, 2, 3, 2, 2, 1]))],
      'note': 'The real paper has 20 MCQs in the first 30 minutes and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between sections is our estimate, leaning on the sections recent papers asked most; FPSC gives none.'})
if PSY:   # CSS Psychology: one paper, 20 MCQs (20 marks, 30 minutes, no negative mark)
    _PY = lambda n: [(PSY_NAME, PSY['topics'][n - 1]['name'])]
    EXAMS.append(
     {'slug': 'css-psychology', 'short': 'CSS Psychology', 'org': 'FPSC', 'practice': True,
      'title': 'CSS Psychology: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'Psychology is a 100-mark optional subject in Group VII of the CSS examination. The paper opens with 20 MCQs of one mark each in the first 30 minutes, with no negative marking. This practice has 20 MCQs from all fourteen sections of the syllabus, from the nature and scope of psychology to forensic psychology; questions from past CSS papers carry their year.',
      'facts': [('Subject', 'CSS optional Group VII: 100 marks (20 MCQs + 80 written)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for Psychology.',
      'extra': '<h3>Study notes</h3><p>Notes on all fourteen sections of the syllabus, with theories, classic studies, key terms, past CSS questions and model outlines.</p><p><a class="btn" href="../psychology-css.html">Psychology: notes, MCQs and guide</a></p>',
      'full': 20, 'mins': 30,
      'areas': [(f"{t['num']}. {t['name']}", n, _PY(i + 1), []) for i, (t, n) in enumerate(zip(PSY['topics'], [2, 1, 1, 2, 1, 1, 2, 1, 2, 1, 2, 2, 1, 1]))],
      'note': 'The real paper has 20 MCQs in the first 30 minutes and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between sections is our estimate; FPSC gives none.'})
if PHY:   # CSS Physics: each paper opens with 20 MCQs (20 marks, 30 minutes, no negative mark; calculator allowed)
    _PH = lambda n: [(PHY_NAME, PHY['topics'][n - 1]['name'])]
    _CSS_PH = {'org': 'FPSC', 'practice': True, 'badge': 'CSS 2027: from 27 January', 'closing': '', 'full': 20, 'mins': 30,
               'source': 'FPSC scheme of the Competitive Examination and its syllabus for Physics (optional Group II, two papers of 100 marks).',
               'extra': '<h3>Study notes</h3><p>Notes on all eight topics with derivations, worked problems, summary boxes, past CSS questions and model outlines.</p><p><a class="btn" href="../physics-css.html">Physics for CSS: notes, MCQs and guide</a></p>',
               'note': 'The real paper has 20 MCQs in the first 30 minutes and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. Keep a calculator and the standard constants at hand. The split between topics is our estimate; FPSC gives none.'}
    _PHF2 = [('Subject', 'CSS optional Group II (200 marks, two papers)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking; calculator allowed')]
    EXAMS.append(dict(_CSS_PH, slug='css-physics-paper-1', short='CSS Physics I',
      title='CSS Physics Paper I: MCQ Practice',
      intro='Physics is a 200-mark optional subject in Group II of the CSS examination, in two papers. Paper I covers mechanics (vectors, Newton’s laws, rigid bodies, gravitation and special relativity), fluid mechanics, waves, oscillations and optics, and heat and thermodynamics. This practice has 20 MCQs in 30 minutes, like the objective part of the paper, with no negative marking; questions from past CSS papers carry their year.',
      facts=[('Paper', 'Physics Paper I: 100 marks (20 MCQs + 80 written)')] + _PHF2,
      areas=[(f"{PHY['topics'][i]['num']}. {PHY['topics'][i]['name']}", 5, _PH(i + 1), []) for i in range(4)]))
    EXAMS.append(dict(_CSS_PH, slug='css-physics-paper-2', short='CSS Physics II',
      title='CSS Physics Paper II: MCQ Practice',
      intro='Paper II of CSS Physics covers electricity and magnetism (electrostatics, magnetostatics, induction and Maxwell’s equations), modern and quantum physics, solid-state physics and electronics, and nuclear physics. This practice has 20 MCQs in 30 minutes, like the objective part of the paper, with no negative marking; questions from past CSS papers carry their year.',
      facts=[('Paper', 'Physics Paper II: 100 marks (20 MCQs + 80 written)')] + _PHF2,
      areas=[(f"{PHY['topics'][i]['num']}. {PHY['topics'][i]['name']}", 5, _PH(i + 1), []) for i in range(4, 8)]))
if ECN:   # CSS Economics: each paper opens with 20 MCQs (20 marks, 30 minutes, no negative mark)
    _EC = lambda n: [(ECN_NAME, ECN['topics'][n - 1]['name'])]
    _CSS_EC = {'org': 'FPSC', 'practice': True, 'badge': 'CSS 2027: from 27 January', 'closing': '', 'full': 20, 'mins': 30,
               'source': 'FPSC scheme of the Competitive Examination and its syllabus for Economics (optional Group I, two papers of 100 marks).',
               'extra': '<h3>Study notes</h3><p>Notes on all sixteen topics with diagrams explained in words, Pakistan’s latest figures, past CSS questions and model outlines.</p><p><a class="btn" href="../economics-css.html">Economics for CSS: notes, MCQs and guide</a></p>',
               'note': 'The real paper has 20 MCQs in the first 30 minutes and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between topics is our estimate; FPSC gives none.'}
    _ECF2 = [('Subject', 'CSS optional Group I (200 marks, two papers)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking')]
    EXAMS.append(dict(_CSS_EC, slug='css-economics-paper-1', short='CSS Economics I',
      title='CSS Economics Paper I: MCQ Practice',
      intro='Economics is a 200-mark optional subject in Group I of the CSS examination, in two papers. Paper I is economic theory: microeconomics, macroeconomics, money and banking, public finance, international trade and economic development. This practice has 20 MCQs in 30 minutes, like the objective part of the paper, with no negative marking; questions from past CSS papers carry their year.',
      facts=[('Paper', 'Economics Paper I: 100 marks (20 MCQs + 80 written)')] + _ECF2,
      areas=[(f"{ECN['topics'][i]['num']}. {ECN['topics'][i]['name']}", k, _EC(i + 1), []) for i, k in zip(range(6), (4, 4, 3, 3, 3, 3))]))
    EXAMS.append(dict(_CSS_EC, slug='css-economics-paper-2', short='CSS Economics II',
      title='CSS Economics Paper II: MCQ Practice',
      intro='Paper II of CSS Economics is the economy of Pakistan: measuring development, planning, agriculture, industry, trade and aid, privatization, interest-free banking, energy, the social sector and the major issues of today. This practice has 20 MCQs in 30 minutes, like the objective part of the paper, with no negative marking; questions from past CSS papers carry their year.',
      facts=[('Paper', 'Economics Paper II: 100 marks (20 MCQs + 80 written)')] + _ECF2,
      areas=[(f"{ECN['topics'][i]['num']}. {ECN['topics'][i]['name']}", 2, _EC(i + 1), []) for i in range(6, 16)]))
if CHM:   # CSS Chemistry: each paper opens with 20 MCQs (20 marks, 30 minutes, no negative mark); ten syllabus topics per paper, two MCQs each
    _CH = lambda n: [(CHM_NAME, CHM['topics'][n - 1]['name'])]
    _CSS_CH = {'org': 'FPSC', 'practice': True, 'badge': 'CSS 2027: from 27 January', 'closing': '', 'full': 20, 'mins': 30,
               'source': 'FPSC scheme of the Competitive Examination and its syllabus for Chemistry (optional Group II, two papers of 100 marks).',
               'extra': '<h3>Study notes</h3><p>Notes on all twenty topics with equations, mechanisms, worked problems, past CSS questions and model outlines.</p><p><a class="btn" href="../chemistry-css.html">Chemistry for CSS: notes, MCQs and guide</a></p>',
               'note': 'The real paper has 20 MCQs in the first 30 minutes and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between topics (two MCQs each) is our estimate; FPSC gives none.'}
    _CHF2 = [('Subject', 'CSS optional Group II (200 marks, two papers)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking')]
    EXAMS.append(dict(_CSS_CH, slug='css-chemistry-paper-1', short='CSS Chemistry I',
      title='CSS Chemistry Paper I: MCQ Practice',
      intro='Chemistry is a 200-mark optional subject in Group II of the CSS examination, in two papers. Paper I covers physical chemistry (atomic structure and quantum chemistry, electrochemistry, thermodynamics, kinetics, surface chemistry and catalysis), analytical chemistry (chemometrics and separation methods) and inorganic chemistry (bonding, acids and bases, and the d- and f-block elements). This practice has 20 MCQs in 30 minutes, like the objective part of the paper, with no negative marking; questions from past CSS papers carry their year.',
      facts=[('Paper', 'Chemistry Paper I: 100 marks (20 MCQs + 80 written)')] + _CHF2,
      areas=[(f"{CHM['topics'][i]['num']}. {CHM['topics'][i]['name']}", 2, _CH(i + 1), []) for i in range(10)]))
    EXAMS.append(dict(_CSS_CH, slug='css-chemistry-paper-2', short='CSS Chemistry II',
      title='CSS Chemistry Paper II: MCQ Practice',
      intro='Paper II of CSS Chemistry covers organic chemistry (basic concepts, hydrocarbons, aromatic compounds, functional groups, substitution and elimination, stereochemistry and spectroscopy), biochemistry (biomolecules and metabolism) and chemical industries (cement, glass, paper, sugar, fertilizers, soaps and detergents). This practice has 20 MCQs in 30 minutes, like the objective part of the paper, with no negative marking; questions from past CSS papers carry their year.',
      facts=[('Paper', 'Chemistry Paper II: 100 marks (20 MCQs + 80 written)')] + _CHF2,
      areas=[(f"{CHM['topics'][i]['num']}. {CHM['topics'][i]['name']}", 2, _CH(i + 1), []) for i in range(10, 20)]))
if PJ:   # CSS Punjabi: 20 MCQs, one section per syllabus part, in the FPSC marks (15/15/15/10/15/15/15)
    _PJT = lambda n: [(PJ_NAME, PJ_TN[n])]
    EXAMS.append(
     {'slug': 'css-punjabi', 'short': 'CSS Punjabi', 'org': 'FPSC', 'practice': True,
      'title': 'CSS Punjabi: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'Punjabi is a 100-mark optional subject in Group VII of the CSS examination. The paper opens with 20 MCQs of one mark each in the first 30 minutes, with no negative marking. This practice has 20 MCQs in Punjabi from all seven parts of the FPSC syllabus, from the history of the language to folk literature; questions drawn from past CSS papers say so in their explanation.',
      'facts': [('Subject', 'CSS optional Group VII: 100 marks (20 MCQs + 80 written)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking'), ('Language', 'Questions in Punjabi (Shahmukhi)')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for Punjabi.',
      'extra': '<h3>Study notes</h3><p>Notes in Punjabi on all seven parts of the syllabus, with past CSS questions and model outlines.</p><p><a class="btn" href="../punjabi-css.html">Punjabi for CSS: notes, MCQs and guide</a></p>',
      'full': 20, 'mins': 30,
      'areas': [('Language and its history', 3, _PJT('Language and Its History'), []), ('Classical poetry', 3, _PJT('Classical Poetry'), []),
                ('Modern poetry', 3, _PJT('Modern Poetry'), []), ('Islamic literature', 2, _PJT('Islamic Literature'), []),
                ('Creative prose', 3, _PJT('Creative Prose'), []), ('Research and criticism', 3, _PJT('Research and Criticism'), []),
                ('Literary genres and folk literature', 3, _PJT('Literary Genres and Folk Literature'), [])],
      'note': 'Each section follows the marks FPSC gives the part in its syllabus. The questions are practice questions written for the syllabus, not an official FPSC key.'})
if PSH:   # CSS Pashto: 20 MCQs, two from each of the ten syllabus parts (FPSC gives no marks per part)
    _PST = lambda n: [(PSH_NAME, PSH_TN[n])]
    EXAMS.append(
     {'slug': 'css-pashto', 'short': 'CSS Pashto', 'org': 'FPSC', 'practice': True,
      'title': 'CSS Pashto: MCQ Practice', 'badge': 'CSS 2027: from 27 January', 'closing': '',
      'intro': 'Pashto is a 100-mark optional subject in Group VII of the CSS examination. The paper opens with 20 MCQs of one mark each in the first 30 minutes, with no negative marking. This practice has 20 MCQs in Pashto, two from each of the ten parts of the FPSC syllabus, from the origin of the language to folk literature and proverbs; questions drawn from past CSS papers say so in their explanation.',
      'facts': [('Subject', 'CSS optional Group VII: 100 marks (20 MCQs + 80 written)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking'), ('Language', 'Questions in Pashto')],
      'source': 'FPSC scheme of the Competitive Examination and its syllabus for Pashto.',
      'extra': '<h3>Study notes</h3><p>Notes in Pashto on all ten parts of the syllabus, with past CSS questions and model outlines.</p><p><a class="btn" href="../pashto-css.html">Pashto for CSS: notes, MCQs and guide</a></p>',
      'full': 20, 'mins': 30,
      'areas': [(f'{_ROM[i]}. {t["name"]}', 2, _PST(t['name']), []) for i, t in enumerate(PSH['topics'])],
      'note': 'FPSC gives no marks for each part, so each of the ten parts has two questions. The questions are practice questions written for the syllabus, not an official FPSC key.'})
if IR:   # CSS International Relations: each paper opens with 20 MCQs (20 marks, 30 minutes, no negative mark)
    _R = lambda *nums: [(IR_NAME, IR['topics'][n - 1]['name']) for n in nums]
    _CSS_IR = {'org': 'FPSC', 'practice': True, 'badge': 'CSS 2027: from 27 January', 'closing': '', 'full': 20, 'mins': 30,
               'source': 'FPSC scheme of the Competitive Examination and its syllabus for International Relations (optional Group I, two papers of 100 marks).',
               'extra': '<h3>Study notes and exam guide</h3><p>Notes on every syllabus topic, with past CSS questions and answer outlines, and a short guide to the papers.</p><p><a class="btn" href="../international-relations.html">International Relations: guide, notes and MCQs</a></p>',
               'note': 'The real paper has 20 MCQs in the first 30 minutes and written questions for 80 marks, so this is MCQ practice, not a mock of the whole paper. The split between topics is our estimate; FPSC gives none.'}
    _IRF2 = [('Subject', 'CSS optional Group I (200 marks, two papers)'), ('MCQ part', '20 MCQs, 30 minutes, no negative marking')]
    EXAMS.append(dict(_CSS_IR, slug='css-international-relations-paper-1', short='CSS International Relations I',
      title='CSS International Relations Paper I: MCQ Practice',
      intro='International Relations is a 200-mark optional subject in Group I of the CSS examination, in two papers. Paper I is the theory paper: the nation-state system, theories and approaches, power, security and foreign policy, war and deterrence, international political economy, nationalism and globalization, diplomacy, international law and arms control, and the UN, IMF, World Bank and ICJ. This practice has 20 MCQs in 30 minutes, like the objective part of the paper, with no negative marking.',
      facts=[('Paper', 'International Relations Paper I: 100 marks (20 MCQs + 80 written)')] + _IRF2,
      areas=[('Introduction and the nation-state system', 2, _R(1), []), ('Theories and approaches', 4, _R(2), []),
             ('Power, security and foreign policy', 3, _R(3), []), ('War, strategy and deterrence', 2, _R(4), []),
             ('International political economy', 2, _R(5), []), ('Nationalism and globalization', 2, _R(6), []),
             ('Diplomacy, law and arms control', 3, _R(7), []), ('UN, IMF, World Bank and ICJ', 2, _R(8), [])]))
    EXAMS.append(dict(_CSS_IR, slug='css-international-relations-paper-2', short='CSS International Relations II',
      title='CSS International Relations Paper II: MCQ Practice',
      intro='Paper II of CSS International Relations is the history and issues paper: relations between the two world wars, the Cold War, the post-Cold War era, international and regional organisations, the foreign policies of the great powers and Pakistan, South Asia, weapons of mass destruction, and today’s issues such as Kashmir and Palestine. This practice has 20 MCQs in 30 minutes, like the objective part of the paper, with no negative marking.',
      facts=[('Paper', 'International Relations Paper II: 100 marks (20 MCQs + 80 written)')] + _IRF2,
      areas=[('Between the two world wars', 2, _R(9), []), ('The Cold War', 3, _R(10), []), ('The post-Cold War era', 2, _R(11), []),
             ('Organisations and their reform', 2, _R(12), []), ('Foreign policy of selected countries', 3, _R(13), []),
             ('South Asia, India-Pakistan and Afghanistan', 3, _R(14), []), ('Weapons of mass destruction', 2, _R(15), []),
             ('Great powers, Kashmir and Palestine', 3, _R(16), [])]))
rnd = random.Random(11)
# HEC LAW-GAT: mock follows the HEC syllabus distribution of 100 MCQs
if GAT:
    GW = [5, 10, 5, 5, 5, 20, 10, 10, 20, 10]
    gtopics = [t['name'] for t in GAT['topics']]
    assert len(gtopics) == len(GW) and sum(GW) == 100
    EXAMS.append(
     {'slug': 'hec-law-gat', 'short': 'LAW-GAT (HEC)', 'org': 'HEC',
      'title': 'HEC LAW-GAT: Law Graduate Assessment Test', 'badge': 'Next test: Sun 28 Mar 2027 (apply by 1 Mar)', 'closing': '',
      'intro': 'Passing the LAW-GAT is required before a law graduate can seek enrolment with the Bar as an advocate. The Education Testing Council (ETC) of HEC holds it four times a year. This mock follows the HEC syllabus: 100 MCQs spread across the six subjects exactly as HEC distributes them.',
      'facts': [('Conducted by', 'Education Testing Council (ETC), Higher Education Commission'), ('Who sits it', 'Holders of an LLB or equivalent degree recognised by HEC/PBC'),
                ('Test', '100 MCQs on the HEC LAW-GAT syllabus'), ('Qualifying score', '50 out of 100; scores valid for two years'),
                ('Last test', 'Sunday 20 December 2026 (result 31 December)'), ('Next test', 'Sunday 28 March 2027 (tentative): announced 14 February, apply by Monday 1 March 2027'), ('2027 tests', '28 March, 11 July, 12 September and 21 November (tentative)')],
      'source': 'HEC LAW-GAT syllabus and ETC Test Calendar January–December 2027.',
      'extra': '<h3>HEC syllabus distribution</h3><div class="scroll"><table><thead><tr><th>Subject</th><th class="num">MCQs</th></tr></thead><tbody><tr><td>Constitution: leading cases 5, Constitution of Pakistan 1973 10, international law 5</td><td>20</td></tr><tr><td>Jurisprudence: English 5, Islamic 5</td><td>10</td></tr><tr><td>Civil Procedure Code</td><td>20</td></tr><tr><td>Criminal law: PPC 10, CrPC 10</td><td>20</td></tr><tr><td>Law of Evidence (Qanun-e-Shahadat Order, 1984)</td><td>20</td></tr><tr><td>Professional Ethics (Chapter XII, PLP &amp; BC Rules 1976)</td><td>10</td></tr></tbody></table></div><div class="btns"><a class="btn" href="../law-gat.html">LAW-GAT notes and MCQs</a><a class="btn ghost" href="../mcqs/law-gat/past-law-gat-questions-2018-2026.html">Past LAW-GAT questions</a></div>',
      'full': 100, 'mins': 100,
      'areas': [(t, GW[i], [(GAT_NAME, t)]) for i, t in enumerate(gtopics)],
      'note': 'The questions in this mock are practice questions written on the HEC syllabus, not official HEC questions. The 100-minute limit is for practice; check the time allowed on your roll number slip.'})

# Supreme Court of Pakistan jobs through ETC (HEC), last date 10 December 2026. ETC-HEC published the approved content
# weightages on 14 Dec 2026 (owner's screenshot; the same PDF is on hec.gov.pk): the mocks follow them. ETC gives marks per subject
# only; we take one MCQ per mark and one minute per MCQ.
SCP_PDF = 'https://www.hec.gov.pk/english/services/students/etc/PublishingImages/Supreme%20Court%20of%20Pakistan-2026%20Approved%20Content%20Weightages.pdf'
SCP_FACTS = [('Recruiting body', 'Supreme Court of Pakistan, through the Education Testing Council (ETC), HEC'),
             ('Posts', '32: Judicial Assistant (BPS-16) 5, Protocol Assistant (BPS-14) 2, Junior Protocol Assistant (BPS-11) 3, Caretaker (BPS-11) 2, Lower Division Clerk (BPS-11) 20'),
             ('How to apply', 'Online only at etc.hec.gov.pk; test fee Rs 1,000 through 1Link/1Bill'), ('Selection', 'Shortlisted candidates are called for the written test and interview'),
             ('Last date to apply', '10 December 2026 (4 pm deadline on the portal)')]
SCP_SRC = 'Supreme Court of Pakistan advertisement "Situations Vacant" (through ETC-HEC), last date 10 December 2026, and ETC-HEC\'s "Approved Content Weightages for the Various Positions for Supreme Court of Pakistan" (2026).'
SCP_TABLE = f"""<h3>Posts and eligibility</h3><div class="scroll"><table><thead><tr><th>Post</th><th class="num">Posts</th><th>Age limit</th><th>Qualification</th><th>Domicile / posting</th></tr></thead><tbody>
<tr><td>Judicial Assistant (BPS-16), regular</td><td>5</td><td>33</td><td>Law graduate; proficiency in MS Office</td><td>Punjab/Islamabad 1 (women), Punjab/Islamabad 1 (minorities), Sindh Urban 1, Sindh Rural 1, AJK 1</td></tr>
<tr><td>Protocol Assistant (BPS-14), contract</td><td>2</td><td>30</td><td>Bachelor's degree; fluent communication; MS Office; aptitude or relevant experience</td><td>Open merit; posting at Lahore and Karachi</td></tr>
<tr><td>Junior Protocol Assistant (BPS-11), contract</td><td>3</td><td>30</td><td>Intermediate; fluent communication; MS Office; aptitude or relevant experience</td><td>Open merit; posting at Islamabad, Lahore and Karachi</td></tr>
<tr><td>Caretaker (BPS-11), contract</td><td>2</td><td>30</td><td>Matriculation; 3 years' relevant experience</td><td>Open merit; posting at Lahore and Karachi</td></tr>
<tr><td>Lower Division Clerk (BPS-11), regular</td><td>20</td><td>30</td><td>Matriculation; one-year IT diploma or MS Office; typing 40 wpm (Urdu word processing preferred)</td><td>Punjab/Islamabad 12 (merit 7, women 2, minorities 2, disabled 1), Sindh Urban 2, Sindh Rural 4, KP 1 (women), Gilgit-Baltistan 1</td></tr></tbody></table></div>
<h3 id="syllabus">Approved test pattern (ETC-HEC)</h3><p>ETC has published the approved content weightages for every post. Marks are given by subject; the number of questions and the time are not stated.</p>
<div class="scroll"><table><thead><tr><th>Post</th><th>Part I: MCQs</th><th>Part II: written</th><th>Part III: skill test</th><th class="num">Total</th></tr></thead><tbody>
<tr><td>Judicial Assistant (BPS-16)</td><td>70: English (grammar, vocabulary) 10, analytical reasoning 10, general knowledge, Islamic Studies and Pakistan Studies 10, IT (MS Word, Excel, PowerPoint) 10, law 30 (Constitution of 1973, Civil Procedure Code 1908, Pakistan Penal Code 1860, Criminal Procedure Code 1898, Qanun-e-Shahadat Order 1984, Specific Relief Act 1877, Contract Act 1872, Supreme Court Rules 2025, Limitation Act 1908)</td><td>30: long questions on these laws 20, English essay (one of three) 10</td><td>MS Office, hands-on 20</td><td>120</td></tr>
<tr><td>Protocol Assistant (BS-14)</td><td>70: English 10, quantitative reasoning 10, IT 10, field subjects 30 (fundamentals of management, core pillars of protocol administration, professional ethics, negotiation skills, business communication, conflict management and public relations), general knowledge, current affairs, Islamic Studies and Pakistan Studies 10</td><td>30: two letters 20, precis 10</td><td>None</td><td>100</td></tr>
<tr><td>Junior Protocol Assistant (BS-11)</td><td>80: English 10, IQ 10, IT 10, the same field subjects 30, general knowledge, current affairs, Islamic Studies and Pakistan Studies 20</td><td>20: letter 10, precis 10</td><td>None</td><td>100</td></tr>
<tr><td>Caretaker (BS-11)</td><td>80: English 10, quantitative reasoning 10, IT 10, field subjects 40 (record keeping and office filing, inventory management, fundamentals of management, professional ethics), general knowledge, current affairs, Islamic Studies and Pakistan Studies 10</td><td>20: report 10, letter 10</td><td>None</td><td>100</td></tr>
<tr><td>Lower Division Clerk (BS-11)</td><td>70: English (grammar, vocabulary, comprehension) 20, quantitative reasoning 10, IT 20, Islamic Studies 10, general knowledge, current affairs and Pakistan Studies 10</td><td>30: essay 10, letter 10, precis 10</td><td>Typing, at least 40 words a minute, 20</td><td>120</td></tr></tbody></table></div>
<p class="note">The skill tests (MS Office for Judicial Assistants, typing for Lower Division Clerks) are held separately at a later stage. <a href="{SCP_PDF}" target="_blank" rel="noopener">ETC's approved content weightages (PDF)</a>. Study notes and practice MCQs for every subject: <a href="../supreme-court.html">Supreme Court jobs preparation</a>. For essays, letters and precis, use the <a href="../english.html">CSS English</a> writing lessons; for typing, the <a href="../typing-test.html">typing speed test</a>.</p>"""
CA_T = ['Economic Issues', 'Political Issues', 'Social Issues', 'Global Issues']
S = lambda n: (SCP_NAME, n)
def SC_ENG(g, v, c, r=0):   # English: grammar, vocabulary, sentence correction, comprehension
    out = [('English: grammar', g, [S('English for the Judicial Assistant Test'), ('English', 'English Grammar')], ['english-grammar']),
           ('English: vocabulary', v, [('English', 'Vocabulary: Synonyms and Antonyms')], ['english-vocabulary']),
           ('English: sentence correction', c, [('English', 'Sentence Structure and Correction')], ['english-grammar'])]
    if r: out.append(('English: comprehension', r, [('English Precis and Composition', 'Reading Comprehension')], ['reading-comprehension']))
    return out
SC_GK = [('General', 'General Knowledge'), ('Everyday Science', 'Everyday Science')]
SC_IS = [('Islamic Studies', 'Quran, Hadith, Seerah, Khulafa-e-Rashideen, Pillars, Beliefs and History'), ('Islamic Studies', 'Mixed Islamic Studies')]
SC_PS = [('Pakistan Studies', 'Pakistan Studies'), ('Pakistan Studies', 'Quaid-e-Azam Muhammad Ali Jinnah')]
SC_CA = [('Current Affairs', t) for t in CA_T]
def SC_GEN(gk, ca, isl, ps):
    return [x for x in [('General knowledge', gk, SC_GK, ['general-knowledge']), ('Current affairs', ca, SC_CA, ['current-affairs']),
                        ('Islamic Studies', isl, SC_IS, ['islamic-studies']), ('Pakistan Studies', ps, SC_PS, ['pakistan-affairs'])] if x[1]]
SC_QUANT = lambda n: ('Quantitative reasoning', n, [('Basic Mathematics', 'Percentages'), ('Basic Mathematics', 'Profit, Loss, Discount and Interest'), ('Basic Mathematics', 'Averages and Age Problems'),
                      ('Basic Mathematics', 'Time and Work'), ('Basic Mathematics', 'Ratio')], ['arithmetic'])
SC_LOGIC = lambda name, n: (name, n, [S('Analytical Reasoning'), ('Logical and Analytical Reasoning', 'Number series'), ('Logical and Analytical Reasoning', 'Coding and decoding'),
                            ('Logical and Analytical Reasoning', 'Classification and odd-one-out')], ['logical-reasoning'])
SC_IT = lambda n: ('IT: MS Word, Excel and PowerPoint', n, [S('MS Office, Internet and Email'), ('Computer Science and Information Technology', 'Data Processing; MS Word, MS Excel and MS PowerPoint')], ['ms-office'])
SC_FIELD = lambda p, m, sec: [('Protocol and business communication', p, [S('Protocol and Business Communication')], ['protocol']),
                              ('Management, ethics, negotiation, conflict and public relations', m, [S('Management, Ethics, Negotiation and Public Relations')], ['protocol']),
                              ('Protocol security arrangements', sec, [S('Security, District Administration and Police')], ['security-administration'])]
SC_BASE = {'org': 'Supreme Court', 'badge': 'Applications open', 'closing': '10 December 2026', 'source': SCP_SRC, 'extra': SCP_TABLE, 'site': 'etc.hec.gov.pk'}
SC_NOTE = 'ETC gives the marks for each subject but not the number of questions or the time; this mock takes one MCQ per mark and one minute per MCQ. '
if SCP:
    EXAMS.append(dict(SC_BASE, slug='supreme-court-judicial-assistant-2026', short='SC Judicial Assistant',
      title='Supreme Court of Pakistan Jobs 2026: Judicial Assistant (BPS-16)', full=70, mins=70,
      facts=SCP_FACTS + [('Approved test', 'MCQs 70 + written 30 + MS Office skill test 20 = 120 marks')],
      intro='The Supreme Court of Pakistan is recruiting 32 staff through ETC (HEC), including 5 Judicial Assistants for law graduates. ETC has published the approved test: 70 marks of MCQs (law 30, English 10, analytical reasoning 10, general knowledge with Islamic and Pakistan Studies 10, IT 10), a written part of 30 and an MS Office skill test of 20. This mock covers the whole MCQ part, law spread over the nine laws ETC names.',
      areas=SC_ENG(4, 3, 3) + [SC_LOGIC('Analytical reasoning', 10)] + SC_GEN(4, 0, 3, 3) + [SC_IT(10),
             ('Law: Constitution of Pakistan, 1973', 4, [S('Constitution of Pakistan, 1973 (after the 26th and 27th Amendments)')], ['constitution']),
             ('Law: Civil Procedure Code, 1908', 4, [S('Code of Civil Procedure, 1908')], ['law-cpc']),
             ('Law: Pakistan Penal Code, 1860', 4, [S('Pakistan Penal Code, 1860'), S('Principles of Criminal Law')], ['law-ppc']),
             ('Law: Criminal Procedure Code, 1898', 4, [S('Code of Criminal Procedure, 1898')], ['law-crpc']),
             ('Law: Qanun-e-Shahadat Order, 1984', 4, [S('Qanun-e-Shahadat Order, 1984')], ['law-evidence']),
             ('Law: Specific Relief Act, 1877', 3, [S('Specific Relief Act, 1877')], []),
             ('Law: Contract Act, 1872', 3, [S('Contract Act, 1872')], []),
             ('Law: Supreme Court Rules, 2025', 2, [S('Supreme Court Rules, 2025')], []),
             ('Law: Limitation Act, 1908', 2, [S('Limitation Act, 1908')], [])],
      note=SC_NOTE + 'The written part (law questions 20, essay 10) and the MS Office skill test (20) are separate: answer outlines and essay topics are in the Applied Legal Questions notes.'))
    EXAMS.append(dict(SC_BASE, slug='supreme-court-ldc-2026', short='SC Lower Division Clerk',
      title='Supreme Court of Pakistan Jobs 2026: Lower Division Clerk (BPS-11)', full=70, mins=70,
      facts=SCP_FACTS + [('Approved test', 'MCQs 70 + written 30 + typing test 20 (at least 40 wpm) = 120 marks')],
      intro='The Supreme Court of Pakistan is recruiting 20 Lower Division Clerks through ETC (HEC). ETC\'s approved test has 70 marks of MCQs: English (grammar, vocabulary and comprehension) 20, IT 20, quantitative reasoning 10, Islamic Studies 10, and general knowledge, current affairs and Pakistan Studies 10; then essay, letter and precis (30) and a typing test (20). This mock covers the MCQ part.',
      areas=SC_ENG(6, 6, 4, 4) + [SC_IT(12), ('IT: fundamentals of information technology', 8, [('Computer Science and Information Technology', 'Basic Computer Studies'), ('Computer Science and Information Technology', 'Computer Hardware and Software Fundamentals'), ('Computer Science and Information Technology', 'Communication Technology: Networking, Email and Social Media')], ['computer-basics']),
             SC_QUANT(10)] + SC_GEN(4, 3, 10, 3),
      note=SC_NOTE + 'The essay, letter and precis (30) and the typing test (40 words a minute, 20 marks, held later) are separate: practise on the typing speed test page daily, and use the letter format in the Office Procedure notes.'))
    EXAMS.append(dict(SC_BASE, slug='supreme-court-protocol-2026', short='SC Protocol Assistant',
      title='Supreme Court of Pakistan Jobs 2026: Protocol Assistant (BS-14)', full=70, mins=70,
      facts=SCP_FACTS + [('Approved test', 'MCQs 70 + letters 20 + precis 10 = 100 marks')],
      intro='The Supreme Court of Pakistan is recruiting 2 Protocol Assistants (BS-14) through ETC (HEC). ETC\'s approved test has 70 marks of MCQs: field subjects 30 (management, protocol administration, professional ethics, negotiation, business communication, conflict management and public relations), English 10, quantitative reasoning 10, IT 10, and general knowledge, current affairs, Islamic and Pakistan Studies 10; then two letters and a precis (30).',
      areas=SC_ENG(4, 3, 3) + [SC_QUANT(10), SC_IT(10)] + SC_FIELD(13, 13, 4) + SC_GEN(3, 3, 2, 2),
      note=SC_NOTE + 'The two letters (20) and the precis (10) are separate: see the letter practice in the Protocol and Business Communication notes and the precis lessons in CSS English.'))
    EXAMS.append(dict(SC_BASE, slug='supreme-court-junior-protocol-2026', short='SC Junior Protocol Assistant',
      title='Supreme Court of Pakistan Jobs 2026: Junior Protocol Assistant (BS-11)', full=80, mins=80,
      facts=SCP_FACTS + [('Approved test', 'MCQs 80 + letter 10 + precis 10 = 100 marks')],
      intro='The Supreme Court of Pakistan is recruiting 3 Junior Protocol Assistants (BS-11) for Islamabad, Lahore and Karachi through ETC (HEC). ETC\'s approved test has 80 marks of MCQs: field subjects 30 (management, protocol administration, professional ethics, negotiation, business communication, conflict management and public relations), general knowledge, current affairs, Islamic and Pakistan Studies 20, English 10, IQ 10 and IT 10; then a letter and a precis (20).',
      areas=SC_ENG(4, 3, 3) + [SC_LOGIC('IQ', 10), SC_IT(10)] + SC_FIELD(13, 13, 4) + SC_GEN(5, 5, 5, 5),
      note=SC_NOTE + 'The letter (10) and the precis (10) are separate: see the letter practice in the Protocol and Business Communication notes and the precis lessons in CSS English.'))
    EXAMS.append(dict(SC_BASE, slug='supreme-court-caretaker-2026', short='SC Caretaker',
      title='Supreme Court of Pakistan Jobs 2026: Caretaker (BS-11)', full=80, mins=80,
      facts=SCP_FACTS + [('Approved test', 'MCQs 80 + report 10 + letter 10 = 100 marks')],
      intro='The Supreme Court of Pakistan is recruiting 2 Caretakers (BS-11) for Lahore and Karachi through ETC (HEC). ETC\'s approved test has 80 marks of MCQs: field subjects 40 (record keeping and office filing, inventory management, fundamentals of management and professional ethics), English 10, quantitative reasoning 10, IT 10, and general knowledge, current affairs, Islamic and Pakistan Studies 10; then a report and a letter (20).',
      areas=SC_ENG(4, 3, 3) + [SC_QUANT(10), SC_IT(10),
             ('Record keeping and office filing', 12, [S('Record Keeping and Inventory Management'), S('Office Procedure: Filing, Noting and Correspondence')], ['office-procedure']),
             ('Inventory and store management', 12, [S('Record Keeping and Inventory Management'), S('Caretaker: Duties, Maintenance and Safety')], ['caretaker']),
             ('Fundamentals of management and professional ethics', 16, [S('Management, Ethics, Negotiation and Public Relations'), ('Problem-Solving and Decision-Making', 'Public interest and ethics')], [])] + SC_GEN(3, 3, 2, 2),
      note=SC_NOTE + 'The report (10) and letter (10) are separate: the Office Procedure notes show the letter format; a report states the facts, what was found and what is recommended.'))

# HEC Higher Education Aptitude Test (HAT): 100 MCQs in 120 minutes; category weights from the HEC/ETC advertisement
if HAT:
    def hk(sec, tname): return [(HAT_SUBJ[sec], n) for n in HAT_PARTS[(sec, tname)]]
    def split(total, shares):   # whole numbers that add up to total, in proportion to shares
        raw = [total * w / sum(shares) for w in shares]; out = [int(x) for x in raw]
        for k in sorted(range(len(raw)), key=lambda k: raw[k] - out[k], reverse=True)[:total - sum(out)]: out[k] += 1
        return out
    V_T = [('Synonyms and antonyms', 30), ('Analogies', 15), ('Sentence completion and correction', 30), ('Reading comprehension', 25)]
    A_T = [('Ordering and conditional logic', 40), ('Critical reasoning: arguments', 30), ('Logical deduction: syllogisms, relations, directions and codes', 30)]
    Q_T = [('Arithmetic: percentages, profit, interest and speed', 25), ('Algebra, logarithms and polynomials', 25), ('Sequences and series', 15), ('Geometry and measurement', 15), ('Probability and statistics', 10), ('Complex numbers', 10)]
    HAT_CATS = [('hat-1', 'HAT-I', 'Engineering and Technology, Computer Science, Mathematics, Statistics, Physics', 30, 30, 40),
                ('hat-2', 'HAT-II', 'Management Sciences, Business Education', 30, 40, 30),
                ('hat-3', 'HAT-III', 'Arts and Humanities, Social Sciences, Psychology (Clinical and Applied) and Law', 40, 35, 25),
                ('hat-4', 'HAT-IV', 'Agriculture and Veterinary Sciences, Biological and Medical Sciences, Physical Sciences, Education, Media and Mass Communication', 40, 30, 30),
                ('hat-general', 'HAT-General', 'Religious Studies (Madrasa graduates)', 40, 30, 30)]
    for slug, nm, disc, v, a, q in HAT_CATS:
        areas = []
        for sec, tl, tot in (('Verbal Reasoning', V_T, v), ('Analytical Reasoning', A_T, a), ('Quantitative Reasoning', Q_T, q)):
            for (tname, _), n in zip(tl, split(tot, [w for _, w in tl])):
                areas.append((f"{sec.split()[0]}: {tname}", n, hk(sec, tname)))
        EXAMS.append({'slug': f'hec-{slug}', 'short': f'HEC {nm}', 'org': 'HEC (ETC)', 'title': f'HEC {nm} Mock Test (Higher Education Aptitude Test)', 'badge': 'Applications open', 'closing': '15 January 2027', 'site': 'etc.hec.gov.pk',
          'intro': f'{nm} is the HAT category for {disc}. The test has 100 MCQs in 120 minutes: English/verbal reasoning {v}%, analytical reasoning {a}% and quantitative reasoning {q}%. This mock follows the same split.',
          'facts': [('Category', f'{nm}: {disc}'), ('Test', '100 MCQs, 120 minutes'), ('Split', f'Verbal {v}% · Analytical {a}% · Quantitative {q}%'), ('Qualifying score', '50 out of 100, valid for two years'), ('Next test', 'Sunday 7 February 2027 (tentative): apply online on etc.hec.gov.pk by Friday 15 January 2027'), ('2027 tests', '7 February, 11 April, 25 July, 17 October and 12 December (tentative)')],
          'source': 'HEC/ETC HAT advertisement (category weights); test schedule from the ETC Test Calendar January–December 2027.',
          'extra': '<p class="note">All five HAT categories, practice by section and how to choose your category: <a href="../hat.html">HAT preparation page</a>. The questions are original practice questions, not official past papers.</p>',
          'full': 100, 'mins': 120, 'areas': areas, 'note': 'Practice mock in the official proportions; the split inside each section is our guide.'})

# HEC Law Admission Test (LAT): official content weightage, Part I 75 MCQs in 100 minutes
if LAT:
    LP = lambda a: (LAT_NAME, f'Past LAT Questions 2026: {a}')
    EXAMS.append(
     {'slug': 'hec-lat', 'short': 'HEC LAT (Law Admission Test)', 'org': 'HEC (ETC)', 'title': 'HEC Law Admission Test (LAT): Mock Test', 'badge': 'Applications open', 'closing': '28 December 2026', 'site': 'etc.hec.gov.pk',
      'intro': 'The Law Admission Test (LAT) of HEC\'s Education Testing Council is required for admission to the LLB degree programme. Part I has 75 MCQs in 100 minutes: English 20, General Knowledge 20, Pakistan Studies 10, Islamiat 10, Urdu 10 and Mathematics 5. Part II (40 minutes) has an essay (15 marks) and a personal statement (10 marks). This mock follows Part I exactly, with questions recalled from the 2026 sittings mixed in.',
      'facts': [('Eligibility', '12 years of education (intermediate or equivalent) in any discipline'), ('Part I', '75 MCQs in 100 minutes'),
                ('Part II', 'Essay, one of three topics, in English or Urdu (15 marks), and a personal statement in English or Urdu (10 marks), in 40 minutes'),
                ('Pass mark', '50 out of 100'), ('Held', 'Several times a year by ETC, HEC; the 2026 sittings were in January, April, June, September and November'),
                ('Next test', 'Sunday 31 January 2027 (tentative); apply online on etc.hec.gov.pk by Monday 28 December 2026, 24:00'), ('2027 tests', '31 January, 25 April, 27 June, 29 August, 31 October and 26 December (tentative)')],
      'source': 'HEC Content Weightages for the Law Admission Test (LAT); questions recalled from the 2026 sittings.',
      'extra': '<p class="note">Study by part, see the recalled 2026 questions and prepare for the essay and personal statement on the <a href="../lat.html">LAT preparation page</a>.</p>',
      'full': 75, 'mins': 100,
      'areas': [('English: recalled LAT questions', 6, [LP('English')]), ('English: synonyms and antonyms', 6, [('English', 'Vocabulary: Synonyms and Antonyms')]),
                ('English: prepositions, grammar and usage', 8, [('English', 'English Grammar'), ('English', 'Grammar, Usage, Vocabulary, Idioms and Analogies')]),
                ('General knowledge: recalled LAT questions', 6, [LP('General Knowledge')]), ('General knowledge: world and general', 8, [('General', 'General Knowledge'), ('Geography', 'Geography')] + [('General', t) for t in GK26_TOPICS.get('General', [])]),
                ('General knowledge: science and organisations', 6, [('Everyday Science', 'Everyday Science'), ('International Organizations', 'United Nations (UN)')] + [('International Organizations', t) for t in GK26_TOPICS.get('International Organizations', [])]),
                ('Pakistan Studies: recalled LAT questions', 3, [LP('Pakistan Studies')]), ('Pakistan Studies', 7, [('Pakistan Studies', 'Pakistan Studies'), ('Pakistan Studies', 'Quaid-e-Azam Muhammad Ali Jinnah')]),
                ('Islamiat: recalled LAT questions', 3, [LP('Islamic Studies')]), ('Islamiat', 7, [('Islamic Studies', 'Quran, Hadith, Seerah, Khulafa-e-Rashideen, Pillars, Beliefs and History')]),
                ('Urdu: recalled LAT questions', 3, [LP('Urdu')]), ('Urdu', 7, [('Urdu', 'Correct Usage, Grammar, Idioms, Proverbs and Literature')]),
                ('Mathematics: recalled LAT questions', 2, [LP('Mathematics')]), ('Mathematics', 3, [('Basic Mathematics', 'Arithmetic, Algebra, Geometry, Averages, Ratios, Percentages, Sets, Equations, Areas, Matrices and Sequences'), ('Basic Mathematics', 'Number System, HCF and LCM')])],
      'note': 'Part II (essay and personal statement) is written separately: see the guide on the LAT preparation page.'})

# Punjab Safe Cities Authority: Police Communication Officer (NTS), advertisement on nts.org.pk, 2 December 2026; test content approved for the post
CS = 'Computer Science and Information Technology'
EXAMS.append(
 {'slug': 'psca-police-communication-officer-2026', 'short': 'PSCA Police Communication Officer', 'org': 'PSCA (NTS)',
  'title': 'Punjab Safe Cities Authority Jobs 2026: Police Communication Officer', 'badge': 'Applications open', 'closing': '15 December 2026', 'site': 'nts.org.pk',
  'intro': 'The Punjab Safe Cities Authority (PSCA) is recruiting 294 Police Communication Officers through NTS, for its Smart City command centres across Punjab. The test follows the approved content for the post: English 20%, Introduction to Information Technology 20%, Basic Computer Knowledge (MS Office) 20%, General Knowledge 10%, a typing test 10% and an essay 20%. This mock covers the MCQ parts in the same proportions.',
  'facts': [('Posts', '294 Police Communication Officers (may increase), contract basis, anywhere in Punjab'), ('Salary', 'PKR 85,000 a month to start, with family health insurance'),
            ('Qualification', 'BCS, BBIT, BS Telecom, MBA-IT, MCS, MSc IT or any equivalent IT-related 16 years of education'),
            ('Age', 'Male up to 25 years, female up to 28 years, on the closing date'), ('Domicile', 'Punjab'),
            ('Skills', 'Typing at least 30 words a minute; MS Office; strong spoken and written Urdu and English'),
            ('Test', 'Computer-based test by NTS; roll number slips at least a week before; result shown on screen'), ('Fee', 'Rs 1,150, paid within 15 days of the advertisement'),
            ('Last date to apply', '15 December 2026, 11:59 pm, on nts.org.pk')],
  'source': 'PSCA advertisement published by NTS (December 2026) and the approved test content and weightage for Police Communication Officer.',
  'extra': '<h3>Approved test content</h3><div class="scroll"><table><thead><tr><th>Part</th><th class="num">Weight</th><th>Prepare on Justujuu</th></tr></thead><tbody>'
           '<tr><td>English (grammar, vocabulary and comprehension)</td><td class="num">20%</td><td><a href="../mcqs/english.html">English MCQs</a> and the <a href="../english/diagnostic.html">English diagnostic test</a></td></tr>'
           '<tr><td>Introduction to Information Technology</td><td class="num">20%</td><td><a href="../mcqs/computer-science-and-information-technology.html">Computer Science and IT MCQs</a></td></tr>'
           '<tr><td>Basic Computer Knowledge (Microsoft Office etc.)</td><td class="num">20%</td><td><a href="../mcqs/computer-science-and-information-technology.html">MS Office MCQs</a></td></tr>'
           '<tr><td>General Knowledge (current affairs and Pakistan affairs)</td><td class="num">10%</td><td><a href="../mcqs/current-affairs.html">Current Affairs</a> and <a href="../mcqs/pakistan-studies.html">Pakistan Studies</a></td></tr>'
           '<tr><td>Skill test: typing, at least 30 words a minute</td><td class="num">10%</td><td><a href="../typing-test.html">Typing speed test</a></td></tr>'
           '<tr><td>Descriptive test: essay writing</td><td class="num">20%</td><td><a href="../english/essay-examiner.html">Essay examiner</a> and the <a href="../english/essay-corner.html">Essay corner</a></td></tr>'
           '</tbody></table></div><p class="note">The weights are from the approved content for this post. The number of MCQs and the time of the NTS test are not given; the mock below uses 70 MCQs in the same proportions.</p>',
  'full': 70, 'mins': 70,
  'areas': [('English: grammar and sentence correction', 7, [('English', 'English Grammar'), ('English', 'Sentence Structure and Correction')]),
            ('English: vocabulary', 7, [('English', 'Vocabulary: Synonyms and Antonyms')]),
            ('English: usage, idioms and comprehension', 6, [('English', 'Grammar, Usage, Vocabulary, Idioms and Analogies')] + ([S('English for the Judicial Assistant Test')] if SCP else [])),
            ('IT: hardware, software and computer basics', 8, [(CS, 'Computer Hardware and Software Fundamentals'), (CS, 'Basic Computer Studies')]),
            ('IT: networks, internet and telecommunication', 6, [(CS, 'Communication Technology: Networking, Email and Social Media'), (CS, 'Telecommunication: Telephone, Mobile, Satellite, GPS and Fibre Optics')]),
            ('IT: security, AI and new technology', 6, [(CS, 'Information Security and Privacy'), (CS, 'Artificial Intelligence'), (CS, 'Latest Developments in Computer Science and IT, 2024–26')]),
            ('Computer knowledge: MS Word, Excel and PowerPoint', 12, [(CS, 'Data Processing; MS Word, MS Excel and MS PowerPoint')]),
            ('Computer knowledge: MS Office, internet and email', 8, [S('MS Office, Internet and Email')] if SCP else [(CS, 'Basic Computer Studies')]),
            ('General knowledge: current affairs', 5, [('Current Affairs', 'Evolving Situation in Pakistan and the World, and Important Events (2025–26)'), ('Current Affairs', 'Mixed Current Affairs')] + [('Current Affairs', t) for t in GK26_TOPICS.get('Current Affairs', [])]),
            ('General knowledge: Pakistan affairs', 5, [('Pakistan Studies', 'Pakistan Studies'), ('Pakistan Studies', 'Quaid-e-Azam Muhammad Ali Jinnah')])],
  'note': 'The typing test (10%) and the essay (20%) are separate: practise them with the typing speed test and the Essay examiner.'})

# KPPSC ASI (Traffic Warden System), KP Police, Advertisement 07/2026 S.No. 1 (owner's screenshot of the advertisement, 8 Dec 2026);
# written exam 9-12 Feb 2027 per KPPSC's "3rd Schedule 2027" (listed on kppsc.gov.pk; dates as reported by pakera.pk, 8 Dec 2026)
KP_T = ('Pakistan Studies', 'Khyber Pakhtunkhwa: Places, People and Facts')
EXAMS.append(
 {'slug': 'kppsc-asi-traffic-warden-2027', 'short': 'KPPSC ASI Traffic Warden', 'org': 'KPPSC',
  'title': 'KPPSC ASI (Traffic Warden System) Written Exam 2027', 'badge': 'Written exam: 9–12 February 2027', 'closing': '', 'site': 'kppsc.gov.pk',
  'intro': 'KPPSC is recruiting 123 Assistant Sub-Inspectors (BPS-11) for the Traffic Warden System of Khyber Pakhtunkhwa Police (Advertisement No. 07/2026). Candidates who passed the physical endurance test now sit four written papers of one hour each, from 9 to 12 February 2027. This page covers all four papers; the mock test below practises the General Knowledge and Current Affairs paper and the Computer Literacy paper.',
  'facts': [('Posts', '123 Assistant Sub-Inspectors of Police (BPS-11), Traffic Warden System, KP Police'), ('Advertisement', 'KPPSC No. 07/2026, Serial No. 1 (last date to apply was 14 May 2026)'),
            ('Qualification', 'Higher Secondary School Certificate (intermediate) or equivalent'), ('Age', '18 to 25 years'),
            ('Stages', 'Physical endurance test → written exam → psychological test → viva voce; then medical examination'),
            ('Written exam', 'Urdu Essay and Comprehension 75, English Essay and Comprehension 75, General Knowledge and Current Affairs 50, Computer Literacy (MS Word, PowerPoint, Excel, internet and email) 50; one hour each'),
            ('Viva voce', '50 marks; total 300'), ('Qualifying marks', '40% in each paper'),
            ('Written exam dates', '9 to 12 February 2027, 10:00 to 11:00 am each day (provisional; KPPSC sends call letters about 15 days before)')],
  'source': 'KPPSC Advertisement No. 07/2026 and KPPSC’s 3rd Schedule 2027 for the written examination (Adv 07/2026, S.No. 1). Always confirm dates and your centre on kppsc.gov.pk.',
  'extra': '<h3>The four written papers</h3><div class="scroll"><table><thead><tr><th>Date (2027)</th><th>Paper</th><th class="num">Marks</th><th>Prepare on Justujuu</th></tr></thead><tbody>'
           '<tr><td>Tue 9 February</td><td>Urdu Essay and Comprehension</td><td class="num">75</td><td><a href="../mcqs/urdu.html">Urdu grammar, idioms and literature</a> and <a href="ppsc-pms-urdu.html">Urdu MCQ practice</a></td></tr>'
           '<tr><td>Wed 10 February</td><td>English Essay and Comprehension</td><td class="num">75</td><td><a href="../english/essay-corner.html">Essay corner</a>, <a href="../english/precis-corner.html">Precis and comprehension corner</a> and the <a href="../english/essay-examiner.html">Essay examiner</a></td></tr>'
           '<tr><td>Thu 11 February</td><td>General Knowledge and Current Affairs</td><td class="num">50</td><td><a href="../mcqs/pakistan-studies/khyber-pakhtunkhwa-places-people-and-facts.html">Khyber Pakhtunkhwa facts</a>, <a href="../mcqs/current-affairs.html">Current Affairs 2026</a> and the mock below</td></tr>'
           '<tr><td>Fri 12 February</td><td>Computer Literacy: MS Word, PowerPoint, Excel, internet and email</td><td class="num">50</td><td><a href="../mcqs/computer-science-and-information-technology.html">Computer MCQs and notes</a> and the mock below</td></tr>'
           '</tbody></table></div><p class="note">Each paper is one hour, 10:00 to 11:00 am; reporting time 9:00 am. You need 40% in every paper. KPPSC has not said which papers are objective (MCQs) and which are written, so prepare both: practise MCQs here and write one short essay and one comprehension answer in Urdu and in English every few days.</p>'
           '<h3>Tips for the essay and comprehension papers</h3><ul><li>Plan for five minutes: a clear opening line, three body paragraphs with one idea each, and a short conclusion.</li><li>Topics for police posts are often on road safety, traffic discipline, public service, drugs, terrorism, the role of the police and social problems.</li><li>In comprehension, answer in your own words, keep to the passage, and write the title last.</li></ul>',
  'full': 100, 'mins': 120, 'pass': 40,
  'areas': [('GK: Khyber Pakhtunkhwa', 8, [KP_T], []),
            ('GK: Pakistan affairs, history and geography', 8, [('Pakistan Studies', 'Pakistan Studies'), ('Pakistan Studies', 'Quaid-e-Azam Muhammad Ali Jinnah'), ('Geography', 'Geography of Pakistan')], ['pakistan-affairs', 'geography-pakistan']),
            ('Current affairs: Pakistan 2026', 12, [('Current Affairs', t) for t in GK26_TOPICS.get('Current Affairs', [])] + [('Current Affairs', 'Evolving Situation in Pakistan and the World, and Important Events (2025–26)')], ['current-affairs-2026', 'current-affairs']),
            ('Current affairs: world and international organizations', 8, [('Current Affairs', 'Global Issues'), ('Current Affairs', 'Mixed Current Affairs')] + [('International Organizations', t) for t in GK26_TOPICS.get('International Organizations', [])], ['current-affairs', 'international-organizations']),
            ('GK: general knowledge, science and sports', 14, [('General', 'General Knowledge'), ('Geography', 'Countries and Capitals'), ('General', 'Famous Inventions, Discoveries, Laws and Theories'), ('General', 'Sports: Cricket'), ('General', 'Famous Firsts: World and Pakistan')], ['general-knowledge', 'everyday-science', 'sports']),
            ('Computer literacy: MS Word, Excel and PowerPoint', 22, [(CS, 'Data Processing; MS Word, MS Excel and MS PowerPoint')], ['ms-office']),
            ('Computer literacy: internet and email', 14, [(CS, 'Communication Technology: Networking, Email and Social Media')] + ([S('MS Office, Internet and Email')] if SCP else []), ['networking', 'ms-office']),
            ('Computer literacy: computer basics', 14, [(CS, 'Basic Computer Studies'), (CS, 'Computer Hardware and Software Fundamentals')], ['computer-basics', 'information-security'])],
  'note': 'The mock has 50 GK and current-affairs questions and 50 computer-literacy questions, as in the 50-mark papers. KPPSC has not announced the number of questions; 40% in each paper is the qualifying mark. The Urdu and English essay and comprehension papers are written: practise them with the links above.'})

# FPSC Senior Auditor (BS-16), Consolidated Advertisement No. 4-B/2026 (Balochistan quota)
ACC = 'Accounting, Auditing and Public Finance'
acc_t = docs(ACC)
ACC_W = [10, 5, 5, 7, 7, 5, 6, 5, 6, 6, 7, 5, 3, 3]
assert len(acc_t) == len(ACC_W) == 14 and sum(ACC_W) == 80
EXAMS.append(
 {'slug': 'fpsc-senior-auditor-2026', 'short': 'Senior Auditor (FPSC)', 'org': 'FPSC',
  'title': 'FPSC Senior Auditor (BS-16) 2026: Balochistan Quota', 'badge': 'Applications open', 'closing': '14 December 2026',
  'site': 'fpsc.gov.pk', 'intro': 'FPSC Consolidated Advertisement No. 4-B/2026 offers 160 posts of Senior Auditor (BS-16) on Balochistan quota in four departments. FPSC\'s Senior Auditor tests usually carry 20 marks of English and 80 marks of professional (accounting and auditing) questions. Both parts are covered on this site, and the mock test below follows that pattern.',
  'facts': [('Advertisement', 'Consolidated No. 4-B/2026 (27 November 2026), "Join Public Service: Balochistan Quota"'),
            ('Posts', '160 Senior Auditor (BS-16): Controller General of Accounts 73, Pakistan Military Accounts Department 44, Auditor General of Pakistan 29, Federal Board of Revenue 14'),
            ('Qualification', "Second Class or Grade 'C' Master's or 4-year Bachelor's in Business Administration, Commerce, Accounting and Finance, Economics, Statistics or Mathematics; or a 2-year Bachelor's with ICMA (Operational Level), CA (Foundation/CAF) or ACCA (Knowledge Level). FBR posts: Master's in Commerce or Business Administration, or a Bachelor's in these with 3 years of accounting or auditing experience"),
            ('Age', '20 to 28 years, plus 5 years general relaxation'), ('Domicile', 'Balochistan'),
            ('Test', 'To be held shortly; FPSC will publish the schedule and syllabus on fpsc.gov.pk'), ('Last date to apply', '14 December 2026')],
  'source': 'FPSC Consolidated Advertisement No. 4-B/2026 (27 November 2026). Test pattern from FPSC syllabi for earlier Senior Auditor tests.',
  'extra': '<h3>Expected test pattern</h3><p>In earlier FPSC syllabi, the Senior Auditor test is an objective (MCQ) test: <b>Part I English, 20 marks</b> (grammar usage, sentence structuring, vocabulary) and <b>Part II Professional Test, 80 marks</b> (accounting principles and procedures; journal, ledger and cash book; annual budget; adjustments and depreciation; financial planning and cost accounting; heads of account and re-appropriation; audit objections; pension documents; public procurement rules).</p><p>FPSC\'s recent BS-16 and BS-17 syllabi also state a qualifying standard of 40% and negative marking of 0.25 for each wrong answer. Check the official syllabus for this advertisement when FPSC issues it.</p><div class="btns"><a class="btn" href="../mcqs/accounting-auditing-and-public-finance.html">Accounting and auditing MCQs and notes</a><a class="btn ghost" href="../mcqs/english.html">English MCQs</a></div>',
  'full': 100, 'mins': 100,
  'areas': [('English: Vocabulary', 7, [('English', 'Vocabulary: Synonyms and Antonyms')]), ('English: Grammar', 7, [('English', 'English Grammar')]),
            ('English: Sentence structure and correction', 6, [('English', 'Sentence Structure and Correction')])]
           + [(t, ACC_W[i], [(ACC, t)]) for i, t in enumerate(acc_t)],
  'note': 'The split of the 80 professional marks across topics is our practice guide, weighted towards accounting and auditing as in earlier FPSC syllabi. It is not an official breakdown.'})
# ---------- PPSC Advertisement 14/2026 (owner's PDF, 17 Dec 2026; closing date 1 January 2027): three mocks for the posts whose
# written test the bank covers (General Ability; Junior Clerk GA 80 + MS Office 20; Audit, Accounts and Finance). Weights between
# subjects are our estimate: the advertisement gives only the 80/20 split for Junior Clerk.
_JPO_A = {a[0]: a[2] for a in next(x for x in EXAMS if x['slug'] == 'ppsc-junior-patrol-officer-2026')['areas']}
_JCO_A = {a[0]: a[2] for a in next(x for x in EXAMS if x['slug'] == 'ppsc-junior-computer-operator-ctd-2026')['areas']}
PP14_NOTE = 'Islamic Studies is replaced by General Knowledge for non-Muslim candidates. The advertisement gives no marks for each subject, so the split above is our estimate.'
PP14_SRC = 'PPSC Advertisement No. 14/2026, published 17 December 2026; pass mark and negative marking from PPSC’s Important Instructions to Candidates (October 2026), as reported.'
EXAMS += [
 {'slug': 'ppsc-assistant-general-ability-2027', 'short': 'PPSC Assistant / Civil Defence Officer', 'org': 'PPSC',
  'title': 'PPSC Assistant and Civil Defence Officer 2027: General Ability Test', 'badge': 'Applications open', 'closing': '01 January 2027',
  'intro': 'PPSC Advertisement 14/2026 sets the same General Ability test, 100 MCQs in 90 minutes on ten subjects, for three posts: Assistant (BS-16) at the Board of Revenue, Lahore; Assistant (BS-16) at the Deputy Commissioner Office, Multan; and Civil Defence Officer / Chief Staff Officer / Provincial Rescue Officer (BS-16), Civil Defence Punjab. All ten subjects are covered on this site.',
  'facts': [('Advertisement', 'No. 14/2026 (published 17 December 2026)'), ('Posts', 'Assistant, Board of Revenue (case 50-RJ/2026): 10 · Assistant, DC Office Multan (52-RJ/2026): 5 · Civil Defence Officer and allied posts (11-RB/2026): 7'),
            ('Written test', '100 MCQs, 100 marks, 90 minutes'), ('Subjects', 'General Knowledge, Pakistan Studies, Current Affairs, Islamic Studies, Geography, Basic Mathematics, English, Urdu, Everyday Science, Basic Computer Studies'),
            ('After the test', 'Board of Revenue Assistants: English typing test on computer (25 words a minute) at a ratio of 1:20'), ('Marking', '0.25 off for each wrong answer; 40% to pass (PPSC Important Instructions)'), ('Last date to apply', '01 January 2027')],
  'source': PP14_SRC, 'extra': '<p><a class="btn ghost" href="../ppsc-jobs-advt-14-2026.html">All posts of Advertisement 14/2026</a> <a class="btn ghost" href="../typing-test.html">Typing speed test</a></p>',
  'neg': 0.25, 'pass': 40, 'full': 100, 'mins': 90, 'areas': [(k, 10, v) for k, v in _JPO_A.items()], 'note': PP14_NOTE},
 {'slug': 'ppsc-junior-clerk-2027', 'short': 'PPSC Junior Clerk (Rawalpindi, Multan, Murree)', 'org': 'PPSC',
  'title': 'PPSC Junior Clerk (BS-11) 2027: Rawalpindi, Multan and Murree', 'badge': 'Applications open', 'closing': '01 January 2027',
  'intro': 'PPSC Advertisement 14/2026 has 76 posts of Junior Clerk (BS-11) in the Deputy Commissioner Offices of Rawalpindi, Multan and Murree (Board of Revenue). The written test is 100 MCQs in 90 minutes: about 80 percent General Ability and about 20 percent MS Office and computer skills. Everything in it is covered on this site.',
  'facts': [('Advertisement', 'No. 14/2026 (published 17 December 2026)'), ('Posts', 'Rawalpindi (case 51-RJ/2026): 31 · Multan (55-RJ/2026): 28 · Murree (54-RJ/2026): 17; domicile of that district only'),
            ('Qualification', 'Intermediate (HSSC, second division); English typing at 25 words a minute; MS Office'), ('Age', '18 to 25 years (up to 30 for men and 33 for women with general relaxation)'),
            ('Written test', '100 MCQs, 100 marks, 90 minutes: General Ability about 80%, MS Office and computer skills about 20%'),
            ('After the test', 'English typing and proficiency test on computer at a ratio of 1:20'), ('Marking', '0.25 off for each wrong answer; 40% to pass (PPSC Important Instructions)'), ('Last date to apply', '01 January 2027')],
  'source': PP14_SRC, 'extra': '<p><a class="btn ghost" href="../ppsc-jobs-advt-14-2026.html">All posts of Advertisement 14/2026</a> <a class="btn ghost" href="../typing-test.html">Typing speed test</a></p>',
  'neg': 0.25, 'pass': 40, 'full': 100, 'mins': 90,
  'areas': [(k, 8 if k == 'General Knowledge' else 9, v) for k, v in _JPO_A.items() if k != 'Basic Computer Studies']
           + [('MS Office and computer skills: MS Word, Excel and PowerPoint', 12, _JCO_A['MS Word, Excel and PowerPoint']),
              ('MS Office and computer skills: computer basics and internet', 8, _JCO_A['Computer basics'] + _JCO_A['Internet, networking and email'])],
  'note': 'Islamic Studies is replaced by General Knowledge for non-Muslim candidates. The 80/20 split is from the advertisement; the split between subjects is our estimate.'},
 {'slug': 'ppsc-accounts-officer-2027', 'short': 'PPSC Accounts / Audit Officer (Health)', 'org': 'PPSC',
  'title': 'PPSC Assistant Director Accounts / Accounts Officer / Audit Officer (BS-17) 2027', 'badge': 'Applications open', 'closing': '01 January 2027',
  'intro': 'PPSC Advertisement 14/2026 has 63 posts of Assistant Director Accounts / Budget and Accounts Officer / Accounts Officer / Audit Officer (BS-17) in the Specialized Healthcare and Medical Education Department. The written test is 100 MCQs in 90 minutes, all on audit, accounts and finance, covered by the Accounting, Auditing and Public Finance section of this site.',
  'facts': [('Advertisement', 'No. 14/2026, case 40-RD/2026 (published 17 December 2026)'), ('Posts', '63: open merit 60, minority 3; contract for 3 years (extendable)'),
            ('Qualification', 'M.Com, B.Com (Hons), or sixteen years of education in Commerce, Finance or Accounting'), ('Age', '21 to 30 years (up to 35 for men and 38 for women with general relaxation)'), ('Domicile', 'Punjab'),
            ('Written test', '100 MCQs, 100 marks, 90 minutes: questions on audit, accounts and finance'), ('Marking', '0.25 off for each wrong answer; 40% to pass (PPSC Important Instructions)'), ('Last date to apply', '01 January 2027')],
  'source': PP14_SRC, 'extra': '<p><a class="btn ghost" href="../ppsc-jobs-advt-14-2026.html">All posts of Advertisement 14/2026</a></p>',
  'neg': 0.25, 'pass': 40, 'full': 100, 'mins': 90, 'areas': [(t, w, [(ACC, t)]) for t, w in zip(acc_t, [12, 6, 6, 9, 9, 6, 8, 6, 8, 8, 9, 6, 4, 3])],
  'note': 'The advertisement says only "questions relating to audit, accounts and finance"; the split across topics is our practice guide.'},
]
assert sum(a[1] for x in EXAMS[-3:] for a in x['areas']) == 300
# KP Police Constable through ETEA, project 914 (owner's file "Jobs, tests and syllabi", 1 Jan 2027; pattern from the Urdu notice).
EXAMS.append(
 {'slug': 'kp-police-constable-etea-2027', 'short': 'KP Police Constable (ETEA)', 'org': 'ETEA',
  'title': 'KP Police Constable (BPS-7) 2027: ETEA Test', 'badge': 'Applications open', 'closing': '03 January 2027',
  'intro': 'Khyber Pakhtunkhwa Police is recruiting constables through ETEA (project 914). The computer-based test has two parts: 80 MCQs in 60 minutes, then 20 short written questions in 15 minutes. You need 40% in each part separately. This mock practises the first part; its subjects are English, Urdu, general knowledge with Pakistan studies, and Islamic studies, at matric level.',
  'facts': [('Post', 'Constable (BPS-7), men and women; the number of seats has not been announced'), ('Domicile', 'Khyber Pakhtunkhwa, merged districts included'), ('Qualification', 'Matric (Middle for the merged-district groups named in the notice)'),
            ('Age', '18 to 25 years; 18 to 30 for the merged-district groups named in the notice'), ('Height', 'Men 5 ft 7 in; women 5 ft 1 in'), ('Running', 'Men one mile, women one kilometre, in 7 minutes (9 minutes for merged districts)'),
            ('First part of the test', '80 MCQs, 60 minutes'), ('Second part', '20 short written questions, 15 minutes'), ('To pass', '40% in each part separately'), ('Last date to apply', '03 January 2027, on ETEA’s site')],
  'source': 'KP Police advertisement, ETEA project 914 (in Urdu). Confirm dates and your centre on etea.edu.pk.',
  'extra': '<h3>The second part: 20 short written questions</h3><ul><li>You have 45 seconds for each answer, so write one clear line and move on.</li><li>Practise by covering the options in the topics below and saying or writing the answer first.</li><li>The subjects are the same as in the first part.</li></ul>'
           '<h3>The physical test</h3><p>Measurement and running come at a separate centre. Start running now, a little more each day, and time yourself over the full distance twice a week.</p>'
           '<p><a class="btn ghost" href="../govt-jobs.html#kp-police-constable-etea-914">Who can apply and how</a> <a class="btn ghost" href="../mcqs/pakistan-studies/khyber-pakhtunkhwa-places-people-and-facts.html">Khyber Pakhtunkhwa facts</a></p>',
  'pass': 40, 'full': 80, 'mins': 60,
  'areas': [('English', 20, _JPO_A['English']), ('Urdu', 20, _JPO_A['Urdu']), ('General Knowledge', 8, _JPO_A['General Knowledge']), ('Khyber Pakhtunkhwa', 4, [KP_T], []),
            ('Pakistan Studies', 8, every('Pakistan Studies')), ('Islamic Studies', 20, _JPO_A['Islamic Studies'])],
  'note': 'The notice names the subjects but gives no marks for each, so the split above is our estimate. It does not say that marks are cut for wrong answers. For candidates of other faiths, see the exemption from Islamic studies in the notice. Choose the Beginner level if you have just finished matric.'})
if SOC:   # Probation / Parole Officer (73 posts): 30 Social Work, 30 Sociology, 40 General Ability, as the advertisement gives it
    _SOW = [3, 3, 2, 3, 3, 2, 2, 2, 3, 3, 2, 2]
    assert len(SOC['topics']) == len(_SOW) and sum(_SOW) == 30
    _SG = [('Sociology: the individual, culture and society', (0, 1, 2)), ('Sociology: stratification, control and change', (3, 4, 5, 6)), ('Sociology: community, institutions and problems of Pakistan', (7, 8, 9)), ('Sociology: thinkers and research methods', (10, 11))]
    EXAMS.append(
     {'slug': 'ppsc-probation-parole-officer-2027', 'short': 'PPSC Probation / Parole Officer', 'org': 'PPSC',
      'title': 'PPSC Probation / Parole Officer (BS-17) 2027', 'badge': 'Applications open', 'closing': '01 January 2027',
      'intro': 'PPSC Advertisement 14/2026 has 73 posts of Probation / Parole Officer (BS-17) in the Punjab Probation and Parole Service, Home Department. The written test has three parts: Social Work or Social Welfare 30%, Sociology or Rural Sociology 30%, and General Ability 40%. This mock follows that split, and notes for all three parts are free on this site.',
      'facts': [('Advertisement', 'No. 14/2026, case 10-RB/2026 (published 17 December 2026)'), ('Posts', '73: open merit 57, women 10, minority 4, special persons 2; contract for 3 years'),
                ('Qualification', 'Master’s in Social Work, Social Welfare, Sociology or Rural Sociology'), ('Age', '23 to 30 years (up to 35 for men and 38 for women with general relaxation)'), ('Domicile', 'Punjab'),
                ('Written test', '100 MCQs: Social Work / Social Welfare 30%, Sociology / Rural Sociology 30%, General Ability 40%'), ('Marking', '0.25 off for each wrong answer; 40% to pass (PPSC Important Instructions)'), ('Last date to apply', '01 January 2027')],
      'source': PP14_SRC,
      'extra': '<h3>How to prepare for each part</h3><ul><li><b>Social Work, 30 marks:</b> <a href="../mcqs/social-work-and-probation.html">Social Work notes and MCQs</a>. If your degree is in sociology, begin here.</li><li><b>Sociology, 30 marks:</b> <a href="../sociology-css.html">Sociology notes and MCQs</a>. They are written for the CSS paper, so they go a little deeper than you need. If your degree is in social work, begin here.</li><li><b>General Ability, 40 marks:</b> the largest part, and the one most candidates neglect. Practise it alone with the <a href="ppsc-assistant-general-ability-2027.html">General Ability mock</a>.</li></ul><p>For the interview, also read the <a href="../' + (TOPIC[(SWK_NAME, _SWK.T_PP)][1].get('npath') or TOPIC[(SWK_NAME, _SWK.T_PP)][1]['path']) + '">probation and parole laws of the Punjab</a>, with the community service rule added in 2025.</p><p><a class="btn ghost" href="../ppsc-jobs-advt-14-2026.html">All posts of Advertisement 14/2026</a></p>',
      'neg': 0.25, 'pass': 40, 'full': 100, 'mins': 90,
      'areas': [('Social Work and Social Welfare', 30, [(SWK_NAME, _SWK.T_SW)], [])]
               + [(n, sum(_SOW[i] for i in ii), [('Sociology for CSS', SOC['topics'][i]['name']) for i in ii], []) for n, ii in _SG]
               + [('General Ability: ' + k, 4, v, BL.AREA_LABELS['ppsc-junior-patrol-officer-2026'][k if k != 'Basic Computer Studies' else 'Basic Computer']) for k, v in _JPO_A.items()],
      'note': 'The 30/30/40 split is from the advertisement; the split inside each part is our estimate. The advertisement does not give the time for this paper, so we use PPSC’s usual 90 minutes. Islamic Studies is replaced by General Knowledge for non-Muslim candidates.'})
    assert sum(a[1] for a in EXAMS[-1]['areas']) == 100
# ---------- AJK Elementary and Secondary Education, NTS screening test (owner's syllabus PDF, 25 Dec 2026) ----------
# Department's "Syllabus for the Screening Test (NTS)": 100 marks per post, weights per head; NTS gives no number of questions or time:
# one MCQ per mark and one minute per MCQ (our assumption); pass 50% (advertisement). Heads with no material on the site yet
# (pedagogy, computer-lab and science-lab management, e-portals) are left out of the Computer and Lab Assistant practice and shown as "soon".
AJK_SRC = 'Department of Elementary and Secondary Education, AJK: Syllabus for the Screening Test (NTS) for Stenographer, Junior Clerk, Computer Assistant and Lab Assistant (December 2026), and its advertisement of 92 posts.'
AJK_X = '<p><a class="btn ghost" href="../ajk-education-jobs-2026.html">All AJK Education posts, seats and syllabus</a> <a class="btn ghost" href="../typing-test.html">Typing speed test</a></p>'
SCJ = 'Supreme Court Jobs'
_KASH = [(CA, 'Relations with India, including the Kashmir Dispute'), ('CSS Current Affairs', 'Kashmir Issue'), ('Pakistan Affairs', 'The Kashmir Issue')]
_AJK = {
 'eng': every('English') + [('English Precis and Composition', 'Reading Comprehension'), ('English Precis and Composition', 'Sentence Correction')],
 'urdu': every('Urdu'),
 'reason': [(SCJ, 'Analytical Reasoning')] + [('Basic Mathematics', t) for t in ('Arithmetic, Algebra, Geometry, Averages, Ratios, Percentages, Sets, Equations, Areas, Matrices and Sequences', 'Percentages', 'Averages and Age Problems', 'Number System, HCF and LCM', 'Fractions, Decimals and Simplification')]
           + [('Logical and Analytical Reasoning', t) for t in ('Number series', 'Coding and decoding', 'Directions and spatial relations', 'Ranking and ordering')],
 'draft': [(SCJ, 'Office Procedure: Filing, Noting and Correspondence'), (SCJ, 'Protocol and Business Communication')],
 'office': [(CS, 'Data Processing; MS Word, MS Excel and MS PowerPoint'), (SCJ, 'MS Office, Internet and Email'), (CS, 'Basic Computer Studies')],
 'records': [(SCJ, 'Record Keeping and Inventory Management'), (SCJ, 'Management, Ethics, Negotiation and Public Relations')],
 'pak': every('Pakistan Studies') + _KASH,
 'it': [(CS, 'Computer Hardware and Software Fundamentals'), (CS, 'Communication Technology: Networking, Email and Social Media'), (CS, 'Computer Abbreviations, Shortcuts and Units')],
 'gk': every('General') + [(CA, 'Mixed Current Affairs')] + [(CA, t) for t in GK26_TOPICS.get(CA, [])],
 'bio': [(BS, t) for t in ('Fundamentals of Living Organisms: Cell Structure and the Nucleus', 'Bio-molecules: Proteins, Lipids, Carbohydrates, Enzymes and Nucleic Acids', 'Plant and Animal Life', 'The Human Body: Parts, Organs and Their Functions', 'Fundamentals of Genetics and Biotechnology')],
 'phy': [(PS, 'Energy Sources: Fossil Fuels, Renewables and Sustainable Use'), ('General', 'Units of Measurement and Measuring Instruments'), ('Everyday Science', 'Everyday Science')],
 'chem': [(PS, 'Basics of Physics and Chemistry: Atomic Structure, Bonding, Radiation, Laws and Principles'), (PS, 'Materials, Chemicals and Their Properties')],
 'maths': [('Basic Mathematics', t) for t in ('Algebra', 'Geometry', 'Equations', 'Ratio', 'Proportion', 'Basic Statistics')],
}
_AJL = {'eng': ['english', 'english-grammar', 'reading-comprehension'], 'urdu': ['urdu'], 'reason': ['arithmetic', 'logical-reasoning'], 'draft': ['office-procedure', 'protocol'],
        'office': ['ms-office', 'computer-basics'], 'records': ['office-procedure'], 'pak': ['pakistan-affairs'], 'it': ['computer-basics', 'networking'], 'gk': ['general-knowledge', 'current-affairs'],
        'bio': ['biological-sciences'], 'phy': ['physical-sciences'], 'chem': ['physical-sciences'], 'maths': ['algebra', 'geometry', 'maths']}
_AJN = {'eng': 'English: grammar, comprehension and verbal reasoning', 'urdu': 'Urdu: grammar, comprehension and verbal reasoning', 'reason': 'Analytical reasoning and basic arithmetic',
        'draft': 'Official drafting, noting and correspondence', 'office': 'Basic computer knowledge: MS Word, Excel, PowerPoint', 'records': 'Record keeping, file management and office procedures',
        'pak': 'Pakistan Studies and Kashmir Studies', 'it': 'Basic IT hardware, networks and internet', 'gk': 'General knowledge and current affairs',
        'bio': 'Core science: Biology', 'phy': 'Core science: Physics', 'chem': 'Core science: Chemistry', 'maths': 'Core science: Mathematics'}
def _ajka(spec): return [(_AJN[k], n, _AJK[k], _AJL[k]) for k, n in spec]
AJK_POSTS = [   # slug, post, scale, spec (covered heads), soon (head, %), skill test
 ('ajk-ese-stenographer-2026', 'Stenographer', 'B-14', [('eng', 10), ('urdu', 10), ('reason', 10), ('draft', 10), ('office', 25), ('records', 15), ('pak', 10), ('it', 5), ('gk', 5)], [], 'typing 40 words a minute in English and Urdu'),
 ('ajk-ese-junior-clerk-2026', 'Junior Clerk', 'B-11', [('eng', 10), ('urdu', 10), ('reason', 10), ('draft', 20), ('office', 15), ('records', 20), ('pak', 10), ('gk', 5)], [], 'typing 25 words a minute in English and Urdu'),
 ('ajk-ese-computer-assistant-2026', 'Computer Assistant', 'B-07', [('eng', 5), ('urdu', 5), ('reason', 10), ('office', 20), ('it', 15), ('pak', 10), ('gk', 5)],
  [('Pedagogy, teaching skills and classroom management', 15), ('Computer lab management, digital record keeping and educational e-portals', 15)], ''),
 ('ajk-ese-lab-assistant-2026', 'Laboratory Assistant', 'B-07', [('eng', 5), ('urdu', 5), ('reason', 10), ('bio', 10), ('phy', 10), ('chem', 10), ('maths', 10), ('office', 5), ('pak', 5), ('gk', 5)],
  [('Pedagogy, practical demonstration and classroom/lab assistance', 10), ('Lab management, safety, apparatus handling and stock records', 15)], ''),
]
for _sl, _post, _bs, _spec, _soon, _skill in AJK_POSTS:
    _n = sum(n for _, n in _spec); assert _n + sum(n for _, n in _soon) == 100, _post
    _soontxt = (' The heads ' + ' and '.join(f'{h.lower()} ({n} marks)' for h, n in _soon) + ' have no material on Justujuu yet and will be developed soon, so this practice has the other ' + str(_n) + ' marks.') if _soon else ' Every head of the syllabus is covered on this site.'
    EXAMS.append({'slug': _sl, 'short': f'AJK {_post} (NTS)', 'org': 'NTS', 'pass': 50,
      'title': f'AJK Education {_post} ({_bs}) 2026: NTS Screening Test Practice', 'badge': 'NTS test: date to be announced', 'closing': '',
      'intro': f'The Department of Elementary and Secondary Education, AJK, has published the syllabus of the NTS screening test for {_post} ({_bs}): 100 marks, with the weight of each head shown below; at least 50% is needed to pass.' + _soontxt,
      'facts': [('Post', f'{_post} ({_bs}), Elementary and Secondary Education Department, AJK'), ('Screening test', '100 marks by NTS; pass mark 50%'),
                ('This practice', f'{_n} MCQs in {_n} minutes (NTS gives no number of questions or time; we assume one MCQ per mark and one minute each)')]
               + ([('Skill test', f'Qualifying, by the Department, for short-listed candidates only: {_skill}')] if _skill else []),
      'source': AJK_SRC, 'extra': AJK_X, 'full': _n, 'mins': _n, 'areas': _ajka(_spec),
      'note': 'The weights are from the Department’s syllabus. InPage (part of “basic computer knowledge”) has no questions on the site yet.' + (' Still to come: ' + '; '.join(f'{h} ({n}%)' for h, n in _soon) + '.' if _soon else '')})
# ---------- Punjab Counter Narcotics Force (CNF) vacancies (owner's screenshots of punjabcnf.gop.pk, 23 Dec 2026) ----------
# Officer posts: 100 MCQs / 90 minutes, general part 25% + field part 75%. We cover the general part and four of the six laws
# for Assistant Director (Legal); the two narcotics laws and the IT/AI field part are 'soon'.
CNF_SRC = 'Punjab Counter Narcotics Force (CNF), Excise, Taxation and Narcotics Control Department, Government of the Punjab: vacancy announcements on punjabcnf.gop.pk (December 2026).'
CNF_X = '<p><a class="btn ghost" href="../punjab-cnf-jobs-2027.html">All Punjab CNF posts and how to apply</a></p>'
_ETHN = 'Ethics for Non-Muslim Candidates'
EXAMS += [
 {'slug': 'punjab-cnf-general-part-2027', 'short': 'Punjab CNF: general part', 'org': 'Punjab CNF',
  'title': 'Punjab CNF Jobs 2027: General Part Practice (Deputy Director, Assistant Director Legal, Sub-Inspector)', 'badge': 'Applications open', 'closing': '03 January 2027',
  'intro': 'The Punjab Counter Narcotics Force tests its Deputy Director (IT/AI), Assistant Director (Legal) and Sub-Inspector (IT/AI) candidates with 100 MCQs in 90 minutes. A quarter of the paper is general: General Knowledge, Pakistan Studies, Current Affairs, Islamic Studies, Ethics, English, Urdu, Everyday Science and Basic Mathematics. This practice gives you that general part: 25 MCQs at the pace of the real test.',
  'facts': [('Posts', 'Deputy Director (IT/AI) 1, Assistant Director (Legal) 2, Sub-Inspector (IT/AI) 16'), ('Written test', '100 MCQs, 100 marks, 90 minutes: general part 25%, questions on the qualification 75%'),
            ('General part', 'General Knowledge, Pakistan Studies, Current Affairs, Islamic Studies, Ethics, English, Urdu, Everyday Science, Basic Mathematics (Assistant Director Legal also Basic Computer Studies)'),
            ('Last date to apply', '03 January 2027 (applications by post or by hand, CNF headquarters, Lahore)')],
  'source': CNF_SRC, 'extra': CNF_X, 'full': 25, 'mins': 23,
  'areas': [('General Knowledge', 4, _JPO_A['General Knowledge'], ['general-knowledge', 'sports', 'awards']),
            ('Pakistan Studies', 3, _JPO_A['Pakistan Studies'], ['pakistan-affairs']),
            ('Current Affairs', 4, _JPO_A['Current Affairs'], ['current-affairs']),
            ('Islamic Studies', 3, _JPO_A['Islamic Studies'], ['islamic-studies']),
            ('Ethics', 2, [(_ETHN, t) for t in ('Meaning, Definition and Scope of Ethics', 'Relation of Ethics with Religion, Law, Society and Science', 'Moral Theories', 'Moral Ethics and Society')], ['ethics']),
            ('English', 3, _JPO_A['English'], ['english-vocabulary', 'english-grammar']),
            ('Urdu', 2, _JPO_A['Urdu'], ['urdu']),
            ('Everyday Science', 2, _JPO_A['Everyday Science'], ['everyday-science']),
            ('Basic Mathematics', 2, _JPO_A['Basic Mathematics'], ['maths', 'arithmetic'])],
  'note': 'The advertisement gives 25% to the general part but no marks for each subject, so the split above is our estimate. Assistant Director (Legal) candidates also get Basic Computer Studies in this part: practise it in Computer Science and IT.'},
 {'slug': 'punjab-cnf-assistant-director-legal-2027', 'short': 'Punjab CNF Assistant Director (Legal): laws', 'org': 'Punjab CNF',
  'title': 'Punjab CNF Assistant Director (Legal) 2027: Law Practice Test', 'badge': 'Applications open', 'closing': '03 January 2027',
  'intro': 'Three quarters of the Assistant Director (Legal) test are on six laws: the Constitution of Pakistan 1973, the Punjab Control of Narcotic Substances Act 2025, the Control of Narcotic Substances Act 1997, the Qanun-e-Shahadat Order 1984, the Pakistan Penal Code and the Code of Criminal Procedure 1898. This practice covers four of them, 50 MCQs at the pace of the real test. Practice on the two narcotics laws will be developed soon.',
  'facts': [('Posts', 'Assistant Director (Legal): 2 (open merit 1, minority 1)'), ('Written test', '100 MCQs, 100 marks, 90 minutes: general part 25%, laws 75%'),
            ('Laws in the test', 'Constitution of Pakistan 1973; Punjab Control of Narcotic Substances Act 2025; Control of Narcotic Substances Act 1997; Qanun-e-Shahadat Order 1984; Pakistan Penal Code; Code of Criminal Procedure 1898'),
            ('Last date to apply', '03 January 2027 (applications by post or by hand, CNF headquarters, Lahore)')],
  'source': CNF_SRC, 'extra': '<p><a class="btn ghost" href="punjab-cnf-general-part-2027.html">General part practice (25 MCQs)</a> <a class="btn ghost" href="../punjab-cnf-jobs-2027.html">All Punjab CNF posts and how to apply</a></p>', 'full': 50, 'mins': 45,
  'areas': [('Constitution of Pakistan, 1973', 14, [('Supreme Court Jobs', 'Constitution of Pakistan, 1973 (after the 26th and 27th Amendments)'), ('LAW-GAT', 'Constitution of Pakistan, 1973'), ('Constitutional Law', 'Constitution of Pakistan and Its Fundamental Principles')], ['constitution']),
            ('Qanun-e-Shahadat Order, 1984', 12, [('Supreme Court Jobs', 'Qanun-e-Shahadat Order, 1984'), ('LAW-GAT', 'Law of Evidence: Qanun-e-Shahadat Order, 1984')], ['law-evidence']),
            ('Pakistan Penal Code, 1860', 12, [('Supreme Court Jobs', 'Pakistan Penal Code, 1860'), ('LAW-GAT', 'Pakistan Penal Code, 1860')], ['law-ppc']),
            ('Code of Criminal Procedure, 1898', 12, [('Supreme Court Jobs', 'Code of Criminal Procedure, 1898'), ('LAW-GAT', 'Code of Criminal Procedure, 1898')], ['law-crpc'])],
  'note': 'The split between the four laws is our estimate; the advertisement gives none. The Control of Narcotic Substances Act 1997 and the Punjab Control of Narcotic Substances Act 2025 are not in this practice yet.'},
]
# ---------- Judicial exams (owner, 23 Dec 2026): objective practice, weights from the official or reported test specifications ----------
if JUD:
    _JN = {t['jlaw']: t['name'] for x in data if x.get('jud') for t in x['topics']}
    _jj = lambda *ns: [(JUD_NAME, _JN[n]) for n in ns if n in _JN]
    _JLINK = lambda slug, txt: f'<p><a class="btn ghost" href="../judicial/{slug}.html">{txt}</a> <a class="btn ghost" href="../judicial.html">All judicial and legal exams</a></p>'
    EXAMS += [
     {'slug': 'judicial-sindh-civil-judge-preliminary', 'short': 'Sindh Civil Judge: preliminary test', 'org': 'High Court of Sindh',
      'title': 'Sindh Civil Judge Preliminary Test: Mock (100 MCQs)', 'badge': 'Practice: next test date awaited', 'closing': '',
      'intro': 'The first stage of the Sindh Civil Judge and Judicial Magistrate exam is an MCQ test: English 25%, General Knowledge 25%, the Constitution and core laws 20%, civil and criminal laws 15%, family laws 10% and special laws 5%. This mock follows those weights.',
      'facts': [('Stage', 'Preliminary MCQ test; written papers and interview follow'), ('Weights', 'English 25, GK 25, Constitution and core laws 20, civil and criminal laws 15, family laws 10, special laws 5'), ('Syllabus', 'See the full syllabus and past questions on the Sindh Civil Judge page')],
      'source': 'High Court of Sindh / SIBA test specification for the Civil Judge preliminary test (2025), restated in our words.', 'extra': _JLINK('civil-judge-sindh', 'Sindh Civil Judge: syllabus and past papers'),
      'full': 100, 'mins': 100,
      'areas': [('English', 25, _JPO_A['English'], ['english-vocabulary', 'english-grammar']),
                ('General Knowledge', 25, _JPO_A['General Knowledge'] + _JPO_A['Current Affairs'] + _JPO_A['Pakistan Studies'], ['general-knowledge', 'current-affairs', 'pakistan-affairs']),
                ('Constitution and core laws', 20, _jj(48, 1, 2, 3, 4), ['constitution', 'law-cpc', 'law-crpc', 'law-evidence', 'law-ppc']),
                ('Civil and criminal laws', 15, _jj(5, 6, 22, 24, 23, 16), ['law-special']),
                ('Family laws', 10, _jj(10, 9, 12), ['law-family']),
                ('Special laws', 5, _jj(49, 32), [])],
      'note': 'The weights are from the 2025 test specification; the number of questions and the time are our assumption (one MCQ per mark, one minute each).'},
     {'slug': 'judicial-sindh-adsj-preliminary', 'short': 'Sindh AD&SJ: preliminary test', 'org': 'High Court of Sindh',
      'title': 'Sindh Additional District & Sessions Judge Preliminary Test: Mock (100 MCQs)', 'badge': 'Practice: next test date awaited', 'closing': '',
      'intro': 'The Sindh AD&SJ preliminary MCQ test gives English 25%, General Knowledge 25%, the Constitution and core laws 20%, civil and criminal laws 17%, family laws 9% and special laws 4%. This mock follows those weights.',
      'facts': [('Stage', 'Preliminary MCQ test; written papers and interview follow'), ('Weights', 'English 25, GK 25, Constitution and core laws 20, civil and criminal laws 17, family and personal laws 9, special laws 4')],
      'source': 'High Court of Sindh / SIBA test specification for the AD&SJ preliminary test (2026), restated in our words.', 'extra': _JLINK('adsj-sindh', 'Sindh AD&SJ: syllabus and past papers'),
      'full': 100, 'mins': 100,
      'areas': [('English', 25, _JPO_A['English'], ['english-vocabulary', 'english-grammar']),
                ('General Knowledge', 25, _JPO_A['General Knowledge'] + _JPO_A['Current Affairs'] + _JPO_A['Pakistan Studies'], ['general-knowledge', 'current-affairs', 'pakistan-affairs']),
                ('Constitution and core laws', 20, _jj(48, 1, 2, 3, 4), ['constitution', 'law-cpc', 'law-crpc', 'law-evidence', 'law-ppc']),
                ('Civil and criminal laws', 17, _jj(5, 6, 22, 24, 16, 15, 29, 17), ['law-special']),
                ('Family and personal laws', 9, _jj(10, 9, 12, 13), ['law-family']),
                ('Special laws', 4, _jj(49, 50), [])],
      'note': 'The weights are from the 2026 test specification; the number of questions and the time are our assumption.'},
     {'slug': 'judicial-punjab-civil-judge-objective', 'short': 'Punjab Civil Judge: objective practice', 'org': 'Lahore High Court', 'practice': True,
      'title': 'Punjab Civil Judge-cum-Magistrate: Objective Practice Test (100 MCQs)', 'badge': 'Practice: next exam date awaited', 'closing': '',
      'intro': 'In the Lahore High Court exam a quarter of each law paper, English and Urdu is MCQs, and the General Knowledge paper is all MCQs. This practice test covers the objective part of all seven papers.',
      'facts': [('Papers', 'Seven papers of 100 marks: Civil Law-I, Civil Law-II, Criminal Law, General Law, English, Urdu (with Islamiat), General Knowledge'), ('MCQs', '25% of Papers I to VI; all of Paper VII'), ('Pass', '40% in each paper, 45% overall; interview 300 marks')],
      'source': 'Lahore High Court, press release of 22 April 2025 (revised syllabi), restated in our words.', 'extra': _JLINK('civil-judge-punjab', 'Punjab Civil Judge: syllabus and official past papers'),
      'full': 100, 'mins': 100,
      'areas': [('Civil Law-I (Contract, Guardians, Limitation, family laws, rent)', 14, _jj(5, 12, 7, 9, 13, 56), ['law-family']),
                ('Civil Law-II (CPC, Arbitration, Specific Relief, Land Revenue)', 14, _jj(1, 20, 6, 22), ['law-cpc']),
                ('Criminal Law (PPC, CrPC, Juvenile Justice, Police Order)', 14, _jj(4, 2, 26, 55), ['law-ppc', 'law-crpc']),
                ('General Law (Qanun-e-Shahadat, Constitution, Civil Courts)', 14, _jj(3, 48, 18), ['law-evidence', 'constitution']),
                ('English', 8, _JPO_A['English'], ['english-vocabulary', 'english-grammar']),
                ('Urdu and Islamiat', 8, _JPO_A['Urdu'] + _JPO_A['Islamic Studies'], ['urdu', 'islamic-studies']),
                ('General Knowledge (Pakistan, world, everyday science)', 28, _JPO_A['Pakistan Studies'] + _JPO_A['Current Affairs'] + _JPO_A['Everyday Science'], ['pakistan-affairs', 'current-affairs', 'everyday-science'])],
      'note': 'The split of this practice test is our estimate from the share of MCQs in each paper; the real exam is mostly written. Write answers to the past questions on the Punjab page as well.'},
     {'slug': 'judicial-punjab-adpp-objective', 'short': 'Punjab ADPP (prosecutor): objective practice', 'org': 'PPSC', 'practice': True,
      'title': 'PPSC Assistant District Public Prosecutor: Objective Practice Test (75 MCQs)', 'badge': 'Practice: next advertisement awaited', 'closing': '',
      'intro': 'The PPSC prosecutor exam has three criminal law papers, each with a 25-mark objective part: criminal procedure, substantive criminal law and evidence. This practice test covers those three objective parts.',
      'facts': [('Papers', 'Criminal Law-I Procedure 150 (objective 25), Criminal Law-II Substantive 100 (objective 25), Criminal Law-III Evidence 100 (objective 25), English 50'), ('After the papers', 'Psychological assessment and interview')],
      'source': 'PPSC syllabus for Assistant District Public Prosecutor (Case 8H2021), restated in our words.', 'extra': _JLINK('prosecutor-punjab', 'Punjab ADPP: syllabus and laws'),
      'full': 75, 'mins': 75,
      'areas': [('Criminal procedure', 25, _jj(2, 26, 55), ['law-crpc']),
                ('Substantive criminal law', 25, _jj(4, 24, 23, 28, 21), ['law-ppc']),
                ('Evidence and medical jurisprudence', 25, _jj(3, 53), ['law-evidence'])],
      'note': 'One MCQ per objective mark; the time is our assumption.'},
    ]
POOL = 300   # questions kept per mock section
def _vary(lst, cap=2, limit=2500):
    """Fewer look-alikes in a mock pool (HAT, after a student's comment, 16 Dec 2026): at most `cap` questions from one family of
    near-identical single questions (same wording with other names or numbers), and one passage or puzzle from each family of
    near-identical passages, with all of that passage's questions."""
    fams, out, pkeep = {}, [], {}
    W = lambda s: frozenset(re.findall(r'[a-z]+', s.lower()))
    def fam_of(w, kind, th):
        b = (kind, len(w) // 6)
        for bb in (b, (kind, b[1] - 1), (kind, b[1] + 1)):
            for f in fams.get(bb, []):
                if len(w & f[0]) / max(1, len(w | f[0])) >= th: return f
        f = [w, 0]; fams.setdefault(b, []).append(f); return f
    for q in lst[:limit]:
        if '\n\n' in q[0]:
            p = q[0].split('\n\n', 1)[0]
            if p not in pkeep:
                f = fam_of(W(p), 'p', 0.5); pkeep[p] = f[1] == 0; f[1] += 1
            if pkeep[p]: out.append(q)
        else:
            f = fam_of(W(q[0] + ' ' + ' '.join(map(str, q[1]))), 's', 0.7)
            if f[1] < cap: f[1] += 1; out.append(q)
    return out
def _lvmix(lst):
    """Harder questions (level 2-3) and basic ones in turn, so every mock pool holds enough of both for the Beginner and Advanced choices."""
    h = [q for q in lst if q[6] >= 2]; b = [q for q in lst if q[6] < 2]
    out = []
    for row in itertools.zip_longest(h, b):
        out += [x for x in row if x is not None]
    return out
def _interleave(keys, tidx, tlist, borrow=False):
    """Equal share for every topic: shuffle each topic, then take one question from each in turn."""
    lists = []
    for k in keys:
        sj, t = TOPIC[k]
        if k not in tidx: tidx[k] = len(tlist); tlist.append([t['name'], t['path'], t['npath']])
        qs = [[q['q'], q['o'], q['a'], tidx[k], q.get('ex', ''), q.get('ref', ''), q.get('lv') or 1] + ([1] if _isp(q) else []) for q in t['qs'] if not q.get('img') and not (borrow and q.get('local'))]
        rnd.shuffle(qs); lists.append(qs)
    out = []
    for row in itertools.zip_longest(*lists):
        out += [x for x in row if x is not None]
    return out
# ---------- ECP Assistant Election Commissioner (BS-17): mock test in the ECP's syllabus (owner's copy of the syllabus, 13 Dec 2026) ----------
# MCQ test 100 marks, 60% to pass: English 10, Islamiat 10, Current Affairs 10, Pakistan Affairs 10, GK 10, Intelligence/IQ 15,
# Constitution 15, Elections Act 2017 20; then an English essay (about 1,500 words, 2 hours, one of 10 topics). Time for the MCQ test
# is not given in the syllabus; the ECP's 2025 paper (past_ecp.py) had 100 MCQs in 100 minutes, in this order of subjects.
ECP_SYL = [('English', 10), ('Islamiat', 10), ('Current Affairs', 10), ('Pakistan Affairs', 10), ('General Knowledge', 10),
           ('Intelligence/IQ', 15), ('Constitution of Pakistan', 15), ('The Elections Act 2017', 20)]
assert sum(n for _, n in ECP_SYL) == 100
if ELA:
    _ek = lambda ks: [k for k in ks if k in TOPIC]
    ECP_AREAS = [
     ('English', 10, _ek([('English', 'English Grammar'), ('English', 'Sentence Structure and Correction'), ('English', 'Vocabulary: Synonyms and Antonyms'), ('English', 'Grammar, Usage, Vocabulary, Idioms and Analogies')]), ['english', 'english-vocabulary', 'english-grammar']),
     ('Islamiat', 10, _ek(every('Islamic Studies')), ['islamic-studies']),
     ('Current Affairs', 10, _ek([('Current Affairs', t) for t in GK26_TOPICS.get('Current Affairs', [])] + [('Current Affairs', 'Evolving Situation in Pakistan and the World, and Important Events (2025–26)'), ('Current Affairs', 'Global Issues'), ('Current Affairs', 'Mixed Current Affairs')]), ['current-affairs-2026', 'current-affairs']),
     ('Pakistan Affairs', 10, _ek([('Pakistan Studies', 'Pakistan Studies'), ('Pakistan Studies', 'Quaid-e-Azam Muhammad Ali Jinnah')] + (every(PAF_NAME) if PAF else [])), ['pakistan-affairs']),
     ('General Knowledge', 10, _ek([('General', 'General Knowledge'), ('Geography', 'Countries and Capitals'), ('General', 'Famous Inventions, Discoveries, Laws and Theories'), ('General', 'Famous Firsts: World and Pakistan')]), ['general-knowledge', 'everyday-science', 'geography']),
     ('Intelligence/IQ', 15, _ek(every(MART_SUBJ['logical']) + every(MART_SUBJ['quant'])) if MART_SUBJ else [], ['logical-reasoning', 'analogies', 'sequences', 'arithmetic']),
     ('Constitution of Pakistan', 15, _ek(every('Constitutional Law')), ['constitution']),
     ('The Elections Act 2017', 20, _ek(every(ELA_NAME) + [(PAST_SUBJ, 'Elections Act 2017')]), [])]
    assert [(a[0], a[1]) for a in ECP_AREAS] == ECP_SYL
    _ecp_tbl = ('<h3>The ECP’s syllabus for the MCQ test</h3><div class="scroll"><table><thead><tr><th>Subject</th><th class="num">Marks</th><th>Prepare on Justujuu</th></tr></thead><tbody>'
        + ''.join(f'<tr><td>{e(n)}</td><td class="num">{m}</td><td>{l}</td></tr>' for (n, m), l in zip(ECP_SYL, [
            '<a href="../english-precis-composition.html">English notes and MCQs</a>', '<a href="../mcqs/islamic-studies.html">Islamic Studies MCQs</a>',
            '<a href="../mcqs/current-affairs.html">Current Affairs</a> and <a href="../international-events.html">International Events</a>',
            '<a href="../pakistan-affairs.html">Pakistan Affairs notes and MCQs</a>', '<a href="../mcqs/general.html">General knowledge MCQs</a>',
            '<a href="../pms-mental-ability.html">Mental ability and reasoning MCQs</a>', '<a href="../mcqs/constitutional-law.html">Constitutional Law notes and MCQs</a>',
            '<a href="../elections-act-2017.html"><b>Elections Act 2017 notes and MCQs</b></a>']))
        + '<tr><td><b>Total</b></td><td class="num"><b>100</b></td><td>Passing marks: 60%</td></tr></tbody></table></div>'
        '<h3>English essay</h3><p>Candidates write an English essay of about <b>1,500 words</b> on one of <b>ten</b> given topics in <b>two hours</b>. The ECP looks for research-based knowledge as well as expression and style.</p>'
        '<p><a class="btn" href="../english/essay-corner.html">Essay corner: from outline to full essay</a></p>')
    EXAMS.append(
     {'slug': 'ecp-assistant-election-commissioner', 'short': 'ECP Assistant Election Commissioner', 'org': 'ECP',
      'title': 'ECP Assistant Election Commissioner (BS-17) Test 2026', 'badge': 'Applications open', 'closing': '31 December 2026', 'site': 'jobs.ecp.gov.pk',
      'intro': 'The Election Commission of Pakistan is recruiting 14 Assistant Election Commissioners (BS-17). The written test has two parts: a 100-mark MCQ test in eight subjects, with 60% to pass, and an English essay. The Elections Act 2017 carries the most marks (20), then the Constitution and intelligence/IQ (15 each). This mock follows the ECP’s marks for each subject.',
      'facts': [('Posts', '14 Assistant Election Commissioners (BS-17): open merit 12, female 1, non-Muslim 1'), ('Last date to apply', '31 December 2026, online on jobs.ecp.gov.pk'),
                ('MCQ test', '100 marks: English 10, Islamiat 10, Current Affairs 10, Pakistan Affairs 10, General Knowledge 10, Intelligence/IQ 15, Constitution of Pakistan 15, Elections Act 2017 20'),
                ('Passing marks', '60%'), ('English essay', 'About 1,500 words on one of ten topics, in 2 hours'), ('Time for the MCQ test', '100 MCQs in 100 minutes, as in the ECP’s 2025 paper')],
      'source': 'The ECP’s syllabus for the post of Assistant Election Commissioner (BS-17) and its job portal (jobs.ecp.gov.pk), December 2026. Confirm the test date and pattern on the ECP’s website.',
      'extra': _ecp_tbl + '<p><a class="btn" href="../past-papers/ecp-aec-2025.html">The ECP’s 2025 paper, with answers</a> <a class="btn ghost" href="../ecp-assistant-election-commissioner-2026.html">The post: eligibility and how to apply</a></p>',
      'full': 100, 'mins': 100, 'pass': 60, 'areas': ECP_AREAS,
      'note': 'Marks for each subject are the ECP’s, and 100 MCQs in 100 minutes is the pattern of its 2025 paper. The mix of questions inside each subject is our estimate, and the ECP has not said whether wrong answers lose marks.'})

if MDCAT:   # MDCAT mocks: a new paper every time, from the unit questions (every one with an explanation)
    def _mk(sub, a=1, b=99): return [('MDCAT ' + sub, u['name']) for x in MDCAT if x['name'] == sub for u in x['units'] if a <= u['num'] <= b]
    def _nx(a, b): return [('MDCAT ' + MDCAT_NUMS['name'], u['name']) for u in MDCAT_NUMS['units'] if a <= u['num'] <= b]
    EXAMS.append({'slug': 'mdcat-mock-test', 'short': 'MDCAT', 'org': 'PMDC', 'title': 'MDCAT Full Mock Test', 'badge': 'MDCAT 2027: date awaited', 'closing': '', 'site': 'pmdc.pk',
      'intro': 'A full MDCAT in the official pattern: 180 MCQs in 3 hours, with Biology 81, Chemistry 45, Physics 36, English 9 and Logical Reasoning 9. Every start gives you a new paper, every answer has an explanation, and the report shows which units to study next.',
      'facts': [('Questions', '180 MCQs, one mark each'), ('Time', '3 hours'), ('Biology', '81 (45%)'), ('Chemistry', '45 (25%)'), ('Physics', '36 (20%)'), ('English and Logical Reasoning', '9 each (5% each)'), ('Negative marking', 'None'), ('To pass', '55% for MBBS (99 marks), 50% for BDS (90 marks)')],
      'source': 'Pakistan Medical and Dental Council (PMDC), notice of MDCAT 2026 and the MDCAT curriculum.',
      'extra': '', 'full': 180, 'mins': 180, 'pass': 55,
      'pnote': 'Section weights are PMDC’s. The full mock is 180 MCQs in 180 minutes with PMDC’s mix of 15% easy, 70% moderate and 15% difficult questions; shorter tests keep the same balance. There is no negative marking, so answer every question.',
      'areas': [('Biology', 81, _mk('Biology'), []), ('Chemistry', 45, _mk('Chemistry'), []), ('Physics', 36, _mk('Physics'), []), ('English', 9, _mk('English'), []), ('Logical Reasoning', 9, _mk('Logical Reasoning'), [])],
      'note': 'Section weights are PMDC’s for MDCAT 2025 and 2026. PMDC had not announced a new pattern for 2027 when this page was written (29 December 2026).'})
    EXAMS.append({'slug': 'mdcat-nums-mock-test', 'short': 'NUMS MDCAT', 'org': 'NUMS', 'title': 'NUMS MDCAT Mock Test (Paper I)', 'badge': 'NUMS 2027: date awaited', 'closing': '', 'site': 'numspak.edu.pk',
      'intro': 'The National University of Medical Sciences (NUMS) holds its own MDCAT for the Army medical colleges. This mock follows Paper I of 2026: 150 MCQs in 2 hours 45 minutes, with Biology 55, Chemistry 40, Physics 40 and English 15. A new paper every time, with explanations.',
      'facts': [('Paper I', '150 MCQs in 2 hours 45 minutes'), ('Biology', '55'), ('Chemistry', '40'), ('Physics', '40'), ('English', '15'), ('Paper II', '50 psychological questions in 15 minutes (not in this mock)'), ('Negative marking', 'None'), ('To pass', '55% for MBBS, 50% for BDS')],
      'source': 'National University of Medical Sciences, MDCAT 2026 information (numspak.edu.pk).', 'extra': '', 'full': 150, 'mins': 165, 'pass': 55,
      'pnote': 'Paper I of the NUMS MDCAT: 150 MCQs in 165 minutes, with no negative marking, 20% easy, 60% moderate and 20% difficult. Shorter tests keep the same balance.',
      'areas': [('Biology', 55, _nx(1, 6), []), ('Chemistry', 40, _nx(7, 7), []), ('Physics', 40, _nx(8, 8), []), ('English', 15, _nx(9, 9), [])],
      'note': 'This mock has its own question bank: questions written only for NUMS, and questions asked in the NUMS papers of 2025 and 2026, each with an explanation. None of them is in our PMDC mock, unit tests or diagnostic. The mix is NUMS’s own: 20% easy, 60% moderate and 20% difficult. Section weights are those NUMS gave for 2026. Confirm the next pattern on numspak.edu.pk.'})
# (GRE audit, 28 Dec 2026: the mixed 54-question 'GRE practice test' is replaced by the GRE simulator, gre/simulator.html)

for ex in EXAMS:   # the economy statistics page, highlighted on the economy exam pages
    if ex['slug'] in ('ppsc-pms-pakistan-economy-and-development', 'css-economics-paper-1', 'css-economics-paper-2', 'css-pakistan-affairs', 'css-current-affairs'):
        ex['extra'] = econ_box('../', wrap=False) + ex.get('extra', '')

for ex in EXAMS:
    tlist, tidx, areas = [], {}, []
    ex['xareas'] = []
    used = set()   # a question goes into one section of a mock only
    own_all = {k for area in ex['areas'] for k in area[2]}   # a section's own topics are never borrowed by another section
    for ai, area in enumerate(ex['areas']):
        aname, n, keys = area[:3]
        labs = area_labels(ex, area)
        extra = [k for l in labs for k in LBL[l] if k not in own_all]
        extra = list(dict.fromkeys(extra))
        ex['xareas'].append((labs, extra))
        def _fresh(lst):
            out = []
            for q in lst:
                k = (' '.join(q[0].lower().split()), str(q[1][q[2]]).strip().lower())   # same stem with a different answer ("Which sentence is correct?") is a different question; case and spacing ignored
                if k not in used: used.add(k); out.append(q)
            return out
        vary = _vary if ex['slug'].startswith('hec-hat') else (lambda x: x)
        own = _lvmix(_fresh(vary(_interleave(keys, tidx, tlist))))
        rel = _lvmix(_fresh(vary(_interleave(extra, tidx, tlist, True)))) if extra else []
        take = POOL - min(len(rel), int(POOL * 0.4)) if rel else POOL
        qs = own[:take]; qs += rel[:POOL - len(qs)]
        kept = {q[0] for q in qs}
        for q in own + rel:
            if q[0] not in kept: used.discard(q[0])   # questions not kept stay free for later sections
        rnd.shuffle(qs)
        areas.append({'name': aname, 'id': slugify(aname), 'n': n, 'qs': qs[:300]})
    ex['pool'] = sum(len(a['qs']) for a in areas)
    open(os.path.join(PUB, 'data', 'exam-' + ex['slug'] + '.json'), 'w', encoding='utf-8').write(json.dumps({'name': ex['title'], 'full': ex['full'], 'mins': ex['mins'], 'areas': areas, 'topics': tlist, **({'neg': ex['neg']} if ex.get('neg') else {}), **({'pass': ex['pass']} if ex.get('pass') else {})}, ensure_ascii=False, separators=(',', ':')))

# ---------- daily challenge (retention): 10 PMS GK questions a day, the same for every student ----------
# Monthly files data/daily/YYYY-MM.json = {"YYYY-MM-DD": [[q, o, a, ex, ref, topic, url], ...10]}, drawn from the PMS GK mock pool
# in a fixed shuffled order so a question does not come back for about a year.
_gkd = json.load(open(os.path.join(PUB, 'data', 'exam-ppsc-pms-general-knowledge.json'), encoding='utf-8'))
_dpool = [q for a in _gkd['areas'] for q in a['qs']]
random.Random(2026).shuffle(_dpool)
os.makedirs(os.path.join(PUB, 'data', 'daily'), exist_ok=True)
import datetime as _dtd
_d0 = _dtd.date(2026, 12, 1); _month = {}
for _k in range(400):
    _day = _d0 + _dtd.timedelta(days=_k)
    _set = [_dpool[(_k * 10 + j) % len(_dpool)] for j in range(10)]
    _month.setdefault(_day.strftime('%Y-%m'), {})[_day.isoformat()] = [
        [q[0], q[1], q[2], q[4] if len(q) > 4 else '', q[5] if len(q) > 5 else '', _gkd['topics'][q[3]][0], _gkd['topics'][q[3]][1]] for q in _set]
for _m, _v in _month.items():
    open(os.path.join(PUB, 'data', 'daily', _m + '.json'), 'w', encoding='utf-8').write(json.dumps(_v, ensure_ascii=False, separators=(',', ':')))

# ---------- home ----------
import random
random.seed(7)
rows = ''
for i in range(20):
    a = random.randrange(4)
    filled = i < 14
    rows += f'<div class="row"><i>{i+1}</i>' + ''.join(
        f'<span class="bub{" f" if filled and j == a else ""}" style="--d:{i}">{"ABCDE"[j]}</span>' for j in range(4)) + '</div>'
sheet = f'''<div class="sheet" role="img" aria-label="An answer sheet: practice MCQs, study notes and mock tests, free for everyone">
<div class="sheet-head"><div class="box"><span>Practice</span><b>MCQs</b></div><div class="box"><span>Study</span><b>Notes</b></div><div class="box"><span>Mock</span><b>Tests</b></div><div class="box"><span>Fee</span><b>Free</b></div></div>
<div class="rows">{rows}</div></div>'''

cards = ''.join(f'''<a class="card" href="mcqs/{s["slug"]}.html"><h3>{e(s["name"])}</h3><p>{e("; ".join(t["name"] for t in s["topics"][:3]))}{"…" if len(s["topics"])>3 else ""}</p></a>''' for s in data)

def exam_card(ex, root=''):
    b = f'<span class="badge{"" if ex["closing"] else " ok"}"{close_attr(ex)}>{e(badge_text(ex))}</span>'
    when = f'<p><b>Last date: {e(ex["closing"])}</b></p>' if ex['closing'] else ''
    return f'<a class="card" href="{root}exams/{ex["slug"]}.html">{b}<h3>{e(ex["title"])}</h3>{when}<p>Syllabus-wise MCQs, notes and a {ex["full"]}-question {"MCQ practice test" if ex.get("practice") else "mock test"} with topic-wise analysis.</p></a>'

# Each phase: (show until this date, message). The browser shows the first phase not yet past,
# counts the days left, and hides the card once every phase is over.
# ETC Test Calendar January–December 2027 (owner's screenshot of ETC's table, 27 Dec 2026; LAT 1 matches ETC's advertisement:
# announced 13 Dec, apply by 28 Dec, test 31 Jan). Rows: (announced, last date to apply (24:00), roll number slips, test (tentative), result).
ETC2027 = {
 'LAT': [('2026-12-13', '2026-12-28', '2027-01-18', '2027-01-31', '2027-03-01'), ('2027-03-07', '2027-03-22', '2027-04-16', '2027-04-25', '2027-05-21'),
         ('2027-05-09', '2027-05-26', '2027-06-18', '2027-06-27', '2027-07-22'), ('2027-07-11', '2027-07-28', '2027-08-20', '2027-08-29', '2027-09-24'),
         ('2027-09-12', '2027-09-29', '2027-10-22', '2027-10-31', '2027-11-24'), ('2027-11-14', '2027-11-29', '2027-12-13', '2027-12-26', '2028-01-24')],
 'LAW-GAT': [('2027-02-14', '2027-03-01', '2027-03-22', '2027-03-28', '2027-04-15'), ('2027-05-30', '2027-06-16', '2027-07-05', '2027-07-11', '2027-07-28'),
             ('2027-08-01', '2027-08-16', '2027-09-02', '2027-09-12', '2027-09-29'), ('2027-10-10', '2027-10-25', '2027-11-12', '2027-11-21', '2027-12-08')],
 'USAT': [('2026-12-27', '2027-01-15', '2027-01-29', '2027-02-07', '2027-02-22'), ('2027-02-28', '2027-03-15', '2027-04-02', '2027-04-11', '2027-05-10'),
          ('2027-06-13', '2027-06-28', '2027-07-16', '2027-07-25', '2027-08-23'), ('2027-09-05', '2027-09-20', '2027-10-08', '2027-10-17', '2027-11-16')],
 'HAT': [('2026-12-27', '2027-01-15', '2027-01-29', '2027-02-07', '2027-02-22'), ('2027-02-28', '2027-03-15', '2027-04-02', '2027-04-11', '2027-04-28'),
         ('2027-06-13', '2027-06-28', '2027-07-16', '2027-07-25', '2027-08-11'), ('2027-09-05', '2027-09-20', '2027-10-08', '2027-10-17', '2027-11-03'),
         ('2027-10-31', '2027-11-15', '2027-12-03', '2027-12-12', '2027-12-29')]}
ETC_NAMES = {'LAT': 'Law Admission Test (LAT), for LLB admission', 'LAW-GAT': 'Law Graduate Assessment Test (LAW-GAT), for enrolment as an advocate',
             'USAT': 'Undergraduate Studies Admission Test (USAT), for admissions and scholarships', 'HAT': 'Higher Education Aptitude Test (HAT MS/MPhil and HAAT PhD)'}
def _etcd(d):
    import datetime as _d
    x = _d.date.fromisoformat(d); return f"{x.strftime('%a')} {x.day} {x.strftime('%b %Y')}"
def _etc_phases(test, first=0, extra_first=()):
    """Card phases from the calendar: for each sitting, announcement, last date, test and result (the browser shows the current one)."""
    ph = list(extra_first)
    for i, (an, ld, rs, td, rd) in enumerate(ETC2027[test][first:]):
        n = test
        if not ph or ph[-1][0] < an: ph.append((an, f'Next {n}: ETC announces it on {_etcd(an)}; apply online on etc.hec.gov.pk by {_etcd(ld)} (24:00)'))
        ph.append((ld, f'Last date to apply: {_etcd(ld)} (24:00), online on etc.hec.gov.pk, for the {n} of {_etcd(td)}'))
        ph.append((td, f'{n} on {_etcd(td)} (tentative); roll number slips from {_etcd(rs)}'))
        ph.append((rd, f'Result of the {_etcd(td)} {n}: {_etcd(rd)} (tentative)'))
    return ph
ETC_NOTE = 'Dates from ETC’s Test Calendar January–December 2027; ETC says they may be revised, so check etc.hec.gov.pk and hec.gov.pk.'
UPCOMING = [
 {'org': 'PMDC', 'cat': 'mdcat', 'title': 'MDCAT 2027', 'sub': 'Entry test for MBBS and BDS, all Pakistan',
  'phases': [('2027-01-15', 'Admissions 2026-27: public medical colleges must finish by 15 January 2027 (extended)'), ('2027-02-28', 'Admissions 2026-27: private medical colleges must finish by 28 February 2027 (extended)'),
             ('2027-03-02', 'Admissions 2026-27: public dental colleges must finish by 2 March 2027 (extended)'), ('2027-03-31', 'Admissions 2026-27: private dental colleges must finish by 31 March 2027 (extended)'),
             ('2027-12-31', 'MDCAT 2027: date to be announced by PMDC')],
  'links': [('mdcat.html', 'Start preparing'), ('mdcat/past-papers.html', 'Past papers'), ('exams/mdcat-mock-test.html', 'Mock test')]},
 {'org': 'HEC (ETC)', 'title': 'HAT: Higher Education Aptitude Test', 'sub': 'For MS/MPhil and PhD admission and HEC scholarships · 100 MCQs, 120 minutes · five tests in 2027',
  'phases': _etc_phases('HAT', extra_first=[('2026-12-31', 'Result of the 13 December 2026 HAT: 31 December 2026 · next HAT announced 27 December')]),
  'links': [('hat.html', 'HAT preparation'), ('exams/hec-hat-1.html', 'HAT-I mock'), ('exams/hec-hat-3.html', 'HAT-III mock')]},
 {'org': 'HEC (ETC)', 'title': 'Law Admission Test (LAT)', 'sub': 'For LLB admission · 75 MCQs + essay and personal statement · six tests in 2027',
  'phases': _etc_phases('LAT'),
  'links': [('lat.html', 'LAT preparation'), ('exams/hec-lat.html', 'LAT mock test'), ('mcqs/lat-past-questions.html', 'Recalled 2026 questions')]},
 {'org': 'HEC (ETC)', 'title': 'USAT: Undergraduate Studies Admission Test', 'sub': 'For undergraduate admissions and scholarships · six categories by your intermediate stream · four tests in 2027',
  'phases': _etc_phases('USAT'),
  'links': [('hec-tests.html#etc2027', 'ETC test calendar 2027'), ('skills.html', 'Practise English, maths and reasoning')]},
 {'org': 'PPSC', 'title': 'PPSC Advertisement 14/2026: 266 posts', 'sub': 'Junior Clerks (Rawalpindi, Multan, Murree), Probation Officers, Accounts and Audit Officers, Assistants, Civil Defence Officers and more · mock tests ready', 'new': True,
  'phases': [('2027-01-01', 'Last date to apply: Friday 1 January 2027 (online on ppsc.gop.pk)'), ('2027-06-30', 'PPSC tests: schedules on ppsc.gop.pk')],
  'links': [('ppsc-jobs-advt-14-2026.html', 'All posts and how to apply'), ('exams/ppsc-junior-clerk-2027.html', 'Junior Clerk mock'), ('exams/ppsc-assistant-general-ability-2027.html', 'General Ability mock'), ('exams/ppsc-accounts-officer-2027.html', 'Accounts Officer mock'), ('exams/ppsc-probation-parole-officer-2027.html', 'Probation Officer mock')]},
 {'org': 'Punjab CNF', 'title': 'Punjab Counter Narcotics Force: 54 posts', 'sub': 'Sub-Inspector (IT/AI), Assistant Director (Legal), Deputy Director (IT/AI), Lady Constable, Junior Computer Operator, Driver, Cook and more · practice tests ready', 'new': True,
  'phases': [('2027-01-02', 'Last date to apply: 2 January 2027 for support staff (officer posts until 3 January), by post or by hand at CNF headquarters, Lahore'), ('2027-01-03', 'Last date to apply: 3 January 2027 for officer posts (support staff closed on 2 January)'), ('2027-04-30', 'Tests and interviews in Lahore: schedule on punjabcnf.gop.pk')],
  'links': [('punjab-cnf-jobs-2027.html', 'All posts and how to apply'), ('exams/punjab-cnf-general-part-2027.html', 'General part practice'), ('exams/punjab-cnf-assistant-director-legal-2027.html', 'AD Legal law practice')]},
 {'org': 'BPSC', 'title': 'BPSC Advertisement 10/2026: 102 posts', 'sub': 'Head Nurse, Special Education Teacher, Speech Therapist, Pharmacist, Social Welfare Officer and more · preparation coming soon', 'new': True,
  'phases': [('2027-01-12', 'Last date to apply: Tuesday 12 January 2027 (online on bpsc.gob.pk)'), ('2027-06-30', 'BPSC tests: roll number slips on bpsc.gob.pk; preparation on Justujuu coming soon')],
  'links': [('bpsc-jobs-advt-10-2026.html', 'All posts and how to apply')]},
 {'org': 'SPSC', 'title': 'SPSC Advertisement 09/2026: 62 posts', 'sub': 'Law Officers, Planning Officers, Assistants, Clinical Psychologists and more · preparation coming soon', 'new': True,
  'phases': [('2026-12-28T17:00', 'Last date to apply: 28 December 2026, 5:00 pm (online on spsc.gov.pk)'), ('2027-06-30', 'SPSC tests: schedule on spsc.gov.pk; preparation on Justujuu coming soon')],
  'links': [('spsc-jobs-advt-09-2026.html', 'All posts and how to apply')]},
 {'org': 'ECP', 'title': 'Assistant Election Commissioner (BS-17): 14 posts', 'sub': 'Election Commission of Pakistan · MCQ test (Elections Act 2017 20 marks) + English essay · age 18 to 30', 'new': True,
  'phases': [('2026-12-31', 'Last date to apply: 31 December 2026 (online on jobs.ecp.gov.pk)'), ('2027-06-30', 'Test and interview: the ECP will call short-listed candidates')],
  'links': [('exams/ecp-assistant-election-commissioner.html', 'AEC mock test'), ('past-papers/ecp-aec-2025.html', '2025 paper'), ('elections-act-2017.html', 'Elections Act 2017 notes'), ('ecp-assistant-election-commissioner-2026.html', 'Post and how to apply')]},
 {'org': 'KPPSC', 'title': 'KPPSC Advertisement 10/2026: 176 posts', 'sub': 'Sub Accountant, Forest and Wildlife Officers, Veterinary Officers, Assistant District Attorney and more · preparation coming soon', 'new': True,
  'phases': [('2026-12-17', 'Last date to apply: 17 December 2026, 5:00 pm (online on kppsc.gov.pk)')],   # closed: off the boards from 18 Dec 2026 (owner)
  'links': [('kppsc-jobs-advt-10-2026.html', 'All posts and how to apply')]},
 {'org': 'AJK (NTS)', 'title': 'AJK Education Department: 92 posts', 'sub': 'Stenographer, Junior Clerk, Lab Assistant, Computer Assistant · NTS syllabus out, practice tests ready', 'new': True,
  'phases': [('2026-12-25', 'Last date to apply: 25 December 2026 (online on nts.org.pk)'), ('2027-06-30', 'NTS screening test (100 marks, pass 50%): date to be announced on nts.org.pk')],
  'links': [('ajk-education-jobs-2026.html', 'Posts, syllabus and how to apply'), ('exams/ajk-ese-stenographer-2026.html', 'Stenographer practice'), ('exams/ajk-ese-junior-clerk-2026.html', 'Junior Clerk practice'),
            ('exams/ajk-ese-computer-assistant-2026.html', 'Computer Assistant practice'), ('exams/ajk-ese-lab-assistant-2026.html', 'Lab Assistant practice'), ('typing-test.html', 'Typing speed test')]},
 {'org': 'PSCA (NTS)', 'title': 'Police Communication Officer, Punjab Safe Cities Authority', 'sub': '294 posts · PKR 85,000 a month · apply on nts.org.pk',
  'phases': [('2026-12-15', 'Last date to apply: 15 December 2026 (pay the Rs 1,150 fee within 15 days of the advertisement)'), ('2027-06-30', 'Computer-based test by NTS: date to be announced; roll number slips a week before')],
  'links': [('exams/psca-police-communication-officer-2026.html', 'PCO mock test'), ('typing-test.html', 'Typing speed test'), ('english/essay-examiner.html', 'Essay examiner')]},
 {'org': 'PPSC', 'title': 'PMS: Combined Competitive Exam 2026', 'sub': '48 BS-17 posts · Advertisement 12/2026',
  'phases': [('2026-11-30', 'Last date to apply: 30 November 2026'), ('2027-01-10', 'Phase I: General Knowledge paper (100 MCQs) on Sunday 10 January 2027 (tentative). Only those who pass it sit the other papers.'), ('2027-12-31', 'Phase II: remaining papers for candidates who pass GK; dates to be announced by PPSC')],
  'links': [('pms-gk.html', 'GK guide and daily plan'), ('exams/ppsc-pms-general-knowledge.html', 'PMS GK mock test'), ('pms-mental-ability.html', 'Paper II: Mental Ability'), ('exams/ppsc-pms-pakistan-economy-and-development.html', 'Economy MCQ practice'), ('exams/ppsc-pms-urdu.html', 'Urdu MCQ practice'), ('pms-syllabus.html', 'Full syllabus'), ('past-papers.html#pms', 'Past papers')]},
 {'org': 'Supreme Court', 'title': 'Supreme Court of Pakistan: 32 posts through ETC', 'sub': 'Judicial Assistant, Protocol Assistant, Junior Protocol Assistant, Caretaker, LDC',
  'phases': [('2026-12-10', 'Last date to apply: 10 December 2026'), ('2027-06-30', 'Test: ETC will inform shortlisted candidates')],
  'links': [('supreme-court.html', 'Preparation for every post'), ('exams/supreme-court-judicial-assistant-2026.html', 'Judicial Assistant mock'), ('exams/supreme-court-ldc-2026.html', 'LDC mock'), ('exams/supreme-court-protocol-2026.html', 'Protocol mock'), ('exams/supreme-court-junior-protocol-2026.html', 'Junior Protocol mock'), ('exams/supreme-court-caretaker-2026.html', 'Caretaker mock')]},
 {'org': 'HEC', 'title': 'LAW-GAT (Law Graduate Assessment Test)', 'sub': 'For law graduates seeking enrolment with the Bar · four tests in 2027',
  'phases': _etc_phases('LAW-GAT', extra_first=[('2026-12-31', 'Result of the 20 December 2026 test: 31 December 2026')]),
  'links': [('exams/hec-law-gat.html', 'LAW-GAT mock test'), ('law-gat.html', 'Notes and MCQs'), ('mcqs/law-gat/past-law-gat-questions-2018-2026.html', 'Past questions')]},
 {'org': 'FPSC', 'title': 'Senior Auditor (BS-16), Balochistan quota', 'sub': '160 posts · Advertisement 4-B/2026',
  'phases': [('2026-12-14', 'Last date to apply: 14 December 2026'), ('2027-06-30', 'Test: date to be announced by FPSC')],
  'links': [('exams/fpsc-senior-auditor-2026.html', 'Senior Auditor mock test'), ('mcqs/accounting-auditing-and-public-finance.html', 'Accounting MCQs'), ('mcqs/english.html', 'English MCQs')]},
 {'org': 'FPSC', 'title': 'CSS 2027 written examination', 'sub': 'Written exam in 19 cities',
  'phases': [('2026-12-04', 'Applications closed. Signed hard copies and requisite documents were required to reach FPSC before 4 December 2026.'), ('2027-01-27', 'Written exam: 27 January to 7 February 2027 (FPSC date sheet)'), ('2027-02-07', 'Written exam in progress: ends 7 February 2027')],
  'links': [('css-written.html', 'Date sheet and plan'), ('english.html', 'CSS English'), ('css-past-papers.html', 'Past papers'), ('css.html', 'CSS at a glance')]},
 {'org': 'KPPSC', 'title': 'ASI (Traffic Warden System), KP Police', 'sub': '123 posts · BPS-11 · Advertisement 07/2026 · for candidates who passed the physical test',
  'phases': [('2027-02-12', 'Written exam 9–12 February 2027: Urdu, English, GK and Current Affairs, Computer Literacy (10–11 am daily; call letters about 15 days before)'), ('2027-06-30', 'Psychological test and viva for those with 40% in every paper: dates by KPPSC')],
  'links': [('exams/kppsc-asi-traffic-warden-2027.html', 'ASI mock and syllabus'), ('mcqs/pakistan-studies/khyber-pakhtunkhwa-places-people-and-facts.html', 'Khyber Pakhtunkhwa GK'), ('mcqs/computer-science-and-information-technology.html', 'Computer MCQs')]},
 {'org': 'ETEA', 'title': 'Constable (BPS-7), Khyber Pakhtunkhwa Police', 'sub': 'ETEA project 914 · men and women · matric', 'new': True,
  'phases': [('2027-01-03', 'Last date to apply: 3 January 2027 (online, ETEA)'), ('2027-06-30', 'Physical test and computer-based test: dates to be announced by ETEA')],
  'links': [('exams/kp-police-constable-etea-2027.html', 'Constable mock test'), ('govt-jobs.html#kp-police-constable-etea-914', 'Who can apply'), ('mcqs/pakistan-studies/khyber-pakhtunkhwa-places-people-and-facts.html', 'Khyber Pakhtunkhwa GK')]},
 {'org': 'KPPSC', 'title': 'KP PMS written examination', 'sub': 'PMS Officer BPS-17',
  'phases': [('2026-12-30', 'Compulsory papers from 30 December 2026'), ('2027-01-16', 'Exam in progress: optional papers until 16 January 2027')],
  # owner's directions, 23 Dec 2026 (item 4): this card led only to the general MCQs page. KP PMS has the six CSS-style compulsory
  # papers (Essay, Precis and Composition, Everyday Science, Current Affairs, Pakistan Affairs, Islamiat), so it links to each.
  'links': [('english/essay-corner.html', 'English Essay'), ('english/precis-corner.html', 'Precis and Composition'), ('general-science-ability.html', 'Everyday Science'),
            ('css-current-affairs.html', 'Current Affairs'), ('pakistan-affairs.html', 'Pakistan Affairs'), ('islamic-studies-css.html', 'Islamiat'),
            ('mcqs/pakistan-studies/khyber-pakhtunkhwa-places-people-and-facts.html', 'KP: places, people and facts')]},
 {'org': 'PPSC', 'title': 'Junior Patrol Officer (BS-11)', 'sub': '187 posts · Punjab Ring Road Authority',
  'phases': [('2026-12-07', 'Last date to apply: 7 December 2026'), ('2027-06-30', 'Written test: date to be announced')],
  'links': [('exams/ppsc-junior-patrol-officer-2026.html', 'JPO mock test')]},
 {'org': 'PPSC', 'title': 'Junior Computer Operator (BS-12)', 'sub': '17 posts · CTD Punjab Police',
  'phases': [('2026-12-07', 'Last date to apply: 7 December 2026'), ('2027-06-30', 'Written test: date to be announced')],
  'links': [('exams/ppsc-junior-computer-operator-ctd-2026.html', 'JCO mock test')]},
]
# Expired announcements (owner, 24 Dec 2026, item 5): a card whose every stage is over is left out of the build; between builds
# app.js hides it on the day. Each card's own pages (not mocks) get its last date, so they show a closing bar (page()).
_TODAY = _dt.date.today().isoformat()
_gone = [u['title'] for u in UPCOMING if u.get('phases') and u['phases'][-1][0] < _TODAY]
UPCOMING = [u for u in UPCOMING if not (u.get('phases') and u['phases'][-1][0] < _TODAY)]
if _gone: print('expired announcements left out:', '; '.join(_gone))
for _u in UPCOMING + [dict(phases=[('2026-12-17', 'Last date')], links=[('kppsc-jobs-advt-10-2026.html', '')])]:
    if _u.get('phases') and _u['phases'][0][1].startswith('Last date'):
        for _h, _ in _u.get('links', []):
            if _h.endswith('.html') and '/' not in _h and ('-jobs-' in _h or _h in ('supreme-court.html', 'ecp-assistant-election-commissioner-2026.html')): JOB_CLOSE.setdefault(_h, [d for d, m in _u['phases'] if m.startswith('Last date')][-1])
def _cur_phase(u):
    """(index, message) of the stage that is current on the day of the build, or (None, None) once every stage is over."""
    today = _dt.date.today().isoformat()
    for i, (d, m) in enumerate(u['phases']):
        if d >= today: return i, m
    return None, None
def _applying(u):
    i, m = _cur_phase(u)
    return bool(m) and m.startswith('Last date')
def up_card(u):
    ph = '|'.join(f'{d}~{m}' for d, m in u['phases'])
    first = _cur_phase(u)[1] or u['phases'][-1][1]   # the stage on the day of the build; app.js keeps it current
    links = ''.join(f'<a class="btn{" red" if i == 0 else " ghost"}" href="{h}">{e(l)}</a>' for i, (h, l) in enumerate(u['links']))
    return (f'<article class="up{" pin" if u.get("pin") else ""}" data-phases="{e(ph)}"{" data-pin=\"1\"" if u.get("pin") else ""}><div class="up-top"><span class="org">{e(u["org"])}</span><span class="left" hidden></span></div>'
            f'<h3>{"<span class=\"newtag\">New</span> " if u.get("new") else ""}{e(u["title"])}</h3><p class="up-sub">{e(u["sub"])}</p><p class="up-when">{e(first)}</p><div class="btns">{links}</div></article>')
for _u in UPCOMING:
    if _u['org'] == 'PPSC' and _u['title'].startswith('PMS'): _u['pin'] = True   # owner: PMS always first
UPCOMING.sort(key=lambda u: 0 if u.get('pin') else 1)
for _u in UPCOMING:   # the corner each dated card belongs to (owner, 13 Dec 2026)
    _u['cat'] = _u.get('cat') or ('pms' if 'PMS' in _u['title'] else 'css' if _u['title'].startswith('CSS') else 'hec' if _u['org'].startswith('HEC') else 'jobs')
board = f'<div class="board" id="upcoming"><div class="board-head"><h2>Upcoming exams</h2><a href="exams.html">All exams ›</a></div>{"".join(up_card(u) for u in UPCOMING)}<p class="board-note">Dates from official announcements. Always confirm on the commission\'s website.</p></div>'

# Home page: written near the end of this file, with the exam corners (owner, 13 Dec 2026).

# ---------- all MCQs ----------
allb = ''.join(f'''<section class="band{" soft" if i % 2 else ""}"><div class="wrap"><h2><a href="mcqs/{s["slug"]}.html" style="color:inherit;text-decoration:none">{e(s["name"])}</a></h2>
{"".join(f'<div class="topic"><a class="t" href="mcqs/{s["slug"]}/{t["slug"]}.html">{e(t["name"])}</a></div>' for t in s["topics"])}</div></section>''' for i, s in enumerate(data))
write('mcqs.html', page('mcqs.html', 'All MCQs by Subject and Topic | Justujuu',
      'Browse free MCQs with answers, subject by subject and topic by topic, for PPSC, PMS and CSS preparation.',
      f'<section class="band pagehead"><div class="wrap"><h1>All MCQs</h1><p>Free MCQs with answers, subject by subject. Pick a topic to practise or take a test.</p><div class="btns"><a class="btn red" href="skills.html">Practise by skill, across all subjects</a></div></div></section>' + allb, 'mcqs'))

# ---------- subject + topic pages ----------
def notes_btn(t, rel, cls='btn ghost'):
    return f'<a class="{cls}" href="{rel}{t["slug"]}-notes.html">Read study notes</a>' if t['note'] else ''
for s in data:
    def trow(t):
        nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{s["slug"]}/{t["slug"]}-notes.html">Notes</a>' if t['note'] else ''
        label = (f'Chapter {t["chapter"]}: ' if t.get('chapter') else '') + t['name']
        return f'<div class="topic"><a class="t" href="{s["slug"]}/{t["slug"]}.html">{e(label)}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{s["slug"]}/{t["slug"]}.html#testmount">Test</a></div>'
    tl = ''.join(trow(t) for t in s['topics'])
    mixed = len(s['topics']) > 1
    sec = SEC(s, '../')
    body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../index.html">Home</a> › <a href="{sec[0]}">{sec[1]}</a> › {e(s["name"])}</p>
<h1>{e(s["name"])}{": Notes and MCQs" if s.get("gat") or s.get("scp") or s.get("polsci") or s.get("ir") or s.get("usa") or s.get("env") or s.get("gov") or s.get("pad") or s.get("ihc") or s.get("euh") or s.get("psy") or s.get("gnd") or s.get("soc") or s.get("ant") or s.get("phl") or s.get("elt") or s.get("phy") or s.get("chm") or s.get("ecn") or s.get("pj") or s.get("ps") or s.get("islc") or s.get("ia") or s.get("paf") or s.get("pmsu") or s.get("eth") or s.get("ela") or s.get("epc") or s.get("ps2") or s.get("gsa") else "" if s.get("law") or s.get("lat") else " MCQs"}</h1><p>{"Notes and MCQs for the CSS General Science and Ability paper (General Knowledge Paper I, compulsory, 100 marks) on every topic of the FPSC syllabus: physical, biological, environmental and food science, information technology, and quantitative, logical and mental ability, with past questions and an explanation for every answer." if s.get("gsa") else "Notes and MCQs for the CSS Islamic Studies paper (compulsory, 100 marks) and PMS Paper VI on one combined syllabus: the introduction to Islam, the Seerah, the Pious Khilafat, human rights, civilization, Islam and the world, governance, the Islamic code of life and the sources of Islamic law, with past questions and an explanation for every answer." if s.get("islcp") else "Notes and MCQs for PMS Paper VIII, Pakistan Studies-II (society, culture, geography, climate change and disaster management), following the PPSC syllabus; also useful for CSS Pakistan Affairs. Every answer has an explanation." if s.get("ps2") else "Notes and MCQs for the CSS Political Science papers (optional Group I, 200 marks) and the PMS optional paper, following the FPSC syllabus: ten topics of Paper I and six of Paper II, with past CSS questions and an explanation for every answer." if s.get("polsci") else "Notes and MCQs for the CSS International Relations papers (optional Group I, 200 marks), following the FPSC syllabus: theory, power, security, political economy, peace and institutions in Paper I; the world wars, the Cold War and after, organisations, foreign policies, South Asia, weapons of mass destruction and today’s issues in Paper II. Past CSS questions are marked, and every answer has an explanation." if s.get("ir") else "Notes and MCQs for the CSS paper English (Precis and Composition), topic by topic as in the FPSC syllabus: precis, comprehension, synonyms and antonyms, tenses, articles, prepositions, conjunctions, punctuation, idioms, sentence correction, pairs and grouping of words, and translation from Urdu. Every answer has an explanation." if s.get("epc") else "Notes and MCQs for PMS Paper IX, International Affairs, in PPSC’s three parts: the global order, great powers, institutions, energy and technology; Pakistan’s foreign policy and relations; and national security. Every answer has an explanation." if s.get("ia") else "Notes and MCQs for the CSS Pakistan Affairs paper (General Knowledge Paper III, compulsory, 100 marks) on the topics of the FPSC syllabus: ideology and history, land and people, the economy, politics and the Constitution, security, foreign relations, Kashmir, Afghanistan and Palestine. Questions from past CSS papers are marked with their year, and every answer has an explanation." if s.get("paf") else "Notes and MCQs in Urdu for PMS Paper V, Urdu (compulsory): essay, precis and comprehension, tenses and verbs, particles and punctuation, nouns and spelling, sentence correction, antonyms and synonyms, idioms and proverbs, and translation from English. Every answer has an explanation." if s.get("pmsu") else "Notes and MCQs on Pakistan’s Elections Act 2017 for the Election Commission’s Assistant Election Commissioner test, where it carries 20 of the 100 marks: the ECP, delimitation, voter lists, nomination, polling, counting and results, the Senate and reserved seats, political parties, election expenses, disputes, offences, caretakers, local government elections and the amendments up to 2024. Every answer has an explanation." if s.get("ela") else "Notes and MCQs for PMS Paper VI, Ethics for non-Muslim candidates: the meaning and scope of ethics, its relation with religion, law, society and science, moral development, the theories of Mill, Green and Kant, ethics and society, and the moral teachings of Judaism, Christianity, Islam, Zoroastrianism, Hinduism, Buddhism and Sikhism. Every answer has an explanation." if s.get("eth") else (e(s["intro"]) + " " + e(s["tips"]) + " Every answer has an explanation. For PPSC’s PMS Paper II, the Mental Ability and Reasoning Test.") if s.get("mart") else "Practice questions in the formats of the GRE General Test (ETS): word meanings from the vocabulary bank, one-blank text completion, reading and arguments, quantitative comparison and problem solving, each with an explanation. Notes for every topic are on the GRE page." if s.get("gre") else "Practice MCQs in the format of HEC's Higher Education Aptitude Test (HAT), with answers. Practise topic by topic or take a timed test." if s.get("hat") else "Questions recalled from the 2026 HEC Law Admission Test sittings, by part of the test, as MCQs with answers. Not official HEC papers." if s.get("lat") else "Notes and practice MCQs for every post in the Supreme Court of Pakistan's 2026 recruitment through ETC: law for Judicial Assistants, office procedure for Lower Division Clerks, protocol, business communication and security for Protocol Assistants, and duties and safety for Caretakers." if s.get("scp") else "Unit-wise study notes and MCQs for the HEC Law Graduate Assessment Test, following the HEC syllabus, plus past LAW-GAT questions." if s.get("gat") else ("Chapter-wise study notes and MCQs for the CSS and PMS " + e(s["name"]) + " paper. Read a chapter, then test yourself.") if s.get("law") else ("Notes and MCQs on every " + e(s["mdcat"]) + " unit of PMDC’s MDCAT syllabus. Each unit has notes from zero with Urdu word meanings, and every answer has an explanation.") if s.get("mdcat") else ("MCQs with answers, topic by topic, for PPSC, PMS and CSS preparation.")}</p>
{'<div class="btns">' + ('<a class="btn red" href="#testmount">Mixed test from all topics</a>' if mixed else '') + ''.join(f'<a class="btn light" href="../{b["path"]}">{e(b["short"])} notes</a>' for b in BOOKS if b['subject'] == s['name'] and not b.get('jud')) + ('<a class="btn light" href="../judicial.html">Judicial and legal exams: syllabi, notes and past papers</a>' if s.get('jud') else '') + (f'<a class="btn light" href="../pms-mental-ability-guide.html#{s["mkey"]}">Study guide</a><a class="btn light" href="../exams/ppsc-pms-mental-ability.html">Paper II mock test</a>' if s.get('mart') else '') + ('<a class="btn light" href="../political-science.html">Exam guide</a><a class="btn light" href="../exams/css-political-science-paper-1.html">Paper I MCQ practice</a><a class="btn light" href="../exams/css-political-science-paper-2.html">Paper II MCQ practice</a>' if s.get('polsci') else '') + ('<a class="btn light" href="../international-relations.html">Exam guide</a><a class="btn light" href="../exams/css-international-relations-paper-1.html">Paper I MCQ practice</a><a class="btn light" href="../exams/css-international-relations-paper-2.html">Paper II MCQ practice</a>' if s.get('ir') else '') + ('<a class="btn light" href="../history-of-usa.html">Paper guide</a><a class="btn light" href="../exams/css-history-of-usa.html">CSS MCQ practice</a>' if s.get('usa') else '') + ('<a class="btn light" href="../islamic-studies-css.html">Paper guide</a><a class="btn light" href="../exams/css-islamic-studies.html">CSS MCQ practice</a>' if s.get('islc') else '') + ('<a class="btn light" href="../punjabi-css.html">Paper guide</a><a class="btn light" href="../exams/css-punjabi.html">CSS MCQ practice</a>' if s.get('pj') else '') + ('<a class="btn light" href="../pashto-css.html">Paper guide</a><a class="btn light" href="../exams/css-pashto.html">CSS MCQ practice</a>' if s.get('ps') else '') + ('<a class="btn light" href="../environmental-science-css.html">Paper guide</a><a class="btn light" href="../exams/css-environmental-science.html">CSS MCQ practice</a>' if s.get('env') else '') + ('<a class="btn light" href="../physics-css.html">Paper guide</a><a class="btn light" href="../exams/css-physics-paper-1.html">Paper I MCQ practice</a><a class="btn light" href="../exams/css-physics-paper-2.html">Paper II MCQ practice</a>' if s.get('phy') else '') + ('<a class="btn light" href="../chemistry-css.html">Paper guide</a><a class="btn light" href="../exams/css-chemistry-paper-1.html">Paper I MCQ practice</a><a class="btn light" href="../exams/css-chemistry-paper-2.html">Paper II MCQ practice</a>' if s.get('chm') else '') + ('<a class="btn light" href="../economics-css.html">Paper guide</a><a class="btn light" href="../exams/css-economics-paper-1.html">Paper I MCQ practice</a><a class="btn light" href="../exams/css-economics-paper-2.html">Paper II MCQ practice</a>' if s.get('ecn') else '') + ('<a class="btn light" href="../governance-css.html">Paper guide</a><a class="btn light" href="../exams/css-governance-public-policies.html">CSS MCQ practice</a>' if s.get('gov') else '') + ('<a class="btn light" href="../public-administration-css.html">Paper guide</a><a class="btn light" href="../exams/css-public-administration.html">CSS MCQ practice</a>' if s.get('pad') else '') + ('<a class="btn light" href="../islamic-history-css.html">Paper guide</a><a class="btn light" href="../exams/css-islamic-history-culture.html">CSS MCQ practice</a>' if s.get('ihc') else '') + ('<a class="btn light" href="../european-history-css.html">Paper guide</a><a class="btn light" href="../exams/css-european-history.html">CSS MCQ practice</a>' if s.get('euh') else '') + ('<a class="btn light" href="../psychology-css.html">Paper guide</a><a class="btn light" href="../exams/css-psychology.html">CSS MCQ practice</a>' if s.get('psy') else '') + ('<a class="btn light" href="../gender-studies-css.html">Paper guide</a><a class="btn light" href="../exams/css-gender-studies.html">CSS MCQ practice</a>' if s.get('gnd') else '') + ('<a class="btn light" href="../sociology-css.html">Paper guide</a><a class="btn light" href="../exams/css-sociology.html">CSS MCQ practice</a>' if s.get('soc') else '') + ('<a class="btn light" href="../anthropology-css.html">Paper guide</a><a class="btn light" href="../exams/css-anthropology.html">CSS MCQ practice</a>' if s.get('ant') else '') + ('<a class="btn light" href="../philosophy-css.html">Paper guide</a><a class="btn light" href="../exams/css-philosophy.html">CSS MCQ practice</a>' if s.get('phl') else '') + ('<a class="btn light" href="../english-literature-css.html">Paper guide</a><a class="btn light" href="../exams/css-english-literature.html">CSS MCQ practice</a>' if s.get('elt') else '') + (f'<a class="btn light" href="../{s["csl"]["hub"]}">Paper guide</a>' + ''.join(f'<a class="btn light" href="../exams/{x["slug"]}.html">{(x["label"] + " ") if x["label"] else "CSS "}MCQ practice</a>' for x in s["csl"]["xs"]) if s.get('csl') else '') + ('<a class="btn light" href="../english-precis-composition.html">Paper guide</a><a class="btn light" href="../exams/css-english-precis-composition.html">MCQ practice</a><a class="btn light" href="../english.html">CSS English module</a>' if s.get('epc') else '') + ('<a class="btn light" href="../pms-international-affairs.html">Paper guide</a><a class="btn light" href="../exams/ppsc-pms-international-affairs.html">Paper IX MCQ practice</a>' if s.get('ia') else '') + ('<a class="btn light" href="../pakistan-affairs.html">Paper guide</a><a class="btn light" href="../exams/css-pakistan-affairs.html">CSS MCQ practice</a>' if s.get('paf') else '') + ('<a class="btn light" href="../css-current-affairs.html">Paper guide</a><a class="btn light" href="../exams/css-current-affairs.html">CSS MCQ practice</a>' if s.get('csca') else '') + ('<a class="btn light" href="../mdcat.html">MDCAT home</a><a class="btn light" href="../exams/mdcat-mock-test.html">Full mock test</a><a class="btn light" href="../mdcat/past-papers.html">Past papers</a>' if s.get('mdcat') else '') + ('<a class="btn light" href="../gre.html">GRE notes and chapters</a><a class="btn light" href="../gre/simulator.html">GRE practice test</a>' if s.get('gre') else '') + ('<a class="btn light" href="../pms-urdu.html">Paper guide</a><a class="btn light" href="../exams/ppsc-pms-urdu.html">Urdu MCQ practice</a>' if s.get('pmsu') else '') + ('<a class="btn light" href="../elections-act-2017.html">Guide and revision table</a><a class="btn light" href="../exams/ecp-assistant-election-commissioner.html">AEC mock test</a>' if s.get('ela') else '') + ('<a class="btn light" href="../pms-ethics.html">Paper guide</a><a class="btn light" href="../exams/ppsc-pms-ethics.html">Paper VI MCQ practice</a>' if s.get('eth') else '') + ('<a class="btn light" href="../exams/ppsc-pms-pakistan-studies-2.html">Paper VIII MCQ practice</a><a class="btn light" href="../pms-syllabus.html">PMS syllabus</a>' if s.get('ps2') else '') + ('<a class="btn light" href="../islamic-studies-css-pms.html">Guide</a><a class="btn light" href="../exams/css-islamic-studies.html">CSS MCQ practice</a><a class="btn light" href="../exams/ppsc-pms-islamic-studies.html">PMS Paper VI MCQ practice</a>' if s.get('islcp') else '') + ('<a class="btn light" href="../general-science-ability.html">Guide</a><a class="btn light" href="../exams/css-general-science-ability.html">MCQ practice</a>' if s.get('gsa') else '') + '</div>' if mixed or any(b['subject'] == s['name'] for b in BOOKS) else ''}</div></section>
<section class="band"><div class="wrap"><h2>Topics</h2>{tl}</div></section>
{f'<section class="band soft"><div class="wrap"><div id="testmount" data-src="../data/{s["slug"]}.json" data-title="{e(s["name"])}: mixed test" data-subject="{e(s["name"])}" data-path="mcqs/{s["slug"]}.html" data-ur="{1 if s["ur"] else 0}"></div></div></section>' if mixed else ''}
{yt_band()}"""
    if s['name'] in ('Pakistan Economy and Development', ECN_NAME): body = _with_econ(body, '../')
    write(f'mcqs/{s["slug"]}.html', page(f'mcqs/{s["slug"]}.html', f'{s["name"]}: Notes and MCQs on the PMDC Syllabus | Justujuu' if s.get('mdcat') else 'GRE Practice Questions with Explanations: Verbal and Quantitative | Justujuu' if s.get('gre') else 'Supreme Court Jobs 2026: Notes and MCQs for Every Post | Justujuu' if s.get('scp') else 'Political Science for CSS and PMS: Notes and MCQs | Justujuu' if s.get('polsci') else 'International Relations for CSS: Notes and MCQs | Justujuu' if s.get('ir') else 'History of USA for CSS: Notes and MCQs | Justujuu' if s.get('usa') else 'Environmental Science for CSS: Notes and MCQs | Justujuu' if s.get('env') else 'Physics for CSS: Notes and MCQs on the FPSC Syllabus | Justujuu' if s.get('phy') else 'Chemistry for CSS: Notes and MCQs on the FPSC Syllabus | Justujuu' if s.get('chm') else 'Economics for CSS: Notes and MCQs on the FPSC Syllabus | Justujuu' if s.get('ecn') else 'Governance and Public Policies for CSS: Notes and MCQs | Justujuu' if s.get('gov') else 'Public Administration for CSS: Notes and MCQs | Justujuu' if s.get('pad') else 'Islamic History and Culture for CSS: Notes and MCQs | Justujuu' if s.get('ihc') else 'European History for CSS: Notes and MCQs | Justujuu' if s.get('euh') else 'Psychology for CSS: Notes and MCQs | Justujuu' if s.get('psy') else 'Gender Studies for CSS: Notes and MCQs | Justujuu' if s.get('gnd') else 'Sociology for CSS: Notes and MCQs | Justujuu' if s.get('soc') else 'Anthropology for CSS: Notes and MCQs | Justujuu' if s.get('ant') else 'Philosophy for CSS: Notes and MCQs | Justujuu' if s.get('phl') else 'English Literature for CSS: Notes and MCQs | Justujuu' if s.get('elt') else f'{s["name"]}: Notes and MCQs on the FPSC Syllabus | Justujuu' if s.get('csl') else 'Punjabi for CSS: Notes and MCQs in Punjabi | Justujuu' if s.get('pj') else 'Pashto for CSS: Notes and MCQs in Pashto | Justujuu' if s.get('ps') else 'Islamic Studies for CSS: Notes and MCQs on the FPSC Syllabus | Justujuu' if s.get('islc') else 'CSS English Precis and Composition: Notes and MCQs | Justujuu' if s.get('epc') else 'PMS International Affairs (Paper IX): Notes and MCQs | Justujuu' if s.get('ia') else 'CSS Pakistan Affairs: Notes and MCQs on the FPSC Syllabus | Justujuu' if s.get('paf') else 'CSS Current Affairs: Notes and MCQs on the FPSC Syllabus | Justujuu' if s.get('csca') else 'PMS Urdu (Paper V): Notes and MCQs in Urdu | Justujuu' if s.get('pmsu') else 'PMS Ethics for Non-Muslim Candidates (Paper VI): Notes and MCQs | Justujuu' if s.get('eth') else 'Pakistan Studies-II (PMS Paper VIII): Notes and MCQs | Justujuu' if s.get('ps2') else 'Islamic Studies for CSS and PMS: Notes and MCQs | Justujuu' if s.get('islcp') else 'CSS General Science and Ability: Notes and MCQs | Justujuu' if s.get('gsa') else f'{s["name"]} MCQs with Answers for PPSC, PMS, CSS | Justujuu',
          f'Free {s["name"]} MCQs with answers, topic by topic. Practise free or take a timed test for PPSC, PMS and CSS.', body, SEC(s, '')[2], urdu=s['ur']))

    for ti, t in enumerate(s['topics']):
        ur = ' lang="ur" dir="rtl"' if s['ur'] else ''
        items = []
        for qi, q in enumerate(t['qs']):
            opts = ''.join(f'<button type="button" class="opt{" key" if j == q["a"] else ""}" data-i="{j}"><span class="bub">{"ABCDE"[j]}</span><span dir="auto">{e(o)}</span></button>' for j, o in enumerate(q['o']))
            img = f'<img class="qimg" src="../../assets/img/maths/{q["img"]}" alt="Diagram for question {qi+1}" loading="lazy">' if q.get('img') else ''
            exw = f'<span class="exw">Explanation: {e(q["ex"])}</span>' if q.get('ex') else ''
            exa = f' data-ex="{e(q["ex"])}"' if q.get('ex') else ''
            if q.get('ref'): exw += f'<span class="exw">Reference: {e(q["ref"])}</span>'; exa += f' data-ref="{e(q["ref"])}"'
            srcp = f'<p class="src">{e(q["src"])}</p>' if q.get('src') else ''
            items.append(f'<article class="mcq" id="q{qi+1}" data-a="{q["a"]}"{exa}{lvattr(q)}><div class="qn"><span class="no">{qi+1}.</span><span dir="auto">{e(q["q"])}</span>{lvchip(q)}</div>{srcp}{img}<div class="opts">{opts}</div><p class="ans" dir="auto">Answer: {"ABCDE"[q["a"]]}) {e(q["o"][q["a"]])}{exw}</p></article>')
        n = len(t['qs'])
        sets = '' if n <= 50 else '<div class="sets" id="sets" role="group" aria-label="Question sets">' + ''.join(f'<button type="button" data-set="{k+1}" aria-pressed="{str(k==0).lower()}">{k*50+1}–{min(n,(k+1)*50)}</button>' for k in range((n + 49)//50)) + '<button type="button" data-set="all" aria-pressed="false">All</button></div>'
        prev_t = s['topics'][ti-1] if ti > 0 else None
        next_t = s['topics'][ti+1] if ti + 1 < len(s['topics']) else None
        short = lambda x: e(x['name'][:40]) + ('…' if len(x['name']) > 40 else '')
        pn = '<div class="navrow" style="max-width:760px">' + (f'<a class="btn ghost" href="{prev_t["slug"]}.html">‹ {short(prev_t)}</a>' if prev_t else '<span></span>') + (f'<a class="btn" href="{next_t["slug"]}.html">{short(next_t)} ›</a>' if next_t else '<a class="btn" href="../../mcqs.html">All subjects ›</a>') + '</div>'
        title = t['title']
        sec2 = SEC(s, '../../')
        body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../../index.html">Home</a> › <a href="{sec2[0]}">{sec2[1]}</a> › <a href="../{s["slug"]}.html">{e(s["name"])}</a></p>
<h1>{e(title)}</h1><p>{"MDCAT practice MCQs on the PMDC syllabus, each with an explanation. Tap an option" if s.get("mdcat") else "HAT-style practice MCQs with answers. Tap an option" if s.get("hat") else "GRE-style practice questions with explanations (ETS’s formats, our questions). Tap an option" if s.get("gre") else "Questions recalled from the 2026 HEC LAT sittings, as MCQs with answers. Tap an option" if s.get("lat") else "Practice MCQs with answers for the Supreme Court of Pakistan jobs 2026 test. Tap an option" if s.get("scp") else "LAW-GAT MCQs with answers and legal references, following the HEC syllabus. Tap an option" if s.get("gat") else "MCQs with answers for PPSC, PMS, CSS and FPSC. Tap an option"} to check your answer, or take a timed test and get a topic-wise analysis.</p>
<div class="btns"><a class="btn red" href="#testmount">Take a test</a><a class="btn ghost" href="#practice">Practise MCQs</a>{notes_btn(t, '', 'btn light')}</div></div></section>
{lecture_band(s, t)}<section class="band soft"><div class="wrap"><div id="testmount" data-title="{e(title)}" data-subject="{e(s["name"])}" data-topic="{e(t["name"])}" data-path="{t["path"]}" data-notes="{t["npath"]}" data-ur="{1 if s["ur"] else 0}"></div></div></section>
<section class="band" id="practice"><div class="wrap">{f'<p class="notice">{e(t["notice"])}</p>' if t.get("notice") else ""}
<h2>Practice</h2>
{review_line(s, t, '../../')}
<div class="tools"><span class="score" id="pscore" aria-live="polite"></span><span class="btns"><button type="button" class="btn ghost" id="revealAll" aria-pressed="false" style="min-height:40px;padding:6px 14px">Show all answers</button><button type="button" class="btn ghost" id="resetPractice" style="min-height:40px;padding:6px 14px">Reset</button></span></div>
<div id="qlist"{ur}>{"".join(items)}</div>
<div style="margin-top:26px">{pn}</div></div></section>
{yt_band()}"""
        write(t['path'], page(t['path'], f'{title}{" (" + s["name"].replace(" for CSS and PMS", "").replace(" for CSS", " CSS") + ")" if _TTL_DUP[title] > 1 else ""} with Answers | Justujuu', f'Free {title} with explanations, on the PMDC syllabus. Practise online or take a timed test.' if s.get('mdcat') else f'Free GRE practice: {t["name"]}, in the GRE General Test format, with an explanation for every answer.' if s.get('gre') else f'Free {title} with answers for the Supreme Court of Pakistan jobs 2026 test. Practise free online or take a timed test on Justujuu.' if s.get('scp') else f'Free {title} with answers for PPSC, PMS and CSS. Practise free online or take a timed test on Justujuu.', body, SEC(s, '')[2], urdu=s['ur']))

        if t['note']:
            nh = re.sub(r'(<table>.*?</table>)', r'<div class="scroll">\1</div>', t['note']['html'], flags=re.S)
            # "4. <strong>Lead-in.</strong> text": the bold is the paragraph's only element, but text comes before it, so keep it inline
            nh = re.sub(r'<p>(?=[^<]*\S[^<]*<strong>[^<]*</strong>[^<]*</p>)', '<p class="inl">', nh)
            npn = []
            prevn = next((x for x in reversed(s['topics'][:ti]) if x['note']), None)
            nextn = next((x for x in s['topics'][ti+1:] if x['note']), None)
            nav = '<div class="navrow" style="max-width:780px">' + (f'<a class="btn ghost" href="{prevn["slug"]}-notes.html">‹ {short(prevn)}</a>' if prevn else '<span></span>') + (f'<a class="btn" href="{nextn["slug"]}-notes.html">{short(nextn)} ›</a>' if nextn else f'<a class="btn" href="../{s["slug"]}.html">All {e(s["name"])} topics ›</a>') + '</div>'
            heading = t['note']['title'] if t['note']['title'] != t['name'] else t['name']
            nbody = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../../index.html">Home</a> › {'<a href="../../mdcat.html">MDCAT</a>' if s.get('mdcat') else '<a href="../../notes.html">Study notes</a>'} › <a href="../{s["slug"]}.html">{e(s["name"])}</a></p>
<h1>{e(heading)}: Study Notes</h1><p>{e(s["notes_intro"]) if s.get("notes_intro") else ("Chapter " + t["chapter"] + " of the CSS and PMS " + e(s["name"]) + " notes: the main principles, each explained with a simple example. Read them, then test yourself.") if t.get("chapter") else ("Key facts, dates and names for the " + e(s["name"]) + " part of the PMS General Knowledge syllabus. Read them, then test yourself.")}</p>
<div class="btns"><a class="btn red" href="{t["slug"]}.html#testmount">Test yourself</a><a class="btn ghost" href="{t["slug"]}.html#practice">Practise MCQs</a></div></div></section>
<section class="band"><div class="wrap">{review_line(s, t, '../../')}<article class="notes prose"{ur}>{nh}</article>
<div class="btns" style="margin:28px 0"><a class="btn red" href="{t["slug"]}.html#testmount">Test yourself on this topic</a></div>{nav}</div></section>
{lecture_band(s, t)}
{yt_band()}"""
            if _econ_topic(s['name'], t['name']): nbody = _with_econ(nbody, '../../')
            if s.get('mdcat'):
                write(t['npath'], page(t['npath'], f'{heading}: MDCAT {s["mdcat"]} Notes | Justujuu', f'MDCAT {s["mdcat"]} notes on {t["name"]}: explained from zero, difficult words with Urdu meanings, detailed notes and MCQs with explanations.', nbody, 'mdcat', urdu=True))
            elif s.get('gat'):
                write(t['npath'], page(t['npath'], f'{heading}: LAW-GAT Study Notes | Justujuu', f'LAW-GAT study notes on {t["name"]}, following the HEC syllabus, with MCQs and legal references.', nbody, 'gat'))
            elif s.get('scp'):
                write(t['npath'], page(t['npath'], f'{heading}: Study Notes for Supreme Court Jobs 2026 | Justujuu', f'Study notes on {t["name"]} for the Supreme Court of Pakistan jobs 2026 test (ETC-HEC), with practice MCQs.', nbody, 'exams'))
            elif s.get('islc'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS Islamic Studies Notes | Justujuu', f'CSS Islamic Studies notes on {t["name"]}: Quran extracts, tables, past CSS questions, model outlines and practice MCQs with explanations.', nbody, 'css'))
            elif s.get('islcp'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS and PMS Islamic Studies Notes | Justujuu', f'Islamic Studies notes on {t["name"]} for CSS (compulsory paper) and PMS Paper VI: verses with references, extracts, summary boxes, past questions, answer outlines and practice MCQs.', nbody, 'css'))
            elif s.get('gsa'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS General Science and Ability Notes | Justujuu', f'CSS General Science and Ability notes on {t["name"]}: key concepts, recent figures, past CSS questions, answer outlines and practice MCQs with explanations.', nbody, 'css'))
            elif s.get('ps2'):
                write(t['npath'], page(t['npath'], f'{heading}: PMS Pakistan Studies-II Notes | Justujuu', f'Notes on {t["name"]} for PMS Paper VIII (Pakistan Studies-II) and CSS Pakistan Affairs: concepts, thinkers, Census 2023 figures, constitutional articles, likely questions and practice MCQs.', nbody, 'mcqs'))
            elif s.get('polsci'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS and PMS Political Science Notes | Justujuu', f'Political Science notes on {t["name"]} for CSS (Group I optional) and PMS: thinkers, concepts and systems, with extracts, past CSS questions, answer outlines and practice MCQs.', nbody, 'css'))
            elif s.get('eth'):
                write(t['npath'], page(t['npath'], f'{heading}: PMS Ethics Notes | Justujuu', f'PMS Paper VI (Ethics for non-Muslim candidates) notes on {t["name"]}: thinkers, theories, books, dates and summaries, with MCQs and explanations.', nbody, 'exams'))
            elif s.get('ps'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS Pashto Notes | Justujuu', f'CSS Pashto notes in Pashto on {t["name"]}: writers, books, genres, past CSS questions and model outlines, with MCQs and explanations.', nbody, 'css', urdu=True))
            elif s.get('pj'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS Punjabi Notes | Justujuu', f'CSS Punjabi notes in Punjabi (Shahmukhi) on {t["name"]}: writers, books, genres, past CSS questions and model outlines, with MCQs and explanations.', nbody, 'css', urdu=True))
            elif s.get('pmsu'):
                write(t['npath'], page(t['npath'], f'{heading}: PMS Urdu Notes | Justujuu', f'PMS Paper V (Urdu compulsory) notes in Urdu on {t["name"]}: rules, examples and a summary, with MCQs and explanations.', nbody, 'exams', urdu=True))
            elif s.get('paf'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS Pakistan Affairs Notes | Justujuu', f'CSS Pakistan Affairs notes on {t["name"]}: key facts, dates, figures, model outlines and past-paper themes, with MCQs and explanations.', nbody, 'css'))
            elif s.get('csca'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS Current Affairs Notes | Justujuu', f'CSS Current Affairs notes on {t["name"]}: background, the latest facts and figures, Pakistan’s position and model outlines, with MCQs and explanations.', nbody, 'css'))
            elif s.get('ia'):
                write(t['npath'], page(t['npath'], f'{heading}: PMS International Affairs Notes | Justujuu', f'PMS Paper IX (International Affairs) notes on {t["name"]}: key facts, dates, treaties and Pakistan’s position, with MCQs and explanations.', nbody, 'exams'))
            elif s.get('epc'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS English Precis and Composition Notes | Justujuu', f'CSS English (Precis and Composition) notes on {t["name"]}: rules, examples, common mistakes and a practice plan, with MCQs and explanations.', nbody, 'english'))
            elif s.get('env'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS Environmental Science Notes | Justujuu', f'CSS Environmental Science notes on {t["name"]}: concepts, laws, treaties and Pakistan examples, with past CSS questions, model outlines and practice MCQs.', nbody, 'css'))
            elif s.get('elt'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS English Literature Notes | Justujuu', f'CSS English Literature notes on {t["name"]}: authors, summaries, themes, characters, critical views, public-domain extracts, past CSS questions, model outlines and practice MCQs.', nbody, 'css'))
            elif s.get('csl'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS {s["csl"]["short"]} Notes | Justujuu', f'CSS {s["csl"]["short"]} notes on {t["name"]}: {s["csl"].get("what", "the text of the main provisions, explanation, leading cases, past CSS questions, model outlines")} and practice MCQs.', nbody, 'css'))
            elif s.get('phl'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS Philosophy Notes | Justujuu', f'CSS Philosophy notes on {t["name"]}: thinkers, arguments, key terms and criticisms, public-domain extracts, past CSS questions, model outlines and practice MCQs.', nbody, 'css'))
            elif s.get('ant'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS Anthropology Notes | Justujuu', f'CSS Anthropology notes on {t["name"]}: concepts, thinkers and ethnographies, Pakistani examples, past CSS questions, model outlines and practice MCQs.', nbody, 'css'))
            elif s.get('soc'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS Sociology Notes | Justujuu', f'CSS Sociology notes on {t["name"]}: concepts, thinkers and books, Pakistani examples and figures, past CSS questions, model outlines and practice MCQs.', nbody, 'css'))
            elif s.get('gnd'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS Gender Studies Notes | Justujuu', f'CSS Gender Studies notes on {t["name"]}: concepts, thinkers and books, Pakistan’s laws and figures, past CSS questions, model outlines and practice MCQs.', nbody, 'css'))
            elif s.get('psy'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS Psychology Notes | Justujuu', f'CSS Psychology notes on {t["name"]}: theories, studies, key terms and thinkers, past CSS questions, model outlines and practice MCQs.', nbody, 'css'))
            elif s.get('euh'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS European History Notes | Justujuu', f'CSS European History notes on {t["name"]}: events, dates, people and treaties, past CSS questions, model outlines and practice MCQs.', nbody, 'css'))
            elif s.get('ihc'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS Islamic History and Culture Notes | Justujuu', f'CSS Islamic History and Culture notes on {t["name"]}: events, dates, people and institutions, past CSS questions, model outlines and practice MCQs.', nbody, 'css'))
            elif s.get('pad'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS Public Administration Notes | Justujuu', f'CSS Public Administration notes on {t["name"]}: concepts, theories, Pakistan’s institutions and latest facts, past CSS questions, model outlines and practice MCQs.', nbody, 'css'))
            elif s.get('gov'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS Governance and Public Policies Notes | Justujuu', f'CSS Governance and Public Policies notes on {t["name"]}: concepts, theories, Pakistan’s institutions and latest facts, past CSS questions, model outlines and practice MCQs.', nbody, 'css'))
            elif s.get('ecn'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS Economics Notes | Justujuu', f'CSS Economics notes on {t["name"]}: concepts, diagrams explained in words, Pakistan’s figures, past CSS questions, model outlines and practice MCQs.', nbody, 'css'))
            elif s.get('chm'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS Chemistry Notes | Justujuu', f'CSS Chemistry notes on {t["name"]}: concepts, equations, mechanisms and worked problems, with past CSS questions, model outlines and practice MCQs.', nbody, 'css'))
            elif s.get('phy'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS Physics Notes | Justujuu', f'CSS Physics notes on {t["name"]}: laws, derivations, worked problems and summary boxes, with past CSS questions, model outlines and practice MCQs.', nbody, 'css'))
            elif s.get('usa'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS History of USA Notes | Justujuu', f'CSS History of USA notes on {t["name"]}: events, dates, laws and leaders, with past CSS questions, model outlines and practice MCQs.', nbody, 'css'))
            elif s.get('ir'):
                write(t['npath'], page(t['npath'], f'{heading}: CSS International Relations Notes | Justujuu', f'CSS International Relations notes on {t["name"]}: theories, events, treaties and policies, with past CSS questions, answer outlines and practice MCQs.', nbody, 'css'))
            elif s.get('professional'):
                write(t['npath'], page(t['npath'], f'{heading}: Study Notes for FPSC Senior Auditor and Professional Tests | Justujuu', f'Study notes on {t["name"]} for FPSC Senior Auditor and other accounting and auditing tests, with practice MCQs.', nbody, 'notes'))
            else:
                write(t['npath'], page(t['npath'], f'{heading}: Study Notes for PMS and PPSC | Justujuu', f'Study notes on {t["name"]} for the PMS General Knowledge paper and PPSC tests: key facts, dates and names, with practice MCQs.', nbody, 'notes', urdu=s['ur']))

# ---------- exam tabs ----------
for ex in EXAMS:
    MW = 'MCQ practice' if ex.get('practice') else 'mock test'   # mostly-written papers are not simulated
    facts = ''.join(f'<div class="fact"><span>{e(k)}</span><b>{e(v)}</b></div>' for k, v in ex['facts'])
    areas = ''
    for ai, area in enumerate(ex['areas']):
        aname, n, keys = area[:3]
        chips = ''
        for k in keys:
            sj, t = TOPIC[k]
            nm = t['name']
            chips += f'<a href="../{t["path"]}">{e(nm)}</a>' + (f'<a class="n" href="../{t["npath"]}">Notes</a>' if t['npath'] else '')
        labs, extra = ex['xareas'][ai]
        rel = (f'<p class="note rel">Also from the central question bank: ' + ', '.join(f'<a href="../skills/{l}.html">{e(BL.LABELS[l][0])}</a>' for l in labs) + '</p>') if extra else ''
        areas += f'<div class="area" id="area-{slugify(aname)}"><h3>{e(aname)} <span class="note" style="font-weight:400">· about {n} questions in the {"practice test" if ex.get("practice") else "mock"}</span></h3><div class="chips">{chips}</div>{rel}</div>'
    when = f' Last date to apply: <b>{e(ex["closing"])}</b>.' if ex['closing'] else ''
    body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../index.html">Home</a> › <a href="../{exam_cat(ex["slug"])[0]}">{exam_cat(ex["slug"])[1]}</a> › {e(ex["short"])}</p>
<span class="badge{"" if ex["closing"] else " ok"}"{close_attr(ex)}>{e(badge_text(ex))}</span><h1>{e(ex["title"])}</h1><p>{e(ex["intro"])}{when}</p>
<div class="btns"><a class="btn red" href="#testmount">Start the {MW}</a><a class="btn ghost" href="#syllabus">Syllabus and topics</a></div></div></section>
<section class="band"><div class="wrap prose" style="max-width:1000px"><h2>Key facts</h2><div class="facts">{facts}</div>{ex["extra"]}
<p class="note">Source: {e(ex.get("source", "PPSC Advertisement No. 13/2026, published 22 November 2026."))} Always confirm details and apply on the official website, {e(ex.get("site", "ppsc.gop.pk"))}.</p></div></section>""" if ex['closing'] else f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../index.html">Home</a> › <a href="../{exam_cat(ex["slug"])[0]}">{exam_cat(ex["slug"])[1]}</a> › {e(ex["short"])}</p>
<span class="badge ok"{close_attr(ex)}>{e(badge_text(ex))}</span><h1>{e(ex["title"])}</h1><p>{e(ex["intro"])}</p>
<div class="btns"><a class="btn red" href="#testmount">Start the {MW}</a><a class="btn ghost" href="#syllabus">Syllabus and topics</a></div></div></section>
<section class="band"><div class="wrap"><div class="facts">{facts}</div></div></section>"""
    body += f"""<section class="band soft"><div class="wrap"><div id="testmount" data-src="../data/exam-{ex["slug"]}.json" data-title="{e(ex["short"])}: {MW}" data-subject="{e(ex["short"])} {"MCQ practice" if ex.get("practice") else "mock"}" data-path="exams/{ex["slug"]}.html" data-ur="{1 if ex.get("ur") else 0}" data-practice="{1 if ex.get("practice") else 0}"{(" data-pnote=\"" + e(ex["pnote"]) + "\"") if ex.get("pnote") else ""}></div></div></section>
<section class="band" id="syllabus"><div class="wrap"><h2>Syllabus and where to practise</h2><p class="note">{e(ex["note"])} Tap a topic to practise its MCQs or read its notes.</p>{areas}</div></section>
{wa_band("New jobs and tests like this one are announced every week. Follow the Justujuu WhatsApp channel to hear about them first, with links to free practice here.")}
{yt_band()}"""
    write(f'exams/{ex["slug"]}.html', page(f'exams/{ex["slug"]}.html', f'{ex["title"]}: Syllabus, MCQs and {"MCQ Practice" if ex.get("practice") else "Mock Test"} | Justujuu',
          f'{ex["title"]}: syllabus, key facts and a free {ex["full"]}-question {MW} with topic-wise analysis, plus MCQs and study notes for every part of the syllabus.', body, 'exams', urdu=bool(ex.get('ur'))))

# ---------- Practise by skill: one page per label of the central question bank ----------
assert sorted(l for _, ls in BL.GROUPS for l in ls) == sorted(BL.LABELS), set(BL.LABELS) ^ {l for _, ls in BL.GROUPS for l in ls}
SKILL_EX = {l: [] for l in BL.LABELS}      # label -> exams that use it
for ex in EXAMS:
    for ai, area in enumerate(ex['areas']):
        own_l = {l for k in area[2] for l in TOPIC[k][1]['labels']}
        for l in set(ex['xareas'][ai][0]) | own_l:
            if ex not in SKILL_EX[l]: SKILL_EX[l].append(ex)
srnd = random.Random(23)
for l, (lname, ldesc) in BL.LABELS.items():
    keys = LBL[l]; bysub = {}
    for sn, tn in keys: bysub.setdefault(sn, []).append(TOPIC[(sn, tn)][1])
    groups = ''.join(f'<div class="area"><h3>{e(sn)}</h3><div class="chips">' + ''.join(f'<a href="../{t["path"]}">{e(t["name"])}</a>' + (f'<a class="n" href="../{t["npath"]}">Notes</a>' if t['npath'] else '') for t in ts) + '</div></div>' for sn, ts in bysub.items())
    tps = []
    _sk_seen = set()   # audit J29: the same question and answer from two subjects appears once in a skill test
    for sn, tn in keys:
        sj, t = TOPIC[(sn, tn)]
        qs = [q for q in t['qs'] if not q.get('img') and not q.get('local')]; srnd.shuffle(qs)
        _qq = []
        for q in qs:
            _k = (re.sub(r'\s+', ' ', re.sub(r' \[[^\]]*\]$', '', q['q'])).strip().lower(), str(q['o'][q['a']]).strip().lower())
            if _k in _sk_seen: continue
            _sk_seen.add(_k); _qq.append(q)
        qs = _qq
        if not qs: continue
        tps.append({'name': t['name'], 'slug': t['slug'], 'url': t['path'], 'notes': bool(t['note']),
                    'qs': [_qrow(q) for q in qs[:80]]})
    open(os.path.join(PUB, 'data', f'skill-{l}.json'), 'w', encoding='utf-8').write(json.dumps({'name': lname, 'slug': 'skill-' + l, 'topics': tps}, ensure_ascii=False, separators=(',', ':')))
    used = ''.join(f'<a href="../exams/{x["slug"]}.html">{e(x["short"])}</a>' for x in SKILL_EX[l])
    ur = l == 'urdu'
    body = f'''<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../index.html">Home</a> › <a href="../skills.html">Practise by skill</a> › {e(lname)}</p>
<h1>{e(lname)}: practise from the whole question bank</h1><p>{e(ldesc)}. Every topic on Justujuu that tests this skill, from every subject and exam section, in one place, with a mixed test.</p>
<div class="btns"><a class="btn red" href="#testmount">Mixed test</a><a class="btn ghost" href="#topics">Topics</a></div></div></section>
<section class="band" id="topics"><div class="wrap"><h2>Topics with this skill</h2>{groups}</div></section>
<section class="band soft"><div class="wrap"><div id="testmount" data-src="../data/skill-{l}.json" data-title="{e(lname)}: mixed test" data-subject="{e(lname)}" data-path="skills/{l}.html" data-ur="{1 if ur else 0}"></div></div></section>
{f'<section class="band"><div class="wrap"><h2>Exam tests that use this skill</h2><p class="note">These mock tests and MCQ practice tests draw questions for this skill from the topics above.</p><div class="chips">{used}</div></div></section>' if used else ''}
{yt_band()}'''
    write(f'skills/{l}.html', page(f'skills/{l}.html', f'{lname} MCQs from All Subjects: Practise and Mixed Test | Justujuu',
          f'{lname}: {ldesc}. Practise every related topic on Justujuu in one place and take a mixed test with topic-wise analysis.', body, 'mcqs', urdu=ur))
sk_cards = ''.join(f'<section class="band{" soft" if i % 2 else ""}"><div class="wrap"><h2>{e(g)}</h2><div class="grid">' + ''.join(
    f'<a class="card" href="skills/{l}.html"><h3>{e(BL.LABELS[l][0])}</h3><p>{e(BL.LABELS[l][1])}.</p><p class="note">From: {e(", ".join(dict.fromkeys(sn for sn, _ in LBL[l])))}</p></a>' for l in ls) + '</div></div></section>'
    for i, (g, ls) in enumerate(BL.GROUPS))
write('skills.html', page('skills.html', 'Practise by Skill: MCQs from the Whole Question Bank | Justujuu',
      'Practise MCQs by skill across every subject on Justujuu: current affairs, synonyms, reasoning, arithmetic, law and more, each with a mixed test.',
      '<section class="band pagehead"><div class="wrap"><h1>Practise by skill</h1><p>Justujuu keeps one central question bank. Every topic, in whatever subject or exam it was added, is labelled with the skills it tests. Pick a skill to practise everything on it in one place. The same labels feed every mock test, so new material reaches each exam that needs it.</p></div></section>' + sk_cards + yt_band(), 'mcqs'))

# ---------- search ----------
write('search.html', page('search.html', 'Search MCQs | Justujuu', 'Search all MCQs with answers by keyword.',
  f'''<section class="band pagehead"><div class="wrap"><h1>Search MCQs</h1><p>Find any question on the site by a word or name.</p>
<form id="sform" role="search" style="display:flex;gap:10px;flex-wrap:wrap;max-width:620px"><input id="sq" type="search" placeholder="e.g. Indus Waters Treaty" aria-label="Search MCQs" style="flex:1 1 260px"><button class="btn red" type="submit">Search</button></form></div></section>
<section class="band"><div class="wrap" id="searchmount" data-subjects='{e(json.dumps([s["slug"] for s in data] + (["past-papers"] if PAST else [])))}'><div id="sres" class="prose"></div></div></section>''', 'search', urdu=True))

# ---------- login, account ----------
write('login.html', page('login.html', 'Log in or Sign up | Justujuu', 'Create a free Justujuu account to save your test results.',
  '<section class="band pagehead"><div class="wrap"><h1>Your free account</h1><p>Save every test result and see your progress by subject.</p></div></section><section class="band"><div class="wrap" id="loginmount" style="max-width:460px;margin:0"></div></section>', 'login'))
write('account.html', page('account.html', 'My Results | Justujuu', 'Your saved Justujuu test results.',
  '<section class="band pagehead"><div class="wrap"><h1>My results</h1><p>Your saved tests, accuracy by subject and best scores.</p></div></section><section class="band"><div class="wrap" id="accountmount"></div></section>', 'login'))

# ---------- exams ----------
ex = [
 ('css', 'CSS: Central Superior Services', 'CSS is the competitive exam for the federal civil service in Pakistan, held by the Federal Public Service Commission (FPSC). Successful candidates join groups such as the Pakistan Administrative Service, Police Service, Foreign Service and Inland Revenue Service at BS-17.',
  ['A written exam of compulsory papers (including Essay, English, General Science and Ability, Current Affairs, Pakistan Affairs and Islamic Studies) and optional subjects', 'Medical, psychological assessment and interview after the written exam', 'Practise here: Current Affairs, Physical and Biological Sciences, Basic Mathematics, English, Islamic Studies']),
 ('pms', 'PMS: Provincial Management Service', 'PMS is the provincial counterpart of CSS. Each province holds its own exam through its public service commission: PPSC in Punjab, SPSC in Sindh, KPPSC in Khyber Pakhtunkhwa and BPSC in Balochistan. Officers serve in provincial administration.',
  ['Punjab (PPSC, CCE 2026): eleven papers of 100 marks, from General Knowledge and a reasoning test to Pakistan Studies, International Affairs and Economy. <a href="pms-syllabus.html">See the full PMS syllabus</a>', 'This MCQ bank was written for the PMS General Knowledge paper', 'Practise here: every subject on this site']),
 ('ppsc', 'PPSC: Punjab Public Service Commission', 'PPSC recruits for Punjab government posts such as lecturers, tehsildars, inspectors and many officer-level jobs. Most posts have a written MCQ test followed by an interview.',
  ['Tests usually mix general knowledge, Pakistan affairs, current affairs, Islamic studies, English, Urdu, maths and computer basics with subject questions for the post', 'Official website: ppsc.gop.pk']),
 ('fpsc', 'FPSC: Federal Public Service Commission', 'Besides CSS, FPSC recruits for federal government posts through general recruitment. Many posts have an MCQ-based screening test followed by an interview.',
  ['Screening tests often include English, general knowledge, current affairs, Pakistan affairs, Islamic studies and basic maths', 'Official website: fpsc.gov.pk']),
]
exb = ''.join(f'''<section class="band{"" if i % 2 else " soft"}" id="{k}"><div class="wrap prose"><h2>{n}</h2><p>{d}</p><ul>{"".join(f"<li>{x}</li>" for x in li)}</ul><a class="btn" href="mcqs.html">Practise MCQs</a></div></section>''' if k != 'css' else
    f'''<section class="band soft" id="css"><div class="wrap prose"><h2>CSS: Central Superior Services</h2><p>Conducted by FPSC for BS-17 posts in 12 occupational groups: MPT screening test, a 1,200-mark written exam, medical and psychological assessment, and a 300-mark interview.</p><div class="btns"><a class="btn red" href="css-corner.html">CSS corner</a><a class="btn" href="css-written.html">CSS 2027 written exam: date sheet and plan</a><a class="btn" href="css.html">CSS examination at a glance</a><a class="btn" href="css-syllabus.html">CSS syllabus</a><a class="btn" href="css-past-papers.html">CSS past papers</a><a class="btn" href="english.html">CSS English module</a><a class="btn ghost" href="law.html">Law papers</a></div></div></section>''' for i, (k, n, d, li) in enumerate(ex))
# exams.html is written near the end of this file, sorted into the exam corners (owner, 13 Dec 2026).

# ---------- past papers ----------
if PAST:
    PP_NOTE = '<p class="notice">These questions were collected from past-paper archives, copies of papers and candidates\' recollections, and typed again in our words. We have checked the answers, but they are not official papers or answer keys of PPSC or any other commission, and some papers are incomplete.</p>'
    for sj in PAST:
        sj['slug'] = slugify(sj['name'])
        sj['path'] = f'past-papers/{sj["slug"]}.html'
        sj['ur'] = sj['name'] == 'Urdu' or bool(sj.get('pmsu'))
        for q in sj['qs']: q['subj'] = sj
    allp = [q for sj in PAST for q in sj['qs']]
    def pkey(src):
        m = re.match(r'^PMS (GK|Ministerial Quota) (\d{4})(.*)$', src)
        return ('pms', int(m.group(2)), src) if m else ('ppsc', 0, src)
    papers = {}
    for q in allp: papers.setdefault(q['src'], []).append(q)
    pms_papers = sorted([k for k in papers if pkey(k)[0] == 'pms'], key=lambda k: (-pkey(k)[1], k))
    ecp_papers = sorted([k for k in papers if k.startswith('ECP ')], reverse=True)
    other_papers = sorted([k for k in papers if pkey(k)[0] != 'pms' and k not in ecp_papers], key=lambda k: (-int((re.findall(r'(20\d\d)', k) or ['0'])[0]), k))
    paper_slug = lambda k: slugify(k.replace('PMS GK', 'pms-gk'))

    def pp_article(i, q, show_subject=False):
        opts = ''.join(f'<button type="button" class="opt{" key" if j == q["a"] else ""}" data-i="{j}"><span class="bub">{"ABCDE"[j]}</span><span dir="auto">{e(o)}</span></button>' for j, o in enumerate(q['o']))
        sj = q['subj']; tag = e(q['src']) + (f' · {e(sj["name"])}' if show_subject else '')
        lang = ' lang="ur"' if re.search('[\u0600-\u06FF]', q['q'] + ''.join(q['o'])) else ''
        exw = f'<span class="exw">Explanation: {e(q["ex"])}</span>' if q.get('ex') else ''
        exa = f' data-ex="{e(q["ex"])}"' if q.get('ex') else ''
        if q.get('ref'): exw += f'<span class="exw">Reference: {e(q["ref"])}</span>'; exa += f' data-ref="{e(q["ref"])}"'
        return (f'<article class="mcq" id="q{i}" data-a="{q["a"]}" data-t="Past papers: {e(sj["name"])}" data-tu="{sj["path"]}"{lang}{exa}{lvattr(q)}>'
                f'<div class="qn"><span class="no">{i}.</span><span dir="auto">{e(q["q"])}</span>{lvchip(q)}</div><p class="src">{tag}</p><div class="opts">{opts}</div>'
                f'<p class="ans" dir="auto">Answer: {"ABCDE"[q["a"]]}) {e(q["o"][q["a"]])}{exw}</p></article>')

    def pp_page(path, title, h1, intro, qs_html, crumb, test_title, subject, desc, urdu=False, single_topic=None):
        tattr = f' data-topic="{e(single_topic)}"' if single_topic else ''
        body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb">{crumb}</p>
<h1>{e(h1)}</h1><p>{intro}</p>
<div class="btns"><a class="btn red" href="#testmount">Attempt as a test</a><a class="btn ghost" href="#practice">Practise</a></div></div></section>
<section class="band soft"><div class="wrap"><div id="testmount" data-title="{e(test_title)}" data-subject="{e(subject)}" data-path="{path}"{tattr}></div></div></section>
<section class="band" id="practice"><div class="wrap">{PP_NOTE}
<h2>Practice</h2>
<div class="tools"><span class="score" id="pscore" aria-live="polite"></span><span class="btns"><button type="button" class="btn ghost" id="revealAll" aria-pressed="false" style="min-height:40px;padding:6px 14px">Show all answers</button><button type="button" class="btn ghost" id="resetPractice" style="min-height:40px;padding:6px 14px">Reset</button></span></div>
<div id="qlist">{qs_html}</div>
<div class="btns" style="margin-top:26px"><a class="btn" href="../past-papers.html">All past papers ›</a></div></div></section>
{yt_band()}"""
        write(path, page(path, title, desc, body, 'past', urdu=urdu))

    crumb = '<a href="../index.html">Home</a> › <a href="../past-papers.html">Past papers</a>'
    # subject pages
    for sj in PAST:
        html_q = ''.join(pp_article(i + 1, q) for i, q in enumerate(sj['qs']))
        _ecp_only = all(q['src'].startswith('ECP ') for q in sj['qs'])
        pp_page(sj['path'], f'{sj["name"]} Past Paper MCQs: ' + ('ECP Assistant Election Commissioner' if _ecp_only else 'PMS and PPSC') + ' | Justujuu', f'{sj["name"]}: Past Paper MCQs',
                (f'{e(sj["name"])} questions from the Election Commission’s paper for Assistant Election Commissioners, with answers and explanations.' if _ecp_only else
                 f'{e(sj["name"])} questions that appeared in PMS General Knowledge, other PPSC papers and the ECP’s Assistant Election Commissioner paper, with answers. Each question shows the paper it came from.'),
                html_q, crumb + f' › {e(sj["name"])}', f'Past papers: {sj["name"]}', 'Past papers', f'{sj["name"]} MCQs from real PMS and PPSC past papers, with answers and the paper each question came from. Practise free or attempt them as a test.', urdu=sj['ur'], single_topic=f'Past papers: {sj["name"]}')
    # PMS paper pages
    def pp_status(k):
        """Review, 8 Dec 2026: say beside each paper that it is recalled and how complete it is (in words; the owner wants no counts)."""
        n = len(papers[k])
        return 'Recalled paper · ' + ('complete or nearly complete' if n >= 95 else 'more than half of the paper' if n >= 50 else 'partial: a selection of the questions')
    for k in pms_papers:
        qs = sorted(papers[k], key=lambda q: q['n'])
        html_q = ''.join(pp_article(i + 1, q, True) for i, q in enumerate(qs))
        urdu = any(q['subj']['ur'] for q in qs)
        pp_page(f'past-papers/{paper_slug(k)}.html', f'{k} Past Paper MCQs with Answers | Justujuu', f'{k} Past Paper',
                f'Questions from the {e(k)} paper, with answers. <b>{pp_status(k)}.</b> The questions were rebuilt from archives and candidates\' recollections, in our wording; this is not an official PPSC paper or key. Attempt them as a test, with a subject-wise analysis.',
                html_q, crumb + f' › {e(k)}', f'{k} past paper', 'Past papers', f'{k} past paper MCQs with answers. Attempt the real PMS General Knowledge questions free on Justujuu.', urdu=urdu)
    # ECP papers (Assistant Election Commissioner): one page each, in the order of the paper, with a subject-wise analysis
    import past_ecp
    for k in ecp_papers:
        qs = sorted(papers[k], key=lambda q: q['n'])
        html_q = ''.join(pp_article(i + 1, q, True) for i, q in enumerate(qs))
        pp_page(f'past-papers/{paper_slug(k)}.html', f'{past_ecp.PAPER_TITLE} Past Paper MCQs with Answers | Justujuu', f'{past_ecp.PAPER_TITLE}: Past Paper',
                'The Election Commission’s MCQ paper for Assistant Election Commissioners: 100 MCQs in 100 minutes, in the order English, Islamiat, current affairs, Pakistan affairs and general knowledge, intelligence, the Constitution and the Elections Act 2017. '
                'Every question is typed again in our words, with the answer checked and an explanation; a few questions that were unclear or had no single right answer are left out. Attempt it as a test for a subject-wise analysis, then take the <a href="../exams/ecp-assistant-election-commissioner.html">full AEC mock test</a>.',
                html_q, crumb + f' › {e(past_ecp.PAPER_TITLE)}', f'{past_ecp.PAPER_TITLE} past paper', 'Past papers', f'{past_ecp.PAPER_TITLE} paper MCQs with answers and explanations: English, Islamiat, current affairs, IQ, the Constitution and the Elections Act 2017. Attempt it free as a test.')
    # other PPSC papers: one page grouped by paper
    groups, i = '', 0
    for k in other_papers:
        groups += f'<h3 id="{paper_slug(k)}" style="margin-top:28px">{e(k)}</h3>'
        for q in sorted(papers[k], key=lambda q: q['n']):
            i += 1; groups += pp_article(i, q, True)
    pp_page('past-papers/other-ppsc-papers.html', 'PPSC Past Paper MCQs: Police, Assistant, Clerk and More | Justujuu', 'Other PPSC Past Papers',
            'General knowledge questions from recent PPSC tests for posts such as Assistant Punjab Police, Sub Inspector, Junior Clerk and Deputy Accountant, grouped by paper.',
            groups, crumb + ' › Other PPSC papers', 'Other PPSC past papers', 'Past papers', 'General knowledge MCQs from recent PPSC tests, including Assistant Punjab Police, Sub Inspector, Junior Clerk and more, with answers.', urdu=True)
    # mock data (exam format: areas by subject)
    tot = len(allp)
    pareas = []
    for sj in PAST:
        n = max(3, round(100 * len(sj['qs']) / tot))
        pareas.append({'name': sj['name'], 'id': sj['slug'], 'n': n, 'qs': [[q['q'], q['o'], q['a'], PAST.index(sj), q.get('ex', ''), q.get('ref', ''), q.get('lv') or 1, 1] for q in sj['qs']]})
    diff = 100 - sum(a['n'] for a in pareas); max(pareas, key=lambda a: a['n'])['n'] += diff
    open(os.path.join(PUB, 'data', 'exam-past-papers.json'), 'w', encoding='utf-8').write(json.dumps({'name': 'Past papers mock', 'full': 100, 'mins': 100, 'areas': pareas, 'topics': [[f'Past papers: {sj["name"]}', sj['path'], ''] for sj in PAST]}, ensure_ascii=False, separators=(',', ':')))
    # search data
    open(os.path.join(PUB, 'data', 'past-papers.json'), 'w', encoding='utf-8').write(json.dumps({'name': 'Past papers', 'slug': 'past-papers', 'topics': [{'name': sj['name'], 'slug': sj['slug'], 'url': sj['path'], 'qs': [[q['q'], q['o'], q['a']] for q in sj['qs']]} for sj in PAST]}, ensure_ascii=False, separators=(',', ':')))
    # hub
    pms_cards = ''.join(f'<a class="card" href="past-papers/{paper_slug(k)}.html"><h3>{e(k)}</h3><p><span class="badge" style="background:var(--blue)">{pp_status(k)}</span></p><p>Attempt the questions from this paper</p></a>' for k in pms_papers)
    subj_cards = ''.join(f'<a class="card" href="{sj["path"]}"><h3>{e(sj["name"])}</h3><p>Past paper questions with answers</p></a>' for sj in PAST)
    other_links = ''.join(f'<a href="past-papers/other-ppsc-papers.html#{paper_slug(k)}">{e(k)}</a>' for k in other_papers)
    hub = f"""<section class="band pagehead"><div class="wrap"><h1>Past Papers: PMS and PPSC</h1><p>Questions that actually appeared in PMS General Knowledge papers from 2005 to 2026 and in other PPSC tests, with answers. Attempt a real paper, or take a mixed past-paper mock with a subject-wise analysis.</p>
<div class="btns"><a class="btn red" href="#testmount">Past-paper mock test</a><a class="btn ghost" href="#pms">PMS GK papers</a><a class="btn ghost" href="#subjects">By subject</a><a class="btn ghost" href="css-past-papers.html">CSS past papers</a></div></div></section>
<section class="band" id="pms"><div class="wrap"><h2>PMS General Knowledge papers</h2><p class="note">Pick a year and attempt it as a test.</p><div class="grid">{pms_cards}</div></div></section>
<section class="band soft"><div class="wrap"><div id="testmount" data-src="data/exam-past-papers.json" data-title="Past papers mock" data-subject="Past papers" data-path="past-papers.html"></div></div></section>
<section class="band" id="subjects"><div class="wrap"><h2>By subject</h2><div class="grid">{subj_cards}</div></div></section>
{"".join(f'<section class="band" id="ecp"><div class="wrap"><h2>Election Commission of Pakistan</h2><p class="note">The MCQ paper for Assistant Election Commissioners (B-17), in the order of the paper.</p><div class="grid"><a class="card" href="past-papers/{paper_slug(k)}.html"><h3>{e(past_ecp.PAPER_TITLE)}</h3><p><span class="badge" style="background:var(--blue)">Real paper · typed again in our words</span></p><p>Attempt it as a test, with explanations</p></a></div></div></section>' for k in ecp_papers)}
<section class="band soft" id="ppsc"><div class="wrap"><h2>Other PPSC papers</h2><p class="note">Recent PPSC tests for police, assistant, clerk, inspector and other posts.</p><div class="chips">{other_links}</div><div class="btns" style="margin-top:16px"><a class="btn" href="past-papers/other-ppsc-papers.html">Open all PPSC papers</a></div></div></section>
<section class="band" id="css"><div class="wrap"><h2>CSS past papers</h2><p class="note">FPSC's own question papers for the CSS compulsory subjects, 2023 to 2026, with links to practise each paper here.</p><div class="btns"><a class="btn" href="css-past-papers.html">Open CSS past papers</a><a class="btn ghost" href="css-syllabus.html">CSS syllabus</a></div></div></section>
<section class="band soft"><div class="wrap">{PP_NOTE}</div></section>
{yt_band()}"""
    write('past-papers.html', page('past-papers.html', 'PMS and PPSC Past Papers: Real MCQs with Answers | Justujuu', 'Real PMS General Knowledge past papers from 2005 to 2026 and other PPSC test questions, with answers. Attempt them free as tests with subject-wise analysis.', hub, 'past'))

# ---------- law ----------
LAW = [('International Law', 'Sources, states and recognition, treaties, the law of the sea, the UN system and international disputes.')]   # Criminal, Muslim and Mercantile Law are live since 24 Dec 2026 (CSS law subjects)
lawcards = ''.join((f'<div class="card"><span class="badge ok">Notes now live</span><h3><a href="international-law-css.html">{e(n)}</a></h3><p>{e(d)} Notes on every section of the CSS syllabus; MCQs coming soon.</p></div>'
                    if n == 'International Law' and 'international-law-css.html' in CSL_HUBS else
                    f'<div class="card"><span class="badge ok" style="background:var(--blue)">Coming soon</span><h3>{e(n)}</h3><p>{e(d)}</p></div>') for n, d in LAW)
live = [x for x in data if x.get('law')]
def law_live(sj):
    rows = ''.join(f'<div class="topic"><a class="t" href="{t["npath"] or t["path"]}">Chapter {t["chapter"]}: {e(t["name"])}</a>' + (f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{t["npath"]}">Notes</a>' if t["npath"] else '') + f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{t["path"]}">MCQs</a><a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{t["path"]}#testmount">Test</a></div>' for t in sj['topics'])
    return f'<section class="band"><div class="wrap"><span class="badge ok">Now live</span><h2>{e(sj["name"])}</h2><p class="note">Six chapters of notes with examples, and MCQs for each chapter. Start with the notes, then test yourself.</p>{rows}<div class="btns" style="margin-top:16px"><a class="btn red" href="mcqs/{sj["slug"]}.html#testmount">Mixed test from all chapters</a></div></div></section>'
# The law modules (owner's material) go on the Law and Judiciary corner, written with the other corners below.
LAW_MODULES = f'''{"".join(law_live(x) for x in live)}
{"".join(f'<section class="band soft"><div class="wrap"><span class="badge ok">Now live</span><h2>{e(b["title"])}</h2><p class="note">{e(b["intro"])}</p>' + "".join(f'<div class="topic"><a class="t" href="{c["path"]}">{e(c["title"])}</a><span class="n">{e(c["sub"])}</span></div>' for c in b["chapters"]) + '</div></section>' for b in BOOKS if b["section"] == "law")}
<section class="band soft"><div class="wrap"><h2>{"International Law" if 'international-law-css.html' in CSL_HUBS else "Coming soon"}</h2><p class="note">{"Notes are live; MCQs for this module are being prepared." if 'international-law-css.html' in CSL_HUBS else "These modules are being prepared and will be added one by one."}</p><div class="grid">{lawcards}</div></div></section>
'''

# ---------- notes books (case notes, Urdu PDF notes) ----------
for b in BOOKS:
    ur = b['lang'] == 'ur'
    sec = ('law.html', 'Law', 'law') if b['section'] == 'law' else ('judicial.html', 'Judicial exams', 'law') if b['section'] == 'judicial' else ('notes.html', 'Study notes', 'notes')
    pdf_btn = f'<a class="btn light" href="../{b["pdf"]}" target="_blank" rel="noopener">Download full PDF</a>' if b.get('pdf') else ''
    if b.get('jud'):
        _jt = next((t for x in data if x.get('jud') for t in x['topics'] if t.get('jbook') == b['slug']), None)
        if _jt: pdf_btn = f'<a class="btn light" href="../{_jt["path"]}#testmount">Practise MCQs</a>' + (f'<a class="btn light" href="../{_jt["npath"]}#leading-cases">Leading cases</a>' if _jt['name'] in _JCASES else '') + (f'<a class="btn light" href="../{_jt["npath"]}#written">Past questions</a>' if any(w['law'] == _jt['jlaw'] for w in JUD['written']) else '')
        pdf_btn += '<a class="btn light" href="../judicial.html">All judicial exams</a>'
    rows = ''.join(f'<div class="topic"><a class="t" href="{b["slug"]}/{c["slug"]}.html"{" lang=ur" if ur else ""}>{e(c["title"])}</a>' + (f'<span class="n">{e(c["sub"])}</span>' if c.get('sub') else '') + '</div>' for c in b['chapters'])
    body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../index.html">Home</a> › <a href="../{sec[0]}">{sec[1]}</a></p>
<h1{" lang=ur" if ur else ""}>{e(b["title"])}</h1><p>{e(b["intro"])}</p><div class="btns"><a class="btn red" href="{b["slug"]}/{b["chapters"][0]["slug"]}.html">Start reading</a>{pdf_btn}</div></div></section>
<section class="band"><div class="wrap">{rows}</div></section>{yt_band()}"""
    write(b['path'], page(b['path'], (f'{b["short"]}: Notes for Civil Judge and Judicial Exams | Justujuu' if b.get('jud') else f'{b["short"]}: Study Notes for CSS and PMS | Justujuu'), b['intro'], body, sec[2], urdu=ur))
    for i, c in enumerate(b['chapters']):
        prv = b['chapters'][i - 1] if i else None
        nxt = b['chapters'][i + 1] if i + 1 < len(b['chapters']) else None
        nav = '<div class="navrow" style="max-width:820px">' + (f'<a class="btn ghost" href="{prv["slug"]}.html"{" lang=ur" if ur else ""}>‹ {e(prv["title"][:42])}</a>' if prv else '<span></span>') + (f'<a class="btn" href="{nxt["slug"]}.html"{" lang=ur" if ur else ""}>{e(nxt["title"][:42])} ›</a>' if nxt else f'<a class="btn" href="../{b["slug"]}.html">All parts ›</a>') + '</div>'
        if c.get('pages'):
            content = '<p class="note">On a phone, tap a page to open it full size and zoom in, or download the full PDF.</p><div class="pdfpages" lang="ur">' + ''.join(f'<a href="../../assets/img/urdu/p{n:02d}.webp" target="_blank" rel="noopener"><img src="../../assets/img/urdu/p{n:02d}.webp" alt="{e(c["title"])}، صفحہ {n}" width="1020" height="1320" loading="lazy"></a>' for n in c['pages']) + '</div>'
        else:
            _h = re.sub(r'(<table>.*?</table>)', r'<div class="scroll">\1</div>', c['html'], flags=re.S)
            _h = re.sub(r'<p>(?=[^<]*\S[^<]*<strong>[^<]*</strong>[^<]*</p>)', '<p class="inl">', _h)
            content = f'<article class="notes prose">{_h}</article>'
        sub = f'<p>{e(c["sub"])}</p>' if c.get('sub') else ''
        cbody = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../../index.html">Home</a> › <a href="../../{sec[0]}">{sec[1]}</a> › <a href="../{b["slug"]}.html"{" lang=ur" if ur else ""}>{e(b["short"])}</a></p>
<h1{" lang=ur" if ur else ""}>{e(c["title"])}</h1>{sub}{('<div class="btns">' + pdf_btn.replace('href="../', 'href="../../') + '</div>') if pdf_btn else ''}</div></section>
<section class="band"><div class="wrap">{content}<div style="margin-top:28px">{nav}</div></div></section>{yt_band()}"""
        desc = (c.get('sub') and f'Case notes: {c["title"]} ({c["sub"]}). Background, facts, questions, reasoning and significance for CSS and PMS Constitutional Law.') or f'{b["intro"]}'
        _yr = re.search(r'(1[89]\d\d|20\d\d)$', c['slug'])   # case notes: searchers type "<name> case" (Search Console, Dec 2026)
        _ct = (f'{c["title"]}' + (f' ({_yr.group(1)})' if _yr and _yr.group(1) not in c['title'] else '') + ': Case Summary, Facts and Judgment | Justujuu') if b['slug'] == 'constitutional-cases' else f'{c["title"]} | {b["short"]} | Justujuu'
        if b.get('jud'):
            desc = (f'{c["title"]}: {c["sub"]}. ' if c.get('sub') else f'{c["title"]}. ') + 'Free notes for the Civil Judge, AD&SJ and other judicial exams of Pakistan.'
            _ct = (f'{c["title"]}: {b["short"]} Notes for Judicial Exams | Justujuu' if b['kind'] == 'law' else f'{c["title"]} | Judicial Exam Notes | Justujuu')
        write(c['path'], page(c['path'], _ct, desc, cbody, sec[2], urdu=ur))

# ---------- study notes corner ----------
groups = ''
for sj in data:
    ns = [t for t in sj['topics'] if t['note']]
    if not ns: continue
    rows = ''.join(f'<div class="topic"><a class="t" href="{t["npath"]}">{e((("Chapter " + t["chapter"] + ": ") if t.get("chapter") else "") + t["note"]["title"])}</a><a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{t["path"]}#testmount">Test</a></div>' for t in ns)
    if sj.get('jud'): rows += '<div class="topic"><a class="t" href="judicial.html#notes">Topic notes, law-by-law packages and mock papers for judicial exams</a></div>'
    for b in BOOKS:
        if b['subject'] == sj['name'] and not b.get('jud'):
            rows += f'<div class="topic"><a class="t" href="{b["path"]}"{" lang=ur" if b["lang"] == "ur" else ""}>{e(b["title"])}</a><span class="n">{len(b["chapters"])} parts</span></div>'
    groups += f'<section class="band{" soft" if len(groups) % 2 else ""}" id="{sj["slug"]}"><div class="wrap"><h2>{e(sj["name"])}</h2>{rows}</div></section>'
chips = ''.join(f'<a href="#{sj["slug"]}">{e(sj["name"])}</a>' for sj in data if any(t['note'] for t in sj['topics']))
write('notes.html', page('notes.html', 'Free Study Notes for PMS, PPSC and CSS | Justujuu', 'Free study notes for every PMS General Knowledge topic, Pakistan Economy, Urdu, Constitutional Law and 18 leading constitutional cases.',
  f"""<section class="band pagehead"><div class="wrap"><h1>Study notes corner</h1><p>Fact-packed notes for every PMS General Knowledge topic, PMS compulsory Pakistan Economy and Urdu, Constitutional Law chapters and leading constitutional cases. Read a topic, then test yourself on it straight away.</p>
<div class="chips" style="margin-top:14px">{chips}<a href="english.html">CSS English</a></div></div></section>{econ_box()}{groups}
<section class="band{" soft" if groups.count('<section') % 2 else ""}" id="css-english"><div class="wrap"><h2>CSS English: Essay and Precis &amp; Composition</h2><div class="topic"><a class="t" href="english.html">Complete CSS English module: notes, exercises with checking, mock papers and a progress report</a><a class="btn ghost" style="min-height:40px;padding:6px 14px" href="english/start-here.html">Start</a></div></div></section>{yt_band()}""", 'notes'))

# ---------- CSS English module (notes, interactive exercises, progress tracking) ----------
ENG = json.load(open(sys.argv[7], encoding='utf-8')) if len(sys.argv) > 7 else None
if ENG:
    ECH, EEX = ENG['chapters'], ENG['exercises']
    for c in ECH: c['path'] = f'english/{c["slug"]}.html'
    def static_ex(x):
        items = ''.join(f'<li>{i}</li>' for i in x['items'])
        lst = (f'<ol>{items}</ol>' if x['kind'] != 'order' else f'<ul>{items}</ul>') if items else ''
        if x['kind'] == 'group': lst = '<p>' + e(', '.join(x['words'])) + '</p>'
        return (f'<div class="ex" id="ex-{x["id"]}" data-ex="{x["id"]}"><h3>Exercise {x["id"]}: {e(x["title"])}</h3>'
                f'{x["ins"]}{x["passage"]}{lst}{x.get("after", "")}<p class="note ex-js">Loading the exercise…</p></div>')
    def wrap_tables(h): return re.sub(r'(<table>.*?</table>)', r'<div class="scroll">\1</div>', h, flags=re.S)
    # ---- three corners (Paper 2 Precis & Composition, Paper 1 Essay, and Foundation English from zero, added 23 Dec 2026),
    # each built level by level. Foundation is appended LAST so the indexes of the two older corners (and students'
    # saved progress, which is keyed by exercise id and chapter slug anyway) stay as they were; CORNER_SHOW puts it first on screen. ----
    CORNERS = [
        ('paper2', 'Paper 2: Precis & Composition', 'english/precis-corner.html',
         'Grammar, vocabulary, sentence correction, comprehension, precis and translation: built from the sentence up, level by level.', [
            ('Sentence foundations', 'Parts of speech, how sentences are built, and subject–verb agreement.', ['parts-of-speech', 'sentence-structure', 'subject-verb-agreement']),
            ('Verbs and tenses', 'Tenses, modals and verb patterns, voice and narration.', ['tenses', 'modals-gerunds-clauses-tags', 'active-passive-voice', 'direct-indirect-narration']),
            ('Articles, prepositions and connectors', 'The small words that carry big marks, plus pronouns, adjectives and adverbs.', ['articles', 'prepositions', 'conjunctions', 'pronouns-adjectives-adverbs']),
            ('Punctuation and sentence correction', 'Punctuation rules, common errors of Pakistani English, and the correction question.', ['punctuation', 'common-errors', 'sentence-correction']),
            ('Vocabulary', 'The daily word, roots and affixes, phrasal verbs, synonyms and antonyms, idioms and pairs of words.', ['vocabulary-builder', 'word-building', 'phrasal-verbs', 'vocabulary-grouping', 'synonyms-antonyms-practice', 'idioms-one-word-substitutes', 'pairs-of-words']),
            ('Comprehension and precis', 'Read closely, answer in your own words, and write precis with titles.', ['reading-comprehension', 'comprehension-practice', 'precis-writing', 'precis-practice']),
            ('Translation', 'Urdu into clear, correct English.', ['translation']),
            ('Exam practice', 'Paper strategy and two full three-hour mock papers.', ['attempting-the-paper', 'mock-paper-1', 'mock-paper-2'])]),
        ('paper1', 'Paper 1: English Essay', 'english/essay-corner.html',
         'From a clear sentence to a full three-hour essay: paragraphs, arguments, thesis, outline, writing and self-marking, level by level.', [
            ('Writing foundations', 'Clear formal sentences and well-built paragraphs.', ['writing-clear-sentences', 'building-paragraphs', 'paragraphs-hooks-sentences']),
            ('The essay paper and the topic', 'What examiners reward and how to choose and analyse a topic.', ['essay-paper', 'choosing-the-topic']),
            ('Thinking and research', 'Arguments, evidence, counter-arguments, fallacies, reading and notes.', ['critical-thinking-arguments', 'reading-research-notes']),
            ('Thesis and outline', 'The thesis statement, the outline, and six model outlines.', ['thesis-workshop', 'outline', 'model-outlines']),
            ('Writing the essay', 'Introduction, body and conclusion; style, coherence and exam technique.', ['writing-the-essay', 'style-and-exam-technique']),
            ('Model essay and self-marking', 'A full model essay, the marking rubric and essay exercises.', ['model-essay', 'essay-rubric', 'essay-exercises']),
            ('Mock essays', 'Timed essays from five topic sets, marked with the rubric.', ['mock-essays'])]),
    ]
    if ENG.get('foundation_levels'):   # english_extra_p0.py, merged by make_english2.py
        CORNERS.append(('foundation', 'Foundation English: start from zero', 'english/foundation-corner.html',
                        'For students who are new to English: simple words and sentences, am/is/are, tenses and everyday English, with help in Urdu, step by step up to the CSS corners.',
                        [tuple(l) for l in ENG['foundation_levels']]))
    CORNER_SHOW = [len(CORNERS) - 1, 0, 1] if len(CORNERS) == 3 else list(range(len(CORNERS)))
    FOUND = {s for cid, _, _, _, lv in CORNERS if cid == 'foundation' for _, _, sl in lv for s in sl}
    CLABEL = {'paper1': 'Paper 1', 'paper2': 'Paper 2', 'foundation': 'Start from zero'}
    CENTER = {'paper1': 'Essay', 'paper2': 'Precis &amp; Composition', 'foundation': 'Foundation English'}
    LEVEL_RULE = {'cap': 6, 'avg': 60}   # next level opens when this level's chapters are studied and min(6, half) of its exercises are tried with 60% average
    VB = {'slug': 'vocabulary-builder', 'title': 'Daily vocabulary builder', 'kind': 'words', 'exercises': [], 'path': 'english/vocabulary-builder.html'}
    BYSLUG = {c['slug']: c for c in ECH}; BYSLUG['vocabulary-builder'] = VB
    POS = {}   # slug -> (corner index, level index, chapter index in level)
    for ci, (cid, ct, cp, cd, levels) in enumerate(CORNERS):
        for li, (lt, ld, sl) in enumerate(levels):
            for k, s in enumerate(sl): assert s not in POS, s; POS[s] = (ci, li, k)
    assert set(POS) | {'start-here'} == set(BYSLUG), set(BYSLUG) ^ (set(POS) | {'start-here'})
    def ch_label(c): return c['title']
    FOUND_UR = '<p class="urh" lang="ur" dir="rtl">انگریزی بالکل نئی ہے؟ کوئی بات نہیں۔ یہاں پہلے لفظ اور پہلے جملے سے شروع کریں۔ ہر سبق میں اردو میں وضاحت، مثالیں اور مشقیں ہیں، اور ہر لیول کے آخر میں ٹیسٹ۔</p>'
    WORDS = json.load(open(os.path.join(os.path.dirname(sys.argv[7]), 'words.json'), encoding='utf-8'))
    FEEDBACK = json.load(open(os.path.join(os.path.dirname(sys.argv[7]), 'feedback.json'), encoding='utf-8'))
    DIAG = json.load(open(os.path.join(os.path.dirname(sys.argv[7]), 'english_diag.json'), encoding='utf-8'))   # made by make_diag.py
    open(os.path.join(PUB, 'data', 'english-words.json'), 'w', encoding='utf-8').write(json.dumps(WORDS, ensure_ascii=False, separators=(',', ':')))
    # start page: the two corners and the 10-week plan
    PLAN = [('1', 'Sentence foundations', 'Writing clear sentences'), ('2', 'Verbs and tenses', 'Building paragraphs; hooks and variety'),
            ('3', 'Articles, prepositions, connectors', 'The essay paper; choosing the topic'), ('4', 'Punctuation, common errors, correction', 'Critical thinking; research and notes'),
            ('5', 'Vocabulary (keep the daily word going)', 'Thesis workshop; the outline'), ('6', 'Vocabulary practice', 'Model outlines; write three outlines'),
            ('7', 'Comprehension and precis', 'Writing the essay; first timed essay'), ('8', 'Precis practice; translation', 'Style; model essay; second essay'),
            ('9', 'Mock Paper 1 (3 hours)', 'Self-marking; third and fourth essays'), ('10', 'Mock Paper 2 (3 hours)', 'Two timed mock essays')]
    path_tbl = ('<h3>Corners, built level by level</h3><p>After you log in, the module opens into corners. If English is new for you, begin with <b>Foundation English</b>: it starts from the very first words and sentences, with help in Urdu, and leads into the two CSS corners. Then work in the two paper corners side by side: grammar and vocabulary make your essay readable, and essay skills make your precis and answers sharper.</p>'
                + ''.join(f'<h3>{e(CORNERS[ci][1])}</h3><ol>' + ''.join(f'<li><b>{e(lt)}</b>: {e(ld)}</li>' for lt, ld, _ in CORNERS[ci][4]) + '</ol>' for ci in CORNER_SHOW)
                + f'<p>Level 1 of each corner is open from the start. Each next level opens when you have marked the chapters of the level before it as studied and tried at least half of its exercises (at most {LEVEL_RULE["cap"]}) with an average of {LEVEL_RULE["avg"]}% or more.</p>')
    plan_tbl = ('<h3>Suggested 10-week plan (about 2 hours a day)</h3><div class="scroll"><table><thead><tr><th>Week</th><th>Paper 2: Precis &amp; Composition</th><th>Paper 1: Essay</th></tr></thead><tbody>'
                + ''.join(f'<tr><td>{w}</td><td>{e(a)}</td><td>{e(b)}</td></tr>' for w, a, b in PLAN) + '</tbody></table></div>')
    st = BYSLUG['start-here']
    if 'Map of these notes' in st['html']:
        st['html'] = re.sub(r'<h3>Map of these notes</h3>\s*<table>.*?</table>', path_tbl, st['html'], flags=re.S)
    st['html'] = re.sub(r'<h3>Suggested 10-week plan.*?</table>', plan_tbl, st['html'], flags=re.S)
    st['html'] = st['html'].replace('Daily habits that matter most: read one quality editorial or long-form article, note 10 new words with a sentence each,',
                                    'Daily habits that matter most: learn the <a href="vocabulary-builder.html">word of the day</a>, read one quality editorial or long-form article,')
    st['html'] = st['html'].replace('These notes cover every part of the two CSS English papers set by FPSC, topic by topic, each with rules, examples and exercises; answers appear when you check your work on this website. The grammar rules follow the approach of the FPSC suggested books, but every explanation, passage and exercise here is written fresh for practice.',
                                    'This module covers every part of the two CSS English papers set by FPSC, level by level, each lesson with rules, examples and exercises; answers appear when you check your work. The grammar rules follow the approach of the FPSC suggested books, but every explanation, passage and exercise here is written fresh for practice.')
    for c in ECH: c['html'] = c['html'].replace('Section 5B', 'the self-marking rubric chapter')
    assert 'Corners, built level by level' in st['html'] and 'Paper 1: Essay' in st['html']

    idx = {'chapters': [{'slug': c['slug'], 'title': c['title'], 'kind': c['kind'], 'ex': c['exercises'],
                         'corner': POS[c['slug']][0] if c['slug'] in POS else -1, 'level': POS[c['slug']][1] if c['slug'] in POS else -1}
                        for c in [BYSLUG['start-here']] + [BYSLUG[s] for _, _, _, _, lv in CORNERS for _, _, sl in lv for s in sl]],
           'corners': [{'id': cid, 'title': ct, 'path': cp, 'levels': [{'title': lt, 'chapters': sl} for lt, ld, sl in levels]} for cid, ct, cp, cd, levels in CORNERS],
           'rule': LEVEL_RULE, 'show': CORNER_SHOW,
           'exercises': {k: {'id': k, 'title': x['title'], 'area': x['area'], 'chapter': x['chapter'], 'kind': x['kind'], 'max': x['max']} for k, x in EEX.items()},
           'rubric': ENG['rubric'], 'rubric_help': ENG['rubric_help'],
           'mocks': [{'slug': c['slug'], 'id': c['mock'], 'qs': c['qs']} for c in ECH if c['kind'] == 'mock']}
    open(os.path.join(PUB, 'data', 'english-index.json'), 'w', encoding='utf-8').write(json.dumps(idx, ensure_ascii=False, separators=(',', ':')))

    def ch_row(c, root=''):
        exs = c['exercises']
        sub = ('Exercises ' + (exs[0] if len(exs) == 1 else exs[0] + ' to ' + exs[-1])) if exs else ('A new word every day' if c['kind'] == 'words' else 'Full paper, self-marked' if c['kind'] == 'mock' else 'Write and self-mark' if c['kind'] == 'essays' else 'Lesson')
        return f'<div class="topic eng-row"><a class="t" href="{root}{c["path"]}">{e(ch_label(c))}{" <span class=\"tag good\">New</span>" if c.get("new") else ""}</a><span class="n">{e(sub)}</span><span class="st" data-ch="{c["slug"]}"></span></div>'
    def levels_html(ci, root=''):
        cid, ct, cp, cd, levels = CORNERS[ci]
        return ''.join(f'<details class="estep" id="{cid}-l{li + 1}" data-corner="{ci}" data-level="{li}"{" open" if li == 0 else ""}><summary><span class="snum">{li + 1}</span>'
                       f'<span class="stitle"><b>Level {li + 1}: {e(lt)}</b><small>{e(ld)}</small></span><span class="sprog" data-lprog="{ci}-{li}"></span></summary>'
                       f'<div class="elock" data-llock="{ci}-{li}" hidden></div>' + ''.join(ch_row(BYSLUG[s], root) for s in sl) + '</details>' for li, (lt, ld, sl) in enumerate(levels))
    fb_items = ''.join(f'<figure class="fbq"><blockquote>{e(f["text"])}</blockquote><figcaption>{e(f.get("name") or "A student")}{(" · " + e(f["where"])) if f.get("where") else ""}</figcaption></figure>' for f in FEEDBACK if f.get('approved'))
    def feedback_form(where):
        return f"""<section class="band soft" id="feedback"><div class="wrap" style="max-width:820px">{f'<h2>What students say</h2><div class="fbgrid">{fb_items}</div>' if fb_items else ''}
<h2>Send us your feedback</h2><p class="note">Tell us what helps and what should improve. Feedback is read first; it appears on this page only after it is approved.</p>
<form name="feedback" method="POST" data-netlify="true" netlify-honeypot="bot-field" class="fbform" action="{'' if where == 'hub' else '../'}english.html#feedback">
<input type="hidden" name="form-name" value="feedback"><input type="hidden" name="page" value="{e(where)}">
<p hidden><label>Leave this empty <input name="bot-field"></label></p>
<label>Your name (optional)<input type="text" name="name" maxlength="60" autocomplete="name"></label>
<label>How useful is this module?<select name="rating"><option value="">Choose</option><option>5: Excellent</option><option>4: Good</option><option>3: Fair</option><option>2: Needs work</option><option>1: Poor</option></select></label>
<label>Your feedback<textarea name="message" rows="4" maxlength="1500" required></textarea></label>
<label class="chk"><input type="checkbox" name="may_publish" value="yes"> You may show my feedback on the site (after approval)</label>
<div class="btns"><button type="submit" class="btn red">Send feedback</button></div><p class="fbmsg note" role="status"></p></form></div></section>"""
    corner_cards = ''.join(f"""<div class="corner{' cfound' if cid == 'foundation' else ''}" data-corner="{ci}"><p class="label">{CLABEL[cid]} · {len(levels)} levels</p><h3>{e(ct.split(': ', 1)[1] if cid != 'foundation' else 'Foundation English')}</h3><p>{e(cd)}</p>
<ol class="clevels">{''.join(f'<li data-cl="{ci}-{li}">{e(lt)}</li>' for li, (lt, ld, sl) in enumerate(levels))}</ol>
<div class="cprog" data-cprog="{ci}"></div><div class="btns"><a class="btn red" href="{cp}" data-cgo="{ci}">Enter the {CENTER[cid]} corner</a></div></div>""" for ci, (cid, ct, cp, cd, levels) in ((i, CORNERS[i]) for i in CORNER_SHOW))
    hub = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › CSS English</p>
<h1>CSS English: Essay and Precis &amp; Composition</h1>
<p>A free, complete preparation path for both compulsory CSS English papers, from your very first English sentence to full three-hour mock papers. Log in and the module opens into three corners: Foundation English for beginners (with help in Urdu), then one corner for each paper, each built level by level. Every exercise is checked on the spot, and your progress report shows exactly what to fix next.</p>
<div class="btns"><button type="button" class="btn red" id="engstart">Start my preparation</button><a class="btn ghost" href="english/diagnostic.html">Diagnostic test</a>{'<a class="btn ghost" href="english-precis-composition.html">Precis and Composition notes and MCQs</a>' if EPC else ''}<a class="btn ghost" href="english/essay-examiner.html">Essay examiner</a><a class="btn ghost" href="english/vocabulary-builder.html">Today's word</a><a class="btn ghost" href="english/my-progress.html">My progress</a><a class="btn ghost" href="#feedback">Give feedback</a></div></div></section>
<section class="band"><div class="wrap"><div id="engsum"></div>
<h2>Your corners</h2><p class="note">New to English? Begin with Foundation English. Otherwise work in the two paper corners side by side. Level 1 of each corner is open from the start; each next level opens when you finish the one before it. New here? Read <a href="english/start-here.html">Start here</a> first.</p>
<div class="corners">{corner_cards}</div></div></section>
<section class="band soft"><div class="wrap prose" style="max-width:1000px"><h2>The two papers (FPSC syllabus)</h2><div class="scroll"><table class="stack"><thead><tr><th>Paper</th><th>Part</th><th class="num">Marks</th></tr></thead><tbody>
<tr><td>English Essay</td><td>One or more essays from a wide choice of topics: research-based knowledge, articulation, expression and essay technique</td><td>100</td></tr>
<tr><td>Precis and Composition</td><td>Precis writing (15 for the precis, 5 for the title)</td><td>20</td></tr>
<tr><td>Precis and Composition</td><td>Reading comprehension: five questions of 4 marks</td><td>20</td></tr>
<tr><td>Precis and Composition</td><td>Grammar and vocabulary: tense, articles, prepositions, conjunctions, punctuation, phrasal verbs, synonyms, antonyms</td><td>20</td></tr>
<tr><td>Precis and Composition</td><td>Sentence correction (2 to 3 punctuation sentences)</td><td>10</td></tr>
<tr><td>Precis and Composition</td><td>Grouping of words: twenty words in pairs of similar or opposite meaning</td><td>10</td></tr>
<tr><td>Precis and Composition</td><td>Pairs of words: explain and use five of ten confusing pairs</td><td>10</td></tr>
<tr><td>Precis and Composition</td><td>Translation: ten Urdu sentences into English</td><td>10</td></tr></tbody></table></div>
<p class="note">Suggested books in the FPSC syllabus: English Grammar in Use (Raymond Murphy), Practical English Usage (Michael Swan), The Little, Brown Handbook, A University Grammar of English (Quirk and Greenbaum), Write Better, Speak Better (Reader's Digest) and Modern English in Action (Henry Christ). Confirm the current syllabus on <a href="https://www.fpsc.gov.pk/" target="_blank" rel="noopener">fpsc.gov.pk</a>.</p></div></section>
<section class="band"><div class="wrap"><h2>How it works</h2><ol class="steps"><li><b>Register free.</b> Your account keeps your scores, your words and your mistakes.</li><li><b>Take the diagnostic test.</b> About 30 minutes: it shows where you stand in grammar, sentence correction, vocabulary, comprehension, precis and essay skills, and where to start.</li><li><b>Enter a corner.</b> Foundation English if you are a beginner, then Paper 1 (Essay) and Paper 2 (Precis &amp; Composition), each in levels from the basics up.</li><li><b>Study and practise.</b> Every lesson has exercises. Short answers are marked automatically; for longer ones you compare with the model answer and mark yourself.</li><li><b>Open the next level.</b> Finish a level's chapters and exercises and the next level opens.</li><li><b>Get feedback on your writing.</b> The essay examiner marks your essays, outlines, theses and paragraphs against the CSS rubric and shows exactly what to fix.</li><li><b>Learn a word a day</b> and <b>watch your progress</b>: scores by area, weak spots first, your mistake list, and essay, precis and mock records.</li></ol></div></section>
{feedback_form('hub')}{yt_band()}"""
    write('english.html', page('english.html', 'CSS English Essay and Precis & Composition: Free Preparation Module | Justujuu',
          'Free CSS English preparation from zero: Foundation English with Urdu help, then the Essay and Precis & Composition corners, built level by level: lessons, extensive exercises checked on the spot, a daily vocabulary builder, mock papers and a progress report.', hub, 'english'))
    for ci, (cid, ct, cp, cd, levels) in enumerate(CORNERS):
        body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../index.html">Home</a> › <a href="../english.html">CSS English</a> › {e(ct)}</p>
<h1>{e(ct)}</h1><p>{e(cd)}</p>{FOUND_UR if cid == 'foundation' else ''}<div class="btns"><a class="btn red" href="#" id="cgo" data-corner="{ci}">Start Level 1</a>{'<a class="btn ghost" href="essay-examiner.html">Essay examiner</a>' if cid == 'paper1' else '<a class="btn ghost" href="vocabulary-builder.html">Today’s word</a>' if cid == 'foundation' else ('<a class="btn ghost" href="../english-precis-composition.html">Notes and MCQs by topic</a><a class="btn ghost" href="../exams/css-english-precis-composition.html">MCQ practice</a>' if EPC else '')}<a class="btn ghost" href="diagnostic.html">Diagnostic test</a><a class="btn ghost" href="my-progress.html">My progress</a></div><div id="cbar" data-corner="{ci}"></div></div></section>
<section class="band"><div class="wrap"><p class="note">Open a level to see its lessons. Ticks show what you have studied; tags show exercises that need work. Each next level opens when you finish the one before it.</p>
<div class="esteps" data-corner="{ci}">{levels_html(ci, '../')}</div>
<p style="margin-top:22px"><a href="{'essay-corner' if cid == 'paper2' else 'precis-corner'}.html">Go to the {'Essay' if cid == 'paper2' else 'Precis &amp; Composition'} corner ›</a></p></div></section>
<script type="application/json" id="engdata">{jsonblob({'chapter': cid + '-corner', 'exercises': {}, 'corner': ci})}</script>
{feedback_form(cid + '-corner')}{yt_band()}"""
        if cid == 'foundation':
            write(cp, page(cp, 'Learn English from Zero: Foundation English with Urdu Help | Justujuu', 'Free English for beginners: simple words and sentences, am/is/are, tenses and everyday English, explained with Urdu help, with exercises checked online and level tests, step by step up to CSS level.', body, 'english', urdu=True))
        else:
            write(cp, page(cp, f'{ct} Corner | CSS English | Justujuu', f'{ct}: free CSS English preparation level by level, with lessons, exercises checked online and a saved progress report.', body, 'english'))

    def seq_for(c):
        if c['slug'] == 'start-here': return None, BYSLUG[CORNERS[CORNER_SHOW[0]][4][0][2][0]]
        ci, li, k = POS[c['slug']]
        flat = [s for _, _, sl in CORNERS[ci][4] for s in sl]
        i = flat.index(c['slug'])
        return (BYSLUG[flat[i - 1]] if i else None), (BYSLUG[flat[i + 1]] if i + 1 < len(flat) else None)
    def nav_for(c):
        prev_, next_ = seq_for(c)
        cp = CORNERS[POS[c['slug']][0]][2].split('/')[-1] if c['slug'] in POS else '../english.html'
        return ('<div class="navrow">' + (f'<a class="btn ghost" href="{prev_["slug"]}.html">‹ {e(ch_label(prev_))}</a>' if prev_ else f'<a class="btn ghost" href="{cp}">‹ Corner</a>' if c['slug'] in POS else '<span></span>')
                + (f'<a class="btn" href="{next_["slug"]}.html">{e(ch_label(next_))} ›</a>' if next_ else f'<a class="btn" href="{cp}">Back to the corner ›</a>') + '</div>')
    def crumb_for(c):
        if c['slug'] == 'start-here':
            return 'How the module works, the two papers and a 10-week plan', '<p class="crumb"><a href="../index.html">Home</a> › <a href="../english.html">CSS English</a> › Start here</p>', ''
        ci, li, k = POS[c['slug']]; cid, ct, cp, cd, levels = CORNERS[ci]; lt, ld, sl = levels[li]
        pos = f' · lesson {k + 1} of {len(sl)}' if len(sl) > 1 else ''
        return (f'{ct} · Level {li + 1}: {lt}', f'<p class="crumb"><a href="../index.html">Home</a> › <a href="../english.html">CSS English</a> › <a href="{cp.split("/")[-1]}">{e(ct)}</a> › <a href="{cp.split("/")[-1]}#{cid}-l{li + 1}">Level {li + 1}</a></p>', pos)
    for c in [BYSLUG['start-here']] + [BYSLUG[s] for s in POS]:
        stitle, crumb, pos = crumb_for(c)
        lockdiv = f'<div id="englock" data-corner="{POS[c["slug"]][0]}" data-level="{POS[c["slug"]][1]}"></div>' if c['slug'] in POS else '<div id="englock"></div>'
        if c['kind'] == 'words':
            body = f"""<section class="band pagehead"><div class="wrap">{crumb}
<h1>Daily vocabulary builder</h1><p>One new word every day: its meaning, Urdu meaning, how to use it, and a quick check. Words you learn are saved to your progress.</p>
<div class="btns"><a class="btn ghost" href="#wordbank">Word bank</a><a class="btn ghost" href="my-progress.html">My progress</a></div><div id="engbar"></div></div></section>
<section class="band"><div class="wrap"><div id="engwords" class="eng"><p class="note">Loading today's word…</p></div>{nav_for(c)}</div></section>
<script type="application/json" id="engdata">{jsonblob({'chapter': 'vocabulary-builder', 'exercises': {}, 'words': True})}</script>
{feedback_form('vocabulary-builder')}{yt_band()}"""
            write(c['path'], page(c['path'], 'Daily Vocabulary Builder: Word of the Day for CSS English | Justujuu',
                  'Learn one exam-level English word a day for CSS and PMS: meaning, Urdu meaning, example sentence, synonyms and antonyms, with a quick check.', body, 'english'))
            continue
        h = c['html']
        for k in c['exercises']: h = h.replace(f'<!--EX:{k}-->', static_ex(EEX[k]))
        h = wrap_tables(h)
        data_ = {'chapter': c['slug'], 'exercises': {k: EEX[k] for k in c['exercises']}}
        mount = ''
        if c['kind'] == 'mock':
            data_.update(mock=c['mock'], qs=c['qs'], answer=wrap_tables(c['answer']))
            mount = '<div id="engmock"></div>'
        if c['kind'] == 'essays':
            data_.update(sets=c['sets'], rubric=ENG['rubric'])
            mount = '<div id="engessay"></div>'
        exbtn = f'<a class="btn ghost" href="#ex-{c["exercises"][0]}">Go to the exercises</a>' if c['exercises'] else ''
        body = f"""<section class="band pagehead"><div class="wrap">{crumb}
<h1>{e(ch_label(c))}</h1><p>{e(stitle)}{e(pos)}</p>
<div class="btns">{exbtn}<a class="btn ghost" href="my-progress.html">My progress</a></div><div id="engbar"></div></div></section>
<section class="band"><div class="wrap">{lockdiv}<div class="eng-body"><article class="notes prose eng">{h}</article>{mount}
<div id="engchap" data-ch="{c['slug']}"></div></div>{nav_for(c)}</div></section>
<script type="application/json" id="engdata">{jsonblob(data_)}</script>
{yt_band()}"""
        if c['slug'] in FOUND:
            desc = f'{ch_label(c)}: free English lesson for beginners with Urdu help, examples and exercises you can check online. {stitle}.'
            write(c['path'], page(c['path'], EN_SEO.get(c['slug'], f'{ch_label(c)} | Learn English from Zero') + ' | Justujuu', desc, body, 'english', urdu=True))
            continue
        desc = f'{ch_label(c)}: free CSS English lesson with exercises you can check online and a saved progress report. {stitle}.'
        write(c['path'], page(c['path'], EN_SEO.get(c['slug'], f'{ch_label(c)} | CSS English') + ' | Justujuu', desc, body, 'english', urdu=c['slug'] in ('translation', 'mock-paper-1', 'mock-paper-2')))
    write('english/my-progress.html', page('english/my-progress.html', 'My CSS English Progress | Justujuu', 'Your CSS English preparation report: your corners, scores by area, weak topics, mistakes, essay and precis trends.',
          """<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../index.html">Home</a> › <a href="../english.html">CSS English</a> › My progress</p>
<h1>My CSS English progress</h1><p>Your levels in every corner, scores by area, the topics that need work, your mistake list, and your words, essay, precis and mock-paper records.</p></div></section>
<section class="band"><div class="wrap" id="engprog"><p class="note">Loading your progress…</p></div></section>""" + feedback_form('my-progress'), 'english'))
    nq = sum(len(x['qs']) for x in DIAG['sections'])
    write('english/diagnostic.html', page('english/diagnostic.html', 'CSS English Diagnostic Test: See Where You Stand | Justujuu',
          'A free 30-minute CSS English diagnostic test: grammar, sentence correction, vocabulary, comprehension, precis and essay skills, with a part-by-part result and where to start.',
          f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../index.html">Home</a> › <a href="../english.html">CSS English</a> › Diagnostic test</p>
<h1>CSS English diagnostic test</h1><p>Find out where you stand before you begin. {nq} questions in six parts cover both papers: grammar, sentence correction, vocabulary, reading comprehension, precis skills and essay skills, with an optional short paragraph. You see your level in each part and exactly where to start.</p>
<div class="btns"><a class="btn ghost" href="start-here.html">Start here</a><a class="btn ghost" href="my-progress.html#diagnostic">My progress</a></div></div></section>
<section class="band"><div class="wrap" style="max-width:860px"><div id="engdiag" class="eng"><p class="note">Loading the test…</p></div>
<p class="note" style="margin-top:22px">The test is free. Your answers stay in this browser until you save the result; saving needs a free account. Take it again every four to six weeks to measure your progress.</p></div></section>
<script type="application/json" id="engdata">{jsonblob({'chapter': '', 'exercises': {}, 'diag': DIAG})}</script>
{feedback_form('diagnostic')}{yt_band()}""", 'english'))
    write('english/essay-examiner.html', page('english/essay-examiner.html', 'Essay Examiner for CSS English: Free Feedback on Essays and Outlines | Justujuu',
          'Free instant feedback on your CSS English essays, outlines, thesis statements and paragraphs: marks against the CSS rubric, language corrections and a stronger version.',
          f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../index.html">Home</a> › <a href="../english.html">CSS English</a> › Essay examiner</p>
<h1>Essay examiner</h1><p>Send a full essay, an outline, a thesis or introduction, or a single paragraph. The examiner marks it against the CSS English Essay rubric, lists the language errors to fix, rewrites your weakest part, and gives you next steps. Your results can be saved to your progress and essay log.</p>
<div class="btns"><a class="btn ghost" href="essay-corner.html">Essay corner</a><a class="btn ghost" href="essay-rubric.html">The marking rubric</a><a class="btn ghost" href="my-progress.html">My progress</a></div></div></section>
<section class="band"><div class="wrap" style="max-width:900px"><div id="engai" class="eng"><p class="note">Loading…</p></div>
<div class="prose" style="margin-top:26px"><h2>Good to know</h2><ul>
<li>The rubric is the one used across this module: outline 10, introduction and thesis 10, relevance 15, argument and analysis 20, evidence 15, organisation 10, language 15, conclusion 5. Outlines, theses and paragraphs are marked out of 20.</li>
<li>The examiner's feedback is generated automatically by AI. It is a guide, not the FPSC's verdict. Use it to find and fix weaknesses, and ask a teacher to mark at least two full essays.</li>
<li>In the exam you write by hand in three hours, so practise on paper too, then type or paste your best essays here.</li>
<li>Your text is sent to the marking service only to produce the feedback; it is not published. Do not include personal details.</li></ul></div></div></section>
<script type="application/json" id="engdata">{jsonblob({'chapter': '', 'exercises': {}, 'sets': BYSLUG['mock-essays']['sets']})}</script>
{feedback_form('ai-examiner')}{yt_band()}""", 'english'))

# ---------- typing speed test (PSCA needs 30 wpm, the Supreme Court LDC 40) ----------
TYPING = [
 "The Punjab Safe Cities Authority links cameras, emergency calls and police response into one command system. When a citizen calls for help, the call reaches a trained officer who records the details, checks the nearest cameras and sends the right team. Speed matters, but so does accuracy: a wrong address or a missing detail can delay help. A good communication officer listens calmly, types quickly and confirms each fact before passing it on. Clear records also help investigators later, because every call, message and video clip becomes part of the evidence.",
 "A computer is only as useful as the person who operates it. Most offices in Pakistan now keep their files, letters and records on computers, so every employee is expected to type, save, search and share documents without help. Learning keyboard shortcuts such as Ctrl+C to copy, Ctrl+V to paste and Ctrl+S to save can double your speed. Regular practice is the key. Type for fifteen minutes every day, keep your eyes on the screen, and let your fingers return to the home keys after each word.",
 "Education opens the door to opportunity. When young people learn to read carefully, think clearly and write well, they can compete for jobs in every field. Public service examinations test these skills because government work depends on them. An officer must understand rules, explain decisions to citizens and keep accurate records. None of this requires genius; it requires steady effort. A student who studies a little every day, revises regularly and practises past papers will usually do better than one who studies hard only in the last week.",
 "Clean water is one of the most precious resources on earth. Farmers need it for crops, cities need it for homes and factories, and rivers need it to stay alive. Yet much of our water is wasted through leaking pipes, open canals and careless use. Small changes at home can make a real difference: turn off the tap while brushing your teeth, fix leaks quickly and water plants in the evening. If every family saved a few buckets a day, the total saving across the country would be enormous.",
 "Good communication is polite, clear and complete. When you answer a phone call at work, greet the caller, give the name of your office and ask how you can help. Listen without interrupting, note the key details and repeat them back to make sure you have understood. If you cannot solve the problem yourself, tell the caller who will help and when. Always end the call politely. People may forget exactly what you said, but they will remember how you made them feel.",
]
TYPING_JS = r"""<script>
(function () {
  var P = JSON.parse(document.getElementById('typedata').textContent), box = document.getElementById('typing');
  var ref = '', tsel = box.querySelector('.tmin'), psel = box.querySelector('.tpass'), show = box.querySelector('.tref'), ta = box.querySelector('textarea'),
      st = box.querySelector('.tstat'), out = box.querySelector('.tout'), t0 = 0, tick = null, done = false, secs = 60;
  function esc(c) { return c === '<' ? '&lt;' : c === '>' ? '&gt;' : c === '&' ? '&amp;' : c; }
  function setup() {
    var k = +psel.value; ref = P.slice(k).concat(P.slice(0, k)).join(' ');
    secs = +tsel.value * 60; t0 = 0; done = false; clearInterval(tick); tick = null;
    ta.value = ''; ta.disabled = false; out.innerHTML = ''; paint(); st.textContent = 'Start typing in the box below; the clock starts with your first key. Time: ' + tsel.value + ' min';
  }
  function paint() {
    var v = ta.value, h = '', n = Math.min(ref.length, v.length + 400);
    for (var i = 0; i < n; i++) h += '<span class="' + (i < v.length ? (v[i] === ref[i] ? 'ok' : 'bad') : i === v.length ? 'cur' : '') + '">' + esc(ref[i]) + '</span>';
    show.innerHTML = h;
    var c = show.querySelector('.cur'); if (c) show.scrollTop = Math.max(0, c.offsetTop - show.offsetTop - 40);
  }
  function score(final) {
    var v = ta.value, ok = 0, mins = Math.max(1 / 60, ((t0 ? Date.now() - t0 : 0) / 60000));
    if (final) mins = Math.min(mins, secs / 60);
    for (var i = 0; i < v.length; i++) if (v[i] === ref[i]) ok++;
    return {net: Math.round(ok / 5 / mins), gross: Math.round(v.length / 5 / mins), acc: v.length ? Math.round(ok / v.length * 100) : 0, err: v.length - ok, mins: mins};
  }
  function finish() {
    if (done) return; done = true; clearInterval(tick); ta.disabled = true;
    var r = score(true), best = +(localStorage.getItem('jj_typing_best') || 0);
    if (r.net > best) localStorage.setItem('jj_typing_best', r.net);
    out.innerHTML = '<div class="eng-cta"><p class="label">Your result</p><h2>' + r.net + ' words a minute</h2><p>Accuracy <b>' + r.acc + '%</b> · mistakes ' + r.err + ' · raw speed ' + r.gross + ' wpm</p>' +
      '<p>' + (r.net >= 40 ? '<span class="tag good">Above 40 wpm</span> Enough for the PSCA test (30) and the Supreme Court LDC test (40).' : r.net >= 30 ? '<span class="tag good">Above 30 wpm</span> Enough for the PSCA test (30). Aim for 40 for the Supreme Court LDC test.' : '<span class="tag bad">Below 30 wpm</span> Practise 15 minutes a day: accuracy first, then speed.') + '</p>' +
      '<p class="note">Your best: ' + Math.max(best, r.net) + ' wpm (kept in this browser). Speed here counts only correct characters (5 characters = 1 word); the official test may count differently.</p>' +
      '<div class="btns"><button type="button" class="btn red" data-again>Try again</button></div></div>';
    out.querySelector('[data-again]').onclick = function () { psel.value = (+psel.value + 1) % P.length; setup(); ta.focus(); };
  }
  ta.addEventListener('paste', function (e) { e.preventDefault(); });
  ta.addEventListener('drop', function (e) { e.preventDefault(); });
  ta.addEventListener('input', function () {
    if (done) return;
    if (!t0) { t0 = Date.now(); tick = setInterval(function () { var left = Math.max(0, secs - (Date.now() - t0) / 1000), r = score(false);
      st.textContent = Math.floor(left / 60) + ':' + ('0' + Math.floor(left % 60)).slice(-2) + ' left · ' + r.net + ' wpm · accuracy ' + r.acc + '%'; if (left <= 0) finish(); }, 250); }
    paint(); if (ta.value.length >= ref.length) finish();
  });
  tsel.onchange = setup; psel.onchange = setup; box.querySelector('[data-reset]').onclick = function () { setup(); ta.focus(); };
  psel.value = Math.floor(Math.random() * P.length); setup();
  var b = localStorage.getItem('jj_typing_best'); if (b) box.querySelector('.tbest').textContent = 'Your best so far: ' + b + ' wpm.';
})();
</script>"""
tbody = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="job-tests.html">Job tests</a> › Typing speed test</p>
<h1>Typing speed test</h1><p>Many job tests include a typing test: the Punjab Safe Cities Authority asks for at least 30 words a minute, and the Supreme Court's Lower Division Clerk post 40. Type the passage as fast and as accurately as you can; your speed counts only correct characters.</p>
<div class="btns"><a class="btn ghost" href="exams/psca-police-communication-officer-2026.html">PSCA mock test</a><a class="btn ghost" href="supreme-court.html#ldc">Supreme Court LDC</a></div></div></section>
<section class="band"><div class="wrap" style="max-width:900px"><div id="typing" class="eng">
<div class="trow"><label>Time <select class="tmin"><option value="1">1 minute</option><option value="2">2 minutes</option><option value="3">3 minutes</option><option value="5" selected>5 minutes</option></select></label>
<label>Passage <select class="tpass">{''.join(f'<option value="{i}">Passage {i + 1}</option>' for i in range(len(TYPING)))}</select></label><button type="button" class="btn ghost" data-reset>Restart</button></div>
<p class="note tbest"></p><p class="tstat" role="status"></p><div class="tref" aria-hidden="true"></div>
<label class="lbl" for="tin">Type here</label><textarea id="tin" class="big" rows="6" spellcheck="false" autocomplete="off" autocapitalize="off"></textarea><div class="tout"></div>
<div class="prose" style="margin-top:22px"><h2>How to get faster</h2><ul><li>Keep your fingers on the home keys (A S D F and J K L ;) and use all ten fingers.</li><li>Look at the screen, not the keyboard.</li><li>Accuracy first: every mistake costs more time than typing a little slower.</li><li>Practise 15 minutes every day; most people gain 10 to 15 words a minute in a month.</li></ul></div></div></div></section>
<script type="application/json" id="typedata">{json.dumps(TYPING)}</script>{TYPING_JS}
{yt_band()}"""
write('typing-test.html', page('typing-test.html', 'Free Typing Speed Test (WPM) for Job Tests: PSCA, Supreme Court and More | Justujuu',
      'Free online typing speed test in words a minute with accuracy, for job tests such as the PSCA Police Communication Officer (30 wpm) and Supreme Court LDC (40 wpm).', tbody, 'exams'))

# ---------- Supreme Court jobs hub ----------
if SCP:
    ssj = next(x for x in data if x.get('scp'))
    def sct(name): return TOPIC[(SCP_NAME, name)][1]
    def chip(k):
        t = TOPIC[k][1]
        return f'<a href="{t["path"]}">{e(t["name"])}</a>' + (f'<a class="n" href="{t["npath"]}">Notes</a>' if t['npath'] else '')
    COMMON = [S('English for the Judicial Assistant Test'), ('English', 'Vocabulary: Synonyms and Antonyms'), ('English', 'English Grammar'), S('MS Office, Internet and Email'), S('Analytical Reasoning')]
    MGT = S('Management, Ethics, Negotiation and Public Relations')
    GEN = [('General', 'General Knowledge'), ('Current Affairs', 'Political Issues'), ('Islamic Studies', 'Mixed Islamic Studies'), ('Pakistan Studies', 'Pakistan Studies')]
    POSTS = [
        ('ja', 'Judicial Assistant (BPS-16)', 'Law graduates. Approved test: MCQs 70 (law 30; English, analytical reasoning, general knowledge with Islamic and Pakistan Studies, and IT 10 each), written 30 (law questions 20, essay 10), MS Office skill test 20.',
         [S(t['name']) for t in ssj['topics'] if t['post'] == 'ja'], [('Islamic Studies', 'Mixed Islamic Studies'), ('Pakistan Studies', 'Pakistan Studies')], 'supreme-court-judicial-assistant-2026'),
        ('ldc', 'Lower Division Clerk (BPS-11)', 'Matric with an IT diploma or MS Office, typing 40 wpm. Approved test: MCQs 70 (English 20, IT 20, quantitative reasoning 10, Islamic Studies 10, general knowledge, current affairs and Pakistan Studies 10), essay, letter and precis 30, typing test 20.',
         [S('Office Procedure: Filing, Noting and Correspondence')] + COMMON, [('Computer Science and Information Technology', 'Data Processing; MS Word, MS Excel and MS PowerPoint'), ('Computer Science and Information Technology', 'Basic Computer Studies'), ('English Precis and Composition', 'Reading Comprehension'), ('Basic Mathematics', 'Percentages')] + GEN, 'supreme-court-ldc-2026'),
        ('protocol', 'Protocol Assistant (BS-14)', 'Approved test: MCQs 70 (field subjects 30: management, protocol administration, ethics, negotiation, business communication, conflict management and public relations; English, quantitative reasoning, IT and general knowledge 10 each), two letters 20, precis 10.',
         [S('Protocol and Business Communication'), MGT, S('Security, District Administration and Police')] + COMMON, [('Basic Mathematics', 'Percentages')] + GEN, 'supreme-court-protocol-2026'),
        ('jpa', 'Junior Protocol Assistant (BS-11)', 'Approved test: MCQs 80 (field subjects 30, the same as for Protocol Assistant; general knowledge, current affairs, Islamic and Pakistan Studies 20; English, IQ and IT 10 each), letter 10, precis 10.',
         [S('Protocol and Business Communication'), MGT, S('Security, District Administration and Police')] + COMMON, [('Logical and Analytical Reasoning', 'Number series')] + GEN, 'supreme-court-junior-protocol-2026'),
        ('caretaker', 'Caretaker (BS-11)', 'Matric with 3 years\' relevant experience. Approved test: MCQs 80 (field subjects 40: record keeping and office filing, inventory management, management and professional ethics; English, quantitative reasoning, IT and general knowledge 10 each), report 10, letter 10.',
         [S('Record Keeping and Inventory Management'), MGT, S('Office Procedure: Filing, Noting and Correspondence'), S('Caretaker: Duties, Maintenance and Safety')], [S('MS Office, Internet and Email'), ('English', 'English Grammar'), ('Basic Mathematics', 'Percentages')] + GEN, 'supreme-court-caretaker-2026')]
    psec = ''
    for i, (pk, pname, syl, own, more, slug) in enumerate(POSTS):
        psec += (f'<section class="band{"" if i % 2 else " soft"}" id="{pk}"><div class="wrap"><h2>{e(pname)}</h2><p class="note">{e(syl)}</p>'
                 f'<h3>Study notes and practice MCQs</h3><div class="chips">{"".join(chip(k) for k in own)}</div>'
                 + (f'<h3>Also practise</h3><div class="chips">{"".join(chip(k) for k in more)}</div>' if more else '') +
                 f'<div class="btns" style="margin-top:18px"><a class="btn red" href="exams/{slug}.html#testmount">Take the {e(pname.split(" (")[0])} mock test</a><a class="btn ghost" href="english.html">Essay and letter writing</a></div></div></section>')
    body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="job-tests.html">Job tests</a> › Supreme Court jobs</p>
<span class="badge">Last date 10 December 2026</span><h1>Supreme Court of Pakistan Jobs 2026: Free Preparation</h1>
<p>The Supreme Court of Pakistan is recruiting 32 staff through the Education Testing Council (ETC) of HEC. ETC has published the approved test for every post, and preparation here follows it. Choose your post: each has study notes, practice MCQs and a mock test with a topic-wise analysis.</p>
<div class="btns"><a class="btn red" href="#ja">Judicial Assistant</a><a class="btn ghost" href="#ldc">Lower Division Clerk</a><a class="btn ghost" href="#protocol">Protocol Assistant</a><a class="btn ghost" href="#jpa">Junior Protocol Assistant</a><a class="btn ghost" href="#caretaker">Caretaker</a></div></div></section>
{psec}
<section class="band"><div class="wrap prose" style="max-width:1000px"><h2>Posts, eligibility and approved test pattern</h2><div class="facts">{"".join(f'<div class="fact"><span>{e(k)}</span><b>{e(v)}</b></div>' for k, v in SCP_FACTS)}</div>
{SCP_TABLE.replace('../supreme-court.html', '#ja').replace('../english.html', 'english.html').replace('../typing-test.html', 'typing-test.html')}
<p class="note">Source: {e(SCP_SRC)} Always confirm details and apply on the official website, etc.hec.gov.pk.</p></div></section>
{yt_band()}"""
    write('supreme-court.html', page('supreme-court.html', 'Supreme Court of Pakistan Jobs 2026: Syllabus, Notes, MCQs and Mock Tests | Justujuu',
          'Free preparation for the Supreme Court of Pakistan jobs 2026 through ETC-HEC: approved test pattern, study notes, practice MCQs and mock tests for Judicial Assistant, LDC, Protocol Assistant, Junior Protocol Assistant and Caretaker.', body, 'exams'))
    # the earlier combined LDC and Protocol mock is now two mocks: keep its address working
    write('exams/supreme-court-ldc-protocol-2026.html', page('exams/supreme-court-ldc-protocol-2026.html', 'Supreme Court Jobs 2026: LDC and Protocol Mock Tests | Justujuu',
          'The Supreme Court LDC and Protocol mock is now two separate mock tests.',
          '<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../index.html">Home</a> › <a href="../supreme-court.html">Supreme Court jobs</a></p><h1>LDC and Protocol mock tests</h1><p>This mock is now two separate tests, each following its own post\'s syllabus.</p>'
          '<div class="btns"><a class="btn red" href="supreme-court-ldc-2026.html">Lower Division Clerk mock</a><a class="btn red" href="supreme-court-protocol-2026.html">Protocol Assistant mock</a><a class="btn ghost" href="../supreme-court.html">All Supreme Court posts</a></div></div></section>', 'exams'))

# ---------- HAT hub ----------
if HAT:
    sec_html = ''
    for c in HAT['categories']:
        sj = next(x for x in data if x.get('hat') and x['name'] == HAT_SUBJ[c['name']])
        chips = ''.join(f'<a href="{t["path"]}">{e(t["name"])}</a>' for t in sj['topics'])
        sec_html += f'<h3>{e(c["name"])}</h3><div class="chips">{chips}</div>'
    _hat_past_path = next((t['path'] for x in data if x.get('hat') for t in x['topics'] if t['name'].startswith('Past HAT')), '#practice')
    cat_rows = ''.join(f'<tr><td data-l="Category"><b>{e(nm)}</b></td><td data-l="Disciplines">{e(disc)}</td><td class="num" data-l="Verbal">{v}%</td><td class="num" data-l="Analytical">{a}%</td><td class="num" data-l="Quantitative">{q}%</td><td data-l="Mock"><a class="btn red" style="min-height:38px;padding:6px 14px" href="exams/hec-{slug}.html#testmount">{e(nm)} mock</a></td></tr>' for slug, nm, disc, v, a, q in HAT_CATS)
    body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="hec-tests.html">LAW-GAT, LAT and HAT</a> › HAT</p>
<h1>HAT: HEC Higher Education Aptitude Test</h1><p>Free preparation for the HAT that HEC's Education Testing Council holds for admission to MS/MPhil programmes and for HEC scholarships: practice MCQs for verbal, analytical and quantitative reasoning, with a full 100-question mock for each of the five HAT categories.</p>
<div class="btns"><a class="btn red" href="#categories">Choose your category</a><a class="btn ghost" href="#practice">Practise by section</a></div></div></section>
<section class="band"><div class="wrap"><div class="facts">
<div class="fact"><span>Last test</span><b>Sunday 13 December 2026</b></div><div class="fact"><span>Next test</span><b>Sunday 7 February 2027 (apply by 15 January)</b></div>
<div class="fact"><span>Last result</span><b>31 December 2026 (expected)</b></div><div class="fact"><span>Test</span><b>100 MCQs, 120 minutes</b></div>
<div class="fact"><span>Qualifying score</span><b>50 out of 100</b></div><div class="fact"><span>Score valid for</span><b>Two years</b></div></div>
<p class="note">HAT tests in 2027 (tentative): 7 February, 11 April, 25 July, 17 October and 12 December. The last test was on 13 December 2026 (result due 31 December). Registration is online on <a href="https://etc.hec.gov.pk/" target="_blank" rel="noopener">etc.hec.gov.pk</a>; <a href="hec-tests.html#etc2027">full ETC calendar 2027</a>.</p></div></section>
<section class="band soft" id="categories"><div class="wrap"><h2>The five HAT categories</h2><p class="note">Choose the category that matches your 16-year degree and the university's requirement. Once chosen at registration, it cannot be changed.</p>
<table class="stack"><thead><tr><th>Category</th><th>Disciplines</th><th class="num">Verbal</th><th class="num">Analytical</th><th class="num">Quantitative</th><th>Mock test</th></tr></thead><tbody>{cat_rows}</tbody></table></div></section>
<section class="band" id="dec2026"><div class="wrap"><h2>Questions from the 13 December 2026 HAT</h2><p class="note">Quantitative questions recalled from the last paper, with worked answers in our words. Not an official HEC/ETC key.</p><div class="btns"><a class="btn red" href="{_hat_past_path}">Attempt the 13 December 2026 questions</a></div></div></section>
<section class="band" id="practice"><div class="wrap"><h2>Practise by section</h2><p class="note">{e(HAT_NOTE)}</p>{sec_html}</div></section>
<section class="band soft"><div class="wrap prose" style="max-width:900px"><h2>How to prepare</h2><ul>
<li><b>Pace:</b> 100 questions in 120 minutes is about 72 seconds a question. Skip anything that takes too long and come back to it.</li>
<li><b>Verbal:</b> learn a few new words a day (synonyms, antonyms, analogies); for sentence completion, check prepositions, tenses and verb forms; for passages, read the questions first.</li>
<li><b>Analytical:</b> for ordering puzzles, draw six slots and fill the fixed rules first; for arguments, ask what would make the claim false (weaken) or rule out other causes (strengthen).</li>
<li><b>Quantitative:</b> revise percentages, profit and loss, simple interest, speed, progressions, areas and volumes, logarithms, simple equations and complex numbers.</li>
<li>Take one full mock a week in your category and read the topic-wise analysis at the end.</li></ul></div></section>
{yt_band()}"""
    write('hat.html', page('hat.html', 'HAT Preparation: HEC Higher Education Aptitude Test MCQs and Mock Tests | Justujuu',
          'Free HEC HAT preparation: verbal, analytical and quantitative reasoning practice MCQs and a 100-question mock for each HAT category (HAT-I, II, III, IV and General). Next HAT: Sunday 7 February 2027 (apply by 15 January).', body, 'exams'))

# ---------- LAT hub ----------
if LAT:
    lsj = next(x for x in data if x.get('lat'))
    LPARTS = [('English', 20, 'English', [('English', 'Vocabulary: Synonyms and Antonyms'), ('English', 'English Grammar'), ('English', 'Grammar, Usage, Vocabulary, Idioms and Analogies')], 'Synonyms, antonyms, prepositions, spelling and one-word substitutes come up in every sitting.'),
              ('General Knowledge', 20, 'General Knowledge', [('General', 'General Knowledge'), ('Geography', 'Geography'), ('Everyday Science', 'Everyday Science'), ('International Organizations', 'United Nations (UN)')], 'Capitals and currencies, the UN and other organisations, science basics, sports and "firsts".'),
              ('Pakistan Studies', 10, 'Pakistan Studies', [('Pakistan Studies', 'Pakistan Studies'), ('Pakistan Studies', 'Quaid-e-Azam Muhammad Ali Jinnah'), ('Pakistan Studies', 'Allama Muhammad Iqbal')], 'Constitutional history, rivers and dams, parks and lakes, the Indus Waters Treaty and key personalities.'),
              ('Islamiat', 10, 'Islamic Studies', [('Islamic Studies', 'Quran, Hadith, Seerah, Khulafa-e-Rashideen, Pillars, Beliefs and History'), ('Islamic Studies', 'Mixed Islamic Studies')], 'Compilation of the Quran, the Prophets and their families, names of Allah, Hajj and Zakat.'),
              ('Urdu', 10, 'Urdu', [('Urdu', 'Correct Usage, Grammar, Idioms, Proverbs and Literature'), ('Urdu', 'Mixed Urdu')], 'Mostly meanings and synonyms of Urdu words (ہم معنی الفاظ).'),
              ('Mathematics', 5, 'Mathematics', [('Basic Mathematics', 'Arithmetic, Algebra, Geometry, Averages, Ratios, Percentages, Sets, Equations, Areas, Matrices and Sequences'), ('Basic Mathematics', 'Number System, HCF and LCM'), ('Basic Mathematics', 'Basic Statistics')], 'Percentages, profit, speed, LCM, area, simple equations and the median.')]
    def lchip(k):
        t = TOPIC[k][1]
        return f'<a href="{t["path"]}">{e(t["name"])}</a>'
    prow = ''.join(f'<tr><td data-l="Part"><b>{e(n)}</b><br><span class="note">{e(tip)}</span></td><td class="num" data-l="MCQs">{m}</td><td data-l="Practise"><div class="chips">'
                   f'<a href="#lat-{slugify(a)}"><b>Recalled 2026 questions</b></a>{"".join(lchip(k) for k in more)}</div></td></tr>' for n, m, a, more, tip in LPARTS)
    topics_reported = ', '.join(LAT.get('essay_topics') or [])
    LAREA = {'Islamic Studies': 'Islamiat'}
    # audit J18: the recalled questions here carry the same explanation as their copy in the LAT Past Questions topics
    _lat_ex = {}
    for _sj in data:
        if _sj['name'] == 'LAT Past Questions':
            for _t in _sj['topics']:
                for _q in _t['qs']:
                    if _q.get('ex'): _lat_ex[(_q['q'], str(_q['o'][_q['a']]))] = _q['ex']; _lat_ex.setdefault(('', str(_q['o'][_q['a']]), _q['q'][:30]), _q['ex'])
    qhtml, qn = '', 0
    for a in LAT['areas']:
        ur = ' lang="ur" dir="rtl"' if a['area'] == 'Urdu' else ''
        qhtml += f'<h3 class="latpart" id="lat-{slugify(a["area"])}">{e(LAREA.get(a["area"], a["area"]))}</h3>'
        for q in a['qs']:
            qn += 1
            opts = ''.join(f'<button type="button" class="opt{" key" if j == q["a"] else ""}" data-i="{j}"><span class="bub">{"ABCDE"[j]}</span><span dir="auto">{e(o)}</span></button>' for j, o in enumerate(q['o']))
            _x = q.get('ex') or _lat_ex.get((q['q'], str(q['o'][q['a']]))) or _lat_ex.get(('', str(q['o'][q['a']]), q['q'][:30]), '')
            qhtml += (f'<article class="mcq" id="q{qn}" data-a="{q["a"]}"{ur}{f" data-ex={chr(34)}{e(_x)}{chr(34)}" if _x else ""}><div class="qn"><span class="no">{qn}.</span><span dir="auto">{e(q["q"])}</span></div><p class="src">{e(q["src"])}</p>'
                      f'<div class="opts">{opts}</div><p class="ans" dir="auto">Answer: {"ABCDE"[q["a"]]}) {e(q["o"][q["a"]])}{f"<span class={chr(34)}exw{chr(34)}>Explanation: {e(_x)}</span>" if _x else ""}</p></article>')
    qjump = ''.join(f'<a href="#lat-{slugify(a["area"])}">{e(LAREA.get(a["area"], a["area"]))}</a>' for a in LAT['areas'])
    # more practice for each part, drawn from the site's question bank (fixed selection, so the page stays the same between builds)
    BANKSEL = [('English', [(('English', 'Vocabulary: Synonyms and Antonyms'), 15), (('English', 'English Grammar'), 15), (('English', 'Grammar, Usage, Vocabulary, Idioms and Analogies'), 10)]),
               ('General Knowledge', [(('General', 'General Knowledge'), 15), (('Geography', 'Geography'), 10), (('Everyday Science', 'Everyday Science'), 10), (('International Organizations', 'United Nations (UN)'), 5)]),
               ('Pakistan Studies', [(('Pakistan Studies', 'Pakistan Studies'), 14), (('Pakistan Studies', 'Quaid-e-Azam Muhammad Ali Jinnah'), 3), (('Pakistan Studies', 'Allama Muhammad Iqbal'), 3)]),
               ('Islamiat', [(('Islamic Studies', 'Quran, Hadith, Seerah, Khulafa-e-Rashideen, Pillars, Beliefs and History'), 14), (('Islamic Studies', 'Mixed Islamic Studies'), 6)]),
               ('Urdu', [(('Urdu', 'Correct Usage, Grammar, Idioms, Proverbs and Literature'), 14), (('Urdu', 'Mixed Urdu'), 6)]),
               ('Mathematics', [(('Basic Mathematics', 'Arithmetic, Algebra, Geometry, Averages, Ratios, Percentages, Sets, Equations, Areas, Matrices and Sequences'), 5), (('Basic Mathematics', 'Number System, HCF and LCM'), 3), (('Basic Mathematics', 'Basic Statistics'), 2)])]
    bhtml, bn = '<h2 class="latpart" id="lat-bank" style="margin-top:34px">More practice from the Justujuu question bank</h2><p class="note">Questions from our own bank for each part of the LAT. These are practice questions, not past papers.</p>', 0
    for part, picks in BANKSEL:
        ur = ' lang="ur" dir="rtl"' if part == 'Urdu' else ''
        bhtml += f'<h3 class="latpart" id="bank-{slugify(part)}">{e(part)}</h3>'
        for k, n in picks:
            t = TOPIC[k][1]
            cand = [q for q in t['qs'] if not q.get('img')]
            for q in random.Random('lat-' + k[1]).sample(cand, min(n, len(cand))):
                bn += 1
                opts = ''.join(f'<button type="button" class="opt{" key" if j == q["a"] else ""}" data-i="{j}"><span class="bub">{"ABCDE"[j]}</span><span dir="auto">{e(o)}</span></button>' for j, o in enumerate(q['o']))
                exw = f'<span class="exw">Explanation: {e(q["ex"])}</span>' if q.get('ex') else ''
                bhtml += (f'<article class="mcq" id="b{bn}" data-a="{q["a"]}"{ur}{f" data-ex={chr(34)}{e(q[chr(101)+chr(120)])}{chr(34)}" if q.get("ex") else ""}><div class="qn"><span class="no">{bn}.</span><span dir="auto">{e(q["q"])}</span></div>'
                          f'<div class="opts">{opts}</div><p class="ans" dir="auto">Answer: {"ABCDE"[q["a"]]}) {e(q["o"][q["a"]])}{exw}</p></article>')
        bhtml += '<p class="more">More ' + e(part) + ' practice: ' + ', '.join(f'<a href="{TOPIC[k][1]["path"]}">{e(TOPIC[k][1]["name"])}</a>' for k, n in picks) + '</p>'
    bjump = ''.join(f'<a href="#bank-{slugify(p_)}">{e(p_)}</a>' for p_, _ in BANKSEL)
    body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="hec-tests.html">LAW-GAT, LAT and HAT</a> › LAT</p>
<h1>LAT: HEC Law Admission Test</h1><p>Free preparation for the Law Admission Test that HEC's Education Testing Council holds for admission to the LLB degree programme: every part of the test, questions recalled from all five 2026 sittings, a full mock test, and a guide to the essay and personal statement.</p>
<div class="btns"><a class="btn red" href="exams/hec-lat.html#testmount">Take the full mock test</a><a class="btn ghost" href="#practice">Recalled 2026 questions</a><a class="btn ghost" href="#part2">Essay and personal statement</a></div></div></section>
<section class="band"><div class="wrap"><div class="facts">
<div class="fact"><span>Eligibility</span><b>12 years of education, any discipline</b></div><div class="fact"><span>Part I</span><b>75 MCQs, 100 minutes</b></div>
<div class="fact"><span>Part II</span><b>Essay 15 + personal statement 10, 40 minutes</b></div><div class="fact"><span>Pass mark</span><b>50 out of 100</b></div>
<div class="fact"><span>Last test</span><b>15 November 2026; result announced 7 December 2026 (etc.hec.gov.pk)</b></div><div class="fact"><span>Next test</span><b>Sunday 31 January 2027 (tentative)</b></div><div class="fact"><span>Apply by</span><b>Monday 28 December 2026, online on etc.hec.gov.pk</b></div></div>
<p class="note">Test pattern from HEC's Content Weightages for the LAT. ETC holds the LAT several times a year; check <a href="https://etc.hec.gov.pk/" target="_blank" rel="noopener">etc.hec.gov.pk</a> for registration and dates.</p></div></section>
<section class="band soft"><div class="wrap"><h2>Part I: 75 MCQs, part by part</h2>
<table class="stack"><thead><tr><th>Part</th><th class="num">MCQs</th><th>Practise</th></tr></thead><tbody>{prow}</tbody></table>
<p class="note" style="margin-top:14px">{e(LAT_NOTE)}</p></div></section>
<section class="band" id="practice"><div class="wrap" style="max-width:860px"><h2>Practise LAT questions</h2><p class="note">Tap an option to check your answer. First come the questions recalled from all five 2026 sittings (the sitting is shown under each), then more practice for every part from our question bank.</p>
<p class="note" style="margin:10px 0 4px"><b>Recalled 2026 questions:</b></p><div class="chips">{qjump}</div>
<p class="note" style="margin:10px 0 4px"><b>More practice from our question bank:</b></p><div class="chips" style="margin-bottom:16px">{bjump}</div>
<div class="tools"><span class="score" id="pscore" aria-live="polite"></span><span class="btns"><button type="button" class="btn ghost" id="revealAll" aria-pressed="false" style="min-height:40px;padding:6px 14px">Show all answers</button><button type="button" class="btn ghost" id="resetPractice" style="min-height:40px;padding:6px 14px">Reset</button></span></div>
<div id="qlist" class="qlist">{qhtml}{bhtml}</div>
<div class="btns" style="margin-top:20px"><a class="btn red" href="exams/hec-lat.html#testmount">Now take the full mock test</a></div></div></section>
<section class="band" id="part2"><div class="wrap prose" style="max-width:900px"><h2>Part II: essay and personal statement (40 minutes)</h2>
<p>You choose one of three essay topics and write it in English or Urdu (15 marks), then write a personal statement in English or Urdu (10 marks). Plan your time: about 25 minutes for the essay and 15 for the statement.</p>
<h3>The essay (15 marks)</h3><ul>
<li><b>Choose the topic you can argue best,</b> not the one that sounds grand. Decide your position in one sentence before you write.</li>
<li><b>Structure:</b> an introduction ending in a clear thesis; two or three body paragraphs, each with one point, a reason and an example (from Pakistan where you can); a short conclusion that returns to the thesis.</li>
<li><b>Length:</b> about 300 to 400 words is enough in 25 minutes. Clear, correct sentences earn more than long, careless ones.</li>
<li><b>Topics reported from the November 2026 sitting:</b> {e(topics_reported)}. Practise one essay a week on topics like these.</li></ul>
<h3>The personal statement (10 marks)</h3><p>A short piece (about 200 to 250 words) about you and why you want to study law. A simple plan:</p><ol>
<li><b>Opening:</b> a moment or experience that drew you to law (a case in the news, an injustice you saw, a debate you took part in).</li>
<li><b>Why law:</b> what you hope to learn and the kind of lawyer, judge or public servant you want to become.</li>
<li><b>What you bring:</b> two or three qualities with brief proof: reading, debating, leadership, hard work, community service.</li>
<li><b>Closing:</b> your goal and how this degree leads to it.</li></ol>
<p class="note">Be honest and specific, write in the first person, avoid clichés such as "since childhood I dreamed", and check spelling and grammar. Write in the language you write best.</p>
<h3>Practise your writing</h3><p>Use the <a href="english/building-paragraphs.html">Building paragraphs</a> and <a href="english/writing-clear-sentences.html">Writing clear sentences</a> lessons, and send a paragraph or short essay to the <a href="english/essay-examiner.html">Essay examiner</a> for feedback (choose "One paragraph" or "Thesis or introduction").</p></div></section>
{yt_band()}"""
    write('lat.html', page('lat.html', 'LAT Preparation 2027: HEC Law Admission Test MCQs, Past Questions and Mock Test | Justujuu',
          'Free HEC LAT preparation: questions recalled from all five 2026 LAT sittings, practice MCQs for every part (English, general knowledge, Pakistan Studies, Islamiat, Urdu, mathematics), a 75-question mock test and a guide to the essay and personal statement.', body, 'gat'))

# ---------- LAW-GAT tab ----------
if GAT:
    gsj = next(x for x in data if x.get('gat'))
    W = dict(zip([t['name'] for t in GAT['topics']], [5, 10, 5, 5, 5, 20, 10, 10, 20, 10]))
    GROUPS = [('Constitution (20 MCQs)', gsj['topics'][0:3]), ('Jurisprudence (10 MCQs)', gsj['topics'][3:5]), ('Civil Procedure Code (20 MCQs)', gsj['topics'][5:6]),
              ('Criminal Law (20 MCQs)', gsj['topics'][6:8]), ('Law of Evidence (20 MCQs)', gsj['topics'][8:9]), ('Professional Ethics (10 MCQs)', gsj['topics'][9:10])]
    def grow(t):
        nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{t["npath"]}">Notes</a>' if t.get('npath') else ''
        return (f'<div class="topic"><a class="t" href="{t["path"]}">{e(t["name"])}</a><span class="n">{W.get(t["name"], "")} in the test</span>{nb}'
                f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{t["path"]}#testmount">Test</a></div>')
    past_t = gsj['topics'][-1]
    cases_t = gsj['topics'][0]
    case_links = ''.join(
        (f'<li><a href="notes/constitutional-cases/{slug}.html">{e(n)}</a> <span class="note">{e(c)}</span></li>' if slug else f'<li><a href="{cases_t["npath"]}">{e(n)}</a> <span class="note">{e(c)}</span></li>')
        for n, c, slug, code in GAT_CASES)
    body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="hec-tests.html">LAW-GAT, LAT and HAT</a> › LAW-GAT</p>
<p class="note">Seeking admission to LLB? See the <a href="lat.html"><b>LAT (Law Admission Test) preparation</b></a>.</p>
<h1>LAW-GAT: Law Graduate Assessment Test</h1>
<p>Free, complete preparation for HEC's LAW-GAT, which law graduates must pass before seeking enrolment with the Bar as advocates: study notes for every unit of the HEC syllabus, practice MCQs with legal references, past LAW-GAT questions, and a full 100-question mock test with a syllabus-wise analysis.</p>
<div class="btns"><a class="btn red" href="exams/hec-law-gat.html">Take the full mock test</a><a class="btn ghost" href="{past_t["path"]}">Past LAW-GAT questions</a><a class="btn ghost" href="{cases_t["npath"]}">Start with the leading cases</a></div></div></section>
<section class="band"><div class="wrap"><div class="facts">
<div class="fact"><span>Last test</span><b>Sunday 20 December 2026</b></div><div class="fact"><span>Next test</span><b>Sunday 28 March 2027 (apply by 1 March)</b></div>
<div class="fact"><span>Last result</span><b>31 December 2026</b></div><div class="fact"><span>Test</span><b>100 MCQs, HEC syllabus</b></div>
<div class="fact"><span>Qualifying score</span><b>50 out of 100</b></div><div class="fact"><span>Score valid for</span><b>Two years</b></div></div>
<p class="note">LAW-GAT tests in 2027 (tentative, ETC Test Calendar 2027): 28 March (apply by 1 March), 11 July, 12 September and 21 November. The last test was on 20 December 2026 (result 31 December). <a href="hec-tests.html#etc2027">Full ETC calendar 2027</a>; check <a href="https://www.hec.gov.pk/" target="_blank" rel="noopener">hec.gov.pk</a> for each announcement.</p></div></section>
{''.join(f'<section class="band{" soft" if i % 2 == 0 else ""}"><div class="wrap"><h2>{e(g)}</h2>{"".join(grow(t) for t in ts)}</div></section>' for i, (g, ts) in enumerate(GROUPS))}
<section class="band"><div class="wrap"><h2>The eight prescribed constitutional cases</h2><p class="note">The HEC syllabus prescribes eight landmark cases. Six are covered in full in the Leading Constitutional Cases notes on this site; the other two are summarised in the LAW-GAT case notes.</p><ol class="caselist">{case_links}</ol>
<div class="btns"><a class="btn" href="{cases_t["path"]}">Leading cases MCQs</a><a class="btn ghost" href="notes/constitutional-cases.html">All 18 leading cases</a></div></div></section>
<section class="band soft"><div class="wrap"><h2>Past LAW-GAT questions (2018 to 2026)</h2><p class="note">{e(GAT_PAST_NOTE)}</p><div class="btns"><a class="btn red" href="{past_t["path"]}#testmount">Attempt as a test</a><a class="btn ghost" href="{past_t["path"]}#practice">Practise</a></div></div></section>
<section class="band"><div class="wrap"><p class="note">The practice MCQs and notes follow the HEC syllabus. They are written for practice and are not official HEC questions. Laws change: the notes use the Constitution as amended up to the Twenty-seventh Amendment (2025). Check the current text of the law before relying on it.</p></div></section>
{yt_band()}"""
    write('law-gat.html', page('law-gat.html', 'LAW-GAT Preparation: Notes, MCQs, Past Questions and Mock Test | Justujuu',
          'Free HEC LAW-GAT preparation: study notes on the full syllabus (Constitution, jurisprudence, CPC, PPC, CrPC, evidence, ethics), practice MCQs with legal references, past LAW-GAT questions and a 100-question mock test.', body, 'gat'))

# ---------- feedback ----------
FEEDBACK_ALL = json.load(open(os.path.join(os.path.dirname(SRC_JSON), 'feedback.json'), encoding='utf-8')) if os.path.exists(os.path.join(os.path.dirname(SRC_JSON), 'feedback.json')) else []
fb_all = ''.join(f'<figure class="fbq"><blockquote>{e(f["text"])}</blockquote><figcaption>{e(f.get("name") or "A student")}{(" · " + e(f["where"])) if f.get("where") else ""}</figcaption></figure>' for f in FEEDBACK_ALL if f.get('approved'))
# ---------- Justujuu Community (owner, 29 Dec 2026): community_page.py; public pages come from netlify/functions/community.mjs ----------
import community_page
community_page.write_all(page, write, SRC, os.path.join(OUT, 'netlify', 'lib'), DOMAIN, _ASSET_V, _FC_INLINE)
# ---------- Ask Justujuu (owner, 16 Dec 2026): students ask, the team approves and answers (Firestore; code in app.js, rules in firestore.rules) ----------
_QA_CATS = [('pms', 'PMS'), ('css', 'CSS'), ('jobs', 'Job tests and commissions'), ('hec', 'LAW-GAT, LAT and HAT'), ('study', 'Subjects and preparation'), ('career', 'Career guidance'), ('other', 'Other')]
write('ask.html', page('ask.html', 'Ask Justujuu: Questions and Answers on CSS, PMS, Job Tests and Careers | Justujuu',
  'Ask the Justujuu team any question about CSS, PMS, PPSC, FPSC and other competitive exams, your preparation or your career. Free answers, shown on the site.', f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › Ask a question</p>
<h1>🙋 Ask Justujuu</h1><p>Ask any question about competitive exams (CSS, PMS, PPSC, FPSC, provincial commissions, NTS, ETC, LAW-GAT, LAT and others), a subject or an MCQ, how to prepare, or your career. The Justujuu team checks every question; approved questions appear on this page with the answer under them.</p>
<p lang="ur" style="font-family:'Noto Nastaliq Urdu',serif;line-height:2.2">{ASK_UR}</p></div></section>
<section class="band"><div class="wrap" style="max-width:820px">
<div id="askstate"></div>
<form id="askform" class="askform card" style="padding:18px">
<div id="askabout"></div>
<label>Your question<textarea name="q" rows="5" maxlength="1500" dir="auto" required placeholder="For example: How should I prepare Pakistan Affairs for CSS in two months? / Which books are best for PMS Paper II?"></textarea><small id="qcount" class="note"></small></label>
<label>Group<select name="cat">{''.join(f'<option value="{k}">{v}</option>' for k, v in _QA_CATS)}</select></label>
<label>Name to show (first name is enough)<input name="name" maxlength="40" autocomplete="given-name"></label>
<label class="chkline"><input type="checkbox" name="notify" checked> Email me when my question is answered <small>(to the address you signed in with; one email per question, nothing else)</small></label>
<p class="note" style="margin:0 0 12px">Questions and answers are public. Please do not write phone numbers, emails or links. Questions about other people, adverts or off-topic posts are not published. You can ask five questions a day.</p>
<button class="btn red" type="submit">Send my question</button>
</form>
<div id="askmsg"></div>
<div id="mine"></div>
</div></section>
<section class="band soft" id="qaall"><div class="wrap" style="max-width:820px"><h2>Questions and answers</h2>
<div class="qachips" id="qachips"><button type="button" data-cat="" aria-pressed="true">All</button>{''.join(f'<button type="button" data-cat="{k}" aria-pressed="false">{v}</button>' for k, v in _QA_CATS)}</div>
<div id="allqa"><p class="note">Loading…</p></div>
</div></section>
<div id="askmount" hidden></div>""", 'ask'))
write('answer-desk.html', page('answer-desk.html', 'Answer desk | Justujuu', 'For the Justujuu team: approve and answer students’ questions.',
  """<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="ask.html">Ask a question</a> › Answer desk</p><h1>Answer desk</h1>
<p>For the Justujuu team. New questions wait here until you approve them. <b>Approve and publish</b> puts a question on the site (with your answer, if you have written one; otherwise it shows “Answer coming soon”). Edit spelling before you publish if needed.</p></div></section>
<section class="band"><div class="wrap" style="max-width:900px"><div id="deskmount"><p class="note">Loading…</p></div></div></section>""", 'ask', head_extra='<meta name="robots" content="noindex">'))

write('feedback.html', page('feedback.html', 'Feedback | Justujuu', 'Tell Justujuu what helps and what should improve. Approved feedback from students appears on this page.', f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › Feedback</p>
<h1>Your feedback</h1><p>Justujuu is free and built for students. Tell us what helps you, what is missing and what should improve: a subject, a mistake in an answer, a new exam, anything.</p></div></section>
{f'<section class="band"><div class="wrap"><h2>What students say</h2><div class="fbgrid">{fb_all}</div></div></section>' if fb_all else ''}
<section class="band soft" id="feedback"><div class="wrap" style="max-width:820px"><h2>Send us your feedback</h2><p class="note">Feedback is read first; it appears on this site only after it is approved.</p>
<form name="feedback" method="POST" data-netlify="true" netlify-honeypot="bot-field" class="fbform" action="feedback.html">
<input type="hidden" name="form-name" value="feedback"><input type="hidden" name="page" value="site">
<p hidden><label>Leave this empty <input name="bot-field"></label></p>
<label>What is this about?<select name="kind" id="fbkind"><option value="feedback">Feedback about the site</option><option value="privacy">Privacy or account request (private, never published)</option></select></label>
<label>Your name (optional)<input type="text" name="name" maxlength="60" autocomplete="name"></label>
<label>Which part of the site?<select name="section"><option value="">Choose</option><option>MCQs and tests</option><option>Past papers</option><option>Study notes</option><option>CSS English</option><option>Law and LAW-GAT</option><option>Exams and announcements</option><option>Something else</option></select></label>
<label>How useful is Justujuu for you?<select name="rating"><option value="">Choose</option><option>5: Excellent</option><option>4: Good</option><option>3: Fair</option><option>2: Needs work</option><option>1: Poor</option></select></label>
<label>Your feedback<textarea name="message" rows="5" maxlength="2000" required></textarea></label>
<label class="chk" id="fbpub"><input type="checkbox" name="may_publish" value="yes"> You may show my feedback on the site (after approval)</label>
<p class="note" id="fbpriv" hidden>Privacy and account requests are read only by the site owner and are never published. To delete your account yourself, log in and use <b>Delete my account</b> on <a href="account.html">My results</a>.</p>
<div class="btns"><button type="submit" class="btn red">Send feedback</button></div><p class="fbmsg note" role="status"></p></form></div></section>
<script>(function(){{var k=document.getElementById('fbkind');if(!k)return;var f=k.form,p=document.getElementById('fbpub'),n=document.getElementById('fbpriv');function u(){{var pr=k.value==='privacy';p.hidden=pr;n.hidden=!pr;if(pr)f.may_publish.checked=false;}}k.addEventListener('change',u);if(location.hash==='#private'){{k.value='privacy';u();}}}})();</script>
<script>document.querySelectorAll('form.fbform').forEach(f=>f.addEventListener('submit',async ev=>{{ev.preventDefault();const m=f.querySelector('.fbmsg'),b=f.querySelector('button[type=submit]');if(!f.message.value.trim()){{m.textContent='Please write your feedback first.';return}}b.disabled=true;m.textContent='Sending…';try{{const r=await fetch('/',{{method:'POST',headers:{{'Content-Type':'application/x-www-form-urlencoded'}},body:new URLSearchParams(new FormData(f)).toString()}});if(!r.ok)throw 0;f.reset();m.textContent='Thank you! Your feedback has been sent. If you allowed it, it may appear here after approval.'}}catch(e){{m.textContent='Sorry, your feedback could not be sent just now. Please try again later.'}}b.disabled=false}}));</script>
<section class="band" id="report-help"><div class="wrap" style="max-width:820px"><h2>Found a mistake in a question?</h2><p>Every question on Justujuu has a <b>⚑ Report a mistake</b> button under it. Tap it, say what is wrong (a source helps), and send. We check each report against a source and correct the question.</p></div></section>
<form name="report" data-netlify="true" netlify-honeypot="bot-field" hidden><input name="question"><input name="options"><input name="answer"><input name="page"><input name="topic"><textarea name="problem"></textarea><input name="name"><input name="bot-field"></form>
{yt_band()}""", 'feedback'))

# ---------- My revision (retention): daily challenge, mistakes bank, saved questions (revise.js) ----------
write('revision.html', page('revision.html', 'My revision: daily challenge, mistakes and saved questions | Justujuu',
      'A free daily PMS GK challenge, your saved questions and the questions you got wrong, brought back for revision after 1, 3, 7 and 14 days.',
      """<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › My revision</p>
<h1>My revision</h1><p>Three ways to make your practice stick: a daily challenge, a mistakes bank that brings back what you got wrong, and the questions you saved.</p></div></section>
<section class="band soft"><div class="wrap"><div id="revmount"><p class="note">Loading…</p></div></div></section>""", 'revision'))


# ---------- CSS at a glance ----------
def tbl(head, rows, cls='stack'):
    th = ''.join(f'<th{" class=num" if i and h in ("Marks", "Marks allowed", "Passing marks") else ""}>{e(h)}</th>' for i, h in enumerate(head))
    lab = [e(re.sub(r'<[^>]+>', '', h)) for h in head]   # mobile: each cell shows its column name (.stack td::before)
    tr = ''.join('<tr>' + ''.join(f'<td data-l="{lab[i] if i < len(lab) else ""}">{c}</td>' for i, c in enumerate(r)) + '</tr>' for r in rows)
    return f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'
CSS_BASIC = [('Conducting authority', 'FPSC'), ('Qualification', 'Bachelor degree, second division or grade C (exceptions below)'), ('Age', '21–30 years'), ('Age relaxation', '2 years for specified categories'),
             ('Maximum attempts', '3'), ('Cut-off date', '31 December of preceding year'), ('Nationality', 'Pakistani, or nationality from Jammu and Kashmir'), ('Appointment', 'BS-17')]
css_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › At a glance</p>
<h1>CSS Examination: At a Glance</h1><p>Everything about the Central Superior Services exam on one page: eligibility, stages, papers, passing marks, groups and merit.</p>
<div class="btns"><a class="btn red" href="css-written.html">CSS 2027 date sheet and plan</a><a class="btn ghost" href="css-syllabus.html">Full CSS syllabus</a><a class="btn ghost" href="css-past-papers.html">CSS past papers</a></div>
<div class="chips" style="margin-top:14px"><a href="#basic">Requirements</a><a href="#stages">Stages</a><a href="#mpt">MPT</a><a href="#written">Written exam</a><a href="#passing">Passing marks</a><a href="#groups">Groups</a><a href="#facts">Other facts</a></div></div></section>
<section class="band" id="basic"><div class="wrap prose" style="max-width:1000px"><h2>1. Basic requirements</h2><div class="facts">{"".join(f'<div class="fact"><span>{e(k)}</span><b>{e(v)}</b></div>' for k, v in CSS_BASIC)}</div>
<div class="sumbox" style="margin-top:14px"><p><b>Exceptions in the rules (FPSC CSS Competitive Examination Rules 2019, Rules 8 to 10):</b></p><ul>
<li><b>Degree:</b> a third division or grade D bachelor's degree is accepted if you hold a higher division or grade in a master's degree (Rule 8(3)). A foreign degree needs an HEC equivalence certificate (Rule 8(1)). If your degree is not yet issued by the cut-off date, a certificate from your university that you passed by that date is accepted, and the degree must be produced before the final result (Rule 8(2)).</li>
<li><b>Nationality:</b> a citizen of Pakistan, or a person who derives nationality from the State of Jammu and Kashmir (Rule 9(1)), with a certificate from the Kashmir Affairs side as Rule 10(2) requires. A candidate married to a foreign national needs the Federal Government's prior permission (Rule 9(2)).</li>
<li><b>Domicile:</b> a domicile certificate is required; candidates from Azad Kashmir must send their domicile and permanent residence certificates with the application, not later (Rule 10).</li></ul>
<p class="note">Read the rules themselves before you apply: <a href="https://fpsc.gov.pk/assets/media/2024-08-23-11-18-12-Final_Approved_Rules_CE-2019_and_onwards.pdf" target="_blank" rel="noopener">CSS Competitive Examination Rules 2019 (FPSC, PDF)</a>.</p></div></div></section>
<section class="band soft" id="stages"><div class="wrap prose"><h2>2. Examination stages</h2>
<ol class="steps"><li>MPT (screening test)</li><li>Written examination</li><li>Medical examination</li><li>Psychological assessment</li><li>Viva voce (interview)</li><li>Allocation</li></ol></div></section>
<section class="band" id="mpt"><div class="wrap prose"><h2>3. MPT (screening test)</h2>
{tbl(["Subject", "Marks"], [["English", "50"], ["Urdu", "20"], ["Islamic Studies / Civics and Ethics", "20"], ["General Abilities", "60"], ["General Knowledge", "50"], ["<b>Total</b>", "<b>200</b>"]])}
<ul><li>Duration: 200 minutes</li><li>Passing marks: 66 (33%)</li><li>No negative marking</li><li>Not counted as a CSS attempt</li><li>Marks excluded from final merit</li></ul>
<div class="btns"><a class="btn" href="mcqs.html">Practise MCQs for the MPT</a></div></div></section>
<section class="band soft" id="written"><div class="wrap prose" style="max-width:1000px"><h2>4. Written examination (1,200 marks)</h2>
<h3>Compulsory subjects (600 marks)</h3>
{tbl(["Subject", "Marks"], [['<a href="english.html">English Essay</a>', "100"], ['<a href="english.html">English Precis and Composition</a>', "100"], ['<a href="general-science-ability.html">General Science and Ability</a>' if GSA else "General Science and Ability", "100"], ['<a href="css-current-affairs.html">Current Affairs</a>' if CSCA else "Current Affairs", "100"], ['<a href="pakistan-affairs.html">Pakistan Affairs</a>' if PAF else 'Pakistan Affairs', "100"], ["Islamic Studies / Comparative Study of Major Religions", "100"]])}
<h3 style="margin-top:24px">Optional subjects (600 marks)</h3>
{tbl(["Group", "Subjects", "Marks allowed"], [["I", _cslk("accountancy-auditing-css.html", "Accountancy") + ", " + ('<a href="economics-css.html">Economics</a>' if ECN else "Economics") + ", " + _cslk("computer-science-css.html", "Computer Science") + ", " + ('<a href="political-science.html">Political Science</a>' if POLSCI else "Political Science") + ", " + ('<a href="international-relations.html">International Relations</a>' if IR else "International Relations"), "200"], ["II", ('<a href="physics-css.html">Physics</a>' if PHY else "Physics") + ", " + ('<a href="chemistry-css.html">Chemistry</a>' if CHM else "Chemistry") + ", " + _cslk("applied-mathematics-css.html", "Applied Mathematics") + ", " + _cslk("pure-mathematics-css.html", "Pure Mathematics") + ", " + _cslk("statistics-css.html", "Statistics") + ", " + _cslk("geology-css.html", "Geology") + "", "200"], ["III", ('<a href="business-administration-css.html">Business Administration</a>, ' if "business-administration-css.html" in CSL_HUBS else "Business Administration, ") + ('<a href="public-administration-css.html">Public Administration</a>' if PAD else "Public Administration") + ", " + ('<a href="governance-css.html">Governance and Public Policies</a>' if GOV else "Governance and Public Policies") + ", " + _cslk("town-planning-css.html", "Town Planning") + "", "100"], ["IV", _cslk("history-pakistan-india-css.html", "Pakistan and India History") + ", " + ('<a href="islamic-history-css.html">Islamic History</a>' if IHC else "Islamic History") + ", " + _cslk("british-history-css.html", "British History") + ", " + ('<a href="european-history-css.html">European History</a>' if EUH else "European History") + ", " + ('<a href="history-of-usa.html">USA History</a>' if USA else "USA History"), "100"], ["V", ('<a href="gender-studies-css.html">Gender Studies</a>' if GND else "Gender Studies") + ", " + ('<a href="environmental-science-css.html">Environmental Sciences</a>' if ENV else "Environmental Sciences") + ", " + _cslk("agriculture-forestry-css.html", "Agriculture and Forestry") + ", " + _cslk("botany-css.html", "Botany") + ", " + _cslk("zoology-css.html", "Zoology") + ", " + ('<a href="english-literature-css.html">English Literature</a>' if ELT else "English Literature") + ", Urdu Literature", "100"], ["VI", '<a href="law.html">Law, Constitutional Law</a>, ' + _cslk('international-law-css.html', 'International Law') + ', Muslim Law, Mercantile Law, ' + _cslk('criminology-css.html', 'Criminology') + ', ' + ('<a href="philosophy-css.html">Philosophy</a>' if PHL else 'Philosophy'), "100"], ["VII", _cslk("journalism-mass-communication-css.html", "Journalism") + ", " + ('<a href="psychology-css.html">Psychology</a>' if PSY else "Psychology") + (', <a href="geography-css.html">Geography</a>, ' if "geography-css.html" in CSL_HUBS else ", Geography, ") + ('<a href="sociology-css.html">Sociology</a>' if SOC else "Sociology") + ", " + ('<a href="anthropology-css.html">Anthropology</a>' if ANT else "Anthropology") + ", " + ('<a href="punjabi-css.html">Punjabi</a>' if PJ else "Punjabi") + ", " + _cslk("sindhi-css.html", "Sindhi") + ", " + ('<a href="pashto-css.html">Pashto</a>' if PSH else "Pashto") + ", " + _cslk("balochi-css.html", "Balochi") + ", " + _cslk("persian-css.html", "Persian") + ", " + _cslk("arabic-css.html", "Arabic"), "100"]])}
<p class="note" style="margin-top:12px">Select optional subjects worth 600 marks according to group restrictions.</p></div></section>
<section class="band" id="passing"><div class="wrap prose"><h2>5. Passing marks</h2>
{tbl(["Component", "Passing marks"], [["Essay", "40%"], ["English Precis", "40%"], ["Islamic Studies", "40%"], ["General Knowledge (three papers combined)", "120/300"], ["Each optional subject", "33%"], ["Written aggregate", "600/1,200"], ["Interview", "100/300"]])}</div></section>
<section class="band soft" id="groups"><div class="wrap prose"><h2>6. Occupational groups (12)</h2>
<ol class="groups"><li>Pakistan Administrative Service (PAS)</li><li>Police Service of Pakistan (PSP)</li><li>Foreign Service of Pakistan (FSP)</li><li>Inland Revenue Service (IRS)</li><li>Pakistan Customs Service (PCS)</li><li>Pakistan Audit and Accounts Service (PAAS)</li><li>Office Management Group (OMG)</li><li>Information Group (IG)</li><li>Commerce and Trade Group (CTG)</li><li>Military Lands and Cantonments Group (MLCG)</li><li>Postal Group</li><li>Railways Commercial and Transportation Group</li></ol></div></section>
<section class="band" id="facts"><div class="wrap prose"><h2>7. Other important facts</h2>
<ul><li><b>Final merit:</b> 1,500 marks (Written 1,200 + Interview 300).</li><li><b>Allocation:</b> merit, domicile, quota, preferences, suitability and vacancies.</li><li><b>Quota:</b> open merit 7.5%; regional quota 92.5%.</li><li><b>Reservations:</b> women 10%; minorities 5% within applicable quotas.</li><li><b>Attempt:</b> appearing in one written paper consumes an attempt.</li><li><b>Training:</b> Common Training Programme (CTP) and Specialised Training Programme (STP).</li><li><b>Psychological assessment:</b> no separate marks.</li><li><b>CSS 2027:</b> written examination from 27 January to 7 February 2027.</li></ul>
<p class="notice" style="margin-top:18px">Official sources: <a href="https://cp.fpsc.gov.pk/mpt/Final_Approved_Rules_CE-2019_and_onwards.pdf" target="_blank" rel="noopener">CSS Rules</a> · <a href="https://www.fpsc.gov.pk/assets/media/2024-06-13-MPT-rules.pdf" target="_blank" rel="noopener">MPT Rules</a> · <a href="https://www.fpsc.gov.pk/" target="_blank" rel="noopener">FPSC</a>. Always confirm dates and rules with FPSC before applying.</p></div></section>
{yt_band()}"""
write('css.html', page('css.html', 'CSS Examination at a Glance: Eligibility, MPT, Papers, Marks | Justujuu', 'CSS exam at a glance: eligibility, age and attempts, MPT screening test, compulsory and optional papers, passing marks, 12 occupational groups and final merit.', css_body, 'css'))

# ---------- CSS syllabus, CSS past papers, PMS (CCE 2026) syllabus ----------
SJ_BY = {s['name']: s for s in data}
def sjl(name, label=None):
    s = SJ_BY.get(name)
    return f'<a href="mcqs/{s["slug"]}.html">{e(label or name)}</a>' if s else e(label or name)
def links(*items): return ' · '.join(items)
FPSC_SYL = 'https://fpsc.gov.pk/assets/media/2024-10-22-01-45-26-Syllabus_for_CE-2016_and_onwards.pdf'
FPSC_PAPERS = 'https://www.fpsc.gov.pk/Schedule?section=Previous+Question+Papers%2FCSS'
# FPSC's syllabus for CE-2016 and onwards, split per subject by split_css_syllabus.py (owner's copy, 11 Dec 2026)
_CSF = os.path.join(os.path.dirname(SRC_JSON), 'css_syllabus.json')
CSSSYL = json.load(open(_CSF, encoding='utf-8')) if os.path.exists(_CSF) else None
SYL_FULL = f'assets/files/css-syllabus/{CSSSYL["full"]}' if CSSSYL else FPSC_SYL
def syl(slug, up=''):   # this subject's part of FPSC's syllabus (PDF), or the whole syllabus on fpsc.gov.pk
    return f'{up}assets/files/css-syllabus/{CSSSYL["subjects"][slug]["file"]}' if CSSSYL and slug in CSSSYL['subjects'] else FPSC_SYL
COMP_SYL = {'essay': ['english-essay'], 'precis': ['english-precis-and-composition'], 'gsa': ['general-science-and-ability'], 'ca': ['current-affairs'],
            'pa': ['pakistan-affairs'], 'is': ['islamic-studies', 'comparative-study-of-major-religions']}
def _syl_links(k):
    sl = COMP_SYL.get(k, [])
    if len(sl) == 1: return f'<a href="{syl(sl[0])}" target="_blank" rel="noopener">FPSC syllabus for this paper, with recommended books (PDF)</a>'
    return ' · '.join(f'<a href="{syl(x)}" target="_blank" rel="noopener">{e(CSSSYL["subjects"][x]["name"]) if CSSSYL else x} (PDF)</a>' for x in sl)
def ol(items, cls=''): return (f'<ul class="{cls}">' if cls else '<ul>') + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'
CSS_COMP = [
 ('essay', 'English Essay (100 marks)', [
   'No fixed topics: candidates write one essay from a wide choice of subjects.',
   'Examiners look for broad, research-based knowledge, clear articulation and expression, and a proper essay style (outline, thesis, argument, conclusion).'],
  links('<a href="english/essay-corner.html">Essay corner (step-by-step lessons)</a>', '<a href="english/essay-examiner.html">Essay examiner</a>')),
 ('precis', 'English (Precis and Composition) (100 marks)', [
   '<b>Precis (20):</b> shorten a passage and give it a title (15 for the precis, 5 for the title).',
   '<b>Reading comprehension (20):</b> one passage, five questions of 4 marks each.',
   '<b>Grammar and vocabulary (20):</b> tenses, articles, prepositions, conjunctions, punctuation, phrasal verbs, synonyms, antonyms and similar items.',
   '<b>Sentence correction (10):</b> fix errors of structure or punctuation with the fewest changes.',
   '<b>Grouping of words (10):</b> pair twenty words by similar or opposite meaning.',
   '<b>Pairs of words (10):</b> show the difference in meaning of five confusable pairs, in sentences.',
   '<b>Translation (10):</b> ten short Urdu sentences into English, including idioms.'],
  links('<a href="english/precis-corner.html">Precis and Composition corner</a>', *(['<a href="english-precis-composition.html">Notes and MCQs by topic</a>', '<a href="exams/css-english-precis-composition.html">MCQ practice</a>'] if EPC else []), '<a href="english/diagnostic.html">Diagnostic test</a>', sjl('English', 'English MCQs'))),
 ('gsa', 'General Science and Ability (100 marks)', [
   '<b>Part I, General Science (60):</b>',
   'Physical sciences: universe, galaxies, solar system, eclipses, weather; natural hazards and disaster risk management; renewable and non-renewable energy; atomic structure, bonding, radiation; ceramics, plastics, semiconductors, antibiotics, vaccines, fertilisers and pesticides.',
   'Biological sciences: the cell; proteins, lipids, carbohydrates and enzymes; plant and animal kingdoms; human physiology; polio, diarrhoea, malaria, hepatitis and dengue; biofuels.',
   'Environmental science: atmosphere, hydrosphere, biosphere, lithosphere; air pollution, acid rain, ozone depletion, global warming, Montreal and Kyoto Protocols; water pollution and drinking-water standards; solid waste; remote sensing and GIS; population planning.',
   'Food science: balanced diet and nutrients; food quality, additives, preservatives and antioxidants; deterioration, adulteration and preservation.',
   'Information technology: hardware and software, storage, networks and the internet, application software, social media, information systems, basics of AI; wireless, satellite, GPS and fibre-optic communication.',
   '<b>Part II, General Ability (40):</b> quantitative ability (arithmetic, algebra, geometry, sampling), logical and analytical reasoning, and mental abilities (verbal, mechanical, numerical, social).'],
  links(*(['<a href="general-science-ability.html">General Science and Ability: notes and MCQs</a>', '<a href="exams/css-general-science-ability.html">MCQ practice</a>'] if GSA else []), sjl('Physical Sciences'), sjl('Biological Sciences'), sjl('Environment Studies'), sjl('Food Sciences'), sjl('Computer Science and Information Technology', 'Computer and IT'), sjl('Basic Mathematics'), sjl('HAT Analytical Reasoning', 'Logical reasoning'))),
 ('ca', 'Current Affairs (100 marks)', [
   "<b>Pakistan's domestic affairs (20):</b> political, economic and social.",
   "<b>Pakistan's external affairs (40):</b> relations with neighbours (India, China, Afghanistan, Russia), the Muslim world (Iran, Saudi Arabia, Indonesia, Turkey) and the United States; the UN, SAARC, ECO, OIC, WTO and GCC.",
   '<b>Global issues (40):</b> international security and political economy, human rights, climate and environment, population, terrorism, energy politics, nuclear proliferation and South Asian nuclear politics, world trade, the Indian Ocean and Pacific, development goals, globalisation, the Middle East, Kashmir and Palestine.'],
  links(*(['<a href="css-current-affairs.html">CSS Current Affairs: notes and MCQs</a>', '<a href="exams/css-current-affairs.html">CSS MCQ practice</a>'] if CSCA else []), sjl('Current Affairs'), sjl('International Organizations'), '<a href="international-events.html">International Events</a>')),
 ('pa', 'Pakistan Affairs (100 marks)', [
   'Ideology of Pakistan: its background, Muslim rule and decline, the reform movements (Sirhindi, Shah Waliullah, Sayyid Ahmad Shaheed, Aligarh, Deoband, Nadwah and others) and the ideology in the words of Iqbal and Jinnah.',
   'Land and people: geography, society, natural resources, agriculture, industry and education.',
   'Political evolution since 1971, the democratic system, civil-military relations, constitutional and legal debates, amendments and the role of the higher courts.',
   'Economy: challenges, energy, the latest Economic Survey and budgets.',
   'Security: the nuclear programme, national security, non-traditional threats, proxy wars, the war on terror, challenges to sovereignty and national interest.',
   'Foreign relations: the region, SAARC, ECO and SCO, foreign policy after 9/11, relations with neighbours, Pakistan-India relations, Kashmir, Afghanistan since 1979, Palestine.',
   'Society: ethnic issues and national integration, water and hydropolitics, poverty, education, health and sanitation.'],
  links(*(['<a href="pakistan-affairs.html">Pakistan Affairs: notes and MCQs</a>', '<a href="exams/css-pakistan-affairs.html">CSS MCQ practice</a>'] if PAF else []), sjl('Pre-Partition History', 'Pre-partition history'), sjl('Pakistan Studies'), *([sjl(PS2_NAME, 'Pakistani society (Pakistan Studies-II)')] if PS2 else []), sjl('Pakistan Economy and Development', 'Pakistan Economy'), sjl('Geography'), sjl('Constitutional Law'))),
 ('is', 'Islamic Studies (100 marks), or Comparative Study of Major Religions for non-Muslims', [
   'Introduction to Islam: Din, beliefs, fundamentals and worship, and their effect on the individual and society.',
   'The Sirah of the Holy Prophet (PBUH) as a role model: individual, diplomat, educator, military strategist and peacemaker.',
   'Human rights and the status of women in Islam.',
   'Islamic civilisation and culture: Tawhid, self-purification, human dignity, equality, social justice, tolerance and rule of law.',
   'Islam and the world: Islamic and Western civilisations, the modern world, challenges to the Muslim world, extremism.',
   'Public administration and governance in Islam: Shura, sources of law, the Rightly Guided Caliphs, the letters of Hazrat Umar and Hazrat Ali to their officials, duties of civil servants, accountability (hisbah).',
   'The Islamic code of life: social, political, economic, judicial and administrative systems; ijma and ijtihad.',
   '<b>Comparative Study of Major Religions:</b> the study of religion, Hinduism, Buddhism, Judaism, Christianity and Islam (history, scriptures, beliefs, practices, sects and modern movements).'],
  links(*((['<a href="islamic-studies-css.html">Islamic Studies for CSS: notes and MCQs</a>'] if ISLC else []) + (['<a href="islamic-studies-css-pms.html">Combined CSS and PMS notes</a>', '<a href="exams/css-islamic-studies.html">CSS MCQ practice</a>'] if ISL else [])), sjl('Islamic Studies', 'Islamic Studies GK MCQs'))),
]
CSS_OPT = [["I", _cslk("accountancy-auditing-css.html", "Accountancy and Auditing") + ", " + ('<a href="economics-css.html">Economics</a>' if ECN else "Economics") + ", " + _cslk("computer-science-css.html", "Computer Science") + ", " + ('<a href="political-science.html">Political Science</a>' if POLSCI else "Political Science") + ", " + ('<a href="international-relations.html">International Relations</a>' if IR else "International Relations"), "200"],
           ["II", ('<a href="physics-css.html">Physics</a>' if PHY else "Physics") + ", " + ('<a href="chemistry-css.html">Chemistry</a>' if CHM else "Chemistry") + " (200 each); " + _cslk("applied-mathematics-css.html", "Applied Mathematics") + ", " + _cslk("pure-mathematics-css.html", "Pure Mathematics") + ", " + _cslk("statistics-css.html", "Statistics") + ", " + _cslk("geology-css.html", "Geology") + " (100 each)", "200"],
           ["III", ('<a href="business-administration-css.html">Business Administration</a>, ' if "business-administration-css.html" in CSL_HUBS else "Business Administration, ") + ('<a href="public-administration-css.html">Public Administration</a>' if PAD else "Public Administration") + ", " + ('<a href="governance-css.html">Governance and Public Policies</a>' if GOV else "Governance and Public Policies") + ", " + _cslk("town-planning-css.html", "Town Planning and Urban Management"), "100"],
           ["IV", _cslk("history-pakistan-india-css.html", "History of Pakistan and India") + ", " + ('<a href="islamic-history-css.html">Islamic History and Culture</a>' if IHC else "Islamic History and Culture") + ", " + _cslk("british-history-css.html", "British History") + ", " + ('<a href="european-history-css.html">European History</a>' if EUH else "European History") + ", " + ('<a href="history-of-usa.html">History of the USA</a>' if USA else "History of the USA"), "100"],
           ["V", ('<a href="gender-studies-css.html">Gender Studies</a>' if GND else "Gender Studies") + ", " + ('<a href="environmental-science-css.html">Environmental Sciences</a>' if ENV else "Environmental Sciences") + ", " + _cslk("agriculture-forestry-css.html", "Agriculture and Forestry") + ", " + _cslk("botany-css.html", "Botany") + ", " + _cslk("zoology-css.html", "Zoology") + ", " + ('<a href="english-literature-css.html">English Literature</a>' if ELT else "English Literature") + ", Urdu Literature", "100"],
           ["VI", ('<a href="law-css.html">Law</a>' if 'law-css.html' in CSL_HUBS else 'Law') + ', <a href="law.html">Constitutional Law</a>, ' + _cslk('international-law-css.html', 'International Law') + ', ' + ('<a href="muslim-law-css.html">Muslim Law and Jurisprudence</a>' if 'muslim-law-css.html' in CSL_HUBS else 'Muslim Law and Jurisprudence') + ', ' + ('<a href="mercantile-law-css.html">Mercantile Law</a>' if 'mercantile-law-css.html' in CSL_HUBS else 'Mercantile Law') + ', ' + _cslk('criminology-css.html', 'Criminology') + ', ' + ('<a href="philosophy-css.html">Philosophy</a>' if PHL else 'Philosophy'), "100"],
           ["VII", _cslk("journalism-mass-communication-css.html", "Journalism and Mass Communication") + ", " + ('<a href="psychology-css.html">Psychology</a>' if PSY else "Psychology") + (', <a href="geography-css.html">Geography</a>, ' if "geography-css.html" in CSL_HUBS else ", Geography, ") + ('<a href="sociology-css.html">Sociology</a>' if SOC else "Sociology") + ", " + ('<a href="anthropology-css.html">Anthropology</a>' if ANT else "Anthropology") + ", " + ('<a href="punjabi-css.html">Punjabi</a>' if PJ else "Punjabi") + ", " + _cslk("sindhi-css.html", "Sindhi") + ", " + ('<a href="pashto-css.html">Pashto</a>' if PSH else "Pashto") + ", " + _cslk("balochi-css.html", "Balochi") + ", " + _cslk("persian-css.html", "Persian") + ", " + _cslk("arabic-css.html", "Arabic"), "100"]]
# FPSC's Pakistan Affairs syllabus, all 28 topics (CE-2016 syllabus, as in css-syllabus/pakistan-affairs.pdf; owner sent it, 11 Dec 2026),
# each with the Justujuu topics that cover it. Keys are (subject, topic); a missing key is skipped with a warning.
_PP, _P2, _EC, _IA, _CA, _CL, _IR, _PS = 'Pre-Partition History', 'Pakistan Studies II', 'Pakistan Economy and Development', 'International Affairs for PMS', 'Current Affairs', 'Constitutional Law', 'International Relations', 'Pakistan Studies'
PA_SYL = [
 ('I', 'Ideology of Pakistan: definition and elucidation; Muslim rule in the subcontinent, its downfall and efforts for renaissance; reform movements (Shaikh Ahmad Sarhindi, Shah Waliullah, Sayyid Ahmad Shaheed, Aligarh, Deoband, Nadwah, Sindh Madrassah, Islamia College Peshawar); the ideology in the speeches of Allama Iqbal and Quaid-i-Azam',
  [(_PP, 'Ideology of Pakistan and Muslim Political Thought'), (_PP, 'The Mughal Empire and Regional Powers'), (_PP, 'Aligarh, Hindi-Urdu Controversy and the Muslim League (1857–1909)'), (_PS, 'Allama Muhammad Iqbal'), (_PS, 'Quaid-e-Azam Muhammad Ali Jinnah')]),
 ('II', 'Land and people of Pakistan: geography, society, natural resources, agriculture, industry and education (characteristics, trends and problems)',
  [(_P2, 'Physical Geography of Pakistan'), (_P2, 'Human Geography of Pakistan'), (_P2, 'Economic and Commercial Geography of Pakistan'), (_P2, 'Pakistani Society'), (_EC, 'Agriculture'), (_EC, 'Industry')]),
 ('III', 'Pakistan and the changing regional apparatus', [(_IA, 'Geopolitical and Geostrategic Dynamics of South Asia'), (_IA, 'Geostrategic and Geoeconomic Significance of Pakistan')]),
 ('IV', 'Nuclear programme of Pakistan, its safety and security; international concerns', [(_IA, 'Nuclear Deterrence and Strategic Stability'), (_IR, 'Weapons of Mass Destruction')]),
 ('V', 'Regional cooperation organizations (SAARC, ECO, SCO) and the role of Pakistan', [(_IA, 'Role of Pakistan in Regional and International Organizations'), (_CA, 'Pakistan and the UN, EU and Regional Organisations (ECO, SAARC, SCO, ASEAN, ARF)')]),
 ('VI', 'Civil-military relations in Pakistan', [(_IA, 'Armed Forces of Pakistan and Civil-Military Dimensions of National Security')]),
 ('VII', 'Economic challenges in Pakistan', [(_EC, 'Obstacles to Economic Development'), (_EC, 'Structural Challenges and Reform'), (_CA, 'Economic Issues')]),
 ('VIII', 'Non-traditional security threats in Pakistan: role of non-state actors', [(_IA, 'Future and Non-Traditional Security Challenges'), (_IA, 'Internal Security: Extremism, Terrorism, Sectarianism, Crime and Civil Unrest')]),
 ('IX', 'Pakistan’s role in the region', [(_IA, 'Geostrategic and Geoeconomic Significance of Pakistan'), (_IA, 'Relations with Neighbouring and Regional Countries')]),
 ('X', 'The Palestine issue', [(_IR, 'Contemporary Issues: Great Power Policies, Kashmir and Palestine'), (_CA, 'Issues of the Middle East and Southwest Asia')]),
 ('XI', 'Changing security dynamics for Pakistan: challenges to national security', [(_IA, 'Concept, Evolution and Dimensions of National Security'), (_IA, 'External Security Environment, Strategic Position and Defence Doctrine')]),
 ('XII', 'Political evolution since 1971', [(_CL, 'Constitutional History of Pakistan'), (_CA, 'Political Issues')]),
 ('XIII', 'Pakistan and the US war on terror', [(_IA, 'National Response to Extremism and Terrorism'), (_IA, 'Relations with Major Global Powers and Emerging Power Centres')]),
 ('XIV', 'Foreign policy of Pakistan after 9/11', [(_IA, 'Determinants, Objectives and Evolution of the Foreign Policy of Pakistan'), (_CA, 'Pakistan\'s Relations with the US, China, EU and Russia')]),
 ('XV', 'Evolution of the democratic system in Pakistan', [(_CL, 'Constitutional History of Pakistan'), (_CL, 'Constitution of Pakistan and Its Fundamental Principles')]),
 ('XVI', 'Ethnic issues and national integration', [(_P2, 'National Identity'), (_CA, 'Regional Disparities')]),
 ('XVII', 'Hydro-politics: water issues in the domestic and regional context', [(_CA, 'Water Scarcity'), (_IA, 'Security, Kashmir, Water, Economic, Trade and Maritime Diplomacy')]),
 ('XVIII', 'Pakistan’s national interest', [(_IA, 'Determinants, Objectives and Evolution of the Foreign Policy of Pakistan'), (_IR, 'International Political Security: Security, Power, Balance of Power, Foreign Policy and Sovereignty')]),
 ('XIX', 'Challenges to sovereignty', [(_IA, 'Hybrid, Grey-Zone, Information and Emerging Forms of Warfare'), (_IA, 'External Security Environment, Strategic Position and Defence Doctrine')]),
 ('XX', 'Pakistan’s energy problems and their effects', [(_IA, 'Economic, Energy, Water and Food Security'), (_EC, 'Structural Challenges and Reform')]),
 ('XXI', 'Pakistan’s relations with neighbours (excluding India)', [(_CA, 'Pakistan\'s Relations with Neighbouring Countries'), (_IA, 'Relations with Neighbouring and Regional Countries')]),
 ('XXII', 'Pakistan and India relations since 1947', [(_CA, 'Relations with India, including the Kashmir Dispute'), (_IR, 'South Asia: Peace Processes, India-Pakistan Relations and Afghanistan')]),
 ('XXIII', 'The Kashmir issue', [(_CA, 'Relations with India, including the Kashmir Dispute'), (_IA, 'Security, Kashmir, Water, Economic, Trade and Maritime Diplomacy')]),
 ('XXIV', 'The war in Afghanistan since 1979, its impact on Pakistan and the challenges after 2014', [(_IR, 'South Asia: Peace Processes, India-Pakistan Relations and Afghanistan'), (_IA, 'Relations with Neighbouring and Regional Countries')]),
 ('XXV', 'Proxy wars: role of external elements', [(_IA, 'Hybrid, Grey-Zone, Information and Emerging Forms of Warfare'), (_IA, 'Internal Security: Extremism, Terrorism, Sectarianism, Crime and Civil Unrest')]),
 ('XXVI', 'Economic conditions of Pakistan: the latest Economic Survey, the previous and current budgets, problems and performance of the major sectors', [(_EC, 'Fiscal and Monetary Policy and Inflation'), (_EC, 'Public and External Debt'), (_CA, 'Pakistan Current Affairs 2026: Economy and Finance')]),
 ('XXVII', 'Recent constitutional and legal debates, the latest amendments, important legislation, legal cases and the role of the higher courts', [(_CL, 'Recent Constitutional Debates'), (_CL, 'Constitutional Cases')]),
 ('XXVIII', 'Prevailing social problems of Pakistan and strategies to deal with them: poverty, education, health and sanitation', [(_P2, 'Social Problems of Pakistan'), (_EC, 'Poverty and Development Challenges'), (_EC, 'The Social Sector')]),
]
def _paf_link(i):   # the Pakistan Affairs topic (or its notes chapter) for syllabus topic i
    if not PAF: return ''
    t = PAF['topics'][i]
    if (PAF_NAME, t['name']) in TOPIC: return f'<b><a href="{TOPIC[(PAF_NAME, t["name"])][1]["path"]}">Pakistan Affairs: notes and MCQs</a></b>'
    c = next((c for c in PAF_BOOK['chapters'] if c['title'] == t['name']), None) if PAF_BOOK else None
    return f'<b><a href="{c["path"]}">Pakistan Affairs notes</a></b>' if c else ''
def _pa_links(keys):
    out = []
    for k in keys:
        if k not in TOPIC: print('WARNING: PA_SYL topic not found:', k); continue
        out.append(f'<a href="{TOPIC[k][1]["path"]}">{e(k[1])}</a>')
    return ' · '.join(out)
PA_TBL = ('<h3>The official syllabus, topic by topic</h3><p class="note">FPSC lists 28 topics for Pakistan Affairs. Each one below links to the notes and MCQs on Justujuu that cover it.</p>'
          + tbl(['No.', 'FPSC syllabus topic', 'Prepare on Justujuu'], [[r, e(t), ' · '.join(x for x in (_paf_link(i), _pa_links(ks)) if x)] for i, (r, t, ks) in enumerate(PA_SYL)]))
# FPSC's Current Affairs syllabus, head by head (CE-2016 syllabus, as in css-syllabus/current-affairs.pdf; owner sent it, 12 Dec 2026),
# each with the Justujuu topics that cover it. Keys are (subject, topic); a missing key is skipped with a warning.
_IO, _PAFN, _ES, _GSA, _ISL, _GEN, _GEO = 'International Organizations', 'Pakistan Affairs', 'Environment Studies', 'General Science and Ability for CSS', 'Islamic Studies for CSS and PMS', 'General', 'Geography'
CA_SYL = [
 ("I. Pakistan's domestic affairs (20 marks)", [
  ('Political', [(_CA, 'Political Issues'), (_CA, 'Pakistan Current Affairs 2026: Politics and Governance'), (_CL, 'Recent Constitutional Debates'), (_PAFN, 'Civil-Military Relations in Pakistan')]),
  ('Economic', [(_CA, 'Economic Issues'), (_CA, 'Pakistan Current Affairs 2026: Economy and Finance'), (_EC, 'Fiscal and Monetary Policy and Inflation'), (_EC, 'Pakistan and the IMF')]),
  ('Social', [(_CA, 'Social Issues'), (_CA, 'Regional Disparities'), (_CA, 'Water Scarcity'), (_P2, 'Social Problems of Pakistan')])]),
 ("II. Pakistan's external affairs (40 marks)", [
  ("Relations with its neighbours (India, China, Afghanistan, Russia)", [(_CA, "Pakistan's Relations with Neighbouring Countries"), (_CA, 'Relations with India, including the Kashmir Dispute'), (_IA, 'Relations with Neighbouring and Regional Countries'), (_CA, 'Pakistan Current Affairs 2026: Diplomacy and Foreign Relations')]),
  ("Relations with the Muslim world (Iran, Saudi Arabia, Indonesia, Turkey)", [(_CA, "Pakistan's Relations with the Muslim World"), (_IA, 'Relations with the Muslim World and Islamic Organizations')]),
  ("Relations with the United States", [(_CA, "Pakistan's Relations with the US, China, EU and Russia"), (_IA, 'Relations with Major Global Powers and Emerging Power Centres'), (_PAFN, 'Foreign Policy of Pakistan after 9/11')]),
  ("Relations with regional and international organizations (UN, SAARC, ECO, OIC, WTO, GCC)", [(_CA, 'Pakistan and the UN, EU and Regional Organisations (ECO, SAARC, SCO, ASEAN, ARF)'), (_IO, 'Pakistan and the UN System'), (_IO, 'Pakistan and Regional and Islamic Bodies'), (_IO, 'Pakistan and Finance and Trade Bodies'), (_IA, 'Role of Pakistan in Regional and International Organizations')])]),
 ('III. Global issues (40 marks)', [
  ('International security', [(_IR, 'International Political Security: Security, Power, Balance of Power, Foreign Policy and Sovereignty'), (_IA, 'Contemporary Global Order, Multipolarity and Great Power Competition'), (_CA, 'Global Issues')]),
  ('International political economy', [(_IR, 'International Political Economy'), (_IA, 'International Political and Economic Institutions and Their Reform'), (_IA, 'Global Power Transitions, Sanctions and International Economic Leverage')]),
  ('Human rights', [(_ISL, 'Human Rights, Status of Women, Minorities and Maqasid al-Sharia'), (_IA, 'Human, Environmental, Climate and Health Security'), (_IO, 'Pakistan and the UN System')]),
  ('Environment: global warming, the Kyoto Protocol, the Copenhagen Accord', [(_ES, 'International Environmental Conventions: Climate Change, Biodiversity, Wetlands, Desertification and Carbon Credits'), (_ES, 'Atmospheric Pollution, Ozone Depletion, Greenhouse Effect and CFCs'), (_P2, 'Climate Change'), (_CA, 'Pakistan Current Affairs 2026: Space, Floods and Environment')]),
  ('Population: world population trends and policies', [(_GSA, 'Land Pollution, Remote Sensing and GIS, and Population Planning'), (_P2, 'Human Geography of Pakistan')]),
  ('Terrorism and counter-terrorism', [(_IA, 'Internal Security: Extremism, Terrorism, Sectarianism, Crime and Civil Unrest'), (_IA, 'National Response to Extremism and Terrorism'), (_IA, 'National Action Plan, Paigham-e-Pakistan, NACTA and Countering Violent Extremism'), (_PAFN, 'Pakistan and the US War on Terror')]),
  ('Global energy politics', [(_IA, 'Geopolitics of Energy, Maritime Chokepoints and Global Strategic Resources'), (_ES, 'Renewable and Non-Renewable Energy Sources and Energy Conservation'), (_PAFN, 'Energy Problems of Pakistan and Their Effects')]),
  ('Nuclear proliferation and nuclear security', [(_IR, 'Weapons of Mass Destruction'), (_IR, 'Approaches to Peace: Diplomacy, International Law, Arms Control and Non-Proliferation'), (_PAFN, 'Nuclear Programme of Pakistan: Safety, Security and International Concerns')]),
  ('Nuclear politics in South Asia', [(_IA, 'Nuclear Deterrence and Strategic Stability'), (_IR, 'Strategic Approach: War, Strategic Culture and Deterrence'), (_IR, 'South Asia: Peace Processes, India-Pakistan Relations and Afghanistan')]),
  ('International trade (the Doha Development Round and the Bali Package)', [(_IO, 'Pakistan and Finance and Trade Bodies'), (_IA, 'International Political and Economic Institutions and Their Reform'), (_EC, 'External Determinants and Global Integration')]),
  ('Cooperation and competition in the Arabian Sea, Indian and Pacific Oceans', [(_IA, 'Geopolitics of Energy, Maritime Chokepoints and Global Strategic Resources'), (_IA, 'Security, Kashmir, Water, Economic, Trade and Maritime Diplomacy'), (_GEO, 'World Geography: Oceans, Seas and Gulfs')]),
  ('The Millennium Development Goals and their current status (now the Sustainable Development Goals)', [(_ES, 'Sustainable Development Goals, Climate Adaptation and Mitigation'), (_EC, 'Poverty and Development Challenges')]),
  ('Globalization', [(_CA, 'Globalization'), (_IR, 'International Political Community: Nationalism, Internationalism and Globalization'), (_IA, 'Globalization, Digital Diplomacy and Strategic Communication')]),
  ('The Middle East crisis', [(_CA, 'Issues of the Middle East and Southwest Asia'), (_CA, 'Evolving Situation in Pakistan and the World, and Important Events (2025–26)')]),
  ('The Kashmir issue', [(_CA, 'Relations with India, including the Kashmir Dispute'), (_PAFN, 'The Kashmir Issue'), (_IR, 'Contemporary Issues: Great Power Policies, Kashmir and Palestine')]),
  ('The Palestine issue', [(_PAFN, 'The Palestine Issue'), (_IR, 'Contemporary Issues: Great Power Policies, Kashmir and Palestine'), (_CA, 'Issues of the Middle East and Southwest Asia')])]),
]
CSCA_HEADS = [[1], [2], [3], [4, 5, 6, 7], [8, 9, 10, 11], [12], [13, 14, 15, 16, 17, 18],
              [19], [20], [21], [22], [23], [24], [25], [26], [27], [28], [29], [30], [31], [32], [33], [34]]   # CSS Current Affairs topics per CA_SYL head, in order
def _csca_link(nums):
    if not CSCA: return ''
    out = []
    for n in nums:
        t = CSCA['topics'][n - 1]
        if (CSCA_NAME, t['name']) in TOPIC: out.append(f'<a href="{TOPIC[(CSCA_NAME, t["name"])][1]["path"]}">{e(t["name"])}</a>')
    return ('<b>CSS Current Affairs: ' + ' · '.join(out) + '</b>') if out else ''
_CA_WORLD = {'The Middle East crisis', 'The Palestine issue', 'The Kashmir issue', 'Terrorism and counter-terrorism', 'Global energy politics', 'Relations with its neighbours (India, China, Afghanistan, Russia)'}
def _ca_links(keys):
    out = []
    for k in keys:
        if k not in TOPIC: print('WARNING: CA_SYL topic not found:', k); continue
        out.append(f'<a href="{TOPIC[k][1]["path"]}">{e(k[1])}</a>')
    return ' · '.join(out)
CA_TBL = ('<h3>The official syllabus, head by head</h3><p class="note">FPSC gives the Current Affairs paper three parts. Each head below links to the notes and MCQs on Justujuu that cover it; for the latest news, see also <a href="international-events.html">International Events</a>.</p>'
          + ''.join(f'<h4>{e(part)}</h4>' + tbl(['FPSC syllabus head', 'Prepare on Justujuu'], [[e(h), ' · '.join(x for x in (_csca_link(CSCA_HEADS[sum(len(hh) for _, hh in CA_SYL[:pi]) + hi]), _ca_links(ks)) if x) + (' · <a href="international-events.html">International Events</a>' if h in _CA_WORLD else '')] for hi, (h, ks) in enumerate(heads)]) for pi, (part, heads) in enumerate(CA_SYL)))
comp_secs = ''.join(f'''<section class="band{" soft" if i % 2 == 0 else ""}" id="{k}"><div class="wrap prose" style="max-width:1000px"><h2>{i + 1}. {e(t)}</h2>{ol(items)}{PA_TBL if k == 'pa' else CA_TBL if k == 'ca' else ''}
<p class="pract"><b>Official syllabus:</b> {_syl_links(k)}</p>
<p class="pract"><b>Practise on Justujuu:</b> {pr}</p></div></section>''' for i, (k, t, items, pr) in enumerate(CSS_COMP))
_cpp = json.load(open(os.path.join(os.path.dirname(SRC_JSON), 'css_papers.json'), encoding='utf-8')) if CSSSYL and os.path.exists(os.path.join(os.path.dirname(SRC_JSON), 'css_papers.json')) else None
# Optional subjects, one by one (owner, 13 Dec 2026): an outline in our own words for every subject (css_optional.py), the FPSC PDF,
# past papers and what to practise on Justujuu. Subjects with their own notes and MCQs (CO.READY) are marked and listed first.
import css_optional as CO
def _co_link(it):
    if it[0] == 'href': return f'<a href="{it[1]}">{e(it[2])}</a>'
    sn, tn, lb = it
    if tn is None:
        if sn not in SJ_BY: print('WARNING: css_optional subject not found:', sn); return ''
        return sjl(sn, lb)
    if (sn, tn) not in TOPIC: print('WARNING: css_optional topic not found:', sn, '|', tn); return ''
    return f'<a href="{TOPIC[(sn, tn)][1]["path"]}">{e(lb or tn)}</a>'
_PP_SLUGS = {x['slug'] for g in _cpp['groups'] for x in g['subjects']} if _cpp else set()
def _opt_det(x):
    sl, nm = x['slug'], x['name']
    if sl not in CO.OPT: print('WARNING: no outline in css_optional.py for', sl); return ''
    mk, lines, rel = CO.OPT[sl]
    ready = CO.READY.get(sl)
    tag = ' <span class="readytag">✓ Notes and MCQs on Justujuu</span>' if ready else (' <span class="readytag">✓ Notes on Justujuu</span>' if sl in CSN_BY else '')
    rl = ' · '.join(y for y in (_co_link(i) for i in rel) if y)
    pp = f' · <a href="css-past-papers/{sl}.html">Past papers</a>' if sl in _PP_SLUGS else ''
    return (f'<details class="optd" id="opt-{sl}"{" open" if ready or sl in CSN_BY else ""}><summary>{e(nm)} <span class="mk">{e(mk.split()[0])} marks{" · two papers" if "two" in mk else ""}</span>{tag}</summary>'
            + ('<ul>' + ''.join(f'<li>{l}</li>' for l in lines) + '</ul>')
            + f'<p class="pract"><b>Official syllabus:</b> <a href="{syl(sl)}" target="_blank" rel="noopener">FPSC syllabus with recommended books (PDF)</a>{pp}</p>'
            + (f'<p class="pract"><b>Prepare on Justujuu:</b> {" · ".join(_co_link(i) for i in ready)}</p>' if ready else '')
            + (f'<p class="pract"><b>Notes on Justujuu:</b> <a href="{CSN_BY[sl]["hub"]}">Notes on every section of the syllabus</a> (MCQs coming soon)</p>' if sl in CSN_BY and not ready else '')
            + (f'<p class="pract"><b>{"Also useful" if ready else "Related practice on Justujuu"}:</b> {rl}</p>' if rl else '')
            + '</details>')
opt_syl = ''.join(f'<h3>{e(g["name"].replace("Optional ", ""))}</h3>' + ''.join(_opt_det(x) for x in g['subjects'])
                  for g in _cpp['groups'] if not g['name'].startswith('Compulsory')) if _cpp else ''
_rnames = {x['slug']: x['name'] for g in (_cpp['groups'] if _cpp else []) for x in g['subjects']}
OPT_READY = ('<div class="readybox"><h3>Optional subjects ready on Justujuu</h3><p>Full notes and MCQs, with MCQ practice for each paper:</p><ul>'
             + ''.join(f'<li><a href="#opt-{sl}"><b>{e(_rnames.get(sl, sl))}</b></a>: ' + ' · '.join(_co_link(i) for i in its) + '</li>' for sl, its in CO.READY.items())
             + ''.join(f'<li><a href="#opt-{c["fslug"]}"><b>{e(_rnames.get(c["fslug"], c["short"]))}</b></a>: <a href="{c["hub"]}">Notes</a> (MCQs coming soon)</li>' for c in CSN)
             + '</ul><p class="note">More optional subjects will be added. For the rest, each outline below links the FPSC syllabus, past papers and any related practice on the site.</p></div>')
css_syl = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Syllabus</p>
<h1>CSS Syllabus: All Compulsory and Optional Papers</h1><p>The full CSS written-exam syllabus set by FPSC, explained in plain words for all six compulsory papers and every optional subject, with links to practise each paper on this site.</p>
<div class="btns"><a class="btn red" href="css-past-papers.html">CSS past papers</a><a class="btn ghost" href="css.html">CSS at a glance</a><a class="btn ghost" href="{SYL_FULL}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div>
<div class="chips" style="margin-top:14px">{''.join(f'<a href="#{k}">{e(t.split(" (")[0])}</a>' for k, t, _, _ in CSS_COMP)}<a href="#optional">Optional subjects</a><a href="#opt-political-science">Political Science</a><a href="#opt-international-relations">International Relations</a><a href="#opt-history-of-usa">History of USA</a><a href="#opt-constitutional-law">Constitutional Law</a><a href="#opt-environmental-sciences">Environmental Science</a><a href="#opt-punjabi">Punjabi</a><a href="#opt-pashto">Pashto</a></div></div></section>
<section class="band"><div class="wrap prose" style="max-width:1000px"><h2>Scheme of the written exam</h2>
{tbl(["Part", "Papers", "Marks"], [["Compulsory", "Six papers of 100 marks each", "600"], ["Optional", "Subjects worth 600 marks, chosen from Groups I to VII", "600"], ["<b>Written total</b>", "", "<b>1,200</b>"]])}
<ul><li>Each paper is 3 hours. A 200-mark subject has two papers.</li><li>Each compulsory paper except the Essay, and each optional paper except Pure and Applied Mathematics, has an objective part of 20 MCQs (20 marks); the rest is written.</li><li>Answers are written in English, except Islamic Studies or Comparative Study of Major Religions, which may be answered in English or Urdu.</li></ul></div></section>
{comp_secs}
<section class="band" id="optional"><div class="wrap prose" style="max-width:1000px"><h2>Optional subjects (600 marks)</h2>
{tbl(["Group", "Subjects", "Marks allowed"], CSS_OPT)}
<ul><li>Choose subjects worth 600 marks in all, taking no more from a group than its "marks allowed": at most one 200-mark subject from Group I; at most 200 marks from Group II (one 200-mark subject or two 100-mark subjects); and at most one subject from each of Groups III to VII.</li><li>Below is a short outline of every optional subject in our own words. Tap a subject to open it; each links its part of FPSC's official syllabus (with the recommended books) and its past papers.</li></ul>
{OPT_READY if _cpp else ''}
{f'<h2 style="margin-top:26px">The syllabus of every optional subject</h2>{opt_syl}' if opt_syl else ''}
<div class="btns" style="margin-top:18px"><a class="btn" href="{SYL_FULL}" target="_blank" rel="noopener">The whole FPSC syllabus (PDF)</a><a class="btn ghost" href="law.html">Law papers on Justujuu</a></div></div></section>
<section class="band soft"><div class="wrap"><p class="notice">Source: FPSC, Revised Syllabi for the CSS Competitive Examination (CE-2016 and onwards), also on <a href="{FPSC_SYL}" target="_blank" rel="noopener">fpsc.gov.pk</a>. The outlines above are summaries in our own words; the official PDF is the authority. Always confirm the scheme and rules with FPSC.</p></div></section>
{yt_band()}"""
if ISL:   # Islamic Studies hub: guide (how the two syllabi are combined), topics, MCQ practice
    _rows = ''
    for t in ISL['topics']:
        _s, _t = TOPIC[(ISL_NAME, t['name'])]
        nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
        _rows += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
    _guide = re.sub(r'(<table>.*?</table>)', r'<div class="scroll">\1</div>', ISL['guide'], flags=re.S)
    isl_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Islamic Studies</p>
<h1>Islamic Studies for CSS and PMS: Notes, MCQs and Guide</h1><p>Islamic Studies is a compulsory paper in both exams: 100 marks in CSS (20 MCQs, then written answers; 40 to pass) and Paper VI in PMS (25 marks of MCQs and 75 written). The two syllabi are combined here into nine topics, each with notes, verses with references, past questions, answer outlines and MCQs with explanations.</p>
<div class="btns"><a class="btn red" href="exams/css-islamic-studies.html">CSS MCQ practice</a><a class="btn" href="exams/ppsc-pms-islamic-studies.html">PMS Paper VI MCQ practice</a><a class="btn ghost" href="#guide">How the syllabi are combined</a><a class="btn ghost" href="{syl('islamic-studies')}" target="_blank" rel="noopener">CSS syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>The nine topics</h2><p class="note">Each topic covers the heads of both syllabi; the notes say which head comes from CSS and which from PMS.</p>{_rows}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(ISL_NAME)}.html#testmount">Mixed test from all topics</a><a class="btn ghost" href="mcqs/{SJ_BY['Islamic Studies']['slug']}.html">General-knowledge Islamic Studies MCQs</a></div></div></section>
<section class="band soft" id="guide"><div class="wrap"><h2>How the CSS and PMS syllabi are combined</h2><article class="notes prose">{_guide}</article>
<p class="notice" style="margin-top:20px">Non-Muslim candidates take Comparative Study of Major Religions in CSS and Ethics in PMS instead. CSS Islamic Studies past papers (2016 to 2026) are on <a href="css-past-papers/islamic-studies.html">our CSS past papers page</a>.</p></div></section>
{yt_band()}"""
    write('islamic-studies-css-pms.html', page('islamic-studies-css-pms.html', 'Islamic Studies for CSS and PMS: Notes, MCQs and Guide | Justujuu',
          'Free CSS and PMS Islamic Studies preparation on one combined syllabus: notes with verses and references, past questions, answer outlines, MCQs with explanations and MCQ practice tests.', isl_body, 'css'))
if ISLC:   # Islamic Studies (CSS) hub: the 7 FPSC topics, guide, MCQ practice
    _rows = ''
    for t in ISLC['topics']:
        if (ISLC_NAME, t['name']) not in TOPIC: continue
        _s, _t = TOPIC[(ISLC_NAME, t['name'])]
        nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
        _rows += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["num"])}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
    islc_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Islamic Studies</p>
<h1>Islamic Studies for CSS: Notes, MCQs and Guide</h1><p>Islamic Studies is a compulsory CSS paper of 100 marks: 20 MCQs in the first 30 minutes, then written answers, with 40 marks to pass. Here are notes on the seven topics of the FPSC syllabus, MCQs with an explanation for every answer (past CSS questions marked with their year) and MCQ practice for the objective part.</p>
<div class="btns"><a class="btn red" href="exams/css-islamic-studies.html">CSS MCQ practice (20 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/islamic-studies.html">CSS past papers</a><a class="btn ghost" href="{syl('islamic-studies')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>The seven topics of the FPSC syllabus</h2>{_rows}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(ISLC_NAME)}.html#testmount">Mixed test from all topics</a></div></div></section>
<section class="band soft" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>The paper opens with 20 MCQs (20 marks, 30 minutes) on an OMR sheet, with no negative marking, so attempt every question.</li>
<li>Most MCQs test exact facts: surahs and verses, events and companions of the Sirah, the battles, the Rightly Guided Caliphs, the heads of zakah, terms of hadith and fiqh, and the authors of famous books.</li>
<li>Written questions ask you to explain and apply: the concept of Islam and worship, the Sirah as a model, human rights and the status of women, Islamic civilization, the Muslim world today, governance and the Islamic code of life. Support each answer with verses and hadith, cite them correctly and end with a short conclusion.</li>
<li>A candidate needs 40 marks out of 100 to pass this paper.</li>
<li>Each notes chapter ends with past CSS questions, model outlines and a summary box for quick revision.</li></ul>
<p>More practice: the <a href="islamic-studies-css-pms.html">combined CSS and PMS Islamic Studies notes and MCQs</a> (nine topics, also for PMS Paper VI) and the general-knowledge <a href="mcqs/{SJ_BY['Islamic Studies']['slug']}.html">Islamic Studies MCQs</a>. Non-Muslim candidates take Comparative Study of Major Religions instead.</p></div></section>
{yt_band()}"""
    write('islamic-studies-css.html', page('islamic-studies-css.html', 'Islamic Studies for CSS: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          'Free CSS Islamic Studies preparation on the seven topics of the FPSC syllabus: notes with Quran extracts, past CSS questions, model outlines, MCQs with explanations and a 20-MCQ practice test.', islc_body, 'css'))
if GSA:   # General Science and Ability hub: paper guide, topics by area, MCQ practice
    _rows = ''
    for area in GSA_AREAS:
        _rows += f'<h3 style="margin-top:22px">{e(area)}</h3>'
        for t in GSA['topics']:
            if t['area'] != area: continue
            _s, _t = TOPIC[(GSA_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            _rows += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
    gsa_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › General Science and Ability</p>
<h1>CSS General Science and Ability: Notes, MCQs and Guide</h1><p>General Science and Ability (General Knowledge Paper I) is a compulsory CSS paper of 100 marks. Here is every topic of the FPSC syllabus, with notes, recent figures, past questions, answer outlines and MCQs with explanations.</p>
<div class="btns"><a class="btn red" href="exams/css-general-science-ability.html">MCQ practice (20 MCQs, 30 minutes)</a><a class="btn ghost" href="#guide">How the paper is set</a><a class="btn ghost" href="css-past-papers/general-science-and-ability.html">CSS past papers</a><a class="btn ghost" href="{syl('general-science-and-ability')}" target="_blank" rel="noopener">CSS syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>The 22 topics, by area</h2>{_rows}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(GSA_NAME)}.html#testmount">Mixed test from all topics</a></div></div></section>
<section class="band soft" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>How the paper is set</h2>
{tbl(["Part", "What it covers", "Marks"], [["I. General Science", "Physical sciences, biological sciences, environmental science, food science, information technology", "60"], ["II. General Ability", "Quantitative ability (arithmetic, algebra, geometry, sampling), logical and analytical reasoning, mental abilities", "40"], ["<b>Total</b>", "20 MCQs in the first 30 minutes, then written questions", "<b>100</b>"]])}
<ul><li>The MCQ part has 20 questions of one mark each, with no negative marking.</li><li>To pass, a candidate needs 120 marks out of 300 in the three General Knowledge papers together (this paper, Current Affairs and Pakistan Affairs).</li>
<li>Written answers score better when they are short and exact: a definition, the key facts, a labelled diagram where it helps (the eclipse, the cell, the ozone layer, a network) and a recent Pakistani example.</li>
<li>In Part II, show every step of working; a correct method earns marks even when the final figure slips.</li></ul>
<p class="notice">Source: FPSC, Syllabus for the Competitive Examination. The outline above is a summary in our own words; the official PDF is the authority.</p></div></section>
{yt_band()}"""
    write('general-science-ability.html', page('general-science-ability.html', 'CSS General Science and Ability: Notes, MCQs and Guide | Justujuu',
          'Free CSS General Science and Ability preparation on the full FPSC syllabus: notes on 22 topics with recent figures, past questions, answer outlines, MCQs with explanations and an MCQ practice test.', gsa_body, 'css'))
if POLSCI:   # Political Science hub: exam guide, topics by paper, MCQ practice
    def _ps_rows(paper):
        out = ''
        for t in POLSCI['topics']:
            if t['paper'] != paper: continue
            _s, _t = TOPIC[(POLSCI_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    _guide = re.sub(r'(<table>.*?</table>)', r'<div class="scroll">\1</div>', POLSCI['guide'], flags=re.S)
    ps_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Political Science</p>
<h1>Political Science for CSS and PMS: Notes, MCQs and Exam Guide</h1><p>Political Science is a 200-mark optional subject in Group I of the CSS examination (two papers) and one of the optional subjects for PMS Paper XI. Here are notes on the full FPSC syllabus, MCQs with explanations for every topic, past CSS questions and a guide to writing a twenty-mark answer.</p>
<div class="btns"><a class="btn red" href="exams/css-political-science-paper-1.html">Paper I MCQ practice</a><a class="btn" href="exams/css-political-science-paper-2.html">Paper II MCQ practice</a><a class="btn ghost" href="#guide">Exam guide</a><a class="btn ghost" href="css-past-papers/political-science.html">CSS past papers</a><a class="btn ghost" href="{syl('political-science')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>Paper I: political theory and institutions</h2><p class="note">Section A: Western and Muslim political thought. Section B: the state, concepts, comparative politics, participation, institutions, forms of government, ideologies and local government.</p>{_ps_rows('I')}</div></section>
<section class="band soft"><div class="wrap"><h2>Paper II: comparative systems, Pakistan and international relations</h2><p class="note">Section A: the USA, UK, France and Germany, and global and regional integration. Section B: Turkey, Iran, Malaysia, India and China, the freedom movement, government and politics in Pakistan, and international relations.</p>{_ps_rows('II')}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(POLSCI_NAME)}.html#testmount">Mixed test from all topics</a></div></div></section>
<section class="band" id="guide"><div class="wrap"><h2>Exam guide and past papers</h2><article class="notes prose">{_guide}</article>
<p class="notice" style="margin-top:20px">PMS candidates: Paper XI is a written optional paper of 100 marks; the same notes cover it. CSS past papers of every optional subject are on <a href="{FPSC_PAPERS}" target="_blank" rel="noopener">FPSC’s Previous Question Papers page</a>.</p></div></section>
{yt_band()}"""
    write('political-science.html', page('political-science.html', 'Political Science for CSS and PMS: Notes, MCQs and Exam Guide | Justujuu',
          'Free CSS and PMS Political Science preparation: notes on the full FPSC syllabus (Paper I and II), MCQs with explanations, past CSS questions, answer outlines and MCQ practice tests.', ps_body, 'css'))
if EPC:   # English Precis and Composition hub: paper guide, topics by part, MCQ practice
    def _epc_rows(names):
        out = ''
        for n in names:
            if (EPC_NAME, n) not in TOPIC: continue
            _s, _t = TOPIC[(EPC_NAME, n)]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(_t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    _epc_guide = tbl(['Question', 'What it asks', 'Marks'], [
        ['Part I (MCQs)', '20 MCQs on an OMR sheet in the first 30 minutes, no negative marking; in 2026, ten synonyms and ten antonyms', '20'],
        ['Precis', 'Shorten a passage (about 100 words in 2026) and give it a title: 15 for the precis, 5 for the title', '20'],
        ['Comprehension', 'One passage, five questions of 4 marks each', '20'],
        ['Sentence correction', 'Correct five of eight sentences with the fewest changes; two or three test punctuation', '10'],
        ['Punctuation and prepositions', 'Punctuate a paragraph, and fill in prepositions in five sentences (2026 pattern)', '10'],
        ['Pairs of words', 'Use five of eight confusable pairs in sentences that show the difference', '10'],
        ['Translation', 'Urdu into English, keeping figurative and idiomatic expressions (a short paragraph in 2026)', '10']])
    _pg = re.sub(r'(<table>.*?</table>)', r'<div class="scroll">\1</div>', EPC_PMS_GUIDE, flags=re.S)
    _pg = re.sub(r'<(/?)h3', r'<\1h4', _pg)
    _pg = re.sub(r'<(/?)h2', r'<\1h3', _pg)
    _epc_pms = (f'<section class="band" id="pms"><div class="wrap prose" style="max-width:1000px"><h2>PMS Paper IV: the PPSC English paper</h2>'
                f'<p>PPSC’s English paper (precis, comprehension, grammar and translation) tests the same skills as the CSS paper, with a few differences set out below. All the notes and MCQs on this page serve both.</p>'
                f'<div class="btns"><a class="btn red" href="exams/ppsc-pms-english.html">PMS Paper IV practice (25 MCQs)</a><a class="btn ghost" href="pms-syllabus.html">PMS syllabus</a></div>{_pg}</div></section>') if EPC_PMS_GUIDE else ''
    epc_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="english.html">CSS English</a> › Precis and Composition</p>
<h1>English Precis and Composition: Notes, MCQs and Paper Guide</h1><p>English (Precis and Composition) is a compulsory 100-mark CSS paper, and PMS Paper IV (PPSC) is a paper of the same kind. Here are notes on every topic of the two syllabi, with rules, word lists and worked examples, MCQs with an explanation for every answer, and MCQ practice for Part I.</p>
<div class="btns"><a class="btn red" href="exams/css-english-precis-composition.html">MCQ practice (20 MCQs, 30 minutes)</a><a class="btn" href="english/precis-corner.html">Precis and Composition corner</a><a class="btn ghost" href="#guide">CSS paper guide</a><a class="btn ghost" href="#pms">PMS Paper IV</a><a class="btn ghost" href="css-past-papers/english-precis-and-composition.html">CSS past papers</a><a class="btn ghost" href="{syl('english-precis-and-composition')}" target="_blank" rel="noopener">CSS syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>Precis, comprehension and translation</h2>{_epc_rows(['Precis Writing', 'Reading Comprehension', 'Translation from Urdu into English'])}</div></section>
<section class="band soft"><div class="wrap"><h2>Vocabulary and usage</h2>{_epc_rows(['Vocabulary: Synonyms and Antonyms', 'Phrasal Verbs, Idioms and Proverbs', 'Pairs of Words', 'Grouping of Words'])}</div></section>
<section class="band"><div class="wrap"><h2>Grammar, punctuation and correction</h2>{_epc_rows(['Tenses and Subject-Verb Agreement', 'Verbs', 'Articles and Determiners', 'Prepositions', 'Conjunctions and Sentence Structure', 'Punctuation', 'Sentence Correction'])}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(EPC_NAME)}.html#testmount">Mixed test from all topics</a></div></div></section>
<section class="band soft" id="guide"><div class="wrap prose"><h2>The paper, question by question</h2>{_epc_guide}
<h3>How to prepare</h3><ul><li>Learn ten new words a day from the word lists in the Vocabulary notes, with their opposites: Part I is all vocabulary in recent papers.</li><li>Write one precis and one comprehension a week against the clock, then check them with the rules in the notes.</li><li>Keep a notebook of your own mistakes in tense, articles and prepositions; most correction sentences test the same few rules.</li><li>Translate a short Urdu paragraph twice a week, aiming for natural English, not word-for-word.</li><li>For timed exercises checked on the spot and full mock papers, use the <a href="english/precis-corner.html">Precis and Composition corner</a> of the CSS English module.</li></ul>
<p class="note">Pass mark: 40% in this paper. Check the latest pattern on the FPSC website close to your exam.</p></div></section>
{_epc_pms}{yt_band()}"""
    write('english-precis-composition.html', page('english-precis-composition.html', 'English Precis and Composition for CSS and PMS: Notes, MCQs and Paper Guide | Justujuu',
          'Free CSS English (Precis and Composition) and PMS Paper IV English preparation: notes on every FPSC syllabus topic, MCQs with explanations, synonyms and antonyms practice, and a question-by-question paper guide.', epc_body, 'english'))
if ETH:   # PMS Ethics hub: topics, the paper's pattern (from the notes), practice and the PPSC syllabus
    def _et_rows(nums):
        out = ''
        for n in nums:
            k = (ETH_NAME, ETH['topics'][n - 1]['name'])
            if k not in TOPIC: continue
            _s, _t = TOPIC[k]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(_t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    _eg = re.sub(r'(<table>.*?</table>)', r'<div class="scroll">\1</div>', ETH.get('guide', ''), flags=re.S)
    _eg = re.sub(r'<(/?)h3', r'<\1h4', _eg); _eg = re.sub(r'<(/?)h2', r'<\1h3', _eg)
    et_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="pms.html">PMS</a> › Ethics</p>
<h1>PMS Ethics for Non-Muslim Candidates (Paper VI): Notes, MCQs and Guide</h1><p>Non-Muslim candidates take Ethics instead of Islamic Studies as Paper VI of PPSC’s Combined Competitive Examination: 100 marks, with 25 marks of MCQs and 75 of written answers. Here are notes on all six topics of PPSC’s syllabus, MCQs with an explanation for every answer, and MCQ practice for the objective part.</p>
<div class="btns"><a class="btn red" href="exams/ppsc-pms-ethics.html">Paper VI MCQ practice (25 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="assets/files/pms-syllabus/paper-6-ethics-non-muslim-candidates.pdf" target="_blank" rel="noopener">PPSC syllabus (PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>Ethics, morality and moral theory</h2>{_et_rows([1, 2, 3, 4])}</div></section>
<section class="band soft"><div class="wrap"><h2>Ethics in society and the teachings of the religions</h2>{_et_rows([5, 6, 7])}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(ETH_NAME)}.html#testmount">Mixed test from all topics</a></div></div></section>
<section class="band" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and a plan</h2>{_eg}</div></section>
{yt_band()}"""
    write('pms-ethics.html', page('pms-ethics.html', 'PMS Ethics for Non-Muslim Candidates (Paper VI): Notes, MCQs and Guide | Justujuu',
          'Free PPSC PMS Ethics (for non-Muslim candidates) preparation: notes on all six syllabus topics, MCQs with explanations and a 25-MCQ practice test.', et_body, 'exams'))
if PMSU:   # PMS Urdu hub: topics, the paper's outline (Urdu), practice and the PPSC syllabus
    def _pu_rows(names):
        out = ''
        for n in names:
            k = (PMSU_NAME, PMSU_TN[n])
            if k not in TOPIC: continue
            _s, _t = TOPIC[k]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(_t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    _pg = re.sub(r'(<table>.*?</table>)', r'<div class="scroll">\1</div>', PMSU.get('guide', ''), flags=re.S)
    _pg = re.sub(r'<(/?)h3', r'<\1h4', _pg); _pg = re.sub(r'<(/?)h2', r'<\1h3', _pg)
    pu_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="pms.html">PMS</a> › Urdu</p>
<h1>PMS Urdu (Paper V): Notes, MCQs and Guide</h1><p>Urdu (compulsory) is Paper V of PPSC’s Combined Competitive Examination: 100 marks in three hours, all written. Here are notes in Urdu on every part of the paper, MCQs with an explanation for every answer, and practice for the grammar, usage, idioms and proverbs it tests.</p>
<p lang="ur" dir="rtl" class="urline">اردو (لازمی): مضمون، تلخیص، فہمِ عبارت، قواعد، جملوں کی اصلاح، محاورات و ضرب الامثال اور ترجمہ</p>
<div class="btns"><a class="btn red" href="exams/ppsc-pms-urdu.html">Urdu MCQ practice</a><a class="btn ghost" href="#guide">Paper guide (Urdu)</a><a class="btn ghost" href="assets/files/pms-syllabus/paper-5-urdu.pdf" target="_blank" rel="noopener">PPSC syllabus (PDF)</a><a class="btn ghost" href="notes/urdu-zaban-o-adab.html">Urdu Zaban o Adab notes</a></div></div></section>
<section class="band"><div class="wrap"><h2>Essay, precis and translation</h2>{_pu_rows(['Urdu Essay', 'Precis and Comprehension', 'Translation from English into Urdu'])}</div></section>
<section class="band soft"><div class="wrap"><h2>Grammar and correction</h2>{_pu_rows(['Tenses and Verbs', 'Particles and Punctuation', 'Nouns, Gender, Number and Spelling', 'Sentence Correction'])}</div></section>
<section class="band"><div class="wrap"><h2>Words, idioms and proverbs</h2>{_pu_rows(['Antonyms, Synonyms and Grouping of Words', 'Idioms and Proverbs'])}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(PMSU_NAME)}.html#testmount">Mixed test from all topics</a></div></div></section>
<section class="band soft" id="guide"><div class="wrap"><h2>The paper and how to prepare</h2><article class="notes prose" lang="ur" dir="rtl">{_pg}</article></div></section>
{yt_band()}"""
    write('pms-urdu.html', page('pms-urdu.html', 'PMS Urdu (Paper V): Notes, MCQs and Guide | Justujuu',
          'Free PPSC PMS Urdu (compulsory) preparation: notes in Urdu on essay, precis, comprehension, grammar, correction, idioms, proverbs and translation, with MCQs and explanations.', pu_body, 'exams', urdu=True))
if ELT:   # English Literature hub: twelve sections in four groups, guide, MCQ practice
    def _elt_rows(rng):
        out = ''
        for n in rng:
            t = ELT['topics'][n]
            if (ELT_NAME, t['name']) not in TOPIC: continue
            _s, _t = TOPIC[(ELT_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["num"])}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    elt_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › English Literature</p>
<h1>English Literature for CSS: Notes, MCQs and Guide</h1><p>English Literature is a 100-mark optional subject in Group V of the CSS examination. Here are notes on all twelve sections of the FPSC syllabus, author by author, with summaries, themes, characters, critical views, public-domain extracts, summary boxes and model outlines, MCQs with an explanation for every answer (past CSS questions marked with their year) and a 20-MCQ practice.</p>
<div class="btns"><a class="btn red" href="exams/css-english-literature.html">CSS MCQ practice (20 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/english-literature.html">CSS past papers</a><a class="btn ghost" href="{syl('english-literature')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>Essays and short stories</h2>{_elt_rows(range(0, 2))}<h2>Poetry</h2>{_elt_rows(range(2, 5))}<h2>Drama</h2>{_elt_rows(range(5, 8))}</div></section>
<section class="band soft"><div class="wrap"><h2>Novels</h2>{_elt_rows(range(8, 10))}<h2>Literary theory and criticism</h2>{_elt_rows(range(10, 12))}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(ELT_NAME)}.html#testmount">Mixed test from all sections</a></div></div></section>
<section class="band" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>One paper of 100 marks in three hours: 20 MCQs (20 marks) in the first 30 minutes on an OMR sheet, with no negative marking, then four written questions of 20 marks each.</li>
<li>FPSC’s syllabus gives essays and short stories 10 marks each, and poetry, drama, novels and literary theory 20 each. Recent MCQs ask about the prescribed texts themselves (characters, scenes, famous lines, symbols and themes), the authors’ movements and prizes, literary terms and devices, and the critics and theorists.</li>
<li>“None of these” is sometimes the right answer in FPSC papers, so read every option before choosing it.</li>
<li>Read the prescribed texts themselves, not only summaries. Written answers gain from a clear thesis, close reference to the text (short quotations from public-domain works, paraphrase otherwise), the views of named critics and a short conclusion. Each notes chapter lists its past CSS questions, with model outlines.</li></ul>
<p>Also useful: <a href="english.html">CSS English</a> (Essay and Precis), and <a href="philosophy-css.html">Philosophy</a> for Transcendentalism, existentialism and the theorists.</p></div></section>
{yt_band()}"""
    write('english-literature-css.html', page('english-literature-css.html', 'English Literature for CSS: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          'Free CSS English Literature preparation: notes on all twelve sections of the FPSC syllabus, author by author, MCQs with explanations including past CSS questions, and a 20-MCQ practice.', elt_body, 'css'))
for _c in CSL:   # CSS Law, Mercantile Law, Muslim Law and Jurisprudence hubs: sections in groups, guide, MCQ practice
    def _csl_rows(rng, c=_c):
        out = ''
        for n in rng:
            t = c['data']['topics'][n]
            if (c['name'], t['name']) not in TOPIC: continue
            _s, _t = TOPIC[(c['name'], t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["num"])}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    _grp = ''.join(f'<section class="band{" soft" if i % 2 else ""}"><div class="wrap"><h2>{e(g)}</h2>{_csl_rows(r)}</div></section>' for i, (g, r) in enumerate(_c['groups']))
    _tips = ''.join(f'<li>{e(x)}</li>' for x in _c['tips'])
    _body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › {e(_c['short'])}</p>
<h1>{e(_c['short'])} for CSS: Notes, MCQs and Guide</h1><p>{e(_c['short'])} is a {_c['marks']}-mark optional subject in Group {_c.get('group', 'VI')} of the CSS examination{', in two papers of 100 marks' if len(_c['xs']) > 1 else ''}. Here are notes on every section of the FPSC syllabus ({e(_c['desc'])}), with {e(_c.get('what', 'the text of the main provisions, leading cases, summary boxes and model outlines'))}, MCQs with an explanation for every answer (past CSS questions marked with their year) and {'a 20-MCQ practice for each paper' if len(_c['xs']) > 1 else 'a 20-MCQ practice'}.</p>
<div class="btns">{''.join(f'<a class="btn red" href="exams/{x["slug"]}.html">{(x["label"] + ": ") if x["label"] else "CSS "}MCQ practice (20 MCQs)</a>' for x in _c['xs'])}<a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/{_c['fslug']}.html">CSS past papers</a><a class="btn ghost" href="{syl(_c['fslug'])}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
{_grp}
<section class="band"><div class="wrap"><div class="btns"><a class="btn" href="mcqs/{slugify(_c['name'])}.html#testmount">Mixed test from all sections</a></div></div></section>
<section class="band soft" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>{e(_c['paper']) if _c.get('paper') else (('Two papers of 100 marks, each in three hours' if len(_c['xs']) > 1 else 'One paper of 100 marks in three hours') + ': 20 MCQs (20 marks) in the first 30 minutes on an OMR sheet, with no negative marking, then written questions for 80 marks.')}</li>
{_tips}
{'' if _c.get('nomcq') else '<li>“None of these” is sometimes the right answer in FPSC papers, so read every option before choosing it.</li>'}
<li>Each notes chapter lists its past CSS questions, with model outlines. Some published answer keys to past MCQs are doubtful; where the text of the law or a reliable source says otherwise, our answer follows it and the explanation says why.</li></ul>
<p>Also useful: {_c['also']}.</p></div></section>
{yt_band()}"""
    write(_c['hub'], page(_c['hub'], f'{_c["short"]} for CSS: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          f'Free CSS {_c["short"]} preparation: notes on every section of the FPSC syllabus, MCQs with explanations including past CSS questions, and {"a 20-MCQ practice for each paper" if len(_c["xs"]) > 1 else "a 20-MCQ practice"}.', _body, 'css'))
if PHL:   # Philosophy hub: twelve sections in five groups (those still to come marked), guide, MCQ practice
    def _phl_rows(rng):
        out = ''
        for n in rng:
            t = PHL['topics'][n]
            if (PHL_NAME, t['name']) not in TOPIC:
                c = next((c for c in PHL_BOOK['chapters'] if c['title'] == t['name']), None) if PHL_BOOK else None
                out += (f'<div class="topic"><a class="t" href="{c["path"]}">{e(t["num"])}. {e(t["name"])}</a><span class="n">Notes · MCQs coming soon</span></div>' if c else
                        f'<div class="topic"><span class="t">{e(t["num"])}. {e(t["name"])}</span><span class="muted" style="font-size:.9rem">Coming soon</span></div>')
                continue
            _s, _t = TOPIC[(PHL_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["num"])}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    phl_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Philosophy</p>
<h1>Philosophy for CSS: Notes, MCQs and Guide</h1><p>Philosophy is a 100-mark optional subject in Group VI of the CSS examination. Here are notes that follow the FPSC syllabus thinker by thinker, with arguments, key terms, criticisms, public-domain extracts, summary boxes and model outlines, MCQs with an explanation for every answer (past CSS questions marked with their year) and a 20-MCQ practice. Notes cover all twelve sections; MCQs are ready for the first sections and the rest are coming.</p>
<div class="btns"><a class="btn red" href="exams/css-philosophy.html">CSS MCQ practice (20 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/philosophy.html">CSS past papers</a><a class="btn ghost" href="{syl('philosophy')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>What philosophy is, and its methods</h2>{_phl_rows(range(0, 2))}<h2>Theories of knowledge</h2>{_phl_rows(range(2, 5))}<h2>Ontology and ethics</h2>{_phl_rows(range(5, 8))}</div></section>
<section class="band soft"><div class="wrap"><h2>Muslim thinkers</h2>{_phl_rows(range(8, 10))}<h2>Contemporary movements</h2>{_phl_rows(range(10, 12))}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(PHL_NAME)}.html#testmount">Mixed test from all sections</a></div></div></section>
<section class="band" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>One paper of 100 marks in three hours: 20 MCQs (20 marks) in the first 30 minutes on an OMR sheet, with no negative marking, then four written questions of 20 marks each, chosen from seven.</li>
<li>Recent MCQs ask about thinkers and their books, famous doctrines and sayings (esse est percipi, monads, the verification principle, the difference principle), schools and terms (rationalism, empiricism, pragmatism, teleology, reductionism, Stoicism), ethics (Aristotle, Hobbes, Kant, Bentham, Mill, Rawls) and Muslim philosophy (the Mu’tazilites, al-Farabi, Ibn Rushd, al-Ghazali, Ibn Khaldun, Iqbal).</li>
<li>“None of these” is often the last option and, in the 2025 and 2026 papers, it was the right answer in several questions, so read every option before choosing it.</li>
<li>Written answers gain from a clear statement of the thinker’s position, the argument behind it, the main criticisms and a comparison with a rival view. Each notes chapter lists its past CSS questions, with model outlines.</li></ul>
<p>Also useful: <a href="islamic-history-css.html">Islamic History and Culture</a> for the Muslim philosophers, <a href="political-science.html">Political Science</a> for political thought (Plato, Aristotle, Hobbes, Locke, Rousseau, Mill, Rawls) and <a href="psychology-css.html">Psychology</a>.</p></div></section>
{yt_band()}"""
    write('philosophy-css.html', page('philosophy-css.html', 'Philosophy for CSS: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          'Free CSS Philosophy preparation: notes on the FPSC syllabus thinker by thinker, MCQs with explanations including past CSS questions, and a 20-MCQ practice.', phl_body, 'css'))
# ---------- GRE diagnostic test (owner, 28 Dec 2026): 32 questions in eight areas, a report of strong and weak areas,
# a strategy for each area and a preparation-time estimate from the student's target and daily hours ----------
GRE_DIAG_AREAS = [   # key, section, name, picks (question sources; never mock-test questions, GRE audit 28 Dec 2026), advice, links
    ('vocab', 'Verbal', 'Vocabulary', ['Drills, question 64', 'Drills, question 71', 'Drills, question 78', 'Drills, question 80'],
     'Learn 10–15 words a day from the vocabulary bank in word groups, and test yourself on the word-meaning practice every second day. Words met in context stay longer: note each new word from your reading with its sentence.',
     [('gre/vocabulary.html', 'Vocabulary: word groups and roots'), ('gre/vocabulary-bank.html', 'Vocabulary bank'), ('T:Vocabulary: Word Meanings A–C', 'Word-meaning practice')]),
    ('tc', 'Verbal', 'Text completion', ['Practice bank, question 61', 'Practice bank, question 63', 'Practice bank, question 65', 'Practice bank, question 73'],
     'Read the whole sentence before the choices, mark the signal words (although, because, but, a colon), write your own word for the blank, then pick the choice closest to it.',
     [('gre/text-completion-sentence-equivalence.html', 'Text completion and sentence equivalence'), ('T:Text Completion: One Blank', 'Text completion practice'), ('gre/drills.html', 'Drills: prediction set')]),
    ('rc', 'Verbal', 'Reading comprehension', ['Reading practice, question 1', 'Reading practice, question 4', 'Practice bank, question 90', 'Practice bank, question 96'],
     'Read for the author’s purpose and the structure of the passage: sum up each paragraph in a few words, and prove every answer from a line in the text. Read one long article a day (science, history, economics).',
     [('gre/reading-comprehension.html', 'Reading comprehension'), ('gre/reading-practice.html', 'Reading practice'), ('T:Reading Comprehension and Arguments', 'Reading practice online')]),
    ('arg', 'Verbal', 'Critical reasoning (arguments)', ['Reading practice, question 21', 'Reading practice, question 23', 'Practice bank, question 94', 'Practice bank, question 99'],
     'For every argument, find the conclusion and the evidence, then the gap between them: a correlation taken as a cause, an unrepresentative sample, another explanation, a changed base number.',
     [('gre/critical-reasoning.html', 'Critical reasoning and arguments'), ('gre/practice.html?set=arg', 'Critical reasoning practice'), ('T:Critical Reasoning: Arguments', 'Argument questions online'), ('gre/reading-comprehension.html#argument-analysis', 'Argument analysis')]),
    ('arith', 'Quantitative', 'Arithmetic', ['Justujuu practice, computed (reverse percent 2)', 'Practice bank, question 12', 'Justujuu practice, computed (successive 1)', 'Justujuu practice, computed (ratio chain 3)'],
     'Rework percentages, ratios, remainders and number properties from the arithmetic chapter, learn the formula sheet, and do mental-maths drills before reaching for the calculator.',
     [('gre/arithmetic.html', 'Arithmetic'), ('gre/planner-and-formulas.html', 'Formula sheet'), ('T:Problem Solving: One Answer', 'Problem-solving practice')]),
    ('alg', 'Quantitative', 'Algebra', ['Drills, question 22', 'Justujuu practice, computed (lin system 1)', 'Justujuu practice, computed (roots 2)', 'Justujuu practice, computed (qc sum sq 1)'],
     'Practise equations, identities, exponents and inequalities; in comparison questions, test 0, negative numbers and fractions before deciding.',
     [('gre/algebra.html', 'Algebra'), ('gre/quantitative-question-types.html', 'Question types and traps'), ('T:Quantitative Comparison', 'Quantitative comparison practice')]),
    ('geo', 'Quantitative', 'Geometry', ['Justujuu practice, computed (circ area 1)', 'Justujuu practice, computed (sector 3)', 'Justujuu practice, computed (perp line 2)', 'Justujuu practice, computed (qc square circle 1)'],
     'Learn the triangle, circle and solid formulas, the special right triangles and the Pythagorean triples; never trust a figure’s look, only its stated facts.',
     [('gre/geometry.html', 'Geometry'), ('gre/planner-and-formulas.html', 'Formula sheet'), ('T:Problem Solving: One Answer', 'Problem-solving practice')]),
    ('data', 'Quantitative', 'Data analysis', ['Drills, question 31', 'Justujuu practice, computed (normal pct 1)', 'Drills, question 37', 'Justujuu practice, computed (qc sd 1)'],
     'Revise mean, median, standard deviation, counting and probability, and practise reading tables and graphs quickly from the word-problems and data-set chapter.',
     [('gre/data-analysis.html', 'Data analysis'), ('gre/word-problems.html', 'Word problems and data sets'), ('T:Quantitative Comparison', 'Quantitative comparison practice')]),
]
if GRE:
    _gsrc = {q.get('src'): q for sj in data if sj.get('gre') for t in sj['topics'] for q in t['qs']}
    _dq, _dhtml, _dn = [], {'Verbal': '', 'Quantitative': ''}, 0
    for _gk, _gs, _gn2, _gp, _ga, _gl in GRE_DIAG_AREAS:
        for _gsr in _gp:
            q = _gsrc.get(_gsr)
            if not q: print('GRE WARNING: diagnostic question not found:', _gsr); continue
            _dn += 1
            stem = q['q']
            psg, _, ask = stem.rpartition('\n\n')
            body = (f'<div class="gdpsg">{e(psg)}</div>' if psg and len(psg) > 120 else '') + f'<p class="gdq"><b>{_dn}.</b> <span>{e(ask if psg and len(psg) > 120 else stem)}</span></p>'
            opts = ''.join(f'<label class="gdo"><input type="radio" name="q{_dn}" value="{j}"> <span class="bub">{"ABCDE"[j]}</span> <span>{e(o)}</span></label>' for j, o in enumerate(q['o']))
            _dhtml[_gs] += f'<fieldset class="gdf" id="gq{_dn}"><legend class="sr">Question {_dn}</legend>{body}<div class="gdopts">{opts}</div></fieldset>'
            _dq.append({'n': _dn, 'k': _gk, 'a': q['a'], 'o': q['o'][q['a']], 'ex': q.get('ex', '')})
    def _glink(h, up):
        if h.startswith('T:'):
            t = TOPIC.get((GRE_NAME, h[2:]))
            return up + t[1]['path'] if t else up + 'gre.html#practice'
        return up + h
    _dareas = [{'k': k, 's': s, 'n': n, 'adv': a, 'l': [[_glink(h, '../'), lab] for h, lab in ls]} for k, s, n, p, a, ls in GRE_DIAG_AREAS]
    GRE_DIAG_N = _dn
    _dj = json.dumps({'q': _dq, 'areas': _dareas}, ensure_ascii=False).replace('</', '<\\/')
    _dbody = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../index.html">Home</a> › <a href="../gre.html">GRE</a> › Diagnostic test</p>
<h1>GRE Diagnostic Test: Find Your Level and Your Study Time</h1><p>Answer questions in the GRE’s formats, eight areas of Verbal and Quantitative Reasoning, in about 45 minutes. At the end you get a report: your strong and weak areas, your starting level in each section, a strategy for each area, and an estimate of how many weeks of preparation you need for your target score.</p>
<div class="btns"><a class="btn red" href="#gdstart">Start the diagnostic</a><a class="btn ghost" href="../gre.html">GRE preparation home</a></div></div></section>
<section class="band"><div class="wrap" style="max-width:860px">
<div id="gdlast"></div>
<div class="gdintro" id="gdstart"><h2>Before you start</h2><ul>
<li>Work as in the real test: no notes, a basic calculator for Quantitative only, and scrap paper.</li>
<li>About 45 minutes in all. The clock below only shows the time taken; nothing stops you.</li>
<li>Skip nothing: a guess costs nothing on the GRE, and a blank tells the report less.</li>
<li>Analytical Writing is not part of this diagnostic; the report tells you how to check it.</li></ul>
<p class="note">The questions are original practice questions in ETS’s formats, not ETS questions, and the report gives practice marks, not GRE scores. For an official score estimate, take ETS’s free POWERPREP tests.</p>
<button class="btn red" type="button" id="gdgo">Begin: start the clock</button></div>
<form id="gdform" hidden><div class="gdclock" aria-live="off">Time taken: <b id="gdt">0:00</b> · suggested 45:00</div>
<h2>Part 1: Verbal Reasoning</h2><p class="note">Vocabulary, text completion, reading comprehension and arguments. Choose one answer for each question.</p>{_dhtml['Verbal']}
<h2>Part 2: Quantitative Reasoning</h2><p class="note">Arithmetic, algebra, geometry and data analysis. In comparisons, decide whether Quantity A or B is greater, they are equal, or the relationship cannot be determined.</p>{_dhtml['Quantitative']}
<p id="gdwarn" class="notice" hidden></p><button class="btn red" type="submit">Finish and see my report</button></form>
<div id="gdreport" hidden></div>
</div></section>
<script>(function(){{
var D={_dj};
var $=function(s,r){{return (r||document).querySelector(s);}},esc=function(s){{return String(s).replace(/[&<>"]/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c];}});}};
var KEY='jj_gre_diag',t0=0,tick=null;
function band(p){{return p<.25?[135,143]:p<.45?[142,149]:p<.6?[148,154]:p<.75?[153,158]:p<.9?[157,163]:[162,168];}}
function level(p){{return p<.4?'Beginner':p<.6?'Developing':p<.8?'Intermediate':'Advanced';}}
function status(o){{if(o.a<2)return ['Not judged: too few answered','gdna'];var p=o.c/o.a;return p>=.75?['Strong','gdok']:p>=.5?['Developing','gdmid']:['Weak','gdlow'];}}
function cell(o){{return o.c+' right of '+o.a+' answered'+(o.sk?' · '+o.sk+' skipped':'');}}
function fmt(s){{s=Math.round(s);return Math.floor(s/60)+':'+('0'+s%60).slice(-2);}}
function save(r){{try{{localStorage.setItem(KEY,JSON.stringify(r));}}catch(e){{}}}}
function load(){{try{{return JSON.parse(localStorage.getItem(KEY)||'null');}}catch(e){{return null;}}}}
function sel(id,vals,def,suf){{return '<select id="'+id+'">'+vals.map(function(v){{return '<option value="'+v+'"'+(v==def?' selected':'')+'>'+v+(suf||'')+'</option>';}}).join('')+'</select>';}}
function report(r,fresh){{
  var A=D.areas,by={{}},sec={{Verbal:[0,0],Quantitative:[0,0]}};
  A.forEach(function(a){{by[a.k]={{c:r.areas[a.k]||0,t:4,a:4,sk:0}};sec[a.s][0]+=by[a.k].c;sec[a.s][1]+=4;}});
  if(r.ans)D.q.forEach(function(q,i){{if(r.ans[i]<0&&by[q.k]){{by[q.k].a--;by[q.k].sk++;}}}});   // skipped: not a mistake, not a weakness
  var skips=D.q.filter(function(q,i){{return r.ans&&r.ans[i]<0;}}).length;
  var pv=sec.Verbal[0]/sec.Verbal[1],pq=sec.Quantitative[0]/sec.Quantitative[1],bv=band(pv),bq=band(pq),all=(sec.Verbal[0]+sec.Quantitative[0])/(sec.Verbal[1]+sec.Quantitative[1]);
  var rate=function(a){{var o=by[a.k];return o.a<2?2:o.c/o.a;}};
  var order=A.slice().sort(function(x,y){{return rate(x)-rate(y);}});
  var weak=order.filter(function(a){{return status(by[a.k])[1]==='gdlow';}}),strong=order.filter(function(a){{return status(by[a.k])[1]==='gdok';}}),nj=order.filter(function(a){{return status(by[a.k])[1]==='gdna';}});
  var h='<h2>Your GRE diagnostic report</h2><p class="note">Taken '+new Date(r.ts).toLocaleDateString('en-GB',{{day:'numeric',month:'long',year:'numeric'}})+(r.secs?' · time taken '+fmt(r.secs):'')+'</p>';
  h+='<div class="gdsum"><div><b>Verbal</b><span class="gdbig">'+sec.Verbal[0]+'/'+sec.Verbal[1]+'</span>'+level(pv)+'</div><div><b>Quantitative</b><span class="gdbig">'+sec.Quantitative[0]+'/'+sec.Quantitative[1]+'</span>'+level(pq)+'</div></div>';
  h+='<p class="note">These are practice marks from a short test, not GRE scores (ETS scores each section 130–170). Only ETS’s free POWERPREP tests give an official estimate of your score.'+(skips?' You skipped '+skips+' question'+(skips>1?'s':'')+'. Skipped questions are shown on their own: an area is rated on the questions you answered, and a skip is never counted as a weakness.':'')+'</p>';
  h+='<h3>Area by area</h3><table class="gdtab"><thead><tr><th>Area</th><th>Correct</th><th>Status</th></tr></thead><tbody>'+A.map(function(a){{var s=status(by[a.k]);return '<tr><td>'+esc(a.s.charAt(0))+' · '+esc(a.n)+'</td><td>'+cell(by[a.k])+'</td><td><span class="gdst '+s[1]+'">'+s[0]+'</span></td></tr>';}}).join('')+'</tbody></table>';
  h+='<p><b>Your strengths:</b> '+(strong.length?strong.map(function(a){{return esc(a.n);}}).join(', '):'none yet: every area needs work, so start with the foundations.')+'<br><b>Work on first:</b> '+(weak.length?weak.map(function(a){{return esc(a.n);}}).join(', '):'no area is weak; raise your developing areas and practise speed.')+(nj.length?'<br><b>Not judged</b> (you skipped most of these): '+nj.map(function(a){{return esc(a.n);}}).join(', ')+'. Try them again before you plan.':'')+'</p>';
  h+='<h3>Your strategy, weakest area first</h3>';
  if(all<.4) h+='<p class="gdtip"><b>Start with the basics.</b> Your overall score suggests building foundations first: work through <a href="foundations.html">Foundations: maths and English from the beginning</a> and its self-test before the GRE topics.</p>';
  order.forEach(function(a){{var s=status(by[a.k]);h+='<div class="gdarea '+s[1]+'"><p><b>'+esc(a.n)+'</b> <span class="gdst '+s[1]+'">'+s[0]+' · '+cell(by[a.k])+'</span></p><p>'+esc(a.adv)+'</p><p class="gdlinks">'+a.l.map(function(l){{return '<a href="'+l[0]+'">'+esc(l[1])+'</a>';}}).join(' · ')+'</p></div>';}});
  h+='<div class="gdarea"><p><b>Analytical Writing</b> <span class="gdst gdmid">Not tested here</span></p><p>Write one timed Issue essay (30 minutes) this week and compare it with the model essays and their self-check list.</p><p class="gdlinks"><a href="analytical-writing.html">Analytical Writing</a> · <a href="model-essays.html">Model essays</a></p></div>';
  h+='<h3>How long will your preparation take?</h3><p>Choose your target scores and the time you can study each day.</p><div class="gdplan">'
    +'<label>Target Verbal '+sel('gdtv',[145,150,153,155,158,160,163,165,168,170],r.tv||Math.min(170,Math.max(150,bv[1]+3)))+'</label>'
    +'<label>Target Quantitative '+sel('gdtq',[145,150,153,155,158,160,163,165,168,170],r.tq||Math.min(170,Math.max(155,bq[1]+3)))+'</label>'
    +'<label>Study time a day '+sel('gdhd',[1,1.5,2,3,4,5],r.hd||2,' h')+'</label>'+'<label>Official Verbal score so far (POWERPREP or a real GRE) '+sel('gdov',['none',140,145,150,153,155,158,160,163,165],r.ov||'none')+'</label>'+'<label>Official Quantitative score so far '+sel('gdoq',['none',140,145,150,153,155,158,160,163,165],r.oq||'none')+'</label></div><div id="gdest"></div>';
  h+='<p class="note">This is a planning estimate by Justujuu’s rule of thumb, not an ETS figure: about 25 hours to learn the test and take the mock tests, about 7 hours for each score point you need to gain in a section, and 8 more hours for each weak area, studying six days a week. Without an official score it starts from a rough level taken from your diagnostic marks, which is not shown as a score; enter your POWERPREP scores once you have them for a better plan.</p>';
  h+='<details class="gdrev"><summary>See the answers and explanations</summary>'+D.q.map(function(q){{var g=r.ans?r.ans[q.n-1]:-1,ok=g===q.a;return '<p><b>'+q.n+'.</b> '+(g<0?'<span class="gdst gdna">Skipped</span>':ok?'<span class="gdst gdok">Right</span>':'<span class="gdst gdlow">Wrong</span>')+' Answer: '+'ABCDE'.charAt(q.a)+') '+esc(q.o)+(q.ex?'<br><span class="note">'+esc(q.ex)+'</span>':'')+'</p>';}}).join('')+'</details>';
  h+='<div class="btns"><a class="btn red" href="../gre.html">Go to the GRE course</a><a class="btn ghost" href="study-plan.html#plans">Study plans</a><a class="btn ghost" href="simulator.html">GRE simulator</a><a class="btn ghost" href="my-progress.html">My GRE progress</a><button class="btn ghost" type="button" id="gdagain">Take the diagnostic again</button></div>';
  var box=$('#gdreport');box.innerHTML=h;box.hidden=false;
  function est(){{
    var tv=+$('#gdtv').value,tq=+$('#gdtq').value,hd=+$('#gdhd').value,ov=$('#gdov').value,oq=$('#gdoq').value,mv=ov!=='none'?+ov:(bv[0]+bv[1])/2,mq=oq!=='none'?+oq:(bq[0]+bq[1])/2,gv=Math.max(0,tv-mv),gq=Math.max(0,tq-mq);
    var hrs=Math.round(25+7*gv+7*gq+8*weak.length),wk=Math.max(3,Math.ceil(hrs/(hd*6))),end=new Date(Date.now()+wk*7*864e5);
    var p1=Math.max(1,Math.round(wk*.4)),p3=Math.max(1,Math.round(wk*.25)),p2=Math.max(0,wk-p1-p3);
    var t='<div class="gdres"><span class="gdbig">'+wk+' weeks</span> about '+hrs+' hours of study at '+hd+' h a day · ready around <b>'+end.toLocaleDateString('en-GB',{{day:'numeric',month:'long',year:'numeric'}})+'</b></div>';
    if(gv>15||gq>15) t+='<p class="gdtip">Your target is far above your starting level in '+(gv>15&&gq>15?'both sections':gv>15?'Verbal':'Quantitative')+'. It is possible, but plan a retake (ETS allows one every 21 days) or study more hours a day.</p>';
    if(wk>26) t+='<p class="gdtip">That is more than six months. Consider studying more hours a day, or a lower target for your first attempt.</p>';
    t+='<ol class="gdph"><li><b>Weeks 1–'+p1+': fix your weak areas.</b> '+(weak.length?weak.map(function(a){{return esc(a.n);}}).join(', '):'your developing areas')+(all<.4?', after the Foundations chapter':'')+'. Learn the notes, then do the matching practice.</li>'
      +(p2?'<li><b>Weeks '+(p1+1)+'–'+(p1+p2)+': all areas.</b> Daily vocabulary, timed sets of mixed questions, one essay a week, and a mistake log you redo two days later.</li>':'')
      +'<li><b>Last '+p3+' week'+(p3>1?'s':'')+': mock tests.</b> Take the ten mock tests in the <a href="simulator.html">GRE simulator</a>, one or two a week, review every mistake, then ETS’s free POWERPREP Test 2 (timed) in the final week. Book your test date for after this stage; ETS online booking closes two days before the test.</li></ol>';
    $('#gdest').innerHTML=t;r.tv=tv;r.tq=tq;r.hd=hd;r.ov=ov;r.oq=oq;r.wk=wk;r.pct=Math.round(100*all);save(r);
  }}
  ['#gdtv','#gdtq','#gdhd','#gdov','#gdoq'].forEach(function(s){{$(s).addEventListener('change',est);}});est();
  $('#gdagain').addEventListener('click',function(){{box.hidden=true;$('#gdform').reset();$('#gdform').hidden=true;$('#gdstart').hidden=false;$('#gdlast').innerHTML='';location.hash='gdstart';}});
  if(fresh){{box.scrollIntoView({{block:'start'}});if(window.gtag)gtag('event','gre_diagnostic_complete',{{verbal:sec.Verbal[0],quant:sec.Quantitative[0],weeks:r.wk}});}}
}}
$('#gdgo').addEventListener('click',function(){{$('#gdstart').hidden=true;$('#gdform').hidden=false;t0=Date.now();tick=setInterval(function(){{$('#gdt').textContent=fmt((Date.now()-t0)/1000);}},1000);$('#gq1').scrollIntoView({{block:'start'}});}});
$('#gdform').addEventListener('submit',function(ev){{ev.preventDefault();
  var ans=D.q.map(function(q){{var c=$('input[name="q'+q.n+'"]:checked');return c?+c.value:-1;}}),blank=ans.filter(function(x){{return x<0;}}).length,w=$('#gdwarn');
  if(blank&&!w.dataset.ok){{w.hidden=false;w.dataset.ok=1;w.textContent=blank+' question'+(blank>1?'s are':' is')+' not answered. A guess costs nothing on the GRE: answer them, or press Finish again to see your report as it is.';return;}}
  clearInterval(tick);var areas={{}};D.q.forEach(function(q,i){{areas[q.k]=(areas[q.k]||0)+(ans[i]===q.a?1:0);}});
  var old=load()||{{}},r={{ts:Date.now(),secs:t0?(Date.now()-t0)/1000:0,areas:areas,ans:ans,tv:old.tv,tq:old.tq,hd:old.hd}};save(r);$('#gdform').hidden=true;report(r,true);}});
var last=load();if(last&&last.areas){{$('#gdlast').innerHTML='<p class="notice">You took this diagnostic on '+new Date(last.ts).toLocaleDateString('en-GB',{{day:'numeric',month:'long',year:'numeric'}})+'. <a href="#" id="gdshow">See your report</a> or start again below.</p>';$('#gdshow').addEventListener('click',function(ev){{ev.preventDefault();$('#gdstart').hidden=true;report(last,false);$('#gdreport').scrollIntoView({{block:'start'}});}});}}
}})();</script>{yt_band()}"""
    write('gre/diagnostic.html', page('gre/diagnostic.html', 'GRE Diagnostic Test: Find Your Level, Weak Areas and Study Time | Justujuu',
          'Free GRE diagnostic test: questions in eight Verbal and Quantitative areas, a report of strong and weak areas, a strategy for each and an estimate of your preparation time.', _dbody, 'gre'))
# ---------- GRE (owner, 28 Dec 2026): hub gre.html + one page per chapter gre/<slug>.html ----------
if GRE:
    _GCH = {c['slug']: c for c in GRE['chapters']}
    _GGRP = [('Start: the test and how to apply', ['how-to-apply', 'test-overview', 'foundations']),
             ('Quantitative Reasoning', ['arithmetic', 'algebra', 'geometry', 'data-analysis', 'quantitative-question-types', 'word-problems']),
             ('Verbal Reasoning', ['reading-comprehension', 'text-completion-sentence-equivalence', 'vocabulary', 'vocabulary-bank', 'reading-practice']),
             ('Analytical Writing', ['analytical-writing', 'model-essays']),
             ('Quantitative question banks', ['hard-maths', 'data-and-maths-1', 'maths-bank-2'] + [f'data-and-maths-{i}' for i in range(3, 10)]),
             ('Verbal question banks', ['critical-reasoning'] + [f'verbal-bank-{i}' for i in range(1, 10)]),
             ('Practice, mock tests and planning', ['practice-questions', 'practice-bank', 'drills'] + [f'mock-test-{i}' for i in range(1, 11)] + ['study-plan', 'planner-and-formulas'])]
    assert sorted(x for _, g in _GGRP for x in g) == sorted(_GCH), 'GRE chapter groups'
    _GORDER = [x for _, g in _GGRP for x in g]
    _GPRACT = {'vocabulary': 'Vocabulary: Word Meanings A–C', 'vocabulary-bank': 'Vocabulary: Word Meanings A–C', 'reading-comprehension': 'Reading Comprehension and Arguments',
               'reading-practice': 'Reading Comprehension and Arguments', 'text-completion-sentence-equivalence': 'Text Completion: One Blank',
               'quantitative-question-types': 'Quantitative Comparison', 'arithmetic': 'Problem Solving: One Answer', 'algebra': 'Problem Solving: One Answer',
               'geometry': 'Problem Solving: One Answer', 'data-analysis': 'Problem Solving: One Answer', 'drills': 'Quantitative Comparison',
               'hard-maths': 'Hard Quantitative: One Answer', 'critical-reasoning': 'Critical Reasoning: Arguments', 'maths-bank-2': 'Problem Solving: One Answer',
               **{f'data-and-maths-{i}': 'Problem Solving: One Answer' for i in (1, 3, 4, 5, 6, 7, 8, 9)}, **{f'verbal-bank-{i}': 'Text Completion: One Blank' for i in range(1, 10)}}
    # Unicode superscripts/subscripts (x², 2ˣ⁺³, a₁) as <sup>/<sub> in text, so every phone font shows them alike (GRE technical
    # directions, 29 Dec 2026, item 8); only text between tags is changed
    import unicodedata as _ud
    _GSUPR = re.compile('[\u00B2\u00B3\u00B9\u02B0-\u02B8\u02E0-\u02E4\u1D2C-\u1D61\u1D9B-\u1DBF\u2070-\u207F]+')
    _GSUBR = re.compile('[\u2080-\u209C\u1D62-\u1D6A]+')
    def _gre_supsub(h):
        pl = lambda x: _ud.normalize('NFKC', x.group(0)).replace('-', '−')
        def txt(m):
            t = _GSUPR.sub(lambda x: '<sup>' + pl(x) + '</sup>', m.group(0))
            return _GSUBR.sub(lambda x: '<sub>' + pl(x) + '</sub>', t)
        return re.sub(r'>[^<]+', txt, h)
    def _gtp(name, up=''):
        return up + TOPIC[(GRE_NAME, name)][1]['path'] if (GRE_NAME, name) in TOPIC else None
    _grows = ''
    for _gn, _gl in _GGRP:
        _grows += f'<h3>{e(_gn)}</h3>' + ''.join(f'<div class="topic"><a class="t" href="gre/{x}.html">{e(_GCH[x]["title"])}</a><span class="n">Notes</span></div>' for x in _gl)
    _gpr = ''.join(f'<div class="topic"><a class="t" href="{_gtp(n)}">{e(n)}</a><span class="n">{e(w)}</span><a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_gtp(n)}#testmount">Test</a></div>' for n, w in GRE_TOPICS if _gtp(n))
    GRE_LOG = [('29 December 2026', 'Second technical review: the simulator had restarted a question’s clock at every tap, so times were far too short: the whole time is now recorded, and the old wrong times are dropped; results from before today, when a skipped question was saved as wrong, no longer count in accuracy, weak areas or advice, and are corrected exactly where the answers are still saved; an unfinished mock is now really saved with the account and can be finished on another device; when time runs out while a question box is open, only that section ends; difficulty levels from the new edition of the notes and mock tests, with some questions replaced.'),
               ('29 December 2026', 'Technical review: results now count right, wrong and skipped separately; a skipped question is never a mistake or a weak area, and its time is left out of averages; progress is merged between tabs, the browser and your account (it had stayed in the browser only), and an unfinished mock can be resumed on another device; a Critical reasoning practice tool; an automatic duplicate check that stops publication if the same question appears twice; powers and subscripts drawn the same way on every phone.'),
               ('29 December 2026', 'New editions of the notes and mock tests: six more full mock tests (5 to 10, each with a harder second Verbal and Quantitative section built from hard bank questions that appear nowhere else), and new question banks: hard maths, ten data and maths banks, critical reasoning and nine verbal banks, all online in every format and on their own pages; study plans now include every bank and all ten mocks.'),
               ('28 December 2026', 'GRE corner reviewed after an outside audit: mock tests separated from the practice banks (no question in both); a full simulator with section timers, adaptive second sections, Mark and Review and a calculator; every GRE format added (numeric entry, select all, sentence equivalence, two- and three-blank completion, select in passage); step-by-step solutions for every mock Quantitative question; computed Quantitative practice; a completed formula sheet; 4-, 8- and 12-week plans; a writing studio; a progress report; the diagnostic no longer shows a score band.'),
               ('28 December 2026', 'GRE section added from the owner’s notes and mock-test files; fees checked against ETS (US$249 from 1 August 2026).')]
    _ghub = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › GRE</p>
<h1>GRE Preparation: Notes, Practice Questions and Mock Tests</h1><p>The GRE General Test, run by ETS, is used by graduate, business and law schools abroad to compare applicants for master’s, MBA and PhD programmes. Here is a complete course for it, free: what the test is and how to book it from Pakistan, every Quantitative and Verbal topic explained with worked examples, Analytical Writing with a timed writing studio, a vocabulary bank, practice in every GRE question format, a full-length adaptive simulator with ten mock tests, study plans and a progress report.</p>
<div class="btns"><a class="btn red" href="gre/diagnostic.html">New here? Take the diagnostic test</a><a class="btn ghost" href="gre/how-to-apply.html">What the GRE is and how to apply</a><a class="btn ghost" href="gre/simulator.html">GRE simulator</a><a class="btn ghost" href="gre/practice.html">Practice by format</a><a class="btn ghost" href="gre/writing.html">Writing studio</a><a class="btn ghost" href="gre/my-progress.html">My GRE progress</a><a class="btn ghost" href="gre-preparation-pakistan.html">GRE in Pakistan</a></div></div></section>
<section class="band"><div class="wrap"><div class="gdhub"><h2>Start with the diagnostic test</h2><p>About 45 minutes of questions in the GRE’s formats, across eight Verbal and Quantitative areas. Your report shows where you are strong and weak, a strategy for each area, and how many weeks of preparation you need for your target score.</p><div id="gdhublast"></div><p><a class="btn red" href="gre/diagnostic.html">Take the diagnostic test</a></p></div></div></section>
<script>(function(){{try{{var r=JSON.parse(localStorage.getItem('jj_gre_diag')||'null');if(!r||!r.areas)return;var v=0,q=0;['vocab','tc','rc','arg'].forEach(function(k){{v+=r.areas[k]||0;}});['arith','alg','geo','data'].forEach(function(k){{q+=r.areas[k]||0;}});document.getElementById('gdhublast').innerHTML='<p class="note">Your last diagnostic: Verbal '+v+'/16, Quantitative '+q+'/16'+(r.wk?', about '+r.wk+' weeks of preparation for your target':'')+'. <a href="gre/diagnostic.html">See your report</a></p>';}}catch(e){{}}}})();</script>
<section class="band"><div class="wrap"><h2>Your GRE tools</h2><div class="gtools4">
<a class="gtool" href="gre/simulator.html"><b>🖥 GRE simulator</b><span>Full test: essay, two Verbal and two Quant sections with their own timers, adaptive second sections, Mark and Review, calculator. Ten mocks.</span></a>
<a class="gtool" href="gre/practice.html"><b>🎯 Practice by format</b><span>Text completion with 1–3 blanks, sentence equivalence, reading, arguments, comparison, numeric entry, select all, data.</span></a>
<a class="gtool" href="gre/practice.html?set=arg"><b>🧩 Critical reasoning</b><span>Short arguments: strengthen, weaken, assumption, flaw, inference and the bold-face questions, with a reason for every answer.</span></a>
<a class="gtool" href="gre/writing.html"><b>✍ Writing studio</b><span>Timed Issue essays with a word count and autosave, the six score levels and sample essays at three levels.</span></a>
<a class="gtool" href="gre/my-progress.html"><b>📈 My GRE progress</b><span>Accuracy by chapter, format and difficulty, time per question, mock marks over time, mistakes to redo.</span></a>
<a class="gtool" href="gre/study-plan.html#plans"><b>🗓 Study plans</b><span>4, 8 or 12 weeks, with every chapter, practice set and mock test, and boxes to tick.</span></a>
<a class="gtool" href="gre-preparation-pakistan.html"><b>🇵🇰 GRE in Pakistan</b><span>Fees, test centres, ID, scores and the most asked questions.</span></a></div></div></section>
<section class="band soft"><div class="wrap prose" style="max-width:1000px"><h2>How to use this course</h2><ol>
<li>Take the <a href="gre/diagnostic.html">diagnostic test</a> to see your level, weak areas and the weeks you need.</li>
<li>Take the self-test at the end of <a href="gre/foundations.html">Foundations</a>. If you score below 22 out of 25, study that chapter first.</li>
<li>Read <a href="gre/how-to-apply.html">What the GRE is and how to apply</a> and the <a href="gre/test-overview.html">test overview</a>, then take ETS’s free POWERPREP Test 1 to see where you start.</li>
<li>Choose a <a href="gre/study-plan.html#plans">study plan</a> of 4, 8 or 12 weeks and tick tasks off as you go.</li>
<li>For each topic, read the notes, cover the worked examples and solve them yourself, then do the matching <a href="gre/practice.html">practice by format</a>. Wrong answers are saved and come back for a second try.</li>
<li>Take the ten mock tests in the <a href="gre/simulator.html">simulator</a>, one or two a week, leaving Mock Test 4 (hard) for last, and ETS’s free POWERPREP Test 2 (timed) in the final week. Write an essay a week in the <a href="gre/writing.html">writing studio</a>.</li>
<li>Check <a href="gre/my-progress.html">My GRE progress</a> each week and put more time into the areas it marks weak.</li></ol>
<p class="note">Fees and rules in these notes were checked against ETS on 28 December 2026. ETS can change them, so confirm on ets.org before you pay. The practice questions, passages and essays were written for these notes; they are not ETS material.</p></div></section>
<section class="band"><div class="wrap"><h2>Chapters</h2>{_grows}</div></section>
<section class="band soft" id="practice"><div class="wrap"><h2>Practise online</h2><p>Every GRE format, with explanations, is on <a href="gre/practice.html">practice by format</a>. The topic pages below hold the one-answer questions (with timed tests) and a meaning question for every word in the vocabulary bank. The mock tests’ questions are kept for the <a href="gre/simulator.html">simulator</a> and do not appear here.</p>{_gpr}
<div class="btns" style="margin-top:18px"><a class="btn red" href="gre/simulator.html">GRE simulator</a><a class="btn ghost" href="gre/practice.html">Practice by format</a><a class="btn ghost" href="mcqs/{slugify(GRE_NAME)}.html#testmount">Mixed test from the topics</a></div></div></section>
<section class="band"><div class="wrap prose" style="max-width:1000px" id="checks"><h2>How the GRE corner is checked</h2><p>Every question has an ID (shown under its answer) and a “Report a mistake” button; reports reach the Justujuu team, and we check each against a source. Every Quantitative answer is recomputed by program, and fees and rules are checked against ETS. <a href="editorial-policy.html">Our editorial policy</a>.</p>
<h3>Corrections and changes</h3><ul>{''.join(f'<li><b>{e(d)}:</b> {e(t)}</li>' for d, t in GRE_LOG)}</ul></div></section>
{yt_band()}"""
    write('gre.html', page('gre.html', 'GRE Preparation: Free Notes, Practice Questions and Mock Tests | Justujuu',
          'Free GRE preparation: how to apply from Pakistan, every Quantitative and Verbal topic, Analytical Writing, a vocabulary bank, practice questions and ten mock tests.', _ghub, 'gre'))
    for i, slug in enumerate(_GORDER):
        c = _GCH[slug]
        prv = _GCH[_GORDER[i - 1]] if i else None
        nxt = _GCH[_GORDER[i + 1]] if i + 1 < len(_GORDER) else None
        nav = ('<div class="navrow" style="max-width:820px">' + (f'<a class="btn ghost" href="{prv["slug"]}.html">‹ {e(prv["title"][:44])}</a>' if prv else '<span></span>')
               + (f'<a class="btn" href="{nxt["slug"]}.html">{e(nxt["title"][:44])} ›</a>' if nxt else '<a class="btn" href="../gre.html">All chapters ›</a>') + '</div>')
        _h = re.sub(r'(<table>.*?</table>)', r'<div class="scroll">\1</div>', c['html'], flags=re.S)
        _h = _gre_supsub(_h)
        _pt = _gtp(_GPRACT[slug], '../') if slug in _GPRACT else None
        _fset = {'arithmetic': 'mixQ', 'algebra': 'mixQ', 'geometry': 'mixQ', 'data-analysis': 'data', 'quantitative-question-types': 'qc', 'word-problems': 'ne', 'drills': 'qc',
                 'reading-comprehension': 'rc', 'reading-practice': 'rc', 'text-completion-sentence-equivalence': 'tcn', 'practice-bank': 'mixQ', 'practice-questions': 'mixQ',
                 'critical-reasoning': 'arg', 'hard-maths': 'mixQ&amp;lv=3', 'maths-bank-2': 'mixQ', **{f'data-and-maths-{i}': 'data' for i in range(1, 10)},
                 **{f'verbal-bank-{i}': 'mixV' for i in range(1, 10)}}.get(slug)
        _plk = [x for x in [f'<a href="{_pt}">{e(_GPRACT[slug])}</a>' if _pt else '', f'<a href="practice.html?set={_fset}">practice by format</a>' if _fset else '',
                '<a href="simulator.html">GRE simulator</a>' if (_pt or _fset) else '', '<a href="writing.html">writing studio</a>' if slug in ('analytical-writing', 'model-essays') else ''] if x]
        _pl = ('<p class="note" style="margin-top:22px">Practise online: ' + ' · '.join(_plk) + '</p>') if _plk else ''
        if slug.startswith('mock-test-'):
            _pl = f'<p class="notice" style="margin-top:22px">Take this mock in the <a href="simulator.html?mock={slug[-1]}">GRE simulator</a>: timed sections, adaptive second sections, Mark and Review, a calculator and an automatic analysis.</p>' + _pl
        cb = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../index.html">Home</a> › <a href="../gre.html">GRE</a></p>
<h1>{e(c["title"])}</h1><p>GRE General Test preparation: {e(c["title"].lower() if slug not in ('foundations',) else 'maths and English from the beginning')}.</p></div></section>
<section class="band"><div class="wrap"><article class="notes prose">{_h}</article>{_pl}<div style="margin-top:28px">{nav}</div></div></section>{yt_band()}{f'<script src="../assets/gre.js?v={_ASSET_V}"></script>' if 'data-gk' in _h else ''}"""
        write(f'gre/{slug}.html', page(f'gre/{slug}.html', f'GRE {c["title"]}: Notes and Practice | Justujuu',
              f'GRE General Test preparation, {c["title"]}: notes, worked examples and practice questions with answers.', cb, 'gre'))
# ---------- GRE tools (GRE audit, 28 Dec 2026): simulator, practice by format, writing studio, my progress, GRE in Pakistan ----------
if GRE:
    for _f, _o in (('gre-sim.json', {'mocks': GRE['mocks']}), ('gre-formats.json', {'items': GRE['items']})):
        os.makedirs(os.path.join(PUB, 'data'), exist_ok=True)
        open(os.path.join(PUB, 'data', _f), 'w', encoding='utf-8').write(json.dumps(_o, ensure_ascii=False, separators=(',', ':')))
    _GJS = f'<script src="../assets/gre.js?v={_ASSET_V}"></script>'
    def _gtool(slug, title, h1, crumb, intro, inner, desc, btns=''):
        body = (f'<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../index.html">Home</a> › <a href="../gre.html">GRE</a> › {e(crumb)}</p>'
                f'<h1>{e(h1)}</h1><p>{intro}</p>{btns}</div></section><section class="band"><div class="wrap gwrap">{inner}</div></section>{_GJS}')
        write(f'gre/{slug}.html', page(f'gre/{slug}.html', title, desc, body, 'gre'))
    _gtl = ('<div class="btns"><a class="btn ghost" href="simulator.html">Simulator</a><a class="btn ghost" href="practice.html">Practice by format</a>'
            '<a class="btn ghost" href="writing.html">Writing studio</a><a class="btn ghost" href="my-progress.html">My GRE progress</a><a class="btn ghost" href="study-plan.html#plans">Study plans</a></div>')
    _gtool('simulator', 'GRE Simulator: Full-Length Adaptive Practice Test, Free | Justujuu', 'GRE Simulator: Full-Length Practice Test', 'Simulator',
           'Take a full GRE in the real format: the 30-minute essay, two Verbal and two Quantitative sections with their own timers, a harder or standard second section depending on your first, Mark and Review, and an on-screen calculator. Ten complete mock tests, free.',
           '<div id="gresim" class="gmount"><p class="note">Loading the simulator…</p><noscript><p class="notice">The simulator needs JavaScript. The same mock tests are on paper: <a href="mock-test-1.html">Mock test 1</a>.</p></noscript></div>'
           '<section class="prose" style="margin-top:32px;max-width:900px"><h2>How close is it to the real GRE?</h2><ul>'
           '<li><b>The same:</b> the five sections and their times (essay 30 minutes; Verbal 12 questions in 18 minutes and 15 in 23; Quantitative 12 in 21 and 15 in 26), every question format, Mark and Review, moving freely inside a section but not back to a finished one, a calculator in Quantitative sections only, and automatic submission when time runs out.</li>'
           '<li><b>Adaptive like the GRE:</b> each mock has two versions of each second section. If you answer 7 or more of the first section’s 12 questions correctly, you get the harder one. ETS uses its own, more detailed rules, so this is an approximation.</li>'
           '<li><b>Different:</b> the result is a practice mark (right answers), not a 130–170 score; there is no unscored or research section; and the questions are original Justujuu questions, not ETS questions. For an official estimate, take ETS’s free POWERPREP tests in your ETS account.</li>'
           '<li><b>Independent of practice:</b> the mock tests’ questions do not appear in the practice pages, so your mock result is not inflated by questions you have seen.</li></ul>'
           '<p>Prefer paper? The same mocks are printable: ' + ', '.join(f'<a href="mock-test-{i}.html">{i}{" (hard)" if i == 4 else ""}</a>' for i in range(1, 11)) + '.</p></section>',
           'Free GRE simulator: full-length adaptive practice tests with section timers, Mark and Review, calculator, every question format and a detailed analysis.', _gtl)
    _gtool('practice', 'GRE Practice by Question Format: Text Completion, Sentence Equivalence, Numeric Entry and More | Justujuu', 'GRE Practice by Question Format', 'Practice by format',
           'Practise one GRE question format at a time: one-, two- and three-blank text completion, sentence equivalence (two of six), reading comprehension with select-all and select-in-passage, arguments, quantitative comparison, problem solving with one or more answers, numeric entry and data analysis. Check each answer as you go, or work at test pace.',
           '<div id="grepractice" class="gmount"><p class="note">Loading practice questions…</p></div>',
           'Free GRE practice by question format, with explanations: text completion, sentence equivalence, reading, quantitative comparison, numeric entry and more.', _gtl)
    _gtool('my-progress', 'My GRE Progress: Accuracy by Chapter, Difficulty and Time | Justujuu', 'My GRE Progress', 'My progress',
           'Your GRE work in one place: mock-test marks over time, accuracy in each chapter and question format, by difficulty, your time per question, weak areas, mistakes to redo and what to do next. Separate Verbal and Quantitative reports.',
           '<div id="greprogress" class="gmount"><p class="note">Loading…</p></div>',
           'Your GRE progress on Justujuu: mock tests over time, accuracy by chapter, difficulty and format, time per question and next steps.', _gtl)
    # ---- writing studio: the notes' prompts with ETS-style instructions
    _INS = {'statement': 'Write a response in which you discuss how far you agree or disagree with the statement and explain your reasoning. Consider ways in which the statement might or might not hold true, and explain how these shape your position.',
            'recommendation': 'Write a response in which you discuss how far you agree or disagree with the recommendation and explain your reasoning. Describe specific circumstances in which adopting it would or would not be advantageous, and explain how these shape your position.',
            'claim': 'Write a response in which you discuss how far you agree or disagree with the claim. In developing your position, address the most compelling reasons or examples that could be used to challenge it.',
            'policy': 'Write a response in which you discuss your views on the policy and explain your reasoning. Consider the possible consequences of implementing it, and explain how these shape your position.',
            'views': 'Write a response in which you discuss which view more closely aligns with your own position and explain your reasoning. In developing your position, address both of the views presented.',
            'reason': 'Write a response in which you discuss how far you agree or disagree with the claim and the reason on which it is based.'}
    _KIND = {'statement': 'Statement', 'recommendation': 'Recommendation', 'claim': 'Claim and its challenge', 'policy': 'Policy', 'views': 'Two views', 'reason': 'Claim and reason'}
    _WP = [('Schools should replace printed textbooks with digital ones.', 'recommendation', 'See Essay 1 in the model essays.'),
           ('Claim: Leaders should admit their mistakes in public. Reason: People trust those who are open about failure.', 'reason', 'See Essay 2 in the model essays.'),
           ('Some people believe universities should prepare students for particular careers. Others believe their purpose is to develop the mind more broadly.', 'views', 'See Essay 3 in the model essays.'),
           ('People learn more from failure than from success.', 'statement', 'See Essay 4 in the model essays.'),
           ('Tourism does more harm than good to the places people visit.', 'claim', 'See Essay 5 in the model essays.'),
           ('Governments should require all young people to complete one year of community service.', 'policy', 'See Essay 6 in the model essays.')]
    _me = _GCH.get('model-essays', {}).get('html', '')
    _kinds = {'Governments should fund only research with clear practical uses.': 'policy', 'The best way to learn is by making mistakes.': 'statement',
              'Technology makes people less able to think for themselves.': 'claim', 'Cities should preserve old buildings even when new ones are needed.': 'recommendation',
              'Competition brings out the best in people.': 'statement', 'Students should choose courses only by interest.': 'recommendation',
              'A leader must be willing to ignore public opinion.': 'claim', 'Art should be judged by its effect on society.': 'statement',
              'People should follow laws they consider unfair.': 'claim', 'Success depends more on luck than on effort.': 'statement',
              'Environmental protection should come before economic growth.': 'claim'}
    _tbl = _me[_me.find('Twelve prompts'):]
    for _row in re.findall(r'<tr>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>', _tbl, re.S)[:12]:
        _pr = re.sub(r'<[^>]+>', '', _row[0]).strip()
        _WP.append((_pr, _kinds.get(_pr, 'statement'), f'For: {re.sub(r"<[^>]+>", "", _row[1]).strip()}. Against or limits: {re.sub(r"<[^>]+>", "", _row[2]).strip()}.'))
    if len(_WP) < 16: print('GRE WARNING: writing prompts table not found in the model essays', len(_WP))
    _WP += [('Public libraries are no longer necessary now that information is available online.', 'claim', ''),
            ('Universities should require every student to study at least one subject far from their main field.', 'policy', ''),
            ('The most important quality in a leader is consistency.', 'statement', ''),
            ('Cities should ban private cars from their historic centres.', 'recommendation', '')]
    _wpj = [{'id': f'{i + 1}', 'prompt': p, 'kind': _KIND[k], 'instr': _INS[k], 'hint': h} for i, (p, k, h) in enumerate(_WP)]
    _CRIT = ['My first paragraph states a clear position on the issue.', 'I answered the specific instruction (for example, when the claim would not hold, or both views).',
             'Each body paragraph develops one reason, explained rather than just asserted.', 'I used specific examples, not only general statements.',
             'I dealt with a strong opposing point and replied to it.', 'The paragraphs follow a clear order, joined by transitions.',
             'My sentences are varied and my words precise; errors are few and minor.', 'I wrote about 350 words or more and finished with a conclusion.']
    _LEV = [('6', 'Outstanding', 'An insightful position, developed with compelling reasons and persuasive examples; focused and well organised; fluent, precise language with varied sentences; only minor errors.'),
            ('5', 'Strong', 'A thoughtful, well-developed position; logically sound reasons and well-chosen examples; focused and generally well organised; clear language with sentence variety; minor errors.'),
            ('4', 'Adequate', 'A clear position with relevant reasons or examples; adequately focused and organised; sufficient control of language, with some errors.'),
            ('3', 'Limited', 'Some competence but obvious flaws: a vague or limited position, weak or poorly supported reasons, uneven organisation, language problems that sometimes blur the meaning.'),
            ('2', 'Seriously flawed', 'An unclear or missing position, few relevant reasons, poor organisation, frequent errors that make the meaning hard to follow.'),
            ('1', 'Fundamentally deficient', 'Little evidence of understanding the issue or of developing a response; severe and persistent errors.'),
            ('0', 'No score', 'Off the topic, a copy of the prompt, not in English, or no real attempt.')]
    _rub = '<div class="scroll"><table class="gtab"><thead><tr><th>Score</th><th>Level</th><th>What it looks like</th></tr></thead><tbody>' + ''.join(f'<tr><td><b>{a}</b></td><td>{e(b)}</td><td>{e(c)}</td></tr>' for a, b, c in _LEV) + '</tbody></table></div>'
    _SAMP = [('About 2', 'Mistakes are a good way to learn. Everybody makes mistakes and they teach us. When I was in school I made many mistakes in maths and then I learned. Also my father says mistakes are important. Some people do not like mistakes but they are wrong. In the world many famous people made mistakes. So mistakes are the best way to learn and everyone should make mistakes because it is good for learning.',
              'A position, but no developed reason: every sentence is a new claim with no explanation or real example; “everyone should make mistakes” overstates it; the instruction (when the statement might not hold) is ignored.'),
             ('About 4', 'Making mistakes is often the most lasting way to learn, but it is not always the best way. A mistake shows a learner exactly where an understanding was wrong. A student who adds fractions by adding the denominators, and then sees that 1/2 + 1/2 cannot equal 2/4, remembers the rule because the error surprised her. Explanations given in advance are easier to forget, since nothing in them was tested by experience.\n\nHowever, the statement does not hold in every field. A trainee pilot or surgeon cannot be allowed to learn by crashing an aircraft or harming a patient. In such fields, people learn from the mistakes of others, through case studies and simulators, before they act alone. Here, avoiding mistakes is the goal of the learning.\n\nIn conclusion, mistakes are a valuable teacher when they are cheap and can be corrected, but where errors are costly, careful study and practice in safe conditions are better.',
              'A clear, qualified position; two relevant reasons, each with an example; it answers the instruction by naming fields where the statement fails. It stays general in places, and the language is correct but plain.'),
             ('About 6', 'The claim that mistakes are the best teacher contains an important truth, but it is true only under conditions that its supporters rarely state: the mistake must be cheap, visible and followed by feedback. Where those conditions fail, learning by error is not merely slower than other methods; it can be impossible or dangerous.\n\nWhen the conditions hold, an error teaches in a way that instruction cannot. A chess player who loses a game to an unnoticed fork does not need to be told to watch for forks again; the loss has fixed the pattern in memory, because it overturned a confident expectation. Psychologists who study learning describe the same effect: the gap between what we predicted and what happened is what makes us revise. A correct answer given in advance creates no such gap, and is easily forgotten.\n\nThe same reasoning shows where the statement breaks down. A mistake teaches only if the learner can see it. A young doctor who prescribes the wrong dose may never learn of it if the patient simply goes elsewhere; the error is real, but invisible, and so teaches nothing. And where a mistake is costly, its lesson arrives too late. That is why airlines train pilots in simulators: the simulator lets a pilot make the mistake, and so gives the benefit of error, without its price.\n\nSupporters of learning by error might reply that the simulator proves their point, since it is still a mistake that teaches. This is fair, but it changes the claim. What teaches is not error in itself but well-designed feedback, which a good teacher, a simulator or a case study can provide. The best way to learn, then, is to make mistakes where they are safe, see them clearly and correct them, and to learn from other people’s mistakes everywhere else.',
              'An insightful, precisely limited position; reasons developed through specific, well-chosen examples (chess, prescribing, simulators); it raises and answers the strongest objection; the organisation is tight and the language precise and varied.')]
    _samp = ''.join(f'<details class="gsamp"><summary><b>{e(lv)}</b> · “The best way to learn is by making mistakes.”</summary>{"".join(f"<p>{e(x)}</p>" for x in t.split(chr(10) + chr(10)))}<p class="note"><b>Why this level:</b> {e(why)}</p></details>' for lv, t, why in _SAMP)
    _gtool('writing', 'GRE Analytical Writing Practice: Timed Essay Editor, Word Counter and Scoring | Justujuu', 'GRE Analytical Writing Studio', 'Writing studio',
           'Write “Analyze an Issue” essays as on test day: a 30-minute timer, a live word count, no spell check, and your draft saved as you type. Then score it against the six levels, compare it with sample essays at three levels and, when it is switched on, get feedback generated by AI.',
           '<div id="grewrite" class="gmount"><p class="note">Loading…</p></div>'
           f'<script type="application/json" id="grewrite-data">{json.dumps(_wpj, ensure_ascii=False).replace("</", "<\\/")}</script><script type="application/json" id="grewrite-rubric">{json.dumps(_CRIT, ensure_ascii=False)}</script>'
           f'<section class="prose" style="margin-top:32px;max-width:900px" id="rubric"><h2>The six score levels</h2><p>ETS scores the essay from 0 to 6 in half points, on the whole response rather than by counting errors. The descriptions below are in our own words, based on ETS’s published scoring guide; read ETS’s own guide on <a href="https://www.ets.org/gre/test-takers/general-test/prepare/content/analytical-writing.html" rel="noopener" target="_blank">ets.org</a>. Any score this page gives is a practice estimate, not an ETS score.</p>{_rub}'
           f'<h2>Sample essays at three levels</h2><p>The same prompt, written three ways. The levels are our judgement against the descriptions above, not ETS scores. For six complete strong essays, one for each instruction type, see the <a href="model-essays.html">model essays</a>.</p>{_samp}'
           '<h2>More prompts</h2><p>ETS publishes its full pool of Issue topics; every real prompt comes from it. Practise with it on <a href="https://www.ets.org/pdfs/gre/issue-pool.pdf" rel="noopener" target="_blank">ets.org</a> once you have used the prompts here.</p></section>',
           'Free GRE Analytical Writing practice: timed Issue essays with a word counter, autosave, the six score levels and sample essays.', _gtl)
    # ---- GRE preparation in Pakistan (SEO page with FAQ structured data)
    _FAQ = [('What is the GRE, and do I need it?', 'The GRE General Test, run by ETS, is a test that many graduate, business and law programmes abroad use to compare applicants. Many master’s and PhD programmes in the United States and Canada ask for it, but a growing number make it optional or do not use it, so check the website of every programme you apply to.'),
            ('How much does the GRE cost in Pakistan?', 'ETS charges US$249 for the GRE General Test from 1 August 2026 in every country except China, paid in dollars by card in your ETS account; your bank may add its own charges. Rescheduling costs US$55 and each extra score report US$40. Some websites still show the old US$220 fee.'),
            ('Where can I take the GRE in Pakistan?', 'At test centres run by iTAS in Islamabad, Lahore and Karachi, usually Monday to Thursday. Your ETS account shows which centres have seats on which dates. ETS also offers an at-home test where the test is normally available; check whether your account offers it before you plan on it.'),
            ('Which ID do I need?', 'A valid passport, signed, is the safest choice. iTAS also mentions the SMART National Identity Card, but some guides say only a passport works; if your passport is unsigned, bring a second ID too.'),
            ('What is in the test, and how long is it?', 'About 1 hour 58 minutes: one 30-minute essay, two Verbal Reasoning sections (12 questions in 18 minutes, then 15 in 23) and two Quantitative Reasoning sections (12 in 21, then 15 in 26). The second section of each measure is easier or harder depending on how you did in the first. Verbal and Quantitative are scored 130–170, the essay 0–6.'),
            ('How long are GRE scores valid, and how often can I retake it?', 'Scores can be sent for five years after the test date. You can take the test once every 21 days, up to five times in any 12-month period.'),
            ('How long should I prepare?', 'It depends on where you start and the score you want. Take the free diagnostic test on Justujuu: it shows your weak areas and gives a number of weeks for your target. Most students need 4 to 12 weeks.'),
            ('Is the Justujuu GRE preparation really free?', 'Yes. The notes, practice in every format, the simulator with ten full mock tests, the writing studio, the study plans and the progress report are free, with no registration needed (log in only if you want your progress kept on every device).')]
    _ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in _FAQ]}
    _ld2 = {'@context': 'https://schema.org', '@type': 'Course', 'name': 'GRE preparation (free)', 'description': 'Free GRE General Test preparation: notes, practice in every question format, an adaptive simulator with ten full mock tests, a writing studio and study plans.',
            'provider': {'@type': 'Organization', 'name': 'Justujuu', 'url': DOMAIN}, 'isAccessibleForFree': True, 'inLanguage': 'en', 'url': DOMAIN + '/gre'}
    _pkb = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="gre.html">GRE</a> › GRE in Pakistan</p>
<h1>GRE Preparation in Pakistan: Fees, Test Centres and a Free Course</h1><p>Everything a student in Pakistan needs for the GRE General Test: what it costs, where and how to take it, what to bring, and a complete free course to prepare, from a diagnostic test to full-length mock tests.</p>
<div class="btns"><a class="btn red" href="gre/diagnostic.html">Take the free diagnostic test</a><a class="btn ghost" href="gre/simulator.html">GRE simulator</a><a class="btn ghost" href="gre.html">The full GRE course</a></div></div></section>
<section class="band"><div class="wrap prose" style="max-width:900px">
<h2>The GRE in Pakistan at a glance</h2>
<div class="scroll"><table><tbody><tr><th>Fee</th><td>US$249 (ETS, from 1 August 2026), paid by card in your ETS account</td></tr><tr><th>Where</th><td>iTAS test centres in Islamabad, Lahore and Karachi; at home if your ETS account offers it</td></tr>
<tr><th>Test days</th><td>Centres usually Monday to Thursday; book in your ETS account</td></tr><tr><th>ID</th><td>A valid, signed passport is safest</td></tr>
<tr><th>Length</th><td>About 1 hour 58 minutes: essay 30 min, Verbal 18 + 23 min, Quantitative 21 + 26 min</td></tr><tr><th>Scores</th><td>Verbal 130–170, Quantitative 130–170, Writing 0–6; can be sent for five years</td></tr>
<tr><th>Retakes</th><td>Once every 21 days, up to five times in 12 months</td></tr></tbody></table></div>
<p class="note">Checked against ETS and the iTAS website on 28 December 2026. Fees and rules change: confirm on <a href="https://www.ets.org/gre/test-takers/general-test/register/fees.html" rel="noopener" target="_blank">ets.org</a> before you pay. The details, with iTAS phone numbers, are on <a href="gre/how-to-apply.html">What the GRE is and how to apply</a>.</p>
<h2>How to prepare, free, on Justujuu</h2><ol>
<li><a href="gre/diagnostic.html">Diagnostic test</a>: your level in eight areas, your weak and strong points and the weeks you need.</li>
<li><a href="gre/study-plan.html#plans">A study plan</a> of 4, 8 or 12 weeks, with boxes to tick.</li>
<li>The notes: <a href="gre/arithmetic.html">arithmetic</a>, <a href="gre/algebra.html">algebra</a>, <a href="gre/geometry.html">geometry</a>, <a href="gre/data-analysis.html">data analysis</a>, <a href="gre/reading-comprehension.html">reading</a>, <a href="gre/text-completion-sentence-equivalence.html">text completion and sentence equivalence</a>, the <a href="gre/vocabulary-bank.html">vocabulary bank</a> and <a href="gre/analytical-writing.html">Analytical Writing</a>; start with <a href="gre/foundations.html">Foundations</a> if your basics are weak.</li>
<li><a href="gre/practice.html">Practice by question format</a>, with an explanation for every answer.</li>
<li>The <a href="gre/simulator.html">GRE simulator</a>: ten full mock tests in the real format, timed and adaptive.</li>
<li>The <a href="gre/writing.html">writing studio</a> for timed essays, and <a href="gre/my-progress.html">My GRE progress</a> to see what to work on next.</li>
<li>ETS’s own free POWERPREP tests, taken timed, in your ETS account: the only official score estimate.</li></ol>
<h2>Questions students ask</h2>{''.join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in _FAQ)}
<h2>Official ETS resources</h2><ul>
<li><a href="https://www.ets.org/gre/test-takers/general-test/prepare/test-structure.html" rel="noopener" target="_blank">Test structure</a> and <a href="https://www.ets.org/gre/test-takers/general-test/register/fees.html" rel="noopener" target="_blank">fees</a></li>
<li><a href="https://www.ets.org/gre/test-takers/general-test/prepare/powerprep.html" rel="noopener" target="_blank">POWERPREP practice tests</a> (two free)</li>
<li><a href="https://www.ets.org/pdfs/gre/issue-pool.pdf" rel="noopener" target="_blank">The pool of Issue essay topics</a></li></ul>
<p class="note">GRE® is a registered trademark of ETS. Justujuu is independent and not endorsed by ETS; its practice questions are original.</p></div></section>{yt_band()}"""
    _hx = f'<script type="application/ld+json">{json.dumps(_ld, ensure_ascii=False)}</script><script type="application/ld+json">{json.dumps(_ld2, ensure_ascii=False)}</script>'
    write('gre-preparation-pakistan.html', page('gre-preparation-pakistan.html', 'GRE in Pakistan: Fees, Test Centres, ID and Free Preparation | Justujuu',
          'GRE in Pakistan: the US$249 fee, iTAS test centres in Islamabad, Lahore and Karachi, ID rules, scores, and a complete free GRE course with mock tests.', _pkb, 'gre', head_extra=_hx))
# ---------- CSS optional subjects with notes only (CSN, owner 27 Dec 2026): hub + one notes page per section ----------
_NASKH = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;700&display=swap">'
for _c in CSN:
    _L = _c['lang']; _rtl = _L != 'en'
    _la = f' lang="{_L}" dir="rtl"' if _rtl else ''
    _tps = [t for t in _c['data']['topics'] if t['notes']]
    _rows = ''.join(f'<div class="topic"><a class="t" href="{t["path"]}">{e(t["num"])}. {e(t["name"])}'
                    + (f' <span{_la}>{e(t["nat"])}</span>' if _rtl and t.get('nat') else '') + '</a><span class="n">Notes · MCQs coming soon</span></div>' for t in _tps)
    _what = {'ar': 'The notes are in Arabic, as the paper is answered in Arabic.', 'sd': 'The notes are in Sindhi, as the paper is answered in Sindhi.', 'bal': 'The notes are in Balochi, as the paper is answered in Balochi.', 'fa': 'The notes are in Persian, as the paper is answered in Persian.'}.get(_L, '')
    _hb = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › {e(_c["short"])}</p>
<h1>{e(_c["short"])} for CSS: Notes on the FPSC Syllabus</h1><p>{e(_c["short"])} is a 100-mark optional subject in Group {_c["group"]} of the CSS examination. Here are notes on every section of the FPSC syllabus: {e(_c["desc"])}, with tables, summary boxes, past CSS questions and model answers. {_what}</p>
<div class="btns"><a class="btn red" href="{_tps[0]["path"]}">Start reading</a><a class="btn ghost" href="css-past-papers/{_c["fslug"]}.html">CSS past papers</a><a class="btn ghost" href="{syl(_c["fslug"])}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>Sections of the syllabus</h2>{_rows}
<p class="note" style="margin-top:16px">MCQs and a 20-MCQ practice for this subject are coming soon. The paper has 20 MCQs (30 minutes) and 80 marks of written answers.</p></div></section>
<section class="band soft"><div class="wrap prose"><h2>How to use these notes</h2><ul><li>Read one section a day; each ends with a summary box, the past CSS questions on it and model answers.</li>
<li>Check the <a href="css-past-papers/{_c["fslug"]}.html">past papers</a> to see how FPSC words its questions, and the <a href="css-syllabus.html#opt-{_c["fslug"]}">syllabus outline</a> for what to cover.</li>
<li>Before the exam, check key dates, figures and quotations in a standard textbook.</li></ul></div></section>
{yt_band()}"""
    write(_c['hub'], page(_c['hub'], f'{_c["short"]} for CSS: Notes on Every Section of the FPSC Syllabus | Justujuu',
          f'Free CSS {_c["short"]} notes on every section of the FPSC syllabus, with past CSS questions and model answers.', _hb, 'css'))
    for i, t in enumerate(_tps):
        prv = _tps[i - 1] if i else None
        nxt = _tps[i + 1] if i + 1 < len(_tps) else None
        _up = '../../'
        nav = ('<div class="navrow" style="max-width:820px">' + (f'<a class="btn ghost" href="{_up}{prv["path"]}">‹ {e(prv["num"])}. {e(prv["name"][:40])}</a>' if prv else '<span></span>')
               + (f'<a class="btn" href="{_up}{nxt["path"]}">{e(nxt["num"])}. {e(nxt["name"][:40])} ›</a>' if nxt else f'<a class="btn" href="{_up}{_c["hub"]}">All sections ›</a>') + '</div>')
        _h = re.sub(r'(<table>.*?</table>)', r'<div class="scroll">\1</div>', t['notes'], flags=re.S)
        _h = re.sub(r'<p>(?=[^<]*\S[^<]*<strong>[^<]*</strong>[^<]*</p>)', '<p class="inl">', _h)
        _sub = f'<p{_la} class="urline">{e(t["nat"])}</p>' if _rtl and t.get('nat') else ''
        cb = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="{_up}index.html">Home</a> › <a href="{_up}css-corner.html">CSS</a> › <a href="{_up}{_c["hub"]}">{e(_c["short"])}</a></p>
<h1>{e(t["num"])}. {e(t["name"])}</h1>{_sub}<p>CSS {e(_c["short"])} (optional Group {_c["group"]}), syllabus section {e(t["num"])}. MCQs for this section are coming soon.</p></div></section>
<section class="band"><div class="wrap"><article class="notes prose"{_la}>{_h}</article><div style="margin-top:28px">{nav}</div></div></section>{yt_band()}"""
        write(t['path'], page(t['path'], f'{t["name"]}: CSS {_c["short"]} Notes | Justujuu',
              f'CSS {_c["short"]} notes, section {t["num"]}: {t["name"]}. Past CSS questions and model answers on the FPSC syllabus.', cb, 'css',
              head_extra=_NASKH if _L in ('ar', 'sd', 'fa') else '', urdu=_L == 'bal'))
if ANT:   # Anthropology hub: twelve sections in three groups, guide, MCQ practice
    def _ant_rows(rng):
        out = ''
        for n in rng:
            t = ANT['topics'][n]
            if (ANT_NAME, t['name']) not in TOPIC: continue
            _s, _t = TOPIC[(ANT_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["num"])}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    ant_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Anthropology</p>
<h1>Anthropology for CSS: Notes, MCQs and Guide</h1><p>Anthropology is a 100-mark optional subject in Group VII of the CSS examination. Here are notes on all twelve sections of the FPSC syllabus, with concepts, thinkers and ethnographies, Pakistani examples, summary boxes and model outlines, MCQs with an explanation for every answer (past CSS questions marked with their year) and a 20-MCQ practice.</p>
<div class="btns"><a class="btn red" href="exams/css-anthropology.html">CSS MCQ practice (20 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/anthropology.html">CSS past papers</a><a class="btn ghost" href="{syl('anthropology')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>The discipline, culture and social organization</h2>{_ant_rows(range(0, 6))}<h2>Human problems, cities, change and ethnicity</h2>{_ant_rows(range(6, 10))}</div></section>
<section class="band soft"><div class="wrap"><h2>Anthropological theory and research methods</h2>{_ant_rows(range(10, 12))}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(ANT_NAME)}.html#testmount">Mixed test from all sections</a></div></div></section>
<section class="band" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>One paper of 100 marks in three hours: 20 MCQs (20 marks) in the first 30 minutes on an OMR sheet, with no negative marking, then written questions for 80 marks.</li>
<li>Recent MCQs test thinkers and their books (Tylor, Morgan, Frazer, Boas, Malinowski, Radcliffe-Brown, Evans-Pritchard, Lévi-Strauss, Geertz, Harris, Barth), kinship and marriage terms, forms of exchange and political organization, religion and magic, and fieldwork methods such as participant observation and the emic and etic views.</li>
<li>“None of these” is sometimes the right answer in FPSC papers, so read every option before choosing it.</li>
<li>Written answers gain from a clear definition, the main theories compared, ethnographic examples, Pakistani cases (Barth on Swat, Eglar on vartan bhanji, biradari, the jirga, urban migration and the Census 2023) and a short conclusion. Each notes chapter lists its past CSS questions, with model outlines.</li></ul>
<p>Also useful: the other Group VII subjects on the site, <a href="sociology-css.html">Sociology</a>, which shares many topics, <a href="psychology-css.html">Psychology</a>, <a href="punjabi-css.html">Punjabi</a> and <a href="pashto-css.html">Pashto</a>.</p></div></section>
{yt_band()}"""
    write('anthropology-css.html', page('anthropology-css.html', 'Anthropology for CSS: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          'Free CSS Anthropology preparation: notes on all twelve sections of the FPSC syllabus, MCQs with explanations including past CSS questions, and a 20-MCQ practice.', ant_body, 'css'))
if SOC:   # Sociology hub: twelve sections in three groups, guide, MCQ practice
    def _soc_rows(rng):
        out = ''
        for n in rng:
            t = SOC['topics'][n]
            if (SOC_NAME, t['name']) not in TOPIC: continue
            _s, _t = TOPIC[(SOC_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["num"])}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    soc_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Sociology</p>
<h1>Sociology for CSS: Notes, MCQs and Guide</h1><p>Sociology is a 100-mark optional subject in Group VII of the CSS examination. Here are notes on all twelve sections of the FPSC syllabus, with concepts, thinkers and books, Pakistani examples and figures, summary boxes and model outlines, MCQs with an explanation for every answer (past CSS questions marked with their year) and a 20-MCQ practice.</p>
<div class="btns"><a class="btn red" href="exams/css-sociology.html">CSS MCQ practice (20 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/sociology.html">CSS past papers</a><a class="btn ghost" href="{syl('sociology')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>General sociology: the individual, culture and society</h2>{_soc_rows(range(0, 5))}<h2>Change, community, institutions and Pakistan</h2>{_soc_rows(range(5, 10))}</div></section>
<section class="band soft"><div class="wrap"><h2>Sociological theory and research methods</h2>{_soc_rows(range(10, 12))}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(SOC_NAME)}.html#testmount">Mixed test from all sections</a></div></div></section>
<section class="band" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>One paper of 100 marks in three hours: 20 MCQs (20 marks) in the first 30 minutes on an OMR sheet, with no negative marking, then four written questions of 20 marks each, chosen from seven.</li>
<li>Recent MCQs (2022–2026) test thinkers and their concepts (Comte, Spencer, Durkheim, Marx, Weber, Mead, Cooley, Goffman, Merton, Parsons, Mills, Giddens, Bourdieu, Foucault, Ibn Khaldun), terms such as culture lag, anomie, mores and assimilation, social control and deviance, feudalism and bonded labour in Pakistan, and research methods: sampling, research design, ethics and participant observation.</li>
<li>In the 2026 paper “None of these” was the right answer in several questions, so read every option before choosing it.</li>
<li>Written answers gain from a clear definition, the main theories compared, Pakistani examples (biradari, the village, urban growth, the Census 2023 and survey figures) and a way forward. Each notes chapter lists its past CSS questions, with model outlines.</li></ul>
<p>Also useful: the other Group VII subjects on the site, <a href="psychology-css.html">Psychology</a>, <a href="punjabi-css.html">Punjabi</a> and <a href="pashto-css.html">Pashto</a>, and Gender Studies (Group V), which shares many topics: <a href="gender-studies-css.html">Gender Studies notes and MCQs</a>.</p></div></section>
{yt_band()}"""
    write('sociology-css.html', page('sociology-css.html', 'Sociology for CSS: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          'Free CSS Sociology preparation: notes on all twelve sections of the FPSC syllabus, MCQs with explanations including past CSS questions, and a 20-MCQ practice.', soc_body, 'css'))
if GND:   # Gender Studies hub: nine sections in three groups, guide, MCQ practice
    def _gnd_rows(rng):
        out = ''
        for n in rng:
            t = GND['topics'][n]
            if (GND_NAME, t['name']) not in TOPIC: continue
            _s, _t = TOPIC[(GND_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["num"])}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    gnd_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Gender Studies</p>
<h1>Gender Studies for CSS: Notes, MCQs and Guide</h1><p>Gender Studies is a 100-mark optional subject in Group V of the CSS examination. Here are notes on all nine sections of the FPSC syllabus, with concepts, thinkers and books, Pakistan’s laws and figures, summary boxes and model outlines, MCQs with an explanation for every answer (past CSS questions marked with their year) and a 20-MCQ practice.</p>
<div class="btns"><a class="btn red" href="exams/css-gender-studies.html">CSS MCQ practice (20 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/gender-studies.html">CSS past papers</a><a class="btn ghost" href="{syl('gender-studies')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>Concepts and theories</h2>{_gnd_rows(range(0, 4))}<h2>Gender, development and Pakistan</h2>{_gnd_rows(range(4, 7))}</div></section>
<section class="band soft"><div class="wrap"><h2>Gender-based violence and the case studies</h2>{_gnd_rows(range(7, 9))}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(GND_NAME)}.html#testmount">Mixed test from all sections</a></div></div></section>
<section class="band" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>One paper of 100 marks in three hours: 20 MCQs (20 marks) in the first 30 minutes on an OMR sheet, with no negative marking, then four written questions of 20 marks each, chosen from seven.</li>
<li>MCQs test terms (sex and gender, patriarchy, androgyny, intersectionality), thinkers and books (Wollstonecraft, Beauvoir, Friedan, Butler, Connell), the waves of feminism, WID, WAD and GAD, global indices, and Pakistan’s laws, bodies and figures.</li>
<li>Written answers gain from a clear definition, the main theories compared, Pakistan’s laws and the latest figures (Census 2023, the Labour Force Survey, the Global Gender Gap Report) and a way forward. Each notes chapter lists its past CSS questions, with model outlines.</li>
<li>Figures change every year: note the year of every rank and figure you quote, and check the latest edition before the exam.</li></ul>
<p>Also useful: the other Group V subject on the site, <a href="environmental-science-css.html">Environmental Science</a>.</p></div></section>
{yt_band()}"""
    write('gender-studies-css.html', page('gender-studies-css.html', 'Gender Studies for CSS: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          'Free CSS Gender Studies preparation: notes on all nine sections of the FPSC syllabus, MCQs with explanations including past CSS questions, and a 20-MCQ practice.', gnd_body, 'css'))
if PSY:   # Psychology hub: fourteen sections in three groups, guide, MCQ practice
    def _psy_rows(rng):
        out = ''
        for n in rng:
            t = PSY['topics'][n]
            if (PSY_NAME, t['name']) not in TOPIC: continue
            _s, _t = TOPIC[(PSY_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["num"])}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    psy_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Psychology</p>
<h1>Psychology for CSS: Notes, MCQs and Guide</h1><p>Psychology is a 100-mark optional subject in Group VII of the CSS examination (and an optional subject in the PPSC PMS examination). Here are notes on all fourteen sections of the FPSC syllabus, with theories, classic studies and key terms, summary boxes and model outlines, MCQs with an explanation for every answer (past CSS questions marked with their year) and a 20-MCQ practice.</p>
<div class="btns"><a class="btn red" href="exams/css-psychology.html">CSS MCQ practice (20 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/psychology.html">CSS past papers</a><a class="btn ghost" href="{syl('psychology')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>Foundations: the mind, the brain and behaviour</h2>{_psy_rows(range(0, 5))}<h2>Assessment, personality and intelligence</h2>{_psy_rows(range(5, 8))}</div></section>
<section class="band soft"><div class="wrap"><h2>Social, developmental and applied psychology</h2>{_psy_rows(range(8, 14))}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(PSY_NAME)}.html#testmount">Mixed test from all sections</a></div></div></section>
<section class="band" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>One paper of 100 marks in three hours: 20 MCQs (20 marks) in the first 30 minutes on an OMR sheet, with no negative marking, then written questions for 80 marks.</li>
<li>MCQs test thinkers and their theories, classic studies with their year and finding (Pavlov, Skinner, Milgram, Asch, Piaget, Maslow), brain areas, test terms (reliability, validity, norms) and disorders.</li>
<li>Written answers gain from a definition, the main theories compared, the classic studies as evidence, a critical comment and an example from Pakistan. Each notes chapter lists its past CSS questions, with model outlines.</li>
<li>Keep a one-page table of thinkers, studies and years for each section and revise it every week.</li></ul>
<p>Also useful: the other Group VII subjects on the site, <a href="punjabi-css.html">Punjabi</a> and <a href="pashto-css.html">Pashto</a>.</p></div></section>
{yt_band()}"""
    write('psychology-css.html', page('psychology-css.html', 'Psychology for CSS: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          'Free CSS Psychology preparation: notes on all fourteen sections of the FPSC syllabus, MCQs with explanations including past CSS questions, and a 20-MCQ practice.', psy_body, 'css'))
if PSH:   # CSS Pashto hub: the ten syllabus parts, guide, MCQ practice
    _psr = ''
    for i, t in enumerate(PSH['topics']):
        k = (PSH_NAME, PSH_TN[t['name']])
        if k not in TOPIC: continue
        _s, _t = TOPIC[k]
        nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
        _psr += f'<div class="topic"><a class="t" href="{_t["path"]}">{_ROM[i]}. {e(t["name"])} <span lang="ur" dir="rtl">{e(t["pa"])}</span></a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
    ps_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Pashto</p>
<h1>Pashto for CSS: Notes, MCQs and Guide</h1><p>Pashto is a 100-mark optional subject in Group VII of the CSS examination: 20 MCQs in the first 30 minutes, then written answers. Here are notes in Pashto on all ten parts of the FPSC syllabus, MCQs with an explanation for every answer, and a 20-MCQ practice test.</p>
<p lang="ur" dir="rtl" class="urline">پښتو (اختیاري مضمون): ژبه او ګرامر، د ادب تاریخ، کلتور، ژباړه، تنقید، کلاسیکه او عصري شاعري، ولسي ادب او متلونه</p>
<div class="btns"><a class="btn red" href="exams/css-pashto.html">CSS MCQ practice (20 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/pashto.html">CSS past papers</a><a class="btn ghost" href="{syl('pashto')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>The ten parts of the FPSC syllabus</h2>{_psr}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(PSH_NAME)}.html#testmount">Mixed test from all parts</a></div></div></section>
<section class="band soft" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>The paper opens with 20 MCQs (20 marks, 30 minutes) on an OMR sheet, with no negative marking, so attempt every question. The written part carries 80 marks.</li>
<li>The written part asks for an essay on Pashto culture or a personality, translation of passages and proverbs from Pashto into English or Urdu and the other way round, and questions on the language, grammar, literary history, criticism, the prescribed classical and modern poets and folk forms.</li>
<li>The prescribed poets are Khushal Khan Khattak, Rahman Baba, Abdul Hamid Baba, Ali Khan and Kazim Khan Sheda (classical), and Amir Hamza Shinwari, Ghani Khan, Qalandar Momand, Abdur Rahim Majzoob and Younas Khalil (modern). Learn each poet's life, books, themes and style, with a few lines you can quote.</li>
<li>Folk forms to know: tappa (landay), charbaita, neemakai, badala and proverbs. Practise translating proverbs both ways; they come every year.</li>
<li>Each notes chapter covers one part of the syllabus, with past CSS questions and a model answer outline. Read a chapter, then take its test.</li></ul>
<p>Past papers for every year are on the <a href="css-past-papers/pashto.html">Pashto past papers page</a>; the syllabus outline is on the <a href="css-syllabus.html#opt-pashto">CSS syllabus page</a>.</p></div></section>
{yt_band()}"""
    write('pashto-css.html', page('pashto-css.html', 'Pashto for CSS: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          'Free CSS Pashto preparation: notes in Pashto on all ten parts of the FPSC syllabus, from Khushal Khan Khattak and Rahman Baba to Ghani Khan, folk literature and proverbs, with MCQs and a 20-MCQ practice test.', ps_body, 'css', urdu=True))
if PJ:   # CSS Punjabi hub: the seven syllabus parts, guide, MCQ practice
    _pr = ''
    for i, t in enumerate(PJ['topics']):
        k = (PJ_NAME, PJ_TN[t['name']])
        if k not in TOPIC: continue
        _s, _t = TOPIC[k]
        nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
        _pr += f'<div class="topic"><a class="t" href="{_t["path"]}">({"ABCDEFG"[i]}) {e(t["name"])} <span lang="ur" dir="rtl">{e(t["pa"])}</span> · {t["marks"]} marks</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
    pj_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Punjabi</p>
<h1>Punjabi for CSS: Notes, MCQs and Guide</h1><p>Punjabi is a 100-mark optional subject in Group VII of the CSS examination: 20 MCQs in the first 30 minutes, then written answers. Here are notes in Punjabi (Shahmukhi) on all seven parts of the FPSC syllabus, MCQs with an explanation for every answer, and a 20-MCQ practice test.</p>
<p lang="ur" dir="rtl" class="urline">پنجابی (اختیاری مضمون): زبان دی تاریخ، کلاسیکی تے جدید شاعری، اسلامی ادب، تخلیقی نثر، تحقیق و تنقید، اصناف تے لوک ادب</p>
<div class="btns"><a class="btn red" href="exams/css-punjabi.html">CSS MCQ practice (20 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/punjabi.html">CSS past papers</a><a class="btn ghost" href="{syl('punjabi')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>The seven parts of the FPSC syllabus</h2>{_pr}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(PJ_NAME)}.html#testmount">Mixed test from all parts</a></div></div></section>
<section class="band soft" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>The paper opens with 20 MCQs (20 marks, 30 minutes) on an OMR sheet, with no negative marking, so attempt every question. The written part carries 80 marks.</li>
<li>The MCQs mostly ask which poet or writer wrote which book, how a genre is recognised (shalok, kafi, si-harfi, dohra, mahiya, boli, tappa), the sounds and scripts of Punjabi, and literary movements.</li>
<li>Each notes chapter covers one part of the syllabus: the writers and their books, the main themes, past CSS questions and a model answer outline. Read a chapter, then take its test.</li>
<li>For written answers, name the book and the writer, quote a line or two from the classical poets, and explain the theme in your own words.</li></ul>
<p>Past papers for every year are on the <a href="css-past-papers/punjabi.html">Punjabi past papers page</a>; the syllabus outline is on the <a href="css-syllabus.html#opt-punjabi">CSS syllabus page</a>.</p></div></section>
{yt_band()}"""
    write('punjabi-css.html', page('punjabi-css.html', 'Punjabi for CSS: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          'Free CSS Punjabi preparation: notes in Punjabi (Shahmukhi) on all seven parts of the FPSC syllabus, from Baba Farid and Waris Shah to modern poetry, prose and folk literature, with MCQs and a 20-MCQ practice test.', pj_body, 'css', urdu=True))
if PAF:   # CSS Pakistan Affairs hub: all 28 syllabus topics in five groups; MCQ topics and notes-only chapters
    def _paf_rows(nums):
        out = ''
        for n in nums:
            t = PAF['topics'][n - 1]
            if (PAF_NAME, t['name']) in TOPIC:
                _s, _t = TOPIC[(PAF_NAME, t['name'])]
                nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
                out += f'<div class="topic"><a class="t" href="{_t["path"]}">{t["num"]}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
            elif PAF_BOOK:
                c = next(c for c in PAF_BOOK['chapters'] if c['title'] == t['name'])
                out += f'<div class="topic"><a class="t" href="{c["path"]}">{t["num"]}. {e(t["name"])}</a><span class="n">Notes · MCQs coming soon</span></div>'
        return out
    paf_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Pakistan Affairs</p>
<h1>CSS Pakistan Affairs: Notes, MCQs and Guide</h1><p>Pakistan Affairs is a compulsory CSS paper (General Knowledge Paper III, 100 marks): 20 MCQs in the first 30 minutes, then written answers. Here are notes on all 28 topics of the FPSC syllabus, MCQs with an explanation for every answer (past CSS questions marked with their year) and MCQ practice for the objective part.</p>
<div class="btns"><a class="btn red" href="exams/css-pakistan-affairs.html">CSS MCQ practice (20 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="{syl('pakistan-affairs')}" target="_blank" rel="noopener">FPSC syllabus (PDF)</a><a class="btn ghost" href="css-past-papers/pakistan-affairs.html">CSS past papers</a></div></div></section>
<section class="band"><div class="wrap"><h2>Ideology, history, politics and the Constitution</h2>{_paf_rows([1, 12, 15, 6, 27])}</div></section>
<section class="band soft"><div class="wrap"><h2>Land, people, economy and society</h2>{_paf_rows([2, 7, 20, 26, 16, 28])}</div></section>
<section class="band"><div class="wrap"><h2>Pakistan in the region and the world</h2>{_paf_rows([3, 5, 9, 14, 13, 21, 22, 23, 24, 17, 10])}</div></section>
<section class="band soft"><div class="wrap"><h2>Security and sovereignty</h2>{_paf_rows([4, 11, 8, 25, 18, 19])}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(PAF_NAME)}.html#testmount">Mixed test from all topics</a></div></div></section>
<section class="band" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>The paper opens with 20 MCQs (20 marks, 30 minutes) on an OMR sheet, with no negative marking, so attempt every question.</li>
<li>To pass, you need 120 out of 300 in the three General Knowledge papers together: General Science and Ability, Current Affairs and Pakistan Affairs.</li>
<li>Past MCQs lean on dates, books and authors, places, passes and rivers, articles of the Constitution, missiles, agreements and current figures; history before 1947 supplies a large share.</li>
<li>Recent papers also ask about current events: constitutional amendments, the economy, defence and foreign relations. Keep up with <a href="international-events.html">International Events</a> and the <a href="mcqs/current-affairs.html">Current Affairs</a> MCQs.</li>
<li>For the written part, answer with an outline, dates, figures and a clear argument; the notes give model outlines and the themes of past CSS questions.</li></ul>
<p>See every syllabus topic with the Justujuu pages that cover it on the <a href="css-syllabus.html#pa">CSS syllabus page</a>. Also useful: {sjl('Pre-Partition History', 'Pre-Partition History')}, {sjl(PS2_NAME, 'Pakistan Studies II') if PS2 else ''} and {sjl('Pakistan Economy and Development', 'Pakistan Economy')}.</p></div></section>
{yt_band()}"""
    paf_body = _with_econ(paf_body)
    write('pakistan-affairs.html', page('pakistan-affairs.html', 'CSS Pakistan Affairs: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          'Free CSS Pakistan Affairs preparation: notes on all 28 FPSC syllabus topics, MCQs with explanations including past CSS questions, and a 20-MCQ practice test.', paf_body, 'css'))
if CSCA:   # CSS Current Affairs hub: all 34 syllabus heads by part
    def _cs_rows(nums):
        out = ''
        for n in nums:
            t = CSCA['topics'][n - 1]
            if (CSCA_NAME, t['name']) not in TOPIC: continue
            _s, _t = TOPIC[(CSCA_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    cs_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Current Affairs</p>
<h1>CSS Current Affairs: Notes, MCQs and Guide</h1><p>Current Affairs is a compulsory CSS paper (General Knowledge Paper II, 100 marks): 20 MCQs in the first 30 minutes, then written answers. Here are notes on all 34 heads of the FPSC syllabus, MCQs with an explanation for every answer (past CSS questions marked with their year) and MCQ practice for the objective part.</p>
<div class="btns"><a class="btn red" href="exams/css-current-affairs.html">CSS MCQ practice (20 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="{syl('current-affairs')}" target="_blank" rel="noopener">FPSC syllabus (PDF)</a><a class="btn ghost" href="css-past-papers/current-affairs.html">CSS past papers</a><a class="btn ghost" href="international-events.html">International Events</a></div></div></section>
<section class="band"><div class="wrap"><h2>Part I: Pakistan’s domestic affairs <span class="mk">20 marks</span></h2>{_cs_rows([1, 2, 3])}</div></section>
<section class="band soft"><div class="wrap"><h2>Part II: Pakistan’s external affairs <span class="mk">40 marks</span></h2><h3>Neighbours, the Muslim world and the United States</h3>{_cs_rows([4, 5, 6, 7, 8, 9, 10, 11, 12])}<h3>International and regional organizations</h3>{_cs_rows([13, 14, 15, 16, 17, 18])}</div></section>
<section class="band"><div class="wrap"><h2>Part III: Global issues <span class="mk">40 marks</span></h2><h3>Security, conflicts and nuclear issues</h3>{_cs_rows([19, 24, 26, 27, 32, 33, 34])}<h3>Economy, trade, development, environment and rights</h3>{_cs_rows([20, 28, 31, 30, 25, 22, 23, 29, 21])}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(CSCA_NAME)}.html#testmount">Mixed test from all topics</a></div></div></section>
<section class="band soft" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>The paper opens with 20 MCQs (20 marks, 30 minutes) on an OMR sheet, with no negative marking, so attempt every question.</li>
<li>To pass, you need 120 out of 300 in the three General Knowledge papers together: General Science and Ability, Current Affairs and Pakistan Affairs.</li>
<li>The syllabus gives 20 marks to Pakistan’s domestic affairs and 40 each to its external affairs and to global issues, so most of your time should go to Parts II and III.</li>
<li>MCQs ask about recent events (summits, elections, agreements, office-holders, reports and rankings) as well as background facts (when an organization was founded, where it sits, who its members are). Note the date and one or two figures for each event.</li>
<li>For the written part, build each answer on background, the present position, Pakistan’s interest and a way forward, with dates and figures; each notes chapter ends with points for this.</li>
<li>Current affairs change every week: read <a href="international-events.html">International Events</a> for the latest on the big stories, and the <a href="mcqs/current-affairs.html">Current Affairs</a> MCQs for more practice.</li></ul>
<p>See every syllabus head with all the Justujuu pages that cover it on the <a href="css-syllabus.html#ca">CSS syllabus page</a>. Also useful: <a href="pakistan-affairs.html">Pakistan Affairs</a>, {sjl('International Organizations', 'International Organizations')} and {sjl('Pakistan Economy and Development', 'Pakistan Economy')}.</p></div></section>
{yt_band()}"""
    cs_body = _with_econ(cs_body)
    write('css-current-affairs.html', page('css-current-affairs.html', 'CSS Current Affairs: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          'Free CSS Current Affairs preparation: notes on all 34 heads of the FPSC syllabus, MCQs with explanations including past CSS questions, and a 20-MCQ practice test.', cs_body, 'css'))
if IA:   # PMS International Affairs hub: all thirty syllabus topics by part; MCQ topics and notes-only chapters
    def _ia_rows(part):
        out = ''
        for t in IA['topics']:
            if t['part'] != part: continue
            if (IA_NAME, t['name']) in TOPIC:
                _s, _t = TOPIC[(IA_NAME, t['name'])]
                nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
                out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
            elif IA_BOOK:
                c = next(c for c in IA_BOOK['chapters'] if c['title'] == t['name'])
                out += f'<div class="topic"><a class="t" href="{c["path"]}">{e(t["name"])}</a><span class="n">Notes · MCQs coming soon</span></div>'
        return out
    _ia_guide = tbl(['Part', 'What it covers'], [
        ['A: International affairs', 'How the global order evolved; multipolarity and great-power competition; South Asia; globalization and digital diplomacy; climate, AI and cyber security; international institutions and their reform; energy, chokepoints and strategic resources; sanctions and economic leverage; challenges to multilateralism'],
        ['B: Foreign policy of Pakistan', 'Pakistan’s geostrategic and geoeconomic significance; the making and evolution of its foreign policy; relations with neighbours, the Muslim world and the major powers; its role in organisations; Kashmir, Palestine and other issues; water, trade and maritime diplomacy; future challenges'],
        ['C: National security', 'The concept of national security; the external environment and defence doctrine; the armed forces and civil–military relations; extremism and terrorism, the National Action Plan, Paigham-e-Pakistan and NACTA; economic, energy, water, food, climate and health security; nuclear deterrence; hybrid and information warfare; AI and cyber security']])
    ia_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="pms.html">PMS</a> › International Affairs</p>
<h1>PMS International Affairs (Paper IX): Notes, MCQs and Guide</h1><p>International Affairs is Paper IX of PPSC’s Combined Competitive Examination: 100 marks, with 25 marks of MCQs and 75 of written answers. Here are notes on every topic of PPSC’s syllabus in its three parts, MCQs with an explanation for every answer, and MCQ practice for the objective part.</p>
<div class="btns"><a class="btn red" href="exams/ppsc-pms-international-affairs.html">Paper IX MCQ practice (25 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="assets/files/pms-syllabus/paper-9-international-affairs.pdf" target="_blank" rel="noopener">PPSC syllabus (PDF)</a><a class="btn ghost" href="international-events.html">International Events</a>{'<a class="btn ghost" href="pms-international-affairs-model-answers.html">Likely questions and model answers</a>' if IA.get('exam') else ''}</div></div></section>
<section class="band"><div class="wrap"><h2>Part A: International affairs</h2>{_ia_rows('A')}</div></section>
<section class="band soft"><div class="wrap"><h2>Part B: Foreign policy of Pakistan</h2>{_ia_rows('B')}</div></section>
<section class="band"><div class="wrap"><h2>Part C: National security</h2>{_ia_rows('C')}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(IA_NAME)}.html#testmount">Mixed test from all topics</a></div></div></section>
<section class="band soft" id="guide"><div class="wrap prose"><h2>The paper</h2>{_ia_guide}
<h3>How to prepare</h3><ul><li>Read one topic’s notes a day and do its MCQs; keep a one-page list of dates, treaties, summits and resolutions for each part.</li><li>For the written part, build every answer around Pakistan: its interests, its position and the policy options, with recent examples.</li><li>Keep up with the news: the <a href="international-events.html">International Events</a> pages explain this year’s crises in plain words, and the <a href="international-relations.html">International Relations</a> notes give the theory behind them.</li></ul>
<p class="note">PPSC says the topics in its syllabus are a guide only. Check the latest notices on the PPSC website.</p></div></section>
{yt_band()}"""
    write('pms-international-affairs.html', page('pms-international-affairs.html', 'PMS International Affairs (Paper IX): Notes, MCQs and Guide | Justujuu',
          'Free PPSC PMS International Affairs (Paper IX) preparation: notes on every syllabus topic in its three parts, MCQs with explanations and a 25-MCQ practice test.', ia_body, 'exams'))
    if IA.get('exam'):   # second edition of the notes (27 Dec 2026): likely questions and full model answers for all three parts
        _ex = re.sub(r'(<table>.*?</table>)', r'<div class="scroll">\1</div>', IA['exam'], flags=re.S)
        _ex = re.sub(r'<p>(?=[^<]*\S[^<]*<strong>[^<]*</strong>[^<]*</p>)', '<p class="inl">', _ex)
        _eb = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="pms.html">PMS</a> › <a href="pms-international-affairs.html">International Affairs</a> › Model answers</p>
<h1>PMS International Affairs: Likely Questions and Model Answers</h1><p>Likely written questions on all three parts of PPSC’s Paper IX, an outline answer, and full model answers built around Pakistan’s interests, with current facts. Read the topic notes first, then practise writing answers of your own.</p>
<div class="btns"><a class="btn red" href="pms-international-affairs.html">All topics and notes</a><a class="btn ghost" href="exams/ppsc-pms-international-affairs.html">Paper IX MCQ practice (25 MCQs)</a></div></div></section>
<section class="band"><div class="wrap"><article class="notes prose">{_ex}</article></div></section>{yt_band()}"""
        write('pms-international-affairs-model-answers.html', page('pms-international-affairs-model-answers.html', 'PMS International Affairs (Paper IX): Likely Questions and Model Answers | Justujuu',
              'Likely written questions and full model answers for PPSC PMS International Affairs (Paper IX): global order, the foreign policy of Pakistan and national security.', _eb, 'exams'))
if ENV:   # Environmental Science hub: eight topics in three groups, guide, MCQ practice
    def _env_rows(nums):
        out = ''
        for n in nums:
            t = ENV['topics'][n - 1]
            if (ENV_NAME, t['name']) not in TOPIC: continue
            _s, _t = TOPIC[(ENV_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["num"])}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    env_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Environmental Science</p>
<h1>Environmental Science for CSS: Notes, MCQs and Guide</h1><p>Environmental Science is a 100-mark optional subject in Group V of the CSS examination. Here are notes on all eight topics of the FPSC syllabus, MCQs with an explanation for every answer (past CSS questions marked with their year) and MCQ practice for the objective part.</p>
<div class="btns"><a class="btn red" href="exams/css-environmental-science.html">CSS MCQ practice (20 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/environmental-sciences.html">CSS past papers</a><a class="btn ghost" href="{syl('environmental-sciences')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>Ideas and the science</h2>{_env_rows([1, 2, 3])}</div></section>
<section class="band soft"><div class="wrap"><h2>Pollution and climate change</h2>{_env_rows([4, 5])}</div></section>
<section class="band"><div class="wrap"><h2>Law, governance and management</h2>{_env_rows([6, 7, 8])}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(ENV_NAME)}.html#testmount">Mixed test from all topics</a></div></div></section>
<section class="band soft" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>One paper of 100 marks in three hours: 20 MCQs (20 marks) in the first 30 minutes on an OMR sheet, with no negative marking, then written questions for 80 marks.</li>
<li>MCQs ask for dates and places of conferences and treaties, the laws of Pakistan (PEPA 1997, the Climate Change Act 2017, Article 9A), pollutants and their limits, and key terms such as carrying capacity, EIA screening and the polluter pays principle.</li>
<li>Written questions ask you to explain and apply: sustainable development, the causes and costs of pollution, climate change and Pakistan, environmental governance after the 18th Amendment, global agreements and environmental assessment. Use figures from recent reports and a Pakistan example in every answer.</li>
<li>Keep a one-page list of conventions with their year, place and Pakistan's ratification, and a second list of Pakistan's laws and policies.</li>
<li>Each notes chapter ends with past CSS questions and model outlines; practise writing one answer a day in 30 to 35 minutes.</li></ul>
<p>Also useful: the general-knowledge <a href="mcqs/{SJ_BY['Environment Studies']['slug']}.html">Environment Studies MCQs</a>, <a href="general-science-ability.html">General Science and Ability</a> (environmental science part) and <a href="css-current-affairs.html">CSS Current Affairs</a> (climate change and global issues).</p></div></section>
{yt_band()}"""
    write('environmental-science-css.html', page('environmental-science-css.html', 'Environmental Science for CSS: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          'Free CSS Environmental Science preparation: notes on all eight topics of the FPSC syllabus with Pakistan examples, MCQs with explanations including past CSS questions, and a 20-MCQ practice test.', env_body, 'css'))
if EUH:   # European History hub: thirteen sections in three groups, guide, MCQ practice
    def _euh_rows(rng):
        out = ''
        for n in rng:
            t = EUH['topics'][n]
            if (EUH_NAME, t['name']) not in TOPIC: continue
            _s, _t = TOPIC[(EUH_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["num"])}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    euh_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › European History</p>
<h1>European History for CSS: Notes, MCQs and Guide</h1><p>European History is a 100-mark optional subject in Group IV of the CSS examination. Here are notes on all thirteen sections of the FPSC syllabus, from 1789 to 2012, with dates, people and treaties, summary boxes and model outlines, MCQs with an explanation for every answer (past CSS questions marked with their year) and a 20-MCQ practice.</p>
<div class="btns"><a class="btn red" href="exams/css-european-history.html">CSS MCQ practice (20 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/european-history.html">CSS past papers</a><a class="btn ghost" href="{syl('european-history')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>Revolution, reaction and the Eastern Question (1789–1856)</h2>{_euh_rows(range(0, 4))}<h2>Nation-states and the First World War (1848–1919)</h2>{_euh_rows(range(4, 8))}</div></section>
<section class="band soft"><div class="wrap"><h2>Dictators, the Second World War, the Cold War and after (1919–2012)</h2>{_euh_rows(range(8, 13))}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(EUH_NAME)}.html#testmount">Mixed test from all sections</a></div></div></section>
<section class="band" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>One paper of 100 marks in three hours: 20 MCQs (20 marks) in the first 30 minutes on an OMR sheet, with no negative marking, then written questions for 80 marks.</li>
<li>MCQs test dates, treaties, battles, conferences and statesmen: learn each treaty with its year, its signatories and one key term.</li>
<li>Written answers gain from a clear timeline, causes and results, the views of historians and a short assessment. Each notes chapter lists its past CSS questions, with model outlines.</li>
<li>Keep one chronology page for each period and a list of treaties from Vienna (1815) to Lisbon (2007); revise them every week.</li></ul>
<p>Also useful: <a href="international-relations.html">International Relations</a> (the Cold War and European integration) and the other Group IV subjects, <a href="history-of-usa.html">History of USA</a> and <a href="islamic-history-css.html">Islamic History and Culture</a>.</p></div></section>
{yt_band()}"""
    write('european-history-css.html', page('european-history-css.html', 'European History for CSS: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          'Free CSS European History preparation: notes on all thirteen sections of the FPSC syllabus from the French Revolution to 2012, MCQs with explanations including past CSS questions, and a 20-MCQ practice.', euh_body, 'css'))
if IHC:   # Islamic History and Culture hub: twelve sections in three groups, guide, MCQ practice
    def _ihc_rows(rng):
        out = ''
        for n in rng:
            t = IHC['topics'][n]
            if (IHC_NAME, t['name']) not in TOPIC: continue
            _s, _t = TOPIC[(IHC_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["num"])}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    ihc_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Islamic History and Culture</p>
<h1>Islamic History and Culture for CSS: Notes, MCQs and Guide</h1><p>Islamic History and Culture is a 100-mark optional subject in Group IV of the CSS examination. Here are notes on all twelve sections of the FPSC syllabus, with dates, people and institutions, summary boxes and model outlines, MCQs with an explanation for every answer (past CSS questions marked with their year) and a 20-MCQ practice.</p>
<div class="btns"><a class="btn red" href="exams/css-islamic-history-culture.html">CSS MCQ practice (20 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/islamic-history-and-culture.html">CSS past papers</a><a class="btn ghost" href="{syl('islamic-history-and-culture')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>Before Islam, the Prophet (PBUH) and the Pious Caliphate</h2>{_ihc_rows(range(0, 5))}<h2>Dynasties and empires: Umayyads to Ottomans</h2>{_ihc_rows(range(5, 10))}</div></section>
<section class="band soft"><div class="wrap"><h2>Sufism and Islam in the modern world</h2>{_ihc_rows(range(10, 12))}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(IHC_NAME)}.html#testmount">Mixed test from all sections</a></div></div></section>
<section class="band" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>One paper of 100 marks in three hours: 20 MCQs (20 marks) in the first 30 minutes on an OMR sheet, with no negative marking, then written questions for 80 marks.</li>
<li>MCQs test dates, battles, treaties, people, books and institutions: the Prophetic age and the Pious Caliphate give the largest share of past questions, followed by the Abbasids, the Umayyads and Muslim Spain.</li>
<li>Written answers gain from a clear timeline, the causes and results of events, the names of sources and historians, and a short assessment. Each notes chapter lists its past CSS questions, with model outlines.</li>
<li>Keep a one-page chronology for each dynasty and revise it every week.</li></ul>
<p>Also useful: <a href="islamic-studies-css.html">Islamic Studies for CSS</a> (compulsory paper) and <a href="history-of-usa.html">History of USA</a> (the same Group IV).</p></div></section>
{yt_band()}"""
    write('islamic-history-css.html', page('islamic-history-css.html', 'Islamic History and Culture for CSS: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          'Free CSS Islamic History and Culture preparation: notes on all twelve sections of the FPSC syllabus, MCQs with explanations including past CSS questions, and a 20-MCQ practice.', ihc_body, 'css'))
if PAD:   # Public Administration hub: twelve sections in three groups, guide, MCQ practice
    def _pad_rows(rng):
        out = ''
        for n in rng:
            t = PAD['topics'][n]
            if (PAD_NAME, t['name']) not in TOPIC: continue
            _s, _t = TOPIC[(PAD_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["num"])}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    pad_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Public Administration</p>
<h1>Public Administration for CSS: Notes, MCQs and Guide</h1><p>Public Administration is a 100-mark optional subject in Group III of the CSS examination (and an optional subject in the PPSC PMS examination). Here are notes on all twelve sections of the FPSC syllabus, with Pakistan’s institutions and latest facts, summary boxes and model outlines, MCQs with an explanation for every answer (past CSS questions marked with their year) and a 20-MCQ practice.</p>
<div class="btns"><a class="btn red" href="exams/css-public-administration.html">CSS MCQ practice (20 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/public-administration.html">CSS past papers</a><a class="btn ghost" href="{syl('public-administration')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>Concepts, theories and the policy process</h2>{_pad_rows(range(0, 3))}<h2>Managing money, people and the law</h2>{_pad_rows(range(3, 7))}</div></section>
<section class="band soft"><div class="wrap"><h2>Administration in Pakistan: civil service, local government, reform and accountability</h2>{_pad_rows(range(7, 12))}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(PAD_NAME)}.html#testmount">Mixed test from all sections</a></div></div></section>
<section class="band" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>One paper of 100 marks in three hours: 20 MCQs (20 marks) in the first 30 minutes on an OMR sheet, with no negative marking, then written questions for 80 marks.</li>
<li>MCQs test thinkers and theories (Wilson, Weber, Taylor, Fayol, Simon, the New Public Management), budgeting and personnel terms, administrative law, and Pakistan’s civil service, local government laws and reforms.</li>
<li>Written answers gain from a clear definition, a theory, Pakistan’s facts with their year (the 18th and 27th Amendments, budget figures, local government laws, civil service reforms) and a short way forward. Each notes chapter lists its past CSS questions, with model outlines.</li>
<li>Learn the latest figures with their year, because examiners notice old figures.</li></ul>
<p>Also useful: <a href="governance-css.html">Governance and Public Policies</a> (the same Group III), the <a href="political-science.html">Political Science notes</a> and <a href="law.html">Constitutional Law</a>.</p></div></section>
{yt_band()}"""
    write('public-administration-css.html', page('public-administration-css.html', 'Public Administration for CSS: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          'Free CSS Public Administration preparation: notes on all twelve sections of the FPSC syllabus with Pakistan’s latest facts, MCQs with explanations including past CSS questions, and a 20-MCQ practice.', pad_body, 'css'))
if GOV:   # Governance and Public Policies hub: eleven sections in three groups, guide, MCQ practice
    def _gov_rows(rng):
        out = ''
        for n in rng:
            t = GOV['topics'][n]
            if (GOV_NAME, t['name']) not in TOPIC: continue
            _s, _t = TOPIC[(GOV_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["num"])}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    gov_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Governance and Public Policies</p>
<h1>Governance and Public Policies for CSS: Notes, MCQs and Guide</h1><p>Governance and Public Policies is a 100-mark optional subject in Group III of the CSS examination. Here are notes on all eleven sections of the FPSC syllabus, with Pakistan’s institutions and latest facts, summary boxes and model outlines, MCQs with an explanation for every answer (past CSS questions marked with their year) and a 20-MCQ practice.</p>
<div class="btns"><a class="btn red" href="exams/css-governance-public-policies.html">CSS MCQ practice (20 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/governance-and-public-policies.html">CSS past papers</a><a class="btn ghost" href="{syl('governance-and-public-policies')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>Concepts, theories and measurement</h2>{_gov_rows(range(0, 3))}<h2>Institutions, accountability and the policy process</h2>{_gov_rows(range(3, 7))}</div></section>
<section class="band soft"><div class="wrap"><h2>Governance in Pakistan, citizens and Islam</h2>{_gov_rows(range(7, 11))}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(GOV_NAME)}.html#testmount">Mixed test from all sections</a></div></div></section>
<section class="band" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>One paper of 100 marks in three hours: 20 MCQs (20 marks) in the first 30 minutes on an OMR sheet, with no negative marking, then four questions of 20 marks chosen from seven.</li>
<li>MCQs test definitions and thinkers (Weber, Wilson, Goodnow, the New Public Management, network governance), the World Bank’s six governance indicators and other indices, Pakistan’s planning and accountability institutions, and the constitutional basis of federalism and local government.</li>
<li>Written answers gain from a clear definition, a theory, Pakistan’s facts with their year (indices, the 18th, 26th and 27th Amendments, the NFC, local government laws) and a short way forward. Each notes chapter lists its past CSS questions, with model outlines.</li>
<li>Learn the latest ranks and scores with the year of each report, because examiners notice old figures.</li></ul>
<p>Also useful: the <a href="political-science.html">Political Science notes</a> (state, institutions and government in Pakistan) and <a href="law.html">Constitutional Law</a>.</p></div></section>
{yt_band()}"""
    write('governance-css.html', page('governance-css.html', 'Governance and Public Policies for CSS: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          'Free CSS Governance and Public Policies preparation: notes on all eleven sections of the FPSC syllabus with Pakistan’s latest facts, MCQs with explanations including past CSS questions, and a 20-MCQ practice.', gov_body, 'css'))
if ECS:   # Pakistan's economy in numbers: key-figure tiles, revised figures, eight tables with the change, official sources
    def _num(v):
        v = v.replace('−', '-').replace(',', '').replace('+', '').replace('%', '').strip()
        try: return float(v)
        except ValueError: return None
    def _chg(a, b):
        x, y = _num(a), _num(b)
        if x is None or y is None: return ''
        if '%' in a:
            d = round(x - y, 2)
            return ('▲ ' if d > 0 else '▼ ' if d < 0 else '') + f'{abs(d):g} pts'
        if x < 0 <= y or y < 0 <= x: return 'Surplus to deficit' if x < 0 else 'Deficit to surplus'
        if y == 0: return ''
        d = round((x - y) / abs(y) * 100, 1)
        return ('▲ ' if d > 0 else '▼ ' if d < 0 else '') + f'{abs(d):g}%'
    # key figures: (label, indicator in the sheet, unit prefix, unit suffix, True if a rise is good)
    ES_KEY = [('Real GDP growth', 'Real GDP growth', '', '', True),
              ('Average inflation (CPI)', 'Average national consumer price', '', '', False),
              ('Income per person', 'Gross national income per person', '$', '', True),
              ('Workers’ remittances', 'Overseas worker remittances', '$', ' bn', True),
              ('Current account', 'Current account balance', '$', ' m', True),
              ('SBP reserves (30 June)', 'Foreign exchange reserves held by the State Bank', '$', ' bn', True),
              ('Public debt', 'Gross public debt as a share of GDP', '', ' of GDP', False),
              ('Overall budget deficit', 'Overall budget deficit as a share', '', ' of GDP', False),
              ('Primary surplus', 'Primary surplus as a share', '', ' of GDP', True),
              ('FBR tax collection', 'Federal Board of Revenue tax', 'Rs', ' tr', True),
              ('Unemployment (LFS)', 'Unemployment rate', '', '', False),
              ('Poverty rate', 'National poverty rate', '', '', False)]
    _fy = lambda c: re.sub(r'FY ?(\d{4})-\d\d(\d\d)', r'FY \1-\2', c)
    def _yr(ind):
        for p in ECS['parts']:
            for sec in p['sections']:
                if any(r[0].startswith(ind) for r in sec['rows']): return sec['cols'][1].split(' ')[0], sec['cols'][2].split(' ')[0]
    tiles = ''
    for lab, ind, pre, suf, up_good in ES_KEY:
        a, b = _es(ind, 1), _es(ind, 2)
        x, y = _num(a), _num(b)
        good = (x > y) == up_good if x != y else None
        y1, y0 = _yr(ind)
        fmt = lambda v: (('−' if v.startswith(('−', '-')) else '') + pre + v.lstrip('−-+')) + suf
        tiles += (f'<div class="est{" good" if good else " bad" if good is False else ""}"><span class="l">{e(lab)}</span><span class="v">{e(fmt(a))}</span>'
                  f'<span class="c">{e(_fy(y1))} · was {e(fmt(b))} in {e(_fy(y0))}</span></div>')
    srcs = ECS['sources']
    ref = lambda ns: ' '.join(f'<a href="#src-{n}">[{n}]</a>' for n in ns)
    parts_html = ''
    for pi, p in enumerate(ECS['parts']):
        secs = ''
        for sec in p['sections']:
            sec = dict(sec, cols=[_fy(c) for c in sec['cols']])
            head = ''.join(f'<th>{e(c)}</th>' for c in sec['cols']) + '<th>Change</th>'
            rows = ''.join('<tr>' + f'<td data-l="{e(sec["cols"][0])}">{e(r[0])}</td>' + ''.join(f'<td data-l="{e(sec["cols"][i])}"><b>{e(v)}</b></td>' if i == 1 else f'<td data-l="{e(sec["cols"][i])}">{e(v)}</td>' for i, v in enumerate(r[1:], 1))
                           + f'<td data-l="Change" class="chg">{e(_chg(r[1], r[2]))}</td></tr>' for r in sec['rows'])
            notes = ''.join(f'<li>{e(n)}</li>' for n in sec['notes'])
            secs += (f'<h3>{e(sec["title"])}</h3><div class="tblwrap"><table class="stack estbl"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
                     f'<ul class="esnote">{notes}<li>Sources: {ref(sec["refs"])}</li></ul>')
        parts_html += f'<section class="band{" soft" if pi % 2 else ""}" id="part-{pi + 1}"><div class="wrap prose" style="max-width:1000px"><h2>{e(p["title"])}</h2>{secs}</div></section>\n'
    src_html = ''.join(f'<li id="src-{k}">{e(v["text"])}' + (f' <a href="{e(v["url"])}" target="_blank" rel="noopener">Official source ↗</a>' if v['url'] else '') + '</li>' for k, v in srcs.items())
    chips = ''.join(f'<a href="#part-{i + 1}">{e(p["title"])}</a>' for i, p in enumerate(ECS['parts']))
    es_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="notes.html">Study notes</a> › Pakistan’s economy in numbers</p>
<h1>Pakistan’s Economy in Numbers: Key Statistics 2025-26</h1><p>The official figures for the financial year 2025-26 (1 July 2025 to 30 June 2026), each beside the year before, from the Pakistan Bureau of Statistics, the Finance Division and the State Bank. Learn them for PMS Paper X (Economy and Development), the current-affairs part of the PMS GK paper, CSS Economics, Pakistan Affairs and Current Affairs, and job tests. Updated {e(ECS["date"])}.</p>
<div class="btns"><a class="btn red" href="#key">The key figures</a>{sjl('Pakistan Economy and Development', 'Pakistan Economy MCQs').replace('<a ', '<a class="btn ghost" ', 1)}<a class="btn ghost" href="exams/ppsc-pms-pakistan-economy-and-development.html">PMS Economy practice</a>{'<a class="btn ghost" href="economics-css.html">CSS Economics</a>' if ECN else ''}</div>
<div class="chips" style="margin-top:14px">{chips}<a href="#sources">Sources</a></div></div></section>
<section class="band" id="key"><div class="wrap"><h2>The key figures at a glance</h2><p class="lead">Green means the year got better on that measure, red that it got worse.</p><div class="estiles">{tiles}</div>
<div class="soonbox" style="margin-top:22px"><b>Which figure should I write? First estimates and revised figures</b><p>Several figures were revised after the Economic Survey (June 2026). The Survey gave GDP growth of 3.7 percent and income per person of $1,901; the revised national accounts (October 2026) give {e(_es("Real GDP growth"))} and ${e(_es("Gross national income per person"))}. The State Bank first reported a current account deficit of $139 million; the revised figure is ${e(_es("Current account balance").lstrip("−-"))} million. MCQs may use either figure, so look at the options; in a written answer give the latest figure and say where it comes from.</p></div></div></section>
{parts_html}<section class="band" id="sources"><div class="wrap prose" style="max-width:1000px"><h2>Sources</h2><p>{e(" ".join(ECS["intro"]))} Page and table numbers are those of the official publications.</p><ol class="fns">{src_html}</ol>
<p>Practise: {sjl('Pakistan Economy and Development', 'Pakistan Economy and Development MCQs')}{' · <a href="economics-css.html">Economics for CSS</a>' if ECN else ''}{' · <a href="pakistan-affairs.html">Pakistan Affairs</a>' if PAF else ''}{' · <a href="css-current-affairs.html">CSS Current Affairs</a>' if CSCA else ''}.</p></div></section>
{yt_band()}"""
    write(ECS_PAGE, page(ECS_PAGE, 'Pakistan Economy Statistics 2025-26: GDP, Inflation, Debt, Remittances, Poverty | Justujuu',
          'Pakistan’s key economic statistics for 2025-26 against 2024-25: GDP growth, inflation, remittances, trade, current account, public debt, reserves, budget deficit, Punjab’s finances, employment and poverty, from official sources.', es_body, 'notes'))
if ECN:   # Economics hub: sixteen topics by paper, guide, two MCQ practices
    def _ecn_rows(rng):
        out = ''
        for n in rng:
            t = ECN['topics'][n]
            if (ECN_NAME, t['name']) not in TOPIC: continue
            _s, _t = TOPIC[(ECN_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["num"])}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    ecn_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Economics</p>
<h1>Economics for CSS: Notes, MCQs and Guide</h1><p>Economics is a 200-mark optional subject in Group I of the CSS examination, in two papers of 100 marks. Here are notes on all sixteen topics of the FPSC syllabus, with diagrams explained in words, Pakistan’s latest figures and summary boxes, MCQs with an explanation for every answer (past CSS questions marked with their year) and MCQ practice for each paper.</p>
<div class="btns"><a class="btn red" href="exams/css-economics-paper-1.html">Paper I MCQ practice</a><a class="btn" href="exams/css-economics-paper-2.html">Paper II MCQ practice</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/economics.html">CSS past papers</a><a class="btn ghost" href="{syl('economics')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>Paper I: economic theory</h2>{_ecn_rows(range(0, 6))}</div></section>
<section class="band soft"><div class="wrap"><h2>Paper II: the economy of Pakistan</h2>{_ecn_rows(range(6, 16))}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(ECN_NAME)}.html#testmount">Mixed test from all topics</a></div></div></section>
<section class="band" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The papers and how to prepare</h2>
<ul><li>Two papers of 100 marks, each in three hours: 20 MCQs (20 marks) in the first 30 minutes on an OMR sheet, with no negative marking, then four written questions of 20 marks each.</li>
<li>Recent MCQs test definitions, the shapes and shifts of standard curves and quick reasoning: utility, elasticity, market structures, national income, the multiplier, IS-LM, the quantity theory, comparative advantage, the Gini coefficient and the HDI; in Paper II, the facts and policies of Pakistan’s economy.</li>
<li>Written answers gain from a labelled diagram, a definition, the theory in steps, Pakistan’s figures and a short critique. Each notes chapter lists its past CSS questions year by year, with model outlines.</li>
<li>For Paper II, learn the latest figures of the Pakistan Economic Survey, the budget and the State Bank’s reports, and say which year each figure belongs to.</li></ul>
<p>Also useful: <a href="mcqs/{SJ_BY['Pakistan Economy and Development']['slug']}.html">Pakistan Economy and Development MCQs</a> (PMS Paper X) and the <a href="css-current-affairs.html">CSS Current Affairs</a> economic topics.</p></div></section>
{yt_band()}"""
    ecn_body = _with_econ(ecn_body)
    write('economics-css.html', page('economics-css.html', 'Economics for CSS: Notes, MCQs and Guide for Papers I and II (FPSC Syllabus) | Justujuu',
          'Free CSS Economics preparation for Papers I and II: notes on all sixteen topics of the FPSC syllabus with Pakistan’s latest figures, MCQs with explanations including past CSS questions, and 20-MCQ practice for each paper.', ecn_body, 'css'))
if CHM:   # Chemistry hub: twenty topics by paper and branch, guide, two MCQ practices
    def _chm_rows(rng):
        out = ''
        for n in rng:
            t = CHM['topics'][n]
            if (CHM_NAME, t['name']) not in TOPIC: continue
            _s, _t = TOPIC[(CHM_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["num"])}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    chm_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Chemistry</p>
<h1>Chemistry for CSS: Notes, MCQs and Guide</h1><p>Chemistry is a 200-mark optional subject in Group II of the CSS examination, in two papers of 100 marks. Here are notes on all twenty topics of the FPSC syllabus, with equations, mechanisms, worked problems and summary boxes, MCQs with an explanation for every answer (past CSS questions marked with their year) and MCQ practice for each paper.</p>
<div class="btns"><a class="btn red" href="exams/css-chemistry-paper-1.html">Paper I MCQ practice</a><a class="btn" href="exams/css-chemistry-paper-2.html">Paper II MCQ practice</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/chemistry.html">CSS past papers</a><a class="btn ghost" href="{syl('chemistry')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>Paper I</h2><h3>Physical chemistry</h3>{_chm_rows(range(0, 5))}<h3>Analytical chemistry</h3>{_chm_rows(range(5, 7))}<h3>Inorganic chemistry</h3>{_chm_rows(range(7, 10))}</div></section>
<section class="band soft"><div class="wrap"><h2>Paper II</h2><h3>Organic chemistry</h3>{_chm_rows(range(10, 17))}<h3>Biochemistry</h3>{_chm_rows(range(17, 19))}<h3>Applied chemistry</h3>{_chm_rows(range(19, 20))}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(CHM_NAME)}.html#testmount">Mixed test from all topics</a></div></div></section>
<section class="band" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The papers and how to prepare</h2>
<ul><li>Two papers of 100 marks, each in three hours: 20 MCQs (20 marks) in the first 30 minutes on an OMR sheet, with no negative marking, then written questions for 80 marks.</li>
<li>Recent MCQs test definitions, laws and quick sums: bond orders, hybridization and shapes, pH and buffers, rate laws and half-lives, Nernst and Kohlrausch, isotherms, Rf values, reagents and products, and industrial raw materials. Learn the constants and formulas in the summary boxes.</li>
<li>Written questions ask you to derive, explain with a mechanism or diagram, and solve a numerical. Some come back nearly every year: the particle in a box, Kohlrausch’s law and the Nernst equation, Gibbs energy and K, the Arrhenius equation, the Langmuir isotherm, VSEPR shapes, HSAB, crystal field theory and the Jahn–Teller effect; in Paper II hyperconjugation and resonance, electrophilic aromatic substitution, SN1/SN2, R/S configuration, spectroscopy, metabolism and cement. Each notes chapter lists its past CSS questions year by year, with model outlines.</li>
<li>Write mechanisms with curved arrows, give units with every number and draw labelled diagrams; practise one derivation and one numerical a day.</li></ul>
<p>Also useful: the general-knowledge <a href="mcqs/{SJ_BY['Physical Sciences']['slug']}.html">Physical Sciences MCQs</a> and <a href="general-science-ability.html">General Science and Ability</a> (physical sciences part of the compulsory paper).</p></div></section>
{yt_band()}"""
    write('chemistry-css.html', page('chemistry-css.html', 'Chemistry for CSS: Notes, MCQs and Guide for Papers I and II (FPSC Syllabus) | Justujuu',
          'Free CSS Chemistry preparation for Papers I and II: notes on all twenty topics of the FPSC syllabus with mechanisms and worked problems, MCQs with explanations including past CSS questions, and 20-MCQ practice for each paper.', chm_body, 'css'))
if PHY:   # Physics hub: eight topics by paper, guide, two MCQ practices
    def _phy_rows(rng):
        out = ''
        for n in rng:
            t = PHY['topics'][n]
            if (PHY_NAME, t['name']) not in TOPIC: continue
            _s, _t = TOPIC[(PHY_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["num"])}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    phy_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Physics</p>
<h1>Physics for CSS: Notes, MCQs and Guide</h1><p>Physics is a 200-mark optional subject in Group II of the CSS examination, in two papers of 100 marks. Here are notes on all eight topics of the FPSC syllabus, with derivations, worked problems and summary boxes, MCQs with an explanation for every answer (past CSS questions marked with their year) and MCQ practice for each paper.</p>
<div class="btns"><a class="btn red" href="exams/css-physics-paper-1.html">Paper I MCQ practice</a><a class="btn" href="exams/css-physics-paper-2.html">Paper II MCQ practice</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/physics.html">CSS past papers</a><a class="btn ghost" href="{syl('physics')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>Paper I: mechanics, fluids, waves and heat</h2>{_phy_rows(range(0, 4))}</div></section>
<section class="band soft"><div class="wrap"><h2>Paper II: electricity, modern, solid-state and nuclear physics</h2>{_phy_rows(range(4, 8))}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(PHY_NAME)}.html#testmount">Mixed test from all topics</a></div></div></section>
<section class="band" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The papers and how to prepare</h2>
<ul><li>Two papers of 100 marks, each in three hours: 20 MCQs (20 marks) in the first 30 minutes on an OMR sheet, with no negative marking, then four of seven written questions of 20 marks each. A calculator is allowed.</li>
<li>Recent MCQs test quick sums and basic facts: the magnitude of a vector, a dot product, which quantity is a scalar, SI units and dimensions, moments of inertia, the escape speed, Doppler shifts, Bohr levels, half-lives. Each takes about a minute and a half, so learn the standard values (g, G, c, h, e, the electron mass) and the formulas in the summary boxes.</li>
<li>Written questions ask you to state and derive a law, then apply it to a numerical. Some come back again and again: Stokes’ theorem, Kepler’s laws with a satellite, Young’s double slit and the grating, the three statistics (Fermi–Dirac, Bose–Einstein, Maxwell–Boltzmann), Maxwell’s equations, the particle in a box, and the magic numbers. Each notes chapter lists its past CSS questions year by year, with model outlines.</li>
<li>Draw a labelled diagram wherever it helps, give units with every number and box the final answer. Practise one derivation and one numerical a day.</li></ul>
<p>Also useful: the general-knowledge <a href="mcqs/{SJ_BY['Physical Sciences']['slug']}.html">Physical Sciences MCQs</a> and <a href="general-science-ability.html">General Science and Ability</a> (physical sciences part of the compulsory paper).</p></div></section>
{yt_band()}"""
    write('physics-css.html', page('physics-css.html', 'Physics for CSS: Notes, MCQs and Guide for Papers I and II (FPSC Syllabus) | Justujuu',
          'Free CSS Physics preparation for Papers I and II: notes on all eight topics of the FPSC syllabus with derivations and worked problems, MCQs with explanations including past CSS questions, and 20-MCQ practice for each paper.', phy_body, 'css'))
if USA:   # History of USA hub: topics in five periods, guide, MCQ practice
    def _usa_rows(nums):
        out = ''
        for n in nums:
            t = USA['topics'][n - 1]
            if (USA_NAME, t['name']) not in TOPIC: continue
            _s, _t = TOPIC[(USA_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["num"])}. {e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    usa_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › History of USA</p>
<h1>History of USA for CSS: Notes, MCQs and Guide</h1><p>History of USA is a 100-mark optional subject in Group IV of the CSS examination. Here are notes on all 21 topics of the FPSC syllabus, MCQs with an explanation for every answer (past CSS questions marked with their year) and MCQ practice for the objective part.</p>
<div class="btns"><a class="btn red" href="exams/css-history-of-usa.html">CSS MCQ practice (20 MCQs)</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/history-of-usa.html">CSS past papers</a><a class="btn ghost" href="{syl('history-of-usa')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>From Native America to the Civil War</h2>{_usa_rows([1, 2, 3, 4, 5, 6])}</div></section>
<section class="band soft"><div class="wrap"><h2>Industry, reform and the world wars</h2>{_usa_rows([7, 15, 16, 8])}</div></section>
<section class="band"><div class="wrap"><h2>The Cold War and the sole superpower</h2>{_usa_rows([9, 10, 11, 17])}</div></section>
<section class="band soft"><div class="wrap"><h2>The USA in today’s world</h2>{_usa_rows([12, 13, 14, 18])}</div></section>
<section class="band"><div class="wrap"><h2>How the US government works</h2>{_usa_rows([19, 20, 21])}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(USA_NAME)}.html#testmount">Mixed test from all topics</a></div></div></section>
<section class="band soft" id="guide"><div class="wrap prose" style="max-width:1000px"><h2>The paper and how to prepare</h2>
<ul><li>One paper of 100 marks in three hours: 20 MCQs (20 marks) in the first 30 minutes on an OMR sheet, with no negative marking, then written questions for 80 marks.</li>
<li>MCQs ask for dates, presidents, laws, treaties, amendments and court cases. Keep a one-page timeline for each topic and learn the first, last and most famous of each kind.</li>
<li>Written questions usually ask why something happened and what it changed: the Revolution, the Constitution, the Civil War, the New Deal, the Cold War, civil rights and the war on terror. Build each answer on background, causes, the main events, results and your assessment.</li>
<li>Link the later topics to Pakistan where the question allows: the alliances of the 1950s, Afghanistan in the 1980s, the war on terror and relations today.</li>
<li>The notes end each topic with past CSS questions and model outlines; practise writing one answer a day in 30 to 35 minutes.</li></ul>
<p>Also useful: <a href="international-relations.html">International Relations</a> (the Cold War and US foreign policy), <a href="political-science.html">Political Science</a> (the US system of government) and <a href="international-events.html">International Events</a> for the latest news.</p></div></section>
{yt_band()}"""
    write('history-of-usa.html', page('history-of-usa.html', 'History of USA for CSS: Notes, MCQs and Guide (FPSC Syllabus) | Justujuu',
          'Free CSS History of USA preparation: notes on all 21 topics of the FPSC syllabus, MCQs with explanations including past CSS questions, and a 20-MCQ practice test.', usa_body, 'css'))
if IR:   # International Relations hub: guide, topics by paper, MCQ practice
    def _ir_rows(paper):
        out = ''
        for t in IR['topics']:
            if t['paper'] != paper: continue
            _s, _t = TOPIC[(IR_NAME, t['name'])]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    _ir_guide = tbl(['Paper', 'What it covers', 'Marks'], [
        ['Paper I (theory)', 'Definition and scope, the nation-state system, realism, liberalism, constructivism and other approaches; power, security, balance of power, foreign policy; war, strategic culture and deterrence; political economy; nationalism and globalization; diplomacy, international law and arms control; the UN, IMF, World Bank and ICJ', '100: 20 MCQs (30 minutes) + 80 written'],
        ['Paper II (history and issues)', 'The world between the wars, the Cold War and after; international and regional organisations and their reform; foreign policies of the USA, Russia, China, India and Pakistan and others; South Asia and Afghanistan; weapons of mass destruction; great-power policies, Kashmir and Palestine', '100: 20 MCQs (30 minutes) + 80 written']])
    ir_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › International Relations</p>
<h1>International Relations for CSS: Notes, MCQs and Guide</h1><p>International Relations is a 200-mark optional subject in Group I of the CSS examination, in two papers. Here are notes on the full FPSC syllabus, MCQs with an explanation for every answer, past CSS questions and MCQ practice for each paper.</p>
<div class="btns"><a class="btn red" href="exams/css-international-relations-paper-1.html">Paper I MCQ practice</a><a class="btn" href="exams/css-international-relations-paper-2.html">Paper II MCQ practice</a><a class="btn ghost" href="#guide">Paper guide</a><a class="btn ghost" href="css-past-papers/international-relations.html">CSS past papers</a><a class="btn ghost" href="{syl('international-relations')}" target="_blank" rel="noopener">Official syllabus (FPSC, PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>Paper I: theory, power and institutions</h2>{_ir_rows('I')}</div></section>
<section class="band soft"><div class="wrap"><h2>Paper II: history, foreign policy and current issues</h2>{_ir_rows('II')}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(IR_NAME)}.html#testmount">Mixed test from all topics</a></div></div></section>
<section class="band" id="guide"><div class="wrap prose"><h2>The two papers</h2>{_ir_guide}
<h3>How to prepare</h3><ul><li>Read Paper I first: the theories and concepts are the tools you use in every Paper II answer.</li><li>For each Paper II topic, keep a one-page timeline and a list of treaties, summits and resolutions with their years.</li><li>Link answers to Pakistan wherever the question allows: its alliances, the UN, the SCO, China, the USA, India and Afghanistan.</li><li>Recent events (2025–26) are marked in the MCQs and notes; read the <a href="international-events.html">International Events</a> pages for the latest news.</li></ul>
<p class="notice">Political Science (also Group I) shares the international relations part of its Paper II with this subject: see the <a href="political-science.html">Political Science notes</a>.</p></div></section>
{yt_band()}"""
    write('international-relations.html', page('international-relations.html', 'International Relations for CSS: Notes, MCQs and Guide | Justujuu',
          'Free CSS International Relations preparation: notes on the full FPSC syllabus (Paper I and II), MCQs with explanations, past CSS questions and MCQ practice tests.', ir_body, 'css'))
write('css-syllabus.html', page('css-syllabus.html','CSS Syllabus 2027: Compulsory and Optional Papers Explained | Justujuu', 'Complete CSS syllabus by FPSC in plain words: English Essay, Precis and Composition, General Science and Ability, Current Affairs, Pakistan Affairs, Islamic Studies and all optional groups.', css_syl, 'css'))

U = 'https://www.fpsc.gov.pk/uploads/content/'
CSS_PAPERS = [  # FPSC's own question-paper files (Competitive Examination, compulsory papers)
 ('2026', [('English Essay', '1782899057049_ESSAY_26.pdf'), ('English (Precis and Composition)', '1782899025347_ENGLISH_P_C_.pdf'), ('General Science and Ability', '1782899111895_GK-I_.pdf'),
           ('Current Affairs', '1782899093320_GK2_CA_.pdf'), ('Pakistan Affairs', '1782899102392_GK3_PAK_AFFAIRS_.pdf'), ('Islamic Studies', '1782899188485_ISLAMIC_STUDIES.pdf')]),
 ('2025', [('English Essay', '1781593519918_ESSAY.pdf'), ('English (Precis and Composition)', '1781593353365_ENGLISH_P_C_.pdf'), ('General Science and Ability', '1781593733687_GK-I.pdf'),
           ('Current Affairs', '1781593708923_GK2_CA_.pdf'), ('Pakistan Affairs', '1781593721080_GK3_PAK_AFFAIRS_.pdf'), ('Islamic Studies', '1781594039147_ISLAMIC_STUDIES.pdf')]),
 ('2024', [('English Essay', '1783311926959_ESSAY.pdf'), ('English (Precis and Composition)', '1783311891604_ENGLISH_P_C_.pdf'), ('General Science and Ability', '1783311986592_GK-I.pdf'),
           ('Current Affairs', '1783311968019_GK2_CA_.pdf'), ('Pakistan Affairs', '1783311977399_GK3_PAK_AFFAIRS_.pdf'), ('Islamic Studies', '1783312061799_ISLAMIC_STUDIES.pdf'),
           ('Comparative Study of Major Religions', '1783311821217_COMARATIVE_ST._NM_.pdf')]),
 ('2023', [('English Essay', '1783316397681_Essay.pdf'), ('English (Precis and Composition)', '1783316367641_English_P_C_subjective.pdf'), ('General Science and Ability', '1783316446932_GK-I_General_Science_and_Ability_.pdf'),
           ('Pakistan Affairs', '1783316436932_GK3_Pakistan_Affairs_.pdf'), ('Islamic Studies', '1783316519430_Islamic_Studies.pdf')]),
]
PRACT = {'English Essay': '<a href="english/essay-corner.html">Essay corner</a>', 'English (Precis and Composition)': '<a href="english/precis-corner.html">Precis corner</a>' + (', <a href="english-precis-composition.html">notes and MCQs</a>' if EPC else ''),
         'General Science and Ability': links(*(['<a href="general-science-ability.html">Notes and MCQs</a>', '<a href="exams/css-general-science-ability.html">MCQ practice</a>'] if GSA else [sjl('Physical Sciences', 'Science MCQs')])), 'Current Affairs': links(*(['<a href="css-current-affairs.html">Notes and MCQs</a>', '<a href="exams/css-current-affairs.html">MCQ practice</a>'] if CSCA else []), sjl('Current Affairs', 'Current Affairs MCQs')),
         'Pakistan Affairs': links(*(['<a href="pakistan-affairs.html">Notes and MCQs</a>', '<a href="exams/css-pakistan-affairs.html">MCQ practice</a>'] if PAF else []), sjl('Pre-Partition History', 'Pre-partition history'), sjl('Pakistan Studies', 'Pakistan Studies MCQs'), *([sjl(PS2_NAME, 'Pakistani society')] if PS2 else [])), 'Islamic Studies': links(*(['<a href="islamic-studies-css-pms.html">Notes and MCQs (CSS and PMS)</a>', '<a href="exams/css-islamic-studies.html">MCQ practice</a>'] if ISL else []), sjl('Islamic Studies', 'Islamic Studies MCQs')), 'Comparative Study of Major Religions': ''}
def paper_row(n, f):
    return [f'<a href="{U}{f}" target="_blank" rel="noopener">{e(n)}</a>', PRACT.get(n, '')]
# ---------- AJK Elementary and Secondary Education jobs through NTS (owner's advertisement, 11 Dec 2026) ----------
# Syllabus: the Department's NTS screening-test syllabus (owner, 25 Dec 2026), AJK_POSTS above; practice tests for the four posts.
AJK_ROWS = [  # district: steno m/f, junior clerk m/f, lab assistant (girls' wing), computer assistant m/f (constituencies summed)
 ('Muzaffarabad', 0, 0, 1, 0, 0, 0, 0), ('Jhelum Valley', 0, 0, 1, 0, 0, 0, 0), ('Neelum', 0, 1, 2, 1, 0, 0, 0),
 ('Bagh', 0, 0, 0, 2, 1, 0, 1), ('Haveli', 1, 0, 1, 1, 0, 0, 0), ('Poonch', 1, 1, 6, 5, 0, 0, 0), ('Sudhnoti', 0, 0, 7, 1, 0, 0, 1),
 ('Kotli', 1, 0, 7, 1, 0, 0, 1), ('Mirpur', 1, 1, 3, 8, 0, 0, 4), ('Bhimber', 0, 0, 8, 12, 1, 6, 3)]
_ajk_tot = [sum(r[i] for r in AJK_ROWS) for i in range(1, 8)]
assert _ajk_tot == [4, 3, 36, 31, 2, 6, 10], _ajk_tot   # totals printed in the advertisement
_z = lambda v: str(v) if v else '–'
ajk_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="job-tests.html">Job tests</a> › AJK Education Department jobs</p>
<h1>AJK Elementary and Secondary Education Jobs 2026 (NTS)</h1><p>The Department of Elementary and Secondary Education, Azad Government of the State of Jammu and Kashmir, has advertised 92 posts in its schools and offices: Stenographer, Junior Clerk, Laboratory Assistant and Computer Assistant. Applications are online through NTS until <b>25 December 2026</b>.</p>
<div class="btns"><a class="btn red" href="https://www.nts.org.pk" target="_blank" rel="noopener">Apply on nts.org.pk</a><a class="btn ghost" href="#posts">Posts and seats</a><a class="btn ghost" href="typing-test.html">Typing speed test</a></div></div></section>
<section class="band"><div class="wrap" style="max-width:1000px"><h2 id="syllabus">NTS screening test: syllabus and practice tests</h2>
<p>The Department has published the syllabus of the screening test: 100 marks for each post, at least 50% to pass. Stenographers and Junior Clerks who are short-listed then take a qualifying typing test in English and Urdu.</p>
<div class="btns">{''.join(f'<a class="btn red" href="exams/{p[0]}.html">{p[1]} practice test</a>' for p in AJK_POSTS)}</div>
{''.join(f'<h3 style="margin-top:20px">{p[1]} ({p[2]})</h3>' + tbl(["Syllabus head", "Weight", "Practice on Justujuu"], [[_AJN[k], f"{n}%", "✓ in the practice test"] for k, n in p[3]] + [[h, f"{n}%", "<span class=\"prepsoon\">Will be developed soon</span>"] for h, n in p[4]] + ([["Skill test (qualifying, short-listed candidates only)", p[5], '<a href="typing-test.html">Typing speed test</a>']] if p[5] else [])) for p in AJK_POSTS)}
<p class="note">Headings are shortened from the Department's syllabus. English and Urdu are 10 marks each for Stenographer and Junior Clerk and 5 each for the two B-07 posts; Pakistan and Kashmir Studies are 5 + 5 (3 + 2 for Lab Assistant). InPage questions will be added later. NTS gives no number of questions or time, so the practice tests use one MCQ per mark and one minute each.</p>
<h2 id="posts" style="margin-top:26px">Posts, scale and qualification</h2>
{tbl(["Post", "Scale", "Seats", "Who can apply", "Qualification"], [
 ["Stenographer", "B-14", "7 (male wing 4, female wing 3)", "Men and women", "Graduation with a 6-month diploma in MS Office (Word, Excel, PowerPoint); typing 40 words a minute in English and Urdu"],
 ["Junior Clerk", "B-11", "67 (male wing 36, female wing 31)", "Men and women", "Graduation from an HEC-recognised university; typing 25 words a minute in English and Urdu"],
 ["Laboratory Assistant", "B-07", "2 (female wing)", "Women only", "Graduation (2nd division) with science from an HEC-recognised university"],
 ["Computer Assistant", "B-07", "16 (male wing 6, female wing 10)", "Men for the male wing, women for the female wing", "Graduation (2nd division) from an HEC-recognised university with a one-year computer course"]])}
<h2 style="margin-top:26px">Seats by district</h2><p class="note">Seats are filled district-wise (Stenographer, Junior Clerk) and constituency-wise (Laboratory and Computer Assistant). Only candidates with the domicile of a district or constituency that has a seat can apply for it.</p>
{tbl(["District", "Steno (M / F)", "Junior Clerk (M / F)", "Lab Asst (F)", "Computer Asst (M / F)"],
     [[d, f"{_z(a)} / {_z(b)}", f"{_z(c)} / {_z(dd)}", _z(lab), f"{_z(cm)} / {_z(cf)}"] for d, a, b, c, dd, lab, cm, cf in AJK_ROWS]
     + [["<b>Total</b>", "<b>4 / 3</b>", "<b>36 / 31</b>", "<b>2</b>", "<b>6 / 10</b>"]])}
<p class="note">M and F are the male and female wings (posts in boys' and girls' institutions and offices). Computer Assistant seats: Bagh (LA-16), Sudhnoti (LA-24), Kotli (LA-12), Mirpur (LA-1, LA-2, LA-4) and Bhimber (LA-5, LA-6, LA-7); Laboratory Assistant: Bagh (LA-14) and Bhimber (LA-6). Check your constituency in the advertisement.</p>
<h2 style="margin-top:26px">How to apply</h2><ul>
<li>Apply online only, on <a href="https://www.nts.org.pk" target="_blank" rel="noopener">www.nts.org.pk</a>; handwritten or posted applications are not accepted.</li>
<li>Last date: <b>25 December 2026</b>.</li>
<li>Test fee: Rs 650 for each post, paid through 1Bill / 1Link (ATM, internet or mobile banking, Easypaisa, JazzCash or TCS counter). Apply and pay separately for each post.</li>
<li>No documents by post; bring originals to the test or interview.</li></ul>
<h2 style="margin-top:26px">Main conditions</h2><ul>
<li>Upper age limit 40 years on the closing date (this already includes the general relaxation).</li>
<li>Domicile and State Subject certificate of the district or constituency of the seat; a married woman applies on her husband's domicile and State Subject.</li>
<li>Government servants apply through their department.</li>
<li>Degrees and certificates must be issued before the closing date; marks are counted, not division or CGPA (convert CGPA to marks before applying).</li>
<li>NTS screening test: at least 50% marks to pass; roll number slips on the NTS website; bring your CNIC. No TA/DA for the test or interview.</li></ul>
<p class="notice">From the Department's advertisement (Section Officer (Admin), ESE Department, AJK; NTS helpline 051-8444441). Always confirm on <a href="https://www.nts.org.pk" target="_blank" rel="noopener">nts.org.pk</a> and <a href="https://www.ese.gok.pk" target="_blank" rel="noopener">ese.gok.pk</a> before you apply.</p>
</div></section>
{wa_band()}{yt_band()}"""
write('ajk-education-jobs-2026.html', page('ajk-education-jobs-2026.html', 'AJK Education Department Jobs 2026 through NTS: 92 Posts, Syllabus and Practice Tests | Justujuu',
      'AJK Elementary and Secondary Education Department jobs 2026 through NTS: Stenographer, Junior Clerk, Laboratory Assistant and Computer Assistant; NTS screening test syllabus, practice tests, seats by district and how to apply.', ajk_body, 'exams'))

# ---------- KPPSC Advertisement 10/2026 (owner's copy of the advertisement, 11 Dec 2026): 25 serials, 176 posts ----------
# (serial, post, BPS, department, seats, quotas, (min, max age), gender, qualification in short, allocation)
# allocation: dict of seats by merit/zone/quota where the advertisement gives one, else a short text
KP_ZONES = ['Merit', 'Zone-I', 'Zone-II', 'Zone-III', 'Zone-IV', 'Zone-V', 'Zone-VI']
def _kpz(*v, extra=()):
    cols = KP_ZONES + list(extra)
    return {c: n for c, n in zip(cols, v) if n}
KP_POSTS = [
 (1, 'Female Librarian (minority quota)', 17, 'Elementary and Secondary Education', 1, 'Minority', (21, 35), 'Female', 'At least second-class Master’s or four-year BS in Library and Information Sciences', 'Merit'),
 (2, 'Sub Accountant', 16, 'Finance', 49, 'General, female, disabled, minority', (21, 35), 'Male and female', 'At least second-class Bachelor’s in Commerce or Business Administration, or ACMA, or MBA', _kpz(8, 5, 7, 5, 5, 4, 5, 6, 3, 1, extra=['Female', 'Minority', 'Disabled'])),
 (3, 'Sub Divisional Forest Officer', 17, 'Forestry, Environment, Climate Change and Wildlife', 21, 'General, female, minority', (21, 32), 'Male and female', 'Second-class M.Sc or four-year BS in Forestry', _kpz(4, 3, 3, 2, 2, 2, 2, 2, 1, extra=['Female', 'Minority'])),
 (4, 'Sub Divisional Wildlife Officer', 17, 'Forestry, Environment, Climate Change and Wildlife', 17, 'General, female, minority', (21, 32), 'Male and female', 'Master’s in Wildlife, Forestry or National Park Management; if none is available, M.Sc Zoology or Botany (2nd division), then B.Sc Wildlife/Forestry, B.Sc Animal Husbandry, BVSc or DVM', _kpz(2, 2, 2, 1, 1, 1, 1, 5, 2, extra=['Female', 'Minority'])),
 (5, 'Veterinary Officer / Surgeon', 17, 'Forestry, Environment, Climate Change and Wildlife', 3, 'General', (18, 28), 'Male and female', 'At least second-division DVM and registration with the Pakistan Veterinary Medical Council', _kpz(1, 1, 1)),
 (6, 'GIS Specialist', 17, 'Forestry, Environment, Climate Change and Wildlife', 1, 'General', (18, 28), 'Male and female', 'At least second-class Master’s in GIS; if none is available, a Master’s in Computer Science or a postgraduate diploma in GIS', 'Merit'),
 (7, 'Forest Ranger (minority quota)', 16, 'Forestry, Environment, Climate Change and Wildlife', 1, 'Minority', (18, 30), 'Male', 'B.Sc or four-year BS in Forestry; one year of training at the Pakistan Forest Institute for graduates of other universities, a medical board certificate and a five-year service bond', 'Merit'),
 (8, 'Assistant Director', 17, 'Forestry, Environment, Climate Change and Wildlife', 3, 'General', (22, 30), 'Male and female', 'At least second-class Master’s in Forestry, Sociology, Rural Sociology, Rural Development, Social Work, Anthropology, Economics, Computer Science or IT', _kpz(1, 1, 1)),
 (9, 'Assistant Director', 17, 'Forestry, Environment, Climate Change and Wildlife', 2, 'General', (22, 30), 'Male and female', 'At least second-class Master’s in Rural Development, Sociology, Rural Sociology, Social Work, Anthropology, Home Economics, Agriculture Extension, Mass Communication or Forestry', _kpz(1, 1)),
 (10, 'Senior Band Master', 16, 'Home and Tribal Affairs', 1, 'General', (40, 50), 'Male', 'Ex-serviceman of the Pakistan Army (Naib Subedar or Havaldar) qualified as a Band Master from the Army School of Music', 'Merit'),
 (11, 'Labour Officer', 16, 'Labour', 1, 'General', (25, 35), 'Male and female', 'At least second-class LLB/BS Law, or a second-class Master’s in Economics, Business or Public Administration, plus a six-month certificate in advanced office automation', 'Zone-II'),
 (12, 'Assistant District Attorney', 17, 'Law, Parliamentary Affairs and Human Rights', 10, 'General, minority', (25, 35), 'Male and female', 'Practising lawyer with a second-class LLB and three years at the Bar', _kpz(2, 1, 1, 1, 1, 1, 1, 2, extra=['Minority'])),
 (13, 'Assistant Solicitor', 17, 'Law, Parliamentary Affairs and Human Rights', 1, 'General', (21, 32), 'Male and female', 'At least second-class LLB, five years at the Bar, three of them in the High Court', 'Merit'),
 (14, 'Deputy District Attorney', 18, 'Law, Parliamentary Affairs and Human Rights', 1, 'General', (25, 40), 'Male and female', 'Practising lawyer with a second-class LLM and five years at the Bar, or a second-class LLB and eight years (three in the High Court); civil side preferred', 'Merit'),
 (15, 'Veterinary Officer (Health) (minority quota)', 17, 'Livestock, Fisheries and Cooperative', 25, 'Minority', (22, 35), 'Male and female', 'DVM and registration with the Pakistan Veterinary Medical Council', 'Merit among minority candidates'),
 (16, 'Research Officer (minority quota)', 17, 'Livestock, Fisheries and Cooperative', 2, 'Minority', (21, 32), 'Male and female', 'At least second-class DVM and valid PVMC registration', 'Merit among minority candidates'),
 (17, 'Research Officer', 17, 'Livestock, Fisheries and Cooperative', 10, 'General, female', (21, 32), 'Male and female', 'At least second-class DVM and valid PVMC registration', _kpz(1, 1, 1, 1, 1, 2, 2, 1, extra=['Female'])),
 (18, 'Inspector of Mines (minority quota)', 17, 'Mines and Minerals', 1, 'Minority', (21, 35), 'Male and female', 'At least second-class Bachelor’s in Mining Engineering', 'Merit among minority candidates'),
 (19, 'Women Medical Officer / Deputy District Population Welfare Officer (Technical) / Instructor (Technical) / NSV Surgeon', 17, 'Population Welfare', 10, 'Female', (22, 35), 'Female', 'At least second-class MBBS with house job completed', _kpz(0, 0, 0, 0, 3, 1, 3, 2, 1, extra=['Minority', 'Disabled'])),
 (20, 'Assistant Network Administrator', 15, 'Population Welfare', 1, 'General', (21, 32), 'Male and female', 'At least second-class Master’s or four-year BS in IT or Computer Science', 'Zone-I'),
 (21, 'Deputy Demographer', 17, 'Population Welfare', 2, 'General, minority', (22, 30), 'Male and female', 'At least second-class Master’s or four-year BS in Economics, Statistics, Demography, Population Studies or Sociology', _kpz(0, 0, 0, 0, 0, 1, 0, 1, extra=['Minority'])),
 (22, 'Research Officer', 17, 'Provincial Inspection Team', 1, 'General', (21, 32), 'Male and female', 'Master’s in Social Science or Public Administration', 'Merit'),
 (23, 'Assistant Engineer / SDO (Civil)', 17, 'Public Health Engineering', 8, 'General', (21, 32), 'Male and female', 'B.E. or B.Sc Engineering (Civil), registered with the Pakistan Engineering Council', _kpz(1, 1, 1, 2, 1, 1, 1)),
 (24, 'Assistant Engineer / SDO (minority quota)', 17, 'Public Health Engineering', 3, 'Minority', (21, 32), 'Male and female', 'B.E. or B.Sc Engineering (Civil) with PEC registration', 'Merit among minority candidates'),
 (25, 'Assistant Director Works', 17, 'Sports, Tourism, Archaeology, Museums and Youth Affairs', 1, 'General', (22, 32), 'Male', 'At least second-class four-year B.E./B.Sc Engineering (Civil, Mechanical or Electrical), PEC-recognised; civil engineers preferred', 'Merit'),
]
for _p in KP_POSTS:   # each zone split must add up to the seats printed in the advertisement
    if isinstance(_p[9], dict): assert sum(_p[9].values()) == _p[4], _p[:2]
KP_TOTAL = sum(p[4] for p in KP_POSTS)
assert KP_TOTAL == 176, KP_TOTAL
def _kp_alloc(a): return a if isinstance(a, str) else ', '.join(f'{k} {v}' for k, v in a.items())
_kp_rows = [[str(n), f'<b>{e(t)}</b><br><span class="note">{e(d)}</span>', f'BPS-{b}', str(c), f'{lo}–{hi}', e(g)] for n, t, b, d, c, q, (lo, hi), g, ql, al in KP_POSTS]
_kp_det = ''.join(f'<details><summary><b>{n}. {e(t)}</b> · BPS-{b} · {c} seat{"s" if c > 1 else ""}</summary><ul><li><b>Qualification:</b> {e(ql)}</li><li><b>Quota:</b> {e(q)}</li><li><b>Seats:</b> {e(_kp_alloc(al))}</li><li><b>Age:</b> {lo} to {hi} years · {e(g)}</li><li><b>Department:</b> {e(d)}</li></ul></details>' for n, t, b, d, c, q, (lo, hi), g, ql, al in KP_POSTS)
kp_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="job-tests.html">Job tests</a> › KPPSC Advertisement 10/2026</p>
<h1>KPPSC Jobs 2026: Advertisement No. 10/2026 ({KP_TOTAL} Posts)</h1><p>The Khyber Pakhtunkhwa Public Service Commission has advertised {KP_TOTAL} posts under 25 serials in provincial departments: Sub Accountant, Sub Divisional Forest and Wildlife Officers, Veterinary and Research Officers, Assistant District Attorney, Women Medical Officer, Assistant Engineer and others. Only candidates with a Khyber Pakhtunkhwa domicile could apply. <b>Applications closed on 17 December 2026 (5:00 pm).</b> Candidates who applied will find their call letters and test schedule on kppsc.gov.pk.</p>
<div class="btns"><a class="btn red" href="https://www.kppsc.gov.pk" target="_blank" rel="noopener">KPPSC website</a><a class="btn ghost" href="#posts">All posts</a><a class="btn ghost" href="#apply">How to apply</a></div></div></section>
<section class="band"><div class="wrap" style="max-width:1000px"><div class="soonbox"><b>📢 Test preparation: coming soon on Justujuu</b><p>MCQs, notes and mock tests for these KPPSC tests will be uploaded here shortly. Follow our <a href="{WA}" target="_blank" rel="noopener">WhatsApp channel</a> to hear first.</p></div>
<h2 id="posts" style="margin-top:26px">Posts at a glance</h2>
{tbl(["Sr.", "Post and department", "Scale", "Seats", "Age", "Who can apply"], _kp_rows + [["", "<b>Total</b>", "", f"<b>{KP_TOTAL}</b>", "", ""]])}
<h2 style="margin-top:26px">Qualification and seats, post by post</h2><p class="note">Tap a post to see its qualification, quota and how its seats are shared between merit, the six zones of Khyber Pakhtunkhwa and the female, minority and disabled quotas.</p>
{_kp_det}
<h2 id="apply" style="margin-top:26px">How to apply</h2><ul>
<li>Apply online only, on <a href="https://www.kppsc.gov.pk" target="_blank" rel="noopener">www.kppsc.gov.pk</a>, by <b>17 December 2026, 5:00 pm</b>.</li>
<li>Fee: Rs 500 (plus service charges), paid through the 1Bill option in any banking app (NBP, HBL, ABL, BoK and others) or in Easypaisa, JazzCash or Upaisa.</li>
<li>One application for each serial. If you apply under a quota, write the serial and sub-serial number in the form.</li>
<li>No documents with the application. Those who pass the test send their documents within 15 days of the result.</li>
<li>Check the form carefully before you submit: the information you give online is treated as final.</li></ul>
<h2 style="margin-top:26px">Main conditions</h2><ul>
<li>Khyber Pakhtunkhwa domicile; a candidate with two domiciles is rejected. A married woman not in government service may keep her own domicile or take her husband’s, and cannot change it later.</li>
<li>Age is counted on the closing date. Upper age is relaxed by up to 10 years for disabled persons, divorced women, widows and government servants with two years’ continuous service, and by 3 years for candidates from backward areas; minority candidates get 5 years automatically.</li>
<li>Pass mark in KPPSC ability tests: 33%.</li>
<li>Where applications far outnumber the posts, KPPSC shortlists by a written test in the subject, a general knowledge or psychological general ability test, or academic record.</li>
<li>Government employees apply directly and give a departmental permission certificate when asked; minority and disabled candidates give their certificates when asked.</li>
<li>Call letters for the test are placed on the KPPSC website only, so keep checking it.</li></ul>
<h2 style="margin-top:26px">Start preparing now</h2><p>Until the KPPSC material is up, these parts of Justujuu fit several of these tests:</p>
<ul><li>Sub Accountant: {sjl('Accounting, Auditing and Public Finance', 'accounting, auditing and public finance MCQs')}</li>
<li>Assistant District Attorney, Assistant Solicitor, Deputy District Attorney: <a href="law.html">Constitutional Law notes and leading cases</a> and <a href="law-gat.html">LAW-GAT</a></li>
<li>Assistant Network Administrator, GIS Specialist: {sjl('Computer Science and Information Technology', 'computer and IT MCQs')}</li>
<li>General knowledge for any screening test: <a href="mcqs.html">MCQs by subject</a> and {sjl('Pakistan Studies', 'Pakistan Studies')}, including Khyber Pakhtunkhwa facts</li></ul>
<p class="notice">From KPPSC Advertisement No. 10/2026 (with two corrigenda: the Female Librarian minority post from Advertisement 05/2025, and the qualification for Associate Professor, Pakistan Studies, in Advertisement 08/2026). Always confirm on <a href="https://www.kppsc.gov.pk" target="_blank" rel="noopener">kppsc.gov.pk</a> before you apply.</p>
</div></section>
{wa_band()}{yt_band()}"""
write('kppsc-jobs-advt-10-2026.html', page('kppsc-jobs-advt-10-2026.html', f'KPPSC Jobs 2026, Advertisement 10/2026: {KP_TOTAL} Posts (Applications Closed 17 December) | Justujuu',
      f'KPPSC Advertisement No. 10/2026: {KP_TOTAL} posts including Sub Accountant, SDFO, Wildlife Officer, Veterinary Officer, Assistant District Attorney and Assistant Engineer; qualification, age, zone-wise seats, fee and last date 17 December 2026.', kp_body, 'exams'))

# ---------- ECP: Assistant Election Commissioner (BS-17), 14 posts (owner's screenshots of jobs.ecp.gov.pk JobID 221, 13 Dec 2026) ----------
ECP_QUOTA = [('Open merit', 12), ('Female quota', 1), ('Non-Muslim (minority) quota', 1)]
assert sum(n for _, n in ECP_QUOTA) == 14
_ecp_prep = (f'''<div class="soonbox" style="background:var(--soft);border-color:var(--teal)"><b>✅ Test preparation is ready</b><p>A full mock test in the ECP’s syllabus, and notes and MCQs on the Elections Act 2017, the biggest part of the test.</p><div class="btns"><a class="btn red" href="exams/ecp-assistant-election-commissioner.html">AEC mock test (100 MCQs)</a><a class="btn" href="past-papers/ecp-aec-2025.html">The ECP’s 2025 paper with answers</a><a class="btn ghost" href="elections-act-2017.html">Elections Act 2017 notes and MCQs</a></div></div>
<h2 style="margin-top:26px">The test: ECP’s syllabus</h2><p>An MCQ test of 100 marks (passing marks <b>60%</b>), then an English essay. The 2025 paper had <b>100 MCQs in 100 minutes</b>, one mark each, in the order of this table: <a href="past-papers/ecp-aec-2025.html">attempt it with answers</a>.</p>
<div class="scroll"><table><thead><tr><th>Subject</th><th class="num">Marks</th></tr></thead><tbody>{"".join(f'<tr><td>{e(n)}</td><td class="num">{m}</td></tr>' for n, m in ECP_SYL)}<tr><td><b>Total</b></td><td class="num"><b>100</b></td></tr></tbody></table></div>
<p><b>English essay:</b> about 1,500 words on one of ten given topics, in two hours. The ECP marks research-based knowledge as well as expression and style. Practise in the <a href="english/essay-corner.html">Essay corner</a>.</p>''' if ELA else '<div class="soonbox"><b>📢 Test preparation: coming soon on Justujuu</b></div>')
ecp_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="job-tests.html">Job tests</a> › ECP Assistant Election Commissioner</p>
<h1>Election Commission Jobs 2026: Assistant Election Commissioner (BS-17), 14 Posts</h1><p>The Election Commission of Pakistan (ECP) is recruiting 14 Assistant Election Commissioners in BS-17. It is a regular post, and you may be posted anywhere in Pakistan. Apply online until <b>31 December 2026</b>.</p>
<div class="btns"><a class="btn red" href="https://jobs.ecp.gov.pk" target="_blank" rel="noopener">Apply on jobs.ecp.gov.pk</a><a class="btn ghost" href="#who">Who can apply</a><a class="btn ghost" href="#apply">How to apply</a><a class="btn ghost" href="#prepare">Start preparing</a></div></div></section>
<section class="band"><div class="wrap" style="max-width:1000px">{_ecp_prep}
<h2 style="margin-top:26px">The post at a glance</h2>
<ul><li><b>Post:</b> Assistant Election Commissioner (BS-17)</li><li><b>Seats:</b> 14 ({", ".join(f"{l} {n}" for l, n in ECP_QUOTA)})</li><li><b>Age:</b> 18 to 30 years</li><li><b>Type:</b> regular post, posting anywhere in Pakistan</li><li><b>Salary:</b> as per existing law and rules</li><li><b>Last date:</b> 31 December 2026</li></ul>
<h2 id="who" style="margin-top:26px">Who can apply</h2><p>You need <b>one</b> of these three:</p><ol>
<li><b>16 years of education:</b> M.A. or M.Sc. (2nd division), or B.A. (Hons), B.Sc. (Hons) or B.Com (Hons) (2nd division), or a five-year LLB (2nd division).</li>
<li><b>A three-year LLB (2nd division)</b> with two years of service in any government organisation.</li>
<li><b>B.A. or B.Sc. (2nd division)</b> with two years of continuous service in any government organisation.</li></ol>
<h2 id="apply" style="margin-top:26px">How to apply</h2><ul>
<li>Apply online through the ECP's Online Recruitment System at <a href="https://jobs.ecp.gov.pk" target="_blank" rel="noopener">jobs.ecp.gov.pk</a> (also linked from www.ecp.gov.pk), within 20 days of the newspaper advertisement. The portal shows the last date as 31 December 2026.</li>
<li>Applications delivered by hand are not accepted.</li>
<li>If you work in a government, semi-government or autonomous body, apply through proper channel.</li>
<li>Fill in your details exactly as they appear on your certificates and degrees; any mismatch can make you ineligible.</li>
<li>The advertisement allows relaxation of the upper age limit under the rules; read it on the portal before you apply.</li></ul>
<h2 style="margin-top:26px">What happens next</h2><ul>
<li>Only short-listed candidates are called for the test and interview. No TA/DA is paid for attending.</li>
<li>Incomplete applications and candidates who do not meet the conditions are not considered.</li>
<li>The ECP may increase or reduce the number of posts, or cancel the recruitment in part or in full.</li></ul>
<h2 id="prepare" style="margin-top:26px">Prepare subject by subject</h2><p>Start with the Elections Act 2017 and the Constitution: together they carry 35 of the 100 marks.</p>
<ul><li>The Elections Act 2017 (20 marks): <a href="elections-act-2017.html">notes, MCQs and a one-page revision table</a></li>
<li>Constitution of Pakistan (15): {sjl('Constitutional Law', 'Constitutional Law notes and MCQs')} and the <a href="law.html">law module</a></li>
<li>Intelligence/IQ (15): <a href="pms-mental-ability.html">mental ability and reasoning MCQs</a></li>
<li>Current affairs (10): {sjl('Current Affairs', 'Current Affairs MCQs')} and <a href="international-events.html">International Events</a></li>
<li>Pakistan affairs (10): <a href="pakistan-affairs.html">Pakistan Affairs notes and MCQs</a></li>
<li>English (10) and the essay: <a href="english-precis-composition.html">English notes and MCQs</a> and the <a href="english/essay-corner.html">Essay corner</a></li>
<li>Islamiat and general knowledge (10 each): {sjl('Islamic Studies', 'Islamic Studies MCQs')} and {sjl('General', 'general knowledge MCQs')}</li></ul>
<p class="notice">From the Election Commission of Pakistan's Online Recruitment System (jobs.ecp.gov.pk), read on 13 December 2026, and the ECP's syllabus for the post. Always confirm on the ECP's website before you apply.</p>
</div></section>
{wa_band()}{yt_band()}"""
write('ecp-assistant-election-commissioner-2026.html', page('ecp-assistant-election-commissioner-2026.html', 'ECP Jobs 2026: Assistant Election Commissioner (BS-17), 14 Posts, Last Date 31 December | Justujuu',
      'Election Commission of Pakistan jobs 2026: 14 Assistant Election Commissioner (BS-17) posts, age 18 to 30, qualification, quota, how to apply online by 31 December 2026, and how to prepare.', ecp_body, 'jobs'))
if ELA:   # Elections Act 2017 hub: four topics, revision table, sources
    def _el_rows():
        out = ''
        for t in ELA['topics']:
            k = (ELA_NAME, t['name'])
            if k not in TOPIC: continue
            _s, _t = TOPIC[k]
            nb = f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["npath"]}">Notes</a>' if _t['note'] else ''
            out += f'<div class="topic"><a class="t" href="{_t["path"]}">{e(_t["name"])}</a>{nb}<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{_t["path"]}#testmount">Test</a></div>'
        return out
    el_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="job-tests.html">Job tests</a> › Elections Act 2017</p>
<h1>Elections Act 2017: Notes and MCQs for the ECP Assistant Election Commissioner Test</h1>{ELA['intro']}
<div class="btns"><a class="btn red" href="exams/ecp-assistant-election-commissioner.html">AEC mock test (100 MCQs)</a><a class="btn" href="past-papers/ecp-aec-2025.html">ECP 2025 paper with answers</a><a class="btn ghost" href="#revision">One-page revision table</a><a class="btn ghost" href="ecp-assistant-election-commissioner-2026.html">The post and how to apply</a></div></div></section>
<section class="band"><div class="wrap"><h2>Read and practise, topic by topic</h2>{_el_rows()}
<div class="btns" style="margin-top:18px"><a class="btn" href="mcqs/{slugify(ELA_NAME)}.html#testmount">Mixed test from all four topics</a></div></div></section>
<section class="band soft" id="revision"><div class="wrap prose" style="max-width:1000px"><h2>One-page revision table</h2>{ELA['revision']}</div></section>
<section class="band"><div class="wrap prose" style="max-width:1000px"><h2>Sources</h2>{ELA['sources']}</div></section>
{wa_band()}{yt_band()}"""
    write('elections-act-2017.html', page('elections-act-2017.html', 'Elections Act 2017: Notes, MCQs and Revision Table for the ECP AEC Test | Justujuu',
          'Free notes and MCQs with explanations on Pakistan’s Elections Act 2017 for the ECP Assistant Election Commissioner (BS-17) test: the ECP, delimitation, voter lists, polling, results, parties, expenses, disputes and offences, with a one-page revision table.', el_body, 'jobs'))

# ---------- SPSC Consolidated Advertisement 09/2026 dated 11 Dec 2026 (owner's scanned PDF, read from page images): 21 serials, 62 posts ----------
# (serial, department letter, post, BPS, seats, quota rows [(label, rural, urban)], (min, max age), qualification in short)
SP_DEPTS = {'A': 'Law, Parliamentary Affairs and Criminal Prosecution', 'B': 'Excise, Taxation and Narcotics Control', 'C': 'College Education Works, College Education',
            'D': 'Planning and Development', 'E': 'Planning and Development: Directorate of People’s Poverty Reduction', 'F': 'Sindh Public Service Commission',
            'G': 'Home Department: Inspectorate General of Sindh Prisons and Corrections'}
_OM = 'Open merit (M/F)'
SP_POSTS = [
 (1, 'A', 'Law Officer', 18, 3, [(_OM, 2, 1)], (25, 35), 'Law graduate (HEC-recognised university), at least seven years at the Bar, enrolled as an advocate of the High Court'),
 (2, 'B', 'Law Officer', 17, 2, [(_OM, 1, 1)], (25, 35), 'Law graduate with five years as a practising lawyer of the High Court or as a judicial officer'),
 (3, 'C', 'Circle Head Draughtsman', 16, 2, [(_OM, 1, 1)], (21, 28), 'B.E. (Civil or Architecture), or a three-year diploma (Civil), or B.Tech (Civil), at least second division'),
 (4, 'C', 'Assistant', 16, 10, [(_OM, 6, 4)], (21, 28), 'Graduate, at least second division, from an HEC-recognised university, with a computer certificate course in MS Office'),
 (5, 'D', 'Planning Officer, Industries Section', 17, 2, [(_OM, 1, 1)], (21, 28), 'B.E. Mechanical, Industrial or Mining Engineering, at least second division or equivalent CGPA; computer literate'),
 (6, 'D', 'Planning Officer, Water and Drainage Section', 17, 1, [(_OM, 1, 0)], (21, 28), 'B.E. Civil, at least second division or equivalent CGPA; computer literate'),
 (7, 'D', 'Planning Officer, Livestock and Fisheries Section', 17, 1, [(_OM, 1, 0)], (21, 28), 'Master’s in Agriculture Engineering, Agriculture Economics, Agriculture, Fisheries, Livestock or Animal Husbandry, or DVM, at least second division; computer literate'),
 (8, 'D', 'Planning Officer, Education Section', 17, 2, [(_OM, 1, 1)], (21, 28), 'Two-thirds of posts: Master’s in Education; one-third: Bachelor’s in Civil Engineering; at least second division; computer literate'),
 (9, 'D', 'Planning Officer, Sports, Culture and Tourism Section', 17, 1, [(_OM, 1, 0)], (21, 28), 'Half the posts: B.E. Civil; half: Bachelor’s in Architecture; at least second division; computer literate'),
 (10, 'D', 'Planning Officer, Environment and Climate Change Section', 17, 2, [(_OM, 1, 1)], (21, 28), 'Bachelor’s in Environmental Engineering, or B.E. Civil with a Master’s in Environmental Engineering, at least second division; computer literate'),
 (11, 'D', 'Planning Officer, Physical Planning and Housing Section', 17, 3, [(_OM, 1, 1), ('Female quota', None, 1)], (21, 28), 'Two-thirds of posts: Bachelor’s in Civil Engineering; one-third: Bachelor’s in Architecture or Urban Planning; at least second division; computer literate'),
 (12, 'D', 'Planning Officer, Agriculture Section', 17, 1, [(_OM, 1, 0)], (21, 28), 'Master’s in Agriculture or B.E. Agriculture Engineering, at least second division; computer literate'),
 (13, 'D', 'Planning Officer, Communication Section', 17, 1, [(_OM, 1, 0)], (21, 28), 'B.E. Civil, at least second division or equivalent CGPA; computer literate'),
 (14, 'D', 'Planning Officer, Economic Wing', 17, 3, [(_OM, 1, 1), ('Female quota', None, 1)], (21, 28), 'Master’s in Economics, or sixteen years’ education, or MBA Finance, or Master’s in Business or Data Analytics, at least second division; computer literate'),
 (15, 'D', 'Planning Officer, Science and Technology / Energy Section', 17, 1, [(_OM, 1, 0)], (21, 28), 'Half the posts: Bachelor’s in IT, Computer Science or Software Engineering; half: B.E. Electrical; at least second division; computer literate'),
 (16, 'E', 'Assistant Director', 17, 4, [(_OM, 2, 2)], (21, 28), 'MBA (Finance), MPA, Master’s in Social Science or sixteen years’ education, at least second division'),
 (17, 'E', 'MIS Officer', 17, 1, [(_OM, 1, 0)], (21, 28), 'Bachelor’s (sixteen years’ education) in Computer Science or IT'),
 (18, 'E', 'Personal Assistant', 16, 1, [(_OM, 1, 0)], (21, 28), 'Bachelor’s, at least second division; typing 45 words a minute and a shorthand certificate at 100 words a minute'),
 (19, 'E', 'Assistant', 16, 3, [(_OM, 2, 1)], (21, 28), 'Bachelor’s, at least second division, with a six-month MS Office certificate from an institute recognised by the Sindh Board of Technical Education'),
 (20, 'F', 'Assistant', 16, 6, [('Open merit (male)', 4, 1), ('Minority quota', 0, 1)], (18, 28), 'Graduate, at least second division, from an HEC-recognised university'),
 (21, 'G', 'Clinical Psychologist', 17, 12, [(_OM, 6, 4), ('Female quota', 1, 1)], (25, 35), 'MS or MPhil in Psychology, Clinical or Applied Psychology or Behavioural Sciences, or BS Clinical Psychology (sixteen years, second division); plus three years’ practical experience in clinical psychology'),
]
for _p in SP_POSTS:   # rural + urban (or the combined figure) must give the seats printed in the advertisement
    assert sum((r or 0) + (u or 0) for _, r, u in _p[5]) == _p[4], _p[:3]
SP_TOTAL = sum(p[4] for p in SP_POSTS)
assert SP_TOTAL == 62, SP_TOTAL
def _sp_q(rows): return '; '.join(f'{l}: ' + (f'{u} (rural or urban)' if r is None else ', '.join(x for x in ([f'rural {r}'] if r else []) + ([f'urban {u}'] if u else []))) for l, r, u in rows)
_sp_rows = [[str(n), f'<b>{e(t)}</b><br><span class="note">{e(SP_DEPTS[d])}</span>', f'BPS-{b}', str(c), f'{lo}–{hi}', e(_sp_q(q))] for n, d, t, b, c, q, (lo, hi), ql in SP_POSTS]
_sp_det = ''.join(f'<details><summary><b>{n}. {e(t)}</b> · BPS-{b} · {c} seat{"s" if c > 1 else ""}</summary><ul><li><b>Qualification:</b> {e(ql)}</li><li><b>Seats:</b> {e(_sp_q(q))}</li><li><b>Age:</b> {lo} to {hi} years</li><li><b>Department:</b> {e(SP_DEPTS[d])}</li></ul></details>' for n, d, t, b, c, q, (lo, hi), ql in SP_POSTS)
sp_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="job-tests.html">Job tests</a> › SPSC Advertisement 09/2026</p>
<h1>SPSC Jobs 2026: Consolidated Advertisement No. 09/2026 ({SP_TOTAL} Posts)</h1><p>The Sindh Public Service Commission has advertised {SP_TOTAL} posts under 21 serials in departments of the Government of Sindh: Law Officers, Planning Officers in eleven sections of Planning and Development, Assistants, Assistant Director, MIS Officer, Personal Assistant, Circle Head Draughtsman and Clinical Psychologists for Sindh Prisons. Applications are online only, until <b>28 December 2026</b> (5:00 pm on the closing day).</p>
<div class="btns"><a class="btn red" href="https://www.spsc.gov.pk" target="_blank" rel="noopener">Apply on spsc.gov.pk</a><a class="btn ghost" href="#posts">All posts</a><a class="btn ghost" href="#apply">How to apply</a></div></div></section>
<section class="band"><div class="wrap" style="max-width:1000px"><div class="soonbox"><b>📢 Test preparation: coming soon on Justujuu</b><p>MCQs, notes and mock tests for these SPSC tests will be uploaded here shortly. Follow our <a href="{WA}" target="_blank" rel="noopener">WhatsApp channel</a> to hear first.</p></div>
<h2 id="posts" style="margin-top:26px">Posts at a glance</h2>
{tbl(["Sr.", "Post and department", "Scale", "Seats", "Age", "Seats by quota"], _sp_rows + [["", "<b>Total</b>", "", f"<b>{SP_TOTAL}</b>", "", ""]])}
<p class="note">Rural and urban are Sindh’s rural and urban quotas, decided by your domicile and PRC (Form D). Posts are open to men and women unless the table says otherwise.</p>
<h2 style="margin-top:26px">Qualification and seats, post by post</h2><p class="note">Tap a post to see its qualification, seats and age limit.</p>
{_sp_det}
<h2 id="apply" style="margin-top:26px">How to apply</h2><ul>
<li>Register on <a href="https://www.spsc.gov.pk" target="_blank" rel="noopener">www.spsc.gov.pk</a>, then apply through “Available Jobs”. Manual applications are not accepted.</li>
<li>Closing date: <b>28 December 2026</b>. The online form is open round the clock, except on the closing day, when it closes at 5:00 pm.</li>
<li>Fee: Rs 500. Generate a PSID first, then pay the challan through any online payment channel using the 1Bill option. One challan covers all quotas of one post.</li>
<li>Enter your CNIC number and date of birth correctly; a wrong entry leads to rejection.</li>
<li>Domicile, PRC (Form D), rural or urban quota, age, qualification, experience and examination centre cannot be changed after the closing date.</li></ul>
<h2 style="margin-top:26px">Main conditions</h2><ul>
<li>You must hold the qualification and experience, with certificates, on the closing date. Experience counts from the date you obtained the minimum qualification.</li>
<li>Equivalent degrees are accepted only where the advertisement says so for that post.</li>
<li>Government and semi-government employees apply through proper channel.</li>
<li>General age relaxation applies under the Sindh Government’s notification of 6 March 2025 (not for police service or posts filled through the Combined Competitive Examination).</li>
<li>The number of posts may change without notice.</li></ul>
<h2 style="margin-top:26px">Start preparing now</h2><p>Until the SPSC material is up, these parts of Justujuu fit several of these tests:</p>
<ul><li>Law Officers: <a href="law.html">Constitutional Law notes and leading cases</a> and <a href="law-gat.html">LAW-GAT</a></li>
<li>Assistants, Personal Assistant: {sjl('Computer Science and Information Technology', 'computer and MS Office MCQs')}, {sjl('English', 'English MCQs')} and the <a href="typing-test.html">typing speed test</a></li>
<li>Planning Officer (Economic Wing), Assistant Director: {sjl('Pakistan Economy and Development', 'Pakistan economy MCQs')}</li>
<li>General knowledge for any screening test: <a href="mcqs.html">MCQs by subject</a>, {sjl('Pakistan Studies', 'Pakistan Studies')} and {sjl('Current Affairs', 'Current Affairs')}</li></ul>
<p class="notice">From SPSC Consolidated Advertisement No. 09/2026 dated 11 December 2026 (Secretary, SPSC, Thandi Sarak, Hyderabad; phone 022-9200694). Always confirm on <a href="https://www.spsc.gov.pk" target="_blank" rel="noopener">spsc.gov.pk</a> before you apply.</p>
</div></section>
{wa_band()}{yt_band()}"""
write('spsc-jobs-advt-09-2026.html', page('spsc-jobs-advt-09-2026.html', f'SPSC Jobs 2026, Advertisement 09/2026: {SP_TOTAL} Posts, Last Date 28 December | Justujuu',
      f'Sindh Public Service Commission Consolidated Advertisement No. 09/2026: {SP_TOTAL} posts including Law Officer, Planning Officer, Assistant, MIS Officer and Clinical Psychologist; qualification, age, rural and urban seats, fee and last date 28 December 2026.', sp_body, 'exams'))

# ---------- PPSC Advertisement 14/2026 (owner's PDF, 17 Dec 2026): 14 serials (210-223), 266 posts, closing 1 January 2027 ----------
# (serial, case, department, post, BPS, seats, quota split, (min, max age), contract, domicile, qualification, test, prep)
# prep: 'ga' / 'jc' / 'acc' = our mock covers the test; 'type' = skill test (typing practice); 'soon' = material to be developed
_PB, _PH = 'Board of Revenue, Punjab', 'Home Department, Punjab'
PP14_POSTS = [
 (210, '61-RG/2026', 'Crop Reporting Service, Agriculture Department', 'Deputy Director (Statistics)', 18, 6, [('Open merit', 6)], (30, 45), '5 years', 'Punjab',
  'PhD in Statistics, Mathematics or Economics; or MPhil/MS (second division) in one of them with three years’ experience (after the degree) of crop-cut data and agricultural statistics through sample surveys in BS-17 or equivalent',
  '100 MCQs, 90 minutes: questions on the qualification (16 years’ education)', 'stat'),
 (211, '62-RG/2026', 'Pest Warning and Quality Control of Pesticides, Agriculture Department', 'Assistant Director Agriculture (Plant Protection)', 17, 10, [('Open merit', 9), ('Minority', 1)], (21, 30), '5 years', 'Punjab',
  'B.Sc. (Hons) Agriculture, second division, in Agricultural Entomology or Plant Pathology', '100 MCQs, 90 minutes: questions on the qualification (16 years’ education)', 'agri'),
 (212, '40-RD/2026', 'Specialized Healthcare and Medical Education Department', 'Assistant Director Accounts / Budget and Accounts Officer / Accounts Officer / Audit Officer', 17, 63, [('Open merit', 60), ('Minority', 3)], (21, 30), '3 years (extendable)', 'Punjab',
  'M.Com, B.Com (Hons), or sixteen years of education in Commerce, Finance or Accounting', '100 MCQs, 90 minutes: audit, accounts and finance', 'acc'),
 (213, '49-RJ/2026', _PB + ' (Lahore)', 'Stenographer', 15, 5, [('Open merit', 5)], (18, 30), '5 years', 'Punjab',
  'Intermediate; English shorthand 80 words a minute and typing 35 words a minute', 'Shorthand test (English, 80 wpm), then English typing (35 wpm) and proficiency test on computer at 1:20', 'type'),
 (214, '50-RJ/2026', _PB + ' (Lahore)', 'Assistant', 16, 10, [('Open merit', 8), ('Women', 2)], (18, 30), '5 years', 'Punjab',
  'Bachelor’s degree (second division); typing 25 words a minute on computer in English', '100 MCQs, 90 minutes: General Ability (ten subjects); then English typing test at 1:20', 'ga'),
 (215, '51-RJ/2026', 'Deputy Commissioner Office, Rawalpindi (Board of Revenue)', 'Junior Clerk', 11, 31, [('Open merit', 17), ('Women', 5), ('Minority', 2), ('Special persons', 1), ('Children of BOR employees', 6)], (18, 25), '3 years', 'District Rawalpindi only',
  'Intermediate (HSSC, second division); typing 25 words a minute; proficient in MS Office', '100 MCQs, 90 minutes: General Ability about 80%, MS Office and computer about 20%; then typing and proficiency test at 1:20', 'jc'),
 (216, '52-RJ/2026', 'Deputy Commissioner Office, Multan (Board of Revenue)', 'Assistant', 16, 5, [('Open merit', 4), ('Women', 1)], (18, 25), '3 years', 'District Multan only',
  'Graduate (second division)', '100 MCQs, 90 minutes: General Ability (ten subjects)', 'ga'),
 (217, '53-RJ/2026', 'Deputy Commissioner Office, Multan (Board of Revenue)', 'Stenographer', 15, 9, [('Open merit', 8), ('Women', 1)], (18, 25), '3 years', 'District Multan only',
  'Intermediate (second division); English shorthand 70 words a minute and typing 35; MS Office (Urdu shorthand 60 and typing 25 preferred)', 'Shorthand test (English, 70 wpm), then typing and proficiency test at 1:20, then Urdu shorthand and typing', 'type'),
 (218, '55-RJ/2026', 'Deputy Commissioner Office, Multan (Board of Revenue)', 'Junior Clerk', 11, 28, [('Open merit', 9), ('Women', 15), ('Minority', 1), ('Special persons', 3)], (18, 25), '3 years', 'District Multan only',
  'Intermediate (HSSC, second division); typing 25 words a minute; proficient in MS Office', '100 MCQs, 90 minutes: General Ability about 80%, MS Office and computer about 20%; then typing and proficiency test at 1:20', 'jc'),
 (219, '10-RB/2026', 'Punjab Probation and Parole Service, ' + _PH, 'Probation / Parole Officer', 17, 73, [('Open merit', 57), ('Women', 10), ('Minority', 4), ('Special persons', 2)], (23, 30), '3 years', 'Punjab',
  'Master’s in Social Work, Social Welfare, Sociology or Rural Sociology', '100 MCQs: Social Work / Social Welfare 30%, Sociology / Rural Sociology 30%, General Ability 40%', 'prob'),
 (220, '11-RB/2026', 'Civil Defence Punjab, ' + _PH, 'Civil Defence Officer / Chief Staff Officer / Provincial Rescue Officer', 16, 7, [('Open merit', 6), ('Minority', 1)], (21, 28), '3 years', 'Punjab',
  'Graduate (at least second division)', '100 MCQs, 90 minutes: General Ability (ten subjects)', 'ga'),
 (221, '54-RJ/2026', 'Deputy Commissioner Office, Murree (Board of Revenue)', 'Junior Clerk', 11, 17, [('Open merit', 9), ('Women', 3), ('Minority', 1), ('Special persons', 1), ('Children of BOR employees', 3)], (18, 25), '3 years (likely to be extended)', 'District Murree only',
  'Intermediate (HSSC, second division); typing 25 words a minute; proficient in MS Office', '100 MCQs, 90 minutes: General Ability about 80%, MS Office and computer about 20%; then typing and proficiency test at 1:20', 'jc'),
 (222, '08-RK/2026', 'Forestry and Wildlife Department (GIS Lab, Lahore)', 'GIS Programmer', 17, 1, [('Open merit', 1)], (21, 30), '5 years', 'Punjab',
  'Master’s (second division) in GIS, Remote Sensing and GIS, or Geo-Informatics, with one year’s experience in GIS programming, ArcGIS/open-source server applications and HTML, JavaScript, PHP', '100 MCQs, 90 minutes: questions on GIS, remote sensing and geo-informatics', 'gis'),
 (223, '09-RK/2026', 'Forestry and Wildlife Department (GIS Lab, Lahore)', 'Network Administrator', 16, 1, [('Open merit', 1)], (23, 30), '5 years', 'Punjab',
  'Master’s (second division) in Information Technology or Computer Science, with one year’s experience in computer networking or data-centre handling', '100 MCQs, 90 minutes: questions on IT and computer science (16 years’ education)', 'net'),
]
for _p in PP14_POSTS: assert sum(n for _, n in _p[6]) == _p[5], _p[:4]
PP14_TOTAL = sum(p[5] for p in PP14_POSTS)
assert PP14_TOTAL == 266 and len(PP14_POSTS) == 14, PP14_TOTAL
import ppsc14_page as _P14
write('ppsc-jobs-advt-14-2026.html', page('ppsc-jobs-advt-14-2026.html', f'PPSC Jobs Advertisement 14/2026: {PP14_TOTAL} Posts, Last Date 1 January 2027 | Justujuu',
      f'PPSC Advertisement No. 14/2026: {PP14_TOTAL} posts including Junior Clerk (Rawalpindi, Multan, Murree), Probation Officer, Accounts and Audit Officer, Assistant, Stenographer and Civil Defence Officer. Check which posts you can apply for, documents, fee, test pattern, marking and free mock tests.',
      _P14.body(e, tbl, set(TOPIC[k][1]['path'] for k in TOPIC), PP14_POSTS, PP14_TOTAL, WA, wa_band(), yt_band(), {k: [(TOPIC[t][1]['name'], TOPIC[t][1]['path']) for t in v] for k, v in _JPO_A.items()}), 'exams'))

# ---------- Punjab CNF vacancies (owner's screenshots, 23 Dec 2026): 3 officer posts (English advertisement, last date 3 Jan 2027)
# and 6 support posts (Urdu advertisement, last date 2 Jan 2027); 54 posts. Ages from the advertisements: (min, max, relaxation for men, for women).
# (post, pay per month, posts, seats, gender, (min, max, +men, +women), qualification, test, prep)
CNF_POSTS = [
 ('Deputy Director (IT/AI)', '338,712', 1, [('Open merit', 1)], 'Men and women', (30, 45, 5, 8),
  'Sixteen years of education in Computer Science, IT or Software Engineering (preferably in an AI-related field), at least second division, from an HEC-recognised university; three years in network administration or database management at a reputed institute; one to two years in network protocols, architecture and security; one to two years in AI, image processing, object detection, image segmentation, cyber security frameworks and threat mitigation',
  'Written test: 100 MCQs in 90 minutes (general part 25%, IT/AI questions 75%), then a practical test, then interview', 'it'),
 ('Assistant Director (Legal)', '273,132', 2, [('Open merit', 1), ('Minority', 1)], 'Men and women', (30, 40, 5, 8),
  'LLB, at least second division, from an HEC-recognised university, with five years of practice as an advocate of the High Court; or three years of High Court practice with a postgraduate law degree. Two years with government agencies or law firms preferred',
  'Written test: 100 MCQs in 90 minutes (general part with basic computer studies 25%, six laws 75%), then interview', 'legal'),
 ('Sub-Inspector (IT/AI)', '185,820', 16, [('Open merit', 13), ('Minority', 2), ('Disabled', 1)], 'Men and women', (24, 30, 5, 8),
  'Sixteen years of education in IT or Computer Science, at least second division, from an HEC-recognised university, with at least one year in IT projects (network administration or database management) at a reputed institute; or one year in network protocols, architecture and security; or one year in AI, image processing, object detection, image segmentation, cyber security frameworks and threat mitigation',
  'Written test: 100 MCQs in 90 minutes (general part 25%, IT/AI questions 75%), then a practical test, then interview', 'it'),
 ('Junior Computer Operator', '158,142', 2, [('All seats', 2)], 'Men and women', (18, 30, 5, 8),
  'Intermediate with Computer Science (second division) from a recognised board; or Intermediate with at least a three-month computer diploma from TEVTA or a recognised institute. English typing speed 30 words a minute',
  'Written test, computer typing speed test and interview', 'jco'),
 ('Lady Constable', '113,810', 11, [('All seats', 11)], 'Women only', (18, 25, 5, None),
  'Matric (second division) or equivalent from a recognised board. Height at least 5 feet 2 inches (5 feet 4 inches or more preferred). Race: 1.6 km in 10 minutes',
  'Physical measurement, race, written test and interview', 'soon'),
 ('Driver', '100,580', 6, [('All seats', 6)], 'Men only', (25, 40, 5, None),
  'Matric from a recognised board; a valid LTV licence; at least five years of driving experience', 'Driving test and interview (no written test)', 'none'),
 ('Naib Qasid', '74,804', 1, [('All seats', 1)], 'Men only', (18, 25, 5, None), 'Able to read and write', 'Interview only', 'none'),
 ('Sanitary Worker', '74,804', 6, [('All seats', 6)], 'Men only', (18, 45, 5, None), 'Able to read and write', 'Interview only', 'none'),
 ('Cook (Bawarchi)', '74,804', 9, [('All seats', 9)], 'Men only', (25, 40, 5, None),
  'At least a three-month cook or chef course from TEVTA or a recognised institute, and at least five years as a cook or chef in a hotel or restaurant', 'Interview only', 'none'),
]
for _p in CNF_POSTS: assert sum(n for _, n in _p[3]) == _p[2], _p[0]
CNF_TOTAL = sum(p[2] for p in CNF_POSTS)
assert CNF_TOTAL == 54 and len(CNF_POSTS) == 9, CNF_TOTAL
def _cnf_prep(k):
    if k == 'legal':
        return ('<a class="prepok" href="exams/punjab-cnf-general-part-2027.html">✓ General part practice</a> <a class="prepok" href="exams/punjab-cnf-assistant-director-legal-2027.html">✓ Law practice (four laws)</a> '
                '<span class="prepsoon">Narcotics laws: will be developed soon</span>')
    if k == 'it':
        return '<a class="prepok" href="exams/punjab-cnf-general-part-2027.html">✓ General part practice</a> <span class="prepsoon">IT/AI questions: will be developed soon</span>'
    if k == 'jco':
        return '<a class="prepok" href="typing-test.html">✓ Typing speed test</a> <span class="prepsoon">Written test: will be developed soon</span>'
    if k == 'none':
        return '<span class="note">No written test</span>'
    return '<span class="prepsoon">Preparation: will be developed soon</span>'
def _cnf_age(a):
    lo, hi, m, w = a
    return f'{lo} to {hi} years (up to {hi + m} for men and {hi + w} for women with relaxation)' if w else f'{lo} to {hi} years (up to {hi + m} with {m} years of relaxation)'
_cnf_rows = [[f'<b>{e(t)}</b>', f'Rs {pay}', str(c), e(g), _cnf_prep(k)] for t, pay, c, q, g, a, ql, ts, k in CNF_POSTS]
_cnf_det = ''.join(
    f'<details id="post-{slugify(t)}"><summary><b>{e(t)}</b> · {c} post{"s" if c > 1 else ""} · Rs {pay} a month</summary><ul>'
    f'<li><b>Seats:</b> {e(", ".join(f"{l} {x}" for l, x in q))}</li><li><b>Who can apply:</b> {e(g)}, Punjab domicile</li>'
    f'<li><b>Qualification:</b> {e(ql)}</li><li><b>Age:</b> {_cnf_age(a)}</li><li><b>Test:</b> {e(ts)}</li>'
    f'<li><b>Last date:</b> {"3 January 2027" if i < 3 else "2 January 2027"}</li><li><b>Prepare on Justujuu:</b> {_cnf_prep(k)}</li></ul></details>'
    for i, (t, pay, c, q, g, a, ql, ts, k) in enumerate(CNF_POSTS))
cnf_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="job-tests.html">Job tests</a> › Punjab Counter Narcotics Force</p>
<h1>Punjab CNF Jobs 2027: {CNF_TOTAL} Posts in the Counter Narcotics Force (Last Date 2 and 3 January 2027)</h1><p>The Punjab Counter Narcotics Force (Excise, Taxation and Narcotics Control Department) has advertised {CNF_TOTAL} posts on contract for three years (extendable), on a lump-sum monthly package: Sub-Inspectors and a Deputy Director for IT and AI, Assistant Directors (Legal), Lady Constables, Junior Computer Operators, Drivers, Cooks, Sanitary Workers and a Naib Qasid. Applications go by post or by hand to the CNF headquarters in Lahore: by <b>3 January 2027</b> for the three officer posts and by <b>2 January 2027</b> for the others.</p>
<div class="btns"><a class="btn red" href="assets/files/jobs/punjab-cnf-2027-officers.pdf" target="_blank" rel="noopener">Officer posts: advertisement and form (PDF)</a><a class="btn red" href="assets/files/jobs/punjab-cnf-2027-support-staff-urdu.pdf" target="_blank" rel="noopener">Other posts: advertisement and form (Urdu, PDF)</a><a class="btn ghost" href="#prep">Prepare for your test</a><a class="btn ghost" href="#posts">All posts</a></div></div></section>
<section class="band" id="prep"><div class="wrap" style="max-width:1000px"><h2>Prepare for your test</h2>
<div class="prepgrid">
<a class="prepcard" href="exams/punjab-cnf-general-part-2027.html"><b>General part practice</b><span>Deputy Director, Assistant Director (Legal) and Sub-Inspector: the general quarter of the paper, 25 MCQs</span><em>Start the practice ›</em></a>
<a class="prepcard" href="exams/punjab-cnf-assistant-director-legal-2027.html"><b>Assistant Director (Legal): law practice</b><span>Constitution, Qanun-e-Shahadat, PPC and CrPC: 50 MCQs</span><em>Start the practice ›</em></a>
<a class="prepcard" href="typing-test.html"><b>Typing speed test</b><span>Junior Computer Operators need 30 words a minute in English</span><em>Test your speed ›</em></a>
</div>
<div class="soonbox" style="margin-top:18px"><b>📢 Will be developed soon on Justujuu</b><p>The IT and AI questions for Deputy Director and Sub-Inspector, the two narcotics laws for Assistant Director (Legal), and the written tests for Junior Computer Operator and Lady Constable. Follow our <a href="{WA}" target="_blank" rel="noopener">WhatsApp channel</a> to hear first.</p></div>
<h2 id="posts" style="margin-top:26px">Posts at a glance</h2>
{tbl(["Post", "Pay a month (lump sum)", "Posts", "Who can apply", "Prepare on Justujuu"], _cnf_rows + [["<b>Total</b>", "", f"<b>{CNF_TOTAL}</b>", "", ""]])}
<p class="note">All posts: Punjab domicile, posting anywhere in Punjab.</p>
<h2 style="margin-top:26px">Post by post: qualification, seats, age and test</h2><p class="note">Tap a post to see the details.</p>
{_cnf_det}
<h2 style="margin-top:26px">The written test for the officer posts</h2>
<p>Deputy Director (IT/AI), Assistant Director (Legal) and Sub-Inspector (IT/AI) sit an MCQ test of 100 marks in 90 minutes:</p><ul>
<li><b>General part (25%):</b> General Knowledge, Pakistan Studies, Current Affairs, Islamic Studies, Ethics, English, Urdu, Everyday Science and Basic Mathematics. Assistant Director (Legal) also gets Basic Computer Studies.</li>
<li><b>IT/AI posts (75%):</b> network administration and database management; network protocols, architecture and security; artificial intelligence, image processing, object detection and image segmentation; cyber security frameworks and threat mitigation. Short-listed candidates also take a practical test before the interview.</li>
<li><b>Assistant Director (Legal) (75%):</b> the Constitution of Pakistan 1973; the Punjab Control of Narcotic Substances Act 2025; the Control of Narcotic Substances Act 1997; the Qanun-e-Shahadat Order 1984; the Pakistan Penal Code; the Code of Criminal Procedure 1898.</li></ul>
<h2 style="margin-top:26px">How to apply and main conditions</h2><ul>
<li>Send the complete application by post or by hand, in office hours, to <b>Headquarters, Punjab Counter Narcotics Force, 204-A Upper Mall Scheme, Scotch Corner, Lahore</b>: by 3 January 2027 for the officer posts and by 2 January 2027 for the other posts. Late or incomplete applications are not considered. Use the application form in the advertisement: <a href="assets/files/jobs/punjab-cnf-2027-officers.pdf" target="_blank" rel="noopener">officer posts (PDF)</a>, <a href="assets/files/jobs/punjab-cnf-2027-support-staff-urdu.pdf" target="_blank" rel="noopener">other posts (Urdu, PDF)</a>.</li>
<li>Attach two recent photographs and copies of your educational certificates, CNIC, domicile and experience certificates.</li>
<li>Government and semi-government employees apply through proper channel, with a No Objection Certificate from their department before the closing date.</li>
<li>All tests and interviews are in Lahore. No TA/DA is paid. No further relaxation in age, education, height or any other criterion.</li>
<li>Short-listed candidates give an affidavit that they are not named or wanted in any criminal case or FIR; a false affidavit means disqualification and legal action.</li>
<li>A claimed equivalent qualification needs an equivalence certificate from the HEC or another competent body. Bring original documents to the interview.</li>
<li>Lady Constables: the medical test includes height and weight; training starts soon after selection, so expecting candidates are not eligible. Successful candidates of the support posts give a medical fitness certificate from Services Hospital, Lahore.</li>
<li>All posts are filled under the Government of the Punjab Contract Appointment Policy 2004. The department may change or cancel the process at any stage.</li></ul>
<p class="notice">From the Punjab Counter Narcotics Force vacancy announcements on <a href="http://punjabcnf.gop.pk" target="_blank" rel="noopener">punjabcnf.gop.pk</a> (December 2026; phone 042-99205072). Test and interview schedules will be posted there. Always confirm on the department’s website before you apply.</p>
</div></section>
{wa_band()}{yt_band()}"""
write('punjab-cnf-jobs-2027.html', page('punjab-cnf-jobs-2027.html', f'Punjab CNF Jobs 2027: {CNF_TOTAL} Posts, Sub-Inspector IT/AI, AD Legal, Lady Constable | Justujuu',
      f'Punjab Counter Narcotics Force jobs: {CNF_TOTAL} posts including Sub-Inspector (IT/AI), Assistant Director (Legal), Deputy Director (IT/AI), Lady Constable, Junior Computer Operator, Driver and Cook; pay, qualification, age, test syllabus and free practice tests. Last date 2 and 3 January 2027.', cnf_body, 'exams'))

# ---------- BPSC Consolidated Advertisement 10/2026 dated 8 Dec 2026 (owner's PDF, 11 Dec 2026): 16 serials, 102 posts ----------
# (serial, department, post, BPS, seats, allocation [(label, n)], extra detail, (min, max age), qualification in short, test)
_Z6 = lambda *v: [(z, n) for z, n in zip(['Merit', 'Kalat Zone', 'Zhob Zone', 'Nasirabad Zone', 'Mekran Zone', 'Quetta Zone', 'Sibi Zone'], v) if n]
_MCQ = 'MCQ test in the relevant subject'
BP_POSTS = [
 (1, 'Social Welfare', 'Speech Therapist', 17, 14, _Z6(3, 3, 2, 2, 1, 2, 1), '', (18, 28), 'M.S, B.S or B.Sc (Hons) in Speech and Language Therapy or Pathology, at least second division', _MCQ),
 (2, 'Communication, Works, Physical Planning and Housing', 'Sub-Divisional Officer / Assistant Director', 17, 4, [('Women quota', 1), ('Minority quota', 2), ('Disabled quota', 1)], 'Civil 1 (minority quota); Mechanical 3 (women 1, minority 1, disabled 1)', (18, 28), 'Bachelor’s in the relevant engineering field (Civil, Mechanical, Electrical or Electronics), at least second division, and registration with the Pakistan Engineering Council', 'MCQ test in the relevant technology'),
 (3, 'Urban Planning and Development', 'Assistant Engineer', 17, 2, [('Minority quota', 1), ('Disabled quota', 1)], '', (18, 28), 'B.E. or B.Sc in Civil Engineering and registration with the Pakistan Engineering Council', 'MCQ test in the relevant technology'),
 (4, 'Climate Change and Environment', 'Assistant Director', 17, 4, [('Nasirabad Zone', 2), ('Minority quota', 1), ('Disabled quota', 1)], '', (18, 28), 'Master’s in Environmental Sciences or Environmental Engineering', 'Not stated in the advertisement'),
 (5, 'Health', 'Pharmacist', 17, 12, [('Minority quota', 3), ('Disabled quota', 9)], '', (21, 35), 'Pharmacy degree (Pharm-D) from a Pakistani university or an equivalent recognised by the Pharmacy Council of Pakistan, and registration in Register A', _MCQ),
 (6, 'Health', 'Drug Analyst', 17, 1, [('Kalat Zone', 1)], '', (18, 28), 'B.Pharmacy or Pharm-D, at least second division, and registration in Register A of the Pharmacy Council of Pakistan', _MCQ),
 (7, 'Health', 'Drug Inspector', 17, 4, [('Disabled quota', 2), ('Minority quota', 2)], '', (18, 28), 'B.Pharmacy or Pharm-D, at least second division, and registration in Register A of the Pharmacy Council of Pakistan', _MCQ),
 (8, 'Health', 'Audiologist', 17, 1, [('Quetta Zone', 1)], '', (21, 35), 'BS (Hons) Audiology or equivalent, at least second division; a postgraduate qualification in audiology is preferred', _MCQ),
 (9, 'Health', 'Tutor Nurse / Nurse Tutor / Tutor Sister / Midwifery Tutor / Nursing Instructor / Clinical Instructor', 17, 3, [('Kalat Zone', 1), ('Disabled quota', 2)], '', (18, 28), 'Diploma in General Nursing with Pakistan Nursing Council registration; for women a one-year midwifery diploma, for men a post-basic specialised nursing diploma; a Bachelor’s in Nursing or Midwifery, or diplomas in ward administration and teaching administration; three years as a Staff Nurse', _MCQ),
 (10, 'Health', 'Head Nurse', 17, 20, _Z6(2, 3, 3, 2, 2, 2, 2) + [('Women quota', 1), ('Minority quota', 1), ('Disabled quota', 2)], '', (18, 28), 'Registered nurse (women also a registered midwife; men a post-basic diploma or certificate), B.Sc Nursing or diplomas in ward management and teaching administration, and three years’ service in BPS-16 as such', 'Not stated in the advertisement'),
 (11, 'Social Welfare', 'Social Welfare Officer / Assistant Director / Child Protection Officer', 17, 8, [('Disabled quota', 5), ('Minority quota', 3)], '', (18, 28), 'BS or sixteen years’ education in Social Work or Sociology', 'Written (subjective) paper in the relevant subjects'),
 (12, 'Social Welfare', 'Senior Special Education Teacher', 17, 19, _Z6(0, 5, 2, 3, 4, 3, 2), 'By specialty: physically handicapped 5, hearing impaired 10, visually impaired 1, mentally retarded 3', (18, 28), 'Master’s or M.Ed in Special Education in the relevant specialty, at least second division', 'Not stated in the advertisement'),
 (13, 'Social Welfare', 'Braille Instructor', 17, 7, _Z6(1, 1, 1, 1, 1, 1, 1), '', (18, 28), 'Bachelor’s in the Braille system, at least second division; or a Bachelor’s in Special Education or B.Ed with a one-year Braille diploma or certificate', 'Not stated in the advertisement'),
 (14, 'Prosecution', 'Assistant District Public Prosecutor', 17, 1, [('Disabled quota', 1)], '', (18, 28), 'Bachelor’s in Law, at least second division', 'Written (subjective) paper: General English 40 marks and Criminal Law 60 marks'),
 (15, 'Irrigation', 'Assistant Engineer / Sub-Divisional Officer', 17, 1, [('Minority quota', 1)], '', (18, 28), 'Bachelor’s in Civil Engineering and registration with the Pakistan Engineering Council', 'MCQ test in the relevant technology'),
 (16, 'Anti-Corruption Establishment Balochistan', 'Investigation Officer', 16, 1, [('Disabled quota', 1)], '', (18, 28), 'Bachelor’s, at least second division; LLB, Criminology or Criminal Investigation preferred', 'Written (subjective) paper in English Composition and Current Affairs'),
]
for _p in BP_POSTS:   # each allocation must add up to the seats printed in the advertisement
    assert sum(n for _, n in _p[5]) == _p[4], _p[:3]
BP_TOTAL = sum(p[4] for p in BP_POSTS)
assert BP_TOTAL == 102, BP_TOTAL
def _bp_q(a): return ', '.join(f'{l} {n}' for l, n in a)
_bp_rows = [[str(n), f'<b>{e(t)}</b><br><span class="note">{e(d)}</span>', f'BPS-{b}', str(c), f'{lo}–{hi}', e(ts)] for n, d, t, b, c, a, x, (lo, hi), ql, ts in BP_POSTS]
_bp_det = ''.join(f'<details><summary><b>{n}. {e(t)}</b> · BPS-{b} · {c} seat{"s" if c > 1 else ""}</summary><ul><li><b>Qualification:</b> {e(ql)}</li><li><b>Seats:</b> {e(_bp_q(a))}{(" (" + e(x) + ")") if x else ""}</li><li><b>Test:</b> {e(ts)}</li><li><b>Age:</b> {lo} to {hi} years, with the relaxation below · men and women</li><li><b>Department:</b> {e(d)}</li></ul></details>' for n, d, t, b, c, a, x, (lo, hi), ql, ts in BP_POSTS)
bp_body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="job-tests.html">Job tests</a> › BPSC Advertisement 10/2026</p>
<h1>BPSC Jobs 2026: Consolidated Advertisement No. 10/2026 ({BP_TOTAL} Posts)</h1><p>The Balochistan Public Service Commission has advertised {BP_TOTAL} posts under 16 serials in departments of the Government of Balochistan: Head Nurses, Senior Special Education Teachers, Speech Therapists, Pharmacists, Social Welfare Officers, Braille Instructors, engineers, Drug Inspectors and others. Applications are online only, until <b>Tuesday 12 January 2027</b>.</p>
<div class="btns"><a class="btn red" href="https://bpsc.gob.pk" target="_blank" rel="noopener">Apply on bpsc.gob.pk</a><a class="btn ghost" href="#posts">All posts</a><a class="btn ghost" href="#apply">How to apply</a></div></div></section>
<section class="band"><div class="wrap" style="max-width:1000px"><div class="soonbox"><b>📢 Test preparation: coming soon on Justujuu</b><p>MCQs, notes and mock tests for these BPSC tests will be uploaded here shortly. Follow our <a href="{WA}" target="_blank" rel="noopener">WhatsApp channel</a> to hear first.</p></div>
<h2 id="posts" style="margin-top:26px">Posts at a glance</h2>
{tbl(["Sr.", "Post and department", "Scale", "Seats", "Age", "Test"], _bp_rows + [["", "<b>Total</b>", "", f"<b>{BP_TOTAL}</b>", "", ""]])}
<h2 style="margin-top:26px">Qualification and seats, post by post</h2><p class="note">Tap a post to see its qualification and how its seats are shared between merit, the six zones of Balochistan (Kalat, Zhob, Nasirabad, Mekran, Quetta and Sibi) and the women, minority and disabled quotas. All posts are open to men and women.</p>
{_bp_det}
<h2 style="margin-top:26px">Interview (viva voce)</h2><p>Those who pass the written or MCQ test are called for an interview covering:</p><ul>
<li><b>Current affairs:</b> the main news of the last one or two months.</li>
<li><b>General knowledge:</b> Balochistan, Pakistan and the world.</li>
<li><b>Islamic Studies:</b> everyday questions of a Muslim’s life, the life of the Holy Prophet (PBUH) and the period of the Rightly Guided Caliphs; candidates of other religions are asked about their own religion.</li>
<li><b>Pakistan Studies:</b> 1857 to 1947 and 1947 to date.</li></ul>
<p>Those called must send one set of attested documents within ten days of BPSC’s notice, so keep them ready.</p>
<h2 id="apply" style="margin-top:26px">How to apply</h2><ul>
<li>Apply online only, on <a href="https://bpsc.gob.pk" target="_blank" rel="noopener">www.bpsc.gob.pk</a>; no hard copy is needed.</li>
<li>Closing date: <b>Tuesday 12 January 2027</b>.</li>
<li>Fee: Rs 800 for BPS-16 and BPS-17 posts, through a generic PSID on 1Link channels (Easypaisa, JazzCash, banking apps, ATMs, internet banking) or over the counter at a 1Link member bank. BPSC’s guidelines are under the Jobs tab of its website.</li>
<li>Roll number slips are placed on the BPSC website, with an SMS. Bring your original CNIC and the slip to the test.</li></ul>
<h2 style="margin-top:26px">Main conditions</h2><ul>
<li>Age is counted on the closing date. The limit is 18 to 28 years (21 to 35 for Pharmacist and Audiologist), with the Government of Balochistan’s general relaxation up to 43 years for fresh candidates, persons with disabilities and legal heirs of shaheed, and up to 50 years for government servants with two years’ regular service. No further relaxation is allowed.</li>
<li>Submit the local or domicile certificate of your district. A married woman not in government service may apply on her husband’s domicile, which must carry her name.</li>
<li>Experience counts only from a regular, full-time paid job after the required qualification; part-time, honorary, apprentice and internship work does not count.</li>
<li>Eligibility is checked after the test: an ineligible candidate is dropped even after passing.</li>
<li>Zonal allocation follows the Government of Balochistan’s Recruitment Policy of 1991.</li></ul>
<h2 style="margin-top:26px">Start preparing now</h2><p>Until the BPSC material is up, these parts of Justujuu fit the tests and the interview:</p>
<ul><li>Assistant District Public Prosecutor (English and Criminal Law): <a href="law-gat.html">LAW-GAT</a>, <a href="law.html">Law notes</a> and {sjl('English', 'English MCQs')}</li>
<li>Investigation Officer (English Composition and Current Affairs): <a href="english.html">CSS English</a>, {sjl('Current Affairs', 'Current Affairs')} and <a href="international-events.html">International Events</a></li>
<li>Interview: {sjl('Current Affairs', 'Current Affairs')}, {sjl('Pakistan Studies', 'Pakistan Studies')}, {sjl('Pre-Partition History', 'Pre-Partition History')}, {sjl('Islamic Studies', 'Islamic Studies')} and {sjl('General', 'General Knowledge')}</li></ul>
<p class="notice">From BPSC Consolidated Advertisement No. 10/2026 dated Quetta, 8 December 2026 (Deputy Director Recruitment, BPSC; phone 081-9201601). Always confirm on <a href="https://bpsc.gob.pk" target="_blank" rel="noopener">bpsc.gob.pk</a> before you apply.</p>
</div></section>
{wa_band()}{yt_band()}"""
write('bpsc-jobs-advt-10-2026.html', page('bpsc-jobs-advt-10-2026.html', f'BPSC Jobs 2026, Advertisement 10/2026: {BP_TOTAL} Posts, Last Date 12 January 2027 | Justujuu',
      f'Balochistan Public Service Commission Consolidated Advertisement No. 10/2026: {BP_TOTAL} posts including Head Nurse, Senior Special Education Teacher, Speech Therapist, Pharmacist and Social Welfare Officer; qualification, zones, test, fee and last date 12 January 2027.', bp_body, 'exams'))

# ---------- CSS past papers 2016-2026, all subjects (owner's compilation, Dec 2026; parse_css_papers.py -> css_papers.json + assets/files/css-papers) ----------
_CPF = os.path.join(os.path.dirname(SRC_JSON), 'css_papers.json')
CSSPP = json.load(open(_CPF, encoding='utf-8')) if os.path.exists(_CPF) else None
PP_YEARS = [str(y) for y in range(2016, 2027)]
PP_EXTRA = {   # where to prepare each optional subject on Justujuu (compulsory ones use PRACT)
 'Accountancy and Auditing': ('<a href="accountancy-auditing-css.html">Accountancy and Auditing notes and MCQs (Papers I and II)</a> · ' if 'accountancy-auditing-css.html' in CSL_HUBS else '') + sjl('Accounting, Auditing and Public Finance', 'Accounting and auditing notes and MCQs'),
 'Computer Science': ('<a href="computer-science-css.html">Computer Science notes and MCQs (Papers I and II)</a> · ' if 'computer-science-css.html' in CSL_HUBS else '') + sjl('Computer Science and Information Technology', 'Computer and IT MCQs'),
 'Statistics': '<a href="statistics-css.html">Statistics notes and MCQs</a>' if 'statistics-css.html' in CSL_HUBS else '',
 'Agriculture and Forestry': '<a href="agriculture-forestry-css.html">Agriculture and Forestry notes and MCQs</a>' if 'agriculture-forestry-css.html' in CSL_HUBS else '',
 'Applied Mathematics': '<a href="applied-mathematics-css.html">Applied Mathematics notes and MCQs</a>' if 'applied-mathematics-css.html' in CSL_HUBS else '',
 'Botany': '<a href="botany-css.html">Botany notes and MCQs</a>' if 'botany-css.html' in CSL_HUBS else '',
 'Geology': '<a href="geology-css.html">Geology notes and MCQs</a>' if 'geology-css.html' in CSL_HUBS else '',
 'Pure Mathematics': '<a href="pure-mathematics-css.html">Pure Mathematics notes and MCQs</a>' if 'pure-mathematics-css.html' in CSL_HUBS else '',
 'Zoology': '<a href="zoology-css.html">Zoology notes and MCQs</a>' if 'zoology-css.html' in CSL_HUBS else '',
 'Criminology': '<a href="criminology-css.html">Criminology notes and MCQs</a>' if 'criminology-css.html' in CSL_HUBS else '',
 'Town Planning and Urban Management': '<a href="town-planning-css.html">Town Planning and Urban Management notes and MCQs</a>' if 'town-planning-css.html' in CSL_HUBS else '',
 'Political Science': '<a href="political-science.html">Political Science notes and MCQs</a>' if POLSCI else '',
 'International Relations': '<a href="international-relations.html">International Relations notes and MCQs</a>' if IR else '',
 'History of USA': '<a href="history-of-usa.html">History of USA notes and MCQs</a>' if USA else '',
 'Punjabi': '<a href="punjabi-css.html">Punjabi notes and MCQs (in Punjabi)</a>' if PJ else '',
 'Environmental Sciences': '<a href="environmental-science-css.html">Environmental Science notes and MCQs</a>' if ENV else sjl('Environment Studies', 'Environment MCQs'),
 'Pashto': '<a href="pashto-css.html">Pashto notes and MCQs (in Pashto)</a>' if PSH else '',
 'Psychology': '<a href="psychology-css.html">Psychology notes and MCQs</a>' if PSY else '',
 'Gender Studies': '<a href="gender-studies-css.html">Gender Studies notes and MCQs</a>' if GND else '',
 'Sociology': '<a href="sociology-css.html">Sociology notes and MCQs</a>' if SOC else '',
 'Anthropology': '<a href="anthropology-css.html">Anthropology notes and MCQs</a>' if ANT else '',
 'Philosophy': '<a href="philosophy-css.html">Philosophy notes and MCQs</a>' if PHL else '',
 'English Literature': '<a href="english-literature-css.html">English Literature notes and MCQs</a>' if ELT else '',
 'Physics': '<a href="physics-css.html">Physics notes and MCQs (Papers I and II)</a>' if PHY else '',
 'Governance and Public Policies': '<a href="governance-css.html">Governance and Public Policies notes and MCQs</a>' if GOV else '',
 'Public Administration': '<a href="public-administration-css.html">Public Administration notes and MCQs</a>' if PAD else '',
 'Chemistry': '<a href="chemistry-css.html">Chemistry notes and MCQs (Papers I and II)</a>' if CHM else '',
 'Constitutional Law': '<a href="law.html">Constitutional Law notes, leading cases and MCQs</a>',
 'Law': '<a href="law-css.html">Law notes and MCQs</a>' if 'law-css.html' in CSL_HUBS else '<a href="law.html">Law notes</a>',
 'Mercantile Law': '<a href="mercantile-law-css.html">Mercantile Law notes and MCQs</a>' if 'mercantile-law-css.html' in CSL_HUBS else '',
 'Muslim Law and Jurisprudence': '<a href="muslim-law-css.html">Muslim Law and Jurisprudence notes and MCQs</a>' if 'muslim-law-css.html' in CSL_HUBS else '',
 'History of Pakistan and India': ('<a href="history-pakistan-india-css.html">History of Pakistan and India notes</a> · ' if 'history-pakistan-india-css.html' in CSL_HUBS else '') + sjl('Pre-Partition History', 'Pre-partition history notes and MCQs'),
 'Journalism and Mass Communication': '<a href="journalism-mass-communication-css.html">Journalism and Mass Communication notes</a>' if 'journalism-mass-communication-css.html' in CSL_HUBS else '',
 'Arabic': '<a href="arabic-css.html">Arabic notes</a>' if 'arabic-css.html' in CSL_HUBS else '',
 'International Law': '<a href="international-law-css.html">International Law notes</a>' if 'international-law-css.html' in CSL_HUBS else '',
 'British History': '<a href="british-history-css.html">British History notes</a>' if 'british-history-css.html' in CSL_HUBS else '',
 'Balochi': '<a href="balochi-css.html">Balochi notes</a>' if 'balochi-css.html' in CSL_HUBS else '',
 'Persian': '<a href="persian-css.html">Persian notes</a>' if 'persian-css.html' in CSL_HUBS else '',
 'Sindhi': '<a href="sindhi-css.html">Sindhi notes</a>' if 'sindhi-css.html' in CSL_HUBS else '',
 'European History': '<a href="european-history-css.html">European History notes and MCQs</a>' if EUH else '',
 'Islamic History and Culture': '<a href="islamic-history-css.html">Islamic History and Culture notes and MCQs</a>' if IHC else sjl('Islamic Studies', 'Islamic history MCQs'),
 'Geography': ('<a href="geography-css.html">Geography notes and MCQs (CSS)</a> · ' if 'geography-css.html' in CSL_HUBS else '') + sjl('Geography', 'Geography MCQs'),
 'Business Administration': '<a href="business-administration-css.html">Business Administration notes and MCQs</a>' if 'business-administration-css.html' in CSL_HUBS else '',
 'Economics': links('<a href="economics-css.html">Economics notes and MCQs (Papers I and II)</a>', sjl('Pakistan Economy and Development', 'Pakistan economy notes and MCQs')) if ECN else sjl('Pakistan Economy and Development', 'Pakistan economy notes and MCQs'),
 'Urdu Literature': '<a href="notes/urdu-zaban-o-adab.html">Urdu notes</a>',
}
if GSA: PRACT['General Science and Ability'] = links('<a href="general-science-ability.html">Notes and MCQs</a>', '<a href="exams/css-general-science-ability.html">MCQ practice</a>')
def _up(h): return re.sub(r'href="(?!https?:|#|/|\.\./)', 'href="../', h)   # root links on a page one folder down
def _pp_prep(name): return PRACT.get(name) or PP_EXTRA.get(name, '')
def _pp_href(f, up=''): return f'{up}assets/files/css-papers/{f}'
FPSC_BY = {(n, y): U + f for y, ps in CSS_PAPERS for n, f in ps}   # FPSC's own copy fills a year we do not host
if CSSPP:
    _blocks = ''
    for gi, g in enumerate(CSSPP['groups']):
        rows = ''
        for sj in g['subjects']:
            ys = sj['years']
            _all = sorted(set(ys) | {y for (n, y) in FPSC_BY if n == sj['name']}, reverse=True)
            chips = ''.join(f'<a href="{_pp_href(ys[y]["file"])}" target="_blank" rel="noopener">{y}</a>' if y in ys else
                            f'<a href="{FPSC_BY[(sj["name"], y)]}" target="_blank" rel="noopener" title="Opens on fpsc.gov.pk">{y} ↗</a>' for y in _all)
            prep = _pp_prep(sj['name'])
            _sy = f'<a href="{syl(sj["slug"])}" target="_blank" rel="noopener">Syllabus (PDF)</a>' if CSSSYL and sj['slug'] in CSSSYL['subjects'] else ''
            rows += (f'<div class="ppsubj"><h3><a href="css-past-papers/{sj["slug"]}.html">{e(sj["name"])}</a></h3><div class="chips">{chips}</div>'
                     + (f'<p class="pract"><b>Prepare on Justujuu:</b> {prep}{" · " + _sy if _sy else ""}</p>' if prep else (f'<p class="pract">{_sy}</p>' if _sy else '')) + '</div>')
        gid = slugify(g['name'])
        _blocks += f'<section class="band{" soft" if gi % 2 else ""}" id="{gid}"><div class="wrap" style="max-width:1000px"><h2>{e(g["name"])}</h2>{rows}</div></section>'
    css_pp = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Past papers</p>
<h1>CSS Past Papers 2016 to 2026: All Subjects</h1><p>The question papers of the CSS written exam (FPSC Competitive Examination) for every compulsory and optional subject, from 2016 to 2026. Tap a year to open that paper as a PDF (a year marked ↗ opens FPSC's own copy), or open a subject for all its years in one place.</p>
<div class="chips" style="margin-top:14px">{''.join(f'<a href="#{slugify(g["name"])}">{e(g["name"])}</a>' for g in CSSPP['groups'])}<a href="#fpsc">FPSC's own copies</a></div></div></section>
{_blocks}
<section class="band soft" id="fpsc"><div class="wrap prose" style="max-width:1000px"><h2>FPSC's own copies</h2><p>FPSC also posts the papers on its website. The compulsory papers of 2023 to 2026 open directly from FPSC here:</p>
{tbl(["Year", "Compulsory papers on fpsc.gov.pk"], [[y, ' · '.join(f'<a href="{U}{f}" target="_blank" rel="noopener">{e(n)}</a>' for n, f in ps)] for y, ps in CSS_PAPERS])}
<div class="btns"><a class="btn" href="{FPSC_PAPERS}" target="_blank" rel="noopener">FPSC: Previous Question Papers (CSS)</a><a class="btn ghost" href="css-syllabus.html">CSS syllabus</a></div></div></section>
<section class="band"><div class="wrap"><p class="notice">The papers are given for practice. They are copies of the question papers set by FPSC, not official documents; FPSC does not publish answer keys. Papers for the years not shown are being added.</p></div></section>
{yt_band()}"""
    write('css-past-papers.html', page('css-past-papers.html', 'CSS Past Papers 2016 to 2026: All Subjects (PDF) | Justujuu', 'Free CSS past papers 2016 to 2026 for every compulsory and optional subject: English Essay, Precis, General Science, Current Affairs, Pakistan Affairs, Islamic Studies and all optional subjects, as PDFs.', css_pp, 'past'))
    for g in CSSPP['groups']:
        for sj in g['subjects']:
            ys = sj['years']; fp = {y: FPSC_BY[(sj['name'], y)] for (n, y) in FPSC_BY if n == sj['name'] and y not in ys}
            yrs = sorted(set(ys) | set(fp), reverse=True)
            miss = [y for y in PP_YEARS if y not in yrs and min(ys) <= y]
            def _row(y):
                h, lab = (_pp_href(ys[y]['file'], '../'), 'Open PDF') if y in ys else (fp[y], 'Open on FPSC ↗')
                return f'<div class="topic"><a class="t" href="{h}" target="_blank" rel="noopener">CSS {y}: {e(sj["name"])} question paper</a><a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{h}" target="_blank" rel="noopener">{lab}</a></div>'
            rows = ''.join(_row(y) for y in yrs)
            prep = _pp_prep(sj['name'])
            others = ''.join(f'<a href="{o["slug"]}.html">{e(o["name"])}</a>' for o in g['subjects'] if o['slug'] != sj['slug'])
            span = f'{min(yrs)} to {max(yrs)}'
            body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../index.html">Home</a> › <a href="../css-corner.html">CSS</a> › <a href="../css-past-papers.html">Past papers</a> › {e(sj["name"])}</p>
<h1>CSS {e(sj["name"])} Past Papers ({span})</h1><p>The {e(sj["name"])} question papers of the CSS written exam ({e(g["name"].lower() if g["name"].startswith("Compulsory") else g["name"])}), year by year from {span}. Tap a year to open the paper as a PDF.</p>
</div></section>
<section class="band"><div class="wrap" style="max-width:1000px">{f'<p class="pract" style="margin:0 0 20px"><b>Prepare on Justujuu:</b> {_up(prep)}</p>' if prep else ''}<h2>Papers by year</h2>{rows}
{f'<p class="note" style="margin-top:14px">Coming soon: {", ".join(miss)}.</p>' if miss else ''}</div></section>
<section class="band soft"><div class="wrap" style="max-width:1000px"><h2>Other subjects in {e(g["name"])}</h2><div class="chips">{others}</div>
<div class="btns" style="margin-top:18px">{f'<a class="btn red" href="{syl(sj["slug"], "../")}" target="_blank" rel="noopener">{e(sj["name"])} syllabus (FPSC, PDF)</a>' if CSSSYL and sj['slug'] in CSSSYL['subjects'] else ''}<a class="btn" href="../css-past-papers.html">All CSS past papers</a><a class="btn ghost" href="../css-syllabus.html">CSS syllabus</a></div>
<p class="notice" style="margin-top:18px">Copies of the question papers set by FPSC, given for practice; not official documents. FPSC does not publish answer keys.</p></div></section>
{yt_band()}"""
            write(f'css-past-papers/{sj["slug"]}.html', page(f'css-past-papers/{sj["slug"]}.html', f'CSS {sj["name"]} Past Papers {min(yrs)}–{max(yrs)} (PDF) | Justujuu',
                  f'Free CSS {sj["name"]} past papers from {span}, year by year as PDFs: the FPSC question papers for practice.', body, 'past'))

PMS_PAPERS = [
 ('I', 'General Knowledge', 'MCQs (90 minutes)', '<a href="exams/ppsc-pms-general-knowledge.html">GK mock test</a> · <a href="#gk">GK syllabus below</a>'),
 ('II', 'Mental Ability and Reasoning Test (MART): logical and analytical reasoning, quantitative and numerical processing, reading and verbal comprehension, decision-making and problem-solving', 'MCQs',
  ('<a href="pms-mental-ability.html">Paper II preparation</a> · <a href="pms-mental-ability-guide.html">study guide</a> · <a href="exams/ppsc-pms-mental-ability.html">mock test</a>' if MART else links(sjl('HAT Analytical Reasoning', 'Analytical reasoning'), sjl('HAT Quantitative Reasoning', 'Quantitative reasoning'), sjl('HAT Verbal Reasoning', 'Verbal reasoning'), sjl('Basic Mathematics')))),
 ('III', 'English Essay', 'Subjective', '<a href="english/essay-corner.html">Essay corner</a> · <a href="english/essay-examiner.html">Essay examiner</a>'),
 ('IV', 'English (Precis, Comprehension, Grammar, Translation)', 'Subjective', ('<a href="english-precis-composition.html#pms">English notes, MCQs and the PPSC paper</a> · <a href="exams/ppsc-pms-english.html">Paper IV practice</a> · ' if EPC else '') + '<a href="english/precis-corner.html">Precis and Composition corner</a>'),
 ('V', 'Urdu (Essay, Precis, Comprehension, Grammar, Translation)', 'Subjective', ('<a href="pms-urdu.html">Urdu notes and MCQs</a> · ' if PMSU else '') + '<a href="exams/ppsc-pms-urdu.html">Urdu MCQ practice</a> · <a href="notes/urdu-zaban-o-adab.html">Urdu Zaban o Adab notes</a>'),
 ('VI', 'Islamic Studies (Ethics for non-Muslim candidates)', '25 MCQs + 75 subjective', links(*(['<a href="islamic-studies-css-pms.html">Islamic Studies notes and MCQs</a>', '<a href="exams/ppsc-pms-islamic-studies.html">Paper VI MCQ practice</a>'] if ISL else []), *(['<a href="pms-ethics.html">Ethics (non-Muslim candidates) notes and MCQs</a>'] if ETH else []), sjl('Islamic Studies', 'Islamic Studies GK MCQs'))),
 ('VII', 'Pakistan Studies-I: the independence movement and ideology, political and constitutional development, and the administrative and legal systems', '25 MCQs + 75 subjective', links(sjl('Pre-Partition History', 'Pre-partition history notes and MCQs'), '<a href="exams/ppsc-pms-pakistan-studies-1.html">Paper VII MCQ practice</a>', sjl('Pakistan Studies', 'Pakistan Studies and the four leaders'))),
 ('VIII', 'Pakistan Studies-II: society and culture, the land and people of Pakistan, climate change and disaster risk management', '25 MCQs + 75 subjective', links(*([sjl(PS2_NAME, 'Pakistan Studies-II notes and MCQs'), '<a href="exams/ppsc-pms-pakistan-studies-2.html">Paper VIII MCQ practice</a>'] if PS2 else []), sjl('Geography'), sjl('Environment Studies'))),
 ('IX', 'International Affairs: the global order, Pakistan’s foreign policy and national security', '25 MCQs + 75 subjective', links(*(['<a href="pms-international-affairs.html">International Affairs notes and MCQs</a>'] if IA else []), *(['<a href="exams/ppsc-pms-international-affairs.html">Paper IX MCQ practice</a>'] if IA or IR else []), sjl('Current Affairs'), sjl('International Organizations'), '<a href="international-events.html">International Events</a>')),
 ('X', 'Economy and Development', '25 MCQs + 75 subjective', '<a href="exams/ppsc-pms-pakistan-economy-and-development.html">Economy MCQ practice</a> · ' + sjl('Pakistan Economy and Development', 'notes and MCQs')),
 ('XI', 'One optional subject (from the list below)', 'Subjective', '<a href="law.html">Law</a>, ' + ('<a href="political-science.html">Political Science</a>, ' if POLSCI else '') + 'and more as they are added'),
]
PMS_GK = [('a', 'Current Affairs', 'Pakistan\'s economic, social and political issues, regional disparities, water scarcity and cyber laws; relations with neighbours, the Muslim world, the US, China, the EU and Russia; Pakistan and the UN, EU, ECO, SAARC, SCO, ASEAN and ARF; global issues; India and Kashmir; the Middle East; personalities and organisations; globalisation; sports, culture and literature.', ['Current Affairs', 'International Organizations', 'Pakistan Studies', 'Pre-Partition History']),
          ('b', 'Physical Sciences', 'The universe and solar system; natural hazards and disaster management; energy sources; basics of physics and chemistry; materials and chemicals; minerals and mining.', ['Physical Sciences']),
          ('c', 'Biological Sciences', 'The cell; biomolecules; plant and animal life; the human body; common diseases, vitamins and vaccines; ecology; biodiversity; genetics and biotechnology; synthetic biology.', ['Biological Sciences']),
          ('d', 'Environment Studies', 'Ecosystems and climate change; air pollution, ozone and the greenhouse effect; environmental conventions; water pollution and waste; the SDGs; smog and the Air Quality Index; water scarcity; energy conservation.', ['Environment Studies']),
          ('e', 'Food Sciences', 'Diet and nutrients; food quality and preservation; food security; public health nutrition; food safety and adulteration.', ['Food Sciences']),
          ('f', 'Computer Science and IT', 'Hardware and software; MS Word, Excel and PowerPoint; networks, email and social media; telecommunication, GPS and fibre optics; artificial intelligence; information security; latest developments.', ['Computer Science and Information Technology']),
          ('g', 'Basic Mathematics', 'Arithmetic, algebra, geometry, averages, ratios, percentages, sets and sequences; time and work, speed and distance, ages and directions; basic statistics.', ['Basic Mathematics']),
          ('h', 'General', 'Famous scientists; inventions, discoveries, laws and theories; units and instruments of measurement. Recent papers also ask world and Pakistan geography, books and authors, history, treaties, days, currencies and firsts.', ['General', 'Geography']),
          ('i', 'English', 'Grammar, parts of speech, punctuation, voice, idioms, synonyms, antonyms and sentence construction.', ['English']),
          ('j', 'Urdu', 'Correct usage, grammar, idioms and proverbs.', ['Urdu']),
          ('k', 'Islamic Studies', 'The Quran, Hadith, the Seerah, the Khulafa-e-Rashideen, the pillars of Islam, basic beliefs and Islamic history (general knowledge for non-Muslim candidates).', ['Islamic Studies'])]
PMS_OPT = [_cslk('agriculture-forestry-css.html', 'Agriculture'), _cslk('arabic-css.html', 'Arabic'), _cslk('botany-css.html', 'Botany'), '<a href="business-administration-css.html">Business Administration</a>' if 'business-administration-css.html' in CSL_HUBS else 'Business Administration', 'Chemistry', 'Commerce', _cslk('computer-science-css.html', 'Computer Science'), 'Economics', 'Education', 'Engineering (Food, Dairy and Agricultural Engineering Management, or Engineering Fundamentals and Management)',
           '<a href="english-literature-css.html">English Literature</a>' if ELT else 'English Literature', '<a href="geography-css.html">Geography</a>' if 'geography-css.html' in CSL_HUBS else 'Geography', _cslk('geology-css.html', 'Geology'), 'History', '<a href="law-css.html">Law</a>' if 'law-css.html' in CSL_HUBS else '<a href="law.html">Law</a>', _cslk('journalism-mass-communication-css.html', 'Mass Communication'), 'Mathematics', _cslk('persian-css.html', 'Persian'), '<a href="philosophy-css.html">Philosophy</a>' if PHL else 'Philosophy', 'Physics', '<a href="political-science.html">Political Science</a>' if POLSCI else 'Political Science', '<a href="psychology-css.html">Psychology</a>' if PSY else 'Psychology',
           '<a href="public-administration-css.html">Public Administration</a>' if PAD else 'Public Administration', 'Punjabi', 'Social Work', '<a href="sociology-css.html">Sociology</a>' if SOC else 'Sociology', _cslk('statistics-css.html', 'Statistics'), 'Urdu', 'Veterinary Science', _cslk('zoology-css.html', 'Zoology')]
# PPSC's official syllabus of each compulsory paper (owner's PPSC files, 11 Dec 2026; PDFs in assets/files/pms-syllabus/, metadata cleared).
# Items follow PPSC's headings, shortened; each paper ends with where to prepare it on Justujuu.
_SYLPDF = lambda f: f'assets/files/pms-syllabus/{f}.pdf'
PMS_OFFICIAL = [
 ('I', 'General Knowledge', 'Objective (MCQs) · 100 marks · 90 minutes', 'paper-1-general-knowledge',
  [('Eleven sections', ['(a) Current affairs', '(b) Physical sciences', '(c) Biological sciences', '(d) Environment studies', '(e) Food sciences', '(f) Computer science and IT', '(g) Basic mathematics', '(h) General: scientists, inventions, laws and theories, units and instruments', '(i) English', '(j) Urdu', '(k) Islamic Studies (general knowledge for non-Muslim candidates)']),
   ('Points to note', ['Current affairs now names cyber laws, artificial intelligence, migration and the Global North–South divide', 'Biological sciences includes synthetic biology (Regenesis)', 'Environment includes smog and the Air Quality Index, and virtual water', 'Computer science includes artificial intelligence and information security'])],
  '<a href="#gk">Section-by-section outline below</a> · <a href="exams/ppsc-pms-general-knowledge.html">GK mock test (100 MCQs, 90 minutes)</a> · <a href="pms-gk.html">guide and daily plan</a>'),
 ('II', 'Mental Ability and Reasoning Test', 'Objective (MCQs) · 100 marks · PPSC guidebook with sample questions', 'paper-2-mental-ability-guidebook',
  [('Logical and analytical reasoning', ['Ordering, grouping, scheduling and arrangement', 'Conditional and deductive reasoning; constraint problems', 'Patterns, coding and drawing inferences from data']),
   ('Quantitative and numeric processing', ['Percentages, discounts, ratios and proportions', 'Budgets, costs, invoices and allocation of resources', 'Tables, charts and graphs; trends and errors in data']),
   ('Reading and verbal comprehension', ['Vocabulary in context, synonyms, antonyms, analogies, sentence completion', 'Main idea, supporting details, inference, tone and the author’s purpose', 'Reading policies, procedures, reports and office communication']),
   ('Problem solving and decision making', ['Most and least appropriate action; best first step', 'What to escalate; the greatest risk; the most ethical response', 'Balancing competing priorities within your authority'])],
  '<a href="pms-mental-ability.html">Paper II preparation</a> · <a href="pms-mental-ability-guide.html">study guide</a> · <a href="exams/ppsc-pms-mental-ability.html">mock test</a>' if MART else '<a href="skills.html">Practise by skill</a>'),
 ('III', 'English Essay', 'Subjective · 100 marks · 2 hours 30 minutes', 'paper-3-english-essay',
  [('What is asked', ['One essay in English of about 1,500 words', 'Marked for understanding of the topic, clear concepts, logical reasoning, expression and correct English'])],
  '<a href="english/essay-corner.html">Essay corner</a> · <a href="english/essay-examiner.html">Essay examiner</a>'),
 ('V', 'Urdu (اردو لازمی)', 'Subjective · 100 marks · 3 hours', 'paper-5-urdu',
  [('Urdu essay', ['One essay of about 1,000 words from the topics given: education, economy, environment, foreign policy, governance, human rights, law, peace and other social and economic issues of Pakistan']),
   ('Precis and grammar', ['Precis of a passage, with a title', 'Comprehension: one passage, five questions', 'Grammar and vocabulary: tenses, particles, conjunctions, verbs, punctuation and usage', 'Correction of sentences with errors of grammar or idiom', 'Pairs of words with similar or opposite meaning; idioms, proverbs, synonyms and antonyms']),
   ('Translation', ['A short English passage into correct, idiomatic Urdu'])],
  ('<a href="pms-urdu.html">Urdu notes and MCQs (PMS)</a> · ' if PMSU else '') + '<a href="exams/ppsc-pms-urdu.html">Urdu MCQ practice</a> · <a href="notes/urdu-zaban-o-adab.html">Urdu Zaban o Adab notes</a> · ' + sjl('Urdu', 'Urdu MCQs')),
 ('VI', 'Islamic Studies', 'Objective + subjective · 100 marks', 'paper-6-islamic-studies',
  [('Seven topics', ['Introduction to Islam: beliefs, pillars, Deen and its effect on the individual and society, Amr bil Ma’roof', 'Seerat-un-Nabi (PBUH): messenger, reformer, administrator, educator, diplomat, statesman and military leader; his distinctive qualities', 'Early Islamic history: the Prophetic period and the four Rightly Guided Caliphs', 'Human rights in Islam: women, minorities, Maqasid-ul-Shariah', 'Islam and the world: influence on the West, the modern world, challenges for Muslims', 'Islamic code of life: social and political, economic (riba), judicial and administrative systems', 'Sources of Islamic law'])],
  links(*(['<a href="islamic-studies-css-pms.html">Islamic Studies notes and MCQs</a>', '<a href="exams/ppsc-pms-islamic-studies.html">Paper VI MCQ practice</a>'] if ISL else []), sjl('Islamic Studies', 'Islamic Studies GK MCQs'))),
 ('VI', 'Ethics (for non-Muslim candidates)', 'Objective + subjective · 100 marks', 'paper-6-ethics-non-muslim-candidates',
  [('Six topics', ['Meaning, definition and scope of ethics', 'Ethics and religion, law, society and science', 'Development of moral conduct: instinctive, customary and reflective levels', 'Moral theories: utilitarianism (Mill), idealism (Green), Kant', 'Ethics and society: freedom and responsibility, tolerance, justice, theories of punishment', 'Moral teachings of Christianity, Islam, Hinduism, Buddhism, Sikhism, Judaism and Zoroastrianism'])],
  ('<a href="pms-ethics.html">Ethics notes and MCQs</a> · <a href="exams/ppsc-pms-ethics.html">Paper VI (Ethics) MCQ practice</a>' if ETH else 'Notes for this paper are not on Justujuu yet; ' + sjl('Islamic Studies', 'World Religions MCQs') + ' cover some of the last topic.')),
 ('VII', 'Pakistan Studies-I', 'Objective + subjective · 100 marks', 'paper-7-pakistan-studies-1',
  [('Part A: Independence movement and ideology', ['1857 to 1947: Aligarh, the Congress and the Urdu–Hindi controversy, the Muslim League, the 1909, 1919 and 1935 Acts, the Lucknow Pact, Khilafat, the Nehru Report and the Fourteen Points, Allahabad Address, Round Table Conferences, the 1937 elections and Congress ministries, the Lahore Resolution, Cripps, Simla, the Cabinet Mission, the 3rd June Plan and the Radcliffe Award', 'Ideological foundations: the Two-Nation Theory; Sir Syed, Iqbal and Quaid-i-Azam and his vision of Pakistan']),
   ('Part B: Political and constitutional development', ['Political and constitutional developments since 1947; the three constitutions; recent amendments', 'State and nation building; military and civilian rule; political parties', 'Islam in Pakistan’s socio-political structure; economic and foreign-policy dimensions of the ideology']),
   ('Part C: Administrative and legal systems and institutions', ['Parliament, the President, the Prime Minister and the federal executive; federal–provincial powers', 'Supreme Court, Federal Constitutional Court, Federal Shariat Court, High Courts and subordinate courts; judicial review', 'Constitutional bodies: Supreme Judicial Council, Council of Islamic Ideology, NEC, NFC, Election Commission, Auditor General, ombudsmen, public service commissions, Attorney General, Council of Common Interests', 'Governance and reforms: local government, elections, judicial reform, e-governance, social safety nets'])],
  links(sjl('Pre-Partition History', 'Pre-partition history notes and MCQs'), sjl('Constitutional Law', 'Constitutional Law notes'), '<a href="exams/ppsc-pms-pakistan-studies-1.html">Paper VII MCQ practice</a>')),
 ('VIII', 'Pakistan Studies-II', 'Objective + subjective · 100 marks', 'paper-8-pakistan-studies-2',
  [('Part A: Pakistani society and culture', ['Social structure and institutions; rural and urban society; human resources', 'Regional cultures and national integration; local languages', 'Modernization, migration and social change; social problems; national identity']),
   ('Part B: Land and people', ['Physical, human and economic geography of Pakistan', 'Climate change: causes and impacts', 'Disaster risk management: types of disaster, causes, effects, techniques, preparedness and mitigation'])],
  links(*([sjl(PS2_NAME, 'Pakistan Studies-II notes and MCQs'), '<a href="exams/ppsc-pms-pakistan-studies-2.html">Paper VIII MCQ practice</a>'] if PS2 else []), sjl('Geography'))),
 ('IX', 'International Affairs', 'Objective + subjective · 100 marks', 'paper-9-international-affairs',
  [('Part A: International affairs', ['The evolving global order, multipolarity and great-power competition', 'South Asian geopolitics; globalization and digital diplomacy', 'Climate, AI and cyber security; international institutions and their reform', 'Energy, maritime chokepoints, sanctions and challenges to multilateralism']),
   ('Part B: Foreign policy of Pakistan', ['Geostrategic significance; determinants and evolution of foreign policy', 'Relations with neighbours, the Muslim world, major powers and international organisations', 'Kashmir, water, trade and maritime diplomacy; future challenges']),
   ('Part C: National security', ['Concept of national security; external environment and defence doctrine; civil–military relations', 'Extremism and terrorism; National Action Plan, Paigham-e-Pakistan, NACTA', 'Economic, energy, water, food, climate and health security; nuclear deterrence', 'Hybrid and information warfare; AI and cyber security'])],
  links(*(['<a href="pms-international-affairs.html">International Affairs notes and MCQs</a>', '<a href="exams/ppsc-pms-international-affairs.html">Paper IX MCQ practice</a>'] if IA else []), *(['<a href="international-relations.html">International Relations notes</a>'] if IR else []), '<a href="international-events.html">International Events</a>')),
 ('X', 'Economy and Development', 'Objective + subjective · 100 marks', 'paper-10-economy-and-development',
  [('Part A: Key terms and concepts', ['GDP (real and nominal), GNP, NNP, national income, inflation and CPI, stagflation, unemployment, monetary and fiscal policy, policy rate, exchange rate, trade balance, current account', 'Growth and development; HDI and Amartya Sen; the Multidimensional Poverty Index; informal economy; education, health and productivity; climate; elite capture']),
   ('Part B: Economy of Pakistan', ['State Bank and the five-year plans; obstacles to development', 'Agriculture, industry and SEZs, human resources; federal–provincial finance', 'Global shocks and FDI; poverty; fiscal and monetary policy and inflation', 'Public and external debt and the IMF; balance of payments, trade, WTO and exchange rates', 'The social sector; recent challenges to the economy'])],
  '<a href="exams/ppsc-pms-pakistan-economy-and-development.html">Economy MCQ practice</a> · ' + sjl('Pakistan Economy and Development', 'notes and MCQs')),
]
PMS_OFFICIAL_HTML = ''.join(
    f'<details class="more offsyl"><summary>Paper {p}: {e(t) if "<" not in t else t}</summary><p class="note">{e(m)} · <a href="{_SYLPDF(f)}" target="_blank" rel="noopener">PPSC syllabus (PDF)</a></p>'
    + ''.join(f'<h4>{e(h)}</h4><ul>' + ''.join(f'<li>{e(x)}</li>' for x in xs) + '</ul>' for h, xs in parts)
    + f'<p class="pract"><b>Prepare on Justujuu:</b> {pr}</p></details>'
    for p, t, m, f, parts, pr in PMS_OFFICIAL)
CA26_LINKS = ''.join(f' · <a href="{TOPIC[(CA, t)][1]["path"]}">2026: {e(t.split(": ", 1)[1])}</a>' for t in GK26_TOPICS.get(CA, []))
pms_syl = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="pms.html">PMS</a> › Syllabus</p>
<h1>PMS Syllabus 2026: PPSC Combined Competitive Examination</h1><p>The new PPSC pattern: eleven papers of 100 marks each, with what each paper covers and where to prepare it on Justujuu.</p>
<div class="btns"><a class="btn red" href="exams/ppsc-pms-general-knowledge.html">Start with the GK mock</a><a class="btn ghost" href="#official">PPSC syllabus of each paper</a><a class="btn ghost" href="#gk">GK syllabus</a><a class="btn ghost" href="past-papers.html#pms">PMS past papers</a></div></div></section>
<section class="band"><div class="wrap"><div class="facts">
<div class="fact"><span>Advertisement</span><b>No. 12/2026 (CCE 2026)</b></div><div class="fact"><span>Posts</span><b>48 BS-17: PMS, Excise and Taxation, Local Fund Audit</b></div>
<div class="fact"><span>Written exam</span><b>1,100 marks, 11 papers</b></div><div class="fact"><span>Interview</span><b>300 marks</b></div>
<div class="fact"><span>Total</span><b>1,400 marks</b></div><div class="fact"><span>Phase I: GK paper</span><b>Sun 10 January 2027 (tentative)</b></div></div></div></section>
<section class="band soft" id="papers"><div class="wrap prose" style="max-width:1100px"><h2>The eleven papers</h2>
{tbl(["Paper", "Subject", "Type", "Prepare on Justujuu"], [[p, e(s) if '<' not in s else s, t, pr] for p, s, t, pr in PMS_PAPERS])}
<ul><li><b>Two phases (PPSC notice, 4 December 2026):</b> Phase I is the General Knowledge paper, tentatively on Sunday 10 January 2027. Only candidates who pass it are called for the remaining papers in Phase II. <a href="pms-gk.html">See the GK preparation plan</a>.</li><li>Every paper carries 100 marks. Papers VI to X each have 25 marks of MCQs and 75 marks of written questions.</li><li>Papers I to X are compulsory; Paper XI is one optional subject.</li></ul></div></section>
<section class="band" id="official"><div class="wrap prose" style="max-width:1000px"><h2>PPSC’s syllabus for each paper</h2><p>PPSC has issued a detailed syllabus for each compulsory paper of CCE 2026. Open a paper to see what it covers, download PPSC’s own syllabus, and go to its preparation on Justujuu.</p>
{PMS_OFFICIAL_HTML}<p class="note">PPSC says the topics are a guide only and not a complete list; each syllabus also suggests books (see the PDFs). Paper IV (English) is covered on the <a href="english-precis-composition.html#pms">English Precis and Composition page</a>; the optional subjects are not included here yet.</p></div></section>
<section class="band soft" id="qualify"><div class="wrap prose"><h2>Qualifying marks</h2>
{tbl(["Requirement", "Passing marks"], [["Mental Ability and Reasoning Test (Paper II)", "33%"], ["Every other paper", "40%"], ["Written aggregate, to be called for interview", "50%"], ["Interview", "50%"]])}
<p class="note">Wrong MCQ answers carry negative marking (one quarter of a mark for each wrong answer, as stated for the General Knowledge paper). Confirm the rules in the advertisement and on the PPSC website.</p></div></section>
<section class="band" id="gk"><div class="wrap prose" style="max-width:1000px"><h2>Paper I: General Knowledge syllabus</h2><p class="note">100 MCQs, 100 marks, 90 minutes · <a href="{_SYLPDF('paper-1-general-knowledge')}" target="_blank" rel="noopener">PPSC syllabus (PDF)</a></p><p>PPSC's outline has eleven sections. Every section has topic MCQs and study notes here, and the <a href="exams/ppsc-pms-general-knowledge.html">GK mock test</a> covers all of them with a section-wise analysis.</p>
{"".join(f'<h3>({k}) {e(n)}</h3><p>{e(d)}</p><p class="pract"><b>Practise:</b> {links(*[sjl(x) for x in xs])}{CA26_LINKS if k == 'a' else ''}</p>' for k, n, d, xs in PMS_GK)}
<p class="note">PPSC says these topics are a guide only; questions may come from related areas.</p></div></section>
<section class="band soft" id="optional"><div class="wrap prose"><h2>Paper XI: optional subjects (choose one)</h2>{ol(PMS_OPT, 'cols')}</div></section>
<section class="band"><div class="wrap"><p class="notice">Source: PPSC Advertisement No. 12/2026 (Combined Competitive Examination 2026, published 8 November 2026) and PPSC’s CCE syllabus for each compulsory paper (linked above). PPSC’s own documents and the <a href="https://www.ppsc.gop.pk/" target="_blank" rel="noopener">PPSC website</a> are the authority. Applications closed on 30 November 2026.</p></div></section>
{yt_band()}"""
write('pms-syllabus.html', page('pms-syllabus.html', 'PMS Syllabus 2026: PPSC CCE New Pattern, 11 Papers Explained | Justujuu', 'PPSC PMS (Combined Competitive Examination 2026) syllabus: all eleven papers including General Knowledge, MART, Pakistan Studies I and II, International Affairs and Economy, qualifying marks and optional subjects.', pms_syl, 'exams'))

# ---------- PMS GK (Phase I, 10 Jan 2027) preparation page: text and plan in pms_gk_page.py ----------
import pms_gk_page as _GKP
_gk_paths = {f'mcqs/{sj["slug"]}.html' for sj in data} | {t['path'] for sj in data for t in sj['topics']}
gk_body = _GKP.body(e, tbl, _gk_paths, papers, lambda k: f'past-papers/{paper_slug(k)}.html', PMS_GK_WEIGHTS,
                    wa_band("Follow the Justujuu WhatsApp channel for PMS updates, the roll number slip notice and daily GK practice."), yt_band(), econ_box('') if ECS else '')
write('pms-gk.html', page('pms-gk.html', 'PMS GK Paper 10 January 2027: Syllabus, Past Papers, MCQs and Daily Plan | Justujuu',
      'PPSC PMS General Knowledge paper, 10 January 2027: pattern, pass marks, syllabus (a) to (k), what past papers asked, real questions with answers, a day-by-day plan and free mock tests.', gk_body, 'pmsgk'))

# ---------- PMS Paper II hub and study guide (owner's MART study guide, parse_mart.py) ----------
if MART:
    _g = MART['guide']
    for a, b in (('The supplied PPSC press release', 'PPSC’s press release'), ('the four companion question banks', 'the four practice sections on Justujuu'),
                 ('The four companion question banks provide', 'The four practice sections on Justujuu provide'), ('the corresponding 1,000-question bank', 'the matching practice section on Justujuu'),
                 ('Use it before the four companion question banks.', 'Read it before the practice sections.')):
        _g = _g.replace(a, b)
    _g = re.sub(r'<p>(?:PART [IV]+|EXAMINATION STRATEGY|PREPARATION PROGRAMME)[^<]*</p>\s*', '', _g)
    _g = re.sub(r'<p>PMS 2027 \| Comprehensive preparation guide</p>\s*', '', _g)
    _g = re.sub(r'<table>', '<div class="tscroll"><table>', _g).replace('</table>', '</table></div>')
    _g = re.sub(r'<h3>', '<h4>', _g).replace('</h3>', '</h4>')
    _g = re.sub(r'<h2>', '<h3>', _g).replace('</h2>', '</h3>')
    _parts = re.split(r'<h1>(.*?)</h1>', _g)          # [intro, title1, body1, title2, body2, ...]
    _chunks = [(_parts[i], _parts[i + 1]) for i in range(1, len(_parts), 2)]
    GUIDE_SECS = [('intro', 'What this test is about', [('', _parts[0])]),
                  ('logical', 'Part 1: Logical and Analytical Reasoning', _chunks[0:2]),
                  ('quant', 'Part 2: Quantitative and Numerical Processing', _chunks[2:5]),
                  ('verbal', 'Part 3: Reading and Verbal Comprehension', _chunks[5:7]),
                  ('problem', 'Part 4: Problem-Solving and Decision-Making', _chunks[7:9]),
                  ('strategy', 'How to attempt the paper', _chunks[9:10]),
                  ('plan', 'Four-week preparation plan', _chunks[10:])]
    assert sum(len(c) for _, _, c in GUIDE_SECS[1:]) == len(_chunks), [t for t, _ in _chunks]
    def _gsec(i, k, title, chunks):
        inner = ''.join((f'<h3 class="gsub">{t}</h3>' if t and j > 0 else '') + b for j, (t, b) in enumerate(chunks))
        prac = (f'<p class="pract"><b>Practise:</b> <a href="mcqs/{slugify(MART_SUBJ[k])}.html">{e(MART_SUBJ[k])} MCQs with explanations</a></p>' if k in MART_SUBJ else '')
        return f'<section class="band{" soft" if i % 2 else ""}" id="{k}"><div class="wrap prose"><h2>{e(title)}</h2>{inner}{prac}</div></section>'
    guide_body = (f'''<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="pms-mental-ability.html">PMS Paper II</a> › Study guide</p>
<h1>Mental Ability and Reasoning: Study Guide</h1><p>What each part of PMS Paper II tests, how to attempt each type of question, worked examples, the traps to avoid, how to handle negative marking, and a four-week plan.</p>
<div class="chips" style="margin-top:14px">{"".join(f'<a href="#{k}">{e(t.split(": ")[-1])}</a>' for k, t, _ in GUIDE_SECS)}</div></div></section>'''
                  + ''.join(_gsec(i, k, t, c) for i, (k, t, c) in enumerate(GUIDE_SECS))
                  + '<section class="band"><div class="wrap"><div class="btns"><a class="btn red" href="exams/ppsc-pms-mental-ability.html">Take the Paper II mock test</a><a class="btn ghost" href="pms-mental-ability.html">Back to Paper II</a><a class="btn ghost" href="assets/files/pms-syllabus/paper-2-mental-ability-guidebook.pdf" target="_blank" rel="noopener">PPSC’s official guidebook (PDF)</a></div><p class="note">PPSC’s guidebook (2026) describes the same four parts, the question types in each and five sample questions per part. It gives no number of questions or time.</p></div></section>' + yt_band())
    write('pms-mental-ability-guide.html', page('pms-mental-ability-guide.html', 'PMS Mental Ability and Reasoning Test: Study Guide with Worked Examples | Justujuu',
          'Free study guide for PPSC PMS Paper II, the Mental Ability and Reasoning Test: logical, quantitative, verbal and problem-solving questions explained, with methods, worked examples and a four-week plan.', guide_body, 'exams'))

    _core = {'logical': 'What follows from the information?', 'quant': 'What do the numbers mean?', 'verbal': 'What does the text actually say or imply?', 'problem': 'Which feasible action is most appropriate?'}
    _part_cards = ''.join(f'''<div class="card mart"><p class="label">Part {i + 1}</p><h3>{e(sec["name"])}</h3><p><i>{e(_core[sec["key"]])}</i> {e(sec["intro"])}</p>
<p class="chips">{"".join(f'<a href="mcqs/{slugify(sec["name"])}/{slugify(t["name"])}.html">{e(t["name"])}</a>' for t in sec["topics"])}</p>
<p><a class="btn" href="mcqs/{slugify(sec["name"])}.html">Practise this part</a> <a class="btn ghost" href="pms-mental-ability-guide.html#{sec["key"]}">Read the guide</a></p></div>''' for i, sec in enumerate(MART['sections']))
    mart_body = f'''<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="pms.html">PMS</a> › Paper II</p>
<h1>PMS Paper II: Mental Ability and Reasoning Test</h1><p>A new paper in PPSC’s Combined Competitive Examination. It tests how you use information, not what you remember: reasoning, numbers, reading and judgement. Prepare free here: a study guide, practice questions with an explanation for every answer, and a full mock test.</p>
<div class="btns"><a class="btn red" href="exams/ppsc-pms-mental-ability.html">Take the mock test</a><a class="btn ghost" href="pms-mental-ability-guide.html">Read the study guide</a><a class="btn ghost" href="#parts">Practise by part</a><a class="btn ghost" href="assets/files/pms-syllabus/paper-2-mental-ability-guidebook.pdf" target="_blank" rel="noopener">PPSC’s official guidebook (PDF)</a></div></div></section>
<section class="band"><div class="wrap"><h2>The paper in brief</h2><div class="facts">
<div class="fact"><span>Paper</span><b>Paper II, MCQs</b></div><div class="fact"><span>Marks</span><b>100</b></div>
<div class="fact"><span>To qualify</span><b>33%</b></div><div class="fact"><span>Wrong answers</span><b>Negative marking</b></div>
<div class="fact"><span>Parts</span><b>Four (listed below)</b></div><div class="fact"><span>When</span><b>Phase II, after the GK paper</b></div></div>
<p class="note" style="margin-top:12px">From PPSC’s press release on the revised syllabus (November 2026). PPSC says the 33% qualifying mark and negative marking apply in the forthcoming CCE and may be revised later. It has not yet announced the number of questions, the time allowed, the penalty for each wrong answer or the marks for each part, and it has published no detailed syllabus. The topics below are our preparation plan, not an official syllabus. Phase I, the GK paper, is tentatively on Sunday 10 January 2027; only those who pass it sit the remaining papers.</p></div></section>
<section class="band soft" id="parts"><div class="wrap"><h2>The four parts</h2><div class="grid martgrid">{_part_cards}</div></div></section>
<section class="band"><div class="wrap"><h2>Why prepare Paper II on Justujuu</h2><div class="gkwhy light">
<div><b>An explanation for every answer</b><span>See why the answer is right and the others are not: the working for sums, the rule for series and codes, the line in the passage.</span></div>
<div><b>A study guide first</b><span>Methods, worked examples and common traps for each part, before you practise.</span></div>
<div><b>Practice unit by unit</b><span>Series, coding, syllogisms, percentages, ratios, passages, scheduling, judgement and more.</span></div>
<div><b>A full mock test</b><span>Questions from all four parts, a score with negative marking, and an analysis that shows your weak parts.</span></div>
<div><b>Completely free</b><span>No fees and no sign-up needed to practise; works on your phone.</span></div></div></div></section>
<section class="band soft"><div class="wrap prose"><h2>Negative marking: should you guess?</h2><p>Leave a question blank and you lose nothing; answer it wrongly and you lose part of a mark. So guess only when you can rule out some options. If a wrong answer costs a quarter of a mark, a guess pays off on average once you are more than 20% sure; with a third of a mark, once you are more than 25% sure. PPSC has not yet said how much a wrong answer will cost in this paper, so check the instructions on the day. More in the <a href="pms-mental-ability-guide.html#strategy">study guide</a>.</p></div></section>
{wa_band("Follow the Justujuu WhatsApp channel for PMS updates, Paper II news and new practice material.")}
{yt_band()}'''
    write('pms-mental-ability.html', page('pms-mental-ability.html', 'PMS Mental Ability and Reasoning Test (Paper II): Free Preparation and Mock Test | Justujuu',
          'Prepare free for PPSC PMS Paper II, the new Mental Ability and Reasoning Test: logical, quantitative, verbal and problem-solving MCQs with explanations, a study guide and a mock test with negative marking.', mart_body, 'exams'))

# ---------- CSS 2027 written exam (27 Jan to 7 Feb 2027): date sheet, timetable maker, past questions, plan (css_written_page.py) ----------
import css_written_page as _CWP
_cw_paths = {t['path'] for sj in data for t in sj['topics']} | {'notes/css-pakistan-affairs-notes/recent-constitutional-and-legal-debates-amendments-legislati.html'}
csw_body = _CWP.body(e, tbl, _cw_paths, CSS_COMP, wa_band("Follow the Justujuu WhatsApp channel for CSS updates and admission certificate notices."), yt_band())
write('css-written.html', page('css-written.html', 'CSS 2027 Date Sheet: Written Exam Timetable, Past Questions and Plan | Justujuu',
      'CSS 2027 written exam date sheet, 27 January to 7 February: every compulsory and optional paper with its time, a personal timetable maker, what FPSC asked since 2023, and a free plan.', csw_body, 'css'))

# ---------- International Events corner (source/data/world.json, written by hand from news reports) ----------
WORLD = json.load(open(os.path.join(os.path.dirname(SRC_JSON), 'world.json'), encoding='utf-8'))
def wdate(d):
    import datetime as _dt
    x = _dt.date.fromisoformat(d[:10]); return f'{x.day} {x.strftime("%B %Y")}'
W_ICON = {'World': '🌐', 'Middle East': '🕌', 'Europe': '🌍', 'Pakistan': '🇵🇰', 'Environment': '🌱'}
def w_card(it, root=''):
    return f'<a class="card wcard" href="{root}world/{it["slug"]}.html"><span class="wcat">{e(it["cat"])} · {wdate(it["date"])}</span><h3>{e(it["title"])}</h3><p>{e(it["summary"].split(". ")[0].rstrip("."))}.</p></a>'
w_secs = ''.join(f'<section class="band{" soft" if k % 2 else ""}" id="{slugify(c)}"><div class="wrap"><h2>{W_ICON.get(c, "")} {e(c)}</h2><div class="grid">{"".join(w_card(it) for it in WORLD["items"] if it["cat"] == c)}</div></div></section>'
                 for k, c in enumerate(WORLD['cats']))
w_hub = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › International Events</p>
<h1>International Events</h1><p>The big world issues in the news, explained in plain words: what happened, the background, why it matters for Pakistan and the key terms to remember for PMS, CSS and other tests.</p>
<p class="wupd">Last updated: {wdate(WORLD["updated"])}</p>
<div class="chips" style="margin-top:10px">{''.join(f'<a href="#{slugify(c)}">{W_ICON.get(c, "")} {e(c)}</a>' for c in WORLD['cats'])}</div></div></section>
{w_secs}
<section class="band"><div class="wrap"><h2>Practise current affairs</h2><p class="note">Pakistan's 2026 events as MCQs:</p><div class="chips" style="margin-bottom:14px">{''.join(f'<a href="{TOPIC[(CA, t)][1]["path"]}">{e(t.split(": ", 1)[1])}</a>' for t in GK26_TOPICS.get(CA, []))}</div><div class="btns">{sjl('Current Affairs', 'Current Affairs MCQs')}{sjl('International Organizations', 'International Organizations MCQs')}{sjl('Environment Studies', 'Environment MCQs')}</div>
<p class="notice" style="margin-top:16px">Summaries are written by Justujuu in our own words from international and Pakistani news reports, which are listed on each page. News changes quickly: check the date on each item.</p></div></section>
{wa_band("Follow the Justujuu WhatsApp channel for world news updates, new jobs and exam announcements.")}
{yt_band()}"""
w_hub = w_hub.replace('<a href="mcqs/', '<a class="btn ghost" href="mcqs/')
write('international-events.html', page('international-events.html', 'International Events: World News Explained for CSS and PMS | Justujuu',
      'Latest international events explained in plain words: the Iran war and Strait of Hormuz, Russia-Ukraine, the Houthis and Red Sea, Gaza, Pakistan-Afghanistan, Pakistan-India, IMF, COP31 and smog.', w_hub, 'world'))
for it in WORLD['items']:
    others = [x for x in WORLD['items'] if x['slug'] != it['slug']]
    body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../index.html">Home</a> › <a href="../international-events.html">International Events</a> › {e(it["cat"])}</p>
<h1>{e(it["title"])}</h1><p class="wupd">{e(it["cat"])} · updated {wdate(it["date"])}</p></div></section>
<section class="band"><div class="wrap prose" style="max-width:900px">
<div class="wsum"><h2>In short</h2><p>{e(it["summary"])}</p></div>
<h2>Latest news</h2><ul class="wnews">{"".join(f'<li><b>{e(d)}</b> {e(t)}</li>' for d, t in it["news"])}</ul>
<h2>Background</h2>{ol([e(x) for x in it["background"]])}
<h2>Why it matters for Pakistan</h2><p>{e(it["pakistan"])}</p>
<h2>Key terms for the exam</h2>{ol([e(x) for x in it["terms"]])}
<h3>Sources</h3><ul class="wsrc">{"".join(f'<li><a href="{e(u)}" target="_blank" rel="noopener">{e(n)}</a></li>' for n, u in it["sources"])}</ul>
<p class="note">Written by Justujuu in our own words from the reports above.</p></div></section>
<section class="band soft"><div class="wrap"><h2>More international events</h2><div class="grid">{"".join(w_card(x, "../") for x in others[:6])}</div><div class="btns" style="margin-top:14px"><a class="btn" href="../international-events.html">All international events</a></div></div></section>
{wa_band("Follow the Justujuu WhatsApp channel for world news updates, new jobs and exam announcements.")}
{yt_band()}"""
    write(f'world/{it["slug"]}.html', page(f'world/{it["slug"]}.html', f'{it["title"]}: Latest News and Summary | Justujuu International Events', it['summary'][:155], body, 'world'))

# ---------- about, privacy, 404 ----------
write('about.html', page('about.html', 'About Justujuu', 'About Justujuu, the free MCQ practice website of the Justujuu YouTube channel.',
  f'''<section class="band pagehead"><div class="wrap"><h1>About Justujuu</h1><p><span lang="ur" style="font-family:'Noto Nastaliq Urdu',serif">جستجو</span> means "the search" or "the quest". It is the companion website of the Justujuu YouTube channel.</p></div></section>
<section class="band"><div class="wrap prose"><h2>Our mission: a completely free educational and professional resource</h2><p>Good preparation should not depend on money. Every MCQ, study note, mock test and video on Justujuu and our YouTube channel is free, and always will be.</p><h2>What we do</h2><p>Justujuu gives students preparing for CSS, PMS, PPSC, FPSC and other competitive exams a free place to practise. Every MCQ has its answer, every topic can be taken as a timed test, and students with a free account can save their results and track their progress.</p>
<h2>What's coming</h2><p>We will keep adding more MCQs, exam guides, job and scholarship updates, e-magazines and e-books.</p>
<h2>How we check content</h2><p>Our sources, checks, corrections policy and use of AI are set out on <a href="editorial-policy.html">How we check content</a>.</p><h2>Contact</h2><p>For questions or suggestions, use the <a href="feedback.html">Feedback page</a> or message us through our YouTube channel. To report a wrong answer, use “Report a mistake” under the question.</p><a class="btn red" href="{YT}" target="_blank" rel="noopener">Justujuu on YouTube</a></div></section>''', 'about'))
# ---------- Editorial policy, corrections, contributors and use of AI (owner, 24 Dec 2026, item 16) ----------
write('editorial-policy.html', page('editorial-policy.html', 'How We Check Content: Editorial Policy, Corrections and Use of AI | Justujuu',
  'Who prepares Justujuu notes and MCQs, the sources we use, how answers are checked, how to report a mistake, and how AI tools are used.',
  f'''<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="about.html">About</a> › How we check content</p>
<h1>How we check content</h1><p>Our editorial policy, how we correct mistakes, who prepares the material and how we use AI tools. Justujuu is free, independent and not connected with FPSC, PPSC or any other commission.</p>
<nav class="chips" aria-label="On this page"><a href="#who">Who prepares it</a><a href="#sources">Sources</a><a href="#checks">How it is checked</a><a href="#dates">Dates on pages</a><a href="#corrections">Corrections</a><a href="#ai">Use of AI</a><a href="#independence">Independence</a></nav></div></section>
<section class="band"><div class="wrap prose" style="max-width:900px">
<h2 id="who">Who prepares the material</h2>
<p>The Justujuu team prepares everything on the site, led by the founder of the <a href="{YT}" target="_blank" rel="noopener">JUSTUJU جستجو YouTube channel</a>. Most notes and question banks begin as study material that the founder prepares or selects for each paper; the team then checks it, explains it and arranges it by the official syllabus.</p>
<p><b>Contributors.</b> Teachers, officers and subject specialists are welcome to send material or to review a subject. Write to us through the <a href="feedback.html">Feedback page</a>. When we use someone's material we credit them, with their permission, on the subject's page.</p>
<h2 id="sources">Sources we rely on</h2>
<ul><li>The official syllabus, scheme and past papers of FPSC, PPSC and the other commissions, linked from each paper's page.</li>
<li>The text of the law itself: the Constitution of Pakistan, the codes and acts, and reported judgments for case law.</li>
<li>Official figures: the Pakistan Economic Survey, the Pakistan Bureau of Statistics (Census 2023, labour force and household surveys), the State Bank of Pakistan, the Finance Division and the budget documents.</li>
<li>International bodies (the United Nations and its agencies, the IMF, the World Bank, WEF and similar) for their own reports and rankings.</li>
<li>Established news organisations for recent events, preferring two reports that agree.</li></ul>
<p>Where a question or a note rests on a particular source, the source is given under the answer as “Reference”, or at the end of the notes.</p>
<h2 id="checks">How material is checked before it goes live</h2>
<ul><li><b>Answer keys.</b> Every key is checked against its option text and against a source. Where a widely shared key is wrong, our answer follows the law or the official figure and the explanation says why.</li>
<li><b>Dated facts.</b> Figures, office holders and events that change are checked against current sources on the day they are added, and again in a weekly review of current affairs.</li>
<li><b>Automatic checks on every update.</b> Before the site is published, a script stops or flags: a question repeated within a subject, two options that are the same, an answer that is not among the options, a question without an explanation, a link that leads nowhere, a figure that disagrees with the central list of key facts, the name of another preparation website, and closing dates that have passed.</li>
<li><b>Fair options.</b> We remove answer patterns that let a student guess without knowing: the right answer is spread evenly across A to D, “None of these” is right in about a quarter of the questions that offer it, and options are shuffled in every test. We keep rewriting questions whose right answer stands out by its length.</li>
<li><b>Past papers.</b> Past-paper questions are typed again from public or recalled copies. They are not official keys; each carries its paper and year.</li></ul>
<h2 id="dates">What the dates on a page mean</h2>
<p>Each topic and notes page shows <b>Last updated</b>: the day its questions or notes last changed. Where a subject's answer keys and dated facts were checked against sources in a full review, the page also shows the date of that check.</p>
<h2 id="corrections">Corrections policy</h2>
<p>Every question has a short ID (for example JJ-1A2B3C4D5E6) and a <b>Report a mistake</b> button; every notes page has <b>Report an error in these notes</b>. Reports reach the team directly. We check each one against a source; if the report is right we correct the question or note everywhere it appears, and the page's “Last updated” date changes. If the report is not right, the question stays as it is. You can also write to us on the <a href="feedback.html">Feedback page</a>.</p>
<h2 id="ai">How we use AI</h2>
<p>We use AI tools (Anthropic's Claude) to help a small team keep a large site accurate. They help us:</p>
<ul><li>write explanations for answers and additional practice questions on the official syllabus;</li>
<li>check answer keys and look up current figures in the sources listed above;</li>
<li>convert and format study notes, and find repeated, ambiguous or lopsided questions.</li></ul>
<p>The founder decides what is published, and facts that can change are checked against current sources, not taken from an AI's memory. The <a href="english/essay-examiner.html">Essay examiner</a> gives feedback written by AI and says so on the page. AI tools can make mistakes, as people can; please report anything that looks wrong.</p>
<h2 id="independence">Independence</h2>
<p>Justujuu is not part of, and does not speak for, FPSC, PPSC, KPPSC, SPSC, BPSC, NTS, ETC/HEC or any court or government office. Exam dates and rules on this site are taken from their notices, which you should always confirm on the commission's own website. Everything here is free.</p>
</div></section>''', 'about'))
write('privacy.html', page('privacy.html', 'Privacy Policy | Justujuu', 'How Justujuu handles your account and test data.',
  f'''<section class="band pagehead"><div class="wrap"><h1>Privacy policy</h1><p>Last updated: December {YEAR}</p></div></section>
<section class="band"><div class="wrap prose">
<h2>What we collect</h2><p>You can practise MCQs and take tests without an account. If you create an account, we store your name, email address, your test results (score, topic, date and time taken) and, if you use the CSS English module, your exercise scores, essay and precis marks and the mistakes you choose to save. If you sign in with Google, we receive your name and email from Google.</p>
<h2>How we use it</h2><p>Only to run your account and show your results and progress. We do not sell your personal information.</p>
<h2>Where it is stored</h2><p>Accounts and results are stored with Google Firebase, which keeps the data secure. Only you can read your results.</p>
<h2>Visitor statistics</h2><p>We use Google Analytics to count visits and see which pages are most useful (for example, which pages are opened, from which country or city, and on what kind of device). Google Analytics uses cookies; it does not tell us who you are. You can block it with your browser\'s privacy settings or Google\'s opt-out add-on.</p>
<h2>Ask Justujuu</h2><p>When you ask a question, it is kept private until the Justujuu team checks it; your question, the first name you give and our answer are then shown on the site. If you tick “Email me when my question is answered”, the address you signed in with is kept with the question (never shown on the site) and used once, to tell you that the answer is ready. The email is sent through Brevo, an email service. We send nothing else to that address.</p>
<h2>Justujuu Community</h2><p>You need an account to post. Other people see only the username you choose, never your name or email. What you send stays private to you and the Justujuu team until a moderator approves it; approved posts are public and can appear in Google. We keep who sent each post, the moderation decision and the text before each edit, so that disputes can be settled. If you ask for emails, your sign-in address is kept with the post or the discussion you follow; the team can see it, other students cannot. You can ask to edit or withdraw a post on <b>My discussions</b>. If you delete your account, posts still waiting, follows and notifications are deleted; published posts stay under your username unless you withdraw them first or ask us to remove them.</p>
<h2>Essay examiner</h2><p>When the Essay examiner is switched on and you ask for feedback, the text you submit (your essay, outline, precis or answer) is sent through our server to an artificial-intelligence service run by Anthropic, which writes the feedback. Our server passes the text on and does not keep a copy. Anthropic processes it under its own privacy terms and may keep it for a limited period for safety checks. The marks and feedback are then saved with your progress, in your browser or in your account. Do not put your name, roll number, phone number or other personal details in an essay.</p>
<h2>Saved in your browser</h2><p>Saved questions, your mistakes list, the daily challenge streak and, until you make an account, your results are kept only in your own browser. Clearing your browser data removes them.</p>
<h2>Cookies and advertising</h2><p>The site uses your browser's storage to keep you logged in. If we show advertisements in the future, ad providers such as Google may use cookies to show relevant ads, and this policy will be updated.</p>
<h2>Reports of mistakes</h2><p>When you use “Report a mistake” or “Report an error in these notes”, the question or page, the problem you describe and the name you give (if any) are sent to two places at once, so that a report is not lost: our Firebase database and Netlify Forms (our web host). Both copies carry the same question ID. The team reads them to correct the site; reports are not published, and we delete them from both places once they are dealt with or after twelve months, whichever comes first. Do not put personal details in a report.</p>
<h2>Searching the site</h2><p>Your search words stay in your browser and in the page address. Visitor statistics receive only the kind of search (one word, several words or a question ID) and the number of results, never the words you typed.</p>
<h2>Deleting your data and other requests</h2><p>To delete your account and everything saved in it, log in and use <b>Delete my account</b> on <a href="account.html">My results</a>. To ask what we hold about you or for any other privacy request, use the <a href="feedback.html#private">Feedback page</a> and choose <b>Privacy or account request</b>: those messages go privately to the site owner and are never published, whatever else the form offers. Give the email address of your account so that we can find it. You can also reach us through our <a href="{YT}" target="_blank" rel="noopener">YouTube channel</a>.</p></div></section>''', 'about'))
write('404.html', page('404.html', 'Page not found | Justujuu', 'Page not found.',
  '<section class="band pagehead"><div class="wrap"><h1>Page not found</h1><p>This page does not exist. Try the MCQs list or search.</p><div class="btns"><a class="btn red" href="/mcqs">All MCQs</a><a class="btn ghost" href="/search">Search</a></div></div></section>'))

# ---------- assets ----------
shutil.copy(os.path.join(SRC, 'style.css'), os.path.join(PUB, 'assets', 'style.css'))
shutil.copy(os.path.join(SRC, 'app.js'), os.path.join(PUB, 'assets', 'app.js'))
shutil.copy(os.path.join(SRC, 'revise.js'), os.path.join(PUB, 'assets', 'revise.js'))
if os.path.exists(os.path.join(SRC, 'english.js')): shutil.copy(os.path.join(SRC, 'english.js'), os.path.join(PUB, 'assets', 'english.js'))
if os.path.exists(os.path.join(SRC, 'mdcat.js')): shutil.copy(os.path.join(SRC, 'mdcat.js'), os.path.join(PUB, 'assets', 'mdcat.js'))
if os.path.exists(os.path.join(SRC, 'gre.js')): shutil.copy(os.path.join(SRC, 'gre.js'), os.path.join(PUB, 'assets', 'gre.js'))
for _f in ('community-lib.js', 'community.js', 'community-desk.js'): shutil.copy(os.path.join(SRC, _f), os.path.join(PUB, 'assets', _f))
if os.path.exists(os.path.join(SRC, 'og.png')): shutil.copy(os.path.join(SRC, 'og.png'), os.path.join(PUB, 'assets', 'og.png'))   # share image for WhatsApp and Facebook
if os.path.isdir(os.path.join(SRC, 'img')): shutil.copytree(os.path.join(SRC, 'img'), os.path.join(PUB, 'assets', 'img'))
if os.path.isdir(os.path.join(SRC, 'files')): shutil.copytree(os.path.join(SRC, 'files'), os.path.join(PUB, 'assets', 'files'))
open(os.path.join(PUB, 'assets', 'favicon.svg'), 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 34 34"><rect width="34" height="34" rx="8" fill="#141a3e"/>' + LOGO.split('aria-hidden="true">')[1])
_fc = os.path.join(SRC, 'firebase-config.js')
if os.path.exists(_fc): shutil.copy(_fc, os.path.join(PUB, 'assets', 'firebase-config.js'))
else: open(os.path.join(PUB, 'assets', 'firebase-config.js'), 'w').write('''/* Paste your Firebase web app config here (Firebase console > Project settings > Your apps).
   While apiKey is empty, the site runs in preview mode and saves accounts in the visitor's browser only. */
window.FIREBASE_CONFIG = {
  apiKey: "",
  authDomain: "",
  projectId: "",
  storageBucket: "",
  messagingSenderId: "",
  appId: ""
};
''')
# ---------- Installable app (PWA): icons, manifest, service worker, app.html, offline.html ----------
# The same site installs on a phone as an app (Android: "Install"; iPhone: Share > Add to Home Screen).
# The service worker (public/sw.js, from assets/sw.template.js) keeps every page a student opens, plus the PMS GK
# pack they choose to save, so practice works without internet. A Google Play version (Trusted Web Activity) wraps this app.
if os.path.isdir(os.path.join(SRC, 'promo')): shutil.copytree(os.path.join(SRC, 'promo'), os.path.join(PUB, 'assets', 'promo'), dirs_exist_ok=True)
if os.path.isdir(os.path.join(SRC, 'icons')): shutil.copytree(os.path.join(SRC, 'icons'), os.path.join(PUB, 'assets', 'icons'), dirs_exist_ok=True)
APP_START = 'start.html'           # owner (8 Dec): the app opens on an icons-only home screen; PMS GK is its first, biggest icon
_ic = lambda: [{'src': '/assets/icons/icon-192.png', 'sizes': '192x192', 'type': 'image/png'}]
open(os.path.join(PUB, 'manifest.webmanifest'), 'w', encoding='utf-8').write(json.dumps({
  'id': '/', 'name': 'Justujuu: PMS, CSS and PPSC MCQs', 'short_name': 'Justujuu',
  'description': 'Free MCQs, notes and mock tests for PMS, CSS, PPSC and other exams in Pakistan. Works offline.',
  'start_url': '/' + APP_START + '?source=app', 'scope': '/', 'display': 'standalone', 'orientation': 'portrait',
  'background_color': '#ffffff', 'theme_color': '#ffffff', 'lang': 'en', 'dir': 'ltr', 'categories': ['education'],
  'icons': [{'src': '/assets/icons/icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
            {'src': '/assets/icons/icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
            {'src': '/assets/icons/maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}],
  'shortcuts': [{'name': 'Daily challenge and revision', 'short_name': 'Revise', 'url': '/revision.html?source=app', 'icons': _ic()},
                {'name': 'PMS GK mock test', 'short_name': 'GK mock', 'url': '/exams/ppsc-pms-general-knowledge.html?source=app', 'icons': _ic()},
                {'name': 'Search MCQs', 'short_name': 'Search', 'url': '/search.html?source=app', 'icons': _ic()},
                {'name': 'Justujuu home', 'short_name': 'Home', 'url': '/index.html?source=app', 'icons': _ic()}],
}, ensure_ascii=False, indent=1))
_now = _dt.datetime.now()
# ======================================================================
# Exam corners (owner, 13 Dec 2026): the site is sorted by exam type.
#   PMS (permanent: Punjab now, other provinces to follow) · CSS (annual) · CSS English (its own corner)
#   Job tests: every other recruitment test, in two corners that switch by date: "Applications open" and
#   "Applications closed: prepare for the test" · LAW-GAT and LAT (with HAT): HEC tests, kept apart.
# Each dated card comes from UPCOMING (its 'cat'); app.js picks the current stage, so the corners stay right
# between builds. Pages: pms.html, css-corner.html, job-tests.html, hec-tests.html, exams.html (all mocks), index.html.
# ======================================================================
UPC = {c: [u for u in UPCOMING if u['cat'] == c] for c in ('pms', 'css', 'jobs', 'hec')}
_phs = lambda ph: '|'.join(f'{d}~{m}' for d, m in ph)
def phase_text(ph, cls='xs'):
    """A line that always shows the current stage of a list of (date, message)."""
    cur = next((m for d, m in ph if d >= _dt.date.today().isoformat()), ph[-1][1])
    return f'<span class="{cls}" data-phase-text data-phases="{e(_phs(ph))}">{e(cur)}</span>'
DOOR_PH = {
 'pms': [('2027-01-10', 'GK paper (Phase I): Sunday 10 January 2027 (tentative)'), ('2027-12-31', 'Phase II papers: dates to be announced by PPSC')],
 'css': [('2027-01-27', 'CSS 2027 written exam from 27 January'), ('2027-02-07', 'CSS 2027 written exam in progress'), ('2027-12-31', "CSS 2028: watch for FPSC's notice")],
 'law': [('2026-12-28', 'LAT: apply by 28 December; test Sunday 31 January 2027 (tentative)'), ('2027-01-31', 'LAT on Sunday 31 January 2027 (tentative)'), ('2027-03-01', 'LAW-GAT: apply by 1 March; test Sunday 28 March 2027 (tentative)'), ('2027-03-28', 'LAW-GAT on Sunday 28 March 2027 (tentative)'), ('2027-12-31', 'LAW-GAT and LAT 2027: dates in the ETC calendar')],
 'hec': [('2026-12-28', 'LAT: apply by 28 December; test 31 January 2027 (tentative)'), ('2027-01-15', 'HAT: apply by 15 January; test 7 February 2027 (tentative)'), ('2027-02-07', 'HAT on Sunday 7 February 2027 (tentative)'), ('2027-03-01', 'LAW-GAT: apply by 1 March; test 28 March 2027 (tentative)'), ('2027-12-31', 'LAT, LAW-GAT and HAT 2027: dates in the ETC calendar')],
}
_JOBCLOSE = [[d for d, m in u['phases'] if m.startswith('Last date')][-1] for u in UPC['jobs'] if u['phases'][0][1].startswith('Last date')]
_JOBN = sum(1 for u in UPC['jobs'] if _applying(u))
def _jobs_line(n): return f'{n} job{"s" if n != 1 else ""} open for applications' if n else 'Prepare for upcoming job tests'
def xdoor(cls, href, ic, name, line, stat):
    return f'<a class="xdoor {cls}" href="{href}"><span class="ic" aria-hidden="true">{ic}</span><b>{name}</b><span class="xl">{line}</span>{stat}</a>'
# The six main categories (owner's directions, 23 Dec 2026, item 2), in this order.
DOORS = ''.join([
 xdoor('x-css', 'css-corner.html', '🎓', 'CSS', 'FPSC, every year: the six compulsory papers and the optional subjects.', phase_text(DOOR_PH['css'])),
 xdoor('x-pms', 'pms.html', '🏛️', 'PMS', 'PMS Punjab, paper by paper, and KP PMS. Other provinces will follow.', phase_text(DOOR_PH['pms'])),
 xdoor('x-job', 'job-tests.html', '💼', 'Other exams and job tests', 'PPSC, FPSC, KPPSC, SPSC, BPSC, NTS, ETC and HAT.', f'<span class="xs" data-jobcount="{"|".join(_JOBCLOSE)}">{_jobs_line(_JOBN)}</span>'),
 xdoor('x-law', 'law.html', '⚖️', 'Law and Judiciary', 'Civil Judge, AD&SJ and prosecutor exams, LAW-GAT, LAT and legal jobs.', phase_text(DOOR_PH['law'])),
 xdoor('x-eng', 'english.html', '✍️', 'English learning', 'From your first sentence to CSS Essay and Precis, with help in Urdu.', '<span class="xs">Start from zero, or take the diagnostic test</span>'),
 xdoor('x-gk', 'gk-current-affairs.html', '🌍', 'GK and Current Affairs', 'PMS GK, current affairs, world events and Pakistan’s economy.', f'<span class="xs">World events updated {wdate(WORLD["updated"])}</span>'),
])
def mini_card(u):
    pin = ' data-pin="1"' if u.get('pin') else ''
    return (f'<article class="up kd{" pin" if u.get("pin") else ""}" data-phases="{e(_phs(u["phases"]))}"{pin}><div class="up-top"><span class="org">{e(u["org"])}</span><span class="left" hidden></span></div>'
            f'<h3><a href="{u["links"][0][0]}">{"<span class=\"newtag\">New</span> " if u.get("new") else ""}{e(u["title"])}</a></h3><p class="up-when">{e(_cur_phase(u)[1] or u["phases"][-1][1])}</p></article>')
def _kd_key(u):
    """Date of the current stage (the same order app.js uses): nearest first; stages still to be announced go last."""
    i, m = _cur_phase(u)
    return u['phases'][i][0] if not re.search(r'announced|progress', m, re.I) else '9999'
_KD = sorted((u for u in UPCOMING if _cur_phase(u)[0] is not None), key=_kd_key)
KEYDATES = (f'<div class="board keydates" data-upboard="home" data-limit="5"><div class="board-head"><h2>Key dates</h2><a href="exam-calendar.html">Full exam calendar ›</a></div>'
            + ''.join(mini_card(u) for u in _KD) + '<p class="board-note">Nearest first. Dates from official announcements: always confirm on the commission\'s website.</p></div>')
DATE_NOTE = '<p class="note" style="margin-top:14px">Dates are taken from official announcements. Always confirm them, and apply, on the commission\'s own website.</p>'

# ---------- Home page ----------
_chips = ''.join(f'<a href="mcqs/{s["slug"]}.html">{e(s["name"])}</a>' for s in data)
home = f"""<section class="band pmsband pmsmini" id="pms"><div class="wrap"><p class="kicker">PMS GK paper · Sunday 10 January 2027 (tentative) · <span data-countdown="2027-01-10">soon</span></p>
<h2>PMS starts with General Knowledge. Pass it to reach the other papers.</h2>
<p class="note">PPSC's notice of 4 December: Phase I is a 100-MCQ General Knowledge paper; only those who pass it sit Phase II, the other ten papers.</p>
<div class="btns"><a class="btn red" href="pms-gk.html">Daily plan to 10 January</a><a class="btn ghost onDark" href="exams/ppsc-pms-general-knowledge.html">Take a GK mock</a><a class="btn ghost onDark" href="pms.html">All PMS papers ›</a></div></div></section>
<section class="band hero"><div class="wrap">
<div><h1>Choose your exam</h1>
<p class="lead">MCQs, notes, past papers and mock tests, sorted by exam. Every test ends with a topic-wise analysis. No fees, ever.</p>
<div class="xdoors">{DOORS}</div>
<div class="grehero" role="region" aria-label="GRE preparation"><span class="ic" aria-hidden="true">🌐</span><div class="t"><b>New: complete GRE preparation, free</b><span>A diagnostic test, every question format, a full adaptive simulator with ten mock tests, a writing studio and study plans.</span></div><div class="b"><a class="btn red" href="gre/diagnostic.html">Free diagnostic</a><a class="btn ghost" href="gre.html">GRE course</a></div></div>
<div class="grehero mdhero" role="region" aria-label="MDCAT preparation"><span class="ic" aria-hidden="true">🩺</span><div class="t"><b>New: complete MDCAT preparation, free</b><span>Notes on every PMDC unit with Urdu help, past papers of all provinces, sample papers, full mocks and a study plan. Start from zero.</span></div><div class="b"><a class="btn red" href="mdcat.html">Start MDCAT</a><a class="btn ghost" href="mdcat/past-papers.html">Past papers</a></div></div>
<div class="grehero govhero" role="region" aria-label="Government jobs"><span class="ic" aria-hidden="true">🏛️</span><div class="t"><b>New: Government jobs board</b><span>Jobs announced by federal and provincial departments, with last dates, eligibility and official links. Jobs we prepare for are marked.</span></div><div class="b"><a class="btn red" href="govt-jobs.html">See government jobs</a></div></div>
<div class="askhero slim" role="region" aria-label="Ask Justujuu"><span class="ic" aria-hidden="true">🙋</span>
<div class="t"><b>Ask Justujuu</b><span>Ask about any exam, your preparation or your career. The team answers on the site.</span><span class="ur" lang="ur" dir="rtl">{ASK_UR}</span></div>
<div class="b"><a class="btn red" href="ask.html">Ask a question</a><a class="btn ghost" href="ask.html#qaall">Read answers</a></div></div>
<div class="askhero slim" data-cf hidden role="region" aria-label="Justujuu Community"><span class="ic" aria-hidden="true">💬</span><div class="t"><b>Justujuu Community</b><span>Discuss MCQs, share exam experience and learn from other students. Every post is checked before it appears.</span></div><div class="b"><a class="btn red" href="/community">Open the community</a></div></div>
<p class="motto">A completely free educational and professional resource<span lang="ur">تعلیم اور پیشہ ورانہ رہنمائی، سب کے لیے مفت</span></p></div>
{KEYDATES}
</div></section>
<section class="band soft" id="start"><div class="wrap"><h2>Practise every day</h2>
<div class="doors">
<a class="door red" href="revision.html#daily"><span class="ic">🔥</span><b>Daily challenge</b><span>10 PMS GK questions, the same for everyone today.</span><span class="xs streak" data-streak hidden>🔥 <b></b>-day streak</span></a>
<a class="door" href="revision.html#due"><span class="ic">📌</span><b>My revision</b><span>Questions you got wrong come back after 1, 3, 7 and 14 days, with your saved questions.</span></a>
<a class="door" href="mcqs.html"><span class="ic">✍️</span><b>Practise MCQs</b><span>Subject by subject and topic by topic. Tap an answer to check it.</span></a>
<a class="door" href="exams.html"><span class="ic">⏱️</span><b>Take a mock test</b><span>Every mock test and MCQ practice, sorted by exam.</span></a>
</div></div></section>
<section class="band"><div class="wrap"><h2>More ways to study</h2>
<div class="tiles">
<a class="tile t-eng" href="notes.html"><b>Study notes</b><span>Notes for most topics, by subject</span></a>
<a class="tile t-econ" href="pakistan-economy-statistics.html"><b>📊 Economy in numbers <span class="new">NEW</span></b><span>Pakistan’s key figures, 2025-26</span></a>
<a class="tile t-past" href="past-papers.html"><b>Past papers</b><span>PMS GK 2005–2026 and CSS papers</span></a>
<a class="tile t-sc" href="skills.html"><b>Practise by skill</b><span>One skill, such as analogies, across all subjects</span></a>
<a class="tile t-world" href="exam-calendar.html"><b>📅 Exam calendar</b><span>Every last date and test date</span></a>
<a class="tile t-app" href="app.html"><b>📲 Get the Justujuu app</b><span>Install on your phone · practise offline</span></a>
</div>
<details class="more" style="margin-top:22px"><summary><b>All subjects</b></summary><div class="chips" style="margin-top:12px">{_chips}</div></details></div></section>
{wa_band()}
{yt_band()}"""
write('index.html', page('index.html', 'Justujuu: Free MCQs for PPSC, PMS and CSS with Answers',
      'Free preparation for PMS, CSS, CSS English, PPSC and other job tests, LAW-GAT and LAT: MCQs with answers, study notes, past papers and mock tests.',
      home, 'home', head_extra='<script type="application/ld+json">' + jsonblob({"@context": "https://schema.org", "@type": "WebSite", "name": "Justujuu", "url": DOMAIN + "/", "sameAs": [YT]}) + '</script>'))

def _corner_head(crumb, h1, intro, btns, stat=''):
    return (f'<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › {crumb}</p><h1>{h1}</h1><p>{intro}</p>'
            + (f'<p class="xstat">{stat}</p>' if stat else '') + f'<div class="btns">{btns}</div></div></section>')
def _pcard(title, desc, items, cls='card pcard'):
    return f'<div class="{cls}"><h3>{title}</h3><p>{desc}</p><div class="chips">{"".join(items)}</div></div>'
_a = lambda h, t: f'<a href="{h}">{t}</a>'

# ---------- MDCAT corner (owner, 29 Dec 2026): hub, guide, study plans, diagnostic, past papers, sample papers ----------
if MDCAT:
    import mdcat_pages
    mdcat_pages.build(globals())

# ---------- PMS corner ----------
_pms_rows = [[f'<b>{r}</b>', t, ty, pr.replace('href="#gk">GK syllabus below', 'href="pms-syllabus.html#gk">GK syllabus')] for r, t, ty, pr in PMS_PAPERS]
_pms_rows[-1][1] = 'One optional subject (see the <a href="pms-syllabus.html#optional">list of optional subjects</a>)'
_other_pms = UPC['pms'][1:] if UPC['pms'] and UPC['pms'][0]['org'] == 'PPSC' else [u for u in UPC['pms'] if u['org'] != 'PPSC']
pms_body = _corner_head('PMS', 'PMS: Provincial Management Service',
    'PMS officers (BS-17) are chosen by each province through its public service commission, in a Combined Competitive Examination (CCE). Justujuu prepares you paper by paper, starting with PMS Punjab. Other provinces will be added here.',
    '<a class="btn red" href="#punjab">PMS Punjab</a><a class="btn ghost" href="#papers">All eleven papers</a><a class="btn ghost" href="#provinces">Other provinces</a>') + f"""
<section class="band pmsband" id="punjab"><div class="wrap"><p class="kicker">Phase I · General Knowledge · Sunday 10 January 2027 (tentative) · <span data-countdown="2027-01-10">soon</span></p>
<h2>PMS Punjab: PPSC Combined Competitive Exam 2026</h2>
<p class="note">48 BS-17 posts, Advertisement 12/2026. PPSC's notice of 4 December: Phase I is the 100-MCQ General Knowledge paper; only those who pass it sit Phase II, the other ten papers. Start with GK.</p>
<div class="grid pmsgrid">
<a class="card pmsmain" href="exams/ppsc-pms-general-knowledge.html"><h3>General Knowledge mock test</h3><p>100 MCQs across all sections (a) to (k), ending with a section-wise analysis.</p><span class="go">Start the GK mock ›</span></a>
<a class="card" href="pms-gk.html"><h3>GK guide and daily plan</h3><p>What past papers asked, real questions, and what to do each day to 10 January.</p></a>
<a class="card" href="notes.html"><h3>GK study notes</h3><p>Fact-packed notes for every General Knowledge topic.</p></a>
<a class="card" href="past-papers.html#pms"><h3>PMS GK past papers</h3><p>Questions from real PMS papers, 2005 to 2026.</p></a>
<a class="card" href="revision.html#daily"><h3>Daily challenge</h3><p>10 GK questions every day, the same for everyone.</p></a>
<a class="card" href="pms-gk.html#offline"><h3>Save GK for offline</h3><p>Keep the GK notes and mocks on your phone.</p></a>
</div></div></section>
<section class="band" id="papers"><div class="wrap prose" style="max-width:1100px"><h2>All eleven papers, and where to prepare each</h2>
<p class="note">Phase II (Papers II to XI) is for candidates who pass the GK paper. Papers VI to X have 25 MCQs and 75 marks of written answers. <a href="pms-syllabus.html">Full PMS syllabus and PPSC's own syllabus files</a>.</p>
{tbl(['Paper', 'Subject', 'Type', 'Prepare on Justujuu'], _pms_rows)}</div></section>
<section class="band soft" id="provinces"><div class="wrap"><h2>PMS in other provinces</h2>
<p class="note">Each province holds its own PMS. Most of the General Knowledge, Current Affairs, Pakistan Affairs, Islamic Studies and English material on Justujuu fits all of them.</p>
<div class="jobgrid" data-upboard="pms">{''.join(up_card(u) for u in _other_pms)}</div>
<div class="grid" style="margin-top:16px">
{_pcard('Sindh: SPSC CCE', 'Preparation for the Sindh PMS will be added here.', [_a('mcqs/current-affairs.html', 'Current Affairs'), _a('pakistan-affairs.html', 'Pakistan Affairs'), _a('islamic-studies-css-pms.html', 'Islamic Studies')])}
{_pcard('Balochistan: BPSC CCE', 'Preparation for the Balochistan PMS will be added here.', [_a('mcqs/current-affairs.html', 'Current Affairs'), _a('pakistan-affairs.html', 'Pakistan Affairs'), _a('english-precis-composition.html', 'English')])}
</div>{DATE_NOTE}</div></section>
{wa_band()}
{yt_band()}"""
pms_body = _with_econ(pms_body, after=2)
write('pms.html', page('pms.html', 'PMS Preparation: PPSC CCE 2026 Paper by Paper, and Other Provinces | Justujuu',
      'PMS preparation corner: PMS Punjab (PPSC CCE 2026) paper by paper, the GK paper on 10 January 2027 (tentative), and PMS in other provinces.', pms_body, 'pms'))

# ---------- CSS corner ----------
_cc = []
_cc.append(_pcard('1. English Essay <span class="mk">100</span>', 'One essay on a chosen topic, written in three hours. 40 marks to pass. Learn it level by level.', [_a('english/essay-corner.html', 'Essay corner'), _a('english/essay-examiner.html', 'Essay examiner'), _a('english/essay-rubric.html', 'How essays are marked')]))
_cc.append(_pcard('2. English (Precis and Composition) <span class="mk">100</span>', '20 MCQs and 80 marks of precis, comprehension, grammar and composition.', [_a('english/precis-corner.html', 'Precis corner')] + ([_a('english-precis-composition.html', 'Notes and MCQs'), _a('exams/css-english-precis-composition.html', 'MCQ practice')] if EPC else [])))
if GSA: _cc.append(_pcard('3. General Science and Ability <span class="mk">100</span>', 'General Science 60 and General Ability 40: 20 MCQs and written answers.', [_a('general-science-ability.html', 'Notes and MCQs'), _a('exams/css-general-science-ability.html', 'MCQ practice')]))
_cc.append(_pcard('4. Current Affairs <span class="mk">100</span>', "Pakistan's domestic and external affairs, and global issues.", ([_a('css-current-affairs.html', 'Notes and MCQs'), _a('exams/css-current-affairs.html', 'MCQ practice')] if CSCA else [_a('mcqs/current-affairs.html', 'Current Affairs MCQs')]) + [_a('css-syllabus.html#ca', 'Syllabus, head by head'), _a('international-events.html', 'International Events')]))
if PAF: _cc.append(_pcard('5. Pakistan Affairs <span class="mk">100</span>', "All 28 FPSC topics, from the ideology of Pakistan to today's challenges.", [_a('pakistan-affairs.html', 'Notes and MCQs'), _a('exams/css-pakistan-affairs.html', 'MCQ practice'), _a('css-syllabus.html#pa', 'Syllabus, topic by topic')]))
if ISL: _cc.append(_pcard('6. Islamic Studies <span class="mk">100</span>', 'Or Comparative Study of Major Religions for non-Muslim candidates. 40 marks to pass.', ([_a('islamic-studies-css.html', 'Notes and MCQs (CSS)')] if ISLC else []) + [_a('exams/css-islamic-studies.html', 'MCQ practice'), _a('islamic-studies-css-pms.html', 'Combined CSS and PMS notes')]))
_oc = []
if POLSCI: _oc.append(_pcard('Political Science <span class="mk">Group I · 200</span>', 'Two papers: political thought, systems and Pakistan.', [_a('political-science.html', 'Notes and MCQs'), _a('exams/css-political-science-paper-1.html', 'Paper I practice'), _a('exams/css-political-science-paper-2.html', 'Paper II practice')]))
if IR: _oc.append(_pcard('International Relations <span class="mk">Group I · 200</span>', 'Two papers: theory and history, then today\'s issues.', [_a('international-relations.html', 'Notes and MCQs'), _a('exams/css-international-relations-paper-1.html', 'Paper I practice'), _a('exams/css-international-relations-paper-2.html', 'Paper II practice')]))
if EUH: _oc.append(_pcard('European History <span class="mk">Group IV · 100</span>', 'One paper: the French Revolution and Napoleon, the Concert of Europe, the Eastern Question, the unification of Italy and Germany, the two world wars, the dictators, the Cold War and Europe to 2012.', [_a('european-history-css.html', 'Notes and MCQs'), _a('exams/css-european-history.html', 'MCQ practice')]))
if IHC: _oc.append(_pcard('Islamic History and Culture <span class="mk">Group IV · 100</span>', 'One paper: from the pre-Islamic Near East and the Prophetic age through the Caliphates, Muslim Spain, the Crusades and the Ottomans to Sufism and Islam in the modern world.', [_a('islamic-history-css.html', 'Notes and MCQs'), _a('exams/css-islamic-history-culture.html', 'MCQ practice')]))
if USA: _oc.append(_pcard('History of USA <span class="mk">Group IV · 100</span>', 'One paper: from Native America to the war on terror and the US system of government.', [_a('history-of-usa.html', 'Notes and MCQs'), _a('exams/css-history-of-usa.html', 'MCQ practice'), _a('css-syllabus.html#opt-history-of-usa', 'Syllabus')]))
if PAD: _oc.append(_pcard('Public Administration <span class="mk">Group III · 100</span>', 'One paper: theories of administration, policy, budgeting, human resources, administrative law, the civil service of Pakistan, local government, reforms and accountability.', [_a('public-administration-css.html', 'Notes and MCQs'), _a('exams/css-public-administration.html', 'MCQ practice')]))
if GOV: _oc.append(_pcard('Governance and Public Policies <span class="mk">Group III · 100</span>', 'One paper: concepts, theories and indicators of governance, institutions, accountability, bureaucracy, the policy process, devolution in Pakistan and good governance in Islam.', [_a('governance-css.html', 'Notes and MCQs'), _a('exams/css-governance-public-policies.html', 'MCQ practice')]))
if ECN: _oc.append(_pcard('Economics <span class="mk">Group I · 200</span>', 'Two papers: economic theory (micro, macro, money and banking, public finance, trade, development) in Paper I; the economy of Pakistan in Paper II.', [_a('economics-css.html', 'Notes and MCQs'), _a('exams/css-economics-paper-1.html', 'Paper I practice'), _a('exams/css-economics-paper-2.html', 'Paper II practice')]))
if CHM: _oc.append(_pcard('Chemistry <span class="mk">Group II · 200</span>', 'Two papers: physical, analytical and inorganic chemistry in Paper I; organic chemistry, biochemistry and chemical industries in Paper II.', [_a('chemistry-css.html', 'Notes and MCQs'), _a('exams/css-chemistry-paper-1.html', 'Paper I practice'), _a('exams/css-chemistry-paper-2.html', 'Paper II practice')]))
if PHY: _oc.append(_pcard('Physics <span class="mk">Group II · 200</span>', 'Two papers: mechanics, fluids, waves and optics, and heat in Paper I; electricity and magnetism, quantum, solid-state and nuclear physics in Paper II.', [_a('physics-css.html', 'Notes and MCQs'), _a('exams/css-physics-paper-1.html', 'Paper I practice'), _a('exams/css-physics-paper-2.html', 'Paper II practice')]))
if ENV: _oc.append(_pcard('Environmental Science <span class="mk">Group V · 100</span>', 'One paper: environmental thought, sustainable development, pollution, climate change, law and governance, global treaties and EIA.', [_a('environmental-science-css.html', 'Notes and MCQs'), _a('exams/css-environmental-science.html', 'MCQ practice'), _a('css-syllabus.html#opt-environmental-sciences', 'Syllabus')]))
if GND: _oc.append(_pcard('Gender Studies <span class="mk">Group V · 100</span>', 'One paper: the field and its debates, the social construction of gender, feminist theories and movements, gender and development, women in Pakistan, governance, gender-based violence and the case studies.', [_a('gender-studies-css.html', 'Notes and MCQs'), _a('exams/css-gender-studies.html', 'MCQ practice')]))
if ELT: _oc.append(_pcard('English Literature <span class="mk">Group V · 100</span>', 'One paper: the prescribed essays and short stories, poetry, drama and novels, author by author, and literary theory and criticism.', [_a('english-literature-css.html', 'Notes and MCQs'), _a('exams/css-english-literature.html', 'MCQ practice')]))
for _c in CSN: _oc.append(_pcard(f'{_c["short"]} <span class="mk">Group {_c["group"]} · 100</span>', _c['card'] + ' MCQs coming soon.', [_a(_c['hub'], 'Notes'), _a(f'css-syllabus.html#opt-{_c["fslug"]}', 'Syllabus'), _a(f'css-past-papers/{_c["fslug"]}.html', 'Past papers')]))
for _c in CSL: _oc.append(_pcard(f'{_c["short"]} <span class="mk">Group {_c.get("group", "VI")} · {_c["marks"]}</span>', _c['card'], [_a(_c['hub'], 'Notes and MCQs')] + [_a(f'exams/{x["slug"]}.html', (x['label'] + ' MCQs') if x['label'] else 'MCQ practice') for x in _c['xs']] + [_a(f'css-syllabus.html#opt-{_c["fslug"]}', 'Syllabus')]))
if PHL: _oc.append(_pcard('Philosophy <span class="mk">Group VI · 100</span>', 'One paper: the nature and methods of philosophy, theories of knowledge, ontology, ethics, Muslim thinkers and contemporary movements. Notes on every section; more MCQs coming.', [_a('philosophy-css.html', 'Notes and MCQs'), _a('exams/css-philosophy.html', 'MCQ practice')]))
if ANT: _oc.append(_pcard('Anthropology <span class="mk">Group VII · 100</span>', 'One paper: the discipline and its branches, culture, family, marriage and kinship, economic, political and religious organization, human problems, urban anthropology, socio-cultural change, ethnicity and race, theories and research methods.', [_a('anthropology-css.html', 'Notes and MCQs'), _a('exams/css-anthropology.html', 'MCQ practice')]))
if SOC: _oc.append(_pcard('Sociology <span class="mk">Group VII · 100</span>', 'One paper: the individual, culture and society, interaction and stratification, social control and deviance, social change, collective behaviour, rural and urban community, institutions, social problems in Pakistan, sociological theory and research methods.', [_a('sociology-css.html', 'Notes and MCQs'), _a('exams/css-sociology.html', 'MCQ practice')]))
if PSY: _oc.append(_pcard('Psychology <span class="mk">Group VII · 100</span>', 'One paper: the brain and behaviour, perception, learning and memory, motivation, assessment, personality, intelligence, and social, developmental, clinical, organizational, health and forensic psychology.', [_a('psychology-css.html', 'Notes and MCQs'), _a('exams/css-psychology.html', 'MCQ practice')]))
if PSH: _oc.append(_pcard('Pashto <span class="mk">Group VII · 100</span>', 'One paper, in Pashto: language and grammar, literary history, culture, translation, classical and modern poets, folk literature and proverbs.', [_a('pashto-css.html', 'Notes and MCQs'), _a('exams/css-pashto.html', 'MCQ practice'), _a('css-syllabus.html#opt-pashto', 'Syllabus')]))
if PJ: _oc.append(_pcard('Punjabi <span class="mk">Group VII · 100</span>', 'One paper, in Punjabi: language, classical and modern poetry, prose, criticism and folk literature.', [_a('punjabi-css.html', 'Notes and MCQs'), _a('exams/css-punjabi.html', 'MCQ practice'), _a('css-syllabus.html#opt-punjabi', 'Syllabus')]))
_oc.append(_pcard('Constitutional Law <span class="mk">Group VI · 100</span>', 'Six chapters and the leading constitutional cases.', [_a('law.html', 'Notes (Law module)'), _a('mcqs/constitutional-law.html', 'MCQs'), _a('notes/constitutional-cases.html', 'Leading cases'), _a('css-syllabus.html#opt-constitutional-law', 'Syllabus')]))
css_body2 = _corner_head('CSS', 'CSS: Central Superior Services',
    'FPSC holds CSS every year for BS-17 posts in 12 occupational groups: a screening test (MPT), a 1,200-mark written exam of six compulsory papers and optional subjects, then medical and psychological assessment and a 300-mark interview.',
    '<a class="btn red" href="css-written.html">CSS 2027: date sheet and plan</a><a class="btn ghost" href="css.html">CSS at a glance</a><a class="btn ghost" href="css-syllabus.html">Syllabus</a><a class="btn ghost" href="css-past-papers.html">Past papers</a>',
    phase_text(DOOR_PH['css'], 'xs') + ' · <span data-countdown="2027-01-27">soon</span>') + f"""
<section class="band jumpband"><div class="wrap"><div class="chips"><a href="#compulsory">Compulsory papers</a><a href="#english">CSS English</a><a href="#optional"><b>Optional subjects:</b></a><a href="political-science.html">Political Science</a><a href="international-relations.html">International Relations</a><a href="history-of-usa.html">History of USA</a><a href="islamic-history-css.html">Islamic History</a><a href="european-history-css.html">European History</a><a href="law.html">Constitutional Law</a><a href="physics-css.html">Physics</a><a href="chemistry-css.html">Chemistry</a><a href="economics-css.html">Economics</a><a href="governance-css.html">Governance</a><a href="public-administration-css.html">Public Administration</a><a href="environmental-science-css.html">Environmental Science</a><a href="punjabi-css.html">Punjabi</a><a href="pashto-css.html">Pashto</a><a href="psychology-css.html">Psychology</a><a href="gender-studies-css.html">Gender Studies</a><a href="sociology-css.html">Sociology</a><a href="anthropology-css.html">Anthropology</a><a href="philosophy-css.html">Philosophy</a><a href="english-literature-css.html">English Literature</a>{''.join(f'<a href="{c["hub"]}">{c["short"]}</a>' for c in CSL)}<a href="css-syllabus.html#optional">Syllabus of every optional subject</a></div></div></section>
<section class="band" id="compulsory"><div class="wrap"><h2>The six compulsory papers (600 marks)</h2><div class="grid">{''.join(_cc)}</div></div></section>
<section class="band cssband engcall" id="english"><div class="wrap"><h2>CSS English corner</h2>
<p>Both English papers in one place: lessons from the basics, exercises that are marked for you, mock papers and a progress report that shows your weak areas. Start with the diagnostic test.</p>
<div class="btns"><a class="btn red" href="english.html">Open the CSS English corner</a><a class="btn ghost onDark" href="english/diagnostic.html">Diagnostic test</a><a class="btn ghost onDark" href="english/start-here.html">Start here</a><a class="btn ghost onDark" href="english/my-progress.html">My progress</a></div></div></section>
<section class="band soft" id="optional"><div class="wrap"><h2>Optional subjects (600 marks)</h2>
<p class="note">Candidates choose 600 marks of optional subjects within FPSC's group rules (<a href="css-syllabus.html#optional">see the groups</a>). Subjects with full notes and MCQs on Justujuu are below; more will be added. The <a href="css-syllabus.html#optional">CSS syllabus page</a> outlines every optional subject, with its FPSC syllabus and past papers.</p>
<div class="grid">{''.join(_oc)}</div></div></section>
{yt_band()}"""
write('css-corner.html', page('css-corner.html', 'CSS Preparation Corner: CSS 2027, Compulsory and Optional Papers | Justujuu',
      'CSS preparation corner: the CSS 2027 written exam plan, notes and MCQ practice for the six compulsory papers, CSS English, optional subjects, syllabus and past papers.', css_body2, 'css'))

# ---------- Job tests: two corners by date ----------
_open = sorted([u for u in UPC['jobs'] if _applying(u)], key=lambda u: u['phases'][0][0])
_prep = [u for u in UPC['jobs'] if not _applying(u) and _cur_phase(u)[0] is not None]
jobs_body = _corner_head('Other exams and job tests', 'Other exams and job tests',
    'Government jobs from PPSC, FPSC, KPPSC, SPSC, BPSC, NTS, ETC and other testing bodies, HAT for MS/MPhil admission, and the GRE for study abroad. Each job sits in one of two corners and moves by itself when its last date passes.',
    '<a class="btn red" href="#open">Applications open</a><a class="btn ghost" href="#closed">Prepare for the test</a><a class="btn ghost" href="exam-calendar.html">Exam calendar</a><a class="btn ghost" href="hat.html">HAT</a><a class="btn ghost" href="gre.html">GRE</a><a class="btn ghost" href="typing-test.html">Typing speed test</a>') + f"""
<div data-upboard="jobs">
<section class="band" id="open"><div class="wrap"><h2><span class="dot dgreen"></span>Applications open: apply now</h2>
<p class="note">Nearest last date first. Apply on the commission's website before the last date; each card links to the posts and to preparation on Justujuu.</p>
<div class="jobgrid" id="jobs-open">{''.join(up_card(u) for u in _open)}</div></div></section>
<section class="band soft" id="closed"><div class="wrap"><h2><span class="dot damber"></span>Applications closed: prepare for the test</h2>
<p class="note">The last date has passed and the test is coming. Use the mock tests and notes while you wait for the roll number slip.</p>
<div class="jobgrid" id="jobs-closed">{''.join(up_card(u) for u in _prep)}</div>{DATE_NOTE}</div></section>
</div>
<section class="band"><div class="wrap"><h2>Looking for something else?</h2><div class="xdoors">{DOORS.replace(DOORS[DOORS.index("<a class=\"xdoor x-job"):DOORS.index("<a class=\"xdoor x-law")], "")}</div></div></section>
{wa_band()}"""
# ---------- Government jobs board govt-jobs.html (owner, 29 Dec 2026: "Henceforth I will upload the government jobs announced by
# various departments ... create a job section; note the jobs already on the preparation side"). Data: source/scripts/govjobs.py.
import govjobs as GJ
from urllib.parse import quote as _q
GJ.check()
_gj_today = _dt.date.today()
GJOBS = sorted((j for j in GJ.all_jobs() if _dt.date.fromisoformat(j['close'][:10]) + _dt.timedelta(days=30) >= _gj_today), key=lambda j: (j['close'], j['title']))
GJ_UPDATED = max(b['date'] for b in GJ.BATCHES)
def _gj_when(c):
    d = _fmt_day(c)
    if len(c) > 10:
        hh, mm = int(c[11:13]), c[14:16]
        d += f', {12 if hh % 12 == 0 else hh % 12}{":" + mm if mm != "00" else ""} {"am" if hh < 12 else "pm"}' if not (hh == 23 and mm == '59') else ', 11:59 pm'
    return d
def _gj_card(j):
    closed = j['close'][:10] < _gj_today.isoformat()
    q = ' '.join([j['title'], j['org'], j['region'], j['summary']] + [' '.join(r) for h, c, rows in j.get('tables', []) for r in rows]).lower()
    h = [f'<article class="gjob{" gjconf" if j.get("confirm") else ""}" id="{j["id"]}" data-close="{j["close"]}" data-region="{e(j["region"])}" data-q="{e(re.sub(r"\s+", " ", q))}">',
         f'<div class="gj-top"><span class="gj-reg">{e(j["region"])}</span>' + ('<span class="gj-tag">Check the official notice</span>' if j.get('confirm') else '')
         + f'<span class="gj-left" data-gjleft>{"Closed" if closed else ""}</span></div>',
         f'<h3>{e(j["title"])}</h3><p class="gj-org">{e(j["org"])}</p>',
         f'<p class="gj-meta"><span><b>Last date:</b> {_gj_when(j["close"])}</span>' + (f'<span><b>Seats:</b> {j["seats"]:,}</span>' if j.get('seats') else '') + f'<span>Added {_fmt_day(j["added"])}</span></p>']
    if j.get('onsite'):
        h.append(f'<p class="gj-onsite">✓ <b>Already on Justujuu’s preparation side:</b> <a href="{j["onsite"][0]}">{e(j["onsite"][1])}</a></p>')
    h.append(f'<p>{e(j["summary"])}</p>')
    det = ''.join(f'<h4>{e(t)}</h4>' + tbl(cols, [[e(c) for c in r] for r in rows]) for t, cols, rows in j.get('tables', []))
    for lab, k in (('Note', 'notes'), ('How to apply', 'how'), ('Test and selection', 'test'), ('Fee', 'fee')):
        if j.get(k): det += f'<p><b>{lab}:</b> {e(j[k])}</p>'
    if det: h.append(f'<details class="gj-det"><summary>{"Posts, eligibility and how to apply" if j.get("tables") else "How to apply"}</summary>{det}</details>')
    if j.get('prep'): h.append('<p class="gj-prep"><b>Prepare on Justujuu:</b> ' + ' · '.join(f'<a href="{a}">{e(t)}</a>' for a, t in j['prep']) + '</p>')
    if j.get('links'): h.append('<p class="gj-links"><b>Official:</b> ' + ' · '.join(f'<a href="{e(u)}" target="_blank" rel="noopener">{e(t)} ↗</a>' for t, u in j['links']) + '</p>')
    _msg = f'{j["title"]} · last date {_gj_when(j["close"])}. Details: {DOMAIN}/govt-jobs#{j["id"]}'
    h.append(f'<p class="gj-share"><a href="https://wa.me/?text={_q(_msg)}" target="_blank" rel="noopener">💬 Share on WhatsApp</a> · <button type="button" class="gj-copy" data-copy="{DOMAIN}/govt-jobs#{j["id"]}">🔗 Copy link</button></p></article>')
    return ''.join(h)
_gj_open = [j for j in GJOBS if not j.get('confirm') and j['close'][:10] >= _gj_today.isoformat()]
_gj_conf = [j for j in GJOBS if j.get('confirm') and j['close'][:10] >= _gj_today.isoformat()]
_gj_past = sorted((j for j in GJOBS if j['close'][:10] < _gj_today.isoformat()), key=lambda j: j['close'], reverse=True)
_gj_on = [j for j in GJ.all_jobs() if j.get('onsite')]
_gj_regs = [r for r in GJ.REGIONS if any(j['region'] == r for j in GJOBS)]
GJ_BOX = ('<section class="band" id="govjobs-link"><div class="wrap"><div class="grehero govhero" role="region" aria-label="Government jobs"><span class="ic" aria-hidden="true">🏛️</span>'
          '<div class="t"><b>Government jobs board</b><span>Every government job we have checked, federal and provincial, with last dates, seats, eligibility and the official link to apply.</span></div>'
          '<div class="b"><a class="btn red" href="govt-jobs.html">See all government jobs</a></div></div></div></section>')
gj_body = _corner_head('Government jobs', 'Government Jobs in Pakistan',
    'Jobs announced by federal and provincial departments, commissions and testing services: last dates, seats, who can apply, how to apply and the official link. '
    'Where Justujuu already prepares students for a job’s test, the job says so and links the preparation.',
    '<a class="btn red" href="#open">Open now</a><a class="btn ghost" href="#tests">Tests and subjects</a><a class="btn ghost" href="#onsite">Jobs with preparation on Justujuu</a><a class="btn ghost" href="job-tests.html">Job test preparation</a><a class="btn ghost" href="exam-calendar.html">Exam calendar</a>',
    f'Updated {_fmt_day(GJ_UPDATED)} · nearest last date first') + f"""
<section class="band"><div class="wrap">
<div class="notice gj-warn"><b>Apply only through the official link.</b> Justujuu lists jobs and helps you prepare; it does not recruit and takes no applications. Pay a fee only by the route the advertisement gives (PSID, 1Bill, challan). No one can get you a government job for money. Before you apply, open the official notice: dates and conditions can change.</div>
<div class="gj-onsitebox" id="onsite"><h2>Already on Justujuu’s preparation side</h2><p class="note">These jobs have their own pages here, with the posts in detail and mock tests or notes for their tests.</p><ul>
{''.join(f'<li><a href="{j["onsite"][0]}">{e(j["title"])}</a> · {e(j["onsite"][1])} · last date {_gj_when(j["close"])}</li>' for j in _gj_on)}
<li><a href="job-tests.html">All job tests we prepare for</a>: PPSC, FPSC, KPPSC, SPSC, BPSC, NTS, ETC and others.</li></ul></div>
<div class="gj-tools" role="search"><div class="chips gj-chips"><button type="button" class="on" data-gjr="">All</button>{''.join(f'<button type="button" data-gjr="{e(r)}">{e(r)}</button>' for r in _gj_regs)}</div>
<input type="search" id="gjq" placeholder="Search posts, departments, degrees…" aria-label="Search jobs"></div>
<p class="gj-none" hidden>No job matches. Try another word or region.</p>
</div></section>
<section class="band soft" id="open"><div class="wrap"><h2><span class="dot dgreen"></span>Open now</h2><div class="gjgrid">{''.join(_gj_card(j) for j in _gj_open)}</div></div></section>
<section class="band" id="confirm"><div class="wrap"><h2><span class="dot damber"></span>Listed, but details to confirm</h2>
<p class="note">A testing service or department lists these, but the full advertisement could not be checked, or reports differ. Use them as leads and confirm every detail on the official site before you apply or pay.</p>
<div class="gjgrid">{''.join(_gj_card(j) for j in _gj_conf)}</div></div></section>
<section class="band" id="tests"><div class="wrap"><h2>Who holds the test, and what it covers</h2><p class="note">Only what the notices themselves say. Where a notice gives no subjects, we say so: be careful with any “syllabus” sold for it.</p>
{tbl(['Job', 'Tested by', 'Pattern and subjects', 'Prepare'], [[e(a), e(b), e(c), ' · '.join(f'<a href="{h}">{e(l)}</a>' for h, l in L) or 'Not possible yet: no subjects published'] for a, b, c, L in GJ.TESTS])}</div></section>
<section class="band soft" id="past"{'' if _gj_past else ' hidden'}><div class="wrap"><h2>Recently closed</h2><p class="note">The last date has passed. If you applied, keep preparing: <a href="job-tests.html#closed">tests coming up</a>.</p>
<div class="gjgrid" id="gjpast">{''.join(_gj_card(j) for j in _gj_past)}</div></div></section>
<section class="band"><div class="wrap"><h2>How this board is made</h2><p>Each job is read from the department’s or commission’s own notice, the National Jobs Portal or the testing service, and written here in short. Dates are Pakistan time; a job moves to “Recently closed” on its last date and leaves the board a month later. Seat numbers, fees, tests and age limits are given only where the notice states them: a missing fee does not mean there is none. Found a mistake? Use the Feedback button.</p></div></section>
{wa_band()}
<script>(function(){{
var T=new Date();T.setHours(0,0,0,0);var past=document.getElementById('gjpast'),ps=document.getElementById('past');
document.querySelectorAll('.gjob').forEach(function(a){{var c=a.dataset.close,d=new Date(c.slice(0,10)+'T00:00:00'),n=Math.round((d-T)/864e5),l=a.querySelector('[data-gjleft]');
 if(n<0){{l.textContent='Closed';a.classList.add('gjclosed');if(past&&a.parentNode!==past){{past.appendChild(a);ps.hidden=false;}}return;}}
 l.textContent=n===0?'Last day today':n===1?'1 day left':n+' days left';if(n<=3)a.classList.add('gjsoon');}});
var reg='',q=document.getElementById('gjq'),none=document.querySelector('.gj-none');
function run(){{var w=(q.value||'').toLowerCase().split(' ').filter(Boolean),k=0;document.querySelectorAll('.gjob').forEach(function(a){{var ok=(!reg||a.dataset.region===reg)&&w.every(function(x){{return a.dataset.q.indexOf(x)>=0;}});a.hidden=!ok;if(ok)k++;}});
 document.querySelectorAll('.gjgrid').forEach(function(g){{var s=g.closest('section');if(s&&s.id!=='past')s.hidden=!g.querySelector('.gjob:not([hidden])');}});none.hidden=k>0;}}
document.querySelectorAll('[data-gjr]').forEach(function(b){{b.onclick=function(){{reg=b.dataset.gjr;document.querySelectorAll('[data-gjr]').forEach(function(x){{x.classList.toggle('on',x===b);}});run();}};}});
q.addEventListener('input',run);
function hit(){{if(!location.hash)return;var t=document.getElementById(location.hash.slice(1));if(t&&t.classList.contains('gjob')){{t.hidden=false;var dd=t.querySelector('details');if(dd)dd.open=true;t.classList.add('gjhit');t.scrollIntoView();}}}}
hit();window.addEventListener('hashchange',hit);
}})();</script>"""
write('govt-jobs.html', page('govt-jobs.html', 'Government Jobs in Pakistan: Latest Federal and Provincial Jobs and Last Dates | Justujuu',
      'Latest government jobs in Pakistan: federal ministries, PPSC, BPSC, SESSI, Punjab Health, NTS and others, with last dates, seats, eligibility, how to apply and official links.', gj_body, 'govjobs'))
jobs_body = jobs_body.replace('</section>', '</section>' + GJ_BOX, 1)
# audit J50: advertisements whose last date has passed stay reachable from the jobs area, in a dated list
_arch = sorted(((d, h) for h, d in JOB_CLOSE.items() if d[:10] < _dt.date.today().isoformat() and os.path.exists(os.path.join(PUB, h))), reverse=True)
def _arch_title(h):
    try: t = re.search(r'<title>(.*?)</title>', open(os.path.join(PUB, h), encoding='utf-8').read()).group(1)
    except Exception: t = h
    return html.unescape(t.split(' | ')[0])
if _arch:
    jobs_body = jobs_body.replace('<section class="band" id="ytband"', '<section class="band" id="ytband"', 1)
    jobs_body += ('<section class="band soft" id="archive"><div class="wrap"><h2>Earlier advertisements (applications closed)</h2><p class="note">These pages stay up so that you can prepare for the tests; each shows its own closing date.</p><ul>'
                  + ''.join(f'<li><a href="{h}">{e(_arch_title(h))}</a> · last date was {_fmt_day(d)}</li>' for d, h in _arch) + '</ul></div></section>')
write('job-tests.html', page('job-tests.html', 'Job Tests 2026: Applications Open and Test Preparation (PPSC, FPSC, KPPSC, SPSC, BPSC, NTS) | Justujuu',
      'Government job tests in Pakistan: jobs with applications open now, and jobs whose last date has passed with mock tests and notes to prepare for the test.', jobs_body, 'jobs'))

# ---------- LAW-GAT, LAT and HAT (HEC tests) ----------
hec_body = _corner_head('LAW-GAT, LAT and HAT', 'LAW-GAT, LAT and HAT',
    "Three tests held by the Higher Education Commission through its Education Testing Council (ETC): LAW-GAT for law graduates before enrolment with the Bar, LAT for admission to LLB, and HAT for MS/MPhil admission and HEC scholarships.",
    '<a class="btn red" href="law-gat.html">LAW-GAT</a><a class="btn ghost" href="lat.html">LAT</a><a class="btn ghost" href="hat.html">HAT</a>') + f"""
<section class="band"><div class="wrap"><h2>Dates and preparation</h2><div class="jobgrid" data-upboard="hec">{''.join(up_card(u) for u in sorted(UPC['hec'], key=lambda u: ('LAW-GAT' not in u['title'], 'LAT' not in u['title'])))}</div>{DATE_NOTE}</div></section>
<section class="band" id="etc2027"><div class="wrap"><h2>ETC Test Calendar 2027</h2><p class="note">{e(ETC_NOTE)} Registration closes at 24:00 on the last date. Test dates are tentative.</p>
{''.join(f'<h3>{e(ETC_NAMES[k])}</h3><table class="stack"><thead><tr><th>Test</th><th>Announced</th><th>Last date to apply</th><th>Roll number slips</th><th>Test date</th><th>Result</th></tr></thead><tbody>' + ''.join(f'<tr data-end="{r[4]}"><td data-l="Test">{i+1}</td>' + ''.join(f'<td data-l="{l}">{_etcd(d)}</td>' for l, d in zip(('Announced', 'Last date to apply', 'Roll number slips', 'Test date', 'Result'), r)) + '</tr>' for i, r in enumerate(ETC2027[k])) + '</tbody></table>' for k in ('LAT', 'LAW-GAT', 'HAT', 'USAT'))}
</div></section>
<section class="band soft"><div class="wrap"><h2>Law material shared by LAW-GAT and LAT</h2><div class="grid">
{_pcard('Constitutional Law', 'Six chapters with notes and MCQs.', [_a('law.html', 'Law module'), _a('mcqs/constitutional-law.html', 'MCQs')])}
{_pcard('Leading constitutional cases', 'Case summaries: facts, judgment and why each matters.', [_a('notes/constitutional-cases.html', 'Case notes'), _a('mcqs/law-gat.html', 'LAW-GAT units')])}
</div></div></section>
{yt_band()}"""

write('hec-tests.html', page('hec-tests.html', 'LAW-GAT, LAT and HAT Preparation: HEC Tests, Dates, MCQs and Mocks | Justujuu',
      'HEC tests on Justujuu: LAW-GAT for law graduates, LAT for LLB admission and HAT for MS/MPhil admission, with dates, notes, MCQs and mock tests.', hec_body, 'hec'))

# ---------- Judicial and legal exams: hub judicial.html and one page per exam judicial/<slug>.html (owner, 23 Dec 2026) ----------
JUD_EXAMS = []
if JUD:
    _jsub = next(x for x in data if x.get('jud'))
    _JT = {t['jlaw']: t for t in _jsub['topics']}
    _JB = {b['slug']: b for b in BOOKS if b.get('jud')}
    _JX_BY = {x['slug']: x for x in EXAMS}
    JUD_EXAMS = JX.EXAMS
    def _jlaw_row(n, up):
        t = _JT.get(n)
        if not t: return ''
        return (f'<div class="topic"><a class="t" href="{up}{t["npath"] or t["path"]}">{e(t["name"])}</a>'
                + (f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{up}{_JB[t["jbook"]]["path"]}">Notes</a>' if t.get('jbook') in _JB else '')
                + f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{up}{t["path"]}#testmount">MCQs</a></div>')
    def _jwritten(slug):
        out = collections.OrderedDict()
        for w in JUD['written']:
            sl, y = _jpaper(w['paper'])
            if sl == slug: out.setdefault(y or 'Undated', []).append(w)
        return collections.OrderedDict(sorted(out.items(), reverse=True))
    _jcard = lambda x, up='': f'<a class="card" href="{up}judicial/{x["slug"]}.html"><span class="badge ok">{e(x["prov"])}</span><h3>{e(x["title"])}</h3><p>{e(x["body"])}</p></a>'
    _kv = lambda rows: '<table class="kv"><tbody>' + ''.join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td></tr>' for a, b in rows) + '</tbody></table>'
    # Exam alerts (owner, 24 Dec 2026): registered students ask for an email when a judicial exam is announced (app.js "Exam alerts",
    # Firestore alerts/{uid}; the team sends from answer-desk.html through netlify/functions/exam-alert.mjs).
    def _jalert(up):
        return (f'<div class="alertbox" id="alerts" data-alertbox="judicial"><h3>📩 Register and get an email when the exam is announced</h3>'
                '<p>Register on Justujuu (free) and turn on <b>judicial exam alerts</b>. Once a Civil Judge, AD&amp;SJ or prosecutor exam is announced, you will receive an email with the post, the last date and a link to prepare. Your progress in tests is saved in your account too.</p>'
                f'<div class="btns" data-alertui><a class="btn red" href="{up}login.html">Register free</a><a class="btn ghost" href="{up}login.html">Log in</a></div><p class="note" data-alertmsg></p></div>')
    for x in JUD_EXAMS:
        up = '../'
        rows = [[e(p_), f'<b>{e(sb)}</b>', (f'{mk:,}' if isinstance(mk, int) else e(str(mk))), e(c_)] for p_, sb, mk, c_ in x['syl']]
        heads = ['Paper', 'Subject', 'Marks' if any(isinstance(r[2], int) for r in x['syl']) else 'Weight', 'What it covers']
        if not any(r[0] for r in x['syl']): rows = [r[1:] for r in rows]; heads = heads[1:]
        if x['syl'] and not any(r[2] for r in x['syl']): rows = [[c for i, c in enumerate(r) if i != len(r) - 2] for r in rows]; heads = [h for i, h in enumerate(heads) if i != len(heads) - 2]
        syl = (f'<h2>Syllabus</h2>{tbl(heads, rows)}' if rows else '')
        if x.get('same_as'):
            sa = next(y for y in JUD_EXAMS if y['slug'] == x['same_as'])
            syl = f'<h2>Syllabus</h2><p>The same as the <a href="{sa["slug"]}.html">{e(sa["title"])}</a> examination.</p>'
        rules = f'<p>{e(x["rules"])}</p>' if x['rules'] else ''
        src = ''
        if x.get('source'):
            sn, su = x['source']
            src = f'<p class="note">Source: ' + (f'<a href="{su}" target="_blank" rel="noopener">{e(sn)}</a>' if su else e(sn)) + '. Written in our own words; always check the current advertisement.</p>'
        esrc = ('<p class="note">Eligibility checked on 24 December 2026 against: ' + '; '.join((f'<a href="{u}" target="_blank" rel="noopener">{e(n)}</a>' if u else e(n)) for n, u in x['esrc']) + '. Conditions change from one advertisement to the next: always read the current advertisement before you apply.</p>') if x.get('esrc') else '<p class="note">Always read the current advertisement before you apply.</p>'
        mock = ''
        if x.get('mock') and x['mock'] in _JX_BY: mock = f'<a class="btn red" href="{up}exams/{x["mock"]}.html">{"Objective practice test" if _JX_BY[x["mock"]].get("practice") else "Mock test"}</a>'
        btns = mock + (f'<a class="btn ghost" href="{x["site"]}" target="_blank" rel="noopener">Official website ↗</a>' if x.get('site') else '') + '<a class="btn ghost" href="#eligibility">Eligibility</a><a class="btn ghost" href="#laws">Laws to study</a>'
        laws = ''.join(_jlaw_row(n, up) for n in x['laws'])
        miss = f'<p class="note">{e(x["missing"])}</p>' if x.get('missing') else ''
        past = ''
        if x.get('official_past'):
            past += '<h3>Official question papers (Lahore High Court)</h3><div class="chips">' + ''.join(f'<a href="{u}" target="_blank" rel="noopener">{y} ↗</a>' for y, u in x['official_past']) + '</div><p class="note">These PDFs are on the High Court’s own website.</p>'
        if x.get('scans') and JUD.get('kp_scans'):
            past += '<h3>KPPSC question papers (scans)</h3><div class="chips">' + ''.join(f'<a href="{up}assets/files/judicial-papers/kp-civil-judge-{y}.pdf" target="_blank" rel="noopener">{y} (PDF)</a>' for y in sorted(JUD['kp_scans'], reverse=True)) + '</div><p class="note">Scans of the commission’s printed papers, as collected.</p>'
        wq = _jwritten(x['slug'])
        if wq:
            past += '<h3>Past questions, law by law</h3><p class="note">Each question links to the law it is on. "From the official paper" means the commission’s own words; "restated" questions come from reported copies and are not official.</p>'
            for y, ws in wq.items():
                past += f'<details class="more"><summary><b>{e(y)}</b> ({len(ws)})</summary><ol>' + ''.join(
                    f'<li>{e(w["q"])} <span class="note">· ' + (f'<a href="{up}{_JT[w["law"]]["npath"]}">{e(_JT[w["law"]]["name"])}</a> · ' if w['law'] in _JT and _JT[w['law']]['npath'] else '') + f'{_JORIG.get(w["origin"], w["origin"])}</span></li>' for w in ws) + '</ol></details>'
        if x.get('practice') and JUD.get('gap_practice'):
            for k, qs in JUD['gap_practice'].items():
                if re.match(x['practice'], k):
                    past += f'<h3>Practice questions written for this exam</h3><p class="note">No public question paper was found, so these questions follow the syllabus. They are practice, not past questions.</p><ol>' + ''.join(f'<li>{e(q)}</li>' for q in qs) + '</ol>'
        if x.get('mock_book') and 'judicial-mock-examinations' in _JB:
            mb = _JB['judicial-mock-examinations']; mc = [c for c in mb['chapters'] if c['title'].startswith(x['mock_book'])]
            if mc: past += '<h3>Full mock papers with model answers</h3>' + ''.join(f'<div class="topic"><a class="t" href="{up}{c["path"]}">{e(c["title"])}</a></div>' for c in mc)
        if past: past = f'<section class="band soft" id="past"><div class="wrap"><h2>Past papers and practice</h2>{past}</div></section>'
        links = ''
        if x.get('link'): links += f'<p><a class="btn" href="{up}{x["link"][0]}">{e(x["link"][1])}</a></p>'
        if x.get('links'): links += '<div class="grid">' + ''.join(f'<a class="card" href="{up}{h}"><h3>{e(t)}</h3></a>' for h, t in x['links']) + '</div>'
        others = ''.join(_jcard(y, up) for y in JUD_EXAMS if y['group'] == x['group'] and y['slug'] != x['slug'])
        body = f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="../index.html">Home</a> › <a href="../law.html">Law and Judiciary</a> › <a href="../judicial.html">Judicial exams</a></p>
<h1>{e(x["title"])}</h1><p>{e(x["intro"])}</p><p class="note">Conducted by: {e(x["body"])}</p><div class="btns">{btns}</div></div></section>
<section class="band" id="overview"><div class="wrap"><h2>Exam overview</h2>{_kv(x.get('glance', []))}
<h2 id="eligibility">Who can apply (eligibility)</h2>{_kv(x.get('elig', []))}{esrc}
{_jalert(up)}</div></section>
<section class="band soft"><div class="wrap">{links}{syl}{rules}{src}</div></section>
<section class="band" id="laws"><div class="wrap"><h2>Laws to study</h2><p class="note">Every law below has full notes chapter by chapter, past questions and MCQs. Most laws are common to several exams, so the same notes serve all of them.</p>{laws}{miss}</div></section>
{past}
<section class="band"><div class="wrap"><h2>Other exams of this kind</h2><div class="grid">{others}</div></div></section>{yt_band()}"""
        path = f'judicial/{x["slug"]}.html'
        write(path, page(path, f'{x["title"]}: Syllabus, Past Papers, Notes and MCQs | Justujuu',
              f'{x["title"]}: syllabus in plain words, the laws to study with free notes, past questions and practice MCQs.', body, 'law'))
    # ---- hub
    _grp = ''.join(f'<section class="band{" soft" if i % 2 else ""}" id="{g}"><div class="wrap"><h2>{e(gn)}</h2><div class="grid">' + ''.join(_jcard(x) for x in JUD_EXAMS if x['group'] == g) + '</div></div></section>' for i, (g, gn) in enumerate(JX.GROUPS))
    _civ = [x for x in JUD_EXAMS if x['group'] == 'civil']
    _cnt = collections.Counter(n for x in _civ for n in set(x['laws']))
    _ov_laws = [n for n, c in sorted(_cnt.items(), key=lambda kv: (-kv[1], kv[0])) if c >= 2 and n in _JT]
    _short = {'Punjab': 'Punjab', 'Khyber Pakhtunkhwa': 'KP', 'Sindh': 'Sindh', 'Balochistan': 'Baloch.', 'Islamabad': 'ICT', 'Azad Jammu & Kashmir': 'AJ&K', 'Gilgit-Baltistan': 'GB'}
    _ov = tbl(['Law'] + [_short[x['prov']] for x in _civ], [[f'<a href="{_JT[n]["npath"] or _JT[n]["path"]}">{e(_JT[n]["name"])}</a>'] + ['✓' if n in x['laws'] else '' for x in _civ] for n in _ov_laws], 'ovl')
    _tb = [b for b in BOOKS if b.get('jud') and b['kind'] != 'law']
    _notes = ''.join(f'<div class="topic"><a class="t" href="{b["path"]}">{e(b["title"])}</a><span class="n">{e(b["intro"][:150].rsplit(" ", 1)[0])}…</span></div>' for b in _tb)
    _all = ''.join(_jlaw_row(t['jlaw'], '') for t in _jsub['topics'] if t['jlaw'])
    _jmocks = [x for x in EXAMS if x['slug'].startswith('judicial-')]
    hub = _corner_head('<a href="law.html">Law and Judiciary</a> › Judicial exams', 'Judicial and legal exams of Pakistan',
        'Civil Judge and Judicial Magistrate, Additional District & Sessions Judge, public prosecutor and law officer exams in every province: the syllabus of each in plain words, full notes on every law, past questions and MCQs. The syllabi overlap a great deal, so one set of notes serves all of them.',
        '<a class="btn red" href="#civil">Civil Judge</a><a class="btn ghost" href="#adsj">AD&amp;SJ</a><a class="btn ghost" href="#pros">Prosecutors</a><a class="btn ghost" href="#notes">Notes</a><a class="btn ghost" href="#laws">Every law</a><a class="btn ghost" href="#alerts">📩 Exam alerts</a>') + f"""
<section class="band"><div class="wrap"><p>Open your exam below: each page starts with an <b>exam overview</b> and <b>who can apply</b>, then the syllabus, the laws to study, past papers and tests.</p>{_jalert('')}</div></section>
{_grp}
<section class="band" id="mocks"><div class="wrap"><h2>Mock and practice tests</h2><div class="grid">{''.join(exam_card(x) for x in _jmocks)}</div></div></section>
<section class="band soft" id="notes"><div class="wrap"><h2>Notes for every judicial exam</h2><p class="note">Topic notes in six volumes, each topic from the basic idea to the law, the case law and exam preparation; then full mock papers with model answers.</p>{_notes}</div></section>
<section class="band" id="overlap"><div class="wrap"><h2>Which laws each Civil Judge exam asks</h2><p class="note">A tick means the law is in that province’s syllabus. Laws asked in most provinces come first: start with them.</p><div style="overflow-x:auto">{_ov}</div></div></section>
<section class="band soft" id="laws"><div class="wrap"><h2>Every law, one by one</h2><p class="note">Each law has a complete package: the text of the sections most often examined, commentary, case law, the past questions on each chapter, model answers and MCQs.</p>{_all}</div></section>
<section class="band"><div class="wrap"><p class="note">The syllabi are written in our own words from the courts’ and commissions’ published syllabi and test specifications, with each source named on its page; check the current advertisement before you apply. Questions marked as restated or practice are not official. The notes were prepared for study; if you find a mistake, use “Report an error” on the page.</p></div></section>{yt_band()}"""
    write('judicial.html', page('judicial.html', 'Civil Judge, AD&SJ and Prosecutor Exams: Syllabus, Notes, Past Papers and MCQs | Justujuu',
          'Free preparation for the Civil Judge, Additional District & Sessions Judge, public prosecutor and law officer exams of Punjab, KP, Sindh, Balochistan, Islamabad, AJ&K and Gilgit-Baltistan.', hub, 'law'))

# ---------- Law and Judiciary corner (owner's directions, 23 Dec 2026, item 2) ----------
_LAWRE = re.compile(r'LAW-GAT|\bLAT\b|Supreme Court|Counter Narcotics|\bCNF\b|Legal|Prosecut|Judicial|Election Commission')
_law_up = [u for u in UPCOMING if _LAWRE.search(u['title'] + ' ' + u.get('sub', ''))]
_law_ex = [x for x in EXAMS if (exam_cat(x['slug'])[2] == 'law' and not x['slug'].startswith('judicial-')) or x['slug'] == 'ecp-assistant-election-commissioner']
law_body = _corner_head('Law and Judiciary', 'Law and Judiciary',
    'LAW-GAT for enrolment with the Bar, LAT for LLB admission, tests for court and legal posts, and the law subjects of CSS and PMS: notes, MCQs with legal references and mock tests.',
    '<a class="btn red" href="judicial.html">Judicial exams</a><a class="btn ghost" href="law-gat.html">LAW-GAT</a><a class="btn ghost" href="lat.html">LAT</a><a class="btn ghost" href="supreme-court.html">Supreme Court jobs</a><a class="btn ghost" href="#subjects">Law subjects</a>') + f"""
<section class="band soft" id="judicial"><div class="wrap"><span class="newtag">New</span><h2>Judicial and legal exams</h2><p class="note">Civil Judge, Additional District &amp; Sessions Judge, prosecutor and law officer exams in every province: syllabus, notes on every law, past papers and MCQs.</p><div class="grid">{''.join(f'<a class="card" href="judicial/{x["slug"]}.html"><span class="badge ok">{e(x["prov"])}</span><h3>{e(x["title"])}</h3></a>' for x in JUD_EXAMS if x['group'] in ('civil', 'pros'))}</div><div class="btns" style="margin-top:14px"><a class="btn red" href="judicial.html">All judicial exams, notes and laws</a></div></div></section>
<section class="band"><div class="wrap"><h2>Dates: law tests and legal jobs</h2><div class="jobgrid" data-upboard="law">{''.join(up_card(u) for u in _law_up)}</div>{DATE_NOTE}</div></section>
<section class="band soft"><div class="wrap"><h2>Mock tests</h2><div class="grid">{''.join(exam_card(x) for x in _law_ex)}</div></div></section>
<section class="band" id="subjects"><div class="wrap"><h2>Study by subject</h2><div class="grid">
{_pcard('LAW-GAT syllabus units', 'Constitution, CrPC, CPC, PPC, Qanun-e-Shahadat, contract, ethics and more, each answer with its legal reference.', [_a('mcqs/law-gat.html', 'All units'), _a('law-gat.html', 'LAW-GAT guide'), _a('mcqs/law-gat/past-law-gat-questions-2018-2026.html', 'Past questions')])}
{_pcard('Leading constitutional cases', 'Case summaries: facts, judgment and why each case matters.', [_a('notes/constitutional-cases.html', 'Case notes')])}
{''.join(_pcard(f'{c["short"]} (CSS and PMS)', c['card'], [_a(c['hub'], 'Notes and MCQs'), _a(f'exams/{c["xs"][0]["slug"]}.html', 'MCQ practice')]) for c in CSL if c.get('law', True))}
{_pcard('Elections Act 2017', 'Notes and MCQs for the ECP Assistant Election Commissioner test, checked against the Act.', [_a('elections-act-2017.html', 'Notes and MCQs'), _a('past-papers/ecp-aec-2025.html', 'ECP AEC 2025 paper')])}
{_pcard('Court and legal jobs', 'Preparation for Supreme Court posts and other legal posts.', [_a('supreme-court.html', 'Supreme Court posts'), _a('punjab-cnf-jobs-2027.html', 'Punjab CNF (Assistant Director Legal)')])}
</div></div></section>
{LAW_MODULES}
{yt_band()}"""
write('law.html', page('law.html', 'Law and Judiciary: LAW-GAT, LAT, Court Jobs and Law Subjects | Justujuu',
      'Free preparation for LAW-GAT, LAT, Supreme Court and other legal job tests, and the law subjects of CSS and PMS: notes, MCQs with legal references and mock tests.', law_body, 'law'))

# ---------- GK and Current Affairs corner (owner's directions, 23 Dec 2026, item 2) ----------
_SJ = {x['name']: x for x in data}
_gk_names = ['General', 'Geography', 'Pakistan Studies', 'Pre-Partition History', 'Islamic Studies', 'Everyday Science', 'Physical Sciences', 'Biological Sciences',
             'Environment Studies', 'Computer Science and IT', 'International Organizations', 'Basic Mathematics']
_gk_chips = ''.join(f'<a href="mcqs/{_SJ[n]["slug"]}.html">{e(n)}</a>' for n in _gk_names if n in _SJ)
_ca = _SJ.get('Current Affairs')
_ca_rows = ''.join(f'<div class="topic"><a class="t" href="{t["path"]}">{e(t["name"])}</a>' + (f'<a class="btn ghost" style="min-height:40px;padding:6px 14px" href="{t["npath"]}">Notes</a>' if t.get('npath') else '') + '</div>' for t in (_ca['topics'] if _ca else []))
gk_body = _corner_head('GK and Current Affairs', 'General Knowledge and Current Affairs',
    'For the PMS General Knowledge paper, the CSS GK papers and the GK part of every job test: current affairs topics, world events explained, Pakistan’s economy in numbers and general knowledge by subject.',
    '<a class="btn red" href="pms-gk.html">PMS GK plan</a><a class="btn ghost" href="exams/ppsc-pms-general-knowledge.html">PMS GK mock</a><a class="btn ghost" href="international-events.html">World events</a><a class="btn ghost" href="revision.html#daily">Daily challenge</a>',
    f'World events last updated {wdate(WORLD["updated"])}') + f"""
<section class="band"><div class="wrap"><h2>Start here</h2><div class="grid">
{_pcard('PMS General Knowledge', 'Paper I of PMS Punjab: 100 MCQs in 90 minutes. A daily plan, mock tests and past papers since 2005.', [_a('pms-gk.html', 'Guide and daily plan'), _a('exams/ppsc-pms-general-knowledge.html', 'Mock test'), _a('past-papers.html#pms', 'Past papers')])}
{_pcard('CSS Current Affairs', 'The FPSC syllabus head by head: Pakistan’s domestic affairs, external affairs and global issues.', [_a('css-current-affairs.html', 'Notes and MCQs'), _a('exams/css-current-affairs.html', 'MCQ practice')])}
{_pcard('International Events', 'The big world stories in plain words, with what each one means for Pakistan.', [_a('international-events.html', 'All events')])}
{_pcard('Pakistan’s economy in numbers', 'Growth, inflation, trade, debt and poverty for 2025-26, with official sources.', [_a(ECS_PAGE, 'Key figures')])}
</div></div></section>
<section class="band soft"><div class="wrap"><h2>Current affairs topics</h2><p class="note">Each topic has MCQs with explanations; most also have short notes.</p>{_ca_rows}</div></section>
<section class="band"><div class="wrap"><h2>General knowledge by subject</h2><div class="chips">{_gk_chips}</div>
<h3 style="margin-top:22px">Practise by skill</h3><div class="chips"><a href="skills/current-affairs.html">Current affairs</a><a href="skills/pakistan-affairs.html">Pakistan affairs</a><a href="skills/books-authors.html">Books and authors</a><a href="skills/world-history.html">World history</a><a href="skills.html">All skills</a></div></div></section>
{wa_band()}{yt_band()}"""
write('gk-current-affairs.html', page('gk-current-affairs.html', 'General Knowledge and Current Affairs for PMS, CSS and Job Tests | Justujuu',
      'Free GK and current affairs preparation: PMS GK plan and mocks, CSS Current Affairs, world events explained, Pakistan’s economy in numbers and GK MCQs by subject.', gk_body, 'gk'))

# ---------- Exam calendar (owner's directions, 23 Dec 2026, item 3): every dated stage of every exam on one page ----------
_TBA = re.compile(r'announced|awaited|will inform|in progress|to be fixed|watch for', re.I)
_cal = []
for u in UPCOMING:
    for d, m in u['phases']:
        if d < _dt.date.today().isoformat(): continue
        _cal.append((d if not _TBA.search(m) else '9999', d, u, m))
_cal.sort(key=lambda r: (r[0], r[2]['title']))
_CATN = {'mdcat': ('MDCAT', 'mdcat.html'), 'pms': ('PMS', 'pms.html'), 'css': ('CSS', 'css-corner.html'), 'hec': ('HEC tests', 'hec-tests.html'), 'jobs': ('Other exams and jobs', 'job-tests.html')}
_cal_rows = ''.join(
    f'<tr data-date="{d}"{" data-tba" if k == "9999" else ""}><td data-l="Date">{"To be announced" if k == "9999" else e(wdate(d))}<br><small class="left" data-left="{"" if k == "9999" else d}"></small></td>'
    f'<td data-l="Exam"><a href="{u["links"][0][0]}">{e(u["title"])}</a><br><small class="note">{e(u["org"])} · <a href="{_CATN[u["cat"]][1]}">{_CATN[u["cat"]][0]}</a></small></td><td data-l="What happens">{e(m)}</td></tr>'
    for k, d, u, m in _cal)
cal_body = _corner_head('Exam calendar', 'Exam calendar',
    'Every last date to apply, test date and result date on Justujuu, nearest first. Stages with no fixed date yet are listed at the end. A row disappears by itself when its date has passed.',
    '<a class="btn red" href="job-tests.html#open">Jobs open for applications</a><a class="btn ghost" href="exams.html">All mock tests</a>') + f"""
<section class="band"><div class="wrap"><div class="scroll"><table class="stack calt"><thead><tr><th>Date</th><th>Exam</th><th>What happens</th></tr></thead><tbody>{_cal_rows}</tbody></table></div>{DATE_NOTE}</div></section>
<script>(function(){{var now=Date.now(),t=new Date(now+5*36e5).toISOString().slice(0,10);document.querySelectorAll('.calt tr[data-date]').forEach(function(r){{var d=r.dataset.date,end=d.length>10?Date.parse(d+':00+05:00'):Date.parse(d+'T23:59:59+05:00');if(!r.hasAttribute('data-tba')&&end<now){{r.remove();return}}var s=r.querySelector('[data-left]');if(s&&s.dataset.left){{var n=Math.round((Date.parse(d.slice(0,10))-Date.parse(t))/864e5);s.textContent=n===0?(d.length>10?'Today, until '+d.slice(11):'Today'):n===1?'Tomorrow':n+' days left';}}}});}})();</script>
{wa_band()}"""
write('exam-calendar.html', page('exam-calendar.html', 'Exam Calendar 2026-27: Last Dates, Test Dates and Results (PPSC, FPSC, KPPSC, SPSC, BPSC, NTS, HEC) | Justujuu',
      'All upcoming exam dates in one place: last dates to apply, test dates and result dates for PMS, CSS, PPSC, FPSC, KPPSC, SPSC, BPSC, NTS, LAW-GAT, LAT and HAT.', cal_body, 'cal'))


# ---------- All exams and mock tests, by corner ----------
def _xsec(cid, title, hub, hubname, cards, soft):
    return f'<section class="band{" soft" if soft else ""}" id="{cid}"><div class="wrap"><div class="board-head"><h2>{title}</h2><a href="{hub}">{hubname} ›</a></div><div class="grid">{cards}</div></div></section>'
_bycat = {k: [x for x in EXAMS if exam_cat(x['slug'])[2] == k] for k in ('pms', 'css', 'jobs', 'law', 'mdcat')}
_soon = ''.join(f'<a class="card" href="{u["links"][0][0]}"><span class="badge">Preparation coming soon</span><h3>{e(u["title"])}</h3><p>{e(_cur_phase(u)[1] or "")}</p></a>' for u in UPC['jobs'] if not any(h.startswith('exams/') for h, _ in u['links']) and _cur_phase(u)[0] is not None)
_eng_card = '<a class="card" href="english.html"><span class="badge ok">CSS English corner</span><h3>CSS English: Essay and Precis</h3><p>Lessons, marked exercises, mock papers and a progress report.</p></a>'
exams_body = ('<section class="band pagehead"><div class="wrap"><h1>All exams and mock tests</h1><p>Every mock test and MCQ practice on Justujuu, sorted into the same corners as the menu. Each test ends with a topic-wise analysis.</p>'
  '<div class="btns"><a class="btn red" href="#c-pms">PMS</a><a class="btn ghost" href="#c-css">CSS</a><a class="btn ghost" href="#c-jobs">Other exams and job tests</a><a class="btn ghost" href="#c-law">Law and Judiciary</a><a class="btn ghost" href="#c-mdcat">MDCAT</a><a class="btn ghost" href="#guides">Exam guides</a></div></div></section>'
  + _xsec('c-pms', 'PMS', 'pms.html', 'PMS corner', ''.join(exam_card(x) for x in _bycat['pms']), False)
  + _xsec('c-css', 'CSS', 'css-corner.html', 'CSS corner', _eng_card + ''.join(exam_card(x) for x in _bycat['css']), True)
  + _xsec('c-jobs', 'Other exams and job tests', 'job-tests.html', 'Applications open and closed', ''.join(exam_card(x) for x in _bycat['jobs']) + _soon, False)
  + _xsec('c-law', 'Law and Judiciary', 'law.html', 'Law and Judiciary corner', ''.join(exam_card(x) for x in _bycat['law']), True)
  + _xsec('c-mdcat', 'MDCAT', 'mdcat.html', 'MDCAT corner', ''.join(exam_card(x) for x in _bycat['mdcat']) + '<a class="card" href="mdcat/sample-papers.html"><h3>MDCAT sample papers</h3><p>Fixed full papers of real questions in the PMDC pattern.</p></a><a class="card" href="mdcat/past-papers.html"><h3>MDCAT past papers</h3><p>All provinces and NUMS, as timed tests.</p></a>', False)
  + '<section class="band" id="guides"><div class="wrap"><h2>Exam guides</h2><div class="btns">' + ''.join(f'<a class="btn ghost" href="#{k}">{n.split(":")[0]}</a>' for k, n, _, _ in ex) + '</div></div></section>' + exb)
write('exams.html', page('exams.html', 'All Exams and Mock Tests: PMS, CSS, Job Tests, LAW-GAT and LAT | Justujuu', 'Every mock test and MCQ practice on Justujuu, sorted by exam: PMS, CSS, job tests, LAW-GAT, LAT and HAT, with short guides to each exam.', exams_body, 'exams'))

PRECACHE = ['/', '/index.html', '/' + APP_START, '/start-exams.html', '/start-more.html', '/pms-gk.html', '/pms.html', '/css-corner.html', '/job-tests.html', '/hec-tests.html', '/revision.html', '/offline.html', '/app.html',
            '/assets/style.css', '/assets/app.js', '/assets/revise.js', '/assets/firebase-config.js', '/assets/favicon.svg',
            '/assets/icons/icon-192.png', '/manifest.webmanifest']
for _m in {_now.strftime('%Y-%m'), (_now + _dt.timedelta(days=31)).strftime('%Y-%m')}:
    if os.path.exists(os.path.join(PUB, 'data', 'daily', f'{_m}.json')): PRECACHE.append(f'/data/daily/{_m}.json')

# App home screen (owner, 8 Dec 2026: "must look like an app; on the app's home page only catchy icons").
def _ico(href, emoji, label, sub, c1, c2, ext=False):
    t = ' target="_blank" rel="noopener"' if ext else ''
    return f'<a class="atile" href="{href}"{t} style="--c1:{c1};--c2:{c2}"><i>{emoji}</i><b>{label}</b><span>{sub}</span></a>'
_APPCSS = '<style>header.top,footer.band,.appbar,.askbar,.fbfloat{display:none!important}body{background:#0e1330}</style>'
def app_screen(path, title, desc, inner):
    write(path, page(path, title, desc, f'<div class="ahome"><span class="ablob b1"></span><span class="ablob b2"></span>{inner}<p class="amotto">Completely free · <span lang="ur">سب کے لیے مفت</span></p></div>', 'home', head_extra=_APPCSS))
# Front screen: the minimum (owner: "minimum at front, then next"): greeting, PMS card, eight tiles; two tiles open a second screen.
app_screen('start.html', 'Justujuu app: PMS, CSS and PPSC preparation | Justujuu', 'The Justujuu app home screen.',
  f"""<div class="atop"><a class="abrand" href="start.html">{LOGO}<b>Justujuu</b><small lang="ur">جستجو</small></a><span class="aright"><a class="astreak" href="revision.html#daily" data-streak hidden>🔥 <b>0</b></a><a class="alog" id="authLink2" href="login.html" aria-label="My account">👤</a></span></div>
<p class="agreet"><span data-greet>Assalam-o-Alaikum</span> 👋<b>What will you study today?</b></p>
<div class="ahero"><span class="atarget">🎯</span><span class="ahk">PMS GK · Phase I · Sunday 10 January (tentative)</span>
<p class="adays"><b data-days="2027-01-10">–</b><span>days left<br>to the GK paper</span></p>
<div class="abtns"><a class="ab1" href="pms-gk.html">My daily plan ›</a><a class="ab2" href="revision.html#daily">🔥 Daily challenge</a></div></div>
<div class="atiles">
{_ico('mcqs.html', '📚', 'MCQs', 'All subjects', '#4f8cff', '#2a4fd0')}
{_ico('exams.html', '📝', 'Mock tests', 'Timed, like the exam', '#ff5d7a', '#b8234a')}
{_ico('notes.html', '📖', 'Notes', 'Short and topic-wise', '#1fc9a0', '#0c7a66')}
{_ico('past-papers.html', '🗂️', 'Past papers', 'PMS and CSS papers', '#ffb938', '#d9770a')}
{_ico('law-gat.html', '⚖️', 'LAW-GAT', 'Units, cases and mocks', '#c65a72', '#7a2e3b')}
{_ico('lat.html', '🎓', 'LAT', 'Recalled papers, mock', '#ff9455', '#b9501a')}
{_ico('start-exams.html', '🏛️', 'Other exams', 'CSS, HAT and more ›', '#a06bff', '#5b2fb5')}
{_ico('start-more.html', '✨', 'More', 'Results, offline ›', '#7d8bb0', '#3b4664')}
</div>""")
_sub = lambda t, d: f'<div class="atop"><a class="aback" href="start.html" aria-label="Back">‹</a><b class="atitle">{t}</b><span style="width:42px"></span></div><p class="agreet"><b>{d}</b></p>'
app_screen('start-exams.html', 'Other exams | Justujuu app', 'PMS, CSS, CSS English, job tests, HAT and current affairs.',
  _sub('Other exams', 'Pick your exam') + f"""<div class="atiles">
{_ico('pms.html', '🏛️', 'PMS', 'All eleven papers', '#ffc94d', '#c98a00')}
{_ico('css-corner.html', '🎓', 'CSS', 'CSS 2027 papers', '#1fb598', '#0b5a4c')}
{_ico('english.html', '✍️', 'CSS English', 'Essay and Precis', '#6f8cff', '#364fc7')}
{_ico('job-tests.html', '💼', 'Job tests', 'Apply now or prepare', '#5bc0eb', '#1d6fa3')}
{_ico('govt-jobs.html', '🏛️', 'Govt jobs', 'Latest jobs, last dates', '#f5b942', '#b57400')}
{_ico('hat.html', '🧩', 'HAT', 'Verbal, analytical, quant', '#8f78ff', '#4a35c0')}
{_ico('mdcat.html', '🩺', 'MDCAT', 'Medical entry test', '#2fb67c', '#0e6b4a')}
{_ico('gre.html', '🌐', 'GRE', 'Study abroad', '#f08a5d', '#b4472a')}
{_ico('pms-mental-ability.html', '🧠', 'Mental ability', 'PMS Paper II', '#ff7fb0', '#c2306b')}
{_ico('mcqs/current-affairs.html', '📰', 'Current affairs', 'Pakistan 2026 and more', '#19bfdc', '#0a6f8a')}
{_ico('international-events.html', '🌍', 'World events', 'News in plain words', '#3fd087', '#147a45')}
{_ico('hec-tests.html', '⚖️', 'LAW-GAT · LAT · HAT', 'HEC tests', '#c65a72', '#7a2e3b')}
{_ico('exams.html', '📋', 'All exams', 'Every mock test', '#7d8bb0', '#3b4664')}
</div>""")
app_screen('start-more.html', 'More | Justujuu app', 'Daily challenge, results, offline pack, skills, typing test and our channels.',
  _sub('More', 'Tools and channels') + f"""<div class="atiles">
<a class="atile" href="ask.html" style="--c1:#ffcf4d;--c2:#d9890f;grid-column:1/-1"><i>🙋</i><b>Ask a question</b><span>Exams, preparation, career</span></a>
<a class="atile" href="/community" data-cf hidden style="--c1:#5ec8c0;--c2:#0b5f59;grid-column:1/-1"><i>💬</i><b>Community</b><span>Discuss with other students</span></a>
{_ico('revision.html#daily', '🔥', 'Daily challenge', '10 questions every day', '#ff8a55', '#d23f5a')}
{_ico('account.html', '📊', 'My results', 'Scores by subject', '#ffad5c', '#d9601a')}
{_ico('pms-gk.html#offline', '📥', 'Offline pack', 'PMS GK without internet', '#4fd58c', '#1c7d49')}
{_ico('skills.html', '🎯', 'By skill', 'Practise one skill', '#2fd6d6', '#0d8080')}
{_ico('typing-test.html', '⌨️', 'Typing test', 'Words a minute', '#8aa0ff', '#3b5bdb')}
{_ico('feedback.html', '💌', 'Feedback', 'Tell us what to improve', '#ff7aa8', '#a61e4d')}
{_ico(WA, '💬', 'WhatsApp', 'Exam alerts channel', '#3be07c', '#128c4a', True)}
{_ico(YT, '▶️', 'YouTube', 'Free lectures', '#ff6161', '#b80f0f', True)}
</div>""")
# App promo page (owner, 8 Dec 2026: "promotional message for the app: PMS GK, free, urge to install now, how it works, why it helps, app icon; link it on the website").
# Posters in assets/promo/ are drawn by source/scripts/promo/poster.html (render.py with Playwright); re-render them when the app home changes.
from urllib.parse import quote as _q
APP_URL = DOMAIN + '/app'
APP_MSG_EN = ("📲 *PMS GK in your pocket: the free Justujuu app*\n\nPPSC's GK paper: Sunday 10 January (tentative).\n\n"
  "✅ Every GK section (a) to (k): notes and MCQs\n✅ Full 100-MCQ mock tests, with negative marking\n✅ A daily challenge to keep you sharp\n"
  "✅ Works even without internet\n💯 Completely free. No fees, no sign-up.\n\nInstall now (open in Chrome, tap Install):\n" + APP_URL)
APP_MSG_UR = ("📲 *پی ایم ایس جی کے کی تیاری، اب آپ کے موبائل میں: جستجو ایپ، بالکل مفت*\n\nپی پی ایس سی کا جی کے پیپر: اتوار 10 جنوری (متوقع)\n\n"
  "✅ جی کے کے تمام حصے (a) سے (k): نوٹس اور ایم سی کیوز\n✅ سو سوالات کے مکمل موک ٹیسٹ، منفی مارکنگ کے ساتھ\n✅ روزانہ کا چیلنج\n"
  "✅ انٹرنیٹ کے بغیر بھی چلتی ہے\n💯 مکمل مفت، کوئی فیس نہیں، کوئی رجسٹریشن نہیں\n\nابھی انسٹال کریں (کروم میں کھولیں اور Install دبائیں):\n" + APP_URL)
_ben = lambda e, a, b, t, d: f'<div class="apb"><i style="--a:{a};--b:{b}">{e}</i><b>{t}</b><span>{d}</span></div>'
write('app.html', page('app.html', 'PMS GK in your pocket: the free Justujuu app | Install now',
  'The free Justujuu app for PMS GK, CSS and PPSC: every GK section (a) to (k), full mock tests with negative marking, a daily challenge, and it works without internet. Install in 10 seconds, no Play Store needed.',
  f'''<section class="aphero"><div class="wrap">
<div class="apt"><p class="crumb"><a href="index.html">Home</a> › Get the app</p>
<span class="appill"><i></i>New · Free mobile app</span>
<h1><em>PMS GK</em> in your pocket</h1>
<p class="aplead">PPSC's GK paper is on <b>Sunday 10 January</b> (tentative, <span data-countdown="2027-01-10">soon</span>). The free Justujuu app puts the whole preparation on your phone: notes, MCQs, full mock tests and a daily challenge. It even works without internet.</p>
<div class="btns"><button type="button" class="btn red big" data-install hidden>📲 Install Justujuu, free</button><a class="btn red big" href="#install" data-install-alt>📲 Install the app, free</a><a class="btn ghost" href="#share">Share with friends</a></div>
<p class="note" data-install-note></p>
<p class="apur" lang="ur">پی ایم ایس جی کے کی تیاری، اب آپ کے موبائل میں، بالکل مفت</p></div>
<div class="apphone"><img src="assets/icons/icon-192.png" alt="Justujuu app icon" class="apicon" width="96" height="96"><div class="apframe"><img src="assets/promo/screen-home.jpg" alt="The Justujuu app home screen: PMS GK countdown, MCQs, mock tests, notes, past papers, LAW-GAT and LAT" width="390" height="844" loading="eager"></div></div>
</div></section>

<section class="band"><div class="wrap"><h2>Why students love it</h2><div class="apben">
{_ben('🎯', '#4f8cff', '#2a4fd0', 'Built on PPSC’s outline', 'Every GK section (a) to (k), topic by topic: short notes first, then MCQs with answers and explanations.')}
{_ben('📝', '#ff5d7a', '#b8234a', 'Real exam practice', 'Full 100-MCQ mock tests with a timer and negative marking, then a section-wise report that shows what to revise.')}
{_ben('🔥', '#ff8a55', '#d23f5a', 'A habit, not a chore', 'Ten fresh questions every day, a streak to keep, and your mistakes come back until you get them right.')}
{_ben('📥', '#4fd58c', '#1c7d49', 'Works offline', 'Save the PMS GK pack once and practise on the bus, at home or wherever the signal drops.')}
{_ben('⚡', '#a06bff', '#5b2fb5', 'Light and fast', 'No big download and no Play Store needed. It takes less space than a few photos.')}
{_ben('💯', '#ffb938', '#d9770a', 'Completely free', 'No fees, no ads in the way, no sign-up needed to practise. Free, always.')}
</div></div></section>

<section class="band soft"><div class="wrap"><h2>How it works</h2><ol class="apsteps">
<li><b>Open justujuu.org/app in Chrome</b><span>On iPhone, use Safari.</span></li>
<li><b>Tap “Install”</b><span>Or Chrome menu ⋮ › Install app. On iPhone: Share › Add to Home Screen.</span></li>
<li><b>Open Justujuu from your home screen</b><span>It opens like any app, straight to your PMS GK countdown.</span></li>
<li><b>Save PMS GK for offline</b><span>One tap on the PMS GK page, and you can practise without internet.</span></li>
</ol></div></section>

<section class="band" id="install"><div class="wrap"><h2>Install in 10 seconds</h2><div class="appsteps">
<div><b>Android (Chrome)</b><ol><li>Open justujuu.org/app in Chrome.</li><li>Tap <b>Install Justujuu</b> at the top of this page, or Chrome's menu ⋮ › <b>Install app</b> (or <b>Add to Home screen</b>).</li><li>The Justujuu icon appears with your other apps.</li></ol></div>
<div><b>iPhone and iPad (Safari)</b><ol><li>Open justujuu.org/app in Safari.</li><li>Tap the Share button (the square with an arrow).</li><li>Choose <b>Add to Home Screen</b>, then <b>Add</b>.</li></ol></div>
<div><b>Computer (Chrome or Edge)</b><ol><li>Open justujuu.org.</li><li>Click the install icon at the right end of the address bar.</li><li>Justujuu opens in its own window.</li></ol></div></div></div></section>

<section class="band soft" id="share"><div class="wrap"><h2>Tell your friends</h2><p>Studying together works better. Send the app to your PMS group with one tap.</p>
<div class="btns"><a class="btn wa" href="https://wa.me/?text={_q(APP_MSG_EN)}" target="_blank" rel="noopener">💬 Share on WhatsApp</a><a class="btn wa" href="https://wa.me/?text={_q(APP_MSG_UR)}" target="_blank" rel="noopener">💬 اردو میں شیئر کریں</a><button type="button" class="btn ghost" data-copy="{APP_URL}">🔗 Copy link</button></div>
<div class="apposters"><a href="assets/promo/justujuu-app-poster.jpg" download><img src="assets/promo/justujuu-app-poster.jpg" alt="Justujuu app poster" width="1080" height="1350"><span>⬇ Poster for groups and Facebook</span></a><a href="assets/promo/justujuu-app-status.jpg" download><img src="assets/promo/justujuu-app-status.jpg" alt="Justujuu app poster for WhatsApp Status" width="1080" height="1920"><span>⬇ Poster for WhatsApp Status</span></a></div></div></section>

<section class="band"><div class="wrap prose"><h2>Questions</h2>
<details><summary>Is it really free?</summary><p>Yes. Justujuu is a completely free educational resource. There is nothing to pay, now or later.</p></details>
<details><summary>Why is it not on the Play Store?</summary><p>You do not need the Play Store: Chrome installs it straight from our website in seconds. A Play Store version is on its way.</p></details>
<details><summary>How much space and data does it use?</summary><p>Very little. The app itself is smaller than a few photos. The PMS GK offline pack is about 9 MB, saved only if you choose to.</p></details>
<details><summary>What works without internet?</summary><p>Every page you have opened once (topics, notes, mock tests, past papers), the whole PMS GK pack after you save it, and your saved questions, mistakes list and streak. Logging in and the WhatsApp and YouTube links need internet.</p></details>
<details><summary>Is it only for PMS GK?</summary><p>No. Everything on Justujuu is in the app: CSS, CSS English, LAW-GAT, LAT, HAT, Supreme Court jobs, past papers and more. PMS GK is simply at the front while that paper is coming up.</p></details>
</div></section>
''' + yt_band(True), 'home', urdu=True, og='assets/promo/app-share.jpg'))
_offline_html = page('offline.html', 'You are offline | Justujuu', 'This page is not saved on your phone yet.',
  '''<section class="band pagehead"><div class="wrap"><h1>You are offline</h1><p>This page has not been saved on your phone yet. Open it once when you have internet and it will work offline after that.</p>
<div class="btns"><a class="btn red" href="/pms-gk.html">PMS GK page</a><a class="btn ghost" href="/revision.html">My revision</a></div></div></section>
<section class="band"><div class="wrap"><h2>Saved on this phone</h2><div class="offlist" id="offlist"><p class="note">Checking…</p></div></div></section>
<script>(async()=>{const box=document.getElementById('offlist');try{const c=await caches.open('jj-run');const seen=new Set();const items=(await c.keys()).map(r=>new URL(r.url)).filter(u=>u.origin===location.origin&&(/(\\.html|\\/)$/.test(u.pathname)||!/\\.[a-z0-9]+$/i.test(u.pathname))&&!/offline|login|account/.test(u.pathname)&&!seen.has(u.pathname)&&seen.add(u.pathname)).map(u=>{const n=decodeURIComponent(u.pathname.split('/').filter(Boolean).pop()||'home').replace('.html','').replace(/-/g,' ');return '<a href="'+u.pathname+'">'+n.charAt(0).toUpperCase()+n.slice(1)+'</a>'});box.innerHTML=items.length?items.join(''):'<p class="note">Nothing saved yet.</p>'}catch(e){box.innerHTML='<p class="note">Saved pages are not available in this browser.</p>'}})();</script>''', 'home')
# The worker serves this page for any address that is not saved, also two folders deep (/exams/…): <base href="/"> keeps its styles,
# scripts and links working there (audit J24).
write('offline.html', _offline_html.replace('<head>', '<head><base href="/">', 1))

def _pack_mb():   # size of the PMS GK offline pack, shown on its button
    h = open(os.path.join(PUB, 'pms-gk.html'), encoding='utf-8').read(); main = h.split('<main id="main">')[1].split('</main>')[0]
    tot = len(h.encode())
    for l in set(re.findall(r'href="([^"#?]+)"', main)):
        f = os.path.normpath(os.path.join(PUB, l))
        if l.startswith('http') or not (os.path.isfile(f) and f.endswith('.html')): continue
        tot += os.path.getsize(f)
        for d in re.findall(r'data-src="([^"]+)"', open(f, encoding='utf-8').read()):
            df = os.path.normpath(os.path.join(os.path.dirname(f), d))
            if os.path.isfile(df): tot += os.path.getsize(df)
    return max(1, round(tot / 1e6))
_gk = os.path.join(PUB, 'pms-gk.html'); _gkh = open(_gk, encoding='utf-8').read().replace('{PACKMB}', str(_pack_mb())); open(_gk, 'w', encoding='utf-8').write(_gkh)
open(os.path.join(PUB, 'sw.js'), 'w', encoding='utf-8').write(open(os.path.join(SRC, 'sw.template.js'), encoding='utf-8').read()
     .replace('__VERSION__', _now.strftime('%Y%m%d%H%M%S')).replace('__PRECACHE__', json.dumps(PRECACHE)))

# ---------- Universal search index (owner, 24 Dec 2026, item 4) ----------
# data/search-mcq.json: every MCQ (stem, options, answer) by subject and topic, without explanations, so search loads once and fast.
# data/search-pages.json: every page (notes, lessons, past papers, mock tests, topic pages, guides) with its title, headings and
# opening text, every CSS past paper PDF, and the lectures in videos.json. app.js searches both; IDs are made in the browser.
_SI = {'s': [], 't': [], 'q': []}
for _f in [sj['slug'] for sj in data] + (['past-papers'] if os.path.exists(os.path.join(PUB, 'data', 'past-papers.json')) else []):
    _d = json.load(open(os.path.join(PUB, 'data', _f + '.json'), encoding='utf-8'))
    _si = len(_SI['s']); _SI['s'].append(_d['name'])
    for _t in _d['topics']:
        _ti = len(_SI['t']); _SI['t'].append([_si, _t['name'], _t.get('url') or f"mcqs/{_d['slug']}/{_t['slug']}.html"])
        for _q in _t['qs']: _SI['q'].append([_ti, _q[0], _q[1], _q[2]])
open(os.path.join(PUB, 'data', 'search-mcq.json'), 'w', encoding='utf-8').write(json.dumps(_SI, ensure_ascii=False, separators=(',', ':')))
_SKIP = re.compile(r'^(start|offline|404|login|account|answer-desk|search)\b')
_slug2name = {sj['slug']: sj['name'] for sj in data}
_pages = []
def _txt(x): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()
for _root, _dirs, _files in os.walk(PUB):
    for _fn in _files:
        if not _fn.endswith('.html'): continue
        _rel = os.path.relpath(os.path.join(_root, _fn), PUB).replace(os.sep, '/')
        if _SKIP.search(_rel): continue
        _h = open(os.path.join(_root, _fn), encoding='utf-8').read()
        _m = re.search(r'<main[^>]*>(.*)</main>', _h, re.S)
        if not _m: continue
        _main = re.sub(r'<(script|style|nav|form|button)\b.*?</\1>', ' ', _m.group(1), flags=re.S)
        _main = re.sub(r'<section class="band soft"><div class="wrap yt">.*?</section>|<section class="band qablock".*?</section>|<p class="(crumb|revline)">.*?</p>', ' ', _main, flags=re.S)
        _t = re.search(r'<title>(.*?)</title>', _h, re.S)
        _title = html.unescape(_t.group(1)).split(' | ')[0].strip() if _t else _rel
        _heads = ' · '.join(dict.fromkeys(_txt(x) for x in re.findall(r'<h[23][^>]*>(.*?)</h[23]>', _main, re.S)))[:400]
        _body = _txt(re.sub(r'<h1.*?</h1>', ' ', _main, count=1, flags=re.S))[:420]
        if _rel.startswith(('mcqs/', 'notes/')) and (_rel.endswith('-notes.html') or _rel.startswith('notes/')): _k = 'n'
        elif _rel.startswith('english/'): _k = 'n'
        elif _rel.startswith(('past-papers', 'css-past-papers', 'mdcat/papers', 'mdcat/past-', 'mdcat/questions')): _k = 'p'
        elif _rel.startswith('exams/'): _k = 'e'
        elif _rel.startswith('skills/'): _k = 's'   # audit J42: the cross-subject skill pages are a result type of their own
        elif _rel.startswith('mcqs/') and _rel.count('/') == 2: _k = 't'
        else: _k = 'g'
        _sub = _slug2name.get(_rel.split('/')[1], '') if _rel.startswith('mcqs/') and _rel.count('/') >= 1 else ''
        _pages.append([_k, _title, _rel, _sub, _heads, _body])
_CP = json.load(open(os.path.join(os.path.dirname(SRC_JSON), 'css_papers.json'), encoding='utf-8'))
for _g in _CP['groups']:
    for _sbj in _g['subjects']:
        for _y, _v in sorted(_sbj['years'].items(), reverse=True):
            _pages.append(['p', f"CSS {_sbj['name']} {_y} paper (FPSC, PDF)", f"assets/files/css-papers/{_v['file']}", '', _g['name'], f"FPSC's CSS question paper of {_y} for {_sbj['name']}."])
for _v in VIDEOS:
    _pages.append(['l', _v['title'], 'https://www.youtube.com/watch?v=' + _v['id'], '', ', '.join(_v.get('topics', [])), 'Lecture on the Justujuu YouTube channel.'])
open(os.path.join(PUB, 'data', 'search-pages.json'), 'w', encoding='utf-8').write(json.dumps(_pages, ensure_ascii=False, separators=(',', ':')))
print('search index:', len(_SI['q']), 'MCQs,', len(_pages), 'pages and papers')
# ---------- syllabus map for the student dashboard (owner, 24 Dec 2026, item 11) ----------
json.dump([[sj['name'], sj['slug'], [t['path'] for t in sj['topics']]] for sj in data if sj['topics']],
          open(os.path.join(PUB, 'data', 'syllabus.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
# ---------- content dates (review line) ----------
if _CD_NEW != CONTENT_DATES:
    json.dump(dict(sorted(_CD_NEW.items())), open(_CD_FILE, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('content dates: changed topics', sum(1 for k, v in _CD_NEW.items() if CONTENT_DATES.get(k) != v))
open(os.path.join(PUB, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n')
# audit J47: each page's last-modified date changes only when its own content changes (a fingerprint of <main>, without the
# asset versions, dates and review lines that every build rewrites), kept in source/data/page_dates.json (commit it).
_PD_FILE = os.path.join(os.path.dirname(SRC_JSON), 'page_dates.json')
_PD = json.load(open(_PD_FILE, encoding='utf-8')) if os.path.exists(_PD_FILE) else {}
_PD_NEW, _today = {}, _dt.date.today().isoformat()
def _page_day(u):
    rel = u[len(DOMAIN) + 1:] or 'index'
    f = os.path.join(PUB, rel + ('' if rel.endswith('.html') else '.html'))
    try: h = open(f, encoding='utf-8').read()
    except Exception: return _today
    m = re.search(r'<main[^>]*>(.*)</main>', h, re.S); h = m.group(1) if m else h
    h = re.sub(r'<p class="revline">.*?</p>|\?v=[0-9a-f]+|data-(countdown|days|close|closebar|phases|date)="[^"]*"', '', h, flags=re.S)
    fp = _hl.md5(h.encode()).hexdigest()[:16]
    old = _PD.get(rel)
    day = old[1] if old and old[0] == fp else _today
    _PD_NEW[rel] = [fp, day]
    return day
# One sitemap per section under the index sitemap.xml (29 Dec 2026), so Search Console shows how much of each section is indexed.
def _smsec(u):
    r = u[len(DOMAIN) + 1:]
    if r.startswith('mcqs/'): return 'topic-notes' if r.endswith('-notes') else 'mcqs'
    if r.startswith('notes/'): return 'judicial-notes' if r.startswith('notes/judicial-') else 'books'
    if r.startswith(('english/', 'gre/', 'mdcat/')): return r.split('/')[0]
    return 'main'
_SMS = {}
for u in dict.fromkeys(urls): _SMS.setdefault(_smsec(u), []).append((u, _page_day(u)))
for _k, _v in _SMS.items():
    open(os.path.join(PUB, f'sitemap-{_k}.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        ''.join(f'<url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in _v) + '</urlset>\n')
open(os.path.join(PUB, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    f'<sitemap><loc>{DOMAIN}/sitemap-community.xml</loc></sitemap>\n' +
    ''.join(f'<sitemap><loc>{DOMAIN}/sitemap-{_k}.xml</loc><lastmod>{max(d for _, d in _v)}</lastmod></sitemap>\n' for _k, _v in sorted(_SMS.items())) + '</sitemapindex>\n')
if _PD_NEW != _PD: json.dump(dict(sorted(_PD_NEW.items())), open(_PD_FILE, 'w', encoding='utf-8'), indent=0)

# ---------- Firebase project files ----------
json.dump({"hosting": {"public": "public", "cleanUrls": True, "trailingSlash": False, "ignore": ["firebase.json", "**/.*"],
           "headers": [{"source": "**/*.@(css|js|json|svg)", "headers": [{"key": "Cache-Control", "value": "public, max-age=3600"}]}]},
           "firestore": {"rules": "firestore.rules"}}, open(os.path.join(OUT, 'firebase.json'), 'w'), indent=2)
open(os.path.join(OUT, 'firestore.rules'), 'w').write('''rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // The Justujuu team: a document staff/{uid} (made by hand in the Firebase console) marks an account that may answer questions.
    function isStaff() {
      return request.auth != null && exists(/databases/$(database)/documents/staff/$(request.auth.uid));
    }

    // Each student can read and write only their own profile and results.
    match /users/{uid} {
      allow read, write: if request.auth != null && request.auth.uid == uid;
      // CSS English module: one progress document per student.
      match /english/{doc} {
        allow read, write: if request.auth != null && request.auth.uid == uid && doc == 'progress';
      }
      // MDCAT corner: one progress document per student (units done, test history, plan, admission reminders), stored as text.
      match /mdcat/{doc} {
        allow read, delete: if request.auth != null && request.auth.uid == uid && doc == 'progress';
        allow write: if request.auth != null && request.auth.uid == uid && doc == 'progress'
          && request.resource.data.keys().hasOnly(['j', 'ts']) && request.resource.data.j is string && request.resource.data.j.size() < 700000;
      }
      // GRE corner: one progress document per student (simulator results, practice, essays, study plan).
      match /gre/{doc} {
        allow read, write: if request.auth != null && request.auth.uid == uid && doc == 'progress';
      }
      // Justujuu Community: saved discussions.
      match /community/{doc} {
        allow read, write: if request.auth != null && request.auth.uid == uid && doc == 'state';
      }
      match /results/{rid} {
        allow read: if request.auth != null && request.auth.uid == uid;
        allow create: if request.auth != null && request.auth.uid == uid
          && request.resource.data.total is int && request.resource.data.total <= 6500
          && request.resource.data.correct is int && request.resource.data.correct <= request.resource.data.total;
        allow update: if false;
        allow delete: if request.auth != null && request.auth.uid == uid;
      }
    }

    // ---------- Ask Justujuu (students' questions) ----------
    // staff/{uid}: only that person can read it (so the answer desk can check); never written from the site.
    match /staff/{uid} {
      allow read: if request.auth != null && request.auth.uid == uid;
      allow write: if false;
    }
    // askers/{uid}: time of a student's last question; one question every 2 minutes.
    match /askers/{uid} {
      allow read: if request.auth != null && request.auth.uid == uid;
      allow create: if request.auth != null && request.auth.uid == uid
        && request.resource.data.keys().hasOnly(['last']) && request.resource.data.last == request.time;
      allow update: if request.auth != null && request.auth.uid == uid
        && request.resource.data.keys().hasOnly(['last']) && request.resource.data.last == request.time
        && resource.data.last < request.time - duration.value(2, 'm');
      allow delete: if false;
    }
    // questions/{id}: what students send. Private: the student who asked and the team can read it.
    match /questions/{id} {
      allow create: if request.auth != null
        && request.resource.data.keys().hasOnly(['uid', 'name', 'q', 'cat', 'page', 'ptitle', 'ctx', 'at', 'status', 'notify', 'email'])
        && (!('notify' in request.resource.data) || request.resource.data.notify is bool)
        && (!('email' in request.resource.data) || request.resource.data.email == request.auth.token.email)
        && request.resource.data.uid == request.auth.uid
        && request.resource.data.status == 'pending'
        && request.resource.data.at == request.time
        && request.resource.data.q is string && request.resource.data.q.size() >= 10 && request.resource.data.q.size() <= 1500
        && request.resource.data.name is string && request.resource.data.name.size() <= 40
        && request.resource.data.cat in ['pms', 'css', 'jobs', 'hec', 'study', 'career', 'other']
        && request.resource.data.page is string && request.resource.data.page.size() <= 200
        && request.resource.data.ptitle is string && request.resource.data.ptitle.size() <= 200
        && request.resource.data.ctx is string && request.resource.data.ctx.size() <= 700
        && getAfter(/databases/$(database)/documents/askers/$(request.auth.uid)).data.last == request.time;
      allow read: if request.auth != null && (resource.data.uid == request.auth.uid || isStaff());
      allow update, delete: if isStaff();
    }
    // qa/{id}: published questions and answers, shown on the site. Anyone may read; only the team writes.
    match /qa/{id} {
      allow read: if true;
      allow write: if isStaff();
    }
    // reports/{id}: "Report a mistake" on an MCQ or a study note (owner's directions, 23 Dec 2026, item 9). Anyone may send one
    // (no sign-in needed), only in this shape; only the team can read them and mark them resolved on the answer desk.
    match /reports/{id} {
      allow create: if request.resource.data.keys().hasOnly(['kind', 'q', 'opts', 'ans', 'page', 'ptitle', 'topic', 'problem', 'name', 'at', 'status'])
        && request.resource.data.kind in ['mcq', 'notes']
        && request.resource.data.status == 'open'
        && request.resource.data.at == request.time
        && request.resource.data.problem is string && request.resource.data.problem.size() >= 3 && request.resource.data.problem.size() <= 1500
        && request.resource.data.q is string && request.resource.data.q.size() <= 1500
        && request.resource.data.opts is string && request.resource.data.opts.size() <= 1500
        && request.resource.data.ans is string && request.resource.data.ans.size() <= 500
        && request.resource.data.page is string && request.resource.data.page.size() <= 300
        && request.resource.data.ptitle is string && request.resource.data.ptitle.size() <= 200
        && request.resource.data.topic is string && request.resource.data.topic.size() <= 200
        && request.resource.data.name is string && request.resource.data.name.size() <= 60;
      allow read, update, delete: if isStaff();
    }
    // ---------- Exam alerts (owner, 24 Dec 2026) ----------
    // alerts/{uid}: a registered student asks for an email when an exam is announced. Only their own sign-in address can be
    // stored; the student and the team can read it; the student can change or delete it.
    match /alerts/{uid} {
      allow read: if request.auth != null && (request.auth.uid == uid || isStaff());
      allow create, update: if request.auth != null && request.auth.uid == uid
        && request.resource.data.keys().hasOnly(['email', 'name', 'topics', 'at'])
        && request.resource.data.email == request.auth.token.email
        && request.resource.data.name is string && request.resource.data.name.size() <= 60
        && request.resource.data.topics is list && request.resource.data.topics.size() >= 1 && request.resource.data.topics.size() <= 5
        && request.resource.data.topics.hasOnly(['judicial', 'pms', 'css', 'jobs', 'hec', 'mdcat'])
        && request.resource.data.at == request.time;
      allow delete: if request.auth != null && request.auth.uid == uid;
    }
    // alertsends/{id}: each alert the team sends (subject, message, who has been emailed so far). Team only.
    match /alertsends/{id} {
      allow read, write: if isStaff();
    }
''' + open(os.path.join(os.path.dirname(SRC), 'rules', 'community.rules'), encoding='utf-8').read() + '''  }
}
''')
print('pages', len(urls) + 3, 'MCQs', TOTAL, 'topics', NTOP)
