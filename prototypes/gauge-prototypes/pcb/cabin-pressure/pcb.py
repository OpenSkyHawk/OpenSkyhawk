import pcbnew as K,re,math,sys
R='~/Desktop/Dev Projects/A-4 Test/PCB/'; D=R+'Center_Console/Instrument_Panel/Cabin_Pressure/Cabin_Pressure'
KF='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'
W='<scratch>/cabpcb/'
nm=lambda v:int(round(v*1e6)); CX,CY=150.,100.
P=lambda x,y:K.VECTOR2I(nm(CX+x),nm(CY-y))   # model frame: needle shaft is 0,0 and y goes up
t=open(W+'cab.net').read()
def blk(t,i):
    d=0;q=False
    for j in range(i,len(t)):
        c=t[j]
        if c=='"' and t[j-1]!='\\': q=not q
        if q: continue
        if c=='(':d+=1
        elif c==')':
            d-=1
            if d==0:return t[i:j+1]
comps={}
for m in re.finditer(r'\(comp\s',t):
    b=blk(t,m.start()); f=lambda k:re.search(r'\(%s "([^"]*)"\)'%k,b)[1]
    b2=b[b.rfind('(tstamps'):]
    comps[f('ref')]=dict(val=f('value'),fp=f('footprint'),ts=re.search(r'"([0-9a-f-]{36})"',b2)[1],fields=dict(re.findall(r'\(field\s*\(name "([^"]*)"\)\s*"([^"]*)"\)',b)))
b=K.BOARD(); b.SetFileName(D+'.kicad_pcb'); ds=b.GetDesignSettings(); ds.SetBoardThickness(nm(1.6)); ds.SetAuxOrigin(P(0,0)); ds.SetGridOrigin(P(0,0))
nets={}; pin2net={}
for m in re.finditer(r'\(net\s+\(code',t):
    q=blk(t,m.start()); n=re.search(r'\(name "([^"]*)"',q)[1]; ni=K.NETINFO_ITEM(b,n); b.Add(ni); nets[n]=ni
    for r,p in re.findall(r'\(ref "([^"]*)"\)\s*\(pin "([^"]*)"',q): pin2net[r,p]=n
F={}
for r,c in comps.items():
    lib,name=c['fp'].split(':'); f=K.FootprintLoad(R+'Libraries/OpenSkyhawk.pretty' if lib=='OpenSkyhawk' else KF+lib+'.pretty',name); assert f,c['fp']
    f.SetFPID(K.LIB_ID(lib,name)); f.SetReference(r); f.SetValue(c['val']); f.SetPath(K.KIID_PATH('/'+c['ts'])); f.SetSheetname('/'); f.SetSheetfile('Cabin_Pressure.kicad_sch')
    for k,v in c['fields'].items():
        if v and k not in('Reference','Value','Footprint','Datasheet','Description'): f.SetField(k,v); f.GetField(k).SetVisible(False)
    for k in('Datasheet','Description'):
        if k in c['fields']: f.SetField(k,c['fields'][k]); f.GetField(k).SetVisible(False)
    b.Add(f); F[r]=f
    for p in f.Pads():
        n=pin2net.get((r,p.GetNumber()))
        if n: p.SetNet(nets[n])
def put(r,x,y,a=0,back=False,ref=None,rs=1.0):
    f=F[r]; f.SetPosition(P(x,y))
    if back: f.Flip(P(x,y),K.FLIP_DIRECTION_LEFT_RIGHT)
    f.SetOrientationDegrees(a); v=f.Reference(); v.SetTextSize(K.VECTOR2I(nm(rs),nm(rs))); v.SetTextThickness(nm(.15))
    if ref: v.SetPosition(P(*ref)); v.SetTextAngleDegrees(0)
