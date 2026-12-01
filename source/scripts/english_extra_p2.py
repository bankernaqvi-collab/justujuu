"""New lessons for Paper 2 (Precis & Composition), written for the Justujuu CSS English module.
Each chapter: slug, title, area, html (with <!--EX:ID--> where an exercise sits), and its exercises built with the helpers in english_kit."""
from english_kit import fill, pick, mcq, write, written, group, chapter

CHAPTERS = []

# ---------------------------------------------------------------- Parts of speech
CHAPTERS.append(chapter('parts-of-speech', 'Parts of speech: how every word works', """
<p>Every grammar rule in the Precis &amp; Composition paper rests on one question: <b>what job is this word doing?</b> A word's part of speech depends on its job in the sentence, not on the word itself. "Light" is a noun in "Switch on the light", a verb in "Light the lamp" and an adjective in "a light bag".</p>
<h3>The eight parts of speech</h3>
<div class="scroll"><table><thead><tr><th>Part</th><th>Job</th><th>Examples</th></tr></thead><tbody>
<tr><td>Noun</td><td>Names a person, place, thing, idea</td><td>Quaid, Lahore, river, justice</td></tr>
<tr><td>Pronoun</td><td>Stands in place of a noun</td><td>he, they, which, themselves, someone</td></tr>
<tr><td>Verb</td><td>Shows action or state</td><td>write, become, is, seems</td></tr>
<tr><td>Adjective</td><td>Describes a noun or pronoun</td><td>honest officer, she is <i>careful</i></td></tr>
<tr><td>Adverb</td><td>Describes a verb, adjective or another adverb</td><td>spoke <i>clearly</i>, <i>very</i> poor, <i>quite</i> slowly</td></tr>
<tr><td>Preposition</td><td>Links a noun to the rest of the sentence</td><td>in, on, at, despite, according to</td></tr>
<tr><td>Conjunction</td><td>Joins words, phrases or clauses</td><td>and, but, because, although, unless</td></tr>
<tr><td>Interjection</td><td>Shows sudden feeling</td><td>Alas! Bravo! Oh!</td></tr></tbody></table></div>
<h3>Telling them apart: the job test</h3>
<ul><li><b>Noun or verb?</b> Can you put "the" before it? Then it is a noun ("the <i>record</i>"). Can you put "to" or "will" before it? Then it is a verb ("to <i>record</i>").</li>
<li><b>Adjective or adverb?</b> If it answers "what kind?" about a noun, it is an adjective ("a <i>fast</i> car"). If it answers "how?", "when?" or "how much?" about a verb or adjective, it is an adverb ("he drives <i>fast</i>").</li>
<li><b>Preposition or conjunction?</b> A preposition is followed by a noun or pronoun ("<i>before</i> the exam"); a conjunction is followed by a full clause with its own verb ("<i>before</i> the exam begins").</li>
<li><b>Linking verbs</b> (be, seem, become, look, feel, taste, sound) take an adjective, not an adverb: "The soup tastes <i>good</i>", "She looks <i>happy</i>".</li></ul>
<h3>Word families</h3>
<p>Examiners love asking for the right form of a word. Learn words in families:</p>
<div class="scroll"><table><thead><tr><th>Noun</th><th>Verb</th><th>Adjective</th><th>Adverb</th></tr></thead><tbody>
<tr><td>decision</td><td>decide</td><td>decisive</td><td>decisively</td></tr><tr><td>strength</td><td>strengthen</td><td>strong</td><td>strongly</td></tr>
<tr><td>width</td><td>widen</td><td>wide</td><td>widely</td></tr><tr><td>economy</td><td>economise</td><td>economical / economic</td><td>economically</td></tr>
<tr><td>prosperity</td><td>prosper</td><td>prosperous</td><td>prosperously</td></tr><tr><td>clarity</td><td>clarify</td><td>clear</td><td>clearly</td></tr>
<tr><td>sympathy</td><td>sympathise</td><td>sympathetic</td><td>sympathetically</td></tr><tr><td>analysis</td><td>analyse</td><td>analytical</td><td>analytically</td></tr></tbody></table></div>
<p class="note">Economic = to do with the economy ("economic growth"); economical = not wasteful ("an economical car").</p>
<!--EX:PS1--><!--EX:PS2--><!--EX:PS3-->
""", [
    pick('PS1', 'Name the part of speech of the word in bold', 'Choose the job the bold word does in this sentence.', [
        ('The <b>record</b> was broken in 2019. (noun / verb / adjective)', 'noun'),
        ('Please <b>record</b> the minutes of the meeting. (noun / verb / adjective)', 'verb'),
        ('He spoke <b>clearly</b> to the committee. (adjective / adverb / preposition)', 'adverb'),
        ('She is a <b>clear</b> thinker. (adjective / adverb / noun)', 'adjective'),
        ('We waited <b>until</b> midnight. (preposition / conjunction / adverb)', 'preposition'),
        ('We waited <b>until</b> the rain stopped. (preposition / conjunction / adverb)', 'conjunction'),
        ('<b>Alas</b>, the treaty failed. (interjection / adverb / noun)', 'interjection'),
        ('The train is running <b>late</b>. (adjective / adverb / verb)', 'adverb'),
        ('Each of <b>them</b> has a plan. (noun / pronoun / adjective)', 'pronoun'),
        ('The milk smells <b>sour</b>. (adjective / adverb / verb)', 'adjective'),
        ('He works <b>hard</b>. (adjective / adverb / noun)', 'adverb'),
        ('It was a <b>hard</b> decision. (adjective / adverb / noun)', 'adjective'),
        ('<b>Despite</b> the rain, the match went ahead. (preposition / conjunction / adverb)', 'preposition'),
        ('<b>Although</b> it rained, the match went ahead. (preposition / conjunction / adverb)', 'conjunction'),
        ('The <b>poor</b> deserve dignity. (noun / adjective / adverb)', 'noun'),
    ]),
    fill('PS2', 'Fill in the correct form of the word in brackets', 'Write one word in each blank.', [
        ('The government took a ______ step to control prices. (decide)', 'decisive', []),
        ('We must ______ our institutions. (strong)', 'strengthen', []),
        ('Pakistan needs rapid ______ growth. (economy)', 'economic', []),
        ('A small car is more ______ to run. (economy)', 'economical', []),
        ('The ______ of the river is two kilometres. (wide)', 'width', []),
        ('Please ______ your answer with an example. (clear)', 'clarify', []),
        ('She gave an ______ account of the crisis. (analyse)', 'analytical', []),
        ('The nation will ______ only through education. (prosperity)', 'prosper', []),
        ('He listened ______ to the victims. (sympathy)', 'sympathetically', []),
        ('Honesty is the ______ of a good officer. (strong)', 'strength', []),
        ('The ______ of the case surprised everyone. (simple)', 'simplicity', []),
        ('Corruption is a ______ threat to democracy. (danger)', 'dangerous', []),
    ]),
    pick('PS3', 'Adjective or adverb after the verb?', 'Choose the correct word. Remember: linking verbs take adjectives.', [
        ('The food tastes (good / well).', 'good'),
        ('She sings (good / well).', 'well'),
        ('He looked (angry / angrily) at the clerk.', 'angrily'),
        ('He looked (angry / angrily) after the meeting.', 'angry'),
        ('I feel (bad / badly) about the delay.', 'bad'),
        ('The team played (bad / badly) in the final.', 'badly'),
        ('The flowers smell (sweet / sweetly).', 'sweet'),
        ('The plan sounds (reasonable / reasonably).', 'reasonable'),
        ('The committee acted (quick / quickly).', 'quickly'),
        ('The patient is getting (good / well) slowly.', 'well'),
    ]),
]))

