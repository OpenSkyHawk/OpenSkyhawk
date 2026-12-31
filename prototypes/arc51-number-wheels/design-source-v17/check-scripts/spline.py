import Part,os,math,FreeCAD as App
s=Part.read(os.environ["STEPF"])
w=s.slice(App.Vector(0,1,0),26)[0]
v=[(round(math.hypot(p.X,p.Z),3),round(math.degrees(math.atan2(p.Z,p.X)),2)) for p in w.OrderedVertexes]
print("SPL",len(v),v); print("SPL types",{type(e.Curve).__name__ for e in w.Edges})
for i in range(0,50):
    y=19.0+i*0.3
    if y>32.4: break
    n=[(len(x.Edges),round(x.BoundBox.XLength,2)) for x in s.slice(App.Vector(0,1,0),y)]
    print("SPL y",round(y,1),n)
