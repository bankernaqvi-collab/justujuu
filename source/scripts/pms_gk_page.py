"""PMS GK (Paper I, Phase I) page: pms-gk.html. Rewritten 29 Dec 2026 as a full guide: facts, what past papers asked (computed from
the archive), real past questions, the syllabus section by section, a day-by-day plan, marking, FAQ.
Called by build.py: body(e, tbl, paths, papers, ps_url, weights, wa, yt, econ). Every link is checked against the built topics."""
import collections
import re

EXAM = '2027-01-10'
MOCK = 'exams/ppsc-pms-general-knowledge.html'
GROUPS = [('Pakistan: history, politics, people', ('Pakistan Studies',)), ('World affairs and general knowledge', ('General Knowledge', 'Current Affairs')),
          ('Geography', ('Geography',)), ('Everyday science', ('Everyday Science',)), ('Computer and maths', ('Basic Computer Studies', 'Basic Mathematics')),
          ('English, Urdu, Islamic Studies', ('English', 'Urdu', 'Islamic Studies and General Religion'))]

G, PK, PP, CA, IO, GE, EN, UR, IS = 'geography', 'pakistan-studies', 'pre-partition-history', 'current-affairs', 'international-organizations', 'general', 'english', 'urdu', 'islamic-studies'
PH, BI, EV, FO, CS, MA, CL = 'physical-sciences', 'biological-sciences', 'environment-studies', 'food-sciences', 'computer-science-and-information-technology', 'basic-mathematics', 'constitutional-law'

