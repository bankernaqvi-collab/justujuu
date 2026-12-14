"""Justujuu-written notes and MCQs added on 14 Dec 2026, when ETC-HEC published the approved content weightages for the
Supreme Court of Pakistan 2026 posts (hec.gov.pk, "Supreme Court of Pakistan-2026 Approved Content Weightages.pdf").
The weightages name subjects the earlier material did not cover:
  * Judicial Assistant law: Specific Relief Act, 1877 and Supreme Court Rules, 2025;
  * Protocol / Junior Protocol Assistant field subjects: fundamentals of management, professional ethics, negotiation,
    conflict management and public relations;
  * Caretaker field subjects: record keeping and office filing, inventory management (plus management and ethics).
Supreme Court Rules, 2025 facts were checked by search on 14 Dec 2026 (Tribune 12 and 15 Aug 2025, Business Recorder
13 Aug 2025, Dunya, Samaa, Geo/APP, Daily Times). Write each question with the correct option FIRST.
"""
from scp_extra import Q

SRA = 'Specific Relief Act, 1877'
SCR = 'Supreme Court Rules, 2025'

# =====================================================================================================
SRA_NOTES = """
<p>The Specific Relief Act, 1877 (Act I of 1877) tells a court when it may give a party the <b>thing itself</b> (the land, the
goods, the performance of a contract, a declaration or an injunction) instead of money damages. It is one of the laws named
for the Judicial Assistant test, and it is used every day in civil suits about property and contracts.</p>
<h2>1. The plan of the Act</h2>
<div class="scroll"><table><thead><tr><th>Part</th><th>Sections</th><th>What it covers</th></tr></thead><tbody>
<tr><td>Part I: Preliminary</td><td>1–7</td><td>Title, definitions; specific relief is given only in the ways the Act lays down; it is not given to enforce a penal law</td></tr>
<tr><td>Part II: Specific relief</td><td>8–51</td><td>Recovery of possession, specific performance of contracts, rectification, rescission, cancellation of instruments, declaratory decrees</td></tr>
<tr><td>Part III: Preventive relief</td><td>52–57</td><td>Injunctions: temporary, perpetual, mandatory; when they are refused</td></tr></tbody></table></div>
<h2>2. Possession of property</h2>
<ul><li><b>Section 8</b>: a person entitled to possession of specific <b>immovable</b> property may recover it in the manner of the Code of Civil Procedure.</li>
<li><b>Section 9</b>: a person <b>dispossessed without his consent and otherwise than in due course of law</b> may sue to recover possession, without proving title, within <b>six months</b> of dispossession. No such suit lies against the Federal or a Provincial Government, and no appeal or review lies from the order; the loser may still file a regular suit on title.</li>
<li><b>Sections 10–11</b>: recovery of specific <b>movable</b> property, for example an heirloom held by an agent or trustee.</li></ul>
<h2>3. Specific performance of contracts (sections 12–30)</h2>
<ul><li><b>Section 12</b>: the court may order specific performance, in its discretion, where money is not an adequate relief. Unless the contrary is proved, the court presumes that breach of a contract to <b>transfer immovable property</b> cannot be adequately relieved by money.</li>
<li><b>Section 21</b>: contracts that cannot be specifically enforced, such as a contract for which money compensation is adequate, one running into minute or numerous details, one that is in its nature revocable, one needing personal skill or continuous duties the court cannot supervise.</li>
<li><b>Section 22</b>: specific performance is <b>discretionary</b>, but the discretion is guided by judicial principles, not arbitrary.</li>
<li><b>Section 27</b>: specific performance may be enforced against the parties and persons claiming under them by a later title, except a transferee for value who paid in good faith without notice of the earlier contract.</li></ul>
<h2>4. Rectification, rescission, cancellation and declarations</h2>
<ul><li><b>Section 31</b>: <b>rectification</b> of an instrument that, through fraud or mutual mistake, does not express the parties' real intention.</li>
<li><b>Section 35</b>: <b>rescission</b> of a contract (for example one voidable or terminable by the plaintiff).</li>
<li><b>Section 39</b>: <b>cancellation</b> of a written instrument that is void or voidable and would cause serious injury if left outstanding.</li>
<li><b>Section 42</b>: a <b>declaratory decree</b> about a person's legal character or right to property. Proviso: no declaration is made where the plaintiff could ask for further relief (such as possession) but omits to do so.</li></ul>
<h2>5. Injunctions (sections 52–57)</h2>
<div class="scroll"><table><thead><tr><th>Section</th><th>Rule</th></tr></thead><tbody>
<tr><td>52</td><td>Preventive relief is granted at the discretion of the court by injunction, temporary or perpetual.</td></tr>
<tr><td>53</td><td><b>Temporary</b> injunctions last until a specified time or further order and are regulated by the Code of Civil Procedure (Order XXXIX); a <b>perpetual</b> injunction is granted by the decree at the end of the hearing.</td></tr>
<tr><td>54</td><td>When a perpetual injunction may be granted: to prevent breach of an obligation in the plaintiff's favour.</td></tr>
<tr><td>55</td><td><b>Mandatory</b> injunction: the court orders an act to be done, for example removal of a wall built in breach of an obligation.</td></tr>
<tr><td>56</td><td>When an injunction is refused: for example to stay proceedings in a court not subordinate to the court granting it, to prevent breach of a contract that could not be specifically enforced, or where the plaintiff has an equally efficacious remedy.</td></tr>
<tr><td>57</td><td>A <b>negative agreement</b> (not to do something) may be enforced by injunction even where the positive part cannot be enforced.</td></tr></tbody></table></div>
<div class="sumbox"><p><b>Quick memory line:</b> 8 immovable, 9 six-month possession suit, 10 movable, 12 specific performance, 21 not enforceable, 22 discretion, 31 rectification, 35 rescission, 39 cancellation, 42 declaration, 52–57 injunctions.</p></div>
"""
SRA_QS = [
    Q('The Specific Relief Act, 1877 was enacted as:', 'Act I of 1877', 'Act V of 1908', 'Act IX of 1872', 'Act XLV of 1860', SRA,
      'It is Act I of 1877; Act V of 1908 is the Code of Civil Procedure, Act IX of 1872 the Contract Act and Act XLV of 1860 the Penal Code.'),
    Q('Preventive relief under the Specific Relief Act is granted by way of:', 'Injunction', 'Damages', 'Fine', 'Arrest', f'{SRA}, s. 52',
      'Part III (sections 52–57) deals with preventive relief, which the court grants by temporary or perpetual injunction.'),
    Q('A suit under section 9 of the Specific Relief Act for recovery of possession must be filed within:', 'Six months of dispossession', 'Three years of dispossession', 'Twelve years of dispossession', 'Thirty days of dispossession', f'{SRA}, s. 9',
      'Section 9 gives a quick remedy to a person dispossessed without consent and not in due course of law; it must be used within six months, and title need not be proved.'),
    Q('In a suit under section 9 of the Specific Relief Act, the plaintiff must prove:', 'Previous possession and dispossession without consent, not in due course of law', 'Ownership of the property', 'Payment of stamp duty', 'Registration of the sale deed', f'{SRA}, s. 9',
      'Section 9 protects possession, not title: the question is only whether the plaintiff was in possession and was dispossessed unlawfully within six months.'),
    Q('No suit under section 9 of the Specific Relief Act can be brought against:', 'The Federal or a Provincial Government', 'A private trespasser', 'A tenant who stayed on', 'A company', f'{SRA}, s. 9',
      'Section 9 itself bars such a summary suit against the Federal or a Provincial Government; a regular suit remains available.'),
    Q('Against an order or decree passed in a suit under section 9 of the Specific Relief Act:', 'No appeal or review lies, but a suit on title may be filed', 'A second appeal lies to the High Court', 'Only an appeal to the Supreme Court lies', 'A fresh section 9 suit may be filed', f'{SRA}, s. 9',
      'The section makes the order final for summary possession; the person who loses may still file a regular suit to establish title. A revision may be heard by the High Court.'),
    Q('Recovery of specific movable property is dealt with in:', 'Sections 10 and 11', 'Section 9', 'Section 42', 'Section 55', f'{SRA}, ss. 10–11',
      'Section 10 lets a person entitled to possession of specific movable property recover it; section 11 covers a holder who is an agent or trustee or where money would not be adequate.'),
    Q('Under section 12 of the Specific Relief Act, the court presumes, unless the contrary is proved, that breach of a contract to transfer immovable property:', 'Cannot be adequately relieved by money compensation', 'Can always be relieved by money', 'Is a criminal offence', 'Ends the contract automatically', f'{SRA}, s. 12, Explanation',
      'Each piece of land is treated as unique, so the Explanation to section 12 presumes that money is not an adequate remedy and specific performance may be ordered.'),
    Q('The grant of specific performance under section 22 of the Specific Relief Act is:', 'Discretionary, guided by judicial principles', 'Compulsory in every case', 'Barred for contracts of sale', 'Decided by the police', f'{SRA}, s. 22',
      'The court is not bound to grant specific performance merely because it is lawful to do so, but its discretion must be sound and reasonable.'),
    Q('Which contract cannot be specifically enforced under section 21 of the Specific Relief Act?', 'A contract for which money compensation is an adequate relief', 'A contract to sell a house', 'A contract to sell a unique painting', 'A contract to transfer agricultural land', f'{SRA}, s. 21',
      'Section 21 lists contracts not specifically enforceable: where money is adequate, contracts with minute details, revocable contracts and those needing personal skill or long supervision.'),
    Q('A contract for personal service, such as a singer\'s contract to perform, is generally:', 'Not specifically enforceable, but a negative term may be enforced by injunction', 'Always specifically enforceable', 'Void from the start', 'Enforced through the police', f'{SRA}, ss. 21 and 57',
      'Courts will not force a person to perform personal services; section 57 still allows an injunction to enforce a negative promise, such as not to sing for a rival.'),
    Q('Correction of an instrument that, through fraud or mutual mistake, does not express the real intention of the parties is called:', 'Rectification', 'Rescission', 'Cancellation', 'Declaration', f'{SRA}, s. 31',
      'Section 31 allows rectification so that the document says what the parties actually agreed.'),
    Q('Rescission of a contract under the Specific Relief Act means:', 'Setting the contract aside so the parties are freed from it', 'Correcting the words of the contract', 'Ordering the contract to be performed', 'Registering the contract', f'{SRA}, s. 35',
      'Section 35 lets a party sue to have a contract rescinded, for example where it is voidable at his option.'),
    Q('Cancellation of a void or voidable written instrument that may cause serious injury is provided by:', 'Section 39', 'Section 9', 'Section 12', 'Section 54', f'{SRA}, s. 39',
      'Under section 39 the court may adjudge the instrument void or voidable and order it to be delivered up and cancelled.'),
    Q('A declaratory decree about a person\'s legal character or right to property is given under:', 'Section 42', 'Section 31', 'Section 55', 'Section 8', f'{SRA}, s. 42',
      'Section 42 lets a person entitled to a legal character or right to property sue for a declaration of that right.'),
    Q('Under the proviso to section 42 of the Specific Relief Act, a court will not make a mere declaration when:', 'The plaintiff could seek further relief, such as possession, but omits to do so', 'The defendant is a woman', 'The property is in a city', 'The plaintiff is a minor', f'{SRA}, s. 42, proviso',
      'If the plaintiff is out of possession, for example, he must also ask for possession; a bare declaration is then refused.'),
    Q('Temporary injunctions are regulated by:', 'The Code of Civil Procedure', 'The Penal Code', 'The Qanun-e-Shahadat Order', 'The Limitation Act', f'{SRA}, s. 53',
      'Section 53 says temporary injunctions are regulated by the Code of Civil Procedure, under Order XXXIX, rules 1 and 2.'),
    Q('A perpetual injunction is granted:', 'By the decree made at the hearing and on the merits of the suit', 'By the police on a complaint', 'Only for thirty days', 'Before the defendant is served', f'{SRA}, s. 53',
      'A perpetual injunction permanently restrains the defendant and can only be granted by the final decree after the case is heard.'),
    Q('An injunction ordering a person to do an act, such as pulling down a wall built in breach of an obligation, is a:', 'Mandatory injunction', 'Temporary injunction', 'Prohibitory injunction', 'Declaratory decree', f'{SRA}, s. 55',
      'Section 55 allows the court to compel the performance of the acts needed to prevent or undo a breach.'),
    Q('Under section 56 of the Specific Relief Act, an injunction cannot be granted:', 'Where an equally efficacious relief can be obtained by another usual mode', 'To protect property', 'To stop a nuisance', 'To restrain a trespass', f'{SRA}, s. 56',
      'Section 56 lists cases where an injunction is refused, including where another remedy is equally effective and to stop proceedings in a superior court.'),
    Q('Enforcing a negative agreement by injunction where the positive part cannot be enforced is provided in:', 'Section 57', 'Section 21', 'Section 42', 'Section 9', f'{SRA}, s. 57',
      'Section 57 reflects the rule in Lumley v Wagner: the court may restrain a breach of a promise not to do something.'),
    Q('A purchaser of land who paid in good faith without notice of an earlier contract of sale is protected under:', 'Section 27(b)', 'Section 9', 'Section 55', 'Section 39', f'{SRA}, s. 27',
      'Specific performance runs against later transferees, but section 27(b) excepts a bona fide transferee for value without notice of the original contract.'),
]

