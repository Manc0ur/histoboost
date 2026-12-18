import json
from ev_pick import P
ev=json.load(open('ev.json'))
bad=[]
for i,e in enumerate(ev):
    if i not in P: bad.append(('missing',i)); continue
    d=P[i]
    if len(set(d))!=3: bad.append(('dup',i))
    for k in d:
        if k==i: bad.append(('self',i))
        elif round(ev[k]['j'])==round(e['j']): bad.append(('sameyear',i,k,e['j']))
        elif ev[k]['t']==e['t']: bad.append(('sametext',i,k))
print(len(P),len(ev),bad)