# (letter, name, what to do first, [(subject slug, topic slug or '', label)])
SECTIONS = [
 ('a', 'Current Affairs', 'The longest part of PPSC’s outline: Pakistan’s economy, society and politics, relations with neighbours, the Muslim world and the major powers, the UN and regional bodies, global issues, Kashmir, the Middle East, personalities, sport and culture. The 2026 outline also names cyber laws, artificial intelligence and migration. Learn the background of an issue, not only this month’s news: past papers have asked membership, founding years and who held which office. Pakistan’s history and first office-holders are asked too.',
  [(CA, 'pakistan-current-affairs-2026-diplomacy-and-foreign', '2026: Diplomacy and foreign relations'), (CA, 'pakistan-current-affairs-2026-security-and-defence', '2026: Security and defence'), (CA, 'pakistan-current-affairs-2026-politics-and-governance', '2026: Politics and governance'),
   (CA, 'pakistan-current-affairs-2026-economy-and-finance', '2026: Economy and finance'), (CA, 'pakistan-current-affairs-2026-space-floods-and-environment', '2026: Space, floods and environment'), (CA, 'pakistan-current-affairs-2026-sports', '2026: Sports'),
   (CA, '', 'All Current Affairs topics'), (IO, '', 'International Organizations'), (PK, '', 'Pakistan Studies'), (PP, '', 'Pre-partition history'), ('*', 'international-events.html', 'International Events explained')]),
 ('b', 'Physical Sciences', 'The solar system and universe, natural hazards, energy, basic physics and chemistry, materials and minerals. PPSC likes definitions and simple comparisons: which wave is faster, where a comet moves fastest, what a star’s total power is called.',
  [(PH, '', 'Physical Sciences'), (G, 'solar-system-and-astronomy', 'Solar system and astronomy'), (G, 'earth-earthquakes-and-volcanoes', 'Earth, earthquakes and volcanoes'), (G, 'climate-atmosphere-and-winds', 'Climate, atmosphere and winds')]),
 ('c', 'Biological Sciences', 'The cell, biomolecules, the human body, diseases, vitamins and vaccines, ecology, genetics and synthetic biology. Vitamins, organs and the diseases that affect them return often.',
  [(BI, '', 'Biological Sciences'), (BI, 'the-human-body-parts-organs-and-their-functions', 'The human body'), (BI, 'common-diseases-prevention-vitamins-and-vaccines', 'Diseases, vitamins and vaccines')]),
 ('d', 'Environment Studies', 'Ecosystems, the ozone layer and greenhouse gases, environmental conventions, water, the SDGs, smog and the Air Quality Index.',
  [(EV, '', 'Environment Studies'), (EV, 'international-environmental-conventions-climate-change', 'Environmental conventions'), (EV, 'smog-and-air-quality-index-aqi', 'Smog and AQI')]),
 ('e', 'Food Sciences', 'Nutrients, preservation, adulteration, food security and public health nutrition. A small section: one evening is enough for a first reading.', [(FO, '', 'Food Sciences')]),
 ('f', 'Computer Science and IT', 'Hardware and software, MS Word, Excel and PowerPoint, networks, telecommunication, artificial intelligence and information security. Learn full forms and shortcuts: they are quick marks.',
  [(CS, '', 'Computer and IT'), (CS, 'computer-abbreviations-shortcuts-and-units', 'Abbreviations, shortcuts and units'), (CS, 'artificial-intelligence', 'Artificial intelligence')]),
 ('g', 'Basic Mathematics', 'Percentages, ratios, averages, series, speed and distance, simple geometry and statistics. The sums are short; practise them with a clock.',
  [(MA, '', 'Basic Mathematics'), (MA, 'percentages', 'Percentages'), (MA, 'series', 'Series'), (MA, 'speed-distance-time-and-directions', 'Speed, distance and time'), (MA, 'mathematical-formulas-and-terms', 'Formulas and terms')]),
 ('h', 'General', 'PPSC’s outline names scientists, inventions, laws and theories, units and instruments. In practice past papers have gone much wider: geography, capitals and currencies, books and authors, history, treaties, days and firsts. Give it more time than its three lines in the outline suggest.',
  [(GE, 'famous-scientists-and-their-contributions', 'Scientists'), (GE, 'famous-inventions-discoveries-laws-and-theories', 'Inventions, laws and theories'), (GE, 'units-of-measurement-and-measuring-instruments', 'Units and instruments'),
   (G, '', 'World and Pakistan geography'), (G, 'pakistan-passes-dams-barrages-lakes-and-national-parks', 'Pakistan: passes, dams, lakes and parks'), (G, 'world-regions-famous-cities-landmarks-and-airlines', 'World regions, cities and landmarks'), (G, 'geographical-terms-and-landforms', 'Geographical terms'), (G, 'former-names-and-disputed-territories', 'Former names and disputes'),
   (GE, 'books-and-authors', 'Books and authors'), (GE, 'world-history-events-and-dates', 'World history'), (GE, 'treaties-agreements-and-conferences', 'Treaties and conferences'), (GE, 'international-days-and-observances', 'International days'),
   (GE, 'countries-parliaments-agencies-residences-and-currencies', 'Parliaments, agencies and currencies'), (GE, 'famous-firsts-world-and-pakistan', 'Famous firsts'), (GE, 'nobel-prizes', 'Nobel Prizes'), (GE, '', 'All General topics')]),
 ('i', 'English', 'Grammar, punctuation, voice, idioms, synonyms, antonyms and sentence correction.', [(EN, '', 'English'), (EN, 'vocabulary-synonyms-and-antonyms', 'Synonyms and antonyms'), (EN, 'foreign-words-and-phrases', 'Foreign words and phrases')]),
 ('j', 'Urdu', 'Correct usage, grammar, idioms and proverbs; past papers have also asked writers and their works.', [(UR, '', 'Urdu'), (UR, 'urdu-literary-genres-and-figures-of-speech', 'Literary genres and figures of speech'), (UR, 'urdu-literature-writers-titles-and-works', 'Writers and their works')]),
 ('k', 'Islamic Studies', 'The Quran, Hadith, Seerah, the Khulafa-e-Rashideen, pillars, beliefs and Islamic history. Non-Muslim candidates get general knowledge instead.', [(IS, '', 'Islamic Studies'), (IS, 'islamic-history-ghazwat-caliphates-and-conquests', 'Ghazwat, caliphates and conquests')]),
]

