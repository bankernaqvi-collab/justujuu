"""PPSC Advertisement 14/2026 page (rewritten 29 Dec 2026). build.py keeps the posts (PP14_POSTS) and calls body().
Rules (fee, marking, pass mark, ratios, age date) are PPSC's Important Instructions to Candidates (English version of 8 October 2026) and the
syllabuses PPSC put up on 21 December 2026, both as reported by the press: ppsc.gop.pk cannot be opened from the build machine.
Parts marked data-until hide themselves after the last date. The checker counts age on 1 January 2027 (PPSC: 1 January of the exam year, and here
also the closing date)."""
import json

CLOSE = '2027-01-01'
# checker: post -> (qualification codes that fit, places: '' = all Punjab)
QUALS = [('inter', 'Intermediate (FA, FSc, ICS, ICom), 2nd division'), ('grad', 'Bachelor’s degree (any subject), 2nd division'),
         ('com', '16 years in Commerce, Finance or Accounting (MCom, BCom Hons)'), ('soc', 'Master’s in Social Work, Social Welfare, Sociology or Rural Sociology'),
         ('agr', 'BSc (Hons) Agriculture: Entomology or Plant Pathology'), ('it', 'Master’s in IT or Computer Science'), ('gis', 'Master’s in GIS, Remote Sensing or Geo-Informatics'),
         ('sta', 'MPhil or PhD in Statistics, Mathematics or Economics'), ('oth', 'Master’s or 16 years in another subject')]
_ALL = [q[0] for q in QUALS]
_GRAD = [q for q in _ALL if q != 'inter']
NEEDS = {210: ['sta'], 211: ['agr'], 212: ['com'], 213: _ALL, 214: _GRAD, 215: _ALL, 216: _GRAD, 217: _ALL, 218: _ALL, 219: ['soc'], 220: _GRAD, 221: _ALL, 222: ['gis'], 223: ['it']}
PLACE = {215: 'rwp', 216: 'mul', 217: 'mul', 218: 'mul', 221: 'mur'}
ALSO = {210: 'MPhil holders also need three years’ experience of crop-cut data and sample surveys', 213: 'English shorthand 80 and typing 35 words a minute', 214: 'typing 25 words a minute', 215: 'typing 25 words a minute and MS Office',
        217: 'English shorthand 70 and typing 35 words a minute, and MS Office', 218: 'typing 25 words a minute and MS Office', 221: 'typing 25 words a minute and MS Office',
        222: 'one year’s experience in GIS programming', 223: 'one year’s experience in networking or a data centre'}
C = 'mcqs/computer-science-for-css/'
PREP = {
 'ga': [('exams/ppsc-assistant-general-ability-2027.html', 'General Ability mock')],
 'jc': [('exams/ppsc-junior-clerk-2027.html', 'Junior Clerk mock'), ('typing-test.html', 'Typing test')],
 'acc': [('exams/ppsc-accounts-officer-2027.html', 'Accounts / Audit Officer mock'), ('accountancy-auditing-css.html', 'Deeper notes')],
 'prob': [('exams/ppsc-probation-parole-officer-2027.html', 'Probation Officer mock'), ('mcqs/social-work-and-probation.html', 'Social Work notes')],
 'type': [('typing-test.html', 'Typing test')],
 'stat': [('exams/css-statistics.html', 'Statistics practice'), ('statistics-css.html', 'Statistics notes')],
 'agri': [('exams/css-agriculture-forestry.html', 'Agriculture practice'), ('mcqs/agriculture-and-forestry-for-css/horticulture-floriculture-and-landscaping-pests-diseases.html', 'Pests and diseases')],
 'gis': [('mcqs/geography-for-css/the-paper-nature-and-scope-of-geography-the-earth-in-space.html', 'Maps, GIS and remote sensing'), ('mcqs/town-planning-and-urban-management-for-css/urban-information-systems-gis-remote-sensing-surveys-spss.html', 'Urban GIS')],
 'net': [(C + 'computer-communications-and-networks-layers-physical-and.html', 'Networks'), (C + 'operating-systems-processes-threads-scheduling.html', 'Operating systems'), ('exams/css-computer-science-paper-2.html', 'Computer Science practice')],
}
PART = {'stat': 'Covers statistics at degree level; there is no full mock for this post.', 'agri': 'Covers general agriculture and a section on pests and diseases; entomology and plant pathology need your own textbooks too.',
        'gis': 'Covers the basics only; use your GIS textbooks for the rest.', 'net': 'Covers networks, operating systems and databases at degree level; there is no full mock for this post.',
        'type': 'Typing only: there is no shorthand practice on the site yet.'}
