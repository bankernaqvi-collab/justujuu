"""Foundation English: from zero (Justujuu, owner's request of 23 Dec 2026: a student with no English should become an
expert by this site alone). Lessons in very simple English with an Urdu help box (class "urh"), examples in English and
Urdu, common mistakes, and auto-marked exercises; every level ends with a level test. Exercise ids: FG grammar, FV
vocabulary, FR reading, FW writing, FT level tests (areas in english_kit.AREA). Written fresh for Justujuu.
Levels 1-4 written 23 Dec 2026; levels 5-8 follow."""
from english_kit import fill, pick, mcq, chapter

CHAPTERS = []
LEVELS = []   # (title, description, [chapter slugs])


def ur(text):
    """Urdu help box."""
    return f'<div class="urh" lang="ur" dir="rtl"><b>اردو میں سمجھیں:</b> {text}</div>'


def ex_table(rows, head=('English', 'اردو')):
    """Example table: English sentence and its Urdu meaning."""
    body = ''.join(f'<tr><td>{a}</td><td lang="ur" dir="rtl">{b}</td></tr>' for a, b in rows)
    return f'<table class="ftab"><thead><tr><th>{head[0]}</th><th lang="ur">{head[1]}</th></tr></thead><tbody>{body}</tbody></table>'


def mistakes(rows):
    """Common mistakes: wrong, right."""
    return ('<h3>Common mistakes</h3><ul class="fmist">'
            + ''.join(f'<li><s>{w}</s> → <b>{r}</b></li>' for w, r in rows) + '</ul>')


def add(slug, title, html, exercises):
    CHAPTERS.append(chapter(slug, title, html, exercises))
    for x in CHAPTERS[-1]['exercises']:
        x['foundation'] = True
    return slug


# =============================================================== LEVEL 1: First words and sentences
L = []
L.append(add('f-nouns-plurals', 'Nouns: naming words, one and many', f"""
<p>A <b>noun</b> is a naming word. It names a person, a place, an animal or a thing.</p>
<ul><li>Person: <i>teacher, girl, Ali, doctor</i></li><li>Place: <i>school, Lahore, market, home</i></li>
<li>Animal: <i>cat, horse, bird</i></li><li>Thing: <i>book, pen, chair, phone</i></li></ul>
{ur('اسم (Noun) کسی شخص، جگہ، جانور یا چیز کا نام ہوتا ہے۔ جیسے کتاب، اسکول، علی۔')}
<h3>One and many (singular and plural)</h3>
<p>One thing is <b>singular</b>: <i>one book</i>. More than one is <b>plural</b>: <i>two books</i>. Most nouns add <b>-s</b>.</p>
<table class="ftab"><thead><tr><th>Rule</th><th>One</th><th>Many</th></tr></thead><tbody>
<tr><td>Most words: add -s</td><td>book, pen, girl</td><td>books, pens, girls</td></tr>
<tr><td>Ends in -s, -sh, -ch, -x: add -es</td><td>bus, dish, watch, box</td><td>buses, dishes, watches, boxes</td></tr>
<tr><td>Consonant + y: change y to -ies</td><td>city, baby, lady</td><td>cities, babies, ladies</td></tr>
<tr><td>Vowel + y: add -s</td><td>boy, day, key</td><td>boys, days, keys</td></tr>
<tr><td>Ends in -f or -fe: often -ves</td><td>leaf, knife, wife</td><td>leaves, knives, wives</td></tr>
<tr><td>Special words</td><td>man, woman, child, foot, tooth, mouse, person</td><td>men, women, children, feet, teeth, mice, people</td></tr>
<tr><td>Same in both</td><td>sheep, fish, deer</td><td>sheep, fish, deer</td></tr></tbody></table>
{ur('ایک چیز کے لیے واحد (singular) اور ایک سے زیادہ کے لیے جمع (plural)۔ عام طور پر آخر میں -s لگاتے ہیں: book سے books۔ کچھ الفاظ خاص ہیں: child سے children، man سے men۔')}
{mistakes([('two childs', 'two children'), ('many peoples', 'many people'), ('three mans', 'three men'), ('two box', 'two boxes')])}
<!--EX:FG1--><!--EX:FG2-->
""", [
    pick('FG1', 'One or many?', 'Choose the correct word for each sentence.', [
        ('I have two (book / books).', 'books'), ('She has one (pen / pens).', 'pen'),
        ('There are three (child / children) in the room.', 'children'), ('He bought five (box / boxes).', 'boxes'),
        ('My father has many (friend / friends).', 'friends'), ('This is a big (city / cities).', 'city'),
        ('Two (man / men) are standing outside.', 'men'), ('The (baby / babies) are sleeping.', 'babies'),
        ('I brush my (tooth / teeth) every morning.', 'teeth'), ('A lot of (people / peoples) came to the meeting.', 'people'),
    ]),
    fill('FG2', 'Write the plural', 'Write the plural (many) form of the word in brackets.', [
        ('one bus, two ______ (bus)', 'buses', []), ('one lady, three ______ (lady)', 'ladies', []),
        ('one boy, four ______ (boy)', 'boys', []), ('one leaf, many ______ (leaf)', 'leaves', []),
        ('one woman, two ______ (woman)', 'women', []), ('one watch, two ______ (watch)', 'watches', []),
        ('one foot, two ______ (foot)', 'feet', []), ('one day, seven ______ (day)', 'days', []),
        ('one knife, six ______ (knife)', 'knives', []), ('one sheep, ten ______ (sheep)', 'sheep', []),
    ]),
]))

L.append(add('f-pronouns', 'Pronouns: I, you, he, she, it, we, they', f"""
<p>A <b>pronoun</b> takes the place of a noun, so we do not repeat the noun again and again.</p>
<p><i>Ali is my friend. <b>He</b> lives in Multan.</i> (He = Ali)</p>
{ur('ضمیر (Pronoun) اسم کی جگہ آتا ہے تاکہ بار بار نام نہ دہرانا پڑے۔ جیسے: علی میرا دوست ہے۔ وہ (He) ملتان میں رہتا ہے۔')}
<table class="ftab"><thead><tr><th>Doer (subject)</th><th>Receiver (object)</th><th>Owner (possessive)</th><th lang="ur">اردو</th></tr></thead><tbody>
<tr><td>I</td><td>me</td><td>my</td><td lang="ur" dir="rtl">میں / مجھے / میرا</td></tr>
<tr><td>you</td><td>you</td><td>your</td><td lang="ur" dir="rtl">تم، آپ / تمہیں / تمہارا</td></tr>
<tr><td>he</td><td>him</td><td>his</td><td lang="ur" dir="rtl">وہ (مرد) / اسے / اس کا</td></tr>
<tr><td>she</td><td>her</td><td>her</td><td lang="ur" dir="rtl">وہ (عورت) / اسے / اس کا</td></tr>
<tr><td>it</td><td>it</td><td>its</td><td lang="ur" dir="rtl">یہ، وہ (چیز یا جانور)</td></tr>
<tr><td>we</td><td>us</td><td>our</td><td lang="ur" dir="rtl">ہم / ہمیں / ہمارا</td></tr>
<tr><td>they</td><td>them</td><td>their</td><td lang="ur" dir="rtl">وہ سب / انہیں / ان کا</td></tr></tbody></table>
<p>Use the <b>doer</b> form before the verb: <i><b>She</b> teaches.</i> Use the <b>receiver</b> form after the verb or after words like <i>to, with, for</i>: <i>The teacher helped <b>her</b>. Come with <b>me</b>.</i></p>
<p>Use <b>it</b> for a thing or an animal: <i>This is my phone. <b>It</b> is new.</i></p>
{ur('کام کرنے والا (I, he, she, we, they) فعل سے پہلے آتا ہے۔ جس پر کام ہو (me, him, her, us, them) فعل کے بعد آتا ہے۔ ملکیت کے لیے my, his, her, our, their۔')}
{mistakes([('Me and Ali went home.', 'Ali and I went home.'), ('Give it to I.', 'Give it to me.'), ('She is my sister. He is a doctor.', 'She is my sister. She is a doctor.'), ('This is she book.', 'This is her book.')])}
<!--EX:FG3--><!--EX:FG4-->
""", [
    pick('FG3', 'Choose the right pronoun', 'Choose the correct word.', [
        ('Ahmed is a student. (He / She) studies at the college.', 'He'), ('Sara is my cousin. (He / She) lives in Karachi.', 'She'),
        ('The door is open. Please close (it / him).', 'it'), ('My parents are kind. I love (they / them).', 'them'),
        ('(I / Me) am a teacher.', 'I'), ('Can you help (we / us)?', 'us'),
        ('This is Bilal and this is (his / he) bike.', 'his'), ('We have a cat. (Its / It) name is Billu.', 'Its'),
        ('Ayesha and (I / me) went to the bank.', 'I'), ('The book is for (she / her).', 'her'),
    ]),
    fill('FG4', 'Fill in the pronoun', 'Write one pronoun from the table to replace the words in brackets.', [
        ('______ is a good player. (Imran)', 'He', ['he']), ('______ are in the garden. (The children)', 'They', ['they']),
        ('I saw ______ at the market. (Zainab)', 'her', []), ('______ is very hot today. (The weather)', 'It', ['it']),
        ('My brother and I play cricket. ______ play every evening.', 'We', ['we']), ('The teacher called ______. (my friends and me)', 'us', []),
        ('This is ______ house. (belonging to me)', 'my', []), ('Those are ______ shoes. (belonging to them)', 'their', []),
        ('Please give the letter to ______. (Mr Khan)', 'him', []), ('Is this ______ bag? (belonging to you)', 'your', []),
    ]),
]))

