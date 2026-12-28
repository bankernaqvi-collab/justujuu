"""Second-section variants for the GRE simulator's section-level adaptivity (GRE audit, 28 Dec 2026).

On the real test the first Verbal and the first Quantitative section are of average difficulty and the second section of each
measure is easier or harder depending on the first. Each mock here has the owner's second sections plus one variant written
by Justujuu: a HARDER one for mocks 1–3 (whose own second sections are of medium difficulty) and a STANDARD one for mock 4
(whose own sections are hard). The simulator sends a student who answers 7 or more of the 12 first-section questions to the
harder second section. Every Quantitative answer below is computed or checked in check() when this file is run.
Passages and people are invented; facts about the world (wolves in Yellowstone, coral bleaching, induced demand) are stated
only at the level of general agreement.
"""
from fractions import Fraction as F
from math import comb

QC = ['Quantity A is greater.', 'Quantity B is greater.', 'The two quantities are equal.',
      'The relationship cannot be determined from the information given.']


def qc(pre, a, b, ans, ex, cat):
    return {'t': 'qc', 'm': 'Q', 's': pre, 'qa': a, 'qb': b, 'o': QC, 'a': ['ABCD'.index(ans)], 'ex': ex, 'cat': cat}


def mc(s, o, ans, ex, cat, m='Q'):
    return {'t': 'mc', 'm': m, 's': s, 'o': o, 'a': [o.index(ans)], 'ex': ex, 'cat': cat}


def ma(s, o, ans, ex, cat, m='Q'):
    return {'t': 'ma', 'm': m, 's': s, 'o': o, 'a': [o.index(x) for x in ans], 'ex': ex, 'cat': cat}


def ne(s, v, ex, cat):
    return {'t': 'ne', 'm': 'Q', 's': s, 'a': str(v), 'ex': ex, 'cat': cat}


def tc1(s, o, ans, ex):
    return mc(s, o, ans, ex, 'tc', 'V')


def tcn(s, bs, ans, ex):
    return {'t': 'tc', 'm': 'V', 's': s, 'b': bs, 'a': [b.index(x) for b, x in zip(bs, ans)], 'ex': ex, 'cat': 'tc'}


def se(s, o, ans, ex):
    return {'t': 'se', 'm': 'V', 's': s, 'o': o, 'a': [o.index(x) for x in ans], 'ex': ex, 'cat': 'se'}


def rc(psg, qs):
    for q in qs:
        q['psg'] = psg; q['cat'] = 'rc'; q['m'] = 'V'
    return qs


def sip(s, psg, idx, ex):
    from gre_items import sentences
    return {'t': 'sip', 'm': 'V', 's': s, 'o': sentences(psg), 'a': [idx], 'ex': ex, 'cat': 'rc', 'psg': psg}


def arg(s, o, ans, ex):
    return mc(s, o, ans, ex, 'arg', 'V')


