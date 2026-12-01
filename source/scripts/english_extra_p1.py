"""New lessons for Paper 1 (English Essay), written for the Justujuu CSS English module."""
from english_kit import fill, pick, mcq, write, written, practice, chapter

CHAPTERS = []

# ---------------------------------------------------------------- Writing clear sentences
CHAPTERS.append(chapter('writing-clear-sentences', 'Writing clear, formal sentences', """
<p>Examiners read hundreds of essays. The ones that score well are not the ones with the longest words; they are the ones that are <b>clear, exact and economical</b>. Before you can write a strong essay, you must be able to write a strong sentence.</p>
<h3>1. Cut the dead words</h3>
<div class="scroll"><table><thead><tr><th>Wordy</th><th>Concise</th></tr></thead><tbody>
<tr><td>due to the fact that</td><td>because</td></tr><tr><td>in order to</td><td>to</td></tr><tr><td>at this point in time</td><td>now</td></tr>
<tr><td>in the event that</td><td>if</td></tr><tr><td>a large number of</td><td>many</td></tr><tr><td>has the ability to</td><td>can</td></tr>
<tr><td>in spite of the fact that</td><td>although</td></tr><tr><td>it is a well-known fact that</td><td>(delete)</td></tr><tr><td>each and every</td><td>every</td></tr>
<tr><td>future plans, past history, true facts, final outcome</td><td>plans, history, facts, outcome</td></tr></tbody></table></div>
<h3>2. Prefer the active voice</h3>
<p>"The policy was criticised by economists" becomes "Economists criticised the policy". The active voice is shorter and shows who acted. Use the passive only when the doer is unknown or unimportant ("The dam was completed in 1976").</p>
<h3>3. Keep lists parallel</h3>
<p>Items joined by and, or, not only … but also, either … or must have the same grammatical form. Wrong: "The plan aims at reducing poverty, to improve health and better schools." Right: "The plan aims to reduce poverty, improve health and build better schools."</p>
<h3>4. Be precise, not vague</h3>
<p>Replace vague words (things, stuff, a lot, very, nice, bad) with exact ones. "Many things are bad in our education system" says nothing; "Our schools suffer from outdated curricula, absent teachers and rote learning" says three things.</p>
<h3>5. Keep the register formal</h3>
<ul><li>No contractions: write "do not", "it is", not "don't", "it's".</li><li>No slang or chat language: "kids", "a lot of", "gonna", "stuff".</li>
<li>No direct address to the examiner ("Dear reader, you must know…") and no rhetorical exclamations ("What a pity!!").</li>
<li>Avoid tired clichés: "in this modern era", "since the dawn of time", "every coin has two sides", "last but not least", "the burning issue of the day".</li></ul>
<h3>6. Vary length, but keep control</h3>
<p>Aim for an average of 15 to 25 words a sentence. A sentence of 60 words usually hides two or three ideas that deserve separate sentences.</p>
<!--EX:WS1--><!--EX:WS2--><!--EX:WS3-->
""", [
    write('WS1', 'Make each sentence concise', 'Rewrite each sentence in fewer words without losing meaning. Compare with the model and mark yourself.', [
        ('Due to the fact that the roads were flooded, the schools were closed.', 'Because the roads were flooded, the schools were closed.', ['Because the roads were flooded, the schools were closed.', 'The schools were closed because the roads were flooded.']),
        ('In order to improve the economy, we need to increase the exports.', 'To improve the economy, we must increase exports.', []),
        ('At this point in time, the government has the ability to reduce taxes.', 'The government can now reduce taxes.', []),
        ('It is a well-known fact that education is important for the development of a country.', 'Education is essential for national development.', []),
        ('In spite of the fact that he was ill, he came to the office.', 'Although he was ill, he came to the office.', ['Although he was ill, he came to the office.', 'Despite his illness, he came to the office.']),
        ('A large number of people were present at the meeting which was held yesterday.', "Many people attended yesterday's meeting.", []),
        ('The final outcome of the inquiry was that the officer was found to be guilty.', 'The inquiry found the officer guilty.', []),
        ('Each and every citizen should pay his taxes in a regular manner.', 'Every citizen should pay taxes regularly.', []),
        ('In the event that it rains, the ceremony will be held inside the hall.', 'If it rains, the ceremony will be held in the hall.', []),
        ('There are many students who do not do any reading of newspapers.', 'Many students do not read newspapers.', []),
    ], selfmark=True),
    write('WS2', 'Make the structure parallel', 'Rewrite so that the joined items have the same form.', [
        ('The plan aims at reducing poverty, to improve health and better schools.', 'The plan aims to reduce poverty, improve health and build better schools.', []),
        ('She likes reading, writing and to debate.', 'She likes reading, writing and debating.', ['She likes reading, writing and debating.']),
        ('He is not only intelligent but also works hard.', 'He is not only intelligent but also hard-working.', ['He is not only intelligent but also hard-working.', 'He not only is intelligent but also works hard.']),
        ('The candidate was asked to be punctual, honest and to show respect.', 'The candidate was asked to be punctual, honest and respectful.', ['The candidate was asked to be punctual, honest and respectful.']),
        ('Corruption weakens institutions, it discourages investment and the poor are hurt.', 'Corruption weakens institutions, discourages investment and hurts the poor.', ['Corruption weakens institutions, discourages investment and hurts the poor.']),
        ('Either you apologise or I am going to complain.', 'Either you apologise or I complain.', ['Either you apologise or I complain.', 'Either you apologise, or I will complain.']),
        ('The reforms were quick, cheap and they worked well.', 'The reforms were quick, cheap and effective.', ['The reforms were quick, cheap and effective.']),
        ('Good officers listen carefully, decide fairly and are acting quickly.', 'Good officers listen carefully, decide fairly and act quickly.', ['Good officers listen carefully, decide fairly and act quickly.']),
    ], selfmark=True),
    mcq('WS3', 'Choose the better sentence for an essay', 'Choose the clearest, most formal version.', [
        ('Which is better?', ['Pakistan faces three serious threats to water security: population growth, waste and climate change.', "There are a lot of things that are bad about water in Pakistan, it's a really big problem.", 'Water is a burning issue of the day since the dawn of time.', 'Dear reader, you must know that water is very very important!!'], 0),
        ('Which is better?', ['Economists have criticised the new tax because it burdens salaried workers.', 'The new tax was criticised by a lot of economists due to the fact that it is bad for salaried people.', "Economists don't like the new tax.", 'The new tax is criticised, as every coin has two sides.'], 0),
        ('Which is better?', ['Literacy in rural areas remains low, especially among girls.', 'Literacy is very much low in rural areas and especially among the girls of the rural areas.', 'Literacy is low, which is a sad thing, in rural areas.', 'In this modern era literacy is low.'], 0),
        ('Which is better?', ['Corruption erodes public trust in institutions.', 'Corruption is a cancer that eats the body of the nation like termites.', "Corruption is the worst thing ever and we can't tolerate it!", 'Corruption is a bad thing for us.'], 0),
        ('Which is better?', ['Pakistan must diversify its exports beyond textiles.', 'Pakistan must diversify its exports beyond textiles, which is the need of the hour and the burning question.', 'Pakistan, it must diversify its exports.', 'Exports should be diversified by Pakistan beyond textiles by the policymakers.'], 0),
        ('Which is better?', ['Although the plan was ambitious, it lacked funding.', 'The plan was ambitious, it lacked funding.', 'The plan which was ambitious but lacked funding.', 'The plan was very ambitious but however lacked funding.'], 0),
        ('Which is better?', ['Social media spreads information quickly but also spreads rumours.', 'Social media is good and bad, every coin has two sides.', 'Social media spreads info fast but rumours too lol.', 'Social media is a double-edged sword with two edges.'], 0),
        ('Which is better?', ['The government should raise the tax-to-GDP ratio by widening the tax net.', 'Government should do something about taxes.', 'The tax-to-GDP ratio should be raised and the tax net should be widened by the government.', 'Taxes are a thing that the government must look into at this point in time.'], 0),
    ]),
]))

