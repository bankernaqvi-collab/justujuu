"""Justujuu-written HAT questions (16 Dec 2026), added by hat_fresh.py to the owner's HAT bank after its near-copies are trimmed.

A student commented that the HAT section repeated itself: the owner's bank had 20 reading passages that were two stories with
the nouns swapped, ten arguments that were one argument, 35 ordering puzzles of one pattern and quantitative templates repeated
ten times. Everything here is original. Passages, arguments, syllogisms and relations are written by hand; directions, codes,
ordering puzzles and sums are generated, and every answer is computed (ordering puzzles by trying every order).
Each function returns {topic name: [question dicts]}; a question is {'q', 'o', 'a', 'ex'} and, for a passage or puzzle,
the passage comes first in 'q', separated from the question by a blank line.
"""
import itertools, math, random
from fractions import Fraction

R = random.Random(20261216)


def Q(q, right, wrong, ex, passage=None):
    """Options in a fixed random order; the right answer's index is stored."""
    opts = [right] + list(wrong)
    assert len(set(map(str, opts))) == 4, opts
    R.shuffle(opts)
    return {'q': (passage + '\n\n' + q) if passage else q, 'o': [str(x) for x in opts], 'a': opts.index(right), 'ex': ex}


# ---------------------------------------------------------------- reading comprehension (four new passages)
P_HEAT = ('Cities are often several degrees warmer than the countryside around them, an effect known as the urban heat island. '
          'Concrete, asphalt and brick absorb sunlight during the day and release it slowly at night, so city streets cool far less '
          'after sunset than open fields do. Trees reduce this effect in two ways: their canopies shade surfaces that would otherwise '
          'store heat, and water evaporating from their leaves cools the surrounding air. Planting, however, is not a simple fix. '
          'A young tree needs regular watering for its first few years, and a species chosen only because it grows quickly may demand '
          'more water than a dry city can spare. Planners therefore increasingly prefer native species, which are adapted to local '
          'rainfall, even though they may take longer to provide shade.')
P_DAIRY = ('In many villages, small dairy farmers once sold their milk to a single middleman who set the price, collected the milk late '
           'and paid weeks afterwards. When farmers in one district formed a cooperative, they pooled their milk at a shared chilling '
           'centre, which kept it fresh for longer and allowed it to be sold directly to a processing plant. Because the cooperative '
           'could promise a steady supply of chilled milk, it negotiated a higher price than any single farmer could have obtained, '
           'and members were paid every ten days. The benefits were not equal, however. Farmers who lived far from the chilling centre '
           'spent more on transport, and some of them continued to sell to the middleman, who still came to their doors.')
P_SLEEP = ('In a study of language learners, two groups of volunteers memorised the same list of fifty new words in the evening. '
           'One group then slept normally; the other stayed awake through the night under supervision. Both groups were tested at nine '
           'the next morning. The group that had slept recalled thirty-one words on average; the group kept awake recalled twenty-two. '
           'The researchers concluded that sleep soon after learning helps the brain to retain new material. They cautioned, however, '
           'that every volunteer was a university student between eighteen and twenty-four, and that the results might not hold for '
           'older learners.')
P_PAPER = ('Paper was invented in China and, according to a well-known story, the craft reached the Islamic world after the Battle of '
           'Talas in 751, when Chinese prisoners taught it in Samarkand. Whatever the truth of the story, paper mills were working in '
           'Baghdad by the end of the eighth century. Paper was far cheaper than parchment, which was made from animal skins, and '
           'easier to produce in large quantities than papyrus, which grew only in Egypt. As a result, books became more affordable, '
           'government offices kept more records, and libraries grew. The change was gradual, however: parchment stayed in use for '
           'important documents for a long time, partly because it lasted longer.')