# ---------------------------------------------------------------- Sentence structure
CHAPTERS.append(chapter('sentence-structure', 'Sentence structure: phrases, clauses and kinds of sentences', """
<p>A clear sentence is the building block of a good precis, a good answer and a good essay. Examiners deduct marks for fragments, run-on sentences and clumsy structure, so learn how a sentence is built.</p>
<h3>Subject and predicate</h3>
<p>Every complete sentence has a <b>subject</b> (who or what the sentence is about) and a <b>predicate</b> (what is said about the subject, always containing a finite verb). In "The new budget / increased the development allocation", the first part is the subject and the second is the predicate.</p>
<h3>Phrase and clause</h3>
<ul><li>A <b>phrase</b> is a group of words without a subject-verb pair: "in the morning", "after a long debate", "to win the election".</li>
<li>A <b>clause</b> has its own subject and verb. An <b>independent clause</b> can stand alone ("The minister resigned"). A <b>dependent clause</b> cannot ("because the inquiry found him guilty").</li></ul>
<h3>Four kinds of sentences by structure</h3>
<div class="scroll"><table><thead><tr><th>Kind</th><th>Built from</th><th>Example</th></tr></thead><tbody>
<tr><td>Simple</td><td>one independent clause</td><td>The flood destroyed the crops.</td></tr>
<tr><td>Compound</td><td>two independent clauses joined by and, but, or, so, yet (or a semicolon)</td><td>The flood destroyed the crops, <i>so</i> food prices rose.</td></tr>
<tr><td>Complex</td><td>one independent + at least one dependent clause</td><td><i>Because</i> the flood destroyed the crops, food prices rose.</td></tr>
<tr><td>Compound-complex</td><td>two independent + at least one dependent clause</td><td><i>When</i> the flood came, the crops were destroyed, <i>and</i> prices rose.</td></tr></tbody></table></div>
<h3>Three faults to avoid</h3>
<ul><li><b>Fragment</b>: a dependent clause or phrase punctuated as a sentence. "Because the roads were closed." Fix: join it to a main clause: "The school shut because the roads were closed."</li>
<li><b>Run-on (fused) sentence</b>: two clauses with no joining word or punctuation. "Prices rose people protested." Fix: "Prices rose, and people protested." or "Prices rose; people protested."</li>
<li><b>Comma splice</b>: two independent clauses joined only by a comma. "The plan was good, it lacked funds." Fix: "The plan was good, but it lacked funds." / "The plan was good; however, it lacked funds."</li></ul>
<h3>Sentence variety in writing</h3>
<p>Good writing mixes short and long sentences. Use a short simple sentence for emphasis ("This must change."), a complex sentence to show cause and effect, and a compound sentence to balance two ideas. Do not start every sentence with the subject; begin some with a phrase ("In the long run, …") or a dependent clause ("Although reforms began in 2001, …").</p>
<!--EX:SS1--><!--EX:SS2--><!--EX:SS3-->
""", [
    pick('SS1', 'Identify the kind of sentence', 'Choose simple, compound, complex or compound-complex.', [
        ('The assembly passed the bill. (simple / compound / complex / compound-complex)', 'simple'),
        ('The assembly passed the bill, but the senate rejected it. (simple / compound / complex / compound-complex)', 'compound'),
        ('The senate rejected the bill because it lacked funding. (simple / compound / complex / compound-complex)', 'complex'),
        ('Although the bill was popular, the senate rejected it, and the government withdrew it. (simple / compound / complex / compound-complex)', 'compound-complex'),
        ('After a long debate in the house, the members voted. (simple / compound / complex / compound-complex)', 'simple'),
        ('If you revise daily, you will remember more. (simple / compound / complex / compound-complex)', 'complex'),
        ('She read the passage twice; then she wrote the precis. (simple / compound / complex / compound-complex)', 'compound'),
        ('The officer who audited the accounts found errors. (simple / compound / complex / compound-complex)', 'complex'),
        ('Work hard and you will succeed. (simple / compound / complex / compound-complex)', 'compound'),
        ('The man who called yesterday is waiting, and he wants an answer. (simple / compound / complex / compound-complex)', 'compound-complex'),
    ]),
    write('SS2', 'Fix the fragment, run-on or comma splice', 'Rewrite each as one correct sentence. Several answers are possible; compare with the model and mark yourself.', [
        ('Prices rose people protested.', 'Prices rose, and people protested.', ['Prices rose, and people protested.', 'Prices rose; people protested.', 'Prices rose, so people protested.']),
        ('The plan was good, it lacked funds.', 'The plan was good, but it lacked funds.', ['The plan was good, but it lacked funds.', 'The plan was good; however, it lacked funds.', 'The plan was good; it lacked funds.']),
        ('Because the roads were closed. The school shut.', 'Because the roads were closed, the school shut.', ['Because the roads were closed, the school shut.', 'The school shut because the roads were closed.']),
        ('He failed the first attempt, however he did not give up.', 'He failed the first attempt; however, he did not give up.', ['He failed the first attempt; however, he did not give up.', 'He failed the first attempt, but he did not give up.']),
        ('Which was the main reason for the delay.', 'Lack of funds was the main reason for the delay.', []),
        ('The river flooded the villages were evacuated.', 'The river flooded, so the villages were evacuated.', ['The river flooded, so the villages were evacuated.', 'The river flooded; the villages were evacuated.', 'The river flooded, and the villages were evacuated.']),
        ('Although he worked hard.', 'Although he worked hard, he could not finish the report.', []),
        ('Education is the key to progress, we must invest in it.', 'Education is the key to progress, so we must invest in it.', ['Education is the key to progress, so we must invest in it.', 'Education is the key to progress; we must invest in it.']),
    ], selfmark=True),
    write('SS3', 'Combine into one sentence using the word in brackets', 'Join the two sentences with the given word.', [
        ('It rained heavily. The match continued. (although)', 'Although it rained heavily, the match continued.', ['Although it rained heavily, the match continued.', 'The match continued although it rained heavily.']),
        ('He was ill. He attended the meeting. (despite)', 'Despite being ill, he attended the meeting.', ['Despite being ill, he attended the meeting.', 'Despite his illness, he attended the meeting.', 'He attended the meeting despite being ill.', 'He attended the meeting despite his illness.']),
        ('This is the officer. He solved the case. (who)', 'This is the officer who solved the case.', ['This is the officer who solved the case.']),
        ('You must apply now. You will miss the deadline. (unless)', 'Unless you apply now, you will miss the deadline.', ['Unless you apply now, you will miss the deadline.', 'You will miss the deadline unless you apply now.']),
        ('The report was late. It was accurate. (but)', 'The report was late, but it was accurate.', ['The report was late, but it was accurate.']),
        ('She studied hard. She wanted to pass CSS. (because)', 'She studied hard because she wanted to pass CSS.', ['She studied hard because she wanted to pass CSS.', 'Because she wanted to pass CSS, she studied hard.']),
        ('The bridge collapsed. Nobody was hurt. (yet)', 'The bridge collapsed, yet nobody was hurt.', ['The bridge collapsed, yet nobody was hurt.']),
        ('He finished the paper. The bell rang. (before)', 'He finished the paper before the bell rang.', ['He finished the paper before the bell rang.', 'Before the bell rang, he finished the paper.']),
        ('The city is old. Its walls still stand. (whose)', 'The city, whose walls still stand, is old.', ['The city, whose walls still stand, is old.', 'The city whose walls still stand is old.']),
        ('He was tired. He kept working. (in spite of)', 'In spite of being tired, he kept working.', ['In spite of being tired, he kept working.', 'In spite of his tiredness, he kept working.', 'He kept working in spite of being tired.']),
    ]),
]))