# ======================================================================= Quantitative
Q = {}
Q[1] = [   # harder second Quantitative section for mock 1
 qc('Given that x and y are positive integers and x + y = 10.', 'the greatest possible value of xy', '25', 'C',
    'For a fixed sum, a product is largest when the two numbers are as close as possible. x = y = 5 gives 25; 4 and 6 give 24, 3 and 7 give 21. The greatest value is 25: equal.', 'alg'),
 qc('', 'the sum of the positive divisors of 28 that are less than 28', '28', 'C',
    'The divisors of 28 below 28 are 1, 2, 4, 7 and 14. Their sum is 1 + 2 + 4 + 7 + 14 = 28, so the quantities are equal (28 is a “perfect number”).', 'arith'),
 qc('Given −1 < x < 0.', 'x³', 'x', 'A',
    'x³ − x = x(x² − 1). Here x is negative and x² − 1 is negative (x² < 1), so the product is positive and x³ > x. Check: x = −0.5 gives −0.125 against −0.5.', 'alg'),
 qc('A list of six numbers has mean 10. A seventh number, 10, is added to the list.', 'the standard deviation of the new list', 'the standard deviation of the original list', 'D',
    'Adding a value equal to the mean leaves the mean at 10 but adds a value with no distance from it, so the spread per value shrinks: the new standard deviation is smaller. The exception: if all six numbers were 10, both standard deviations are 0 and equal. So cannot be determined.', 'data'),
 qc('A circle of radius r is inscribed in square S, and square T is inscribed in the circle.', 'the area of S', 'twice the area of T', 'C',
    'S has side 2r, so area 4r². T’s diagonal is the circle’s diameter 2r, so its side is 2r/√2 = r√2 and its area 2r². Twice T’s area is 4r²: equal.', 'geo'),
 mc('If 3ˣ × 9ˣ⁺¹ = 27⁴, what is x?', ['2', '3', '10/3', '4', '14/3'], '10/3',
    'Write everything as a power of 3: 3ˣ × 3²⁽ˣ⁺¹⁾ = 3¹². So x + 2x + 2 = 12, 3x = 10 and x = 10/3.', 'alg'),
 mc('How many positive integers less than 1,000 are divisible by 6 but not by 9?', ['55', '101', '111', '117', '166'], '111',
    'Multiples of 6 below 1,000: 999 ÷ 6 = 166.5, so 166. Those also divisible by 9 are multiples of 18 (the LCM of 6 and 9): 999 ÷ 18 = 55.5, so 55. 166 − 55 = 111.', 'arith'),
 mc('A bag holds 4 red and 6 blue marbles. Three are drawn at random without replacement. What is the probability that at least one is red?', ['1/6', '1/2', '2/3', '5/6', '29/30'], '5/6',
    'Use the complement. Ways to draw 3 blue: C(6, 3) = 20. All ways: C(10, 3) = 120. P(no red) = 20/120 = 1/6, so P(at least one red) = 1 − 1/6 = 5/6.', 'data'),
 mc('In a class the ratio of boys to girls is 3 : 5. After 6 more boys join, there are equal numbers of boys and girls. How many students were in the class at first?', ['16', '24', '30', '32', '40'], '24',
    'Let there be 3k boys and 5k girls. Then 3k + 6 = 5k, so k = 3: 9 boys and 15 girls, 24 students at first. Check: 15 boys and 15 girls after.', 'arith'),
 mc('In a right triangle, the altitude to the hypotenuse divides the hypotenuse into segments of 4 and 9. What is the length of the altitude?', ['5', '6', '6.5', '13', '36'], '6',
    'The altitude to the hypotenuse makes two triangles similar to each other, so 4/h = h/9 and h² = 36. h = 6. (13 is the whole hypotenuse.)', 'geo'),
 mc('The mean of a, b and c is 12, and the mean of a, b, c, d and e is 15. What is the mean of d and e?', ['18', '19', '19.5', '21', '39'], '19.5',
    'a + b + c = 3 × 12 = 36 and a + b + c + d + e = 5 × 15 = 75. So d + e = 75 − 36 = 39 and their mean is 39/2 = 19.5. (39 is their sum, not their mean.)', 'data'),
 ma('Select all integers n from 1 to 10 for which n² + 1 is divisible by 5.', ['2', '3', '5', '7', '8', '10'], ['2', '3', '7', '8'],
    'n² + 1 is divisible by 5 when n² leaves remainder 4 on division by 5, which happens when n leaves 2 or 3. Check: 2² + 1 = 5, 3² + 1 = 10, 7² + 1 = 50, 8² + 1 = 65. For 5 and 10, n² + 1 leaves 1.', 'arith'),
 ma('For f(x) = x² − 6x + 8, select all true statements.', ['f(2) = 0', 'The least value of f(x) is −1.', 'f(x) < 0 for every x strictly between 2 and 4.', 'f(1) = f(4)'],
    ['f(2) = 0', 'The least value of f(x) is −1.', 'f(x) < 0 for every x strictly between 2 and 4.'],
    'f(x) = (x − 2)(x − 4). f(2) = 0: true. The vertex is at x = 3, and f(3) = 9 − 18 + 8 = −1: true. Between the roots 2 and 4 one factor is positive and one negative, so f is negative: true. f(1) = 3 but f(4) = 0: false.', 'alg'),
 ne('What is the sum of the first 50 positive odd integers?', 2500,
    'The first n odd numbers add to n²: 1 = 1, 1 + 3 = 4, 1 + 3 + 5 = 9. So 50² = 2,500. Check with the series formula: 50 × (1 + 99)/2 = 2,500.', 'arith'),
 ne('A rectangle has perimeter 46 and a diagonal of 17. What is its area?', 120,
    'l + w = 23 and l² + w² = 17² = 289. Square the first: l² + 2lw + w² = 529, so 2lw = 529 − 289 = 240 and lw = 120. (The sides are 15 and 8.)', 'geo'),
]
Q[2] = [   # harder second Quantitative section for mock 2
 qc('', '0.99¹⁰', '0.9', 'A',
    '(1 − 0.01)¹⁰ is more than 1 − 10 × 0.01 = 0.9, because the later terms of the expansion add back more than they take away (it is about 0.904). Each factor of 0.99 removes 1% of a shrinking amount, so ten of them remove less than 10%.', 'arith'),
 qc('Given x ≠ 0.', '(x² + 1)/x', '2', 'D',
    'For x = 1, A = 2: equal. For x = 2, A = 2.5: A is greater. For x = −1, A = −2: B is greater. So cannot be determined. (For positive x, x + 1/x is never below 2.)', 'alg'),
 qc('k is a positive integer, and k/6 and k/15 are both integers.', 'the least possible value of k', '30', 'C',
    'k must be a common multiple of 6 = 2 × 3 and 15 = 3 × 5. The least common multiple is 2 × 3 × 5 = 30: equal.', 'arith'),
 qc('A triangle has sides of 8, 15 and 16.', 'its largest angle', '90°', 'B',
    'The largest angle is opposite the longest side, 16. Compare squares: 8² + 15² = 289 and 16² = 256. Since 289 > 256 the angle is less than 90° (it would be exactly 90° if the longest side were 17). B is greater.', 'geo'),
 qc('', 'the number of diagonals of an octagon', 'twice the number of diagonals of a hexagon', 'A',
    'A polygon with n sides has n(n − 3)/2 diagonals. Octagon: 8 × 5/2 = 20. Hexagon: 6 × 3/2 = 9, and twice that is 18. A is greater.', 'geo'),
 mc('If x² − y² = 40 and x − y = 4, what is y?', ['2', '3', '4', '6', '7'], '3',
    'x² − y² = (x + y)(x − y), so x + y = 40/4 = 10. Adding x − y = 4 gives 2x = 14, x = 7, so y = 3.', 'alg'),
 mc('A train 240 metres long passes a pole in 12 seconds. How many seconds does it take to pass completely through a station platform 360 metres long?', ['18', '24', '30', '36', '48'], '30',
    'Speed: 240 m in 12 s is 20 m/s. To clear the platform the train covers its own length plus the platform: 240 + 360 = 600 m. Time = 600/20 = 30 s. (18 s ignores the train’s length.)', 'arith'),
 mc('$10,000 is invested at 10% a year, compounded every six months. How much interest is earned in one year?', ['$1,000', '$1,025', '$1,050', '$1,100', '$2,100'], '$1,025',
    'Half-yearly the rate is 5%. After one year: 10,000 × 1.05² = 10,000 × 1.1025 = 11,025. Interest = $1,025, a little more than simple interest of $1,000 because the second half-year earns interest on the first half’s interest.', 'arith'),
 mc('In how many different orders can the letters of the word LEVEL be arranged?', ['20', '24', '30', '60', '120'], '30',
    'Five letters, with L twice and E twice: 5!/(2! × 2!) = 120/4 = 30. Dividing removes orders that only swap identical letters.', 'data'),
 mc('An integer is chosen at random from 1 to 50 inclusive. What is the probability that it is a perfect square or a multiple of 10?', ['1/5', '6/25', '7/25', '3/10', '12/25'], '6/25',
    'Squares up to 50: 1, 4, 9, 16, 25, 36, 49, that is 7. Multiples of 10: 10, 20, 30, 40, 50, that is 5. None is both (the first square that is a multiple of 10 is 100). (7 + 5)/50 = 12/50 = 6/25.', 'data'),
 mc('The line through (2, 3) and (6, 11) forms a triangle with the two axes. What is the area of the triangle?', ['1/4', '1/2', '1', '2', '4'], '1/4',
    'Slope = (11 − 3)/(6 − 2) = 2, so y − 3 = 2(x − 2), that is y = 2x − 1. It meets the y-axis at (0, −1) and the x-axis at (1/2, 0). The triangle has legs 1/2 and 1, so area = ½ × ½ × 1 = 1/4.', 'geo'),
 ma('x is a positive integer and 12/x is an integer greater than 2. Select all possible values of x.', ['1', '2', '3', '4', '6', '12'], ['1', '2', '3', '4'],
    'x must divide 12, and 12/x > 2 means x < 6. The divisors of 12 below 6 are 1, 2, 3 and 4. For x = 6, 12/x = 2, which is not greater than 2.', 'arith'),
 ma('For the data 2, 4, 4, 5, 7, 8, select all true statements.', ['The mean is 5.', 'The median is 4.5.', 'The mode is 4.', 'The range is 8.', 'If the value 5 is added, the mean stays 5.'],
    ['The mean is 5.', 'The median is 4.5.', 'The mode is 4.', 'If the value 5 is added, the mean stays 5.'],
    'Sum 30, six values: mean 5. Middle two values 4 and 5: median 4.5. 4 appears twice: mode 4. Range 8 − 2 = 6, not 8. Adding a value equal to the mean (5) keeps the mean at 35/7 = 5.', 'data'),
 ne('What is the greatest common divisor of 252 and 198?', 18,
    '252 = 2² × 3² × 7 and 198 = 2 × 3² × 11. Take each common prime to its lower power: 2¹ × 3² = 18.', 'arith'),
 ne('How many positive integers less than 100 have exactly three positive divisors?', 4,
    'A number has exactly three divisors only if it is the square of a prime p (divisors 1, p, p²). Squares of primes below 100: 4, 9, 25, 49. That is 4 numbers.', 'arith'),
]
Q[3] = [   # harder second Quantitative section for mock 3
 qc('n is a positive integer.', 'the remainder when n² is divided by 4', '2', 'B',
    'An even n = 2k gives n² = 4k², remainder 0. An odd n = 2k + 1 gives n² = 4k² + 4k + 1, remainder 1. The remainder is always 0 or 1, less than 2.', 'arith'),
 qc('', '(√5 − √3)(√5 + √3)', '2', 'C',
    'This is a difference of squares: (√5)² − (√3)² = 5 − 3 = 2. Equal.', 'alg'),
 qc('Given 0 < x < 1.', '1/x²', '1/x', 'A',
    'Since 0 < x < 1, 1/x > 1. Then 1/x² = (1/x)², and squaring a number greater than 1 makes it larger. Check: x = 1/2 gives 4 against 2.', 'alg'),
 qc('The list 3, 7, x has three numbers.', 'the median of the list', '7', 'D',
    'If x ≥ 7 the median is 7 (equal). If 3 < x < 7 the median is x, less than 7. If x ≤ 3 the median is 3. It can equal 7 or be less, so cannot be determined.', 'data'),
 qc('A cube has the same volume as a box measuring 2 by 4 by 8.', 'the surface area of the cube', '96', 'C',
    'The box’s volume is 2 × 4 × 8 = 64, so the cube’s side is the cube root of 64, which is 4. Surface area = 6 × 4² = 96. Equal.', 'geo'),
 mc('A share price rose 25% in January and fell 20% in February. What was the overall change over the two months?', ['−5%', '0%', '5%', '10%', '45%'], '0%',
    'Multiply the factors: 1.25 × 0.8 = 1.00, so the price ended where it began. (Adding 25 and −20 to get 5% is the trap: the 20% is taken from the higher January price.)', 'arith'),
 mc('How many integers x satisfy both |x − 3| < 5 and |x + 2| < 4?', ['2', '3', '4', '5', '9'], '3',
    '|x − 3| < 5 means −2 < x < 8. |x + 2| < 4 means −6 < x < 2. Both hold for −2 < x < 2, that is x = −1, 0 and 1: three integers.', 'alg'),
 mc('A committee of 4 is chosen from 5 men and 3 women. How many committees include at least one woman?', ['30', '55', '60', '65', '70'], '65',
    'All committees: C(8, 4) = 70. Committees with no woman (all men): C(5, 4) = 5. At least one woman: 70 − 5 = 65.', 'data'),
 mc('What is the area of a regular hexagon with side 6?', ['36√3', '54√3', '72√3', '108', '216'], '54√3',
    'A regular hexagon splits into 6 equilateral triangles of side 6, each of area (√3/4) × 6² = 9√3. Total 6 × 9√3 = 54√3.', 'geo'),
 mc('A runner covers the first half of a 12 km course at 8 km/h and the second half at 12 km/h. What is the average speed for the whole course, in km/h?', ['9', '9.6', '10', '10.4', '20'], '9.6',
    'Time = 6/8 + 6/12 = 0.75 + 0.5 = 1.25 hours. Average speed = 12/1.25 = 9.6 km/h. It is below 10 (the average of the speeds) because more time is spent at the slower speed.', 'arith'),
 mc('In a sequence, a₁ = 1, a₂ = 3, and each later term is the sum of the two terms before it. What is a₇?', ['18', '25', '29', '47', '76'], '29',
    'a₃ = 1 + 3 = 4, a₄ = 3 + 4 = 7, a₅ = 4 + 7 = 11, a₆ = 7 + 11 = 18, a₇ = 11 + 18 = 29.', 'alg'),
 ma('Select all numbers greater than 1/3.', ['0.33', '5/16', '7/20', '13/40', '0.34'], ['7/20', '0.34'],
    '1/3 = 0.333… As decimals: 0.33, 5/16 = 0.3125, 7/20 = 0.35, 13/40 = 0.325, 0.34. Only 0.35 and 0.34 exceed 0.333….', 'arith'),
 ma('Given x²y < 0 and xy² > 0, select all statements that must be true.', ['x > 0', 'y < 0', 'x + y > 0', 'xy < 0'], ['x > 0', 'y < 0', 'xy < 0'],
    'x² is positive (x ≠ 0), so x²y < 0 means y < 0. y² is positive, so xy² > 0 means x > 0. A positive times a negative gives xy < 0. x + y could be either sign (x = 1, y = −5 gives −4).', 'alg'),
 ne('The interior angles of a pentagon are in the ratio 2 : 3 : 3 : 5 : 5. What is the largest angle, in degrees?', 150,
    'A pentagon’s angles add to (5 − 2) × 180° = 540°. The ratio parts add to 2 + 3 + 3 + 5 + 5 = 18, so one part is 540/18 = 30°. The largest angle is 5 × 30° = 150°.', 'geo'),
 ne('A shop marks its goods 40% above cost and then sells them at 25% off the marked price. What percent profit does it make on cost?', 5,
    'With cost 100: marked price 140, selling price 140 × 0.75 = 105. Profit = 5 on a cost of 100, that is 5%.', 'arith'),
]
Q[4] = [   # standard (medium) second Quantitative section for mock 4, whose own second section is hard
 qc('', '3/5', '0.58', 'A', '3/5 = 0.6, and 0.6 > 0.58. A is greater.', 'arith'),
 qc('Given 2x + 5 = 17.', 'x', '6', 'C', '2x = 17 − 5 = 12, so x = 6. Equal.', 'alg'),
 qc('', 'the perimeter of a square with side 5', 'the perimeter of an equilateral triangle with side 7', 'B', 'Square: 4 × 5 = 20. Triangle: 3 × 7 = 21. B is greater.', 'geo'),
 qc('Given x > 0.', 'x²', '2x', 'D', 'x² − 2x = x(x − 2). For x = 1: 1 against 2, B is greater. For x = 3: 9 against 6, A is greater. For x = 2 they are equal. Cannot be determined.', 'alg'),
 qc('', 'the average of 4, 8 and 12', 'the median of 4, 8 and 12', 'C', 'Average: (4 + 8 + 12)/3 = 8. Median: the middle value, 8. Equal (the numbers are evenly spaced).', 'data'),
 mc('A price rises from 250 to 300. What is the percent increase?', ['16.7%', '20%', '25%', '50%', '83%'], '20%',
    'Increase = 50. Percent increase = 50/250 = 0.2 = 20%. (16.7% uses the new price, 300, as the base.)', 'arith'),
 mc('A car travels 180 km in 2 hours 30 minutes. What is its average speed in km/h?', ['60', '65', '70', '72', '75'], '72',
    '2 hours 30 minutes = 2.5 hours. Speed = 180/2.5 = 72 km/h.', 'arith'),
 mc('If 4x − 7 = 2x + 9, what is x?', ['1', '4', '8', '9', '16'], '8',
    'Subtract 2x: 2x − 7 = 9. Add 7: 2x = 16. So x = 8. Check: 32 − 7 = 25 and 16 + 9 = 25.', 'alg'),
 mc('A rectangle is 12 by 5. How long is its diagonal?', ['7', '13', '15', '17', '60'], '13',
    'The diagonal is the hypotenuse of a right triangle with legs 12 and 5: √(144 + 25) = √169 = 13.', 'geo'),
 mc('A fair six-sided die is rolled once. What is the probability that the number is prime?', ['1/6', '1/3', '1/2', '2/3', '5/6'], '1/2',
    'The primes from 1 to 6 are 2, 3 and 5 (1 is not prime). 3 of 6 outcomes: 1/2.', 'data'),
 mc('At a shelter the ratio of cats to dogs is 2 : 3, and there are 45 animals in all. How many are dogs?', ['9', '18', '27', '30', '36'], '27',
    'The ratio has 2 + 3 = 5 parts, so one part is 45/5 = 9. Dogs: 3 × 9 = 27.', 'arith'),
 ma('Select all numbers that are factors of both 36 and 48.', ['3', '4', '8', '12', '16'], ['3', '4', '12'],
    'The common factors of 36 and 48 are the factors of their GCD, 12: 1, 2, 3, 4, 6, 12. So 3, 4 and 12. 8 and 16 do not divide 36.', 'arith'),
 ma('Select all solutions of x² − 4x = 0.', ['−4', '0', '2', '4'], ['0', '4'],
    'Factor: x(x − 4) = 0, so x = 0 or x = 4. Do not divide by x first, or the solution 0 is lost.', 'alg'),
 ne('The mean of five numbers is 12. Four of them are 8, 10, 14 and 15. What is the fifth?', 13,
    'Sum = 5 × 12 = 60. The four add to 8 + 10 + 14 + 15 = 47. Fifth = 60 − 47 = 13.', 'data'),
 ne('A rectangle’s length is 3 more than its width, and its area is 40. What is its perimeter?', 26,
    'w(w + 3) = 40 gives w² + 3w − 40 = 0, that is (w + 8)(w − 5) = 0, so w = 5 and the length is 8. Perimeter = 2(5 + 8) = 26.', 'geo'),
]