def reading():
    out = []
    p = P_HEAT
    out += [Q('Which statement best expresses the main idea of the passage?', 'Trees can reduce urban heat, but the trees planted must suit local conditions.',
              ['Cities should stop building with concrete and asphalt.', 'Fast-growing trees are the best way to cool a city.', 'The countryside is cooler because it receives less sunlight.'],
              'The passage explains how trees cool cities and then warns that species must suit the local water supply; the other choices are not claimed.', p),
            Q('According to the passage, why do city streets stay warm after sunset?', 'Concrete, asphalt and brick release the heat they stored during the day.',
              ['Trees give off warm air at night.', 'Cities receive more sunlight than open fields.', 'Evaporation from leaves stops after dark.'],
              'The second sentence says these materials absorb sunlight by day and release it slowly at night.', p),
            Q('The two ways in which trees cool a city, according to the passage, are', 'shading surfaces and cooling the air as water evaporates from their leaves.',
              ['absorbing heat at night and blocking the wind.', 'reducing traffic and storing rainwater.', 'reflecting sunlight and lowering humidity.'],
              'The passage names canopy shade and evaporation from leaves.', p),
            Q('Which can be inferred about trees chosen only because they grow quickly?', 'They may be unsuitable for a city that is short of water.',
              ['They always give less shade than native species.', 'They need no watering when young.', 'Most planners now prefer them.'],
              'The passage says such a species may demand more water than a dry city can spare; planners now prefer native species instead.', p),
            Q('As used in the passage, “spare” most nearly means', 'afford to give', ['save for later', 'protect', 'replace'],
              'A city that cannot “spare” water cannot afford to give that much of it away.', p)]
    p = P_DAIRY
    out += [Q('The passage is mainly concerned with', 'how a cooperative changed the way farmers sold milk, and the limits of that change.',
              ['why middlemen should be banned from villages.', 'how milk is processed at a plant.', 'the history of dairy farming in the region.'],
              'It describes the cooperative’s gains (chilling, better price, faster payment) and then its uneven benefits.', p),
            Q('The cooperative obtained a higher price chiefly because it', 'could promise the plant a steady supply of chilled milk.',
              ['paid its members every ten days.', 'removed transport costs for every farmer.', 'sold milk directly to households.'],
              'The passage links the higher price to the steady supply of chilled milk (“Because the cooperative could promise…”).', p),
            Q('Some distant farmers kept selling to the middleman most probably because', 'he collected the milk from their doors, saving them transport costs.',
              ['he paid more than the cooperative.', 'they were not allowed to join the cooperative.', 'their milk was not fresh enough for the centre.'],
              'Distant farmers spent more on transport, and the middleman still came to their doors; nothing suggests he paid more.', p),
            Q('Which change for members is stated in the passage?', 'They were paid sooner than before.',
              ['They no longer needed to chill their milk.', 'All of them spent less on transport.', 'They began processing milk themselves.'],
              'Before, the middleman paid weeks afterwards; members of the cooperative were paid every ten days.', p),
            Q('Which phrase best describes the author’s view of the cooperative?', 'balanced, noting gains and drawbacks', ['wholly enthusiastic', 'openly hostile', 'indifferent'],
              'The author lists real gains and then says “the benefits were not equal”.', p)]
    p = P_SLEEP
    out += [Q('On average, how many more words did the group that slept recall than the group kept awake?', '9', ['11', '19', '31'],
              '31 − 22 = 9 words.', p),
            Q('What did the researchers conclude?', 'Sleep soon after learning helps people retain what they have learnt.',
              ['Students learn best at night.', 'Staying awake improves concentration.', 'Older learners remember fewer words.'],
              'This is their stated conclusion; the age point is only a caution, not a finding.', p),
            Q('Which limitation do the researchers themselves point out?', 'All the volunteers came from a narrow age group.',
              ['The word list was too short.', 'The test was held too early in the morning.', 'The two groups studied different words.'],
              'They cautioned that every volunteer was a student aged 18 to 24.', p),
            Q('Why were both groups most probably tested at the same time?', 'So that the time between learning and testing was the same for both groups.',
              ['Because the volunteers had classes later in the day.', 'Because memory is always best at nine in the morning.', 'Because the group that slept woke up at nine.'],
              'Testing both groups at nine keeps the delay equal, so sleep is the main difference between them.', p),
            Q('Which finding, if true, would most weaken the researchers’ conclusion?', 'The group kept awake had been given a harder version of the word list.',
              ['Both groups were tested again a week later and the group that slept still remembered more.', 'The volunteers were paid for taking part.', 'A repeat of the study gave similar results.'],
              'A harder list would explain the lower score without sleep; the other findings either support the conclusion or are irrelevant.', p)]
    p = P_PAPER
    out += [Q('The author’s attitude towards the story of the Battle of Talas is best described as', 'cautious: the story is reported but not treated as certain.',
              ['completely convinced', 'dismissive and mocking', 'uninterested in where paper came from'],
              '“According to a well-known story” and “Whatever the truth of the story” show caution.', p),
            Q('According to the passage, papyrus was less practical than paper because', 'it grew only in Egypt.',
              ['it was made from animal skins.', 'it lasted longer than paper.', 'it was more expensive than parchment.'],
              'The passage says papyrus grew only in Egypt; animal skins describe parchment.', p),
            Q('Which result of cheaper paper is NOT mentioned in the passage?', 'Faster travel between cities', ['More affordable books', 'More government records', 'Larger libraries'],
              'Books, records and libraries are all named; travel is not.', p),
            Q('Why did parchment stay in use for important documents?', 'It lasted longer than paper.', ['It was cheaper than paper.', 'Paper mills had closed.', 'It could be made anywhere.'],
              'The last sentence says parchment stayed in use “partly because it lasted longer”.', p),
            Q('The word “gradual” in the passage is closest in meaning to', 'slow and step by step', ['sudden', 'complete', 'unexpected'],
              'A gradual change happens slowly, a step at a time.', p)]
    return out


