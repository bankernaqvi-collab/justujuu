import json,glob,os,re
S=json.load(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../../../public/data/search-mcq.json'))
def load():
    """every published question: dict(s,t,q,o,a,ex,ref,lv,src,path)"""
    out=[]
    for f in sorted(glob.glob(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../../../public/data/*.json')):
        b=os.path.basename(f)
        if b.startswith(('exam-','skill-','search','career','sylla')): continue
        try: d=json.load(open(f))
        except Exception: continue
        if not isinstance(d,dict) or 'topics' not in d or not isinstance(d['topics'],list): continue
        if d.get('name') not in S['s']: continue
        for t in d['topics']:
            if not isinstance(t,dict) : continue
            for r in t.get('q') or t.get('qs') or []:
                if isinstance(r,list): out.append(dict(s=d.get('name'),t=t.get('name') or t.get('n'),q=r[0],o=r[1],a=r[2],ex=(r[4] if len(r)>4 else '') or '',ref=(r[5] if len(r)>5 else '') or '',raw=r))
    return out
