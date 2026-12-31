import sys,struct,re,collections
for b in ("knob","light","fit_gauge"):
    d=open(f"{sys.argv[1]}/{b}.stl","rb").read(); n=struct.unpack("<I",d[80:84])[0]; v=0; P=[]; E=collections.Counter()
    for i in range(n):
        t=struct.unpack("<9f",d[84+50*i+12:84+50*i+48]); a,q,c=t[:3],t[3:6],t[6:]
        P+=[a,q,c]; v+=(a[0]*(q[1]*c[2]-q[2]*c[1])-a[1]*(q[0]*c[2]-q[2]*c[0])+a[2]*(q[0]*c[1]-q[1]*c[0]))/6
        k=[tuple(round(x,4) for x in p) for p in (a,q,c)]
        for x,y in ((0,1),(1,2),(2,0)): E[(k[x],k[y])]+=1
    op=sum(1 for (x,y),m in E.items() if E.get((y,x),0)!=m)
    s=open(f"{sys.argv[1]}/{b}.step").read()
    print(b,"stl tris",n,"vol",round(v,1),"box",[(round(min(p[i] for p in P),2),round(max(p[i] for p in P),2)) for i in range(3)],"open edges",op,"| step solids",len(re.findall(r"MANIFOLD_SOLID_BREP",s)),"faces",len(re.findall(r"ADVANCED_FACE",s)),"mm" if ".MILLI." in s else "unit?")
