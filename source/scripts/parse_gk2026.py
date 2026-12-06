"""Owner's two banks (Dec 2026) -> source/data/gk2026.json
   inputs/gk2026/geography.docx  (Geography 1,000 MCQs, 12 sections)
   inputs/gk2026/current.docx    (Pakistan Current Affairs 2026, 53 events x 19 template questions)
   inputs/gk2026/intlorg.docx    (International Organizations: notes on 40 bodies + 1,000 MCQs)
   inputs/gk2026/sports.docx, nobel.docx  (Sports with reference to Pakistan 500, Nobel Prize 100 -> General subject)
Run: python3 source/scripts/parse_gk2026.py   (needs pandoc)

Geography: questions kept as written, awkward stems reworded; a question is dropped when a wrong option is also
true (AMBIG list below). Current affairs: every event was checked against news reports (Dec 2026); the template
wording ("according to the notes") is rewritten, the repetitive pair questions are cut to one, and any question
whose wrong options overlap the answer (same month, same place) is dropped."""
import html, json, os, re, subprocess, random, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'inputs', 'gk2026')
OUT = os.path.join(HERE, '..', 'data', 'gk2026.json')

def lines(name):
    txt = subprocess.run(['pandoc', os.path.join(SRC, name), '-t', 'plain', '--wrap=none'], capture_output=True, text=True, check=True).stdout
    return [l.strip() for l in txt.splitlines() if l.strip()]

def parse(L, optre, ansre):
    secs, sec, q, opts = [], None, None, None
    for l in L:
        m = re.match(r'^(\d+)\.\s+(.*)', l)
        if m: q = m.group(2); continue
        if re.match(optre, l):
            opts = [x.strip() for x in re.split(r'\s*\b[ABCD][).]\s+', l) if x.strip()]; continue
        m = re.match(ansre, l)
        if m:
            a = 'ABCD'.index(m.group(1)); assert len(opts) == 4, (q, opts); assert opts[a] == m.group(2).strip(), (q, opts, m.group(2))
            sec['qs'].append({'q': q, 'o': opts, 'a': a}); continue
        sec = {'name': l, 'qs': []}; secs.append(sec)
    return [s for s in secs if s['qs']]

# ---------------- Geography ----------------
G = parse(lines('geography.docx')[1:], r'^A\)\s', r'^Answer:\s*([ABCD])\)\s*(.*)')
# (description, item) pairs where the item ALSO fits the description: a question that offers both is ambiguous
AMBIG = {(d, i) for d, items in {
    'Nepal–China border': ['Lhotse', 'Makalu', 'Cho Oyu', 'Everest'], 'Mahalangur Himal': ['Everest', 'Lhotse', 'Cho Oyu', 'Makalu'],
    'Everest massif': ['Everest', 'Lhotse'], 'near K2 in the Karakoram': ['Gasherbrum I', 'Broad Peak', 'K2'],
    'Pakistan–China border': ['K2', 'Broad Peak', 'Gasherbrum I'], 'western Nepal': ['Dhaulagiri', 'Annapurna I'],
    'Annapurna massif': ['Annapurna I'], 'Nevada': ['Mojave', 'Great Basin Desert'], 'Death Valley': ['Mojave', 'Great Basin Desert'],
    'northern Mexico and southwestern USA': ['Chihuahuan', 'Sonoran'], 'Northwest Territories, Canada': ['Great Bear Lake', 'Great Slave Lake'],
    'north of Alaska': ['Beaufort Sea', 'Chukchi Sea'], 'west of Norway': ['Norwegian Sea', 'North Sea'],
    'shortest sea crossing between England and France': ['Strait of Dover', 'English Channel'],
    'southern England–northern France separation': ['English Channel', 'Strait of Dover'],
    'warm dry wind east of Rocky Mountains': ['Chinook', 'Foehn'], 'warm dry downslope wind in Alps': ['Foehn', 'Chinook'],
    'one tectonic plate descends beneath another': ['Subduction', 'Convergent boundary'], 'plates move toward each other': ['Convergent boundary', 'Subduction'],
    'wetland near Thatta': ['Haleji Lake', 'Keenjhar Lake'], 'major freshwater lake near Thatta': ['Keenjhar Lake', 'Haleji Lake'],
    'Rajasthan and Sindh': ['Thar', 'Cholistan'], 'Bahawalpur region': ['Cholistan', 'Thar'],
    'Karakoram Highway crossing into China': ['Khunjerab Pass', 'Khunjerab National Park'], 'protected area near China border': ['Khunjerab National Park', 'Deosai National Park'],
    'high plateau near Skardu': ['Deosai National Park'], 'eastern Türkiye': ['Mount Ararat', 'Lake Van'],
}.items() for i in items}
DESC = re.compile(r'^Which (.+?) is associated with (.+)\?$')
def g_clean(sec):
    out = []
    for x in sec['qs']:
        q, o, a = x['q'], x['o'], x['a']
        m = DESC.match(q)
        if m:                                     # description -> item
            kind, d = m.groups()
            if any((d, w) in AMBIG for j, w in enumerate(o) if j != a): continue
            if d[0].islower(): q = f'Which {kind} fits this description: {d}?'
        m2 = re.match(r'^Which description correctly matches (.+)\?$', q)
        if m2:                                    # item -> description
            item = m2.group(1)
            if any((w, item) in AMBIG for j, w in enumerate(o) if j != a): continue
            o = [w[0].upper() + w[1:] for w in o]
        q = q.replace('Which astronomical object or term matches this description: ', 'Which astronomical object or term fits this description: ')
        out.append({'q': q, 'o': o, 'a': a})
    return out
