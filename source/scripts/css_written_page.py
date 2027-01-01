"""CSS written examination page: css-written.html. Rewritten 29 Dec 2026 when FPSC issued the CSS 2027 date sheet (28 Dec 2026).
DATE SHEET: checked against three separate press reports of FPSC's sheet (ProPakistani, HUM News, Bloom Pakistan, 28 Dec 2026), which agree.
THEMES: read from FPSC's own papers of 2023-2026 (assets/files/css-papers; Current Affairs 2023 from the page image), question by question.
Called by build.py: body(e, tbl, paths, comp, wa, yt). Topic links are asserted; other links are checked by qa_check.py."""
import json

COMP = [('2027-01-27', 'Wed 27 January', '11 am to 2 pm', 'English Essay', 'english-essay', '#essay'), ('2027-01-28', 'Thu 28 January', '11 am to 2 pm', 'English (Precis and Composition)', 'english-precis-and-composition', '#precis'),
        ('2027-01-29', 'Fri 29 January', '<b>10 am to 1 pm</b>', 'General Science and Ability', 'general-science-and-ability', '#gsa'), ('2027-01-30', 'Sat 30 January', '11 am to 2 pm', 'Current Affairs', 'current-affairs', '#ca'),
        ('2027-01-31', 'Sun 31 January', '11 am to 2 pm', 'Pakistan Affairs', 'pakistan-affairs', '#pa'), ('2027-02-01', 'Mon 1 February', '11 am to 2 pm', 'Islamic Studies, or Comparative Study of Major Religions', 'islamic-studies', '#is')]
AM, PM = '9 am to 12 noon', '2 pm to 5 pm'
# slug of the past-papers page -> (name, preparation page)
S = {'accountancy-and-auditing': ('Accountancy and Auditing', 'accountancy-auditing-css.html'), 'computer-science': ('Computer Science', 'computer-science-css.html'), 'economics': ('Economics', 'economics-css.html'),
     'international-relations': ('International Relations', 'international-relations.html'), 'political-science': ('Political Science', 'political-science.html'), 'anthropology': ('Anthropology', 'anthropology-css.html'),
     'arabic': ('Arabic', 'arabic-css.html'), 'balochi': ('Balochi', 'balochi-css.html'), 'geography': ('Geography', 'geography-css.html'), 'journalism-and-mass-communication': ('Journalism and Mass Communication', 'journalism-mass-communication-css.html'),
     'persian': ('Persian', 'persian-css.html'), 'psychology': ('Psychology', 'psychology-css.html'), 'punjabi': ('Punjabi', 'punjabi-css.html'), 'pashto': ('Pashto', 'pashto-css.html'), 'sindhi': ('Sindhi', 'sindhi-css.html'), 'sociology': ('Sociology', 'sociology-css.html'),
     'agriculture-and-forestry': ('Agriculture and Forestry', 'agriculture-forestry-css.html'), 'botany': ('Botany', 'botany-css.html'), 'english-literature': ('English Literature', 'english-literature-css.html'), 'environmental-sciences': ('Environmental Sciences', 'environmental-science-css.html'),
     'gender-studies': ('Gender Studies', 'gender-studies-css.html'), 'urdu-literature': ('Urdu Literature', 'css-syllabus.html#opt-urdu-literature'), 'zoology': ('Zoology', 'zoology-css.html'),
     'constitutional-law': ('Constitutional Law', 'mcqs/constitutional-law.html'), 'criminology': ('Criminology', 'criminology-css.html'), 'international-law': ('International Law', 'international-law-css.html'), 'law': ('Law', 'law-css.html'),
     'mercantile-law': ('Mercantile Law', 'mercantile-law-css.html'), 'muslim-law-and-jurisprudence': ('Muslim Law and Jurisprudence', 'muslim-law-css.html'), 'philosophy': ('Philosophy', 'philosophy-css.html'),
     'british-history': ('British History', 'british-history-css.html'), 'european-history': ('European History', 'european-history-css.html'), 'history-of-pakistan-and-india': ('History of Pakistan and India', 'history-pakistan-india-css.html'),
     'history-of-usa': ('History of USA', 'history-of-usa.html'), 'islamic-history-and-culture': ('Islamic History and Culture', 'islamic-history-css.html'), 'business-administration': ('Business Administration', 'business-administration-css.html'),
     'governance-and-public-policies': ('Governance and Public Policies', 'governance-css.html'), 'public-administration': ('Public Administration', 'public-administration-css.html'), 'town-planning-and-urban-management': ('Town Planning and Urban Management', 'town-planning-css.html'),
     'statistics': ('Statistics', 'statistics-css.html'), 'applied-mathematics': ('Applied Mathematics', 'applied-mathematics-css.html'), 'chemistry': ('Chemistry', 'chemistry-css.html'), 'physics': ('Physics', 'physics-css.html'),
     'pure-mathematics': ('Pure Mathematics', 'pure-mathematics-css.html'), 'geology': ('Geology', 'geology-css.html')}
