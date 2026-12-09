"""Turn gk_extra_facts.py into MCQs and quick-revision notes -> source/data/gk_extra.json (merged by build.py like gk2026.json).
Pairs blocks make one question per item (and a reverse question where the answer is unique in its block and not a lower house);
wrong options come from other answers in the same block, never equal to the right one. Fixed random seed, so builds are stable."""
import hashlib, html, json, os, random
from gk_extra_facts import TOPICS, NOTICES
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'data', 'gk_extra.json')
NOTICE = ('Written by Justujuu for PPSC’s General Knowledge paper after comparing past PMS GK papers with this question bank. '
          'Stable facts only; read the quick-revision table in the notes first.')
NOTICE_UR = 'یہ سوالات جستجو نے پی پی ایس سی کے سابقہ پرچوں کو دیکھ کر تیار کیے ہیں۔ پہلے نوٹس کا جدول پڑھ لیں۔'
def mcq(q, right, wrong, seed, ex=None):
    o = [right] + wrong[:3]; r = random.Random(hashlib.md5((seed + q).encode()).hexdigest()); r.shuffle(o)
    assert len(set(o)) == 4, (q, o)
    return {'q': q, 'o': o, 'a': o.index(right), **({'ex': ex} if ex else {})}
# Newer topics (9 Dec 2026) carry their own explanation: a pairs item may be (x, y, explanation), a hand question may end with
# an explanation after its three wrong options, and a pairs block may end with {'cap': True} to capitalise the options of reverse questions.
cap1 = lambda t: t[:1].upper() + t[1:]
out = {}
for subj, name, blocks in TOPICS:
    qs, rows = [], []
    for b in blocks:
        if b[0] == 'pairs':
            _, fwd, rev, items, *opt = b
            cap = bool(opt and opt[0].get('cap'))
            exs = {it[0]: (it[2] if len(it) > 2 else None) for it in items}
            items = [(it[0], it[1]) for it in items]
            answers = [y for _, y in items]; keys = [x for x, _ in items]
            for i, (x, y) in enumerate(items):
                r = random.Random(f'{name}|{x}')
                pool = sorted({a for a in answers if a != y}); r.shuffle(pool)
                if y.isdigit() and all(a.isdigit() for a in pool): pool = sorted(pool, key=lambda a: (abs(int(a) - int(y)), a))[:5]; r.shuffle(pool)
                qs.append(mcq(fwd.format(x=x), y, pool, name, exs[x])); rows.append((x, y, exs[x]))
                if rev and answers.count(y) == 1 and 'lower house' not in x:
                    kp = [k for k in keys if k != x]; r.shuffle(kp)
                    if cap: qs.append(mcq(rev.format(y=y), cap1(x), [cap1(k) for k in kp], name + 'r', exs[x]))
                    else: qs.append(mcq(rev.format(y=y), x, kp, name + 'r', exs[x]))
        else:
            for q, right, *wrong in b[1]:
                ex = wrong[3] if len(wrong) > 3 else None
                qs.append(mcq(q, right, wrong[:3], name, ex)); rows.append((q, right, ex))
    ur = subj == 'Urdu'
    head = ('<p dir="rtl" lang="ur">فوری دہرائی کے لیے اہم نکات:</p>' if ur else '<p>Quick-revision table: read it once, then test yourself.</p>')
    table = (f'<div class="tscroll"><table class="qfacts"{" dir=\"rtl\" lang=\"ur\"" if ur else ""}><tbody>' + ''.join(f'<tr><td>{html.escape(a)}</td><td><b>{html.escape(b)}</b>{f"<br><small>{html.escape(x)}</small>" if x else ""}</td></tr>' for a, b, x in rows) + '</tbody></table></div>')
    out.setdefault(subj, []).append({'name': name, 'qs': qs, 'notice': NOTICE_UR if ur else NOTICES.get(name, NOTICE), 'notes': head + table})
    print(subj, '|', name, len(qs))
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