# ======================================================================= Verbal
V = {}
_pa1 = ('For decades ecologists tended to treat the loss of a large predator as a loss confined to the predator itself. The return of wolves to '
        'Yellowstone National Park in the mid-1990s unsettled that view. In the years that followed, researchers reported that elk browsed less '
        'along streams, that willows recovered there, and that beavers, which depend on willow, came back. The wolves, it seemed, had reshaped a '
        'landscape by changing where their prey chose to feed. Later studies have qualified this account. Elk numbers were also falling because '
        'of hunting and drought, and some stands of willow recovered only where beavers had already raised the water table. The dispute now is '
        'less over whether the wolves mattered than over how much, and whether a similar effect should be expected wherever predators return.')
_pb1 = ('Readers of Nadia Rook’s first novel have often taken its narrator to be Rook herself, and the resemblances are real: both grew up in a '
        'river port, both trained as nurses, both left home at twenty. Yet the narrator’s most memorable trait, her habit of judging everyone '
        'she meets within a sentence, is one that Rook’s letters show her mocking in others. The resemblance, then, may be a device: by lending '
        'the narrator her own history, Rook invites a trust that the narrator’s judgments do not deserve.')
V[1] = [
 tc1('Far from being ____, the reviewer’s praise was carefully hedged, each compliment followed at once by a reservation.',
     ['equivocal', 'unstinting', 'perfunctory', 'measured', 'sardonic'], 'unstinting',
     '“Far from” means the praise was the opposite of the blank, and the praise was hedged. So the blank means given freely, without holding back: unstinting. “Equivocal” and “measured” describe what the praise actually was, the reverse of what is needed.'),
 tc1('For all its length, the report was strikingly ____: it catalogued every failing in exhaustive detail yet proposed not a single remedy.',
     ['verbose', 'incisive', 'unconstructive', 'meticulous', 'partisan'], 'unconstructive',
     '“For all its length” sets up a lack, and the colon explains it: no remedy was offered. Unconstructive fits. “Verbose” and “meticulous” agree with the length and detail, so they give no contrast.'),
 tcn('Although the senator’s supporters praised her (i) ____, her opponents saw the same quality as mere (ii) ____: an unwillingness to change her mind even when the facts changed.',
     [['steadfastness', 'eloquence', 'pragmatism'], ['obstinacy', 'diffidence', 'caprice']], ['steadfastness', 'obstinacy'],
     'The colon defines blank (ii): refusing to change one’s mind is obstinacy. “The same quality” seen favourably by supporters is steadfastness. “Pragmatism” would mean changing with the facts, the opposite.'),
 tcn('The historian presents her account as (i) ____ rather than definitive: a set of hypotheses to be (ii) ____ by later research.',
     [['provisional', 'partisan', 'exhaustive'], ['dismissed', 'tested', 'memorialised']], ['provisional', 'tested'],
     '“Rather than definitive” calls for provisional. Hypotheses are things to be tested; “dismissed” assumes they fail.'),
 tcn('Early listeners found the composer’s late quartets (i) ____, complaining that the harmonies seemed to wander without purpose. Today the same works are prized for an (ii) ____ that rewards repeated listening: what once sounded aimless now seems (iii) ____ ordered.',
     [['incoherent', 'derivative', 'saccharine'], ['immediacy', 'intricacy', 'austerity'], ['haphazardly', 'subtly', 'conventionally']], ['incoherent', 'intricacy', 'subtly'],
     'Wandering without purpose is incoherent. A quality that rewards repeated listening is intricacy, not immediacy. Music that sounded aimless but is ordered must be ordered in a way that is hard to hear at first: subtly. “Conventionally” ordered music would not have sounded aimless.'),
 se('The minister’s reply was so ____ that reporters left the briefing unsure whether he had confirmed the story or denied it.',
    ['evasive', 'candid', 'equivocal', 'belligerent', 'concise', 'terse'], ['evasive', 'equivocal'],
    'Reporters could not tell what he meant, so the reply avoided a clear answer: evasive and equivocal. “Concise” and “terse” form a pair, but a short reply can still be clear.'),
 se('Critics who expected the novelist’s memoir to be ____ were surprised by its restraint: it settles no scores and names no enemies.',
    ['vindictive', 'reticent', 'rancorous', 'lyrical', 'discreet', 'tedious'], ['vindictive', 'rancorous'],
    'The expectation is the opposite of restraint and of settling no scores: vindictive and rancorous (bitter, seeking revenge). “Reticent” and “discreet” are a pair, but they describe what the memoir turned out to be, not the expectation.'),
 se('The professor’s ____ manner concealed a ferocious intellect; students who mistook her gentleness for softness soon learned otherwise.',
    ['diffident', 'mild', 'imperious', 'brusque', 'placid', 'erudite'], ['mild', 'placid'],
    'The manner is her “gentleness”: mild and placid. “Diffident” means lacking confidence, which is not the same as gentle. “Imperious” and “brusque” contradict gentleness.'),
 se('The data are too ____ to support the sweeping claims made for them: a handful of cases from a single clinic cannot tell us much.',
    ['sparse', 'recent', 'controversial', 'meagre', 'precise', 'varied'], ['sparse', 'meagre'],
    'A handful of cases is too little: sparse and meagre. Recent or controversial data could still be plentiful.'),
 *rc(_pa1, [
   mc('What is the primary purpose of the passage?',
      ['To argue that wolves should be returned to other parks', 'To describe a striking claim about an ecosystem and the reservations later raised about it',
       'To prove that hunting, not wolves, explains the fall in elk numbers', 'To explain how beavers raise the water table', 'To dismiss the view that predators affect plant life'],
      'To describe a striking claim about an ecosystem and the reservations later raised about it',
      'The passage reports the early account, then “later studies have qualified” it. It neither proves the hunting explanation nor dismisses the wolves’ effect: the last sentence says the dispute is over how much they mattered.', 'rc', 'V'),
   ma('According to the passage, which may have contributed to the recovery of willows? Select all that apply.',
      ['Changes in where elk fed', 'A fall in elk numbers caused partly by hunting and drought', 'The planting of willows by park staff'],
      ['Changes in where elk fed', 'A fall in elk numbers caused partly by hunting and drought'],
      'The early account credits the wolves with changing where elk fed; the later studies add the fall in elk numbers from hunting and drought. The passage never mentions planting.', 'rc', 'V'),
   mc('The final sentence suggests that the remaining disagreement mainly concerns',
      ['whether wolves returned to the park', 'the size and generality of the wolves’ effect', 'whether elk eat willow', 'the accuracy of early reports about beavers', 'the ethics of hunting elk'],
      'the size and generality of the wolves’ effect',
      '“How much” is the size of the effect; “whether a similar effect should be expected wherever predators return” is its generality.', 'rc', 'V'),
 ]),
 *rc(_pb1, [
   mc('The author mentions Rook’s letters primarily in order to',
      ['show that the novelist and her narrator differ in one important respect', 'prove that the novel is autobiographical', 'question the dates in the novel', 'praise the style of the letters', 'explain why readers dislike the narrator'],
      'show that the novelist and her narrator differ in one important respect',
      'The letters show Rook mocking the very habit that defines the narrator, so they mark a difference between the two, which “Yet” introduces.', 'rc', 'V'),
 ]),
 sip('Select the sentence in which the author proposes an explanation for the resemblance between Rook and her narrator.', _pb1, 2,
     'The third sentence offers the explanation: the resemblance “may be a device” to win the reader’s trust. The first sentence only describes the resemblance, and the second gives evidence of a difference.'),
 arg('A city lowered the speed limit on its main roads from 60 to 50 km/h, and in the following year road deaths in the city fell by a third. The council concludes that the lower limit saved lives. Which finding, if true, most seriously weakens the conclusion?',
     ['Some drivers complained about the new limit.', 'Road deaths also fell by about a third in neighbouring cities that kept the old limit.', 'The city put up new signs.', 'Most road deaths in the city happened at night.', 'Average speeds on the main roads fell after the change.'],
     'Road deaths also fell by about a third in neighbouring cities that kept the old limit.',
     'If deaths fell just as much where the limit did not change, something else (weather, safer cars, less traffic) probably caused the fall. Falling average speeds would strengthen the conclusion; complaints and signs are irrelevant.'),
]
_pa2 = ('When people recall an event many times, their confidence in the memory usually grows. It is tempting to read this as a sign that the '
        'memory is becoming more accurate, but experiments suggest otherwise. Each act of recall can alter a memory slightly, and details supplied '
        'by later questioning or conversation may be absorbed into it. Rehearsal thus strengthens the memory as it now stands, including whatever '
        'errors it has acquired. For this reason, investigators increasingly record a witness’s first account and treat later, more confident '
        'versions with caution.')
