import Part,os,FreeCAD as App
s=Part.read(os.environ["STEPF"])
for y in (21,22,24,26,28,30,31.5,32.3):
    for w in s.slice(App.Vector(0,1,0),y):
        b=w.BoundBox; print("SEC y",y,"x",round(b.XMin,2),round(b.XMax,2),"z",round(b.ZMin,2),round(b.ZMax,2),"edges",len(w.Edges),"radii",sorted({round(e.Curve.Radius,2) for e in w.Edges if hasattr(e.Curve,"Radius")}))