GEO_NAMES = {'Mountains, peaks and mountain ranges': 'World Geography: Mountains and Peaks', 'Rivers, tributaries and waterfalls': 'World Geography: Rivers and Waterfalls',
             'Oceans, seas and gulfs': 'World Geography: Oceans, Seas and Gulfs', 'Deserts and plateaus': 'World Geography: Deserts and Plateaus',
             'Solar system and astronomy': 'Solar System and Astronomy', 'Lakes and glaciers': 'World Geography: Lakes and Glaciers',
             'Straits, canals and channels': 'World Geography: Straits, Canals and Channels', 'Continents, countries and capitals': 'Countries and Capitals',
             'Islands and peninsulas': 'World Geography: Islands and Peninsulas', 'Climate, atmosphere and winds': 'Climate, Atmosphere and Winds',
             'Earth, earthquakes and volcanoes': 'Earth, Earthquakes and Volcanoes', 'Geography of Pakistan': 'Geography of Pakistan'}
geo = []
for s in G:
    qs = g_clean(s); geo.append({'name': GEO_NAMES[s['name']], 'qs': qs})
    print(f'geo {s["name"]}: kept {len(qs)}/{len(s["qs"])}')

# ---------------- Current affairs 2026 ----------------
C = parse(lines('current.docx')[2:], r'^A\.\s', r'^Answer:\s*([ABCD])\.\s*(.*)')
NAME = {  # clearer event names (also used inside options)
    'Pakistan-China strategic dialogue': 'Pakistan–China foreign ministers’ strategic dialogue', 'World Economic Forum': 'World Economic Forum annual meeting',
    'Board of Peace accession': 'Pakistan signs the Board of Peace charter', 'Presidential UAE visit': 'President Zardari’s visit to the UAE',
    'US-Israel-Iran conflict': 'US–Israeli strikes on Iran (start of the Iran war)', 'Islamabad peace talks': 'Islamabad Talks (US–Iran)',
    'Presidential China visit': 'President Zardari’s visit to China', 'Pakistan-China diplomatic anniversary': '75th anniversary of Pakistan–China diplomatic relations',
    'Prime ministerial China visit': 'PM Shehbaz Sharif’s official visit to China', 'Islamabad memorandum': 'Islamabad Memorandum (US–Iran)',
    'Makkah defence agreement': 'Makkah Joint Defence Agreement signed', 'SCO summit': 'SCO Council of Heads of State summit',
    'UN General Assembly session': 'UN General Assembly session', 'Makkah defence implementation': 'Makkah defence pact put into practice',
    'Reported troop deployment': 'Pakistani troops sent to Saudi Arabia', 'Pakistan-Afghanistan conflict': 'Pakistan–Afghanistan open conflict',
    'Protests over Iranian leadership death': 'Protests in Pakistan over Khamenei’s killing', 'Chinese mediation': 'China-hosted Pakistan–Afghanistan talks',
    'Pakistan-US counterterrorism dialogue': 'Pakistan–US counterterrorism dialogue', 'Naval collision': 'Pakistan–India naval collision',
    'Boundary joint commission': 'Pakistan–China Boundary Joint Commission (first meeting)', 'Renewed Afghan tensions': 'Renewed Pakistan–Afghanistan tensions',
    'NACTA appointment': 'New NACTA national coordinator', 'Turkish defence ratification': 'Türkiye completes ratification of the Makkah pact',
    'Gilgit-Baltistan elections': 'Gilgit-Baltistan Assembly elections', 'Gilgit-Baltistan chief minister election': 'Gilgit-Baltistan chief minister election',
    'AJK assembly elections': 'AJK Legislative Assembly elections', 'AJK prime minister election': 'AJK prime minister election',
    'AJK presidential election': 'AJK presidential election', 'KP emergency': 'Emergency and governor’s rule in Khyber Pakhtunkhwa',
    'Critical minerals ministerial': 'Critical Minerals Ministerial', 'US tariff ruling': 'US Supreme Court ruling on tariffs',
    'Federal budget presentation': 'Federal budget 2026–27 presented', 'Federal budget approval': 'Federal budget 2026–27 passed',
    'Reciprocal trade negotiations': 'Pakistan–US reciprocal trade talks', 'Eurobond issuance': 'Pakistan’s Eurobond issue', 'Eurobond listing': 'Eurobond listing ceremony',
    'IMF staff-level agreement': 'IMF staff-level agreement', 'Minerals investment forum': 'Pakistan Minerals Investment Forum', 'State Bank annual report': 'State Bank annual report on the economy',
    'First Pakistani astronaut': 'First Pakistani astronaut in orbit', 'Shenzhou-24 launch': 'Shenzhou-24 launch', 'Tiangong visit': 'Pakistani astronaut aboard Tiangong',
    'Astronaut return': 'Pakistani astronaut returns to Earth', 'Monsoon floods': 'Monsoon floods 2026', 'NDMA assessment': 'NDMA flood damage assessment',
    'IMF climate review': 'IMF climate-finance (RSF) review', 'Hockey World Cup qualification': 'Pakistan qualifies for the Hockey World Cup',
    'PSL season 11 final': 'PSL 11 final', 'Commonwealth boxing medal': 'Commonwealth Games boxing medal', 'Hockey World Cup result': 'Pakistan’s Hockey World Cup finish',
    'Asian Games cricket medal': 'Asian Games men’s cricket medal', 'Asian Games hockey and volleyball medals': 'Asian Games hockey and volleyball medals'}