_pb2 = ('Economic historians once explained the rise of the cotton industry mainly by its machines. More recent work points instead to markets: '
        'falling transport costs and growing demand abroad, the argument runs, made mechanisation worth its expense. The two accounts need not '
        'compete, however. A machine that no one can profit from is not built, but neither is a market served without the means to supply it.')
V[2] = [
 tc1('The essayist’s tone is deceptively ____: beneath the casual anecdotes lies an argument of considerable rigour.',
     ['offhand', 'strident', 'pedantic', 'solemn', 'laboured'], 'offhand',
     '“Deceptively” means the tone hides something; what it hides is rigour, so the tone seems casual: offhand. “Pedantic” and “solemn” would not hide rigour.'),
 tc1('Because the treaty’s terms were ____, each side could claim that the other had broken them.',
     ['ambiguous', 'punitive', 'secret', 'lenient', 'ratified'], 'ambiguous',
     'Both sides could read the terms in their own favour only if the terms could be read in more than one way: ambiguous.'),
 tcn('The new director proved less (i) ____ than her predecessor: where he had made decisions alone, she (ii) ____ her staff before every major change.',
     [['autocratic', 'competent', 'cautious'], ['consulted', 'dismissed', 'praised']], ['autocratic', 'consulted'],
     'Making decisions alone is autocratic; the contrast (“where he … she …”) shows she asked her staff first: consulted.'),
 tcn('What looks like (i) ____ in the bird’s nest-building is in fact strictly (ii) ____: each twig is placed according to a sequence that barely varies between individuals.',
     [['improvisation', 'diligence', 'symmetry'], ['innovative', 'stereotyped', 'collaborative']], ['improvisation', 'stereotyped'],
     'A sequence that barely varies is stereotyped (fixed, repeated). “In fact” contrasts this with what it looks like, so it looks like improvisation.'),
 tcn('The biographer’s portrait is anything but (i) ____: she lingers on her subject’s (ii) ____ as readily as on his achievements, and her verdict, though finally admiring, is (iii) ____ by a clear view of his faults.',
     [['critical', 'hagiographic', 'concise'], ['failings', 'travels', 'triumphs'], ['undermined', 'tempered', 'dictated']], ['hagiographic', 'failings', 'tempered'],
     'Lingering on failings as well as achievements is the opposite of hagiographic (treating the subject as a saint). An admiring verdict moderated by his faults is tempered; “undermined” would mean the admiration collapses, contradicting “finally admiring”.'),
 se('Her ____ approach to the archive, reading every file rather than sampling a few, uncovered letters that earlier scholars had missed.',
    ['cursory', 'exhaustive', 'innovative', 'thorough', 'sceptical', 'partial'], ['exhaustive', 'thorough'],
    'Reading every file is exhaustive, thorough. “Cursory” and “partial” describe the sampling she did not do.'),
 se('The policy’s defenders insist that its benefits, though slow to appear, are ____; critics reply that a benefit no one can measure is no benefit at all.',
    ['illusory', 'genuine', 'immediate', 'real', 'costly', 'modest'], ['genuine', 'real'],
    'Defenders claim the benefits exist despite being slow: genuine, real. Critics suggest they are illusory, so that word gives the opposite meaning; “immediate” contradicts “slow to appear”.'),
 se('Even his admirers conceded that the speech was ____, running well past its allotted hour.',
    ['prolix', 'stirring', 'verbose', 'incisive', 'belated', 'spontaneous'], ['prolix', 'verbose'],
    '“Even his admirers conceded” signals a fault, and running long is the fault: prolix, verbose (too wordy). “Stirring” is praise.'),
 se('The fossil is so ____ that palaeontologists can count the individual scales on its tail.',
    ['fragmentary', 'well preserved', 'ancient', 'intact', 'disputed', 'rare'], ['well preserved', 'intact'],
    'Counting individual scales needs a complete, undamaged fossil: well preserved, intact. “Fragmentary” is the opposite; age and rarity do not explain the detail.'),
 *rc(_pa2, [
   mc('The passage is primarily concerned with',
      ['the link between confidence and accuracy when a memory is recalled again and again', 'methods for improving memory', 'the history of police questioning', 'why witnesses lie', 'whether memories fade with time'],
      'the link between confidence and accuracy when a memory is recalled again and again',
      'The passage opens with growing confidence, denies that it means growing accuracy and explains why. It says nothing about lying or about methods for improving memory.', 'rc', 'V'),
   ma('Which statements are supported by the passage? Select all that apply.',
      ['A memory can become more confident while becoming less accurate.', 'Details from later conversations can become part of a memory.', 'A witness’s first account is always accurate.'],
      ['A memory can become more confident while becoming less accurate.', 'Details from later conversations can become part of a memory.'],
      'Rehearsal strengthens errors along with the rest, and later details “may be absorbed”. The passage only says first accounts deserve more trust than later ones, not that they are always accurate.', 'rc', 'V'),
   mc('The author’s attitude to the practice described in the last sentence is best described as',
      ['approving', 'sceptical', 'indifferent', 'hostile', 'nostalgic'], 'approving',
      '“For this reason” presents the practice as following from the author’s own argument, so the author approves of it.', 'rc', 'V'),
 ]),
 *rc(_pb2, [
   mc('The author’s main point is that',
      ['machines mattered more than markets', 'markets mattered more than machines', 'the two explanations complement each other', 'both explanations are mistaken', 'transport costs did not fall'],
      'the two explanations complement each other',
      '“The two accounts need not compete”, and the last sentence explains that each needs the other.', 'rc', 'V'),
 ]),
 sip('Select the sentence that summarises the newer explanation.', _pb2, 1,
     'The second sentence gives the newer view: markets (transport costs and demand) made the machines worth building. The first gives the older view.'),
 arg('<b>[1] Sales of electric scooters in Port Dela rose sharply last year.</b> Some attribute the rise to the city’s new cycle lanes. <b>[2] But sales rose just as sharply in towns that built no new lanes.</b> A national subsidy introduced the same year is the more likely cause. What roles do the two bold parts play?',
     ['The first is a finding that the author seeks to explain; the second is evidence against one explanation of it.', 'The first is the author’s conclusion; the second supports that conclusion.',
      'Both support the claim that the lanes caused the rise.', 'The first is an assumption of the argument; the second is its conclusion.', 'The second merely restates the first.'],
     'The first is a finding that the author seeks to explain; the second is evidence against one explanation of it.',
     'The rise in sales is the fact to be explained. The second part shows the same rise without lanes, which counts against the lanes explanation. The author’s conclusion is the final sentence, about the subsidy.'),
]
_pa3 = ('Planners long assumed that widening a road relieves congestion. Studies of traffic since the 1990s point the other way: within a few years '
        'of a road being widened, traffic on it tends to rise roughly in proportion to the new capacity. The extra space draws drivers who had used '
        'other routes, travelled at other times, or not made the journey at all. Economists call this induced demand. It does not follow that no '
        'road should ever be widened, but it does mean that the benefit cannot be judged by how fast traffic moves on the day the new lanes open.')
