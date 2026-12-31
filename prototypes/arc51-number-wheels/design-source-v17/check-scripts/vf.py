import sys,re,glob,math
from xml.etree import ElementTree as ET
import ezdxf
from ezdxf import path as P
from shapely.geometry import Polygon
from shapely.ops import unary_union
O=sys.argv[1]; k=25.4/96; tot=0;n=0
for f in sorted(glob.glob(O+"/*.svg")):
    r=ET.parse(f).getroot(); parts=[];eng=0;opn=0
    for g in r:
        red=[];blue=[]
        for p in g.iter():
            if not p.tag.endswith("path"): continue
            for sub in re.findall(r"M[^M]*",p.get("d")):
                if not sub.strip().endswith("Z"): opn+=1
                q=[(float(a)*k,float(b)*k) for a,b in re.findall(r"(-?[\d.]+) (-?[\d.]+)",sub)]
                c=p.get("stroke")
                if c=="#ff0000": red.append(Polygon(q))
                elif c=="#0000ff": blue.append(Polygon(q))
                else: eng+=1
        for a in red:
            for b in blue: a=a.difference(b)
            parts.append(a)
    U=unary_union(parts); bad=[(i,j) for i in range(len(parts)) for j in range(i) if parts[i].intersection(parts[j]).area>1e-3]
    gap=min([parts[i].distance(parts[j]) for i in range(len(parts)) for j in range(i)] or [0])
    print(f.split("/")[-1],r.get("width"),r.get("height"),"parts",len(parts),"open",opn,"valid",all(p.is_valid for p in parts),"bounds",[round(v,2) for v in U.bounds],"overlaps",bad,"min gap",round(gap,2),"engraved",eng)
    print("   sizes",[tuple(round(v,2) for v in sorted((p.bounds[2]-p.bounds[0],p.bounds[3]-p.bounds[1]))) for p in parts],"area",round(sum(p.area for p in parts),1))
for f in sorted(glob.glob(O+"/dxf/*.dxf")):
    d=ezdxf.readfile(f); L=[];opn=0;lay={}
    for e in d.modelspace():
        lay[e.dxf.layer]=lay.get(e.dxf.layer,0)+1
        p=P.make_path(e); 
        if not p.is_closed: opn+=1
        if e.dxf.layer!="ENGRAVE": L.append(Polygon([(v.x,v.y) for v in p.flattening(0.005)]))
    L.sort(key=lambda p:-p.area); a=L[0]
    for b in L[1:]: a=a.difference(b)
    b=a.bounds; print(f.split("/")[-1],"units",d.units,"size",round(b[2]-b[0],3),round(b[3]-b[1],3),"open",opn,"vol@3mm",round(a.area*3,0),lay)
