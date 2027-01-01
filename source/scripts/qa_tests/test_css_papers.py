"""Is every CSS past paper filed under its own subject and year? (1 Jan 2027: Law 2022 to 2025 were International Law papers.)
Needs pdftotext. Prints each file whose printed title is not exactly the subject (spelling slips and "General Knowledge-II" are normal: read the
list), then the files that are only images (look at those by eye) and any two files with the same text (there must be none)."""
import glob,re,subprocess,hashlib,collections,json
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','assets','files','css-papers'))
H=collections.defaultdict(list); n=0; img=[]
for f in sorted(glob.glob('*.pdf')):
    t=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout
    slug,y=re.match(r'(.*)-(\d{4})\.pdf',f).groups()
    H[hashlib.md5(re.sub(r'\W+','',t)[:3000].encode()).hexdigest()].append(f) if len(t)>500 else img.append(f)
    if len(t)<=500: continue
    n+=1
    # titles: capital line after "FEDERAL GOVERNMENT"
    L=[re.sub(r'\s+',' ',x).strip() for x in t.split('\n') if x.strip()]
    tt=[];yy=set(re.findall(r'EXAMINATION\s*[-–—(]*\s*(?:CE)?[-–]?\s*(20\d\d)',t))
    for i,x in enumerate(L):
        if re.search(r'FEDERAL\s+GOVERNMENT',x):
            for z in L[i:i+5]:
                z=re.sub(r'.*FEDERAL\s+GOVERNMENT,?|Roll Number.*|20\d\d','',z).strip(' ,-:')
                if re.search(r'[A-Z]{3}',z) and not re.search('TIME|NOTE|MAXIMUM|POSTS',z): tt.append(z[:60]);break
    w=set(slug.replace('-and-','-').split('-'))-{'of','in'}
    words=[set(re.findall('[a-z]+',z.lower())) for z in tt]
    bad=[z for z,s in zip(tt,words) if len(w&s)<len(w) or ((s-w)-{'paper','i','ii','and','of','the','p','subjective','part'} )]
    if bad or not tt or (yy and y not in yy) : print(f,'|',tt[:4],sorted(yy))
print(n,'text;',len(img),'image-only'); print('DUP',[v for v in H.values() if len(v)>1])
print('\n'.join(img))