_two = ['accountancy-and-auditing', 'computer-science', 'economics', 'international-relations', 'political-science']
OPT = [('2027-02-02', 'Tue 2 February', [(x, 'I') for x in _two], [(x, 'II') for x in _two]),
       ('2027-02-03', 'Wed 3 February', [(x, '') for x in ('anthropology', 'arabic', 'balochi', 'geography', 'journalism-and-mass-communication', 'persian', 'psychology', 'punjabi', 'pashto', 'sindhi', 'sociology')],
        [(x, '') for x in ('agriculture-and-forestry', 'botany', 'english-literature', 'environmental-sciences', 'gender-studies', 'urdu-literature', 'zoology')]),
       ('2027-02-04', 'Thu 4 February', [(x, '') for x in ('constitutional-law', 'criminology', 'international-law', 'law', 'mercantile-law', 'muslim-law-and-jurisprudence', 'philosophy')],
        [(x, '') for x in ('british-history', 'european-history', 'history-of-pakistan-and-india', 'history-of-usa', 'islamic-history-and-culture')]),
       ('2027-02-05', 'Fri 5 February', [(x, '') for x in ('business-administration', 'governance-and-public-policies', 'public-administration', 'town-planning-and-urban-management')], [('statistics', '')]),
       ('2027-02-06', 'Sat 6 February', [('applied-mathematics', ''), ('chemistry', 'I'), ('physics', 'I')], [('chemistry', 'II'), ('physics', 'II'), ('pure-mathematics', '')]),
       ('2027-02-07', 'Sun 7 February', [('geology', '')], [])]
assert {x for _, _, a, b in OPT for x, _ in a + b} == set(S) and len(S) == 45

