"""GRE study plans (4, 8 and 12 weeks), interactive checklists and the completed formula sheet (GRE audit, 28 Dec 2026).

revise_chapters(chaps) edits the parsed GRE chapters in place:
  study-plan            the owner's four-week table is replaced by three plans with boxes to tick (gre.js saves them); every plan
                        covers every chapter, practice set, drill set, the four simulator mocks and both free POWERPREP tests
                        (checked by assert); the final checklist gets boxes
  planner-and-formulas  the eight-week table and 'where the other tabs fit' point to the study-plan page (one plan, not two that
                        disagree); the formula sheet gets the conditions, exceptions and values it lacked; checklists get boxes
Links are relative to a page in gre/.
"""
import html as H
import re

CH = ['test-overview', 'how-to-apply', 'foundations', 'arithmetic', 'algebra', 'geometry', 'data-analysis', 'quantitative-question-types',
      'word-problems', 'reading-comprehension', 'text-completion-sentence-equivalence', 'vocabulary', 'vocabulary-bank', 'reading-practice',
      'analytical-writing', 'model-essays', 'practice-questions', 'practice-bank', 'drills', 'planner-and-formulas',
      'hard-maths', 'data-and-maths-1', 'maths-bank-2', 'critical-reasoning'] + [f'data-and-maths-{i}' for i in range(3, 10)] + [f'verbal-bank-{i}' for i in range(1, 10)]
MOCKS = range(1, 11)
SETS = ['tc1', 'tcn', 'se', 'rc', 'arg', 'qc', 'ps', 'psm', 'ne', 'data']
PP = ('<b>ETS POWERPREP Test {n}</b>, timed (free in your ETS account). Take it timed: if you choose the untimed option of Test 1, '
      'ETS gives no Verbal or Quantitative score. Each test gives a fair estimate only the first time.')


def c(slug, label=None):
    return f'<a href="{slug}.html">{H.escape(label or slug.replace("-", " ").capitalize())}</a>'


def s(key, label):
    return f'<a href="practice.html?set={key}">{label}</a>'


def mock(n):
    return f'<b>Mock test {n}{" (hard)" if n == 4 else ""}</b> in the <a href="simulator.html?mock={n}">simulator</a>, all five sections at once'


DIAG = '<a href="diagnostic.html">Diagnostic test</a>, then note your weak areas on <a href="my-progress.html">My GRE progress</a>'
ESSAY = 'One timed essay in the <a href="writing.html">writing studio</a>; score it against the six levels'
MIST = 'Redo <a href="practice.html?set=miss">My mistakes</a>'
W = lambda letters: f'Words {letters} in the {c("vocabulary-bank", "vocabulary bank")} (and their <a href="../mcqs/gre-practice.html">meaning tests</a>)'

def _dm(i): return 'maths-bank-2' if i == 2 else f'data-and-maths-{i}'
def DM(a, b): return 'Data and maths banks ' + ', '.join(f'<a href="{_dm(i)}.html">{i}</a>' for i in range(a, b + 1))
def VB(a, b): return 'Verbal banks ' + ', '.join(f'<a href="verbal-bank-{i}.html">{i}</a>' for i in range(a, b + 1))
CR = '<a href="critical-reasoning.html">Critical reasoning and arguments</a>'
HM = '<a href="hard-maths.html">Hard maths</a> (for a high Quantitative target)'
def MOCKS_OPT(ns): return 'If you have time: ' + ', '.join(f'<a href="simulator.html?mock={n}">Mock test {n}</a>' for n in ns) + ' in the simulator'
# tasks added to the plans for the December 2026 edition of the notes (new banks and mock tests 5 to 10), by plan and week
EXTRA = {
 '4': {1: [VB(1, 2)], 2: [DM(1, 3), VB(3, 5), CR], 3: [DM(4, 9), VB(6, 9), HM], 4: [MOCKS_OPT(range(5, 11))]},
 '8': {2: [VB(1, 2)], 3: [DM(1, 2), VB(3, 4)], 4: [CR + ', questions 1–30', DM(3, 4)], 5: [VB(5, 6), DM(5, 6), mock(5)],
       6: [CR + ', questions 31 to the end', DM(7, 9), mock(6)], 7: [VB(7, 9), HM, mock(7), mock(8)], 8: [MOCKS_OPT([9, 10])]},
 '12': {3: [VB(1, 1)], 4: [VB(2, 2), DM(1, 1)], 5: [VB(3, 3), DM(2, 2)], 6: [VB(4, 4), DM(3, 4)], 7: [VB(5, 5), CR + ', questions 1–30'],
        8: [VB(6, 6), DM(5, 6), mock(5)], 9: [VB(7, 7), DM(7, 8), CR + ', questions 31 to the end', mock(6)], 10: [VB(8, 8), DM(9, 9), mock(7)],
        11: [VB(9, 9), HM, mock(8)], 12: [mock(9), mock(10)]},
}