# ---------------------------------------------------------------- critical reasoning (sixteen separate arguments)
def arguments():
    A = []
    def add(arg, q, right, wrong, ex): A.append(Q(q, right, wrong, ex, arg))
    add('Accidents at a busy junction fell by 40 percent in the year after a speed camera was installed there. The traffic police conclude that the camera made the junction safer.',
        'Which of the following, if true, most weakens the conclusion?', 'In the same year the junction was rebuilt with a new signal and wider lanes.',
        ['Many drivers dislike speed cameras.', 'Speed cameras are used in many countries.', 'Accidents at the junction had been rising before the camera was installed.'],
        'If the junction was also rebuilt, the redesign rather than the camera could explain the fall.')
    add('Employees who took a company’s new online training course made fewer errors over the next month than employees who did not. The managers conclude that the course reduces errors.',
        'Which of the following, if true, most strengthens the conclusion?', 'Employees were assigned to the course at random, and both groups had made the same number of errors before it.',
        ['The course is cheaper than classroom training.', 'The employees who chose the course were already the most careful workers.', 'Many employees enjoyed the course.'],
        'Random assignment and equal starting points rule out the main alternative explanation, that careful workers chose the course.')
    add('Ayesha will pass her driving test, because she has practised with an instructor for three months.',
        'The argument depends on which assumption?', 'Three months of practice with an instructor is enough to pass the test.',
        ['Ayesha owns a car.', 'The test is held every month.', 'Most people fail the test at the first attempt.'],
        'Without assuming the practice is enough, the conclusion does not follow from the reason given.')
    add('Every member of the debating club speaks well in public. Bilal speaks well in public. Therefore Bilal is a member of the debating club.',
        'Which of the following describes the flaw in the reasoning?', 'It treats a quality all members share as if only members had it.',
        ['It draws a general rule from a single example.', 'It attacks Bilal instead of his argument.', 'It uses one word in two different senses.'],
        'All members speak well, but others may too; speaking well does not prove membership.')
    add('All the shops on Mall Road close at 9 pm. The Book Corner is on Mall Road. Some shops that close at 9 pm open on Sundays.',
        'If these statements are true, which of the following must also be true?', 'The Book Corner closes at 9 pm.',
        ['The Book Corner opens on Sundays.', 'Every shop that opens on Sundays is on Mall Road.', 'No shop on Mall Road opens on Sundays.'],
        'The first two statements give this directly; the Sunday statement says nothing certain about the Book Corner.')
    add('Over ten years a town’s population fell, yet the number of houses built there each year rose.',
        'Which of the following, if true, best explains this?', 'Families grew smaller, so the same number of people needed more separate homes.',
        ['Building materials became more expensive.', 'Most residents rented their homes.', 'Several of the town’s schools closed.'],
        'Smaller households mean more homes are needed per person, which reconciles fewer people with more houses.')
    add('A survey of readers of a farming magazine found that 80 percent support a new fertiliser subsidy. The magazine’s editor concludes that most citizens of the country support it.',
        'Which of the following, if true, most weakens the editor’s conclusion?', 'Readers of a farming magazine are far more likely than other citizens to benefit from the subsidy.',
        ['The survey was carried out online.', 'The subsidy will cost the government money.', 'Some readers did not answer every question.'],
        'The sample is not representative of all citizens, so the result cannot be extended to them.')
    add('The library will now open at 8 am instead of 10 am, so more students will use it before their classes.',
        'The conclusion depends on which assumption?', 'Some students would use the library before classes if it were open.',
        ['Classes begin at 8 am.', 'The library has enough books for everyone.', 'Most students prefer to study at home.'],
        'If no student wanted to come early, opening earlier would not raise use before classes.')
    add('Sixty adults who drank green tea every day for three months had lower blood pressure at the end than at the start. A doctor concludes that green tea lowers blood pressure.',
        'Which of the following, if true, most strengthens the doctor’s conclusion?', 'A similar group who drank plain hot water over the same three months showed no change in blood pressure.',
        ['Green tea is popular in many countries.', 'Several of the tea drinkers also began exercising during the study.', 'The participants said they enjoyed the tea.'],
        'A comparison group without tea and with no change makes the tea the likely cause; extra exercise would weaken the claim.')
    add('If it rains, the match will be postponed. The match was not postponed.',
        'Which of the following must be true?', 'It did not rain.', ['It rained.', 'The match was cancelled.', 'The match will be held next week.'],
        'If rain always leads to postponement, no postponement means no rain (denying the consequence).')
    add('Umbrella sales at a shop doubled in July. The manager says this was because of the new window display put up on 1 July.',
        'Which of the following, if true, most weakens the manager’s explanation?', 'July was the city’s wettest month in ten years.',
        ['The window display was expensive.', 'The shop also sells raincoats.', 'The manager designed the display himself.'],
        'Heavy rain offers another cause for the rise in umbrella sales.')
    add('A school says its new reading programme has improved results, because pupils’ average reading score rose this year.',
        'Which of the following would be most useful in evaluating the school’s claim?', 'Whether reading scores also rose at similar schools without the programme.',
        ['How much the programme cost.', 'Whether teachers liked the programme.', 'How many books the school library holds.'],
        'If scores rose just as much elsewhere, the programme may not be the cause.')
    add('Towns with more hospitals record more deaths each year. Therefore hospitals make towns less healthy.',
        'Which of the following best describes the flaw in the argument?', 'It overlooks that larger towns tend to have both more hospitals and more deaths.',
        ['It uses figures from a single year.', 'It ignores the cost of running hospitals.', 'It assumes every hospital is the same size.'],
        'Population size explains both figures; a link between two things does not show that one causes the other.')
    add('No member of the cricket team is under eighteen. Some members of the cricket team are students.',
        'If these statements are true, which of the following must also be true?', 'Some students are eighteen or older.',
        ['All students are eighteen or older.', 'No student is under eighteen.', 'Some students are not members of the team.'],
        'The students who are team members are eighteen or older, so at least some students are; nothing is said about other students.')
    add('All mammals breathe air. A whale is a mammal. So a whale breathes air.',
        'Which of the following arguments has the same logical form?', 'All metals conduct electricity. Copper is a metal. So copper conducts electricity.',
        ['Some birds cannot fly. A penguin is a bird. So a penguin cannot fly.', 'All fish live in water. A frog lives in water. So a frog is a fish.', 'If it is sunny, we go out. We went out. So it was sunny.'],
        'Both are “All A are B; X is A; so X is B”. The others use “some”, or reverse the link, which is invalid.')
    add('To reduce litter in a park, the council plans to double the number of rubbish bins there.',
        'Which of the following, if true, most casts doubt on the plan?', 'Most litter in the park is dropped within a few steps of a bin that is less than half full.',
        ['Rubbish bins are cheap to buy.', 'The number of visitors to the park is rising.', 'The park has several entrances.'],
        'If people already ignore nearby bins with space in them, more bins are unlikely to help.')
    return A


# ---------------------------------------------------------------- logical deduction: syllogisms, relations, directions, codes
CONC = ['Only conclusion I follows', 'Only conclusion II follows', 'Both conclusions follow', 'Neither conclusion follows']


def syl(st, c1, c2, ans, ex):
    q = f'Statements: {st} Conclusions: (I) {c1} (II) {c2}\n\nWhich conclusion follows from the statements?'
    return Q(q, CONC[ans], [c for c in CONC if c != CONC[ans]], ex)