SUBJ = {'General Knowledge': 'mcqs/general.html', 'Pakistan Studies': 'mcqs/pakistan-studies.html', 'Current Affairs': 'mcqs/current-affairs.html', 'Islamic Studies': 'mcqs/islamic-studies.html', 'Geography': 'mcqs/geography.html',
        'Basic Mathematics': 'mcqs/basic-mathematics.html', 'English': 'mcqs/english.html', 'Urdu': 'mcqs/urdu.html', 'Everyday Science': 'mcqs/everyday-science.html', 'Basic Computer Studies': 'mcqs/computer-science-and-information-technology.html'}
FAQ = [
 ('What is the last date to apply?', 'Friday 1 January 2027, online on ppsc.gop.pk. Do not wait for the last evening: the site can be slow and the fee must be paid before the form can be finished.'),
 ('What is the fee?', 'Rs 600 for each post. Persons with disabilities pay no fee. A fee paid for one post cannot be moved to another and is not returned.'),
 ('Can I apply for more than one post?', 'Yes, if you meet the conditions of each. Every post needs its own application and its own fee.'),
 ('Can I apply from another district for the Junior Clerk posts?', 'No. The Rawalpindi, Multan and Murree posts are each for candidates with the domicile of that district only.'),
 ('Is there negative marking?', 'Yes. PPSC takes off 0.25 of a mark for each wrong answer. A question left blank costs nothing.'),
 ('How many marks do I need?', '40% is the pass mark, but passing is not enough: PPSC calls the highest scorers, five for each seat, to the interview. For typing and shorthand posts, about twenty for each seat are first called to the skill test.'),
 ('When is the test?', 'PPSC has not given a date. It puts the schedule on its website at least seven days before the test and sends an SMS and an email. Nothing comes by post: you download the admission letter yourself.'),
 ('On which date is my age counted?', 'On 1 January 2027. One day over the limit makes you ineligible.'),
 ('Are these permanent jobs?', 'No. All the posts are on contract, for three or five years depending on the post.'),
]

