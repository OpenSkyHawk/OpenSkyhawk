import importDXF,FreeCAD as A,glob,os,Part
for f in sorted(glob.glob(os.environ["K"]+"/dxf/*.dxf")):
    from collections import Counter
    t=open(f,errors='ignore').read().split("\n"); print("DX",os.path.basename(f),dict(Counter(x.strip() for x in t if x.strip() in("LINE","ARC","CIRCLE","LWPOLYLINE","POLYLINE","SPLINE"))),"units",(t[t.index("$INSUNITS")+2].strip() if "$INSUNITS" in t else None))