_pb3 = ('Museum labels once told visitors little beyond an object’s title, date and maker. Many now offer interpretation as well, suggesting what a '
        'painting means or why it matters. Defenders say this opens collections to people without training in art history. Critics reply that a '
        'label which tells visitors what to see may stop them from seeing anything else.')
V[3] = [
 tc1('So ____ was the witness’s testimony, shifting with every new question, that the jury gave it no weight.',
     ['mercurial', 'damning', 'laconic', 'cogent', 'rehearsed'], 'mercurial',
     'Testimony that shifts with every question is changeable: mercurial. “Cogent” and “damning” would make the jury weigh it more.'),
 tc1('The scientist’s reputation for ____ was such that colleagues trusted her data even before they had been replicated.',
     ['probity', 'brilliance', 'ambition', 'flamboyance', 'celebrity'], 'probity',
     'Trusting data before checking it depends on honesty: probity. Brilliance or fame would not make data trustworthy.'),
 tcn('The poet’s later work abandons the (i) ____ of his youth for a style so spare that some readers find it (ii) ____.',
     [['exuberance', 'restraint', 'obscurity'], ['ornate', 'barren', 'accessible']], ['exuberance', 'barren'],
     'Something abandoned for a spare style must be its opposite: exuberance. Readers who dislike a very spare style find it barren; “ornate” contradicts spare.'),
 tcn('Initially (i) ____ about the merger, the board grew enthusiastic once the projected savings had been (ii) ____ by an independent audit.',
     [['sanguine', 'sceptical', 'ecstatic'], ['confirmed', 'concealed', 'exaggerated']], ['sceptical', 'confirmed'],
     '“Initially … grew enthusiastic” implies the board began doubtful: sceptical. What would change its mind is the savings being confirmed.'),
 tcn('The archive’s holdings are (i) ____: letters sit beside tax receipts, sermons beside recipes. This very (ii) ____, which frustrates the cataloguer, is a (iii) ____ for the social historian, who learns as much from the receipts as from the sermons.',
     [['miscellaneous', 'meagre', 'pristine'], ['scarcity', 'heterogeneity', 'fragility'], ['boon', 'hazard', 'mystery']], ['miscellaneous', 'heterogeneity', 'boon'],
     'Mixed kinds of document make the holdings miscellaneous, and “this very” quality is their heterogeneity (variety). It frustrates one person but helps the historian, who learns from all of it: a boon.'),
 se('The plan’s critics dismissed it as ____, a scheme that could never work outside the pages of a report.',
    ['quixotic', 'costly', 'ruthless', 'impractical', 'cynical', 'durable'], ['quixotic', 'impractical'],
    'A scheme that could never work in reality is quixotic (idealistic and unrealistic) and impractical. Cost alone does not mean it could never work.'),
 se('Though the two languages are ____, sharing much of their grammar, speakers of one cannot readily understand the other.',
    ['cognate', 'related', 'unrelated', 'extinct', 'spoken', 'tonal'], ['cognate', 'related'],
    'Sharing grammar shows the languages are related, cognate (of common origin). “Though” contrasts that kinship with the failure to understand each other.'),
 se('The manager’s praise was so ____ that staff came to doubt it meant anything at all.',
    ['indiscriminate', 'rare', 'grudging', 'sparing', 'undiscriminating', 'sincere'], ['indiscriminate', 'undiscriminating'],
    'Praise loses meaning when it is given to everyone for everything: indiscriminate, undiscriminating. Rare or sparing praise would mean more, not less.'),
 se('His ____ in the face of repeated setbacks impressed even his rivals.',
    ['perseverance', 'complacency', 'tenacity', 'bitterness', 'diffidence', 'agility'], ['perseverance', 'tenacity'],
    'What impresses rivals after setbacks is refusing to give up: perseverance, tenacity.'),
 *rc(_pa3, [
   mc('The passage mainly',
      ['challenges an assumption and explains why it fails', 'argues that roads should never be widened', 'describes the history of road planning', 'compares public transport with cars', 'defends the planners’ assumption'],
      'challenges an assumption and explains why it fails',
      'It states the planners’ assumption, gives evidence against it and explains the mechanism (induced demand). The last sentence explicitly denies that roads should never be widened.', 'rc', 'V'),
   ma('According to the passage, new traffic on a widened road may come from people who previously… Select all that apply.',
      ['drove on other routes', 'travelled at other times', 'did not make the journey at all'], ['drove on other routes', 'travelled at other times', 'did not make the journey at all'],
      'The third sentence names all three: other routes, other times, and journeys not made at all. On the GRE every choice can be right in a select-all question.', 'rc', 'V'),
   mc('The last sentence implies that the benefit of widening a road should be judged',
      ['after traffic has had time to adjust', 'on the day the new lanes open', 'only by economists', 'by the cost of the construction', 'by comparison with other countries'],
      'after traffic has had time to adjust',
      'Since traffic rises “within a few years”, speeds on opening day overstate the benefit; the judgment must wait until demand has adjusted.', 'rc', 'V'),
 ]),
 *rc(_pb3, [
   mc('The critics’ objection is that interpretive labels',
      ['contain errors of fact', 'may narrow visitors’ own responses to a work', 'are too short', 'are costly to produce', 'exclude visitors with training'],
      'may narrow visitors’ own responses to a work',
      'A label that “tells visitors what to see may stop them from seeing anything else”: it limits their own way of looking.', 'rc', 'V'),
 ]),
 sip('Select the sentence that states the defenders’ view.', _pb3, 2,
     'The third sentence: defenders say interpretation opens collections to people without training. The fourth gives the critics’ reply.'),
 arg('Students who take music lessons score higher on mathematics tests than students who do not. The school board therefore proposes to require music lessons in order to raise mathematics scores. The proposal depends on which assumption?',
     ['Music lessons are inexpensive.', 'The higher scores are not explained mainly by other differences, such as family income, between students who choose lessons and those who do not.',
      'All students enjoy music.', 'Mathematics tests measure musical ability.', 'Other school boards have tried the plan.'],
     'The higher scores are not explained mainly by other differences, such as family income, between students who choose lessons and those who do not.',
     'The board moves from a correlation to a cause. If families who pay for lessons also give other advantages, requiring lessons would not raise scores. The plan does not need lessons to be cheap or enjoyable.'),
]
_pa4 = ('Coral reefs cover a tiny fraction of the ocean floor but shelter a large share of the sea’s species. Reef-building corals depend on algae '
        'that live in their tissue and supply most of their food. When the water stays unusually warm for weeks, the corals expel the algae and '
        'turn white, a process called bleaching. Bleached corals are not dead, and many recover if temperatures fall; but repeated bleaching leaves '
        'them too little time to recover between events.')
