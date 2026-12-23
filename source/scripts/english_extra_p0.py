"""Foundation English: from zero (Justujuu, owner's request of 23 Dec 2026: a student with no English should become an
expert by this site alone). Lessons in very simple English with an Urdu help box (class "urh"), examples in English and
Urdu, common mistakes, and auto-marked exercises; every level ends with a level test. Exercise ids: FG grammar, FV
vocabulary, FR reading, FW writing, FC correction, FT level tests (areas in english_kit.AREA). Written fresh for Justujuu.
Levels 1-4 written 23 Dec 2026 (Stage 1); levels 5-8 and the final test the same day (Stage 2)."""
from english_kit import fill, pick, mcq, chapter, group, practice, write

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
        if x['kind'] == 'group':   # never show a pair side by side
            import random
            random.Random(x['id']).shuffle(x['words'])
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

# =============================================================== LEVEL 5: The future and modal verbs
L = []
L.append(add('f-future', 'The future: will, going to, and plans', f"""
<h3>Will</h3>
<p>Use <b>will + verb</b> for a quick decision made now, a promise, an offer, or a prediction (what we think will happen). The verb after <i>will</i> has no -s and no <i>to</i>.</p>
<p><i>The phone is ringing. I <b>will answer</b> it. I <b>will help</b> you, I promise. I think Pakistan <b>will win</b>. It <b>will</b> be cold tomorrow.</i></p>
<p>Negative: <b>will not = won’t</b>: <i>I won’t be late.</i> Question: <i><b>Will</b> you come to the wedding?</i></p>
{ur('will مستقبل کے لیے ہے: فوری فیصلہ، وعدہ، پیشکش یا اندازہ۔ اردو کا "گا، گی، گے"۔ جیسے: میں تمہاری مدد کروں گا = I will help you۔ will کے بعد فعل سادہ شکل میں آتا ہے۔')}
<h3>Be going to</h3>
<p>Use <b>am / is / are going to + verb</b> for a plan you have already made, or when you can see that something is about to happen.</p>
<p><i>I <b>am going to</b> apply for the CSS exam next year. Look at those black clouds. It <b>is going to</b> rain.</i></p>
<h3>Present continuous for fixed arrangements</h3>
<p>For a fixed plan with a time, we often use the present continuous: <i>I <b>am meeting</b> the doctor at five tomorrow. We <b>are flying</b> to Karachi on Monday.</i></p>
{ur('پہلے سے بنائے ہوئے ارادے کے لیے going to (میں اگلے سال CSS کا امتحان دینے والا ہوں)۔ طے شدہ پروگرام کے لیے present continuous (میں کل پانچ بجے ڈاکٹر سے مل رہا ہوں)۔')}
<p>Future time words: <i>tomorrow, next week, next year, soon, in two days, tonight, later</i>.</p>
{mistakes([('I will to go.', 'I will go.'), ('She will goes.', 'She will go.'), ('I going to study.', 'I am going to study.'), ('Will you to come?', 'Will you come?'), ('I will call you when I will reach.', 'I will call you when I reach.')])}
<p class="note">After <i>when, before, after, until, if</i> about the future, use the present simple: <i>I will call you <b>when I reach</b> home</i>, not <s>when I will reach</s>.</p>
<!--EX:FG27--><!--EX:FG28-->
""", [
    pick('FG27', 'Will or going to?', 'Choose the better form.', [
        ('I’m thirsty. — I (will / am going to) get you some water.', 'will'), ('We have bought the tickets. We (will / are going to) visit Hunza in June.', 'are going to'),
        ('Look at the sky! It (will / is going to) rain.', 'is going to'), ('I think the exam (will / is going to) be easy.', 'will'),
        ('Don’t worry, I (won’t / am not going to) tell anyone. I promise.', 'won’t'), ('She has saved money. She (will / is going to) buy a laptop.', 'is going to'),
        ('The bag is heavy. — Wait, I (will / am going to) carry it for you.', 'will'), ('Maybe it (will / is going to) snow in Murree this week, I am not sure.', 'will'),
        ('He is going to (study / studies) medicine.', 'study'), ('Will they (come / comes) to the party?', 'come'),
    ]),
    pick('FG28', 'Future forms in sentences', 'Choose the correct words.', [
        ('I will phone you when I (get / will get) home.', 'get'), ('If it (rains / will rain), we will stay inside.', 'rains'),
        ('We (are meeting / meet) the manager at 10 tomorrow.', 'are meeting'), ('She (will be / will is) twenty next month.', 'will be'),
        ('I (won’t / don’t will) forget your help.', 'won’t'), ('(Are you going to / Do you going to) apply for the job?', 'Are you going to'),
        ('The shop will open after the workers (finish / will finish) the repairs.', 'finish'), ('They (are going / going) to sell their car.', 'are going'),
        ('I promise I (will be / am being) on time.', 'will be'), ('Wait here until I (come / will come) back.', 'come'),
    ]),
]))

L.append(add('f-modals', 'Modal verbs: must, should, may, might, could, have to', f"""
<p><b>Modal verbs</b> are helping verbs that add a meaning such as duty, advice or possibility. After a modal, use the plain verb: no -s, no -ed, no <i>to</i>.</p>
<table class="ftab"><thead><tr><th>Modal</th><th>Meaning</th><th>Example</th><th lang="ur">اردو</th></tr></thead><tbody>
<tr><td>must</td><td>strong duty, a rule</td><td>You must wear a seat belt.</td><td lang="ur" dir="rtl">لازمی ہے / ضرور</td></tr>
<tr><td>mustn’t</td><td>it is not allowed</td><td>You mustn’t smoke here.</td><td lang="ur" dir="rtl">ہرگز نہیں، منع ہے</td></tr>
<tr><td>have to / has to</td><td>it is necessary (often a rule from outside)</td><td>She has to wear a uniform.</td><td lang="ur" dir="rtl">کرنا پڑتا ہے</td></tr>
<tr><td>don’t have to</td><td>it is not necessary</td><td>You don’t have to come on Sunday.</td><td lang="ur" dir="rtl">ضرورت نہیں</td></tr>
<tr><td>should</td><td>advice, the right thing</td><td>You should see a doctor.</td><td lang="ur" dir="rtl">چاہیے</td></tr>
<tr><td>may / might</td><td>maybe, possibility</td><td>It may rain. He might be late.</td><td lang="ur" dir="rtl">شاید</td></tr>
<tr><td>may</td><td>polite permission</td><td>May I come in?</td><td lang="ur" dir="rtl">کیا میں … سکتا ہوں؟</td></tr>
<tr><td>could</td><td>past ability; polite request</td><td>I could swim at five. Could you open the window?</td><td lang="ur" dir="rtl">سکتا تھا / کیا آپ … سکتے ہیں؟</td></tr>
<tr><td>would</td><td>polite offer or request</td><td>Would you like some tea?</td><td lang="ur" dir="rtl">کیا آپ … پسند کریں گے؟</td></tr></tbody></table>
{ur('Modal افعال کسی بات میں فرض، مشورہ، اجازت یا امکان کا مطلب شامل کرتے ہیں۔ ان کے بعد فعل ہمیشہ سادہ شکل میں آتا ہے۔ خاص فرق یاد رکھیں: mustn’t کا مطلب ہے "منع ہے"، جبکہ don’t have to کا مطلب ہے "ضروری نہیں"۔')}
{mistakes([('You must to go.', 'You must go.'), ('She should studies.', 'She should study.'), ('He can drives.', 'He can drive.'), ('You mustn’t come tomorrow; it is a holiday.', 'You don’t have to come tomorrow; it is a holiday.'), ('May you help me?', 'Could you help me?')])}
<!--EX:FG29--><!--EX:FG30-->
""", [
    pick('FG29', 'Choose the right modal', 'Choose the modal that fits the meaning.', [
        ('You have a high fever. You (should / might) see a doctor.', 'should'), ('Students (must / might) not use phones in the exam hall. It is a rule.', 'must'),
        ('Take an umbrella. It (might / must) rain.', 'might'), ('(May / Must) I use your pen?', 'May'),
        ('Tomorrow is a holiday, so we (don’t have to / mustn’t) go to the office.', 'don’t have to'), ('(Could / Should) you lower your voice, please?', 'Could'),
        ('When I was young, I (could / can) run very fast.', 'could'), ('(Would / Will) you like some biryani?', 'Would'),
        ('This is a hospital. You (mustn’t / don’t have to) make noise.', 'mustn’t'), ('My father (has to / have to) leave home at six for work.', 'has to'),
    ]),
    pick('FG30', 'The verb after a modal', 'Choose the correct form.', [
        ('She should (eat / eats) more fruit.', 'eat'), ('We must (to finish / finish) this today.', 'finish'), ('He might (come / came) later.', 'come'),
        ('You don’t have to (pay / paid) for this.', 'pay'), ('Could you (helping / help) me?', 'help'), ('They may (be / are) at home now.', 'be'),
        ('He has to (work / works) on Saturday.', 'work'), ('You should not (drive / driving) fast.', 'drive'), ('I can (speak / speaking) a little Pashto.', 'speak'),
        ('Would you (open / to open) the door, please?', 'open'),
    ]),
]))