# Real questions from the archive: (paper, start of the question). The build stops if one is no longer there.
PICK = [
 ('Pakistan: history, politics, people', [('2020', 'Who was the only person to serve as Vice-President'), ('2020', 'On which date did the Constituent Assembly pass'), ('2020', 'Under which treaty of 1846'), ('2026 (Morning)', 'What is the name of the 1947 partition boundary')]),
 ('Geography', [('2026 (Morning)', 'Dulhasti hydropower project'), ('2026 (Evening)', 'The kyat is used'), ('2020', 'The Shandur Pass links'), ('2026 (Morning)', 'Which country has 14 sovereign land neighbours')]),
 ('World affairs and general knowledge', [('2026 (Evening)', 'Which country brought the Rohingya genocide case'), ('2026 (Evening)', 'SAVAK was an intelligence'), ('2024', 'How many independent republics emerged'), ('2020', 'How many official languages does the United Nations')]),
 ('Science', [('2026 (Morning)', 'Which seismic waves travel faster'), ('2026 (Morning)', 'Downward movement of water through soil'), ('2020', 'Which vitamin is not naturally present'), ('2020', 'Cirrhosis primarily damages')]),
 ('Computer and maths', [('2020', 'Who invented the World Wide Web'), ('2024', 'A train travels at 45 km/h'), ('2020', 'What is the missing number in the series 6, 11')]),
 ('Books, English, Urdu and Islamic Studies', [('2026 (Morning)', 'Identify the author of A Tale of Two Cities'), ('2024', 'Long Walk to Freedom'), ('2020', 'What is the antonym of "segregation"'), ('2020', 'Who wrote Kapas ka Phool'), ('2024', 'Which city was the seat of Caliph Ali')]),
]

# (ISO day, shown date, focus, task, links)
DAYS = [
 ('2026-12-29', 'Tue 29 Dec', 'Find your level', 'Sit one full mock under time. Write down your two weakest sections: they get an extra half hour every day from now on.', [('*', MOCK, 'Full GK mock')]),
 ('2026-12-30', 'Wed 30 Dec', 'Pakistan’s history', 'The freedom movement, 1947 and the first office-holders.', [(PP, 'the-pakistan-demand-and-the-transfer-of-power-1940-1947', 'The Pakistan demand, 1940–1947'), (PP, 'constitutional-reforms-and-mass-politics-1909-1939', 'Reforms and politics, 1909–1939'), (PK, 'quaid-e-azam-muhammad-ali-jinnah', 'Quaid-e-Azam'), (PK, 'pakistan-studies', 'Pakistan Studies')]),
 ('2026-12-31', 'Thu 31 Dec', 'Pakistan’s land and Constitution', 'Passes, dams, rivers and lakes; then the main articles and amendments.', [(G, 'geography-of-pakistan', 'Geography of Pakistan'), (G, 'pakistan-passes-dams-barrages-lakes-and-national-parks', 'Passes, dams, lakes and parks'), (CL, 'constitution-of-pakistan-and-its-fundamental-principles', 'Constitution of Pakistan'), (CL, 'constitutional-history-of-pakistan', 'Constitutional history')]),
 ('2027-01-01', 'Fri 1 Jan', 'World geography', 'Capitals, currencies, rivers, straits, landmarks and former names.', [(G, 'countries-and-capitals', 'Countries and capitals'), (GE, 'countries-parliaments-agencies-residences-and-currencies', 'Parliaments and currencies'), (G, 'world-geography-straits-canals-and-channels', 'Straits, canals and channels'), (G, 'former-names-and-disputed-territories', 'Former names and disputes')]),
 ('2027-01-02', 'Sat 2 Jan', 'Biology, food and health', 'The human body, vitamins, diseases and nutrition.', [(BI, 'the-human-body-parts-organs-and-their-functions', 'The human body'), (BI, 'common-diseases-prevention-vitamins-and-vaccines', 'Diseases, vitamins and vaccines'), (FO, '', 'Food Sciences')]),
 ('2027-01-03', 'Sun 3 Jan', 'Second full mock', 'Compare it with the first one, section by section. Spend the evening on the mistakes only.', [('*', MOCK, 'Full GK mock'), ('*', 'revision.html', 'My mistakes')]),
 ('2027-01-04', 'Mon 4 Jan', 'Universe, physics and environment', 'Definitions and comparisons in the sciences; conventions, smog and the SDGs.', [(PH, 'solar-system-galaxies-and-the-universe', 'Solar system and universe'), (PH, 'basics-of-physics-and-chemistry-atomic-structure-bonding', 'Physics and chemistry basics'), (EV, 'international-environmental-conventions-climate-change', 'Environmental conventions'), (EV, 'smog-and-air-quality-index-aqi', 'Smog and AQI')]),
 ('2027-01-05', 'Tue 5 Jan', 'Pakistan in 2026', 'The year’s events at home and abroad.', [(CA, 'pakistan-current-affairs-2026-diplomacy-and-foreign', 'Diplomacy'), (CA, 'pakistan-current-affairs-2026-politics-and-governance', 'Politics'), (CA, 'pakistan-current-affairs-2026-economy-and-finance', 'Economy'), ('*', 'pakistan-economy-statistics.html', 'Economy in numbers')]),
 ('2027-01-06', 'Wed 6 Jan', 'World affairs and organisations', 'The UN and its bodies, SCO, ECO, SAARC and OIC; the main world issues; treaties and days.', [('*', 'international-events.html', 'International Events'), (IO, '', 'International Organizations'), (GE, 'treaties-agreements-and-conferences', 'Treaties and conferences'), (GE, 'international-days-and-observances', 'International days')]),
 ('2027-01-07', 'Thu 7 Jan', 'People, books and firsts, then a mock', 'Read in the morning; sit the third full mock in the evening.', [(GE, 'books-and-authors', 'Books and authors'), (GE, 'famous-scientists-and-their-contributions', 'Scientists'), (GE, 'famous-firsts-world-and-pakistan', 'Famous firsts'), ('*', MOCK, 'Full GK mock')]),
 ('2027-01-08', 'Fri 8 Jan', 'Quick marks', 'Computer full forms and shortcuts, ten short sums, English, Urdu and Islamic Studies.', [(CS, 'computer-abbreviations-shortcuts-and-units', 'Computer abbreviations'), (MA, 'mathematical-formulas-and-terms', 'Maths formulas'), (EN, 'vocabulary-synonyms-and-antonyms', 'Synonyms and antonyms'), (UR, 'correct-usage-grammar-idioms-proverbs-and-literature', 'Urdu usage'), (IS, 'quran-hadith-seerah-khulafa-e-rashideen-pillars-beliefs-and', 'Quran, Hadith and Seerah')]),
 ('2027-01-09', 'Sat 9 Jan', 'Light revision', 'Only your mistakes list and a past paper. No new topic. Check your centre and slip, pack your things and sleep early.', [('*', 'revision.html', 'My mistakes'), ('*', 'past-papers.html#pms', 'PMS past papers')]),
 ('2027-01-10', 'Sun 10 Jan', 'The paper (tentative date)', 'Reach the centre early. Answer what you know first, then return to the rest.', []),
]

