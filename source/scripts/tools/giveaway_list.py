"""List published questions whose right answer is over 1.5 times longer than every wrong option.
Use (after a build): python3 source/scripts/tools/giveaway_list.py "Subject A,Subject B" 150 /tmp/list.json  (use ; between names when a name has a comma)
Then write lines  n|wrong|wrong|wrong  (keep 'None of these' last) and run apply_options.py <list.json> <lines>.
Past-paper questions are left out: they keep FPSC's or PPSC's own options."""
import sys, os, json, re, collections
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..', '..'); sys.path.insert(0, H)
from load_bank import load
BARE = re.compile(r'^\[[^\]]*(?:Act|Ordinance|Order|Code|Constitution|laws)\b[^\]]*\] ')
def g(x):
    a = len(x['o'][x['a']]); m = max(len(o) for i, o in enumerate(x['o']) if i != x['a']); return a / max(1, m) if a > 25 else 0
done = {(e['q'], e['a']) for e in json.load(open(os.path.join(R, 'source/data/fresh_edits.json'))) if 'o' in e}
G = [x for x in load() if x['s'] != 'Past papers' and g(x) > 1.5 and not (len(x['raw']) > 6 and x['raw'][6] == 1)
     and (BARE.sub('', x['q']), x['o'][x['a']]) not in done]
print('left', len(G), collections.Counter(x['s'] for x in G).most_common())
if len(sys.argv) > 3:
    S = sys.argv[1].split(';' if ';' in sys.argv[1] else ','); L = sorted((x for x in G if x['s'] in S), key=lambda x: -g(x))[:int(sys.argv[2])]
    json.dump(L, open(sys.argv[3], 'w'), ensure_ascii=False)
    for n, x in enumerate(L): print(n, x['q'], '|| *', x['o'][x['a']], '|', ' | '.join(o for i, o in enumerate(x['o']) if i != x['a']))