L.append(add('f-to-be', 'Am, is, are: the most important verb', f"""
<p>The verb <b>be</b> has three present forms: <b>am, is, are</b>. They tell us who or what someone is, or how they are.</p>
<table class="ftab"><thead><tr><th>Subject</th><th>be</th><th>Example</th><th lang="ur">اردو</th></tr></thead><tbody>
<tr><td>I</td><td>am</td><td>I am a student.</td><td lang="ur" dir="rtl">میں طالب علم ہوں۔</td></tr>
<tr><td>he, she, it, one person or thing</td><td>is</td><td>She is a doctor. The tea is hot.</td><td lang="ur" dir="rtl">وہ ڈاکٹر ہے۔ چائے گرم ہے۔</td></tr>
<tr><td>you, we, they, many people or things</td><td>are</td><td>We are ready. The boys are tired.</td><td lang="ur" dir="rtl">ہم تیار ہیں۔ لڑکے تھکے ہوئے ہیں۔</td></tr></tbody></table>
{ur('am صرف I کے ساتھ آتا ہے۔ is ایک شخص یا ایک چیز (he, she, it) کے ساتھ۔ are تم، ہم، وہ سب اور جمع کے ساتھ۔ اردو کا "ہے، ہیں، ہوں"۔')}
<h3>Not (negative)</h3><p>Put <b>not</b> after am, is, are: <i>I am not late. He is not (isn’t) at home. They are not (aren’t) here.</i></p>
<h3>Questions</h3><p>Put am, is, are <b>first</b>: <i><b>Are</b> you ready? <b>Is</b> she a teacher? <b>Am</b> I late?</i> Short answers: <i>Yes, I am. No, she isn’t.</i></p>
{ur('منفی کے لیے not لگائیں: He is not here۔ سوال کے لیے is/are کو شروع میں لے آئیں: Is he here?')}
{ex_table([('I am from Pakistan.', 'میں پاکستان سے ہوں۔'), ('My mother is at home.', 'میری والدہ گھر پر ہیں۔'), ('They are not happy.', 'وہ خوش نہیں ہیں۔'), ('Is the shop open?', 'کیا دکان کھلی ہے؟')])}
{mistakes([('I is a student.', 'I am a student.'), ('They is my friends.', 'They are my friends.'), ('He not is here.', 'He is not here.'), ('You are ready?', 'Are you ready?')])}
<!--EX:FG5--><!--EX:FG6-->
""", [
    pick('FG5', 'Am, is or are?', 'Choose the correct form.', [
        ('I (am / is / are) hungry.', 'am'), ('The water (am / is / are) cold.', 'is'), ('We (am / is / are) friends.', 'are'),
        ('My brothers (am / is / are) in school.', 'are'), ('It (am / is / are) a nice day.', 'is'), ('You (am / is / are) very kind.', 'are'),
        ('Ali and Sana (am / is / are) cousins.', 'are'), ('The book (am / is / are) on the table.', 'is'), ('(Am / Is / Are) they at home?', 'Are'),
        ('She (am not / is not / are not) a nurse.', 'is not'),
    ]),
    fill('FG6', 'Fill in am, is or are', 'Write am, is or are (add not where the sentence says so).', [
        ('My name ______ Hina.', 'is', []), ('I ______ twenty years old.', 'am', []), ('These apples ______ fresh.', 'are', []),
        ('The bus ______ late today.', 'is', []), ('______ you a student?', 'Are', ['are']), ('Lahore ______ a big city.', 'is', []),
        ('We ______ not tired.', 'are', []), ('______ the doctor in his room?', 'Is', ['is']), ('My shoes ______ new.', 'are', []),
        ('I ______ not angry with you.', 'am', []),
    ]),
]))

L.append(add('f-this-that-there', 'This, that, these, those; there is, there are', f"""
<h3>This, that, these, those</h3>
<table class="ftab"><thead><tr><th></th><th>Near me</th><th>Far from me</th></tr></thead><tbody>
<tr><td>One thing</td><td><b>this</b> book</td><td><b>that</b> book</td></tr>
<tr><td>Many things</td><td><b>these</b> books</td><td><b>those</b> books</td></tr></tbody></table>
{ur('قریب کی ایک چیز کے لیے this (یہ)، دور کی ایک چیز کے لیے that (وہ)۔ قریب کی کئی چیزوں کے لیے these (یہ سب)، دور کی کئی چیزوں کے لیے those (وہ سب)۔')}
<p><i>This is my pen. That is your car. These are my children. Those houses are old.</i></p>
<h3>There is, there are</h3>
<p>Use <b>there is</b> to say that one thing exists in a place; use <b>there are</b> for many things.</p>
<p><i><b>There is</b> a bank near my house. <b>There are</b> thirty students in the class. <b>Is there</b> a hospital here? <b>There aren’t</b> any chairs.</i></p>
{ur('کسی جگہ کسی چیز کے ہونے کو بتانے کے لیے: There is (ایک چیز) اور There are (کئی چیزیں)۔ جیسے: میرے گھر کے پاس ایک بینک ہے = There is a bank near my house.')}
{mistakes([('This are my books.', 'These are my books.'), ('Those car is red.', 'That car is red.'), ('There is many people.', 'There are many people.'), ('It is a park near my house.', 'There is a park near my house.')])}
<!--EX:FG7--><!--EX:FG8-->
""", [
    pick('FG7', 'This, that, these or those?', 'Choose the right word. Near means close to the speaker.', [
        ('(This / These) is my mobile phone. (near)', 'This'), ('(That / Those) mountains are very high. (far)', 'Those'),
        ('(These / This) shoes are comfortable. (near)', 'These'), ('Look at (that / those) bird on the roof! (far)', 'that'),
        ('(This / These) are my sisters. (near)', 'These'), ('Is (this / these) your bag? (near)', 'this'),
        ('(That / Those) is our school. (far)', 'That'), ('(These / Those) trees in the distance are old. (far)', 'Those'),
        ('I like (this / these) song. (near)', 'this'), ('Who are (that / those) men over there? (far)', 'those'),
    ]),
    pick('FG8', 'There is or there are?', 'Choose the correct words.', [
        ('(There is / There are) a mosque in our street.', 'There is'), ('(There is / There are) five rooms in the house.', 'There are'),
        ('(There is / There are) some milk in the fridge.', 'There is'), ('(There is / There are) many students in the library.', 'There are'),
        ('(Is there / Are there) a bus to Islamabad?', 'Is there'), ('(Is there / Are there) any questions?', 'Are there'),
        ('(There is / There are) a problem with my phone.', 'There is'), ('(There is / There are) no chairs in the room.', 'There are'),
        ('(There is / There are) two banks near the market.', 'There are'), ('(There is / There are) water on the floor.', 'There is'),
    ]),
]))

L.append(add('f-have-has', 'Have and has: what we own', f"""
<p>We use <b>have</b> and <b>has</b> to say what someone owns, or what they are.</p>
<ul><li><b>I, you, we, they</b> + <b>have</b>: <i>I have a bicycle. They have two sons.</i></li>
<li><b>he, she, it</b>, one person or thing + <b>has</b>: <i>She has a sister. The room has two windows.</i></li></ul>
{ur('ملکیت بتانے کے لیے: I, you, we, they کے ساتھ have اور he, she, it کے ساتھ has۔ جیسے: اس کے پاس گاڑی ہے = He has a car۔')}
<h3>Negatives and questions</h3>
<p>Use <b>do / does</b> with <b>have</b>: <i>I <b>don’t have</b> a car. She <b>doesn’t have</b> a laptop. <b>Do</b> you <b>have</b> a pen? <b>Does</b> he <b>have</b> a job?</i></p>
<p class="note">After <i>doesn’t</i> and <i>does</i>, always use <b>have</b>, never <i>has</i>: <i>She doesn’t <b>have</b>…</i>, <i>Does he <b>have</b>…?</i></p>
{ur('منفی اور سوال میں do / does استعمال کریں اور اس کے بعد ہمیشہ have لکھیں، has نہیں۔ جیسے: Does she have a phone?')}
{ex_table([('We have a small house.', 'ہمارے پاس ایک چھوٹا گھر ہے۔'), ('My father has a shop.', 'میرے والد کی ایک دکان ہے۔'), ('I don’t have time.', 'میرے پاس وقت نہیں ہے۔'), ('Do you have a ticket?', 'کیا آپ کے پاس ٹکٹ ہے؟')])}
{mistakes([('She have a car.', 'She has a car.'), ('Does he has a job?', 'Does he have a job?'), ('I am having a brother.', 'I have a brother.'), ('They has a farm.', 'They have a farm.')])}
<!--EX:FG9-->
""", [
    pick('FG9', 'Have or has?', 'Choose the correct word.', [
        ('I (have / has) a new phone.', 'have'), ('My sister (have / has) long hair.', 'has'), ('We (have / has) a test tomorrow.', 'have'),
        ('The car (have / has) four doors.', 'has'), ('They (have / has) three children.', 'have'), ('Ali (have / has) a fever.', 'has'),
        ('Does she (have / has) a laptop?', 'have'), ('He doesn’t (have / has) money.', 'have'), ('You (have / has) a nice smile.', 'have'),
        ('Our city (have / has) many parks.', 'has'),
    ]),
]))