PAF, CSCA, GSA, ISL = 'mcqs/pakistan-affairs/', 'mcqs/css-current-affairs/', 'mcqs/general-science-and-ability-for-css/', 'mcqs/islamic-studies-for-css/'
# what FPSC asked: (theme, years, what was asked in our words, [(topic page, label)])
THEMES = [
 ('Pakistan Affairs', 'pakistan-affairs', 'History alone will not carry this paper: most questions ask you to judge a present problem and suggest a way forward.', [
  ('Founders and ideology', '2023, 2024, 2026', 'Jinnah’s leadership 1937–47; Sheikh Ahmad Sirhindi; Iqbal and Jinnah compared', [(PAF + 'ideology-of-pakistan', 'Ideology of Pakistan')]),
  ('Democracy, stability and civil–military relations', '2023, 2024, 2026', 'Why democracy stays weak; dynastic politics; civil–military balance; the youth and digital activism', [(PAF + 'evolution-of-the-democratic-system-in-pakistan', 'Democratic system'), (PAF + 'civil-military-relations-in-pakistan', 'Civil–military relations')]),
  ('Constitution, provinces and national integration', '2024, 2025, 2026', 'Provincial autonomy; sharing resources; diversity; the 27th Amendment; health and education after the 18th', [(PAF + 'ethnic-issues-and-national-integration', 'National integration'), ('notes/css-pakistan-affairs-notes/recent-constitutional-and-legal-debates-amendments-legislati', 'Constitutional debates')]),
  ('The economy', '2023, 2025, 2026', 'Decline of agriculture; weak industry; the youth bulge; nationalisation; CPEC; the IMF’s conditions', [(PAF + 'economic-challenges-in-pakistan', 'Economic challenges'), ('pakistan-economy-statistics', 'Economy in numbers')]),
  ('India, Kashmir and water', '2025, 2026', 'The Indus Waters Treaty; Kashmir policy; the Security Council’s role', [(PAF + 'the-kashmir-issue', 'Kashmir'), (PAF + 'hydro-politics-water-issues-in-the-domestic-and-regional', 'Water')]),
  ('Afghanistan and terrorism', '2023, 2026', 'Cost of the war on terror; instability across the border', [(PAF + 'the-war-in-afghanistan-since-1979-impact-and-challenges-for', 'Afghanistan since 1979'), (PAF + 'pakistan-and-the-us-war-on-terror', 'War on terror')])]),
 ('Current Affairs', 'current-affairs', 'Climate or the environment appeared in every one of the four papers. Prepare it fully.', [
  ('Climate and environment', '2023, 2024, 2025, 2026', 'COP27 and the floods; the big powers’ role; degradation in Pakistan; what the COPs have achieved, COP30 above all', [(CSCA + 'environment-global-warming-kyoto-protocol-copenhagen-accord', 'Environment and climate')]),
  ('Pakistan’s economy', '2023, 2025', 'Balance of payments and exports; CPEC; why stability does not last', [(CSCA + 'economic-affairs-of-pakistan', 'Economic affairs')]),
  ('Pakistan’s relations abroad', '2023, 2024, 2025', 'Turkey; the ECO; the United States; Saudi Arabia and Iran; India and Afghanistan', [(CSCA + 'pakistan-and-the-united-states', 'United States'), (CSCA + 'pakistan-and-india', 'India'), (CSCA + 'pakistan-and-afghanistan', 'Afghanistan'), (CSCA + 'pakistan-and-eco', 'ECO')]),
  ('Great powers and world order', '2023, 2024, 2025, 2026', 'The Ukraine war; energy after it; SCO and BRICS; China’s role', [(CSCA + 'international-security', 'International security'), (CSCA + 'global-energy-politics', 'Energy politics')]),
  ('Palestine', '2024, 2026', 'The war since October 2023; the Security Council’s Gaza resolution and Pakistan’s part', [(CSCA + 'palestine-issue', 'Palestine')]),
  ('Nuclear questions', '2024, 2025', 'Non-proliferation; the arms race in South Asia', [(CSCA + 'nuclear-politics-in-south-asia', 'Nuclear politics in South Asia'), (CSCA + 'nuclear-proliferation-and-nuclear-security', 'Proliferation')]),
  ('Population and society', '2023, 2024, 2025, 2026', 'Eight billion people; new provinces; ethnicity; brain drain; NGOs', [(CSCA + 'population-world-trends-and-policies', 'Population'), (CSCA + 'social-affairs-of-pakistan', 'Social affairs')])]),
 ('Islamic Studies', 'islamic-studies', 'Extremism, sectarianism or tolerance came up every year. Every answer needs a verse or a Hadith and an example from the Seerah or the Caliphs.', [
  ('Extremism, sects and tolerance', '2023, 2024, 2025, 2026', 'Causes of extremism and its cure; tolerance in Muslim history; sectarian division', [(ISL + 'islam-and-the-world', 'Islam and the world')]),
  ('Rights, dignity, women and the family', '2023, 2024, 2026', 'Rights of daughters; the Farewell Sermon; human dignity; Islam and the Universal Declaration; the family today', [(ISL + 'human-rights-and-status-of-women-in-islam', 'Human rights and women')]),
  ('The Seerah', '2023, 2024, 2025', 'Military strategy; the Charter of Madina; the purpose of the Ghazwat; peace agreements; noble morals', [(ISL + 'study-of-sirah-of-the-prophet-pbuh-as-role-model', 'Seerah')]),
  ('Beliefs', '2023, 2024, 2026', 'Life after death; Prophethood; arguments for the existence of Allah', [(ISL + 'introduction-to-islam', 'Introduction to Islam')]),
  ('Governance and accountability', '2024, 2026', 'Accountability in public life; the Rightly Guided Caliphs; the letters of Hazrat Ali', [(ISL + 'public-administration-and-governance-in-islam', 'Governance in Islam')]),
  ('Law, wealth and society', '2023, 2024, 2025', 'Ijma and Ijtihad; collective duty; concentration of wealth; class', [(ISL + 'islamic-code-of-life', 'Islamic code of life')]),
  ('Islam and the West', '2025, 2026', 'Muslim views of the West; its influence and how to answer it', [(ISL + 'islamic-civilization-and-culture', 'Islamic civilisation')])]),
 ('General Science and Ability', 'general-science-and-ability', 'The science section repeats itself more than any other paper. The six themes below appeared in all four years.', [
  ('Body and disease', '2023, 2024, 2025, 2026', 'Hepatitis three years running, then dengue; kidney, liver, pancreas, capillaries', [(GSA + 'common-diseases-and-epidemics', 'Diseases'), (GSA + 'human-physiology', 'Human physiology')]),
  ('Natural hazards', '2023, 2024, 2025, 2026', 'Wildfire; cyclones and earthquake waves; hurricanes; avalanches and the phases of disaster management', [(GSA + 'natural-hazards-disasters-and-their-management', 'Hazards')]),
  ('Water and its pollution', '2023, 2024, 2025, 2026', 'Oxygen-demanding waste; drinking-water standards; sewage; fertiliser in groundwater', [(GSA + 'water-pollution', 'Water pollution')]),
  ('Food', '2023, 2024, 2025, 2026', 'Antioxidants and preservatives; contaminants and adulterants; why food spoils', [(GSA + 'food-science', 'Food science')]),
  ('Radiation and light', '2023, 2024, 2025, 2026', 'Uses of electromagnetic waves; gamma rays; the photoelectric effect', [(GSA + 'atomic-structure-chemical-bonds-and-electromagnetic', 'Atoms and radiation')]),
  ('Communication and computers', '2023, 2024, 2025, 2026', 'GPS; optical fibre; mobile networks; software, networks and AI', [(GSA + 'telecommunications', 'Telecommunications'), (GSA + 'computers-networks-software-and-artificial-intelligence', 'Computers and AI')]),
  ('Ability (Section B)', 'every year', 'Percentages, ages, geometry, number series, jumbled words, seating and logic', [(GSA + 'quantitative-ability-and-reasoning', 'Quantitative ability'), (GSA + 'logical-and-analytical-reasoning', 'Reasoning')])]),
]
ESSAYS = [('2026', 'Mostly policy: youth, local government, cyber security, a multipolar world, sea power, agriculture, begging, sport and politics'), ('2025', 'Mostly sayings to argue about: patriotism, statesmen, peace and justice, dynastic politics; also forests and Gaza'),
          ('2024', 'World politics and economics: CPEC and its rival, propaganda, fossil fuels, BRICS, artificial intelligence, globalisation, polarisation'), ('2023', 'Short general statements: youth and learning, force and reason, online study, technology, parenting')]