PLANS = {
 '4': ('Four weeks, about 2 hours a day', 'For students with a month and a good base. Six days a week; on day six, a timed mixed set instead of new material. With about 90 minutes a day, take only Mock tests 1, 2 and 3 of the full mocks; with about 2½ hours a day you can use all ten.', [
  [DIAG, c('test-overview', 'Test overview'), c('how-to-apply', 'How to apply'), c('foundations', 'Foundations') + ' self-test (study the chapter if you score below 22)',
   c('arithmetic', 'Arithmetic') + ' and ' + c('algebra', 'Algebra') + ', with ' + c('practice-bank', 'practice bank') + ' questions 1–30',
   c('reading-comprehension', 'Reading comprehension') + ' and ' + c('vocabulary', 'Vocabulary') + '; ' + W('A–F'),
   s('qc', 'Quantitative comparison set') + ' and ' + s('rc', 'reading comprehension set'), PP.format(n=1), c('analytical-writing', 'Analytical Writing') + ' chapter'],
  [c('geometry', 'Geometry') + ' and ' + c('data-analysis', 'Data analysis') + ', with practice bank 31–60', c('quantitative-question-types', 'Quantitative question types and traps'),
   c('word-problems', 'Word problems and data sets'), c('text-completion-sentence-equivalence', 'Text completion and sentence equivalence') + ', with practice bank 61–86',
   s('tc1', 'One-blank'), s('tcn', 'two- and three-blank') + ' and ' + s('se', 'sentence equivalence') + ' sets; ' + W('G–R'),
   c('model-essays', 'Model essays') + ' 1–3; ' + ESSAY, mock(1)],
  [c('reading-practice', 'Reading practice') + ' (all passages) and practice bank 87–100; ' + s('arg', 'arguments set'),
   s('ps', 'Problem solving'), s('psm', 'select-one-or-more') + ', ' + s('ne', 'numeric entry') + ' and ' + s('data', 'data analysis') + ' sets',
   c('drills', 'Drills') + ' sets 1–6', c('practice-questions', 'Practice questions'), W('S–Z'), ESSAY, mock(2), mock(3)],
  [MIST + '; weak areas only, from My GRE progress', c('planner-and-formulas', 'Formula sheet') + ': recite it without looking', c('model-essays', 'Model essays') + ' 4–6',
   mock(4), PP.format(n=2) + ', 5–7 days before your test', 'The final-week checklist on the ' + c('planner-and-formulas', 'planner page')],
 ]),
 '8': ('Eight weeks, about 90 minutes a day', 'The standard plan. Six days a week; on day six, a timed mixed set.', [
  [DIAG, c('test-overview', 'Test overview'), c('how-to-apply', 'How to apply'), c('foundations', 'Foundations') + ' self-test, and the chapter if you score below 22',
   'Arithmetic 2.1–2.6 in ' + c('arithmetic', 'Arithmetic') + '; ' + c('practice-bank', 'practice bank') + ' 1–8', c('reading-comprehension', 'Reading comprehension') + ' 7.1–7.4; ' + W('A–C'), PP.format(n=1)],
  ['Arithmetic 2.7 to the end; practice bank 9–15; ' + c('drills', 'Drills') + ' set 1', 'Reading comprehension 7.5 to the end; ' + c('reading-practice', 'Reading practice') + ' 1–8',
   c('vocabulary', 'Vocabulary') + ' chapter; ' + W('D–F'), c('analytical-writing', 'Analytical Writing') + '; read ' + c('model-essays', 'Model essay') + ' 1 and outline two prompts'],
  [c('algebra', 'Algebra') + ' 3.1–3.8; practice bank 16–24', c('text-completion-sentence-equivalence', 'Text completion and sentence equivalence') + ' 8.1–8.4; ' + s('tc1', 'one-blank set'),
   W('G–M'), c('word-problems', 'Word problems') + ' 16–41', ESSAY],
  ['Algebra 3.9 to the end; practice bank 25–30; ' + s('qc', 'Quantitative comparison set'), 'Text completion 8.5 to the end; practice bank 61–74; ' + s('tcn', 'two- and three-blank set'),
   c('drills', 'Drills') + ' sets 2 and 4', s('se', 'Sentence equivalence set'), mock(1)],
  [c('geometry', 'Geometry') + '; practice bank 31–45', c('quantitative-question-types', 'Quantitative question types and traps'), 'Practice bank 75–86; ' + W('N–R'),
   s('rc', 'Reading comprehension set') + ' and ' + s('arg', 'arguments set'), MIST],
  [c('data-analysis', 'Data analysis') + ' 5.1–5.8; practice bank 46–60; ' + s('data', 'data analysis set'), 'Word problems 1–15 and 42–50; ' + s('ne', 'numeric entry set'),
   c('reading-practice', 'Reading practice') + ' 9–16; practice bank 87–100', c('drills', 'Drills') + ' sets 5 and 6', ESSAY, mock(2)],
  ['Data analysis 5.9 to the end; ' + c('drills', 'Drills') + ' set 3; ' + s('ps', 'problem solving') + ' and ' + s('psm', 'select-one-or-more') + ' sets',
   c('practice-questions', 'Practice questions'), 'Reading practice 17–24; ' + W('S–Z'), c('model-essays', 'Model essays') + ' 4–6; an essay with a new instruction', mock(3)],
  [MIST + '; weak areas only', c('planner-and-formulas', 'Formula sheet') + ' from memory', mock(4), PP.format(n=2) + ', 5–7 days before your test',
   'The final-week checklist on the ' + c('planner-and-formulas', 'planner page')],
 ]),
 '12': ('Twelve weeks, about an hour a day', 'For students starting from the basics, or with little time each day. Six days a week.', [
  [DIAG, c('test-overview', 'Test overview') + ' and ' + c('how-to-apply', 'How to apply'), c('foundations', 'Foundations') + ': maths part', W('A–C')],
  [c('foundations', 'Foundations') + ': English part, and the self-test', c('vocabulary', 'Vocabulary') + ' chapter; ' + W('D–F'), PP.format(n=1)],
  [c('arithmetic', 'Arithmetic') + ' 2.1–2.6; ' + c('practice-bank', 'practice bank') + ' 1–8', c('reading-comprehension', 'Reading comprehension') + ' 7.1–7.4', c('drills', 'Drills') + ' set 1'],
  ['Arithmetic 2.7 to the end; practice bank 9–15', 'Reading comprehension 7.5 to the end; ' + c('reading-practice', 'Reading practice') + ' 1–8', W('G–M')],
  [c('algebra', 'Algebra') + ' 3.1–3.8; practice bank 16–24', c('text-completion-sentence-equivalence', 'Text completion and sentence equivalence') + ' 8.1–8.4; ' + s('tc1', 'one-blank set'),
   c('analytical-writing', 'Analytical Writing') + '; ' + c('model-essays', 'Model essay') + ' 1'],
  ['Algebra 3.9 to the end; practice bank 25–30; ' + s('qc', 'Quantitative comparison set'), 'Text completion 8.5 to the end; practice bank 61–74; ' + s('tcn', 'two- and three-blank set'),
   c('word-problems', 'Word problems') + ' 16–41', ESSAY],
  [c('geometry', 'Geometry') + '; practice bank 31–45', s('se', 'Sentence equivalence set') + '; practice bank 75–86', c('drills', 'Drills') + ' sets 2 and 4', mock(1)],
  [c('quantitative-question-types', 'Quantitative question types and traps'), s('rc', 'Reading comprehension set') + ' and ' + s('arg', 'arguments set'), W('N–R'), MIST],
  [c('data-analysis', 'Data analysis') + ' 5.1–5.8; practice bank 46–60; ' + s('data', 'data analysis set'), 'Word problems 1–15 and 42–50; ' + s('ne', 'numeric entry set'),
   c('reading-practice', 'Reading practice') + ' 9–16; practice bank 87–100', ESSAY, mock(2)],
  ['Data analysis 5.9 to the end; ' + c('drills', 'Drills') + ' sets 3, 5 and 6', s('ps', 'Problem solving') + ' and ' + s('psm', 'select-one-or-more') + ' sets', W('S–Z'),
   c('practice-questions', 'Practice questions')],
  ['Reading practice 17–24; ' + c('model-essays', 'Model essays') + ' 2–6', 'An essay with a new instruction', mock(3), MIST],
  ['Weak areas only, from My GRE progress', c('planner-and-formulas', 'Formula sheet') + ' from memory', mock(4), PP.format(n=2) + ', 5–7 days before your test',
   'The final-week checklist on the ' + c('planner-and-formulas', 'planner page')],
 ]),
}


