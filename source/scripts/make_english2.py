"""Merge the owner's CSS English notes (english.json) with the new Justujuu lessons (english_extra_p1/p2) and Foundation English (english_extra_p0) into english2.json.
Usage: python3 source/scripts/make_english2.py source/data/english.json source/data/english2.json"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import english_extra_p1 as P1, english_extra_p2 as P2, english_extra_p0 as P0
src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding='utf-8'))
have = {c['slug'] for c in d['chapters']}
for part, mod in (('Precis & Composition', P2), ('Essay', P1), ('Foundation', P0)):
    for c in mod.CHAPTERS:
        assert c['slug'] not in have, c['slug']
        for x in c['exercises']:
            assert x['id'] not in d['exercises'], x['id']
            d['exercises'][x['id']] = x
        d['chapters'].append({'slug': c['slug'], 'num': '', 'title': c['title'], 'part': part, 'kind': 'notes', 'html': c['html'],
                              'exercises': [x['id'] for x in c['exercises']], 'new': True})
d['foundation_levels'] = [list(l) for l in P0.LEVELS]
json.dump(d, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(d['chapters']), 'chapters,', len(d['exercises']), 'exercises')
