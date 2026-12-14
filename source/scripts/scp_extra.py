"""Justujuu-written study notes and practice MCQs for the Supreme Court of Pakistan 2026 posts other than Judicial Assistant:
Lower Division Clerk (office procedure), Protocol / Junior Protocol Assistant (protocol, business communication, security,
dealing with district administration and police) and Caretaker (duties, maintenance and safety).

Office procedure follows the Federal Government's Secretariat Instructions, Edition 2021 (PPARC, Establishment Division).
Write each question with the correct option FIRST; options are shuffled with a fixed seed so answers are spread over A-D.
"""
import random, hashlib

def Q(q, right, w1, w2, w3, ref='', ex=''):
    o = [right, w1, w2, w3]
    r = random.Random(int(hashlib.md5(q.encode()).hexdigest()[:8], 16))
    idx = [0, 1, 2, 3]; r.shuffle(idx)
    d = {'q': q, 'o': [o[i] for i in idx], 'a': idx.index(0)}
    if ref: d['ref'] = ref
    if ex: d['ex'] = ex
    return d

SI = 'Secretariat Instructions, Edition 2021'

# =====================================================================================================
OFFICE_NOTES = f"""
<p>Every government office in Pakistan, including the Supreme Court's establishment, handles papers the same basic way: a paper arrives, it is entered (diarised), put on a file, an officer writes a note, a reply is drafted and issued, and the file is finally recorded or destroyed. For the Federal Government these steps are laid down in the <b>{SI}</b>, prepared by the Pakistan Public Administration Research Centre (PPARC), Establishment Division. The Lower Division Clerk's test asks about this "office procedure: filing, correspondence and noting". Learn the words below; they are used every day in any office.</p>

<h2>1. Who does what</h2>
<div class="scroll"><table><thead><tr><th>Staff</th><th>Typical work</th></tr></thead><tbody>
<tr><td><b>Lower Division Clerk (LDC)</b></td><td>Routine work: typing, receipts, despatch, diarising</td></tr>
<tr><td><b>Upper Division Clerk (UDC)</b></td><td>Recording and indexing files, supervising receipt and issue, pay bills, cashier's work</td></tr>
<tr><td><b>Assistant</b></td><td>Diarises receipts in the Section diary, opens and keeps files, puts up notes with the facts and rules, keeps track of pending cases</td></tr>
<tr><td><b>Section Officer</b></td><td>Officer in charge of a Section; examines cases and signs communications within his powers</td></tr>
<tr><td><b>Record Superintendent</b></td><td>Overall charge of the Record Room</td></tr>
<tr><td><b>Daftri</b></td><td>Pastes entries on file covers, stitches files</td></tr>
</tbody></table></div>

<h2>2. Receipts (dak) and the diary</h2>
<ul>
<li><b>Receipt</b>: any paper (letter, application, memo, email print) that comes into the office. Incoming mail is called <b>dak</b>.</li>
<li>The <b>Central Registry</b> receives dak, stamps it with the name of the office and the <b>date of receipt</b>, and sends it to the Section.</li>
<li>In the Section, receipts are entered in the <b>Diary Register</b>; the <b>diary number</b> is written on the receipt. Later the file number on which it is dealt with is entered in the diary too, so any paper can be traced.</li>
<li>Routine papers such as tour programmes and casual leave applications are not diarised.</li>
<li>Top Secret and Secret papers and accountable items (cheques, drafts) are entered in <b>separate registers</b>.</li>
</ul>

<h2>3. Files</h2>
<ul>
<li>A <b>file</b> is a set of papers on one subject inside a file cover, with two parts: <b>notes</b> (the discussion and orders) and <b>correspondence</b> (the receipts and copies of replies).</li>
<li><b>File number</b>: example <b>2-3/60 Admin.</b> means file heading 2, the 3rd file opened under it, in 1960, by the Administration Section. Serial numbers run from 1 January to 31 December each year.</li>
<li>Pages of the correspondence and of the notes are numbered. A paragraph of the notes is cited as, for example, <b>para 19/N</b>; a page of correspondence as a page number.</li>
<li>A paper referred to in a note is marked in the margin (in pencil) and <b>flagged</b> with an alphabetical slip ("Flag A", "Flag B"). Before a file is put up, only the flags actually referred to should remain.</li>
<li>When the main file is away and a paper must be dealt with urgently, a <b>part file</b> is opened and later merged with the main file.</li>
</ul>

<h2>4. Noting</h2>
<p>A <b>note</b> is the written remark on a file that helps an officer decide a case. It is recorded only when a case goes to a higher officer for orders. A good note states:</p>
<ol><li>the facts of the case, briefly;</li><li>the procedure, rules or precedents that apply;</li><li>the relevant figures;</li><li>the points for decision; and</li><li>the suggested action.</li></ol>
<p>Common abbreviations: <b>P.U.C.</b> = paper under consideration; <b>F.R.</b> = fresh receipt; <b>u.o.</b> = un-official (note); <b>d.o.</b> = demi-official (letter). A case ordinarily passes through not more than two tiers below the Secretary. Drafts are typed double-spaced with a wide margin so officers can correct them.</p>

<h2>5. Forms of official communication</h2>
<div class="scroll"><table><thead><tr><th>Form</th><th>When it is used</th></tr></thead><tbody>
<tr><td><b>Letter</b></td><td>Formal correspondence with other governments, offices outside the Secretariat, the public and associations</td></tr>
<tr><td><b>Office memorandum (O.M.)</b></td><td>Correspondence between Ministries and Divisions; written in the third person, with no salutation and no subscription ("Yours faithfully")</td></tr>
<tr><td><b>Demi-official (D.O.) letter</b></td><td>Personal, officer-to-officer, to draw personal attention to a matter or to speed it up; addressed by name ("Dear Mr. ...") and ends "Yours sincerely"</td></tr>
<tr><td><b>Un-official (u.o.) note</b></td><td>Consulting another Ministry or Division quickly, often by sending the file itself</td></tr>
<tr><td><b>Endorsement</b></td><td>Sending a copy of a paper to another office for information or action ("Copy forwarded to ...")</td></tr>
<tr><td><b>Notification</b></td><td>Publishing in the Gazette rules, orders, appointments, promotions, leave and postings of officers</td></tr>
<tr><td><b>Resolution</b></td><td>Announcing important policy decisions, the appointment of committees or commissions; published in the Gazette</td></tr>
<tr><td><b>Press communiqué / press note</b></td><td>Giving information to the press: a communiqué is formal and printed as it is; a press note may be edited or cut by newspapers</td></tr>
<tr><td><b>Office order</b></td><td>Internal instructions within an office, such as distribution of work or grant of leave</td></tr>
<tr><td><b>Telegram, fax, email</b></td><td>Urgent communication; priority is marked on it</td></tr>
</tbody></table></div>

<h2>6. Priority and security labels</h2>
<ul>
<li><b>Immediate</b>: needs instant attention, final disposal within 24 hours; to be used sparingly.</li>
<li><b>Priority</b>: to be disposed of within 3 days.</li>
<li><b>Residence</b>: a file sent to an officer's home after office hours; not sent between 11 p.m. and 7 a.m. except in an emergency.</li>
<li>Telegram priorities run Ordinary, Express, Important, Immediate and Most Immediate; Immediate and Most Immediate telegrams need the authority of a senior officer.</li>
<li>Security grading: <b>Top Secret</b>, <b>Secret</b>, <b>Confidential</b>, handled under the government's security instructions. Labels are removed as soon as they are no longer needed.</li>
</ul>

<h2>7. Reminders and pending cases</h2>
<p>If a reply does not come in reasonable time, the first reminder goes as an un-official note or office memorandum; the second, if needed, as a <b>demi-official letter</b>; after that the matter is taken up at a higher level. Sections keep track of pending cases and report them regularly.</p>

<h2>8. Record, weeding and destruction</h2>
<div class="scroll"><table><thead><tr><th>Category</th><th>Kept for</th></tr></thead><tbody>
<tr><td><b>A</b></td><td>Permanently; sent to the National Archives of Pakistan after five years</td></tr>
<tr><td><b>B</b></td><td>10 years or more</td></tr>
<tr><td><b>C</b></td><td>3 to 9 years</td></tr>
<tr><td><b>D</b></td><td>Less than 3 years</td></tr>
</tbody></table></div>
<p>Category B and C files move from the Section to the Record Room after 3 years. <b>Weeding</b> means removing unnecessary papers from a file after review. No Ministry or Division may destroy a file on its own: destruction of record is the purview of the <b>National Archives of Pakistan</b>.</p>

<h2>9. e-Office</h2>
<p>The Federal Government is moving to <b>e-Office</b>: receipts are scanned and moved electronically (e-Dak), files and notes are kept on the system, and documents carry a built-in <b>digital signature</b>; a document issued through e-Office is treated as signed.</p>

<h2>10. Writing an official letter (letter paper: 10 marks)</h2>
<p>Parts of an official letter, top to bottom: <b>file number</b>, name of the Government/office, place and <b>date</b>, "From" and "To" (designation and address), <b>subject</b> line, <b>salutation</b> ("Sir"/"Madam"), body in numbered paragraphs (first paragraph refers to the earlier letter: "I am directed to refer to your letter No. ... dated ..."), the <b>subscription</b>, signature with the officer's name and designation, and an <b>endorsement</b> listing the copies.</p>
<p class="note">Practice: draft a letter from the Registrar's office to the Deputy Commissioner asking for traffic and security arrangements for a court ceremony; and an application for casual leave to your section officer. Keep sentences short and polite, one point per paragraph.</p>
"""

