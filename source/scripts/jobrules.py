"""Eligibility of every job on the board, in a form a computer can compare with a student's profile (My Career Profile, owner,
1 Jan 2027). RULES: job id (govjobs.py) -> list of posts made with r(). The words of the notice stay in govjobs.py; here is only
what can be compared. Nothing is guessed (one exception: Air University's list names posts only, so the
usual degree for such a post is used and every match says 'check'): a condition the notice does not give is left out, and the page then tells the student to
check it. The comparison itself is source/assets/career-match.js (used by the page and by the email function).

r(post, e=[(level, fields, division)], ...)   alternatives in e: one is enough
  level     0 literate, 5 primary, 8 middle, 10 matric, 12 intermediate or 3-year diploma, 14 two-year bachelor's, 16 BS / master's, 18 MS / MPhil, 20 PhD
  fields    codes of FIELDS, '' = any subject; a '~' in front = the notice says "related" or the list is ours: shown as "check your subject"
  division  2 = at least second division, 1 = first division / 60%
  a / af    age limits (min, max) for everyone / for women;  ad = the day on which age is counted (otherwise the last date)
  nr        the notice allows no age relaxation
  sex 'm'/'f';  dom provinces ('Punjab') or dist districts;  q = only these quotas (women, minority, disabled)
  x years of experience;  reg registrations of REGS (one is enough);  lic 'ltv';  ty / sh typing and shorthand, words a minute
  g=1 the source lists the post without any conditions (shown on the page as 'check', never emailed)
  h height in inches (men, women);  b grade (BPS);  s seats;  n anything else to check
RULE: whenever a job is added to govjobs.py, add its posts here: check() stops the build otherwise. Jobs marked `confirm` are left out.
"""
FIELDS = [  # code, name, group
 ('matsci', 'Matric: Science', 'Matric'), ('matart', 'Matric: Arts / General', 'Matric'),
 ('premed', 'FSc Pre-Medical', 'Intermediate'), ('preeng', 'FSc Pre-Engineering', 'Intermediate'), ('ics', 'ICS / Computer', 'Intermediate'), ('icom', 'ICom', 'Intermediate'), ('fa', 'FA / Arts', 'Intermediate'),
 ('dae', 'DAE (three-year diploma)', 'Intermediate'), ('meddip', 'Medical technician or dispenser diploma', 'Intermediate'),
 ('cs', 'Computer Science, IT, Software, AI', 'Computing and mathematics'), ('stat', 'Statistics or Data Science', 'Computing and mathematics'), ('math', 'Mathematics', 'Computing and mathematics'),
 ('com', 'Commerce, Accounting, Finance', 'Business and economics'), ('bus', 'Business Administration, Management, HR', 'Business and economics'), ('econ', 'Economics', 'Business and economics'), ('pubadm', 'Public Administration, Public Policy', 'Business and economics'),
 ('law', 'Law (LLB, LLM)', 'Law and social sciences'), ('pol', 'Political Science, International Relations', 'Law and social sciences'), ('soc', 'Sociology, Social Work, Gender Studies', 'Law and social sciences'), ('psy', 'Psychology', 'Law and social sciences'), ('crim', 'Criminology', 'Law and social sciences'),
 ('hist', 'History, Pakistan Studies', 'Law and social sciences'), ('media', 'Mass Communication, Journalism', 'Law and social sciences'), ('geo', 'Geography', 'Law and social sciences'), ('edu', 'Education (BEd, MEd)', 'Law and social sciences'), ('sped', 'Special Education', 'Law and social sciences'),
 ('eng', 'English', 'Languages, religion and arts'), ('urd', 'Urdu or a regional language', 'Languages, religion and arts'), ('isl', 'Islamic Studies, Arabic', 'Languages, religion and arts'), ('art', 'Fine Arts, Design, Textile Design', 'Languages, religion and arts'), ('home', 'Home Economics, Nutrition', 'Languages, religion and arts'),
 ('phys', 'Physics', 'Sciences'), ('chem', 'Chemistry', 'Sciences'), ('bio', 'Botany, Zoology, Biotechnology', 'Sciences'), ('micro', 'Microbiology', 'Sciences'), ('biochem', 'Biochemistry', 'Sciences'), ('env', 'Environmental Sciences', 'Sciences'), ('food', 'Food Science', 'Sciences'), ('agri', 'Agriculture, Forestry', 'Sciences'), ('vet', 'Veterinary (DVM)', 'Sciences'),
 ('civil', 'Civil Engineering', 'Engineering'), ('mech', 'Mechanical or Industrial Engineering', 'Engineering'), ('elec', 'Electrical, Electronics, Computer Engineering', 'Engineering'), ('bioeng', 'Biomedical Engineering', 'Engineering'), ('engo', 'Another engineering subject', 'Engineering'), ('arch', 'Architecture, Town Planning', 'Engineering'),
 ('med', 'Medicine (MBBS)', 'Health'), ('dent', 'Dentistry (BDS)', 'Health'), ('pharm', 'Pharmacy', 'Health'), ('nurse', 'Nursing, Midwifery, LHV', 'Health'), ('pubh', 'Public Health', 'Health'), ('allied', 'Allied Health, Medical Technology', 'Health'), ('ther', 'Speech, Occupational or Physical Therapy, Audiology', 'Health'),
 ('other', 'Another subject', 'Other'),
]
REGS = [('pec', 'PEC (engineers)'), ('pcatp', 'PCATP (architects, planners)'), ('pmdc', 'PMDC (doctors, dentists)'), ('pnmc', 'PNMC (nurses, midwives)'), ('pharmacy', 'Pharmacy Council, Register A'), ('pvmc', 'PVMC (veterinary doctors)'),
        ('bar', 'Bar Council (advocate)'), ('ca', 'CA, ACCA, CMA or another accountancy body (member)'), ('marine', 'Master Mariner or Chief Engineer certificate')]
