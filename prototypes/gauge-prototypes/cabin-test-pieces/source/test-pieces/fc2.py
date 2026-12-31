# Lays the meshes on one plate, writes the 3MF, and writes the panel cut from the panel solid
import Part,Mesh,zipfile,math
from collections import OrderedDict
T='<scratch>/cad-f783/test-pieces/'
names=OrderedDict([('front','Front section (real, whole)'),('skirt','Bezel skirt ring'),('lower','Case corner, lower half'),('upper','Case corner, upper half'),('board_edge','Board edge piece'),('channel','Light channel'),('guide','Light guide - CLEAR PETG')])
place={'front':(90,132),'skirt':(156,132),'lower':(90,80),'upper':(116,80),'board_edge':(142,78),'channel':(166,84),'guide':(166,66)}
objs=[];items=[]
for i,(n,t) in enumerate(names.items(),2):
    m=Mesh.Mesh(T+'stl/'+n+'.stl'); pts,f=m.Topology
    P=[(p.x,p.y,p.z) for p in pts]
    if n=='skirt': P=[(x,-y,-z) for x,y,z in P]
    lo=[min(p[k] for p in P) for k in range(3)]; hi=[max(p[k] for p in P) for k in range(3)]
    cx,cy=place[n]; dx=cx-(lo[0]+hi[0])/2; dy=cy-(lo[1]+hi[1])/2
    v=''.join(f'<vertex x="{x+dx:.5f}" y="{y+dy:.5f}" z="{z-lo[2]:.5f}"/>' for x,y,z in P)
    g=''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in f)
    objs.append(f'<object id="{i}" name="{t}" type="model" pid="1" pindex="{1 if n=="guide" else 0}"><mesh><vertices>{v}</vertices><triangles>{g}</triangles></mesh></object>')
    items.append(f'<item objectid="{i}"/>')
model='<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><metadata name="Title">Cabin gauge test print</metadata><resources><basematerials id="1"><base name="PETG black" displaycolor="#33373BFF"/><base name="PETG clear" displaycolor="#8FE3A0FF"/></basematerials>'+''.join(objs)+'</resources><build>'+''.join(items)+'</build></model>'
with zipfile.ZipFile(T+'out/cabin-test-print.3mf','w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    z.writestr('3D/3dmodel.model',model)
# panel cut, from the solid's own cylinders
s=Part.read(T+'step/panel.step'); b=s.BoundBox; W,H=b.XLength/2,b.YLength/2
cy=sorted({(round(c.Surface.Center.x,4)+0.0,round(c.Surface.Center.y,4)+0.0,round(c.Surface.Radius,4)) for c in s.Faces if c.Surface.TypeId=='Part::GeomCylinder'})
corner=[c for c in cy if abs(abs(c[0])+c[2]-W)<1e-3 and abs(abs(c[1])+c[2]-H)<1e-3]; holes=[c for c in cy if c not in corner]
W,H=round(W,4),round(H,4); assert len(corner)==4 and len(holes)==5,cy; r=corner[0][2]
k=math.tan(math.pi/8)
pts=[(-W+r,-H,0),(W-r,-H,k),(W,-H+r,0),(W,H-r,k),(W-r,H,0),(-W+r,H,k),(-W,H-r,0),(-W,-H+r,k)]
L=['0','SECTION','2','HEADER','9','$ACADVER','1','AC1009','9','$INSUNITS','70','4','9','$MEASUREMENT','70','1','0','ENDSEC','0','SECTION','2','TABLES','0','TABLE','2','LAYER','70','1','0','LAYER','2','CUT','70','0','62','1','6','CONTINUOUS','0','ENDTAB','0','ENDSEC','0','SECTION','2','ENTITIES']
for x,y,R in holes: L+=['0','CIRCLE','8','CUT','10',f'{x+W:.4f}','20',f'{y+H:.4f}','30','0','40',f'{R:.4f}']
L+=['0','POLYLINE','8','CUT','66','1','10','0','20','0','30','0','70','1']
for x,y,q in pts: L+=['0','VERTEX','8','CUT','10',f'{x+W:.4f}','20',f'{y+H:.4f}','30','0','42',f'{q:.10f}']
L+=['0','SEQEND','8','CUT','0','ENDSEC','0','EOF']
open(T+'out/cabin-test-panel.dxf','w').write('\n'.join(L)+'\n')
w,h=2*W,2*H
sv=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}mm" height="{h:g}mm" viewBox="0 0 {w:g} {h:g}"><g fill="none" stroke="#ff0000" stroke-width="0.01">'
sv+=''.join(f'<circle cx="{x+W:g}" cy="{H-y:g}" r="{R:g}"/>' for x,y,R in holes)
sv+=f'<path d="M{r:g} 0H{w-r:g}A{r:g} {r:g} 0 0 1 {w:g} {r:g}V{h-r:g}A{r:g} {r:g} 0 0 1 {w-r:g} {h:g}H{r:g}A{r:g} {r:g} 0 0 1 0 {h-r:g}V{r:g}A{r:g} {r:g} 0 0 1 {r:g} 0Z"/></g></svg>\n'
open(T+'out/cabin-test-panel.svg','w').write(sv)
print('HOLES',holes,'W',W,H,'r',r)
