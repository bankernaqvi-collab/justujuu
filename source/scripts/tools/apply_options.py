import json,sys,hashlib
P=json.load(open(sys.argv[1])); f='/home/claude/justujuu/source/data/fresh_edits.json'; E=json.load(open(f)); ix={(e['q'],e['a']):e for e in E}; n=0
NQ={'A "positive deviance" approach in nutrition studies:':'The "positive deviance" approach to nutrition studies:'}
import re
bare=lambda s:re.sub(r'^\[[^\]]*(?:Act|Ordinance|Order|Code|Constitution|laws)\b[^\]]*\] ','',s)
for l in open(sys.argv[2]):
    if '|' not in l: continue
    p=l.rstrip('\n').split('|'); x=P[int(p[0])]; a=x['o'][x['a']]; w=p[1:]
    if len(w)!=len(x['o'])-1 or len(set(w+[a]))!=len(x['o']): print('BAD',p[0],len(w)); continue
    r=max(map(len,w))/len(a)
    if r<.66: print('short',p[0],round(r,2),a)
    last=[o for o in w if re.match(r'(None|All) of',o)]; w=[o for o in w if o not in last]
    k=int(hashlib.md5(x['q'].encode()).hexdigest(),16)%(len(w)+1); o=w[:k]+[a]+w[k:]+last
    q=bare(x['q']); e=dict(q=q,a=a,o=o,ans=a)
    if q in NQ: e['nq']=NQ[q]
    old=ix.get((q,a)); 
    if old: old.update(e)
    else: E.append(e); ix[(q,a)]=e
    n+=1
json.dump(E,open(f,'w'),ensure_ascii=False,indent=1); print(n,len(E))