OFFICE_QS = [
    Q('Which staff member normally does typing, receipt, despatch and diarising in a government office?', 'Lower Division Clerk', 'Section Officer', 'Record Superintendent', 'Daftri', SI),
    Q('Incoming mail received in a government office is commonly called:', 'Dak', 'Despatch', 'Docket', 'Draft'),
    Q('The register in which receipts are entered on arrival in a Section is the:', 'Diary register', 'Stock register', 'Attendance register', 'Cash book', SI),
    Q('Who receives incoming dak, stamps it with the date of receipt and sends it to the Section concerned?', 'Central Registry', 'Record Room', 'Cash Branch', 'Protocol Section', SI),
    Q('Which of these is NOT normally diarised?', 'A casual leave application', 'A letter from another Ministry', 'An application from a member of the public', 'A court notice', SI),
    Q('Top Secret and Secret papers are entered in:', 'Separate registers', 'The ordinary diary register', 'The stock register', 'No register at all', SI),
    Q('In the file number "2-3/60 Admin.", what does "60" show?', 'The year in which the file was opened', 'The number of pages', 'The number of the section officer', 'The serial number of the letter', SI),
    Q('Serial numbers of files run:', 'From 1 January to 31 December each year', 'From 1 July to 30 June', 'Without ever restarting', 'From the date the officer joins', SI),
    Q('The two parts of a file are:', 'Notes and correspondence', 'Draft and despatch', 'Index and appendix', 'Receipt and register'),
    Q('In noting, the abbreviation P.U.C. stands for:', 'Paper under consideration', 'Paper under circulation', 'Previous urgent case', 'Public utility case', SI),
    Q('In noting, the abbreviation F.R. stands for:', 'Fresh receipt', 'Final reply', 'File record', 'Further reference', SI),
    Q('A note on a file is recorded when:', 'A case goes to a higher officer for orders', 'Any paper is received', 'A file is sent to the Record Room', 'A file is destroyed', SI),
    Q('Which of these should a good note contain?', 'Facts, rules, points for decision and suggested action', 'Only the officer\'s personal opinion', 'A copy of the whole file', 'The names of all staff of the Section', SI),
    Q('"Para 19/N" in a file refers to:', 'Paragraph 19 of the notes portion', 'Page 19 of the correspondence', 'The 19th file of the year', 'Notification number 19', SI),
    Q('Papers referred to in a note are marked in the file with alphabetical slips called:', 'Flags', 'Tags', 'Labels', 'Stamps', SI),
    Q('Before a file is put up to an officer, which flags should remain on it?', 'Only those actually referred to in the notes', 'All flags ever used', 'No flags at all', 'Only red flags', SI),
    Q('When the main file is not available and a paper must be dealt with urgently, the Assistant opens a:', 'Part file', 'New register', 'Cash file', 'Record file'),
    Q('Drafts of letters are prepared:', 'Double-spaced with a wide margin', 'Single-spaced without margins', 'Only in handwriting', 'On the back of the receipt', SI),
    Q('A case ordinarily passes through not more than how many tiers, excluding the Secretary?', 'Two', 'Four', 'Six', 'One hundred', SI),
    Q('Correspondence between Ministries and Divisions of the Federal Government is normally by:', 'Office memorandum', 'Press note', 'Notification', 'Resolution', SI),
    Q('An office memorandum is written:', 'In the third person, without salutation or "Yours faithfully"', 'In the first person with "Dear Sir"', 'As a personal letter ending "Yours sincerely"', 'Only for the press', SI),
    Q('A demi-official (D.O.) letter ends with:', 'Yours sincerely', 'Yours faithfully', 'Your obedient servant', 'No ending at all', SI),
    Q('A D.O. letter is used mainly to:', 'Draw an officer\'s personal attention to a matter', 'Publish rules in the Gazette', 'Inform newspapers', 'Grant casual leave', SI),
    Q('Appointments, promotions and postings of officers are published through a:', 'Notification', 'D.O. letter', 'Office order', 'Endorsement', SI),
    Q('Important policy decisions and the appointment of committees are announced through a:', 'Resolution', 'u.o. note', 'Telegram', 'Endorsement', SI),
    Q('Sending a copy of a communication to another office "for information" is done by:', 'Endorsement', 'Notification', 'Resolution', 'Press communiqué', SI),
    Q('Which press release is printed as it is, without change by newspapers?', 'Press communiqué', 'Press note', 'Office order', 'u.o. note', SI),
    Q('Distribution of work among the staff of an office is ordered through an:', 'Office order', 'Office memorandum', 'Resolution', 'Notification', SI),
    Q('A case marked "Immediate" must be finally disposed of within:', '24 hours', '3 days', '7 days', '15 days', SI),
    Q('A case marked "Priority" should be disposed of within:', '3 days', '24 hours', '1 month', '6 months', SI),
    Q('A file marked "Residence" should not be sent to an officer\'s home, except in an emergency, between:', '11 p.m. and 7 a.m.', '9 a.m. and 5 p.m.', '1 p.m. and 2 p.m.', '6 p.m. and 8 p.m.', SI),
    Q('If no reply comes after the first reminder, the second reminder is usually sent as a:', 'Demi-official letter', 'Press note', 'Notification', 'Resolution', SI),
    Q('Category "A" records are:', 'Kept permanently', 'Kept for less than 3 years', 'Kept for 3 to 9 years', 'Destroyed after one year', SI),
    Q('Category "C" records are kept for:', '3 to 9 years', 'Ever', 'Less than one month', '25 to 50 years', SI),
    Q('Category "D" records are kept for:', 'Less than 3 years', '10 years or more', 'Permanently', 'Exactly 5 years', SI),
    Q('Who has the authority over destruction of government record?', 'The National Archives of Pakistan', 'Any Section Officer', 'The Daftri', 'The Lower Division Clerk', SI),
    Q('"Weeding" of files means:', 'Removing unnecessary papers from a file after review', 'Cleaning the record room', 'Adding new papers to a file', 'Sending a file to another Ministry'),
    Q('Who is responsible for pasting entries on file covers and stitching files?', 'Daftri', 'Section Officer', 'Deputy Secretary', 'Assistant Director', SI),
    Q('In e-Office, a document issued through the system:', 'Is treated as signed because of its built-in digital signature', 'Must always be printed and signed by hand', 'Has no legal value', 'Can only be sent by fax', SI),
    Q('Scanning and electronic movement of incoming mail in e-Office is called:', 'e-Dak', 'e-Stamp', 'e-Challan', 'e-Ticket', SI),
    Q('The security grading of a document in descending order is:', 'Top Secret, Secret, Confidential', 'Confidential, Secret, Top Secret', 'Secret, Top Secret, Confidential', 'Restricted, Top Secret, Secret'),
    Q('The opening line "I am directed to refer to your letter No. ... dated ..." appears in a:', 'Formal official letter', 'Press note', 'Office order', 'Diary register'),
    Q('The "subject" line of an official letter is placed:', 'Before the salutation', 'After the signature', 'In the endorsement', 'On the envelope only'),
    Q('Which software is widely used in Pakistan for Urdu typing and composing?', 'InPage', 'AutoCAD', 'Photoshop', 'Tally'),
]