FAQ = [
 ('When is the PMS GK paper?', 'Sunday 10 January 2027. PPSC’s public notice of 4 December 2026 gave the date as tentative, and newspapers repeated it on 28 and 29 December. Check PPSC’s website before you travel.'),
 ('How many marks do I need to pass?', '40 out of 100, after the marks for wrong answers are taken away. Only candidates who pass are called for the remaining papers.'),
 ('Is there negative marking?', 'Yes. Each wrong answer costs a quarter of a mark. A question left blank costs nothing.'),
 ('How long is the paper?', '90 minutes for 100 questions, by PPSC’s syllabus: a little under a minute for each question.'),
 ('Which part should I prepare first?', 'Your weakest one that carries many questions. Sit a full mock first; its section-by-section result tells you. If you have no time for that, begin with Pakistan’s history and geography, then everyday science.'),
 ('Are the past papers here official?', 'No. PPSC does not release this paper with a key. The questions here were collected from archives, copies of papers and candidates’ recollections and typed in our words, and we checked the answers. Some papers are incomplete.'),
 ('Is everything on this page free?', 'Yes. The notes, questions and mock tests need no fee and no sign-up.'),
]


def body(e, tbl, paths, papers, ps_url, weights, wa, yt, econ):
    def a(x):
        s, t, lab = x
        p = t if s == '*' else f'mcqs/{s}/{t}.html' if t else f'mcqs/{s}.html'
        assert s == '*' or p in paths, 'pms_gk_page: no such topic page ' + p
        return f'<a href="{p}">{e(lab)}</a>'
    dots = ' · '.join
    # ---- what past papers asked, from the papers of which more than half survives
    big = sorted((k for k in papers if k.startswith('PMS GK 20') and len(papers[k]) >= 50), reverse=True)
    rows = []
    for k in big:
        c = collections.Counter(q['subj']['name'] for q in papers[k]); n = sum(c.values())
        assert set(c) <= {x for _, g in GROUPS for x in g}, (k, set(c))
        sh = [round(100 * sum(c[x] for x in g) / n) for _, g in GROUPS]; top = max(sh)
        rows.append([f'<a href="{ps_url(k)}"><b>{e(k)}</b></a>'] + [f'<b>{v}%</b>' if v == top else f'{v}%' if v else 'none found' for v in sh])
    mix = tbl(['Paper'] + [g for g, _ in GROUPS], rows, 'gkmix')
    # ---- real questions
    def q_of(y, stem):
        for k in papers:
            if k.startswith('PMS GK ' + y):
                for q in papers[k]:
                    if q['q'].startswith(stem): return k, q
        raise AssertionError('pms_gk_page: past question not found: ' + stem)
    qs = ''
    for g, xs in PICK:
        qs += f'<h3>{e(g)}</h3>'
        for y, stem in xs:
            k, q = q_of(y, stem)
            opts = ' · '.join(f'{"ABCD"[i]}) {e(o)}' for i, o in enumerate(q['o']))
            qs += (f'<details class="faq"><summary>{e(q["q"])} <span class="note">· {e(re.sub(r"[()]", "", k.replace("PMS GK ", "").replace("(CCE 2023)", "").strip()).lower())}</span></summary><p class="note">{opts}</p>'
                   f'<p><b>Answer: {"ABCD"[q["a"]]}) {e(q["o"][q["a"]])}</b>' + (f'<br>{e(q["ex"])}' if q.get('ex') else '') + '</p></details>')
    secs = ''.join(f'<div class="gkweek"><h3>({l}) {e(n)}</h3><p>{e(t)}</p><p class="note">In our mock: {w} of 100 questions.</p><p class="pract"><b>Practise:</b> {dots(a(x) for x in ls)}</p></div>'
                   for (l, n, t, ls), w in zip(SECTIONS, weights))
    days = ''.join(f'<div class="gkweek gkday" data-day="{d}"><p class="wk">{e(s)}<span class="gknow" hidden> · Today</span></p><h3>{e(f)}</h3><p>{e(t)}</p>' + (f'<p class="pract"><b>Use:</b> {dots(a(x) for x in ls)}</p>' if ls else '') + '</div>'
                   for d, s, f, t, ls in DAYS)
    score = tbl(['Right', 'Wrong', 'Left blank', 'Score', 'Result'], [['60', '20', '20', '60 − 5 = <b>55</b>', 'Pass'], ['50', '40', '10', '50 − 10 = <b>40</b>', 'Pass, with nothing to spare'], ['45', '30', '25', '45 − 7.5 = <b>37.5</b>', 'Fail'], ['42', '0', '58', '<b>42</b>', 'Pass']])
    facts = [('Date', 'Sunday 10 January 2027 (tentative)'), ('Questions', '100 MCQs, 100 marks'), ('Time', '90 minutes'), ('To pass', '40 marks'), ('Wrong answer', 'Minus 0.25'), ('Posts', '48 in BS-17 (45 PMS)'), ('Candidates', '30,997 (press, 29 December 2026)'), ('What it decides', 'Only those who pass sit the other papers')]
    faq = ''.join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(x)}</p></details>' for q, x in FAQ)
    return f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="pms.html">PMS</a> › GK paper</p>
