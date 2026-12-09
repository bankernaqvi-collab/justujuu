"""Owner's Pre-Partition History material (Dec 2026) -> source/data/prepartition.json

inputs/prepartition/notes.pdf  : owner's notes (144 pages, Word export), converted to HTML by layout:
                                 chapter titles (36 pt) -> h2, 27/20 pt bold -> h3, bold lines -> h4, bullets -> lists.
inputs/prepartition/mcqs.docx  : 400 explained MCQs in nine sections (question, A-D options, "Answer X. explanation").

Run: pdftohtml -xml -i -q source/inputs/prepartition/notes.pdf /tmp/pp_notes && python3 source/scripts/parse_prepartition.py
"""
import re, json, html, os, sys, subprocess, collections
import docx

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
INP = os.path.join(ROOT, 'inputs', 'prepartition')
OUT = os.path.join(ROOT, 'data', 'prepartition.json')
SUBJECT = 'Pre-Partition History'

# doc section -> site topic name
TOPICS = [
    ('Ideology and Muslim political thought', 'Ideology of Pakistan and Muslim Political Thought'),
    ('Early Muslim rule', 'Early Muslim Rule: Arabs in Sindh, Ghaznavids and Ghurids'),
    ('Delhi Sultanate', 'The Delhi Sultanate (1206–1526)'),
    ('Mughals and regional powers', 'The Mughal Empire and Regional Powers'),
    ('Companies, conquest and colonial administration', 'European Companies, the War of 1857 and Colonial Rule'),
    ('Education, language and organised politics', 'Aligarh, Hindi-Urdu Controversy and the Muslim League (1857–1909)'),
    ('Constitutional reform and mass politics', 'Constitutional Reforms and Mass Politics (1909–1939)'),
    ('The Pakistan demand and the transfer of power', 'The Pakistan Demand and the Transfer of Power (1940–1947)'),
    ('Chronology review', 'Chronology Review: What Came First?'),
]
# notes chapter title (start) -> topic index; past-paper answers go to the topic they belong to
CHAP = [('Ideology', 0), ('Arab Rule', 1), ('Mahmud of Ghazni', 1), ('Muhammad Ghori', 1), ('The Delhi Sultanate', 2), ('The Khilji', 2), ('The Tughlaq', 2),
        ('The Sayyid', 2), ('The Lodhi', 2), ('The Mughal Empire', 3), ('Rise of European Companies', 4), ('Company Rule', 4), ('War of Independence', 4),
        ('Government of India Act 1858', 4), ('Major Events in India', 4), ('Aligarh Movement', 5), ('Hindi-Urdu', 5), ('Indian Councils Act', 5),
        ('Partition of Bengal', 5), ('Shimla Deputation', 5), ('Formation of All India Muslim League', 5), ('Government of India Act, 1909', 5),
        ('Lucknow Pact', 6), ('Montagu-Chelmsford', 6), ('The Khilafat Movement', 6), ('Nehru Report', 6), ('Fourteen Points', 6),
        ('Allama Iqbal’s Presidential Address', 6), ('The Congress Ministries', 6), ('The Lahore Resolution', 7), ('Cripps Mission', 7),
        ('Shimla Conference', 7), ('The Cabinet Mission', 7), ('Partition Process', 7), ('RedCliffe Award', 7),
        ('PAST PAPERS', None)]
ESSAYS = [('Iqbal', 0), ('3rd June Plan', 7), ('Muslim Separate identity', 0), ('charismatic leadership', 7), ('Congress Ministries', 6)]
# obvious slips in the owner's headings (dates checked: Simla Conference June-July 1945; Congress ministries 1937-39)
HEAD_FIX = {'Shimla Conference 1946': 'Simla Conference 1945', 'RedCliffe Award': 'Radcliffe Award', 'Shimla Deputation': 'Simla Deputation (1906)',
            'Congress Ministries of 1973': 'Congress Ministries of 1937', 'June Paln': 'June Plan', 'Mohammad All Jinnah': 'Mohammad Ali Jinnah',
            'itpaved': 'it paved', 'Jinnah. the leader': 'Jinnah, the leader', 'Rowlett Act': 'Rowlatt Act'}

