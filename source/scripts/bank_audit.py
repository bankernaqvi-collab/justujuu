"""Justujuu question-bank audit, run by build.py on every build (Dec 2026, owner's audit request).

Passes, in order, over every subject (and the past papers):
  1. audit_fixes.json  - hand corrections: edit a question, drop it, or add new ones (dated facts that changed).
  2. grammar           - rewrites of machine-made question templates into plain English (and, after the
                         dedupe, a topic-aware 'polish' of the rest: articles, tense, capitals).
  3. clarify           - the same question asked with answers of different kinds (a year in one, a place in
                         another) gets "which year" / "where" so the question has one right answer.
  4. dedupe            - within a subject, the same fact asked twice (same answer, near-identical wording)
                         is kept once.
  5. explanations      - a one-line explanation for template questions whose answer can be stated as a fact
                         sentence safely (former names, abbreviations, capitals, founding years...).
  6. references        - questions that quote a named report or census get that source as their reference.
  7. levels            - every question gets a level: 1 Basic, 2 Intermediate, 3 Advanced (rule-based estimate,
                         to be refined with students' scores when accounts move to Firebase).
Each pass counts what it did; build.py prints the counts.
"""
import json, os, re, collections

HERE = os.path.dirname(os.path.abspath(__file__))
STAT = collections.Counter()
YEAR = re.compile(r'^(1[0-9]{3}|20[0-9]{2})$')
NUM = re.compile(r'^[-+]?[\d,]*\.?\d+\s*(%|m|km|kg|years?|days?|members?|judges)?$', re.I)


def norm(x):
    return re.sub(r'\s+', ' ', re.sub(r'[^\w\s]', ' ', str(x).lower())).strip()


# ---------- 2. grammar: machine-made templates ----------
GRAMMAR = [
    (re.compile(r'^In current economic reporting, what does (.+?) refer to\?$'), r'What does \1 stand for?'),
    (re.compile(r'^Which (?:fact|date or number|location or number) is associated with (.+?)\?$'), r'\1:'),
    (re.compile(r'^Who is associated with (.+?)\?$'), r'Identify the person: \1.'),
    (re.compile(r'^Which function is associated with (.+?)\?$'), r'What is the main function of \1?'),
    (re.compile(r'^Which development concept is described by (.+?)\?$'), r'Which development concept means: \1?'),
    (re.compile(r'^What is the year of origin of (.+?)\?$'), r'In which year was \1 founded?'),
    (re.compile(r'^In which year did this event take place: (.+?)\?$'), r'In which year did this happen: \1?'),
    (re.compile(r'^In which year did (?!this )(.+?) take place\?$'), r'In which year did this happen: \1?'),
    # wrong ordinals such as "61th", "62th", "63th" (keep 11th, 12th, 13th)
    (re.compile(r'\b(\d*[02-9]|)1th\b'), r'\g<1>1st'),
    (re.compile(r'\b(\d*[02-9]|)2th\b'), r'\g<1>2nd'),
    (re.compile(r'\b(\d*[02-9]|)3th\b'), r'\g<1>3rd'),
    # "A office" / "A archive" in the HAT passage templates
    (re.compile(r'^A (office|archive)\b'), r'An \1'),
]


PASTQ = re.compile(r'^(Adapted from p|P)ast paper')   # review of 25 Dec 2026: past-paper questions keep FPSC's wording

def grammar(q):
    if PASTQ.match(q.get('src') or ''): return
    for rx, rep in GRAMMAR:
        new = rx.sub(rep, q['q'])
        if new != q['q']:
            new = new[0].upper() + new[1:]
            q['q'] = new
            STAT['grammar: template rewritten'] += 1
            return


# ---------- 2b. polish: topic-aware rewrites of the remaining machine templates (Dec 2026, owner's list item 3) ----------
ORD = ('First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|Eleventh|Twelfth|Thirteenth|Fourteenth|Fifteenth'
       '|Sixteenth|Seventeenth|Eighteenth|Nineteenth|Twentieth')
THE_INIT = ('UN|IMF|WTO|OIC|SCO|ECO|ADB|AIIB|IsDB|WHO|ILO|ICJ|IAEA|EU|AU|GCC|FATF|APG|NAM|IDB|ITU|IOM|UNDP|UNEP|D-8|G20|G7|IFAD|FAO'
            '|IMO|ICAO|UPU|WMO|IPU|IFC|IDA|IBRD|MIGA|ICSID|NDB|CICA|ICC|WFP|UNHCR|UNFPA|UNCTAD|UNIDO|OHCHR|IOC|AMF|CPEC|SBP|ECP|FBR|NFC')
HEADS = ('Council|Charter|Convention|Bank|Fund|University|Organization|Organisation|Treaty|Agreement|Conference|Summit|summit|Programme'
         '|Commission|Court|Union|Forum|Assembly|Secretariat|Protocol|Amendment|Articles|Facility|Trust|Agency|Centre|Center|Institute'
         '|Corporation|Committee|Declaration|Pact|Revolution|Empire|Republic|Movement|Crisis|Office|Authority|Board|Ombudsman|Framework'
         '|Index|Partnership|Initiative|Group|Association|Federation|Community|Development|League|Act|Resolution|Plan|Accord|Accords|Mission'
         '|Congress|movement|Movement|Instrument|Panel|Goals|Covenants|Services|Nations|Constitution|Report|Wall|Address')
