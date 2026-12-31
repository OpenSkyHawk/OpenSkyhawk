import zipfile,sys,math
import xml.etree.ElementTree as E
# circular loops at several heights of a 3mf
f=sys.argv[1]
z=zipfile.ZipFile(f)
for n in z.namelist():
    if not n.endswith('.model'): continue
    r=E.fromstring(z.read(n)); ns={'m':r.tag[1:].split('}')[0]}
    for o in r.findall('.//m:object',ns):
        v=[tuple(float(a.get(k)) for k in 'xyz') for a in o.findall('.//m:vertex',ns)]
        if not v: continue
        t=[tuple(int(a.get(k)) for k in('v1','v2','v3')) for a in o.findall('.//m:triangle',ns)]
        print(o.get('name'),[round(max(c)-min(c),2) for c in zip(*v)])
        for ax in range(3):
            u,w=[i for i in range(3) if i!=ax]; lo=min(p[ax] for p in v);hi=max(p[ax] for p in v); last=None
            k=0
            zz=lo+.13
            while zz<hi:
                S=[]
                for a,b,c in t:
                    P=[]
                    for p,q in((v[a],v[b]),(v[b],v[c]),(v[c],v[a])):
                        if (p[ax]>zz)!=(q[ax]>zz):
                            m=(zz-p[ax])/(q[ax]-p[ax]);P.append((round(p[u]+m*(q[u]-p[u]),3),round(p[w]+m*(q[w]-p[w]),3)))
                    if len(P)==2 and P[0]!=P[1]:S.append(P)
                par={}
                def F(a):
                    par.setdefault(a,a)
                    while par[a]!=a:a=par[a]
                    return a
                for a,b in S: par[F(a)]=F(b)
                g={}
                for a,b in S: g.setdefault(F(a),set()).update((a,b))
                R=[]
                for L in g.values():
                    cx=(min(p[0] for p in L)+max(p[0] for p in L))/2;cy=(min(p[1] for p in L)+max(p[1] for p in L))/2
                    d=[2*math.hypot(p[0]-cx,p[1]-cy) for p in L]
                    if len(L)>11 and max(d)-min(d)<.06 and 3<max(d)<6: R.append((round(cx,1),round(cy,1),round(max(d),2)))
                R=sorted(R)
                if R!=last and (R or last): print('  axis','xyz'[ax],'at',round(zz-lo,2),R)
                last=R; zz+=.25
