"""Owner's two banks (Dec 2026) -> source/data/gk2026.json
   inputs/gk2026/geography.docx  (Geography 1,000 MCQs, 12 sections)
   inputs/gk2026/current.docx    (Pakistan Current Affairs 2026, 53 events x 19 template questions)
Run: python3 source/scripts/parse_gk2026.py   (needs pandoc)

Geography: questions kept as written, awkward stems reworded; a question is dropped when a wrong option is also
true (AMBIG list below). Current affairs: every event was checked against news reports (Dec 2026); the template
wording ("according to the notes") is rewritten, the repetitive pair questions are cut to one, and any question
whose wrong options overlap the answer (same month, same place) is dropped."""
import json, os, re, subprocess, random, hashlib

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
json.dump({'Geography': geo, 'Current Affairs': ca}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('geo', sum(len(t['qs']) for t in geo), 'ca', sum(len(t['qs']) for t in ca))