# stems written against "the notes" are reworded so they stand alone in mocks (Justujuu, Dec 2026)
QFIX = {
 'What lesson do the notes draw from the later separation of East Pakistan?': {'q': 'What lesson about national ideology is often drawn from the separation of East Pakistan in 1971?',
   'ex': 'The events of 1971 are often used as a later test of the link between shared beliefs, regional grievances and democratic inclusion: a common faith did not hold the state together without political justice.'},
 'Which year marks the colonial Age of Consent Act discussed in the notes?': {'q': 'In which year was the Age of Consent Act passed in British India?'},
 'Which conclusion is most consistent with the Urdu writers listed in the notes?': {'q': 'The many Hindu and Sikh writers of Urdu, such as Premchand and Firaq Gorakhpuri, support which conclusion?'},
 'According to the notes, how many Muslim representatives comprised the Simla Deputation?': {'q': 'How many Muslim representatives are usually counted in the Simla Deputation of 1906?'},
 'Which slogan expressed the League’s response to Quit India in the notes?': {'q': 'Which slogan expressed the Muslim League’s response to the Quit India movement of 1942?',
   'o': ['Back to the Vedas', 'Do or die', 'Swaraj is my birthright', 'Divide and Quit'],
   'ex': 'Jinnah answered Gandhi’s “Quit India” with “Divide and Quit”: the British should settle partition before leaving, so that power did not pass to a single Congress-led centre. “Do or die” was Gandhi’s own call.'},
}
EXFIX = [('The notes describe ships from Ceylon', 'The traditional account describes ships from Ceylon'), (' discussed in the notes', '')]
# slips in the owner's notes corrected (fact-check, 9 Dec 2026): dates, names, spellings, a few doubtful quotations turned into paraphrase
BODY_FIX = {
 # topic 0: ideology
 'TThough': 'Though',
 'Jinnah himself admitted:': 'Jinnah later acknowledged the debt: in his foreword to Iqbal’s letters to him (published 1942) he wrote that Iqbal’s views were substantially in line with his own and had led him to the same conclusions.',
 '“Iqbal was the first to give the idea of a separate Muslim State in India. He was the originator of Pakistan.”his was the first formal demand for a separate Muslim political entity.”':
     'The Allahabad Address was the first proposal of a consolidated Muslim state in the north-west made from the presidential platform of the Muslim League.',
 'appears to me to be the final destiny of the Muslims, at least of North-West India.': 'appears to me to be the final destiny of the Muslims, at least of North-West India.”',
 'Lahore Session, 23 March 1940': 'Lahore Session: presidential address, 22 March 1940',
 'Address to the Muslim League, 1946': 'Message to the Frontier Muslim Students Federation, 18 June 1945',
 'Speech at Aligarh University, 1944': 'Letter to Gandhi, 17 September 1944',
 # topic 1: Arabs, Ghaznavids, Ghurids, Delhi Sultanate overview
 'through the Persian Gulf and Mediterranean.': 'through the Persian Gulf and the Arabian Sea.',
 'later secured Hyderabad, Sehwan Sharif,': 'later secured Nirun (near present-day Hyderabad), Sehwan,',
 'from Ray and Samarkand to the Yamuna River': 'from Ray in Iran to the Punjab, with raids as far as the Yamuna and the Ganges',
 'One of his generals reflected on his governance philosophy:': 'The chronicler Minhaj-us-Siraj (Tabaqat-i-Nasiri) reports him as saying:',
 '1144–1206 AD; ruled Ghor from 1173; Indian conquests 1175–daily Timeline':
     'Muhammad Ghori (about 1144–1206) ruled Ghazni from 1173 while his elder brother Ghiyas-ud-Din ruled Ghor. His Indian campaigns ran from 1175 to 1206: Multan and Uch, the Punjab, Tarain (1191 and 1192), Chandawar (1194) and, through his generals, Bihar and Bengal.',
 'expanded till 1206 Key Multan, Uch, Punjab, Tarain (1191–92), Chandawar (1194), Bengal Campaigns expansion Administration Delegated Indian rule to slave generals (notably Aibak), no direct centralization Death Assassinated at Dhamiak near Jhelum in 1206 Legacy Catalyst for Delhi Sultanate and sustained Muslim rule in South Asia':
     'He left the government of his Indian lands to slave generals, above all Aibak, without building a central administration. He was assassinated at Dhamiak near Jhelum in 1206, and his conquests became the base of the Delhi Sultanate.',
 'Historian K.A. Nizami observes:': 'Historians such as K.A. Nizami stress that the Sultanate brought a new political pattern to India: centralised rule under a monarch.',
 '“The Delhi Sultanate infused a new political pattern into India, centralization under monarchy.”': '',
 'Historian R.C. Majumdar remarks:': 'Historians also see it as a cultural turning point, not only a political regime.',
 '“The Delhi Sultanate was not merely a political regime, but also a cultural revolution in India.”': '',
 'Introduction of new crops (e.g., sugarcane, cotton).': 'Wider use of the Persian wheel (rahat) for irrigation and growth of cash crops.',
 # topic 2: Khilji to Lodhi
 'the largest under any Delhi Sultan before the Mughals.': 'one of the largest under any Delhi Sultan (it was widest under Muhammad bin Tughlaq).',
 'Tried to conquer Khurasan (Iran), Transoxiana, and China but failed due to over-stretched resources.':
     'Planned an expedition to Khurasan (later given up) and sent a disastrous expedition into the Qarachil (Kumaon) hills; both drained his resources.',
 'Nephew of Muhammad bin Tughlaq.': 'Cousin of Muhammad bin Tughlaq.',
 'In 1526, Afghan nobles invited Babur, the ruler of Kabul, to invade India.':
     'Daulat Khan Lodhi, governor of the Punjab, and other discontented nobles had invited Babur, the ruler of Kabul, to invade India; he came in force in 1526.',
 # topic 4: companies to 1900
 'where Mughal authority collapsed further, leaving': 'where he crushed the Marathas; neither they nor the weakened Mughals could fill the gap, leaving',
 'cartridge controversy in 1856': 'cartridge controversy of early 1857',
 'Bahadur Shah Zafar II': 'Bahadur Shah II (Zafar)',
 'The Act abolished the East India Company, ending its dual role as a trading and governing body.':
     'The Act ended the East India Company’s rule in India (the Company itself was wound up in 1874).',
 'nearly 28,000 miles': 'nearly 25,000 miles',
 # topic 5: Aligarh to 1909
 'Twenty years after his death AligarhCollege was made a University in 1920.': 'In 1920, twenty-two years after his death, the college became Aligarh Muslim University.',
 'AligarhCollege': 'Aligarh College',
 'MuhammadanAngloOrientalHigh School': 'Muhammadan Anglo-Oriental High School',
 'shifted the Society of Scientific Knowledge to Aligarh': 'shifted the Scientific Society, founded at Ghazipur in 1864, to Aligarh',
 'in his magazine “Causes of Indian Revolt”': 'in his pamphlet “Asbab-e-Baghawat-e-Hind” (The Causes of the Indian Revolt, 1859)',
 'He established Urdu Defence Society and defended Urdu language.': 'He defended Urdu all his life, and his followers formed the Urdu Defence Association in 1900.',
 'William Meore': 'William Muir',
 'This demand was supported by organizations like the Nagari Pracharini Sabha.': 'The demand was later taken up by bodies such as the Nagari Pracharini Sabha (founded 1893).',
 ' mple of how language can influence national politics and identity formation.': '',
 'named as Western Bengal and Eastern Bengal. The new province of Eastern Bengal consisted of': 'named Bengal and Eastern Bengal and Assam. The new province of Eastern Bengal and Assam consisted of',
 'Hindu Majority an that the intersts of both the nations runs counter': 'Hindu majority and that the interests of the two nations ran counter',
 'Demolition of the mosque in Kawnpur (1913)': 'demolition of part of a mosque in Kanpur (Cawnpore) in 1913',
 'Government of India Act, 1909': 'Indian Councils Act, 1909',
 'Separate Electorate was accepted for minorities.': 'Separate electorates were accepted for Muslims.',
 'The membership of the provinces of Bengal, U.P., Bihar, Bombay, Madras and Orissa was fixed at 50 members whereas the membership of the provinces of Punjab, Burma, and Assam was fixed at 30 members.':
     'The larger provinces (Bengal, the United Provinces, Bombay, Madras, and Eastern Bengal and Assam) could have up to 50 additional members, and the Punjab and Burma up to 30.',
 'Lt. Governors were appointed in Bengal, Bombay and Madras. These provinces were given right to form their own Councils.':
     'Bengal, Bombay and Madras already had executive councils; the Act allowed them to be set up in provinces under Lieutenant-Governors as well.',
 # topic 6: 1909-39
 'Mahasbaha': 'Mahasabha',
 'Sir Muhammad Shaft’s': 'Sir Muhammad Shafi’s',
 'Secretary of State Montague': 'Secretary of State Montagu',
 '145 members (105 elected, 40 nominated)': '145 members (104 elected, 41 nominated)',
 'Three-Year Review': 'Ten-Year Review',
 'In 1940, by killing Governor Punjab, Sir Michaal O’ Dayer, ‘Ram Muhammad Singh Azad’ got revenge of the Indian massacre.':
     'In March 1940, in London, Udham Singh, who called himself ‘Ram Mohammad Singh Azad’, shot dead Sir Michael O’Dwyer, Lieutenant-Governor of the Punjab at the time of the massacre.',
 'Darul Harab': 'Dar-ul-Harb',
 'near Kalicut': 'near Calicut',
 'Chorachori Incident': 'Chauri Chaura incident',
 '21 policemen were killed': '22 policemen were killed',
 'In 1922 Attaturk emerged as a national leader and restricted powers of Sultan. Next he was appointed Chief of the state by Grand National Assembly.':
     'In November 1922 the Grand National Assembly, led by Atatürk, abolished the Sultanate; in October 1923 Turkey became a republic with Atatürk as President.',
 'Attaturk': 'Atatürk',
 'the last Caliph Sultan Abdul Majeed was banished': 'the last Caliph, Abdul Majid II, was banished',
 'Shuddi and Sanghtan': 'Shuddhi and Sangathan',
 'Lord Brikenhead': 'Lord Birkenhead',
 'appointed a 10-member committee in May 1928': 'appointed a committee in May 1928',
 'the Hind Mahasabha': 'the Hindu Mahasabha',
 'Canarese-speakingProvince': 'Canarese-speaking province',
 'Hindi should be the official language of India.': 'Hindustani, written in either the Devanagari or the Urdu script, should be the language of India, with English also allowed.',
 'concurrence of the State’s contribution of the Indian Federation': 'concurrence of the States constituting the Indian Federation',
 'won 704 out of 1585 general seats': 'won 707 of the 1,585 provincial seats',
 'Widdia Mander': 'Vidya Mandir',
 'It was introduced in all educational institutions. ': '',
 'Dr. Zakir Hussain, a Congress Muslim, was the author of this scheme.':
     'It was introduced in the Central Provinces by the education minister, Pandit Ravi Shankar Shukla. Dr. Zakir Hussain, a Muslim educationist close to the Congress, had chaired the committee that drew up the Wardha Scheme.',
 'set up a committee under Abdur Rahman Shahabuddin, known as the Sharif Committee': 'set up a committee under S. M. Sharif, known as the Sharif Committee',
 'secured less than 40% of the seats, winning around 750 out of 1,771 in 8 provinces, predominantly in areas with a Hindu majority':
     'won 707 of the 1,585 provincial seats (about 45 per cent), mostly in Hindu-majority areas',
 "securing only 106 out of 491 Muslim-designated seats, with Congress taking 26 of these": 'winning only about 106 of the 482 seats reserved for Muslims, while the Congress won just 26 of the 58 Muslim seats it contested',
 'Sir Muhammad Sadulla of the Assam Valley Muslim Party was invited by the Governor to establish the ministry, and Congress joined this ruling coalition.':
     'Sir Muhammad Saadulla of the Assam Valley Muslim Party was invited by the Governor to form the ministry; the Congress stayed in opposition until September 1938, when it formed a coalition ministry under Gopinath Bordoloi.',
 'demanded complete control over defence before offering support': 'demanded a statement of Britain’s war aims and a promise of independence before offering support',
 'As Jinnah remarked, “The Congress rule has demonstrated once for all that Hindus and Muslims are two nations.”': 'For Jinnah, Congress rule had shown that Hindus and Muslims were two nations.',
 # topic 7: 1940-47
 'The Cripps Mission could not hold talks with the Indian leaders and left after a fortnight. The Cripps Mission, however, submitted its own suggestions to the Government in April 1942 for constitutional reforms.':
     'Its proposals (the Draft Declaration) were made public on 30 March 1942. Cripps held talks with Indian leaders for about three weeks, but no major party accepted the offer and he left India on 12 April 1942.',
 'Labour Party came to power in Britain and decided to transfer power to Indians at the earliest. ': 'With the war in Europe over (May 1945), Britain wanted a settlement in India. ',
 'It proposed inclusion of Indians in all departments except defence and foreign affairs which were to remain under British control for the time being.':
     'All its members except the Viceroy and the Commander-in-Chief were to be Indians, so only defence stayed in British hands; external affairs would go to an Indian member.',
 'mission of three Cabinet members of India': 'mission of three Cabinet members to India',
 'Lord Pathick Lawrence': 'Lord Pethick-Lawrence',
 'On May 1946,': 'On 16 May 1946,',
 'Referendum was held to join East Bengal for joining Pakistan.': 'A referendum in Sylhet district of Assam voted to join East Bengal, and so Pakistan.',
 'Referendum decided in favour of Pakistan while Dr. Khan’s govt. boycotted it after it became clear that it would lose.':
     'The referendum went in favour of Pakistan; Dr. Khan Sahib’s government and the Khudai Khidmatgars boycotted it, asking for a third choice of an independent Pakhtunistan.',
 '1st meeting of the Constituent Assembly was held on August 11, 1947 and the ceremonies on August 14.':
     'The Constituent Assembly of Pakistan first met on 10 August 1947 and elected Jinnah its President on 11 August, when he gave his famous address; the transfer ceremonies were held on 14 August.',
 'Redcliffe arrived in India on July,8 1947': 'Radcliffe arrived in India on 8 July 1947',
 'Lord Redcliffe, as the Chairman': 'Radcliffe, as the Chairman',
 'Redcliffe': 'Radcliffe',
 'Mukherjee on behalf on India': 'Mukherjea on behalf of India',
 'In Jullundur district the Muslim majority areas of Zira and Ferozpur in the Ferozepur district, were also given to India.': 'The Muslim-majority tehsils of Ferozepur and Zira in Ferozepur district were also given to India.',
 'Mountbatten had entered into a secret agreement with the Congress leaders to get Calcutta for India.': 'Muslim League leaders alleged that Mountbatten had a secret understanding with the Congress leaders over Calcutta.',
 'with each part holding a referendum to decide whether to join India or Pakistan': 'with the members of each part of the provincial assembly voting on whether to divide the province',
 'This decision was to be made through referendums in the provinces of Bengal and Punjab to ascertain the wishes of their people.':
     'This was decided by the members of the two provincial assemblies, sitting in two parts; referendums were held only in the NWFP and in Sylhet.',
 'Referendums in Bengal and Punjab:': 'Votes in the Bengal and Punjab Assemblies:',
 'officially known as the Indian Independence Act of 1947': 'given legal force by the Indian Independence Act of 1947',
 'which later became Pakistan (The Sole Spokesman by Ayesha Jalal).': 'which later became Pakistan.',
 'Historical Documents by Safdar Mahmood': 'Historical Documents by G. Allana',
 'demanded ‘Divide India and go’': 'answered with ‘Divide and Quit’',
 # earlier fixes
 'In the beginning of 1946, political tension': 'By the middle of 1945, political tension',
 'Jinnah opposed and left the Congress on 13th April 1923, because': 'Jinnah opposed it and soon left the Congress, because',
 'Introducton': 'Introduction',
}
# stray items in the owner's notes left out (exact text)
DROP_ITEMS = {'7.'}
USED = set()