L.append(add('f-read-future', 'Reading 3: plans for the future', f"""
<p>Read the passage about a student’s plans. Look for <i>will, going to</i> and the modal verbs. Then answer the questions.</p>
<div class="passage"><p>Ayesha is a final-year student at a college in Bahawalpur. Next year she is going to apply for the CSS exam. She knows that the exam is difficult, so she has made a plan. Every day she is going to read one English newspaper and write one paragraph. On Saturdays she will take a practice test. Her teacher says she should start with grammar, because good grammar makes every paper easier. Ayesha says, “I might fail the first time, but I will not give up.” Her parents support her. Her father says she does not have to worry about money for books; he will buy them. Before the exam she must also learn current affairs, so she is going to make notes every evening.</p></div>
{ur('مشکل لفظ: apply = درخواست دینا، give up = ہمت ہارنا، support = ساتھ دینا، current affairs = حالاتِ حاضرہ۔')}
<!--EX:FR3-->
""", [
    mcq('FR3', 'Questions on the passage', 'Choose the correct answer from the passage.', [
        ('Where does Ayesha study?', ['In Multan', 'In Bahawalpur', 'In Lahore', 'In Quetta'], 1),
        ('What is she going to do next year?', ['Get married', 'Apply for the CSS exam', 'Start a job', 'Go abroad'], 1),
        ('What will she do on Saturdays?', ['Visit her teacher', 'Take a practice test', 'Read novels', 'Rest'], 1),
        ('According to her teacher, what should she start with?', ['Current affairs', 'Essays', 'Grammar', 'Mathematics'], 2),
        ('What does Ayesha say she will not do?', ['Fail', 'Give up', 'Study', 'Read newspapers'], 1),
        ('Who will buy her books?', ['Her teacher', 'Her mother', 'Her father', 'The college'], 2),
        ('"She does not have to worry" means:', ['She must worry', 'It is not necessary for her to worry', 'She is not allowed to worry', 'She will worry'], 1),
        ('Which word in the passage shows possibility?', ['must', 'might', 'should', 'will'], 1),
    ]),
]))

L.append(add('f-test-5', 'Level 5 test: the future and modals', f"""
<p>This test checks Level 5: will, going to, the present continuous for plans, and the modal verbs. Aim for 60% or more.</p>
{ur('یہ ٹیسٹ لیول 5 پر ہے: مستقبل کے صیغے اور modal افعال۔')}
<!--EX:FT5-->
""", [
    mcq('FT5', 'Level 5 test (20 questions)', 'Choose the correct answer.', [
        ('I think it ______ hot tomorrow.', ['will be', 'will is', 'is going be', 'be'], 0),
        ('She ______ study law next year. She has decided.', ['is going to', 'going to', 'will to', 'goes to'], 0),
        ('The phone is ringing. I ______ it.', ['answer', 'will answer', 'am going answer', 'answered'], 1),
        ('I will call you when I ______ home.', ['will reach', 'reach', 'reached', 'reaching'], 1),
        ('______ you come to my wedding?', ['Do', 'Will', 'Are', 'Does'], 1),
        ('We ______ the dentist at four tomorrow; it is fixed.', ['meet', 'are meeting', 'met', 'will meeting'], 1),
        ('You ______ wear a helmet on a motorbike. It is the law.', ['must', 'might', 'could', 'would'], 0),
        ('You look tired. You ______ rest.', ['should', 'mustn’t', 'don’t have to', 'might not'], 0),
        ('It ______ rain later, but I am not sure.', ['must', 'might', 'has to', 'should'], 1),
        ('______ I sit here?', ['Must', 'May', 'Should', 'Will'], 1),
        ('Tomorrow is Sunday. You ______ go to school.', ['mustn’t', 'don’t have to', 'can’t', 'shouldn’t'], 1),
        ('You ______ park here. The sign says No Parking.', ['mustn’t', 'don’t have to', 'might', 'could'], 0),
        ('She should ______ harder.', ['works', 'work', 'to work', 'worked'], 1),
        ('He has to ______ early.', ['leaves', 'left', 'leave', 'leaving'], 2),
        ('When I was a child, I ______ climb trees.', ['can', 'could', 'may', 'must'], 1),
        ('______ you like a cup of tea?', ['Will', 'Would', 'Do', 'Are'], 1),
        ('Look at that car! It ______ hit the wall.', ['is going to', 'will to', 'goes', 'going'], 0),
        ('My sister ______ get up at five every day for her job.', ['have to', 'has to', 'must to', 'should to'], 1),
        ('I ______ tell your secret. I promise.', ['won’t', 'don’t', 'am not', 'not will'], 0),
        ('Which sentence is correct?', ['He might comes late.', 'He might come late.', 'He might to come late.', 'He mights come late.'], 1),
    ]),
]))
LEVELS.append(('The future and modal verbs', 'Will and going to, plans, and must, should, may, might, could, have to.', L))

