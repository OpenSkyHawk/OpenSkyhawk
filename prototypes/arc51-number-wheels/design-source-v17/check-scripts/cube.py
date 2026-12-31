import Part,MeshPart
MeshPart.meshFromShape(Shape=Part.makeBox(20,20,10),LinearDeflection=.1).write("<scratch>/slice/cube.stl")