TOPICS = [
    ('Pakistan Current Affairs 2026: Diplomacy and Foreign Relations', ['Pakistan-China strategic dialogue', 'World Economic Forum', 'Board of Peace accession', 'Presidential UAE visit',
        'Islamabad peace talks', 'Presidential China visit', 'Pakistan-China diplomatic anniversary', 'Prime ministerial China visit', 'Islamabad memorandum', 'SCO summit',
        'UN General Assembly session', 'Chinese mediation', 'Boundary joint commission']),
    ('Pakistan Current Affairs 2026: Security and Defence', ['US-Israel-Iran conflict', 'Makkah defence agreement', 'Makkah defence implementation', 'Reported troop deployment',
        'Turkish defence ratification', 'Pakistan-Afghanistan conflict', 'Renewed Afghan tensions', 'Protests over Iranian leadership death', 'Pakistan-US counterterrorism dialogue',
        'Naval collision', 'NACTA appointment']),
    ('Pakistan Current Affairs 2026: Politics and Governance', ['Gilgit-Baltistan elections', 'Gilgit-Baltistan chief minister election', 'AJK assembly elections',
        'AJK prime minister election', 'AJK presidential election', 'KP emergency']),
    ('Pakistan Current Affairs 2026: Economy and Finance', ['Critical minerals ministerial', 'US tariff ruling', 'Federal budget presentation', 'Federal budget approval',
        'Reciprocal trade negotiations', 'Eurobond issuance', 'Eurobond listing', 'IMF staff-level agreement', 'IMF climate review', 'Minerals investment forum', 'State Bank annual report']),
    ('Pakistan Current Affairs 2026: Space, Floods and Environment', ['First Pakistani astronaut', 'Shenzhou-24 launch', 'Tiangong visit', 'Astronaut return', 'Monsoon floods', 'NDMA assessment']),
    ('Pakistan Current Affairs 2026: Sports', ['Hockey World Cup qualification', 'PSL season 11 final', 'Commonwealth boxing medal', 'Hockey World Cup result',
        'Asian Games cricket medal', 'Asian Games hockey and volleyball medals'])]
assert sorted(e for _, es in TOPICS for e in es) == sorted(s['name'] for s in C), 'every event must be in a topic'
MONTHS = 'January February March April May June July August September October November December'.split()
def months(v): return {m for m in MONTHS if m in v}
PLACE_IN = {'China': ['Beijing', 'Urumqi', 'Tiangong space station', 'Dongfeng landing site', 'China and Pakistan', 'Pakistan-China frontier'],
            'Pakistan': ['Islamabad', 'Gilgit-Baltistan', 'Azad Jammu and Kashmir', 'Khyber Pakhtunkhwa', 'Pakistan-Afghanistan border', 'Pakistan-China frontier', 'China and Pakistan', 'United States and Pakistan'],
            'United States': ['Washington', 'New York', 'United States and Pakistan'], 'Switzerland': ['Davos'], 'Middle East': ['Saudi Arabia', 'United Arab Emirates', 'Arabian Sea']}
VAGUE = {'International competition', 'International capital markets', 'Middle East'}
GROUPS = [{'Makkah defence agreement', 'Makkah defence implementation', 'Reported troop deployment', 'Turkish defence ratification'},
          {'First Pakistani astronaut', 'Shenzhou-24 launch', 'Tiangong visit', 'Astronaut return'}, {'Federal budget presentation', 'Federal budget approval'},
          {'Eurobond issuance', 'Eurobond listing'}, {'IMF staff-level agreement', 'IMF climate review'}, {'Pakistan-Afghanistan conflict', 'Renewed Afghan tensions', 'Chinese mediation'},
          {'US-Israel-Iran conflict', 'Islamabad peace talks', 'Islamabad memorandum', 'Protests over Iranian leadership death'},
          {'Pakistan-China strategic dialogue', 'Presidential China visit', 'Pakistan-China diplomatic anniversary', 'Prime ministerial China visit', 'Boundary joint commission'},
          {'Gilgit-Baltistan elections', 'Gilgit-Baltistan chief minister election'}, {'AJK assembly elections', 'AJK prime minister election', 'AJK presidential election'},
          {'Hockey World Cup qualification', 'Hockey World Cup result', 'Asian Games hockey and volleyball medals'}, {'Asian Games cricket medal', 'Asian Games hockey and volleyball medals'},
          {'World Economic Forum', 'Board of Peace accession'}, {'Critical minerals ministerial', 'Minerals investment forum'}, {'Commonwealth boxing medal', 'Asian Games hockey and volleyball medals', 'Asian Games cricket medal'},
          {'Asian Games cricket medal', 'Naval collision'}, {'Monsoon floods', 'NDMA assessment', 'IMF climate review'}]
