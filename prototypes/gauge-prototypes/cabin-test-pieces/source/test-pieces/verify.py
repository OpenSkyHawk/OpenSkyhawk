# Reopens the finished files and measures them
import zipfile,math,xml.etree.ElementTree as E
from collections import Counter
T='<scratch>/cad-f783/test-pieces/out/'
z=zipfile.ZipFile(T+'cabin-test-print.3mf'); print('zip',z.testzip(),z.namelist())
N='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'
r=E.fromstring(z.read('3D/3dmodel.model')); print('unit',r.get('unit'),'items',len(r.findall(f'.//{N}item')))
B={};M={}
for o in r.iter(N+'object'):
    v=[tuple(float(p.get(k)) for k in 'xyz') for p in o.iter(N+'vertex')]; t=[tuple(int(q.get(k)) for k in('v1','v2','v3')) for q in o.iter(N+'triangle')]
    e=Counter((a,b) for q in t for a,b in((q[0],q[1]),(q[1],q[2]),(q[2],q[0])))
    ok=all(c==1 and e.get((b,a))==1 for (a,b),c in e.items())
    vol=sum(v[a][0]*(v[b][1]*v[c][2]-v[b][2]*v[c][1])-v[a][1]*(v[b][0]*v[c][2]-v[b][2]*v[c][0])+v[a][2]*(v[b][0]*v[c][1]-v[b][1]*v[c][0]) for a,b,c in t)/6
    par=list(range(len(v)))
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for a,b,c in t: par[f(a)]=f(b); par[f(b)]=f(c)
    lo=[min(p[k] for p in v) for k in range(3)]; hi=[max(p[k] for p in v) for k in range(3)]
    base=sum(abs((v[b][0]-v[a][0])*(v[c][1]-v[a][1])-(v[c][0]-v[a][0])*(v[b][1]-v[a][1]))/2 for a,b,c in t if max(v[a][2],v[b][2],v[c][2])<1e-4)
    n=o.get('name'); B[n]=(lo,hi); M[n]=(v,t)
    print(f"{n}: tris {len(t)} watertight+oriented {ok} shells {len({f(i) for i in range(len(v))})} size {[round(hi[k]-lo[k],2) for k in range(3)]} zmin {lo[2]:.4f} base {base:.0f} mm2 solid {vol/1000*1.27:.2f} g")
ns=list(B)
print('min bbox gap',min(max(max(B[a][0][k]-B[b][1][k],B[b][0][k]-B[a][1][k]) for k in(0,1)) for i,a in enumerate(ns) for b in ns[i+1:]))
print('on plate',all(B[n][0][k]>5 and B[n][1][k]<251 for n in ns for k in(0,1)))
def rad(n,cx,cy,z0,z1,rmax):
    lo,hi=B[n]; ox=(lo[0]+hi[0])/2; oy=(lo[1]+hi[1])/2
    return sorted({round(2*math.hypot(x-ox-cx,y-oy-cy),2) for x,y,zz in M[n][0] if z0<=zz<=z1 and math.hypot(x-ox-cx,y-oy-cy)<rmax})
F='Front section (real, whole)'
print('case insert holes d',[rad(F,sx*24.6,sy*15,-.1,3.3,2.6) for sx in(1,-1) for sy in(1,-1)])
print('mount insert holes d',[rad(F,sx*20,sy*20,-1,9,2.5) for sx in(1,-1) for sy in(1,-1)])
print('skirt d (skirt height)',rad('Bezel skirt ring',0,0,1.3,9,40))
for n,y in(('Case corner, lower half',-15),('Case corner, upper half',15)):
    lo,hi=B[n]; x0=hi[0]-29.1+24.6; y0=(hi[1]-2-15) if y<0 else lo[1]+15
    s=sorted({(round(2*math.hypot(x-x0,yy-y0),2),round(zz-25.3,2)) for x,yy,zz in M[n][0] if math.hypot(x-x0,yy-y0)<3.2}); print(n,'post diameters@z',s if len(s)<30 else (sorted({a for a,_ in s}),sorted({b for _,b in s})))
    print('   xmin in case axes',round(lo[0]-hi[0]+29.1,3))
# DXF
L=open(T+'cabin-test-panel.dxf').read().split('\n'); P=list(zip(L[0::2],L[1::2]))
i=P.index(('2','ENTITIES')); print('INSUNITS',P[P.index(('9','$INSUNITS'))+1]); C=[];V=[];cur=None;closed=None;layers=set()
for c,x in P[i+1:]:
    if c=='0': cur={'t':x}; (C if x=='CIRCLE' else V if x=='VERTEX' else [closed] if False else []).append(cur); 
    else:
        cur[c]=x
        if c=='8': layers.add(x)
        if cur['t']=='POLYLINE' and c=='70': closed=x
c=[(float(q['10']),float(q['20']),2*float(q['40'])) for q in C]; print('circles',c,'unique',len(set(c))==len(c),'layers',layers)
X=[float(q['10']) for q in V];Y=[float(q['20']) for q in V]; print('outline',len(V),'closed flag',closed,'size',max(X)-min(X),max(Y)-min(Y))
big=max(c,key=lambda q:q[2])
for q in c:
    if q!=big: d=math.hypot(q[0]-big[0],q[1]-big[1]); print(' hole',q,'from middle',(round(q[0]-big[0],3),round(q[1]-big[1],3)),'strip',round(d-big[2]/2-q[2]/2,3))
s=E.parse(T+'cabin-test-panel.svg').getroot(); print('svg',s.get('width'),s.get('height'),s.get('viewBox'),[(q.get('cx'),q.get('cy'),q.get('r')) for q in s.iter('{http://www.w3.org/2000/svg}circle')],[q.get('d') for q in s.iter('{http://www.w3.org/2000/svg}path')])