def fix(s):
    for a, b in BODY_FIX.items():
        if a in s: USED.add(a); s = s.replace(a, b)
    for a, b in HEAD_FIX.items():
        if a in s: USED.add(a); s = s.replace(a, b)
    return s

# ---------------- notes ----------------
def notes_blocks(xmlpath):
    x = open(xmlpath, encoding='utf-8').read()
    sizes = {m.group(1): int(m.group(2)) for m in re.finditer(r'<fontspec id="(\d+)" size="(\d+)"', x)}
    fams = {m.group(1): m.group(2) for m in re.finditer(r'<fontspec id="(\d+)" size="\d+" family="([^"]+)"', x)}
    blocks = []   # (kind, html, page)
    for pg in re.split(r'(?=<page number=)', x)[1:]:
        pno = int(re.match(r'<page number="(\d+)"', pg).group(1))
        segs = []
        for m in re.finditer(r'<text top="(\d+)" left="(\d+)" width="(\d+)" height="(\d+)" font="(\d+)">(.*?)</text>', pg):
            top, left, w, h, f, t = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5), m.group(6)
            if top < 70 or top > 1150: continue                       # running header / page number
            segs.append([top, left, f, t, w])
        # group into lines (same top within 5 px)
        lines = []
        for s in sorted(segs, key=lambda s: (s[0], s[1])):
            if lines and abs(lines[-1]['top'] - s[0]) <= 5: lines[-1]['segs'].append(s)
            else: lines.append({'top': s[0], 'segs': [s]})
        for ln in lines:
            ss = sorted(ln['segs'], key=lambda s: s[1])
            texts = [s for s in ss if re.sub(r'<[^>]+>', '', s[3]).strip()]
            if not texts: continue
            first = re.sub(r'<[^>]+>', '', texts[0][3]).strip()
            bullet = first in ('•', '·', '', '', '▪', 'o', '➢', '', '-', '–') and len(texts) > 1 or bool(re.match(r'^[•·▪]\s', first))
            if bullet and first in ('•', '·', '', '', '▪', 'o', '➢', '', '-', '–'): texts = texts[1:]
            raw = ''
            for j, sg in enumerate(texts):          # put a space between pieces that are apart on the line
                if j and sg[1] > texts[j - 1][1] + texts[j - 1][4] + 1 and not raw.endswith(' ') and not sg[3].startswith(' '): raw += ' '
                raw += sg[3]
            plain = html.unescape(re.sub(r'<[^>]+>', '', raw)).strip()
            plain = re.sub(r'^[•·▪]\s*', '', plain) if bullet else plain
            size = max(sizes[s[2]] for s in texts)
            allbold = all('<b>' in s[3] for s in texts)
            left = texts[0][1]
            ln['top'] = max(s[0] for s in texts)
            ln.update(plain=plain, raw=raw, size=size, allbold=allbold, bullet=bullet, left=left, fonts={s[2] for s in texts},
                      endmark=any(not re.sub(r'<[^>]+>', '', s[3]).strip() for s in ss if s[1] > texts[-1][1]))
            ln['page'] = pno
            blocks.append(ln)
    return blocks