DISTRICTS = {
 'Punjab': 'Attock,Bahawalnagar,Bahawalpur,Bhakkar,Chakwal,Chiniot,Dera Ghazi Khan,Faisalabad,Gujranwala,Gujrat,Hafizabad,Jhang,Jhelum,Kasur,Khanewal,Khushab,Kot Addu,Lahore,Layyah,Lodhran,Mandi Bahauddin,Mianwali,Multan,Murree,Muzaffargarh,Nankana Sahib,Narowal,Okara,Pakpattan,Rahim Yar Khan,Rajanpur,Rawalpindi,Sahiwal,Sargodha,Sheikhupura,Sialkot,Talagang,Taunsa,Toba Tek Singh,Vehari,Wazirabad',
 'Sindh': 'Badin,Dadu,Ghotki,Hyderabad,Jacobabad,Jamshoro,Karachi Central,Karachi East,Karachi South,Karachi West,Kashmore,Keamari,Khairpur,Korangi,Larkana,Malir,Matiari,Mirpur Khas,Naushahro Feroze,Qambar Shahdadkot,Sanghar,Shaheed Benazirabad,Shikarpur,Sujawal,Sukkur,Tando Allahyar,Tando Muhammad Khan,Tharparkar,Thatta,Umerkot',
 'Khyber Pakhtunkhwa': 'Abbottabad,Allai,Bajaur,Bannu,Battagram,Buner,Charsadda,Chitral Lower,Chitral Upper,Dera Ismail Khan,Dir Lower,Dir Upper,Hangu,Haripur,Karak,Khyber,Kohat,Kohistan Lower,Kohistan Upper,Kolai-Palas,Kurram,Lakki Marwat,Malakand,Mansehra,Mardan,Mohmand,North Waziristan,Nowshera,Orakzai,Peshawar,Shangla,South Waziristan Lower,South Waziristan Upper,Swabi,Swat,Tank,Torghar',
 'Balochistan': 'Awaran,Barkhan,Chagai,Chaman,Dera Bugti,Duki,Gwadar,Harnai,Hub,Jafarabad,Jhal Magsi,Kachhi,Kalat,Kech,Kharan,Khuzdar,Killa Abdullah,Killa Saifullah,Kohlu,Lasbela,Loralai,Mastung,Musakhel,Nasirabad,Nushki,Panjgur,Pishin,Quetta,Sherani,Sibi,Sohbatpur,Surab,Usta Muhammad,Washuk,Zhob,Ziarat',
 'Islamabad': 'Islamabad',
 'AJK': 'Bagh,Bhimber,Hattian Bala,Haveli,Kotli,Mirpur,Muzaffarabad,Neelum,Poonch,Sudhnoti',
 'Gilgit-Baltistan': 'Astore,Diamer,Ghanche,Ghizer,Gilgit,Hunza,Kharmang,Nagar,Shigar,Skardu',
}
_F = {c for c, _, _ in FIELDS}; _R = {c for c, _ in REGS}; _D = {d for v in DISTRICTS.values() for d in v.split(',')}


def r(p, e, **k):
    alts = []
    for lv, f, *dv in e:
        loose = f.startswith('~'); fs = f.lstrip('~').split()
        assert lv in (0, 5, 8, 10, 12, 14, 16, 18, 20) and set(fs) <= _F, (p, lv, set(fs) - _F)
        alts.append([lv, fs, dv[0] if dv else 0, 1 if loose else 0])
    k = {a: b for a, b in k.items() if b is not None}
    assert set(k) <= {'a', 'af', 'ad', 'nr', 'sex', 'dom', 'dist', 'q', 'x', 'reg', 'lic', 'ty', 'sh', 'h', 'b', 's', 'n', 'g'}, (p, k)
    for c in ('dom', 'dist', 'q', 'reg'):
        if c in k: k[c] = [k[c]] if isinstance(k[c], str) else list(k[c])
    assert set(k.get('reg', [])) <= _R and set(k.get('dist', [])) <= _D and set(k.get('dom', [])) <= set(DISTRICTS) and set(k.get('q', [])) <= {'women', 'minority', 'disabled'}, (p, k)
    return {'p': p, 'e': alts, **k}


PB, KP, SD, BL, ICT = 'Punjab', 'Khyber Pakhtunkhwa', 'Sindh', 'Balochistan', 'Islamabad'
ENG = 'civil mech elec bioeng engo'; FIN = 'com bus econ'
_J1 = '2027-01-01'
def _bp(p, e, b=17, **k):
    """BPSC: every notice gives a general age relaxation up to 43 (50 for regular government servants of two years), so 43 is the limit we compare."""
    lo, hi = k.pop('a', (18, 28)); n = k.pop('n', '')
    return r(p, e, b=b, dom=BL, a=(lo, max(hi, 43)), n=(n + ' ' if n else '') + f'Age {lo} to {hi}, with Balochistan’s general relaxation up to 43 (up to 50 for regular government servants with two years of service).', **k)
_ses = lambda p, b, s, x=None: r(p, [(12, 'premed meddip', 2)], b=b, s=s, x=x, dom=SD, n='The required technician diploma or certificate for this post (Sindh Medical Faculty or as named in the notice).')
_st = lambda: dict(ty=35, sh=50)
_au = lambda p, e, **k: r(p, e, g=1, n='The list gives no age, experience or other conditions: open the post on the university’s portal.', **k)
_PP17 = 'Lahore,Sheikhupura,Kasur,Gujranwala,Sialkot,Gujrat,Mandi Bahauddin,Rawalpindi,Attock,Faisalabad,Sargodha,Sahiwal,Multan,Vehari,Kot Addu,Bahawalpur,Bahawalnagar'.split(',')

