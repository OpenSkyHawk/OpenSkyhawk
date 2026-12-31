import Part,Mesh,os,math,FreeCAD as App
K=os.environ["K"]; s={n:Part.read(f"{K}/{n}.step") for n in("knob","light","fit_gauge")}
for n,x in s.items():
    b=x.BoundBox; m=Mesh.Mesh(f"{K}/{n}.stl")
    print("CHK",n,"valid",x.isValid(),"solids",len(x.Solids),"vol",round(x.Volume,1),"bbox",[round(v,2) for v in(b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax)],"| stl closed",m.isSolid(),"vol",round(m.Volume,1))
    try: x.check(True)
    except Exception as e: print("CHK check",n,str(e)[:300])
k,l=s["knob"],s["light"]
print("CHK overlap mm3",round(k.common(l).Volume,4),"gap",round(k.distToShape(l)[0],4),"fused solids",len(k.fuse(l).Solids))
for n in("knob","fit_gauge"):
    c=sorted({(round(f.Surface.Radius*2,3),round(f.Surface.Center.x,2),round(f.Surface.Center.y,2),round(f.BoundBox.ZMin,2),round(f.BoundBox.ZMax,2)) for f in s[n].Faces if isinstance(f.Surface,Part.Cylinder) and 5.5<f.Surface.Radius*2<11 and abs(f.Surface.Axis.z)>.99})
    print("CHK cyl",n,c)
for z in(0.1,3,6,9,10): 
    w=l.common(Part.makeBox(60,60,.01,App.Vector(-30,-30,z))); print("CHK light area z",z,round(w.Volume/.01,1),"solids",len(w.Solids))