def deduction():
    out = [
        syl('All pens are tools. Some tools are red.', 'Some pens are red.', 'Some tools are pens.', 1,
            'If all pens are tools, some tools are pens. The red tools need not be pens, so I does not follow.'),
        syl('All doctors are graduates. No graduate is illiterate.', 'No doctor is illiterate.', 'Some graduates are doctors.', 2,
            'Doctors are inside the graduates, and no graduate is illiterate, so no doctor is; and some graduates are the doctors.'),
        syl('Some cats are pets. Some pets are dogs.', 'Some cats are dogs.', 'Some dogs are pets.', 1,
            '“Some pets are dogs” means the same as “some dogs are pets”. The pets that are cats and the pets that are dogs may be different, so I does not follow.'),
        syl('No apple is a stone. All stones are hard.', 'No apple is hard.', 'Some hard things are not apples.', 1,
            'The stones are hard and are not apples, so some hard things are not apples. Apples may still be hard in other ways, so I does not follow.'),
        syl('All roses are flowers. All flowers fade.', 'All roses fade.', 'Some things that fade are roses.', 2,
            'Roses are flowers and all flowers fade, so all roses fade; therefore some things that fade are roses.'),
        syl('Some books are novels. No novel is a magazine.', 'Some books are not magazines.', 'No book is a magazine.', 0,
            'The books that are novels cannot be magazines, so some books are not magazines. Other books may be magazines, so II does not follow.'),
        Q('Pointing to a man, Sana said, “He is the son of my grandfather’s only son.” How is the man related to Sana?', 'Brother', ['Cousin', 'Uncle', 'Father'],
          'Her grandfather’s only son is her father; her father’s son is her brother.'),
        Q('A is the brother of B. B is the daughter of C. D is the father of C. How is A related to D?', 'Grandson', ['Son', 'Nephew', 'Brother'],
          'A is a child of C (B’s brother), and D is C’s father, so A is D’s grandson.'),
        Q('Ali’s mother is the only daughter of Kamran’s father. How is Kamran related to Ali?', 'Maternal uncle', ['Father', 'Brother', 'Grandfather'],
          'The only daughter of Kamran’s father is Kamran’s sister, who is Ali’s mother; so Kamran is Ali’s mother’s brother.'),
        Q('X is the husband of Y. Y is the sister of Z. Z is the son of W. How is X related to W?', 'Son-in-law', ['Son', 'Brother-in-law', 'Nephew'],
          'Y is W’s daughter (Z’s sister), and X is married to her, so X is W’s son-in-law.'),
        Q('Introducing a woman, Imran said, “She is the wife of my mother’s only son.” How is the woman related to Imran?', 'Wife', ['Sister', 'Sister-in-law', 'Mother'],
          'His mother’s only son is Imran himself, so the woman is his wife.'),
        Q('In the morning, with the sun behind her, Zara sees her shadow in front of her. Which direction is she facing?', 'West', ['East', 'North', 'South'],
          'The morning sun is in the east; with it behind her she faces west, and her shadow falls in front of her.'),
    ]
    # directions, computed
    D = {'north': (0, 1), 'east': (1, 0), 'south': (0, -1), 'west': (-1, 0)}
    order = ['north', 'east', 'south', 'west']
    def walk(start, moves):
        x = y = 0; h = order.index(start); txt = []
        for i, (turn, km) in enumerate(moves):
            if turn: h = (h + (1 if turn == 'right' else -1)) % 4
            dx, dy = D[order[h]]; x += dx * km; y += dy * km
        return x, y
    def place(x, y):
        if x == 0 and y == 0: return 'At the starting point'
        ns = 'north' if y > 0 else 'south' if y < 0 else ''
        ew = 'east' if x > 0 else 'west' if x < 0 else ''
        d = math.hypot(x, y); dd = int(d) if d == int(d) else round(d, 2)
        return f'{dd} km {ns}{"-" if ns and ew else ""}{ew}'
    for name, start, moves in [('Hamid', 'north', [(None, 4), ('right', 3), ('right', 4)]),
                               ('Asma', 'west', [(None, 5), ('left', 2), ('left', 5)]),
                               ('Usman', 'east', [(None, 6), ('left', 8)]),
                               ('Rabia', 'south', [(None, 3), ('left', 7), ('left', 3), ('right', 2)])]:
        x, y = walk(start, moves)
        steps = f'walks {moves[0][1]} km {start}' + ''.join(f', turns {t} and walks {k} km' for t, k in moves[1:])
        right = place(x, y)
        wrong = []
        for cand in [place(-x, -y), place(y, x), place(x + (moves[-1][1] if x == 0 else 0), y + (moves[-1][1] if y == 0 else 0)),
                     f'{sum(k for _, k in moves)} km {start}', place(x, -y), place(-x, y)]:
            if cand != right and cand not in wrong: wrong.append(cand)
        out.append(Q(f'{name} {steps}. How far, and in which direction, is {name} from the starting point?', right, wrong[:3],
                     f'Plot the walk: the final position is {abs(x)} km {"east" if x > 0 else "west" if x < 0 else ""} and {abs(y)} km {"north" if y > 0 else "south" if y < 0 else ""} of the start'
                     .replace(' 0 km  and', '').replace(' and 0 km ', '') + (f'; by Pythagoras the distance is √({x}² + {y}²) = {place(x, y).split()[0]} km.' if x and y else '.')))
    # turning on the spot
    h = order.index('south'); h = (h + 1) % 4; h = (h + 2) % 4; h = (h - 1) % 4
    out.append(Q('A man faces south. He turns 90° clockwise, then 180°, then 90° anticlockwise. Which direction does he face now?', order[h].capitalize(),
                 [d.capitalize() for d in order if d != order[h]], 'South → (90° clockwise) west → (180°) east → (90° anticlockwise) north.'))
    # codes, computed
    shift = lambda w, k: ''.join(chr((ord(c) - 65 + k) % 26 + 65) for c in w)
    out.append(Q('In a code, CAT is written as DBU. How is DOG written in that code?', shift('DOG', 1), [shift('DOG', -1), shift('DOG', 2), 'DOG'[::-1]],
                 'Each letter moves one place forward in the alphabet: D→E, O→P, G→H.'))
    out.append(Q('In a code, MANGO is written as KYLEM. How is APPLE written in that code?', shift('APPLE', -2), [shift('APPLE', 2), shift('APPLE', -1), 'ELPPA'],
                 'Each letter moves two places back: A→Y, P→N, P→N, L→J, E→C.'))
    out.append(Q('In a code, FRIEND is written as DNEIRF. How is MOTHER written in that code?', 'MOTHER'[::-1], ['MOTHRE', 'TOMREH', 'ROTHEM'],
                 'The word is written backwards: MOTHER → REHTOM.'))
    pos = lambda w: '-'.join(str(ord(c) - 64) for c in w)
    out.append(Q('If BOOK is written as 2-15-15-11, how is DESK written?', pos('DESK'), [pos('DESK').replace('19', '18'), pos('DUSK'), '4-5-19-12'],
                 'Each letter is replaced by its place in the alphabet: D=4, E=5, S=19, K=11.'))
    out.append(Q('In a code, each letter of a word is replaced by the letter that follows it, and the word is then written backwards. How is PEN written?', shift('PEN', 1)[::-1],
                 [shift('PEN', 1), shift('PEN', -1)[::-1], 'NEP'], 'PEN → QFO (each letter moved one forward) → OFQ (written backwards).'))
    return out


