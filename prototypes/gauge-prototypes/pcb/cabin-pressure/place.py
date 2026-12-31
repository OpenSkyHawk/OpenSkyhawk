import pcbnew as K,re,math,sys,json
B=sys.argv[1]; MO=B=='motor'; NAME='Gauge_Motor_Board' if MO else 'Gauge_Main_Board'
R='~/Desktop/Dev Projects/A-4 Test/PCB/'; D=R+'Center_Console/Instrument_Panel/'+NAME+'/'+NAME
KF='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'
W='<scratch>/cabpcb/'
nm=lambda v:int(round(v*1e6)); CX,CY=150.,100.
P=lambda x,y:K.VECTOR2I(nm(CX+x),nm(CY-y))   # model frame: needle shaft is 0,0 and y goes up
t=open(W+B+'.net').read()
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
    f.SetFPID(K.LIB_ID(lib,name)); f.SetReference(r); f.SetValue(c['val']); f.SetPath(K.KIID_PATH('/'+c['ts'])); f.SetSheetname('/'); f.SetSheetfile(NAME+'.kicad_sch')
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

def crt(f): return f.GetCourtyard(K.B_CrtYd if f.IsFlipped() else K.F_CrtYd)
def cc(r): q=crt(F[r]).BBox().GetCenter(); return q.x/1e6-CX,CY-q.y/1e6
def mid(r,x,y,a,back=True):
    put(r,0,0,a,back=back!=F[r].IsFlipped()); c=cc(r); F[r].Move(K.VECTOR2I(nm(x-c[0]),nm(c[1]-y)))
def polys(ps): return [[(ps.Outline(a).CPoint(c).x/1e6-CX,CY-ps.Outline(a).CPoint(c).y/1e6) for c in range(ps.Outline(a).PointCount())] for a in range(ps.OutlineCount())]
def ins(p,x,y):
    v=False
    for (a,c),(d,e) in zip(p,p[1:]+p[:1]):
        if (c>y)!=(e>y) and x<(d-a)*(y-c)/(e-c)+a: v=not v
    return v
def txt(s,x,y,l,a=0,sz=1.0):
    q=K.PCB_TEXT(b); q.SetText(s); q.SetPosition(P(x,y)); q.SetLayer(l); q.SetTextSize(K.VECTOR2I(nm(sz),nm(sz))); q.SetTextThickness(nm(.15)); q.SetTextAngleDegrees(a); q.SetMirrored(l==K.B_SilkS); b.Add(q)
G={(k[0],k[1]) for k in json.load(open(W+'../under.json'))} if MO else set()
def under(x,y,m=.5): return any((round((x+i)/.5),round((y+j)/.5)) in G for i in(-m,0,m) for j in(-m,0,m))
def bad(x,y): return (not MO and abs(x)<12.6 and -12.9<y<-11.1) or math.hypot(x,y)>22.7 or any(math.hypot(x-u,y-13)<4.3 for u in(-23,23)) or (MO and (under(x,y) or math.hypot(x,y+12)<3.3))
S=.25; NN=100
ROWS=('J1','J2') if MO else ('J2','J3')
for r,x in zip(ROWS,(-19.85,19.85)):
    put(r,x,6.985,180 if MO else 0,back=MO); print(r,'pin 1 and 6',[tuple(round(v,2) for v in pad(r,str(i))) for i in(1,6)])
    F[r].Reference().SetLayer(K.B_Fab if MO else K.F_Fab)
