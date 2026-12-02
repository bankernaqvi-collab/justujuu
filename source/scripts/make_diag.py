"""CSS English diagnostic (placement) test -> source/data/english_diag.json

40 auto-marked questions in six parts that match the module's areas, plus an optional paragraph (marked by the AI examiner
when it is switched on). Write each question with the correct option FIRST; options are shuffled with a fixed seed.
Usage: python3 make_diag.py <out json>
"""
import json, random, hashlib, sys

def Q(q, right, w1, w2, w3, why):
    o = [right, w1, w2, w3]
    r = random.Random(int(hashlib.md5((q + 'e').encode()).hexdigest()[:8], 16))
    idx = [0, 1, 2, 3]; r.shuffle(idx)
    return {'q': q, 'o': [o[i] for i in idx], 'a': idx.index(0), 'why': why}

PASSAGE = ("<p>Pakistan is often described as a water-stressed country, but the description hides a more uncomfortable truth: much of the problem is one of "
           "management rather than scarcity. Agriculture uses more than ninety per cent of the water we withdraw, yet a large share is lost through seepage from "
           "unlined canals and through flood irrigation, a method that drowns fields instead of watering roots. Meanwhile, water is priced so cheaply that farmers "
           "have little reason to save it, and cities pump groundwater faster than the rains can replace it.</p>"
           "<p>None of this means that new dams are unnecessary. Storage matters in a country whose rivers carry most of their flow in a few summer months. But "
           "building reservoirs while ignoring waste is like buying a larger bucket for a leaking roof. Lining canals, metering urban supply and encouraging drip "
           "irrigation would cost less than a single large dam and would save water from the first year. The real obstacle is not money but will: each reform asks "
           "some powerful group to change its habits, and governments prefer projects they can inaugurate to policies they must enforce.</p>")

