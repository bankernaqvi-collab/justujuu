"""Review MCQs before they join the bank, and list questions that need a weekly check.

Usage (from the repo folder):
  JJ_DUMP=/tmp/bank.json ./build.sh                    # writes the whole bank (after the audit) to a file
  python3 source/scripts/review_new.py /tmp/bank.json new.json
      new.json = a list of {"q": ..., "o": [4 options], "a": index}: reports every new question that
      repeats one already in the bank, gives its answer away, has lopsided or mixed-type options,
      or uses dated wording ("current", "latest", "is the president of" ...).
  python3 source/scripts/review_new.py /tmp/bank.json --weekly
      lists the bank's time-sensitive questions (office-holders, "current", "latest", scheduled events)
      for the weekly current-affairs review.
"""
import json, re, sys

YEAR = re.compile(r'^(1[0-9]{3}|20[0-9]{2})$')
DATED = re.compile(r"\b(current(ly)?|present|incumbent|latest|recent(ly)?|as of|newly|this year|now|outgoing|upcoming|scheduled|will be|"
                   r"is set to|to be held|next)\b|^(who is|who's)\b|\b(prime minister|president|secretary[- ]general|director[- ]general|"
                   r"managing director|chief justice|supreme leader|governor|chairman|speaker|chief minister|foreign minister|"
                   r"finance minister|ceo) (is|of [A-Z][\w ]+ is)\b", re.I)


def norm(x):
    return re.sub(r'\s+', ' ', re.sub(r'[^\w\s]', ' ', str(x).lower())).strip()


def problems(q):
    out = []
    o = [str(x).strip() for x in q['o']]; a = q['a']; s = q['q']
    if len(o) != 4: out.append('not four options')
    if len({norm(x) for x in o}) < len(o): out.append('two options are the same')
    ans = o[a]; others = [x for i, x in enumerate(o) if i != a]
    if len(norm(ans)) >= 5 and re.search(r'\b' + re.escape(norm(ans)) + r'\b', norm(s)) and \
       not re.search(r'\b(not|except|incorrect|false)\b', s, re.I):
        out.append('answer appears in the question')
    if len(ans) > 30 and len(ans) > 2.2 * max(len(x) for x in others):
        out.append('answer much longer than the wrong options')
    if YEAR.match(ans) and not all(YEAR.match(x) for x in others): out.append('year answer among non-year options')
    if re.search(r'\b(1[0-9]{3}|20[0-9]{2})\b', ans) and not YEAR.match(ans) and all(YEAR.match(x) for x in others):
        out.append('answer has extra words, others are bare years')
    if DATED.search(s): out.append('dated wording: check it is still true, or name the year')
    return out


def bank_index(bank):
    idx = {}
    for s in bank['data']:
        for t in s['topics']:
            for q in t['qs']:
                idx.setdefault((norm(q['o'][q['a']]))[:30], []).append((set(norm(q['q']).split()), s['name'], t['name'], q['q']))
    return idx


def main():
    bank = json.load(open(sys.argv[1], encoding='utf-8'))
    if len(sys.argv) > 2 and sys.argv[2] == '--weekly':
        n = 0
        for s in bank['data']:
            for t in s['topics']:
                for q in t['qs']:
                    if DATED.search(q['q']):
                        n += 1; print(f"{s['name']} | {t['name']} | {q['q']} | answer: {q['o'][q['a']]}")
        print(f'\n{n} time-sensitive questions to check'); return
    new = json.load(open(sys.argv[2], encoding='utf-8'))
    idx = bank_index(bank); bad = 0
    for i, q in enumerate(new, 1):
        p = problems(q)
        toks = set(norm(q['q']).split())
        for toks2, sn, tn, q2 in idx.get(norm(q['o'][q['a']])[:30], []):
            if toks and len(toks & toks2) / len(toks | toks2) >= 0.6:
                p.append(f'already in the bank: {sn} > {tn}: "{q2[:80]}"'); break
        if p:
            bad += 1; print(f'{i}. {q["q"][:100]}'); [print('   -', x) for x in p]
    print(f'\n{len(new)} reviewed, {bad} need attention')


if __name__ == '__main__':
    main()