L.append(add('f-test-1', 'Level 1 test: first words and sentences', f"""
<p>This test checks everything in Level 1: nouns and plurals, pronouns, am/is/are, this/that/these/those, there is/are, and have/has. Try it without looking back at the lessons. Aim for 60% or more; if you score less, read the lessons again and try once more.</p>
{ur('یہ ٹیسٹ لیول 1 کے تمام اسباق پر ہے۔ پہلے اسباق دیکھے بغیر حل کریں۔ کم از کم 60 فیصد نمبر لینے کی کوشش کریں۔')}
<!--EX:FT1-->
""", [
    mcq('FT1', 'Level 1 test (20 questions)', 'Choose the correct answer.', [
        ('Two ______ are playing in the park.', ['childs', 'children', 'childrens', 'child'], 1),
        ('I ______ a student.', ['am', 'is', 'are', 'be'], 0),
        ('The books ______ on the shelf.', ['is', 'am', 'are', 'has'], 2),
        ('Sara is my friend. ______ is very clever.', ['He', 'She', 'It', 'They'], 1),
        ('Please give the keys to ______.', ['I', 'me', 'my', 'mine'], 1),
        ('______ is my house over there. (far, one)', ['This', 'These', 'That', 'Those'], 2),
        ('______ a school near the mosque.', ['There are', 'There is', 'It is', 'They are'], 1),
        ('My brother ______ a motorbike.', ['have', 'has', 'is', 'are'], 1),
        ('Does she ______ a car?', ['has', 'have', 'having', 'is'], 1),
        ('One box, two ______.', ['boxs', 'boxes', 'boxies', 'box'], 1),
        ('______ you ready?', ['Is', 'Am', 'Are', 'Be'], 2),
        ('He ______ not at home today.', ['am', 'are', 'is', 'be'], 2),
        ('These ______ my shoes.', ['is', 'are', 'am', 'has'], 1),
        ('We love our teacher. She helps ______.', ['we', 'us', 'our', 'ours'], 1),
        ('One city, many ______.', ['citys', 'cityes', 'cities', 'city'], 2),
        ('______ there any milk?', ['Are', 'Is', 'Am', 'Has'], 1),
        ('This is Ahmed and that is ______ bicycle.', ['he', 'him', 'his', 'her'], 2),
        ('They ______ two cows and a goat.', ['has', 'have', 'is', 'having'], 1),
        ('Many ______ came to the wedding.', ['peoples', 'people', 'persons', 'peoplee'], 1),
        ('______ are my books. (near, many)', ['This', 'That', 'These', 'Those'], 2),
    ]),
]))
LEVELS.append(('First words and sentences', 'Naming words, I/you/he/she, am/is/are, this and that, there is/are, have/has.', L))

# =============================================================== LEVEL 2: Building sentences
L = []
L.append(add('f-word-order', 'Word order: who does what', f"""
<p>An English sentence usually goes in this order: <b>Subject + Verb + Object</b> (the doer, the action, the thing).</p>
<p><i><b>Ali</b> (subject) <b>eats</b> (verb) <b>rice</b> (object).</i></p>
{ur('اردو میں فعل آخر میں آتا ہے: علی چاول کھاتا ہے۔ انگریزی میں فعل درمیان میں آتا ہے: Ali eats rice۔ یعنی کرنے والا، پھر کام، پھر چیز۔')}
<table class="ftab"><thead><tr><th>Subject</th><th>Verb</th><th>Object / rest</th><th>Place</th><th>Time</th></tr></thead><tbody>
<tr><td>I</td><td>read</td><td>the newspaper</td><td>at home</td><td>every morning.</td></tr>
<tr><td>My mother</td><td>cooks</td><td>dinner</td><td>in the kitchen</td><td>at seven.</td></tr>
<tr><td>We</td><td>play</td><td>cricket</td><td>in the park</td><td>on Sundays.</td></tr></tbody></table>
<p><b>Adjectives</b> (describing words) come <b>before</b> the noun: <i>a <b>red</b> car, a <b>big</b> house, <b>clever</b> students</i>. Adjectives never take -s: <i>two big houses</i> (not <s>bigs</s>).</p>
<p>Place usually comes before time: <i>I go <b>to school</b> <b>at eight</b>.</i></p>
{ur('صفت (adjective) اسم سے پہلے آتی ہے: a red car (لال گاڑی)۔ جگہ پہلے اور وقت بعد میں: I go to school at eight۔')}
{mistakes([('Ali rice eats.', 'Ali eats rice.'), ('I a car have.', 'I have a car.'), ('a house big', 'a big house'), ('I go at eight to school.', 'I go to school at eight.')])}
<!--EX:FG10--><!--EX:FG11-->
""", [
    mcq('FG10', 'Choose the sentence in the right order', 'Pick the correct English sentence.', [
        ('Meaning: میں چائے پیتا ہوں۔', ['I tea drink.', 'I drink tea.', 'Drink I tea.', 'Tea I drink.'], 1),
        ('Meaning: وہ اخبار پڑھتی ہے۔', ['She reads the newspaper.', 'She the newspaper reads.', 'Reads she the newspaper.', 'The newspaper she reads.'], 0),
        ('Meaning: ہمارے پاس ایک بڑا گھر ہے۔', ['We have a house big.', 'We a big house have.', 'We have a big house.', 'A big house we have.'], 2),
        ('Meaning: وہ ہر روز اسکول جاتے ہیں۔', ['They go every day to school.', 'They to school go every day.', 'Every day they school go.', 'They go to school every day.'], 3),
        ('Meaning: میرے بھائی کرکٹ کھیلتے ہیں۔', ['My brothers play cricket.', 'My brothers cricket play.', 'Play my brothers cricket.', 'Cricket my brothers play.'], 0),
        ('Meaning: یہ ایک اچھی کتاب ہے۔', ['This is a book good.', 'This a good book is.', 'This is a good book.', 'Good book this is.'], 2),
        ('Meaning: علی نے ایک خط لکھا۔', ['Ali a letter wrote.', 'Ali wrote a letter.', 'Wrote Ali a letter.', 'A letter Ali wrote.'], 1),
        ('Meaning: میں شام کو پارک میں چلتا ہوں۔', ['I walk in the park in the evening.', 'I in the evening walk in the park.', 'I walk in the evening in the park.', 'In the park I in the evening walk.'], 0),
        ('Meaning: وہ نئی گاڑیاں ہیں۔', ['Those are news cars.', 'Those are cars new.', 'Those new are cars.', 'Those are new cars.'], 3),
        ('Meaning: استاد طلبہ کی مدد کرتے ہیں۔', ['The teacher the students helps.', 'The teacher helps the students.', 'Helps the teacher the students.', 'The students the teacher helps.'], 1),
    ]),
    pick('FG11', 'Where does the describing word go?', 'Choose the correct phrase.', [
        ('I bought (a new phone / a phone new).', 'a new phone'), ('She has (hair long / long hair).', 'long hair'),
        ('They live in (an old house / a house old).', 'an old house'), ('These are (bigs boxes / big boxes).', 'big boxes'),
        ('He is (a man kind / a kind man).', 'a kind man'), ('We need (cold water / water cold).', 'cold water'),
        ('Those are (beautiful flowers / beautifuls flowers).', 'beautiful flowers'), ('It was (a day hot / a hot day).', 'a hot day'),
        ('She is (a student clever / a clever student).', 'a clever student'), ('I met (two tall men / two talls men).', 'two tall men'),
    ]),
]))