# (first day, last day, shown, focus, what to do, links)
PLAN = [
 ('2026-12-29', '2026-12-31', '29 to 31 December', 'Find your level', 'Take the English diagnostic and one MCQ practice in each compulsory paper. Read the 2026 paper of every subject you will sit. Write down your three weakest areas.', [('english/diagnostic', 'English diagnostic'), ('exams/css-general-science-ability', 'Science MCQs'), ('exams/css-current-affairs', 'Current Affairs MCQs'), ('exams/css-pakistan-affairs', 'Pakistan Affairs MCQs'), ('exams/css-islamic-studies', 'Islamic Studies MCQs'), ('css-past-papers', 'Past papers')]),
 ('2027-01-01', '2027-01-04', '1 to 4 January', 'Pakistan Affairs', 'Two themes a day from the table above. For each: one page of notes, three figures you can quote, one outline.', [('pakistan-affairs', 'Pakistan Affairs'), ('pakistan-economy-statistics', 'Economy in numbers')]),
 ('2027-01-05', '2027-01-08', '5 to 8 January', 'Current Affairs', 'Climate, Palestine, the great powers, India and Afghanistan first. Download your admission certificate when FPSC uploads it (its notice said by 8 January).', [('css-current-affairs', 'CSS Current Affairs'), ('international-events', 'International Events')]),
 ('2027-01-09', '2027-01-11', '9 to 11 January', 'Islamic Studies', 'Learn ten verses and ten Hadith that fit many questions. Outline one answer for each theme.', [('islamic-studies-css', 'Islamic Studies for CSS')]),
 ('2027-01-12', '2027-01-14', '12 to 14 January', 'General Science and Ability', 'The six repeating themes, each with a labelled diagram. Do ten ability sums a day without a calculator.', [('general-science-ability', 'General Science and Ability')]),
 ('2027-01-15', '2027-01-18', '15 to 18 January', 'Optional subjects', 'Whole days for the optionals: revise your notes and outline the last three years’ papers.', [('css-corner', 'Optional subjects'), ('css-past-papers', 'Past papers')]),
 ('2027-01-19', '2027-01-24', '19 to 24 January', 'Rehearse the exam', 'One full paper a day at the real hour, in the order of the date sheet: Essay, Precis, Science, Current Affairs, Pakistan Affairs, Islamic Studies.', [('english/mock-essays', 'Mock essays'), ('english/mock-paper-1', 'Precis mock paper'), ('css-past-papers', 'Past papers')]),
 ('2027-01-25', '2027-01-26', '25 and 26 January', 'Light revision', 'Outlines, quotations and your mistakes list only. Visit the centre if you can, pack your certificate and CNIC, and sleep early.', [('revision', 'My mistakes'), ('english/my-progress', 'My English progress')]),
 ('2027-01-27', '2027-02-07', '27 January to 7 February', 'The exam', 'After each paper, do not discuss it. Eat, rest, then read the outlines of the next one.', []),
]
TIPS = {'essay': 'Choose the topic you can argue, not the one you find interesting. Spend about 25 minutes on the outline; the paper asks for one, and for 2,500 to 3,000 words. State your thesis in the first page and return to it in every section.',
        'precis': 'The 2026 paper asked for a precis of 100 words with a title, comprehension, correction, punctuation, pairs of words and translation, after 20 MCQs. Do the precis while you are fresh.',
        'gsa': 'Two questions from each section. Each question has four parts of 5 marks: half a page and a small diagram for each. No calculator is allowed.',
        'ca': 'Open with your position, not with history. Use a recent figure or event in every section, and end with steps that Pakistan can take.',
        'pa': 'Answer the word in the question: “to what extent” and “critically” want both sides and then your judgment.',
        'is': 'Give references in every section. Relate the teaching to the present day: most recent questions ask for that.'}