# =============================================================== LEVEL 6: Present perfect and describing
L = []
L.append(add('f-present-perfect', 'Present perfect: have done, has done', f"""
<p>The <b>present perfect</b> joins the past to now. Form: <b>have / has + past participle</b> (the third form of the verb).</p>
<p><i>I <b>have finished</b> my work. She <b>has gone</b> to Lahore. We <b>have lived</b> here for ten years.</i></p>
{ur('Present perfect ماضی کو حال سے جوڑتا ہے: کام ہو چکا ہے اور اس کا اثر اب بھی ہے۔ have/has کے ساتھ فعل کی تیسری شکل۔ اردو کا "چکا ہے، چکی ہے"۔ جیسے: میں نے اپنا کام ختم کر لیا ہے = I have finished my work۔')}
<h3>When to use it</h3>
<ul><li>Experience in your life, with no time given: <i>I <b>have visited</b> Gilgit. <b>Have</b> you ever <b>eaten</b> sushi? I <b>have never seen</b> snow.</i></li>
<li>A past action with a result now: <i>I <b>have lost</b> my keys</i> (I cannot open the door now).</li>
<li>Something that started in the past and is still true, with <b>since</b> and <b>for</b>: <i>She <b>has worked</b> here <b>since</b> 2020. They <b>have been</b> friends <b>for</b> five years.</i></li>
<li>With <b>just, already, yet</b>: <i>He has <b>just</b> left. I have <b>already</b> paid. Have you finished <b>yet</b>? I haven’t eaten <b>yet</b>.</i></li></ul>
<p><b>Since</b> + a point in time (since Monday, since 2020, since morning). <b>For</b> + a length of time (for two hours, for three years, for a long time).</p>
{ur('since کے ساتھ وقت کا آغاز (since 2020 یعنی 2020 سے)۔ for کے ساتھ وقت کا دورانیہ (for five years یعنی پانچ سال سے)۔')}
<h3>Third forms to learn</h3>
<table class="ftab"><thead><tr><th>Verb</th><th>Past</th><th>Third form</th><th>Verb</th><th>Past</th><th>Third form</th></tr></thead><tbody>
<tr><td>go</td><td>went</td><td>gone</td><td>see</td><td>saw</td><td>seen</td></tr>
<tr><td>do</td><td>did</td><td>done</td><td>eat</td><td>ate</td><td>eaten</td></tr>
<tr><td>write</td><td>wrote</td><td>written</td><td>take</td><td>took</td><td>taken</td></tr>
<tr><td>give</td><td>gave</td><td>given</td><td>speak</td><td>spoke</td><td>spoken</td></tr>
<tr><td>be</td><td>was / were</td><td>been</td><td>break</td><td>broke</td><td>broken</td></tr>
<tr><td>know</td><td>knew</td><td>known</td><td>begin</td><td>began</td><td>begun</td></tr>
<tr><td>buy</td><td>bought</td><td>bought</td><td>make</td><td>made</td><td>made</td></tr>
<tr><td>come</td><td>came</td><td>come</td><td>forget</td><td>forgot</td><td>forgotten</td></tr>
<tr><td>work (regular)</td><td>worked</td><td>worked</td><td>live (regular)</td><td>lived</td><td>lived</td></tr></tbody></table>
{mistakes([('I have went there.', 'I have gone there.'), ('She has wrote a letter.', 'She has written a letter.'), ('I live here since 2015.', 'I have lived here since 2015.'), ('I have seen him yesterday.', 'I saw him yesterday.'), ('He has finished his work for two hours.', 'He finished his work two hours ago.')])}
<!--EX:FG31--><!--EX:FG32--><!--EX:FG33-->
""", [
    fill('FG31', 'Third forms', 'Write the third form (past participle) of each verb.', [
        ('go → ______', 'gone', []), ('write → ______', 'written', []), ('see → ______', 'seen', []), ('eat → ______', 'eaten', []),
        ('take → ______', 'taken', []), ('speak → ______', 'spoken', []), ('break → ______', 'broken', []), ('forget → ______', 'forgotten', []),
        ('do → ______', 'done', []), ('be → ______', 'been', []),
    ]),
    pick('FG32', 'Since or for?', 'Choose since (a starting point) or for (a length of time).', [
        ('I have known him (since / for) 2018.', 'since'), ('She has been ill (since / for) three days.', 'for'), ('We have waited (since / for) two hours.', 'for'),
        ('He has worked here (since / for) January.', 'since'), ('They have lived in Quetta (since / for) a long time.', 'for'), ('I haven’t eaten (since / for) morning.', 'since'),
        ('It has rained (since / for) Monday.', 'since'), ('My uncle has been a teacher (since / for) twenty years.', 'for'), ('I have studied English (since / for) I was ten.', 'since'),
        ('The shop has been closed (since / for) a week.', 'for'),
    ]),
    pick('FG33', 'Present perfect or past simple?', 'Choose the correct form. A finished past time (yesterday, in 2020, ago) needs the past simple.', [
        ('I (have seen / saw) that film last night.', 'saw'), ('I (have seen / saw) that film three times in my life.', 'have seen'),
        ('She (has lost / lost) her phone. She can’t call you now.', 'has lost'), ('We (have visited / visited) Lahore in 2022.', 'visited'),
        ('(Have you ever been / Did you ever be) to Karachi?', 'Have you ever been'), ('He (has left / left) the office two hours ago.', 'left'),
        ('I (have just finished / just finished yesterday) my homework.', 'have just finished'), ('They (have lived / lived) here since 2010.', 'have lived'),
        ('When (have you arrived / did you arrive)?', 'did you arrive'), ('I haven’t paid the bill (yet / already).', 'yet'),
    ]),
]))

L.append(add('f-comparatives', 'Comparing: bigger, the biggest, more beautiful', f"""
<p>To compare two things, use the <b>comparative</b> + <b>than</b>. To say something is the top of a group, use <b>the</b> + <b>superlative</b>.</p>
<table class="ftab"><thead><tr><th>Rule</th><th>Adjective</th><th>Comparative</th><th>Superlative</th></tr></thead><tbody>
<tr><td>Short words: -er, -est</td><td>tall, old, cheap</td><td>taller, older, cheaper</td><td>the tallest, the oldest, the cheapest</td></tr>
<tr><td>Ends in -e: -r, -st</td><td>large, nice</td><td>larger, nicer</td><td>the largest, the nicest</td></tr>
<tr><td>One vowel + one consonant: double</td><td>big, hot, thin</td><td>bigger, hotter, thinner</td><td>the biggest, the hottest, the thinnest</td></tr>
<tr><td>Ends in consonant + y: -ier, -iest</td><td>easy, happy, busy</td><td>easier, happier, busier</td><td>the easiest, the happiest, the busiest</td></tr>
<tr><td>Long words: more, most</td><td>beautiful, important, expensive</td><td>more beautiful, more important</td><td>the most beautiful, the most important</td></tr>
<tr><td>Special</td><td>good, bad, far</td><td>better, worse, farther / further</td><td>the best, the worst, the farthest</td></tr></tbody></table>
<p><i>K2 is <b>higher than</b> Nanga Parbat. Karachi is <b>the largest</b> city in Pakistan. This book is <b>more useful than</b> that one.</i></p>
<p><b>as … as</b> means equal: <i>Ali is <b>as tall as</b> his father. This test is <b>not as hard as</b> the last one.</i></p>
{ur('دو چیزوں کا موازنہ: لفظ پر er لگا کر than (سے زیادہ)۔ سب سے زیادہ کے لیے the اور est۔ لمبے الفاظ کے ساتھ more اور most۔ good کا better اور best، bad کا worse اور worst۔ برابری کے لیے as … as۔')}
{mistakes([('more taller', 'taller'), ('He is taller from me.', 'He is taller than me.'), ('the most best', 'the best'), ('gooder', 'better'), ('Karachi is largest city.', 'Karachi is the largest city.')])}
<!--EX:FG34--><!--EX:FG35-->
""", [
    fill('FG34', 'Write the comparative', 'Write the comparative form of the word in brackets (one or two words).', [
        ('A bus is ______ than a car. (big)', 'bigger', []), ('July is ______ than March in Lahore. (hot)', 'hotter', []),
        ('This question is ______ than that one. (easy)', 'easier', []), ('Gold is ______ than silver. (expensive)', 'more expensive', []),
        ('My health is ______ now. (good)', 'better', []), ('The traffic is ______ today than yesterday. (bad)', 'worse', []),
        ('Your bag is ______ than mine. (heavy)', 'heavier', []), ('Islamabad is ______ than Karachi. (quiet)', 'quieter', ['more quiet']),
        ('English is ______ for your career than you think. (important)', 'more important', []), ('He is ______ than his brother. (young)', 'younger', []),
    ]),
    pick('FG35', 'Comparative or superlative?', 'Choose the correct form.', [
        ('K2 is the (higher / highest) mountain in Pakistan.', 'highest'), ('My house is (smaller / smallest) than yours.', 'smaller'),
        ('This is the (better / best) day of my life.', 'best'), ('Ahmed is (more / most) careful than Bilal.', 'more'),
        ('Who is the (more / most) famous poet of Urdu?', 'most'), ('Today is (colder / coldest) than yesterday.', 'colder'),
        ('She is as (clever / cleverer) as her sister.', 'clever'), ('That was the (worse / worst) film I have ever seen.', 'worst'),
        ('A plane is (faster / fastest) than a train.', 'faster'), ('The Indus is the (longer / longest) river in Pakistan.', 'longest'),
    ]),
]))