SECTIONS = [
 {'id': 'G', 'area': 'Grammar', 'title': 'Grammar', 'ins': 'Choose the word or form that correctly completes each sentence.',
  'help': [['parts-of-speech', 'Parts of speech'], ['tenses', 'Tenses'], ['subject-verb-agreement', 'Subject–verb agreement'], ['articles', 'Articles']],
  'qs': [
   Q('She ___ in Lahore since 2015.', 'has lived', 'lives', 'is living', 'lived', '"Since" with a point in time needs the present perfect: has lived.'),
   Q('Neither the minister nor his advisers ___ present at the meeting.', 'were', 'was', 'is', 'has been', 'With neither…nor, the verb agrees with the nearer subject, "advisers" (plural): were.'),
   Q('He is ___ honest man.', 'an', 'a', 'the', '(no article)', '"Honest" begins with a vowel sound (the h is silent), so it takes "an".'),
   Q('She is very good ___ mathematics.', 'at', 'in', 'on', 'with', 'We are good at a subject or skill.'),
   Q('If I ___ you, I would accept the offer.', 'were', 'am', 'will be', 'had', 'An imaginary present condition uses "were" for all persons: If I were you…'),
   Q('Choose the passive form of: "The police arrested the thief."', 'The thief was arrested by the police.', 'The thief has been arrested by the police.', 'The thief is arrested by the police.', 'The thief was being arrested by the police.', 'Simple past active (arrested) becomes simple past passive (was arrested).'),
   Q('Choose the indirect form of: He said, "I am tired."', 'He said that he was tired.', 'He said that I am tired.', 'He told that he was tired.', 'He said that he is being tired.', 'After "said", the present "am" moves back to "was", and "I" becomes "he". "Told" needs an object (told me).'),
   Q('By the time we reached the station, the train ___.', 'had left', 'has left', 'leaves', 'is leaving', 'The earlier of two past actions takes the past perfect: had left.'),
   Q('Each of the candidates ___ given a roll number slip.', 'was', 'were', 'have been', 'are', '"Each" is singular, so the verb is singular: was.'),
   Q('In "She spoke very softly", the word "very" is:', 'an adverb', 'an adjective', 'a preposition', 'a conjunction', '"Very" modifies the adverb "softly", so it is an adverb.'),
 ]},
 {'id': 'C', 'area': 'Correction', 'title': 'Sentence correction', 'ins': 'Choose the sentence that is correct.',
  'help': [['common-errors', 'Common errors'], ['sentence-correction', 'Sentence correction'], ['punctuation', 'Punctuation']],
  'qs': [
   Q('Which sentence is correct?', 'He did not come to the office yesterday.', 'He did not came to the office yesterday.', 'He not came to the office yesterday.', 'He does not came to the office yesterday.', 'After "did not", use the base form of the verb: did not come.'),
   Q('Which sentence is correct?', 'I look forward to meeting you.', 'I look forward to meet you.', 'I am looking forward to meet you.', 'I look forward for meeting you.', 'In "look forward to", "to" is a preposition, so it is followed by the -ing form.'),
   Q('Which sentence is correct?', 'The furniture in this room is new.', 'The furnitures in this room are new.', 'The furniture in this room are new.', 'The furnitures in this room is new.', '"Furniture" is uncountable: no plural form, and it takes a singular verb.'),
   Q('Which sentence is correct?', 'We discussed the problem at length.', 'We discussed about the problem at length.', 'We discussed on the problem at length.', 'We did discussion about the problem at length.', '"Discuss" takes a direct object: discuss the problem (not "discuss about").'),
   Q('Which sentence is punctuated correctly?', 'The CSS exam, which is held every year, is highly competitive.', 'The CSS exam which is held every year, is highly competitive.', 'The CSS exam, which is held every year is highly competitive.', 'The CSS exam which, is held every year is highly competitive.', 'A non-essential "which" clause is enclosed by a pair of commas.'),
   Q('Which sentence is correct?', 'Hardly had he left when it began to rain.', 'Hardly had he left than it began to rain.', 'Hardly he had left when it began to rain.', 'Hardly did he left when it began to rain.', '"Hardly" is followed by inverted word order (had he left) and pairs with "when", not "than".'),
 ]},
 {'id': 'V', 'area': 'Vocabulary', 'title': 'Vocabulary', 'ins': 'Choose the best answer.',
  'help': [['vocabulary-builder', 'Daily vocabulary builder'], ['synonyms-antonyms-practice', 'Synonyms and antonyms'], ['idioms-one-word-substitutes', 'Idioms'], ['pairs-of-words', 'Pairs of words']],
  'qs': [
   Q('A word closest in meaning to CANDID is:', 'frank', 'careful', 'cruel', 'hidden', 'Candid means honest and direct: frank.'),
   Q('A word closest in meaning to EPHEMERAL is:', 'short-lived', 'permanent', 'important', 'peaceful', 'Ephemeral means lasting a very short time.'),
   Q('A word closest in meaning to MITIGATE is:', 'lessen', 'worsen', 'measure', 'imitate', 'To mitigate is to make something less severe.'),
   Q('The word most nearly OPPOSITE to FRUGAL is:', 'extravagant', 'thrifty', 'careful', 'simple', 'Frugal means spending little; extravagant means spending too much.'),
   Q('The word most nearly OPPOSITE to AMBIGUOUS is:', 'clear', 'doubtful', 'vague', 'uncertain', 'Ambiguous means open to more than one meaning; its opposite is clear.'),
   Q('"To bell the cat" means:', 'to take on a dangerous task for others', 'to make a lot of noise', 'to be cruel to animals', 'to waste time', 'From the fable: someone must risk tying the bell on the cat.'),
   Q('"The meeting was called off" means the meeting was:', 'cancelled', 'postponed', 'started', 'announced', '"Call off" = cancel. ("Put off" = postpone.)'),
   Q('Choose the correct word: The new policy will ___ thousands of farmers.', 'affect', 'effect', 'afect', 'effects', '"Affect" is the verb (to influence); "effect" is usually the noun (a result).'),
 ]},
 {'id': 'R', 'area': 'Comprehension', 'title': 'Reading comprehension', 'ins': 'Read the passage, then answer the questions.', 'passage': PASSAGE,
  'help': [['reading-comprehension', 'Reading comprehension'], ['comprehension-practice', 'Comprehension practice']],
  'qs': [
   Q('What is the main idea of the passage?', "Pakistan's water problem is mainly one of poor management, not only of shortage.", 'Pakistan urgently needs more dams and nothing else.', 'Farmers alone are responsible for all water loss.', 'Cities use more water than agriculture.', 'The first sentence states it: the problem is "one of management rather than scarcity".'),
   Q('Why does the writer criticise flood irrigation?', 'It wastes water by drowning fields instead of watering roots.', 'It is too expensive for farmers.', 'It damages the canals.', 'It is banned in the cities.', 'The passage says it "drowns fields instead of watering roots".'),
   Q('Why, according to the passage, do farmers have little reason to save water?', 'Water is priced very cheaply.', 'The canals are lined.', 'Rain is plentiful all year.', 'Dams already store enough water.', '"Water is priced so cheaply that farmers have little reason to save it."'),
   Q('The comparison with "a larger bucket for a leaking roof" suggests that:', 'adding storage without stopping waste will not solve the problem', 'dams should never be built', 'many roofs in Pakistan leak', 'buckets are cheaper than dams', 'A bigger bucket does not fix the leak: storage alone does not fix waste.'),
   Q("What is the writer's view of new dams?", 'They are useful but not enough on their own.', 'They are a complete waste of money.', 'They are the only solution.', 'The writer does not mention them.', '"None of this means that new dams are unnecessary", but reforms must come with them.'),
   Q('In the last line, "inaugurate" most nearly means:', 'formally open', 'criticise', 'pay for', 'design', 'Governments like projects they can open at a ceremony.'),
 ]},
 {'id': 'P', 'area': 'Precis', 'title': 'Precis skills', 'ins': 'These questions are about the same passage.',
  'help': [['precis-writing', 'Precis writing'], ['precis-practice', 'Precis practice']],
  'qs': [
   Q('Which is the best title for the passage?', 'Managing Water, Not Just Storing It', 'The History of Dams in Pakistan', 'The Life of a Farmer', 'Summer Rains in Pakistan', 'A precis title states the central idea in a few words.'),
   Q('Which sentence is the best one-sentence precis of the passage?', "Pakistan's water crisis comes more from waste and weak management than from shortage, so cheap reforms such as lined canals, metering and drip irrigation must accompany new dams, though they need political will.", 'Building a larger bucket for a leaking roof is like building reservoirs while ignoring waste, as the writer says.', 'Pakistan should immediately build five new dams to end its water crisis forever.', 'Agriculture uses more than ninety per cent of the water, and cities pump groundwater.', 'It keeps the central idea and the main reasons, in your own words, without copying examples or adding opinions.'),
   Q('A precis of a 300-word passage should normally be about:', '100 words', '30 words', '200 words', '300 words', 'A precis is about one-third of the original.'),
   Q('Which of these should usually be LEFT OUT of a precis?', 'Examples and comparisons such as the bucket image', 'The central idea', "The writer's main conclusion", 'The key reasons that support the idea', 'Illustrations and figures of speech are dropped; ideas and reasons stay.'),
 ]},
 {'id': 'E', 'area': 'Essay', 'title': 'Essay skills', 'ins': 'Choose the best answer.',
  'help': [['writing-clear-sentences', 'Writing clear sentences'], ['building-paragraphs', 'Building paragraphs'], ['critical-thinking-arguments', 'Critical thinking'], ['thesis-workshop', 'Thesis workshop'], ['outline', 'The outline']],
  'qs': [
   Q('Which is the best thesis statement for the topic "Is democracy the best form of government for Pakistan?"', 'Democracy remains the best system for Pakistan because it gives citizens a peaceful way to hold rulers to account, but it will deliver only if local government, accountability and education are strengthened.', 'Democracy is a form of government in which people elect their rulers.', 'In this essay I will discuss democracy in Pakistan.', 'Some people like democracy and some people do not.', 'A thesis takes a clear position, answers the question and gives the main reasons.'),
   Q('In a body paragraph, the topic sentence:', 'states the main point of the paragraph', 'gives a statistic', 'summarises the whole essay', 'must come at the end', 'The topic sentence (the P in PEEL) tells the reader what the paragraph will prove.'),
   Q('"My uncle smoked all his life and lived to ninety, so smoking is harmless." This argument is weak because it:', 'treats a single example as proof (hasty generalisation)', 'quotes an expert', 'uses too many statistics', 'considers the other side', 'One case cannot prove a general rule.'),
   Q('Choose the best connector: "Pakistan has rich natural resources. ___, it imports much of its energy."', 'However', 'Therefore', 'Similarly', 'For example', 'The second sentence contrasts with the first, so a contrast connector is needed.'),
   Q('Which is the most logical order for an argumentative essay?', 'Introduction with thesis → arguments → counter-argument and rebuttal → conclusion', 'Conclusion → introduction → arguments → thesis', 'Arguments → thesis → introduction → conclusion', 'Counter-argument → conclusion → introduction → arguments', 'The thesis comes first, the arguments prove it, objections are answered, and the conclusion returns to the thesis.'),
   Q('Which sentence suits a formal CSS essay best?', 'Rising inflation has reduced the purchasing power of salaried families.', 'Inflation is like super bad for everyone these days.', 'Everybody knows inflation is killing us, right?', 'Inflation, inflation everywhere, and not a rupee to spend!', 'Formal, precise and free of slang, exaggeration and rhetorical questions.'),
 ]},
]

