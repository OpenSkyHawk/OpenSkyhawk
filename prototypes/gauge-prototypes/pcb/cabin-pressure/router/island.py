import pcbnew as K,math,sys
f,g=sys.argv[1:3]; b=K.LoadBoard(f); n=b.FindNet('GND').GetNetCode(); LL=(K.F_Cu,K.B_Cu); V=lambda x,y:K.VECTOR2I(round(x*1e6),round(y*1e6))
A0=[z.GetFilledArea()/1e12 for z in b.Zones()]
for z in b.Zones(): z.SetIslandRemovalMode(K.ISLAND_REMOVAL_MODE_NEVER)
K.ZONE_FILLER(b).Fill(b.Zones()); P={z.GetFirstLayer():z.GetFilledPolysList(z.GetFirstLayer()) for z in b.Zones()}
par={}
def find(a):
    while par.setdefault(a,a)!=a: a=par[a]
    return a
def at(l,x,y,r=0):
    q=P[l]
    for i in range(q.OutlineCount()):
        if q.Contains(V(x,y),i): return i
    return -1
hol=[];smd=[]
def touch(l,x,y,r):
    s=set()
    for k in range(16):
        i=at(l,x+r*math.cos(k*math.pi/8),y+r*math.sin(k*math.pi/8))
        if i>=0: s.add((l,i))
    return s
for q in b.GetFootprints():
    for p in q.Pads():
        x,y=p.GetPosition().x/1e6,p.GetPosition().y/1e6; d=p.GetDrillSize().x/2e6
        if d: hol.append((x,y,d))
        else: smd.append(p)
        if p.GetNetCode()==n:
            s=set()
            for l in LL:
                if p.IsOnLayer(l):
                    bb=p.GetBoundingBox(); 
                    for r in(1.3,1.45): s|=touch(l,x,y,max(bb.GetWidth(),bb.GetHeight())/2e6+.6 if d else r)
            s.add(('net',0)) if d else None
            s=list(s)
            for a in s[1:]: par[find(a)]=find(s[0])
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA': hol.append((t.GetPosition().x/1e6,t.GetPosition().y/1e6,.2))
    if t.GetNetCode()!=n: continue
    s=[]
    if t.GetClass()=='PCB_VIA': s=[(l,at(l,t.GetPosition().x/1e6,t.GetPosition().y/1e6)) for l in LL]
    s=[a for a in s if a[1]>=0]+[('net',0)]
    for a in s[1:]: par[find(a)]=find(s[0])
sz={(l,i):P[l].Outline(i).Area()/1e12 for l in LL for i in range(P[l].OutlineCount())}
def cand(R):
    C=[]
    for i in range(-240,241,2):
        for j in range(-240,241,2):
            x,y=150+i/10,100+j/10
            if any(math.hypot(x-h[0],y-h[1])<h[2]+.7 for h in hol): continue
            if not all(P[l].Contains(V(x+R*math.cos(a*math.pi/6),y+R*math.sin(a*math.pi/6))) for l in LL for a in range(12)): continue
            v=V(x,y)
            if any(p.GetBoundingBox().GetInflated(420000).Contains(v) for p in smd): continue
            C.append((x,y,(LL[0],at(LL[0],x,y)),(LL[1],at(LL[1],x,y))))
    return C
add=[]
for R in(.6,.45,.33):
    C=cand(R)
    while True:
        o=[c for c in C if find(c[2])!=find(c[3]) and (find(('net',0)) in(find(c[2]),find(c[3]))) and all(math.hypot(c[0]-a,c[1]-d)>.85 for a,d in add)]
        if not o: break
        c=max(o,key=lambda c:sz[c[2]]+sz[c[3]]); par[find(c[2])]=find(c[3]); add.append(c[:2])
for x,y in add:
    v=K.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(600000); v.SetDrill(300000); v.SetNetCode(n); b.Add(v)
root=find(('net',0)); print('vias added',len(add),'still loose',[(('F','B')[LL.index(k[0])],round(a,1),tuple(round(v/1e6,1) for v in P[k[0]].Outline(k[1]).BBox().Centre())) for k,a in sorted(sz.items(),key=lambda q:-q[1]) if find(k)!=root and a>.5])
for z in b.Zones(): z.SetIslandRemovalMode(K.ISLAND_REMOVAL_MODE_ALWAYS)
b.BuildConnectivity(); K.ZONE_FILLER(b).Fill(b.Zones()); K.SaveBoard(g,b); print('ground fill mm2 F/B before',[round(a) for a in A0],'after',[round(z.GetFilledArea()/1e12) for z in b.Zones()],'vias',sum(t.GetClass()=='PCB_VIA' for t in b.GetTracks()))
