# Builds one 100 x 100 mm panel: two motor boards and two main boards, held by break-off tabs.
# Reads src_Motor / src_Main (copies of the finished boards) and never writes to them.
import pcbnew as K,re,math,uuid,json
N='Gauge_Boards_Panel'; CX,CY=150.0,100.0
# name, source, turned half round, centre of the board in the panel (x right, y up), tab angles in the board's own axes
COP=[('P1','Motor',0,(-25.25,-25.65),(39,-49,134)),('P2','Motor',1,(25.25,25.65),(39,-49,134)),
     ('P3','Main',0,(-25.25,25.25),(49,-37,-141)),('P4','Main',0,(25.65,-25.65),(49,131,-141))]
R=24.7; FLAT=24.3; TAB=5.0; BITE=0.6; PITCH=0.95; NB=5; BR=24.6; GAP=1.9; H=49.95
def rot_source():
    b=K.LoadBoard('src_Motor.kicad_pcb'); c=K.VECTOR2I_MM(150,100); a=K.EDA_ANGLE(180,K.DEGREES_T)
    for g in(list(b.GetFootprints()),list(b.GetTracks()),list(b.GetDrawings()),list(b.Zones())):
        for i in g: i.Rotate(c,a)
    K.SaveBoard('src_MotorR.kicad_pcb',b)
rot_source()
def blocks(t):
    lines=t.split('\n'); out=[]; cur=None
    for l in lines[1:]:
        if cur is None:
            if l.startswith('\t('):
                cur=[l]
                if l.count('(')==l.count(')') : out.append(l); cur=None
        else:
            cur.append(l)
            if l=='\t)': out.append('\n'.join(cur)); cur=None
    return out
def kind(b): return re.match(r'\t\((\w+)',b).group(1)
def num(v): return ('%.6f'%v).rstrip('0').rstrip('.')
def shift(b,dx,dy,sfx):
    k=kind(b)
    f=lambda m:'(%s %s %s'%(m.group(1),num(float(m.group(2))+dx),num(float(m.group(3))+dy))
    if k=='footprint':
        b,n=re.subn(r'(?<=\n\t\t)\((at) ([-\d.]+) ([-\d.]+)',f,b,count=1); assert n==1
        # filled shapes and pads inside a footprint are relative to it, so they stay
    else: b=re.sub(r'\((at|start|end|mid|center|xy) ([-\d.]+) ([-\d.]+)',f,b)
    b=re.sub(r'\(net "([^"]*)"\)',lambda m:'(net "%s")'%((m.group(1)+'_'+sfx) if m.group(1) else ''),b)
    b=re.sub(r'\(uuid "[^"]*"\)',lambda m:'(uuid "%s")'%uuid.uuid4(),b)
    b=re.sub(r'\n\t\t\((path|sheetname|sheetfile) "[^"]*"\)','',b)
    return b
src={n:open('src_%s.kicad_pcb'%n).read() for n in('Motor','MotorR','Main')}
head=[]; body=[]
for b in blocks(src['Motor']):
    if kind(b) in('version','generator','generator_version','general','paper','layers','setup'): head.append(b)
for sfx,n,turn,(px,py),_ in COP:
    for b in blocks(src[n+('R' if turn else '')]):
        k=kind(b)
        if k in('version','generator','generator_version','general','paper','layers','setup','title_block','embedded_fonts','net'): continue
        if '(layer "Edge.Cuts")' in b and k in('gr_arc','gr_line'): continue
        assert k in('footprint','segment','arc','via','zone','gr_text','gr_line','gr_arc','gr_circle','gr_poly','gr_rect'),k
        body.append(shift(b,px,-py,sfx))
tb='\t(title_block\n\t\t(title "Gauge boards panel, 2 motor + 2 main")\n\t\t(date "2026-12-29")\n\t\t(rev "0.1.0")\n\t\t(company "OpenSkyhawk")\n\t)'
open(N+'.kicad_pcb','w').write('(kicad_pcb\n'+'\n'.join(head+[tb]+body)+'\n)\n')
# project: same net classes, with the panel's net names
p=json.load(open('src_Motor.kicad_pro')); p['meta']['filename']=N+'.kicad_pro'
pt=p['net_settings']['netclass_patterns']; p['net_settings']['netclass_patterns']=[{'netclass':x['netclass'],'pattern':x['pattern']+'_P*'} for x in pt]
json.dump(p,open(N+'.kicad_pro','w'),indent=2)
# outline
mm=K.FromMM; EPS=1000
def poly(pts):
    s=K.SHAPE_POLY_SET(); s.NewOutline()
    for x,y in pts: s.Append(int(round(mm(CX+x))),int(round(mm(CY-y))))
    return s
def board(turn,c,grow=0):
    pts=[]
    for i in range(1440):
        a=math.radians(i/4); x,y=R*math.cos(a),R*math.sin(a); x=min(x,FLAT); y=max(y,-FLAT)
        if turn: x,y=-x,-y
        pts.append((c[0]+x,c[1]+y))
    s=poly(pts)
    if grow: s.Inflate(mm(grow),K.CORNER_STRATEGY_ROUND_ALL_CORNERS,EPS)
    return s