L.append(add('f-adverbs', 'Adverbs: how we do things', f"""
<p>An <b>adjective</b> describes a noun (a <i>careful</i> driver). An <b>adverb</b> describes a verb: how someone does something (he drives <i>carefully</i>).</p>
<p>Most adverbs are adjective + <b>-ly</b>: <i>slow → slowly, quick → quickly, careful → carefully, easy → easily, happy → happily</i>.</p>
<p>Special adverbs: <i>good → <b>well</b>, fast → <b>fast</b>, hard → <b>hard</b>, late → <b>late</b>, early → <b>early</b></i>. (<i>Hardly</i> means "almost not", a different word.)</p>
{ur('صفت (adjective) اسم کی خوبی بتاتی ہے: a careful driver (محتاط ڈرائیور)۔ متعلق فعل (adverb) کام کا طریقہ بتاتا ہے: he drives carefully (وہ احتیاط سے گاڑی چلاتا ہے)۔ زیادہ تر adverb میں ly لگتا ہے۔ good کا adverb ہے well۔')}
<p>The adverb usually comes after the verb, or after the object: <i>She speaks English <b>well</b>. He finished the work <b>quickly</b>.</i></p>
<p>After <i>be, look, feel, seem, taste, smell</i>, use an adjective: <i>You look <b>tired</b>. The food tastes <b>good</b>. I feel <b>happy</b>.</i></p>
{mistakes([('He speaks English very good.', 'He speaks English very well.'), ('She drives careful.', 'She drives carefully.'), ('He works hardly.', 'He works hard.'), ('I feel badly.', 'I feel bad.'), ('He speaks well English.', 'He speaks English well.')])}
<!--EX:FG36-->
""", [
    pick('FG36', 'Adjective or adverb?', 'Choose the correct word.', [
        ('He is a (slow / slowly) walker.', 'slow'), ('He walks (slow / slowly).', 'slowly'), ('She sings (beautiful / beautifully).', 'beautifully'),
        ('You speak Urdu very (good / well).', 'well'), ('The soup tastes (good / well).', 'good'), ('Please drive (careful / carefully).', 'carefully'),
        ('He works very (hard / hardly).', 'hard'), ('The students answered (correct / correctly).', 'correctly'), ('You look (happy / happily) today.', 'happy'),
        ('The train arrived (late / lately).', 'late'),
    ]),
]))

L.append(add('f-test-6', 'Level 6 test: present perfect and describing', f"""
<p>This test checks Level 6: the present perfect, since and for, present perfect or past simple, comparatives and superlatives, and adverbs. Aim for 60% or more.</p>
{ur('یہ ٹیسٹ لیول 6 پر ہے: present perfect، since/for، موازنہ اور adverbs۔')}
<!--EX:FT6-->
""", [
    mcq('FT6', 'Level 6 test (20 questions)', 'Choose the correct answer.', [
        ('I ______ my homework. Can I go out now?', ['have finished', 'finish', 'has finished', 'finishing'], 0),
        ('She ______ to Dubai. She is not here now.', ['has gone', 'have gone', 'has went', 'gone'], 0),
        ('We have lived here ______ 2019.', ['for', 'since', 'from', 'ago'], 1),
        ('He has been ill ______ a week.', ['since', 'for', 'ago', 'from'], 1),
        ('I ______ him yesterday.', ['have seen', 'saw', 'has seen', 'seen'], 1),
        ('______ you ever ______ to Swat?', ['Did / be', 'Have / been', 'Have / went', 'Are / been'], 1),
        ('I haven’t finished ______.', ['already', 'yet', 'just', 'since'], 1),
        ('The third form of "write" is ______.', ['wrote', 'written', 'writed', 'writing'], 1),
        ('The third form of "break" is ______.', ['broke', 'breaked', 'broken', 'braken'], 2),
        ('Lahore is ______ than Sialkot.', ['big', 'bigger', 'biggest', 'more big'], 1),
        ('This is the ______ building in the city.', ['tall', 'taller', 'tallest', 'most tall'], 2),
        ('Her English is ______ than mine.', ['gooder', 'better', 'best', 'more good'], 1),
        ('This is the ______ important lesson.', ['more', 'most', 'much', 'very'], 1),
        ('Ali is as tall ______ his brother.', ['than', 'as', 'like', 'so'], 1),
        ('He is taller ______ me.', ['from', 'then', 'than', 'that'], 2),
        ('She speaks English very ______.', ['good', 'well', 'better', 'goodly'], 1),
        ('Please walk ______; the floor is wet.', ['careful', 'carefully', 'care', 'more careful'], 1),
        ('The food smells ______.', ['nicely', 'nice', 'nicer than', 'well'], 1),
        ('He has worked here ______ ten years.', ['since', 'for', 'ago', 'during'], 1),
        ('Which sentence is correct?', ['I have bought a car last month.', 'I bought a car last month.', 'I have buy a car last month.', 'I buyed a car last month.'], 1),
    ]),
]))
LEVELS.append(('Present perfect and describing', 'Have done, since and for, comparing things, and adverbs.', L))

# =============================================================== LEVEL 7: Everyday English
L = []
L.append(add('f-countable', 'Countable and uncountable: some, any, much, many', f"""
<p><b>Countable</b> nouns can be counted: <i>one book, two books; an egg, six eggs</i>. <b>Uncountable</b> nouns cannot be counted one by one and have no plural: <i>water, milk, rice, sugar, money, information, advice, news, furniture, luggage, homework, traffic</i>.</p>
{ur('جو چیزیں گنی جا سکیں وہ countable ہیں (کتاب، انڈا)۔ جو گنی نہ جا سکیں وہ uncountable ہیں (پانی، چاول، معلومات، مشورہ)۔ uncountable کی جمع نہیں بنتی: advices اور informations غلط ہیں۔')}
<table class="ftab"><thead><tr><th>Word</th><th>Countable (books)</th><th>Uncountable (water)</th></tr></thead><tbody>
<tr><td>a / an</td><td>a book</td><td>✗ (say: a glass of water, a piece of advice)</td></tr>
<tr><td>some (positive)</td><td>some books</td><td>some water</td></tr>
<tr><td>any (questions and negatives)</td><td>Are there any books? There aren’t any books.</td><td>Is there any water? There isn’t any water.</td></tr>
<tr><td>many / much (how many? how much?)</td><td>many books, How many books?</td><td>much water, How much water?</td></tr>
<tr><td>a few / a little (a small amount)</td><td>a few books</td><td>a little water</td></tr>
<tr><td>a lot of (a large amount)</td><td>a lot of books</td><td>a lot of water</td></tr></tbody></table>
<p class="note">Use <i>some</i> in a question when you offer or ask for something: <i>Would you like <b>some</b> tea? Can I have <b>some</b> water?</i></p>
{ur('countable کے ساتھ many اور a few، uncountable کے ساتھ much اور a little۔ مثبت جملے میں some، سوال اور منفی میں any۔ a lot of دونوں کے ساتھ آتا ہے۔')}
{mistakes([('many informations', 'a lot of information'), ('an advice', 'a piece of advice'), ('How much students?', 'How many students?'), ('I don’t have some money.', 'I don’t have any money.'), ('The news are good.', 'The news is good.')])}
<!--EX:FG37--><!--EX:FG38-->
""", [
    pick('FG37', 'Much or many? A few or a little?', 'Choose the correct word.', [
        ('How (much / many) sugar do you want?', 'much'), ('How (much / many) children are in the class?', 'many'), ('There isn’t (much / many) time.', 'much'),
        ('I have (a few / a little) friends in Karachi.', 'a few'), ('Add (a few / a little) salt.', 'a little'), ('She doesn’t have (much / many) money.', 'much'),
        ('There were (much / many) people at the jalsa.', 'many'), ('We need (a few / a little) chairs.', 'a few'), ('He gave me (a few / a little) advice.', 'a little'),
        ('How (much / many) bags do you have?', 'many'),
    ]),
    pick('FG38', 'Some or any? Countable or not?', 'Choose the correct words.', [
        ('There is (some / any) milk in the jug.', 'some'), ('Are there (some / any) letters for me?', 'any'), ('I don’t have (some / any) questions.', 'any'),
        ('Would you like (some / any) tea?', 'some'), ('She gave me some useful (information / informations).', 'information'), ('He bought new (furniture / furnitures).', 'furniture'),
        ('Can I give you (an advice / some advice)?', 'some advice'), ('The news (is / are) on at nine.', 'is'), ('I have a lot of (homework / homeworks) today.', 'homework'),
        ('There aren’t (some / any) eggs in the fridge.', 'any'),
    ]),
]))