# ---------------------------------------------------------------- Building paragraphs
CHAPTERS.append(chapter('building-paragraphs', 'Building a strong paragraph', """
<p>An essay is a chain of paragraphs, and each paragraph is a small argument. A CSS essay usually has 15 to 25 body paragraphs; if each one is built well, the essay holds together.</p>
<h3>The four qualities of a good paragraph</h3>
<ul><li><b>Unity</b>: one paragraph, one idea. Every sentence supports the topic sentence.</li>
<li><b>Development</b>: the idea is explained and proved, not just stated.</li>
<li><b>Coherence</b>: sentences follow a logical order and are linked by transitions.</li>
<li><b>Link</b>: the last sentence connects the paragraph back to the thesis or forward to the next point.</li></ul>
<h3>The PEEL pattern</h3>
<div class="scroll"><table><thead><tr><th>Part</th><th>What it does</th><th>Example (topic: education and economic growth)</th></tr></thead><tbody>
<tr><td><b>P</b>oint</td><td>Topic sentence: one clear claim</td><td>Education is the surest route to higher productivity.</td></tr>
<tr><td><b>E</b>vidence</td><td>Fact, statistic, example, expert view, history</td><td>East Asian economies such as South Korea invested heavily in universal schooling before their industrial take-off.</td></tr>
<tr><td><b>E</b>xplanation</td><td>Why the evidence proves the point</td><td>Educated workers learn new technology faster, which raises output per worker and attracts investment.</td></tr>
<tr><td><b>L</b>ink</td><td>Ties the point to the thesis</td><td>Pakistan's growth will therefore remain limited until schooling reaches every child.</td></tr></tbody></table></div>
<h3>The topic sentence</h3>
<p>A good topic sentence is a <b>claim</b>, not a fact or a heading. "Inflation" is a heading. "Inflation was 12% last year" is a fact. "Inflation hurts the poor more than the rich" is a claim that the paragraph can prove.</p>
<h3>Transitions: the glue between sentences</h3>
<div class="scroll"><table><thead><tr><th>Purpose</th><th>Words</th></tr></thead><tbody>
<tr><td>Adding</td><td>moreover, furthermore, in addition, likewise</td></tr><tr><td>Contrasting</td><td>however, on the other hand, nevertheless, by contrast, yet</td></tr>
<tr><td>Cause and effect</td><td>therefore, consequently, as a result, thus, hence</td></tr><tr><td>Example</td><td>for instance, for example, such as, notably</td></tr>
<tr><td>Conceding</td><td>admittedly, granted, it is true that</td></tr><tr><td>Sequence</td><td>first, subsequently, finally, meanwhile</td></tr>
<tr><td>Concluding</td><td>in short, in sum, ultimately, on balance</td></tr></tbody></table></div>
<p class="note">Do not start every sentence with a transition, and never use "moreover" to add a contrasting point.</p>
<h3>Length</h3>
<p>Aim for 100 to 180 words in a body paragraph: long enough to prove the point, short enough to keep one idea. A one-line paragraph is a heading in disguise; a page-long paragraph hides several ideas.</p>
<!--EX:BP1--><!--EX:BP2--><!--EX:BP3--><!--EX:BP4-->
""", [
    mcq('BP1', 'Choose the best topic sentence', 'Choose the sentence that would make the strongest opening for a body paragraph.', [
        ('Topic: population growth', ['Rapid population growth is outpacing the provision of schools, hospitals and jobs in Pakistan.', 'Population.', 'Pakistan has a large population.', 'What is population growth?'], 0),
        ('Topic: climate change', ['Pakistan contributes little to global emissions yet suffers some of the worst climate impacts.', 'Climate change is a global issue.', 'Floods.', 'Climate change has many aspects which will be discussed.'], 0),
        ('Topic: role of youth', ['A skilled young workforce could become Pakistan\'s greatest economic asset.', 'Youth are the future.', 'There are many young people in Pakistan.', 'Youth: a discussion.'], 0),
        ('Topic: accountability', ['Selective accountability weakens public faith in anti-corruption institutions.', 'Accountability is important.', 'The word accountability comes from account.', 'NAB was created in 1999.'], 0),
        ('Topic: technology in education', ['Digital tools can widen access to education only if the digital divide is closed first.', 'Technology is everywhere nowadays.', 'Technology and education.', 'Computers were invented in the twentieth century.'], 0),
        ('Topic: women in the workforce', ['Low female participation in the workforce costs Pakistan a large share of its potential output.', 'Women are half of the population.', 'Women.', 'Should women work? Let us see.'], 0),
    ]),
    pick('BP2', 'Choose the right transition', 'Choose the word that fits the logic of the two ideas.', [
        ('The project was well planned. (However / Moreover / For instance), it failed for lack of funds.', 'However'),
        ('Literacy has risen. (Consequently / Nevertheless / For example), more women are entering the workforce.', 'Consequently'),
        ('Many countries tax agricultural income; (for instance / however / therefore), India taxes it in some states.', 'for instance'),
        ('The policy reduced inflation. (In addition / By contrast / For example), it stabilised the rupee.', 'In addition'),
        ('Admittedly, the reform was costly. (Nevertheless / Moreover / Similarly), its benefits outweigh its costs.', 'Nevertheless'),
        ('Urban areas have hospitals; rural areas, (by contrast / likewise / therefore), have few.', 'by contrast'),
        ('Exports fell sharply. (Hence / Moreover / Admittedly), the trade deficit widened.', 'Hence'),
        ('First, define the terms. (Subsequently / However / For instance), state your thesis.', 'Subsequently'),
        ('Water is scarce; (moreover / however / for example), much of it is wasted in flood irrigation.', 'moreover'),
        ('The evidence is mixed. (On balance / For example / Moreover), however, the reform appears to have worked.', 'On balance'),
    ]),
    mcq('BP3', 'Find the sentence that breaks unity', 'Which sentence does not belong in the paragraph?', [
        ('(1) Clean drinking water prevents disease. (2) Diarrhoeal illness from dirty water kills many children every year. (3) Cricket is the most popular sport in Pakistan. (4) Filtration plants in every union council would save lives', ['Sentence 3', 'Sentence 1', 'Sentence 2', 'Sentence 4'], 0),
        ('(1) Tax evasion shrinks the state\'s resources. (2) Pakistan\'s tax-to-GDP ratio is low by regional standards. (3) Many retailers and landowners pay little or no tax. (4) The Badshahi Mosque was built in the seventeenth century', ['Sentence 4', 'Sentence 1', 'Sentence 2', 'Sentence 3'], 0),
        ('(1) Social media can mobilise citizens for good causes. (2) Fundraising for flood victims spread quickly online. (3) Television was introduced in Pakistan in 1964. (4) Young volunteers organised relief camps through messaging groups', ['Sentence 3', 'Sentence 1', 'Sentence 2', 'Sentence 4'], 0),
        ('(1) Rote learning discourages critical thinking. (2) Students memorise answers without understanding them. (3) Examinations reward recall rather than analysis. (4) Many schools have beautiful buildings', ['Sentence 4', 'Sentence 1', 'Sentence 2', 'Sentence 3'], 0),
        ('(1) Renewable energy can reduce Pakistan\'s import bill. (2) The country imports large amounts of oil and gas. (3) Solar and wind power use local resources. (4) Pakistan won the 1992 Cricket World Cup', ['Sentence 4', 'Sentence 1', 'Sentence 2', 'Sentence 3'], 0),
    ]),
    written('BP4', 'Write a PEEL paragraph', 'Write one body paragraph of 120 to 160 words on: "Investment in girls\' education brings the highest returns for a developing country." Use Point, Evidence, Explanation and Link. Then compare with the model and mark yourself out of 10 (Point 2, Evidence 3, Explanation 3, Link and language 2).',
            """<p><b>Model paragraph:</b> Educating girls yields the highest social and economic return of any development investment. <i>(Point)</i> Studies by the World Bank have repeatedly found that each additional year of schooling raises a woman's future earnings substantially, and educated mothers are far more likely to vaccinate their children and send them to school. <i>(Evidence)</i> The benefit therefore multiplies across generations: an educated woman earns more, has healthier children and invests in their education, so one rupee spent today keeps paying for decades. <i>(Explanation)</i> For Pakistan, where millions of girls remain out of school, closing this gap is not charity but the most efficient path to growth. <i>(Link)</i></p>
<p><b>Check yourself:</b> Is the first sentence a claim? Is the evidence specific? Does the explanation say <i>why</i>? Does the last sentence connect to Pakistan or the thesis? Did you avoid clichés and contractions?</p>""", 10),
]))