FIRSTW = ('War|Battle|Treaty|Fall|Partition|Siege|Conquest|Accession|Migration|Hijrah|Battles|Death|Signing|Compilation|Farewell'
          '|Opening|Construction|Unification|Fourth|Original|Second|Third|First|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|Great|Cold|Industrial'
          '|Soviet|German|French|Russian|American|Chinese|Cuban|Arab|Ottoman|Mughal|Berlin|Suez|Korean|Vietnam|Gulf|Iran|Iraq|Islamic'
          '|Universal|Convention|Declaration|Sustainable|League|United|European|Indian|Khilafat|Special|Rapid|International|Cairo'
          '|People’s|Permanent|Accession|Heavily|Euro|\\d+(?:st|nd|rd|th)')
_THE_RX = re.compile(rf'^(?:.+ (?:Conference|Convention|Agreement|Declaration) on .+|(?:{ORD}|Original|New|Revised|Present|Largest)\b|(?:{THE_INIT})\b(?!’s|\'s)|.*\b(?:{HEADS})$|(?:{FIRSTW})\b(?!’s|\'s))')
_ORD_LOW = re.compile(rf'^({ORD}|Original|New|Revised|Present|Largest)\b')


def the_(x):
    """Put "the" before an event or body name that needs it ("Second World War" -> "the Second World War")."""
    if x == 'Organization': return 'the organisation'
    if x.startswith('Euro '): return 'euro ' + x[5:]
    if re.match(r'(?i)^(the|a|an)\b', x) or (re.search(r'’s\b|\'s\b', x.split(' ')[0]) and not x.startswith('People’s')) \
       or not _THE_RX.match(x): return x
    if re.match(r'^(Pakistan|India|China|Iran|Columbus|Muhammad|Quaid|Allama|Jinnah|Iqbal|UN Women|Magna Carta)\b', x): return x
    # "first General Assembly session", "thirteenth NAM summit" - but "the First World War" keeps its capitals
    if re.search(r'\b[a-z]{3,}\b', x) or re.match(r'^(Original|New|Present|Largest)\b', x): x = _ORD_LOW.sub(lambda m: m[1].lower(), x)
    return 'the ' + x


PAST = {'began': 'begin', 'reached': 'reach', 'ended': 'end', 'fell': 'fall', 'landed': 'land', 'started': 'start', 'won': 'win',
        'collapsed': 'collapse', 'broke out': 'break out', 'took effect': 'take effect', 'entered into force': 'enter into force',
        'came into force': 'come into force', 'joined': 'join', 'left': 'leave', 'withdrew': 'withdraw'}
PASSIVE = ('proclaimed|dissolved|established|founded|signed|launched|abolished|adopted|formed|created|introduced|unified|partitioned'
           '|assassinated|opened|set up|inaugurated|declared|ratified|renamed|enacted|approved|issued|elected|discovered|invented|built'
           '|held|sealed|admitted|published|enlarged|circulated|passed|conducted|tested|discontinued|delivered')
_PAST_RX = '|'.join(sorted(map(re.escape, PAST), key=len, reverse=True))

DESC_TOPIC = {   # "Which description correctly matches X?" by topic: (stem, article rule)
    'World Geography: Mountains and Peaks': 'loc', 'World Geography: Rivers and Waterfalls': 'river',
    'World Geography: Oceans, Seas and Gulfs': 'the', 'World Geography: Deserts and Plateaus': 'desert',
    'World Geography: Lakes and Glaciers': 'lake', 'World Geography: Straits, Canals and Channels': 'the',
    'World Geography: Islands and Peninsulas': 'pen', 'Geography of Pakistan': 'pak', 'Countries and Capitals': 'cap',
    'Solar System and Astronomy': 'sky', 'Climate, Atmosphere and Winds': 'term', 'Earth, Earthquakes and Volcanoes': 'term'}
PROPER_TERMS = {'Pangaea', 'Panthalassa', 'Laurasia', 'Gondwana', 'Moho', 'Gutenberg discontinuity', 'Lehmann discontinuity',
                'Love waves', 'Rayleigh waves', 'P waves', 'S waves', 'El Niño', 'La Niña', 'Foehn', 'Mistral', 'Sirocco',
                'Harmattan', 'Loo'}
SKY_TERMS = {'Photosphere', 'Corona', 'Chromosphere', 'Solar wind', 'Perihelion', 'Aphelion', 'Perigee', 'Apogee', 'Solar eclipse',
             'Lunar eclipse', 'Light-year', 'Astronomical unit'}
THE_COUNTRY = {'Maldives', 'United Arab Emirates', 'Philippines', 'United States', 'United Kingdom', 'Netherlands', 'Bahamas',
               'Gambia', 'Czech Republic', 'Central African Republic', 'Dominican Republic', 'Comoros', 'Solomon Islands'}


def _be(x):
    return 'were' if re.search(r'(Goals|Covenants|coins|tests|Accords)$', x) else 'was'


