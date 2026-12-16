"""HAT bank without near-copies, plus new Justujuu questions (16 Dec 2026).

A student commented that the HAT section repeats itself. The owner's bank (parse_hat.py -> hat.json) builds many questions from
one pattern by swapping nouns or numbers: 20 reading passages that are two stories, 10 arguments that are one, 35 puzzles of one
kind, sentence items repeated for three job titles, sums repeated ten times. This script keeps one passage of each kind, one
sentence item per pattern and three sums per pattern, then adds the new questions in hat_extra.py.
Run after parse_hat.py:  python3 source/scripts/hat_fresh.py   (reads source/data/hat.json, writes source/data/hat2.json, which build.sh uses)
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import hat_extra

DATA = os.path.join(os.path.dirname(__file__), '..', 'data')
NEW_TOPIC = 'Logical deduction: syllogisms, relations, directions and codes'


def words(s):
    return set(re.findall(r'[a-z]+', s.lower()))


def similar(a, b, th):
    return len(a & b) / max(1, len(a | b)) >= th


def trim(qs, single_cap, th_single=0.7, th_passage=0.5):
    """Keep the first passage of each family of near-identical passages (all its questions, without exact repeats),
    and at most single_cap questions from each family of near-identical single questions."""
    fam, kept, seen_q = [], [], set()
    keep_passage = {}
    for q in qs:
        if '\n\n' in q['q']:
            p, ask = q['q'].split('\n\n', 1)
            if p not in keep_passage:
                w = words(p)
                keep_passage[p] = not any(kind == 'p' and similar(w, fw, th_passage) for kind, fw, _ in fam)
                if keep_passage[p]: fam.append(['p', w, 0])
            if keep_passage[p] and q['q'] not in seen_q:
                seen_q.add(q['q']); kept.append(q)
        else:
            w = words(q['q'])
            f = next((x for x in fam if x[0] == 's' and similar(w, x[1], th_single)), None)
            if f is None: f = ['s', w, 0]; fam.append(f)
            if f[2] < single_cap and q['q'] not in seen_q:
                f[2] += 1; seen_q.add(q['q']); kept.append(q)
    return kept


def main():
    hat = json.load(open(os.path.join(DATA, 'hat.json'), encoding='utf-8'))
    extra = hat_extra.build()
    report = []
    for cat in hat['categories']:
        for t in cat['topics']:
            n0 = len(t['qs'])
            if t['name'] in ('Synonyms and antonyms', 'Analogies'):
                pass   # one wording, but every question tests a different word pair
            else:
                t['qs'] = trim(t['qs'], 1 if cat['name'] == 'Verbal Reasoning' else 3)
            add = extra.pop((cat['name'], t['name']), [])
            t['qs'] += add
            report.append(f"{cat['name'][:10]} | {t['name'][:45]:45} {n0:4} -> {len(t['qs']) - len(add):4} kept + {len(add):3} new")
        for (c, tn), qs in list(extra.items()):
            if c == cat['name']:
                cat['topics'].append({'name': tn, 'qs': qs}); extra.pop((c, tn))
                report.append(f"{c[:10]} | {tn[:45]:45}    new topic: {len(qs)}")
    assert not extra, extra
    json.dump(hat, open(os.path.join(DATA, 'hat2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('\n'.join(report))


if __name__ == '__main__':
    main()
