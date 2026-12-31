import struct,json,array,math,itertools,time
t0=time.time()
f=open('Leven.bin','rb'); nt,nb,ng=struct.unpack('iii',f.read(12)); f.read(4*nb+12*ng); T=array.array('f',f.read(36*nt)); A=array.array('i',f.read(12*nt)); nm=json.load(open('Leven.bin.json')); N=nm['names']; cx,cy,_=nm['cen']['1']
z0,z1=-4.02,-2.43; pts={'rear':set(),'deflector':set()}
for i in range(nt):
    n=N[A[3*i]].split('.')[-1]
    if not N[A[3*i]].startswith('cabin') or n not in pts: continue
    p=[(T[9*i+3*k]-cx,T[9*i+3*k+1]-cy,T[9*i+3*k+2]) for k in range(3)]
    if max(q[2] for q in p)<z0+.05 or min(q[2] for q in p)>z1-.05: continue
    m=max(math.dist(p[0],p[1]),math.dist(p[1],p[2]),math.dist(p[0],p[2])); S=min(150,int(m/.2)+1)
    for a in range(S+1):
        for b in range(S+1-a):
            u,v=a/S,b/S; x,y,z=[p[0][k]+u*(p[1][k]-p[0][k])+v*(p[2][k]-p[0][k]) for k in range(3)]
            if z0+.02<z<z1-.02 and x>-3 and math.hypot(x,y)<27: pts[n].add((round(x*10),round(y*10)))
print({k:len(v) for k,v in pts.items()},round(time.time()-t0,1))
H=[(20,6.35-2.54*i,.85,.3) for i in range(6)]+[(13.5,6,.9,.3),(8.49,-2.49,1.5,.3),(0,16.75,1.5,.3),(0,-12,2.7,.4),(11.4,2.19,.8,.3),(11.4,9.81,.8,.3),(1.8,6,3.6,.0),(0,0,2.3,1)]
def rect(a,r,o): c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); return (r*c,r*s,c,s,3.4 if o else 2.5,2.5 if o else 3.4)   # centre, radial dir, half radial, half tangential
def pd(R,x,y): dx,dy=x-R[0],y-R[1]; return math.hypot(max(0,abs(dx*R[2]+dy*R[3])-R[4]),max(0,abs(-dx*R[3]+dy*R[2])-R[5]))
def ok(a,r,o,bodyonly=False):
    R=rect(a,r,o)
    for x,y,d,g in H:
        for s in(1,-1):
            if pd(R,x*s,y)<d+g: return False
    # case: moulded body 5x5 is tall; pads/leads lie flat on the board but keep them inside too
    B=(R[0],R[1],R[2],R[3],2.5,2.7) if not o else (R[0],R[1],R[2],R[3],2.7,2.5)
    for k,g in(('rear',1.0),('deflector',.2)):
        for x,y in pts[k]:
            if abs(x/10-B[0])<5 and abs(y/10-B[1])<5 and pd(B,x/10,y/10)<g: return False
    c=[math.hypot(R[0]+i*R[4]*R[2]-j*R[5]*R[3],R[1]+i*R[4]*R[3]+j*R[5]*R[2]) for i in(1,-1) for j in(1,-1)]
    return max(c)<23.7
C={}
for a in range(-88,90,2):
    for r in [18]+[18+s*q/4 for q in range(1,21) for s in(-1,1)]:
        if r>20.5: continue
        o=next((o for o in(0,1) if ok(a,r,o)),None)
        if o is not None: C[a]=(r,o); break
print('angles that fit (angle: radius, turned)',C,round(time.time()-t0,1))
def sep(P,Q):
    def cr(R): return [(R[0]+i*R[4]*R[2]-j*R[5]*R[3],R[1]+i*R[4]*R[3]+j*R[5]*R[2]) for i in(1,-1) for j in(1,-1)]
    a,b=cr(P),cr(Q); best=-9
    for R in(P,Q):
        for ax in((R[2],R[3]),(-R[3],R[2])):
            p=[x*ax[0]+y*ax[1] for x,y in a]; q=[x*ax[0]+y*ax[1] for x,y in b]; best=max(best,min(q)-max(p),min(p)-max(q))
    return best
out=[]
for s in itertools.combinations(sorted(C),4):
    g=[2*(s[0]+90)]+[y-x for x,y in zip(s,s[1:])]+[2*(90-s[3])]
    if min(g)<20: continue
    Z=sum(x*x*(1 if i in(0,4) else 2) for i,x in enumerate(g))
    out.append((Z,max(g),s,g))
out.sort(); keep=[]
for q in out:
    s=q[2]; R=[rect(a,*C[a]) for a in s]; mir=lambda a:rect(180-a,*C[a])
    if min([sep(x,y) for x,y in zip(R,R[1:])]+[sep(R[0],mir(s[0])),sep(R[3],mir(s[3]))])<.4: continue
    if all(sum(abs(x-y) for x,y in zip(s,k[2]))>=6 for k in keep): keep.append(q)
    if len(keep)==6: break
for q in keep: print(q[2],'gaps',q[3],[C[a] for a in q[2]])
json.dump([[ (a,*C[a]) for a in q[2]] for q in keep],open('keep.json','w'))
