import pcbnew as K,math,sys
B=sys.argv[1]; mid_=B=='middle'; OY=-12. if mid_ else 0.
R='~/Desktop/Dev Projects/A-4 Test/PCB/'; KF='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'
nm=lambda v:int(round(v*1e6)); CX,CY=150.,100.; P=lambda x,y:K.VECTOR2I(nm(CX+x),nm(CY-y))
b=K.BOARD(); b.SetFileName(B+'.kicad_pcb'); b.GetDesignSettings().SetBoardThickness(nm(1.6))
SO='Package_SO:SOIC-16_3.9x9.9mm_P1.27mm'; C8='Capacitor_SMD:C_0805_2012Metric'; R8='Resistor_SMD:R_0805_2012Metric'
parts={'U1':'OpenSkyhawk:Everlight_ITR20403','MOT1':'OpenSkyhawk:X27.589_Stepper','U2':SO,'U3':SO,'U4':'Package_SO:HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.46x2.31mm','J1':'Connector_PinSocket_2.54mm:PinSocket_1x06_P2.54mm_Vertical','J2':'Connector_PinSocket_2.54mm:PinSocket_1x06_P2.54mm_Vertical'}
parts.update({c:C8 for c in('C3','C4','C5','C6','C7','C8')}); parts.update({r:R8 for r in('R3','R4','R5','R6','R7','R8','R9')})
if not mid_: parts.update({'R1':R8,'R2':R8}); parts.update({'LED%d'%i:'OpenSkyhawk:LED_5050_Red' for i in range(1,9)})
F={}
for r,fp in parts.items():
    lib,n=fp.split(':'); f=K.FootprintLoad(R+'Libraries/OpenSkyhawk.pretty' if lib=='OpenSkyhawk' else KF+lib+'.pretty',n); f.SetReference(r); f.SetValue(''); b.Add(f); F[r]=f
def put(r,x,y,a=0,back=False):
    f=F[r]; f.SetPosition(P(x,y))
    if back and not f.IsFlipped(): f.Flip(P(x,y),K.FLIP_DIRECTION_LEFT_RIGHT)
    f.SetOrientationDegrees(a)
def pad(r,n): p=[p for p in F[r].Pads() if p.GetNumber()==n][0].GetPosition(); return p.x/1e6-CX,CY-p.y/1e6
def crt(f): return f.GetCourtyard(K.B_CrtYd if f.IsFlipped() else K.F_CrtYd)
def cc(r): q=crt(F[r]).BBox().GetCenter(); return q.x/1e6-CX,CY-q.y/1e6
put('U1',0,6+OY,90); put('MOT1',0,6+OY,0,True)
for r,x in(('J1',-20.),('J2',20.)): put(r,x,6.35,180,True); print(r,[tuple(round(v,2) for v in pad(r,str(i))) for i in(1,6)])
if not mid_:
    for i,(a,rr) in enumerate([(60,18),(120,18),(0,15.75),(180,15.75),(-32,18),(-148,18),(-60,18),(-120,18)]): put('LED%d'%(i+1),rr*math.cos(math.radians(a)),rr*math.sin(math.radians(a)),a+90)
def center(r,x,y,a):
    put(r,0,0,a,True); c=cc(r); F[r].Move(K.VECTOR2I(nm(x-c[0]),nm(c[1]-y)))
sg=1 if mid_ else -1
CH=eval(sys.argv[2]) if len(sys.argv)>2 else (dict(U2=(5.6,12.75,90),U3=(-5.6,12.75,90),U4=(0,19.4,0)) if mid_ else dict(U2=(8.9,-13.1,90),U3=(-8.9,-13.1,90),U4=(0,-19.6,0)))
for r,(x,y,a) in CH.items(): center(r,x,y,a)
def polys(ps): return [[(ps.Outline(a).CPoint(c).x/1e6-CX,CY-ps.Outline(a).CPoint(c).y/1e6) for c in range(ps.Outline(a).PointCount())] for a in range(ps.OutlineCount())]
def ins(p,x,y):
    v=False
    for (a,c),(d,e) in zip(p,p[1:]+p[:1]):
        if (c>y)!=(e>y) and x<(d-a)*(y-c)/(e-c)+a: v=not v
    return v
motor=[q for g in F['MOT1'].GraphicalItems() if g.GetClass()=='PCB_SHAPE' and g.GetShape()==K.SHAPE_T_POLY for q in polys(g.GetPolyShape())]
mp=[p for q in motor for p in q]; print('motor outline',[round(v,2) for v in(min(p[0] for p in mp),max(p[0] for p in mp),min(p[1] for p in mp),max(p[1] for p in mp))])
import json
G={(k[0],k[1]) for k in json.load(open('../under.json'))}   # real motor shadow, 0.5 mm grid
def under(x,y,m=0.5): return any((round((x+i)/.5),round((y-OY+j)/.5)) in G for i in(-m,0,m) for j in(-m,0,m))
EDGE=22.7
def bad(x,y):
    if math.hypot(x,y)>EDGE or under(x,y): return True
    if any(math.hypot(x-u,y-13)<4.3 for u in(-23,23)): return True
    return not mid_ and math.hypot(x,y+12)<3.3