L.append(add('f-prepositions-place', 'Where things are: in, on, at, under, between', f"""
<table class="ftab"><thead><tr><th>Word</th><th>Meaning</th><th>Example</th><th lang="ur">اردو</th></tr></thead><tbody>
<tr><td>in</td><td>inside</td><td>The pen is in the bag. She lives in Peshawar.</td><td lang="ur" dir="rtl">میں، اندر</td></tr>
<tr><td>on</td><td>touching a surface</td><td>The book is on the table. The picture is on the wall.</td><td lang="ur" dir="rtl">پر، اوپر</td></tr>
<tr><td>at</td><td>a point or a place where something happens</td><td>He is at the door. I am at work / at school / at home.</td><td lang="ur" dir="rtl">پر (کسی مقام پر)</td></tr>
<tr><td>under</td><td>below</td><td>The cat is under the bed.</td><td lang="ur" dir="rtl">نیچے</td></tr>
<tr><td>next to / beside</td><td>at the side</td><td>The bank is next to the post office.</td><td lang="ur" dir="rtl">ساتھ، برابر میں</td></tr>
<tr><td>between</td><td>in the middle of two</td><td>The mosque is between the school and the park.</td><td lang="ur" dir="rtl">درمیان</td></tr>
<tr><td>in front of / behind</td><td>before / at the back of</td><td>The car is in front of the house. The garden is behind it.</td><td lang="ur" dir="rtl">سامنے / پیچھے</td></tr>
<tr><td>opposite</td><td>facing, across from</td><td>The hospital is opposite the bus stop.</td><td lang="ur" dir="rtl">آمنے سامنے</td></tr>
<tr><td>to / into / from</td><td>movement</td><td>I go to the office. She came into the room. He is from Swat.</td><td lang="ur" dir="rtl">کی طرف / کے اندر / سے</td></tr></tbody></table>
{ur('جگہ بتانے کے لیے: in (اندر)، on (سطح پر)، at (کسی مقام پر)۔ حرکت کے لیے to (کی طرف)، into (کے اندر)، from (سے)۔ خیال رکھیں: go home کہتے ہیں، go to home نہیں۔')}
<p>Common fixed phrases: <i>at home, at work, at school, at the bus stop, in bed, in hospital, on the bus, on the train, in a car, on the floor, on page 10, in the picture</i>. Note: <i>go <b>home</b></i> (no <i>to</i>).</p>
{mistakes([('He is in the bus.', 'He is on the bus.'), ('I am going to home.', 'I am going home.'), ('She lives at Lahore.', 'She lives in Lahore.'), ('The cat is under of the table.', 'The cat is under the table.'), ('between the school with the park', 'between the school and the park')])}
<!--EX:FG39-->
""", [
    pick('FG39', 'Choose the right place word', 'Choose the correct preposition.', [
        ('The keys are (in / on) my pocket.', 'in'), ('Put the plates (on / in) the table.', 'on'), ('Someone is (at / in) the door.', 'at'),
        ('She sat (between / among) her two brothers.', 'between'), ('I live (in / at) Rawalpindi.', 'in'), ('He is sitting (on / in) the bus.', 'on'),
        ('The shoes are (under / on) the bed, on the floor.', 'under'), ('She walked (into / at) the classroom.', 'into'), ('Let’s go (home / to home).', 'home'),
        ('My father is (at / on) work now.', 'at'),
    ]),
]))

L.append(add('f-everyday-words', 'Everyday words: family, home, work and opposites', f"""
<h3>Family</h3>
<p><i>father, mother, parents, son, daughter, brother, sister, husband, wife, grandfather, grandmother, uncle, aunt, cousin, nephew (brother’s or sister’s son), niece (brother’s or sister’s daughter), father-in-law, mother-in-law</i>.</p>
{ur('English میں چچا، ماموں، خالو، پھوپھا سب کے لیے uncle، اور چچی، ممانی، خالہ، پھوپھی سب کے لیے aunt استعمال ہوتا ہے۔ بھتیجا یا بھانجا nephew، بھتیجی یا بھانجی niece۔ کزن کے لیے cousin۔')}
<h3>At home and at work</h3>
<p>Home: <i>kitchen, bedroom, bathroom, roof, stairs, cupboard, fridge, fan, bed, pillow, blanket, gas bill</i>. Work: <i>office, manager, colleague (a person you work with), salary, meeting, leave (time off), file, form, signature, deadline, interview, appointment</i>.</p>
<h3>Opposites to learn</h3>
<table class="ftab"><thead><tr><th>Word</th><th>Opposite</th><th>Word</th><th>Opposite</th></tr></thead><tbody>
<tr><td>big</td><td>small</td><td>old</td><td>new / young</td></tr><tr><td>hot</td><td>cold</td><td>rich</td><td>poor</td></tr>
<tr><td>easy</td><td>difficult</td><td>early</td><td>late</td></tr><tr><td>cheap</td><td>expensive</td><td>clean</td><td>dirty</td></tr>
<tr><td>open</td><td>closed</td><td>full</td><td>empty</td></tr><tr><td>strong</td><td>weak</td><td>safe</td><td>dangerous</td></tr>
<tr><td>right</td><td>wrong</td><td>buy</td><td>sell</td></tr><tr><td>remember</td><td>forget</td><td>arrive</td><td>leave</td></tr>
<tr><td>win</td><td>lose</td><td>borrow</td><td>lend</td></tr></tbody></table>
{ur('Opposite کا مطلب ہے متضاد لفظ۔ روز پانچ جوڑے یاد کریں اور ہر لفظ سے ایک جملہ بنائیں۔')}
<!--EX:FV3--><!--EX:FV4--><!--EX:FV5-->
""", [
    pick('FV3', 'Family and work words', 'Choose the correct word.', [
        ('My father’s brother is my (uncle / cousin).', 'uncle'), ('My uncle’s son is my (nephew / cousin).', 'cousin'),
        ('My sister’s daughter is my (niece / nephew).', 'niece'), ('My mother’s mother is my (grandmother / aunt).', 'grandmother'),
        ('My wife’s father is my (father-in-law / grandfather).', 'father-in-law'), ('A person you work with is a (colleague / customer).', 'colleague'),
        ('The money you get every month for your job is your (salary / bill).', 'salary'), ('The last date to finish a task is the (deadline / meeting).', 'deadline'),
        ('Time off from work is called (leave / salary).', 'leave'), ('We keep food cold in the (fridge / cupboard).', 'fridge'),
    ]),
    group('FV4', 'Match the opposites', ['cheap', 'expensive', 'full', 'empty', 'borrow', 'lend', 'remember', 'forget', 'safe', 'dangerous',
                                          'arrive', 'leave', 'strong', 'weak', 'early', 'late', 'win', 'lose', 'clean', 'dirty'],
          [['cheap', 'expensive'], ['full', 'empty'], ['borrow', 'lend'], ['remember', 'forget'], ['safe', 'dangerous'],
           ['arrive', 'leave'], ['strong', 'weak'], ['early', 'late'], ['win', 'lose'], ['clean', 'dirty']], sim=False),
    fill('FV5', 'Write the opposite', 'Write the opposite of the word in brackets.', [
        ('This road is not safe; it is ______. (safe)', 'dangerous', []), ('The shop is not open; it is ______. (open)', 'closed', ['shut']),
        ('The question was not easy; it was ______. (easy)', 'difficult', ['hard']), ('He did not buy his car; he ______ it. (bought)', 'sold', []),
        ('The glass is not full; it is ______. (full)', 'empty', []), ('She is not poor; she is ______. (poor)', 'rich', ['wealthy']),
        ('Your answer is not right; it is ______. (right)', 'wrong', ['incorrect']), ('The water is not hot; it is ______. (hot)', 'cold', []),
        ('They did not lose the match; they ______ it. (lost)', 'won', []), ('I did not forget your name; I ______ it. (forgot)', 'remembered', []),
    ]),
]))

