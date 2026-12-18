import json,re,itertools,unicodedata
D=json.load(open('/tmp/audit_data.json')); GK=json.load(open('/tmp/gk_inv.json'))
BEG=json.load(open('../afl2/beg.json')); EV=json.load(open('../afl2/ev.json'))
SW=set("de het een en of van in op aan met voor te dat die dit deze zijn is was werd worden wordt door naar bij om als ook niet nog uit over tot er zich hun ze hij zij haar hem hen dan maar wel geen wat wie welke hoe zo na onder tegen tussen sinds ten ter der den ons onze al meer veel nu daar hier heeft hebben had waren werden kunnen konden moet moeten kan zal zullen zou".split())
def norm(s):
    s=unicodedata.normalize('NFKD',s.lower()); s=''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9 ]',' ',s)
def toks(s): return [w for w in norm(s).split() if w not in SW and len(w)>2]
def stem(w): return w[:6]
def S(s): return set(stem(w) for w in toks(s))
def jac(a,b):
    A,B=S(a),S(b)
    return len(A&B)/len(A|B) if A|B else 0
def nested(a,b):
    x,y=' '+' '.join(norm(a).split())+' ',' '+' '.join(norm(b).split())+' '
    return x==y or (len(y.strip())>=4 and y in x) or (len(x.strip())>=4 and x in y)
out=[]  # (categorie, ernst, item, goed, afleider, reden)
def add(c,e,item,good,d,why): out.append((c,e,item,good,d,why))

# ---- ketens
steps_by_keten=[k for k in D['ket']]
done=set()
for k in D['ket']:
    st=k['stappen']
    for i,c in enumerate(st):
        ds=D['KT_AFL'].get(c)
        if not ds or (c in done): continue
        done.add(c)
        item=f"Keten ‘{k['titel']}’ stap {i+1}"
        for d in ds:
            if nested(c,d): add('Keten','hoog',item,c,d,'afleider bevat het goede antwoord of omgekeerd')
            j=jac(c,d)
            if j>=0.55: add('Keten','hoog',item,c,d,f'veel woordoverlap met goede antwoord ({j:.2f})')
            elif j>=0.4: add('Keten','middel',item,c,d,f'woordoverlap met goede antwoord ({j:.2f})')
            for k2,o in enumerate(st):
                if o!=c and jac(o,d)>=0.6: add('Keten','middel',item,c,d,f'lijkt sterk op andere stap van dezelfde keten: ‘{o}’ ({jac(o,d):.2f})')
        for a,b in itertools.combinations(ds,2):
            if jac(a,b)>=0.6: add('Keten','laag',item,c,f'{a} / {b}','twee afleiders lijken sterk op elkaar')
        L=[len(d) for d in ds]
        if L and (len(c)>1.6*max(L) or len(c)<0.6*min(L)): add('Keten','laag',item,c,'(alle afleiders)',f'lengteverschil: goed {len(c)} tekens, afleiders {min(L)}–{max(L)}')
        for nb in (i-1,i+1):
            if 0<=nb<len(st):
                s=st[nb]; sc=len(S(c)&S(s)); md=max(len(S(d)&S(s)) for d in ds)
                if sc-md>=3: add('Keten','middel',item,c,f'(stam: {s})',f'goede antwoord deelt {sc} woorden met de vraagtekst, afleiders hooguit {md}: antwoord verraadt zich')
                if md-sc>=3: add('Keten','laag',item,c,f'(stam: {s})',f'een afleider deelt {md} woorden met de vraagtekst, het goede antwoord {sc}: afleider kan te aantrekkelijk zijn')
# ---- begrippen
byname={b['a']:b for b in BEG}
for a,ds in D['BEG_AFL'].items():
    b=byname[a]
    for x in ds:
        bx=byname.get(x)
        if nested(a,x): add('Begrip','hoog',f'Begrip {a}',a,x,'naam bevat of is gelijk aan goede antwoord')
        sh=S(a)&S(x)
        if sh and len(toks(a))>1 and len(toks(x))>1: add('Begrip','laag',f'Begrip {a}',a,x,f'zelfde woord in naam ({", ".join(sorted(sh))})')
        if bx:
            j=jac(b['q'],bx['q'])
            if j>=0.3: add('Begrip','hoog' if j>=0.4 else 'middel',f'Begrip {a}',a,x,f'omschrijvingen lijken op elkaar ({j:.2f}): kan ook passen')
        if S(x)&S(b['q']): add('Begrip','laag',f'Begrip {a}',a,x,'woord uit de afleider staat in de omschrijving van het goede antwoord')
# ---- gebeurtenissen
bt={e['t']:e for e in EV}
for t,ds in D['EV_AFL'].items():
    e=bt[t]
    for x in ds:
        ex=bt[x]; dy=abs(e['j']-ex['j']); j=jac(t,x)
        if j>=0.3: add('Gebeurtenis','middel',f'Gebeurtenis {int(e["j"])}',t,f'{x} ({int(ex["j"])})',f'veel woordoverlap ({j:.2f})')
        if dy<=1: add('Gebeurtenis','middel',f'Gebeurtenis {int(e["j"])}',t,f'{x} ({int(ex["j"])})','jaar ligt hooguit 1 jaar uit elkaar')
        elif dy<=3 and j>=0.15: add('Gebeurtenis','laag',f'Gebeurtenis {int(e["j"])}',t,f'{x} ({int(ex["j"])})',f'jaar ligt {int(dy)} jaar uit elkaar en zelfde onderwerp')
# ---- gatenkaas
seen=set()
for g in GK:
    key=(g['a'],g['h'],g['tl'])
    if key in seen: continue
    seen.add(key)
    a=g['a']; ds=g['d']; item=f"Gatenkaas ‘{g['titel']}’: {g['h']}"
    if len(ds)<3: add('Gatenkaas','middel',item,a,'(maar %d eigen afleiders)'%len(ds),'te weinig eigen afleiders')
    for d in ds:
        if nested(a,d): add('Gatenkaas','hoog',item,a,d,'afleider bevat het goede antwoord of omgekeerd')
        elif len(a)>=5 and len(d)>=5 and stem(norm(a).strip())==stem(norm(d).strip()) : add('Gatenkaas','hoog',item,a,d,'zelfde woordstam (bijna dezelfde woord)')
        if S(a)&S(d) and len(toks(a))>1: add('Gatenkaas','laag',item,a,d,'zelfde woord in antwoord en afleider')
        if re.match(r'^\d',a)!=re.match(r'^\d',d): add('Gatenkaas','laag',item,a,d,'getal tegenover woord')
        if (a[:1].isupper())!=(d[:1].isupper()): add('Gatenkaas','laag',item,a,d,'hoofdletter-verschil verraadt het antwoord')
        if abs(len(a.split())-len(d.split()))>=2: add('Gatenkaas','laag',item,a,d,'verschil in aantal woorden')
    for x,y in itertools.combinations(ds,2):
        if norm(x).strip()==norm(y).strip() or nested(x,y): add('Gatenkaas','middel',item,a,f'{x} / {y}','twee afleiders (bijna) gelijk')
    if len(set(norm(d).strip() for d in ds))<len(ds): add('Gatenkaas','middel',item,a,'/'.join(ds),'dubbele afleider')
json.dump(out,open('audit_out.json','w'),ensure_ascii=False)
from collections import Counter
print(len(out)); print(Counter((o[0],o[1]) for o in out))
