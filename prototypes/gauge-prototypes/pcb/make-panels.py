import re,math,pcbnew as K,sys,os
P='<scratch>/cad-79e0/project/'
nm=lambda v:int(round(v*1e6))
def circ(cx,cy,r,n=720):
    s=K.SHAPE_POLY_SET(); s.NewOutline()
    for i in range(n):
        a=2*math.pi*(i+.5)/n; s.Append(nm(cx+r*math.cos(a)),nm(cy+r*math.sin(a)))
    return s
def rect(cx,cy,w,h):
    s=K.SHAPE_POLY_SET(); s.NewOutline()
    for x,y in((-1,-1),(1,-1),(1,1),(-1,1)): s.Append(nm(cx+x*w/2),nm(cy+y*h/2))
    return s
def add(a,b): a.BooleanAdd(b); return a
def sub(a,b): a.BooleanSubtract(b); return a
def holes(fn,vals,skip=()):
    t=open(P+fn).read(); env={m[1]:float(m[2]) for m in re.finditer(r'(?:let|param) (\w+) = (-?[\d.]+) mm',t)}
    env.update(vals); env['plug_y']=-env.get('row_y',19); out=[]
    ev=lambda e: eval(e.replace(' mm',''),{},env)
    for l in t.split('\n'):
        m=re.match(r'\s*(\w+) = (.*)',l)
        if not m or m[1] in('outline','small','chips') : continue
        if m[1]=='shape' and 'circle' not in m[2]: continue
        for c in re.finditer(r'circle\(d: ([\d.]+) mm(?:, center: \[([^,\]]+), ([^\]]+)\])?\)',m[2]):
            x,y=(ev(c[2]),ev(c[3])) if c[2] else (0,0)
            if math.hypot(x,y)<26: out.append((x,y,3.0 if c[1]=='3.1' else float(c[1])))
    return sorted(set(out))
R=24.7
def rnd(sx,sy):  # flats toward the neighbours
    s=circ(0,0,R); sub(s,rect(sx*(24.3+5),0,10,60)); sub(s,rect(0,sy*(24.3+5),60,10)); return s
def needle():
    s=circ(0,0,24); sub(s,rect(0,-21.7,60,30)); sub(s,rect(27.4,-3,20,20)); return add(s,circ(-14.1,-4.9,2.9))
def driver():
    s=circ(0,0,23.8); sub(s,rect(29,0,60,60)); sub(s,circ(-23,13,4.7)); sub(s,circ(-27.6,-1,4.7)); return add(s,rect(0,-18.2,23.4,8.8))
def place(shape,hs,ang,dx,dy):
    s=K.SHAPE_POLY_SET(shape); s.Rotate(K.EDA_ANGLE(-ang,K.DEGREES_T)); 
    # check the rotation sense with one probe point
    s.Move(K.VECTOR2I(nm(dx),nm(dy))); a=math.radians(ang)
    return s,[(x*math.cos(a)-y*math.sin(a)+dx,x*math.sin(a)+y*math.cos(a)+dy,d) for x,y,d in hs]
def ring(x,y,d,hs):
    if d not in(0.8,1.0): return None
    w={0.8:1.4,1.0:1.7}[d]
    for a,b,e in hs:   # keep 0.26 mm from holes without copper, never less than a 0.2 mm ring
        if e not in(0.8,1.0): w=min(w,2*(math.hypot(a-x,b-y)-e/2-.26))
    assert w>=d+.4,(x,y,w); return w
