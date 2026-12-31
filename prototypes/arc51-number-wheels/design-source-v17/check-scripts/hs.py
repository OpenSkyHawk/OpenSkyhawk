import zipfile,xml.etree.ElementTree as E
B="~/Desktop/Dev Projects/A-4 Test/work/arc51-number-wheels/radio-files-v14/radio-print-housing-v14.3mf"
z=zipfile.ZipFile(B)
r=E.fromstring(z.read([n for n in z.namelist() if n.endswith('.model')][0])); ns={'m':r.tag[1:].split('}')[0]}
for o in r.findall('.//m:object',ns):
    v=[tuple(float(a.get(k)) for k in 'xyz') for a in o.findall('.//m:vertex',ns)]
    if not v: continue
    t=[tuple(int(a.get(k)) for k in('v1','v2','v3')) for a in o.findall('.//m:triangle',ns)]
    h=max(p[2] for p in v)
    for zz in (.3,h-.3):
        S=[]
        for a,b,c in t:
            P=[]
            for p,q in((v[a],v[b]),(v[b],v[c]),(v[c],v[a])):
                if (p[2]>zz)!=(q[2]>zz):
                    k=(zz-p[2])/(q[2]-p[2]); P.append((round(p[0]+k*(q[0]-p[0]),3),round(p[1]+k*(q[1]-p[1]),3)))
            if len(P)==2 and P[0]!=P[1]:S.append(P)
        par={}
        def f(a):
            par.setdefault(a,a)
            while par[a]!=a:a=par[a]
            return a
        for a,b in S: par[f(a)]=f(b)
        g={}
        for a,b in S: g.setdefault(f(a),[]).extend((a,b))
        print(o.get('name'),'z',round(zz,1),'loops (x0,y0,w,h):',sorted((round(min(p[0] for p in L)-54.7,1),round(min(p[1] for p in L),1),round(max(p[0] for p in L)-min(p[0] for p in L),1),round(max(p[1] for p in L)-min(p[1] for p in L),1)) for L in g.values()))