# ---------------------------------------------------------------- ordering puzzles, each checked by trying every order
CTX = [('Six speakers', 'speak in turn at a seminar, one after another', 'speaks', 'slot'),
       ('Six books', 'stand in a row on a shelf, numbered from the left', 'stands', 'place'),
       ('Six patients', 'are seen by a doctor one at a time', 'is seen', 'turn'),
       ('Six flights', 'take off one after another from a runway', 'takes off', 'slot'),
       ('Six parcels', 'are delivered in order during a morning', 'is delivered', 'turn'),
       ('Six papers', 'are scheduled on six consecutive days of an exam', 'is held', 'day'),
       ('Six cars', 'are parked in a row of numbered bays', 'is parked', 'bay'),
       ('Six interviews', 'take place one after another on the same day', 'takes place', 'slot')]
NAMES = ['FGHJKL', 'MNOPRS', 'BCDEFG', 'PQRSTU', 'JKLMNO', 'TUVWXY', 'GHJKLM', 'RSTUVW']


def ordering():
    out = []
    made = 0; tries = 0
    while made < 8 and tries < 4000:
        tries += 1
        L = NAMES[made]; noun, setting, verb, unit = CTX[made]; pr = 'on' if unit == 'day' else 'in'
        kinds = ['before', 'next', 'gap', 'not_adj', 'pos', 'not_pos', 'between']
        cons = []
        for _ in range(R.choice([3, 4])):
            k = R.choice(kinds); a, b, c = R.sample(L, 3); p = R.randint(1, 6)
            cons.append((k, a, b, c, p))
        if len({c[0] for c in cons}) < 3: continue
        def ok(o, c):
            k, a, b, cc, p = c; i, j = o.index(a), o.index(b)
            return {'before': i < j, 'next': j == i + 1, 'gap': abs(i - j) == 3, 'not_adj': abs(i - j) > 1,
                    'pos': i == p - 1, 'not_pos': i != p - 1, 'between': min(i, j) < o.index(cc) < max(i, j)}[k]
        sols = [o for o in itertools.permutations(L) if all(ok(o, c) for c in cons)]
        if not 3 <= len(sols) <= 14: continue
        def say(c):
            k, a, b, cc, p = c
            return {'before': f'{a} {verb} at some time before {b}.', 'next': f'{b} {verb} immediately after {a}.',
                    'gap': f'Exactly two others come between {a} and {b}.', 'not_adj': f'{a} and {b} are not next to each other.',
                    'pos': f'{a} is {pr} {unit} {p}.', 'not_pos': f'{a} is not {pr} {unit} {p}.', 'between': f'{cc} comes somewhere between {a} and {b}.'}[k]
        passage = f'{noun}, {", ".join(L[:-1])} and {L[-1]}, {setting}, {pr} {unit}s 1 to 6, under these conditions: ' + ' '.join(f'({i}) {say(c)}' for i, c in enumerate(cons, 1))
        allp = list(itertools.permutations(L))
        # 1. which order could be right
        good = R.choice(sols); bad = []
        for o in R.sample(allp, len(allp)):
            if not all(ok(o, c) for c in cons) and o not in bad: bad.append(o)
            if len(bad) == 3: break
        fmt = lambda o: ', '.join(o)
        out.append(Q(f'Which of the following could be the order, from {unit} 1 to {unit} 6?', fmt(good), [fmt(o) for o in bad],
                     f'{fmt(good)} meets every condition; each of the other orders breaks at least one of them.', passage))
        # 2. must be true / could be true, from statements about positions
        stm = {}
        for x in L:
            for p in range(1, 7):
                stm[f'{x} is {pr} {unit} {p}.'] = lambda o, x=x, p=p: o.index(x) == p - 1
            for y in L:
                if x != y: stm[f'{x} comes before {y}.'] = lambda o, x=x, y=y: o.index(x) < o.index(y)
        single = [[o for o in allp if ok(o, c)] for c in cons]   # a statement that one condition gives on its own is too easy
        trivial = lambda f: any(all(f(o) for o in grp) for grp in single)
        must = [s for s, f in stm.items() if all(f(o) for o in sols) and not trivial(f)]
        cant = [s for s, f in stm.items() if not any(f(o) for o in sols)]
        if must and len(cant) >= 3:
            m = R.choice(must); w = R.sample([s for s, f in stm.items() if any(f(o) for o in sols) and not all(f(o) for o in sols)], 3)
            out.append(Q('Which of the following must be true?', m, w, f'It holds in every order that meets the conditions ({len(sols)} orders are possible); each other statement fails in at least one of them.', passage))
        # 3. conditional: fix one item to a position
        fixes = [(x, p) for x in L for p in range(1, 7) if 1 < sum(o.index(x) == p - 1 for o in sols) < len(sols)]
        R.shuffle(fixes)
        for x, p in fixes:
            sub = [o for o in sols if o.index(x) == p - 1]
            who = [(y, q) for y in L for q in range(1, 7) if y != x and all(o.index(y) == q - 1 for o in sub) and not all(o.index(y) == q - 1 for o in sols)]
            if not who: continue
            y, q = R.choice(who)
            right = f'{y} is {pr} {unit} {q}.'
            wrong = R.sample([s for s, f in stm.items() if not all(f(o) for o in sub) and s != right and s.split()[0] != x], 3)
            out.append(Q(f'If {x} is {pr} {unit} {p}, which of the following must be true?', right, wrong,
                         f'With {x} {pr} {unit} {p}, the conditions leave {len(sub)} possible order{"s" if len(sub) > 1 else ""}, and in {"each of them" if len(sub) > 1 else "it"} {y} is {pr} {unit} {q}.', passage))
            break
        made += 1
    return out


