import zipfile,xml.etree.ElementTree as E
B="~/Desktop/Dev Projects/A-4 Test/work/arc51-number-wheels/radio-files-v13/fit-tie-slots-flipped.3mf"
z=zipfile.ZipFile(B)
r=E.fromstring(z.read([n for n in z.namelist() if n.endswith('.model')][0])); ns={'m':r.tag[1:].split('}')[0]}
for o in r.findall('.//m:object',ns):
    v=[tuple(float(a.get(k)) for k in 'xyz') for a in o.findall('.//m:vertex',ns)]
    if not v: continue
    t=[tuple(int(a.get(k)) for k in('v1','v2','v3')) for a in o.findall('.//m:triangle',ns)]
    x0,x1=min(p[0] for p in v),max(p[0] for p in v);y0,y1=min(p[1] for p in v),max(p[1] for p in v);h=max(p[2] for p in v)
    print('==',o.get('name'),'x right, y up, 0.5 mm per char')
    for zz in ([.1,.5,.9,1.3,2.5,4.1,5.3] if h<8 else [.1,.5,1,1.5,3,5,6,7,9,12,16,18.5]):
        S=[]
        for a,b,c in t:
            P=[]
            for p,q in((v[a],v[b]),(v[b],v[c]),(v[c],v[a])):
                if (p[2]>zz)!=(q[2]>zz):
                    k=(zz-p[2])/(q[2]-p[2]); P.append((p[0]+k*(q[0]-p[0]),p[1]+k*(q[1]-p[1])))
            if len(P)==2:S.append(P)
        print('z',zz)
        y=y1-.25
        while y>y0:
            X=sorted(p[0]+(y-p[1])/(q[1]-p[1])*(q[0]-p[0]) for p,q in S if (p[1]>y)!=(q[1]>y))
            line='';x=x0+.25
            while x<x1: line+='#' if sum(a<x for a in X)%2 else '.'; x+=.5
            print(line); y-=1
