import json,os,sys
S=sys.argv[1]; a,b=S+"/gold111",S+"/gold114"
A,B=(json.load(open(p+"/facts.json")) for p in (a,b)); print(A["_version"],B["_version"])
for k in A:
    if k[0]=="_": continue
    print(k,"rebuilt same:",A[k]==B[k],"| 1.1.1 file reopened same:",A[k]==B[k+"/reopened"],"| errors:",B[k+"/errors"],"| plates",len(A[k]))
def dxf(p):
    L=[x.strip() for x in open(p,errors="replace")]; P=list(zip(L[::2],L[1::2])); out=[];on=False;cur=None
    for c,v in P:
        if (c,v)==("2","ENTITIES"): on=True; continue
        if on and (c,v)==("0","ENDSEC"): break
        if on:
            if c=="0": cur=[v]; out.append(cur)
            elif c not in("5","330") and cur is not None:
                try: v=round(float(v),4)+0.0
                except ValueError: pass
                cur.append((c,v))
    return sorted(map(repr,out))
n=0
for r,_,fs in os.walk(a):
    for f in fs:
        if f.endswith(".dxf"):
            p=os.path.join(r,f); q=p.replace("gold111","gold114"); x,y=dxf(p),dxf(q); n+=1
            if x!=y or not x: print("DXF DIFF",p,len(x),len(y))
print("dxf compared",n)