# ---------------------------------------------------------------- Subject-verb agreement
CHAPTERS.append(chapter('subject-verb-agreement', 'Subject–verb agreement', """
<p>A singular subject takes a singular verb; a plural subject takes a plural verb. That sounds simple, yet agreement errors are the single most common error in CSS sentence-correction questions. The traps are listed below.</p>
<h3>The rules that examiners test</h3>
<ol><li><b>Find the real subject.</b> Ignore phrases between subject and verb: "The quality of these apples <i>is</i> poor" (subject: quality). "The list of candidates <i>has</i> been published."</li>
<li><b>Each, every, either, neither, everyone, nobody, anyone</b> are singular: "Each of the students <i>has</i> a book." "Neither of the answers <i>is</i> correct."</li>
<li><b>Either … or / neither … nor</b>: the verb agrees with the nearer subject: "Neither the minister nor his advisers <i>were</i> present." "Either the advisers or the minister <i>is</i> to blame."</li>
<li><b>And</b> makes a plural subject: "Ali and Sara <i>are</i> here." But if the two nouns name one thing or person, use the singular: "Bread and butter <i>is</i> his breakfast." "The secretary and treasurer <i>has</i> resigned" (one person).</li>
<li><b>As well as, along with, together with, in addition to</b> do not change the number: "The minister, as well as his aides, <i>was</i> present."</li>
<li><b>Collective nouns</b> (committee, jury, team, government) take a singular verb when acting as one unit and a plural verb when the members act separately: "The jury <i>has</i> reached its verdict." "The jury <i>were</i> divided in their opinions."</li>
<li><b>Nouns plural in form but singular in meaning</b>: news, mathematics, economics, physics, politics (as a subject), measles: "The news <i>is</i> good." "Economics <i>is</i> my optional."</li>
<li><b>Always plural</b>: scissors, trousers, spectacles, cattle, police, people: "The police <i>have</i> arrested him." "Cattle <i>are</i> grazing."</li>
<li><b>Amounts of money, time and distance</b> as one quantity are singular: "Ten thousand rupees <i>is</i> a large sum." "Five years <i>is</i> a long time."</li>
<li><b>A number of / the number of</b>: "A number of students <i>were</i> absent" (many). "The number of students <i>is</i> rising" (the figure).</li>
<li><b>One of + plural noun + who/that</b>: the verb in the relative clause is plural: "He is one of the officers who <i>have</i> served abroad." But "He is the only one of the officers who <i>has</i> served abroad."</li>
<li><b>There is / there are</b>: the verb agrees with the noun after it: "There <i>are</i> many reasons." "There <i>is</i> a reason."</li>
<li><b>Titles and names</b> are singular: "The Arabian Nights <i>is</i> a classic."</li></ol>
<!--EX:SV1--><!--EX:SV2-->
""", [
    pick('SV1', 'Choose the verb that agrees', 'Choose the correct verb.', [
        ('The quality of these mangoes (is / are) excellent.', 'is'),
        ('Each of the candidates (has / have) a roll number.', 'has'),
        ('Neither the teacher nor the students (was / were) aware of the change.', 'were'),
        ('Either the students or the teacher (is / are) responsible.', 'is'),
        ('The minister, along with his secretaries, (was / were) present.', 'was'),
        ('The committee (has / have) submitted its report.', 'has'),
        ('Mathematics (is / are) my favourite subject.', 'is'),
        ('The police (has / have) closed the road.', 'have'),
        ('Fifty kilometres (is / are) too far to walk.', 'is'),
        ('A number of officers (was / were) transferred.', 'were'),
        ('The number of cases (is / are) increasing.', 'is'),
        ('He is one of those people who (complain / complains) about everything.', 'complain'),
        ('There (is / are) several mistakes in this essay.', 'are'),
        ('Bread and butter (is / are) a simple meal.', 'is'),
        ('Every boy and every girl (was / were) given a prize.', 'was'),
        ('The news from the front (is / are) encouraging.', 'is'),
        ('My scissors (is / are) blunt.', 'are'),
        ('Nobody (know / knows) the answer.', 'knows'),
        ('The jury (was / were) divided in their opinions.', 'were'),
        ('Ali, as well as his brothers, (is / are) appearing in CSS.', 'is'),
    ]),
    write('SV2', 'Correct the agreement error', 'Each sentence has one agreement error. Rewrite it correctly.', [
        ('The list of successful candidates have been published.', 'The list of successful candidates has been published.', ['The list of successful candidates has been published.']),
        ('Neither of the answers are correct.', 'Neither of the answers is correct.', ['Neither of the answers is correct.']),
        ('Economics are a difficult subject.', 'Economics is a difficult subject.', ['Economics is a difficult subject.']),
        ('The cattle is grazing in the field.', 'The cattle are grazing in the field.', ['The cattle are grazing in the field.']),
        ('There is many reasons for poverty.', 'There are many reasons for poverty.', ['There are many reasons for poverty.']),
        ('The leader, together with his followers, were arrested.', 'The leader, together with his followers, was arrested.', ['The leader, together with his followers, was arrested.']),
        ('Ten thousand rupees are not enough for a month.', 'Ten thousand rupees is not enough for a month.', ['Ten thousand rupees is not enough for a month.']),
        ('One of my friends live in Quetta.', 'One of my friends lives in Quetta.', ['One of my friends lives in Quetta.']),
        ('Each of these books have been read.', 'Each of these books has been read.', ['Each of these books has been read.']),
        ('The people of Pakistan wants peace.', 'The people of Pakistan want peace.', ['The people of Pakistan want peace.']),
        ('Neither Ali nor his friends was invited.', 'Neither Ali nor his friends were invited.', ['Neither Ali nor his friends were invited.']),
        ('The number of road accidents are rising.', 'The number of road accidents is rising.', ['The number of road accidents is rising.']),
    ], strict=True),
]))

