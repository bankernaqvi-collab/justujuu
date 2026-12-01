# Justujuu website (justujuu.org)

Free MCQ practice site for PMS, PPSC and CSS students in Pakistan. Companion to the YouTube channel JUSTUJU جستجو (https://www.youtube.com/@justuju601). The owner is not a programmer; explain steps in plain words.

## How publishing works
- The GitHub repo is public (Netlify's free plan only auto-publishes private repos for verified members). Never commit personal data or the owner's original files.
- Netlify is linked to this repo and publishes the `public/` folder (see `netlify.toml`). There is no build step on Netlify.
- To change the site: edit `source/`, run `./build.sh` (regenerates all of `public/`), check it, commit **both** `source/` and `public/`, push to `main`. Netlify goes live in a minute or two.
- Never edit files in `public/` by hand; they are overwritten by `./build.sh`.

## Layout
- `source/scripts/build.py`: the site generator: all page templates, the EXAMS list (exam tabs: JPO, JCO, three PMS papers: General Knowledge, Pakistan Economy and Development, Urdu; and FPSC Senior Auditor, Advt 4-B/2026), the LAW module list, past papers, sitemap, robots. Domain is `DOMAIN = 'https://justujuu.org'`.
- `source/assets/app.js`, `style.css`: quiz engine (practice, tests, topic-wise analysis), accounts, search.
- `source/assets/firebase-config.js`: Firebase web config. While `apiKey` is empty the site runs in "preview mode" (accounts saved in the visitor's browser only). Firebase is not set up yet.
- `source/data/mcqs5.json`: 18 subjects, 139 topics, 30,320 MCQs (the bank the site uses; mcqs4 + three English topics + the new subject Accounting, Auditing and Public Finance, 14 topics, `"professional": true`). `notes5.json`: study-notes pages keyed `Subject|Topic` (accounting notes exist only for topics 1, 7 and 8; the owner's notes file had the rest missing). `books.json`: notes-only books (18 Leading Constitutional Cases under Law; Urdu Zaban o Adab as page images of the owner's PDF, whose text layer is garbled, in `source/assets/img/urdu/` + `assets/files/`). A question may carry `ex` (worked calculation shown under the answer). `past.json`: 722 past-paper MCQs with their source paper. A question may carry `img` (a diagram in `source/assets/img/maths/`); exam mock pools leave those out.
- Subjects with `"law": true` (Constitutional Law) appear under the Law tab; their topics carry a `chapter` numeral.
- `source/inputs/`: the owner's original Word/Excel/PDF files. **Not stored in this public repo** (git-ignored); the owner keeps them. The site only needs `source/data/`. To re-create data from the originals, put them back in `source/inputs/`, then: `parse.py` (Word bank) → `merge.py` (adds the Excel bank) → `notes.py` → `parse_new.py` (Constitutional Law, International Organizations, Mathematics, Four Leaders → mcqs3/notes3) → `parse_nov30.py` (Pakistan Economy, constitutional case notes, Urdu PDF → mcqs4/notes4/books) → `parse_dec1.py` (`inputs/auditor/`: English 600, Professional Test 2800, accounting notes → mcqs5/notes5); `parse_past.py` for past papers.
- CSS English module (`english.html`, `english/*.html`, `english/my-progress.html`): `source/data/english.json` made by `parse_english.py` from the owner's notes (`source/inputs/english/notes.docx`, with its answer key). 33 chapters and 78 exercises. `source/assets/english.js` runs the exercises (short answers auto-marked; longer ones self-marked against the model answer; precis, comprehension, word grouping, PEEL order, practice tasks), mock papers, the essay rubric log and the progress report (scores by area, weak areas, mistake list, essay/precis/mock logs, 10-week plan). Progress is one document per student: `users/{uid}/english/progress` in Firebase, or `jj_eng_<email>` in the browser in preview mode. Mastery follows the owner's tracker: two attempts in a row at 80%+ = Mastered, best 60–79% = Developing, below 60% = Learning.
- CSS English learning path (STEPS in build.py, owner's order): Start here → Step 1 Grammar and sentence structure → Step 2 Vocabulary builder (daily word page `english/vocabulary-builder.html` + vocabulary chapters) → Step 3 Precis, comprehension, translation → Step 4 Essay → Step 5 Exam practice. Step 4 and Mock essays are locked (JS) until a student has tried 8 exercises in Grammar/Vocabulary/Correction with an average best of 60% (`UNLOCK` in build.py). Chapter titles carry no section numbers.
- Daily words: `source/data/words.json` (made by `make_words.py`: word, part of speech, meaning, Urdu meaning, example, synonyms, antonym). Each student's word 1 starts on the day they start; guests count from 1 Dec 2026. Learnt words, sentences and quick-check scores are saved in the progress document.
- Feedback: Netlify Forms (form name `feedback`, on the English hub, word page and progress page). Submissions reach the owner in Netlify (Forms); nothing is shown on the site until approved. To publish one, add it to `source/data/feedback.json` as {"name", "text", "where", "approved": true} and rebuild; only entries whose sender ticked "may publish" should be added.
- `firestore.rules`: database rules to paste into Firebase (includes the English progress document).

## Owner's content rules
- Motto (owner-chosen wording), shown on home hero, YouTube band, footer, About: "A completely free educational and professional resource · تعلیم اور پیشہ ورانہ رہنمائی، سب کے لیے مفت". The site is free preparation support (facilitation), not "education"; it will grow beyond PPSC/CSS to GAT, LAT, MDCAT, job and professional tests.
- Below the Upcoming board the home page has a PMS resources banner (`#pms`, GK mock first): keep it while the PMS written exam is pending.
- Home page leads with the "Upcoming exams" board: the `UPCOMING` list in build.py. Each card has dated phases; the browser picks the current phase, shows days left and hides finished exams. Add new announcements there (with dates checked on the commission's site) and remove old ones.
- Do not show MCQ counts on the site (no "300 MCQs", no totals). Official exam formats ("100 MCQs, 90 minutes") are fine.
- No "Practice Set" names and no 1–50 set buttons.
- Every test ends with a topic-wise (or syllabus-wise) analysis.
- Past papers are unofficial compilations: keep the notice that they are not official PPSC keys.
- New exam announcements: add an entry to `EXAMS` in build.py only if the syllabus is covered by the site's subjects.
- Pakistan Economy and Development and Urdu are PMS compulsory subjects (new PPSC pattern).
- Law section: Constitutional Law (6 chapters + 18 leading cases) is live; other modules stay "coming soon" until the owner sends material.
- CSS English: students register, follow the steps (basic skills first, essay last), do exercises and see their progress with weak areas highlighted. Keep that flow when adding material. Student feedback appears on the site only after the owner approves it.
- Site pages besides the generator's loops: Study notes corner (`notes.html`), CSS at a glance (`css.html`, owner-supplied facts).
- Firebase and Google Analytics are not set up yet (waiting for the owner's config / G- ID).
