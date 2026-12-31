import Part,os,io,contextlib
K=os.environ["K"]; k=Part.read(K+"/knob.step")
b=k.optimalBoundingBox(); print("CHK tight",[round(v,3) for v in(b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax)])
try: k.check(True)
except Exception as e: print("CHK",str(e).replace("\n"," | ")[:900])
r=k.copy(); r.fix(1e-5,1e-5,1e-4); print("CHK fixed valid",r.isValid(),round(r.Volume,2))
try: r.check(True); print("CHK bop after fix ok")
except Exception as e: print("CHK bop after fix",str(e).replace("\n"," | ")[:300])
print("CHK faces",[(i+1,type(f.Surface).__name__,round(f.Area,3)) for i,f in enumerate(k.Faces)])
