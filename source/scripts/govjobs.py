"""Government jobs board (owner, 29 Dec 2026: "Henceforth I will upload the government jobs announced by various departments and
their basic details. Create a job section.").

One BATCH per file the owner sends (his research reports, e.g. "Pakistan Government Jobs 29 Dec 2026.docx", kept git-ignored in
source/inputs/govjobs/). Each job is written here in our own words from that file. Rules:
- only official links (gov.pk / gob.pk / gop.pk / edu.pk / org.pk testing services, NJP, the commission's portal); never the
  third-party job or preparation sites the reports cite; a bank or company owned by a government: its own site (bok.com.pk,
  pnsc.com.pk); etea.online is ETEA's own application site (linked from etea.edu.pk, checked 1 Jan 2027);
- `confirm: True` for items the report itself marks as not confirmed or taken from secondary listings (shown apart, excluded
  from no total, with a "check the official notice" label);
- `onsite` = the job already has a page on our preparation side (PPSC, BPSC, ECP ...): the board says so and links it;
- `prep` = Justujuu practice that fits the written test, where one fits;
- `close` = last date, ISO, with a Pakistan time if the notice gives one ('2027-01-04T14:00'). A job leaves the board 30 days
  after it closes (build.py) and moves to "Recently closed" in the browser on the day it closes.
Each table is (heading, [column names], rows); a row is a list of cells in that order.
"""

# Air University lists its posts one by one on its portal, each with its own last date: one card per date. (post, campus, portal number)
_M, _H, _F, _K, _KH = 'Main Campus, Islamabad', 'H-11 Campus, Islamabad', 'Fazaia Medical College, Islamabad', 'Karachi Campus', 'Kharian Campus'
AIR = [
 ('2026-12-31', 'seven medical faculty posts', [('Senior Registrar, Nephrology', _F, 3321), ('Assistant Professor, Anatomy', _F, 3226), ('Senior Registrar, Accident and Emergency', _F, 2982),
    ('Assistant Professor, Accident and Emergency', _F, 2981), ('Assistant Professor, Critical Care', _F, 2924), ('Senior Registrar, Critical Care', _F, 2922), ('Senior Registrar, Family Medicine', _F, 2141)]),
 ('2027-01-01', 'Lecturer, Computer Science', [('Lecturer, Computer Science', _M, 3402)]),
 ('2027-01-03', 'visiting faculty, lecturer, laboratory and office posts', [('Visiting Faculty, Psychology', _H, 3452), ('Visiting Faculty, Statistics and Data Analytical Sciences', _M, 3450), ('Visiting Faculty, English', _H, 3451),
    ('Manager Marketing and Media Affairs', _M, 3421), ('Consultant', _H, 3407), ('Laboratory Assistant', _F, 3401), ('Lecturer (Solid Mechanics / Thermofluids / Vibrations and Controls)', _M, 3403), ('Registration Assistant', _H, 1970)]),
 ('2027-01-04', 'Associate Professor, Cyber Security', [('Associate Professor, Cyber Security', _M, 2716)]),
 ('2027-01-08', 'seven AUCETS posts (finance, product, sales, office)', [('Finance Manager', _M, 3447), ('Junior Account Officer', _M, 3443), ('SOC Manager', _M, 3406), ('Product Manager', _M, 3405),
    ('Quality Assurance Lead', _M, 3344), ('Sales Executive', _M, 3141), ('Personal Assistant', _M, 3129)]),
 ('2027-01-11', 'business and aviation faculty', [('Assistant Professor, Business Analytics', _H, 3048), ('Lecturer, Accounting', _H, 2708), ('Lecturer, Finance', _H, 2704), ('Lecturer, Fintech', _H, 2336), ('Lecturer, Aviation Management', _H, 2335)]),
 ('2027-01-12', 'examination, registration, business and faculty posts', [('Registration Assistant', _M, 3453), ('Examination Assistant', _M, 3441), ('Examination Officer', _M, 3442), ('Business Development Manager, AUCETS', _M, 3404),
    ('Business Development Officer', _K, 3446), ('Lecturer', _KH, 3449), ('Associate Professor', _KH, 3448)]),
 ('2027-01-13', 'Visiting Faculty, Humanities and Education', [('Visiting Faculty, Humanities and Education', _H, 3454)]),
 ('2027-01-17', 'Associate Professor, Business Administration, Kamra', [('Associate Professor, Business Administration', 'Kamra Campus', 3056)]),
 ('2027-01-14', 'Carpenter and Driver, Karachi', [('Carpenter', _K, 3444), ('Driver', _K, 3445)]),
]


def _air(close, what, posts):
    return dict(id='air-university-' + close, title=f'Air University: {what}', org='Air University', region='Sindh' if all(p[1] == _K for p in posts) else 'Punjab' if all(p[1] == 'Kamra Campus' for p in posts) else 'Islamabad', close=close,
                summary='Listed on the university’s own jobs portal. The list does not give the number of seats; open a post for its education, experience and pay.',
                tables=[('Posts', ['Post', 'Campus'], [[a, b] for a, b, _ in posts])],
                how='Make a profile on the university’s jobs portal and apply for each post there. If a link below does not open, choose the post on the portal.',
                links=[('University jobs portal', 'https://portals.au.edu.pk/Jobs')] + [(a, f'https://portals.au.edu.pk/Jobs/job/detail/{n}') for a, _, n in posts])