# ---------------------------------------------------------------- Pronouns, adjectives, adverbs
CHAPTERS.append(chapter('pronouns-adjectives-adverbs', 'Pronouns, adjectives and adverbs', """
<h3>Pronoun case</h3>
<p>Use the <b>subject form</b> (I, he, she, we, they, who) as the subject of a verb, and the <b>object form</b> (me, him, her, us, them, whom) after a verb or a preposition.</p>
<ul><li>"Between you and <i>me</i>" (not "between you and I"): <i>me</i> follows the preposition <i>between</i>.</li>
<li>"He is taller than <i>I</i> (am)." Complete the clause in your head to find the case.</li>
<li>"It is <i>I</i>" is formal and correct; "It's me" is acceptable only in speech.</li>
<li><b>Who / whom</b>: who does the action, whom receives it. "The officer <i>who</i> called" / "The officer <i>whom</i> we met" / "To <i>whom</i> should I write?"</li>
<li><b>Reflexive pronouns</b> (myself, himself) are used only when the subject acts on itself or for emphasis: "He hurt <i>himself</i>." Do not write "Ali and myself attended": write "Ali and I attended".</li></ul>
<h3>Agreement and clear reference</h3>
<ul><li>A pronoun agrees with its noun: "Every candidate must bring <i>his or her</i> admit card" (or rewrite with a plural: "All candidates must bring <i>their</i> admit cards").</li>
<li>Avoid unclear reference: "Ali told Ahmed that he had passed" (who passed?). Rewrite: "Ali told Ahmed, 'You have passed.'"</li>
<li>"One" is followed by "one's": "One must do one's duty."</li></ul>
<h3>Degrees of comparison</h3>
<ul><li>Positive, comparative, superlative: tall, taller, tallest; important, more important, most important; good, better, best; bad, worse, worst; little, less, least; many/much, more, most.</li>
<li>Do not double them: not "more better" or "most tallest".</li>
<li>Use the comparative for two, the superlative for three or more: "the better of the two", "the best of all".</li>
<li>Words that are already absolute (unique, perfect, complete, ideal, round) are not compared: not "more unique".</li>
<li>Latin comparatives take <i>to</i>, not <i>than</i>: "superior <i>to</i>", "inferior <i>to</i>", "senior <i>to</i>", "junior <i>to</i>", "prefer X <i>to</i> Y".</li>
<li>When comparing within a group, use "any other": "Lahore is larger than <i>any other</i> city in Punjab."</li></ul>
<h3>Adjective and adverb pairs that confuse</h3>
<p><b>fewer</b> (countable: fewer mistakes) / <b>less</b> (uncountable: less time); <b>farther</b> (distance) / <b>further</b> (more, additional); <b>elder/eldest</b> (family members) / <b>older/oldest</b> (people and things); <b>later</b> (time) / <b>latter</b> (second of two); <b>hard</b> (with effort) / <b>hardly</b> (scarcely).</p>
<p><b>Order of adjectives</b>: opinion, size, age, shape, colour, origin, material, purpose + noun: "a beautiful old Persian silk carpet".</p>
<!--EX:PA1--><!--EX:PA2-->
""", [
    pick('PA1', 'Choose the correct pronoun', 'Choose the correct form.', [
        ('Keep this between you and (I / me).', 'me'),
        ('She is cleverer than (I / me).', 'I'),
        ('The officer (who / whom) we interviewed was helpful.', 'whom'),
        ('The officer (who / whom) helped us was polite.', 'who'),
        ('To (who / whom) did you send the application?', 'whom'),
        ('Ali and (I / myself) attended the seminar.', 'I'),
        ('Each student must submit (his or her / their own) form.', 'his or her'),
        ('One must respect (one\'s / his) elders.', "one's"),
        ('It was (he / him) who signed the order.', 'he'),
        ('Let (we / us) begin the meeting.', 'us'),
        ('The prize was shared by Sara and (she / her).', 'her'),
        ('(Who / Whom) do you think will win?', 'Who'),
    ]),
    pick('PA2', 'Adjectives and adverbs in comparison', 'Choose the correct word or form.', [
        ('Of the two plans, this one is (better / best).', 'better'),
        ('This is the (more / most) important point of all.', 'most'),
        ('His work is superior (than / to) mine.', 'to'),
        ('I prefer reading (than / to) watching television.', 'to'),
        ('There were (fewer / less) mistakes this time.', 'fewer'),
        ('We need (fewer / less) noise in the library.', 'less'),
        ('He is my (elder / older) brother.', 'elder'),
        ('No (farther / further) questions were asked.', 'further'),
        ('Karachi is bigger than (any / any other) city in Pakistan.', 'any other'),
        ('He worked (hard / hardly) all day.', 'hard'),
        ('He (hard / hardly) spoke a word.', 'hardly'),
        ('Of Ali and Ahmed, the (later / latter) is more experienced.', 'latter'),
        ('This solution is (unique / very unique).', 'unique'),
        ('She is (senior than / senior to) me.', 'senior to'),
    ]),
]))