def cp(s): return K.SHAPE_POLY_SET(s)
B=[board(t,c) for _,_,t,c,_ in COP]
box=poly([(-H,-H),(H,-H),(H,H),(-H,H)])
web=cp(box)
for _,_,t,c,_ in COP: web.BooleanSubtract(board(t,c,GAP))
web.Deflate(mm(1.2),K.CORNER_STRATEGY_ROUND_ALL_CORNERS,EPS); web.Inflate(mm(1.2),K.CORNER_STRATEGY_ROUND_ALL_CORNERS,EPS)
print('webs',web.OutlineCount(),[round(web.Outline(i).Area()/1e12) for i in range(web.OutlineCount())])
# the four corner scraps have no neighbour to join, so they go
keep=K.SHAPE_POLY_SET()
for i in range(web.OutlineCount()):
    bb=web.Outline(i).BBox(); x=(bb.Centre().x/1e6-CX); y=(CY-bb.Centre().y/1e6)
    if abs(x)>35 and abs(y)>35: continue
    keep.AddOutline(web.Outline(i))
print('kept',keep.OutlineCount())
mat=cp(keep); bites=[]
for b in B: mat.BooleanAdd(b)
for sfx,n,turn,c,angs in COP:
    for a in angs:
        h=math.radians(a+(180 if turn else 0)); ux,uy=math.cos(h),math.sin(h); vx,vy=-uy,ux; w=TAB/2
        mat.BooleanAdd(poly([(c[0]+r*ux+s*vx,c[1]+r*uy+s*vy) for r,s in((23.5,-w),(28.2,-w),(28.2,w),(23.5,w))]))
        for i in range(NB):
            g=h+(i-(NB-1)/2)*PITCH/BR; bites.append((c[0]+BR*math.cos(g),c[1]+BR*math.sin(g)))
big=poly([(-60,-60),(60,-60),(60,60),(-60,60)]); void=cp(big); void.BooleanSubtract(mat)
void.Deflate(mm(0.8),K.CORNER_STRATEGY_ROUND_ALL_CORNERS,EPS); void.Inflate(mm(0.8),K.CORNER_STRATEGY_ROUND_ALL_CORNERS,EPS)
out=cp(big); out.BooleanSubtract(void); out.BooleanIntersection(box)
for b in B: out.BooleanAdd(b)
out.Simplify(); print('pieces',out.OutlineCount(),'slots',[out.HoleCount(i) for i in range(out.OutlineCount())])
b=K.LoadBoard(N+'.kicad_pcb')
def edge(ch):
    pts=[ch.CPoint(i) for i in range(ch.PointCount())]; q=[pts[0]]
    for v in pts[1:]:
        if math.hypot(v.x-q[-1].x,v.y-q[-1].y)>3000: q.append(v)
    if math.hypot(q[0].x-q[-1].x,q[0].y-q[-1].y)<3000: q.pop()
    for i in range(len(q)):
        s=K.PCB_SHAPE(b,K.SHAPE_T_SEGMENT); s.SetLayer(K.Edge_Cuts); s.SetWidth(mm(0.05)); s.SetStart(K.VECTOR2I(q[i])); s.SetEnd(K.VECTOR2I(q[(i+1)%len(q)])); b.Add(s)
for i in range(out.OutlineCount()):
    edge(out.Outline(i))
    for j in range(out.HoleCount(i)): edge(out.Hole(i,j))
f=K.FOOTPRINT(b); f.SetReference('BREAK1'); f.SetValue('break-off holes'); f.SetPosition(K.VECTOR2I_MM(CX,CY)); f.Reference().SetVisible(False); f.Value().SetVisible(False)
f.SetAttributes(K.FP_EXCLUDE_FROM_BOM|K.FP_EXCLUDE_FROM_POS_FILES|K.FP_BOARD_ONLY)
for x,y in bites:
    q=K.PAD(f); q.SetAttribute(K.PAD_ATTRIB_NPTH); q.SetShape(K.PAD_SHAPE_CIRCLE); q.SetSize(K.VECTOR2I_MM(BITE,BITE)); q.SetDrillSize(K.VECTOR2I_MM(BITE,BITE)); q.SetLayerSet(K.PAD.UnplatedHoleMask()); q.SetNumber(''); q.SetPosition(K.VECTOR2I_MM(CX+x,CY-y)); f.Add(q)
b.Add(f)
def txt(s,x,y,l):
    t=K.PCB_TEXT(b); t.SetText(s); t.SetLayer(l); t.SetPosition(K.VECTOR2I_MM(CX+x,CY-y)); t.SetTextSize(K.VECTOR2I_MM(.8,.8)); t.SetTextThickness(mm(.15)); t.SetMirrored(l==K.B_SilkS); b.Add(t)
txt('GAUGE PANEL REV 0.1.0',0,-47.9,K.F_SilkS); txt('GAUGE PANEL REV 0.1.0',0,-47.9,K.B_SilkS)
b.BuildConnectivity(); K.ZONE_FILLER(b).Fill(b.Zones())
K.SaveBoard(N+'.kicad_pcb',b)
x=b.GetBoardEdgesBoundingBox(); print('size',round(x.GetWidth()/1e6,3),round(x.GetHeight()/1e6,3),'bites',len(bites),'fp',len(b.GetFootprints()),'tracks',len(b.GetTracks()))
for z in b.Zones(): print(z.GetNetname(),b.GetLayerName(z.GetFirstLayer()),round(z.GetFilledArea()/1e12))