HAPPEN_VERB = [(r'\bAct$', 'was {x} passed'), (r'\bAddress$', 'was {x} delivered'), (r'\b(Treaty|Agreement|Pact|Accord)$', 'was {x} signed'),
               (r'Tashkent Declaration$', 'was {x} signed'), (r'\b(Resolution|Constitution of Pakistan|Declaration)$', 'was {x} adopted'),
               (r'\bReport\b.*$', 'was {x} published'), (r'\bproposal\b', 'was {x} made'),
               (r'\b(Mission|Conference|War|Summit|summit|Partition|tests|allocation|Crisis|Revolution|movement|session|Independence)\b', 'did {x} take place')]


def _happen(x):
    t = the_(x)
    for rx, f in HAPPEN_VERB:
        if re.search(rx, x):
            v = f.format(x=t)
            return f'In which year {v.replace("was ", _be(x) + " ", 1) if v.startswith("was ") else v}?'
    return f'In which year did this happen: {t}?'


def _desc(x, kind):
    if kind == 'cap':
        return f'What is the capital of {"the " + x if x in THE_COUNTRY else x}?'
    if kind == 'term' or (kind == 'sky' and x in SKY_TERMS):
        t = x if x in PROPER_TERMS else x[0].lower() + x[1:]
        return f'What is meant by “{t}”?'
    if kind == 'sky':
        n = {'Sun': 'the Sun', 'Moon': 'the Moon', 'Halley comet': 'Halley’s Comet'}.get(x, x)
        if re.search(r'\b(Belt|Cloud|Way|Galaxy|belt)$', n): n = 'the ' + n
        return f'Which of these correctly describes {n}?'
    if kind == 'river':
        n = x if x.endswith('Falls') else 'the ' + x if x.endswith('River') else f'the {x} River'
    elif kind == 'the':
        n = 'the ' + x
    elif kind == 'desert':
        n = 'the ' + (x if re.search(r'(Desert|Plateau|Highlands|Altiplano|Central)$', x) else x + ' Desert')
    elif kind == 'lake':
        n = x if x.startswith(('Lake ', 'Issyk')) else 'the ' + x
    elif kind == 'pen':
        n = 'the ' + x if x.endswith('Peninsula') else x
    elif kind == 'pak':
        n = 'the ' + x if re.search(r'\b(Pass|Range|Hills|Coast)$', x) else x
    else:
        n = x
    return f'Which of these correctly describes or locates {n}?'


def _low(x):
    """Lower-case a common term written with a capital ("Materiality" -> "materiality"), but not names or abbreviations."""
    return x[0].lower() + x[1:] if re.match(r'^[A-Z][a-z][a-z\- ]*$', x) else x