def inline(raw):
    t = html.unescape(raw)
    t = re.sub(r'<i>\s*<b>|<b>\s*<i>', '<b>', t); t = re.sub(r'</b>\s*</i>|</i>\s*</b>', '</b>', t)
    t = re.sub(r'</?i>', '', t)
    t = html.escape(re.sub(r'<[^>]+>', lambda m: '\x00' + m.group(0) + '\x01', t), quote=False)
    t = re.sub(r'\x00(.*?)\x01', lambda m: '<b>' if m.group(1) == '<b>' else '</b>' if m.group(1) == '</b>' else '', t)
    t = re.sub(r'\s+', ' ', t).replace('<b> ', ' <b>').replace(' </b>', '</b> ')
    t = re.sub(r'<b>\s*</b>', '', t)
    return t.strip()

def to_items(lines):
    """Turn layout lines into (kind, text, page) items: h2/h3/h4 headings, p paragraphs, li bullets."""
    items = []
    cur = None
    def close():
        nonlocal cur
        if cur: items.append(cur); cur = None
    prev = None
    for ln in lines:
        p, s = ln['plain'], ln['size']
        if not p: continue
        cont = cur and cur[0] in ('p', 'li') and prev is not None and not prev.get('endmark') \
            and (ln['page'] != prev['page'] or ln['top'] - prev['top'] < 35) and not ln['bullet'] \
            and not re.match(r'^(\d+[\.\)]|[ivx]+\)|[a-h]\))\s', p) and not (cur[0] == 'li' and ln['left'] < cur[3] - 10) \
            and not re.search(r'[.:;?]["”’]?$', prev['plain'])
        if s >= 30: kind = 'h2'
        elif cont and s < 20: kind = None
        elif s >= 20 and ln['allbold']: kind = 'h3'
        elif ln['allbold'] and len(p) < 95 and not ln['bullet']: kind = 'h4'
        else: kind = None
        if kind:
            # a heading continues over the next line when the same size/kind follows directly
            if cur and cur[0] == kind and prev is not None and ln['top'] - prev['top'] < 60 and ln['page'] == prev['page'] and not prev['plain'].endswith(':'):
                cur[1] += ' ' + inline(ln['raw'])
            else:
                close(); cur = [kind, inline(ln['raw']), ln['page']]
            prev = ln; continue
        body = inline(ln['raw'])
        if ln['bullet']:
            close(); cur = ['li', re.sub(r'^[•·▪]\s*', '', body), ln['page'], ln['left']]
        elif cont:
            cur[1] += ' ' + body
        else:
            close(); cur = ['p', body, ln['page'], ln['left']]
        prev = ln
    close()
    merged = []
    for it in items:
        if merged and merged[-1][0] == 'h2' and it[0] == 'h2' and len(re.sub('<[^>]+>', '', merged[-1][1]).split()) <= 1:
            merged[-1][1] = re.sub('</?b>', '', merged[-1][1]).strip() + ' ' + re.sub('</?b>', '', it[1]).strip(); continue
        merged.append(it)
    out = [(k, fix(t), pg) for k, t, pg, *rest in merged if re.sub('<[^>]+>', '', t).strip() not in DROP_ITEMS]
    return [(k, t, pg) for k, t, pg in out if re.sub('<[^>]+>', '', t).strip()]

