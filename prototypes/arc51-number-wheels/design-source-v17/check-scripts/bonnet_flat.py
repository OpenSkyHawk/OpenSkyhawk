import math,sys
out=sys.argv[1]
A,B=25.,18.; skin=1.6; low=.2; edge=5.; rows=15; slits=3; bridge=3.; t0=math.radians(40)
ya,yb=-101.6+1.5,-16.; g=lambda y:.7+.28*(y-ya)/(yb-ya)
y0,y1=ya+1.5+.4,yb-1.5-.4
def sec(y,off):
    G=g(y)
    def n(t):
        q=math.hypot(B*math.cos(t),A*math.sin(t)); return B*math.cos(t)/q,A*math.sin(t)/q
    def p(t): return (A*G*math.cos(t)+off*n(t)[0],y,B*G*math.sin(t)+off*n(t)[1])
    def e(w):
        nx,nz=n(t0); return (w*(A*G*math.cos(t0)+off*nx+edge*G*nz),y,B*G*math.sin(t0)+off*nz-edge*G*nx)
    T=lambda k:t0+(math.pi-2*t0)*k/N
    return [e(1)]+[p(T(k)) for k in range(N+1)]+[e(-1)]
N=rows*20
mid=low+skin/2
def unroll(off):
    P,Q=sec(y0,off),sec(y1,off); d=math.dist
    def third(a,b,ra,rb,s):
        D=d(a,b); x=(ra*ra-rb*rb+D*D)/2/D; h=math.sqrt(max(ra*ra-x*x,0)); ux,uy=(b[0]-a[0])/D,(b[1]-a[1])/D
        return (a[0]+ux*x-s*uy*h,a[1]+uy*x+s*ux*h)
    p=[(0.,0.)]; q=[(0.,d(P[0],Q[0]))]
    for i in range(1,len(P)):
        p.append(third(p[-1],q[-1],d(P[i-1],P[i]),d(Q[i-1],P[i]),-1))
        q.append(third(p[-1],q[-1],d(P[i],Q[i-1]),d(Q[i-1],Q[i]),1) if False else third(q[-1],p[-1],d(Q[i-1],Q[i]),d(P[i],Q[i]),1))
    return p,q
p,q=unroll(mid)
# turn it so that the middle generator is upright
m=1+N//2; an=math.atan2(q[m][0]-p[m][0],q[m][1]-p[m][1]); c,s=math.cos(an),math.sin(an)
R=lambda v:(v[0]*c-v[1]*s,v[0]*s+v[1]*c); p=[R(v) for v in p]; q=[R(v) for v in q]
if sum(v[0] for v in p[m:])<sum(v[0] for v in p[:m]): p=[(-x,y) for x,y in p]; q=[(-x,y) for x,y in q]
lerp=lambda a,b,u:(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u)
def notch(a,b,ins):  # points along one side edge with the two strap notches
    r=[a]; L=math.dist(a,b); ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L
    for y in(-74,-42):
        u=(y-y0)/(y1-y0)
        for du,k in((-2.5,0),(-2.5,1),(2.5,1),(2.5,0)):
            z=lerp(a,b,u+du/L); r.append((z[0]+ins*k,z[1]))
    return r+[b]
outline=notch(p[0],q[0],1.)+q[1:-1]+notch(p[-1],q[-1],-1.)[::-1]+p[1:-1][::-1]
L=y1-y0; pitch=L/slits
def segs(odd):
    r=[]
    if odd:
        for k in range(slits): r.append((bridge if k==0 else k*pitch+bridge/2, L-bridge if k==slits-1 else (k+1)*pitch-bridge/2))
    else:
        r=[(0,pitch/2-bridge/2)]+[((k+.5)*pitch+bridge/2,(k+1.5)*pitch-bridge/2) for k in range(slits-1)]+[((slits-.5)*pitch+bridge/2,L)]
    return r
lines=[]
for j in range(1,rows+1):
    i=1+int((j-.5)*20)
    lines+=[(lerp(p[i],q[i],a/L),lerp(p[i],q[i],b/L)) for a,b in segs(j%2)]
mx=min(x for x,_ in outline)-6; my=min(y for _,y in outline)-6
# bend test: same slits, at the closest spacing of the narrow end
i0=11; gap=math.dist(p[i0],p[i0+20]); W=gap*(rows-1)+16
strip=[(0,0),(W,0),(W,L),(0,L)]; sl=[((8+gap*(j-1),a),(8+gap*(j-1),b)) for j in range(1,rows+1) for a,b in segs(j%2)]
def write(name,out_,lin,ox,oy):
    X=lambda v:(v[0]-ox,v[1]-oy); H=270
    o=[X(v) for v in out_]; l=[(X(a),X(b)) for a,b in lin]
    f=lambda v:f'{v[0]:.3f},{H-v[1]:.3f}'
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="500mm" height="270mm" viewBox="0 0 500 270"><g fill="none" stroke-width="0.1"><path stroke="#0000ff" d="'+' '.join(f'M{f(a)} L{f(b)}' for a,b in l)+'"/><path stroke="#ff0000" d="M'+' L'.join(f(v) for v in o)+' Z"/></g></svg>'
    open(f'{out}/{name}.svg','w').write(svg)
    d=['0','SECTION','2','HEADER','9','$INSUNITS','70','4','0','ENDSEC','0','SECTION','2','ENTITIES','0','POLYLINE','8','OUTLINE','66','1','70','1']
    for v in o: d+=['0','VERTEX','8','OUTLINE','10',f'{v[0]:.4f}','20',f'{v[1]:.4f}']
    d+=['0','SEQEND']
    for a,b in l: d+=['0','LINE','8','SLITS','10',f'{a[0]:.4f}','20',f'{a[1]:.4f}','11',f'{b[0]:.4f}','21',f'{b[1]:.4f}']
    open(f'{out}/dxf/{name}.dxf','w').write('\n'.join(d+['0','ENDSEC','0','EOF',''])); 
    print(name,'size',round(max(x for x,_ in o)-min(x for x,_ in o),1),'x',round(max(y for _,y in o)-min(y for _,y in o),1),'slits',len(l))
write('bonnet-flat-1.6mm',outline,lines,mx,my); write('bend-test-1.6mm',strip,sl,-6,-6)
for nm,P in(('nose',p),('wide',q)): print(nm,'row spacing side/mid',round(math.dist(P[11],P[31]),2),round(math.dist(P[m-10],P[m+10]),2),'width',round(sum(math.dist(P[i],P[i+1]) for i in range(len(P)-1)),1))
R=lambda G,t:((A*math.sin(t))**2+(B*math.cos(t))**2)**1.5/A/B*G+low
print('tightest inside radius',round(R(g(y0),t0),1),'top',round(R(g(y0),math.pi/2),1),'overlap of slits',round((pitch-2*bridge)/2,1))