def build(name,boards,tabs,labels):
    allp=K.SHAPE_POLY_SET(); 
    for s,_ in boards: allp.BooleanAdd(s)
    solid=K.SHAPE_POLY_SET(allp); bites=[]
    for (x,y,ux,uy,w,L) in tabs:   # centre of gap, direction across it, width along, reach each way
        solid.BooleanAdd(rect(x,y,(L*2 if ux else w),(L*2 if uy else w)))
        for sg in(-1,1):
            n=int(w/0.8)
            for i in range(n+1):
                q=(i-n/2)*0.8; px,py=x+(q if uy else 0),y+(q if ux else 0); d=0
                while d<L and not allp.Contains(K.VECTOR2I(nm(px+sg*ux*d),nm(py+sg*uy*d))): d+=.01
                assert d<L,('tab misses',x,y)
                bites.append((px+sg*ux*(d+.1),py+sg*uy*(d+.1)))
    assert solid.OutlineCount()==1,solid.OutlineCount()
    # 1 mm inside corners for a 2 mm cutter
    solid.Inflate(nm(1),K.CORNER_STRATEGY_ROUND_ALL_CORNERS,2000); solid.Deflate(nm(1),K.CORNER_STRATEGY_ROUND_ALL_CORNERS,2000)
    solid.Simplify(); solid.SimplifyOutlines(2000)
    bb=solid.BBox(); ox,oy=bb.GetX()/1e6,(bb.GetY()+bb.GetHeight())/1e6
    T=lambda x,y:K.VECTOR2I(nm(x-ox+20),nm(oy-y+20))
    b=K.BOARD(); b.GetDesignSettings().SetBoardThickness(nm(1.6))
    for oi in range(solid.OutlineCount()):
        for ci in [solid.Outline(oi)]+[solid.Hole(oi,h) for h in range(solid.HoleCount(oi))]:
            raw=[ci.CPoint(i) for i in range(ci.PointCount())]; pts=[]
            for p in raw:
                if not pts or math.hypot(p.x-pts[-1].x,p.y-pts[-1].y)>4000: pts.append(p)
            if math.hypot(pts[0].x-pts[-1].x,pts[0].y-pts[-1].y)<4000: pts.pop()
            for i,p in enumerate(pts):
                q=pts[(i+1)%len(pts)]
                g=K.PCB_SHAPE(b); g.SetShape(K.SHAPE_T_SEGMENT); g.SetLayer(K.Edge_Cuts); g.SetWidth(nm(.05))
                g.SetStart(T(p.x/1e6,p.y/1e6)); g.SetEnd(T(q.x/1e6,q.y/1e6)); b.Add(g)
    n=0
    def hole(x,y,d,ring):
        nonlocal n; n+=1
        f=K.FOOTPRINT(b); f.SetReference('H%d'%n); f.Reference().SetVisible(False); f.Value().SetVisible(False); f.SetPosition(T(x,y))
        p=K.PAD(f); p.SetShape(K.PAD_SHAPE_CIRCLE); p.SetDrillSize(K.VECTOR2I(nm(d),nm(d))); s=nm(ring or d); p.SetSize(K.VECTOR2I(s,s))
        if ring: p.SetAttribute(K.PAD_ATTRIB_PTH); p.SetLayerSet(K.PAD.PTHMask()); p.SetNumber('1')
        else: p.SetAttribute(K.PAD_ATTRIB_NPTH); p.SetLayerSet(K.PAD.UnplatedHoleMask())
        p.SetPosition(T(x,y)); f.Add(p); b.Add(f)
    for s,hs in boards:
        for x,y,d in hs: hole(x,y,d,ring(x,y,d,hs))
    for x,y in bites: hole(x,y,.5,None)
    for x,y,t,*a_ in labels:
        g=K.PCB_TEXT(b); g.SetText(t); g.SetLayer(K.F_SilkS); g.SetTextSize(K.VECTOR2I(nm(1),nm(1))); g.SetTextThickness(nm(.15)); g.SetPosition(T(x,y)); g.SetTextAngle(K.EDA_ANGLE(a_[0] if a_ else 0,K.DEGREES_T)); b.Add(g)
    os.makedirs(name,exist_ok=True); K.SaveBoard(f'{name}/{name}.kicad_pcb',b)
    print(name,'%.2f x %.2f'%(bb.GetWidth()/1e6,bb.GetHeight()/1e6),'holes',n,'cutouts',solid.HoleCount(0))