WRITING = {'title': 'Writing sample (optional)', 'words': [120, 180],
           'ins': 'Write ONE paragraph of 120 to 180 words on one of these topics. Start with a clear topic sentence, support it with a reason and an example, and end with a linking sentence.',
           'topics': ['Social media has done more harm than good to young people in Pakistan.', 'Education is the key to Pakistan\'s economic progress.',
                      'Climate change is the biggest threat Pakistan faces today.'],
           'check': ['My paragraph opens with a clear topic sentence that takes a position.', 'I gave at least one reason and one specific example.',
                     'I explained how the example supports my point.', 'Every sentence stays on the topic.', 'I ended with a sentence that links back to the point.',
                     'I checked spelling, tenses and subject–verb agreement.']}

out = {'sections': SECTIONS, 'writing': WRITING, 'minutes': 30,
       'bands': [[75, 'Strong foundations', 'You have the basics for the exam. Keep working through both corners and start timed practice early.'],
                 [50, 'Developing', 'You have a base to build on. Work through the corners level by level and give extra time to your weaker parts below.'],
                 [0, 'Foundation', 'Start with the basics. Follow the corners from Level 1, learn a word a day, and take this test again in four to six weeks.']]}
assert sum(len(s['qs']) for s in SECTIONS) == 40
json.dump(out, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('diagnostic questions', sum(len(s['qs']) for s in SECTIONS))