<h1>PMS GK Paper 2027: Syllabus, Past Papers and Daily Plan</h1><p>The General Knowledge paper is Phase I of PPSC’s Combined Competitive Examination 2026. This page tells you what it asks, shows real questions from past papers, and gives you something to do each day until <b>Sunday 10 January 2027</b>. Everything is free.</p>
<p class="wupd"><span data-countdown="{EXAM}">10 January 2027</span> · Page updated 29 December 2026</p>
<div class="btns"><a class="btn red" href="{MOCK}">Take a full GK mock</a><a class="btn ghost" href="#plan">Daily plan</a><a class="btn ghost" href="#asked">What past papers asked</a><a class="btn ghost" href="#syllabus">Syllabus</a></div></div></section>
<section class="band" id="facts"><div class="wrap"><h2>The paper at a glance</h2><div class="facts">{''.join(f'<div class="fact"><span>{e(k)}</span><b>{e(v)}</b></div>' for k, v in facts)}</div>
<p class="note">Sources: PPSC’s public notice of 4 December 2026, Advertisement 12/2026 and <a href="assets/files/pms-syllabus/paper-1-general-knowledge.pdf" target="_blank" rel="noopener">PPSC’s GK syllabus (PDF)</a>; number of candidates as reported by The Nation on 29 December 2026. Check the date, your centre and your roll number slip on the <a href="https://www.ppsc.gop.pk/" target="_blank" rel="noopener">PPSC website</a>.</p></div></section>
<section class="band soft" id="asked"><div class="wrap prose" style="max-width:1100px"><h2>What past PMS GK papers really asked</h2>
<p>We sorted the questions in our archive by subject. The table shows the papers of which more than half has been recovered. Each figure is a share of the questions we have, not of PPSC’s full paper.</p>
{mix}
<ul><li><b>No two papers have the same mix.</b> The recovered 2016 questions lean heavily on science; 2020 is spread across Pakistan, world affairs and science. Do not bet on one subject.</li>
<li><b>Geography appears in every one of them.</b> Rivers, passes, capitals, currencies and landmarks are safe topics to learn.</li>
<li><b>Fixed facts outnumber news.</b> In the 2020 paper, questions sorted as current affairs were fewer than one in ten. History, science and geography do not go out of date, so they repay revision best.</li>
<li><b>Read the current outline too.</b> PPSC’s 2026 syllabus names artificial intelligence, cyber laws, smog and synthetic biology, which older papers hardly touch.</li></ul>
<p>The recent papers we hold (2022, 2024 and both sittings of 2026) are only partly recovered, so they are left out of the table. You can attempt all of them on the <a href="past-papers.html#pms">PMS past papers page</a>.</p></div></section>
<section class="band" id="questions"><div class="wrap prose" style="max-width:900px"><h2>Real questions from PMS GK papers</h2><p>Try each one before you open it. The year is beside each question.</p>{qs}
<p class="note">Collected from archives and candidates’ recollections and typed in our words; not an official PPSC paper or key.</p>
<div class="btns"><a class="btn red" href="past-papers.html#pms">Attempt whole past papers</a></div></div></section>
<section class="band soft" id="plan"><div class="wrap" id="late"><h2>Daily plan to 10 January</h2><p>Each day: read the notes (about an hour), do the questions, then a 25-question test on the topic. Finish with the <a href="revision.html#daily">daily challenge</a> and the mistakes that are due. Starting late? Begin at today’s date, but sit a full mock first.</p>{days}</div></section>
<section class="band" id="syllabus"><div class="wrap"><h2>GK syllabus, section by section</h2><p>PPSC’s outline has eleven sections, (a) to (k). PPSC does not publish how many questions come from each; the numbers below are our own estimate, used in our mock.</p>{secs}</div></section>
<section class="band soft" id="marking"><div class="wrap prose"><h2>Negative marking: how to score 40</h2><p>Your score is the number right, minus a quarter of a mark for each one wrong.</p>{score}
<p><b>When should you guess?</b> With four options, a blind guess gains almost nothing on average. If you can rule out one option, answering pays; if you can rule out two, always answer. Leave a question blank only when you have no idea at all.</p>
<p><b>Using the 90 minutes:</b> go through the whole paper once in about 50 minutes and answer what you know. Give 25 minutes to the ones you marked and to the sums. Keep the rest for checking that every answer is in the right row.</p></div></section>
<section class="band" id="offline"><div class="wrap"><h2>Practise without internet</h2><p>Save this page, the GK mock and every topic linked above on your phone (about {{PACKMB}} MB). Then practise on the bus or when the signal drops. Saved pages refresh themselves the next time you are online.</p>
<div class="btns"><button type="button" class="btn red" data-offline-pack="main">Save PMS GK for offline</button><a class="btn ghost" href="app.html">Install the Justujuu app</a></div><p class="note" data-offline-status></p></div></section>
<section class="band soft" id="faq"><div class="wrap prose" style="max-width:900px"><h2>Questions candidates ask</h2>{faq}<p>After this paper come ten more: see the <a href="pms-syllabus.html">full PMS syllabus</a> and the new <a href="pms-mental-ability.html">Mental Ability paper</a>.</p></div></section>
{econ}
{wa}
{yt}
<script>(function(){{var d=new Date(),p=function(n){{return(n<10?'0':'')+n}},t=d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate());document.querySelectorAll('.gkday').forEach(function(x){{var v=x.getAttribute('data-day');if(v===t){{x.classList.add('now');x.querySelector('.gknow').hidden=false}}else if(v<t)x.classList.add('past')}})}})();</script>"""