_pb4 = ('Many people believe that reading in dim light damages the eyes. It can cause strain and headaches, which may explain the belief, but eye '
        'doctors report no evidence that it causes lasting harm. The discomfort passes once the reader rests or turns on a lamp.')
V[4] = [   # standard (medium) second Verbal section for mock 4
 tc1('The guide’s directions were admirably ____: in three sentences she told us exactly where to turn.',
     ['concise', 'vague', 'ornate', 'tentative', 'lengthy'], 'concise',
     'Three exact sentences are brief and clear: concise. “Vague” and “lengthy” contradict the colon’s explanation.'),
 tc1('Although the restaurant is ____ from the outside, its dining room is bright and spacious.',
     ['unremarkable', 'famous', 'welcoming', 'enormous', 'modern'], 'unremarkable',
     '“Although” sets the outside against the bright, spacious inside, so the outside is plain: unremarkable.'),
 tcn('The scientist was (i) ____ to announce her result until it had been (ii) ____ by a second laboratory.',
     [['reluctant', 'eager', 'forced'], ['contradicted', 'replicated', 'published']], ['reluctant', 'replicated'],
     '“Until” shows she waited, so she was reluctant; what she waited for was another lab getting the same result: replicated.'),
 tcn('Once a (i) ____ village, the town has grown into a (ii) ____ centre of trade.',
     [['sleepy', 'crowded', 'wealthy'], ['bustling', 'declining', 'deserted']], ['sleepy', 'bustling'],
     '“Has grown into” contrasts past and present: a quiet (sleepy) village became a busy (bustling) centre.'),
 tcn('The report was meant to (i) ____ public fears, but its vague language had the opposite effect: readers assumed the authors were (ii) ____ something, and rumours (iii) ____.',
     [['allay', 'provoke', 'ignore'], ['hiding', 'celebrating', 'proving'], ['subsided', 'multiplied', 'ended']], ['allay', 'hiding', 'multiplied'],
     'The report was meant to calm fears (allay) but had the opposite effect. Vague language made readers suspect the authors were hiding something, so rumours multiplied.'),
 se('The old bridge is too ____ to carry heavy lorries.', ['fragile', 'ornate', 'flimsy', 'famous', 'busy', 'sturdy'], ['fragile', 'flimsy'],
    'A bridge that cannot carry heavy loads is weak: fragile, flimsy. “Sturdy” is the opposite.'),
 se('The child was ____ after the long journey and fell asleep at once.', ['exhausted', 'excited', 'weary', 'hungry', 'restless', 'cheerful'], ['exhausted', 'weary'],
    'Falling asleep at once after a long journey shows tiredness: exhausted, weary. “Hungry” has no partner with the same meaning.'),
 se('The committee’s decision was ____: no member voted against it.', ['unanimous', 'controversial', 'narrow', 'uncontested', 'delayed', 'secret'], ['unanimous', 'uncontested'],
    'No vote against means everyone agreed: unanimous, uncontested. “Narrow” and “controversial” mean the opposite.'),
 se('Her ____ remarks made the tense meeting more relaxed.', ['humorous', 'hostile', 'witty', 'lengthy', 'technical', 'gloomy'], ['humorous', 'witty'],
    'Remarks that ease tension are funny: humorous, witty.'),
 *rc(_pa4, [
   mc('The passage is mainly about',
      ['why corals bleach and what bleaching means for them', 'how algae are farmed', 'the fish that live on reefs', 'ways to cool the ocean', 'the history of reef science'],
      'why corals bleach and what bleaching means for them',
      'After one sentence on why reefs matter, the passage explains the cause of bleaching and its effects.', 'rc', 'V'),
   ma('Which statements are supported by the passage? Select all that apply.',
      ['Corals get most of their food from algae.', 'Bleached corals are always dead.', 'Repeated bleaching makes recovery harder.'],
      ['Corals get most of their food from algae.', 'Repeated bleaching makes recovery harder.'],
      'The algae “supply most of their food”, and repeated bleaching leaves “too little time to recover”. The passage says bleached corals are not dead.', 'rc', 'V'),
   mc('In the passage, “expel” most nearly means', ['force out', 'absorb', 'feed', 'protect', 'copy'], 'force out',
      'The corals lose the algae and turn white, so “expel” means force out.', 'rc', 'V'),
 ]),
 *rc(_pb4, [
   mc('The author treats the belief described in the first sentence as',
      ['understandable but mistaken', 'proved by research', 'held only by children', 'harmless and true', 'recent'], 'understandable but mistaken',
      'The strain “may explain the belief” (understandable), but there is “no evidence” of lasting harm (mistaken).', 'rc', 'V'),
 ]),
 sip('Select the sentence that offers a reason why the belief may be common.', _pb4, 1,
     'The second sentence: strain and headaches “may explain the belief”. The third only says the discomfort passes.'),
 arg('Since a gym began offering free classes, its membership has risen by 20%. The manager concludes that the classes attracted the new members. Which finding, if true, most weakens the conclusion?',
     ['The classes are popular with existing members.', 'In the same period a rival gym nearby closed, and many of its members joined.', 'The classes are held in the mornings.', 'Some members never attend classes.', 'The gym also has a swimming pool.'],
     'In the same period a rival gym nearby closed, and many of its members joined.',
     'The rival’s closure gives another cause for the rise. That some members skip classes does not show the classes failed to attract others.'),
]