POLISH = [
    # straits: "associated with Alaska–Russia separation"
    (r'^Which strait, canal or channel is associated with (.+?)–(.+?) separation\?$',
     lambda m: 'Which strait, canal or channel separates {} and {}?'.format(
         *[('the ' + p if re.search(r'(Peninsula|archipelago)$', p) else p) for p in (m[1], m[2])])),
    # "In which year did German Empire proclaimed occur?"
    (rf'^In which (Hijri )?year did (.+?) ({PASSIVE})( .+?)? occur\?$',
     lambda m: f'In which {m[1] or ""}year {_be(m[2])} {the_(m[2])} {m[3]}{m[4] or ""}?'),
    (rf'^In which (Hijri )?year did (.+?) ({_PAST_RX})( .+?)? occur\?$',
     lambda m: f'In which {m[1] or ""}year did {the_(m[2])} {PAST[m[3]]}{m[4] or ""}?'),
    (r'^In which year did (.+?)’s (first )?(Olympic (?:gold|silver|bronze|medal)) occur\?$',
     lambda m: f'In which year did {m[1]} win {"its first " if m[2] else ""}{m[3]}?'),
    (r'^In which year did Pakistan’s (first )?(Olympic debut|Winter Olympics appearance) occur\?$',
     lambda m: f'In which year did Pakistan make its {m[1] or ""}{m[2]}?'),
    (r'^In which year did (.+Declaration of Independence) occur\?$', lambda m: f'In which year was {the_(m[1])} adopted?'),
    (r'^In which (Hijri )?year did (.+) occur\?$', lambda m: f'In which {m[1] or ""}year did {the_(m[2])} take place?'),
    # "In which year did this happen: Fourth NAM summit at Algiers?"
    (rf'^In which year did this happen: ((?:{ORD}|\d+(?:st|nd|rd|th))\b.*?) (at|in) ([^?]+)\?$',
     lambda m: f'In which year was {the_(m[1])} held {m[2]} {m[3]}?'),
    (r'^In which year did this happen: (.+? (?:Conference|Summit|summit|Congress|meeting|Meeting|session|Session)) (at|in) ([^?]+)\?$',
     lambda m: f'In which year was {the_(m[1])} held {m[2]} {m[3]}?'),
    (r'^In which year did this happen: (.+?) established (the framework for .+|responsibility to protect .+)\?$',
     lambda m: f'In which year did {the_(m[1])} establish {m[2]}?'),
    (r'^In which year did this happen: 19th summit scheduled in Islamabad was postponed\?$',
     lambda m: 'In which year was the 19th SAARC summit, due in Islamabad, postponed?'),
    (rf'^In which year did this happen: (.+?) ({PASSIVE})( .+?)?\?$',
     lambda m: f'In which year {_be(m[1])} {the_(m[1])} {m[2]}{m[3] or ""}?'),
    (rf'^In which year did this happen: (.+?) ({_PAST_RX})( .+?)?\?$',
     lambda m: f'In which year did {the_(m[1])} {PAST[m[2]]}{m[3] or ""}?'),
    (r'^In which year did this happen: (.+)\?$', lambda m: _happen(m[1])),
    # Hijri months, capitals of ordinals
    (rf'^Which Hijri month is ({ORD}) in the calendar\?$', lambda m: f'Which Hijri month is the {m[1].lower()} in the calendar?'),
    (r'^(.+?) is chiefly remembered as a what\?$', lambda m: f'What is {m[1]} chiefly remembered as?'),
    (r'^Which news agency is based in (United .+)\?$', lambda m: f'Which news agency is based in the {m[1]}?'),
    (r'^Which term names the study or practice of: ([A-Z][a-z ]+)\?$', lambda m: f'Which term names the study or practice of {m[1].lower()}?'),
    (r'^What is the SI unit of ([A-Z][a-z ]+)\?$', lambda m: f'What is the SI unit of {m[1].lower()}?'),
    (r'^What is the chemical formula or symbol for ([A-Z][a-z ]+)\?$', lambda m: f'What is the chemical formula or symbol for {m[1].lower()}?'),
    (r'^What is a principal function of the ([A-Z][a-z ]+)\?$', lambda m: f'What is a principal function of the {m[1].lower()}?'),
    (r'^What does ([A-Z][a-z]+(?: [a-z]+)?) (mean|refer to)\?$', lambda m: f'What does “{_low(m[1])}” {m[2]}?'),
    (r'^Which (statement best describes|description defines) ([A-Z][a-z][a-z\- ]*)\?$', lambda m: f'Which {m[1]} {_low(m[2])}?'),
    # full names of bodies need "the"
    (r'^(Which abbreviation (?:denotes|stands for|refers to)|What is the short form of|What is the principal role of'
     r'|Which subject is (?:addressed|covered) by|Where is the headquarters(?: or secretariat)? of) ((?!the )(?:[A-Z][\w’\'-]*\s?(?:of |and |for |on |the )*)+?)\?$',
     lambda m: f'{m[1]} {"the " + m[2] if re.search(rf"\b(?:{HEADS}|Nations|Programme|Union|Secretariat)$", m[2]) else m[2]}?'),
    (r'^Where is ((?!the )[A-Z][^?]*?) (headquartered|based|headquartered or based)\?$',
     lambda m: f'Where is {"the " + m[1] if re.search(rf"\b(?:{HEADS}|Nations|Programme)$", m[1]) else m[1]} {m[2]}?'),
]
POLISH = [(re.compile(r), f) for r, f in POLISH]
_INIT_RX = re.compile(rf'\b(of|in|than|by|and|was|is|joined|from) ({THE_INIT})(?=\?|,| and | founded| headquartered| based| in that)')


# noun fragments left by older templates ("ECO Secretariat location:") written as questions
POLISH_EXACT = {
    "Permanent Security Council members:": "How many permanent members does the UN Security Council have?",
    "NAM Coordinating Bureau location:": "Where is the NAM Coordinating Bureau located?",
    "NAM Science and Technology Centre location:": "Where is the NAM Science and Technology Centre located?",
    "NAM Centre for South-South Technical Cooperation location:": "Where is the NAM Centre for South-South Technical Cooperation located?",
    "First NAM summit host city:": "Which city hosted the first NAM summit?",
    "First SDR allocation year:": "In which year did the IMF make its first SDR allocation?",
    "Pakistan membership date:": "On which date did Pakistan become a member of the IMF?",
    "IMF headquarters:": "Where is the IMF headquartered?",
    "Bretton Woods location:": "Bretton Woods, where the 1944 conference that created the IMF met, is in which US state?",
    "Which SCO-related fact is associated with Shanghai Five membership count?": "How many members did the Shanghai Five have?",
    "Which SCO-related fact is associated with SCO Secretariat location?": "Where is the SCO Secretariat located?",
    "Which SCO-related fact is associated with Working languages?": "What are the working languages of the SCO?",
    "Which SCO-related fact is associated with SCO founding date?": "On which date was the SCO founded?",
    "Which SCO-related fact is associated with 2026 Secretary-General?": "As of December 2026, who is the SCO Secretary-General?",
    "Which SCO-related fact is associated with 2024 Council of Heads of Government meeting host?": "Which city hosted the 2024 meeting of the SCO Council of Heads of Government?",
    "Which SCO-related fact is associated with Membership count after Belarus joined?": "How many member states did the SCO have after Belarus joined?",
    "Which SCO-related fact is associated with RATS Executive Committee location?": "Where is the Executive Committee of the SCO's Regional Anti-Terrorist Structure (RATS) located?",
    "Which SCO-related fact is associated with 2026–2027 SCO Tourism and Cultural Capital?": "Which city is the SCO Tourism and Cultural Capital for 2026–2027?",
    "Which SCO-related fact is associated with Founding membership count?": "How many founding members did the SCO have?",
    "Which SCO-related fact is associated with Charter signing date?": "On which date was the SCO Charter signed?",
    "Which SCO-related fact is associated with Pakistan full membership summit?": "At which summit did Pakistan become a full member of the SCO?",
    "Official language:": "What is the official language of SAARC?",
    "Founding membership count:": "How many founding members did the ECO have?",
    "30th Council of Ministers meeting date:": "On which date did the ECO Council of Ministers hold its 30th meeting?",
    "ECO Cultural Institute headquarters:": "Where is the ECO Cultural Institute headquartered?",
    "ECO working language:": "What is the working language of the ECO?",
    "ECO Secretariat location:": "Where is the ECO Secretariat located?",
    "ECO Trade and Development Bank headquarters:": "Where is the ECO Trade and Development Bank headquartered?",
    "ECO Science Foundation headquarters:": "Where is the ECO Science Foundation headquartered?",
    "Rare earth elements number:": "How many elements are counted as rare earth elements?",
    "The UN's official languages number:": "How many official languages does the UN have?",
    "The 2026 title was Spain’s FIFA World Cup win number:": "With its 2026 title, how many FIFA World Cups had Spain won?"
}