# ---------------------------------------------------------------- Critical thinking
CHAPTERS.append(chapter('critical-thinking-arguments', 'Critical thinking: arguments, evidence and counter-arguments', """
<p>The FPSC syllabus says the essay tests "research-based knowledge, critical thinking and analytical skills". Examiners want to see that you can <b>argue</b>, not just describe. This chapter shows how.</p>
<h3>Fact, opinion and claim</h3>
<ul><li>A <b>fact</b> can be checked: "The Tarbela Dam was completed in 1976."</li>
<li>An <b>opinion</b> is a personal preference: "Lahore is the most beautiful city."</li>
<li>A <b>claim</b> (argument) is a reasoned position that evidence can support: "Large dams are essential for Pakistan's water security." Your thesis and topic sentences must be claims.</li></ul>
<h3>Kinds of evidence</h3>
<p>Statistics (from credible sources, rounded and dated), historical examples, comparisons with other countries, expert or institutional views (World Bank, UNDP, State Bank), case studies, and logical reasoning. Mix them; one kind alone is weak.</p>
<h3>Counter-argument and rebuttal</h3>
<p>A strong essay admits the best objection to its thesis and answers it. Pattern: <i>"Critics argue that … (counter-argument). This concern is valid in part, because … . However, … (rebuttal with evidence)."</i> One or two paragraphs of this kind show maturity and usually raise the mark.</p>
<h3>Qualify, do not exaggerate</h3>
<p>Sweeping claims ("All politicians are corrupt", "Technology has solved every problem") are easy to disprove. Use careful qualifiers: <i>many, often, in most cases, tends to, is likely to, largely, to a great extent</i>.</p>
<h3>Common logical fallacies to avoid (and to spot)</h3>
<div class="scroll"><table><thead><tr><th>Fallacy</th><th>What it is</th><th>Example</th></tr></thead><tbody>
<tr><td>Hasty generalisation</td><td>A broad conclusion from too few cases</td><td>"Two officers took bribes, so the whole service is corrupt."</td></tr>
<tr><td>False cause</td><td>Assuming that because B followed A, A caused B</td><td>"Crime rose after mobile phones arrived, so phones cause crime."</td></tr>
<tr><td>Either-or (false dilemma)</td><td>Only two options when more exist</td><td>"Either we build dams or we starve."</td></tr>
<tr><td>Ad hominem</td><td>Attacking the person, not the argument</td><td>"His tax plan is wrong because he is rich."</td></tr>
<tr><td>Slippery slope</td><td>One step will inevitably lead to disaster</td><td>"If we allow one protest, the country will collapse."</td></tr>
<tr><td>Bandwagon</td><td>Something is right because many believe it</td><td>"Everyone says so, so it must be true."</td></tr>
<tr><td>Straw man</td><td>Distorting the opponent's view to attack it</td><td>"Those who want tax reform want to ruin the poor."</td></tr>
<tr><td>Appeal to emotion</td><td>Feelings instead of reasons</td><td>"Think of the crying children; the policy must be right."</td></tr></tbody></table></div>
<!--EX:CT1--><!--EX:CT2--><!--EX:CT3--><!--EX:CT4-->
""", [
    pick('CT1', 'Fact, opinion or claim?', 'Choose what each statement is.', [
        ('Pakistan became independent on 14 August 1947. (fact / opinion / claim)', 'fact'),
        ('Biryani is the tastiest dish in the world. (fact / opinion / claim)', 'opinion'),
        ('Local government is essential for effective service delivery. (fact / opinion / claim)', 'claim'),
        ('The Indus is the longest river in Pakistan. (fact / opinion / claim)', 'fact'),
        ('Raising the tax-to-GDP ratio would reduce Pakistan\'s dependence on loans. (fact / opinion / claim)', 'claim'),
        ('Winter is the nicest season. (fact / opinion / claim)', 'opinion'),
        ('Allama Iqbal delivered the Allahabad Address in 1930. (fact / opinion / claim)', 'fact'),
        ('Online education cannot fully replace classroom teaching. (fact / opinion / claim)', 'claim'),
        ('Blue is a more pleasant colour than green. (fact / opinion / claim)', 'opinion'),
        ('Investing in renewable energy would improve Pakistan\'s balance of payments. (fact / opinion / claim)', 'claim'),
    ]),
    mcq('CT2', 'Name the fallacy', 'Which fallacy does each statement commit?', [
        ('"I met two rude shopkeepers in Karachi, so Karachiites are rude."', ['hasty generalisation', 'ad hominem', 'slippery slope', 'bandwagon'], 0),
        ('"His argument on education is worthless; he failed his own exams."', ['ad hominem', 'false cause', 'straw man', 'either-or'], 0),
        ('"Either we ban social media or our youth will be ruined."', ['either-or', 'bandwagon', 'false cause', 'hasty generalisation'], 0),
        ('"If we raise the fee by ten rupees, soon nobody will be able to study."', ['slippery slope', 'straw man', 'ad hominem', 'bandwagon'], 0),
        ('"Millions watch this channel, so its news must be true."', ['bandwagon', 'false cause', 'either-or', 'straw man'], 0),
        ('"The new bridge opened and then the floods came; the bridge caused the floods."', ['false cause', 'slippery slope', 'hasty generalisation', 'ad hominem'], 0),
        ('"Supporters of family planning want to destroy family values."', ['straw man', 'bandwagon', 'false cause', 'either-or'], 0),
        ('"Look at these starving children; you must support my policy."', ['appeal to emotion', 'false cause', 'hasty generalisation', 'bandwagon'], 0),
    ]),
    write('CT3', 'Qualify the sweeping statement', 'Rewrite each statement so that it is careful and defensible.', [
        ('All politicians are corrupt.', 'Corruption is widespread among politicians, though many serve honestly.', []),
        ('Technology has solved every problem of education.', 'Technology has eased several problems in education, such as access to materials.', []),
        ('Foreign aid never helps developing countries.', 'Foreign aid often fails to help developing countries when it is poorly targeted.', []),
        ('Every student who uses social media fails.', 'Excessive use of social media can harm some students\' results.', []),
        ('Democracy always brings prosperity.', 'Democracy tends to support prosperity when institutions are strong.', []),
        ('Privatisation is the solution to every problem of state enterprises.', 'Privatisation can improve the performance of some loss-making state enterprises.', []),
    ], selfmark=True),
    written('CT4', 'Write a counter-argument and rebuttal', 'For the thesis "Pakistan should build more large dams", write (a) the strongest counter-argument in two or three sentences and (b) a rebuttal of three or four sentences. Then compare with the model and mark yourself out of 10.',
            """<p><b>(a) Counter-argument:</b> Critics argue that large dams are costly, take decades to complete, displace thousands of families and can harm downstream ecosystems such as the Indus delta. Smaller reservoirs and efficient irrigation might store or save water faster and more cheaply.</p>
<p><b>(b) Rebuttal:</b> These concerns are valid and must shape how dams are planned, with fair resettlement and environmental flows guaranteed. However, Pakistan's storage capacity covers only about a month of average river flow, far below what an agrarian economy exposed to floods and droughts needs. Small reservoirs and canal lining should complement large dams, not replace them; together they offer storage, flood control and cheap hydropower. On balance, the case for well-managed large dams remains strong.</p>
<p><b>Check yourself:</b> Did you state the objection fairly and in its strongest form? Did you concede what is true? Did your rebuttal use evidence, not just disagreement?</p>""", 10),
]))