def render(items):
    out, inlist = [], False
    for k, t, pg in items:
        if k == 'li':
            if not inlist: out.append('<ul>'); inlist = True
            out.append(f'<li>{t}</li>')
            continue
        if inlist: out.append('</ul>'); inlist = False
        if k == 'p':
            m = re.match(r'^(\d+)[\.\)]\s+(.*)$', t)
            out.append(f'<p>{t}</p>')
        else:
            tag = {'h2': 'h2', 'h3': 'h3', 'h4': 'h4'}[k]
            out.append(f'<{tag}>{re.sub(r"</?b>", "", t)}</{tag}>')
    if inlist: out.append('</ul>')
    return '\n'.join(out)

def essay_head(plain):
    q = re.sub(r'^Q\.?\s*(No\.?)?\s*\d+\.?\s*', '', plain).strip()
    m = re.search(r'\s*\((\d{4})\)\s*\.?$', q)
    if not m: return 'Past CSS question: ' + q
    body = q[:m.start()].rstrip()
    return f'Past CSS question ({m.group(1)}): ' + body + ('' if body.endswith(('.', '?')) else '.')

def notes():
    xmlp = '/tmp/pp_notes.xml'
    if not os.path.exists(xmlp):
        subprocess.run(['pdftohtml', '-xml', '-i', '-q', os.path.join(INP, 'notes.pdf'), '/tmp/pp_notes'], check=True)
    items = to_items(notes_blocks(xmlp))
    per = collections.defaultdict(list)
    cur, essay_mode, essay_t = 0, False, None
    for k, t, pg in items:
        plain = re.sub('<[^>]+>', '', t)
        if k == 'h2':
            hit = next((ti for c, ti in CHAP if plain.replace('  ', ' ').startswith(c) or plain.startswith('The ' + c)), 'none')
            if plain.upper().startswith('PAST PAPERS'):
                essay_mode = True; continue
            if essay_mode and re.match(r'^Q', plain):
                essay_t = next((ti for c, ti in ESSAYS if c.lower() in plain.lower()), 0)
                per[essay_t].append(('h2', essay_head(plain), pg)); continue
            if hit != 'none' and hit is not None and not essay_mode: cur = hit
        if essay_mode:
            if k in ('h3', 'h4') and re.match(r'^Q\.?\s*No', plain):      # an essay question set in a smaller heading
                essay_t = next((ti for c, ti in ESSAYS if c.lower() in plain.lower()), 0)
                per[essay_t].append(('h2', essay_head(plain), pg)); continue
            if essay_t is None: continue
            per[essay_t].append((k if k != 'h2' else 'h3', t, pg))
        else:
            per[cur].append((k, t, pg))
    # past-paper sections come after the topic's own chapters
    return {i: render(v) for i, v in per.items()}

