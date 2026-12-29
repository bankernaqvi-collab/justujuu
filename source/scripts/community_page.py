"""Justujuu Community (owner's directions, 29 Dec 2026): the fixed pages (rules, ask, my discussions, moderation desk) and the page
frame the server uses for discussions. Discussions themselves are not files: netlify/functions/community.mjs builds them from Firestore."""
import json, os, re

RULES = '''<section class="band pagehead"><div class="wrap"><p class="crumb"><a href="index.html">Home</a> › Community rules</p><h1>Justujuu Community rules</h1><p>How the community works, what the labels mean, and what is not published.</p></div></section>
<section class="band"><div class="wrap prose" style="max-width:820px">
<h2>How it works</h2>
<ul><li>Anyone can read. You need a free Justujuu account to post, comment or mark an answer as useful.</li>
<li>You choose a username. Your real name and email are never shown.</li>
<li>A person from the Justujuu team reads every question, answer, comment and edit before it appears. If something is not published, you see the reason in My discussions.</li>
<li>You can edit or withdraw your own posts. The change appears after it is checked.</li>
<li>English, Urdu and Roman Urdu are all welcome.</li></ul>
<h2>What the labels mean</h2>
<table class="stack"><thead><tr><th>Label</th><th>Meaning</th></tr></thead><tbody>
<tr><td data-l="Label"><span class="cf-lab of">Official Justujuu Response</span></td><td data-l="Meaning">Written by the Justujuu team.</td></tr>
<tr><td data-l="Label"><span class="cf-lab ex">Expert answer</span></td><td data-l="Meaning">Written by a member whose qualification or service the team has checked. The field is shown on the label. It is still that person’s own answer.</td></tr>
<tr><td data-l="Label"><span class="cf-lab tr">Trusted contributor</span></td><td data-l="Meaning">A member with a record of careful posts.</td></tr>
<tr><td data-l="Label"><b>Accepted</b></td><td data-l="Meaning">The person who asked found this answer the most useful. It does not mean that Justujuu has confirmed it.</td></tr>
<tr><td data-l="Label">No label</td><td data-l="Meaning">A student’s own opinion. We check it for conduct, not for accuracy, so confirm important facts from an official source.</td></tr></tbody></table>
<h2>Write posts that help</h2>
<ul><li>Search first. Your question may already have an answer.</li><li>Put the real question in the title.</li><li>Say how you know: a book and page, a law and section, or an official website.</li>
<li>When you describe an exam or interview, say what happened to you, and keep other people’s names out of it.</li></ul>
<h2>Challenge an answer</h2><p>If you think the answer to one of our MCQs is wrong, press <b>Challenge answer</b> under it and give your source. The team checks it and publishes its finding: corrected, or stands, with the reason.</p>
<h2 id="not-allowed">What is not published</h2>
<ul><li>Political campaigning and party propaganda</li><li>Religious hatred and sectarian argument</li><li>Personal attacks, harassment and defamation</li><li>Advertisements and academy promotion</li>
<li>Phone numbers, email addresses, CNIC numbers and other contact details</li><li>Allegations against a person or an institution without proof</li><li>Confidential government information</li>
<li>Leaked papers and cheating material</li><li>Pirated books and other people’s copyrighted work</li><li>Misleading job, admission or scholarship offers</li><li>Posts with nothing to do with study, exams or careers</li></ul>
<p>Academic discussion of politics, religion, governance and public policy is welcome.</p>
<h2>If the rules are broken</h2><p>A post can be rejected or removed. A member can be warned, suspended for some days or, for serious or repeated cases, banned. The member is told the reason. Use <b>Report</b> under any post that breaks these rules. To question a decision, write to us through the <a href="feedback.html#private">Feedback page</a>.</p>
<div class="btns"><a class="btn red" href="/community">Go to the community</a></div></div></section>'''

HEAD = '<section class="band pagehead"><div class="wrap cf-w"><p class="crumb"><a href="/index.html">Home</a> › <a href="/community">Community</a> › {0}</p><h1>{0}</h1><p>{1}</p></div></section>\n<section class="band"><div class="wrap cf-w"><div id="{2}"><p class="note">Loading…</p></div></div></section>'


def write_all(page, write, src, lib, domain, ver, fc):
    js = lambda *f: ''.join(f'<script src="assets/{x}.js?v={ver}" defer></script>' for x in f)
    write('community-rules.html', page('community-rules.html', 'Justujuu Community Rules: Posting, Labels and Moderation | Justujuu',
          'How the free Justujuu student community works: usernames, approval of every post, expert and official labels, challenging an MCQ answer, and what is not published.', RULES, 'community'))
    write('community-ask.html', page('community-ask.html', 'Ask or Start a Discussion | Justujuu Community', 'Send a question, an exam experience or a topic to the Justujuu Community.',
          HEAD.format('Ask or start a discussion', 'The Justujuu team checks every post before it appears.', 'cfask'), 'community', urdu=True, head_extra=js('community-lib', 'community')))
    write('community-me.html', page('community-me.html', 'My Discussions | Justujuu Community', 'Your posts, saved discussions and notifications.',
          HEAD.format('My discussions', 'Your posts, notifications, saved discussions and the ones you follow.', 'cfme'), 'community', urdu=True, head_extra=js('community-lib', 'community')))
    write('community-desk.html', page('community-desk.html', 'Community desk | Justujuu', 'For the Justujuu team.',
          HEAD.format('Community desk', 'Approve posts, handle reports and manage members. For the Justujuu team.', 'cfdesk').replace('cf-w', ''), 'community', urdu=True, head_extra=js('community-lib', 'community-desk')))
    # the frame around every discussion page, and the shared code, for the server function
    h = page('community-shell.html', '%%TITLE%%', '%%DESC%%', '%%BODY%%', 'community', urdu=True, head_extra='%%HEAD%%' + js('community-lib', 'community').replace('src="assets/', 'src="/assets/'))
    h = h.replace('<meta name="robots" content="noindex">', '', 1).replace(domain + '/community-shell', '%%CANON%%')
    for k in ('TITLE', 'DESC', 'BODY', 'CANON', 'HEAD'): assert f'%%{k}%%' in h, k
    assert '="assets/' not in h and 'community-shell' not in h
    os.makedirs(lib, exist_ok=True)
    key = re.search(r'apiKey:\s*["\']([^"\']+)', fc).group(1)   # public by design (firebase-config.js)
    open(os.path.join(lib, 'community-shell.mjs'), 'w', encoding='utf-8').write('// Written by source/scripts/community_page.py on every build. Do not edit.\nexport const KEY = ' + json.dumps(key) + ';\nexport const SHELL = ' + json.dumps(h, ensure_ascii=False) + ';\n')
    open(os.path.join(lib, 'community-lib.mjs'), 'w', encoding='utf-8').write('// Copy of source/assets/community-lib.js, written on every build. Do not edit.\n' + open(os.path.join(src, 'community-lib.js'), encoding='utf-8').read())