BATCHES = [{'date': '2026-12-29', 'jobs': [

 dict(id='pakistan-digital-authority-member', title='Member, Pakistan Digital Authority', org='Ministry of IT and Telecommunication',
      region='Federal', close='2026-12-30', seats=1,
      summary='One five-year appointment at market-based pay. Upper age 62 at appointment.',
      tables=[('Eligibility', ['Requirement', 'Detail'], [
          ['Education', 'Bachelor’s in computing, IT, engineering, data science, economics, public policy or a related field; a higher degree is preferred.'],
          ['Experience', 'Ten years in digital transformation, technology policy, governance or related work.']])],
      how='Send one PDF by email to pda.recruitment@moitt.gov.pk, naming the post (Member). It must hold your CV, attested degrees and certificates, a photograph, your CNIC and a statement of up to 1,000 words on your experience, vision, suitability and contribution. No hard copy is needed. Government and semi-government employees apply through their employer with an NOC and must resign their present post if selected.',
      test='Shortlisted applicants only are contacted.',
      links=[('Ministry jobs page', 'https://moitt.gov.pk/Jobs'), ('NJP listing', 'https://www.njp.gov.pk/index.php/jobs/10809')]),

 dict(id='pakistan-railways-it-advisor', title='IT Advisor (MP-I), Ministry of Railways', org='Ministry of Railways',
      region='Federal', close='2026-12-31', seats=1,
      summary='Contract post in Islamabad, with travel. Upper age 62.',
      tables=[('Eligibility', ['Requirement', 'Detail'], [
          ['Education', 'Computer engineering, IT or computer science.'],
          ['Experience', 'PhD and 7 years (3 in major IT infrastructure), or a master’s (including MBA IT) and 9 years (5 in infrastructure). Experience of large organisations and the public sector is required.']])],
      how='Apply on the National Jobs Portal (NJP).',
      links=[('NJP listing', 'https://njp.gov.pk/jobs/10823'), ('Railways careers', 'https://pakrail.gov.pk/Career.aspx?pno=1')]),

 dict(id='pakistan-railways-senior-manager-contracts', title='Senior Manager Contracts (MP-III), Ministry of Railways', org='Ministry of Railways',
      region='Federal', close='2027-01-04', seats=1,
      summary='Contract post, posting anywhere in Pakistan (Lahore preferred), with travel. Upper age 62.',
      tables=[('Eligibility', ['Requirement', 'Detail'], [
          ['Education', 'A relevant PhD or master’s: supply chain, business (marketing or finance), or commercial, contract or corporate law (LLM included).'],
          ['Experience', 'PhD and 3 years, or master’s and 5 years, in land or real-estate contracts.']])],
      how='Apply on the National Jobs Portal (NJP).',
      links=[('NJP listing', 'https://www.njp.gov.pk/jobs/10843'), ('Railways careers', 'https://pakrail.gov.pk/Career.aspx?pno=1')]),

 dict(id='punjab-planning-development-board', title='Project posts, Punjab Planning and Development Board', org='Planning and Development Board, Punjab',
      region='Punjab', close='2026-12-31', seats=4,
      summary='Three kinds of project post. Punjab domicile; the age limits already include relaxation. Shortlisted candidates take a test or interview and bring their originals.',
      tables=[('Posts', ['Post', 'Seats', 'Age', 'Education and experience'], [
          ['Accounts and Finance Associate (PPS-7)', '1', '30–45', 'Master’s in finance, accounting or business administration (banking and finance); 5 years in budgeting, planning and reporting, including international audit.'],
          ['Data Processing Assistant (PPS-5)', '1', '25–40', 'Second-division BS (Hons) or master’s in computer science, IT or computer systems engineering; 2 years.'],
          ['Receptionist (PPS-5)', '2', '25–35', 'Graduate with 3 years of relevant experience.']])],
      how='Apply online on the Punjab Jobs Portal.',
      prep=[('typing-test.html', 'Typing speed test'), ('exams/ppsc-assistant-general-ability-2027.html', 'General ability mock')],
      links=[('Board advertisement (PDF)', 'https://pnd.punjab.gov.pk/system/files/P%26D%20Jobs%20Advertisment.pdf'), ('Punjab Jobs Portal', 'https://jobs.punjab.gov.pk/')]),

 dict(id='ministry-of-planning-contract-posts', title='33 contract posts, Ministry of Planning, Development and Special Initiatives', org='Ministry of Planning, Development and Special Initiatives',
      region='Federal', close='2027-01-01', seats=33,
      summary='Leadership posts for Uraan Pakistan and the sector teams, and research, analysis and support staff. Apply for each post separately on the National Jobs Portal.',
      tables=[('Uraan Pakistan and sector leadership (one seat each)', ['Post', 'Grade', 'Degree fields'], [
          ['Uraan Coordinator', 'PPS-10', 'Business administration, economics or data science'],
          ['Sector Lead, Exports, Enterprise and Employment', 'PPS-10', 'Commerce, business or economics'],
          ['Sector Lead, E-Pakistan and AI', 'PPS-10', 'Computer science, IT, AI, software engineering or data science'],
          ['Sector Lead, Environment and Climate Change', 'PPS-10', 'Environmental science, climate or agriculture'],
          ['Sector Lead, Energy and Infrastructure', 'PPS-10', 'Mechanical, civil or electrical power engineering'],
          ['Sector Lead, Equity and Empowerment', 'PPS-10', 'Sociology, gender studies or law'],
          ['Sector Lead, Macroeconomics', 'PPS-10', 'Economics or data science'],
          ['Head, Strategic Foresight Unit', 'PPS-10', 'Economics or data science'],
          ['Champion of Reforms', 'PPS-9/10', 'Business, public administration, economics or statistics (7 years’ experience)']]),
              ('Research, analysis and support', ['Post', 'Seats', 'Upper age', 'Education and experience'], [
          ['Research Associate (PPS-7/8)', '14', '45', 'Business administration, economics or a related degree; 3 years.'],
          ['Data Analyst / Data Visualizer (PPS-8)', '1', '45', 'Computing, data science, statistics or economics; 3 years.'],
          ['Office Assistant (PPS-5/6)', '4', '40', 'Intermediate; 1 year, with typing and record-keeping skills.'],
          ['Driver / Dispatch Rider (PPS-2)', '1', '55', 'Matric, driving licence, knowledge of traffic rules; 3 years.'],
          ['Office Boy (PPS-1)', '4', '55', 'Middle or equivalent; 2 years.']])],
      notes='The PPS-10 posts need ten years of experience and have an upper age of 55. The degree fields are examples: check the exact programme and level in each NJP record. No test scheme or fee was confirmed.',
      how='Sign in to the National Jobs Portal and apply for each post separately.',
      prep=[('typing-test.html', 'Typing speed test (Office Assistant)')],
      links=[('National Jobs Portal', 'https://www.njp.gov.pk/'), ('Uraan Coordinator (NJP)', 'https://www.njp.gov.pk/jobs/10824'), ('Research Associate (NJP)', 'https://www.njp.gov.pk/jobs/10833')]),

 dict(id='ppsc-advertisement-14-2026', title='PPSC Advertisement 14/2026: 266 contract posts', org='Punjab Public Service Commission',
      region='Punjab', close='2027-01-01', seats=266,
      summary='Fourteen cases: Deputy Director Statistics, Assistant Director Agriculture, accounts and audit officers, Stenographers, Assistants, Junior Clerks, Probation/Parole Officers, Civil Defence Officers, GIS Programmer and Network Administrator.',
      onsite=('ppsc-jobs-advt-14-2026.html', 'Full details, post by post, with practice for the tests'),
      prep=[('exams/ppsc-assistant-general-ability-2027.html', 'General ability mock (Assistant, Civil Defence Officer)'), ('exams/ppsc-junior-clerk-2027.html', 'Junior Clerk mock'),
            ('exams/ppsc-accounts-officer-2027.html', 'Accounts and audit officer mock'), ('exams/ppsc-probation-parole-officer-2027.html', 'Probation / Parole Officer mock'), ('typing-test.html', 'Typing speed test')],
      how='Apply on the PPSC portal with the case number followed by /2026.',
      test='Written MCQ papers of 100 marks in 90 minutes; skill tests for stenographers and clerks.',
      links=[('PPSC portal', 'https://www.ppsc.gop.pk/')]),

 dict(id='pakistan-software-export-board', title='Six kinds of post, Pakistan Software Export Board', org='Pakistan Software Export Board (PSEB)',
      region='Federal', close='2027-01-02', seats=12,
      summary='Internal audit, training and chip-design posts; the engineering posts are at NED Karachi, UET Lahore and NUST Islamabad.',
      tables=[('Posts', ['Post', 'Seats', 'Age', 'Education and experience'], [
          ['Manager Internal Audit', '1', 'up to 55', 'CA, CPA, ACMA or ACCA member and 5 years after qualifying; or a 16-year business, finance, accounting or commerce degree and 8 years (finalists: bachelor’s and 8 years after the intermediate professional exam, including articleship).'],
          ['Manager Training and Placements (PPS-8)', '1', '30–50', 'BS or MS in electrical, computer or related engineering; over 3 years.'],
          ['Support Staff (PPS-4)', '1', '25–40', 'FA or equivalent; 4 years in support work.'],
          ['Design Support Engineer (PPS-7)', '3', '25–35', 'BS or MS in electrical, computer or related engineering; over 1 year. One each at NED, UET Lahore and NUST.'],
          ['Assistant Manager Training, Digital IC Design and Verification (PPS-7)', '5', '25–35', 'Same as above; digital circuit design and verification. Two at NED, two at UET Lahore, one at NUST.'],
          ['Assistant Manager Training, Analog and Mixed-Signal IC Design (PPS-7)', '1', '25–35', 'Same as above; analog and mixed-signal design. At NUST.']])],
      notes='PEC registration is desirable for the engineering posts. No syllabus, test or fee was confirmed.',
      how='Open the NJP record, sign in and apply online.',
      links=[('National Jobs Portal', 'https://www.njp.gov.pk/'), ('Manager Internal Audit (NJP)', 'https://njp.gov.pk/jobs/10816')]),

 dict(id='ignite-assistant-manager-internal-audit', title='Assistant Manager Internal Audit (Grade III), Ignite', org='Ignite, National Technology Fund',
      region='Federal', close='2027-01-07', seats=1,
      summary='One contract post. Upper age 35.',
      tables=[('Eligibility', ['Requirement', 'Detail'], [
          ['Education', 'BCom, BBA, BS Accounting and Finance, ACCA or ICMA. ACCA/ICMA finalists and CA Intermediate candidates need the degree the notice names alongside.'],
          ['Experience', 'Three to five years of relevant work; CIA or another audit qualification preferred.']])],
      how='Apply online through the job record on the National Jobs Portal.',
      links=[('NJP listing', 'https://www.njp.gov.pk/jobs/10844')]),

 dict(id='uet-peshawar-berc-project', title='21 project posts, Buildings Energy Research Centre, UET Peshawar', org='University of Engineering and Technology Peshawar',
      region='Khyber Pakhtunkhwa', close='2027-01-04T14:00', seats=21,
      summary='Sustainable buildings project: contracts of up to 24 months, depending on performance and funding.',
      tables=[('Posts', ['Post', 'Seats', 'Education and experience'], [
          ['Project Manager', '1', 'Bachelor’s in mechanical, civil or environmental engineering; 7 years managing development projects.'],
          ['Procurement and Finance Lead', '1', 'Bachelor’s in finance, accounting, commerce, economics or business; 4 years.'],
          ['Project Coordinator', '1', 'MS in mechanical or civil engineering; 12 years.'],
          ['Account Assistant', '1', 'Bachelor’s in finance, business, commerce or economics; 2 years.'],
          ['Communication Officer', '1', 'Bachelor’s in public relations, journalism, development studies or business; experience as the notice states.'],
          ['HR Manager', '1', 'Bachelor’s in HR, business or economics; 5 years in HR.'],
          ['Research Analyst', '1', 'MS Engineering; 7 years, including climate or energy projects.'],
          ['Research Assistant', '4', 'Bachelor’s in engineering or architecture; 1 year.'],
          ['IT Professional', '3', 'Bachelor’s in computer science, IT or software engineering; 3 years.'],
          ['Trainee', '2', 'Bachelor’s in engineering or architecture; fresh graduates eligible.'],
          ['Graphics Designer', '1', 'Bachelor’s in design, fine arts, visual communication or multimedia; 2 years.'],
          ['Research Associate', '2', 'Bachelor’s in engineering; 2 years in research or technical work.'],
          ['Attendant', '2', 'Matric.']])],
      how='Send a cover letter, CV, CNIC, recent photograph and attested degrees and experience letters by email to berc@uetpeshawar.edu.pk or by post to BERC, UET Peshawar, to arrive by 2 pm on 4 January.',
      test='Interviews at BERC: 6 January for the first three posts, 7 January for the rest.',
      links=[('University advertisement (PDF)', 'https://www.uetpeshawar.edu.pk/wp-content/uploads/2026/12/BAUWENDE-II-Vacancies-Advertisement-1.pdf')]),

 dict(id='punjab-health-planning-finance-direct', title='Planning and finance posts (online), Punjab Health and Population Department', org='Health and Population Department, Punjab',
      region='Punjab', close='2027-01-05T23:59', seats=6,
      summary='Six senior posts applied for directly on the department’s portal. Punjab domicile.',
      tables=[('Posts', ['Post', 'Seats', 'Age', 'Education and experience'], [
          ['Director, Planning and Implementation', '1', '34–48', '16 years in civil engineering, project management or business, or MBBS/PharmD; registration and 12 years.'],
          ['Deputy Director, Works', '1', '27–42', 'Civil engineering, PEC registration; 5 years of public-sector building or health infrastructure work.'],
          ['Deputy Director, Services', '1', '27–42', 'Engineering, project management or MBA; 5 years in public-sector health planning, quality or monitoring (PEC for engineers).'],
          ['Chief Financial Officer', '1', '34–48', 'CA, CMA, ACCA or equivalent with membership; 12 years in accounts, finance and budgeting.'],
          ['Deputy Director, Corporate Finance', '2', '29–42', 'Accountancy membership and 7 years, or a finance and accounts master’s and 12 years; both with 2 public-sector years.']])],
      how='Apply on the Health Department portal by 11:59 pm on 5 January; no postal applications. Bring originals and attested copies to the interview, and an NOC if you are a public servant.',
      links=[('Health Department jobs portal', 'https://jobs.pshealthpunjab.gov.pk/'), ('Planning notice (PDF)', 'https://jobs.pshealthpunjab.gov.pk/Uploads/2026/December/23/8a1d4383-fae8-42f8-8987-a72911b2981e.pdf'),
             ('Finance notice (PDF)', 'https://jobs.pshealthpunjab.gov.pk/Uploads/2026/December/23/2d517c52-3135-4ee4-bf29-1759db3def80.pdf')]),

 dict(id='punjab-health-planning-wing-nts', title='Planning Wing posts through NTS, Punjab Health and Population Department', org='Health and Population Department, Punjab (through NTS)',
      region='Punjab', close='2027-01-05', seats=11,
      summary='Seven kinds of post, all needing 16 years of relevant education. NTS test; 50% to qualify.',
      tables=[('Posts', ['Post', 'Seats', 'Age', 'Field and experience'], [
          ['Assistant Director, Projects', '2', '25–40', 'Engineering, project management, public health or business; 3 years.'],
          ['Assistant Director, Civil', '4', '25–40', 'Civil engineering with PEC registration; 3 years.'],
          ['Assistant Director, Architect', '1', '25–40', 'Architecture with PCATP registration; 3 years.'],
          ['Assistant Director, Electrical', '1', '25–40', 'Electrical engineering with PEC registration; 3 years.'],
          ['Research Associate', '1', '24–38', 'Statistics, economics, public or business administration, or data science; 2 years.'],
          ['Data Analyst, SMDP', '1', '25–40', 'Computing, statistics, analytics or MIS; 3 years in data or monitoring systems.'],
          ['IT Analyst, SAP', '1', '25–40', 'Computing, software, IT or statistics; 3 years of SAP, PIFRA, ERP or enterprise systems.']])],
      how='Apply online on NTS, pay the fee through 1Bill, then courier the form, deposit slip, CNIC copy and two photographs to the address on the form so that NTS receives them by 5 January.',
      links=[('NTS projects', 'https://www.nts.org.pk/new/projectsnew.php'), ('Department notice (PDF)', 'https://pshealthpunjab.gov.pk/Upload/Jobs/shmnpkmj.ulw20261228.pdf')]),

 dict(id='punjab-cdc-disease-control-programmes', title='361 contract posts, Punjab Centre for Disease Control and Prevention', org='Directorate of Centre for Disease Control and Prevention, Punjab (through NTS)',
      region='Punjab', close='2027-01-05', seats=361,
      summary='Eight programmes: epidemics, hepatitis, immunisation, TB, surveillance and data, AIDS control, public health laboratories and physical rehabilitation centres. Punjab domicile. NTS test, 50% to qualify, then interview.',
      tables=[('Seats by programme', ['Programme', 'Posts', 'Seats'], [
          ['Epidemics Prevention and Control', '1 public health specialist, 2 research associates', '3'],
          ['Hepatitis and Infectious Control', '1 public health specialist, 2 research associates', '3'],
          ['Expanded Programme on Immunization', '1 public health specialist, 2 research associates', '3'],
          ['Tuberculosis Control', '1 public health specialist, 2 research associates', '3'],
          ['Surveillance and Data Sciences', '3 public health data analysts, 2 research associates', '5'],
          ['Punjab AIDS Control', '1 specialist, 2 research associates, 46 each of medical officer, psychologist / VCT counsellor and computer operator', '141'],
          ['Public Health Laboratories', 'Laboratory posts and 11 research associates (table below)', '118'],
          ['Physical Rehabilitation Centres', 'Management, clinical, nursing and technical posts (table below)', '85']]),
              ('Eligibility: first six programmes', ['Post', 'Age', 'Requirement'], [
          ['Public Health Specialist', '28–40', 'MBBS, PMDC registration and DPH, MPH or MSPH; 5 years, 2 of them in administration or project management.'],
          ['Research Associate', '24–40', '16 years in statistics, computer science, economics or management; 2 years.'],
          ['Public Health Data Analyst', '28–40', '16 years in data science, biostatistics or statistics; 5 years.'],
          ['Medical Officer', '25–40', 'PMDC-registered MBBS; 3 years in infectious disease or HIV care.'],
          ['Psychologist / VCT Counsellor', '25–40', 'Master’s in clinical or counselling psychology, sociology or behavioural science; 3 years of counselling.'],
          ['Computer Operator', '22–35', 'Second-division BA or BSc; BA holders also need a four-month accredited computer course.']]),
              ('Public Health Laboratories', ['Post', 'Seats', 'Age', 'Requirement'], [
          ['Senior Lab Technologist', '2', '30–45', '16 years in medical laboratory technology (MLT); 4 years in molecular or microbiology diagnostics.'],
          ['Microbiologist', '2', '30–45', '16 years in microbiology or MLT; 3 years.'],
          ['Molecular Biologist', '1', '30–45', '16 years in molecular biology or MLT; 3 years.'],
          ['Research Scientist', '1', '30–45', '16 years in virology, genetics, molecular biology or MLT; 3 years.'],
          ['Biosafety Officer', '2', '30–45', '16 years in MLT; 2 years in biosafety, infection control or laboratory quality.'],
          ['Medical Laboratory Technologist', '66', '25–35', '16 years in MLT; 1 year in diagnostics.'],
          ['Medical Laboratory Technician', '33', '25–35', 'Intermediate and an MLT diploma or certificate; 1 year.'],
          ['Research Associate', '11', '24–40', 'As above.']]),
              ('Physical Rehabilitation Centres', ['Post', 'Seats', 'Age', 'Requirement'], [
          ['Manager Admin and HR', '1', '30–45', '16 years in business, HR, management or physiotherapy; 7 years.'],
          ['Senior Prosthetist and Orthotist', '6', '26–40', 'Physiotherapy or prosthetics and orthotics degree; 4 years, including spinal injury work.'],
          ['Prosthetist and Orthotist', '12', '24–34', '16 years in the discipline; 2 clinical years.'],
          ['Physiotherapist', '12', '24–34', '16 years in physiotherapy; 2 clinical years.'],
          ['Speech Therapist', '6', '24–34', 'Speech therapy or pathology degree, or special education with a postgraduate speech diploma; 2 years.'],
          ['Clinical Psychologist', '6', '24–34', 'Clinical psychology degree, or MA Psychology with clinical training; 2 years.'],
          ['Nutritionist', '6', '24–34', 'Nutrition or dietetics degree; 2 years.'],
          ['P&O Technician', '18', '23–33', 'Two-year prosthetics or orthotics diploma; 1 year.'],
          ['Staff Nurse', '18', '23–33', 'BSc Nursing or the nursing and midwifery diploma, PNC registration; 1 year.']])],
      how='Apply online on NTS, pay through 1Bill and courier the form, deposit slip, CNIC copy and two photographs so that NTS receives them by 5 January.',
      test='NTS announces the written or skill test. 50% qualifies; the department may set a higher shortlisting mark. Interview after shortlisting. The topics were not published.',
      prep=[('typing-test.html', 'Typing speed test (Computer Operator)'), ('mcqs/computer-science-and-information-technology.html', 'Computer MCQs')],
      links=[('NTS projects', 'https://www.nts.org.pk/new/projectsnew.php'), ('CDC advertisement (PDF)', 'https://pshealthpunjab.gov.pk/Upload/Jobs/wzijurp2.j3i20261228.pdf')]),

 dict(id='islamabad-district-health-office', title='90 regular posts, District Health Office Islamabad', org='District Health Office, Islamabad Capital Territory',
      region='Islamabad', close='2027-01-06', seats=90,
      summary='Mostly Lady Health Workers (77 posts), plus office, field and support posts. Apply for each post on the National Jobs Portal.',
      tables=[('Posts', ['Post (BPS)', 'Seats', 'Age', 'Domicile', 'Qualification'], [
          ['Assistant (15)', '3', '18–33', 'ICT, Punjab, Sindh Urban', 'Graduation.'],
          ['Statistical Assistant (15)', '1', '18–30', 'ICT', 'Second-class bachelor’s; statistics, economics, maths, commerce, sociology or social work preferred.'],
          ['Steno Typist (14)', '1', '18–30', 'Sindh Urban', 'Intermediate, computer literacy, English shorthand 80 and typing 40 wpm.'],
          ['Lower Division Clerk (11)', '2', '18–30', 'ICT, Sindh Urban', 'Matric, typing 30 wpm, a three-week NITB basic IT course including MS Office.'],
          ['Lady Health Worker (5)', '77', '18–30', 'ICT', 'Matric; women living permanently in the recruitment locality.'],
          ['Fog Machine Operator (5)', '3', '18–30', 'ICT', 'Matric and 2 years operating fog machines.'],
          ['Driver (4)', '1', '18–35', 'ICT', 'Primary, valid LTV or HTV licence, knowledge of traffic rules.'],
          ['Aya / Female Helper (1)', '2', '18–37', 'ICT', 'Primary and 2 years; women only.']])],
      notes='The upper ages are those NJP shows; check any relaxation in the rules. No test syllabus or schedule was published.',
      how='Open each post on the National Jobs Portal and apply online.',
      prep=[('typing-test.html', 'Typing speed test (Steno Typist, Clerk)'), ('exams/ppsc-assistant-general-ability-2027.html', 'General ability mock (Assistant)')],
      links=[('National Jobs Portal', 'https://www.njp.gov.pk/'), ('Assistant (NJP)', 'https://www.njp.gov.pk/index.php/jobs/10852')]),

 dict(id='national-tb-programme', title='Finance and Admin Officer, Treatment Coordinator, National TB Programme', org='National TB Control Programme',
      region='Federal', close='2027-01-06', seats=2,
      summary='Two posts, upper age 50 each.',
      tables=[('Posts', ['Post', 'Requirement'], [
          ['Finance and Admin Officer', '16 years in finance, business, commerce, economics or accounting; 5 years in a large organisation. Public health and donor experience preferred.'],
          ['Treatment Coordinator', 'MBBS with MPH or equivalent; 3 full-time years in clinical work, training or patient management. HIV or preventive health experience preferred.']])],
      how='Apply on the NTP careers portal and upload your CNIC, CV, degrees, experience letters and a recent photograph. Government employees apply through their department. Shortlisted applicants are interviewed.',
      links=[('NTP careers portal', 'https://careers.ntp.gov.pk/JobWizard/Careers')]),

 dict(id='punjab-walled-city-authority', title='Seven posts, Punjab Walled Cities and Heritage Areas Authority', org='Punjab Walled Cities and Heritage Areas Authority (through NTS)',
      region='Punjab', close='2027-01-08', seats=7,
      summary='NTS written test, then interview. Punjab domicile. Upper age relaxation: 5 years for men, 8 for women.',
      tables=[('Posts', ['Post', 'BPS', 'Seats', 'Base age', 'Requirement'], [
          ['Assistant Director, Architect', '17', '2', '21–28', 'Bachelor’s in architecture.'],
          ['Assistant Director, Engineer', '17', '2', '21–28', 'BSc Civil Engineering.'],
          ['Computer Operator', '12', '3', '18–25', 'Intermediate with MS Office or ICS, and typing at 40 wpm.']])],
      fee='Rs 750 NTS test fee, by the prescribed challan.',
      how='Apply through NTS. Courier the form, payment proof, CNIC copy, two photographs, attested education records, Punjab domicile and experience letters to NTS, Plot 96, Street 4, H-8/1, Islamabad, with the post name at the top right of the envelope.',
      prep=[('typing-test.html', 'Typing speed test (Computer Operator)'), ('mcqs/computer-science-and-information-technology.html', 'Computer MCQs')],
      links=[('NTS projects', 'https://www.nts.org.pk/new/projectsnew.php'), ('NTS advertisement (PDF)', 'https://portal.nts.org.pk/uploads/projects/1797596408_Advertisement.pdf')]),

 dict(id='punjab-ppp-authority', title='67 contract posts, Punjab Public Private Partnership Authority', org='Punjab Public Private Partnership Authority, Finance Department',
      region='Punjab', close='2027-01-08', seats=67,
      summary='Senior and specialist posts in HR, audit, finance, law, engineering and sectors, and six associates. Most need 16 years of education. Shortlisted candidates take a test or interview.',
      tables=[('Posts', ['Serial and post', 'Seats', 'Background', 'Years of experience'], [
          ['1 Chief Human Resource Officer', '1', 'Business or public administration or HR management, with HR specialisation', '15'],
          ['2 Chief Internal Auditor', '1', 'Finance or accounting degree, or CA, ACCA, ACMA, CIMA, CPA or CIA', '15'],
          ['3–4 General Managers (infrastructure; social sector)', '2', 'Relevant engineering, management or social development degree', '12'],
          ['5–12 Sector specialists (one each: internal audit, fund management, urban development, transport, social sector, energy, production, IT)', '8', 'Degree matching the sector', '8'],
          ['13–17 Specialists (one each: contracts, project finance, risk, environmental assessment, capital markets)', '5', 'Relevant degree', '8'],
          ['18 Transactions Advisory', '2', 'Finance, accounting or a professional qualification', '8'],
          ['19 Project Finance', '13', 'Finance or another field in the notice', '8'],
          ['20 Legal / Contract Specialist', '12', 'Law or a legal qualification', '8'],
          ['21 Technical Specialist', '11', 'Engineering, planning, environment, health or social sector', '8'],
          ['22–23 Business Development Specialist; Delivery Lead', '2', 'Business or management', '8'],
          ['24–25 Managers (legal; digital marketing)', '2', 'Law or marketing', '7'],
          ['26 Legal Officer', '1', 'Law or a legal qualification', '4'],
          ['27–32 Associates (audit, legal, MIS, infrastructure, social sector, M&E)', '6', 'Relevant degree', '2'],
          ['33 Videographer / Photographer', '1', 'Fine arts, film, media, photography or visual design', '3']])],
      how='Both steps are compulsory: apply on the Punjab Jobs Portal, and send a hard copy of the online application with your CV, CNIC, certificates, experience letters, attested degrees from matric onwards and transcripts to the Authority at Imperium Tower, 12th and 13th floors, 1-H TEVTA Road, Gulberg II, Lahore (042-99263463), by the last date. Government applicants apply through proper channel with an NOC.',
      links=[('Official advertisement (PDF)', 'https://p4a.punjab.gov.pk/system/files/P4A%20Advertisement%20Updated%20final%20_%2019-12-2026_0.pdf'), ('Punjab Jobs Portal', 'https://jobs.punjab.gov.pk/')]),

 dict(id='bpsc-advertisement-10-2026', title='BPSC Consolidated Advertisement 10/2026: 102 posts', org='Balochistan Public Service Commission',
      region='Balochistan', close='2027-01-12', seats=102,
      summary='Sixteen serials: speech therapists, engineers, pharmacists, drug analyst and inspectors, nurses, social welfare officers, special education teachers, Braille instructors, an Assistant District Public Prosecutor and an Anti-Corruption investigation officer.',
      onsite=('bpsc-jobs-advt-10-2026.html', 'Full details, post by post, with zones, tests and interview'),
      prep=[('judicial/prosecutor-balochistan.html', 'Assistant District Public Prosecutor: preparation'), ('css-current-affairs.html', 'Current affairs (Investigation Officer paper)')],
      fee='Rs 800 for a BPS-16 or BPS-17 application, by PSID through 1Link.',
      how='Apply through the Jobs tab on the BPSC website, pay by the generated PSID and keep the receipt. Download the admission certificate and take it with your original CNIC to the test.',
      links=[('BPSC website', 'https://bpsc.gob.pk/'), ('Advertisement (PDF)', 'https://bpsc.gob.pk/uploads/Jobs/1796814893.pdf')]),

 dict(id='sessi-sindh-hospital-posts', title='362 posts, Sindh Employees’ Social Security Institution', org='Sindh Employees’ Social Security Institution (SESSI)',
      region='Sindh', close='2027-01-15', seats=362,
      summary='Thirty kinds of hospital and support post in SESSI hospitals across Sindh. Sindh domicile; provincial quotas apply. Test or interview.',
      tables=[('Support and paramedical posts', ['Post', 'BPS', 'Seats', 'Qualification', 'Experience'], [
          ['Assistant Cook', '2', '5', 'Literate', '1 year'], ['Lady Attendant', '2', '37', 'Literate', '1 year'], ['Cook', '3', '3', 'Literate', '2 years'],
          ['Ward Boy', '4', '4', 'Matric', '1 year'], ['Nurse Aid', '5', '3', 'Science + one-year course', '3 years'],
          ['X-Ray Assistant', '6', '1', 'Science + SMF diploma', '–'], ['Midwife', '6', '20', 'Science + PNC midwifery diploma', '–'],
          ['Lab Assistant', '6', '9', 'Science + SMF diploma', '–'], ['Assistant OT Technician', '6', '12', 'Science + relevant diploma', '–'],
          ['Refractionist', '6', '2', 'Science + eye specialist’s certificate', '3 years'], ['Dispenser', '6', '141', 'Science + SMF diploma', '–'],
          ['Endoscopy Technician', '9', '1', 'Science + SMF endoscopy diploma', '2 years'], ['CSSD Technician', '9', '4', 'Science + CSSD diploma', '2 years'],
          ['NICU Technician', '9', '7', 'Science + SMF diploma', '–'], ['ICU Technician', '9', '43', 'Science + SMF diploma', '–']]),
              ('Technician and nutrition posts', ['Post', 'BPS', 'Seats', 'Qualification', 'Experience'], [
          ['Physio Technician', '9', '2', 'Science + SMF diploma', '–'], ['Audiometrician', '9', '1', 'Science + SMF diploma', '3 years'],
          ['ECG Technician', '9', '8', 'Science + SMF diploma', '3 years'], ['Dialysis Technician', '9', '2', 'Science + SMF diploma', '3 years'],
          ['Echo Technician', '9', '2', 'Science + SMF diploma', '3 years'], ['X-Ray Technician', '9', '11', 'Science + SMF diploma', '3 years'],
          ['ETT Technician', '9', '1', 'Science + SMF diploma', '3 years'], ['Phaco YAG Technician', '9', '1', 'Science + SMF diploma', '3 years'],
          ['Dental Technician', '9', '6', 'Science + dentistry diploma', '3 years'], ['Lab Technician', '9', '12', 'Science + SMF diploma', '3 years'],
          ['OT Technician', '9', '13', 'Science + SMF diploma', '3 years'], ['Anaesthesia Technician', '9', '6', 'Science + SMF diploma', '3 years'],
          ['Blood Bank Technician', '9', '2', 'Intermediate (2nd div.) + blood banking diploma', '3 years'], ['CT Scan Technician', '9', '1', 'Intermediate (2nd div.) + relevant diploma', '3 years'],
          ['Assistant Diet Supervisor', '11', '2', 'Second-division bachelor’s in home economics or nutrition', '2 years']])],
      notes='“Science” means second-division Intermediate (Science); SMF is the Sindh Medical Faculty. Experience must be in the relevant field. No upper age was shown on the post pages.',
      how='Register on the SESSI portal, choose the post and upload your CNIC and academic records. For the interview bring original documents, CNIC, Sindh domicile and PRC, a set of attested copies and two photographs.',
      links=[('SESSI recruitment portal', 'https://www.sessi.gov.pk/jobs.sessi.gov.pk/opportunities')]),

 dict(id='punjab-agriculture-food-drug-authority', title='12 posts, Punjab Agriculture, Food and Drug Authority', org='Punjab Agriculture, Food and Drug Authority (PAFDA), Home Department',
      region='Punjab', close='2027-01-15', seats=12,
      summary='Three-year contracts, extendable. Senior financial, strategy, technical and quality posts; only experience after the required qualification counts.',
      tables=[('Posts', ['Post', 'Seats', 'Age', 'Requirement'], [
          ['Chief Financial Officer', '1', '35–57', 'Accountancy membership and 10 years, or a finance master’s/MBA Finance and 12 years (see the leadership clause). Pay up to Rs 1.5 million a month.'],
          ['Chief Strategy Officer', '1', '35–55', 'Master’s in business, policy, economics or management sciences; 10 years in strategy and a record of securing funding. Rs 1 million a month.'],
          ['Senior Technical Manager, Medical Devices', '1', '35–50', 'Biomedical, mechanical or another listed engineering discipline; 5 or 7 years of device testing by route.'],
          ['Senior Technical Manager, Vaccines', '1', '35–50', 'Pharmacy, pharmacology, biotechnology or a listed discipline; 7 or 10 years of vaccine testing.'],
          ['Senior Technical Manager, Drugs', '1', '35–50', 'Pharmacy or analytical discipline; 7 or 10 years of testing.'],
          ['Senior Technical Manager, Agriculture', '3', '35–50', 'Agricultural sciences such as genetics, entomology or plant pathology; 7 or 10 years of laboratory work.'],
          ['Senior Technical Manager, Food', '2', '35–50', 'Food or analytical science; 7 or 10 years of testing.'],
          ['Quality Assurance Manager, Drug Lab', '1', '35–55', 'Relevant PhD and 7 years, or another postgraduate route and 10 (ISO/IEC 17025 laboratory work).'],
          ['Quality Assurance Manager, Food Lab', '1', '35–55', 'Food science or testing qualification; 7 or 10 years.']])],
      notes='The scientific posts pay Rs 725,000 a month. The routes are condensed here: confirm the degree, subject and laboratory conditions in the advertisement.',
      fee='Rs 5,000 per application, by a separate PSID.',
      how='Apply online only. Upload your CV, photograph, attested degrees and results, experience evidence, CNIC and any NOC. Serving government staff apply through proper channel. Shortlisted candidates are interviewed.',
      links=[('PAFDA advertisement (PDF)', 'https://www.pafda.gop.pk/sites/default/files/2026-12/PAFDA-Job-Advertisement-December-2026.pdf'), ('PAFDA careers', 'https://www.pafda.gop.pk/careers')]),

 # ---- listed by NTS or a department, with details still to be confirmed (the report keeps them out of its totals) ----
 dict(id='nts-punjab-health-internal-audit', title='Internal audit posts, Punjab Health Department (NTS)', org='Health and Population Department, Punjab (through NTS)',
      region='Punjab', close='2026-12-31', confirm=True,
      summary='NTS lists the project. Reported posts: Planning Assistant, Budget and Accounts Officer, Deputy Director Audit and Accounts.',
      prep=[('exams/ppsc-accounts-officer-2027.html', 'Accounts and audit mock')],
      links=[('NTS projects', 'https://www.nts.org.pk/new/projectsnew.php')]),
 dict(id='nts-digital-communication-data-centre', title='Data Centre Technician IT (PPS-5), Federal Digital Communication Department (NTS screening II)', org='Federal government (through NTS)',
      region='Federal', close='2026-12-31', confirm=True,
      summary='Reported requirement: a DAE or a relevant 14-year computing degree; three years of data centre or network work preferred. Check the shift duties.',
      links=[('NTS projects', 'https://www.nts.org.pk/new/projectsnew.php')]),
 dict(id='nts-punjab-drug-testing-laboratories', title='Posts at the Punjab Drug Testing Laboratories (NTS)', org='Health and Population Department, Punjab (through NTS)',
      region='Punjab', close='2027-01-05', confirm=True,
      summary='Reported posts include pharmacologist, quality systems manager, microbiologists, assistant bacteriologist, analytical chemist, biochemist, biomedical engineer, budget and accounts officer, pharmacist or analyst and data processing officer.',
      links=[('NTS projects', 'https://www.nts.org.pk/new/projectsnew.php')]),
 dict(id='nts-punjab-corporate-finance', title='Senior Accounts Officer, Budget and Accounts Officer, Data Analyst, Punjab Corporate Finance (NTS, IPL-13405)', org='Health and Population Department, Punjab (through NTS)',
      region='Punjab', close='2027-01-05', confirm=True,
      summary='These three posts go through NTS; the CFO and Deputy Director posts of the same unit use the department’s own portal (listed above).',
      prep=[('exams/ppsc-accounts-officer-2027.html', 'Accounts and audit mock')],
      links=[('NTS projects', 'https://www.nts.org.pk/new/projectsnew.php')]),
 dict(id='punjab-health-sheikhupura-hospital', title='Consultant Surgeon, nurses, District Hospital Sheikhupura (IPL-13257)', org='Health and Population Department, Punjab',
      region='Punjab', close='2026-12-31', confirm=True,
      summary='Consultant Surgeon, Registered Nurses and an IPC Nurse. Check the hospital’s notice for registration, specialty, experience and where to send documents.',
      links=[('Health Department jobs', 'https://pshealthpunjab.gov.pk/Home/Jobs/')]),
 dict(id='punjab-quality-control-board', title='Budget and Accounts Officer, Law Officer, Provincial Quality Control Board', org='Health and Population Department, Punjab',
      region='Punjab', close='2027-01-05', confirm=True,
      summary='Reported: finance, commerce or economics for the accounts post; for the law post an LLM with Punjab Bar registration, or an LLB with two years of advocacy. Confirm the NTS procedure before you pay.',
      prep=[('law.html', 'Law and Judiciary corner'), ('exams/ppsc-accounts-officer-2027.html', 'Accounts and audit mock')],
      links=[('Health Department jobs', 'https://pshealthpunjab.gov.pk/Home/Jobs/')]),
 dict(id='punjab-community-health-supervisor', title='Community Health Supervisor (IPL-13696)', org='Health and Population Department, Punjab',
      region='Punjab', close='2027-01-10', confirm=True,
      summary='Reported: women aged 20–30 with nursing, midwifery or public health credentials; an associate midwifery or LHV route needs one year of work. Check the district, registration and how to apply.',
      links=[('Health Department jobs', 'https://pshealthpunjab.gov.pk/Home/Jobs/')]),
 dict(id='ayub-college-of-dentistry', title='Faculty and staff posts, Ayub College of Dentistry, Abbottabad', org='Ayub Teaching Hospital / Ayub Medical College',
      region='Khyber Pakhtunkhwa', close='2027-01-31', confirm=True,
      summary='A dentistry professor and assistant professors in several specialties, demonstrators or lecturers (registered BDS), dental surgery assistants (matric, dental assisting diploma, 3 years) and a biomedical engineer (BE/BSc Biomedical, PEC where it applies, 3 years). Serials 2–4: upper age 40. ETEA gives 31 January for serial 4; other posts may have a different window and fee.',
      links=[('Hospital notice', 'https://ath.gov.pk/media/133'), ('Ayub Medical College', 'https://www.ayubmed.edu.pk/'), ('ETEA', 'https://www.etea.edu.pk/')]),
 dict(id='ecp-assistant-election-commissioner', title='Assistant Election Commissioner (BS-17), Election Commission of Pakistan', org='Election Commission of Pakistan',
      region='Federal', close='2026-12-31', confirm=True,
      summary='14 posts (12 merit, 1 women, 1 minority). Reports of the age limit and domicile differ, so follow the ECP’s own notice.',
      onsite=('ecp-assistant-election-commissioner-2026.html', 'Syllabus, mock test and Elections Act notes'),
      prep=[('exams/ecp-assistant-election-commissioner.html', 'AEC mock test'), ('elections-act-2017.html', 'Elections Act 2017 notes and MCQs'), ('past-papers/ecp-aec-2025.html', 'ECP AEC 2025 past paper')],
      links=[('ECP jobs portal', 'https://jobs.ecp.gov.pk/')]),
 dict(id='ajkpsc-advertisement-03-2026', title='AJK Public Service Commission Advertisement 03/2026', org='AJK Public Service Commission',
      region='AJK', close='2027-01-05', confirm=True,
      summary='Reported posts: Agriculture Officer BS-17 (8; BSc/MSc (Hons) Agriculture; 18–40), Veterinary Officer BS-17 (1; DVM and council registration; 18–40), Psychologist BS-17 (1; MS/MPhil Clinical Psychology; 21–40) and Lady Manager BS-16 (1; women 18–40; home economics, fine arts or textile design bachelor’s).',
      links=[('AJKPSC website', 'https://www.ajkpsc.gov.pk/')]),
]},

 # ---- owner's screenshot of the Bank of Khyber advertisement, 29 Dec 2026, afternoon (dates and conditions agree with other listings) ----
 {'date': '2026-12-29', 'jobs': [
 dict(id='bank-of-khyber-batch-trainee-officers', title='Batch Trainee Officers (BTOs), Bank of Khyber', org='Bank of Khyber',
      region='Khyber Pakhtunkhwa', close='2027-01-10',
      summary='Training programme for fresh graduates, with posting in Khyber Pakhtunkhwa, Islamabad, Karachi, Lahore and other cities. Applications opened on 27 December 2026. The advertisement does not give the number of seats or the pay.',
      tables=[('Eligibility', ['Requirement', 'Detail'], [
          ['Education', '16 years of education with at least 60% marks or an equivalent CGPA, from a university or college recognised by the HEC. Commerce, business, economics, computer science and IT are preferred; other subjects relevant to banking are accepted.'],
          ['Age, men', 'Not more than 26 years on the closing date.'],
          ['Age, women', 'Not more than 29 years on the closing date.'],
          ['Degree', 'It must be complete, with the final transcript or degree in original at the final interview. A foreign degree needs an HEC equivalence certificate at the interview.']])],
      notes='Verify your CNIC first: without it ETEA’s website does not let you apply. Do not give a ported or converted mobile number: ETEA sends its messages by SMS. Passing the test is not the end: the bank then checks your eligibility and can disqualify you at any stage. The bank encourages women and persons with disabilities to apply.',
      how='Create a profile on ETEA’s website, print the E-Sahulat token and have your CNIC verified at a NADRA E-Sahulat franchise. Then apply online, print the deposit slip and pay the fee through 1Link. Keep your stamped copy of the slip. Download your roll number slip from ETEA’s website when the SMS comes; no letter is posted.',
      test='ETEA screening test. The date, time and place will be on the roll number slip. The advertisement does not give a syllabus.',
      fee='Non-refundable. The advertisement does not give the amount.',
      prep=[('exams/ppsc-assistant-general-ability-2027.html', 'General ability mock (general practice)'), ('economics-css.html', 'Economics: money and banking')],
      links=[('Apply: ETEA', 'https://www.etea.edu.pk/'), ('Bank of Khyber', 'https://www.bok.com.pk/')]),
]},

 # ---- owner's file "Pakistan Jobs by Deadline, 31 Dec 2026", 31 Dec 2026: only what the 29 December file did not have, plus the
 # corrected closing time for the Ayub colleges. The rest of that file repeats the 29 December jobs unchanged. Checked by search the
 # same day: Punjab Police's own jobs page (both notices, 18 January) and ath.gov.pk (39 posts, 1 January 4:30 pm). Left out: the
 # report's "unverified leads" for Balochistan districts (no post or notice named). ----
 {'date': '2026-12-31', 'jobs': [
 dict(id='punjab-police-17-districts', title='1,960 posts, Punjab Police: Constable, Lady Constable, Driver Constable, Traffic Assistant (BS-7)', org='Punjab Police',
      region='Punjab', close='2027-01-18', seats=1960,
      summary='Recruitment in 17 districts. Apply in the district where you live and hold domicile. Applications opened on 30 December 2026.',
      tables=[('Who can apply (age on 18 January 2027)', ['Post', 'Age', 'Education'], [
          ['Constable / Lady Constable', '18–22', 'Matric with at least 50% marks.'],
          ['Driver Constable', '21–30', 'Matric, an LTV licence and 2 years of driving after getting it.'],
          ['Traffic Assistant', '18–22', 'Second-division Intermediate.']]),
              ('Physical standard', ['Check', 'Men', 'Women'], [
          ['Height', 'at least 5 ft 7 in', 'at least 5 ft 2 in'], ['Chest', '33 in, 34½ in expanded', '–'], ['Run of 1.6 km', 'in 7 minutes', 'in 10 minutes']]),
              ('Seats by district (constable includes lady constable)', ['District', 'Seats'], [
          ['Lahore', 'Constable 200 · Driver 35 · Traffic 210'],
          ['Sheikhupura', 'Constable 44 · Driver 10 · Traffic 30'],
          ['Kasur', 'Constable 28 · Driver 10 · Traffic 30'],
          ['Gujranwala', 'Constable 143 · Driver 20 · Traffic 47'],
          ['Sialkot', 'Constable 77 · Driver 10 · Traffic 30'],
          ['Gujrat', 'Constable 67 · Driver 10 · Traffic 38'],
          ['Mandi Bahauddin', 'Constable 30 · Driver 10 · Traffic 29'],
          ['Rawalpindi', 'Constable 49 · Driver 20 · Traffic 50'],
          ['Attock', 'Constable 41 · Driver 10 · Traffic 30'],
          ['Faisalabad', 'Constable 67 · Driver 20 · Traffic 30'],
          ['Sargodha', 'Constable 41 · Driver 10 · Traffic 40'],
          ['Sahiwal', 'Constable 44 · Driver 10 · Traffic 25'],
          ['Multan', 'Constable 64 · Driver 20 · Traffic 30'],
          ['Vehari', 'Constable 32 · Driver 10 · Traffic 20'],
          ['Kot Addu', 'Constable 23 · Driver 10 · Traffic 25'],
          ['Bahawalpur', 'Constable 38 · Driver 10 · Traffic 30'],
          ['Bahawalnagar', 'Constable 21 · Driver 10 · Traffic 22'],
          ['Total', 'Constable 1,009 · Driver 235 · Traffic 716']])],
      notes='Quotas: minorities 5%; women 15% of constable posts and 5% of traffic assistant posts; ex-servicemen 10% of constable and driver posts (see the notice for their age and service rules). Read the eyesight rule in the Urdu advertisement.',
      how='Download the form and affidavit, attach attested copies of your records and hand them in at your district Police Lines by 18 January. Public employees need an NOC. Ask there for the test schedule.',
      test='Physical checks and running, a driving test for drivers, a written examination and an interview. No syllabus is given.',
      fee='Rs 300, paid with the form.',
      prep=[('exams/ppsc-assistant-general-ability-2027.html', 'General ability mock (general practice)'), ('mcqs/pakistan-studies.html', 'Pakistan Studies MCQs')],
      links=[('Official notice', 'https://punjabpolice.gov.pk/node/28261'), ('Advertisement in Urdu (PDF)', 'https://punjabpolice.gov.pk/system/files/Add_job.pdf'),
             ('Form and affidavit (PDF)', 'https://punjabpolice.gov.pk/system/files/Application%20Form%20and%20Half%20Nama%20for%2017%20districts%2029.12.2026.pdf')]),

 dict(id='punjab-police-special-protection-unit-drivers', title='49 Driver Constables (BPS-7), Special Protection Unit, Punjab Police', org='Punjab Police, Special Protection Unit (SPU)',
      region='Punjab', close='2027-01-18', seats=49,
      summary='For men and women with domicile in any district of Punjab. These posts are separate from the 17-district recruitment.',
      tables=[('Eligibility', ['Requirement', 'Men', 'Women'], [
          ['Age on 18 January 2027', '21–30', '21–30'], ['Education', 'Matric and a driving licence', 'Matric and a driving licence'],
          ['Height', 'at least 5 ft 7 in', 'at least 5 ft 2 in'], ['Chest', '33 in, 34½ in expanded', '–'], ['Run of 1.6 km', 'in 7 minutes', 'in 10 minutes']])],
      notes='Women have a 15% quota and minorities 5%. Press reports add an LTV licence, two years of driving after getting it and a fee of Rs 300: check these three points in the advertisement (IPL-13680).',
      how='Download the form and affidavit, attach copies of your records and hand them in at the police office named in the notice. Confirm the office and how to pay before you travel. Public employees apply through their department with an NOC.',
      links=[('Official notice', 'https://punjabpolice.gov.pk/node/28250'), ('Advertisement in Urdu (PDF)', 'https://punjabpolice.gov.pk/system/files/SPU%20Advertisement_0.pdf'),
             ('Form and affidavit (PDF)', 'https://punjabpolice.gov.pk/system/files/Application%20Form%20and%20Half%20Nama%20for%20SPU%2C%20Punjab%20dated%2028.12.2026.pdf')]),

 dict(id='ayub-college-of-dentistry', title='39 faculty posts, Ayub Medical College and Ayub College of Dentistry, Abbottabad', org='Ayub Teaching Hospital / Ayub Medical College',
      region='Khyber Pakhtunkhwa', close='2027-01-01T16:30', seats=39,
      summary='Corrected on 31 December: the hospital’s site gives 1 January 2027, 4:30 pm, as the last date (advertisement ATH/JOB/DEC/001), not 31 January. Clinical and basic sciences faculty for both colleges.',
      notes='The dentistry notice names a professor and assistant professors in basic sciences, general medicine and surgery, dental education, oral and maxillofacial surgery, orthodontics, prosthodontics, operative dentistry, periodontics and oral pathology. Check your specialty and the PMDC conditions. An earlier advertisement gives 31 January for its serial 4, Biomedical Engineer; to be safe, apply by 1 January unless the college tells you otherwise.',
      how='Open the notice on the hospital’s site and use the form for your own post.',
      links=[('Notice and forms', 'https://ath.gov.pk/content/applications-invited-for-clinical-and-basic-sciences-faculty-positions-at-ayub-medical-college-and-ayub-college-of-dentistry'),
             ('College advertisement', 'https://ath.gov.pk/media/133'), ('Hospital website', 'https://ath.gov.pk/')]),

 dict(id='tesco-chief-internal-audit-dg-mirad', title='Chief Internal Audit, Director General MIRAD, Tribal Areas Electric Supply Company', org='Tribal Areas Electric Supply Company (TESCO)',
      region='Khyber Pakhtunkhwa', close='2027-01-01', seats=2,
      summary='Two Level C contract posts at the Peshawar headquarters. Upper age 55.',
      tables=[('Posts', ['Post', 'Seats', 'Requirement'], [
          ['Chief Internal Audit', '1', 'Member of a recognised accounting body, CIA, Certified Internal Control Auditor, Certified Fraud Examiner, or an HEC-recognised finance master’s; 10 years in audit, 3 of them in senior management of a comparable organisation; knowledge of SOE governance, risk and controls.'],
          ['Director General, MIRAD', '1', 'Bachelor’s in engineering, finance, accounting, law or management sciences (MBA an advantage); 15 years, 10 of them in power or related utilities, with senior leadership and regulatory, contract and legal expertise.']])],
      how='Apply on the National Jobs Portal (NJP).',
      links=[('Chief Internal Audit (NJP)', 'https://www.njp.gov.pk/jobs/10865'), ('DG MIRAD (NJP)', 'https://www.njp.gov.pk/jobs/10867')]),

 dict(id='university-of-peshawar-advertisement-07-2026', title='21 contract Lecturers, University of Peshawar (Advertisement 07/2026)', org='University of Peshawar (screening through ETEA)',
      region='Khyber Pakhtunkhwa', close='2027-01-05', seats=21,
      summary='The university raised the number of posts and extended the last date from 31 December to 5 January. ETEA’s page for project 916 now shows 5 January too.',
      tables=[('Posts', ['Subject', 'Seats'], [['Computer Science', '12'], ['Radiology', '3'], ['Medical Laboratory Technology', '1'], ['Cardiology Technology', '1'],
          ['Dental Technology', '1'], ['Surgical Technology', '1'], ['Optometry', '1'], ['Emergency and Clinical Technology', '1']])],
      notes='Needed: a relevant MS, MPhil or recognised equivalent after 18 years of education, normally with no third division. See the notice for the PhD exception.',
      how='Have your CNIC verified through NADRA e-Sahulat, apply on ETEA and pay through 1Bill. If you score 50% in the screening test, apply separately to the university (fee Rs 2,100) and send attested documents and any registration within 15 days of the result.',
      test='ETEA screening test with 50% to qualify, then a demonstration or interview for those shortlisted.',
      prep=[('computer-science-css.html', 'Computer Science notes and MCQs')],
      links=[('ETEA advertisement', 'https://etea.online/advertisement/916_uni_peshawar_2026.jpg'), ('Signed amendment', 'https://www.uop.edu.pk/uploads/media/1797677322958-9j97ng-Screenshot_2026-12-19-15-46-09.jpg'), ('Original advertisement', 'https://www.uop.edu.pk/uploads/media/1797251908271-b4zc65-ADVERTISEMENT.jpeg'),
             ('University jobs', 'https://www.uop.edu.pk/jobs'), ('ETEA', 'https://www.etea.edu.pk/')]),

 dict(id='district-court-mansehra', title='11 posts (BPS-3), District and Sessions Court, Mansehra', org='District and Sessions Court, Mansehra',
      region='Khyber Pakhtunkhwa', close='2027-01-05T14:00', seats=11,
      summary='Naib Qasid, Sweeper and Chowkidar. Mansehra district domicile, literate, age 18–40 on the last date (INF (AD) 200/2026).',
      tables=[('Posts', ['Post', 'Seats', 'Allocation'], [['Naib Qasid', '8', '7 open merit, 1 women'], ['Sweeper', '1', 'Minority'], ['Chowkidar', '2', 'Open merit']])],
      how='Download the court’s form and send a separate application for each post to the District and Sessions Judge, Kachehri Road, Mansehra, to arrive before 2 pm on 5 January. Attach attested education records, CNIC, domicile and photographs as the notice says. Public employees apply through proper channel. Enquiries: 0997-301848.',
      test='The notice does not give the test, syllabus or fee. Look on the court’s site for the schedule and bring original documents.',
      links=[('Court jobs page', 'https://www.dscmansehra.gov.pk/jobs.php'), ('Advertisement in Urdu', 'https://www.dscmansehra.gov.pk/uploads/jobs/2483782.jpg'), ('Application form', 'https://www.dscmansehra.gov.pk/uploads/jobs/2492500.jpg')]),

 dict(id='district-court-mansehra-internships', title='15 paid internships, record digitisation, District and Sessions Court, Mansehra', org='District and Sessions Court, Mansehra',
      region='Khyber Pakhtunkhwa', close='2027-01-04', seats=15,
      summary='An internship, not a regular job: three months, which may be extended, at Rs 30,000 a month. Age 20–30, with computer, typing and scanning skills.',
      notes='Read the education requirement, the district preference and the confidentiality agreement first. The notice also asks for a surety bond of Rs 300,000.',
      how='Apply online on the court’s jobs portal.',
      prep=[('typing-test.html', 'Typing speed test')],
      links=[('Internship notice', 'https://www.dscmansehra.gov.pk/uploads/jobs/2503851.jpg'), ('Apply online', 'https://jobs.dscmansehra.gov.pk/')]),

 dict(id='smeda-chief-executive-officer', title='Chief Executive Officer, SMEDA', org='Small and Medium Enterprises Development Authority (SMEDA)',
      region='Federal', close='2027-01-13', seats=1,
      summary='One post in Islamabad for a Pakistani national aged at least 40.',
      tables=[('Eligibility', ['Requirement', 'Detail'], [
          ['Education', '16 years in business, management, marketing, HR, public administration, policy, economics, engineering, finance, accounting, law, social sciences or equivalent; a relevant master’s, CA, ACCA or CFA preferred.'],
          ['Experience', '18 years after the degree, 8 of them in SME development, development finance, guarantees, corporate finance, microfinance, fintech, enterprise development, technology change or management; experience as CEO or one level below.']])],
      how='Apply on the National Jobs Portal (NJP).',
      links=[('NJP listing', 'https://www.njp.gov.pk/jobs/10868')]),

 dict(id='engineering-development-board', title='Three accounts, audit and finance posts, Engineering Development Board', org='Engineering Development Board (EDB)',
      region='Federal', close='2027-01-14', seats=3,
      summary='Three contract posts on lump-sum pay, one seat each.',
      tables=[('Posts', ['Post', 'Seats', 'Education', 'Experience'], [
          ['Accounts / Audit Specialist', '1', '16 years in accounting and finance; CA, ACCA, CMA or MBA Finance preferred', '4–7 years in accounting, audit or financial compliance'],
          ['Assistant, Accounts / Audit', '1', '16 years in accounting and finance or equivalent', '2–3 years; office coordination and record keeping preferred'],
          ['Assistant, Finance and Banking', '1', '16 years in finance or equivalent', '2–3 years; office coordination and record keeping preferred']])],
      notes='The records seen do not give the pay scale, age limit, quota, test or fee. Check them in the NJP record.',
      how='Open the record of your post on the National Jobs Portal, sign in and apply. Keep the confirmation.',
      prep=[('exams/ppsc-accounts-officer-2027.html', 'Accounts and audit mock')],
      links=[('Specialist (NJP)', 'https://www.njp.gov.pk/jobs/10860'), ('Assistant, Accounts / Audit (NJP)', 'https://www.njp.gov.pk/jobs/10861'), ('Assistant, Finance and Banking (NJP)', 'https://www.njp.gov.pk/jobs/10862')]),

 dict(id='daanish-schools-principals', title='Five Principals, Daanish Schools (AJK and Gilgit-Baltistan)', org='Daanish Schools',
      region='Federal', close='2027-01-15', seats=5,
      summary='OG-III, equal to BS-19, with one extra basic salary a month. One post each at Bagh and Bhimber (AJK) and Ghanche, Sultanabad and Astore (Gilgit-Baltistan). Two years, extendable by up to two more; transferable anywhere in Pakistan.',
      tables=[('Eligibility', ['Requirement', 'Detail'], [
          ['Education', 'HEC-recognised BS or master’s (16 years); MS, MPhil or PhD preferred.'],
          ['Experience', '12 years in education, 5 of them as principal or head; boarding school experience preferred.'],
          ['Age', 'Up to 63, with no general relaxation.']])],
      how='Apply on the National Jobs Portal (NJP). Serving employees apply through their department with an NOC.',
      test='A test, an interview or both, in Islamabad, for those shortlisted.',
      links=[('NJP listing', 'https://www.njp.gov.pk/jobs/10869')]),

 # ---- listed by ETEA or reported, with details to confirm ----
 dict(id='kp-police-constable-etea-914', title='Constable (BPS-7), Khyber Pakhtunkhwa Police (ETEA project 914)', org='Khyber Pakhtunkhwa Police (through ETEA)',
      region='Khyber Pakhtunkhwa', close='2027-01-03', confirm=True,
      summary='For men and women with KP domicile; the number of seats has not been announced. Reported: matric, age 18–25; for the merged districts, middle and age 18–30. Reported height: men 5 ft 7 in, women 5 ft 1 in. Confirm the physical standard, your district’s quota and the syllabus on ETEA.',
      how='Online only, on ETEA’s website, after your CNIC is verified. Keep the proof of payment.',
      prep=[('exams/kppsc-asi-traffic-warden-2027.html', 'KP Police ASI mock (GK and computer, general practice)')],
      links=[('ETEA', 'https://www.etea.edu.pk/')]),
 dict(id='etea-906-senior-civil-judge-charsadda', title='Three Process Servers (BPS-5), Senior Civil Judge, Charsadda (ETEA project 906)', org='Senior Civil Judge, Charsadda (through ETEA)',
      region='Khyber Pakhtunkhwa', close='2026-12-31', confirm=True,
      summary='Three posts on merit, age 18–35 on 1 January. The wording on the school certificate is not clear, so confirm it before you pay.',
      links=[('ETEA', 'https://www.etea.edu.pk/')]),
 dict(id='etea-915-swat-irrigation-circle', title='Junior Clerk (BPS-11), minority quota, Swat Irrigation Circle (ETEA project 915)', org='Irrigation Department, Swat Circle (through ETEA)',
      region='Khyber Pakhtunkhwa', close='2026-12-31', confirm=True,
      summary='Reported: age 18–30, second-division SSC, office skills and typing at 30 words a minute. Confirm which districts can apply.',
      prep=[('typing-test.html', 'Typing speed test')], links=[('ETEA', 'https://www.etea.edu.pk/')]),
 dict(id='etea-917-district-judge-lower-kohistan', title='Two Stenotypists (BPS-14) and a Junior Clerk (BPS-11), District and Sessions Judge, Lower Kohistan (ETEA project 917)', org='District and Sessions Judge, Lower Kohistan (through ETEA)',
      region='Khyber Pakhtunkhwa', close='2027-01-05', confirm=True,
      summary='Reported: stenotypists need Intermediate, shorthand and office skills; the clerk needs matric and typing. Reported age 18–30.',
      prep=[('typing-test.html', 'Typing speed test')], links=[('ETEA', 'https://www.etea.edu.pk/')]),
 dict(id='etea-911-district-judge-tank', title='Posts under the District Judge, Tank (ETEA project 911)', org='District Judge, Tank (through ETEA)',
      region='Khyber Pakhtunkhwa', close='2027-01-08', confirm=True,
      summary='ETEA gives this last date. Other reports name different districts or dates, so confirm the posts and the domicile in project 911.',
      links=[('ETEA', 'https://www.etea.edu.pk/')]),
 dict(id='gilgit-baltistan-eti-land-titling', title='ETI Land Titling Project, Board of Revenue, Gilgit-Baltistan', org='Board of Revenue, Gilgit-Baltistan (through GB Testing Service)',
      region='Gilgit-Baltistan', close='2027-01-02', confirm=True,
      summary='A report says the last date was extended to 2 January and that those who have already applied need not apply again. The official amendment and the list of posts could not be seen.',
      links=[('Gilgit-Baltistan government', 'https://gilgitbaltistan.gov.pk/')]),
 ] + [_air(*x) for x in AIR]},

 # ---- owner's file of 1 January 2027 ("Jobs, tests and syllabi"): new jobs, and jobs that were "to confirm" and now have their notice ----
 {'date': '2027-01-02', 'jobs': [
 dict(id='punjab-agriculture-priat', title='88 posts, Punjab Agriculture Department (Water Management, PRIAT project)', org='Directorate General Agriculture (Water Management), Punjab',
      region='Punjab', close='2027-01-25', seats=88,
      summary='73 Water Management Officers, 6 Assistant Directors and nine specialist, training and accounts posts in the Punjab Resilient and Inclusive Agriculture Transformation project, which the World Bank finances. Punjab domicile. The paper application must reach Lahore by 25 January.',
      tables=[('Posts', ['Post', 'Seats', 'Grade and pay a month', 'Age up to', 'Requirement'], [
          ['Water Management Officer', '73', 'PPS-7, Rs 125,000', '50', 'BSc agricultural, mechanical or civil engineering, BSc (Hons) water management or agriculture, or an equal 16-year degree; 5 years, preferably on on-farm water management projects'],
          ['Assistant Director (Technical)', '6', 'PPS-8, Rs 175,000', '40', 'Second-division master’s in agricultural, water or irrigation engineering or equal; 5 years on ADP or donor projects'],
          ['Accounts Officer', '1', 'PPS-8, Rs 175,000', '45', 'Second-division BCom, or bachelor’s in accounting and finance; 10 years in accounts, 5 of them on foreign-funded projects'],
          ['Deputy Project Director, HEIS and Solar', '1', 'PPS-11, Rs 450,000', '60', 'Master’s in agricultural, water or irrigation engineering, agriculture or equal; 15 years on ADP or donor projects'],
          ['Audit and Taxation Specialist', '1', 'PPS-9, Rs 250,000', '45', 'Master’s in accounting and finance or audit and taxation, ACCA, ACMA or equal; 5 years'],
          ['Agricultural Communication Specialist', '1', 'PPS-9, Rs 250,000', '45', 'Master’s in mass communication, journalism or media studies; 5 years; writing in English and Urdu'],
          ['Female Trainer', '2', 'PPS-9, Rs 250,000', '45', 'Master’s in gender studies, social work, public policy, development studies or related; 5 years. Women preferred'],
          ['Horticulture Expert', '1', 'PPS-9, Rs 250,000', '45', 'Master’s in horticulture, agribusiness, agricultural marketing, agriculture, agronomy or agricultural engineering; 8 years'],
          ['RS and GIS Specialist', '1', 'PPS-9, Rs 250,000', '35', 'Master’s in remote sensing and GIS, or agricultural engineering or water resources with that specialisation; 5 years'],
          ['ICT Expert', '1', 'PPS-9, Rs 250,000', '35', 'Master’s in computer science, computer engineering, IT or equal; 5 years']])],
      notes=['Experience counts only after the qualification. At least second division is needed; for the Water Management Officer check the division in the advertisement.',
             'No age relaxation, no reserved seats, and retired government employees cannot apply.',
             'One year at first, extendable during the project; temporary, without pension or a right to become permanent.'],
      how='Fill in the prescribed form and name the post on it. Attach your CV, three recent passport photographs, and attested copies of your CNIC, certificates and detailed marks (with CGPA). Send the file to the Secretary Agriculture, Government of the Punjab, 2nd Floor, New Civil Secretariat, Tower-II, Bank Road, Lahore, to arrive by 25 January. Applying online as well is optional and does not replace the paper file.',
      test='Eligible candidates may be called for a test or an interview. No testing agency, paper or syllabus is given; the department puts the interview list on its notice board three days before.',
      prep=[('agriculture-forestry-css.html', 'Agriculture notes and MCQs'), ('geography-css.html', 'Geography notes and MCQs')],
      links=[('Full advertisement', 'https://agripunjab.punjab.gov.pk/system/files?file=Jobs+Details.pdf'), ('Application form', 'https://agripunjab.punjab.gov.pk/system/files/Application%20Form_8.pdf'), ('Department jobs page', 'https://agripunjab.punjab.gov.pk/jobs')]),

 dict(id='pnsc-internship-management-trainee-2027', title='Internship and Management Trainee Programme, PNSC Karachi (Rs 60,000 a month)', org='Pakistan National Shipping Corporation (PNSC), through NTS',
      region='Federal', close='2027-01-17',
      summary='One year as an intern at PNSC Head Office, Karachi. Interns who perform well can be chosen on merit as management trainees for a second year, and after that be considered for officer-grade employment. Age up to 25, with 60% marks or a CGPA of 2.7 out of 4. Men and women can apply. The number of places is not given.',
      tables=[('Who can apply', ['Field', 'Qualification'], [
          ['Business', 'BBA or MBA, any specialisation'],
          ['Engineering and computing', 'BE or BS in mechanical, electrical, mechatronics, naval architecture, civil, computer science, software, IT, cyber security, data science or artificial intelligence'],
          ['Commerce, media and others', 'Bachelor’s or master’s in marketing, maritime, HR, finance, accounting, actuarial science, mass communication, media sciences, supply chain, procurement, or insurance and risk management'],
          ['Accountancy', 'CA, CAF passed, ACMA (qualified or finalist) or ACCA (qualified or finalist)'],
          ['Law', 'LLB or law graduate'],
          ['Company secretary', 'Certification in corporate or chartered secretaries']]),
        ('The path', ['Stage', 'Length', 'Stipend'], [
          ['Intern', '1 year', 'Rs 60,000'],
          ['Management trainee (high performers, on merit)', '1 year', 'At least Rs 80,000'],
          ['Officer grade (high performers are eligible; not promised)', 'Not stated', 'Not stated']])],
      notes=['The degree must be recognised by HEC.', 'Maximum age is 25 years. The advertisement does not mention any age relaxation.', 'No travel allowance or expenses are paid.'],
      how='Apply through the NTS website, nts.org.pk, by 17 January. The fee and how to pay it are given there. Questions: NTS 021-34546930, PNSC 021-99204026.',
      test='Shortlisted applicants sit a written test; NTS announces the details on its website and by SMS. If you have at least 50% marks in the GRE, GMAT, SAT or HAT, with a result not older than two years, and meet the other conditions, you are exempt from the written test and go on the merit list to be considered for interview. No syllabus is given.',
      prep=[('hat.html', 'HAT practice'), ('gre.html', 'GRE practice'), ('pms-mental-ability.html', 'Mental ability and reasoning')],
      links=[('Apply: NTS projects list', 'https://www.nts.org.pk/new/projectsnew.php'), ('PNSC', 'https://www.pnsc.com.pk/')]),

 dict(id='navttc-paid-internship-2027', title='15 paid internships at NAVTTC headquarters, Islamabad (Rs 60,000 a month)', org='National Vocational and Technical Training Commission (NAVTTC)',
      region='Federal', close='2027-01-15', about=True, seats=15,
      summary='An internship, not a job: six months for fresh graduates of universities in Islamabad and Rawalpindi division, with a CGPA of at least 3.5 and age up to 25. The advertisement prints no last date, only 15 days from its publication, so 15 January is our count: look at the date on the portal and apply in the first week.',
      tables=[('Who can apply', ['Condition', 'Rule'], [
          ['Education', '16 years in IT, economics, finance, law, social sciences, engineering, English, media studies or a similar subject'],
          ['CGPA', 'At least 3.5 in that subject, with good communication skills'],
          ['University', 'Only graduates of universities situated in Islamabad and Rawalpindi division'],
          ['Age', 'Not more than 25 years on the closing date'],
          ['Stipend', 'Rs 60,000 a month for six months, paid as a lump sum after a satisfactory report from the officer in charge']])],
      notes=['If you applied against the advertisement of 1 November 2026 and graduated from one of these universities, you need not apply again.',
             'Interns write a report on the subject they covered, and their performance is assessed.',
             'The internship is temporary and gives no right to a job in NAVTTC. NAVTTC may change the number of places. Men and women can both apply.'],
      how='Apply online on the NEXT Job Portal, jobs.gov.pk. Incomplete applications are not considered. Questions: NAVTTC, 051-9044140.',
      test='For each place, the twelve candidates with the highest CGPA in the relevant field are shortlisted for interview. The advertisement also speaks of a test/interview but gives no syllabus. No travel allowance is paid.',
      prep=[('gk-current-affairs.html', 'Current affairs and GK'), ('english.html', 'English')],
      links=[('Apply: NEXT Job Portal', 'https://jobs.gov.pk/'), ('NAVTTC', 'https://navttc.gov.pk/')]),

 dict(id='bpsc-advertisement-12-2026', title='BPSC Advertisement 12/2026: 19 permanent posts', org='Balochistan Public Service Commission (BPSC)',
      region='Balochistan', close='2027-02-08', seats=19,
      summary='Junior Clerks, Assistant Computer Operators, Data Entry Operator, Investigators, Accountant and Care Taker, for men and women with a Balochistan local or domicile certificate of the zone named. No experience is asked for.',
      tables=[('Posts', ['Post', 'Seats', 'Zone', 'Requirement'], [
          ['Accountant, BPS-14', '1', 'Kalat', 'BCom or BBA and a recognised office automation certificate of at least three months'],
          ['Investigator, BPS-14', '2', 'Sibi 1, Quetta City 1', 'Master’s or equal in economics or statistics'],
          ['Assistant Computer Operator, BPS-12', '3', 'Zhob 1, Nasirabad 1, Mekran 1', 'ICS, or HSSC with a one-year computer science or IT diploma; typing 60 words a minute in English and Urdu'],
          ['Data Entry Operator, BPS-12', '1', 'Zhob', 'ICS, or HSSC with a one-year computer science or IT diploma; typing 60 words a minute in English and Urdu'],
          ['Junior Clerk, BPS-11', '11', 'Kalat 2, Mekran 2, Quetta 2, Zhob 1, Nasirabad 1; women 1, minority 1, disability 1', 'HSSC; typing 30 words a minute in English and Urdu'],
          ['Care Taker, BPS-8', '1', 'Nasirabad', 'HSSC from a recognised board']])],
      notes=['Age 18 to 28 on 8 February 2027, with Balochistan’s general age relaxation up to 43 for new candidates, persons with disabilities and heirs of shaheed, and up to 50 for regular government servants with two years of unbroken service. Questions: BPSC, 081-9201507.',
             'The zone decides who can apply, not where you will be posted.'],
      how='Apply online only on BPSC’s site. Make a PSID and pay Rs 900 through 1Link. No printed application is needed. Bring your original CNIC and the admission slip to the test.',
      test='BPSC screens by a written or MCQ test; it will publish the syllabus separately. Those who qualify have a viva: current affairs of the last one or two months, general knowledge, religious studies, and Pakistan studies from 1857 onward.',
      fee='Rs 900 by PSID (1Link).',
      prep=[('typing-test.html', 'Typing speed test'), ('gk-current-affairs.html', 'Current affairs and GK'), ('pakistan-affairs.html', 'Pakistan Affairs'), ('statistics-css.html', 'Statistics (Investigator)'), ('economics-css.html', 'Economics (Investigator)')],
      links=[('Advertisement 12/2026', 'https://bpsc.gob.pk/uploads/Jobs/1798809229.pdf'), ('BPSC', 'https://bpsc.gob.pk/')]),

 # ---- owner's evening file of 2 January 2027: only what was not on the board ----
 dict(id='ajk-education-nts-2026', title='92 permanent posts, Elementary and Secondary Education Department, AJK (NTS)', org='Elementary and Secondary Education Department, Azad Jammu and Kashmir (through NTS)',
      region='AJK', close='2027-01-04', seats=92,
      summary='Junior Clerks, Computer Assistants, Stenographers and Laboratory Assistants, by district and constituency. The newspaper notice says 25 December, but NTS’s own project list shows 4 January 2027: check that the form for your post still opens before you pay.',
      tables=[('Posts', ['Post', 'Seats', 'Requirement'], [
          ['Stenographer, B-14', '7', 'Graduate; six-month MS Office diploma; typing 40 words a minute in English and in Urdu'],
          ['Junior Clerk, B-11', '67', 'Graduate; typing 25 words a minute in English and in Urdu'],
          ['Laboratory Assistant, B-7', '2', 'Women only; second-division science graduate; Bagh and Bhimber'],
          ['Computer Assistant, B-7', '16', 'Second-division graduate with a one-year computer course; six seats for men, ten for women']])],
      notes='Age up to 40 on the last date. Domicile and State Subject certificate of the district or constituency of the seat.',
      how='Online only, on NTS’s site, with a separate application for each post.', test='NTS screening test with at least 50% to pass, then a typing test for stenographers and clerks.', fee='Rs 650 for each post, through 1Bill.',
      onsite=('ajk-education-jobs-2026.html', 'Seats by district, syllabus and how to apply'),
      prep=[('exams/ajk-ese-junior-clerk-2026.html', 'Junior Clerk practice'), ('exams/ajk-ese-stenographer-2026.html', 'Stenographer practice'), ('exams/ajk-ese-computer-assistant-2026.html', 'Computer Assistant practice'), ('exams/ajk-ese-lab-assistant-2026.html', 'Laboratory Assistant practice')],
      links=[('NTS projects', 'https://www.nts.org.pk/new/projectsnew.php'), ('Department', 'https://www.ese.gok.pk/')]),

 dict(id='bpsc-advertisement-13-2026', title='BPSC Advertisement 13/2026: 11 permanent posts', org='Balochistan Public Service Commission (BPSC)',
      region='Balochistan', close='2027-02-08', seats=11,
      summary='Assistant Directors, an Assistant and Assistant Office Coordinators in the Commission’s own office, for men and women with a Balochistan local or domicile certificate. This is separate from Advertisement 12/2026.',
      tables=[('Posts', ['Post', 'Seats', 'Zone', 'Requirement'], [
          ['Assistant Director, BPS-17', '3', 'Zhob 1, Nasirabad 1, Mekran 1', 'Master’s, BS or an equal 16-year degree'],
          ['Assistant Director (Networking), BPS-17', '1', 'Kalat', 'Master’s in computer science or equal; 3 years of full-time network administration'],
          ['Assistant Director (Database), BPS-17', '1', 'Kalat', 'Four-year BE Computer Systems or equal, PEC registration; 3 years as a database developer; API integration and MySQL, Oracle or PostgreSQL preferred'],
          ['Assistant, BPS-16', '1', 'All Balochistan, on merit', 'Bachelor’s and an office automation certificate of at least three months'],
          ['Assistant Office Coordinator, BPS-16', '5', 'All Balochistan 1, Kalat 1, Zhob 1, Nasirabad 1, Mekran 1', 'Second-division bachelor’s and a three-month office automation certificate']])],
      notes=['Age 18 to 28 on 8 February 2027, with Balochistan’s general age relaxation up to 43 for new candidates, persons with disabilities and heirs of shaheed, and up to 50 for regular government servants with two years of unbroken service.',
             'A married woman who is not in government service and applies on her husband’s domicile gives his certificate with her name on it.',
             'Experience counts only if it was full-time, paid and gained after the required degree; part-time, honorary and internship work does not count.',
             'After the test, those called for the viva send one attested set of documents within ten days of the notice.',
             'The zone decides who can apply.'],
      how='Apply online only on BPSC’s site. Make a PSID and pay through 1Link. No printed application is needed. Questions: BPSC, 081-9201507. Bring your original CNIC and the admission slip to the test.',
      test='BPSC screens by a written or MCQ test; the syllabus will be announced later. Those who qualify have a viva: current affairs of the last one or two months, general knowledge of Balochistan, Pakistan and the world, religious studies, and Pakistan studies since 1857.',
      fee='Rs 1,100 by PSID (1Link).',
      prep=[('gk-current-affairs.html', 'Current affairs and GK'), ('pakistan-affairs.html', 'Pakistan Affairs'), ('mcqs/computer-science-and-information-technology.html', 'Computer MCQs'), ('computer-science-css.html', 'Computer Science (Networking and Database)')],
      links=[('Advertisement 13/2026', 'https://www.bpsc.gob.pk/uploads/Jobs/1798809314.pdf'), ('BPSC', 'https://bpsc.gob.pk/')]),

 dict(id='etea-928-fata-university', title='Seven Lecturers, FATA University (ETEA project 928)', org='FATA University, FR Kohat (through ETEA)',
      region='Khyber Pakhtunkhwa', close='2027-01-15', seats=7,
      summary='Fixed-pay posts for one year, without extension. Open to all Pakistani nationals. The amount of pay and the age limit are not given.',
      tables=[('Posts', ['Department', 'Seats', 'Requirement'], [
          ['Allied Health Sciences', '4', 'Physical Therapy, Radiology and Medical Imaging, Anaesthesia, and Medical Laboratory Technology; valid registration with the Allied Health Professionals Council'],
          ['Computer Science', '3', 'HEC’s criteria for lecturers; the notice does not list degrees']])],
      how='First, apply on ETEA’s site by 15 January: make a profile, verify your CNIC at a NADRA e-Sahulat shop, choose project 928 and pay by 1Bill. Then, within 15 days of the result, those who pass send the university’s own form with documents and Rs 2,000.',
      test='ETEA screening test with at least 50% to pass, then a demonstration or interview. No subject weights are published.',
      fee='ETEA’s test fee (amount not given), and Rs 2,000 to the university after passing.',
      prep=[('computer-science-css.html', 'Computer Science')],
      links=[('University notice (PDF)', 'https://www.fu.edu.pk/uploads/news/5654acf121f647d3a7c65069cc1ee79e.pdf'), ('ETEA projects', 'https://etea.online/'), ('University forms', 'https://www.fu.edu.pk/Downloads/Index')]),

 dict(id='hepatitis-c-programme-2027', title='Project Manager and Admin Officer, Prime Minister’s Hepatitis C Programme', org='Ministry of National Health Services, Regulations and Coordination',
      region='Federal', close='2027-01-16', seats=2,
      summary='Two contract posts in the Prime Minister’s Programme for the Elimination of Hepatitis C Infection.',
      tables=[('Posts', ['Post', 'Seats', 'Age', 'Requirement'], [
          ['Project Manager, PPS-10 / BPS-20', '1', '40–55', 'MBBS and a master’s in public health, social sciences or project management; 10 years of project management, health projects preferred'],
          ['Admin Officer, PPS-7 / BPS-17', '1', '25–35', 'Bachelor’s or equal; the listing also mentions an MBA without saying whether it is required, so confirm it; 5 years of finance experience']])],
      how='Sign in to the National Jobs Portal, complete your profile and apply for each post separately. Government employees apply through their department.',
      test='Short-listed candidates for Project Manager are called for a test or interview. Nothing is said about the Admin Officer’s test.',
      links=[('Project Manager (NJP)', 'https://www.njp.gov.pk/jobs/10879'), ('Admin Officer (NJP)', 'https://www.njp.gov.pk/jobs/10880')]),

 dict(id='lumhs-histopathology-2027', title='Professor and Associate Professor, Histopathology, LUMHS Jamshoro', org='Liaquat University of Medical and Health Sciences (LUMHS), Jamshoro',
      region='Sindh', close='2027-01-21',
      summary='Regular posts for doctors with Sindh domicile. The number of seats and the age limit are not given.',
      tables=[('Posts', ['Post', 'Requirement'], [
          ['Professor, BPS-21', 'MBBS with PhD, FCPS or a Level III qualification; 10 years of teaching, research or professional work; 15 recognised papers, 5 of them in the last five years'],
          ['Associate Professor, BPS-20', 'MBBS with PhD, FCPS or a Level III qualification; 10 years of teaching, research or professional work; 10 recognised papers, 4 of them in the last five years']])],
      how='Send the university’s form with your documents to the Registrar, LUMHS, Jamshoro.', test='Short-listing, then a written test or interview.', fee='Rs 2,500 for each post.',
      links=[('Notice (PDF)', 'https://lumhs.edu.pk/careers/docs2026/dec24/adv.pdf'), ('LUMHS careers', 'https://lumhs.edu.pk/careers/')]),

 dict(id='lumhs-psychiatry-biochemistry-2027', title='Psychiatry and Biochemistry teaching posts, LUMHS Jamshoro', org='Liaquat University of Medical and Health Sciences (LUMHS), Jamshoro',
      region='Sindh', close='2027-01-29',
      summary='Regular posts for doctors with Sindh domicile. The number of seats and the age limit are not given.',
      tables=[('Posts', ['Post', 'Requirement'], [
          ['Associate Professor, Biochemistry, BPS-20', 'MBBS with PhD, FCPS or a Level III qualification; 10 years of teaching, research or professional work; 10 recognised papers, 4 of them in the last five years'],
          ['Assistant Professor, Psychiatry, BPS-19', 'MBBS with MS, FCPS, PhD or the old four-year MPhil; 2 years of teaching; 2 recognised papers'],
          ['Senior Registrar, Psychiatry, BPS-19', 'MBBS with MD, FCPS, PhD or the old four-year MPhil; no experience or papers needed']])],
      how='Send the university’s form with two attested sets of documents to the Registrar, LUMHS, Jamshoro. Write the post on the envelope.', test='Short-listing, then a written test or interview.', fee='Rs 2,500 for each post.',
      links=[('Notice and form', 'https://lumhs.edu.pk/careers/dec30-26.php'), ('Eligibility (PDF)', 'https://lumhs.edu.pk/careers/docs2026/dec30/Criteria.pdf')]),

 dict(id='nspp-directing-staff-2027', title='Directing Staff (MP-I), Pakistan Administrative Staff College, Lahore', org='National School of Public Policy (NSPP)',
      region='Federal', close='2027-01-18', confirm=True,
      summary='Reported from a newspaper: two contracts of three years at first, age up to 62, with 22 years of professional work, teaching or research and a doctorate, MPhil or first-class master’s in policy, law, economics, management or social sciences. Confirm it with NSPP on 042-99202936.',
      links=[('NSPP', 'https://www.nspp.gov.pk/')]),
 dict(id='etea-927-dc-hangu', title='Posts under the Deputy Commissioner, Hangu (ETEA project 927)', org='Deputy Commissioner, Hangu (through ETEA)',
      region='Khyber Pakhtunkhwa', close='2027-01-25', confirm=True,
      summary='ETEA lists this project, but the advertisement could not be opened, so the posts, seats and conditions are not known yet. Open project 927 on ETEA’s site before you apply.',
      links=[('ETEA projects', 'https://etea.online/')]),
 ]},
 {'date': '2027-01-01', 'jobs': [
 dict(id='punjab-cnf-support-staff', title='35 support and field posts, Punjab Counter Narcotics Force', org='Punjab Counter Narcotics Force (CNF)',
      region='Punjab', close='2027-01-02', seats=35,
      summary='Three-year contracts, extendable, with posting anywhere in Punjab. Punjab domicile. The application must reach the headquarters in Lahore by 2 January, a Saturday: ring 042-99205072 about receiving hours.',
      tables=[('Posts', ['Post', 'Seats', 'Requirement', 'Selection'], [
          ['Junior Computer Operator', '2', 'Second-division Intermediate with computer science, or with a computer diploma of at least three months; English typing 30 words a minute', 'Written, computer and typing tests, interview'],
          ['Lady Constable', '11', 'Women, second-division matric; height 5 ft 2 in (5 ft 4 in preferred)', 'Measurement, 1.6 km run, written test, interview'],
          ['Driver', '6', 'Men, matric, LTV licence, five years of driving', 'Driving test, interview'],
          ['Naib Qasid', '1', 'Men who can read and write', 'Interview'], ['Sanitary Worker', '6', 'Men who can read and write', 'Interview'],
          ['Cook', '9', 'Men with at least three months of chef training, and hotel or restaurant experience', 'Interview']])],
      onsite=('punjab-cnf-jobs-2027.html', 'Full details of every CNF post, with practice'),
      prep=[('exams/punjab-cnf-general-part-2027.html', 'General part practice'), ('typing-test.html', 'Typing speed test')],
      how='Fill in the prescribed form and attach two recent photographs and attested copies of CNIC, domicile, education and experience (and the licence for drivers). Send or hand it in at Headquarters, Punjab CNF, 204-A Upper Mall Scheme, Scotch Corner, Lahore.',
      links=[('Notice and form in Urdu (PDF)', 'https://punjabcnf.gop.pk/system/files/Advertisement_JCO_LC_Driver_NQ_SW_Cook_1.pdf'), ('CNF careers', 'https://punjabcnf.gop.pk/careers')]),

 dict(id='punjab-cnf-it-legal', title='19 IT/AI and legal posts, Punjab Counter Narcotics Force', org='Punjab Counter Narcotics Force (CNF)',
      region='Punjab', close='2027-01-03', seats=19,
      summary='Deputy Director IT/AI, Assistant Director Legal and Sub-Inspector IT/AI, for men and women with Punjab domicile. The last date is a Sunday and papers must arrive during office hours, so do not leave it to the last day.',
      tables=[('Posts', ['Post', 'Seats', 'Age (men / women)', 'Requirement'], [
          ['Deputy Director IT/AI', '1', '30–50 / 30–53', '16 years in computing, IT or software engineering; 3 years in networks or databases, and 1–2 years each in network security and in AI, image processing and cyber protection'],
          ['Assistant Director Legal', '2', '30–45 / 30–48', 'LLB with 5 years of High Court practice, or 3 years with a postgraduate law degree. One seat is for minorities'],
          ['Sub-Inspector IT/AI', '16', '24–35 / 24–38', '16 years in IT or computer science and one year on IT projects. Two seats for minorities, one for a person with a disability']])],
      onsite=('punjab-cnf-jobs-2027.html', 'Full details of every CNF post, with practice'),
      test='100 marks in 90 minutes, MCQs: 25% general subjects, 75% your own field. IT candidates who are shortlisted then sit a practical test. Interview last.',
      prep=[('exams/punjab-cnf-general-part-2027.html', 'General part practice'), ('exams/punjab-cnf-assistant-director-legal-2027.html', 'Assistant Director Legal practice')],
      how='Send the prescribed form with photographs and attested copies to Headquarters, Punjab CNF, 204-A Upper Mall Scheme, Scotch Corner, Lahore, or hand it in there. Public employees apply through their department with an NOC.',
      links=[('Notice, syllabus and form (PDF)', 'https://punjabcnf.gop.pk/system/files/Advertisement_DD%28IT-AI%29_AD%28Legal%29_SI%28IT-AI%29_1.pdf'), ('CNF careers', 'https://punjabcnf.gop.pk/careers')]),

 dict(id='pnsc-head-office', title='Five management posts, Pakistan National Shipping Corporation', org='Pakistan National Shipping Corporation (PNSC)',
      region='Federal', close='2027-01-03', seats=5,
      summary='Head-office contracts, one seat each, for ship’s officers and for shipping and insurance professionals.',
      tables=[('Posts', ['Post', 'Seats', 'Grade', 'Age up to', 'Requirement'], [
          ['Manager MSSQE (marine, safety, security, quality, environment)', '1', '12', '57', 'Class 1 Master or Chief Engineer certificate and one year as captain or chief engineer on foreign-going ships'],
          ['Superintendent Engineer, Tanker', '1', '12', '57', 'Class 1 Motor certificate and one year sailing with it on foreign-going tankers'],
          ['Manager Feeder Services', '1', '12', '50', 'Foreign-going Master Mariner with container-ship service and 2 commercial years ashore, or a master’s with 5 commercial years at a shipping or terminal operator'],
          ['Deputy Manager CPP, Tanker / Chartering', '1', '11', '50', 'Foreign-going Master Mariner with senior sailing experience, or a master’s with 5 years of commercial shipping work'],
          ['Assistant Manager, Insurance and Claims', '1', '10', '40', 'Bachelor’s, Cert CII (UK) and 3 years in corporate insurance and claims']])],
      how='Register on the PNSC careers page, complete your profile and choose the post. Keep a copy of what you send.',
      links=[('PNSC careers', 'https://www.pnsc.com.pk/apps/jobs_v2.aspx'), ('PNSC on NJP', 'https://www.njp.gov.pk/employers/29'), ('Manager MSSQE (NJP)', 'https://www.njp.gov.pk/jobs/10838'), ('Superintendent Engineer (NJP)', 'https://www.njp.gov.pk/jobs/10839'),
             ('Manager Feeder Services (NJP)', 'https://www.njp.gov.pk/jobs/10840'), ('Deputy Manager CPP (NJP)', 'https://www.njp.gov.pk/jobs/10841'), ('Assistant Manager Insurance (NJP)', 'https://www.njp.gov.pk/jobs/10842')]),

 dict(id='kp-police-constable-etea-914', title='Constable (BPS-7), Khyber Pakhtunkhwa Police (ETEA project 914)', org='Khyber Pakhtunkhwa Police (through ETEA)',
      region='Khyber Pakhtunkhwa', close='2027-01-03',
      summary='For men and women with KP domicile, merged districts included. Matric; some candidates of the merged districts may apply with Middle. The number of seats has not been announced: the shares are 85% general, 10% women and 5% minorities.',
      tables=[('Physical standard', ['Requirement', 'Men', 'Women'], [
          ['Age', '18–25 (18–30 for the merged-district groups named in the notice)', 'The same'], ['Height', '5 ft 7 in', '5 ft 1 in'], ['Chest', '33 in, expanding to 34½ in', 'Not required'],
          ['Run in 7 minutes', 'One mile', 'One kilometre'], ['Merged districts', 'One mile in 9 minutes', 'One kilometre in 9 minutes']]),
              ('Computer-based test', ['Part', 'Pattern'], [['First part', '80 MCQs in 60 minutes'], ['Second part', '20 short written questions in 15 minutes'],
          ['To pass', 'At least 40% in each part separately'], ['First part: marks', 'English 20, Urdu 15, general knowledge with Pakistan studies 25, Islamic studies (ethics for minorities) 20'], ['Second part: marks', 'Translation into English 10, making Urdu sentences 10']])],
      test='Physical test and computer-based test at separate centres, then psychological assessment, interview, verification and a medical.',
      how='Online only, on ETEA’s site, after your CNIC is verified. Pay against the ETEA invoice and keep the slip for each stage. Claim the extra marks for special categories only with the proof the notice asks for.',
      prep=[('exams/kp-police-constable-etea-2027.html', 'KP Police Constable mock test'), ('mcqs/pakistan-studies/khyber-pakhtunkhwa-places-people-and-facts.html', 'Khyber Pakhtunkhwa facts')],
      links=[('Advertisement in Urdu', 'https://etea.online/advertisement/914_pc_2026.jpeg'), ('Marks of each subject (ETEA)', 'https://etea.online/advertisement/course_content/914_0fed5373e17f9550ed2fb882853f357c.jpeg'), ('ETEA projects', 'https://etea.online/')]),

 dict(id='punjab-cdc-management', title='Eight management posts, Punjab Centre for Disease Control (direct applications)', org='Directorate of Centre for Disease Control and Prevention, Punjab',
      region='Punjab', close='2027-01-05T23:59', seats=8,
      summary='Separate from the 361 CDC posts that go through NTS. For doctors and public health specialists.',
      tables=[('Posts', ['Post', 'Seats', 'Age', 'Requirement'], [
          ['Director CDC', '1', '38–50', 'MBBS with PMDC registration; 15 years, 7 of them in preventive healthcare'],
          ['Deputy Director, one for each of six programmes', '6', '28–40', 'MBBS with PMDC registration; 5 years, 2 of them in administration or project management'],
          ['Deputy Director, Public Health Laboratories', '1', '30–45', '16 years in public health, medicine, microbiology, molecular biology or a laboratory science; 5 years']])],
      how='Apply on the department’s jobs portal by 11:59 pm.', test='The department may hold a written or skill test. The notice does not give these posts to NTS.',
      links=[('Advertisement (PDF)', 'https://pshealthpunjab.gov.pk/Upload/Jobs/n3ukppok.yz120261228.pdf'), ('Apply online', 'https://jobs.pshealthpunjab.gov.pk/')]),

 dict(id='nts-punjab-corporate-finance', title='Nine finance and data posts, Corporate Finance Unit, Punjab Health (NTS)', org='Health and Population Department, Punjab (through NTS)',
      region='Punjab', close='2027-01-05', seats=9,
      summary='These posts go through NTS. The Chief Financial Officer and Deputy Director posts of the same unit use the department’s own portal and have their own card.',
      tables=[('Posts', ['Post', 'Seats', 'Age', 'Requirement'], [
          ['Senior Accounts Officer', '3', '25–40', 'CA, CMA, ACCA or equivalent with membership and 3 years, or a finance or accounts master’s with 5 years'],
          ['Budget and Accounts Officer', '5', '25–40', 'The same professional route with 2 years, or the master’s route with 4 years'],
          ['Data Analyst', '1', '25–40', '16 years in data science, computing, IT, statistics, business analytics or equivalent; 3 years']])],
      how='Apply on NTS, pay the fee through 1Bill, and courier the form, slip, CNIC copy and two photographs so that NTS receives them by 5 January.',
      test='NTS written or skill test, at least 50% to qualify; the department may set a higher mark. Interview after shortlisting. The topics are not published.',
      prep=[('exams/ppsc-accounts-officer-2027.html', 'Accounts and audit mock')],
      links=[('Department notice (PDF)', 'https://pshealthpunjab.gov.pk/Upload/Jobs/gmdyfcgr.k5k20261228.pdf'), ('NTS projects', 'https://www.nts.org.pk/new/projectsnew.php')]),

 dict(id='nts-punjab-drug-testing-laboratories', title='56 posts, Punjab Drugs Testing Laboratories (NTS)', org='Health and Population Department, Punjab (through NTS)',
      region='Punjab', close='2027-01-05', seats=56,
      summary='Laboratories at Lahore, Faisalabad, Multan, Bahawalpur and Rawalpindi. Contract posts, Punjab domicile. The department and NTS give 5 January 2027; the last page of the notice misprints the year as 2026.',
      tables=[('Posts', ['Post', 'Seats', 'Age', 'Requirement'], [
          ['Pharmacologist', '2', '30–40', 'PhD in pharmacology, or MPhil/MS with 3 years; Pharmacy Council Register A'],
          ['Quality Management System Manager', '4', '25–35', 'Pharmacy MPhil, or a TQM master’s with PharmD or chemistry; 3 years'],
          ['Senior Microbiologist', '4', '23–33', 'MPhil or MS in microbiology; 3 years'], ['Microbiologist', '3', '22–32', 'MSc or BS (Hons) in microbiology'],
          ['Assistant Bacteriologist', '4', '22–32', 'MSc or BS (Hons) in microbiology'], ['Analytical Chemist', '25', '22–32', 'MSc or BS (Hons) in chemistry'],
          ['Biochemist', '1', '22–32', 'MSc or BS (Hons) in biochemistry'], ['Biomedical Engineer', '4', '22–32', 'Biomedical, electronics or electrical engineering, with PEC registration'],
          ['Budget and Accounts Officer', '5', '22–32', 'MBA Finance, MCom or a master’s in economics'], ['Pharmacist / Analyst', '3', '22–32', 'PharmD and Pharmacy Council Register A'],
          ['Data Processing Officer', '1', '22–32', 'MSc or BS (Hons) in IT']])],
      how='One form and one envelope for each post. Pay with the 1Bill invoice and send the signed form, slip, CNIC copy and photographs to the NTS address on the form.',
      test='NTS written or skill test, at least 50% to qualify; the department may set a higher mark. Interview after shortlisting. The topics are not published.',
      prep=[('chemistry-css.html', 'Chemistry notes and MCQs (Analytical Chemist)'), ('exams/ppsc-accounts-officer-2027.html', 'Accounts and audit mock')],
      links=[('Department notice (PDF)', 'https://pshealthpunjab.gov.pk/Upload/Jobs/j3yaisza.wr020261228.pdf'), ('NTS projects', 'https://www.nts.org.pk/new/projectsnew.php')]),

 dict(id='punjab-quality-control-board', title='Two posts, Provincial Quality Control Board, Punjab (NTS)', org='Health and Population Department, Punjab (through NTS)',
      region='Punjab', close='2027-01-05', seats=2,
      summary='Budget and Accounts Officer and Law Officer, on contract, Punjab domicile (IPL-13380).',
      tables=[('Posts', ['Post', 'Seats', 'Age', 'Requirement'], [
          ['Budget and Accounts Officer', '1', '22–32', 'MBA Finance, MCom or 16 years in economics'],
          ['Law Officer', '1', '22–32', 'LLM with registration as an advocate with the Punjab Bar Council, or LLB with 2 years as an advocate']])],
      how='Apply through NTS and send the form, fee slip, CNIC copy and two photographs by courier to arrive by 5 January.',
      test='NTS written or skill test, at least 50% to qualify; a higher mark may be set. Interview after shortlisting.',
      prep=[('law.html', 'Law and Judiciary corner'), ('exams/ppsc-accounts-officer-2027.html', 'Accounts and audit mock')],
      links=[('Advertisement', 'https://pshealthpunjab.gov.pk/Upload/Jobs/zgwsrn5m.x3t20261228.jpeg'), ('NTS projects', 'https://www.nts.org.pk/new/projectsnew.php')]),

 dict(id='etea-917-district-judge-lower-kohistan', title='Two Stenotypists (BPS-14) and a Junior Clerk (BPS-11), District and Sessions Judge, Lower Kohistan (ETEA project 917)', org='District and Sessions Judge, Lower Kohistan at Pattan (through ETEA)',
      region='Khyber Pakhtunkhwa', close='2027-01-05', seats=3,
      summary='Lower Kohistan domicile, open merit, age 18–30 on 1 January.',
      tables=[('Posts', ['Post', 'Seats', 'Requirement'], [['Stenotypist, BPS-14', '2', 'Intermediate; shorthand 50 and typing 35 words a minute; MS Office'],
          ['Junior Clerk, BPS-11', '1', 'Matric; typing 30 words a minute; computer knowledge preferred']])],
      how='Apply on ETEA’s site and keep the proof of payment.', test='ETEA screening test. No subject weights are published for this project.',
      prep=[('typing-test.html', 'Typing speed test')], links=[('ETEA projects', 'https://etea.online/'), ('ETEA', 'https://www.etea.edu.pk/')]),

 dict(id='etea-911-district-judge-tank', title='Seven posts, District and Sessions Judge, Tank (ETEA project 911)', org='District and Sessions Judge, Tank (through ETEA)',
      region='Khyber Pakhtunkhwa', close='2027-01-08', seats=7,
      summary='Tank domicile, open merit, age 18–30 on 1 January. ETEA has published how the paper is divided.',
      tables=[('Posts', ['Post', 'Seats', 'Requirement'], [['Assistant, BPS-16', '1', 'Bachelor’s degree'], ['Computer Operator, BPS-16', '2', 'MSc Computer Science, BIT, BCS or equivalent'],
          ['Stenotypist, BPS-14', '4', 'Intermediate; shorthand 50 and typing 35 words a minute; office software']]),
              ('What the paper covers', ['Subject', 'Assistant', 'Computer Operator', 'Stenotypist'], [
          ['English grammar, vocabulary, sentence structure', '24', '18', '20%'], ['Computer skills or IT', '24', '30', '20%'], ['General knowledge', '6', '6', 'None'],
          ['Basic mathematics', '6', '6', 'None'], ['Typing and shorthand', 'None', 'None', '60%'], ['Total', '60', '60', '100%']])],
      how='Apply on ETEA’s site. Check the Urdu notice for the exact degree title and the Urdu typing condition.',
      prep=[('mcqs/english.html', 'English MCQs'), ('mcqs/computer-science-and-information-technology.html', 'Computer MCQs'), ('mcqs/basic-mathematics.html', 'Basic Mathematics MCQs'), ('typing-test.html', 'Typing speed test')],
      links=[('Advertisement', 'https://etea.online/advertisement/911_district_judge_tank_2026.jpg'), ('Paper division (ETEA)', 'https://etea.online/advertisement/course_content/911_522d3e366742b11efb76f9cb51f02abf.png'), ('ETEA projects', 'https://etea.online/')]),

 dict(id='punjab-community-health-supervisor', title='3,586 Community Health Supervisors, women only, Punjab Health (IPL-13696)', org='Healthcare Services Implementation Unit, Health and Population Department, Punjab (through NTS)',
      region='Punjab', close='2027-01-10', seats=3586,
      summary='For women aged 20–30. Contract on a fixed or lump-sum package, tied to the post and not transferable. Look at the seats of your district before you choose your preferences.',
      tables=[('Who can apply', ['Route', 'Requirement'], [
          ['Nursing or midwifery', 'BS Nursing, BS Midwifery, or the three-year general nursing diploma with one year of midwifery, and PNMC registration'],
          ['Public health', 'BS Public Health from an HEC-recognised institution'],
          ['Associate midwifery or LHV', 'Registered associate midwife or Lady Health Visitor, with one year of work in a public or registered private health facility']])],
      how='Apply on NTS, pay the fee it generates and courier the form, slip, CNIC copy and two photographs. NTS must receive them by 10 January, so send them some days before.',
      test='NTS informs eligible or shortlisted candidates of the written or skill test. The pass mark, subjects and time are not published.',
      links=[('Advertisement', 'https://pshealthpunjab.gov.pk/Upload/Jobs/ftw5emvy.iy220261228.jpeg'), ('Health Department jobs', 'https://pshealthpunjab.gov.pk/Home/Jobs/'), ('NTS projects', 'https://www.nts.org.pk/new/projectsnew.php')]),

 dict(id='etea-919-hayatabad-medical-complex', title='Autism and therapy posts, Hayatabad Medical Complex, Peshawar (ETEA project 919)', org='Hayatabad Medical Complex / Khyber Girls Medical College (through ETEA)',
      region='Khyber Pakhtunkhwa', close='2027-01-12',
      summary='Work with children and adolescents who have autism or related conditions. The notice does not say how many seats each post has.',
      tables=[('Posts through ETEA', ['Post', 'Requirement'], [
          ['Behaviour Analyst', 'Master’s, MPhil or doctorate; 3 years of applied behaviour analysis in a clinic'],
          ['Assistant Behaviour Analyst', 'Bachelor’s or master’s, preferably psychology, education or special education; experience according to your certificate'],
          ['Speech Language Pathologist', 'MS or MPhil in speech language pathology; 3 years'], ['Senior Occupational Therapist', 'Master’s in occupational therapy; 2 years'],
          ['Speech Therapist', 'Psychology, speech therapy or autism diploma route; 3 years'], ['Occupational Therapist', 'BS in occupational therapy; 2 years']])],
      notes='The specialist, medical officer and receptionist posts in the same notice are not through ETEA: they go straight to the hospital within 15 days of publication.',
      how='Apply on ETEA’s site and keep the paid slip.', test='ETEA screening test, then the hospital checks eligibility and shortlists. No syllabus is published.',
      links=[('Advertisement', 'https://etea.online/advertisement/919_hmc_2026.jpg'), ('ETEA projects', 'https://etea.online/')]),

 dict(id='exim-bank-two-posts', title='Two regular posts (OG-3), EXIM Bank of Pakistan, Islamabad', org='Export-Import Bank of Pakistan',
      region='Federal', close='2027-01-14', seats=2,
      summary='Executive Secretary in the President’s office and Officer E-Office, one seat each. Age up to 55.',
      tables=[('Posts', ['Post', 'Seats', 'Requirement'], [
          ['Executive Secretary, President and CEO’s Office', '1', 'Bachelor’s in finance, commerce, business administration or related; 5 years of executive or administrative support; strong written and spoken communication'],
          ['Officer E-Office', '1', 'Bachelor’s in business, economics, computer science, IT, MIS, software engineering or related; 2 years in electronic records, workflows or digital governance']])],
      how='Apply on the National Jobs Portal and read the bank’s own instructions.',
      links=[('Executive Secretary (NJP)', 'https://www.njp.gov.pk/jobs/10870'), ('Officer E-Office (NJP)', 'https://www.njp.gov.pk/jobs/10871'), ('Bank careers page', 'https://eximbank.gov.pk/careers/')]),

 dict(id='etea-922-population-welfare', title='23 minority-quota posts, Population Welfare, Khyber Pakhtunkhwa (ETEA project 922)', org='Directorate General Population Welfare, Khyber Pakhtunkhwa (through ETEA)',
      region='Khyber Pakhtunkhwa', close='2027-01-15', seats=23,
      summary='Temporary posts reserved for minorities with KP domicile, age 18–30.',
      tables=[('Posts', ['Post', 'Seats', 'Requirement'], [
          ['Junior Scale Stenographer / Stenotypist, BPS-14', '2', 'Second-class Intermediate; English shorthand 50 and typing 35 words a minute; Word and Excel'],
          ['Statistical Assistant, BPS-12', '1', 'Second-class bachelor’s with statistics, economics, mathematics, sociology or commerce, and a computer diploma or certificate'],
          ['Operation Theatre Technician, BPS-12', '1', 'Second-division science matric and a two-year surgical technology diploma'],
          ['Junior Clerk, BPS-11', '1', 'Second-division Intermediate; typing 30 words a minute'],
          ['Family Welfare Worker, BPS-9', '18', 'Second-class matric and the two-year Family Welfare Worker training']])],
      how='Apply on ETEA’s site.', test='ETEA screening test, then the department shortlists. No subject weights are published.',
      prep=[('typing-test.html', 'Typing speed test')], links=[('Advertisement', 'https://etea.online/advertisement/922_dg_population_2026.jpeg'), ('ETEA projects', 'https://etea.online/')]),

 dict(id='etea-923-dc-mansehra', title='Two Junior Clerks (BPS-11), Deputy Commissioner Mansehra (ETEA project 923)', org='Deputy Commissioner, Mansehra (through ETEA)',
      region='Khyber Pakhtunkhwa', close='2027-01-15', seats=2,
      summary='Mansehra domicile, open merit, age 18–30. Second-division FA/FSc and typing at 30 words a minute.',
      how='Apply on ETEA’s site.', test='ETEA screening test. The subjects and the skill test are not published.',
      prep=[('exams/ppsc-junior-clerk-2027.html', 'Junior Clerk mock (general practice)'), ('typing-test.html', 'Typing speed test')],
      links=[('Advertisement', 'https://etea.online/advertisement/923_dc_manshra_2026.jpeg'), ('ETEA projects', 'https://etea.online/')]),

 dict(id='etea-924-senior-civil-judge-kohat', title='Eight Process Servers (BPS-5), Senior Civil Judge, Kohat (ETEA project 924)', org='Senior Civil Judge, Kohat (through ETEA)',
      region='Khyber Pakhtunkhwa', close='2027-01-20', seats=8,
      summary='Open merit, men and women aged 18–35 with the local domicile and a recognised secondary school certificate.',
      how='Apply on ETEA’s site.', test='ETEA screening test. No subjects are published.',
      links=[('Advertisement', 'https://etea.online/advertisement/924_senior_civil_kohat_2026.jpg'), ('ETEA projects', 'https://etea.online/')]),

 dict(id='etea-920-district-judge-upper-south-waziristan', title='25 posts, District and Sessions Judge, Upper South Waziristan (ETEA project 920)', org='District and Sessions Judge, Upper South Waziristan (through ETEA)',
      region='Khyber Pakhtunkhwa', close='2027-01-25', seats=25,
      summary='Age 18–30. Check in the Urdu notice which domicile is accepted and where you would work.',
      tables=[('Posts', ['Post', 'Seats', 'Requirement'], [
          ['Senior Scale Stenographer, BPS-16', '1', 'Bachelor’s; English shorthand 100 and typing 50 words a minute; MS Office preferred'],
          ['Computer Operator, BPS-16', '2', 'MSc, BIT, BCS or equivalent in computing; typing 40 words a minute'], ['Assistant, BPS-16', '2', 'Bachelor’s degree'],
          ['Stenotypist, BPS-14', '4', 'Intermediate; English shorthand 50 and typing 35 words a minute'], ['Junior Clerk, BPS-11', '16', 'Matric; typing 30 words a minute; 14 merit seats and 2 for women']])],
      how='Apply on ETEA’s site.', test='ETEA screening test. No subject weights are published for this project.',
      prep=[('exams/ppsc-junior-clerk-2027.html', 'Junior Clerk mock (general practice)'), ('typing-test.html', 'Typing speed test')],
      links=[('Advertisement', 'https://etea.online/advertisement/920_senior_south_wazirastan_upper_2026.jpeg'), ('ETEA projects', 'https://etea.online/')]),

 dict(id='etea-921-senior-civil-judge-upper-south-waziristan', title='Six Process Servers (BPS-5), Senior Civil Judge, Upper South Waziristan (ETEA project 921)', org='Senior Civil Judge, Upper South Waziristan (through ETEA)',
      region='Khyber Pakhtunkhwa', close='2027-01-25', seats=6,
      summary='Merit seats, age 18–30, at least second-division matric.',
      how='Apply on ETEA’s site.', test='ETEA screening test. No subjects are published.',
      links=[('Advertisement', 'https://etea.online/advertisement/921_senion_south_wazir_upper_2026.jpeg'), ('ETEA projects', 'https://etea.online/')]),

 dict(id='etea-926-wildlife-watcher-mansehra', title='Wildlife Watcher (BPS-7), minority seat, National Park, Mansehra (ETEA project 926)', org='Wildlife Department, Khyber Pakhtunkhwa (through ETEA)',
      region='Khyber Pakhtunkhwa', close='2027-01-25', seats=1,
      summary='One seat for minorities, age 18–30. Second-division Intermediate. Height 5 ft 6 in, chest 34–36 in, and 2 km in 20 minutes. The notice names the local areas that can apply.',
      how='Apply on ETEA’s site.', links=[('Advertisement', 'https://etea.online/advertisement/926_dfo_mansehra_2027.jpeg'), ('ETEA projects', 'https://etea.online/')]),

 # the commission's own advertisement (owner's PDF, 1 Jan 2027)
 dict(id='ajkpsc-advertisement-03-2026', title='11 posts, AJK Public Service Commission Advertisement 3-2026', org='Azad Jammu & Kashmir Public Service Commission (AJKPSC)',
      region='AJK', close='2027-01-05', seats=11,
      summary='Only First-Class State Subjects of Jammu & Kashmir can apply. All posts are on open merit, and your age is counted on the closing date.',
      tables=[('Posts', ['Post', 'Department', 'Seats', 'Who', 'Age', 'Qualification', 'Test'], [
          ['Agriculture Officer, BS-17', 'Agriculture, Livestock, Dairy Development, Irrigation and Small Dams', '8', 'Men and women', '18–40', 'MSc (Hons) or BSc (Hons) Agriculture, or an equivalent recognised by the HEC', 'Two MCQ papers'],
          ['Veterinary Officer (Production), BS-17', 'Agriculture, Livestock, Dairy Development, Irrigation and Small Dams', '1', 'Men and women', '18–40', 'DVM from a recognised university, with a valid registration of the Pakistan Veterinary Medical Council', 'Two MCQ papers'],
          ['Psychologist, BS-17', 'Services and General Administration (the commission itself)', '1', 'Men and women', '21–40', 'MS or MPhil in Clinical Psychology from an HEC-recognised university, with emphasis on test construction, measurement, personnel selection and job analysis, and specialisation in personnel psychology and psychometrics', 'One MCQ paper'],
          ['Lady Manager, BS-16', 'Social Welfare', '1', 'Women only', '18–40', 'Bachelor’s in Home Economics, Fine Arts or Textile Designing; or a bachelor’s with a two-year diploma from a government vocational training institute', 'One MCQ paper']])],
      notes='Complete your degree and any required registration by 5 January: what comes later does not count. Government servants need a departmental permission certificate. Someone who has already used three chances for a post cannot apply for it again. Age relaxation is given only under the government’s rules, with proof. An objection to the advertisement can be sent within 30 days of the closing date.',
      how='Make an account on the Candidate Portal of the commission’s website, complete your profile, upload your photograph and documents, and apply online. No other way of applying is accepted. Check everything before you submit, because nothing can be changed after the closing date. Keep your originals for the scrutiny or interview.',
      fee='Rs 500 for each post, not refundable. Pay only against the PSID that the portal makes for your application: Easypaisa, JazzCash, mobile or internet banking, or a branch of MCB or another participating bank.',
      test='Two MCQ papers for Agriculture Officer and Veterinary Officer, one MCQ paper for Psychologist and Lady Manager, then an interview for those shortlisted. The advertisement does not give the subjects or marks of the papers.',
      prep=[('agriculture-forestry-css.html', 'Agriculture notes and MCQs'), ('zoology-css.html', 'Zoology notes and MCQs'), ('psychology-css.html', 'Psychology notes and MCQs'), ('exams/ppsc-assistant-general-ability-2027.html', 'General subjects practice')],
      links=[('AJKPSC website and Candidate Portal', 'https://www.ajkpsc.gov.pk/')]),

 dict(id='pnsc-seagoing-posts', title='Seagoing posts, Pakistan National Shipping Corporation', org='Pakistan National Shipping Corporation (PNSC)',
      region='Federal', close='2027-09-03', confirm=True,
      summary='Long-running listings on PNSC’s own page: Master and deck officers, Chief Engineer and engineer officers, Electrical Engineer, Bosun, GP-I and GP-II, Chief Cook and GS / UTH. They were posted in September 2024 and no number of berths is given, so ask whether the post is still open before you apply.',
      how='On the PNSC careers page open Afloat Career Openings, then View Details, and sign in to apply.',
      links=[('PNSC careers', 'https://www.pnsc.com.pk/apps/jobs_v2.aspx')]),
 ]},
]

