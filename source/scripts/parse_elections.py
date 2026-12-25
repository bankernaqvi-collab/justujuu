"""Elections Act 2017: study notes and MCQs for the ECP Assistant Election Commissioner (AEC) test.

Input:  source/inputs/elections/notes.docx (owner's file, 13 Dec 2026; git-ignored), converted with pandoc.
Output: source/data/elections.json  {subject, intro, revision, sources, topics: [{name, notes, qs}]}

The file came with a warning that some section numbers were "approx." or from memory. Every section number
and figure was checked on 13 Dec 2026 against the Act's text and contents list (as amended to 2024: legum
law-firm copy of the Act with amendments; ECP's updated Act; SC judgment on s. 95(5); Dawn on s. 132).
Corrections are in FIX (notes) and QFIX (MCQs); the script warns if a fix matches nothing.
  * s. 3 is the Commission's procedure, s. 5 assistance to the Commission (not civil-court powers), s. 6 delegation.
  * s. 22 lets the ECP amend the final list of constituencies; local government delimitation is ss. 221-223.
  * Nomination deposit is s. 61 (non-refundable). Withdrawal is s. 65 (s. 64 publishes the list), retirement s. 72.
  * Canvassing near a polling station: 400 metres, s. 177 (s. 182 is about public meetings); illegal practice s. 183.
  * Tie (s. 97): both declared returned for half the term each; lots decide who serves first.
  * Recount (s. 95(5)) since Aug 2023: RO must recount within 5% / 8,000 (NA) / 4,000 (PA); before, 10,000 and discretion.
  * Tribunal: s. 154 decision, s. 156 election void, s. 157 another candidate declared elected.
  * Local government elections ss. 219-229 (s. 219(4): within 120 days). Parties ss. 200-213, symbols ss. 214-218.
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..'))
DOCX = os.path.join(SRC, 'inputs', 'elections', 'notes.docx')
OUT = os.path.join(SRC, 'data', 'elections.json')

TOPICS = ['Basics, the ECP, Constituencies and Voter Lists', 'Nomination, Polling, Counting and Results',
          'Senate, Reserved Seats, Political Parties and Money', 'Disputes, Offences, Caretakers, Local Government and Amendments']
PARTS = {1: 0, 2: 0, 3: 0, 4: 0, 5: 1, 6: 2, 7: 2, 8: 2, 9: 3, 10: 3, 11: 3}   # notes Part -> topic

MAIN_TABLE = '''<div class="scroll"><table><thead><tr><th>Topic</th><th>What it covers</th><th>Sections</th></tr></thead><tbody>
<tr><td>Preliminary</td><td>Name, start date, meanings of words</td><td>ss. 1–2</td></tr>
<tr><td>Election Commission</td><td>Procedure, directions, assistance, fair elections, void polls (s. 9), contempt (s. 10), action plan (s. 14), annual report</td><td>ss. 3–16</td></tr>
<tr><td>Delimitation</td><td>Drawing constituency boundaries</td><td>ss. 17–22</td></tr>
<tr><td>Electoral rolls</td><td>Voter lists, claims and objections, special measures for women and other groups</td><td>ss. 23–49</td></tr>
<tr><td>Conduct of elections to the assemblies</td><td>Officers, schedule, nomination, scrutiny, withdrawal, symbols, polling, counting, results, bye-elections</td><td>ss. 50–103</td></tr>
<tr><td>Reserved seats</td><td>Party lists for women and non-Muslims; independents joining a party</td><td>ss. 104–104A</td></tr>
<tr><td>Senate</td><td>Senate elections</td><td>ss. 105–131</td></tr>
<tr><td>Election expenses</td><td>Spending limits, bank account, returns, statements of assets</td><td>ss. 132–138</td></tr>
<tr><td>Election disputes</td><td>Petitions and Election Tribunals</td><td>ss. 139–166</td></tr>
<tr><td>Offences</td><td>Corrupt and illegal practices, official misconduct, trials</td><td>ss. 167–199</td></tr>
<tr><td>Political parties</td><td>Formation, enlistment, funding, intra-party elections, accounts, dissolution</td><td>ss. 200–213</td></tr>
<tr><td>Election symbols</td><td>Lists of symbols and their allocation</td><td>ss. 214–218</td></tr>
<tr><td>Local government elections</td><td>Rolls, delimitation, officers and polls for local governments</td><td>ss. 219–229</td></tr>
<tr><td>Caretaker government</td><td>What a caretaker government may and may not do</td><td>s. 230</td></tr>
<tr><td>Miscellaneous</td><td>Disqualification (s. 232), code of conduct (s. 233), observers (s. 238), rules (s. 239), repeal (s. 241)</td><td>ss. 231–241</td></tr>
</tbody></table></div>'''

# (old, new) exact replacements in the pandoc HTML
FIX = [
 ('<p>Dec 13, 2026 · @Zaffar</p>', ''),
 ("for the Assistant Election Commissioner (AEC) exam. If you are new, read Parts 1 and 2 first. Parts 3 to 11 then follow an election from start to finish, and 100 MCQs with explanations are at the end.",
  "for the Assistant Election Commissioner (AEC) test, where the Act carries 20 of the 100 marks. If you are new, read Parts 1 and 2 first; the other parts follow an election from start to finish. Each topic has MCQs with an explanation for every answer."),
 ('<p>Ranges marked "approx." are close but should be checked against the ECP\'s updated copy of the Act.</p>', ''),
 ("<td>Sets out the ECP's general powers; it may hand some tasks to its officers</td>", '<td>Lays down how the Commission works (its procedure); under s. 6 it may delegate its powers to its members and officers</td>'),
 ('<td>Has the powers of a civil court in inquiries: can summon people, take evidence on oath and order documents to be produced</td>',
  '<td>Assistance: every executive authority in the Federation and the provinces must help the Commission (as Article 220 also says)</td>'),
 ('<td>Must prepare a complete election plan at least <strong>4 months</strong> before a general election</td>',
  '<td>Must prepare an Action Plan at least <strong>4 months</strong> before a general election is due</td>'),
 ('<p>The ECP also delimits local government wards (s. 22).</p>',
  '<p>The ECP may later amend or alter the final list of constituencies, for reasons it records (s. 22). Local government wards are delimited under ss. 221–223.</p>'),
 ('<li><p>a receipt for the fee: <strong>Rs 30,000</strong>', '<li><p>a receipt for the non-refundable deposit (s. 61): <strong>Rs 30,000</strong>'),
 ('5.6 Step 5 – Withdrawal, party tickets and symbols (ss. 64–67)', '5.6 Step 5 – Withdrawal, party tickets and symbols (ss. 64–68, 72)'),
 ('<li><p><strong>Withdrawal (s. 64)</strong>: a candidate can withdraw by written notice to the RO before the deadline.</p></li>',
  '<li><p><strong>Withdrawal (s. 65)</strong>: after the RO publishes the list of validly nominated candidates (s. 64), a candidate can withdraw by written notice to the RO on or before the withdrawal date. The notice cannot be taken back.</p></li>'),
 ('<li><p><strong>Retirement (s. 65)</strong>: a candidate who quits after the final list is published "retires"; their name still stays on the ballot paper.</p></li>',
  '<li><p><strong>Retirement (s. 72)</strong>: after the final list is published, a candidate can still retire by written notice to the RO, up to four days before polling day. It cannot be undone, and the candidate is treated as having withdrawn.</p></li>'),
 ("<li><p><strong>Challenged vote</strong>: a polling agent doubts the voter's identity;", "<li><p><strong>Challenged vote (s. 86)</strong>: a polling agent doubts the voter's identity;"),
 ("<li><p><strong>Tendered vote</strong>: someone has already voted", "<li><p><strong>Tendered vote (s. 85)</strong>: someone has already voted"),
 ('<li><p><strong>Postal ballot</strong>: for people', '<li><p><strong>Postal ballot (s. 93)</strong>: for people'),
 ('<li><p><strong>No canvassing</strong> within <strong>400 yards</strong> of a polling station on polling day (s. 182).</p></li>',
  '<li><p><strong>No canvassing</strong> within <strong>400 metres</strong> of a polling station on polling day (s. 177).</p></li>'),
 ('whichever is less</strong>, and the request is reasonable.</p></li>',
  'whichever is less</strong>. Since the August 2023 amendment the RO must then recount; before it, the figure was 10,000 votes and the RO could refuse a request he thought unreasonable.</p></li>'),
 ('<li><p><strong>Tie (equal votes)</strong>: the RO draws <strong>lots</strong>; the winner of the draw is treated as having one extra vote.</p></li>',
  '<li><p><strong>Tie (s. 97)</strong>: if two candidates get equal votes, <strong>both are declared returned</strong> and each serves half of the assembly\'s term; the RO draws <strong>lots</strong> to decide who serves first.</p></li>'),
 ('Part 7 – Political parties (ss. 200–217)', 'Part 7 – Political parties (ss. 200–218)'),
 ('<td>Party keeps a record of its members</td>', '<td>Every party has a constitution setting out its aims, organisation and how its office-bearers are elected; membership rules follow in s. 203</td>'),
 ('<li><p>declare the election of the winner <strong>void</strong> (s. 154),', '<li><p>declare the election of the winner <strong>void</strong> (ss. 154 and 156),'),
 ('<li><p>declare the petitioner or another candidate elected (s. 153).</p></li>', '<li><p>declare the petitioner or another candidate elected (s. 157).</p></li>'),
 ('<li><p>Canvassing within <strong>400 yards</strong> of a polling station (s. 182).</p></li>',
  '<li><p>Canvassing within <strong>400 metres</strong> of a polling station on polling day (s. 177). Illegal practices like this are punishable with up to <strong>2 years</strong>, a fine up to <strong>Rs 100,000</strong>, or both (s. 183).</p></li>'),
 ('10.2 Local government elections (ss. 218–222)', '10.2 Local government elections (ss. 219–229)'),
 ('<li><p><strong>s. 219</strong>: LG elections must be held', '<li><p><strong>s. 219(4)</strong>: LG elections must be held'),
 ('<td>Elections (Amendment) Act, 2023 (signed 26 June 2023)</td>', '<td>Elections (Amendment) Act, 2023 (gazetted 26 June 2023)</td>'),
 ('<td>Rs 30,000 / Rs 20,000</td>\n<td>s. 60</td>', '<td>Rs 30,000 / Rs 20,000</td>\n<td>s. 61</td>'),
 ('<td>Tie</td>\n<td>draw of lots by RO</td>\n<td>—</td>', '<td>Tie</td>\n<td>both returned, half the term each; lots decide who serves first</td>\n<td>s. 97</td>'),
 ('<td>within 400 yards</td>\n<td>s. 182</td>', '<td>within 400 metres</td>\n<td>s. 177</td>'),
 ('<td>within 180 days</td>\n<td>s. 148</td>', '<td>within 180 days</td>\n<td>s. 148(5)</td>'),
 ('<td>within 120 days of term end</td>\n<td>s. 219</td>', '<td>within 120 days of term end</td>\n<td>s. 219(4)</td>'),
 # Owner's content audit, 25 Dec 2026 (checked against Article 219(a), s. 36, s. 133(1) as amended in 2023, Article 224(4) and
 # Article 17(2) as amended by the 27th Amendment, 13 November 2025)
 ('and revises them every year.</p></li>',
  'and revises them <strong>periodically</strong> to keep them up to date (Article 219(a)); the ECP decides when (s. 36).</p></li>'),
 ('<p><strong>Revision.</strong> The list is revised <strong>every year</strong> (Article 219):</p>',
  '<p><strong>Revision.</strong> The list is revised <strong>periodically, at intervals the ECP decides</strong> (Article 219(a) and s. 36); there is no fixed yearly cycle. A roll that has not been revised stays valid. A revision works like this:</p>'),
 ("<td>The Federal Government can declare a party <strong>foreign-aided</strong> or working against Pakistan's sovereignty, and must refer the matter to the <strong>Supreme Court</strong> within 15 days</td>",
  "<td>The Federal Government can declare a party <strong>foreign-aided</strong>, working against Pakistan's sovereignty or integrity, or involved in terrorism, and must refer the matter within <strong>15 days</strong>; if the court upholds the declaration, the party stands dissolved. The text of s. 212 names the Supreme Court, but since the 27th Amendment (November 2025) <strong>Article 17(2)</strong> of the Constitution sends such a reference to the <strong>Federal Constitutional Court</strong>, whose decision is final. Where the two differ, the Constitution prevails.</td>"),
 ('<td>Foreign-aided party reference to SC</td>\n<td>within 15 days</td>\n<td>s. 212</td>',
  '<td>Reference on a party declared against sovereignty</td>\n<td>within 15 days, to the Federal Constitutional Court</td>\n<td>Art. 17(2) (27th Amdt); s. 212</td>'),
 ("<li><p>All election spending goes through the candidate's <strong>exclusive bank account</strong> opened for the election.</p></li>",
  "<li><p>All election spending goes through one bank account (s. 133): before the scrutiny date the candidate either <strong>opens an exclusive account</strong> with a scheduled bank or <strong>dedicates an existing account</strong> to election expenses (the second option was added in 2023), and keeps a register of receipts and spending.</p></li>"),
 ('<li><p>If a seat later becomes vacant, a <strong>bye-election</strong> is held within <strong>60 days</strong> (Article 224(4)).</p></li>',
  '<li><p>If a <strong>general seat</strong> later falls vacant otherwise than by dissolution, and at least <strong>120 days</strong> before the assembly\'s term is due to end, a <strong>bye-election</strong> is held within <strong>60 days</strong> of the vacancy (Article 224(4)). A vacant reserved seat is filled from the party list instead (Article 224(6)).</p></li>'),
 ('<td>Bye-election</td>\n<td>within 60 days</td>\n<td>Art. 224(4)</td>',
  '<td>Bye-election (general seat, vacancy 120+ days before term ends)</td>\n<td>within 60 days</td>\n<td>Art. 224(4)</td>'),
]

# MCQ corrections by question number: replace any of q / o (list of 4) / a (index) / ex
QFIX = {
 16: {'q': 'Under s. 5 of the Elections Act 2017, who must assist the Election Commission in its work?',
      'o': ['Only the provincial governments', 'All executive authorities in the Federation and the provinces', 'Only the armed forces', 'Only the superior courts'], 'a': 1,
      'ex': 'Section 5 (Assistance to the Commission) puts this duty on every executive authority, as Article 220 of the Constitution also does. That is why government departments and the police provide staff and security for elections.'},
 32: {'ex': 'Rs 30,000, a non-refundable deposit (s. 61). It was Rs 4,000 under the old law (ROPA 1976); the 2017 Act raised it to discourage non-serious candidates.'},
 33: {'ex': 'Rs 20,000, also non-refundable (s. 61). Under the old law it was Rs 2,000.'},
 38: {'q': 'A candidate who wants to leave the contest after the last date for withdrawal can still:',
      'o': ['Retire, by written notice to the Returning Officer', 'Withdraw and get the deposit back', 'Ask the ECP to postpone the poll', 'Pass the party ticket to another person'], 'a': 0,
      'ex': 'Before the withdrawal date a candidate withdraws (s. 65). After the final list is out, the candidate can still retire by written notice to the RO up to four days before polling day (s. 72). Retirement cannot be undone, and the candidate is treated as having withdrawn. The deposit is non-refundable either way (s. 61).'},
 41: {'o': ['100 metres', '200 metres', '1 kilometre', '400 metres'], 'a': 3,
      'ex': '400 metres (s. 177, canvassing in or near a polling station), so that voters are not pressured near the station. It is an illegal practice, punishable under s. 183 with up to 2 years, a fine up to Rs 100,000, or both.'},
 42: {'ex': 'The real voter gets a tendered ballot paper, kept separately (s. 85). It is useful evidence of personation if the result is later disputed.'},
 43: {'ex': 'The PO looks into the challenge (s. 86); if satisfied, lets the person vote, and the vote is recorded separately.'},
 47: {'ex': '8,000 votes for NA, or 5% of votes polled, whichever is less (s. 95(5)). The candidate must ask in writing before consolidation begins. Since the August 2023 amendment the RO must then recount; before it, the figure was 10,000 votes and the RO could refuse a request he thought unreasonable.'},
 49: {'q': 'Under s. 97, if two contesting candidates finish with exactly equal votes, what happens?',
      'o': ['The Returning Officer decides by his own casting vote', 'Both are returned, each for half of the term', 'The candidate with more postal votes is declared elected', 'The seat stays vacant until the next general election'], 'a': 1,
      'ex': 'Under the 2017 Act both candidates are returned for half of the assembly\'s term each, and the RO draws lots to decide who serves first. Under the old law (ROPA 1976) the winner of a draw of lots was simply treated as having one extra vote.'},
 83: {'ex': 'National results have nothing to do with one constituency. The other three are grounds for declaring the returned candidate\'s election void under s. 156.'},
 98: {'ex': 'The Elections (Amendment) Act 2023 (gazetted 26 June 2023) amended s. 57(1). The same Act also capped disqualification at 5 years.'},
 # Owner's content audit, 25 Dec 2026
 24: {'o': ['Every 5 years', 'Only before a general election', 'Every 2 years', 'Periodically, as determined by the ECP'], 'a': 3,
      'ex': 'Article 219(a) charges the ECP with "revising such rolls periodically to keep them up-to-date", and s. 36 of the Act says the Registration Officer revises each roll periodically, at the interval the Commission sets. Neither fixes a yearly cycle (the ECP ran a periodic revision in 2021, for example). In a revision, draft lists are displayed, claims and objections are decided, and the final list is published.'},
 71: {'q': 'Under Article 17(2) of the Constitution, as amended by the 27th Amendment (2025), a Federal Government declaration that a political party is operating against the sovereignty or integrity of Pakistan must be referred within 15 days to:',
      'o': ['The Election Commission of Pakistan', 'The Supreme Court', 'The Federal Constitutional Court', 'Parliament in a joint sitting'], 'a': 2,
      'ex': 'Since the 27th Amendment (13 November 2025), Article 17(2) names the Federal Constitutional Court, and its decision on the reference is final. Section 212 of the Elections Act 2017, which also covers foreign-aided parties and parties involved in terrorism, still names the Supreme Court in its text; where the two differ, the Constitution prevails. If the declaration is upheld, the party stands dissolved (s. 212(3)).'},
 74: {'o': ['Cash only', "The party's account", "The ECP's treasury account", 'An exclusive bank account, or an existing account dedicated to election expenses'], 'a': 3,
      'ex': 'Section 133(1), as amended in 2023: before the date fixed for scrutiny of nomination papers, a candidate opens an exclusive account with a scheduled bank or dedicates an existing account to election expenses, and keeps a register of receipts and spending. Every payment goes through that one account, so the ECP can check the spending limit.'},
 100: {'q': 'Under Article 224(4), when a general seat in an assembly falls vacant otherwise than by dissolution, and at least 120 days before the assembly\'s term is due to expire, the bye-election must be held within:',
      'ex': '60 days from the vacancy (Article 224(4)). The rule covers general seats only: a vacant seat reserved for women or non-Muslims is filled from the party list (Article 224(6)). It also does not apply when the vacancy arises in the last 120 days of the term, or when the assembly is dissolved (a general election follows instead).'},
}

SOURCES_NOTE = ('<p>Section numbers, figures and time limits were checked in December 2026 against the text of the Elections Act 2017 as amended up to 2024, '
                'the Constitution and the reports below. Always use the Election Commission\'s latest copy of the Act for the exam.</p>')


def warn(msg): print('ELECTIONS WARNING:', msg, file=sys.stderr)


def main():
    html = subprocess.run(['pandoc', DOCX, '-t', 'html', '--wrap=none'], capture_output=True, text=True, check=True).stdout
    for old, new in FIX:
        if old not in html: warn('fix matched nothing: ' + old[:70])
        html = html.replace(old, new)
    html = re.sub(r'(<h3 id="main-topics[^"]*">.*?</h3>\s*)<table>.*?</table>', lambda m: m.group(1) + MAIN_TABLE, html, count=1, flags=re.S)
    html = re.sub(r'<colgroup>.*?</colgroup>\s*', '', html, flags=re.S)
    html = re.sub(r' class="(odd|even|header)"', '', html)
    html = re.sub(r'(?<!<div class="scroll">)(<table>.*?</table>)', r'<div class="scroll">\1</div>', html, flags=re.S)

    head, *chunks = re.split(r'(?=<h2 id=")', html)
    intro = re.sub(r'<h1[^>]*>.*?</h1>', '', head, flags=re.S).strip()
    notes = ['' for _ in TOPICS]
    qs = {}
    revision = sources = ''
    for ch in chunks:
        title = re.sub('<[^>]+>', '', re.match(r'<h2[^>]*>(.*?)</h2>', ch, re.S).group(1))
        m = re.match(r'Part (\d+)', title)
        if m and int(m.group(1)) in PARTS:
            notes[PARTS[int(m.group(1))]] += ch
        elif title.startswith('Part 12'):
            revision = re.sub(r'<h2[^>]*>.*?</h2>', '', ch, count=1, flags=re.S).strip()
        elif title.startswith('MCQs Set'):
            for q in re.finditer(r'<p><strong>Q(\d+)\. (.*?)</strong></p>\s*<p>(.*?)</p>\s*<ul>\s*<li><p>Answer and explanation</p></li>\s*</ul>\s*<p><strong>\(([a-d])\)</strong>\s*(.*?)</p>', ch, re.S):
                n, stem, opts, ans, ex = int(q.group(1)), q.group(2), q.group(3), q.group(4), q.group(5)
                parts = re.split(r'\(([a-d])\)\s*', opts)[1:]
                o = [re.sub(r'\s+', ' ', parts[i + 1].replace('\xa0', ' ')).strip() for i in range(0, len(parts), 2)]
                if [parts[i] for i in range(0, len(parts), 2)] != ['a', 'b', 'c', 'd']: warn(f'Q{n}: options not a-d')
                qs[n] = {'q': re.sub('<[^>]+>', '', stem).strip(), 'o': o, 'a': 'abcd'.index(ans), 'ex': re.sub('<[^>]+>', '', ex).strip()}
        elif title == 'Sources':
            body = re.sub(r'<h2[^>]*>.*?</h2>\s*<p>Section numbers marked.*?</p>', '', ch, count=1, flags=re.S)
            sources = SOURCES_NOTE + body.strip()
    if sorted(qs) != list(range(1, 101)): warn(f'expected Q1-Q100, found {len(qs)}')
    for n, f in QFIX.items():
        if n not in qs: warn(f'QFIX Q{n} has no question'); continue
        qs[n].update(f)
    for n, q in qs.items():
        if len(q['o']) != 4 or len(set(q['o'])) != 4: warn(f'Q{n}: options {q["o"]}')
    for left in ('approx.', '400 yards', 's. 182', 'Withdrawal (s. 64)', 'Retirement (s. 65)', 'one extra vote</'):
        if left in ''.join(notes) + revision: warn('still in notes: ' + left)
    topics = [{'name': TOPICS[i], 'notes': notes[i], 'qs': [qs[n] for n in range(i * 25 + 1, i * 25 + 26) if n in qs]} for i in range(4)]
    out = {'subject': 'Elections Act 2017', 'intro': intro, 'revision': revision, 'sources': sources, 'topics': topics}
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'elections.json: {len(topics)} topics, {sum(len(t["qs"]) for t in topics)} MCQs')


if __name__ == '__main__':
    main()
