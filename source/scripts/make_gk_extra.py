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
def mcq(q, right, wrong, seed):
    o = [right] + wrong[:3]; r = random.Random(hashlib.md5((seed + q).encode()).hexdigest()); r.shuffle(o)
    assert len(set(o)) == 4, (q, o)
    return {'q': q, 'o': o, 'a': o.index(right)}
out = {}
for subj, name, blocks in TOPICS:
    qs, rows = [], []
    for b in blocks:
        if b[0] == 'pairs':
            _, fwd, rev, items = b
            answers = [y for _, y in items]; keys = [x for x, _ in items]
            for i, (x, y) in enumerate(items):
                r = random.Random(f'{name}|{x}')
                pool = sorted({a for a in answers if a != y}); r.shuffle(pool)
                if y.isdigit() and all(a.isdigit() for a in pool): pool = sorted(pool, key=lambda a: (abs(int(a) - int(y)), a))[:5]; r.shuffle(pool)
                qs.append(mcq(fwd.format(x=x), y, pool, name)); rows.append((x, y))
                if rev and answers.count(y) == 1 and 'lower house' not in x:
                    kp = [k for k in keys if k != x]; r.shuffle(kp)
                    qs.append(mcq(rev.format(y=y), x, kp, name + 'r'))
        else:
            for q, right, *wrong in b[1]:
                qs.append(mcq(q, right, wrong, name)); rows.append((q, right))
    ur = subj == 'Urdu'
    head = ('<p dir="rtl" lang="ur">فوری دہرائی کے لیے اہم نکات:</p>' if ur else '<p>Quick-revision table: read it once, then test yourself.</p>')
    table = (f'<div class="tscroll"><table class="qfacts"{" dir=\"rtl\" lang=\"ur\"" if ur else ""}><tbody>' + ''.join(f'<tr><td>{html.escape(a)}</td><td><b>{html.escape(b)}</b></td></tr>' for a, b in rows) + '</tbody></table></div>')
    out.setdefault(subj, []).append({'name': name, 'qs': qs, 'notice': NOTICE_UR if ur else NOTICES.get(name, NOTICE), 'notes': head + table})
    print(subj, '|', name, len(qs))
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