# Who holds the test and what the paper covers, for jobs whose notice says so (owner's file "Jobs, tests and syllabi", 1 Jan 2027).
# (job, tested by, pattern, [(href, label)]). Say only what the notice gives; never guess a syllabus.
TESTS = [
 ('KP Police Constable', 'ETEA, on computer', '80 MCQs in 60 minutes, then 20 short written questions in 15 minutes; 40% needed in each part. First part: English 20, Urdu 15, general knowledge with Pakistan studies 25, Islamic studies (ethics for minorities) 20. Second part: translation into English 10, Urdu sentences 10.', [('exams/kp-police-constable-etea-2027.html', 'Mock test')]),
 ('PPSC Advertisement 14/2026', 'PPSC', '100 MCQs in 90 minutes. General ability, your own subject, or a mix, according to the post; typing and shorthand tests for clerks and stenographers.', [('ppsc-jobs-advt-14-2026.html', 'Paper of each post and mocks')]),
 ('Punjab CNF: IT/AI and legal posts', 'Punjab CNF', '100 marks in 90 minutes: 25% general subjects, 75% IT/AI or law.', [('exams/punjab-cnf-general-part-2027.html', 'General part'), ('exams/punjab-cnf-assistant-director-legal-2027.html', 'Legal part')]),
 ('District and Sessions Judge, Tank', 'ETEA', 'Assistant: English 24, computer 24, general knowledge 6, mathematics 6. Computer Operator: English 18, computer science 30, general knowledge 6, mathematics 6. Stenotypist: English 20%, computer 20%, typing and shorthand 60%.', [('mcqs/english.html', 'English'), ('mcqs/computer-science-and-information-technology.html', 'Computer'), ('mcqs/basic-mathematics.html', 'Mathematics')]),
 ('BPSC Advertisement 10/2026', 'BPSC', 'MCQs in your own subject for most posts. Prosecutor: English 40 and criminal law 60. Investigation Officer: English composition and current affairs. Viva on current affairs, general knowledge, Islamic studies and Pakistan studies.', [('bpsc-jobs-advt-10-2026.html', 'Test of each post')]),
 ('Punjab Health: CDC, Planning Wing, Corporate Finance, Drugs Testing Laboratories, Quality Control Board', 'NTS', 'At least 50% to qualify; the department may ask for more. The subjects are not published.', []),
 ('Punjab Police: constables, drivers and traffic assistants', 'Punjab Police', 'Physical measurement, running, written examination and interview; a driving test for drivers. The subjects are not published, so do not rely on the KP Police pattern.', [('exams/ppsc-assistant-general-ability-2027.html', 'General practice')]),
 ('BPSC Advertisement 12/2026: clerks, computer operators and others', 'BPSC', 'Written or MCQ screening, then a viva. The written syllabus will be published separately. Viva: recent current affairs, general knowledge, religious studies, Pakistan studies from 1857.', [('typing-test.html', 'Typing test'), ('gk-current-affairs.html', 'Current affairs and GK')]),
 ('BPSC Advertisement 13/2026: Assistant Directors and assistants', 'BPSC', 'Written or MCQ screening, then a viva. The written syllabus will be published later. Viva: recent current affairs, general knowledge, religious studies, Pakistan studies since 1857.', [('gk-current-affairs.html', 'Current affairs and GK'), ('pakistan-affairs.html', 'Pakistan Affairs')]),
 ('FATA University lecturers', 'ETEA', 'Screening test with 50% to qualify, then a demonstration or interview. No subject weights are published.', []),
 ('AJKPSC Advertisement 3-2026', 'AJKPSC', 'Agriculture Officer and Veterinary Officer: two MCQ papers. Psychologist and Lady Manager: one MCQ paper. The subjects and marks are not given in the advertisement.', [('agriculture-forestry-css.html', 'Agriculture'), ('zoology-css.html', 'Zoology'), ('psychology-css.html', 'Psychology')]),
 ('University of Peshawar lecturers', 'ETEA', 'Screening test with 50% to qualify, then a demonstration or interview.', []),
]

