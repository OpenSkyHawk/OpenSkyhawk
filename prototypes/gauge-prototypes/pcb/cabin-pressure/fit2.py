# Can the back of the board hold the parts? Raster packing around the motor, sensor pins and a 9-pin plug.
import pcbnew as K,math
W='<scratch>/cabpcb/'; KF='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'
b=K.LoadBoard(W+'user.kicad_pcb'); C=(150,100); S=.25; N=100
F={f.GetReference():f for f in b.GetFootprints()}
def polys(ps): 
    return [[(ps.Outline(i).CPoint(j).x/1e6-C[0],C[1]-ps.Outline(i).CPoint(j).y/1e6) for j in range(ps.Outline(i).PointCount())] for i in range(ps.OutlineCount())]
def inside(p,x,y):
    r=False
    for (a,c),(d,e) in zip(p,p[1:]+p[:1]):
        if (c>y)!=(e>y) and x<(d-a)*(y-c)/(e-c)+a: r=not r
    return r
mot=[q for g in F['MOT1'].GraphicalItems() if g.GetClass()=='PCB_SHAPE' and g.GetShape()==K.SHAPE_T_POLY for q in polys(g.GetPolyShape())]
xs=[p[0] for q in mot for p in q]; ys=[p[1] for q in mot for p in q]; print('motor courtyard x',min(xs),max(xs),'y',min(ys),max(ys),len(mot))
def crt(lib,n):
    f=K.FootprintLoad(KF+lib+'.pretty',n); bb=f.GetCourtyard(K.F_CrtYd).BBox(); return bb.GetWidth()/1e6,bb.GetHeight()/1e6
for l,n in(('Connector_JST','JST_XH_B8B-XH-A_1x08_P2.50mm_Vertical'),('Connector_JST','JST_XH_B9B-XH-A_1x09_P2.50mm_Vertical')): print(n,crt(l,n))
D=dict(T595=crt('Package_SO','TSSOP-16_4.4x5mm_P0.65mm'),S16=crt('Package_SO','SOIC-16_3.9x9.9mm_P1.27mm'),DRV=crt('Package_SO','HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm'),S223=crt('Package_TO_SOT_SMD','SOT-223-3_TabPin2'),R=crt('Resistor_SMD','R_0805_2012Metric')); print(D)
holes=[(p.GetPosition().x/1e6-C[0],C[1]-p.GetPosition().y/1e6,max(p.GetSize().x,p.GetDrillSize().x)/2e6+.3) for r in('U1','MOT1') for p in F[r].Pads()]
pw,ph=crt('Connector_JST','JST_XH_B9B-XH-A_1x09_P2.50mm_Vertical'); py=-20.6
a6=crt('Connector_JST','JST_XH_B6B-XH-A_1x06_P2.50mm_Vertical'); a4=crt('Connector_JST','JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical'); PL=[(0,-19.9,a6[0],a6[1]),(-19.6,0,a4[1],a4[0])]; print('plugs',PL)
free=set()
for i in range(-N,N):
    for j in range(-N,N):
        x,y=(i+.5)*S,(j+.5)*S
        if math.hypot(x,y)>24.2 or x>23.8 or y<-23.8: continue
        if any(inside(m,x,y) for m in mot): continue
        if any(math.hypot(x-a,y-c)<r for a,c,r in holes): continue
        if any(abs(x-a)<w/2 and abs(y-c)<h/2 for a,c,w,h in PL): continue
        free.add((i,j))
print('free back area mm2',round(len(free)*S*S))
def pack(seq,anch):
    fr=set(free); out=[]
    for n,(w,h) in seq:
        best=None
        for ww,hh in((w,h),(h,w)):
            a,c=math.ceil(ww/S),math.ceil(hh/S)
            for (i,j) in fr:
                if (i+a-1,j+c-1) not in fr or (i+a-1,j) not in fr or (i,j+c-1) not in fr: continue
                if all((i+u,j+v) in fr for u in range(a) for v in range(c)):
                    s=sum(1 for u in range(-1,a+1) for v in(-1,c) if (i+u,j+v) not in fr)+sum(1 for v in range(c) for u in(-1,a) if (i+u,j+v) not in fr); s=s/(2*(a+c))
                    if best is None or s>best[0]: best=(s,i,j,a,c)
        if not best: out.append((n,None)); continue
        _,i,j,a,c=best; fr-={(i+u,j+v) for u in range(a) for v in range(c)}; out.append((n,round((i+a/2)*S,1),round((j+c/2)*S,1),a*S,c*S))
    return out,round(len(fr)*S*S)
for nm,L in dict(all_soic=['S16','S16','DRV','S223'],two_motor=['S16','S16','S16','DRV','DRV','S223']).items():
    o,left=pack([(k,D[k]) for k in L]+[('p%d'%i,D['R']) for i in range(20)],0)
    print(nm,'FAILED',[x[0] for x in o if x[1] is None],'left',left); print(o)