# =====================================================================================================
PROTOCOL_NOTES = """
<p>A Protocol Assistant arranges the visits, ceremonies and meetings of the Court's judges and guests so that everything is correct, on time, safe and dignified. The previous syllabus for these posts tested <b>business communication</b> and <b>security matters and dealing with the district administration and police</b>, besides English, MS Office, current affairs and general knowledge. These notes cover the first; the next topic covers security.</p>

<h2>1. What protocol means</h2>
<p>Protocol is the set of accepted rules of courtesy and precedence for official functions: who is received by whom, who sits where, who speaks when, how flags are displayed, and how invitations and letters are written. The aim is that every guest is treated according to his or her office, and no one is embarrassed.</p>

<h2>2. The Warrant of Precedence</h2>
<ul>
<li>The <b>Warrant of Precedence for Pakistan</b> is the official list, issued by the <b>Cabinet Division</b>, that ranks office holders for seating and ceremonies. It is amended from time to time; always use the latest copy.</li>
<li>Article 1: the <b>President</b>, then the <b>Prime Minister</b> immediately after the President.</li>
<li>Article 2: the <b>Chairman of the Senate</b> (above) and the <b>Speaker of the National Assembly</b>.</li>
<li>Persons in the same article are ranked among themselves as the Warrant states; the Warrant applies to official functions.</li>
<li>Under Article 49 of the Constitution, the Chairman of the Senate acts as President when the President is absent or unable to act; if the Chairman cannot, the Speaker of the National Assembly does.</li>
</ul>

<h2>3. Receiving a dignitary: checklist</h2>
<ol>
<li>Confirm the programme in writing: date, time, venue, guests, dress, who receives, who speaks.</li>
<li>Coordinate early with security, police, traffic and the venue staff; share the list of vehicles and guests.</li>
<li>Prepare the seating plan from the Warrant of Precedence; place name cards.</li>
<li>Receive the guest at the porch or entrance, at the agreed time, by the right person; escort the guest to the room or stage.</li>
<li>Keep a printed run-of-show and a phone list of all focal persons; have a back-up plan for power, sound and weather.</li>
<li>See the guest off at the car; then send thank-you letters and file the record.</li>
</ol>

<h2>4. Seating and order of speeches</h2>
<ul>
<li>The chief guest sits on the <b>right of the host</b>; the next senior guest on the host's left, and so on outwards.</li>
<li>On a stage, the chief guest sits at the centre (or beside the host at the centre).</li>
<li>Speeches are made in rising order of seniority: the <b>chief guest speaks last</b>. Recitation from the Holy Quran opens official functions in Pakistan; the national anthem is played at the start or end as the programme states.</li>
</ul>

<h2>5. Flags</h2>
<ul>
<li>Pakistan's flag: dark green with a white vertical band at the mast side; the white band is one-fourth of the flag's length; a white crescent and five-pointed star on the green. Length to width is 3:2.</li>
<li>The position of honour is the flag's own <b>right</b> (the viewer's left). Pakistan's flag is never flown below another flag on the same pole.</li>
<li>In mourning, the flag is flown at <b>half-mast</b>: first raised to the top, then lowered to half; raised to the top again before it is lowered for the day.</li>
<li>A torn or faded flag is not displayed.</li>
</ul>

<h2>6. Invitations and dress</h2>
<ul>
<li><b>RSVP</b> (French "répondez s'il vous plaît") = please reply. "Regrets only" = reply only if you cannot come.</li>
<li>Invitation cards state host, occasion, date, time, venue, dress and RSVP contact. Send them in good time and keep a guest list with confirmations.</li>
<li>Typical dress notes: "National dress" (shalwar kameez with waistcoat or sherwani), "Lounge suit" (business suit), "Formal".</li>
</ul>

<h2>7. Forms of address</h2>
<ul>
<li>Judges are addressed in court as "My Lord" / "Your Lordship" (or "My Lady"); in writing, "The Honourable Mr Justice (name)" or "The Honourable Mrs Justice (name)".</li>
<li>"The Honourable" is used for the President, Prime Minister, Chief Justice, Ministers and judges. "His/Her Excellency" is used for ambassadors and heads of state.</li>
</ul>

<h2>8. Business communication</h2>
<p>Good official communication follows the <b>7 Cs</b>: <b>clear</b>, <b>concise</b>, <b>concrete</b>, <b>correct</b>, <b>coherent</b>, <b>complete</b> and <b>courteous</b>.</p>
<ul>
<li><b>Letter</b>: formal, to outside offices and the public. Salutation "Sir/Madam" (or "Dear Sir/Madam") with "Yours faithfully"; a letter to a named person ("Dear Mr Ahmed") ends "Yours sincerely".</li>
<li><b>Memo</b>: short internal message; "To, From, Date, Subject"; no salutation or complimentary close.</li>
<li><b>Email</b>: clear subject line, greeting, purpose in the first lines, short paragraphs, attachment mentioned, signature block. Check the recipients: <b>To</b> = main recipients, <b>CC</b> = copies, <b>BCC</b> = hidden copies. Do not use "Reply all" without need. Never send confidential court material to personal addresses.</li>
<li><b>Telephone</b>: greet, name the office and yourself, note the caller's name, number and message, repeat it back, and pass it on at once.</li>
<li><b>Meetings</b>: the <b>agenda</b> (list of items) is circulated before the meeting; the <b>quorum</b> is the minimum number of members needed to start; the <b>minutes</b> record attendance and decisions and are confirmed at the next meeting.</li>
<li><b>Notice</b> and <b>circular</b>: a circular goes to many people at once with the same information.</li>
</ul>
<p class="note">Letter practice (10 marks): write a letter inviting a senior lawyer to a seminar at the Court's branch registry, giving the programme and RSVP details; and a letter of thanks after the event.</p>
"""

