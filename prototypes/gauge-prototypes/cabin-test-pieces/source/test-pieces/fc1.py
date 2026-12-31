import Part,Mesh,MeshPart,glob,os
T='<scratch>/cad-f783/test-pieces/'
for f in sorted(glob.glob(T+'step/*.step')):
    s=Part.read(f); n=os.path.basename(f)[:-5]; b=s.BoundBox
    print(n,'solids',len(s.Solids),'valid',s.isValid(),'vol',round(s.Volume,1),[round(x,3) for x in (b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax)])
    cyl=sorted({(round(2*c.Surface.Radius,3),round(c.Surface.Center.x,2),round(c.Surface.Center.y,2)) for c in s.Faces if c.Surface.TypeId=='Part::GeomCylinder'})
    print('   cyl',cyl[:40])
    m=MeshPart.meshFromShape(Shape=s,LinearDeflection=0.005,AngularDeflection=0.1,Relative=False)
    print('   mesh',m.CountFacets,'solid',m.isSolid(),'nonmanifold',m.hasNonManifolds(),'selfint',m.hasSelfIntersections(),'vol',round(m.Volume,1))
    m.write(T+'stl/'+n+'.stl')