L.append(add('f-read-office', 'Reading 4: a day at the office', f"""
<p>Read the passage. It uses many tenses you have learnt. Then answer the questions.</p>
<div class="passage"><p>Saima has worked as an assistant in a district office for two years. Yesterday was a busy day. When she reached the office at nine, there were a lot of files on her desk. Her manager had a meeting at eleven, so he asked her to prepare a short report first. She finished it in an hour and gave it to him before the meeting. In the afternoon, many people came to the office with their forms. Some of them did not have any copies of their ID cards, so Saima helped them to make copies at the shop opposite the office. At five o’clock she felt tired but happy. Tomorrow she is going to train two new colleagues, and she will teach them how to keep files in order. Her manager says she is the most careful worker in the office.</p></div>
{ur('مشکل لفظ: district office = ضلعی دفتر، prepare a report = رپورٹ تیار کرنا، copies = نقول، train = تربیت دینا، in order = ترتیب سے۔')}
<!--EX:FR4-->
""", [
    mcq('FR4', 'Questions on the passage', 'Choose the correct answer from the passage.', [
        ('How long has Saima worked in the office?', ['One year', 'Two years', 'Five years', 'Since yesterday'], 1),
        ('What did her manager ask her to do first?', ['Make copies', 'Prepare a short report', 'Train colleagues', 'Call people'], 1),
        ('How long did the report take?', ['Two hours', 'Half an hour', 'An hour', 'All day'], 2),
        ('Why did Saima help some people?', ['They lost their forms', 'They had no copies of their ID cards', 'They were late', 'They were ill'], 1),
        ('Where is the copy shop?', ['Next to her house', 'Opposite the office', 'Behind the bank', 'In the office'], 1),
        ('What is she going to do tomorrow?', ['Take leave', 'Train two new colleagues', 'Meet the manager', 'Write a report'], 1),
        ('"the most careful worker" is an example of:', ['a comparative', 'a superlative', 'an adverb', 'a plural'], 1),
        ('Which sentence is in the present perfect?', ['Yesterday was a busy day.', 'Saima has worked as an assistant for two years.', 'She will teach them.', 'She felt tired.'], 1),
    ]),
]))

L.append(add('f-test-7', 'Level 7 test: everyday English', f"""
<p>This test checks Level 7: countable and uncountable nouns, some/any/much/many, place words, and everyday vocabulary. Aim for 60% or more.</p>
{ur('یہ ٹیسٹ لیول 7 پر ہے: some/any، much/many، جگہ کے الفاظ اور روزمرہ ذخیرۂ الفاظ۔')}
<!--EX:FT7-->
""", [
    mcq('FT7', 'Level 7 test (20 questions)', 'Choose the correct answer.', [
        ('How ______ money do you have?', ['many', 'much', 'few', 'a few'], 1),
        ('How ______ brothers does she have?', ['much', 'many', 'little', 'a little'], 1),
        ('There isn’t ______ bread left.', ['some', 'any', 'many', 'a few'], 1),
        ('Would you like ______ water?', ['any', 'some', 'many', 'few'], 1),
        ('She gave me some good ______.', ['advices', 'advice', 'an advice', 'advise'], 1),
        ('I need ______ information about the test.', ['an', 'many', 'some', 'a few'], 2),
        ('The news ______ very sad.', ['are', 'is', 'were', 'have'], 1),
        ('We have ______ eggs, enough for breakfast.', ['a little', 'a few', 'much', 'any'], 1),
        ('The pen is ______ the drawer.', ['on', 'in', 'at', 'between'], 1),
        ('He is waiting ______ the bus stop.', ['in', 'on', 'at', 'into'], 2),
        ('She is sitting ______ the train.', ['on', 'at', 'in at', 'under'], 0),
        ('Let’s go ______. It is late.', ['to home', 'home', 'at home', 'in home'], 1),
        ('The school is ______ the mosque and the park.', ['among', 'between', 'opposite to', 'in'], 1),
        ('My father’s sister is my ______.', ['niece', 'aunt', 'cousin', 'nephew'], 1),
        ('My brother’s son is my ______.', ['cousin', 'nephew', 'niece', 'uncle'], 1),
        ('A person you work with is a ______.', ['colleague', 'neighbour', 'customer', 'relative'], 0),
        ('The opposite of "borrow" is ______.', ['lend', 'give back', 'take', 'buy'], 0),
        ('The opposite of "expensive" is ______.', ['costly', 'cheap', 'rich', 'poor'], 1),
        ('The opposite of "arrive" is ______.', ['reach', 'come', 'leave', 'stay'], 2),
        ('Which is correct?', ['many furnitures', 'a lot of furniture', 'a furniture', 'much furnitures'], 1),
    ]),
]))
LEVELS.append(('Everyday English', 'Some and any, much and many, where things are, everyday words, opposites and an office story.', L))

