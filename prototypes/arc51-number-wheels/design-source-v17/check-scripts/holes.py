import sys,re,zipfile; sys.argv=['x']
src=open('slice.py').read().split("\nB='/Users")[0]; exec(src)
v,T=load('radio-out/fit-screw-hole.3mf')
for h in (.1,22.3,22.5,22.7,22.9): print('test piece z',h,[l for l in cut(v,T,2,h) if l[2]<8 and l[3]<8])
z=zipfile.ZipFile('radio-out/radio-print-housing-petg.3mf').read('3D/3dmodel.model').decode()
for m in re.finditer(r'<object id="(\d+)".*?</object>',z,re.S):
    o=m.group(0); v=[tuple(map(float,x)) for x in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',o)]
    if not v: continue
    T=[tuple(map(int,x)) for x in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',o)]; lo=[min(c) for c in zip(*v)]; hi=[max(c) for c in zip(*v)]; v=[tuple(a-b for a,b in zip(p,lo)) for p in v]
    print('body',m.group(1),[round(a-b,2) for a,b in zip(hi,lo)],'triangles',len(T))
    if abs(hi[2]-lo[2]-28.6)<.05:
        for h in (22.3,22.5,22.7,22.9): print('  z',h,[l for l in cut(v,T,2,h) if 3<max(l[2],l[3])<7])
    if abs(hi[2]-lo[2]-54.9)<.05 or hi[2]-lo[2]>50:
        for h in (7.9,8.1,8.3): print('  z',h,[l for l in cut(v,T,2,h) if 1.5<max(l[2],l[3])<5])