# ---------------------------------------------------------------- Common errors
COMMON = [
    ('He discussed about the problem.', 'He discussed the problem.'), ('She returned back home.', 'She returned home.'),
    ('I am having two brothers.', 'I have two brothers.'), ('He gave me many advices.', 'He gave me much advice.'),
    ('The furnitures are new.', 'The furniture is new.'), ('He is senior than me.', 'He is senior to me.'),
    ('I prefer tea than coffee.', 'I prefer tea to coffee.'), ('He has gone to abroad.', 'He has gone abroad.'),
    ('She is married with a doctor.', 'She is married to a doctor.'), ('He is good in English.', 'He is good at English.'),
    ('I am living here since 2015.', 'I have been living here since 2015.'), ('He did not came to the office.', 'He did not come to the office.'),
    ('Please revert back to me.', 'Please reply to me.'), ('He ordered for a cup of tea.', 'He ordered a cup of tea.'),
    ('The sceneries of Swat are beautiful.', 'The scenery of Swat is beautiful.'), ('Each of them have done his work.', 'Each of them has done his work.'),
    ('He is one of the best student.', 'He is one of the best students.'), ('Despite of the rain, we went out.', 'Despite the rain, we went out.'),
    ('Although he was poor but he was honest.', 'Although he was poor, he was honest.'), ('She told that she was busy.', 'She said that she was busy.'),
    ('He avoided to answer.', 'He avoided answering.'), ('I look forward to meet you.', 'I look forward to meeting you.'),
    ('Unless you do not work hard, you will fail.', 'Unless you work hard, you will fail.'), ('He is more cleverer than his brother.', 'He is cleverer than his brother.'),
    ('The cost of the books are high.', 'The cost of the books is high.'), ('My all friends came.', 'All my friends came.'),
    ('He is too much tired to walk.', 'He is too tired to walk.'), ('I have seen him yesterday.', 'I saw him yesterday.'),
    ('Kindly do the needful.', 'Please take the necessary action.'), ('He explained me the rule.', 'He explained the rule to me.'),
]
CHAPTERS.append(chapter('common-errors', 'Common errors in Pakistani English', """
<p>Some errors appear again and again in the answer scripts of Pakistani candidates, often because they are direct translations from Urdu or habits of office English. Examiners notice them at once. Learn the correct forms below; then test yourself.</p>
<h3>Thirty errors to remove from your writing</h3>
<div class="scroll"><table><thead><tr><th>Wrong</th><th>Right</th></tr></thead><tbody>""" +
''.join(f'<tr><td>{w}</td><td>{r}</td></tr>' for w, r in COMMON) + """</tbody></table></div>
<h3>Patterns behind the errors</h3>
<ul><li><b>Unneeded words</b>: discuss <s>about</s>, return <s>back</s>, revert <s>back</s>, order <s>for</s>, go <s>to</s> abroad, despite <s>of</s>.</li>
<li><b>Double conjunctions</b> (from Urdu "agarche … lekin"): although … <s>but</s>, though … <s>yet</s> in formal writing, unless … <s>not</s>.</li>
<li><b>Uncountable nouns used as plurals</b>: advice, furniture, information, luggage, equipment, scenery, machinery, evidence, work. Use "a piece of advice", "pieces of equipment".</li>
<li><b>Stative verbs in the continuous</b>: have (own), know, believe, understand, love, contain do not take -ing in their normal meaning.</li>
<li><b>Verb patterns</b>: avoid / enjoy / finish / suggest + -ing; look forward to / object to / be used to + -ing; explain / describe <i>something to</i> someone.</li>
<li><b>Office clichés</b>: "do the needful", "kindly revert", "please find attached herewith". Write plainly instead.</li></ul>
<!--EX:CE1--><!--EX:CE2-->
""", [
    write('CE1', 'Correct the common errors (set 1)', 'Each sentence has one common error. Rewrite it correctly.', [
        (w, r, [r]) for w, r in COMMON[:15]
    ], strict=True),
    write('CE2', 'Correct the common errors (set 2)', 'Each sentence has one common error. Rewrite it correctly.', [
        ('He insisted to go alone.', 'He insisted on going alone.', ['He insisted on going alone.']),
        ('The informations you gave were wrong.', 'The information you gave was wrong.', ['The information you gave was wrong.']),
        ('She is used to work late.', 'She is used to working late.', ['She is used to working late.']),
        ('He is knowing the answer.', 'He knows the answer.', ['He knows the answer.']),
        ('We reached to Islamabad at noon.', 'We reached Islamabad at noon.', ['We reached Islamabad at noon.']),
        ('He suggested to postpone the meeting.', 'He suggested postponing the meeting.', ['He suggested postponing the meeting.', 'He suggested that the meeting be postponed.', 'He suggested that the meeting should be postponed.']),
        ('The equipments were imported.', 'The equipment was imported.', ['The equipment was imported.']),
        ('She described me her journey.', 'She described her journey to me.', ['She described her journey to me.']),
        ('Though he tried hard, yet he failed.', 'Though he tried hard, he failed.', ['Though he tried hard, he failed.', 'Although he tried hard, he failed.']),
        ('He has passed the exam last year.', 'He passed the exam last year.', ['He passed the exam last year.']),
        ('I enjoyed to read the novel.', 'I enjoyed reading the novel.', ['I enjoyed reading the novel.']),
        ('He is angry upon me.', 'He is angry with me.', ['He is angry with me.']),
        ('The luggages were lost at the airport.', 'The luggage was lost at the airport.', ['The luggage was lost at the airport.']),
        ('Myself Ali Khan from Quetta.', 'I am Ali Khan from Quetta.', ['I am Ali Khan from Quetta.', 'My name is Ali Khan, and I am from Quetta.']),
        ('The book comprises of three parts.', 'The book comprises three parts.', ['The book comprises three parts.', 'The book consists of three parts.']),
    ], strict=True),
]))