L.append(add('f-a-an-the', 'A, an and the: the first steps', f"""
<p><b>A</b> and <b>an</b> mean <i>one</i>. We use them with one thing that we can count, when we talk about it for the first time.</p>
<ul><li><b>a</b> before a consonant sound: <i>a book, a car, a university (yoo-sound), a one-rupee coin (wun-sound)</i></li>
<li><b>an</b> before a vowel sound (a, e, i, o, u sounds): <i>an apple, an egg, an hour (the h is silent), an MBA</i></li></ul>
{ur('a اور an کا مطلب ہے "ایک"۔ جس لفظ کی آواز a, e, i, o, u سے شروع ہو اس سے پہلے an، باقی سے پہلے a۔ آواز دیکھیں، حرف نہیں: an hour، a university۔')}
<p><b>The</b> means a particular thing that we both know: <i>I saw <b>a</b> dog. <b>The</b> dog was black.</i> (the dog = the dog I just told you about)</p>
<p>Use <b>the</b> for things there is only one of: <i>the sun, the moon, the sky, the Prime Minister of Pakistan</i>.</p>
<p>Do <b>not</b> use a/an with plurals or uncountable things: <i>books, water, milk, advice</i> (not <s>a waters</s>).</p>
{ur('the کسی خاص چیز کے لیے ہے جو پہلے ذکر ہو چکی ہو یا جو ایک ہی ہو، جیسے the sun۔ جمع یا ناقابلِ شمار چیزوں (water, milk) کے ساتھ a/an نہیں آتا۔')}
{mistakes([('a apple', 'an apple'), ('an university', 'a university'), ('a hour', 'an hour'), ('I need a water.', 'I need water.'), ('Sun rises in the east.', 'The sun rises in the east.')])}
<!--EX:FG12--><!--EX:FG13-->
""", [
    pick('FG12', 'A or an?', 'Choose a or an. Listen to the first sound of the word.', [
        ('She is (a / an) doctor.', 'a'), ('I ate (a / an) orange.', 'an'), ('He waited for (a / an) hour.', 'an'),
        ('This is (a / an) easy question.', 'an'), ('My uncle teaches at (a / an) university.', 'a'), ('It is (a / an) old building.', 'an'),
        ('I have (a / an) umbrella.', 'an'), ('She wants (a / an) new dress.', 'a'), ('He is (a / an) honest man.', 'an'),
        ('We saw (a / an) elephant at the zoo.', 'an'),
    ]),
    pick('FG13', 'A, an, the, or nothing?', 'Choose the correct word. "—" means no word is needed.', [
        ('(A / The) moon is bright tonight.', 'The'), ('I bought a pen. (A / The) pen is blue.', 'The'),
        ('She drinks (— / a) milk every day.', '—'), ('He is (an / the) engineer.', 'an'),
        ('Close (a / the) door, please.', 'the'), ('(— / The) children like sweets.', '—'),
        ('Islamabad is (a / the) capital of Pakistan.', 'the'), ('I need (a / —) advice.', '—'),
        ('There is (a / an) bird on the tree.', 'a'), ('(A / The) sun is very hot in June.', 'The'),
    ]),
]))

L.append(add('f-questions-negatives', 'Questions and "not" with do and does', f"""
<p>For most verbs (not <i>be</i>), questions and negatives use the helping verbs <b>do</b> and <b>does</b>.</p>
<table class="ftab"><thead><tr><th></th><th>I, you, we, they</th><th>he, she, it</th></tr></thead><tbody>
<tr><td>Positive</td><td>They <b>work</b>.</td><td>She <b>works</b>.</td></tr>
<tr><td>Negative</td><td>They <b>do not (don’t) work</b>.</td><td>She <b>does not (doesn’t) work</b>.</td></tr>
<tr><td>Question</td><td><b>Do</b> they <b>work</b>?</td><td><b>Does</b> she <b>work</b>?</td></tr></tbody></table>
<p class="note">After <i>does</i> or <i>doesn’t</i>, the verb has no -s: <i>Does she <b>work</b>?</i> (not <s>works</s>)</p>
{ur('انگریزی میں سوال اور منفی بنانے کے لیے do / does مدد کرتے ہیں۔ he, she, it کے ساتھ does، باقی کے ساتھ do۔ does کے بعد فعل کے ساتھ s نہیں لگتا۔')}
<h3>Question words</h3>
<table class="ftab"><thead><tr><th>Word</th><th>Asks about</th><th>Example</th><th lang="ur">اردو</th></tr></thead><tbody>
<tr><td>What</td><td>a thing</td><td>What do you want?</td><td lang="ur" dir="rtl">کیا</td></tr>
<tr><td>Where</td><td>a place</td><td>Where does he live?</td><td lang="ur" dir="rtl">کہاں</td></tr>
<tr><td>When</td><td>a time</td><td>When do you get up?</td><td lang="ur" dir="rtl">کب</td></tr>
<tr><td>Who</td><td>a person</td><td>Who is your teacher?</td><td lang="ur" dir="rtl">کون</td></tr>
<tr><td>Why</td><td>a reason</td><td>Why are you sad?</td><td lang="ur" dir="rtl">کیوں</td></tr>
<tr><td>How</td><td>the way</td><td>How do you go to work?</td><td lang="ur" dir="rtl">کیسے</td></tr>
<tr><td>How much / How many</td><td>amount / number</td><td>How many brothers do you have?</td><td lang="ur" dir="rtl">کتنا / کتنے</td></tr></tbody></table>
{mistakes([('She don’t like tea.', 'She doesn’t like tea.'), ('Does he works here?', 'Does he work here?'), ('Where you live?', 'Where do you live?'), ('He not go to school.', 'He doesn’t go to school.')])}
<!--EX:FG14--><!--EX:FG15-->
""", [
    pick('FG14', 'Do, does, don’t or doesn’t?', 'Choose the correct word.', [
        ('(Do / Does) you speak English?', 'Do'), ('(Do / Does) your father work in a bank?', 'Does'),
        ('I (don’t / doesn’t) eat meat.', 'don’t'), ('She (don’t / doesn’t) watch TV.', 'doesn’t'),
        ('Where (do / does) they live?', 'do'), ('What (do / does) he want?', 'does'),
        ('We (don’t / doesn’t) have a car.', 'don’t'), ('(Do / Does) it rain a lot here?', 'Does'),
        ('My sister (don’t / doesn’t) like cold weather.', 'doesn’t'), ('Why (do / does) you get up so early?', 'do'),
    ]),
    pick('FG15', 'Choose the question word', 'Choose the right question word.', [
        ('(Where / When) do you live? In Faisalabad.', 'Where'), ('(Who / What) is your name? My name is Asad.', 'What'),
        ('(When / Why) does the shop open? At nine.', 'When'), ('(Who / Where) is that man? He is my uncle.', 'Who'),
        ('(How / Why) are you late? Because the bus was late.', 'Why'), ('(How many / How much) sisters do you have? Two.', 'How many'),
        ('(How much / How many) is this shirt? Two thousand rupees.', 'How much'), ('(How / What) do you go to school? By bus.', 'How'),
        ('(What / Where) do you want for lunch? Rice.', 'What'), ('(When / Who) is your exam? Next Monday.', 'When'),
    ]),
]))

L.append(add('f-numbers-days-time', 'Everyday words: numbers, days, months and time', f"""
<h3>Numbers</h3>
<p>1 one, 2 two, 3 three, 4 four, 5 five, 6 six, 7 seven, 8 eight, 9 nine, 10 ten, 11 eleven, 12 twelve, 13 thirteen, 14 fourteen, 15 fifteen, 20 twenty, 30 thirty, 40 forty, 50 fifty, 100 one hundred, 1,000 one thousand, 100,000 one lakh = one hundred thousand, 1,000,000 one million (ten lakh).</p>
<p>Order: 1st first, 2nd second, 3rd third, 4th fourth, 5th fifth, 9th ninth, 12th twelfth, 20th twentieth.</p>
{ur('گنتی (one, two) تعداد بتاتی ہے، اور first, second, third ترتیب بتاتے ہیں۔ خیال رکھیں: forty میں u نہیں ہوتا۔ ایک لاکھ = one hundred thousand، دس لاکھ = one million۔')}
<h3>Days and months</h3>
<p>Days: Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday. Months: January, February, March, April, May, June, July, August, September, October, November, December. They always start with a <b>capital letter</b>.</p>
<h3>Telling the time</h3>
<ul><li>8:00 — eight o’clock</li><li>8:15 — quarter past eight</li><li>8:30 — half past eight</li><li>8:45 — quarter to nine</li><li>8:10 — ten past eight; 8:50 — ten to nine</li></ul>
<h3>In, on, at with time</h3>
<ul><li><b>at</b> + a clock time: <i>at 7 o’clock, at noon, at night</i></li><li><b>on</b> + a day or date: <i>on Monday, on 14 August</i></li><li><b>in</b> + month, year, season, part of the day: <i>in June, in 2027, in winter, in the morning</i></li></ul>
{ur('وقت کے ساتھ: گھڑی کا وقت ہو تو at، دن یا تاریخ ہو تو on، اور مہینہ، سال یا موسم ہو تو in۔ جیسے at 7، on Monday، in June۔')}
{mistakes([('fourty', 'forty'), ('on the morning', 'in the morning'), ('at Monday', 'on Monday'), ('in 5 o’clock', 'at 5 o’clock'), ('monday', 'Monday')])}
<!--EX:FV1--><!--EX:FV2-->
""", [
    pick('FV1', 'Numbers, days and months', 'Choose the correct word.', [
        ('The day after Monday is (Tuesday / Thursday).', 'Tuesday'), ('The month after March is (April / August).', 'April'),
        ('40 is (fourty / forty).', 'forty'), ('12th is (twelveth / twelfth).', 'twelfth'),
        ('Pakistan’s Independence Day is in (August / October).', 'August'), ('The day before Sunday is (Saturday / Friday).', 'Saturday'),
        ('3rd is (third / threeth).', 'third'), ('The first month of the year is (January / June).', 'January'),
        ('100,000 is one (lakh / million).', 'lakh'), ('9th is (nineth / ninth).', 'ninth'),
    ]),
    pick('FV2', 'In, on or at?', 'Choose in, on or at.', [
        ('The class starts (at / on) nine o’clock.', 'at'), ('I was born (in / on) 2005.', 'in'), ('We meet (on / in) Fridays.', 'on'),
        ('It is very cold (in / at) December.', 'in'), ('She reads (in / on) the morning.', 'in'), ('The exam is (on / in) 10 January.', 'on'),
        ('I sleep (at / in) night.', 'at'), ('My birthday is (in / at) May.', 'in'), ('The shop closes (at / on) 10 pm.', 'at'),
        ('We travel (in / on) summer.', 'in'),
    ]),
]))