S=.25; NN=100; free=set()
rows=[q for r in('J1','J2') for q in polys(crt(F[r]))]
clear={(a,c) for a in range(-NN,NN) for c in range(-NN,NN) if not bad((a+.5)*S,(c+.5)*S) and not any(ins(o,(a+.5)*S,(c+.5)*S) for o in rows)}
print('free area mm2',round(len(clear)*S*S))
used=set()
for r in CH:
    q=polys(crt(F[r]))[0]; xs=[p[0] for p in q]; ys=[p[1] for p in q]
    cells={(a,c) for a in range(math.floor(min(xs)/S+.02),math.ceil(max(xs)/S-.02)) for c in range(math.floor(min(ys)/S+.02),math.ceil(max(ys)/S-.02))}
    # corners of a chip's box are empty: test the box itself
    print(r,'box',[round(v,1) for v in(min(xs),max(xs),min(ys),max(ys))],'cells outside free area',len(cells-clear),'overlap',len(cells&used)); used|=cells
free=clear-used
T=[('C7',[('1','U4','12'),('2','U4','11')]),('C6',[('1','U4','12')]),('C8',[('1','U4','14')]),('C4',[('1','U3','16')]),('C3',[('1','U2','16')]),('C5',[('1','U4','12')]),('R3',[('1','U4','1')]),('R6',[('1','U3','9')]),('R5',[('1','U3','11')]),('R7',[('1','U3','13')]),('R8',[('1','U3','14')]),('R9',[('1','U3','3')]),('R4',[('2','U1','2')])]+([] if mid_ else [('R1',[('1','LED5','2')]),('R2',[('1','LED6','2')])])
for r,tg in T:
    best=None; put(r,0,0,0,True)
    for ang in(0,90,180,270):
        F[r].SetOrientationDegrees(ang); F[r].SetPosition(P(0,0)); bb=crt(F[r]).BBox(); ox=bb.GetLeft()/1e6-CX; oy=CY-bb.GetBottom()/1e6; w=math.ceil(bb.GetWidth()/1e6/S-.01); h=math.ceil(bb.GetHeight()/1e6/S-.01); pp=[(pad(r,p),pad(t,q)) for p,t,q in tg]
        for (a,c) in free:
            X=a*S-ox; Y=c*S-oy; cost=sum(math.hypot(p[0]+X-t[0],p[1]+Y-t[1]) for p,t in pp)/len(pp)
            if best and cost>=best[0]: continue
            if all((a+u,c+v) in free for u in range(w) for v in range(h)): best=(cost,ang,X,Y,a,c,w,h)
    if not best: print(r,'DOES NOT FIT'); b.Remove(F[r]); continue
    _,ang,X,Y,a,c,w,h=best; F[r].SetOrientationDegrees(ang); F[r].SetPosition(P(X,Y)); free-={(a+u,c+v) for u in range(w) for v in range(h)}; print(r,round(X,1),round(Y,1),'pin distance mm',round(best[0],1)); TOT=globals().get('TOT',0)+best[0]*(3 if r[0]=='C' else 1)
CS=[]
print('free left mm2',round(len(free)*S*S))
print('TOTAL',round(TOT,1))
if len(sys.argv)>3: sys.exit()
def edge(s,pts):
    g=K.PCB_SHAPE(b); g.SetLayer(K.Edge_Cuts); g.SetWidth(nm(.05)); g.SetShape(s)
    g.SetArcGeometry(*[P(*p) for p in pts]) if s==K.SHAPE_T_ARC else (g.SetStart(P(*pts[0])),g.SetEnd(P(*pts[1]))); b.Add(g)
r=24.7; fl=24.3; h=math.sqrt(r*r-fl*fl); d=r/math.sqrt(2)
edge(K.SHAPE_T_SEGMENT,[(fl,-h),(fl,h)]); edge(K.SHAPE_T_SEGMENT,[(-h,-fl),(h,-fl)]); edge(K.SHAPE_T_ARC,[(h,-fl),(d,-d),(fl,-h)]); edge(K.SHAPE_T_ARC,[(fl,h),(-d,d),(-h,-fl)])
if not mid_:
    g=K.PCB_SHAPE(b); g.SetShape(K.SHAPE_T_CIRCLE); g.SetLayer(K.Edge_Cuts); g.SetWidth(nm(.05)); g.SetCenter(P(0,-12)); g.SetEnd(P(2.7,-12)); b.Add(g)
for f in F.values():
    v=f.Reference(); v.SetTextSize(K.VECTOR2I(nm(.9),nm(.9))); v.SetTextThickness(nm(.13))
    if f.IsFlipped(): v.SetPosition(P(*cc(f.GetReference())) if f.GetReference()!='MOT1' else P(0,6+OY)); v.SetTextAngleDegrees(0); v.SetLayer(K.B_Fab)
K.SaveBoard(B+'.kicad_pcb',b)