# ---------------- MCQs ----------------
def mcqs():
    d = docx.Document(os.path.join(INP, 'mcqs.docx'))
    sec, out, q = None, collections.defaultdict(list), None
    names = {a: i for i, (a, b) in enumerate(TOPICS)}
    for p in d.paragraphs:
        t = p.text.strip()
        if p.style.name == 'Heading 1': sec = names[t]; continue
        if sec is None or not t: continue
        m = re.match(r'^(\d+)\.\s+(.+)$', t)
        if m and q is None:
            q = {'n': int(m.group(1)), 'q': m.group(2).strip()}; continue
        if q is not None and 'o' not in q and t.startswith('A.'):
            opts = re.findall(r'^[A-D]\.\s+(.+)$', t, re.M)
            assert len(opts) == 4, (q, t)
            q['o'] = [o.strip() for o in opts]; continue
        m = re.match(r'^Answer ([A-D])\.\s+(.+)$', t)
        if m and q is not None and 'o' in q:
            q['a'] = 'ABCD'.index(m.group(1)); q['ex'] = m.group(2).strip()
            q.update(QFIX.get(q['q'], {}))
            for a_, b_ in EXFIX: q['ex'] = q['ex'].replace(a_, b_)
            out[sec].append(q); q = None; continue
        if q is not None: raise SystemExit(f'unexpected line after Q{q["n"]}: {t[:80]}')
    return out

def main():
    qs, nt = mcqs(), notes()
    miss = [k for k in list(BODY_FIX) + list(HEAD_FIX) if k not in USED]
    if miss: print('WARNING: notes fixes that matched nothing:', *miss, sep='\n  ')
    n = sum(len(v) for v in qs.values())
    nums = sorted(x['n'] for v in qs.values() for x in v)
    assert nums == list(range(1, 401)), 'questions missing or repeated'
    topics = []
    for i, (_, name) in enumerate(TOPICS):
        items = qs[i]
        for x in items:
            assert len(set(x['o'])) == 4, x
        topics.append({'name': name, 'qs': [{'q': x['q'], 'o': x['o'], 'a': x['a'], 'ex': x['ex']} for x in items],
                       'notes': nt.get(i, '')})
    json.dump({'subject': SUBJECT, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'prepartition: {n} questions in {len(topics)} topics;', ', '.join(f'{len(t["qs"])}/{len(t["notes"]) // 1000}k' for t in topics))

if __name__ == '__main__':
    main()