def polish(q, topic):
    if PASTQ.match(q.get('src') or ''): return
    s = q['q']
    if s in POLISH_EXACT:
        q['q'] = POLISH_EXACT[s]; STAT['grammar: template polished'] += 1; return
    if re.match(r'^Which (OIC|ECO)-related (institution|city) is ', s):
        s2 = re.sub(r'^Which OIC-related institution', 'Which OIC institution', s)
        s2 = re.sub(r'^Which ECO-related city is in', 'Which of these ECO cities is in', s2)
        q['q'] = s2; STAT['grammar: template polished'] += 1; return
    m = re.match(r'^Which description correctly matches (.+)\?$', s)
    if m and topic in DESC_TOPIC:
        new = _desc(m[1], DESC_TOPIC[topic])
    else:
        new = s
        for rx, f in POLISH:
            m = rx.match(s)
            if m: new = f(m); break
    new = _INIT_RX.sub(r'\1 the \2', new)
    if new != s:
        q['q'] = new[0].upper() + new[1:]
        STAT['grammar: template polished'] += 1


# ---------- 5. explanations from safe templates ----------
def _fact(q):
    s, a = q['q'].strip(), str(q['o'][q['a']]).strip()
    rules = [
        (r'^What is the present name of the (?:country|city) formerly called (.+)\?$', lambda m: f'{m[1]} is now called {a}.'),
        (r'^What (?:does|did) (.+?) stand for(?: in the .+ context)?\?$', lambda m: f'{m[1]} stands for {a}.'),
        (r'^What is the full name of (.+)\?$', lambda m: f'{m[1]} stands for {a}.'),
        (r'^What is the short form of (.+)\?$', lambda m: f'{a} is the short form of {m[1]}.'),
        (r'^Which abbreviation (?:denotes|stands for|refers to) (.+)\?$', lambda m: f'{a} is the abbreviation of {m[1]}.'),
        (r'^What is the capital of (.+)\?$', lambda m: f'{a} is the capital of {m[1]}.'),
        (r'^What is the currency of (.+)\?$', lambda m: f'The currency of {m[1]} is: {a}.'),
        (r'^Where is (.+) headquartered\?$', lambda m: f'{m[1]} is headquartered in {a}.'),
        (r'^Where is the headquarters(?: or secretariat)? of (.+)\?$', lambda m: f'The headquarters of {m[1]}: {a}.'),
        (r'^In which year was (.+) founded\?$', lambda m: f'{m[1]} was founded in {a}.'),
        (r'^What is the chemical formula or symbol for (.+)\?$', lambda m: f'The chemical symbol or formula for {m[1]} is {a}.'),
        (r'^What is the SI unit of (.+)\?$', lambda m: f'The SI unit of {m[1][0].lower() + m[1][1:]} is the {a.lower()}.'),
        (r'^On which date is (.+) observed(?: annually)?\?$', lambda m: f'{m[1]} is observed on {a}.'),
        (r'^Which work was authored by (.+)\?$', lambda m: f'{a} is a work by {m[1]}.'),
        (r'^Who wrote (.+)\?$', lambda m: f'{m[1]} was written by {a}.'),
        (r'^Choose the (?:closest )?synonym of ([A-Z][A-Za-z-]+)[.:]?$', lambda m: f'{m[1].capitalize()} and {a.lower()} have nearly the same meaning.'),
        (r'^Choose the word most nearly SIMILAR to ([A-Z][A-Za-z-]+)\.?$', lambda m: f'{m[1].capitalize()} and {a.lower()} have nearly the same meaning.'),
        (r'^Choose the (?:closest )?antonym of ([A-Z][A-Za-z-]+)[.:]?$', lambda m: f'{a.capitalize()} is the opposite of {m[1].lower()}.'),
        (r'^Choose the word most nearly OPPOSITE to ([A-Z][A-Za-z-]+)\.?$', lambda m: f'{a.capitalize()} is the opposite of {m[1].lower()}.'),
    ]
    for rx, f in rules:
        m = re.match(rx, s)
        if m: return f(m)
    return None