RULES = {
 'punjab-agriculture-priat': [
  r('Water Management Officer (PPS-7)', [(16, 'agri civil mech engo')], a=(0, 50), nr=1, s=73, dom=PB, x=5, n='Agricultural, mechanical or civil engineering, water management or agriculture; check the division asked for.'),
  r('Assistant Director Technical (PPS-8)', [(16, '~agri civil engo', 2)], a=(0, 40), nr=1, s=6, dom=PB, x=5, n='A master’s in agricultural, water or irrigation engineering is needed, not only a BSc.'),
  r('Accounts Officer (PPS-8)', [(14, 'com', 2)], a=(0, 45), nr=1, s=1, dom=PB, x=10, n='Five of the ten years on foreign-funded projects.'),
  r('Deputy Project Director, HEIS and Solar (PPS-11)', [(16, '~agri civil engo', 2)], a=(0, 60), nr=1, s=1, dom=PB, x=15, n='A master’s is needed, not only a BSc; experience on ADP or donor projects.'),
  r('Audit and Taxation Specialist (PPS-9)', [(16, 'com', 2)], a=(0, 45), nr=1, s=1, dom=PB, x=5, n='ACCA or ACMA is also accepted.'),
  r('Agricultural Communication Specialist (PPS-9)', [(16, 'media', 2)], a=(0, 45), nr=1, s=1, dom=PB, x=5),
  r('Female Trainer (PPS-9)', [(16, '~soc pubadm', 2)], a=(0, 45), nr=1, s=2, dom=PB, x=5, n='Women are preferred.'),
  r('Horticulture Expert (PPS-9)', [(16, '~agri', 2)], a=(0, 45), nr=1, s=1, dom=PB, x=8),
  r('RS and GIS Specialist (PPS-9)', [(16, '~geo agri engo', 2)], a=(0, 35), nr=1, s=1, dom=PB, x=5, n='Specialisation in remote sensing and GIS.'),
  r('ICT Expert (PPS-9)', [(16, 'cs elec', 2)], a=(0, 35), nr=1, s=1, dom=PB, x=5)],
 'pnsc-internship-management-trainee-2027': [r('Intern (one year), then management trainee on merit', [(14, 'bus com media', 1), (16, 'mech elec civil cs law', 1), (16, '~engo stat math', 1)], a=(0, 25), n='60% marks or a CGPA of 2.7 out of 4. CA, CAF, ACMA, ACCA and corporate secretary candidates can also apply: see the card.')],
 'navttc-paid-internship-2027': [r('Paid internship (six months)', [(16, '~cs econ com law soc pol psy crim pubadm eng media ' + ENG), (16, '~')], a=(0, 25), s=15, n='Only graduates of universities in Islamabad or Rawalpindi division, with a CGPA of at least 3.5. An internship, not a job. Check the last date on jobs.gov.pk: 15 January is our count.')],
 'ajk-education-nts-2026': [
  r('Stenographer (B-14)', [(14, '')], a=(0, 40), b=14, s=7, ty=40, dist=['Neelum', 'Haveli', 'Poonch', 'Kotli', 'Mirpur'], n='Typing in English and Urdu; six-month MS Office diploma; State Subject certificate. Check on NTS that the form still opens.'),
  r('Junior Clerk (B-11)', [(14, '')], a=(0, 40), b=11, s=67, ty=25, dom='AJK', n='Typing in English and Urdu; State Subject certificate. Check on NTS that the form still opens.'),
  r('Laboratory Assistant (B-7)', [(14, '~phys chem bio micro biochem', 2)], sex='f', a=(0, 40), b=7, s=2, dist=['Bagh', 'Bhimber'], n='Constituencies LA-14 (Bagh) and LA-6 (Bhimber) only; State Subject certificate.'),
  r('Computer Assistant (B-7)', [(14, '', 2)], a=(0, 40), b=7, s=16, dist=['Bagh', 'Sudhnoti', 'Kotli', 'Mirpur', 'Bhimber'], n='A one-year computer course. The six seats for men are all in Bhimber; seats are by constituency; State Subject certificate.')],
 'bpsc-advertisement-13-2026': [
  _bp('Assistant Director (BPS-17)', [(16, '')], s=3, n='Zhob, Nasirabad and Mekran Zones, one seat each.'),
  _bp('Assistant Director, Networking (BPS-17)', [(16, 'cs')], s=1, x=3, n='Kalat Zone only; network administration.'),
  _bp('Assistant Director, Database (BPS-17)', [(16, '~elec cs')], s=1, x=3, reg='pec', n='Kalat Zone only; BE Computer Systems or equal; database development.'),
  _bp('Assistant (BPS-16)', [(14, '')], b=16, s=1, n='Office automation certificate of three months.'),
  _bp('Assistant Office Coordinator (BPS-16)', [(14, '', 2)], b=16, s=5, n='One seat for all Balochistan and one each for Kalat, Zhob, Nasirabad and Mekran; office automation certificate of three months.')],
 'etea-928-fata-university': [
  r('Lecturer, Allied Health Sciences', [(18, '~allied ther')], s=4, n='Physical therapy, radiology, anaesthesia or laboratory technology; Allied Health Professionals Council registration. The age limit is not given.'),
  r('Lecturer, Computer Science', [(18, '~cs')], s=3, n='HEC’s criteria for lecturers. The age limit is not given.')],
 'hepatitis-c-programme-2027': [
  r('Project Manager (PPS-10)', [(18, '~med'), (18, '~pubh')], a=(40, 55), b=20, s=1, x=10, n='MBBS and a master’s in public health, social sciences or project management.'),
  r('Admin Officer (PPS-7)', [(14, '')], a=(25, 35), b=17, s=1, x=5, n='Finance experience; confirm whether an MBA is required.')],
 'lumhs-histopathology-2027': [
  r('Professor, Histopathology (BPS-21)', [(18, '~med')], b=21, x=10, dom=SD, n='PhD, FCPS or Level III in the subject; 15 recognised papers.'),
  r('Associate Professor, Histopathology (BPS-20)', [(18, '~med')], b=20, x=10, dom=SD, n='PhD, FCPS or Level III in the subject; 10 recognised papers.')],
 'lumhs-psychiatry-biochemistry-2027': [
  r('Associate Professor, Biochemistry (BPS-20)', [(18, '~med')], b=20, x=10, dom=SD, n='PhD, FCPS or Level III in the subject; 10 recognised papers.'),
  r('Assistant Professor, Psychiatry (BPS-19)', [(18, '~med')], b=19, x=2, dom=SD, n='MS, FCPS, PhD or the old four-year MPhil in the subject; 2 recognised papers.'),
  r('Senior Registrar, Psychiatry (BPS-19)', [(18, '~med')], b=19, dom=SD, n='MD, FCPS, PhD or the old four-year MPhil in the subject.')],
 'bpsc-advertisement-12-2026': [
  _bp('Accountant (BPS-14)', [(14, 'com bus')], b=14, s=1, n='Kalat Zone only; office automation certificate of three months.'),
  _bp('Investigator (BPS-14)', [(16, 'econ stat')], b=14, s=2, n='One seat for Sibi Zone and one for Quetta City.'),
  _bp('Assistant Computer Operator (BPS-12)', [(12, 'ics'), (12, '~')], b=12, s=3, ty=60, n='Zhob, Nasirabad and Mekran Zones; ICS, or HSSC with a one-year computer diploma; typing in English and Urdu.'),
  _bp('Data Entry Operator (BPS-12)', [(12, 'ics'), (12, '~')], b=12, s=1, ty=60, n='Zhob Zone only; ICS, or HSSC with a one-year computer diploma; typing in English and Urdu.'),
  _bp('Junior Clerk (BPS-11)', [(12, '')], b=11, s=11, ty=30, n='Seats by zone: Kalat, Zhob, Nasirabad, Mekran, Quetta, and one each for women, minorities and persons with disabilities; typing in English and Urdu.'),
  _bp('Care Taker (BPS-8)', [(12, '')], b=8, s=1, n='Nasirabad Zone only.')],
 'punjab-cnf-support-staff': [
  r('Junior Computer Operator', [(12, 'ics', 2), (12, '~', 2)], s=2, dom=PB, ty=30, n='Intermediate with computer science, or a computer diploma of at least three months.'),
  r('Lady Constable', [(10, '', 2)], sex='f', s=11, dom=PB, h=(0, 62)), r('Driver', [(10, '')], sex='m', s=6, dom=PB, lic='ltv', x=5),
  r('Naib Qasid', [(0, '')], sex='m', s=1, dom=PB), r('Sanitary Worker', [(0, '')], sex='m', s=6, dom=PB, a=(18, 45)),
  r('Cook', [(0, '')], sex='m', s=9, dom=PB, n='Three months of chef training, and hotel or restaurant experience.')],
 'punjab-cnf-it-legal': [
  r('Deputy Director IT/AI', [(16, 'cs elec')], a=(30, 50), af=(30, 53), s=1, x=3, dom=PB), r('Assistant Director Legal', [(16, 'law')], a=(30, 45), af=(30, 48), s=2, x=3, dom=PB, reg='bar', n='LLB with 5 years of High Court practice, or 3 years with a postgraduate law degree.'),
  r('Sub-Inspector IT/AI', [(16, 'cs')], a=(24, 35), af=(24, 38), s=16, x=1, dom=PB)],
 'pnsc-head-office': [
  r('Manager MSSQE', [(0, '')], a=(0, 57), s=1, x=1, reg='marine'), r('Superintendent Engineer, Tanker', [(0, '')], a=(0, 57), s=1, x=1, reg='marine'),
  r('Manager Feeder Services', [(16, '~bus com')], a=(0, 50), s=1, x=5, n='A Master Mariner route is also open.'), r('Deputy Manager CPP', [(16, '~bus com')], a=(0, 50), s=1, x=5, n='A Master Mariner route is also open.'),
  r('Assistant Manager, Insurance and Claims', [(14, '')], a=(0, 40), s=1, x=3, n='The Cert CII (UK) insurance qualification.')],
 'kp-police-constable-etea-914': [r('Constable (BPS-7)', [(10, '')], a=(18, 25), b=7, dom=KP, h=(67, 61), n='Chest and run. In the merged districts the age limit is 30 for the groups named in the notice.')],
 'punjab-cdc-management': [
  r('Director CDC', [(16, 'med')], a=(38, 50), s=1, x=15, reg='pmdc'), r('Deputy Director (six programmes)', [(16, 'med')], a=(28, 40), s=6, x=5, reg='pmdc'),
  r('Deputy Director, Public Health Laboratories', [(16, '~pubh med micro bio biochem allied')], a=(30, 45), s=1, x=5)],
 'nts-punjab-corporate-finance': [
  r('Senior Accounts Officer', [(16, 'com')], a=(25, 40), s=3, x=3, n='3 years with CA, CMA or ACCA membership, otherwise 5 years with the master’s.'), r('Budget and Accounts Officer', [(16, 'com')], a=(25, 40), s=5, x=2, n='2 years with CA, CMA or ACCA membership, otherwise 4 years with the master’s.'),
  r('Data Analyst', [(16, 'cs stat'), (16, '~bus')], a=(25, 40), s=1, x=3)],
 'nts-punjab-drug-testing-laboratories': [
  r('Pharmacologist', [(18, 'pharm')], a=(30, 40), s=2, reg='pharmacy', dom=PB, n='PhD in pharmacology, or MPhil with 3 years.'), r('Quality Management System Manager', [(18, 'pharm'), (18, '~chem bus')], a=(25, 35), s=4, x=3, dom=PB),
  r('Senior Microbiologist', [(18, 'micro')], a=(23, 33), s=4, x=3, dom=PB), r('Microbiologist', [(16, 'micro')], a=(22, 32), s=3, dom=PB), r('Assistant Bacteriologist', [(16, 'micro')], a=(22, 32), s=4, dom=PB),
  r('Analytical Chemist', [(16, 'chem')], a=(22, 32), s=25, dom=PB), r('Biochemist', [(16, 'biochem')], a=(22, 32), s=1, dom=PB), r('Biomedical Engineer', [(16, 'bioeng elec')], a=(22, 32), s=4, reg='pec', dom=PB),
  r('Budget and Accounts Officer', [(16, 'com econ')], a=(22, 32), s=5, dom=PB, n='MBA Finance, MCom or a master’s in economics.'), r('Pharmacist / Analyst', [(16, 'pharm')], a=(22, 32), s=3, reg='pharmacy', dom=PB), r('Data Processing Officer', [(16, 'cs')], a=(22, 32), s=1, dom=PB)],
 'punjab-quality-control-board': [r('Budget and Accounts Officer', [(16, 'com econ')], a=(22, 32), s=1, dom=PB, n='MBA Finance, MCom or 16 years in economics.'), r('Law Officer', [(16, 'law')], a=(22, 32), s=1, reg='bar', dom=PB, n='LLM, or LLB with 2 years as an advocate.')],
 'etea-917-district-judge-lower-kohistan': [r('Stenotypist (BPS-14)', [(12, '')], a=(18, 30), ad=_J1, b=14, s=2, dist='Kohistan Lower', **_st()), r('Junior Clerk (BPS-11)', [(10, '')], a=(18, 30), ad=_J1, b=11, s=1, ty=30, dist='Kohistan Lower')],
 'etea-911-district-judge-tank': [r('Assistant (BPS-16)', [(14, '')], a=(18, 30), ad=_J1, b=16, s=1, dist='Tank'), r('Computer Operator (BPS-16)', [(16, 'cs')], a=(18, 30), ad=_J1, b=16, s=2, dist='Tank'), r('Stenotypist (BPS-14)', [(12, '')], a=(18, 30), ad=_J1, b=14, s=4, dist='Tank', **_st())],
 'punjab-community-health-supervisor': [r('Community Health Supervisor', [(16, 'nurse pubh'), (12, '~nurse meddip'), (10, '~nurse meddip')], sex='f', a=(20, 30), s=3586, n='BS Nursing, Midwifery or Public Health; the nursing diploma with midwifery; or associate midwife / LHV with one year of work. PNMC registration for nurses and midwives.')],
 'etea-919-hayatabad-medical-complex': [
  r('Behaviour Analyst', [(16, '~psy edu sped')], x=3), r('Assistant Behaviour Analyst', [(14, '~psy edu sped')]), r('Speech Language Pathologist', [(18, 'ther')], x=3),
  r('Senior Occupational Therapist', [(18, 'ther')], x=2), r('Speech Therapist', [(16, '~psy ther')], x=3), r('Occupational Therapist', [(16, 'ther')], x=2)],
 'exim-bank-two-posts': [r('Executive Secretary', [(14, '~com bus econ')], a=(0, 55), s=1, x=5), r('Officer E-Office', [(14, '~bus econ cs com')], a=(0, 55), s=1, x=2)],
 'etea-922-population-welfare': [
  r('Junior Scale Stenographer (BPS-14)', [(12, '', 2)], a=(18, 30), b=14, s=2, dom=KP, q='minority', **_st()), r('Statistical Assistant (BPS-12)', [(14, 'stat econ math soc com', 2)], a=(18, 30), b=12, s=1, dom=KP, q='minority', n='A computer diploma or certificate.'),
  r('Operation Theatre Technician (BPS-12)', [(10, 'matsci', 2)], a=(18, 30), b=12, s=1, dom=KP, q='minority', n='The two-year surgical technology diploma.'), r('Junior Clerk (BPS-11)', [(12, '', 2)], a=(18, 30), b=11, s=1, ty=30, dom=KP, q='minority'),
  r('Family Welfare Worker (BPS-9)', [(10, '', 2)], a=(18, 30), b=9, s=18, dom=KP, q='minority', n='The two-year Family Welfare Worker training.')],
 'etea-923-dc-mansehra': [r('Junior Clerk (BPS-11)', [(12, '', 2)], a=(18, 30), b=11, s=2, ty=30, dist='Mansehra')],
 'etea-924-senior-civil-judge-kohat': [r('Process Server (BPS-5)', [(10, '')], a=(18, 35), b=5, s=8, dist='Kohat')],
 'etea-920-district-judge-upper-south-waziristan': [
  r('Senior Scale Stenographer (BPS-16)', [(14, '')], a=(18, 30), b=16, s=1, ty=50, sh=100, dom=KP, n='Which district’s domicile is accepted.'), r('Computer Operator (BPS-16)', [(16, 'cs')], a=(18, 30), b=16, s=2, ty=40, dom=KP, n='Which district’s domicile is accepted.'),
  r('Assistant (BPS-16)', [(14, '')], a=(18, 30), b=16, s=2, dom=KP, n='Which district’s domicile is accepted.'), r('Stenotypist (BPS-14)', [(12, '')], a=(18, 30), b=14, s=4, dom=KP, n='Which district’s domicile is accepted.', **_st()),
  r('Junior Clerk (BPS-11)', [(10, '')], a=(18, 30), b=11, s=16, ty=30, dom=KP, n='Which district’s domicile is accepted.')],
 'etea-921-senior-civil-judge-upper-south-waziristan': [r('Process Server (BPS-5)', [(10, '', 2)], a=(18, 30), b=5, s=6, dom=KP, n='Which district’s domicile is accepted.')],
 'etea-926-wildlife-watcher-mansehra': [r('Wildlife Watcher (BPS-7)', [(12, '', 2)], a=(18, 30), b=7, s=1, q='minority', dist='Mansehra', h=(66, 66), n='The notice names the local areas that can apply; chest and run.')],
 'ajkpsc-advertisement-03-2026': [
  r('Agriculture Officer (BS-17)', [(16, 'agri')], a=(18, 40), b=17, s=8, dom='AJK', n='First-Class State Subject certificate.'), r('Veterinary Officer (BS-17)', [(16, 'vet')], a=(18, 40), b=17, s=1, dom='AJK', reg='pvmc', n='First-Class State Subject certificate.'),
  r('Psychologist (BS-17)', [(18, 'psy')], a=(21, 40), b=17, s=1, dom='AJK', n='Clinical Psychology with the specialisation in the notice; First-Class State Subject certificate.'),
  r('Lady Manager (BS-16)', [(14, 'home art'), (14, '~')], sex='f', a=(18, 40), b=16, s=1, dom='AJK', n='Home Economics, Fine Arts or Textile Designing, or a bachelor’s with a two-year vocational diploma; First-Class State Subject certificate.')],
 'punjab-police-17-districts': [
  r('Constable / Lady Constable (BS-7)', [(10, '', 2)], a=(18, 22), ad='2027-01-18', b=7, s=1009, h=(67, 62), dist=_PP17, n='At least 50% marks in matric; chest (men), run and eyesight.'),
  r('Driver Constable (BS-7)', [(10, '')], a=(21, 30), ad='2027-01-18', b=7, s=235, h=(67, 62), lic='ltv', x=2, dist=_PP17, n='Two years of driving after the licence.'),
  r('Traffic Assistant (BS-7)', [(12, '', 2)], a=(18, 22), ad='2027-01-18', b=7, s=716, h=(67, 62), dist=_PP17, n='Chest (men), run and eyesight.')],
 'punjab-police-special-protection-unit-drivers': [r('Driver Constable (BPS-7)', [(10, '')], a=(21, 30), ad='2027-01-18', b=7, s=49, h=(67, 62), lic='ltv', dom=PB)],
 'university-of-peshawar-advertisement-07-2026': [r('Lecturer, Computer Science', [(18, 'cs')], s=12), r('Lecturer, medical technology subjects', [(18, 'allied'), (18, '~med dent')], s=9, n='The seat must be in your own subject: radiology, laboratory, cardiology, dental, surgical, optometry or emergency technology.')],
 'district-court-mansehra': [r('Naib Qasid (BPS-3)', [(0, '')], a=(18, 40), b=3, s=8, dist='Mansehra'), r('Sweeper (BPS-3)', [(0, '')], a=(18, 40), b=3, s=1, dist='Mansehra', q='minority'), r('Chowkidar (BPS-3)', [(0, '')], a=(18, 40), b=3, s=2, dist='Mansehra')],
 'district-court-mansehra-internships': [r('Paid internship (three months)', [(12, '~')], a=(20, 30), s=15, n='The education requirement and the district preference: read them in the notice. A surety bond of Rs 300,000 is asked.')],
 'smeda-chief-executive-officer': [r('Chief Executive Officer', [(16, '~bus pubadm econ com law soc ' + ENG)], a=(40, 99), s=1, x=18)],
 'engineering-development-board': [r('Accounts / Audit Specialist', [(16, 'com')], s=1, x=4, n='The age limit is not given.'), r('Assistant, Accounts / Audit', [(16, 'com')], s=1, x=2, n='The age limit is not given.'), r('Assistant, Finance and Banking', [(16, 'com')], s=1, x=2, n='The age limit is not given.')],
 'daanish-schools-principals': [r('Principal', [(16, '')], a=(0, 63), nr=1, s=5, x=12, n='12 years in education, 5 of them as principal or head.')],
 'pakistan-railways-senior-manager-contracts': [r('Senior Manager Contracts', [(16, '~bus com law')], a=(0, 62), s=1, x=3, n='PhD and 3 years, or master’s and 5 years, in land or real-estate contracts.')],
 'pakistan-software-export-board': [
  r('Manager Internal Audit', [(16, 'com bus')], a=(0, 55), s=1, x=5, n='5 years with an accountancy membership, otherwise 8 years.'), r('Manager Training and Placements', [(16, 'elec'), (16, '~cs')], a=(30, 50), s=1, x=3), r('Support Staff', [(12, '')], a=(25, 40), s=1, x=4),
  r('Design Support Engineer', [(16, 'elec'), (16, '~cs')], a=(25, 35), s=3, x=1), r('Assistant Manager Training (chip design)', [(16, 'elec'), (16, '~cs')], a=(25, 35), s=6, x=1)],
 'ignite-assistant-manager-internal-audit': [r('Assistant Manager Internal Audit', [(14, 'com bus')], a=(0, 35), s=1, x=3)],
 'uet-peshawar-berc-project': [
  r('Project Manager', [(16, 'mech civil'), (16, '~env engo')], s=1, x=7), r('Procurement and Finance Lead', [(14, 'com bus econ')], s=1, x=4), r('Project Coordinator', [(18, 'mech civil')], s=1, x=12), r('Account Assistant', [(14, 'com bus econ')], s=1, x=2),
  r('Communication Officer', [(14, 'media bus'), (14, '~soc')], s=1, n='The experience the notice asks for.'), r('HR Manager', [(14, 'bus econ')], s=1, x=5), r('Research Analyst', [(18, ENG)], s=1, x=7), r('Research Assistant', [(16, ENG + ' arch')], s=4, x=1),
  r('IT Professional', [(14, 'cs')], s=3, x=3), r('Trainee', [(16, ENG + ' arch')], s=2), r('Graphics Designer', [(14, 'art')], s=1, x=2), r('Research Associate', [(16, ENG)], s=2, x=2), r('Attendant', [(10, '')], s=2)],
 'punjab-health-planning-finance-direct': [
  r('Director, Planning and Implementation', [(16, 'civil bus med pharm')], a=(34, 48), s=1, x=12, dom=PB), r('Deputy Director, Works', [(16, 'civil')], a=(27, 42), s=1, x=5, reg='pec', dom=PB), r('Deputy Director, Services', [(16, 'bus ' + ENG)], a=(27, 42), s=1, x=5, dom=PB),
  r('Chief Financial Officer', [(14, 'com')], a=(34, 48), s=1, x=12, reg='ca', dom=PB), r('Deputy Director, Corporate Finance', [(16, 'com')], a=(29, 42), s=2, x=7, dom=PB, n='7 years with an accountancy membership, otherwise 12; 2 of them in the public sector.')],
 'punjab-health-planning-wing-nts': [
  r('Assistant Director, Projects', [(16, 'bus pubh ' + ENG)], a=(25, 40), s=2, x=3), r('Assistant Director, Civil', [(16, 'civil')], a=(25, 40), s=4, x=3, reg='pec'), r('Assistant Director, Architect', [(16, 'arch')], a=(25, 40), s=1, x=3, reg='pcatp'),
  r('Assistant Director, Electrical', [(16, 'elec')], a=(25, 40), s=1, x=3, reg='pec'), r('Research Associate', [(16, 'stat econ pubadm bus')], a=(24, 38), s=1, x=2), r('Data Analyst, SMDP', [(16, 'cs stat')], a=(25, 40), s=1, x=3), r('IT Analyst, SAP', [(16, 'cs stat')], a=(25, 40), s=1, x=3, n='SAP, PIFRA, ERP or enterprise systems experience.')],
 'islamabad-district-health-office': [
  r('Assistant (BPS-15)', [(14, '')], a=(18, 33), b=15, s=3, dom=(ICT, PB, SD), n='The Sindh seat is for urban Sindh.'), r('Statistical Assistant (BPS-15)', [(14, '', 2)], a=(18, 30), b=15, s=1, dom=ICT), r('Steno Typist (BPS-14)', [(12, '')], a=(18, 30), b=14, s=1, ty=40, sh=80, dom=SD, n='Urban Sindh only.'),
  r('Lower Division Clerk (BPS-11)', [(10, '')], a=(18, 30), b=11, s=2, ty=30, dom=(ICT, SD), n='The Sindh seat is for urban Sindh; a three-week basic IT course.'), r('Lady Health Worker (BPS-5)', [(10, '')], sex='f', a=(18, 30), b=5, s=77, dom=ICT, n='You must live permanently in the recruitment locality.'),
  r('Fog Machine Operator (BPS-5)', [(10, '')], a=(18, 30), b=5, s=3, x=2, dom=ICT), r('Driver (BPS-4)', [(5, '')], a=(18, 35), b=4, s=1, lic='ltv', dom=ICT), r('Aya / Female Helper (BPS-1)', [(5, '')], sex='f', a=(18, 37), b=1, s=2, x=2, dom=ICT)],
 'national-tb-programme': [r('Finance and Admin Officer', [(16, 'com bus econ')], a=(0, 50), s=1, x=5), r('Treatment Coordinator', [(16, 'med')], a=(0, 50), s=1, x=3, n='MBBS with MPH or equivalent.')],
 'punjab-walled-city-authority': [r('Assistant Director, Architect (BPS-17)', [(16, 'arch')], a=(21, 28), b=17, s=2, dom=PB), r('Assistant Director, Engineer (BPS-17)', [(16, 'civil')], a=(21, 28), b=17, s=2, dom=PB), r('Computer Operator (BPS-12)', [(12, 'ics'), (12, '~')], a=(18, 25), b=12, s=3, ty=40, dom=PB, n='ICS, or Intermediate with MS Office.')],
 'punjab-ppp-authority': [
  r('Project Finance / Transactions Advisory', [(16, 'com'), (16, '~bus econ')], s=15, x=8), r('Legal / Contract Specialist', [(16, 'law')], s=12, x=8), r('Technical Specialist', [(16, '~env pubh soc arch ' + ENG)], s=11, x=8), r('Sector and other specialists', [(16, '~com bus econ law cs env soc arch ' + ENG)], s=13, x=8),
  r('Legal Officer', [(16, 'law')], s=1, x=4), r('Associates (audit, legal, MIS, infrastructure, social sector, M&E)', [(16, '~com law cs soc econ stat bus ' + ENG)], s=6, x=2), r('Videographer / Photographer', [(14, 'art media')], s=1, x=3),
  r('Chief, general manager and manager posts', [(16, '~bus pubadm com law soc ' + ENG)], s=8, x=7, n='7 to 15 years by post.')],
 'bpsc-advertisement-10-2026': [
  _bp('Speech Therapist', [(16, 'ther', 2)], s=14), _bp('Sub-Divisional Officer / Assistant Director (Works)', [(16, 'civil mech elec', 2)], s=4, reg='pec', q=('women', 'minority', 'disabled'), n='Each quota has its own branch of engineering.'), _bp('Assistant Engineer (Urban Planning)', [(16, 'civil')], s=2, reg='pec', q=('minority', 'disabled')),
  _bp('Assistant Director (Environment)', [(16, 'env')], s=4, n='Seats are for Nasirabad Zone, minorities and persons with disabilities.'), _bp('Pharmacist', [(16, 'pharm')], a=(21, 35), s=12, reg='pharmacy', q=('minority', 'disabled')), _bp('Drug Analyst', [(16, 'pharm', 2)], s=1, reg='pharmacy', n='Kalat Zone only.'),
  _bp('Drug Inspector', [(16, 'pharm', 2)], s=4, reg='pharmacy', q=('minority', 'disabled')), _bp('Audiologist', [(16, 'ther', 2)], a=(21, 35), s=1, n='BS Audiology; Quetta Zone only.'), _bp('Nurse Tutor', [(12, 'nurse')], s=3, reg='pnmc', n='The nursing diplomas and teaching qualification in the advertisement.'),
  _bp('Head Nurse', [(12, 'nurse')], s=20, x=3, reg='pnmc', n='Three years of service in BPS-16.'), _bp('Social Welfare Officer', [(16, 'soc')], s=8, q=('minority', 'disabled')), _bp('Senior Special Education Teacher', [(16, 'sped', 2)], s=19), _bp('Braille Instructor', [(14, 'sped edu', 2)], s=7, n='The Braille qualification.'),
  _bp('Assistant District Public Prosecutor', [(16, 'law', 2)], s=1, q='disabled'), _bp('Assistant Engineer (Irrigation)', [(16, 'civil')], s=1, reg='pec', q='minority'), _bp('Investigation Officer, Anti-Corruption (BPS-16)', [(14, '', 2)], b=16, s=1, q='disabled')],
 'sessi-sindh-hospital-posts': [
  r('Assistant Cook (BPS-2)', [(0, '')], b=2, s=5, x=1, dom=SD), r('Lady Attendant (BPS-2)', [(0, '')], sex='f', b=2, s=37, x=1, dom=SD), r('Cook (BPS-3)', [(0, '')], b=3, s=3, x=2, dom=SD), r('Ward Boy (BPS-4)', [(10, '')], sex='m', b=4, s=4, x=1, dom=SD),
  _ses('Nurse Aid (BPS-5)', 5, 3, 3), _ses('Midwife (BPS-6)', 6, 20), _ses('Dispenser (BPS-6)', 6, 141), _ses('Assistants: laboratory, X-ray, operation theatre, refraction (BPS-6)', 6, 24), _ses('ICU and NICU Technicians (BPS-9)', 9, 50), _ses('Other technicians (BPS-9)', 9, 73, 2),
  r('Assistant Diet Supervisor (BPS-11)', [(14, 'home', 2)], b=11, s=2, x=2, dom=SD)],
 'punjab-cdc-disease-control-programmes': [
  r('Public Health Specialist', [(16, 'med')], a=(28, 40), s=5, x=5, reg='pmdc', dom=PB, n='DPH, MPH or MSPH after the MBBS.'), r('Research Associate', [(16, 'stat cs econ bus')], a=(24, 40), s=23, x=2, dom=PB), r('Public Health Data Analyst', [(16, 'stat')], a=(28, 40), s=3, x=5, dom=PB),
  r('Medical Officer', [(16, 'med')], a=(25, 40), s=46, x=3, reg='pmdc', dom=PB), r('Psychologist / VCT Counsellor', [(16, 'psy soc')], a=(25, 40), s=46, x=3, dom=PB), r('Computer Operator', [(14, '', 2)], a=(22, 35), s=46, dom=PB, n='BA holders also need a four-month accredited computer course.'),
  r('Medical Laboratory Technologist', [(16, 'allied')], a=(25, 35), s=66, x=1, dom=PB, n='The degree must be in medical laboratory technology.'), r('Medical Laboratory Technician', [(12, 'meddip'), (12, '~allied')], a=(25, 35), s=33, x=1, dom=PB), r('Laboratory scientists and biosafety officers', [(16, 'micro allied'), (16, '~bio biochem')], a=(30, 45), s=8, x=2, dom=PB, n='2 to 4 years by post.'),
  r('Manager Admin and HR', [(16, 'bus ther')], a=(30, 45), s=1, x=7, dom=PB), r('Prosthetist and Orthotist', [(16, '~ther allied')], a=(24, 40), s=18, x=2, dom=PB), r('Physiotherapist or Speech Therapist', [(16, 'ther'), (16, '~sped')], a=(24, 34), s=18, x=2, dom=PB), r('Clinical Psychologist', [(16, 'psy')], a=(24, 34), s=6, x=2, dom=PB),
  r('Nutritionist', [(16, 'home'), (16, '~food')], a=(24, 34), s=6, x=2, dom=PB), r('P&O Technician', [(10, '~meddip'), (12, '~meddip allied')], a=(23, 33), s=18, x=1, dom=PB, n='A two-year prosthetics or orthotics diploma.'), r('Staff Nurse', [(12, 'nurse')], a=(23, 33), s=18, x=1, reg='pnmc', dom=PB)],
 'punjab-agriculture-food-drug-authority': [
  r('Chief Financial Officer', [(16, 'com')], a=(35, 57), s=1, x=10), r('Chief Strategy Officer', [(16, 'bus pubadm econ')], a=(35, 55), s=1, x=10), r('Senior Technical Manager, Medical Devices', [(16, 'bioeng mech'), (16, '~elec engo')], a=(35, 50), s=1, x=5), r('Senior Technical Manager, Vaccines', [(16, 'pharm bio'), (16, '~micro biochem')], a=(35, 50), s=1, x=7),
  r('Senior Technical Manager, Drugs', [(16, 'pharm'), (16, '~chem')], a=(35, 50), s=1, x=7), r('Senior Technical Manager, Agriculture', [(16, 'agri')], a=(35, 50), s=3, x=7), r('Senior Technical Manager, Food', [(16, 'food'), (16, '~chem')], a=(35, 50), s=2, x=7), r('Quality Assurance Manager, Drug Lab', [(18, '~pharm chem micro')], a=(35, 55), s=1, x=7), r('Quality Assurance Manager, Food Lab', [(16, 'food'), (16, '~chem')], a=(35, 55), s=1, x=7)],
 'bank-of-khyber-batch-trainee-officers': [r('Batch Trainee Officer', [(16, 'com bus econ cs', 1), (16, '~', 1)], a=(0, 26), af=(0, 29), n='At least 60% marks or an equal CGPA.')],
 'air-university-2027-01-03': [_au('Visiting Faculty, Psychology', [(18, 'psy')]), _au('Visiting Faculty, Statistics', [(18, 'stat')]), _au('Visiting Faculty, English', [(18, 'eng')]), _au('Lecturer, Mechanical (Solid Mechanics, Thermofluids, Controls)', [(18, 'mech')]), _au('Manager Marketing and Media Affairs', [(16, '~bus media')]), _au('Laboratory Assistant', [(12, '~')]), _au('Registration Assistant', [(14, '~')])],
 'air-university-2027-01-04': [_au('Associate Professor, Cyber Security', [(20, 'cs')])],
 'air-university-2027-01-08': [_au('Finance Manager', [(16, '~com bus')]), _au('Junior Account Officer', [(14, '~com bus')]), _au('SOC, Product and Quality Assurance posts', [(16, '~cs')]), _au('Sales Executive', [(14, '~bus')]), _au('Personal Assistant', [(14, '~')])],
 'air-university-2027-01-11': [_au('Assistant Professor, Business Analytics', [(20, '~bus stat cs')]), _au('Lecturer, Accounting, Finance or Fintech', [(18, 'com'), (18, '~bus')]), _au('Lecturer, Aviation Management', [(18, '~bus')])],
 'air-university-2027-01-12': [_au('Registration or Examination Assistant', [(14, '~')]), _au('Examination Officer', [(16, '~')]), _au('Business Development posts', [(16, '~bus cs')]), _au('Lecturer or Associate Professor, Kharian', [(18, '~')])],
 'air-university-2027-01-13': [_au('Visiting Faculty, Humanities and Education', [(18, '~edu soc eng hist pol isl')])],
 'air-university-2027-01-17': [_au('Associate Professor, Business Administration', [(20, 'bus')])],
 'air-university-2027-01-14': [_au('Carpenter', [(0, '')]), _au('Driver', [(0, '')], lic='ltv')],
}
SINCE = '2027-01-02'   # jobs that closed before this page existed need no rules


def check(jobs):
    ids = {j['id']: j for j in jobs}
    assert not set(RULES) - set(ids), set(RULES) - set(ids)
    miss = [i for i, j in ids.items() if j['close'][:10] >= SINCE and not j.get('confirm') and i not in RULES]
    assert not miss, f'jobrules.py: no eligibility rules for {miss}'
    for i, ps in RULES.items():   # where every post has its seats, they must add up to the job's seats
        if ids[i].get('seats') and all('s' in p for p in ps): assert sum(p['s'] for p in ps) == ids[i]['seats'], (i, sum(p['s'] for p in ps), ids[i]['seats'])
    return len(RULES)


if __name__ == '__main__':
    import govjobs
    print(check(govjobs.all_jobs()), 'jobs with rules ok')