# ---------------------------------------------------------------- quantitative: new kinds of sum, three of each, answers computed
def near(v, k=3, step=None):
    """Plausible wrong numbers near v."""
    v = Fraction(v); step = step or max(1, abs(v) // 10 or 1)
    cands = [v + step, v - step, v + 2 * step, v * 2, v / 2 if v % 2 == 0 else v + 3 * step, v - 2 * step]
    out = []
    for c in cands:
        if c != v and c > 0 and c not in out: out.append(c)
    return out[:k]


def num(x):
    x = Fraction(x)
    if x.denominator == 1: return f'{x.numerator:,}' if abs(x) >= 10000 else str(x.numerator)
    f = float(x); return f'{f:.2f}'.rstrip('0').rstrip('.')


def quant():
    T = {'Arithmetic: percentages, profit, interest and speed': [], 'Algebra, logarithms and polynomials': [], 'Sequences and series': [],
         'Geometry and measurement': [], 'Probability and statistics': [], 'Complex numbers': []}
    A, G, S, M, P, C = (T[k] for k in T)
    def addn(lst, q, v, ex, wrong=None, unit=''):
        w = []
        for x in list(wrong or []) + near(v, 6):   # distinct, positive, never the answer
            if num(x) != num(v) and Fraction(x) > 0 and num(x) not in map(num, w): w.append(x)
        w = w[:3]
        lst.append(Q(q, num(v) + unit, [num(x) + unit for x in w], ex))
    for a, b, c in [(60, 40, ''), (45, 30, ''), (80, 20, '')]:   # average speed of a round trip
        v = Fraction(2 * a * b, a + b)
        addn(A, f'A car goes from one town to another at {a} km/h and returns by the same road at {b} km/h. What is its average speed for the whole journey (km/h)?', v,
             f'Average speed = total distance ÷ total time = 2 × {a} × {b} ÷ ({a} + {b}) = {num(v)} km/h, not the simple average {num(Fraction(a + b, 2))}.', [Fraction(a + b, 2), v + 4, v - 4])
    for x, y in [(12, 6), (10, 15), (20, 30)]:   # work together
        v = Fraction(x * y, x + y)
        addn(A, f'Saima can finish a job in {x} days and Rehan can finish it in {y} days. Working together, how many days will they take?', v,
             f'Together they do 1/{x} + 1/{y} = {Fraction(1, x) + Fraction(1, y)} of the job a day, so they need {num(v)} days.', [Fraction(x + y, 2), v + 2, v + 1])
    for tot, r1, r2 in [(1200, 3, 5), (2700, 4, 5), (8400, 5, 7)]:   # ratio sharing
        v = Fraction(tot * r1, r1 + r2)
        addn(A, f'Rs. {tot:,} is shared between Amir and Bushra in the ratio {r1} : {r2}. How much does Amir receive (Rs.)?', v,
             f'Amir gets {r1}/{r1 + r2} of {tot:,} = Rs. {num(v)}.', [Fraction(tot * r2, r1 + r2), Fraction(tot, 2), v - 100])
    for n, avg, new in [(5, 40, 52), (8, 25, 34), (9, 60, 40)]:   # average after a new member
        v = Fraction(n * avg + new, n + 1)
        addn(A, f'The average age of {n} people is {avg} years. A person aged {new} joins them. What is the new average age (years)?', v,
             f'Total = {n} × {avg} + {new} = {n * avg + new}; divided by {n + 1} people = {num(v)} years.', [Fraction(avg + new, 2), v + 1, v - 1])
    for p, r, t in [(10000, 10, 2), (5000, 20, 2), (8000, 5, 3)]:   # compound interest
        amt = Fraction(p) * Fraction(100 + r, 100) ** t; ci = amt - p
        addn(A, f'Find the compound interest on Rs. {p:,} at {r}% a year for {t} years, compounded yearly (Rs.).', ci,
             f'Amount = {p:,} × (1 + {r}/100)^{t} = Rs. {num(amt)}; interest = {num(amt)} − {p:,} = Rs. {num(ci)}.', [Fraction(p * r * t, 100), ci + p // 100, ci - p // 100])
    for d1, d2 in [(20, 10), (25, 20), (30, 10)]:   # successive discounts
        v = 100 - Fraction((100 - d1) * (100 - d2), 100)
        addn(A, f'A shop gives a discount of {d1}% and then a further {d2}% on the reduced price. What is the single equivalent discount (%)?', v,
             f'Price paid = {100 - d1}% × {100 - d2}% = {num(Fraction((100 - d1) * (100 - d2), 100))}% of the original, so the discount is {num(v)}%.', [d1 + d2, v + 1, v - 2], '%')
    for up, down in [(20, 20), (25, 20), (10, 10)]:   # rise then fall
        v = Fraction((100 + up) * (100 - down), 100) - 100
        word = 'a loss of' if v < 0 else 'a gain of' if v > 0 else 'no change of'
        right = 'No change' if v == 0 else f'{num(abs(v))}% {"decrease" if v < 0 else "increase"}'
        wrong = [x for x in ['No change', f'{num(abs(v) + 1)}% decrease', f'{num(abs(v))}% increase', f'{num(abs(v))}% decrease', f'{up - down + 2}% increase'] if x != right][:3]
        A.append(Q(f'A price rises by {up}% and then falls by {down}%. What is the overall change?', right, wrong,
                   f'Final price = {100 + up}% × {100 - down}% = {num(Fraction((100 + up) * (100 - down), 100))}% of the original: {right.lower()}.'))
    for ca, pa, cb, pb in [(40, 10, 60, 20), (30, 5, 50, 15), (20, 12, 80, 2)]:   # mixture
        v = Fraction(ca * pa + cb * pb, ca + cb)
        addn(A, f'{ca} kg of rice at Rs. {pa * 10} a kg is mixed with {cb} kg at Rs. {pb * 10} a kg. What is the price of the mixture per kg (Rs.)?', v * 10,
             f'Cost = {ca} × {pa * 10} + {cb} × {pb * 10} = {ca * pa * 10 + cb * pb * 10}; divided by {ca + cb} kg = Rs. {num(v * 10)} a kg.', [Fraction((pa + pb) * 10, 2), v * 10 + 5, v * 10 - 5])
    for a, b, c in [(12, 18, 30), (8, 12, 20), (15, 20, 25)]:   # LCM
        v = math.lcm(a, b, c)
        addn(A, f'Three bells ring every {a}, {b} and {c} minutes. They ring together at 9:00. After how many minutes will they next ring together?', v,
             f'The LCM of {a}, {b} and {c} is {v}.', [a * b * c // math.gcd(a, b, c) // 10, v // 2, v + a])
    for a, b in [(84, 126), (96, 144), (75, 120)]:   # HCF
        v = math.gcd(a, b)
        addn(A, f'Two ropes {a} m and {b} m long are cut into pieces of equal length with nothing left over. What is the greatest possible length of each piece (m)?', v,
             f'The greatest length that divides both is their HCF: {v} m.', [v // 2 if v % 2 == 0 else v + 1, v * 2, v + 3])
    for a, b, s, d in [(2, 3, 18, 5), (3, 2, 19, 4), (5, 1, 23, 7)]:   # simultaneous equations: a x + b y = s, x - y = d
        x = Fraction(s + b * d, a + b); y = x - d
        if x.denominator != 1: continue
        by = 'y' if b == 1 else f'{b}y'
        addn(G, f'If {a}x + {by} = {s} and x − y = {d}, find x.', x, f'Put x = y + {d}: {a}(y + {d}) + {by} = {s}, so y = {num(y)} and x = {num(x)}.', [y, x + 1, x + d])
    for r1, r2 in [(3, 5), (2, 7), (4, 6)]:   # quadratic
        s, p = r1 + r2, r1 * r2
        addn(G, f'What is the larger root of x² − {s}x + {p} = 0?', max(r1, r2), f'x² − {s}x + {p} = (x − {r1})(x − {r2}), so the roots are {r1} and {r2}.', [s, p, min(r1, r2)])
    for b, m, n in [(2, 3, 4), (3, 2, 3), (10, 3, 2)]:   # exponents
        v = b ** (m + n)
        addn(G, f'Evaluate {b}^{m} × {b}^{n}.', v, f'Add the powers: {b}^{m} × {b}^{n} = {b}^{m + n} = {v}.', [b ** (m * n), b ** m + b ** n, v // b])
    for a, r, n in [(3, 2, 6), (2, 3, 5), (5, 2, 7)]:   # GP term
        v = a * r ** (n - 1)
        addn(S, f'The first term of a geometric progression is {a} and the common ratio is {r}. What is term {n}?', v,
             f'Term n = a × r^(n − 1) = {a} × {r}^{n - 1} = {v}.', [a * r ** n, a + (n - 1) * r, v // r])
    for a, r, n in [(1, 2, 6), (2, 3, 4), (3, 2, 5)]:   # GP sum
        v = a * (r ** n - 1) // (r - 1)
        addn(S, f'Find the sum of the first {n} terms of the geometric progression {a}, {a * r}, {a * r * r}, …', v,
             f'Sum = a(rⁿ − 1)/(r − 1) = {a}({r}^{n} − 1)/({r} − 1) = {v}.', [a * r ** (n - 1), v + a * r ** n, v - a])
    for seq, nxt, rule in [([2, 6, 12, 20, 30], 42, 'the differences are 4, 6, 8, 10, so the next is 12 more'),
                           ([1, 4, 9, 16, 25], 36, 'these are the squares 1², 2², … 5², so the next is 6²'),
                           ([3, 5, 9, 17, 33], 65, 'each term is double the one before minus 1')]:
        addn(S, f'What comes next: {", ".join(map(str, seq))}, …?', nxt, f'{nxt}: {rule}.', [nxt - 2, nxt + 2, seq[-1] + (seq[-1] - seq[-2])] if seq[-1] + (seq[-1] - seq[-2]) != nxt else [nxt - 2, nxt + 2, nxt + 4])
    for a, b in [(6, 8), (5, 12), (9, 12)]:   # Pythagoras
        c = int(math.hypot(a, b))
        addn(M, f'A ladder reaches {b} m up a wall, and its foot is {a} m from the wall. How long is the ladder (m)?', c, f'√({a}² + {b}²) = √{a * a + b * b} = {c} m.', [a + b, c + 2, c - 1])
    for r in (7, 14, 21):   # circle area with pi 22/7
        v = Fraction(22, 7) * r * r
        addn(M, f'Find the area of a circle of radius {r} cm, taking π = 22/7 (cm²).', v, f'Area = πr² = 22/7 × {r}² = {num(v)} cm².', [Fraction(22, 7) * 2 * r, v / 2, v + 22], '')
    for r, h in [(7, 10), (14, 5), (3.5, 4)]:   # cylinder volume
        v = Fraction(22, 7) * Fraction(r) * Fraction(r) * h
        addn(M, f'Find the volume of a cylinder of radius {r} cm and height {h} cm, taking π = 22/7 (cm³).', v, f'Volume = πr²h = 22/7 × {r}² × {h} = {num(v)} cm³.', [v * 2, v / 2, Fraction(22, 7) * 2 * Fraction(r) * h])
    for data in ([12, 7, 9, 15, 10, 8, 14], [21, 18, 25, 30, 19, 22], [5, 9, 3, 11, 7]):   # median
        s = sorted(data); n = len(s); v = Fraction(s[n // 2]) if n % 2 else Fraction(s[n // 2 - 1] + s[n // 2], 2)
        mean = Fraction(sum(data), n)
        wrong = [x for x in [mean, Fraction(data[n // 2]), Fraction(s[0] + s[-1], 2), v + 1, v - 1] if x != v]
        P.append(Q(f'Find the median of {", ".join(map(str, data))}.', num(v), [num(x) for x in list(dict.fromkeys(wrong))[:3]],
                   f'In order: {", ".join(map(str, s))}. The middle value{" is" if n % 2 else "s are " + str(s[n // 2 - 1]) + " and " + str(s[n // 2]) + ", whose mean is"} {num(v)}.'))
    for tgt in (7, 9, 10):   # two dice
        ways = sum(1 for a in range(1, 7) for b in range(1, 7) if a + b == tgt)
        v = Fraction(ways, 36)
        wr = [x for x in dict.fromkeys([Fraction(ways + 1, 36), Fraction(1, 6) if v != Fraction(1, 6) else Fraction(1, 9), Fraction(ways, 12), Fraction(1, tgt)]) if x != v][:3]
        P.append(Q(f'Two fair dice are thrown. What is the probability that the total is {tgt}?', str(v), [str(x) for x in wr],
                   f'{ways} of the 36 equally likely outcomes give {tgt}, so the probability is {v}.'))
    for n, k in [(6, 2), (7, 3), (8, 3)]:   # combinations
        v = math.comb(n, k)
        addn(P, f'In how many ways can a committee of {k} be chosen from {n} people?', v, f'C({n}, {k}) = {n}! ÷ ({k}! × {n - k}!) = {v}.', [math.perm(n, k), v + n, n * k])
    for w in ('PAKISTAN', 'LAHORE', 'APPLE'):   # arrangements of letters
        from collections import Counter
        cnt = Counter(w); v = math.factorial(len(w))
        for c in cnt.values(): v //= math.factorial(c)
        rep = ', '.join(f'{c} twice' for c, k in cnt.items() if k == 2)
        addn(P, f'In how many different ways can the letters of the word {w} be arranged?', v,
             f'{len(w)}! = {math.factorial(len(w))}' + (f', divided by 2! for each repeated letter ({rep}), gives {v}.' if rep else f' = {v} (no letter repeats).'),
             [math.factorial(len(w)), v // 2, v + len(w)] if rep else [v // 2, math.factorial(len(w) - 1), v * 2])
    for a, b in [(3, 4), (5, 12), (8, 6)]:   # modulus
        addn(C, f'Find the modulus of {a} + {b}i.', int(math.hypot(a, b)), f'|{a} + {b}i| = √({a}² + {b}²) = {int(math.hypot(a, b))}.', [a + b, a * b, int(math.hypot(a, b)) + 1])
    for n in (6, 11, 15):   # powers of i
        right = ['1', 'i', '−1', '−i'][n % 4]
        C.append(Q(f'What is i^{n}?', right, [x for x in ['1', 'i', '−1', '−i'] if x != right], f'Powers of i repeat every 4: {n} leaves remainder {n % 4} when divided by 4, so i^{n} = i^{n % 4} = {right}.'))
    for a, b, c, d in [(2, 3, 1, 1), (4, 2, 1, -1), (1, 5, 2, 1)]:   # (a+bi)/(c+di) real part
        den = c * c + d * d; re_ = Fraction(a * c + b * d, den); im = Fraction(b * c - a * d, den)
        sd = (f'+ {d}i' if d > 0 else f'− {-d}i').replace(' 1i', ' i')
        addn(C, f'Find the real part of ({a} + {b}i) ÷ ({c} {sd}).', re_, f'Multiply top and bottom by the conjugate: the result is {num(re_)} {"+" if im >= 0 else "−"} {num(abs(im))}i, so the real part is {num(re_)}.',
             [x for x in [im, Fraction(a, c), re_ + 1, re_ - 1] if x != re_ and x > 0][:3] or None)
    return T


def build():
    """{(section, topic): [questions]}: what hat_fresh.py adds."""
    out = {('Verbal Reasoning', 'Reading comprehension'): reading(),
           ('Analytical Reasoning', 'Critical reasoning: arguments'): arguments(),
           ('Analytical Reasoning', 'Logical deduction: syllogisms, relations, directions and codes'): deduction(),
           ('Analytical Reasoning', 'Ordering and conditional logic'): ordering()}
    for t, qs in quant().items(): out[('Quantitative Reasoning', t)] = qs
    return out


if __name__ == '__main__':
    for k, v in build().items(): print(k, len(v))