# ---------------------------------------------------------------- Word building
CHAPTERS.append(chapter('word-building', 'Word building: roots, prefixes and suffixes', """
<p>Thousands of difficult English words are built from a small set of Latin and Greek parts. If you know the parts, you can often guess the meaning of a word you have never seen, which is very useful in synonym and antonym questions and in comprehension passages.</p>
<h3>Twenty useful roots</h3>
<div class="scroll"><table><thead><tr><th>Root</th><th>Meaning</th><th>Examples</th></tr></thead><tbody>
<tr><td>bene</td><td>good, well</td><td>benefit, benevolent, benefactor</td></tr><tr><td>mal</td><td>bad</td><td>malice, malnutrition, malevolent</td></tr>
<tr><td>chron</td><td>time</td><td>chronic, chronology, anachronism</td></tr><tr><td>graph / scrib</td><td>write</td><td>biography, inscribe, manuscript</td></tr>
<tr><td>dict</td><td>say</td><td>dictate, verdict, contradict</td></tr><tr><td>duc / duct</td><td>lead</td><td>conduct, induce, deduction</td></tr>
<tr><td>spect</td><td>look</td><td>inspect, retrospect, circumspect</td></tr><tr><td>port</td><td>carry</td><td>export, portable, transport</td></tr>
<tr><td>voc / vok</td><td>call, voice</td><td>advocate, revoke, vocal</td></tr><tr><td>cred</td><td>believe</td><td>credible, credulous, credentials</td></tr>
<tr><td>loqu / locu</td><td>speak</td><td>eloquent, loquacious, colloquial</td></tr><tr><td>ver</td><td>true</td><td>verify, veracity, verdict</td></tr>
<tr><td>path</td><td>feeling</td><td>sympathy, apathy, antipathy</td></tr><tr><td>phil</td><td>love</td><td>philanthropy, philosophy</td></tr>
<tr><td>morph</td><td>form</td><td>metamorphosis, amorphous</td></tr><tr><td>cide</td><td>kill</td><td>homicide, pesticide, genocide</td></tr>
<tr><td>omni</td><td>all</td><td>omnipresent, omnipotent, omnivore</td></tr><tr><td>ped / pod</td><td>foot</td><td>pedestrian, tripod</td></tr>
<tr><td>aqua / hydr</td><td>water</td><td>aquatic, hydropower, dehydrate</td></tr><tr><td>terr / geo</td><td>earth</td><td>territory, geography, terrestrial</td></tr></tbody></table></div>
<h3>Prefixes that change meaning</h3>
<p><b>Not / opposite</b>: un- (unfair), in-/im-/il-/ir- (incomplete, impossible, illegal, irregular), dis- (disagree), non- (non-violent), a- (amoral). <b>Wrong</b>: mis- (misuse). <b>Against</b>: anti-, contra- (antibiotic, contradict). <b>Before / after</b>: pre-, ante- / post- (prewar, antecedent, postpone). <b>Again</b>: re- (rebuild). <b>Too much / too little</b>: over-, hyper- / under-, hypo-. <b>Across</b>: trans- (transnational). <b>Between</b>: inter- (international). <b>Within</b>: intra- (intra-party).</p>
<h3>Suffixes that change the part of speech</h3>
<p><b>Nouns</b>: -tion, -ment, -ness, -ity, -ance/-ence, -ism, -ship (education, judgement, kindness, equality, tolerance, patriotism, leadership). <b>Adjectives</b>: -ful, -less, -ous, -ive, -able/-ible, -al, -ic (useful, careless, dangerous, effective, reliable, national, economic). <b>Verbs</b>: -ise/-ize, -ify, -en (modernise, simplify, widen). <b>Adverbs</b>: -ly (quickly).</p>
<!--EX:WB1--><!--EX:WB2--><!--EX:WB3-->
""", [
    mcq('WB1', 'Use the root to find the meaning', 'Choose the meaning, using the root to help you.', [
        ('Benefactor', ['a person who gives help or money', 'a person who causes harm', 'a factory worker', 'a judge'], 0),
        ('Chronic', ['lasting a long time', 'sudden and short', 'colourful', 'written'], 0),
        ('Credulous', ['too ready to believe', 'disbelieving', 'creative', 'in debt'], 0),
        ('Loquacious', ['talking a great deal', 'silent', 'local', 'lucky'], 0),
        ('Veracity', ['truthfulness', 'speed', 'greed', 'variety'], 0),
        ('Apathy', ['lack of feeling or interest', 'strong love', 'a path', 'anger'], 0),
        ('Omnipotent', ['all-powerful', 'weak', 'everywhere', 'all-knowing'], 0),
        ('Circumspect', ['cautious, looking around before acting', 'round in shape', 'suspicious', 'careless'], 0),
        ('Revoke', ['to cancel officially', 'to call again on the phone', 'to vote', 'to repair'], 0),
        ('Malnutrition', ['lack of proper food', 'too much food', 'a market', 'good health'], 0),
        ('Terrestrial', ['of the earth or land', 'terrible', 'of the sea', 'of the sky'], 0),
        ('Philanthropy', ['love of humankind shown by giving', 'study of stamps', 'hatred of people', 'study of plants'], 0),
    ]),
    fill('WB2', 'Make the opposite with a prefix', 'Write the opposite of each word using un-, in-, im-, il-, ir-, dis- or mis-.', [
        ('legal → ______', 'illegal', []), ('responsible → ______', 'irresponsible', []), ('possible → ______', 'impossible', []),
        ('honest → ______', 'dishonest', []), ('understand → ______', 'misunderstand', []), ('literate → ______', 'illiterate', []),
        ('relevant → ______', 'irrelevant', []), ('mature → ______', 'immature', []), ('competent → ______', 'incompetent', []),
        ('agree → ______', 'disagree', []), ('fortunate → ______', 'unfortunate', []), ('regular → ______', 'irregular', []),
    ]),
    fill('WB3', 'Change the word with a suffix', 'Write the form asked for.', [
        ('modern → verb: ______', 'modernise', ['modernize']), ('simple → verb: ______', 'simplify', []), ('equal → noun: ______', 'equality', []),
        ('tolerate → noun: ______', 'tolerance', []), ('lead → noun (the quality of a leader): ______', 'leadership', []), ('danger → adjective: ______', 'dangerous', []),
        ('effect → adjective: ______', 'effective', []), ('rely → adjective: ______', 'reliable', []), ('nation → adjective: ______', 'national', []),
        ('judge → noun: ______', 'judgement', ['judgment']), ('short → verb: ______', 'shorten', []), ('care → adjective meaning "without care": ______', 'careless', []),
    ]),
]))