# ---------------------------------------------------------------- Thesis workshop
CHAPTERS.append(chapter('thesis-workshop', 'Thesis statement workshop', """
<p>The thesis is the single most important sentence in your essay. It answers the question in one or two sentences, takes a clear position, and tells the examiner where the essay is going. Examiners often decide the band of an essay by the end of the introduction.</p>
<h3>A strong thesis is</h3>
<ul><li><b>Arguable</b>: a reasonable person could disagree.</li><li><b>Specific</b>: it names the main reasons or dimensions.</li>
<li><b>Responsive</b>: it answers exactly the question set, using its key terms.</li><li><b>One position</b>: not "there are pros and cons".</li></ul>
<h3>Five weak types</h3>
<div class="scroll"><table><thead><tr><th>Weak type</th><th>Example</th><th>Why it fails</th></tr></thead><tbody>
<tr><td>Announcement</td><td>"In this essay I will discuss terrorism."</td><td>No position</td></tr>
<tr><td>Fact</td><td>"Pakistan's population is growing."</td><td>Nothing to argue</td></tr>
<tr><td>Too broad</td><td>"Education is important for everything."</td><td>Cannot be proved in one essay</td></tr>
<tr><td>Fence-sitting</td><td>"Social media has advantages and disadvantages."</td><td>No answer to the question</td></tr>
<tr><td>Question</td><td>"Is democracy the best system?"</td><td>Asks instead of answering</td></tr></tbody></table></div>
<h3>A reliable formula</h3>
<p><i>Position on the question</i> + <i>because / since</i> + <i>two or three main reasons</i> (+ optional condition). Example: "Climate change is the greatest threat to Pakistan's security because it endangers water supplies, food production and economic stability, and the country's adaptive capacity remains weak."</p>
<h3>Matching the thesis to the type of question</h3>
<ul><li><b>Agree/disagree</b> ("Democracy is the best revenge"): say how far you agree and why.</li>
<li><b>Cause and effect</b> ("Causes of the energy crisis"): name the main causes in order of importance.</li>
<li><b>Problem and solution</b>: name the problem's root and the main remedies.</li>
<li><b>Abstract or philosophical</b> ("Silence is golden"): interpret the statement, then take a qualified stand ("Silence is golden when … , but … ").</li></ul>
<!--EX:TH1--><!--EX:TH2--><!--EX:TH3--><!--EX:TH4-->
""", [
    mcq('TH1', 'Choose the strongest thesis', 'Choose the best thesis for each essay question.', [
        ('"Is social media a blessing or a curse?"', ['Social media is a blessing when it is used to inform and organise citizens, but without digital literacy and regulation it becomes a curse that spreads misinformation and division.', 'In this essay, I will discuss social media.', 'Social media has many advantages and disadvantages.', 'Social media was invented in the twenty-first century.'], 0),
        ('"Causes of Pakistan\'s energy crisis"', ["Pakistan's energy crisis stems mainly from an expensive fuel mix, circular debt and weak governance of the power sector.", 'Energy is very important for every country.', 'There is load-shedding in Pakistan.', 'What are the causes of the energy crisis?'], 0),
        ('"Education is the key to national development"', ['Education is the key to national development because it raises productivity, strengthens democratic participation and reduces inequality, provided that it focuses on quality and not just enrolment.', 'Education is important.', 'Many children are out of school.', 'Education and development will be discussed below.'], 0),
        ('"Population: a blessing or a curse for Pakistan?"', ["Pakistan's young population is a potential blessing that is turning into a burden, because rapid growth is outpacing investment in education, health and jobs.", 'Population is a big topic.', "Pakistan's population is over two hundred million.", 'Population has both positive and negative aspects.'], 0),
        ('"Democracy is the best form of government"', ['Democracy is the best available form of government because it allows peaceful change of power and accountability, though it delivers only when institutions are strong.', 'There are many forms of government in the world.', 'Is democracy the best?', 'In this essay I will write about democracy.'], 0),
        ('"Water scarcity: Pakistan\'s looming crisis"', ['Water scarcity is Pakistan\'s most serious long-term threat because of low storage, wasteful irrigation and climate change, and only urgent reform of water management can avert it.', 'Water is life.', 'Pakistan has rivers.', 'Water scarcity will be discussed with its causes and effects.'], 0),
    ]),
    pick('TH2', 'Strong or weak?', 'Decide whether each sentence would work as a thesis.', [
        ('In this essay I will talk about corruption. (strong / weak)', 'weak'),
        ('Corruption persists in Pakistan because accountability is selective, salaries are low and processes are opaque. (strong / weak)', 'strong'),
        ('Pakistan is an agricultural country. (strong / weak)', 'weak'),
        ('Women\'s economic participation is essential for Pakistan\'s growth, and it requires safe transport, childcare and fair laws. (strong / weak)', 'strong'),
        ('Globalisation has pros and cons. (strong / weak)', 'weak'),
        ('Is technology making us lonely? (strong / weak)', 'weak'),
        ('Pakistan\'s foreign policy should balance its ties with China and the United States to maximise economic gains. (strong / weak)', 'strong'),
        ('Terrorism is bad for everyone everywhere. (strong / weak)', 'weak'),
        ('Local government, not centralised control, is the key to better public services in Pakistan. (strong / weak)', 'strong'),
        ('The essay will cover the history, causes and effects of inflation. (strong / weak)', 'weak'),
    ]),
    write('TH3', 'Rewrite the weak thesis', 'Turn each weak sentence into a strong thesis. Many answers are possible; compare with the model and mark yourself.', [
        ('In this essay I will discuss terrorism. (Topic: "Terrorism in Pakistan")', 'Terrorism in Pakistan has been fuelled by regional conflict, extremist narratives and weak policing, and it can be defeated only by combining security operations with education and justice reform.', []),
        ('Social media has advantages and disadvantages. (Topic: "Social media and democracy")', 'Social media strengthens democracy by giving citizens a voice, but without regulation and digital literacy it weakens democracy through misinformation and polarisation.', []),
        ('Inflation is a problem. (Topic: "Inflation in Pakistan")', 'High inflation in Pakistan results mainly from fiscal deficits, currency depreciation and supply shocks, and it hurts the poor most.', []),
        ('Education is important. (Topic: "The state of education in Pakistan")', "Pakistan's education system fails to prepare its youth because of low spending, poor teacher quality and an outdated curriculum.", []),
        ('Climate change is happening. (Topic: "Climate change and Pakistan")', 'Although Pakistan contributes little to global emissions, climate change threatens its water, food and economic security, so adaptation must become a national priority.', []),
        ('Women face problems. (Topic: "Empowering women in Pakistan")', "Empowering women through education, economic opportunity and legal protection is essential for Pakistan's development.", []),
    ], selfmark=True),
    practice('TH4', 'Write a thesis for ten past-paper style topics', 'Write a one- or two-sentence thesis for each topic. Then compare with the sample theses.', items=[
        'Democracy is the best revenge.', 'The role of youth in nation building.', 'Pakistan\'s economic dependence on foreign loans.', 'Science and religion: conflict or harmony?',
        'The impact of globalisation on developing countries.', 'Silence is golden.', 'The future of artificial intelligence and jobs.', 'Is the United Nations still relevant?',
        'Accountability: the cornerstone of good governance.', 'Rising extremism and its remedies.'],
        model="""<ol><li>Democracy is the best revenge because it replaces violence with votes and lets the people punish failure peacefully, yet it delivers only when parties respect its rules.</li>
<li>Youth can build Pakistan only if the state turns its demographic bulge into a skilled, employed and engaged generation through education, jobs and civic participation.</li>
<li>Pakistan's dependence on foreign loans reflects a narrow tax base and weak exports; without structural reform, borrowing will keep eroding economic sovereignty.</li>
<li>Science and religion are largely complementary: science explains how the world works, while religion addresses meaning and ethics, and conflict arises mainly from misreading either.</li>
<li>Globalisation has opened markets and technology to developing countries, but its benefits reach only those with strong institutions and skilled workers.</li>
<li>Silence is golden when it reflects restraint and listening, but it becomes complicity when it ignores injustice.</li>
<li>Artificial intelligence will destroy some jobs and create others; countries that invest in skills and adaptation will gain, while others will lose.</li>
<li>The United Nations remains relevant as a forum and humanitarian actor, but its credibility depends on reform of the Security Council.</li>
<li>Accountability is the cornerstone of good governance because it deters corruption and builds trust, but only if it is impartial and applied to all.</li>
<li>Extremism grows from poor education, injustice and unchecked hate speech, so its remedy must combine law enforcement with reform of curriculum and justice.</li></ol>"""),
]))

