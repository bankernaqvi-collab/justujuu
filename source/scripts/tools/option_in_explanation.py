"""After apply_options.py: lists explanations that still speak of a wrong option that was replaced. Use: option_in_explanation.py <list.json> ..."""
import json,sys,re
for f in sys.argv[1:]:
  P=json.load(open(f)); E={(e['q'],e['a']):e for e in json.load(open('/home/claude/justujuu/source/data/fresh_edits.json'))}
  for n,x in enumerate(P):
    a=x['o'][x['a']]; ex=x['ex'] or ''
    for o in x['o']:
      if o!=a and not o.startswith('None of') and len(o)>5 and o.lower().strip('.') in ex.lower(): print(f[-8:],n,x['q'][:90],'| OPT',o,'| EX',ex[:330]); break
