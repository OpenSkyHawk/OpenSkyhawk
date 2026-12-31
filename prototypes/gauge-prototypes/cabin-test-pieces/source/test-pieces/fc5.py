import Part
s=Part.read('<scratch>/cad-f783/test-pieces/step/front.step')
for f in s.Faces:
    c=f.Surface
    if c.TypeId=='Part::GeomCylinder' and abs(c.Center.x-20)<.01 and abs(c.Center.y-20)<.01 or c.TypeId=='Part::GeomCylinder' and abs(c.Center.x-24.6)<.01 and abs(c.Center.y-15)<.01:
        b=f.BoundBox; print('CHK',round(c.Center.x,1),round(2*c.Radius,2),round(b.ZMin,3),round(b.ZMax,3))