# ---------------------------------------------------------------- Model outlines
OUTLINES = [
 ('Climate change: Pakistan\'s greatest challenge', """<ol type="I"><li>Introduction: Pakistan among the countries most vulnerable to climate change despite its small share of global emissions. <b>Thesis:</b> Climate change is Pakistan's greatest challenge because it threatens water, food, health and the economy at once, while the country's capacity to adapt remains weak.</li>
<li>Understanding climate change and Pakistan's vulnerability (geography, glaciers, dependence on the Indus, agrarian economy)</li>
<li>Manifestations: floods (2010, 2022), heatwaves, droughts, glacial lake outbursts, sea intrusion in the delta</li>
<li>Threat to water security: glacier melt, erratic monsoon, low storage</li>
<li>Threat to food security: crop losses, livestock deaths, rising food prices</li>
<li>Economic costs: damage to infrastructure, debt, lost growth</li>
<li>Human costs: health, displacement, poverty, effect on women and children</li>
<li>Counter-argument: terrorism, debt or population as bigger challenges; rebuttal: climate change multiplies all of them</li>
<li>Way forward: adaptation (early warning, resilient infrastructure, storage), mitigation (renewables), finance (loss and damage fund), governance (implement the national climate policy), public awareness</li>
<li>Conclusion: restate thesis; urgency and hope</li></ol>"""),
 ('Education is the solution to Pakistan\'s problems', """<ol type="I"><li>Introduction. <b>Thesis:</b> Quality education is the most durable solution to Pakistan's economic, social and political problems, but only if reform targets quality, equity and relevance rather than enrolment figures alone.</li>
<li>State of education: out-of-school children, low learning outcomes, gender and regional gaps, multiple systems (public, private, madrassa)</li>
<li>Education and the economy: productivity, skills, innovation, exports</li>
<li>Education and society: health, population control, tolerance, women's empowerment</li>
<li>Education and politics: informed voters, accountability, democracy</li>
<li>Counter-argument: education alone cannot solve problems without jobs, security and good governance; rebuttal: it is the foundation that makes other reforms possible</li>
<li>Obstacles: low spending, teacher quality, outdated curriculum, governance, poverty</li>
<li>Recommendations: raise spending, teacher training and merit, curriculum for critical thinking, technical education, girls' schooling, public-private partnership</li>
<li>Conclusion</li></ol>"""),
 ('Social media: a blessing or a curse?', """<ol type="I"><li>Introduction. <b>Thesis:</b> Social media is a blessing when it informs, connects and empowers, but without digital literacy and sensible regulation it becomes a curse; the outcome depends on how societies use it.</li>
<li>Blessings: access to information, voice for the marginalised, business and jobs, education, disaster relief and activism</li>
<li>Curses: misinformation and fake news, hate speech and polarisation, cyberbullying, privacy violations, addiction and mental health</li>
<li>The Pakistani context: youth population, rising internet use, rumours and mob violence, digital economy</li>
<li>Counter-argument: bans as the solution; rebuttal: bans hurt freedom and the economy and are easily bypassed</li>
<li>Way forward: digital literacy in schools, fact-checking, balanced laws protecting rights, platform accountability, self-discipline</li>
<li>Conclusion</li></ol>"""),
 ('Water scarcity in Pakistan', """<ol type="I"><li>Introduction. <b>Thesis:</b> Pakistan is heading towards severe water scarcity mainly because of poor management rather than a lack of water, so reform of storage, irrigation and governance is urgent.</li>
<li>The scale of the problem: falling per capita availability, groundwater depletion</li>
<li>Causes: low storage capacity, flood irrigation and canal losses, population growth, climate change, pollution, underpriced water, interprovincial distrust</li>
<li>Effects: agriculture and food security, health, urban shortages, conflict</li>
<li>Counter-argument: India's upstream projects as the main cause; rebuttal: important but secondary to internal mismanagement</li>
<li>Solutions: new storage (large and small), lining canals, drip and sprinkler irrigation, water pricing, groundwater regulation, rainwater harvesting, implementing the national water policy, awareness</li>
<li>Conclusion</li></ol>"""),
 ('Accountability: the cornerstone of good governance', """<ol type="I"><li>Introduction. <b>Thesis:</b> Accountability is the cornerstone of good governance because it deters abuse of power and builds public trust, but in Pakistan it has often been selective, which has weakened both governance and faith in institutions.</li>
<li>Meaning of accountability and good governance</li>
<li>Forms: political (elections, parliament), legal (courts, anti-corruption bodies), administrative (audit, Public Accounts Committee), social (media, civil society)</li>
<li>Why accountability matters: deterrence, efficiency, rule of law, investment, legitimacy</li>
<li>Pakistan's experience: institutions, achievements, shortcomings (selectivity, delays, political use)</li>
<li>Counter-argument: strict accountability paralyses officials; rebuttal: fair, rules-based accountability protects honest officers</li>
<li>Reforms: independence of accountability bodies, speedy trials, transparency and right to information, e-governance, protection of whistle-blowers</li>
<li>Conclusion</li></ol>"""),
 ('Women\'s empowerment and national development', """<ol type="I"><li>Introduction. <b>Thesis:</b> Pakistan cannot achieve sustained development while half its population is held back; empowering women through education, economic opportunity, legal protection and political participation is therefore a national necessity.</li>
<li>Meaning of empowerment: choice, voice and opportunity</li>
<li>Current status: literacy gap, low labour-force participation, health indicators, violence, representation</li>
<li>Why it matters: economic growth, healthier and educated families, better governance, social harmony; Islamic teachings and the Quaid's vision</li>
<li>Obstacles: social norms, mobility and safety, legal gaps and weak enforcement, poverty</li>
<li>Counter-argument: empowerment as a threat to family values; rebuttal: educated, working women strengthen families</li>
<li>Way forward: girls' education, skills and finance, safe transport and workplaces, enforcement of laws, inheritance rights, representation, media role</li>
<li>Conclusion</li></ol>"""),
]
CHAPTERS.append(chapter('model-outlines', 'Model outlines for common essay themes', """
<p>The outline is where most CSS essays are won or lost. Below are six model outlines on themes that appear again and again in the paper. Study how each one: states a clear thesis in the introduction; uses headings that are arguments, not single words; moves from understanding the problem to its causes, effects and solutions; includes a counter-argument; and ends with practical recommendations.</p>
<p class="note">Do not memorise these outlines to reproduce them. The examiner rewards an outline that answers the exact question set. Use them to learn the shape, then build your own.</p>
""" + ''.join(f'<h3>{t}</h3>{o}' for t, o in OUTLINES) + """
<h3>A checklist for every outline</h3>
<ul><li>Does the introduction contain a one-sentence thesis that answers the question?</li><li>Is every heading a claim or a clear sub-topic, not a single word?</li>
<li>Do the headings follow a logical order (definition → problem → causes → effects → counter-argument → solutions)?</li><li>Is there at least one counter-argument with a rebuttal?</li>
<li>Are the recommendations specific and practical?</li><li>Is the outline about one page, with 8 to 12 main headings?</li></ul>
<!--EX:MO1--><!--EX:MO2-->
""", [
    written('MO1', 'Outline a past-paper style topic', 'Make a full outline (8 to 12 headings) for: "Pakistan\'s energy crisis: causes and solutions". Then compare with the model and mark yourself out of 10 using the checklist above.',
            """<ol type="I"><li>Introduction. <b>Thesis:</b> Pakistan's energy crisis stems from an expensive, import-dependent fuel mix, circular debt and weak sector governance, and it can be solved only by shifting to local and renewable sources and reforming the power sector's finances.</li>
<li>Understanding the crisis: shortages, high tariffs, load-shedding, gas shortfalls</li>
<li>Cause 1: imported fuels and exposure to oil and LNG prices</li><li>Cause 2: circular debt, line losses and theft, poor recovery</li>
<li>Cause 3: capacity payments and costly contracts</li><li>Cause 4: governance: political tariffs, weak regulation, lack of planning</li>
<li>Effects: industry closures, unemployment, inflation, poverty, fiscal burden</li>
<li>Counter-argument: building more capacity is the answer; rebuttal: the problem is cost and governance, not only capacity</li>
<li>Solutions: renewables (solar, wind, hydro), local coal and gas, cutting line losses, reforming distribution companies, cost-reflective but targeted tariffs, energy conservation, regional energy trade</li>
<li>Conclusion</li></ol>""", 10),
    practice('MO2', 'Outline five more topics', 'Make an outline for each topic, using the checklist. If you can, ask a teacher to check one.', items=[
        'Terrorism and extremism: causes and remedies', 'The role of the media in a democracy', 'Population growth: a ticking time bomb',
        'Artificial intelligence: opportunities and threats for Pakistan', 'Corruption: the mother of all evils']),
]))