for _k, _ext in EXTRA.items():
    for _w, _ts in _ext.items(): PLANS[_k][2][_w - 1].extend(_ts)


def check():
    for k, (_, _, weeks) in PLANS.items():
        text = ' '.join(t for w in weeks for t in w)
        for slug in CH:
            assert f'href="{slug}.html"' in text, (k, slug)
        for n in MOCKS:
            assert f'simulator.html?mock={n}' in text, (k, n)
        for st in SETS:
            assert f'set={st}"' in text, (k, st)
        assert 'Test 1' in text and 'Test 2' in text and 'diagnostic.html' in text and 'writing.html' in text, k
        got = set()
        for m in re.finditer(r'Drills</a> sets? ([0-9–, and]+)', text):
            t = m.group(1)
            if '–' in t: x, y = re.findall(r'\d', t)[:2]; got |= set(range(int(x), int(y) + 1))
            got |= {int(d) for d in re.findall(r'\d', t)}
        assert got >= {1, 2, 3, 4, 5, 6}, (k, 'drill sets', got)
        assert len(weeks) == int(k), k
    return True


def plans_html():
    check()
    tabs = ''.join(f'<button type="button" data-plantab="{k}" aria-pressed="{str(k == "8").lower()}">{k} weeks</button>' for k in PLANS)
    out = f'<div class="gplan"><p>Choose the plan that fits the time you have. Tick each task as you finish it: your ticks are saved on this device and, if you are logged in, with your account. Every plan includes every chapter, every question bank, every practice set, the ten mock tests in the simulator and ETS’s two free POWERPREP tests.</p><div class="choice" role="group" aria-label="Plan length">{tabs}</div>'
    for k, (title, note, weeks) in PLANS.items():
        out += f'<div data-plan="{k}"{"" if k == "8" else " hidden"}><h3>{title}</h3><p class="note">{note} <span data-gkcount="p{k}-"></span></p>'
        for i, w in enumerate(weeks, 1):
            out += f'<div class="gweek"><h4>Week {i}</h4><ul class="gtasks">' + ''.join(f'<li><label><input type="checkbox" data-gk="p{k}-w{i}-{j}"> <span>{t}</span></label></li>' for j, t in enumerate(w)) + '</ul></div>'
        out += '</div>'
    return out + '</div>'


