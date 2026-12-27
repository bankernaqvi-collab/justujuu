# CSS optional subjects: a short outline of each FPSC syllabus, written in our own words (owner, 13 Dec 2026: "all syllabus
# should be updated for all subjects"). Source: FPSC, Revised Syllabi for CE-2016 and onwards (split PDFs in
# assets/files/css-syllabus/; Urdu Literature, Punjabi and Balochi read from the page images). The official PDF is the authority.
# OPT[slug] = (marks, [outline lines], [related practice]); related items are ('Subject', 'Topic' or None, label) or ('href', url, label).
# READY lists the subjects with their own notes and MCQs on Justujuu (written into build.py's optional section and the CSS corner).

R = lambda s, t=None, l=None: (s, t, l)
H = lambda url, label: ('href', url, label)

OPT = {
 # ---------- Group I (one subject, 200 marks) ----------
 'accountancy-and-auditing': ('200 (two papers)', [
   '<b>Paper I:</b> financial accounting (principles and concepts, the accounting cycle and financial statements under IFRS, accounts of sole traders, partnerships, companies, banks, not-for-profit and public-sector bodies, depreciation, ratio analysis) and cost and management accounting (materials, labour and overheads, job and process costing, budgets, standard costing, decision-making).',
   '<b>Paper II:</b> auditing (nature, standards, internal control, evidence, the audit report, the auditor’s rights and duties), public-sector auditing and the Auditor-General, taxation of income and sales tax in Pakistan, and business mathematics and statistics for finance.'],
   [R('Accounting, Auditing and Public Finance', None, 'Accounting, Auditing and Public Finance MCQs and notes')]),
 'economics': ('200 (two papers)', [
   '<b>Paper I:</b> microeconomics (demand, supply, elasticity, the firm, factor pricing), macroeconomics (national income, consumption, multiplier, employment, inflation), money and banking (central banks, credit control, monetary policy, IS-LM), public finance (taxes, debt, deficit financing, fiscal policy), international trade theory and economic development.',
   '<b>Paper II:</b> the economy of Pakistan: measuring development, planning experience, agriculture, industry, trade and aid, privatisation, interest-free banking, energy policy, the social sector and the major issues of today (energy, corruption, debt, the IMF).'],
   [R('Pakistan Economy and Development', None, 'Pakistan Economy and Development notes and MCQs')]),
 'computer-science': ('200 (two papers)', [
   '<b>Paper I:</b> introduction to computing, programming fundamentals, object-oriented programming, algorithms and data structures, software engineering and compiler construction.',
   '<b>Paper II:</b> computer organisation and architecture, communications and networks, operating systems, database systems, digital image processing, and web engineering and technologies.'],
   [R('Computer Science and Information Technology', None, 'Computer Science and IT MCQs')]),
 'political-science': ('200 (two papers)', [
   '<b>Paper I:</b> Western political thought (Plato to Rawls, Fukuyama and Foucault) and Muslim political thought (al-Farabi to Iqbal and Rashid Rida); the state system; political concepts, Western and Islamic; comparative politics; participation, parties and elections; political institutions; forms of government; ideologies; local government.',
   '<b>Paper II:</b> comparative study of the political systems of the USA, UK, France, Germany, Russia, China, India, Iran, Turkey and others; global and regional integration; political movements in colonial India; government and politics in Pakistan; international relations.'],
   []),
 'international-relations': ('200 (two papers)', [
   '<b>Paper I:</b> the nation-state system; theories from realism and idealism to constructivism and feminism; security, power, balance of power and foreign policy; war, strategic culture and deterrence (India and Pakistan); international political economy; nationalism and globalisation; diplomacy, international law and arms control; the UN and other institutions.',
   '<b>Paper II:</b> relations between the two world wars, the Cold War and after; international and regional organisations; foreign policies of selected countries; South Asia; weapons of mass destruction; contemporary issues such as Kashmir, Palestine and the great powers.'],
   []),
 # ---------- Group II (up to 200 marks) ----------
 'physics': ('200 (two papers)', [
   '<b>Paper I:</b> mechanics (vectors, Newton’s laws, conservation laws, rigid bodies, gravitation, special relativity), fluid mechanics, waves, oscillations and optics, heat and thermodynamics.',
   '<b>Paper II:</b> electricity and magnetism, modern and quantum physics, solid-state physics and nuclear physics.'],
   [R('General Science and Ability for CSS', None, 'General Science (physical sciences) for the compulsory paper')]),
 'chemistry': ('200 (two papers)', [
   '<b>Paper I:</b> physical and inorganic chemistry: atomic structure and quantum chemistry, electrochemistry, thermodynamics, kinetics, surface chemistry and catalysis, chemometrics, separation methods, acids and bases, d- and f-block elements.',
   '<b>Paper II:</b> organic and biochemistry: basic concepts, hydrocarbons, aromatic compounds, functional groups, substitution and elimination, stereochemistry, spectroscopy, biomolecules, metabolism and chemical industries.'],
   []),
 'applied-mathematics': ('100', [
   'Vector calculus (10%), statics (10%), dynamics (10%), ordinary differential equations (20%), Fourier series and partial differential equations (20%) and numerical methods (30%). No MCQ part.'],
   []),
 'pure-mathematics': ('100', [
   'Modern algebra: groups, rings, fields and vector spaces, linear transformations and matrices (40); calculus and analytic geometry (40); complex variables (20). No MCQ part.'],
   []),
 'statistics': ('100', [
   '<b>Part I:</b> descriptive statistics, probability, probability distributions (binomial, Poisson, normal), regression and correlation, non-parametric methods.',
   '<b>Part II:</b> sampling and sampling distributions, statistical inference (estimation and tests), design of experiments, and population and vital statistics.'],
   [R('Basic Mathematics', 'Basic Statistics', 'Basic Statistics MCQs')]),
 'geology': ('100', [
   '<b>Part I:</b> physical geology, stratigraphy and palaeontology, mineralogy, structural geology and plate tectonics, petrology.',
   '<b>Part II:</b> geophysics, sequence stratigraphy, petroleum geology, engineering and environmental geology, mineral and energy resources, economic and applied geology.'],
   []),
 # ---------- Group III (one subject, 100 marks) ----------
 'business-administration': ('100', [
   'Management (functions, planning, strategy, structure, change, leadership and motivation), human resource management, financial management (time value of money, financial statements, risk and return, capital budgeting), operations and supply-chain management, and marketing.'],
   []),
 'public-administration': ('100', [
   'Concepts and approaches (from traditional administration to New Public Management and governance, and the Islamic concept); classical and modern theories; public policy and planning; budgeting and financial management; managing people; administrative law; management skills; the civil service of Pakistan; provincial and local government; reforms, accountability and development.'],
   []),
 'governance-and-public-policies': ('100', [
   'Governance and good governance and their indicators (World Bank and others) applied to Pakistan; governance theories; planning institutions (ECNEC, the Planning Commission, the cabinet); accountability; bureaucracy; making and carrying out public policy; multi-level governance, federalism and devolution; the citizen’s role; good governance in Islam.'],
   []),
 'town-planning-and-urban-management': ('100', [
   'What town planning is; planned towns in history (from the Indus valley to Europe); urbanisation and settlement hierarchy; planning in Pakistan (five-year, regional and master plans); managing urban growth (land use, building control, encroachments, transport); housing and community development; urban design and policy; sustainability; urban information systems.'],
   []),
 # ---------- Group IV (one subject, 100 marks) ----------
 'history-of-pakistan-and-india': ('100', [
   'Muslim rule and heritage in India (712–1857); British rule and the War of 1857; constitutional reforms and the parties; the Muslim struggle from Shah Waliullah and Sir Syed to the Khilafat movement and the Fourteen Points; the Pakistan Movement (1930–1947); Pakistan since 1947: early challenges, military rule, the separation of East Pakistan, democracy and foreign policy.'],
   [R('Pre-Partition History', None, 'Pre-Partition History notes and MCQs'), R('Pakistan Studies', None, 'Pakistan Studies MCQs'), H('pakistan-affairs.html', 'Pakistan Affairs notes')]),
 'islamic-history-and-culture': ('100', [
   '<b>Part I:</b> the Near East before Islam; the life and mission of the Prophet (PBUH); the Rightly Guided Caliphs; the political system of the early Islamic state; early institutions (law, administration, defence); the Umayyads.',
   '<b>Part II:</b> the Abbasids of Baghdad, Muslim Spain, the Crusades, the Ottoman Empire, Sufism, and Islam and modernity in today’s world.'],
   [R('Islamic Studies', 'Islamic History: Ghazwat, Caliphates and Conquests', 'Islamic history MCQs'), H('islamic-studies-css-pms.html', 'Islamic Studies notes')]),
 'british-history': ('100', [
   '<b>Part I:</b> from the Glorious Revolution (1688) through the Hanoverians, the unions with Scotland and Ireland, the French wars, the industrial revolution, Peel, the Victorian and Edwardian eras, to the First World War and the Depression.',
   '<b>Part II:</b> Britain in the Second World War, the Cold War, the Commonwealth and decolonisation, Europe and the EEC, and from Thatcher to Cameron (1979–2012).'],
   []),
 'european-history': ('100', [
   '<b>Part I:</b> the French Revolution and Napoleon, the Concert of Europe, nationalism, liberalism and the industrial revolution, the Eastern Question, the unification of Italy and of Germany, and the origins of the First World War.',
   '<b>Part II:</b> the First World War and the League, the dictatorships (Mussolini, Hitler, Stalin), the Second World War, post-war and Cold War Europe, and Europe from 1991 to 2012.'],
   []),
 'history-of-usa': ('100', [
   'From before 1492 to the colonies and independence; expansion from 13 to 50 states; the Constitution; the Civil War; industrialisation and world power; the two world wars; the Cold War and the sole superpower; the UN; the war on terror and Pakistan; the Progressive Era, the New Deal and civil rights; presidential elections, Congress and the separation of powers.'],
   [H('international-relations.html', 'International Relations notes (the Cold War and US foreign policy)')]),
 # ---------- Group V (one subject, 100 marks) ----------
 'gender-studies': ('100', [
   'Gender studies as a field; the social construction of gender; feminist theories (liberal, radical, Marxist, postmodern and others) and movements in the West and in Pakistan; gender and development (WID, WAD, GAD); the status of women in Pakistan (health, education, work, law); gender and governance; gender-based violence; case studies.'],
   []),
 'environmental-sciences': ('100', [
   'The history of environmental thought (from Stockholm 1972 to Rio+20 and the development goals); sustainable development issues; environmental science as a joined-up discipline; pollution of air, water and soil; climate change; environmental governance and law; global initiatives; environmental impact assessment and management.'],
   [R('Environment Studies', None, 'Environment Studies MCQs'), R('General Science and Ability for CSS', 'Four Spheres of the Environment', 'Environment in General Science')]),
 'agriculture-and-forestry': ('100', [
   '<b>Agriculture (50):</b> integrated agriculture, the challenges of Pakistan’s agriculture, climate and crops, soils, crop genetics and seed, horticulture and pest management, rainfed and irrigated farming, land reform and agriculture’s role in the economy.',
   '<b>Forestry (50):</b> forests, rangelands and wildlife, forest management and wood industries, range management, forest statistics, agroforestry and social forestry, watershed management and climate change, forest laws and policies.'],
   [R('Pakistan Economy and Development', 'Agriculture', 'Agriculture in the Pakistan Economy')]),
 'botany': ('100', [
   'Algae, fungi and bryophytes; pteridophytes and gymnosperms; anatomy and embryology; taxonomy of flowering plants; plant physiology (water relations, nutrition, hormones, photosynthesis, respiration); ecology and conservation; cytology; genetics; evolution; molecular biology.'],
   []),
 'zoology': ('100', [
   'Animal diversity: invertebrates (protozoa to echinoderms) and chordates (fishes to mammals); the principles of animal life (cell, energy, genetics, evolution, ecology); animal form and function (body systems).'],
   []),
 'english-literature': ('100', [
   'Prescribed essays (Russell, Orwell, Emerson) and short stories (Maugham, Chesterton, O. Henry) 10 each; poetry (Wordsworth, Keats, Tennyson, Yeats, Eliot, Larkin and others) 20; drama (Shakespeare, Congreve, Shaw, Pinter, Beckett, O’Neill) 20; novels (Hardy, Lawrence, Orwell, Joyce, Murdoch and others) 20; literary theory and criticism 20.'],
   [R('English', None, 'English MCQs')]),
 'urdu-literature': ('100', [
   'Study of Urdu literature (25): the Islamic identity of Urdu, twentieth-century literary movements and the idea of Pakistani literature. Poetry (25): Mir, Ghalib, Hali’s Musaddas and Iqbal; then Faiz, N. M. Rashid, Majeed Amjad and Nasir Kazmi. Prose (25): Shibli and Maulvi Abdul Haq; Manto, Ahmad Nadeem Qasmi and Mushtaq Ahmad Yousufi. Precis (10) and essay (15). Answered in Urdu.'],
   [R('Urdu', 'Urdu Literature: Writers, Titles and Works', 'Urdu writers and works MCQs'), H('pms-urdu.html', 'Urdu notes (PMS paper)')]),
 # ---------- Group VI (one subject, 100 marks) ----------
 'law': ('100', [
   'Definitions of crime; arbitration; the civil courts and their jurisdiction; and the main provisions of the Code of Civil Procedure 1908, the Pakistan Penal Code 1860, the Qanun-e-Shahadat Order 1984 and the Code of Criminal Procedure 1898.'],
   [R('LAW-GAT', 'Civil Procedure Code, 1908', 'Civil Procedure Code MCQs'), R('LAW-GAT', 'Pakistan Penal Code, 1860', 'Penal Code MCQs'), R('LAW-GAT', 'Code of Criminal Procedure, 1898', 'Criminal Procedure Code MCQs'), R('LAW-GAT', 'Law of Evidence: Qanun-e-Shahadat Order, 1984', 'Qanun-e-Shahadat MCQs')]),
 'constitutional-law': ('100', [
   'Basic concepts (conventions, rule of law, due process, separation of powers, judicial review and interpretation, fundamental rights); constitutional principles of the UK, USA, France, Russia, China, Pakistan, India and Turkey; the constitutional history of Pakistan from the 1935 Act to the amendments of the 1973 Constitution; and eighteen leading cases, from Maulvi Tamizuddin Khan (1955) to the Sindh High Court Bar Association case (2009).'],
   []),
 'international-law': ('100', [
   'Nature and sources of international law (Article 38 of the ICJ Statute); international and national law; states and recognition; treaties (Vienna Convention); peaceful settlement of disputes; humanitarian law; the use of force; international institutions; territory, responsibility and jurisdiction of states; succession; the individual; economic interests; diplomats and consuls; war and neutrality.'],
   [R('LAW-GAT', 'International Law: UN Charter and ICJ', 'International Law MCQs')]),
 'muslim-law-and-jurisprudence': ('100', [
   'Sources of Islamic law (Quran, Sunnah, ijma, qiyas, ijtihad) and the principles of jurisprudence; criminal law (hadd, ta’zir, qisas and diyat); family law (marriage, dower, divorce, khula, custody, succession); contract; Islamic banking and insurance; Islamic international law and human rights; the Dissolution of Muslim Marriages Act 1939 and the Muslim Family Laws Ordinance 1961.'],
   [R('LAW-GAT', 'Islamic Jurisprudence (Nyazee)', 'Islamic Jurisprudence MCQs')]),
 'mercantile-law': ('100', [
   'Contract Act 1872, Sale of Goods Act 1930, Partnership Act 1932, Negotiable Instruments Act 1881, Competition Act 2010, Electronic Transactions Ordinance 2002, arbitration law, Consumer Protection Act, the Companies Ordinance 1984 and the Electronic Fund Transfer Act 2007.'],
   []),
 'criminology': ('100', [
   'Basic concepts and the scope of criminology; types of criminals; theories of crime (biological, psychological, sociological, Islamic); juvenile delinquency and juvenile justice; the criminal justice system (police, courts, prosecution, prisons, probation and parole); punishment and reform; criminal investigation and its techniques; international policing; modern concepts in criminology.'],
   []),
 'philosophy': ('100', [
   'What philosophy is; its methods (Socratic, inductive, deductive, dialectical, fallibilist); theories of knowledge (rationalism, empiricism, Kant, Bergson); idealism, realism and materialism; ethics (virtue, Kant, utilitarianism, social contract); Muslim thinkers from al-Farabi to Iqbal; existentialism, pragmatism and postmodernism.'],
   []),
 # ---------- Group VII (one subject, 100 marks) ----------
 'journalism-and-mass-communication': ('100', [
   'Communication and its models (Lasswell, Shannon-Weaver, Schramm and others); mass-communication theories; international communication and the North-South imbalance; media and society; mass media in Pakistan; development communication; public relations; media laws and ethics.'],
   []),
 'psychology': ('100', [
   'Psychology as a science; the biological basis of behaviour; sensation and perception; learning and memory; motivation and emotion; psychological assessment; personality; intelligence; social influence and groups; development across life; abnormal and clinical psychology; organisational psychology.'],
   []),
 'geography': ('100', [
   '<b>Part I, physical geography:</b> landforms and plate tectonics, climate and the atmosphere, oceans, and environmental change and hazards.',
   '<b>Part II, human geography:</b> culture, languages and religions, agriculture and population, political geography, and the geography of Pakistan.'],
   [R('Geography', None, 'Geography MCQs')]),
 'sociology': ('100', [
   'General sociology (the individual, culture, society, social interaction and class, social control, institutions, social change); sociological theory (from Comte, Durkheim, Weber and Marx to modern theorists, and Ibn Khaldun); methods of social research; and the sociology of Pakistan.'],
   [R('Pakistan Studies II', 'Social Problems of Pakistan', 'Social Problems of Pakistan')]),
 'anthropology': ('100', [
   'What anthropology is; social anthropology (culture, family and marriage, kinship, economic, political and religious organisation, today’s human problems); urban anthropology; social and cultural change; ethnicity and race; anthropological theories; research methods.'],
   []),
 'punjabi': ('100', [
   'Language and history (15); classical poetry: Baba Farid, Shah Hussain, Sultan Bahu, Bulleh Shah, Waris Shah’s Heer and Saif-ul-Mulook (15); modern poetry (15); Islamic literature (10); creative prose: stories, a novel, drama and essays (15); research and criticism (15); genres and folk literature such as mahiya, dhola, boli and tappa (15).'],
   []),
 'sindhi': ('100', [
   'The antiquity and dialects of Sindhi; folk literature; the periods of Sindhi literature from the Soomras to today; classical poets (Qazi Qadan, Shah Karim, Shah Abdul Latif Bhittai, Sachal Sarmast, Sami and others) and their forms; modern poets and forms; prose writers and prose forms; grammar, translation and essay. Answered in Sindhi.'],
   []),
 'pashto': ('100', [
   'The origin, dialects and alphabet of Pashto; grammar; the history of Pashto literature and its movements; an essay on Pashto culture and personalities; translation to and from Pashto; prose and poetry criticism; classical poets (Khushal Khan Khattak, Rahman Baba, Abdul Hamid and others), modern poets (Hamza Shinwari, Ghani Khan and others) and folk forms (tappa, charbeta, landay) and proverbs.'],
   []),
 'balochi': ('100', [
   'Poetry: folk, classical and modern poets; prose: folk tales and modern forms (novel, short story, drama, travelogue, humour); the history and culture of the Baloch; the Balochi language (dialects, script, standard language and grammar); and literary criticism. Answered in Balochi.'],
   []),
 'persian': ('100', [
   '<b>Part I:</b> the old Persian languages, the rise of new Persian, classical Persian literature from the Samanids to the constitutional movement, modern poetry and fiction, Persian beyond Iran (Afghanistan, Tajikistan, the subcontinent), grammar and the four styles, an essay in Persian and translation into Persian.',
   '<b>Part II:</b> close reading of prescribed prose and poetry texts.'],
   []),
 'arabic': ('100', [
   'Pre-Islamic poetry and the Mu’allaqat; the eloquence of the Quran and its influence; Umayyad poetry; Abbasid and Andalusian poetry and prose (Mutanabbi, Abu Tammam, Ibn al-Muqaffa, al-Jahiz, Ibn Zaydun); modern drama, novel, short story and poetry (Tawfiq al-Hakim, Taha Husain, Naguib Mahfouz, Ahmad Shawqi); criticism and oratory; Arabic in the subcontinent; grammar, translation and composition.'],
   []),
}

