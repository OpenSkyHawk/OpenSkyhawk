import pcbnew as K,sys,math
src,out=sys.argv[1:3]; b=K.LoadBoard(src); L=(K.F_Cu,K.B_Cu); o=[]; nets={}
def poly(p): 
    r=[]
    for i in range(p.OutlineCount()):
        l=p.Outline(i); r.append([(l.CPoint(k).x/1e6-150,100-l.CPoint(k).y/1e6) for k in range(l.PointCount())])
    return r
for f in b.GetFootprints():
    for p in f.Pads():
        ls=[i for i,l in enumerate(L) if p.IsOnLayer(l)]; c=p.GetNetCode(); npth=p.GetAttribute()==K.PAD_ATTRIB_NPTH; pth=p.GetAttribute()==K.PAD_ATTRIB_PTH
        if not ls: continue
        if npth:
            s=K.SHAPE_POLY_SET(); d=p.GetDrillSize().x/2e6; x,y=p.GetPosition().x/1e6-150,100-p.GetPosition().y/1e6
            q=[(x+d*math.cos(k*math.pi/16)*1.005,y+d*math.sin(k*math.pi/16)*1.005) for k in range(32)]
            for l in ls: o.append((l,-1,2,q))
            continue
        for l in ls:
            s=K.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s,L[l],0,5000,K.ERROR_OUTSIDE)
            for q in poly(s): o.append((l,c,1 if pth else 0,q))
        nets[c]=p.GetNetname()
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        x,y,r=t.GetPosition().x/1e6-150,100-t.GetPosition().y/1e6,t.GetWidth(K.F_Cu)/2e6
        for l in(0,1): o.append((l,t.GetNetCode(),1,[(x+r*math.cos(k*math.pi/12),y+r*math.sin(k*math.pi/12)) for k in range(24)]))
print('zones',b.GetAreaCount() if hasattr(b,'GetAreaCount') else len(b.Zones()),'tracks',len(b.GetTracks()))
s=K.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(s,True); e=poly(s)[0]
for i in range(s.OutlineCount()):
  for h in range(s.HoleCount(i)):
    q=s.Hole(i,h); q=[(q.CPoint(k).x/1e6-150,100-q.CPoint(k).y/1e6) for k in range(q.PointCount())]; print('cut-out',len(q),[round(v,2) for v in q[0]]); [o.append((l,-1,3,q)) for l in(0,1)]
def cls(n):
    if n in('+12V','+5V'): return 4,.8
    if n in('+3V3','/BL_RETURN'): return 3,.6 if n!='/BL_RETURN' else .8
    if n.startswith('Net-(LED'): return 2,.6
    return 1,.6
with open(out,'w') as f:
    f.write('%d %d %d\n'%(len(e),len(o),max(nets)+1)); f.write(' '.join('%.4f %.4f'%p for p in e)+'\n')
    for l,c,t,q in o: f.write('%d %d %d %d '%(l,c,t,len(q))+' '.join('%.4f %.4f'%p for p in q)+'\n')
    for i in range(max(nets)+1): f.write('%d %.2f\n'%cls(nets.get(i,'')))
print(len(o),'shapes',len(nets),'nets','edge pts',len(e))
