"""Maakt het register van examenvragen (#exmeta) uit data/ex.json en zet het in site/index.html. Aangeroepen door build.sh."""
import json,re
Y=re.compile(r"(?<![0-9A-Za-z_])(?:1[0-9]{3}|20[01][0-9])(?![0-9A-Za-z_])")
DROP={"hints","cv","hl","mc","sec","q","ctx"}
def licht(q):
    r={k:v for k,v in q.items() if k not in DROP and k!="parts"}
    for k in ("q","ctx"):
        if k in q: j=sorted(set(Y.findall(json.dumps(q[k],ensure_ascii=False)))); r[k]=[" ".join(j)] if j else []
    if q.get("mc"): r["mc"]=1
    if q.get("parts"): r["parts"]=[licht(p) for p in q["parts"]]
    return r
D=json.load(open("data/ex.json",encoding="utf-8"))["ex"]
m=json.dumps({"qs":[licht(q) for q in D["qs"]],"bron":{}},ensure_ascii=False,separators=(",",":")).replace("</","<\\/")
s=open("site/index.html",encoding="utf-8").read(); a='<script type="application/json" id="exmeta">{}</script>'
assert s.count(a)==1
open("site/index.html","w",encoding="utf-8").write(s.replace(a,a.replace("{}",m)))
print("register",len(D["qs"]),"vragen",len(m),"tekens")
