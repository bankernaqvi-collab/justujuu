"""HEC Law Admission Test (LAT): 2026 recalled questions -> source/data/lat.json

Usage: python3 parse_lat.py <inputs/lat dir> <out lat.json>
Input: bank.docx (owner's "HEC LAT 2026 Recall Bank": five 2026 sittings, each a table of recall cue -> answer).
The bank gives answers only, so the questions and the three wrong options below are written by Justujuu; the script
checks each correct option against the bank's answer. Correct option first; options shuffled with a fixed seed.
"""
import json, os, re, sys, random, hashlib
import docx

INP, OUT = sys.argv[1], sys.argv[2]
d = docx.Document(os.path.join(INP, 'bank.docx'))
SITTINGS = ['15 November 2026', '6 September 2026', '21 June 2026', '12 April 2026', '25 January 2026']
tabs = [t for t in d.tables if len(t.rows) > 5]
assert len(tabs) == 5, len(tabs)
KEY = {}
for s, t in zip(SITTINGS, tabs):
    rows = [[c.text.strip() for c in r.cells] for r in t.rows]
    rows = [r for r in rows if r and r[0].isdigit()]
    KEY[s] = [(r[1], r[-1]) for r in rows]

E, G, P, I, U, M = 'English', 'General Knowledge', 'Pakistan Studies', 'Islamic Studies', 'Urdu', 'Mathematics'
syn = lambda w: f'Choose the word closest in meaning to {w}.'
ant = lambda w: f'Choose the word most nearly opposite in meaning to {w}.'
prep = lambda s: f'Fill in the blank with the correct preposition: {s}'
umean = lambda w: f'لفظ {w} کا ہم معنی منتخب کریں۔'
BANK = {
 '15 November 2026': [
  (E, syn('EXPLICIT'), 'Clear', 'Hidden', 'Vague', 'Implied'),
  (E, syn('RAGE'), 'Anger', 'Calm', 'Joy', 'Fear'),
  (E, syn('BLIZZARD'), 'Snowstorm', 'Drought', 'Heatwave', 'Earthquake'),
  (E, syn('RAGGED'), 'Shabby', 'Smooth', 'Elegant', 'Tidy'),
  (E, syn('ABANDONED'), 'Deserted', 'Occupied', 'Crowded', 'Protected'),
  (E, prep('He is interested ___ law.'), 'In', 'On', 'At', 'For'),
  (E, prep('She is good ___ mathematics.'), 'At', 'In', 'On', 'With'),
  (G, 'What is the capital of Germany?', 'Berlin', 'Munich', 'Frankfurt', 'Hamburg'),
  (G, 'The basic unit of life is the:', 'Cell', 'Tissue', 'Organ', 'Atom'),
  (G, 'The physical parts of a computer are called:', 'Hardware', 'Software', 'Firmware', 'Malware'),
  (G, 'Where is the headquarters of the International Monetary Fund (IMF)?', 'Washington, DC', 'New York', 'Geneva', 'Paris'),
  (G, 'The Taka is the currency of:', 'Bangladesh', 'Nepal', 'Sri Lanka', 'Myanmar'),
  (G, 'How many permanent members does the UN Security Council have?', '5', '10', '15', '7'),
  (G, 'How many member states does the United Nations have?', '193', '190', '195', '185'),
  (G, 'Citrus fruits are a rich source of vitamin:', 'C', 'A', 'D', 'K'),
  (G, 'Pure gold is:', '24 karat', '18 karat', '22 karat', '20 karat'),
  (P, "Pakistan's highest military award is the:", 'Nishan-e-Haider', 'Hilal-e-Jurat', 'Sitara-e-Jurat', 'Tamgha-e-Jurat'),
  (P, 'The tomb of Emperor Jahangir is in:', 'Lahore', 'Delhi', 'Agra', 'Multan'),
  (P, 'The highest plateau in Pakistan is:', 'Deosai', 'Pothohar', 'Thal', 'Kharan'),
  (P, 'The Objectives Resolution (1949) was moved by:', 'Liaquat Ali Khan', 'Quaid-e-Azam Muhammad Ali Jinnah', 'Khawaja Nazimuddin', 'Sardar Abdur Rab Nishtar'),
  (P, "Pakistan's bicameral parliament (Senate and National Assembly) was introduced by the:", '1973 Constitution', '1956 Constitution', '1962 Constitution', 'Objectives Resolution'),
  (P, 'The term of a member of the Senate of Pakistan is:', '6 years', '5 years', '4 years', '3 years'),
  (I, 'The compilation of the Holy Quran in the time of Hazrat Abu Bakr was supervised by:', 'Zaid bin Thabit', 'Abdullah bin Masud', 'Ubayy bin Kab', 'Ali bin Abi Talib'),
  (I, 'Yaum al-Nahr (the Day of Sacrifice) falls on:', '10 Dhul Hijjah', '9 Dhul Hijjah', '8 Dhul Hijjah', '1 Shawwal'),
  (U, umean('شجاعت'), 'بہادری', 'بزدلی', 'سخاوت', 'دیانت'),
  (U, 'لفظ مندوبین کا مطلب کیا ہے؟', 'نمائندے', 'مہمان', 'ملازمین', 'طلبہ'),
  (M, 'What is 10% of 750?', '75', '7.5', '750', '70'),
  (M, 'If 30% of a number is 45, what is 90% of it?', '135', '150', '120', '90'),
  (M, 'An item costs Rs 750 and is sold at a 10% profit. What is its selling price?', 'Rs 825', 'Rs 800', 'Rs 775', 'Rs 850'),
  (M, 'A train running at 75 km per hour passes a pole in 6 seconds. How long is the train?', '125 m', '150 m', '100 m', '450 m'),
 ],
 '6 September 2026': [
  (E, prep('I am tired ___ waiting.'), 'Of', 'From', 'With', 'By'),
  (E, prep('He appealed ___ the authority for help.'), 'To', 'For', 'At', 'With'),
  (E, prep('Do not hesitate to ask ___ help.'), 'For', 'To', 'Of', 'With'),
  (E, ant('PROLONG'), 'Shorten', 'Extend', 'Lengthen', 'Continue'),
  (E, 'One who thinks himself socially superior and looks down on others is a:', 'Snob', 'Bigot', 'Miser', 'Pedant'),
  (G, 'What is the capital of Russia?', 'Moscow', 'St Petersburg', 'Kyiv', 'Minsk'),
  (G, 'The currency of the United Kingdom is the:', 'Pound sterling', 'Euro', 'Dollar', 'Franc'),
  (G, 'The headquarters of the United Nations is in:', 'New York', 'Geneva', 'Washington, DC', 'The Hague'),
  (G, 'The largest continent is:', 'Asia', 'Africa', 'North America', 'Europe'),
  (P, 'The first woman Speaker of the National Assembly of Pakistan was:', 'Fehmida Mirza', 'Benazir Bhutto', 'Hina Rabbani Khar', 'Sherry Rehman'),
  (P, 'Under the Indus Waters Treaty, the western rivers given to Pakistan are:', 'Indus, Jhelum, Chenab', 'Ravi, Beas, Sutlej', 'Indus, Ravi, Sutlej', 'Jhelum, Ravi, Beas'),
  (P, 'The Indus Waters Treaty was signed in:', '1960', '1948', '1965', '1972'),
  (P, 'The Ghazi-Barotha project is mainly for:', 'Hydroelectricity', 'Irrigation only', 'Flood control', 'Drinking water'),
  (P, 'The Muslim Family Laws Ordinance (1961) was issued under President:', 'Ayub Khan', 'Iskander Mirza', 'Yahya Khan', 'Zia-ul-Haq'),
  (P, 'Heer Ranjha was written by:', 'Waris Shah', 'Bulleh Shah', 'Sultan Bahu', 'Shah Hussain'),
  (I, 'At the conquest of Makkah, the keys of the Kaaba were returned to:', 'Usman bin Talha', 'Abbas bin Abdul Muttalib', 'Abu Sufyan', 'Bilal bin Rabah'),
  (I, 'The father of Prophet Yusuf (AS) was:', 'Prophet Yaqub (AS)', 'Prophet Ishaq (AS)', 'Prophet Ibrahim (AS)', 'Prophet Ismail (AS)'),
  (I, 'Iblees refused to prostrate before:', 'Prophet Adam (AS)', 'Prophet Nuh (AS)', 'Prophet Ibrahim (AS)', 'Prophet Musa (AS)'),
  (I, 'The name of Allah "Al-Baqi" means:', 'The Everlasting', 'The All-Seeing', 'The Most Merciful', 'The Provider'),
  (I, 'The name of Allah "Al-Ghani" means:', 'The Self-sufficient', 'The Most Generous', 'The All-Knowing', 'The Judge'),
 ],
 '21 June 2026': [
  (E, ant('LOQUACIOUS'), 'Taciturn', 'Talkative', 'Garrulous', 'Verbose'),
  (E, ant('HUMID'), 'Dry', 'Moist', 'Damp', 'Wet'),
  (E, prep('We must cooperate ___ each other.'), 'With', 'To', 'For', 'By'),
  (E, prep('I believe ___ hard work.'), 'In', 'On', 'At', 'For'),
  (E, prep('She smiled ___ the child.'), 'At', 'On', 'With', 'For'),
  (E, prep('Water turns ___ ice when it freezes.'), 'Into', 'In', 'Onto', 'Over'),
  (G, 'Which continent is the largest by area?', 'Asia', 'Africa', 'Antarctica', 'South America'),
  (G, 'Who is known as the father of algebra?', 'Al-Khwarizmi', 'Al-Biruni', 'Ibn Sina', 'Euclid'),
  (G, 'How many pairs of ribs does a human being have?', '12 pairs', '10 pairs', '14 pairs', '24 pairs'),
  (G, 'The SAARC Secretariat is in:', 'Kathmandu', 'Dhaka', 'Islamabad', 'New Delhi'),
  (G, 'The colours of the flag of Bangladesh are:', 'Green and red', 'Green and white', 'Red and white', 'Green and yellow'),
  (G, 'The currency of Türkiye is the:', 'Lira', 'Dinar', 'Riyal', 'Euro'),
  (P, "Pakistan's southern boundary is formed by the:", 'Arabian Sea', 'Bay of Bengal', 'Persian Gulf', 'Red Sea'),
  (P, "In the 1965 presidential election, Ayub Khan's main challenger was:", 'Fatima Jinnah', 'Zulfikar Ali Bhutto', 'Huseyn Shaheed Suhrawardy', 'Khawaja Nazimuddin'),
  (P, 'The largest earth-filled dam in Pakistan is:', 'Tarbela', 'Mangla', 'Warsak', 'Diamer-Bhasha'),
  (P, 'The border between Pakistan and Afghanistan is called the:', 'Durand Line', 'Radcliffe Line', 'McMahon Line', 'Line of Control'),
  (P, 'The Lucknow Pact (1916) was signed between the:', 'Muslim League and Congress', 'Muslim League and the British Government', 'Congress and the British Government', 'Muslim League and the Unionist Party'),
  (I, 'The compiled copy of the Holy Quran from the time of Hazrat Abu Bakr was later kept by:', 'Hafsa bint Umar', 'Aisha bint Abi Bakr', 'Fatima bint Muhammad', 'Umm Salama'),
  (U, umean('مستعد'), 'تیار', 'سست', 'پریشان', 'ناراض'),
  (U, umean('ستائش'), 'تعریف', 'تنقید', 'شکایت', 'سفارش'),
  (M, 'If (x + 3)/2 = 2, what is 3x² + 27/x²?', '30', '27', '12', '36'),
  (M, 'What is the LCM of 32 and 40?', '160', '80', '320', '8'),
  (M, 'What is the area of a rectangle 4 cm long and 3 cm wide?', '12 cm²', '7 cm²', '14 cm²', '24 cm²'),
  (M, 'What is the median of 1, 2, 3, 4, 5, 6, 2, 1, 7?', '3', '4', '3.5', '2'),
 ],
 '12 April 2026': [
  (E, prep('Keep away ___ the fire.'), 'From', 'Of', 'Off', 'With'),
  (E, prep('Try to get rid ___ bad habits.'), 'Of', 'From', 'Off', 'With'),
  (E, prep('He trembled ___ anger.'), 'With', 'From', 'By', 'In'),
  (E, syn('VIGILANT'), 'Alert', 'Careless', 'Sleepy', 'Lazy'),
  (E, syn('MARVELOUS'), 'Wonderful', 'Ordinary', 'Terrible', 'Dull'),
  (E, syn('REMOTE'), 'Distant', 'Near', 'Central', 'Crowded'),
  (E, syn('CONFIDENTIAL'), 'Secret', 'Public', 'Open', 'Known'),
  (E, syn('SAGACITY'), 'Wisdom', 'Foolishness', 'Courage', 'Anger'),
  (E, ant('RIGID'), 'Flexible', 'Stiff', 'Firm', 'Strict'),
  (G, 'The tallest animal is the:', 'Giraffe', 'Elephant', 'Camel', 'Ostrich'),
  (G, 'The largest animal on earth is the:', 'Blue whale', 'African elephant', 'Whale shark', 'Giraffe'),
  (G, 'The currency of Germany is the:', 'Euro', 'Franc', 'Pound', 'Krone'),
  (G, 'What is the capital of Türkiye?', 'Ankara', 'Istanbul', 'Izmir', 'Konya'),
  (G, 'The Pyramids of Giza are in:', 'Egypt', 'Iraq', 'Iran', 'Jordan'),
  (G, 'The second-largest ocean is the:', 'Atlantic', 'Indian', 'Pacific', 'Arctic'),
  (P, 'Hingol National Park is in:', 'Balochistan', 'Sindh', 'Khyber Pakhtunkhwa', 'Punjab'),
  (P, 'Haleji and Manchar lakes are in:', 'Sindh', 'Punjab', 'Balochistan', 'Khyber Pakhtunkhwa'),
  (P, 'Article 25-A of the Constitution guarantees free and compulsory education to children aged:', '5–16 years', '5–10 years', '6–14 years', '4–18 years'),
  (I, 'The Injeel was revealed to:', 'Prophet Isa (AS)', 'Prophet Musa (AS)', 'Prophet Dawood (AS)', 'Prophet Ibrahim (AS)'),
  (I, 'Hazrat Ayesha and Hazrat Asma (RA) were:', 'Sisters', 'Cousins', 'Mother and daughter', 'Aunt and niece'),
  (U, umean('ودیعت'), 'امانت', 'قرض', 'تحفہ', 'خیانت'),
  (U, umean('آزار'), 'تکلیف', 'آرام', 'خوشی', 'آزادی'),
  (U, umean('نقاہت'), 'کمزوری', 'طاقت', 'صحت', 'ذہانت'),
  (U, 'لفظ استہزاء کا مطلب کیا ہے؟', 'مذاق اڑانا', 'تعریف کرنا', 'مدد کرنا', 'دعا کرنا'),
  (U, umean('ڈھارس'), 'تسلی', 'خوف', 'غصہ', 'مایوسی'),
 ],
 '25 January 2026': [
  (E, ant('DARK'), 'Light', 'Black', 'Dim', 'Gloomy'),
  (E, ant('DIFFICULT'), 'Easy', 'Hard', 'Tough', 'Complex'),
  (E, ant('ARRIVAL'), 'Departure', 'Coming', 'Entry', 'Approach'),
  (E, ant('STRONG'), 'Weak', 'Powerful', 'Sturdy', 'Mighty'),
  (E, ant('BEGIN'), 'End', 'Start', 'Commence', 'Open'),
  (E, 'Choose the correct spelling:', 'Accommodation', 'Accomodation', 'Acommodation', 'Accommadation'),
  (E, 'Choose the correct spelling:', 'Government', 'Goverment', 'Governmant', 'Govermant'),
  (E, prep('They all laughed ___ the joke.'), 'At', 'On', 'In', 'To'),
  (G, 'Who is known as the father of computers?', 'Charles Babbage', 'Alan Turing', 'Bill Gates', 'Blaise Pascal'),
  (G, 'The currency of Russia is the:', 'Ruble', 'Rupee', 'Lira', 'Yen'),
  (G, 'Lisbon is the capital of:', 'Portugal', 'Spain', 'Italy', 'Greece'),
  (G, 'In which year did Pakistan win the ODI Cricket World Cup?', '1992', '1987', '1996', '1999'),
  (G, 'Jansher Khan is famous in which sport?', 'Squash', 'Hockey', 'Cricket', 'Snooker'),
  (G, 'Which country is called the Land of the Rising Sun?', 'Japan', 'China', 'Korea', 'Thailand'),
  (G, 'Which planet is called the Red Planet?', 'Mars', 'Venus', 'Jupiter', 'Mercury'),
  (G, 'The smallest ocean is the:', 'Arctic', 'Indian', 'Southern', 'Atlantic'),
  (P, 'The largest dam in Pakistan is:', 'Tarbela', 'Mangla', 'Warsak', 'Rawal'),
  (P, 'The longest river in Pakistan is the:', 'Indus', 'Jhelum', 'Chenab', 'Ravi'),
  (I, 'Tawheed means:', 'Oneness of Allah', 'Prophethood', 'The Day of Judgement', 'Belief in angels'),
  (I, 'The father of Prophet Suleman (AS) was:', 'Prophet Dawood (AS)', 'Prophet Yaqub (AS)', 'Prophet Musa (AS)', 'Prophet Zakariya (AS)'),
  (I, 'Which Surah is known as the Surah of Tawheed?', 'Al-Ikhlas', 'Al-Kawthar', 'Al-Asr', 'Al-Feel'),
  (I, 'The name of Allah "Al-Basir" means:', 'The All-Seeing', 'The All-Hearing', 'The All-Knowing', 'The Creator'),
  (I, 'The literal meaning of Zakat is:', 'Purification', 'Prayer', 'Fasting', 'Pilgrimage'),
  (I, 'How many types of Hajj are there?', 'Three', 'Two', 'Four', 'Five'),
 ],
}
norm = lambda s: re.sub(r'[\s.]+', ' ', s.lower()).strip()
AREAS = [E, G, P, I, U, M]
out = {a: [] for a in AREAS}
for s in SITTINGS:
    assert len(BANK[s]) == len(KEY[s]), (s, len(BANK[s]), len(KEY[s]))
    for k, ((area, q, right, *wrong), (cue, ans)) in enumerate(zip(BANK[s], KEY[s]), 1):
        assert norm(ans) in norm(right), (s, k, cue, ans, right)
        assert len({right, *wrong}) == 4, (s, k)
        o = [right] + wrong
        r = random.Random(int(hashlib.md5((q + right + s).encode()).hexdigest()[:8], 16)); idx = [0, 1, 2, 3]; r.shuffle(idx)
        out[area].append({'q': q, 'o': [o[i] for i in idx], 'a': idx.index(0), 'src': f'LAT {s} (recalled)'})
essay_topics = []
for p in d.paragraphs:
    m = re.match(r'Reported written topics:\s*(.+)', p.text.strip())
    if m: essay_topics = [x.strip().rstrip('.') for x in re.split(r',\s*(?:and\s+)?|\s+and\s+', m.group(1)) if x.strip()]
json.dump({'areas': [{'area': a, 'qs': out[a]} for a in AREAS], 'sittings': SITTINGS, 'essay_topics': essay_topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
print({a: len(v) for a, v in out.items()}, 'total', sum(len(v) for v in out.values()), '| essay topics:', essay_topics)