def explain(q):
    if q.get('ex') or not isinstance(q.get('o'), list) or re.search(r'[؀-ۿ]', q['q']): return
    f = _fact(q)
    if f:
        q['ex'] = f[0].upper() + f[1:]; STAT['explanations: fact sentence added'] += 1


# ---------- 6. references for named reports and official data ----------
REFS = [
    (r'Census 2023|2023 census', 'Pakistan Bureau of Statistics, 7th Population and Housing Census 2023 (pbs.gov.pk)'),
    (r'Global Hunger Index', 'Global Hunger Index report for the year named (globalhungerindex.org)'),
    (r'Global Gender Gap', 'World Economic Forum, Global Gender Gap Report for the year named (weforum.org)'),
    (r'Human Development Report|Human Development Index', 'UNDP, Human Development Report (hdr.undp.org)'),
    (r'Corruption Perceptions Index', 'Transparency International, Corruption Perceptions Index (transparency.org)'),
    (r'IQAir', 'IQAir, World Air Quality Report for the year named (iqair.com)'),
    (r'Climate Risk Index', 'Germanwatch, Climate Risk Index (germanwatch.org)'),
    (r'Economic Survey', 'Finance Division, Pakistan Economic Survey for the year named (finance.gov.pk)'),
    (r'SDG Index', 'Sustainable Development Report, SDG Index (dashboards.sdgindex.org)'),
    (r'Aqueduct', 'World Resources Institute, Aqueduct Water Risk Atlas (wri.org)'),
    (r'(?:IT|ICT)(?: and IT-enabled services)? exports.*FY20', 'State Bank of Pakistan, balance of payments data (sbp.org.pk)'),
    (r'remittances.*FY20|FY20.*remittances', 'State Bank of Pakistan, workers’ remittances data (sbp.org.pk)'),
    (r'policy rate', 'State Bank of Pakistan, monetary policy statements (sbp.org.pk)'),
    (r'current account.*FY20|FY20.*current account', 'State Bank of Pakistan, balance of payments data (sbp.org.pk)'),
    (r'World Heritage', 'UNESCO World Heritage List (whc.unesco.org)'),
    (r'Nobel', 'The Nobel Prize, official site (nobelprize.org)'),
    (r'Article \d+[A-Z]*\b.*Constitution|Constitution.*Article \d+', 'Constitution of the Islamic Republic of Pakistan, 1973 (na.gov.pk)'),
    (r'\bWHO guideline', 'World Health Organization guidelines (who.int)'),
]
REFS = [(re.compile(r, re.I), t) for r, t in REFS]


def reference(q):
    if q.get('ref') or not isinstance(q.get('o'), list): return
    for rx, t in REFS:
        if rx.search(q['q']):
            q['ref'] = t; STAT['references: source added'] += 1; return


# ---------- 7. difficulty levels ----------
BASE = {'Everyday Science': 0, 'Islamic Studies': 0, 'General': 1, 'Geography': 1, 'Pakistan Studies': 1, 'Current Affairs': 1,
        'International Organizations': 1, 'English': 1, 'Urdu': 1, 'Basic Mathematics': 1, 'Biological Sciences': 1,
        'Physical Sciences': 1, 'Environment Studies': 1, 'Food Sciences': 1, 'Computer Science and Information Technology': 1,
        'Accounting, Auditing and Public Finance': 2, 'LAW-GAT': 2, 'Pakistan Economy and Development': 2, 'Constitutional Law': 2,
        'Supreme Court Jobs': 1, 'LAT Past Questions': 1}
EASY = re.compile(r'^(What is the capital of|What is the SI unit|What does .{1,12} stand for|What is the full name of|What is the short form of'
                  r'|Which country has .+ as its capital|What is the currency of|Choose the (closest )?(synonym|antonym)|The SI unit of)', re.I)
HARD = re.compile(r'\b(NOT|EXCEPT|incorrect|correctly matched|in that order|both|neither|least likely|most likely|strengthens|weakens|assumption)\b')
REASON = re.compile(r'\b(why|because|best explains|best describes|most appropriate|statement|implies|infer|conclusion|follows|distinguish|difference between|principle|applies|should|would|scenario|case of)\b', re.I)
DETAIL = re.compile(r'\b(how many votes|which round|lasted|scored|margin|per cent|percent|%|million|billion|crore|lakh|km|metres|\d{1,2} (January|February|March|April|May|June|July|August|September|October|November|December))\b', re.I)


