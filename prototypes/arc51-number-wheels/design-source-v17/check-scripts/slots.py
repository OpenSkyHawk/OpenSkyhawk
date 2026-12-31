import sys,glob,os,math
from collections import Counter
for f in sorted(glob.glob(sys.argv[1]+"/*.dxf")):
    L=[x.strip() for x in open(f,errors="ignore").read().split("\n")]
    P=[tuple(zip(L[i::2],L[i+1::2])) for i in(0,)][0]
    V=[];cur=None;polys=[]
    i=0
    while i<len(P):
        c,v=P[i]
        if c=="0":
            if v=="POLYLINE": cur=[];polys.append(cur)
            elif v=="VERTEX" and cur is not None:
                x=y=None;j=i+1
                while P[j][0]!="0":
                    if P[j][0]=="10":x=float(P[j][1])
                    if P[j][0]=="20":y=float(P[j][1])
                    j+=1
                cur.append((x,y))
        i+=1
    a=[p for q in polys for p in q]; w=max(p[0] for p in a)-min(p[0] for p in a);h=max(p[1] for p in a)-min(p[1] for p in a)
    seg=Counter()
    for q in polys:
        for m in range(len(q)):
            d=math.dist(q[m],q[(m+1)%len(q)])
            if 2.5<d<3.5: seg[round(d,2)]+=1
    print(os.path.basename(f),"size %.1f x %.1f"%(w,h),"2.5-3.5mm edges",dict(seg))