READY = {
 'political-science': [H('political-science.html', 'Notes, MCQs and exam guide'), H('exams/css-political-science-paper-1.html', 'Paper I MCQ practice'), H('exams/css-political-science-paper-2.html', 'Paper II MCQ practice')],
 'international-relations': [H('international-relations.html', 'Notes, MCQs and guide'), H('exams/css-international-relations-paper-1.html', 'Paper I MCQ practice'), H('exams/css-international-relations-paper-2.html', 'Paper II MCQ practice')],
 'gender-studies': [H('gender-studies-css.html', 'Notes, MCQs and guide'), H('exams/css-gender-studies.html', 'MCQ practice (20 MCQs)')],
 'sociology': [H('sociology-css.html', 'Notes, MCQs and guide'), H('exams/css-sociology.html', 'MCQ practice (20 MCQs)')],
 'english-literature': [H('english-literature-css.html', 'Notes, MCQs and guide'), H('exams/css-english-literature.html', 'MCQ practice (20 MCQs)')],
 'philosophy': [H('philosophy-css.html', 'Notes, MCQs and guide'), H('exams/css-philosophy.html', 'MCQ practice (20 MCQs)')],
 'law': [H('law-css.html', 'Notes, MCQs and guide'), H('exams/css-law.html', 'MCQ practice (20 MCQs)')],
 'business-administration': [H('business-administration-css.html', 'Notes, MCQs and guide'), H('exams/css-business-administration.html', 'MCQ practice (20 MCQs)')],
 'geography': [H('geography-css.html', 'Notes, MCQs and guide'), H('exams/css-geography.html', 'MCQ practice (20 MCQs)')],
 'accountancy-and-auditing': [H('accountancy-auditing-css.html', 'Notes, MCQs and guide'), H('exams/css-accountancy-auditing-paper-1.html', 'Paper I MCQ practice'), H('exams/css-accountancy-auditing-paper-2.html', 'Paper II MCQ practice')],
 'computer-science': [H('computer-science-css.html', 'Notes, MCQs and guide'), H('exams/css-computer-science-paper-1.html', 'Paper I MCQ practice'), H('exams/css-computer-science-paper-2.html', 'Paper II MCQ practice')],
 'statistics': [H('statistics-css.html', 'Notes, MCQs and guide'), H('exams/css-statistics.html', 'MCQ practice (20 MCQs)')],
 'town-planning-and-urban-management': [H('town-planning-css.html', 'Notes, MCQs and guide'), H('exams/css-town-planning.html', 'MCQ practice (20 MCQs)')],
 'agriculture-and-forestry': [H('agriculture-forestry-css.html', 'Notes, MCQs and guide'), H('exams/css-agriculture-forestry.html', 'MCQ practice (20 MCQs)')],
 'applied-mathematics': [H('applied-mathematics-css.html', 'Notes, MCQs and guide'), H('exams/css-applied-mathematics.html', 'Concept MCQs (the paper has no MCQ part)')],
 'botany': [H('botany-css.html', 'Notes, MCQs and guide'), H('exams/css-botany.html', 'MCQ practice (20 MCQs)')],
 'geology': [H('geology-css.html', 'Notes, MCQs and guide'), H('exams/css-geology.html', 'MCQ practice (20 MCQs)')],
 'pure-mathematics': [H('pure-mathematics-css.html', 'Notes, MCQs and guide'), H('exams/css-pure-mathematics.html', 'Concept MCQs (the paper has no MCQ part)')],
 'zoology': [H('zoology-css.html', 'Notes, MCQs and guide'), H('exams/css-zoology.html', 'MCQ practice (20 MCQs)')],
 'criminology': [H('criminology-css.html', 'Notes, MCQs and guide'), H('exams/css-criminology.html', 'MCQ practice (20 MCQs)')],
 'mercantile-law': [H('mercantile-law-css.html', 'Notes, MCQs and guide'), H('exams/css-mercantile-law.html', 'MCQ practice (20 MCQs)')],
 'muslim-law-and-jurisprudence': [H('muslim-law-css.html', 'Notes, MCQs and guide'), H('exams/css-muslim-law.html', 'MCQ practice (20 MCQs)')],
 'anthropology': [H('anthropology-css.html', 'Notes, MCQs and guide'), H('exams/css-anthropology.html', 'MCQ practice (20 MCQs)')],
 'european-history': [H('european-history-css.html', 'Notes, MCQs and guide'), H('exams/css-european-history.html', 'MCQ practice')],
 'islamic-history-and-culture': [H('islamic-history-css.html', 'Notes, MCQs and guide'), H('exams/css-islamic-history-culture.html', 'MCQ practice')],
 'history-of-usa': [H('history-of-usa.html', 'Notes, MCQs and guide'), H('exams/css-history-of-usa.html', 'MCQ practice (20 MCQs)')],
 'punjabi': [H('punjabi-css.html', 'Notes, MCQs and guide (in Punjabi)'), H('exams/css-punjabi.html', 'MCQ practice (20 MCQs)')],
 'psychology': [H('psychology-css.html', 'Notes, MCQs and guide'), H('exams/css-psychology.html', 'MCQ practice')],
 'pashto': [H('pashto-css.html', 'Notes, MCQs and guide (in Pashto)'), H('exams/css-pashto.html', 'MCQ practice (20 MCQs)')],
 'public-administration': [H('public-administration-css.html', 'Notes, MCQs and guide'), H('exams/css-public-administration.html', 'MCQ practice')],
 'governance-and-public-policies': [H('governance-css.html', 'Notes, MCQs and guide'), H('exams/css-governance-public-policies.html', 'MCQ practice')],
 'economics': [H('economics-css.html', 'Notes, MCQs and guide'), H('exams/css-economics-paper-1.html', 'Paper I MCQ practice'), H('exams/css-economics-paper-2.html', 'Paper II MCQ practice')],
 'chemistry': [H('chemistry-css.html', 'Notes, MCQs and guide'), H('exams/css-chemistry-paper-1.html', 'Paper I MCQ practice'), H('exams/css-chemistry-paper-2.html', 'Paper II MCQ practice')],
 'physics': [H('physics-css.html', 'Notes, MCQs and guide'), H('exams/css-physics-paper-1.html', 'Paper I MCQ practice'), H('exams/css-physics-paper-2.html', 'Paper II MCQ practice')],
 'environmental-sciences': [H('environmental-science-css.html', 'Notes, MCQs and guide'), H('exams/css-environmental-science.html', 'MCQ practice (20 MCQs)')],
 'constitutional-law': [H('law.html', 'Constitutional Law notes (six chapters)'), H('mcqs/constitutional-law.html', 'Constitutional Law MCQs'), H('notes/constitutional-cases.html', 'All eighteen leading cases')],
}
