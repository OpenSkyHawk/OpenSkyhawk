import Part,os
p=os.environ["STEPF"]; s=Part.read(p); b=s.BoundBox; print("BBOX",[round(v,2) for v in (b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax)])
seen=set()
for f in s.Faces:
    if isinstance(f.Surface,Part.Cylinder):
        a=f.Surface.Axis; bb=f.BoundBox
        k=(round(f.Surface.Radius*2,2),tuple(round(abs(x),1) for x in a),tuple(round(v,1) for v in (bb.XMin,bb.XMax,bb.YMin,bb.YMax,bb.ZMin,bb.ZMax)))
        if 5<=k[0]<=11 and k not in seen: seen.add(k); print("CYL",k)