# =====================================================================================================
SCR_NOTES = """
<p>The <b>Supreme Court Rules, 2025</b> govern how cases are filed and run in the Supreme Court of Pakistan. They are named in the
Judicial Assistant syllabus because Judicial Assistants handle petitions, objections, paper books and copies under them every day.</p>
<h2>1. Basic facts</h2>
<div class="scroll"><table><thead><tr><th>Point</th><th>Fact</th></tr></thead><tbody>
<tr><td>Made under</td><td>Article 191 of the Constitution (the Supreme Court may make rules regulating its practice and procedure)</td></tr>
<tr><td>Replaced</td><td>The Supreme Court Rules, 1980, after 45 years</td></tr>
<tr><td>In force from</td><td>6 August 2025 (gazette notification); the Court announced them publicly on 14 August 2025</td></tr>
<tr><td>Prepared by</td><td>A committee of four judges formed by Chief Justice Yahya Afridi: Justices Shahid Waheed, Irfan Saadat Khan, Naeem Akhter Afghan and Aqeel Ahmed Abbasi; approved by the Full Court after consulting the Pakistan Bar Council and bar associations</td></tr>
<tr><td>Structure</td><td>Seven parts, 38 Orders and six Schedules; about 280 provisions amended and 60 new ones added</td></tr>
<tr><td>Difficulties</td><td>Under Order I, rule 1(4), the Chief Justice may make an order to remove a difficulty, on a committee's recommendation</td></tr>
<tr><td>Pending cases</td><td>Proceedings pending when the Rules began continue under the old rules</td></tr></tbody></table></div>
<h2>2. Digital court</h2>
<ul><li>Petitions and paper books are filed electronically; notices, orders and certified copies may be issued digitally.</li>
<li>Hearings by video link are allowed.</li>
<li>The Registrar ensures that documents follow the formats in the Sixth Schedule.</li>
<li>Parties may inspect or obtain records online or in person.</li></ul>
<h2>3. Time limits</h2>
<div class="scroll"><table><thead><tr><th>Matter</th><th>Time</th></tr></thead><tbody>
<tr><td>Criminal appeals, criminal petitions for leave to appeal, direct civil appeals</td><td>60 days (30 under the 1980 Rules)</td></tr>
<tr><td>Appeal against the Registrar's objection</td><td>14 days</td></tr>
<tr><td>Review petition</td><td>30 days from the judgment or order, with a certified copy, notice to the other side at once; only one review per judgment</td></tr>
<tr><td>Security for costs in civil matters</td><td>Within 30 days, or leave to appeal stands rescinded unless the Court orders otherwise</td></tr>
<tr><td>Urgent applications</td><td>Listed within 14 days or earlier</td></tr></tbody></table></div>
<h2>4. Fees and costs</h2>
<ul><li>Civil petitions for leave to appeal, civil appeals and constitutional petitions: Rs 2,500 court fee; civil review Rs 1,250; intra-court appeal Rs 5,000; security Rs 50,000; power of attorney, concise statement or affidavit Rs 500; other applications Rs 100.</li>
<li>Criminal petitions, jail petitions and habeas corpus petitions carry no court fee.</li>
<li>A frivolous or vexatious review can bring costs of up to Rs 25,000.</li>
<li>Fees, costs and allowances are to be reviewed every three years.</li></ul>
<h2>5. Advocates</h2>
<ul><li>The written test for advocates-on-record has been abolished; an advocate with five years' standing may apply directly.</li>
<li>Order IV deals with senior advocates and advocates-on-record, including their dress (a sherwani or short black coat is allowed).</li>
<li>Order XXVIII deals with review in civil proceedings; Order XXIX with contempt of court.</li></ul>
<p class="note">Figures from the Court's announcement and press reports of August 2025 (checked 14 December 2026). Read the Rules on the Supreme Court's website (supremecourt.gov.pk) before the test.</p>
"""
SCR_QS = [
    Q('The Supreme Court Rules, 2025 were made under which Article of the Constitution?', 'Article 191', 'Article 184', 'Article 185', 'Article 199', SCR,
      'Article 191 lets the Supreme Court make rules regulating its practice and procedure, subject to the Constitution and law; Article 184 is original jurisdiction and 199 High Court writs.'),
    Q('The Supreme Court Rules, 2025 replaced the Supreme Court Rules of:', '1980', '1956', '1973', '2010', SCR,
      'They replaced the 1980 Rules, which had governed the Court\'s procedure for 45 years.'),
    Q('The Supreme Court Rules, 2025 came into force from:', '6 August 2025', '1 January 2025', '14 August 2024', '23 March 2025', SCR,
      'The gazette notification gave effect from 6 August 2025; the Court announced the Rules publicly on 14 August 2025.'),
    Q('The committee that drafted the Supreme Court Rules, 2025 was formed by Chief Justice:', 'Yahya Afridi', 'Qazi Faez Isa', 'Umar Ata Bandial', 'Gulzar Ahmed', SCR,
      'Chief Justice Yahya Afridi formed a four-judge committee (Justices Shahid Waheed, Irfan Saadat Khan, Naeem Akhter Afghan and Aqeel Ahmed Abbasi).'),
    Q('The Supreme Court Rules, 2025 consist of:', 'Seven parts, 38 Orders and six Schedules', 'Three parts and 12 Orders', 'Ten parts and 100 Orders', 'One part and six Orders', SCR,
      'The Court described the Rules as seven parts, thirty-eight Orders and six Schedules, with about 280 provisions amended and 60 added.'),
    Q('Under the Supreme Court Rules, 2025, the time for filing a criminal appeal or a direct civil appeal is:', '60 days', '30 days', '90 days', '14 days', SCR,
      'The 2025 Rules extended this period from 30 to 60 days.'),
    Q('Under the Supreme Court Rules, 2025, a review petition must be filed within:', '30 days of the judgment or order', '60 days', '7 days', '90 days', SCR,
      'It must be filed in the Registry within thirty days, with a certified copy of the judgment, and the other side must be told at once.'),
    Q('How many review petitions are allowed against one judgment under the Supreme Court Rules, 2025?', 'Only one', 'Two', 'Three', 'Any number', SCR,
      'Only one review is allowed per judgment; it may be filed personally or through other counsel, and frivolous reviews may attract costs.'),
    Q('An appeal against an objection raised by the Registrar\'s office must be filed within:', '14 days', '30 days', '60 days', '7 days', SCR,
      'The 2025 Rules fix 14 days for challenging the office\'s objections to a filing.'),
    Q('Under the Supreme Court Rules, 2025, petitions and paper books are to be filed:', 'Electronically, with scanned copies', 'Only by post', 'Only by hand in Islamabad', 'Only through the High Court', SCR,
      'The Rules move the Court to digital filing; notices, orders and certified copies may also be issued in digital form.'),
    Q('Which hearing method is expressly allowed by the Supreme Court Rules, 2025?', 'Hearing by video link', 'Hearing by letter only', 'Hearing by telephone text', 'Hearing without notice to either side', SCR,
      'Video-link hearings are permitted, so parties and counsel at branch registries need not travel to Islamabad.'),
    Q('The court fee for a civil petition for leave to appeal, a civil appeal or a constitutional petition under the 2025 Rules is:', 'Rs 2,500', 'Rs 100', 'Rs 50,000', 'Rs 25,000', SCR,
      'The new fee chart fixes Rs 2,500 for these; civil review is Rs 1,250, intra-court appeal Rs 5,000 and security Rs 50,000.'),
    Q('Which petitions carry no court fee under the Supreme Court Rules, 2025?', 'Jail petitions and habeas corpus petitions', 'Civil appeals', 'Intra-court appeals', 'Civil review petitions', SCR,
      'Criminal petitions, jail petitions and habeas corpus petitions stay free of court fee (copy charges apart).'),
    Q('A frivolous or vexatious review petition under the 2025 Rules can attract costs of up to:', 'Rs 25,000', 'Rs 500', 'Rs 1 million', 'Rs 100', SCR,
      'The Rules allow costs of up to Rs 25,000 against the party or counsel for a frivolous or vexatious review, and the review security was raised.'),
    Q('Under the Supreme Court Rules, 2025, registration as an advocate-on-record:', 'No longer needs a written test; an advocate with five years\' standing may apply', 'Needs a written test every year', 'Is abolished', 'Is only for senior advocates', SCR,
      'The written test for advocates-on-record was abolished; advocates with five years\' standing can apply directly.'),
    Q('In civil matters, if security for costs is not deposited within 30 days under the 2025 Rules:', 'Leave to appeal stands rescinded unless the Court orders otherwise', 'The appeal is decided in favour of the appellant', 'The fee is doubled', 'Nothing happens', SCR,
      'The Rules make the deposit of security a condition of proceeding with the appeal.'),
    Q('Under the Supreme Court Rules, 2025, court fees, costs and allowances are to be reviewed every:', 'Three years', 'Year', 'Ten years', 'Twenty-five years', SCR,
      'Regular review every three years is meant to avoid the decades-long gap that followed the 1980 Rules.'),
    Q('Proceedings already pending when the Supreme Court Rules, 2025 came into force:', 'Continue and are disposed of under the old rules', 'Abate automatically', 'Must be filed again', 'Go to the High Court', SCR,
      'The saving clause keeps pending applications, petitions, appeals, references and reviews under the 1980 Rules.'),
    Q('Under the 2025 Rules, who ensures that documents follow the formats in the Sixth Schedule?', 'The Registrar', 'The Attorney-General', 'The Pakistan Bar Council', 'The Law Minister', SCR,
      'The Registrar heads the Court\'s office and is authorised to check filings against the prescribed formats.'),
    Q('Review of the Supreme Court\'s judgments in civil proceedings is dealt with in which Order of the 2025 Rules?', 'Order XXVIII', 'Order I', 'Order IV', 'Order XXIX', SCR,
      'Order XXVIII covers review in civil proceedings; Order XXIX covers contempt of court and Order IV advocates.'),
]