def related(a, b): return a != b and any(a in g and b in g for g in GROUPS)
def clash(kind, x, y):
    """True if wrong option y could also be read as right next to x."""
    if x == y: return True
    if kind == 'date': return bool(months(x) & months(y))
    xl, yl = x.lower(), y.lower()
    if xl in yl or yl in xl: return True
    if kind == 'place': return any((x == k and y in v) or (y == k and x in v) for k, v in PLACE_IN.items())
    return False
FACT = {}                                         # event -> {date, place, detail, theme}
for s in C:
    f = {}
    for x in s['qs'][:4]:
        k = 'date' if 'when was' in x['q'] else 'place' if 'Which location' in x['q'] else 'detail' if 'Which person' in x['q'] else 'theme'
        f[k] = x['o'][x['a']]
    FACT[s['name']] = f
THEMES = {f['theme'] for f in FACT.values()}
OWNER = {}                                        # fact value -> events it belongs to
for evn, f in FACT.items():
    for v in f.values(): OWNER.setdefault(v, set()).add(evn)
WEAK = {'Legislative Assembly', 'Pakistan hockey team', 'Monsoon rains', 'National Disaster Management Authority', 'Resilience and Sustainability Facility',
        'Shanghai Cooperation Organisation', 'National Counter Terrorism Authority', 'Makkah agreement', 'Trilateral defence arrangement', 'National Assembly',
        'Pakistan Armed Forces', 'Mining sector', 'Trade tariffs', 'Afghanistan', 'Iran', 'China'}
ALIAS = {'Azad Jammu and Kashmir': 'AJK'}
STOP = {'and', 'of', 'the', 'session', 'round'}
def obvious(val, ev, E):
    v = val.lower(); Ex = (E + ' ' + ev).lower().replace('us–', 'united states ').replace('–us', ' united states')
    if val in WEAK or v in Ex or ALIAS.get(val, '~').lower() in Ex: return True
    toks = [t for t in re.findall(r'[a-z0-9]+', v) if t not in STOP and (len(t) >= 3 or t.isdigit())]
    return any(t in Ex for t in toks)
def from_related(ev, val): return any(related(ev, o) for o in OWNER.get(val, ()))
def nm(v): return NAME.get(v, v)
ca = []
for tname, evs in TOPICS:
    qs = []
    for ev in evs:
        s = next(x for x in C if x['name'] == ev); f = FACT[ev]; E = nm(ev); pairs = matches = 0
        for x in s['qs']:
            q, o, a = x['q'], x['o'], x['a']; right = o[a]; wrong = [w for j, w in enumerate(o) if j != a]
            trivial = obvious(right, ev, E)
            if 'when was' in q:
                if any(clash('date', right, w) or from_related(ev, w) for w in wrong): continue
                q = f'When did this take place in 2026: {E}?'
            elif q.startswith('Which location'):
                if trivial or right in VAGUE or any(clash('place', right, w) or from_related(ev, w) for w in wrong): continue
                q = f'Where did this take place: {E}?'
            elif q.startswith('Which person'):
                if trivial or any(clash('detail', right, w) or from_related(ev, w) for w in wrong): continue
                q = f'Which name or detail goes with: {E}?'
            elif q.startswith('Which theme'):
                continue                          # themes are labels, not facts
            elif 'is linked in the notes to the' in q:
                m = re.search(r'to the (date|location|principal detail|theme) “(.+)”', q); kind, val = m.groups()
                kind = {'location': 'place', 'principal detail': 'detail'}.get(kind, kind)
                if kind == 'theme' or val in VAGUE or obvious(val, ev, E) or val.lower() in ('pakistan', 'china', 'saudi arabia', 'united states'): continue
                if any(related(ev, w) or any(clash(kind, val, v) for k2, v in FACT[w].items() if k2 == kind) for w in wrong): continue
                label = {'date': 'the date ', 'place': 'the place ', 'detail': ''}[kind]
                q = f'Which 2026 event is linked to {label}“{val}”?'
                o = [nm(w) for w in o]
            elif q.startswith('Which pair of details'):
                parts = right.split(' / ')
                if pairs >= 1 or any(p in THEMES or p in VAGUE for p in parts): continue
                if any(any(clash(k, p, wp) or from_related(ev, wp) for p in parts for wp in w.split(' / ') for k in ('date', 'place', 'detail')) for w in wrong): continue
                pairs += 1; q = f'Which pair of details goes with: {E}?'
            elif q.startswith('Which event matches both'):
                vals = re.findall(r'“(.+?)”', q)
                if matches >= 1 or any(v in THEMES or v in VAGUE for v in vals): continue
                if any(related(ev, w) or any(clash(k, v, fv) for v in vals for k, fv in FACT[w].items()) for w in wrong): continue
                matches += 1; q = f'Which 2026 event matches both “{vals[0]}” and “{vals[1]}”?'; o = [nm(w) for w in o]
            else:
                raise SystemExit('unknown pattern: ' + q)
            qs.append({'q': q, 'o': o, 'a': a})
    ca.append({'name': tname, 'qs': qs})
    print(f'ca {tname}: {len(qs)}')