PROTOCOL_QS = [
    Q('The official list that ranks office holders in Pakistan for ceremonies and seating is called the:', 'Warrant of Precedence', 'Rules of Business', 'Blue Book', 'Civil List'),
    Q('The Warrant of Precedence for Pakistan is issued by the:', 'Cabinet Division', 'Election Commission', 'Ministry of Law and Justice', 'Foreign Office only'),
    Q('Who is at Article 1 of the Warrant of Precedence for Pakistan, at the top?', 'The President of Pakistan', 'The Chairman of the Senate', 'The Chief of Army Staff', 'The Governor of Punjab'),
    Q('Who comes immediately after the President in the Warrant of Precedence?', 'The Prime Minister', 'The Speaker of the National Assembly', 'The Chairman Joint Chiefs of Staff Committee', 'The Chief Election Commissioner'),
    Q('Between the Chairman of the Senate and the Speaker of the National Assembly, who has precedence?', 'The Chairman of the Senate', 'The Speaker of the National Assembly', 'Both are equal and toss a coin', 'Whoever is older'),
    Q('Under Article 49 of the Constitution, who acts as President when the President is absent from Pakistan?', 'The Chairman of the Senate', 'The Prime Minister', 'The Chief Justice', 'The senior-most Governor', 'Constitution of Pakistan, Article 49'),
    Q('At an official dinner, the chief guest is normally seated:', 'On the right of the host', 'On the left of the host', 'At the far end of the table', 'Anywhere the guest likes'),
    Q('In a ceremony, the order of speeches is normally:', 'The chief guest speaks last', 'The chief guest speaks first', 'The host speaks last', 'The youngest person speaks last'),
    Q('An official function in Pakistan normally begins with:', 'Recitation from the Holy Quran', 'A vote of thanks', 'The chief guest\'s speech', 'Lunch'),
    Q('When Pakistan\'s flag is displayed with another flag, its position of honour is:', 'Its own right (the viewer\'s left)', 'Its own left (the viewer\'s right)', 'Always lower than the other', 'Behind the other flag'),
    Q('The white band of Pakistan\'s flag occupies what part of the flag\'s length?', 'One-fourth', 'One-half', 'One-third', 'Three-fourths'),
    Q('The ratio of length to width of Pakistan\'s national flag is:', '3:2', '2:1', '1:1', '4:3'),
    Q('On a day of mourning, the national flag is flown at half-mast. Before lowering it to half-mast, it is:', 'First raised to the top of the mast', 'Folded in half', 'Taken down completely', 'Hoisted upside down'),
    Q('"RSVP" on an invitation card means:', 'Please reply', 'Dress formally', 'Bring a guest', 'Gift expected'),
    Q('"Regrets only" on an invitation means:', 'Reply only if you cannot attend', 'Reply only if you will attend', 'Do not reply at all', 'The event is cancelled'),
    Q('"Lounge suit" as a dress code means:', 'A business suit', 'Sleeping clothes', 'Sportswear', 'Military uniform'),
    Q('A judge of the Supreme Court is addressed in writing as:', 'The Honourable Mr Justice (name)', 'His Excellency (name)', 'The Respected Sir (name)', 'Dear Judge (name)'),
    Q('"His Excellency" is the usual form of address for:', 'An ambassador', 'A Section Officer', 'A High Court clerk', 'A private lawyer'),
    Q('Which is NOT one of the "7 Cs" of business communication?', 'Complicated', 'Concise', 'Courteous', 'Correct'),
    Q('A letter beginning "Dear Sir/Madam" normally ends with:', 'Yours faithfully', 'Yours sincerely', 'Best of luck', 'Your loving'),
    Q('A letter beginning "Dear Mr Ahmed" normally ends with:', 'Yours sincerely', 'Yours faithfully', 'Your obedient', 'Regards only'),
    Q('A short internal message with "To, From, Date, Subject" and no salutation is a:', 'Memo', 'Resolution', 'Press note', 'Affidavit'),
    Q('In email, the BCC field is used to:', 'Send a copy whose recipients are hidden from others', 'Send the email first', 'Block the recipient', 'Attach a file'),
    Q('The list of items to be discussed, circulated before a meeting, is the:', 'Agenda', 'Minutes', 'Quorum', 'Memo'),
    Q('The minimum number of members needed to hold a valid meeting is the:', 'Quorum', 'Agenda', 'Majority', 'Panel'),
    Q('The written record of attendance and decisions of a meeting is called the:', 'Minutes', 'Agenda', 'Circular', 'Docket'),
    Q('A message sent to many people at the same time with the same information is a:', 'Circular', 'Demi-official letter', 'Personal note', 'Telegram'),
    Q('When taking a phone message for an officer, you should:', 'Note the caller\'s name, number and message and pass it on at once', 'Rely on memory', 'Ask the caller to call next week', 'Pass it on at the end of the month'),
    Q('Confidential court information should be sent by email:', 'Only through official channels to authorised recipients', 'From any personal email address', 'To everyone in the address book', 'With "Reply all"'),
    Q('After a dignitary\'s visit ends, the protocol officer should:', 'See the guest off at the car and send thank-you letters', 'Leave before the guest', 'Remove the name cards during the speech', 'Cancel all security at once'),
    Q('The first step in arranging a dignitary\'s visit is to:', 'Confirm the programme in writing with all details', 'Print the menu', 'Order flowers', 'Call the media'),
]