def level(q, subj):
    if q.get('lv0'):                                          # level set by hand (MDCAT audit, 29 Dec 2026)
        q['lv'] = q['lv0']; STAT[f'level {q["lv"]}'] += 1; return
    s = q['q']; o = [str(x) for x in q['o']]; a = o[q['a']]
    sc = BASE.get(subj, 1)
    if subj.startswith(('HAT', 'Mental')) or subj in ('Logical and Analytical Reasoning', 'Reading and Verbal Comprehension',
                                                      'Quantitative and Numerical Processing', 'Problem-Solving and Decision-Making'):
        sc = 1
    if EASY.search(s): sc -= 1
    if HARD.search(s): sc += 1
    if len(s) > 100: sc += 1
    if len(s) > 220 or '\n' in s: sc += 1
    if DETAIL.search(s + ' ' + a): sc += 1
    if YEAR.match(a.strip()):
        yrs = [int(x) for x in o if YEAR.match(x.strip())]
        if len(yrs) == len(o) and max(yrs) - min(yrs) <= 12: sc += 1
    elif len(a) > 2 and sum(1 for x in o if x != a and (a.lower() in x.lower() or x.lower() in a.lower() or a.split()[0] == x.split()[0])) >= 1:
        sc += 1                                              # a wrong option that looks very like the answer
    if q.get('src') and 'PMS' in str(q.get('src')): sc += 1
    if len(re.findall(r'\d+(?:\.\d+)?', s)) >= 3: sc += 1          # several figures: a calculation
    # Standard (site review, 8 Dec 2026): Advanced is kept for questions that need reasoning, a calculation, a long passage or
    # a judgement between statements. A question answered by recalling one fact is Basic or Intermediate, however precise the fact.
    reasoning = (bool(HARD.search(s)) or len(s) > 220 or '\n' in s or bool(REASON.search(s))
                 or (len(re.findall(r'\d+(?:\.\d+)?', s)) >= 3 and subj in ('Accounting, Auditing and Public Finance', 'Pakistan Economy and Development'))
                 or subj.startswith(('HAT', 'Mental')) or subj in ('Logical and Analytical Reasoning', 'Reading and Verbal Comprehension',
                 'Quantitative and Numerical Processing', 'Problem-Solving and Decision-Making', 'Basic Mathematics'))
    if not reasoning: sc = min(sc, 2)
    q['lv'] = 1 if sc <= 1 else 2 if sc == 2 else 3
    STAT[f'level {q["lv"]}'] += 1