import sys; sys.path.insert(0, HERE)
from ca2026_extra import EXTRA                    # Justujuu-written, fact-checked questions on the same events
for t in ca:
    t['qs'] = EXTRA.get(t['name'], []) + t['qs']
    print(f"ca {t['name']}: +{len(EXTRA.get(t['name'], []))} written")
CA_NOTICE = ('Events of 2026 from the Justujuu current-affairs bank. Each event was checked against news reports (Dawn, Reuters, AP, Arab News, '
             'Express Tribune and official statements) in December 2026.')
for t in ca: t['notice'] = CA_NOTICE
# ---------- General: owner's Sports (500) and Nobel Prize (100) banks, Dec 2026 ----------
# inputs/gk2026/sports.docx, nobel.docx. Every answer was checked (ICC, FIFA, FIH, Olympedia, nobelprize.org, news reports).
# Fixes: four questions had a second true option (FIX_OPT); template stems are reworded (STEMS); exact repeats dropped.
def bank(name, heads):
    out, sec, cur = [], None, None
    for l in lines(name):
        if l in heads: sec = l; continue
        m = re.match(r'^(\d+)\.\s+(.*)', l)
        if m: cur = {'n': int(m[1]), 'sec': sec, 'q': m[2], 'opt': ''}; out.append(cur); continue
        if cur and l.startswith('Answer:'): cur['ans'] = l[7:].strip(); continue
        if cur and re.match(r'^[A-D]\.\s', l): cur['opt'] += ' ' + l
    for c in out:
        o, pos, st = ' ' + c.pop('opt').replace('|', ' '), [], 0
        for x in 'ABCD':
            m = re.compile(r'\s' + x + r'\.\s').search(o, st); pos.append(m.start()); st = m.end()
        pos.append(len(o))
        c['o'] = [o[pos[k]:pos[k + 1]].strip()[2:].strip() for k in range(4)]
        a = re.match(r'([A-D])\.\s*(.*)', c.pop('ans')); c['a'] = 'ABCD'.index(a[1])
        assert c['o'][c['a']] == a[2].strip(), c
    return out
SP_HEADS = {'Cricket', 'Field Hockey', 'Football', 'Squash', 'Olympic Games', 'Asian Games', 'Commonwealth Games',
            'Tennis, badminton and other sports', 'Additional championships and sports history'}
NB_HEADS = {'History and General Information', 'Nobel Prize and Pakistan', 'Nobel Peace Prize', 'Physics, Chemistry and Medicine',
            'Literature', 'Economic Sciences', 'Recent Awards and Miscellaneous Facts'}
SP_TOPIC = {'Cricket': 'Sports: Cricket', 'Field Hockey': 'Sports: Hockey, Football and Squash', 'Football': 'Sports: Hockey, Football and Squash',
            'Squash': 'Sports: Hockey, Football and Squash', 'Olympic Games': 'Sports: Olympic, Asian and Commonwealth Games',
            'Asian Games': 'Sports: Olympic, Asian and Commonwealth Games', 'Commonwealth Games': 'Sports: Olympic, Asian and Commonwealth Games',
            'Tennis, badminton and other sports': 'Sports: Other Games, Rules and Records', 'Additional championships and sports history': 'Sports: Other Games, Rules and Records'}
FIX_OPT = {274: ('Athletics', 'Hammer throw'), 351: ('Golf', 'Sailing'), 450: ('Cortina d’Ampezzo', 'Sapporo'), 486: ('2020', '2012')}
DROP = {478}                                     # "In which year was Pakistan’s 1992 World Cup victory recorded?" gives the answer away
STEMS = {51: 'How many balls are there in a standard over?', 52: 'What is the maximum number of overs per side in an ODI?',
         53: 'What is the maximum number of overs per side in a T20 match?', 54: 'For how many days is a Test match scheduled?',
         55: 'How many players are there in a cricket side?', 56: 'How many stumps make up a wicket?', 57: 'How many bails sit on a wicket?',
         58: 'How long is a cricket pitch, in yards?', 59: 'How many runs are scored for a boundary that crosses the rope along the ground?',
         60: 'How many runs are scored for a hit that clears the boundary on the full?', 151: 'How many players per side are on the field in field hockey?',
         152: 'How many quarters are there in a field hockey match?', 153: 'How long is each quarter in field hockey, in minutes?',
         154: 'How many minutes of regulation play are there in a field hockey match?', 155: 'About how many yards from the goal line is the penalty spot in field hockey?',
         156: 'What is the approximate radius of the shooting circle in field hockey, in metres?', 479: 'In which year did Pakistan play its first Test match?',
         484: 'In which year was the first PSL season held?', 32: 'Who was Player of the Match in the 1992 World Cup final?',
         33: 'Who was Player of the Match in the 2009 T20 World Cup final?', 34: 'Who was Player of the Match in the 2017 Champions Trophy final?',
         35: 'Who was Pakistan’s leading wicket-taker at the 2017 Champions Trophy?', 36: 'Who was Pakistan’s leading run-scorer at the 1992 World Cup?',
         37: 'Who was Pakistan’s leading wicket-taker at the 1992 World Cup?', 31: 'Which Pakistani bowler is credited with the first officially recorded 100 mph delivery?',
         39: 'Who was the first Pakistani woman to take 100 ODI wickets?', 40: 'Who was the first Pakistani woman to score an ODI century?'}