# =====================================================================================================
SECURITY_NOTES = """
<p>Protocol staff of the Supreme Court work closely with the Court's security, the police and the district administration whenever judges travel, visit a branch registry or attend a ceremony. The previous syllabus for Protocol and Junior Protocol Assistants gave 10 marks to "security matters and dealing with the district administration and police". Caretakers also need the basic security points.</p>

<h2>1. Who is who in a district</h2>
<div class="scroll"><table><thead><tr><th>Office</th><th>Role</th></tr></thead><tbody>
<tr><td><b>Deputy Commissioner (DC)</b></td><td>Head of the district administration; coordinates all departments, law and order arrangements, permissions and emergencies</td></tr>
<tr><td><b>Assistant Commissioner (AC)</b></td><td>Head of a tehsil/sub-division under the DC</td></tr>
<tr><td><b>District Police Officer (DPO)</b> / SSP; in big cities a CCPO or City Police Officer</td><td>Head of the district police; security, traffic and VIP movement are arranged through his office</td></tr>
<tr><td><b>Station House Officer (SHO)</b></td><td>In charge of a police station; registers FIRs</td></tr>
<tr><td><b>Special Branch</b></td><td>Intelligence wing of the provincial police; assesses threats and does security clearance</td></tr>
<tr><td><b>Traffic police</b></td><td>Routes, diversions and parking for events</td></tr>
<tr><td><b>Rescue 1122 / fire brigade</b></td><td>Fire, ambulance and rescue cover</td></tr>
</tbody></table></div>
<p>Emergency numbers: <b>15</b> police, <b>1122</b> rescue and ambulance, <b>16</b> fire brigade.</p>

<h2>2. Requesting security and traffic arrangements</h2>
<ol>
<li>Write formally to the DPO/SSP (and the DC, with a copy to traffic police) well in advance: occasion, date, time, venue, route, names and number of dignitaries and vehicles, expected guests, and a focal person with phone number.</li>
<li>Attend the coordination meeting; agree on the route, alternative route, parking, entry points, and a control room.</li>
<li>Share the final guest and vehicle list; issue entry passes and car stickers.</li>
<li>On the day, keep in contact with the police focal person; report any change at once.</li>
</ol>
<p>VVIP security in Pakistan follows the Ministry of Interior's security instructions (commonly called the "Blue Book"); the police decide the security measures, while protocol staff provide accurate information and timings.</p>

<h2>3. Security of a court building</h2>
<ul>
<li><b>Access control</b>: entry only through fixed gates; check identity cards; visitors get a pass and are entered in the <b>visitors' register</b>.</li>
<li><b>Screening</b>: walk-through gates, hand-held metal detectors and baggage checks; no weapons inside.</li>
<li><b>CCTV</b> cameras cover gates, corridors and parking; recordings are kept as instructed.</li>
<li><b>Key control</b>: keys are kept in a key box and issued and returned against signature in the <b>key register</b>.</li>
<li>Vehicles: stickers for authorised vehicles; no unattended vehicles near the building.</li>
<li>Confidential papers are kept locked; computer passwords are not shared.</li>
</ul>

<h2>4. Suspicious objects and threats</h2>
<ul>
<li><b>Do not touch or move</b> a suspicious bag or object. Keep people away, inform security and the police (15), and wait for the bomb disposal squad.</li>
<li>Bomb threat by phone: stay calm, keep the caller talking, note the exact words, time, voice and background sounds, and inform security at once.</li>
<li>Evacuation: use the marked exits, do not use lifts in a fire, gather at the assembly point and count staff.</li>
</ul>

<h2>5. Law you should know</h2>
<ul>
<li><b>FIR</b> (first information report) of a cognizable offence is recorded by the officer in charge of the police station under <b>section 154 CrPC</b>.</li>
<li>Police may arrest without warrant in the cases listed in <b>section 54 CrPC</b>.</li>
<li><b>Section 144 CrPC</b>: orders in urgent cases of nuisance or apprehended danger, for example banning gatherings or pillion riding for a period.</li>
<li>Loss of an official document or ID card is reported to the police and the department in writing.</li>
</ul>
"""

