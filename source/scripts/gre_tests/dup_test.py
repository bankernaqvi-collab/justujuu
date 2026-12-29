"""Plants duplicates in a copy of the built GRE data and runs the publishing check: each must stop the build; the clean copy must pass."""
import copy, json, os, re, shutil, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')); T = '/tmp/gredup'
shutil.rmtree(T, ignore_errors=True); os.makedirs(T)
subprocess.run(['cp', '-al', ROOT + '/public', T + '/public'], check=True); subprocess.run(['cp', '-r', ROOT + '/source/scripts', T + '/scripts_'], check=True)
os.makedirs(T + '/source'); shutil.move(T + '/scripts_', T + '/source/scripts'); subprocess.run(['cp', '-r', ROOT + '/source/data', T + '/source/data'], check=True)
F = T + '/public/data/gre-formats.json'; base = json.load(open(F)); sim = json.load(open(T + '/public/data/gre-sim.json'))
def run(name, items, expect):
    os.remove(F); json.dump({**base, 'items': items}, open(F, 'w'), ensure_ascii=False)
    r = subprocess.run([sys.executable, '-I', T + '/source/scripts/qa_check.py', T], capture_output=True, text=True, cwd=T); out = r.stdout + r.stderr
    rep = open(T + '/qa-report.txt').read() if os.path.exists(T + '/qa-report.txt') else ''
    why = next((l.strip() for l in (rep + out).split('\n') if 'duplicate' in l and 'scan' not in l or 'also in' in l), '')
    ok = (r.returncode != 0) == expect; print(('PASS ' if ok else 'FAIL ') + f'5 {name} :: build {"stopped" if r.returncode else "allowed"}' + (f' ({why[:130]})' if why and expect else ''), flush=True)
B = base['items']; run('clean banks (no duplicate)', B, False)
def plant(src, **ch):
    x = copy.deepcopy(src); x.update(ch); x['id'] = 'Gplanted1'; x['src'] = 'Planted copy'; return B + [x]
q = next(i for i in B if i['t'] == 'ne' and i['s'].startswith('Two fair dice')); run('exact copy planted in the practice bank', plant(q), True)
run('same question with other small words', plant(q, s=q['s'].replace('Two fair dice are rolled.', 'If two fair dice are rolled,').replace('What is', 'what is')), True)
w = next(i for i in B if len(re.findall(r'\d+', i['s'])) == 2 and re.search(r'(\d+) and (\d+)', i['s'])); a, b = re.search(r'(\d+) and (\d+)', w['s']).groups()
run('same numbers in the other order', plant(w, s=w['s'].replace(f'{a} and {b}', f'{b} and {a}')), True)
m = sim['mocks'][4]['sec']['V1']['std'][0]; run('a mock-test question planted in the practice bank', plant(m), True)
shutil.rmtree(T)
