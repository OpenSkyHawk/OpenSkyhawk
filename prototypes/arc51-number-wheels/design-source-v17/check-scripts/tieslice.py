# slices the left half's STL through each tie slot; walks the tie's middle path and measures free height and width around it
import struct,math,sys,re
d=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',d[80:84])[0]
T=[struct.unpack('<9f',d[84+50*i+12:84+50*i+48]) for i in range(n)]
src=open('gen-e67d/gen.py').read(); TIES=eval(re.search(r"TIES=(\[.*?\])\nTW",src,re.S).group(1)); G=2.0
def ray(o,v,far=30):
    best=far
    for t in N:
        a,b,c=t[0:3],t[3:6],t[6:9]
        e1=[b[i]-a[i] for i in(0,1,2)]; e2=[c[i]-a[i] for i in(0,1,2)]
        p=(v[1]*e2[2]-v[2]*e2[1],v[2]*e2[0]-v[0]*e2[2],v[0]*e2[1]-v[1]*e2[0]); q=sum(e1[i]*p[i] for i in(0,1,2))
        if abs(q)<1e-12: continue
        s=[o[i]-a[i] for i in(0,1,2)]; u=sum(s[i]*p[i] for i in(0,1,2))/q
        if u<-1e-7 or u>1+1e-7: continue
        r=(s[1]*e1[2]-s[2]*e1[1],s[2]*e1[0]-s[0]*e1[2],s[0]*e1[1]-s[1]*e1[0]); w=sum(v[i]*r[i] for i in(0,1,2))/q
        if w<-1e-7 or u+w>1+1e-7: continue
        k=sum(e2[i]*r[i] for i in(0,1,2))/q
        if 1e-6<k<best: best=k
    return best
for nm,k,a,m,b,c,s_ in TIES:
    F={'side':-36.9,'floor':-26.5,'roof':26.0,'back':106.6}[k]
    def P(u,v,w):
        return {'side':(F+u,a+w,m+v),'floor':(m+v,a+w,F+u),'roof':(m+v,a+w,F-u),'back':(a+w,F+u,m+v)}[k]
    ce=P(2,0,0); N=[t for t in T if all(min(t[i],t[i+3],t[i+6])<ce[i]+22 and max(t[i],t[i+3],t[i+6])>ce[i]-22 for i in(0,1,2))]
    R=b+c+G/2; lim=math.acos((c-.0)/R); res=[];ws=[];walk=99;inner=99
    D=lambda p,q:[q[i]-p[i] for i in(0,1,2)]
    K=24; pts=[(R*math.cos(x)-c,R*math.sin(x)) for x in[lim*(-1+2*(i+.5)/K) for i in range(K)]]
    for i,(u,v) in enumerate(pts):
        th=math.atan2(v,u+c); o=P(u,v,0.013); O=P(0,0,0); 
        rd=D(O,P(math.cos(th),math.sin(th),0)); sd=D(O,P(0,0,1))
        up=ray(o,rd); dn=ray(o,[-x for x in rd]); wd=ray(o,sd)+ray(o,[-x for x in sd])
        lens=math.hypot(u+c,v)*math.cos(th)-c # depth
        res.append((up,dn)); ws.append(wd)
        if i<K-1:
            q=P(*pts[i+1],0.013); vv=D(o,q); l=math.sqrt(sum(x*x for x in vv)); h=ray(o,[x/l for x in vv]); walk=min(walk,h-l)
    mid=res[K//2]; o=P(b+G+.01,0,.013); inw=ray(o,D(P(0,0,0),P(1,0,0))); br=ray(P(b-.01,0,.013),D(P(0,0,0),P(-1,0,0)))
    print(f"{nm}: outward room {min(x[0] for x in res):.2f}, toward bridge {min(x[1] for x in res):.2f}, least height {min(sum(x) for x in res):.2f}, least width {min(ws):.2f}, path {'OPEN' if walk>0 else 'BLOCKED'}, wall inward {inw:.2f}, bridge {br:.2f}")