SECURITY_QS = [
    Q('Who is the head of the district administration?', 'Deputy Commissioner', 'Station House Officer', 'Assistant Commissioner', 'District Accounts Officer'),
    Q('The head of a tehsil or sub-division is the:', 'Assistant Commissioner', 'Deputy Commissioner', 'Inspector General of Police', 'Chief Secretary'),
    Q('The officer in charge of a police station is the:', 'Station House Officer (SHO)', 'District Police Officer', 'Deputy Commissioner', 'Assistant Commissioner'),
    Q('Security and traffic arrangements for a judge\'s visit to a district are requested from the:', 'District Police Officer (or SSP) and the Deputy Commissioner', 'Station House Officer only', 'Local bank manager', 'Municipal sweeper'),
    Q('The intelligence wing of the provincial police is the:', 'Special Branch', 'Traffic Police', 'Elite Force', 'Rescue 1122'),
    Q('The emergency number for police in Pakistan is:', '15', '1122', '16', '115'),
    Q('The emergency number for Rescue (ambulance and rescue service) is:', '1122', '15', '16', '1166'),
    Q('The emergency number for the fire brigade is:', '16', '15', '1122', '17'),
    Q('An FIR of a cognizable offence is recorded under which section of the Code of Criminal Procedure?', 'Section 154', 'Section 144', 'Section 302', 'Section 497', 'CrPC 1898, section 154'),
    Q('Orders in urgent cases of nuisance or apprehended danger, such as a ban on gatherings, are issued under:', 'Section 144 CrPC', 'Section 154 CrPC', 'Article 199 of the Constitution', 'Section 34 PPC', 'CrPC 1898, section 144'),
    Q('Arrest by police without warrant is dealt with in:', 'Section 54 CrPC', 'Section 144 CrPC', 'Section 420 PPC', 'Article 10A', 'CrPC 1898, section 54'),
    Q('If you find an unattended suspicious bag in the court building, you should:', 'Not touch it, keep people away and inform security and police', 'Open it to check the contents', 'Carry it outside', 'Ignore it'),
    Q('On receiving a bomb threat call, the first thing to do is:', 'Stay calm, keep the caller talking and note the details', 'Hang up immediately', 'Shout to everyone to run', 'Call the caller back later'),
    Q('During a fire evacuation, you should NOT:', 'Use the lifts', 'Use marked exits', 'Go to the assembly point', 'Help others leave calmly'),
    Q('The register in which visitors\' names, times and purpose are recorded is the:', 'Visitors\' register', 'Stock register', 'Diary register', 'Cash book'),
    Q('Keys of offices and record rooms should be issued and returned:', 'Against signature in a key register', 'To anyone who asks', 'By leaving them in the doors', 'Only by phone'),
    Q('A walk-through gate at a building entrance is used to:', 'Detect metal objects such as weapons', 'Count visitors only', 'Check visitors\' tickets', 'Measure temperature only'),
    Q('Which is the best practice for CCTV at a court building?', 'Cover gates, corridors and parking and keep recordings as instructed', 'Switch it off during working hours', 'Point all cameras at one door', 'Allow visitors to view recordings'),
    Q('When writing to the police for an event\'s security, which detail is essential?', 'Date, time, venue, route and number of guests and vehicles', 'The menu', 'The colour of the curtains', 'The names of the caterers\' children'),
    Q('VVIP security in Pakistan is governed by the Ministry of Interior\'s security instructions, commonly known as the:', 'Blue Book', 'Red Book', 'Green Book', 'White Paper'),
    Q('Who decides the actual security measures for a VVIP\'s movement?', 'The police and security agencies', 'The protocol clerk', 'The caterer', 'The guest\'s driver'),
    Q('Car stickers and entry passes are issued for an event to:', 'Control access of authorised vehicles and persons', 'Decorate cars', 'Collect fees', 'Advertise the event'),
    Q('Computer passwords of court staff should be:', 'Kept secret and not shared', 'Written on the monitor', 'Shared with visitors', 'The same as the user name'),
    Q('Loss of an official identity card should be:', 'Reported in writing to the police and the department', 'Kept secret', 'Ignored if a copy exists', 'Posted on social media'),
    Q('A coordination meeting before a ceremony is held mainly to agree on:', 'Route, parking, entry points and control room', 'Menu only', 'Seating colours', 'Photographers\' fees'),
]