FORMULA_ADD = '''<h2 id="conditions">Conditions and exceptions</h2>
<p>The formulas above hold only under conditions that the GRE likes to test. Check these before you use one.</p>
<div class="scroll"><table><thead><tr><th>Topic</th><th>The condition or exception</th></tr></thead><tbody>
<tr><td>Integers</td><td>0 is even and is neither positive nor negative. 1 is not prime. 2 is the only even prime. Negative numbers can be integers; “positive integer” excludes 0.</td></tr>
<tr><td>Between</td><td>“Between 3 and 7” excludes 3 and 7 unless the question says “inclusive”. From a to b inclusive there are b − a + 1 integers; the multiples of k from a to b number (last multiple − first multiple)/k + 1.</td></tr>
<tr><td>Remainders</td><td>A remainder is never negative and is less than the divisor: 0 ≤ r &lt; d.</td></tr>
<tr><td>Factors</td><td>For n = p<sup>a</sup>q<sup>b</sup>… the number of positive factors is (a + 1)(b + 1)…. For two numbers, GCD × LCM = the product of the numbers.</td></tr>
<tr><td>Exponents</td><td>a<sup>0</sup> = 1 only for a ≠ 0; a<sup>−n</sup> = 1/a<sup>n</sup>. a<sup>m</sup> × a<sup>n</sup> = a<sup>m+n</sup>, but a<sup>m</sup> + a<sup>n</sup> cannot be combined unless m = n (then 2a<sup>n</sup>). For 0 &lt; x &lt; 1, x<sup>2</sup> &lt; x; for x &gt; 1, x<sup>2</sup> &gt; x.</td></tr>
<tr><td>Roots</td><td>√x means the non-negative root, so √(x<sup>2</sup>) = |x|. The square root of a negative number is not a real number. √a × √b = √(ab) only for a, b ≥ 0; √(a + b) is not √a + √b.</td></tr>
<tr><td>Inequalities</td><td>Multiplying or dividing by a negative number reverses the sign. Do not multiply by a variable unless you know its sign. |x| &lt; a means −a &lt; x &lt; a; |x| &gt; a means x &lt; −a or x &gt; a.</td></tr>
<tr><td>Division</td><td>Division by zero is undefined: check that a denominator cannot be 0 before cancelling, and never divide both sides by a variable that might be 0 (you lose the solution x = 0).</td></tr>
<tr><td>Percent</td><td>Percent change uses the original value as the base. Successive changes multiply: +20% then −20% gives 1.2 × 0.8 = 0.96, a 4% fall. A percentage-point change is not a percent change.</td></tr>
<tr><td>Interest</td><td>Use r as a decimal and t in years. Simple interest: I = Prt. Compound: A = P(1 + r/n)<sup>nt</sup>, where n is the number of compounding periods a year.</td></tr>
<tr><td>Average speed</td><td>Total distance ÷ total time. It equals the average of the speeds only when equal <i>times</i> are spent at each; for equal distances at speeds a and b it is 2ab/(a + b).</td></tr>
<tr><td>Work and rates</td><td>Add rates, not times: if A takes a hours and B takes b hours, together they take ab/(a + b). A leak or drain has a negative rate.</td></tr>
<tr><td>Quadratics</td><td>The quadratic formula needs a ≠ 0. With D = b<sup>2</sup> − 4ac: D &gt; 0 two real roots, D = 0 one, D &lt; 0 none. The vertex x = −b/(2a) is a minimum if a &gt; 0 and a maximum if a &lt; 0.</td></tr>
<tr><td>Lines</td><td>A vertical line (x = k) has no slope; a horizontal line has slope 0. m<sub>1</sub>m<sub>2</sub> = −1 for perpendicular lines that are neither vertical nor horizontal; parallel lines have equal slopes.</td></tr>
<tr><td>Triangles</td><td>The Pythagorean theorem holds only in a right triangle, with c the hypotenuse (the side opposite the right angle). Any side is less than the sum and more than the difference of the other two. The largest angle is opposite the longest side. If a<sup>2</sup> + b<sup>2</sup> &gt; c<sup>2</sup> for the longest side c, the triangle is acute; if less, obtuse. Common triples: 3–4–5, 5–12–13, 8–15–17, 7–24–25 and their multiples.</td></tr>
<tr><td>Similar figures</td><td>If lengths are in ratio k, areas are in ratio k<sup>2</sup> and volumes in ratio k<sup>3</sup>.</td></tr>
<tr><td>Polygons</td><td>Interior angles of an n-sided polygon add to (n − 2) × 180°; each angle of a regular polygon is (n − 2) × 180°/n; exterior angles always add to 360°. A polygon has n(n − 3)/2 diagonals.</td></tr>
<tr><td>Circles</td><td>Arc length = (θ/360) × 2πr and sector area = (θ/360) × πr<sup>2</sup>, with θ in degrees. An inscribed angle is half the central angle on the same arc; an angle inscribed in a semicircle is 90°. A tangent is perpendicular to the radius at the point of contact.</td></tr>
<tr><td>Solids</td><td>Cube: volume s<sup>3</sup>, surface 6s<sup>2</sup>. Cylinder surface 2πr<sup>2</sup> + 2πrh is for a closed cylinder; an open one drops one πr<sup>2</sup>. The GRE gives any other formula it needs.</td></tr>
<tr><td>Figures</td><td>Figures are not necessarily drawn to scale. Trust the numbers and the stated facts (lines that look straight are straight; positions of points on a line are as shown), not lengths or angles you measure by eye.</td></tr>
<tr><td>Mean, median, mode</td><td>For an even number of values the median is the average of the middle two. A set can have no mode or several. Adding a value equal to the mean leaves the mean unchanged and lowers the standard deviation (unless it is 0).</td></tr>
<tr><td>Spread</td><td>Adding a constant to every value leaves the range and standard deviation unchanged; multiplying every value by k multiplies them by |k|. The standard deviation is 0 only when all values are equal, and never negative. Interquartile range = Q3 − Q1.</td></tr>
<tr><td>Normal distribution</td><td>About 68% of values lie within 1 standard deviation of the mean, 95% within 2 and 99.7% within 3 (by halves: 34%, 13.5% and 2.35% on each side; the notes round these to 34, 14 and 2).</td></tr>
<tr><td>Probability</td><td>0 ≤ P ≤ 1. Multiply for independent events: P(A and B) = P(A) × P(B). For mutually exclusive events P(A and B) = 0, so P(A or B) = P(A) + P(B). Without replacement, the second probability changes.</td></tr>
<tr><td>Counting</td><td>Order matters: permutations. Order does not matter: combinations, and C(n, r) = C(n, n − r). Arrangements of n items with repeats a, b, …: n!/(a! b! …). People around a round table: (n − 1)!. 0! = 1.</td></tr>
<tr><td>Quantitative comparison</td><td>Test several kinds of number: 0, 1, a negative, a fraction between 0 and 1, and a large number. If two allowed values give different results, the answer is “cannot be determined”.</td></tr>
</tbody></table></div>
<h3 id="more-values">More values to know</h3>
<div class="scroll"><table><thead><tr><th>n</th><th>16</th><th>17</th><th>18</th><th>19</th><th>20</th><th>25</th></tr></thead><tbody><tr><td>n<sup>2</sup></td><td>256</td><td>289</td><td>324</td><td>361</td><td>400</td><td>625</td></tr></tbody></table></div>
<div class="scroll"><table><thead><tr><th>Powers of 2</th><th>2<sup>5</sup></th><th>2<sup>6</sup></th><th>2<sup>7</sup></th><th>2<sup>8</sup></th><th>2<sup>9</sup></th><th>2<sup>10</sup></th></tr></thead><tbody><tr><td>Value</td><td>32</td><td>64</td><td>128</td><td>256</td><td>512</td><td>1,024</td></tr></tbody></table></div>
<div class="scroll"><table><thead><tr><th>Fraction</th><th>1/2</th><th>1/3</th><th>1/4</th><th>1/5</th><th>1/6</th><th>1/8</th><th>1/9</th><th>3/8</th><th>5/8</th></tr></thead><tbody><tr><td>Decimal</td><td>0.5</td><td>0.333…</td><td>0.25</td><td>0.2</td><td>0.1666…</td><td>0.125</td><td>0.111…</td><td>0.375</td><td>0.625</td></tr></tbody></table></div>
<p>Primes below 50: 2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47. Cubes: 13<sup>3</sup> = 2,197, 14<sup>3</sup> = 2,744, 15<sup>3</sup> = 3,375. Roots: √2 ≈ 1.414, √3 ≈ 1.732, √5 ≈ 2.236; π ≈ 3.14159.</p>'''