L.append(add('f-test-2', 'Level 2 test: building sentences', f"""
<p>This test checks Level 2: word order, a/an/the, questions and negatives with do/does, question words, numbers, days and time words. Aim for 60% or more.</p>
{ur('یہ ٹیسٹ لیول 2 کے اسباق پر ہے۔ جملے کی ترتیب، a/an/the، do/does اور وقت کے الفاظ۔')}
<!--EX:FT2-->
""", [
    mcq('FT2', 'Level 2 test (20 questions)', 'Choose the correct answer.', [
        ('Which sentence is correct?', ['Ahmed football plays.', 'Ahmed plays football.', 'Plays Ahmed football.', 'Football Ahmed plays.'], 1),
        ('Which is correct?', ['a car red', 'a red car', 'a reds car', 'red a car'], 1),
        ('She is ______ engineer.', ['a', 'an', 'the', '—'], 1),
        ('I waited for ______ hour.', ['a', 'an', 'the', 'one an'], 1),
        ('______ sun sets in the west.', ['A', 'An', 'The', '—'], 2),
        ('______ you like mangoes?', ['Does', 'Do', 'Is', 'Are'], 1),
        ('He ______ like spicy food.', ['don’t', 'doesn’t', 'not', 'isn’t'], 1),
        ('Does she ______ English well?', ['speaks', 'speak', 'speaking', 'spoke'], 1),
        ('______ do you live? In Quetta.', ['When', 'Where', 'Who', 'Why'], 1),
        ('______ is your best friend? Hamza.', ['What', 'Who', 'Where', 'How'], 1),
        ('______ brothers do you have?', ['How much', 'How many', 'How long', 'How old'], 1),
        ('The meeting is ______ Monday.', ['in', 'at', 'on', 'by'], 2),
        ('We get up ______ six o’clock.', ['at', 'on', 'in', 'by'], 0),
        ('It rains a lot ______ July.', ['at', 'on', 'in', 'to'], 2),
        ('8:30 is ______.', ['half to eight', 'half past eight', 'eight and half', 'thirty eight'], 1),
        ('Which spelling is correct?', ['fourty', 'forty', 'fourthy', 'forthy'], 1),
        ('I drink ______ water every morning.', ['a', 'an', 'the', '— (no word)'], 3),
        ('Which is correct?', ['We go at eight to school.', 'We go to school at eight.', 'We to school go at eight.', 'At eight we school go.'], 1),
        ('______ does the train leave? At 4 pm.', ['Where', 'Who', 'When', 'What'], 2),
        ('Which is correct?', ['My father doesn’t works.', 'My father don’t work.', 'My father doesn’t work.', 'My father not works.'], 2),
    ]),
]))
LEVELS.append(('Building sentences', 'Word order, a/an/the, do/does questions and negatives, question words, numbers, days and time.', L))

# =============================================================== LEVEL 3: The present
L = []
L.append(add('f-present-simple', 'Present simple: habits and facts', f"""
<p>Use the <b>present simple</b> for things that happen again and again (habits), and for facts that are always true.</p>
<p><i>I <b>drink</b> tea every morning. She <b>works</b> in a bank. Water <b>boils</b> at 100°C. The sun <b>rises</b> in the east.</i></p>
{ur('Present simple روزمرہ کی عادت اور ہمیشہ سچ رہنے والی بات کے لیے ہے۔ جیسے: میں روز چائے پیتا ہوں = I drink tea every day۔')}
<h3>The -s rule</h3>
<p>With <b>he, she, it</b> (one person or thing), the verb takes <b>-s</b>. With I, you, we, they, it does not.</p>
<table class="ftab"><thead><tr><th>Rule</th><th>Verb</th><th>he / she / it</th></tr></thead><tbody>
<tr><td>Most verbs: add -s</td><td>work, read, play</td><td>works, reads, plays</td></tr>
<tr><td>Ends in -s, -sh, -ch, -x, -o: add -es</td><td>pass, wash, watch, fix, go, do</td><td>passes, washes, watches, fixes, goes, does</td></tr>
<tr><td>Consonant + y: -ies</td><td>study, cry, fly</td><td>studies, cries, flies</td></tr>
<tr><td>Special</td><td>have</td><td>has</td></tr></tbody></table>
{ur('he, she, it یا ایک شخص کے ساتھ فعل پر s یا es لگتا ہے: She works۔ I, you, we, they کے ساتھ نہیں لگتا: They work۔')}
<h3>Time words used with it</h3><p><i>always, usually, often, sometimes, rarely, never, every day, every week, on Sundays, twice a week.</i> Words like <i>always, often, never</i> go <b>before</b> the main verb but <b>after</b> am/is/are: <i>She <b>always</b> comes on time. He is <b>never</b> late.</i></p>
{ex_table([('My father reads the newspaper every day.', 'میرے والد ہر روز اخبار پڑھتے ہیں۔'), ('We often visit our grandparents.', 'ہم اکثر اپنے دادا دادی سے ملنے جاتے ہیں۔'), ('She doesn’t eat meat.', 'وہ گوشت نہیں کھاتی۔'), ('Does he play hockey?', 'کیا وہ ہاکی کھیلتا ہے؟')])}
{mistakes([('He go to school.', 'He goes to school.'), ('She study hard.', 'She studies hard.'), ('They plays cricket.', 'They play cricket.'), ('I always am busy.', 'I am always busy.')])}
<!--EX:FG16--><!--EX:FG17-->
""", [
    pick('FG16', 'Choose the right verb', 'Choose the correct form of the verb.', [
        ('My mother (cook / cooks) very well.', 'cooks'), ('We (live / lives) in Sialkot.', 'live'), ('He (watch / watches) the news at nine.', 'watches'),
        ('The children (go / goes) to school by van.', 'go'), ('She (study / studies) at the university.', 'studies'), ('It (rain / rains) a lot in July.', 'rains'),
        ('I (get / gets) up at six.', 'get'), ('My brother (fix / fixes) computers.', 'fixes'), ('Birds (fly / flies) south in winter.', 'fly'),
        ('The shop (open / opens) at ten.', 'opens'),
    ]),
    fill('FG17', 'Write the verb', 'Write the verb in brackets in the present simple.', [
        ('Ali ______ English every evening. (learn)', 'learns', []), ('They ______ in a factory. (work)', 'work', []),
        ('She ______ her homework after lunch. (do)', 'does', []), ('My uncle ______ a shop in Rawalpindi. (have)', 'has', []),
        ('The baby ______ at night. (cry)', 'cries', []), ('We ______ prayers five times a day. (offer)', 'offer', []),
        ('The train ______ at 7:30. (leave)', 'leaves', []), ('He ______ his car every Sunday. (wash)', 'washes', []),
        ('You ______ very good English. (speak)', 'speak', []), ('My sister ______ to the gym twice a week. (go)', 'goes', []),
    ]),
]))