if MO:
    put('U1',0,6,90,ref=(0,11)); put('MOT1',0,6,0,back=True,ref=(-7,4)); ms=F['MOT1'].Models(); ms.clear(); m3=K.FP_3DMODEL(); m3.m_Filename='${KIPRJMOD}/../../../Libraries/OS_3DModels/x27589.step'; m3.m_Offset=K.VECTOR3D(0,0,18.98); m3.m_Rotation=K.VECTOR3D(180,0,90); m3.m_Scale=K.VECTOR3D(1,1,1); m3.m_Show=True; ms.append(m3)
    LA=[-34,62,118,-146,-68,4,176,-112]; RR=[17.75,17.75,17.75,17.75,17,16,16,17]
    L=[(q*math.cos(math.radians(a)),q*math.sin(math.radians(a)),a+90) for a,q in zip(LA,RR)]
    for i,(x,y,a) in enumerate(L):
        r='LED%d'%(i+1); prev=None if i%4==0 else L[i-1]; nxt=None if i%4==3 else L[i+1]; ux,uy=math.cos(math.radians(a)),math.sin(math.radians(a))
        d=lambda s:(0 if prev is None else math.hypot(x+s*2.4*ux-prev[0],y+s*2.4*uy-prev[1]))-(0 if nxt is None else math.hypot(x+s*2.4*ux-nxt[0],y+s*2.4*uy-nxt[1]))
        put(r,x,y,a if d(1)<=d(-1) else a+180)
        for g in F[r].GraphicalItems():
            if g.GetLayer()==K.F_Cu:
                c=g.GetBoundingBox().GetCenter(); q=min(F[r].Pads(),key=lambda q:(q.GetPosition()-c).EuclideanNorm()); g.SetNet(q.GetNet())
        F[r].SetAllowSolderMaskBridges(True); v=F[r].Reference(); v.SetPosition(P(x,y)); v.SetTextAngleDegrees(0); v.SetLayer(K.F_Fab)
    for i,(x,y,n) in enumerate([(-5.7,-20.6,'A'),(-5.7,-22.65,'B'),(-2.9,-20.6,'S'),(-2.9,-22.65,'G'),(2.9,-20.6,'5'),(2.9,-22.65,'6'),(5.7,-20.6,'7'),(5.7,-22.65,'8')]):
        r='TP%d'%(i+1); put(r,x,y); F[r].Reference().SetLayer(K.F_Fab); txt(n,x+(1.25 if x>0 else -1.25),y,K.F_SilkS,0,.8)
    CH=dict(U2=(8.9,-13.0,90),U3=(-8.9,-13.0,270),U4=(0,-19.5,0))
    T=[('C8',[('1','U4','14')]),('C7',[('1','U4','12'),('2','U4','11')]),('C6',[('1','U4','12')]),('C4',[('1','U3','16')]),('C3',[('1','U2','16')]),('C5',[('1','U4','12')]),('R3',[('1','U4','1')]),('R6',[('1','U3','9')]),('R5',[('1','U3','11')]),('R7',[('2','U3','13')]),('R8',[('2','U3','14')]),('R9',[('2','U3','3')]),('R4',[('2','U1','2')]),('R1',[('1','LED4','2')]),('R2',[('1','LED8','2')])]
else:
    for a in(0,180):   # plug: pins on y -16.6, body toward the middle, as in the 3D model
        put('J1',0,0,a,back=not F['J1'].IsFlipped()); q=[pad('J1',str(i)) for i in range(1,10)]; mx=sum(p[0] for p in q)/9; F['J1'].Move(K.VECTOR2I(nm(-mx),nm(16.6+q[0][1])))
        if cc('J1')[1]>-16.6: break
    F['J1'].Reference().SetLayer(K.B_Fab); F['J1'].Reference().SetPosition(P(0,-14.5))
    mid('J4',-4.2,-21.55,90); F['J4'].Reference().SetLayer(K.B_Fab); F['J4'].Reference().SetPosition(P(-4.2,-21.55))
    for r,x in(('D3',.9),('D1',4.4),('D2',7.9)): mid(r,x,-20.55,0); F[r].Reference().SetPosition(P(x,-20.55)); F[r].Reference().SetLayer(K.B_Fab)
    CH=eval(sys.argv[2]) if len(sys.argv)>2 else dict(U1=(8.0,-4.4,0),C2=(8.0,3.2,0),C3=(-9.0,-5.5,0),TP1=(13.7,-8.2,0),TP2=(16.4,-8.2,0))
    T=[('C1',[('1','U1','3')]),('R3',[('2','D3','2')]),('R1',[('2','D1','2')]),('R2',[('2','D2','2')])]
for r,(x,y,a) in CH.items(): mid(r,x,y,a)
fixed=[r for r in F if (r in CH or r in ROWS or (not MO and r in('J1','J4','D1','D2','D3')))]
obs=[q for r in fixed for q in polys(crt(F[r]))]
free={(a,c) for a in range(-NN,NN) for c in range(-NN,NN) if not bad((a+.5)*S,(c+.5)*S) and not any(ins(o,(a+.5)*S+i*.1,(c+.5)*S+j*.1) for o in obs for i in(-1,1) for j in(-1,1))}
for r,tg in T:
    best=None; put(r,0,0,0,back=not F[r].IsFlipped())
    for ang in(0,90,180,270):
        F[r].SetOrientationDegrees(ang); F[r].SetPosition(P(0,0)); bb=crt(F[r]).BBox(); ox=bb.GetLeft()/1e6-CX; oy=CY-bb.GetBottom()/1e6; w=math.ceil(bb.GetWidth()/1e6/S-.01); h=math.ceil(bb.GetHeight()/1e6/S-.01); pp=[(pad(r,p),pad(t,q)) for p,t,q in tg]
        for (a,c) in free:
            X=a*S-ox; Y=c*S-oy; cost=sum(math.hypot(p[0]+X-t[0],p[1]+Y-t[1]) for p,t in pp)/len(pp)
            if best and cost>=best[0]: continue
            if all((a+u,c+v) in free for u in range(w) for v in range(h)): best=(cost,ang,X,Y,a,c,w,h)
    assert best,r+' does not fit'
    _,ang,X,Y,a,c,w,h=best; F[r].SetOrientationDegrees(ang); F[r].SetPosition(P(X,Y)); free-={(a+u,c+v) for u in range(w) for v in range(h)}
    print(r,round(X,1),round(Y,1),ang,'reach',round(best[0],1))