def boxes(h, prefix):
    """'☐ text' list items -> real checkboxes saved by gre.js"""
    n = [0]
    def sub(m):
        n[0] += 1
        return f'<li><label><input type="checkbox" data-gk="{prefix}-{n[0]}"> <span>{m.group(1).strip()}</span></label></li>'
    h = re.sub(r'<li>\s*(?:<p>)?\s*☐\s*(.*?)(?:</p>)?\s*</li>', sub, h, flags=re.S)
    def sub2(m):
        n[0] += 1
        return f'<input type="checkbox" data-gk="{prefix}-{n[0]}">'
    return re.sub(r'<input type="checkbox" ?/?>', sub2, h)


def revise_chapters(chaps):
    by = {x['slug']: x for x in chaps}
    sp = by.get('study-plan'); pf = by.get('planner-and-formulas'); to = by.get('test-overview')
    if sp:
        h = sp['html']
        a = next((x for x in (h.find('<p>Four weeks at six days a week'), h.find('<p>Four weeks at about 90 minutes')) if x >= 0), -1)
        b = h.find('</table>', a)
        if a < 0 or b < 0: print('GRE PLAN WARNING: four-week plan not found')
        else:
            b = h.find('</div>', b) + 6 if h.find('</div>', b) - b < 20 else b + 8
            h = h[:a] + '<h2 id="plans">Study plans: 4, 8 or 12 weeks</h2>' + plans_html() + h[b:]
        h = boxes(h, 'chk')
        h = h.replace('<li><a href="#final-checklist">', '<li><a href="#plans">Study plans</a></li><li><a href="#final-checklist">', 1)
        h += ('<h2 id="powerprep">About ETS’s POWERPREP tests</h2><p>ETS offers two free POWERPREP Online practice tests, and further paid POWERPREP PLUS tests, in your ETS account. '
              'They use real GRE questions and the real test software, so they give the best estimate of your score. Take them timed: if you take POWERPREP Test 1 under its untimed option, '
              'ETS shows no Verbal or Quantitative score. Each test is a fair estimate only the first time you take it, so do not use one up early and then repeat it. '
              'The Justujuu mock tests in the simulator give practice marks, not estimated scores. Source: <a href="https://www.ets.org/gre/test-takers/general-test/prepare/powerprep.html" rel="noopener" target="_blank">ETS, POWERPREP</a> (checked 28 December 2026).</p>')
        sp['html'] = h
    if pf:
        h = pf['html']
        a = h.find('<p>Use the eight-week plan'); b = h.find('<h2 id="a-90-minute-day"')
        if a < 0 or b < 0: print('GRE PLAN WARNING: eight-week plan not found')
        else:
            h = h[:a] + ('<p>The study plans, for 4, 8 or 12 weeks with boxes to tick, are on the <a href="study-plan.html#plans">Study plan</a> page. '
                         'They include every chapter, practice set and mock test. This page keeps a typical day, the final week, the formula sheet and the trackers.</p>') + h[b:]
        h = h.replace('<li><a href="#eight-week-plan">Eight-week plan</a></li>', '')
        h = boxes(h, 'fin')
        a = h.find('<h2 id="score-tracker"')
        if a < 0: print('GRE PLAN WARNING: score tracker not found')
        else:
            h = h[:a] + FORMULA_ADD + '<p class="note">Your simulator results, practice sets, time per question and mistakes are recorded automatically on <a href="my-progress.html">My GRE progress</a>. The paper trackers below are for anything you do elsewhere, such as POWERPREP.</p>' + h[a:]
        h = h.replace('<li><a href="#score-tracker">', '<li><a href="#conditions">Conditions and exceptions</a></li><li><a href="#score-tracker">', 1)
        pf['html'] = h
    if to:
        to['html'] += ('<p class="note">Try the format on Justujuu: the <a href="simulator.html">GRE simulator</a> has the five timed sections, the adaptive second sections, Mark and Review, '
                       'and the calculator. Its marks are practice marks, not GRE scores.</p>')
    return chaps