def pad(r,n): p=[p for p in F[r].Pads() if p.GetNumber()==n][0].GetPosition(); return p.x/1e6-CX,CY-p.y/1e6
put('U1',0,6,90,ref=(0,11))
put('MOT1',0,6,0,back=True,ref=(-7,4))
LA=eval(sys.argv[2]) if len(sys.argv)>2 else (60,8,172,120,-28,-60,-150,-120)
def crt(f): return f.GetCourtyard(K.B_CrtYd if f.IsFlipped() else K.F_CrtYd)
def cc(r): q=crt(F[r]).BBox().GetCenter(); return q.x/1e6-CX,CY-q.y/1e6
def plug(r,n,row,mid,axis):   # pin row on `row`, pins centred on `mid`, body toward the board's middle
    for a in((0,180) if axis=='x' else (90,270)):
        put(r,0,0,a,back=not F[r].IsFlipped()); q=[pad(r,str(i)) for i in range(1,n+1)]; mx=sum(p[0] for p in q)/n; my=sum(p[1] for p in q)/n
        dx,dy=((mid-mx,row-my) if axis=='x' else (row-mx,mid-my)); F[r].Move(K.VECTOR2I(nm(dx),nm(-dy))); c=cc(r)
        if abs(c[1] if axis=='x' else c[0])<abs(row): break
    print(r,'courtyard centre',[round(v,2) for v in cc(r)],'pins',[tuple(round(v,2) for v in pad(r,str(i))) for i in range(1,n+1)])
plug('J1',6,-20.5,0,'x'); plug('J2',3,-20.35,-4.25,'y')
for q_ in('J1','J2'): F[q_].Reference().SetLayer(K.B_Fab)
L=[(18*math.cos(math.radians(a)),18*math.sin(math.radians(a)),-math.sin(math.radians(a)),math.cos(math.radians(a))) for a in LA]
# order each string around the ring so its wires stay short: right side to left side
order=eval(sys.argv[1]) if len(sys.argv)>1 else [4,0,3,6, 5,1,2,7]
for i,k in enumerate(order):
    x,y,ux,uy=L[k]; a=math.degrees(math.atan2(uy,ux)); r='LED%d'%(i+1)
    # pad 1 (K) sits at +x of the footprint; turn it so K faces the LED before it
    prev=None if i%4==0 else L[order[i-1]]; nxt=None if i%4==3 else L[order[i+1]]
    d=lambda s:(0 if prev is None else math.hypot(x+s*2.4*ux-prev[0],y+s*2.4*uy-prev[1]))-(0 if nxt is None else math.hypot(x+s*2.4*ux-nxt[0],y+s*2.4*uy-nxt[1]))
    s=1 if d(1)<=d(-1) else -1; put(r,x,y,a if s==1 else a+180); px,py=pad(r,'1'); 
    for g in F[r].GraphicalItems():
        if g.GetLayer()==K.F_Cu:
            c=g.GetBoundingBox().GetCenter(); q=min(F[r].Pads(),key=lambda q:(q.GetPosition()-c).EuclideanNorm()); g.SetNet(q.GetNet())
    F[r].SetAllowSolderMaskBridges(True)
    F[r].Reference().SetPosition(P(x,y)); F[r].Reference().SetTextAngleDegrees(0); F[r].Reference().SetLayer(K.F_Fab)

def mid(r,x,y,a):
    put(r,0,0,a,back=not F[r].IsFlipped()); c=cc(r); F[r].Move(K.VECTOR2I(nm(x-c[0]),nm(c[1]-y)))
CH=eval(sys.argv[3]) if len(sys.argv)>3 else dict(U5=(20.0,-.6,(90,270)),U3=(-11.05,-12.85,(90,270)),U2=(1.45,-12.85,(90,270)),U4=(12.6,-12.6,(0,180)))
NEAR=dict(U5=('2',20,9),U3=('16',-4.9,-12),U2=('16',7.7,-12),U4=('12',18,-12))
for r,(x,y,aa) in CH.items():
    n_,tx,ty=NEAR[r]; sc={}
    for a in aa: mid(r,x,y,a); p=min(math.hypot(q.GetPosition().x/1e6-CX-tx,CY-q.GetPosition().y/1e6-ty) for q in F[r].Pads() if q.GetNumber()==n_); sc[p]=a
    mid(r,x,y,sc[min(sc)]); print(r,'turned',sc[min(sc)])