# ---------- 1. hand fixes ----------
def load_fixes():
    p = os.path.join(HERE, '..', 'data', 'audit_fixes.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'edit': [], 'drop': [], 'add': []}


def run(data, past):
    F = load_fixes()
    edits = {x['match']: x for x in F.get('edit', [])}
    drops = set(F.get('drop', []))
    used = set()
    for s in data:
        for t in s['topics']:
            keep = []
            for q in t['qs']:
                if not isinstance(q, dict): keep.append(q); continue
                if q['q'] in drops: STAT['hand fixes: dropped'] += 1; used.add(q['q']); continue
                x = edits.get(q['q'])
                if x:
                    used.add(q['q'])
                    if 'q' in x: q['_orig'] = q['q']
                    for k in ('q', 'o', 'a', 'ex', 'ref'):
                        if k in x: q[k] = x[k]
                    STAT['hand fixes: corrected'] += 1
                keep.append(q)
            t['qs'] = keep
    for x in F.get('add', []):
        s = next((s for s in data if s['name'] == x['subject']), None)
        t = s and next((t for t in s['topics'] if t['name'] == x['topic']), None)
        if not t: print('AUDIT WARNING: no topic for added question', x['subject'], '|', x['topic']); continue
        t['qs'].append({k: x[k] for k in ('q', 'o', 'a', 'ex', 'ref') if k in x}); STAT['hand fixes: added'] += 1
    for m in set(edits) | drops:
        if m not in used: print('AUDIT WARNING: fix matched nothing:', m[:90])

    qf = os.path.join(HERE, '..', 'data', 'quality_fixes.json')     # better wrong options, also matched on the polished text
    QF = {(x['q'], x['a']): x['w'] for x in json.load(open(qf, encoding='utf-8'))} if os.path.exists(qf) else {}
    bx = os.path.join(HERE, '..', 'data', 'explanations.json')
    BX = json.load(open(bx, encoding='utf-8')) if os.path.exists(bx) else {}
    # fuller explanations (Dec 2026, owner's list item 6) replace one-line ones that only restated the answer
    rx_ = os.path.join(HERE, '..', 'data', 'explanations_rich.json')
    RX = json.load(open(rx_, encoding='utf-8')) if os.path.exists(rx_) else {}
    for s in data:
        qs = [q for t in s['topics'] for q in t['qs'] if isinstance(q, dict)]
        for q in qs: grammar(q)
        # 3. clarify: one question text, answers of different kinds
        by = collections.defaultdict(list)
        for q in qs: by[norm(q['q'])].append(q)
        for k, grp in by.items():
            kinds = {('year' if YEAR.match(str(q['o'][q['a']]).strip()) else 'other') for q in grp}
            if len(grp) > 1 and len(kinds) > 1 and re.search(r'\bin:?$', grp[0]['q'].strip()):
                for q in grp:
                    a_ = str(q['o'][q['a']]).strip()
                    how = 'in which year?' if YEAR.match(a_) else 'in which month and year?' if re.search(r'\b(1[0-9]{3}|20[0-9]{2})\b', a_) else 'in which place?'
                    q['q'] = re.sub(r'\bin:?$', how, q['q'].strip())
                    STAT['clarified: same question, different kind of answer'] += 1
        # 4. dedupe within the subject
        seen = collections.defaultdict(list)
        for t in s['topics']:
            keep = []
            for q in t['qs']:
                if not isinstance(q, dict) or 'correctly matched' in q['q'] or q.get('img'): keep.append(q); continue
                toks = set(norm(q['q']).split()); ans = norm(q['o'][q['a']]); digs = tuple(re.findall(r'\d+', q['q']))
                dup = False
                for toks2, ans2, digs2 in seen[ans[:24]]:
                    if digs == digs2 and (ans == ans2 or (len(ans) > 3 and (ans in ans2 or ans2 in ans))) and toks and \
                       len(toks & toks2) / len(toks | toks2) >= 0.8:
                        dup = True; break
                if dup: STAT['duplicates removed (same fact, same subject)'] += 1; continue
                seen[ans[:24]].append((toks, ans, digs)); keep.append(q)
            t['qs'] = keep
        for t in s['topics']:
            for q in t['qs']:
                if not isinstance(q, dict): continue
                a_ = q['o'][q['a']]
                x = BX.get(f"{q['q']}|{a_}") or BX.get(f"{q.pop('_orig', None)}|{a_}")
                q0_ = q['q']
                polish(q, t['name'])
                w_ = QF.get((q['q'], str(a_)))
                if w_ and [x for i, x in enumerate(q['o']) if i != q['a']] != w_:
                    it_ = iter(w_); q['o'] = [x if i == q['a'] else next(it_, x) for i, x in enumerate(q['o'])]
                    STAT['better wrong options (matched after polish)'] += 1
                x = x or BX.get(f"{q['q']}|{a_}")              # keys may use the polished text too
                if x and not q.get('ex'): q['ex'] = x; STAT['explanations: written for bank questions'] += 1
                r_ = RX.get(f"{q['q']}|{a_}") or RX.get(f"{q0_}|{a_}")
                if r_: q['ex'] = r_; STAT['explanations: fuller explanation'] += 1
                explain(q); reference(q); level(q, s['name'])
        # a polished stem can repeat another question in the subject word for word: keep the copy in the
        # more specific topic ("Countries and Capitals" rather than the general "Geography" topic)
        broad = lambda tn: tn == s['name'] or tn.startswith(('General Knowledge', 'Mixed'))
        home = {}
        for t in sorted(s['topics'], key=lambda t: broad(t['name'])):
            for q in t['qs']:
                if isinstance(q, dict): home.setdefault((q['q'], str(q['o'][q['a']])), id(q))
        for t in s['topics']:
            keep = []
            for q in t['qs']:
                if isinstance(q, dict) and home.get((q['q'], str(q['o'][q['a']]))) != id(q):
                    STAT['duplicates removed (same fact, same subject)'] += 1; continue
                keep.append(q)
            t['qs'] = keep
    px = os.path.join(HERE, '..', 'data', 'past_explanations.json')
    PX = json.load(open(px, encoding='utf-8')) if os.path.exists(px) else {}
    for s in past:
        for q in s['qs']:
            grammar(q)
            x = PX.get(f"{q.get('src', '')}|{q['q']}")
            if x and not q.get('ex'): q['ex'] = x; STAT['explanations: written for past-paper questions'] += 1
            r_ = RX.get(f"{q['q']}|{q['o'][q['a']]}")
            if r_: q['ex'] = r_; STAT['explanations: fuller (rich) for past-paper questions'] += 1
            explain(q); reference(q); level(q, s.get('name', ''))
    # Sources for current-affairs questions (site review, Dec 2026): source/data/sources.json is a list of
    # {"topic": ..., "match": regex on the question, "ref": "Publication, date (checked ...)"}; the first match gives the question its reference.
    sp = os.path.join(HERE, '..', 'data', 'sources.json')
    if os.path.exists(sp):
        SRC = [(x['topic'], re.compile(x['match'], re.I), x['ref']) for x in json.load(open(sp, encoding='utf-8'))]
        hit = set()
        for s in data:
            for t in s['topics']:
                rules = [(i, r, ref) for i, (tn, r, ref) in enumerate(SRC) if tn == t['name']]
                if not rules: continue
                for q in t['qs']:
                    if not isinstance(q, dict) or q.get('ref'): continue
                    for i, r, ref in rules:
                        if r.search(q['q']) or r.search(str(q['o'][q['a']])):
                            q['ref'] = ref; hit.add(i); STAT['references: news source added'] += 1; break
        for i, (tn, r, ref) in enumerate(SRC):
            if i not in hit: print('AUDIT WARNING: source rule matched nothing:', tn, '|', r.pattern)
    import late_fixes                      # owner's review list of 18 Dec 2026: percentages, repeats, letters
    STAT.update(late_fixes.run(data))
    for m in late_fixes.STEM_FIX:
        if not late_fixes.STAT['hand fixes: stems']: print('AUDIT WARNING: late stem fix matched nothing:', m[:80])
    return STAT