L.append(add('f-present-continuous', 'Present continuous: happening now', f"""
<p>Use the <b>present continuous</b> for something happening <b>now</b>, at this moment, or around now.</p>
<p>Form: <b>am / is / are + verb-ing</b>. <i>I <b>am reading</b>. She <b>is cooking</b>. They <b>are playing</b>.</i></p>
{ur('جو کام ابھی اس وقت ہو رہا ہو اس کے لیے am/is/are کے ساتھ فعل پر ing لگائیں۔ جیسے: وہ کھانا پکا رہی ہے = She is cooking۔ اردو کا "رہا ہے، رہی ہے، رہے ہیں"۔')}
<h3>Adding -ing</h3>
<ul><li>Most verbs: <i>read → reading, go → going</i></li><li>Ends in silent -e: drop the e: <i>write → writing, come → coming</i></li>
<li>Short verb, one vowel + one consonant: double the last letter: <i>sit → sitting, run → running, swim → swimming</i></li><li>-ie → -ying: <i>lie → lying, die → dying</i></li></ul>
<h3>Present simple or present continuous?</h3>
<table class="ftab"><thead><tr><th>Present simple (habit, fact)</th><th>Present continuous (now)</th></tr></thead><tbody>
<tr><td>He <b>drives</b> to work every day.</td><td>He <b>is driving</b> now; he can’t answer the phone.</td></tr>
<tr><td>I <b>teach</b> English.</td><td>Look! It <b>is raining</b>.</td></tr></tbody></table>
<p>Some verbs are not used in the -ing form for feelings and thoughts: <i>know, like, love, want, need, understand, believe, own</i>. Say <i>I <b>know</b> him</i>, not <s>I am knowing him</s>.</p>
{ur('کچھ افعال جیسے know, like, want, need, understand عام طور پر ing کے ساتھ نہیں آتے۔ I know کہیں، I am knowing نہیں۔')}
{mistakes([('I reading a book.', 'I am reading a book.'), ('She is write a letter.', 'She is writing a letter.'), ('He is siting.', 'He is sitting.'), ('I am wanting tea.', 'I want tea.'), ('Look! It rains.', 'Look! It is raining.')])}
<!--EX:FG18--><!--EX:FG19-->
""", [
    fill('FG18', 'Write the -ing form', 'Write the verb with -ing.', [
        ('come → ______', 'coming', []), ('run → ______', 'running', []), ('play → ______', 'playing', []), ('write → ______', 'writing', []),
        ('swim → ______', 'swimming', []), ('study → ______', 'studying', []), ('lie → ______', 'lying', []), ('make → ______', 'making', []),
        ('sit → ______', 'sitting', []), ('watch → ______', 'watching', []),
    ]),
    pick('FG19', 'Habit or now?', 'Choose present simple (habit, fact) or present continuous (now).', [
        ('Look! The bus (comes / is coming).', 'is coming'), ('I (go / am going) to the mosque every Friday.', 'go'),
        ('Please be quiet. The baby (sleeps / is sleeping).', 'is sleeping'), ('Water (boils / is boiling) at 100°C.', 'boils'),
        ('She (watches / is watching) TV right now.', 'is watching'), ('My father usually (drinks / is drinking) green tea.', 'drinks'),
        ('I (know / am knowing) the answer.', 'know'), ('Where are you? I (wait / am waiting) at the gate.', 'am waiting'),
        ('They (play / are playing) cricket every Sunday.', 'play'), ('Listen! Someone (knocks / is knocking) at the door.', 'is knocking'),
    ]),
]))

L.append(add('f-imperatives-can', 'Orders, requests and can', f"""
<h3>Giving instructions (imperative)</h3>
<p>To tell someone to do something, start with the verb: <i><b>Open</b> the door. <b>Sit</b> down. <b>Read</b> page ten.</i> To tell someone not to do something: <b>Don’t</b> + verb: <i><b>Don’t</b> run. <b>Don’t</b> be late.</i></p>
<p>Add <b>please</b> to be polite: <i>Please close the window.</i></p>
{ur('حکم یا ہدایت کے لیے جملہ فعل سے شروع ہوتا ہے: Sit down (بیٹھ جائیں)۔ منع کرنے کے لیے Don’t: Don’t run (مت دوڑیں)۔ ادب کے لیے please لگائیں۔')}
<h3>Can</h3>
<p><b>Can</b> means ability (able to) or permission. After <i>can</i>, use the verb with no -s and no <i>to</i>.</p>
<p><i>I <b>can swim</b>. She <b>can speak</b> three languages. He <b>can’t (cannot) drive</b>. <b>Can</b> I <b>sit</b> here? <b>Can</b> you <b>help</b> me?</i></p>
{ur('can کا مطلب ہے "سکتا ہے" یعنی صلاحیت یا اجازت۔ can کے بعد فعل سادہ شکل میں آتا ہے، نہ s نہ to۔ جیسے: She can swim (وہ تیر سکتی ہے)۔')}
{mistakes([('She can speaks English.', 'She can speak English.'), ('I can to drive.', 'I can drive.'), ('Not open the door.', 'Don’t open the door.'), ('Can you to help me?', 'Can you help me?')])}
<!--EX:FG20-->
""", [
    pick('FG20', 'Instructions and can', 'Choose the correct words.', [
        ('(Open / Opens) your books, please.', 'Open'), ('(Don’t / Not) talk in the library.', 'Don’t'),
        ('She can (speak / speaks) Punjabi.', 'speak'), ('I (can’t / don’t can) swim.', 'can’t'),
        ('(Can I / I can) use your phone?', 'Can I'), ('He can (to cook / cook) biryani.', 'cook'),
        ('(Be / Is) careful on the road.', 'Be'), ('(Don’t / Doesn’t) forget your ID card.', 'Don’t'),
        ('Can you (help / helping) me, please?', 'help'), ('My grandfather can’t (walks / walk) fast.', 'walk'),
    ]),
]))

L.append(add('f-read-present', 'Reading 1: my day', f"""
<p>Read the short passage. Then answer the questions. Look for the present simple verbs.</p>
<div class="passage"><p>My name is Hamid. I am twenty-two years old and I live in Gujranwala with my parents and two sisters. I work in an office in the city. Every day I get up at six o’clock. I offer prayers and then I have breakfast with my family. I usually eat paratha and drink tea. I go to work by bus. The bus takes forty minutes. My office opens at nine. I work on a computer all day. In the evening I study English for one hour, because I want to pass the CSS exam. My younger sister helps me with new words. On Sundays I don’t work. I play cricket with my friends.</p></div>
{ur('یہ ایک سادہ عبارت ہے۔ اسے دھیان سے پڑھیں، پھر سوالات کے جواب دیں۔ مشکل لفظ: offer prayers = نماز پڑھنا، takes forty minutes = چالیس منٹ لگتے ہیں۔')}
<!--EX:FR1-->
""", [
    mcq('FR1', 'Questions on the passage', 'Choose the correct answer from the passage.', [
        ('Where does Hamid live?', ['In Lahore', 'In Gujranwala', 'In Sialkot', 'In Multan'], 1),
        ('What time does he get up?', ['At five', 'At six', 'At seven', 'At nine'], 1),
        ('How does he go to work?', ['By car', 'On foot', 'By bus', 'By train'], 2),
        ('How long does the bus take?', ['Thirty minutes', 'One hour', 'Forty minutes', 'Twenty minutes'], 2),
        ('Why does he study English?', ['For his job', 'To pass the CSS exam', 'To travel abroad', 'For his sister'], 1),
        ('Who helps him with new words?', ['His father', 'His friend', 'His younger sister', 'His teacher'], 2),
        ('What does he do on Sundays?', ['He works', 'He studies all day', 'He plays cricket', 'He visits Lahore'], 2),
        ('Which sentence from the passage is a habit?', ['I am twenty-two years old.', 'I usually eat paratha.', 'My name is Hamid.', 'I live with my parents.'], 1),
    ]),
]))

L.append(add('f-test-3', 'Level 3 test: the present', f"""
<p>This test checks Level 3: present simple, present continuous, instructions and <i>can</i>. Aim for 60% or more.</p>
{ur('یہ ٹیسٹ لیول 3 پر ہے: present simple، present continuous، حکم اور can۔')}
<!--EX:FT3-->
""", [
    mcq('FT3', 'Level 3 test (20 questions)', 'Choose the correct answer.', [
        ('My brother ______ in Dubai.', ['work', 'works', 'working', 'is work'], 1),
        ('She ______ English at a college.', ['teach', 'teachs', 'teaches', 'teaching'], 2),
        ('They ______ to the market on Saturdays.', ['goes', 'go', 'going', 'is going'], 1),
        ('Look! The children ______ in the rain.', ['play', 'plays', 'are playing', 'is playing'], 2),
        ('I ______ the answer now.', ['know', 'am knowing', 'knows', 'knowing'], 0),
        ('He ______ coffee; he prefers tea.', ['don’t drink', 'doesn’t drink', 'not drink', 'isn’t drink'], 1),
        ('______ she ______ in a hospital?', ['Do / work', 'Does / works', 'Does / work', 'Is / work'], 2),
        ('Please be quiet. I ______.', ['study', 'studies', 'am studying', 'is studying'], 2),
        ('The -ing form of "run" is ______.', ['runing', 'running', 'runeing', 'runnig'], 1),
        ('The -ing form of "make" is ______.', ['makeing', 'making', 'makking', 'maked'], 1),
        ('Which sentence is correct?', ['She always is late.', 'She is always late.', 'Always she is late.', 'She is late always is.'], 1),
        ('Which sentence is correct?', ['He can speaks Urdu.', 'He can to speak Urdu.', 'He can speak Urdu.', 'He cans speak Urdu.'], 2),
        ('______ smoke in the hospital.', ['Not', 'No', 'Don’t', 'Doesn’t'], 2),
        ('The earth ______ around the sun.', ['go', 'is going', 'goes', 'going'], 2),
        ('What ______ you doing?', ['do', 'are', 'is', 'does'], 1),
        ('My mother ______ dinner at the moment.', ['cooks', 'is cooking', 'cook', 'are cooking'], 1),
        ('She ______ her teeth twice a day.', ['brush', 'brushs', 'brushes', 'brushing'], 2),
        ('The baby ______ when he is hungry.', ['cry', 'crys', 'cries', 'is crying always'], 2),
        ('______ you help me with this bag?', ['Can', 'Are', 'Does', 'Is'], 0),
        ('Which sentence is about now?', ['I drink tea every day.', 'I am drinking tea.', 'I often drink tea.', 'I never drink tea.'], 1),
    ]),
]))
LEVELS.append(('The present', 'Present simple, present continuous, instructions and can, and a first reading passage.', L))