S=.25; NN=100; free=set()
def polys(ps): return [[(ps.Outline(a).CPoint(c).x/1e6-CX,CY-ps.Outline(a).CPoint(c).y/1e6) for c in range(ps.Outline(a).PointCount())] for a in range(ps.OutlineCount())]
def ins(p,x,y):
    v=False
    for (a,c),(d,e) in zip(p,p[1:]+p[:1]):
        if (c>y)!=(e>y) and x<(d-a)*(y-c)/(e-c)+a: v=not v
    return v
motor=[q for g_ in F['MOT1'].GraphicalItems() if g_.GetClass()=='PCB_SHAPE' and g_.GetShape()==K.SHAPE_T_POLY for q in polys(g_.GetPolyShape())]
obs=motor+[q for r in('J1','J2','U2','U3','U4','U5') for q in polys(crt(F[r]))]
for r in('U2','U3','U4','U5','J1','J2'):
    bb=crt(F[r]).BBox(); cs=[(x/1e6-CX,CY-y/1e6) for x in(bb.GetLeft(),bb.GetRight()) for y in(bb.GetTop(),bb.GetBottom())]
    print(r,'max radius',round(max(math.hypot(*c) for c in cs),2),'x',round(min(c[0] for c in cs),1),round(max(c[0] for c in cs),1),'y',round(min(c[1] for c in cs),1),round(max(c[1] for c in cs),1))
for a in range(-NN,NN):
    for c in range(-NN,NN):
        x,y=(a+.5)*S,(c+.5)*S
        if math.hypot(x,y)>24.1 or x>23.7 or y<-23.7 or any(ins(o,x+i_*.12,y+j_*.12) for o in obs for i_ in(-1,1) for j_ in(-1,1)): continue
        free.add((a,c))
T=[('C4',[('1','U3','16')]),('C3',[('1','U2','16')]),('C2',[('1','U5','2')]),('C1',[('1','U5','3')]),('C7',[('1','U4','12'),('2','U4','11')]),('C8',[('1','U4','14')]),('C6',[('1','U4','12')]),('C5',[('1','U4','12')]),('R6',[('1','U3','9')]),('R5',[('1','U3','11')]),('R4',[('2','U1','2')]),('R3',[('1','U4','1')]),('R1',[('1','LED4','2')]),('R2',[('1','LED8','2')])]
for r,tg in T:
    best=None
    put(r,0,0,0,back=not F[r].IsFlipped())
    for ang in(0,90,180,270):
        F[r].SetOrientationDegrees(ang); F[r].SetPosition(P(0,0)); bb=crt(F[r]).BBox(); ox=bb.GetLeft()/1e6-CX; oy=CY-bb.GetBottom()/1e6; w=math.ceil(bb.GetWidth()/1e6/S-.01); h=math.ceil(bb.GetHeight()/1e6/S-.01)
        pp=[(pad(r,p),pad(t,tp)) for p,t,tp in tg]
        for (a,c) in free:
            if (a+w-1,c+h-1) not in free or (a,c+h-1) not in free or (a+w-1,c) not in free: continue
            X=a*S-ox; Y=c*S-oy; cost=sum(math.hypot(p[0]+X-t[0],p[1]+Y-t[1]) for p,t in pp)
            if best and cost>=best[0]: continue
            if all((a+u,c+v) in free for u in range(w) for v in range(h)): best=(cost,ang,X,Y,a,c,w,h)
    assert best,r
    _,ang,X,Y,a,c,w,h=best; F[r].SetOrientationDegrees(ang); F[r].SetPosition(P(X,Y)); free-={(a+u,c+v) for u in range(w) for v in range(h)}
    v=F[r].Reference(); v.SetPosition(P(*cc(r))); v.SetLayer(K.B_Fab); print(r,'at',round(X,1),round(Y,1),ang,'reach',round(best[0],1))
