import json,re,sys,glob
K=json.load(open('/tmp/ketens_u.json'))
BAD=re.compile(r"\b(hun|hen|ze|zij|hij|hem|haar|daar|deze|dit|hierna|hiervan|erop|ervan|hierdoor|daardoor)\b",re.I)
def words(s): return set(re.findall(r"[a-zà-ÿ]{6,}",s.lower()))
tot=0;issues=0
for f in sorted(glob.glob('/home/claude/histoboost/afl/b*.json')):
    D=json.load(open(f))
    for i,sets in D.items():
        k=K[int(i)]
        if len(sets)!=len(k['stappen']): print("AANTAL",i,k['titel'],len(sets),len(k['stappen'])); issues+=1; continue
        for n,(s,aff) in enumerate(zip(k['stappen'],sets)):
            if len(aff)!=3: print("N3",i,n); issues+=1
            for a in aff:
                tot+=1
                m=BAD.search(a.replace('de Hun',''))
                if m: print("VERW",i,n,m.group(0),"|",a); issues+=1
                r=len(a)/max(1,len(s))
                if len(a)>len(s)*2.2 and len(a)>len(s)+38 or r<0.45: print("LENGTE",i,n,round(r,2),"|",a,"| goed:",s); issues+=1
                if a==s or a in k['stappen']: print("GELIJK",i,n,a); issues+=1
            if len(set(aff))<3: print("DUBBEL",i,n); issues+=1
print("afleiders",tot,"meldingen",issues)