# =============================================================== LEVEL 4: The past
L = []
L.append(add('f-was-were', 'Was and were: the past of am, is, are', f"""
<p>The past of <b>am</b> and <b>is</b> is <b>was</b>. The past of <b>are</b> is <b>were</b>.</p>
<table class="ftab"><thead><tr><th>Now</th><th>Past</th><th>Example</th><th lang="ur">اردو</th></tr></thead><tbody>
<tr><td>I am</td><td>I was</td><td>I was at home yesterday.</td><td lang="ur" dir="rtl">میں کل گھر پر تھا۔</td></tr>
<tr><td>he / she / it is</td><td>he / she / it was</td><td>She was ill last week.</td><td lang="ur" dir="rtl">وہ پچھلے ہفتے بیمار تھی۔</td></tr>
<tr><td>you / we / they are</td><td>you / we / they were</td><td>They were in Murree in June.</td><td lang="ur" dir="rtl">وہ جون میں مری میں تھے۔</td></tr></tbody></table>
<p>Negative: <i>was not (wasn’t), were not (weren’t)</i>. Question: <i><b>Was</b> he at school? <b>Were</b> you happy?</i></p>
<p>Past time words: <i>yesterday, last night, last week, last year, two days ago, in 2020, then</i>.</p>
{ur('ماضی میں am اور is کی جگہ was، اور are کی جگہ were آتا ہے۔ اردو کا "تھا، تھی، تھے"۔ ماضی کے الفاظ: yesterday (کل)، last week (پچھلے ہفتے)، ago (پہلے)۔')}
{mistakes([('I were tired.', 'I was tired.'), ('They was at the wedding.', 'They were at the wedding.'), ('He is ill yesterday.', 'He was ill yesterday.'), ('You was right.', 'You were right.')])}
<!--EX:FG21-->
""", [
    pick('FG21', 'Was or were?', 'Choose was or were.', [
        ('I (was / were) in Karachi last month.', 'was'), ('The shops (was / were) closed on Eid.', 'were'), ('It (was / were) very hot yesterday.', 'was'),
        ('We (was / were) late for the class.', 'were'), ('My grandfather (was / were) a teacher.', 'was'), ('(Was / Were) you at home last night?', 'Were'),
        ('The questions (was / were) easy.', 'were'), ('She (wasn’t / weren’t) at the meeting.', 'wasn’t'), ('Ali and Usman (was / were) in the same class.', 'were'),
        ('(Was / Were) the exam difficult?', 'Was'),
    ]),
]))

L.append(add('f-past-simple-regular', 'Past simple: regular verbs (-ed)', f"""
<p>Use the <b>past simple</b> for an action that started and finished in the past. Most verbs add <b>-ed</b>, and the same form is used for every person (I, you, he, she, we, they).</p>
<p><i>I <b>worked</b> late yesterday. She <b>cooked</b> dinner. They <b>played</b> hockey last Sunday.</i></p>
{ur('ماضی کے مکمل کام کے لیے زیادہ تر افعال پر ed لگتا ہے، اور یہ ہر شخص کے لیے ایک جیسا ہوتا ہے۔ جیسے: میں نے کل کام کیا = I worked yesterday۔')}
<table class="ftab"><thead><tr><th>Rule</th><th>Verb</th><th>Past</th></tr></thead><tbody>
<tr><td>Most verbs: add -ed</td><td>work, play, watch</td><td>worked, played, watched</td></tr>
<tr><td>Ends in -e: add -d</td><td>live, like, arrive</td><td>lived, liked, arrived</td></tr>
<tr><td>Consonant + y: -ied</td><td>study, carry, try</td><td>studied, carried, tried</td></tr>
<tr><td>Short verb, one vowel + one consonant: double</td><td>stop, plan, drop</td><td>stopped, planned, dropped</td></tr></tbody></table>
<h3>Negatives and questions: did</h3>
<p>Use <b>did</b> for every person, and then the plain verb (no -ed): <i>I <b>didn’t work</b>. <b>Did</b> she <b>cook</b>? Where <b>did</b> you <b>live</b>?</i></p>
{ur('منفی اور سوال کے لیے ہر شخص کے ساتھ did آتا ہے اور اس کے بعد فعل سادہ شکل میں، بغیر ed۔ جیسے: Did you watch the match? (کیا آپ نے میچ دیکھا؟)')}
{mistakes([('I didn’t worked.', 'I didn’t work.'), ('Did she called you?', 'Did she call you?'), ('He studyed hard.', 'He studied hard.'), ('The car stoped.', 'The car stopped.'), ('I watch a film yesterday.', 'I watched a film yesterday.')])}
<!--EX:FG22--><!--EX:FG23-->
""", [
    fill('FG22', 'Write the past form', 'Write the past simple of the verb in brackets.', [
        ('We ______ to the radio last night. (listen)', 'listened', []), ('She ______ in Peshawar as a child. (live)', 'lived', []),
        ('He ______ for the exam all night. (study)', 'studied', []), ('The bus ______ near the hospital. (stop)', 'stopped', []),
        ('I ______ my friend on Eid. (visit)', 'visited', []), ('They ______ the match on TV. (watch)', 'watched', []),
        ('The train ______ late. (arrive)', 'arrived', []), ('My father ______ the heavy box. (carry)', 'carried', []),
        ('We ______ our trip carefully. (plan)', 'planned', []), ('She ______ the door. (open)', 'opened', []),
    ]),
    pick('FG23', 'Questions and negatives with did', 'Choose the correct words.', [
        ('I didn’t (call / called) him.', 'call'), ('(Did / Do) you see the news last night?', 'Did'),
        ('Did she (finish / finished) her work?', 'finish'), ('We (didn’t / don’t) go out yesterday.', 'didn’t'),
        ('Where did they (stay / stayed) in Lahore?', 'stay'), ('He (didn’t / wasn’t) like the food.', 'didn’t'),
        ('Did it (rain / rained) last night?', 'rain'), ('What did you (cook / cooked) for dinner?', 'cook'),
        ('She didn’t (answer / answered) the phone.', 'answer'), ('(Did / Was) your brother pass the test?', 'Did'),
    ]),
]))

L.append(add('f-irregular-verbs', 'Past simple: irregular verbs', f"""
<p>Many common verbs do not take -ed. Their past form is different, and you must learn it. Learn ten a day.</p>
<table class="ftab"><thead><tr><th>Verb</th><th>Past</th><th>Verb</th><th>Past</th><th>Verb</th><th>Past</th></tr></thead><tbody>
<tr><td>be</td><td>was / were</td><td>go</td><td>went</td><td>come</td><td>came</td></tr>
<tr><td>have</td><td>had</td><td>do</td><td>did</td><td>make</td><td>made</td></tr>
<tr><td>see</td><td>saw</td><td>get</td><td>got</td><td>give</td><td>gave</td></tr>
<tr><td>take</td><td>took</td><td>eat</td><td>ate</td><td>drink</td><td>drank</td></tr>
<tr><td>write</td><td>wrote</td><td>read</td><td>read (said “red”)</td><td>speak</td><td>spoke</td></tr>
<tr><td>buy</td><td>bought</td><td>bring</td><td>brought</td><td>think</td><td>thought</td></tr>
<tr><td>teach</td><td>taught</td><td>catch</td><td>caught</td><td>find</td><td>found</td></tr>
<tr><td>know</td><td>knew</td><td>leave</td><td>left</td><td>meet</td><td>met</td></tr>
<tr><td>sit</td><td>sat</td><td>stand</td><td>stood</td><td>run</td><td>ran</td></tr>
<tr><td>tell</td><td>told</td><td>say</td><td>said</td><td>sell</td><td>sold</td></tr>
<tr><td>put</td><td>put</td><td>cut</td><td>cut</td><td>pay</td><td>paid</td></tr>
<tr><td>begin</td><td>began</td><td>forget</td><td>forgot</td><td>lose</td><td>lost</td></tr>
<tr><td>sleep</td><td>slept</td><td>feel</td><td>felt</td><td>keep</td><td>kept</td></tr>
<tr><td>win</td><td>won</td><td>break</td><td>broke</td><td>fall</td><td>fell</td></tr></tbody></table>
{ur('یہ بے قاعدہ (irregular) افعال ہیں جن کے ماضی پر ed نہیں لگتا، انہیں یاد کرنا پڑتا ہے۔ روز دس فعل یاد کریں۔ یاد رکھیں: did کے بعد ہمیشہ سادہ شکل آتی ہے: Did you go? (کیا تم گئے؟)، Did you went? نہیں۔')}
{mistakes([('I goed to school.', 'I went to school.'), ('She buyed a dress.', 'She bought a dress.'), ('Did you went?', 'Did you go?'), ('He teached us.', 'He taught us.'), ('I didn’t saw him.', 'I didn’t see him.')])}
<!--EX:FG24--><!--EX:FG25-->
""", [
    fill('FG24', 'Irregular past forms 1', 'Write the past simple.', [
        ('go → ______', 'went', []), ('eat → ______', 'ate', []), ('buy → ______', 'bought', []), ('write → ______', 'wrote', []),
        ('see → ______', 'saw', []), ('take → ______', 'took', []), ('think → ______', 'thought', []), ('come → ______', 'came', []),
        ('give → ______', 'gave', []), ('teach → ______', 'taught', []),
    ]),
    fill('FG25', 'Irregular past forms in sentences', 'Write the past simple of the verb in brackets.', [
        ('I ______ my old teacher at the bank yesterday. (meet)', 'met', []), ('She ______ her purse on the bus. (lose)', 'lost', []),
        ('We ______ the electricity bill last week. (pay)', 'paid', []), ('He ______ me a funny story. (tell)', 'told', []),
        ('The children ______ well last night. (sleep)', 'slept', []), ('Pakistan ______ the match by ten runs. (win)', 'won', []),
        ('My father ______ the house in 2015. (sell)', 'sold', []), ('The class ______ at eight. (begin)', 'began', []),
        ('I ______ my phone in my bag. (find)', 'found', []), ('She ______ home at seven. (leave)', 'left', []),
    ]),
]))