# ---------------------------------------------------------------- Synonyms and antonyms practice
SYN = [('Abate', ['subside', 'increase', 'abandon', 'accuse'], 0), ('Candid', ['frank', 'sweet', 'secret', 'cunning'], 0),
       ('Frugal', ['thrifty', 'fruitful', 'wasteful', 'fragile'], 0), ('Lucid', ['clear', 'lucky', 'dark', 'loose'], 0),
       ('Meticulous', ['careful', 'careless', 'musical', 'metallic'], 0), ('Ubiquitous', ['everywhere', 'unique', 'rare', 'ugly'], 0),
       ('Pragmatic', ['practical', 'idealistic', 'dramatic', 'proud'], 0), ('Exacerbate', ['worsen', 'relieve', 'examine', 'exaggerate'], 0),
       ('Ephemeral', ['short-lived', 'eternal', 'emotional', 'expensive'], 0), ('Tenacious', ['persistent', 'weak', 'tense', 'tenant'], 0),
       ('Mitigate', ['lessen', 'worsen', 'migrate', 'imitate'], 0), ('Spurious', ['fake', 'genuine', 'spicy', 'speedy'], 0),
       ('Obstinate', ['stubborn', 'obedient', 'obvious', 'absent'], 0), ('Diligent', ['hard-working', 'lazy', 'delicate', 'distant'], 0),
       ('Copious', ['plentiful', 'scanty', 'copied', 'cooperative'], 0)]