REGIONS = ['Federal', 'Punjab', 'Sindh', 'Khyber Pakhtunkhwa', 'Balochistan', 'Islamabad', 'AJK', 'Gilgit-Baltistan']


def all_jobs():
    """Every job of every batch, newest batch first; a later batch replaces a job with the same id."""
    seen, out = set(), []
    for b in sorted(BATCHES, key=lambda b: b['date'], reverse=True):
        for j in b['jobs']:
            if j['id'] in seen: continue
            seen.add(j['id']); out.append(dict(j, added=b['date']))
    return out


def check():
    import re
    for j in all_jobs():
        assert j['region'] in REGIONS, j['id']
        assert re.match(r'\d{4}-\d\d-\d\d(T\d\d:\d\d)?$', j['close']), j['id']
        for _, url in j.get('links', []):
            assert re.match(r'https://([a-z0-9-]+\.)*(gov\.pk|gob\.pk|gop\.pk|gok\.pk|edu\.pk|nts\.org\.pk|njp\.gov\.pk|bok\.com\.pk|pnsc\.com\.pk|etea\.online)(/|$)', url), (j['id'], url)
        for h, cols, rows in j.get('tables', []):
            for r in rows: assert len(r) == len(cols), (j['id'], h, r)
        # seats in a table with a Seats column must add up to the job's seats (when the job's tables cover every post)
        tot = [sum(int(r[cols.index('Seats')]) for r in rows) for h, cols, rows in j.get('tables', []) if 'Seats' in cols and not h.startswith('Seats by')]
        if j.get('seats') and tot and j['id'] not in ('punjab-cdc-disease-control-programmes', 'ministry-of-planning-contract-posts'):
            assert sum(tot) == j['seats'], (j['id'], tot, j['seats'])
    cdc = next(j for j in all_jobs() if j['id'] == 'punjab-cdc-disease-control-programmes')
    by = cdc['tables'][0][2]
    assert sum(int(r[2]) for r in by) == cdc['seats']
    assert sum(int(r[1]) for r in cdc['tables'][2][2]) == 118 and sum(int(r[1]) for r in cdc['tables'][3][2]) == 85
    pp = [[int(x.replace(',', '')) for x in re.findall(r'[\d,]+', r[1])] for r in next(j for j in all_jobs() if j['id'] == 'punjab-police-17-districts')['tables'][-1][2]]
    assert [sum(c) for c in zip(*pp[:-1])] == pp[-1] and sum(pp[-1]) == 1960, pp
    mp = next(j for j in all_jobs() if j['id'] == 'ministry-of-planning-contract-posts')
    assert len(mp['tables'][0][2]) + sum(int(r[1]) for r in mp['tables'][1][2]) == 33


if __name__ == '__main__':
    check(); print(len(all_jobs()), 'jobs ok')