# =====================================================================================================
CARETAKER_NOTES = """
<p>A Caretaker looks after an official building, rest house or guest house: its cleanliness, repairs, furniture and stores, utilities, safety and the comfort of the people who use it. The previous syllabus for Caretaker gave 30 marks to basic knowledge of duties, 30 to job-related MCQs, 20 to IQ and 20 to an essay. Learn the duties and registers below, then practise the MCQs and the Analytical Reasoning topic for IQ.</p>

<h2>1. Main duties</h2>
<ul>
<li>Daily round of the building: cleanliness, lights, fans, taps, doors, locks, washrooms, water tanks, lawns.</li>
<li>Supervise sweepers, gardeners, cooks, waiters and chowkidars; keep their duty roster and attendance.</li>
<li>Report and follow up repairs (electrical, plumbing, carpentry, civil works) through the proper office and contractor.</li>
<li>Keep furniture, linen, crockery and equipment counted, clean and in order.</li>
<li>Check electricity, gas and water meters and bills; report wastage and leaks.</li>
<li>Look after the comfort of guests in a rest house; maintain booking, check-in and check-out.</li>
<li>Safety and security: keys, fire extinguishers, emergency exits, first aid box, visitors.</li>
</ul>

<h2>2. Registers a Caretaker keeps</h2>
<div class="scroll"><table><thead><tr><th>Register</th><th>What it records</th></tr></thead><tbody>
<tr><td><b>Dead stock register</b></td><td>Durable (non-consumable) items: furniture, fans, ACs, fridges, with number, date of purchase and location</td></tr>
<tr><td><b>Consumable stock register</b></td><td>Items used up: soap, cleaning material, tissue, bulbs; receipt and issue with balance</td></tr>
<tr><td><b>Inventory of each room</b></td><td>List of items placed in each room, signed and checked periodically</td></tr>
<tr><td><b>Booking / reservation register</b></td><td>Rest house rooms booked: name, designation, dates, approval</td></tr>
<tr><td><b>Guest (check-in) register</b></td><td>Arrival and departure, CNIC, room number, signature</td></tr>
<tr><td><b>Key register</b></td><td>Issue and return of keys against signature</td></tr>
<tr><td><b>Complaint / repair register</b></td><td>Faults reported, date, action taken, date fixed</td></tr>
<tr><td><b>Log book</b></td><td>Generator or vehicle running hours, fuel and maintenance</td></tr>
<tr><td><b>Lost and found register</b></td><td>Items found and returned</td></tr>
</tbody></table></div>
<p>Stores are <b>physically verified</b> (counted against the register) at least once a year and whenever the person in charge changes. Unserviceable items are not thrown away: they are examined by a <b>condemnation (survey) committee</b>, written off with approval and disposed of by auction.</p>

<h2>3. Maintenance</h2>
<ul>
<li><b>Preventive maintenance</b> is servicing done on a schedule to stop breakdowns (servicing ACs before summer, cleaning water tanks, checking wiring). <b>Corrective maintenance</b> is repair after a fault.</li>
<li>Water tanks are cleaned and disinfected regularly; drinking water is tested.</li>
<li>Remove stagnant water from pots, coolers and roofs: the dengue mosquito (<b>Aedes</b>) breeds in clean standing water.</li>
<li>Termites and pests are controlled by regular fumigation and spraying.</li>
<li>An <b>MCB</b> (miniature circuit breaker) trips on overload or short circuit; <b>earthing</b> protects people from electric shock.</li>
</ul>

<h2>4. Fire safety</h2>
<ul>
<li>Use the <b>right extinguisher</b>: water for ordinary materials such as wood, paper and cloth; <b>CO2</b> for electrical equipment; foam or dry powder for oil and petrol fires. Never use water on an electrical or oil fire.</li>
<li>To use an extinguisher remember <b>PASS</b>: <b>Pull</b> the pin, <b>Aim</b> at the base of the fire, <b>Squeeze</b> the handle, <b>Sweep</b> side to side.</li>
<li>Check extinguishers regularly: the pressure gauge needle should be in the green zone; get them refilled or serviced on time.</li>
<li>Keep emergency exits and stairs clear and unlocked; hold fire drills.</li>
<li>Gas leak: do not switch any electrical switch on or off, do not light a match; close the gas valve, open doors and windows, and call for help.</li>
</ul>

<h2>5. First aid</h2>
<ul>
<li>Keep a stocked first aid box; note its expiry dates.</li>
<li>For an adult who is not breathing, CPR is given at about <b>30 chest compressions to 2 rescue breaths</b>; call 1122 at once.</li>
<li>Burns: cool under clean running water; do not apply toothpaste or oil.</li>
<li>Bleeding: press firmly with a clean cloth.</li>
</ul>

<h2>6. Rest house and guest management</h2>
<ul>
<li>Rooms are allotted only on approved bookings; check guests in and out in the register and check the room inventory after departure.</li>
<li>Clean linen, towels and toiletries for every guest; rooms ready before arrival.</li>
<li>Bills (if any) are charged as per approved rates and receipts issued.</li>
<li>Guests' belongings left behind go in the lost and found register.</li>
</ul>

<h2>7. The Supreme Court buildings</h2>
<p>Under Article 183 of the Constitution, the permanent seat of the Supreme Court is at Islamabad, where its building on Constitution Avenue was designed by the Japanese architect Kenzo Tange. The Court also sits at its branch registries in Lahore, Karachi, Peshawar and Quetta. The Caretaker posts in this advertisement are for Lahore and Karachi.</p>
"""