def variants():
    """mock number -> {'V': items, 'Q': items, 'kind': 'harder' or 'standard'}"""
    out = {}
    for n in (1, 2, 3, 4):
        kind = 'standard' if n == 4 else 'harder'
        lv = 2 if n == 4 else 3
        for it in V[n] + Q[n]: it['lv'] = lv
        out[n] = {'V': V[n], 'Q': Q[n], 'kind': kind}
    return out


def check():
    """recompute the Quantitative answers"""
    assert max(x * (10 - x) for x in range(1, 10)) == 25
    assert sum(d for d in range(1, 28) if 28 % d == 0) == 28
    assert all(x ** 3 > x for x in (-0.9, -0.5, -0.1))
    assert F(10, 3) * 3 + 2 == 12
    assert len([k for k in range(1, 1000) if k % 6 == 0 and k % 9]) == 111
    assert 1 - F(comb(6, 3), comb(10, 3)) == F(5, 6)
    assert 9 + 6 == 15 and 9 + 15 == 24
    assert 6 * 6 == 4 * 9
    assert F(75 - 36, 2) == F(39, 2)
    assert [n for n in range(1, 11) if (n * n + 1) % 5 == 0] == [2, 3, 7, 8]
    f = lambda x: x * x - 6 * x + 8
    assert f(2) == 0 and min(f(F(x, 10)) for x in range(0, 100)) == -1 and all(f(F(x, 10)) < 0 for x in range(21, 40)) and f(1) != f(4)
    assert sum(range(1, 100, 2)) == 2500
    assert [l * (23 - l) for l in range(1, 23) if l * l + (23 - l) ** 2 == 289][0] == 120
    assert 0.99 ** 10 > 0.9
    assert 8 * 8 + 15 * 15 > 16 * 16 and 8 * 5 // 2 == 20 and 2 * (6 * 3 // 2) == 18
    assert (7 * 7 - 3 * 3) == 40 and 7 - 3 == 4
    assert (240 + 360) / (240 / 12) == 30
    assert round(10000 * 1.05 ** 2) - 10000 == 1025
    assert 120 // 4 == 30
    sq = {k * k for k in range(1, 8)}; assert F(len([k for k in range(1, 51) if k in sq or k % 10 == 0]), 50) == F(6, 25)
    assert F(1, 2) * F(1, 2) * 1 == F(1, 4)
    assert [x for x in range(1, 13) if 12 % x == 0 and 12 // x > 2] == [1, 2, 3, 4]
    d = [2, 4, 4, 5, 7, 8]; assert sum(d) / 6 == 5 and (d[2] + d[3]) / 2 == 4.5 and max(d) - min(d) == 6 and (sum(d) + 5) / 7 == 5
    from math import gcd; assert gcd(252, 198) == 18
    primes = [p for p in range(2, 10) if all(p % q for q in range(2, p))]; assert len([p * p for p in primes if p * p < 100]) == 4
    assert {n * n % 4 for n in range(1, 50)} == {0, 1}
    assert 2 * 4 * 8 == 4 ** 3 and 6 * 4 ** 2 == 96 and all((x * x > 2 * x) != (x * x < 2 * x) or x == 2 for x in (1, 2, 3))
    assert abs(1.25 * 0.8 - 1) < 1e-12
    assert [x for x in range(-10, 11) if abs(x - 3) < 5 and abs(x + 2) < 4] == [-1, 0, 1]
    assert comb(8, 4) - comb(5, 4) == 65
    assert 12 / (6 / 8 + 6 / 12) == 9.6
    a = [1, 3]
    while len(a) < 7: a.append(a[-1] + a[-2])
    assert a[6] == 29
    assert [x for x in ('0.33', '5/16', '7/20', '13/40', '0.34') if F(x) > F(1, 3)] == ['7/20', '0.34']
    assert 540 // 18 * 5 == 150 and round(140 * 0.75) - 100 == 5
    assert F(3, 5) > F(58, 100) and (17 - 5) / 2 == 6 and 4 * 5 < 3 * 7
    assert 50 / 250 == 0.2 and 180 / 2.5 == 72 and (16) / 2 == 8 and (144 + 25) ** 0.5 == 13
    assert 45 // 5 * 3 == 27 and 60 - 47 == 13 and 2 * (5 + 8) == 26 and 5 * 8 == 40
    for n in (1, 2, 3, 4):
        assert len(V[n]) == 15 and len(Q[n]) == 15, n
        for it in V[n] + Q[n]:
            if it['t'] == 'se': assert len(it['o']) == 6 and len(it['a']) == 2
            if it['t'] == 'tc': assert all(len(b) == 3 for b in it['b'])
            if it['t'] in ('mc', 'ma', 'se', 'qc', 'sip'): assert len(set(it['o'])) == len(it['o']), it['s']
    return True


if __name__ == '__main__':
    print('check', check())