def body(e, tbl, paths, posts, total, WA, wa, yt, ga):
    def links(k): return ' · '.join(f'<a class="prepok" href="{u}">✓ {e(l)}</a>' for u, l in PREP[k])
    for k in PREP:
        for u, _ in PREP[k]:
            if u.startswith('mcqs/') and u.count('/') == 2: assert u in paths, 'ppsc14_page: no such topic ' + u
    assert {p[0] for p in posts} == set(NEEDS)
    rows = [[str(n), f'<a href="#post-{n}"><b>{e(t)}</b></a><br><span class="note">{e(d)}</span>', f'BS-{b}', str(c), e(dom), links(k)] for n, cs, d, t, b, c, q, a, ct, dom, ql, ts, k in posts]
    det = ''.join(
        f'<details id="post-{n}"><summary><b>{n}. {e(t)}</b> · BS-{b} · {c} post{"s" if c > 1 else ""}</summary><ul>'
        f'<li><b>Department:</b> {e(d)}</li><li><b>Case:</b> {e(cs)}</li><li><b>Seats:</b> {e(", ".join(f"{l} {x}" for l, x in q))}</li>'
        f'<li><b>Qualification:</b> {e(ql)}</li><li><b>Age:</b> {lo} to {hi} years (up to {hi + 5} for men and {hi + 8} for women with general relaxation)</li>'
        f'<li><b>Domicile:</b> {e(dom)}</li><li><b>Contract:</b> {e(ct)}</li><li><b>Test:</b> {e(ts)}</li>'
        f'<li><b>Prepare on Justujuu:</b> {links(k)}' + (f' <span class="note">{e(PART[k])}</span>' if k in PART else '') + '</li></ul></details>'
        for n, cs, d, t, b, c, q, (lo, hi), ct, dom, ql, ts, k in posts)
    data = [{'n': n, 't': t, 'd': d, 'b': b, 'c': c, 'lo': lo, 'hi': hi, 'q': NEEDS[n], 'p': PLACE.get(n, ''), 'a': ALSO.get(n, ''), 'l': PREP[k][0]} for n, cs, d, t, b, c, q, (lo, hi), ct, dom, ql, ts, k in posts]
    qopt = ''.join(f'<option value="{k}">{e(l)}</option>' for k, l in QUALS)
    ca = [x for x in ga['Current Affairs'] if x[0].startswith(('Evolving Situation', 'Pakistan Current Affairs 2026'))]
    ga = {**ga, 'Current Affairs': ca or ga['Current Affairs']}
    sub = tbl(['Subject', 'Practise'], [[f'<b><a href="{SUBJ[k]}">{e(k)}</a></b>', ' · '.join(f'<a href="{p}">{e(nm)}</a>' for nm, p in ga[k][:3])] for k in SUBJ if k in ga])
    assert set(ga) == set(SUBJ), set(ga) ^ set(SUBJ)
    faq = ''.join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(x)}</p></details>' for q, x in FAQ)
    js = """<script>(function(){var P=__D__,$=function(i){return document.getElementById(i)},R=$('cares');
function H(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;')}
function run(){var y=+$('cay').value,m=+$('cam').value,d=+$('cad').value,g=$('cag').value,h=$('cah').value,q=$('caq').value;
if(!y||!m||!d||!g||!h||!q){R.innerHTML='<p class="note">Fill in all the boxes to see your posts.</p>';return}
var t=new Date(y,m-1,d);if(t.getMonth()!==m-1){R.innerHTML='<p class="ttclash"><b>Please check the date of birth.</b></p>';return}
if(h==='out'){R.innerHTML='<p class="ttclash"><b>You need a Punjab domicile</b> for every post in this advertisement.</p>';return}
var age=2027-y-((m>1||d>1)?1:0),exact=(m===1&&d===1),ok=[],no=[];
P.forEach(function(x){if(x.q.indexOf(q)<0)return;var up=x.hi+(g==='f'?8:5),why='';
if(x.p&&x.p!==h)why='for the domicile of '+({rwp:'Rawalpindi',mul:'Multan',mur:'Murree'})[x.p]+' only';
else if(age<x.lo)why='you must be at least '+x.lo;
else if(age>up||(age===up&&!exact))why='your age limit is '+up;
(why?no:ok).push([x,why])});
R.innerHTML='<p>Your age on 1 January 2027: <b>'+age+'</b> years.</p>'+(ok.length?'<p class="ttok"><b>You appear to fit '+(ok.length===1?'this post':'these posts')+':</b></p><ul class="ttlist calist">'+ok.map(function(o){var x=o[0];return'<li><b><a href="#post-'+x.n+'">'+x.n+'. '+H(x.t)+'</a></b><span>BS-'+x.b+' · '+x.c+(x.c>1?' posts':' post')+' · '+H(x.d)+'</span>'+(x.a?'<span>You also need: '+H(x.a)+'</span>':'')+'<a href="'+x.l[0]+'">'+H(x.l[1])+'</a></li>'}).join('')+'</ul>':'<p class="ttclash"><b>No post in this advertisement fits these details.</b></p>')+
(no.length?'<details class="faq"><summary>Posts that match your degree but not your age or domicile</summary><ul>'+no.map(function(o){return'<li>'+o[0].n+'. '+H(o[0].t)+': '+H(o[1])+'</li>'}).join('')+'</ul></details>':'')}
var o='<option value="">Year</option>';for(var i=2010;i>1970;i--)o+='<option>'+i+'</option>';$('cay').innerHTML=o;o='<option value="">Day</option>';for(i=1;i<32;i++)o+='<option>'+i+'</option>';$('cad').innerHTML=o;
$('caform').addEventListener('change',run);R.addEventListener('click',function(ev){var a=ev.target.closest('a[href^="#post-"]');if(a){var x=$(a.getAttribute('href').slice(1));if(x)x.open=true}});
function op(){var x=/^#post-\\d+$/.test(location.hash)&&$(location.hash.slice(1));if(x){x.open=true}}window.addEventListener('hashchange',op);op();
var n=new Date(),p=function(v){return(v<10?'0':'')+v},td=n.getFullYear()+'-'+p(n.getMonth()+1)+'-'+p(n.getDate());
document.querySelectorAll('[data-until]').forEach(function(x){if(td>x.getAttribute('data-until'))x.hidden=true});document.querySelectorAll('[data-from]').forEach(function(x){if(td>=x.getAttribute('data-from'))x.hidden=false});run()})();</script>""".replace('__D__', json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    months = ''.join(f'<option value="{i}">{m}</option>' for i, m in enumerate('January February March April May June July August September October November December'.split(), 1))
    return f"""<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › <a href="job-tests.html">Job tests</a> › PPSC Advertisement 14/2026</p>
<h1>PPSC Jobs 2026: Advertisement No. 14/2026 ({total} Posts, Last Date 1 January 2027)</h1><p>The Punjab Public Service Commission has advertised {total} contract posts: Junior Clerks for Rawalpindi, Multan and Murree, Probation and Parole Officers, Accounts and Audit Officers, Assistants, Stenographers, Civil Defence Officers and specialist posts. This page shows which posts you can apply for, how to apply, how PPSC marks the test, and free practice for it.</p>
<div class="btns"><a class="btn red" href="#check" data-until="{CLOSE}">Can I apply?</a><a class="btn ghost" href="#prep">Practise for the test</a><a class="btn ghost" href="#posts">All posts</a><a class="btn ghost" href="https://www.ppsc.gop.pk" target="_blank" rel="noopener">ppsc.gop.pk</a></div></div></section>
<section class="band"><div class="wrap prose" style="max-width:1000px"><div class="facts"><div class="fact"><span>Last date</span><b>Friday 1 January 2027</b></div><div class="fact"><span>Fee</span><b>Rs 600 for each post</b></div><div class="fact"><span>Written test</span><b>100 MCQs, 90 minutes</b></div><div class="fact"><span>Wrong answer</span><b>0.25 mark off</b></div><div class="fact"><span>Pass mark</span><b>40%</b></div><div class="fact"><span>Test date</span><b>Not announced yet</b></div></div>
<div class="sumbox" data-from="2027-01-02" hidden><p><b>Applications have closed.</b> The written test comes next. PPSC will put the schedule on its website at least seven days before the test, so begin now with the <a href="#prep">practice for your post</a>.</p></div></div></section>
<section class="band soft" id="check" data-until="{CLOSE}"><div class="wrap prose" style="max-width:1000px"><h2>Can I apply? Check your posts</h2><p>Fill in five things and see the posts that fit you. Nothing you enter leaves your phone.</p>
<div class="caform" id="caform"><label class="wide">Date of birth (as on your Matric certificate)<span class="dob"><select id="cad" aria-label="Day of birth"></select><select id="cam" aria-label="Month of birth"><option value="">Month</option>{months}</select><select id="cay" aria-label="Year of birth"></select></span></label>
<label>I am<select id="cag"><option value="">Choose</option><option value="m">A man</option><option value="f">A woman</option></select></label>
<label>My domicile is<select id="cah"><option value="">Choose</option><option value="rwp">District Rawalpindi</option><option value="mul">District Multan</option><option value="mur">District Murree</option><option value="oth">Another district of Punjab</option><option value="out">Outside Punjab</option></select></label>
<label class="wide">My highest qualification<select id="caq"><option value="">Choose</option>{qopt}</select></label></div>
<div id="cares" aria-live="polite"><p class="note">Fill in all the boxes to see your posts.</p></div>
<p class="note">This is a guide, not PPSC’s decision. It uses the general age relaxation (5 years for men, 8 for women). Serving government employees and persons with disabilities may have other rules. Transgender candidates may apply too: see PPSC’s eligibility criteria for the age limit. Check your case on ppsc.gop.pk before you pay.</p></div></section>
<section class="band" id="apply" data-until="{CLOSE}"><div class="wrap prose" style="max-width:1000px"><h2>How to apply before Friday</h2><ol>
<li><b>Open the correct site:</b> <a href="https://www.ppsc.gop.pk" target="_blank" rel="noopener">www.ppsc.gop.pk</a>. The address ends in .gop.pk. Read the eligibility criteria of your case there; PPSC put them up on 21 December.</li>
<li><b>Get your PSID:</b> a 17-digit payment number made by the PPSC site for that post.</li>
<li><b>Pay Rs 600:</b> by bank app, ATM, JazzCash, Easypaisa or UPaisa, or at a 1Link bank branch. The amount appears by itself, so add nothing to it. Cheques, drafts and the old challan are not accepted.</li>
<li><b>Fill in the form in stages:</b> profile, payment, photograph, qualifications, service record, final submission. It saves as you go.</li>
<li><b>Use your own mobile number and email.</b> They cannot be changed later, and every message about the test goes to them. Do not use an agent’s.</li>
<li><b>Submit, then save both numbers:</b> the application number and the token number. You can still correct other details until the last date.</li></ol>
<h3>Papers to have ready</h3><ul><li>A valid CNIC</li><li>Matric certificate (date of birth) and certificates of your later degrees, with marks as obtained / total or a percentage. A CGPA alone is not accepted.</li><li>Domicile issued by 1 January, or proof that you had applied for it by then</li><li>For government servants: permission or NOC from the department, issued or applied for by 1 January</li><li>For the special persons quota: the disability certificate, issued by 1 January</li></ul></div></section>
<section class="band soft" id="prep"><div class="wrap" style="max-width:1000px"><h2>Practise for your test</h2><p>Each mock is timed like the real paper and takes off 0.25 for a wrong answer, so the score you see is close to how PPSC counts.</p>
<div class="prepgrid">
<a class="prepcard" href="exams/ppsc-junior-clerk-2027.html"><b>Junior Clerk mock test</b><span>Rawalpindi, Multan and Murree (76 posts): General Ability 80%, MS Office and computer 20%</span><em>Start the mock ›</em></a>
<a class="prepcard" href="exams/ppsc-probation-parole-officer-2027.html"><b>Probation / Parole Officer mock test</b><span>73 posts: Social Work 30%, Sociology 30%, General Ability 40%</span><em>Start the mock ›</em></a>
<a class="prepcard" href="exams/ppsc-accounts-officer-2027.html"><b>Accounts / Audit Officer mock test</b><span>63 posts: audit, accounts and finance</span><em>Start the mock ›</em></a>
<a class="prepcard" href="exams/ppsc-assistant-general-ability-2027.html"><b>General Ability mock test</b><span>Assistant (Lahore and Multan) and Civil Defence Officer (22 posts): ten subjects</span><em>Start the mock ›</em></a>
<a class="prepcard" href="mcqs/social-work-and-probation.html"><b>Social Work and probation laws</b><span>Notes and MCQs for the Probation Officer paper and interview</span><em>Read and practise ›</em></a>
<a class="prepcard" href="typing-test.html"><b>Typing speed test</b><span>Junior Clerk and Assistant (Lahore) 25 words a minute; Stenographer 35</span><em>Test your speed ›</em></a>
</div>
<div class="prose" style="margin-top:30px"><h3>General Ability, subject by subject</h3><p>This part comes in the Junior Clerk, Assistant, Civil Defence and Probation Officer papers. Take the mock once, see your weakest subjects, and give those the first hour of each day.</p>{sub}
<h3>How the marking works</h3>{tbl(["In a 100-MCQ paper", "Marks"], [["70 right, 30 wrong", "70 − 7.5 = <b>62.5</b>"], ["70 right, 10 wrong, 20 left blank", "70 − 2.5 = <b>67.5</b>"], ["45 right, 55 wrong", "45 − 13.75 = <b>31.25</b>, below the pass mark"]])}
<p>If you can rule out one or two of the four options, a guess is worth making. A completely blind guess gains almost nothing on average, so spend that time on questions you can work out.</p>
<h3>After the written test</h3><ul><li><b>Junior Clerk and Assistant (Board of Revenue, Lahore):</b> an English typing test for about twenty candidates a seat. Junior Clerks who pass it also take a computer proficiency test.</li><li><b>Stenographer:</b> the shorthand test comes first, then typing and proficiency.</li><li><b>Interview:</b> five candidates for each seat, taken in order of marks.</li><li>Shorthand, typing and proficiency tests are held only in Lahore.</li></ul></div></div></section>
<section class="band" id="posts"><div class="wrap" style="max-width:1000px"><h2>All posts at a glance</h2>
{tbl(["Sr.", "Post and department", "Scale", "Posts", "Domicile", "Prepare on Justujuu"], rows + [["", "<b>Total</b>", "", f"<b>{total}</b>", "", ""]])}
<h2 style="margin-top:26px">Post by post: qualification, seats, age and test</h2><p class="note">Tap a post to see the details.</p>
{det}
<h2 style="margin-top:26px">Other conditions</h2><ul>
<li>A claimed equivalent qualification needs an HEC or departmental equivalence certificate.</li>
<li>Private-sector experience counts only from a firm registered with SECP, the Registrar of Firms or another regulator.</li>
<li>Seats for children of BOR employees are for children of serving or retired employees in BS-1 to 5, Junior Clerks and Patwaris; unfilled seats go to open merit.</li>
<li>Federal government employees get no age concession for their federal service.</li></ul></div></section>
<section class="band soft" id="faq"><div class="wrap prose" style="max-width:900px"><h2>Questions candidates ask</h2>{faq}
<p class="notice">Posts, seats and qualifications are from PPSC Advertisement No. 14/2026, published on 17 December 2026. The fee, marking and calling ratios are from PPSC’s Important Instructions to Candidates (October 2026), as reported in the press. Always confirm on <a href="https://www.ppsc.gop.pk" target="_blank" rel="noopener">ppsc.gop.pk</a> before you apply.</p></div></section>
{js}{wa}{yt}"""