for r in list(CH)+[t_[0] for t_ in T]: v=F[r].Reference(); v.SetPosition(P(*cc(r))); v.SetTextAngleDegrees(0); v.SetLayer(K.B_Fab); v.SetTextSize(K.VECTOR2I(nm(.8),nm(.8)))
if MO:
    c=cc('U4'); gn=[p for p in F['U4'].Pads() if p.GetNumber()=='17' and p.GetNetname()]
    o=math.radians(F['U4'].GetOrientationDegrees())
    fp_=[p for f in F.values() for p in f.Pads() if p.IsOnLayer(K.F_Cu) and f.GetReference()!='U4']; done=[]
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

def logo(part,X,Y,sc,ref):   # PDU logo artwork, scaled; X,Y centre in the model frame
    LP=[o for o,h,w,f in json.load(open(W+'logo.json'))]; x0,y0=167.131,48.661991
    q=[[(x-x0,-(y-y0)) for x,y in o] for o in LP]; w0=223.476667-x0
    sel=[o for o in q if (min(w0-a for a,_ in o)<22 if part=='emblem' else (min(w0-a for a,_ in o)>23.9 and min(c for _,c in o)>-16))]
    A=[a for o in sel for a,_ in o]; C=[c for o in sel for _,c in o]; mx,my=(min(A)+max(A))/2,(min(C)+max(C))/2
    f=K.FOOTPRINT(b); f.SetPosition(P(X,Y)); f.SetReference(ref); f.SetValue('OpenSkyhawk '+part); f.SetLayer(K.B_Cu); f.Reference().SetVisible(False); f.Value().SetVisible(False); f.Reference().SetLayer(K.B_Fab); f.Value().SetLayer(K.B_Fab)
    f.SetAttributes(K.FP_BOARD_ONLY|K.FP_EXCLUDE_FROM_BOM|K.FP_EXCLUDE_FROM_POS_FILES)
    for o in sel:
        g=K.PCB_SHAPE(f); g.SetShape(K.SHAPE_T_POLY); v=K.VECTOR_VECTOR2I([P(X+(a-mx)*sc,Y+(c-my)*sc) for a,c in o]); g.SetPolyPoints(v); g.SetLayer(K.B_SilkS); g.SetWidth(0); g.SetFilled(True); f.Add(g)
    b.Add(f)
tb=b.GetTitleBlock(); tb.SetTitle(NAME); tb.SetRevision('0.1.0'); tb.SetDate('2026-12-29'); tb.SetCompany('OpenSkyhawk')
if MO:
    g=K.PCB_SHAPE(b); g.SetShape(K.SHAPE_T_CIRCLE); g.SetLayer(K.Edge_Cuts); g.SetWidth(nm(.05)); g.SetCenter(P(0,-12)); g.SetEnd(P(2.7,-12)); b.Add(g)
    txt('GAUGE MOTOR BOARD',0,22.7,K.B_SilkS,0,.9); txt('REVISION 0.1.0',0,21.2,K.B_SilkS,0,.9)
    logo('emblem',4.6,9.3,.36,'LOGO1'); logo('words',-5.8,12.1,.36,'LOGO2')
else:
    logo('emblem',8.2,15,.46,'LOGO1'); logo('words',-6.2,14.6,.54,'LOGO2'); txt('REVISION 0.1.0 | GAUGE MAIN BOARD',0,7.3,K.B_SilkS)
    for i,n in enumerate(('SCK','LAT','LD','IN','OUT','BL-','12V','GND','5V')): txt(n,pad('J1',str(i+1))[0],-12.05,K.B_SilkS,0,.8)
    txt('ONE MOTOR: CAP ON',-7.5,3.6,K.B_SilkS); txt('TWO MOTORS: CAP OFF',-7.5,1.9,K.B_SilkS)
    for r,n,x in(('D3','12V',.9),('D1','5V',4.4),('D2','3V3',7.5)): txt(n,x,-22.4,K.B_SilkS,0,.8)
    for r,n in(('TP1','12V'),('TP2','GND')): x,y=pad(r,'1'); print(r,x,y); txt(n,x,y-1.7,K.B_SilkS,0,.8)
b.Save(D+'.kicad_pcb') if False else K.SaveBoard(D+'.kicad_pcb',b)