# =====================================================================================================
MGT_NOTES = """
<p>The field-related part of the Protocol Assistant and Junior Protocol Assistant tests (30 marks each) asks about the
fundamentals of management, the core pillars of protocol administration, professional ethics, negotiation skills, business
communication, conflict management and public relations. The Caretaker test (40 marks) adds management and professional ethics
to record keeping and inventory. Protocol itself is in the <i>Protocol and Business Communication</i> notes; this chapter covers the rest.</p>
<h2>1. Fundamentals of management</h2>
<p>Management is getting work done through people and resources to reach goals efficiently (without waste) and effectively (doing the right thing). Henri Fayol named the classic functions:</p>
<div class="scroll"><table><thead><tr><th>Function</th><th>Meaning</th><th>Office example</th></tr></thead><tbody>
<tr><td>Planning</td><td>Deciding in advance what to do, how and when</td><td>A programme for a foreign delegation's visit</td></tr>
<tr><td>Organising</td><td>Arranging people, tasks and resources</td><td>Assigning cars, rooms and liaison officers</td></tr>
<tr><td>Staffing</td><td>Filling posts with suitable people</td><td>Choosing who receives guests at the airport</td></tr>
<tr><td>Directing (leading)</td><td>Guiding and motivating staff</td><td>Briefing the team before the event</td></tr>
<tr><td>Controlling</td><td>Checking results against the plan and correcting</td><td>Reviewing what went wrong and fixing it next time</td></tr></tbody></table></div>
<ul><li>Fayol's 14 principles include <b>unity of command</b> (one boss for each employee), <b>division of work</b>, <b>scalar chain</b> (the line of authority from top to bottom), discipline and order.</li>
<li><b>Span of control</b>: the number of people one supervisor manages directly.</li>
<li><b>Delegation</b>: passing authority to a subordinate; responsibility for the result stays with the one who delegates.</li>
<li><b>Maslow's hierarchy</b>: physiological, safety, social, esteem, self-actualisation needs. <b>Herzberg</b>: hygiene factors (pay, conditions) prevent dissatisfaction; motivators (recognition, achievement) motivate.</li>
<li><b>SWOT</b>: strengths, weaknesses, opportunities, threats. <b>SMART</b> goals: specific, measurable, achievable, relevant, time-bound.</li></ul>
<h2>2. Core pillars of protocol administration</h2>
<ul><li><b>Precedence</b>: who ranks above whom (the Warrant of Precedence), which decides seating, order of arrival and speaking.</li>
<li><b>Courtesy and hospitality</b>: receiving, seeing off and looking after guests.</li>
<li><b>Planning and coordination</b> with security, transport, the venue and media.</li>
<li><b>Confidentiality and discretion</b> about movements and programmes.</li>
<li><b>Correct forms of address and dress</b>, flags and national symbols used correctly.</li></ul>
<h2>3. Professional ethics</h2>
<ul><li>Integrity, honesty, impartiality, accountability, confidentiality, courtesy and respect for the rule of law.</li>
<li><b>Conflict of interest</b>: when a private interest could affect official duty; declare it and stay away from the decision.</li>
<li>Gifts: government servants are bound by the Government Servants (Conduct) Rules, 1964, which restrict accepting gifts.</li>
<li>Do not use official position, information or property for private benefit.</li></ul>
<h2>4. Negotiation</h2>
<ul><li><b>BATNA</b>: Best Alternative To a Negotiated Agreement, the fallback if talks fail. Knowing it gives strength.</li>
<li><b>Distributive</b> (win-lose, fixed pie) and <b>integrative</b> (win-win, expanding the pie) negotiation.</li>
<li>Good practice: prepare, listen actively, separate people from the problem, focus on interests rather than positions (Fisher and Ury, <i>Getting to Yes</i>).</li></ul>
<h2>5. Conflict management</h2>
<p>The Thomas-Kilmann model gives five styles:</p>
<div class="scroll"><table><thead><tr><th>Style</th><th>Assertive / cooperative</th><th>Result</th></tr></thead><tbody>
<tr><td>Competing</td><td>High / low</td><td>I win, you lose</td></tr><tr><td>Accommodating</td><td>Low / high</td><td>You win, I give way</td></tr>
<tr><td>Avoiding</td><td>Low / low</td><td>The issue is put off</td></tr><tr><td>Compromising</td><td>Medium / medium</td><td>Each gives something</td></tr>
<tr><td>Collaborating</td><td>High / high</td><td>Win-win, both needs met</td></tr></tbody></table></div>
<h2>6. Public relations and communication</h2>
<ul><li>Public relations is the planned effort to build and keep goodwill and understanding between an organisation and its public.</li>
<li>Tools: press releases, press briefings, websites and social media, events, a spokesperson.</li>
<li>The 7 Cs of business communication: clear, concise, concrete, correct, coherent, complete, courteous.</li>
<li>Communication can be downward (boss to staff), upward (staff to boss), horizontal (between equals) and the informal "grapevine".</li>
<li>In a crisis: respond quickly, tell the truth, speak with one voice, show concern.</li></ul>
"""
MGT_QS = [
    Q('Planning, organising, commanding, coordinating and controlling were named as the functions of management by:', 'Henri Fayol', 'F. W. Taylor', 'Abraham Maslow', 'Peter Drucker', '',
      'Henri Fayol, a French mining engineer, set out these functions and his 14 principles in 1916; Taylor is the father of scientific management.'),
    Q('Comparing actual results with the plan and correcting the difference is the management function of:', 'Controlling', 'Planning', 'Staffing', 'Organising', '',
      'Controlling closes the cycle: set standards, measure performance, compare and take corrective action.'),
    Q('"Each employee should receive orders from one superior only" is the principle of:', 'Unity of command', 'Division of work', 'Esprit de corps', 'Centralisation', '',
      'Fayol\'s unity of command avoids confusion and conflicting orders; unity of direction means one plan for one objective.'),
    Q('The number of subordinates a manager supervises directly is called:', 'Span of control', 'Scalar chain', 'Chain of custody', 'Line of credit', '',
      'A narrow span means few subordinates and closer supervision; a wide span means more people and more delegation.'),
    Q('When a manager delegates a task to a subordinate:', 'Authority passes, but final responsibility stays with the manager', 'Both authority and responsibility pass completely', 'Nothing passes', 'The subordinate becomes the manager', '',
      'Authority can be delegated but accountability cannot be shifted entirely; the manager still answers for the result.'),
    Q('In Maslow\'s hierarchy of needs, the highest level is:', 'Self-actualisation', 'Safety', 'Physiological needs', 'Social needs', '',
      'Maslow (1943) ranked needs as physiological, safety, love/belonging, esteem and, at the top, self-actualisation.'),
    Q('According to Herzberg, salary and working conditions are:', 'Hygiene factors', 'Motivators', 'Self-actualisation needs', 'Negotiation tactics', '',
      'Herzberg\'s two-factor theory says hygiene factors only prevent dissatisfaction; recognition, achievement and growth are motivators.'),
    Q('In SMART goals, the letter M stands for:', 'Measurable', 'Mandatory', 'Moral', 'Monthly', '',
      'SMART: specific, measurable, achievable, relevant and time-bound; a measurable goal lets you check progress.'),
    Q('In a SWOT analysis, threats are:', 'External factors that could harm the organisation', 'Internal weaknesses', 'Internal strengths', 'Staff salaries', '',
      'Strengths and weaknesses are internal; opportunities and threats come from outside the organisation.'),
    Q('The order in which officials rank for seating and ceremonies is fixed by the:', 'Warrant of Precedence', 'Rules of Business', 'Budget', 'Census', '',
      'Precedence is a core pillar of protocol; Pakistan\'s Warrant of Precedence decides who ranks above whom at official functions.'),
    Q('A government officer who has a private interest in a decision he must make should:', 'Declare the interest and stay away from the decision', 'Decide quickly before anyone notices', 'Ask a relative to decide', 'Hide the file', '',
      'This is the conflict-of-interest rule of professional ethics: disclosure and recusal protect fairness and trust.'),
    Q('Acceptance of gifts by federal government servants is regulated by the:', 'Government Servants (Conduct) Rules, 1964', 'Specific Relief Act, 1877', 'Limitation Act, 1908', 'Contract Act, 1872', '',
      'The Conduct Rules, 1964 restrict gifts and require reporting; costly gifts go to the Toshakhana under its rules.'),
    Q('Keeping official information private unless one is authorised to share it is the ethical value of:', 'Confidentiality', 'Flexibility', 'Seniority', 'Publicity', '',
      'Protocol staff handle VIP movements and programmes, so confidentiality is a basic duty and a security need.'),
    Q('In negotiation, BATNA stands for:', 'Best Alternative To a Negotiated Agreement', 'Basic Agreement To Negotiate Anytime', 'Business And Trade Negotiation Act', 'Best Answer To Negative Arguments', '',
      'The term comes from Fisher and Ury\'s Getting to Yes (1981); a strong BATNA means you need not accept a poor deal.'),
    Q('Negotiation in which both sides try to expand the benefits so that each gains is called:', 'Integrative (win-win) negotiation', 'Distributive negotiation', 'Positional bargaining', 'Avoidance', '',
      'Distributive negotiation divides a fixed pie (win-lose); integrative negotiation looks for options that meet both sides\' interests.'),
    Q('"Focus on interests, not positions" is advice from the book:', 'Getting to Yes', 'The Wealth of Nations', 'The Prince', 'Leviathan', '',
      'Roger Fisher and William Ury of the Harvard Negotiation Project wrote Getting to Yes (1981), the basis of principled negotiation.'),
    Q('In the Thomas-Kilmann model, the conflict style that is high in both assertiveness and cooperativeness is:', 'Collaborating', 'Avoiding', 'Accommodating', 'Competing', '',
      'Collaborating seeks a solution that fully meets both sides\' needs; avoiding is low on both, competing high only on assertiveness.'),
    Q('Giving way to the other side to keep the relationship, at the cost of one\'s own concern, is the conflict style of:', 'Accommodating', 'Competing', 'Collaborating', 'Compromising', '',
      'Accommodating is low in assertiveness and high in cooperativeness; it suits issues that matter more to the other person.'),
    Q('When each side gives up something to reach a quick, acceptable middle position, the style is:', 'Compromising', 'Avoiding', 'Competing', 'Collaborating', '',
      'Compromising sits in the middle of the model: partly assertive and partly cooperative.'),
    Q('Public relations is best described as:', 'A planned effort to build goodwill and mutual understanding with the public', 'Paid advertising only', 'Selling goods door to door', 'Internal audit', '',
      'PR manages an organisation\'s reputation through information and two-way communication, not just paid adverts.'),
    Q('An official written statement given to the media to announce news is a:', 'Press release', 'Memorandum of understanding', 'Charge sheet', 'Stock register', '',
      'A press release gives the organisation\'s message in its own words; the Supreme Court issues them through its public relations office.'),
    Q('Communication from a manager to the staff is called:', 'Downward communication', 'Upward communication', 'Horizontal communication', 'Grapevine', '',
      'Orders and instructions flow downward; reports and suggestions flow upward; communication between equals is horizontal.'),
    Q('The informal channel through which rumours spread in an office is known as the:', 'Grapevine', 'Scalar chain', 'Formal channel', 'Hierarchy', '',
      'The grapevine is fast but often inaccurate; managers counter it with timely, clear official information.'),
    Q('Which is one of the 7 Cs of effective business communication?', 'Concise', 'Complicated', 'Casual', 'Confusing', '',
      'The 7 Cs are clear, concise, concrete, correct, coherent, complete and courteous.'),
    Q('In a public crisis, the best public-relations response is to:', 'Respond quickly and truthfully, speaking with one voice', 'Stay silent until people forget', 'Blame the media', 'Give different answers to different reporters', '',
      'Speed, honesty, a single spokesperson and visible concern protect trust; silence lets rumours take over.'),
    Q('Listening carefully, asking questions and restating what the other person said is called:', 'Active listening', 'Passive aggression', 'Lobbying', 'Delegation', '',
      'Active listening shows respect and helps uncover interests, which makes negotiation and conflict resolution easier.'),
]