# =============================================================== LEVEL 8: Writing, and the final test
L = []
L.append(add('f-capitals-punctuation', 'Capital letters, full stops and commas', f"""
<h3>Capital letters</h3>
<p>Use a capital letter for: the first word of a sentence; the word <b>I</b>; names of people and places (<i>Ali, Lahore, Pakistan, the Indus</i>); days and months (<i>Monday, March</i>); nationalities and languages (<i>Pakistani, Urdu, English</i>); names of organisations (<i>the Supreme Court, the Federal Public Service Commission</i>); and the main words of a title.</p>
{ur('بڑا حرف (capital letter) جملے کے پہلے لفظ، I، لوگوں اور جگہوں کے ناموں، دنوں، مہینوں، زبانوں اور اداروں کے ناموں کے لیے لکھا جاتا ہے۔ موسموں (summer, winter) کے لیے نہیں۔')}
<p>Not for seasons: <i>summer, winter</i> (small letters).</p>
<h3>End marks</h3>
<p>A statement ends with a <b>full stop (.)</b>; a question ends with a <b>question mark (?)</b>; strong feeling can end with an <b>exclamation mark (!)</b>: <i>What a beautiful day!</i></p>
<h3>Commas and apostrophes</h3>
<ul><li>Comma in a list: <i>I bought rice, sugar, tea and milk.</i></li><li>Comma after an opening phrase: <i>In the morning, I go for a walk.</i></li>
<li>Apostrophe for owning: <i>Ali’s book, the teacher’s chair, the students’ results</i> (many students).</li><li>Apostrophe for short forms: <i>don’t = do not, it’s = it is, I’m = I am</i>. Note: <i>its</i> (without apostrophe) means "belonging to it": <i>The dog wagged its tail.</i></li></ul>
{ur('بیان کے آخر میں full stop اور سوال کے آخر میں question mark۔ فہرست میں comma۔ ملکیت کے لیے apostrophe: Ali’s book (علی کی کتاب)۔ it’s کا مطلب it is، اور its کا مطلب "اس کا"۔')}
{mistakes([('i live in lahore.', 'I live in Lahore.'), ('Where do you live.', 'Where do you live?'), ('Alis book', 'Ali’s book'), ('The cat licked it’s paw.', 'The cat licked its paw.'), ('I was born in Summer.', 'I was born in summer.')])}
<!--EX:FG40--><!--EX:FC1-->
""", [
    mcq('FG40', 'Choose the correctly written sentence', 'Pick the sentence with correct capitals and punctuation.', [
        ('Sentence 1', ['my brother lives in karachi.', 'My brother lives in Karachi.', 'My Brother lives in karachi.', 'my Brother Lives in Karachi.'], 1),
        ('Sentence 2', ['Do you speak urdu.', 'do you speak Urdu?', 'Do you speak Urdu?', 'Do you Speak urdu?'], 2),
        ('Sentence 3', ['I bought apples bananas and grapes.', 'I bought apples, bananas and grapes.', 'I, bought apples bananas, and grapes.', 'I bought, apples, bananas, and, grapes.'], 1),
        ('Sentence 4', ['The exam is on monday, 10 january.', 'The exam is on Monday, 10 January.', 'the exam is on Monday, 10 january.', 'The Exam Is On Monday, 10 January.'], 1),
        ('Sentence 5', ['This is Sanas phone.', 'This is Sana’s phone.', 'This is Sanas’ phone.', 'This is sana’s phone.'], 1),
        ('Sentence 6', ['Its raining again.', 'It’s raining again.', 'Its’ raining again.', 'It raining again.'], 1),
        ('Sentence 7', ['The company changed its name.', 'The company changed it’s name.', 'The company changed its’ name.', 'the company changed its name.'], 0),
        ('Sentence 8', ['In winter we visit Murree.', 'In Winter we visit murree.', 'in winter we visit Murree.', 'In winter We visit Murree.'], 0),
    ]),
    write('FC1', 'Correct the sentence', 'Write each sentence again with correct capital letters and punctuation.', [
        ('ali and i live in multan', 'Ali and I live in Multan.', ['Ali and I live in Multan.']),
        ('where is the bank', 'Where is the bank?', ['Where is the bank?']),
        ('she speaks english punjabi and urdu', 'She speaks English, Punjabi and Urdu.', ['She speaks English, Punjabi and Urdu.', 'She speaks English, Punjabi, and Urdu.']),
        ('my fathers name is aslam', 'My father’s name is Aslam.', ['My father’s name is Aslam.', "My father's name is Aslam."]),
        ('we will meet on friday', 'We will meet on Friday.', ['We will meet on Friday.']),
    ], strict=True),
]))

L.append(add('f-joining-sentences', 'Joining sentences: and, but, or, so, because', f"""
<p>Short sentences are correct, but joining them makes your English smoother. These <b>joining words</b> (conjunctions) link two ideas:</p>
<table class="ftab"><thead><tr><th>Word</th><th>Use</th><th>Example</th><th lang="ur">اردو</th></tr></thead><tbody>
<tr><td>and</td><td>adds</td><td>I bought a pen and a notebook.</td><td lang="ur" dir="rtl">اور</td></tr>
<tr><td>but</td><td>shows a contrast</td><td>The test was hard, but I passed.</td><td lang="ur" dir="rtl">لیکن</td></tr>
<tr><td>or</td><td>gives a choice</td><td>Do you want tea or coffee?</td><td lang="ur" dir="rtl">یا</td></tr>
<tr><td>so</td><td>gives a result</td><td>It was raining, so we stayed home.</td><td lang="ur" dir="rtl">اس لیے</td></tr>
<tr><td>because</td><td>gives a reason</td><td>We stayed home because it was raining.</td><td lang="ur" dir="rtl">کیونکہ</td></tr>
<tr><td>when</td><td>time</td><td>Call me when you reach.</td><td lang="ur" dir="rtl">جب</td></tr>
<tr><td>although</td><td>a surprise contrast</td><td>Although he was ill, he came to work.</td><td lang="ur" dir="rtl">اگرچہ</td></tr>
<tr><td>if</td><td>a condition</td><td>If you study daily, you will improve.</td><td lang="ur" dir="rtl">اگر</td></tr></tbody></table>
{ur('دو چھوٹے جملوں کو جوڑنے کے لیے and (اور)، but (لیکن)، or (یا)، so (اس لیے)، because (کیونکہ)۔ ایک اہم غلطی سے بچیں: although کے ساتھ but نہیں لگاتے، اور because کے ساتھ so نہیں لگاتے۔')}
{mistakes([('Although he is poor but he is honest.', 'Although he is poor, he is honest.'), ('Because I was ill so I stayed home.', 'Because I was ill, I stayed home.'), ('I like tea, I like coffee.', 'I like tea, and I like coffee.')])}
<!--EX:FG42--><!--EX:FW1-->
""", [
    pick('FG42', 'Choose the joining word', 'Choose the word that makes sense.', [
        ('I was hungry, (so / but) I ate a sandwich.', 'so'), ('She is rich, (but / so) she is not happy.', 'but'), ('Would you like rice (or / and) roti?', 'or'),
        ('He was late (because / so) the bus broke down.', 'because'), ('(Although / Because) it was cold, he did not wear a jacket.', 'Although'),
        ('I will help you (if / but) you ask me.', 'if'), ('We visited Lahore (and / or) Islamabad last year.', 'and'), ('Tell me (when / because) the guests arrive.', 'when'),
        ('The road was closed, (so / because) we took another way.', 'so'), ('She passed (because / although) she worked hard.', 'because'),
    ]),
    write('FW1', 'Join the two sentences', 'Join each pair into one sentence using the word in brackets. Compare with the model answer and mark yourself.', [
        ('It was hot. We switched on the fan. (so)', 'It was hot, so we switched on the fan.', ['It was hot, so we switched on the fan.']),
        ('I called him. He did not answer. (but)', 'I called him, but he did not answer.', ['I called him, but he did not answer.', 'I called him but he did not answer.']),
        ('She stayed at home. She was ill. (because)', 'She stayed at home because she was ill.', ['She stayed at home because she was ill.']),
        ('He is old. He walks every day. (although)', 'Although he is old, he walks every day.', ['Although he is old, he walks every day.', 'He walks every day although he is old.', 'He walks every day, although he is old.']),
        ('You work hard. You will succeed. (if)', 'If you work hard, you will succeed.', ['If you work hard, you will succeed.', 'You will succeed if you work hard.']),
    ]),
]))