def restem(c):
    q = STEMS.get(c['n'], c['q'])
    q = re.sub(r'^Which winning (team|country|franchise) is associated with the (.+)\?$', r'Which \1 won the \2?', q)
    q = re.sub(r'^Which host country is associated with the (.+)\?$', r'Which country hosted the \1?', q)
    m = re.match(r'^Which (city|city or region) hosted or is scheduled to host the (\d{4})( \(scheduled\))? (.+)\?$', q)
    if m: q = f"Which {m[1]} {'will host' if m[3] else 'hosted'} the {m[2]} {m[4]}?"
    q = re.sub(r'^In which year was Pakistan’s (.+) recorded\?$', r'In which year did Pakistan win its \1?', q)
    q = re.sub(r'^What is the points for (the|a) (.+) in snooker\?$', r'How many points is \1 \2 worth in snooker?', q)
    q = re.sub(r'^What is the number of (.+)\?$', r'What is the number of \1?', q)
    return q
def general():
    from gk_general_extra import EXTRA as GX
    topics = {}
    for fname, heads, tmap in (('sports.docx', SP_HEADS, SP_TOPIC), ('nobel.docx', NB_HEADS, None)):
        if not os.path.exists(os.path.join(SRC, fname)): continue
        seen = set()
        for c in bank(fname, heads):
            if fname == 'sports.docx' and c['n'] in DROP: continue
            if fname == 'sports.docx' and c['n'] in FIX_OPT:
                old, new = FIX_OPT[c['n']]; i = c['o'].index(old); assert i != c['a']; c['o'][i] = new
            q = restem(c) if fname == 'sports.docx' else c['q']
            key = re.sub(r'\W', '', q.lower())
            if key in seen: continue
            seen.add(key)
            topics.setdefault(tmap[c['sec']] if tmap else 'Nobel Prizes', []).append({'q': q, 'o': c['o'], 'a': c['a']})
    order = ['Sports: Cricket', 'Sports: Hockey, Football and Squash', 'Sports: Olympic, Asian and Commonwealth Games', 'Sports: Other Games, Rules and Records', 'Nobel Prizes']
    out = []
    for n in order:
        if n not in topics: continue
        qs = topics[n] + GX.get(n, [])
        out.append({'name': n, 'qs': qs, 'notice': GEN_NOTICE})
        print(f'general {n}: {len(topics[n])} + {len(GX.get(n, []))} written')
    return out
GEN_NOTICE = ('From the Justujuu sports and Nobel Prize bank. Answers were checked against official records (ICC, FIFA, FIH, Olympedia, '
              'nobelprize.org) and news reports in December 2026; the 2025 and 2026 results are included.')
gen = general()

# ---------- International Organizations: owner's bank (Dec 2026; inputs/gk2026/intlorg.docx: notes on 40 bodies + 1,000 template MCQs) ----------
# Every question is checked against the notes; dropped when a second option could also be right (similar bodies, disputed
# founding years, overlapping Pakistan statuses); repetition trimmed. Statuses checked in Dec 2026 (BRICS and NSG: applied, not admitted).
IO_GROUPS = {
 'Pakistan and the UN System': ['UN', 'WHO', 'UNESCO', 'ILO', 'UNDP', 'UNICEF', 'FAO', 'IAEA', 'ICAO', 'IMO', 'WIPO'],
 'Pakistan and Finance and Trade Bodies': ['IMF', 'WB', 'WTO', 'ADB', 'AIIB', 'IsDB', 'FATF', 'APG', 'G20', 'BRICS'],
 'Pakistan and Regional and Islamic Bodies': ['SCO', 'OIC', 'SAARC', 'ECO', 'D-8', 'ASEAN', 'Commonwealth', 'NAM', 'G-77', 'CICA', 'DCO', 'CP', 'IMCTC'],
 'Pakistan and Security, Law and Science Bodies': ['NATO', 'NSG', 'OPCW', 'PCA', 'ICC', 'INTERPOL', 'CERN']}
IO_YEARS = {'UNESCO': {1945, 1946}, 'IMO': {1948, 1958}, 'ICAO': {1944, 1947}, 'IsDB': {1973, 1975}, 'NSG': {1974, 1975}, 'BRICS': {2006, 2009},
            'AIIB': {2015, 2016}, 'Commonwealth': {1931, 1949}, 'UNDP': {1965, 1966}, 'ECO': {1964, 1985}, 'SCO': {1996, 2001}, 'INTERPOL': {1923, 1956},
            'PCA': {1899, 1900}, 'IMF': {1944, 1945}, 'WB': {1944, 1945}, 'WHO': {1946, 1948}, 'OIC': {1969, 1972}, 'CICA': {1992, 1999},
            'CP': {1950, 1951}, 'WIPO': {1967, 1970}, 'ICC': {1998, 2002}, 'WTO': {1995}, 'IAEA': {1956, 1957}}