# =====================================================================================================
REC_NOTES = """
<p>The Caretaker's field-related part carries 40 of the 100 marks: <b>record keeping and office filing, inventory management,
fundamentals of management and professional ethics</b>. Management and ethics are in the <i>Management, Ethics, Negotiation and
Public Relations</i> notes; filing in detail is in the <i>Office Procedure</i> notes. This chapter covers records and stores.</p>
<h2>1. Records and filing</h2>
<ul><li>A <b>record</b> is any paper or electronic document kept as evidence of what was done. Good records are complete, accurate, dated, signed and easy to find.</li>
<li>Filing systems: <b>alphabetical</b> (by name), <b>numerical</b> (by number), <b>chronological</b> (by date), <b>subject-wise</b> and <b>geographical</b> (by place).</li>
<li>Every file has a number, a subject and a register entry; a <b>file movement register</b> shows who has it.</li>
<li>Under the Secretariat Instructions (Edition 2021), records are classified for retention: <b>A</b> permanently, <b>B</b> 10 years or more, <b>C</b> 3 to 9 years, <b>D</b> less than 3 years (details in the Office Procedure notes).</li>
<li>Classified papers are kept under lock; the classification levels are Top Secret, Secret, Confidential and Restricted.</li>
<li>Keep records safe from damp, fire, insects and rats: steel almirahs, fire extinguishers, regular pest control. Scan important records as a backup.</li></ul>
<h2>2. Registers a caretaker keeps</h2>
<div class="scroll"><table><thead><tr><th>Register</th><th>What it records</th></tr></thead><tbody>
<tr><td>Stock register</td><td>Receipt, issue and balance of each item</td></tr>
<tr><td>Dead stock (fixed asset) register</td><td>Furniture, equipment and other items that last for years</td></tr>
<tr><td>Consumable register</td><td>Items used up: stationery, cleaning material, bulbs</td></tr>
<tr><td>Issue register / indent</td><td>Who asked for an item, how many, signed on receipt</td></tr>
<tr><td>Log book</td><td>Use of vehicles or generators: date, hours, fuel</td></tr>
<tr><td>Complaint / maintenance register</td><td>Faults reported and when they were repaired</td></tr>
<tr><td>Visitors' register</td><td>Name, purpose, time in and out</td></tr></tbody></table></div>
<h2>3. Inventory management</h2>
<ul><li>Inventory is the stock of goods kept for use. The aim is to have enough, but not too much.</li>
<li><b>Reorder level</b>: the stock level at which a new order is placed so that supplies arrive before stock runs out.</li>
<li><b>Lead time</b>: the time between placing an order and receiving it. <b>Buffer (safety) stock</b>: extra stock kept for delays or sudden demand.</li>
<li><b>FIFO</b> (first in, first out): issue older stock first, so that nothing expires on the shelf.</li>
<li><b>ABC analysis</b>: A items are few but of high value (control closely), C items many but of low value.</li>
<li><b>Physical verification</b>: counting stock and checking it against the register at least once a year; shortages and surpluses are reported.</li>
<li><b>Condemnation and disposal</b>: unserviceable items are examined by a committee, written off and disposed of by auction under the rules.</li>
<li><b>Stores</b> receive goods against a delivery challan, inspect them, enter them in the stock register and issue them only against a signed requisition.</li></ul>
<div class="sumbox"><p><b>Memory line:</b> receive, inspect, enter, store, issue against signature, verify every year, condemn and dispose by committee.</p></div>
"""
REC_QS = [
    Q('Arranging files by the names of persons or organisations is called:', 'Alphabetical filing', 'Numerical filing', 'Chronological filing', 'Geographical filing', '',
      'Alphabetical filing follows A to Z order of names; numerical uses numbers and chronological uses dates.'),
    Q('Arranging papers in order of their dates is called:', 'Chronological filing', 'Alphabetical filing', 'Subject filing', 'Geographical filing', '',
      'Chronological order keeps the latest or earliest paper first, which suits correspondence and daily records.'),
    Q('A register that shows who has a file at any time is the:', 'File movement register', 'Stock register', 'Log book', 'Visitors\' register', '',
      'Recording every movement of a file stops files going missing and fixes responsibility.'),
    Q('Which is the highest security classification of official documents?', 'Top Secret', 'Restricted', 'Confidential', 'Secret', '',
      'The order from highest is Top Secret, Secret, Confidential and Restricted.'),
    Q('The best way to protect important paper records from loss in a fire is to:', 'Keep scanned copies stored safely elsewhere', 'Keep them near the heater', 'Store them on the floor', 'Keep only one copy', '',
      'A digital backup kept in another place survives fire, flood or theft of the originals; steel almirahs and extinguishers also help.'),
    Q('A register recording the receipt, issue and balance of each item in store is the:', 'Stock register', 'Attendance register', 'Visitors\' register', 'Dispatch register', '',
      'The stock register shows at any time how many of each item have come in, gone out and remain.'),
    Q('Furniture and equipment that last for many years are entered in the:', 'Dead stock (fixed asset) register', 'Consumable register', 'Petty cash book', 'Visitors\' register', '',
      'Dead stock means durable articles; consumables such as stationery and cleaning material go in a separate register.'),
    Q('Stationery, soap and light bulbs are examples of:', 'Consumable items', 'Fixed assets', 'Dead stock', 'Immovable property', '',
      'Consumables are used up in a short time and are issued against requisition from the consumable register.'),
    Q('Items should be issued from the store only against:', 'A signed requisition (indent)', 'A verbal request from anyone', 'A phone call from a stranger', 'Nothing at all', '',
      'A signed indent is the proof of who received what; without it the storekeeper cannot account for the stock.'),
    Q('The record of a vehicle\'s or generator\'s daily use, hours and fuel is the:', 'Log book', 'Stock register', 'Cash book', 'Muster roll', '',
      'Log books control fuel use and show when servicing is due.'),
    Q('The stock level at which a fresh order should be placed is the:', 'Reorder level', 'Maximum level', 'Dead stock', 'Break-even point', '',
      'Reorder level = usage during the lead time + safety stock, so supplies arrive before the store runs out.'),
    Q('The time between placing an order and receiving the goods is called:', 'Lead time', 'Shelf life', 'Idle time', 'Overtime', '',
      'A longer lead time needs a higher reorder level to avoid running out.'),
    Q('Extra stock kept to meet delays in supply or sudden demand is called:', 'Buffer (safety) stock', 'Dead stock', 'Surplus stock to be sold', 'Obsolete stock', '',
      'Safety stock protects against uncertainty; too much of it ties up money and space.'),
    Q('Issuing older stock before newer stock is the method called:', 'FIFO (first in, first out)', 'LIFO (last in, first out)', 'ABC analysis', 'Just in time', '',
      'FIFO stops items such as medicines, cleaning chemicals or food from expiring on the shelf.'),
    Q('In ABC analysis of inventory, "A" items are:', 'Few in number but high in value, needing close control', 'Many in number and low in value', 'Items to be thrown away', 'Items not used', '',
      'ABC analysis directs the most attention to the small group of items that make up most of the money value.'),
    Q('Counting the actual stock and checking it against the stock register is called:', 'Physical verification', 'Condemnation', 'Indenting', 'Requisition', '',
      'Physical verification, at least once a year, reveals shortages or surpluses, which are reported to the officer in charge.'),
    Q('Unserviceable furniture and equipment are written off after examination by a:', 'Condemnation committee', 'Single clerk', 'Visitor', 'Contractor', '',
      'A committee declares the items unserviceable; they are then struck off the register and disposed of, usually by auction.'),
    Q('When goods arrive at the store, the first step after checking the delivery challan is to:', 'Inspect them and enter them in the stock register', 'Issue them at once to anyone', 'Leave them outside', 'Return the challan unsigned', '',
      'Receive, inspect for quantity and quality, then record: only recorded stock can be accounted for.'),
    Q('Keeping too much stock is wasteful mainly because it:', 'Ties up money and space and risks damage or expiry', 'Always saves money', 'Is required by law', 'Reduces theft', '',
      'Good inventory management keeps enough stock for smooth work without locking up funds or letting items spoil.'),
    Q('A register of complaints about faulty taps, lights or air conditioners helps the caretaker to:', 'Track repairs and when they were done', 'Count visitors', 'Pay salaries', 'Record files', '',
      'A complaint or maintenance register shows what was reported, who fixed it and when, so nothing is forgotten.'),
]

TOPICS2 = [
    {'key': 'sra', 'post': 'ja', 'name': 'Specific Relief Act, 1877', 'notes': SRA_NOTES, 'qs': SRA_QS},
    {'key': 'scr', 'post': 'ja', 'name': 'Supreme Court Rules, 2025', 'notes': SCR_NOTES, 'qs': SCR_QS},
    {'key': 'mgt', 'post': 'protocol', 'name': 'Management, Ethics, Negotiation and Public Relations', 'notes': MGT_NOTES, 'qs': MGT_QS},
    {'key': 'records', 'post': 'caretaker', 'name': 'Record Keeping and Inventory Management', 'notes': REC_NOTES, 'qs': REC_QS},
]
for t in TOPICS2:
    for q in t['qs']: assert len(set(q['o'])) == 4 and q.get('ex'), q