radar=turn=[]; plain=holes('screen_board.part.txt',{})
t=open(P+'oled_module.part.txt').read(); g=lambda k:float(re.search(r'(?:let|param) %s = (-?[\d.]+) mm'%k,t)[1])
px,py=g('mount_x')+18.3,g('mount_y')-3.81; print('oled pins',px,py)
plain+=[(px,py+2.54*i,1.0) for i in range(4)]
print(len(radar),len(turn),len(plain))
c=25.3
# one shared board: every sensor's holes, the screen's header and one connector row position
T_=[(0,0,4.6),(0,12,4.6),(0,-12,5.4),(0,16.75,3.0),(0,-4.75,3.0),(1.25,6,1.6),(-1.25,6,1.2)]
for q in(-1,1): T_+=[(q*8.48,-2.49,3.0),(q*8.48,14.49,3.0),(q*11.43,2.19,.8),(q*11.43,9.81,.8),(q*13.5,6,1.8),(q*1.27,3.5,.8),(q*1.27,8.5,.8)]+[(q*k,r_,1.0) for k in(1.25,3.75,6.25,8.75) for r_ in(-20.5,20.5)]
T_+=[(17.564,k,1.0) for k in(-15.16,-12.62,-10.08,-7.54)]
uni=holes('gauge_board.part.txt',{}) 
rd=lambda L_:sorted((round(x,3)+0.0,round(y,3)+0.0,d) for x,y,d in L_)
print('from model',len(uni),'missing',set(rd(T_))-set(rd(uni)),'extra',set(rd(uni))-set(rd(T_)))
uni=T_
for a in range(len(uni)):
    for b_ in range(a):
        g_=math.hypot(uni[a][0]-uni[b_][0],uni[a][1]-uni[b_][1])-(uni[a][2]+uni[b_][2])/2
        if g_<.6: print('web %.2f'%g_,uni[a],uni[b_])
B=[];L=[]
for x,y,a in((-c,c,0),(c,c,-90),(c,-c,180),(-c,-c,90)):
    B.append(place(rnd(1,-1),uni,a,x,y)); r=math.radians(a)
    for t,q in(('FRONT',-10.4),('GAUGE',-12)): L.append((x-14.5*math.cos(r)-q*math.sin(r),y-14.5*math.sin(r)+q*math.cos(r),t,a))
build('round-boards-panel',B,[(0,c,1,0,4.8,2),(0,-c,1,0,4.8,2),(-c,0,0,1,4.8,2),(c,0,0,1,4.8,2)],L)
nh=holes('drum_board.part.txt',{}); dh=holes('drum_driver_board.part.txt',{}); print(len(nh),len(dh))
# two driver boards nested foot to edge, two needle boards edge to edge above them
D1=place(driver(),dh,0,0,0); D2=place(driver(),dh,180,12.7,0)
h=16.5; Y=49.8
N1=place(needle(),nh,90,-3,Y); N2=place(needle(),nh,-90,-3+h,Y)
if __name__=='__main__':
    for n,(s,_) in zip('D1 D2 N1 N2'.split(),(D1,D2,N1,N2)):
        q=s.BBox(); print(n,[round(v/1e6,2) for v in(q.GetX(),q.GetY(),q.GetX()+q.GetWidth(),q.GetY()+q.GetHeight())])
    build('drum-boards-panel',[D1,D2,N1,N2],[(12.7,-18.2,1,0,4.8,3),(0,18.2,1,0,4.8,3),(5.25,44,1,0,4.8,3),(5.25,56,1,0,4.8,3),(-4.2,24.8,0,1,4.8,3),(22.4,25.2,0,1,3.2,4)],[(-10,-2,'DRUM DRIVER'),(22.7,2,'DRUM DRIVER'),(-9,42.5,'NEEDLE'),(19.5,57.1,'NEEDLE')])