FAQ = [('When does the CSS 2027 written exam start?', 'On Wednesday 27 January 2027 with the English Essay. The compulsory papers end on 1 February and the optional papers on 7 February.'),
       ('What time are the papers?', 'Compulsory papers run from 11 am to 2 pm, except General Science and Ability on Friday 29 January, which runs from 10 am to 1 pm. Optional papers are from 9 am to 12 noon and from 2 pm to 5 pm.'),
       ('Will two of my papers clash?', 'Use the timetable maker on this page. If two of your subjects show in the same session, check your admission certificate and ask FPSC at once.'),
       ('Where do I get the admission certificate?', 'From FPSC’s website. FPSC does not post it. Its November notice said certificates would be uploaded by 8 January 2027.'),
       ('Is there negative marking?', 'Not in the MCQ part: the papers themselves say that there is none and that every MCQ must be attempted.'),
       ('How many candidates pass?', 'In CSS 2026, FPSC announced that 476 of the 17,351 candidates who appeared passed the written exam (2.74%).')]


def body(e, tbl, paths, comp, wa, yt):
    def a(u, lab):
        if u.startswith(('mcqs/', 'notes/')): assert u + '.html' in paths, 'css_written_page: no such page ' + u
        return f'<a href="{u}.html">{e(lab)}</a>'
    dots = ' · '.join
    pp = lambda s, lab='past papers': f'<a href="css-past-papers/{s}.html">{lab}</a>'
    t1 = tbl(['Date', 'Time', 'Paper', 'Prepare'], [[f'<b>{e(d)}</b>', t, e(n), f'<a href="{anc}">How to prepare</a> · {pp(sl)}' + (' · ' + pp('comparative-study-of-major-religions', 'major religions papers') if sl == 'islamic-studies' else '')] for _, d, t, n, sl, anc in COMP])
    cell = lambda xs: '<br>'.join(f'<a href="{S[x][1]}">{e(S[x][0])}</a>' + (f' (Paper {p})' if p else '') for x, p in xs) or 'No paper'
    t2 = tbl(['Date', f'Morning, {AM}', f'Afternoon, {PM}'], [[f'<b>{e(d)}</b>', cell(m), cell(p)] for _, d, m, p in OPT])
    slots = [[d, s, 0, '', n, sl] for d, s, _, n, sl, _ in COMP]
    data = {'c': [[d, s, t.replace('<b>', '').replace('</b>', ''), n, sl] for d, s, t, n, sl, _ in COMP],
            'o': [[d, s, ses, tm, S[x][0] + (f' (Paper {p})' if p else ''), x] for d, s, m, q in OPT for ses, tm, xs in ((1, AM, m), (2, PM, q)) for x, p in xs]}
    boxes = ''.join(f'<label><input type="checkbox" value="{k}"> {e(v[0])}</label>' for k, v in sorted(S.items(), key=lambda kv: kv[1][0]))
    themes = ''
    for n, sl, lead, rows in THEMES:
        themes += f'<h3>{e(n)}</h3><p>{e(lead)}</p>' + tbl(['Theme', 'Asked in', 'What the questions wanted', 'Study'], [[f'<b>{e(t)}</b>', e(y), e(w), dots(a(u, l) for u, l in ls)] for t, y, w, ls in rows]) + f'<p class="note">Read the papers themselves: {pp(sl, e(n) + " past papers")}.</p>'
    plan = ''.join(f'<div class="gkweek gkday" data-day="{x}" data-to="{y}"><p class="wk">{e(s)}<span class="gknow" hidden> · Now</span></p><h3>{e(f)}</h3><p>{e(t)}</p>' + (f'<p class="pract"><b>Use:</b> {dots(a(u, l) for u, l in ls)}</p>' if ls else '') + '</div>' for x, y, s, f, t, ls in PLAN)
    papers = ''.join(f'<h3 id="{k}">{e(n)}</h3><p>{e(TIPS[k])}</p><p class="pract"><b>Prepare:</b> {lk} · <a href="css-syllabus.html#{k}">syllabus</a></p>' for k, n, _b, lk in comp)
    facts = [('First paper', 'Wed 27 January 2027, 11 am'), ('Last paper', 'Sun 7 February 2027'), ('Compulsory', '6 papers in 6 days, 600 marks'), ('Optional', '600 marks, 2 to 7 February'), ('To pass', '600 of 1,200 overall'), ('Passed in CSS 2026', '2.74% of those who appeared')]
    rules = tbl(['Paper', 'You need'], [['English Essay', '40 of 100'], ['English (Precis and Composition)', '40 of 100'], ['Islamic Studies or Comparative Religions', '40 of 100'], ['General Science, Current Affairs and Pakistan Affairs together', '120 of 300'], ['Each optional subject', '33%'], ['Whole written exam', '600 of 1,200 (50%)']])
    faq = ''.join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(x)}</p></details>' for q, x in FAQ)
    js = """<script>(function(){var D=__D__,B=document.getElementById('ttpick'),R=document.getElementById('ttout'),K='jj_css_tt',W=document.getElementById('ttcopy');
function H(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;')}
function draw(){var on=[].slice.call(B.querySelectorAll('input:checked')).map(function(x){return x.value});try{localStorage.setItem(K,JSON.stringify(on))}catch(e){}
if(!on.length){R.innerHTML='<p class="note">Tick your optional subjects to see your own timetable.</p>';W.hidden=true;return}
var rows=D.c.map(function(c){return{k:c[0]+'-0',d:c[1],t:c[2],n:c[3],s:c[4]}}),seen={},clash=[],days={};
D.o.forEach(function(o){if(on.indexOf(o[5])<0)return;var k=o[0]+'-'+o[2];if(seen[k])clash.push(seen[k]+' and '+o[4]+' ('+o[1]+', '+o[3]+')');seen[k]=o[4];(days[o[1]]=days[o[1]]||{})[o[2]]=1;rows.push({k:k,d:o[1],t:o[3],n:o[4],s:o[5]})});
rows.sort(function(a,b){return a.k<b.k?-1:a.k>b.k?1:0});
var two=Object.keys(days).filter(function(d){return days[d][1]&&days[d][2]});
R.innerHTML=(clash.length?'<p class="ttclash"><b>Same session:</b> '+H(clash.join('; '))+'. Check your admission certificate and ask FPSC.</p>':'<p class="ttok"><b>No clash.</b>'+(two.length?' Two papers on one day: '+H(two.join(', '))+'.':' You have no day with two papers.')+'</p>')+
'<ul class="ttlist">'+rows.map(function(r){return'<li><b>'+H(r.d)+'</b><span>'+H(r.t)+'</span><span>'+H(r.n)+'</span><a href="css-past-papers/'+r.s+'">past papers</a></li>'}).join('')+'</ul>';
W.hidden=false;W._t='My CSS 2027 timetable\\n'+rows.map(function(r){return r.d+', '+r.t+': '+r.n}).join('\\n')+'\\nMade free at justujuu.org/css-written'}
try{(JSON.parse(localStorage.getItem(K)||'[]')).forEach(function(v){var x=B.querySelector('input[value="'+v+'"]');if(x)x.checked=true})}catch(e){}
B.addEventListener('change',draw);W.addEventListener('click',function(){var b=this;function ok(){b.textContent='Copied';setTimeout(function(){b.textContent='Copy my timetable'},1800)}
if(navigator.clipboard)navigator.clipboard.writeText(b._t).then(ok,function(){});});draw();
var d=new Date(),p=function(n){return(n<10?'0':'')+n},t=d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate());
document.querySelectorAll('.gkday').forEach(function(x){var v=x.getAttribute('data-day'),w=x.getAttribute('data-to');if(v<=t&&t<=w){x.classList.add('now');x.querySelector('.gknow').hidden=false}else if(w<t)x.classList.add('past')})})();</script>""".replace('__D__', json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    return f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="css-corner.html">CSS</a> › Written exam 2027</p>
<h1>CSS 2027 Written Exam: Date Sheet, Past Questions and Plan</h1><p>FPSC has issued the date sheet. The written exam starts on <b>Wednesday 27 January 2027</b> with the English Essay and ends on <b>7 February</b>. Find your papers, make your own timetable, see what FPSC has asked since 2023, and follow a plan for the days that are left. Everything is free.</p>
<p class="wupd"><span data-countdown="2027-01-27">27 January 2027</span> · Page updated 29 December 2026</p>
<div class="btns"><a class="btn red" href="#datesheet">See the date sheet</a><a class="btn ghost" href="#mytable">Make my timetable</a><a class="btn ghost" href="#asked">What FPSC asked</a><a class="btn ghost" href="#plan">Plan</a></div></div></section>
<section class="band"><div class="wrap"><h2>The written exam at a glance</h2><div class="facts">{''.join(f'<div class="fact"><span>{e(k)}</span><b>{e(v)}</b></div>' for k, v in facts)}</div></div></section>
<section class="band soft" id="datesheet"><div class="wrap prose" style="max-width:1100px"><h2>CSS 2027 date sheet</h2><h3>Compulsory papers</h3><p>Six papers on six days, with no day off between them. <b>Friday’s paper starts an hour earlier than the others.</b></p>{t1}
<h3>Optional papers</h3><p>Two sessions a day. Tap a subject for its preparation page.</p><div class="dsheet">{t2}</div>
<p class="note">From FPSC’s date sheet of 28 December 2026, as published by several newspapers. The sheet on <a href="https://www.fpsc.gov.pk/" target="_blank" rel="noopener">fpsc.gov.pk</a> and your admission certificate are the authority: check both before you travel.</p></div></section>
<section class="band" id="mytable"><div class="wrap prose" style="max-width:1000px"><h2>Make your own timetable</h2><p>Tick your optional subjects. Your papers appear in order, and any clash is shown. Your choice stays on this phone or computer.</p>
<div id="ttpick" class="ttpick">{boxes}</div><div id="ttout" aria-live="polite"></div><div class="btns"><button type="button" class="btn" id="ttcopy" hidden>Copy my timetable</button></div></div></section>
<section class="band soft" id="asked"><div class="wrap prose" style="max-width:1100px"><h2>What FPSC asked, 2023 to 2026</h2><p>We read the written part of the last four papers, question by question, and grouped the questions by theme. In Current Affairs, Pakistan Affairs and Islamic Studies you answer any four of seven questions, so five or six well-prepared themes give you a real choice.</p>{themes}
<h3>English Essay</h3><p>One essay from ten topics. The style of the topics changes from year to year, so practise both a policy essay and an argument on a saying.</p>{tbl(['Year', 'Topics'], [[y, e(t)] for y, t in ESSAYS])}<p class="note">{pp('english-essay', 'English Essay past papers')} · {pp('english-precis-and-composition', 'Precis and Composition past papers')}</p>
<p class="note">Themes help you to order your revision. They do not predict the 2027 paper.</p></div></section>
<section class="band" id="plan"><div class="wrap" id="late"><h2>Plan from today to the exam</h2><p>Divide each day in three: <b>one hour</b> of English writing (an outline one day, a precis or comprehension the next), <b>three hours</b> on the paper named below, and <b>three hours</b> on your optional subjects. On Sundays write one full essay in three hours.</p>{plan}</div></section>
<section class="band soft" id="papers"><div class="wrap prose"><h2>Paper by paper</h2><p>In General Science, Current Affairs, Pakistan Affairs and Islamic Studies, 20 MCQs come first, for 30 minutes, with no negative marking. Attempt all of them. That leaves about 35 minutes for each of the four written questions, with ten minutes to plan and check.</p>{papers}</div></section>
<section class="band" id="passing"><div class="wrap prose"><h2>What you need to pass</h2>{rules}<p>Missing one line of this table fails the whole exam, however good the total is. The two English papers have no other paper to lean on, so write something in English every day. <a href="css.html#passing">More on passing marks</a>.</p></div></section>
<section class="band soft" id="day"><div class="wrap prose"><h2>On the exam days</h2><ul><li>Bring your admission certificate and your CNIC, and follow the instructions printed on the certificate.</li><li>Read the whole paper first. Choose your questions, then plan each answer in five lines.</li><li>Divide the time by marks. Four fair answers score more than two excellent ones.</li><li>Write the question number exactly as in the paper, and cross out blank pages: the paper asks for both.</li><li>From 2 February some candidates sit two papers in a day. Eat between the sessions, and do not open a new book.</li></ul></div></section>
<section class="band" id="faq"><div class="wrap prose" style="max-width:900px"><h2>Questions candidates ask</h2>{faq}</div></section>
{wa}
{yt}
{js}"""