for r in('U2','U3','U4','U5'): F[r].Reference().SetPosition(P(*cc(r))); F[r].Reference().SetLayer(K.B_Fab)
c=cc('U4'); gn=[p for p in F['U4'].Pads() if p.GetNumber()=='17' and p.GetNetname()]
o=math.radians(F['U4'].GetOrientationDegrees())
fp_=[p for f in F.values() for p in f.Pads() if p.IsOnLayer(K.F_Cu) and not(f.GetReference()=='U4')]; done=[]
for a,d in sorted([(a*.25,sg*d) for a in range(-5,6) for sg in(-1,1) for d in(1.65,1.9,2.1)],key=lambda q:-math.hypot(*q)):
    x,y=c[0]+a*math.cos(o)-d*math.sin(o),c[1]+a*math.sin(o)+d*math.cos(o)
    if any(p.GetEffectiveShape(K.F_Cu).Collide(P(x,y),nm(.55)) for p in fp_) or any(math.hypot(x-u,y-w)<1.2 for u,w in done) or len(done)==4: continue
    done.append((x,y)); v=K.PCB_VIA(b); v.SetPosition(P(x,y)); v.SetDrill(nm(.3)); v.SetWidth(nm(.6)); v.SetNet(nets['GND']); b.Add(v)
print('ground vias under U4:',len(done))
def seg(a,b_):
    g=K.PCB_SHAPE(b); g.SetShape(K.SHAPE_T_SEGMENT); g.SetLayer(K.Edge_Cuts); g.SetWidth(nm(.05)); g.SetStart(P(*a)); g.SetEnd(P(*b_)); b.Add(g)
def arc(a,m,c):
    g=K.PCB_SHAPE(b); g.SetShape(K.SHAPE_T_ARC); g.SetLayer(K.Edge_Cuts); g.SetWidth(nm(.05)); g.SetArcGeometry(P(*a),P(*m),P(*c)); b.Add(g)
r=24.7; fl=24.3; h=math.sqrt(r*r-fl*fl); d45=r/math.sqrt(2)
seg((fl,-h),(fl,h)); seg((-h,-fl),(h,-fl)); arc((h,-fl),(d45,-d45),(fl,-h)); arc((fl,h),(-d45,d45),(-h,-fl))
def txt(s,x,y,l,a=0,sz=1.0,j=None):
    q=K.PCB_TEXT(b); q.SetText(s); q.SetPosition(P(x,y)); q.SetLayer(l); q.SetTextSize(K.VECTOR2I(nm(sz),nm(sz))); q.SetTextThickness(nm(.15)); q.SetTextAngleDegrees(a); q.SetMirrored(l==K.B_SilkS); b.Add(q)
for r,ns in(('J1',['SCK','LAT','LD','IN','OUT','RET']),('J2',['12V','GND','5V'])):
    for i,n in enumerate(ns):
        x,y=pad(r,str(i+1))
        if r=='J1': txt(n,x,-22.7,K.F_SilkS,0,.8)
        else: txt(n,-22.7,y,K.F_SilkS,90,.8); txt(n,-15.85,y,K.B_SilkS,90,.8)
txt('REVISION 0.1.0',0,13.6,K.B_SilkS); txt('CABIN PRESSURE',0,12.0,K.B_SilkS)
K.SaveBoard(D+'.kicad_pcb',b)
for q in('U1','MOT1'): print(q,[(p.GetNumber(),round(p.GetPosition().x/1e6-CX,2),round(CY-p.GetPosition().y/1e6,2),round(p.GetDrillSize().x/1e6,2),p.GetNetname()) for p in F[q].Pads()])
