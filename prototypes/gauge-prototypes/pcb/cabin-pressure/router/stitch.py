import pcbnew as K,math,sys
f,g=sys.argv[1:3]; b=K.LoadBoard(f); n=b.FindNet('GND').GetNetCode()
Z={z.GetFirstLayer():z.GetFilledPolysList(z.GetFirstLayer()) for z in b.Zones()}
hol=[]
for q in b.GetFootprints():
    for p in q.Pads():
        if p.GetDrillSize().x: hol.append((p.GetPosition().x/1e6,p.GetPosition().y/1e6,p.GetDrillSize().x/2e6))
smd=[p for q in b.GetFootprints() for p in q.Pads() if not p.GetDrillSize().x]
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA': hol.append((t.GetPosition().x/1e6,t.GetPosition().y/1e6,.15))
R=.33; ok=[]
def piece(P,x,y):
    for i in range(P.OutlineCount()):
        S=P.UnitSet(i) if hasattr(P,'UnitSet') else None
        if P.Contains(K.VECTOR2I(int(x*1e6),int(y*1e6)),i): return i
    return -1
F,B=Z[K.F_Cu],Z[K.B_Cu]; par={}
def find(a):
    while par.setdefault(a,a)!=a: a=par[a]
    return a
C=[]
for i in range(-240,241,4):
    for j in range(-240,241,4):
        x,y=150+i/10,100+j/10
        if all(P.Contains(K.VECTOR2I(int((x+R*math.cos(a*math.pi/6))*1e6),int((y+R*math.sin(a*math.pi/6))*1e6))) for P in(F,B) for a in range(12)) and all(math.hypot(x-h[0],y-h[1])>h[2]+.7 for h in hol):
            v=K.VECTOR2I(int(x*1e6),int(y*1e6))
            if all(not p.GetBoundingBox().GetInflated(450000).Contains(v) for p in smd): C.append((x,y,('F',piece(F,x,y)),('B',piece(B,x,y))))
add=[]
for sp,need in((.9,True),(5,False)):
    for x,y,p,q in C:
        if any(math.hypot(x-a,y-c)<sp for a,c in add): continue
        if need and find(p)==find(q): continue
        par[find(p)]=find(q); add.append((x,y))
for x,y in add:
    v=K.PCB_VIA(b); v.SetPosition(K.VECTOR2I(round(x*1e6),round(y*1e6))); v.SetWidth(600000); v.SetDrill(300000); v.SetNetCode(n); b.Add(v)
b.BuildConnectivity(); K.ZONE_FILLER(b).Fill(b.Zones()); K.SaveBoard(g,b)
for l,P in(('F',F),('B',B)):
    for i in range(P.OutlineCount()): print(l,i,'group',find((l,i)),'%.0f mm2'%(P.Outline(i).Area()/1e12))
print('stitches',len(add))