IO_SHOW = {'IMO': '1948 (in force 1958)', 'ICAO': '1944 (Chicago Convention)', 'IsDB': '1975 (agreed 1973)', 'NSG': '1975 (after India’s 1974 test)',
           'BRICS': '2009 (first summit)', 'AIIB': '2016 (began work)', 'Commonwealth': '1949 (London Declaration)', 'ECO': '1985 (successor of RCD, 1964)',
           'SCO': '2001 (from the Shanghai Five, 1996)', 'WTO': '1995 (replaced GATT)', 'ICC': '2002 (Rome Statute 1998)', 'OIC': '1969 (charter 1972)'}
IO_SIMILAR = [{'WB', 'ADB', 'AIIB', 'IsDB', 'IMF'}, {'UN', 'NATO', 'SCO', 'CICA', 'IMCTC'}, {'SAARC', 'ECO', 'ASEAN', 'D-8', 'SCO', 'OIC', 'Commonwealth', 'CICA'},
              {'G-77', 'NAM', 'D-8', 'BRICS', 'G20', 'Commonwealth'}, {'IAEA', 'NSG', 'OPCW'}, {'ICC', 'PCA'}, {'FATF', 'APG', 'INTERPOL'},
              {'UNDP', 'UNICEF', 'CP', 'UNESCO'}, {'IMCTC', 'INTERPOL'}, {'WTO', 'ECO', 'SAARC', 'D-8', 'DCO'}]
IO_NOTMEMBER = {'NATO', 'G20', 'ICC', 'BRICS', 'NSG', 'FATF'}
IO_NOTICE = ('From the Justujuu International Organizations bank. Facts checked in December 2026; where books give two founding years, '
             'the notes show both and such year questions are left out.')