L.append(add('f-simple-paragraph', 'Writing a simple paragraph', f"""
<p>A <b>paragraph</b> is a group of sentences about one idea. A good short paragraph has three parts:</p>
<ol><li><b>Topic sentence</b>: the main idea. <i>My village is a peaceful place.</i></li>
<li><b>Supporting sentences</b> (3 to 5): reasons, examples or details. <i>It has green fields and a small river. People know each other and help in hard times. There is no noise of traffic at night.</i></li>
<li><b>Concluding sentence</b>: closes the idea. <i>That is why I love to go back to my village.</i></li></ol>
{ur('پیراگراف ایک خیال کے بارے میں چند جملوں کا مجموعہ ہے۔ پہلا جملہ اصل خیال بتاتا ہے (topic sentence)، درمیانی جملے وجوہات اور مثالیں دیتے ہیں، اور آخری جملہ بات ختم کرتا ہے۔ چھوٹے اور صاف جملے لکھیں، اور joining words استعمال کریں۔')}
<h3>A model paragraph: Why I want to learn English</h3>
<div class="passage"><p>I want to learn English because it opens many doors. First, most competitive exams in Pakistan, such as CSS and PMS, are in English. Second, good English helps in job interviews and in the office, where letters and reports are written in English. Third, English lets me read books, newspapers and websites from all over the world. Although learning a new language takes time, I practise a little every day. I am sure that with hard work I will speak and write English well.</p></div>
<p>Look at the joining words: <i>because, first, second, third, such as, where, although</i>.</p>
<h3>Checklist before you finish</h3>
<ul><li>Does every sentence talk about the same idea?</li><li>Does each sentence start with a capital letter and end with a full stop?</li><li>Does each sentence have a subject and a verb?</li><li>Did you check he/she + verb-s, and the past forms?</li></ul>
<!--EX:FW2--><!--EX:FW3-->
""", [
    mcq('FW2', 'Build the paragraph', 'Answer each question about paragraph writing.', [
        ('Which is the best topic sentence for a paragraph about your city?', ['It has many parks.', 'Faisalabad is a busy and hard-working city.', 'There is a clock tower.', 'People are nice.'], 1),
        ('Which sentence does NOT belong in a paragraph about healthy food?', ['Fruit gives us vitamins.', 'Too much sugar is bad for the teeth.', 'My cousin lives in Dubai.', 'Vegetables keep the body strong.'], 2),
        ('Which is a good concluding sentence for a paragraph about reading?', ['I read books.', 'In short, reading every day makes the mind sharper.', 'Books are made of paper.', 'First, I like stories.'], 1),
        ('A supporting sentence gives:', ['the title', 'a reason, example or detail', 'only the name of the writer', 'a question for the reader'], 1),
        ('Which word is best to add a second reason?', ['Second,', 'Because of', 'Although', 'But'], 0),
        ('How many main ideas should one paragraph have?', ['One', 'Two', 'Three', 'As many as possible'], 0),
    ]),
    practice('FW3', 'Write your own paragraphs', 'Write a paragraph of 6 to 8 sentences on each topic: a topic sentence, supporting sentences and a concluding sentence. Then check it against the checklist above.', items=[
        'My favourite season', 'A person I respect', 'Why I want to pass the CSS or PMS exam', 'My daily routine', 'The importance of trees',
    ]),
]))

L.append(add('f-final-test', 'Foundation final test: are you ready for the CSS corners?', f"""
<p>This is the final test of Foundation English. It covers all eight levels: words and sentences, tenses, modals, the present perfect, comparing, everyday English and writing. Take it without looking back at the lessons. If you score <b>70% or more</b>, you are ready to move into the <a href="precis-corner.html">Precis &amp; Composition corner</a> and the <a href="essay-corner.html">Essay corner</a>. If you score less, go back to the levels where you made mistakes and try again in a few days.</p>
{ur('یہ Foundation English کا آخری ٹیسٹ ہے اور تمام آٹھ لیولز پر ہے۔ اگر 70 فیصد یا زیادہ نمبر آئیں تو آپ CSS کے دونوں کارنرز (Precis & Composition اور Essay) شروع کر سکتے ہیں۔ کم نمبر آئیں تو جن لیولز میں غلطیاں ہوئیں انہیں دوبارہ پڑھیں۔')}
<!--EX:FT8-->
""", [
    mcq('FT8', 'Foundation final test (40 questions)', 'Choose the correct answer.', [
        ('Three ______ were waiting outside.', ['womans', 'women', 'womens', 'woman'], 1),
        ('This is my sister. ______ name is Hira.', ['His', 'Her', 'She', 'Hers'], 1),
        ('They ______ my best friends.', ['is', 'am', 'are', 'be'], 2),
        ('______ many shops in this street.', ['There is', 'There are', 'It is', 'They are'], 1),
        ('My uncle ______ a big farm.', ['have', 'has', 'is having', 'haves'], 1),
        ('She is ______ honest woman.', ['a', 'an', 'the', '—'], 1),
        ('______ your brother live in Lahore?', ['Do', 'Does', 'Is', 'Are'], 1),
        ('The meeting is ______ 10 o’clock ______ Monday.', ['on / at', 'at / on', 'in / on', 'at / in'], 1),
        ('He usually ______ to work by bus.', ['go', 'goes', 'going', 'is go'], 1),
        ('Quiet, please. The baby ______.', ['sleeps', 'is sleeping', 'sleep', 'slept'], 1),
        ('I ______ the answer.', ['am knowing', 'know', 'knows', 'knowing'], 1),
        ('They ______ in Gwadar last year.', ['are', 'was', 'were', 'have been'], 2),
        ('She ______ a new phone last week.', ['buy', 'buyed', 'bought', 'has bought'], 2),
        ('Did you ______ the news?', ['heard', 'hear', 'hears', 'hearing'], 1),
        ('I ______ dinner when the guests arrived.', ['cooked', 'was cooking', 'am cooking', 'cook'], 1),
        ('I think Pakistan ______ the match.', ['will win', 'will wins', 'wins will', 'win will'], 0),
        ('We ______ visit our grandparents next week. It is planned.', ['are going to', 'going to', 'will to', 'go to'], 0),
        ('I will tell him when he ______.', ['will come', 'comes', 'came', 'coming'], 1),
        ('You ______ smoke in the hospital.', ['mustn’t', 'don’t have to', 'might', 'should'], 0),
        ('You have a cough. You ______ drink warm water.', ['should', 'mustn’t', 'can’t', 'won’t'], 0),
        ('Tomorrow is a holiday. We ______ go to the office.', ['don’t have to', 'mustn’t', 'can’t to', 'shouldn’t to'], 0),
        ('I ______ my keys. I can’t open the door.', ['lose', 'have lost', 'losing', 'has lost'], 1),
        ('She has worked here ______ 2021.', ['for', 'since', 'ago', 'from'], 1),
        ('I ______ him two days ago.', ['have met', 'met', 'meet', 'has met'], 1),
        ('This road is ______ than that one.', ['wide', 'wider', 'widest', 'more wide'], 1),
        ('It is the ______ day of the year.', ['hotter', 'hottest', 'most hot', 'hot'], 1),
        ('He speaks English very ______.', ['good', 'well', 'nicely good', 'best'], 1),
        ('How ______ sugar do you need?', ['many', 'much', 'few', 'a few'], 1),
        ('I don’t have ______ money with me.', ['some', 'any', 'many', 'a few'], 1),
        ('She gave me some useful ______.', ['informations', 'information', 'an information', 'informing'], 1),
        ('The cat is sleeping ______ the bed.', ['under', 'between', 'among', 'into'], 0),
        ('He is ______ the train to Karachi.', ['in at', 'on', 'at', 'under'], 1),
        ('My father’s brother is my ______.', ['cousin', 'uncle', 'nephew', 'father-in-law'], 1),
        ('The opposite of "remember" is ______.', ['remind', 'forget', 'think', 'know'], 1),
        ('Which sentence is written correctly?', ['i am from quetta.', 'I am from Quetta.', 'I am from quetta.', 'i am from Quetta'], 1),
        ('Which is correct?', ['The dog wagged it’s tail.', 'The dog wagged its tail.', 'The dog wagged its’ tail.', 'The dog wagged it tail.'], 1),
        ('It was raining, ______ we stayed at home.', ['because', 'so', 'although', 'or'], 1),
        ('______ he was tired, he finished the work.', ['Because', 'So', 'Although', 'But'], 2),
        ('Which is correct?', ['Although he is poor but he is honest.', 'Although he is poor, he is honest.', 'He is poor although but honest.', 'Although poor but honest he is.'], 1),
        ('A paragraph should have ______.', ['one main idea', 'many unrelated ideas', 'no topic sentence', 'only one sentence'], 0),
    ]),
]))
LEVELS.append(('Writing, and the final test', 'Capitals and punctuation, joining sentences, a simple paragraph, and the final test into the CSS corners.', L))