CARETAKER_QS = [
    Q('Furniture, fans and air conditioners of an office are recorded in the:', 'Dead stock register', 'Consumable stock register', 'Diary register', 'Cash book'),
    Q('Soap, cleaning material and tissue paper are recorded in the:', 'Consumable stock register', 'Dead stock register', 'Key register', 'Visitors\' register'),
    Q('Counting the stores to check them against the register is called:', 'Physical verification', 'Condemnation', 'Weeding', 'Auditing the bank'),
    Q('Physical verification of stores should be done at least:', 'Once a year and when the person in charge changes', 'Once every ten years', 'Only when an item is lost', 'Never'),
    Q('Unserviceable furniture in a government building should be:', 'Examined by a condemnation committee, written off and auctioned', 'Thrown in the street', 'Taken home by staff', 'Burnt in the lawn'),
    Q('The record of arrival, departure, CNIC and room number of rest house guests is the:', 'Guest (check-in) register', 'Dead stock register', 'Diary register', 'Log book'),
    Q('Generator running hours and fuel are recorded in the:', 'Log book', 'Visitors\' register', 'Booking register', 'Diary register'),
    Q('Faults reported and the action taken on them are recorded in the:', 'Complaint / repair register', 'Dead stock register', 'Lost and found register', 'Attendance register'),
    Q('Rest house rooms should be allotted:', 'Only on approved bookings', 'To anyone who arrives first', 'By the cook', 'Without any record'),
    Q('After a guest checks out, the caretaker should first:', 'Check the room inventory', 'Lock the room for a month', 'Remove the furniture', 'Change the door lock'),
    Q('Servicing air conditioners before summer is an example of:', 'Preventive maintenance', 'Corrective maintenance', 'Condemnation', 'Breakdown maintenance'),
    Q('Repairing a burst pipe after it has leaked is:', 'Corrective maintenance', 'Preventive maintenance', 'Inventory control', 'Physical verification'),
    Q('The dengue mosquito breeds in:', 'Clean stagnant water', 'Running river water', 'Dry sand', 'Hot ash'),
    Q('The dengue virus is spread by which mosquito?', 'Aedes', 'Anopheles', 'Culex', 'Tsetse'),
    Q('An MCB in electrical wiring:', 'Trips on overload or short circuit', 'Increases the voltage', 'Stores electricity', 'Measures water flow'),
    Q('Earthing in electrical wiring is meant to:', 'Protect people from electric shock', 'Reduce the electricity bill', 'Increase fan speed', 'Make the lights brighter'),
    Q('Which extinguisher is suitable for a fire in electrical equipment?', 'CO2 extinguisher', 'Water extinguisher', 'A bucket of water', 'Wet blanket soaked in oil'),
    Q('Which should NEVER be used on an electrical or oil fire?', 'Water', 'CO2', 'Dry chemical powder', 'Sand on an oil spill'),
    Q('A water extinguisher is suitable for fires in:', 'Wood, paper and cloth', 'Electrical panels', 'Petrol', 'Cooking oil'),
    Q('In PASS (using a fire extinguisher), "P" stands for:', 'Pull the pin', 'Push the button', 'Pour water', 'Phone the police'),
    Q('When using a fire extinguisher, aim it at:', 'The base of the fire', 'The top of the flames', 'The ceiling', 'The smoke'),
    Q('The pressure gauge of a ready-to-use fire extinguisher should show the needle in the:', 'Green zone', 'Red zone', 'Zero', 'Any position'),
    Q('Emergency exits of a building should be:', 'Kept clear and unlocked', 'Used as store rooms', 'Locked to stop thieves', 'Blocked with furniture'),
    Q('If you smell a gas leak in a rest house kitchen, you should:', 'Close the gas valve and open doors and windows without touching switches', 'Switch on the exhaust fan at once', 'Light a match to find the leak', 'Ignore it'),
    Q('For an adult who is not breathing, CPR is given at about:', '30 compressions to 2 breaths', '5 compressions to 5 breaths', '2 compressions to 30 breaths', '100 breaths only'),
    Q('First aid for a minor burn is to:', 'Cool it under clean running water', 'Apply toothpaste', 'Apply oil', 'Cover it with cotton wool'),
    Q('To stop bleeding from a cut, first:', 'Press firmly on it with a clean cloth', 'Wash it with petrol', 'Leave it open', 'Apply hot water'),
    Q('Water tanks of a building should be:', 'Cleaned and disinfected regularly', 'Cleaned only when the water smells', 'Never opened', 'Painted inside every week'),
    Q('Termites in a building are best controlled by:', 'Regular fumigation and anti-termite spraying', 'Watering the walls', 'Closing all windows', 'Burning the wood'),
    Q('Items left behind by guests are entered in the:', 'Lost and found register', 'Dead stock register', 'Diary register', 'Cash book'),
    Q('The caretaker\'s daily round of a building should include:', 'Lights, taps, locks, washrooms and cleanliness', 'Only the lawns', 'Only the kitchen', 'Only the main gate'),
    Q('The duty roster of sweepers and gardeners is prepared to:', 'Assign duties and times so that every area is covered', 'Fix their salaries', 'Record visitors', 'Book rooms'),
    Q('High electricity bills with no extra use may show:', 'A leakage or wastage that should be reported', 'Good management', 'That the meter is new', 'Nothing at all'),
    Q('Under Article 183 of the Constitution, the permanent seat of the Supreme Court is at:', 'Islamabad', 'Lahore', 'Karachi', 'Rawalpindi', 'Constitution of Pakistan, Article 183'),
    Q('The Supreme Court building in Islamabad was designed by the Japanese architect:', 'Kenzo Tange', 'Le Corbusier', 'Vedat Dalokay', 'Michel Ecochard'),
    Q('The Supreme Court has branch registries at:', 'Lahore, Karachi, Peshawar and Quetta', 'Multan, Hyderabad, Sukkur and Gwadar', 'Lahore only', 'Islamabad only'),
    Q('Rescue 1122 should be called first in case of:', 'A person collapsing or a serious injury', 'A broken chair', 'A late newspaper', 'A missing pen'),
    Q('Keys of a rest house should be kept:', 'In a key box and issued against signature', 'Under the doormat', 'With the guests permanently', 'In the lawn'),
]

TOPICS = [
    {'key': 'office', 'post': 'ldc', 'name': 'Office Procedure: Filing, Noting and Correspondence', 'notes': OFFICE_NOTES, 'qs': OFFICE_QS},
    {'key': 'protocol', 'post': 'protocol', 'name': 'Protocol and Business Communication', 'notes': PROTOCOL_NOTES, 'qs': PROTOCOL_QS},
    {'key': 'security', 'post': 'protocol', 'name': 'Security, District Administration and Police', 'notes': SECURITY_NOTES, 'qs': SECURITY_QS},
    {'key': 'caretaker', 'post': 'caretaker', 'name': 'Caretaker: Duties, Maintenance and Safety', 'notes': CARETAKER_NOTES, 'qs': CARETAKER_QS},
]
for t in TOPICS:
    for q in t['qs']: assert len(set(q['o'])) == 4, q
import scp_extra2   # topics named in ETC's approved content weightages, 14 Dec 2026
TOPICS += scp_extra2.TOPICS2