L.append(add('f-past-continuous', 'Past continuous: was doing, were doing', f"""
<p>Use the <b>past continuous</b> for an action that was going on at a time in the past. Form: <b>was / were + verb-ing</b>.</p>
<p><i>At nine last night I <b>was watching</b> TV. They <b>were sleeping</b> when the phone rang.</i></p>
{ur('ماضی میں کسی وقت جاری کام کے لیے was/were کے ساتھ ing لگائیں۔ اردو کا "رہا تھا، رہے تھے"۔ جیسے: میں ٹی وی دیکھ رہا تھا = I was watching TV۔')}
<h3>Past continuous + past simple</h3>
<p>A longer action (past continuous) is interrupted by a short action (past simple): <i>I <b>was walking</b> home <b>when</b> it <b>started</b> to rain. <b>While</b> she <b>was cooking</b>, the lights <b>went</b> out.</i></p>
<p><i>When</i> usually goes with the short action; <i>while</i> goes with the longer action.</p>
{ur('لمبا جاری کام past continuous میں اور اچانک ہونے والا چھوٹا کام past simple میں۔ جیسے: میں گھر جا رہا تھا جب بارش شروع ہوئی۔')}
{mistakes([('I was watch TV.', 'I was watching TV.'), ('They was playing.', 'They were playing.'), ('When I was reaching home, it rained.', 'When I reached home, it was raining.'), ('While I walked, I was seeing a snake.', 'While I was walking, I saw a snake.')])}
<!--EX:FG26-->
""", [
    pick('FG26', 'Past simple or past continuous?', 'Choose the correct form.', [
        ('At eight last night we (had / were having) dinner.', 'were having'), ('I (was reading / read) when the guests arrived.', 'was reading'),
        ('She (fell / was falling) while she was running.', 'fell'), ('What (did you do / were you doing) at ten yesterday?', 'were you doing'),
        ('The phone rang while I (slept / was sleeping).', 'was sleeping'), ('They (were waiting / waited) for the bus when it started to rain.', 'were waiting'),
        ('He (broke / was breaking) his arm last year.', 'broke'), ('While we (were walking / walked) in the park, we saw a snake.', 'were walking'),
        ('I (saw / was seeing) an accident yesterday.', 'saw'), ('The children (were playing / played) outside when the storm came.', 'were playing'),
    ]),
]))

L.append(add('f-read-past', 'Reading 2: a trip to Murree', f"""
<p>Read the passage. It tells a story in the past. Then answer the questions.</p>
<div class="passage"><p>Last summer, my family went to Murree for three days. We left Lahore early in the morning and travelled by car. My father drove, and my mother made sandwiches for the journey. We reached Murree in the afternoon. It was cool and cloudy. On the first evening we walked on the Mall Road and ate hot corn. The next day we took the chair lift at Patriata. While we were going up, it started to rain, and my little brother was afraid. But the view was beautiful. On the last day we bought shawls for my grandmother. We came back home tired but very happy.</p></div>
{ur('یہ ماضی کی ایک کہانی ہے۔ ماضی کے افعال پر غور کریں: went, left, drove, made, reached۔ مشکل لفظ: journey = سفر، view = منظر، afraid = ڈرا ہوا۔')}
<!--EX:FR2-->
""", [
    mcq('FR2', 'Questions on the passage', 'Choose the correct answer from the passage.', [
        ('How long did the family stay in Murree?', ['Two days', 'Three days', 'One week', 'One day'], 1),
        ('How did they travel?', ['By bus', 'By train', 'By car', 'By air'], 2),
        ('Who made sandwiches?', ['The father', 'The mother', 'The writer', 'The grandmother'], 1),
        ('What was the weather like when they reached?', ['Hot and sunny', 'Cool and cloudy', 'Very windy', 'Snowy'], 1),
        ('What happened while they were going up in the chair lift?', ['It snowed', 'It started to rain', 'The lift stopped', 'They saw a bear'], 1),
        ('What did they buy for the grandmother?', ['Sweets', 'Shoes', 'Shawls', 'Corn'], 2),
        ('Which word in the passage is the past of "drive"?', ['driven', 'drove', 'drived', 'driving'], 1),
        ('"were going up" is in which tense?', ['Present simple', 'Past simple', 'Past continuous', 'Present continuous'], 2),
    ]),
]))

L.append(add('f-test-4', 'Level 4 test: the past', f"""
<p>This test checks Level 4: was/were, regular and irregular past simple, did in questions and negatives, and the past continuous. Aim for 60% or more.</p>
{ur('یہ ٹیسٹ لیول 4 پر ہے: was/were، ماضی کے باقاعدہ اور بے قاعدہ افعال، did اور past continuous۔')}
<!--EX:FT4-->
""", [
    mcq('FT4', 'Level 4 test (20 questions)', 'Choose the correct answer.', [
        ('I ______ ill yesterday.', ['am', 'was', 'were', 'is'], 1),
        ('They ______ at the airport at five.', ['was', 'is', 'were', 'be'], 2),
        ('She ______ to Islamabad last week.', ['go', 'goes', 'went', 'gone'], 2),
        ('We ______ a new car in 2024.', ['buyed', 'bought', 'buy', 'brought'], 1),
        ('Did you ______ the letter?', ['wrote', 'write', 'written', 'writes'], 1),
        ('He didn’t ______ the question.', ['understood', 'understand', 'understands', 'understanding'], 1),
        ('The past of "study" is ______.', ['studyed', 'studied', 'studed', 'studdied'], 1),
        ('The past of "stop" is ______.', ['stoped', 'stopped', 'stopt', 'stopping'], 1),
        ('The past of "teach" is ______.', ['teached', 'taught', 'thought', 'tought'], 1),
        ('I ______ TV when the lights went out.', ['watched', 'was watching', 'am watching', 'watch'], 1),
        ('While she was cooking, she ______ her hand.', ['was burning', 'burnt', 'burns', 'burn'], 1),
        ('______ your father at home last night?', ['Were', 'Was', 'Did', 'Is'], 1),
        ('Where ______ you go on Sunday?', ['were', 'was', 'did', 'do'], 2),
        ('Which sentence is correct?', ['I seen him yesterday.', 'I saw him yesterday.', 'I see him yesterday.', 'I did saw him yesterday.'], 1),
        ('Which sentence is correct?', ['They was very tired.', 'They were very tired.', 'They is very tired.', 'They be very tired.'], 1),
        ('She ______ her keys, so she couldn’t open the door.', ['lose', 'losed', 'lost', 'loosed'], 2),
        ('At ten last night we ______.', ['slept', 'were sleeping', 'was sleeping', 'sleep'], 1),
        ('He ______ me a gift on my birthday.', ['gived', 'gave', 'give', 'given'], 1),
        ('The children ______ football when it started to rain.', ['played', 'were playing', 'was playing', 'play'], 1),
        ('Which word tells past time?', ['tomorrow', 'now', 'yesterday', 'next week'], 2),
    ]),
]))
LEVELS.append(('The past', 'Was/were, regular and irregular past, did questions, past continuous and a story to read.', L))