ANT = [('Benevolent', ['malevolent', 'kind', 'generous', 'charitable'], 0), ('Frugal', ['extravagant', 'thrifty', 'careful', 'economical'], 0),
       ('Candid', ['evasive', 'frank', 'open', 'honest'], 0), ('Arduous', ['easy', 'difficult', 'tiring', 'laborious'], 0),
       ('Obsolete', ['modern', 'outdated', 'old', 'ancient'], 0), ('Diffident', ['confident', 'shy', 'timid', 'modest'], 0),
       ('Lethargic', ['energetic', 'sluggish', 'tired', 'slow'], 0), ('Opulent', ['poor', 'rich', 'lavish', 'grand'], 0),
       ('Haughty', ['humble', 'proud', 'arrogant', 'vain'], 0), ('Reticent', ['talkative', 'quiet', 'reserved', 'shy'], 0),
       ('Exonerate', ['convict', 'acquit', 'release', 'excuse'], 0), ('Incessant', ['intermittent', 'constant', 'endless', 'continuous'], 0),
       ('Genuine', ['counterfeit', 'real', 'authentic', 'true'], 0), ('Ameliorate', ['worsen', 'improve', 'ease', 'better'], 0),
       ('Dearth', ['abundance', 'scarcity', 'lack', 'shortage'], 0)]
import random as _r
def _shuffle(rows, seed):
    rnd = _r.Random(seed); out = []
    for w, opts, k in rows:
        o = opts[:]; right = o[k]; rnd.shuffle(o); out.append((w, o, o.index(right)))
    return out
CHAPTERS.append(chapter('synonyms-antonyms-practice', 'Synonyms and antonyms: exam practice', """
<p>The grammar-and-vocabulary question regularly asks for synonyms and antonyms of exam-level words. The best preparation is daily: learn the <a href="vocabulary-builder.html">word of the day</a>, read an editorial, and note new words with a sentence. These sets give you exam-style practice.</p>
<h3>How to attack a synonym or antonym question</h3>
<ol><li>Decide the word's <b>direction</b> first: is it positive or negative? (benevolent: positive; pernicious: negative.) Remove options in the wrong direction.</li>
<li>Look for <b>roots and prefixes</b> (see <a href="word-building.html">Word building</a>): mal- is bad, bene- is good, in-/un- reverse the meaning.</li>
<li>Beware of <b>look-alike options</b>: examiners put "frugal / fruitful", "eminent / imminent", "credible / credulous" side by side to catch careless readers.</li>
<li>For antonyms, first think of a synonym, then find its opposite among the options.</li>
<li>Never leave a question blank unless the paper has negative marking and you have no idea at all.</li></ol>
<!--EX:SA1--><!--EX:SA2--><!--EX:SA3-->
""", [
    mcq('SA1', 'Choose the synonym', 'Choose the word closest in meaning.', _shuffle(SYN, 11)),
    mcq('SA2', 'Choose the antonym', 'Choose the word most nearly opposite in meaning.', _shuffle(ANT, 12)),
    group('SA3', 'Group words of opposite meaning', ['abundance', 'dearth', 'acquit', 'convict', 'humble', 'haughty', 'modern', 'obsolete', 'frugal', 'extravagant',
                                                    'clarity', 'obscurity', 'praise', 'censure', 'timid', 'audacious', 'transient', 'permanent', 'harmful', 'innocuous'],
          [['abundance', 'dearth'], ['acquit', 'convict'], ['humble', 'haughty'], ['modern', 'obsolete'], ['frugal', 'extravagant'],
           ['clarity', 'obscurity'], ['praise', 'censure'], ['timid', 'audacious'], ['transient', 'permanent'], ['harmful', 'innocuous']], sim=False),
]))
