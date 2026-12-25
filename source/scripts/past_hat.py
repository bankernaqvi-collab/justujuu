"""HEC HAT, 13 December 2026, Quantitative Reasoning: questions recalled from the paper (owner's screenshots of a solved copy
shared on social media, 25 Dec 2026: questions 1-12 of the quantitative part). Questions are typed again in our words, every
answer was worked out again, and the explanations are ours. Nothing of the copy (names, contact numbers, watermark, layout,
figures) is used. Where the copy showed the paper's options they are kept in the paper's order; where it showed none
(questions 5, 6, 11, 12), the options are ours and the question is marked "Adapted from past paper".
Each entry: (number in the paper, question, options or None, right answer, our wrong options if options is None, explanation)."""
PAPER = 'HEC HAT 13 Dec 2026'
TOPIC = 'Past HAT Questions: 13 December 2026 (Quantitative)'
NOTE = ('Questions recalled from the quantitative part of the HAT held on 13 December 2026, typed again by Justujuu with our own '
        'worked answers. This is not an official HEC/ETC paper or answer key. Where the recalled copy gave no options, the options '
        'are ours and the question says "Adapted from past paper". More questions from this paper will be added as they are checked.')
HAT_DEC_2026 = [
 (1, 'How many lines of symmetry does a regular hexagon have?', ['4', '5', '6', '8'], '6', None,
  'A regular polygon with n sides has n lines of symmetry. A hexagon has 6 sides, so 6 lines: 3 join opposite corners and 3 join the midpoints of opposite sides.'),
 (2, 'How many lines of symmetry does a regular octagon have?', ['1', '8', '4', '6'], '8', None,
  'Regular polygon with n sides → n lines of symmetry. An octagon has 8 sides: 4 lines through opposite corners and 4 through the midpoints of opposite sides.'),
 (3, 'How many lines of symmetry does a regular decagon have?', ['8', '10', '11', '12'], '10', None,
  'A decagon has 10 sides, so a regular decagon has 10 lines of symmetry (5 through opposite corners, 5 through midpoints of opposite sides). When n is even, half the lines pass through corners and half through sides.'),
 (4, 'What is the angle between the hands of a clock at 4:40?', ['110°', '120°', '130°', '100°'], '100°', None,
  'Angle = |30H − 5.5M| = |30 × 4 − 5.5 × 40| = |120 − 220| = 100°. Check: the hour hand is at 120 + 40 × 0.5 = 140° from 12, the minute hand at 40 × 6 = 240°; 240 − 140 = 100°.'),
 (5, 'What is the angle between the hands of a clock at 5:50?', None, '125°', ['115°', '135°', '145°'],
  'Angle = |30 × 5 − 5.5 × 50| = |150 − 275| = 125°. The hour hand is at 175° and the minute hand at 300°. 125° is under 180°, so it is the smaller angle (the reflex angle is 235°).'),
 (6, 'What is the angle between the hands of a clock at 6:40?', None, '40°', ['20°', '50°', '60°'],
  'Angle = |30 × 6 − 5.5 × 40| = |180 − 220| = 40°. The hour hand has moved past 6 to 200°, and the minute hand points at 8, which is 240°.'),
 (7, 'Two fair dice are thrown together. What is the probability that the numbers add up to 3?', ['1/9', '1/18', '1/12', '1/6'], '1/18', None,
  'There are 6 × 6 = 36 equally likely outcomes. A total of 3 comes only from (1, 2) and (2, 1), so P = 2/36 = 1/18.'),
 (8, 'Two dice are thrown together. What is the probability that the numbers add up to 5?', ['1/18', '1/12', '1/9', 'None of these'], '1/9', None,
  'Out of 36 outcomes, a total of 5 comes from (1, 4), (2, 3), (3, 2) and (4, 1): 4 outcomes. P = 4/36 = 1/9.'),
 (9, 'A big cube made of 343 identical small cubes stands on the floor. Its five faces that do not touch the floor are painted. How many small cubes have no paint on them?',
  ['64', '150', '240', 'None of these'], '150', None,
  '343 = 7³, so each edge has 7 small cubes. The two side faces in each direction are painted, leaving 7 − 2 = 5 cubes across and 5 deep; only the top is painted in the height, leaving 7 − 1 = 6. Unpainted cubes = 5 × 5 × 6 = 150. (If all six faces were painted, the answer would be 5³ = 125.)'),
 (10, 'A triangle has sides 5 cm, 12 cm and 13 cm. What is its area?', ['30 cm²', '15 cm²', '40 cm²', '70 cm²'], '30 cm²', None,
  '5² + 12² = 25 + 144 = 169 = 13², so the triangle is right-angled with legs 5 and 12. Area = ½ × 5 × 12 = 30 cm². Heron\'s formula agrees: s = 15, √(15 × 10 × 3 × 2) = √900 = 30.'),
 (11, 'The interior angles of a pentagon are in the ratio 3 : 4 : 5 : 7 : 8. What is the smallest angle?', None, '60°', ['54°', '72°', '80°'],
  'The interior angles of a pentagon add up to (5 − 2) × 180° = 540°. The ratio has 3 + 4 + 5 + 7 + 8 = 27 parts, so one part is 540 ÷ 27 = 20°. Smallest angle = 3 × 20 = 60° (the largest is 8 × 20 = 160°).'),
 (12, 'If f(x) = x² − 5x − 3, for which values of x is f(x) = 3?', None, 'x = 6 or x = −1', ['x = −6 or x = 1', 'x = 3 or x = 2', 'x = 2 or x = −3'],
  'Set x² − 5x − 3 = 3, so x² − 5x − 6 = 0, which factorises as (x − 6)(x + 1) = 0: x = 6 or x = −1. Check: f(6) = 36 − 30 − 3 = 3 and f(−1) = 1 + 5 − 3 = 3.'),
]


def topic():
    """The questions as a site topic (paper order; options shuffled by a fixed seed only where they are ours)."""
    import random, hashlib
    qs = []
    for no, q, opts, right, wrong, ex in HAT_DEC_2026:
        if opts:
            o, src = list(opts), f'Past paper: {PAPER}, Q{no}'
        else:
            o = [right] + wrong; random.Random(hashlib.md5(q.encode()).hexdigest()).shuffle(o)
            src = f'Adapted from past paper: {PAPER}, Q{no}'
        assert o.count(right) == 1 and len(set(o)) == 4, q
        qs.append({'q': q, 'o': o, 'a': o.index(right), 'ex': ex, 'src': src})
    return {'name': TOPIC, 'qs': qs, 'notice': NOTE}