def intlorg():
    L = lines('intlorg.docx'); k = L.index('Part II — Practice MCQs')
    orgs, i = {}, L.index('Part I — Brief notes') + 1
    while i < k:
        m = re.match(r'^(.+) \((.+)\)$', L[i])
        f = re.match(r'^Year of origin: (\d{4})\. Headquarters or secretariat: (.+?)\. Its main focus is (.+?)\. Pakistan: (.+?)\.?$', L[i + 1]) if m and i + 1 < k else None
        if f: orgs[m[2]] = {'name': m[1], 'year': int(f[1]), 'hq': f[2], 'focus': f[3], 'pk': f[4]}; i += 2
        else: i += 1
    assert sorted(orgs) == sorted(a for g in IO_GROUPS.values() for a in g), set(orgs) ^ {a for g in IO_GROUPS.values() for a in g}
    by_focus = {o['focus']: a for a, o in orgs.items()}
    yrs = lambda a: IO_YEARS.get(a, {orgs[a]['year']})
    sim = lambda a, b: a != b and any(a in g and b in g for g in IO_SIMILAR)
    qs, cur, c = [], None, None
    for l in L[k + 1:]:
        h = re.match(r'^(\S+) — \d+ questions$', l)
        if h: cur = h[1]; continue
        m = re.match(r'^(\d+)\.\s+(.*)', l)
        if m: c = {'org': cur, 'q': m[2], 'opt': ''}; qs.append(c); continue
        if c and l.startswith('Answer:'): c['ans'] = l[7:].strip(); continue
        if c and re.match(r'^[A-D]\.\s', l): c['opt'] += ' ' + l
    kept, stat = {}, {}
    for c in qs:
        o, pos, st = ' ' + c.pop('opt'), [], 0
        for x in 'ABCD':
            mm = re.compile(r'\s' + x + r'\.\s').search(o, st); pos.append(mm.start()); st = mm.end()
        pos.append(len(o)); opts = [o[pos[j]:pos[j + 1]].strip()[2:].strip() for j in range(4)]
        a = re.match(r'([A-D])\.\s*(.*)', c['ans']); ai = 'ABCD'.index(a[1]); assert opts[ai] == a[2].strip()
        A, q, wrong = c['org'], c['q'], [x for j, x in enumerate(opts) if j != ai]
        if len(set(opts)) < 4: continue
        kind, ok = None, True
        if (mm := re.match(r'^What is the full name of (\S+)\?$', q)):
            kind = 'name'; ok = opts[ai] == orgs[mm[1]]['name']
        elif (mm := re.match(r'^Which institution corresponds to (.+)\?$', q)):
            t = mm[1]
            if t in by_focus:
                kind = 'focus2'; ok = opts[ai] == by_focus[t] and not any(sim(by_focus[t], w) for w in wrong); q = f'Which organisation’s main focus is {t}?'
            else:
                kind = 'acr'; ok = orgs[opts[ai]]['name'] == t; q = f'What is the short form of {t}?'
        elif (mm := re.match(r'^What is the year of origin of (\S+)\?$', q)):
            kind = 'year'; X = mm[1]; ok = int(opts[ai]) == orgs[X]['year'] and not any(w.isdigit() and int(w) in yrs(X) for w in wrong)
        elif (mm := re.match(r'^What is the headquarters or secretariat of (\S+)\?$', q)):
            kind = 'hq'; X = mm[1]; ok = opts[ai] == orgs[X]['hq']; q = f'Where is the headquarters or secretariat of {X}?'
            if orgs[X]['hq'].startswith('No permanent'): q = f'Where is the permanent headquarters of {X}?'
        elif (mm := re.match(r'^What is the main focus of (\S+)\?$', q)):
            kind = 'focus'; X = mm[1]; ok = opts[ai] == orgs[X]['focus'] and not any(sim(X, by_focus.get(w, '')) for w in wrong)
            opts = [x[0].upper() + x[1:] for x in opts]
        elif (mm := re.match(r'^What is the Pakistan status of (\S+)\?$', q)):
            kind = 'pk'; X = mm[1]; ans = opts[ai]; q = f'What is Pakistan’s status in {X}?'
            ok = ans == orgs[X]['pk'] and ans not in ('Member', 'Programme partner', 'Contracting party')
            if any(w == 'Member' for w in wrong) and X not in IO_NOTMEMBER: ok = False
            if X in IO_NOTMEMBER and any(w.startswith(('Not a', 'Applied')) for w in wrong): ok = False
            if X == 'IAEA' and 'Founding member' in wrong: ok = False
        elif (mm := re.match(r'^Which pair correctly identifies the institutional seat of (\S+) and (\S+), respectively\?$', q)):
            kind = 'pairhq'; X, Y = mm[1], mm[2]; ok = opts[ai] == f"{orgs[X]['hq']} / {orgs[Y]['hq']}"
            q = f'Which pair correctly gives the headquarters of {X} and {Y}, in that order?'
        elif (mm := re.match(r'^Which pair correctly states the main focus of (\S+) and (\S+), respectively\?$', q)):
            kind = 'pairfocus'; X, Y = mm[1], mm[2]; ok = opts[ai] == f"{orgs[X]['focus']} / {orgs[Y]['focus']}"
            for w in wrong:
                p = w.split(' / ')
                if len(p) != 2 or sim(X, by_focus.get(p[0], '')) or sim(Y, by_focus.get(p[1], '')): ok = False
            q = f'Which pair correctly gives the main focus of {X} and {Y}, in that order?'
        elif (mm := re.match(r'^Which institution has an? (earlier|later) year of origin than (\S+)\?$', q)):
            kind = 'cmp'; X, later = mm[2], mm[1] == 'later'; yx = yrs(X)
            def surely(b): return min(yrs(b)) > max(yx) if later else max(yrs(b)) < min(yx)
            def never(b): return max(yrs(b)) <= min(yx) if later else min(yrs(b)) >= max(yx)
            ok = surely(opts[ai]) and all(never(w) for w in wrong)
            q = f'Which of these was founded {"later" if later else "earlier"} than {X}?'
        else:
            raise SystemExit('unknown stem: ' + q)
        stat[kind, ok] = stat.get((kind, ok), 0) + 1
        if not ok: continue
        lim = {'pairhq': 2, 'pairfocus': 2, 'cmp': 3}.get(kind, 9)
        key = (A, kind)
        if sum(1 for x in kept.get(A, []) if x[0] == kind) >= lim: continue
        if any(x[1]['q'] == q and x[1]['o'][x[1]['a']] == opts[ai] for x in kept.get(A, [])): continue
        kept.setdefault(A, []).append((kind, {'q': q, 'o': opts, 'a': ai}))
    print('intlorg checks (kind, passed): ', sorted(stat.items()))
    out = []
    for tname, members in IO_GROUPS.items():
        rows = ''.join(f"<tr><td><b>{html.escape(orgs[a]['name'])}</b> ({html.escape(a if a != 'CP' else 'Colombo Plan')})</td><td>{IO_SHOW.get(a, orgs[a]['year'])}</td>"
                       f"<td>{html.escape(orgs[a]['hq'])}</td><td>{html.escape(orgs[a]['focus'][0].upper() + orgs[a]['focus'][1:])}</td><td>{html.escape(orgs[a]['pk'])}</td></tr>" for a in members)
        note = ('<p>The bodies below in brief: when each was founded, where it is based, what it does, and where Pakistan stands. '
                'Learn the Pakistan column well: PMS and CSS often ask about Pakistan’s membership and role.</p>'
                f'<table><thead><tr><th>Organisation</th><th>Founded</th><th>Headquarters</th><th>Main focus</th><th>Pakistan</th></tr></thead><tbody>{rows}</tbody></table>')
        tq = [x[1] for a in members for x in kept.get(a, [])]
        out.append({'name': tname, 'qs': tq, 'notice': IO_NOTICE, 'notes': note})
        print(f'intlorg {tname}: {len(tq)}')
    return out
io = intlorg() if os.path.exists(os.path.join(SRC, 'intlorg.docx')) else []

json.dump({'Geography': geo, 'Current Affairs': ca, **({'General': gen} if gen else {}), **({'International Organizations': io} if io else {})}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('geo', sum(len(t['qs']) for t in geo), 'ca', sum(len(t['qs']) for t in ca))
