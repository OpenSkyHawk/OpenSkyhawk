import os, sys, json
sys.path.insert(0, "~/Desktop/Dev Projects/CockpitPanels")
import FreeCAD as App
from cockpitpanels import panel_blank as pb, plate_stack as ps, export_layers as el
out = os.environ["GOLD_OUT"]; old = os.environ.get("GOLD_OLD")
os.makedirs(out, exist_ok=True)
S = [("FacePlate","=1/16 * 25.4 mm","Slot"),("Diffuser","=1/8 * 25.4 mm","Clearance"),("BackPlate","=1/8 * 25.4 mm","Clearance")]
cases = {"6U_default":(6,{},None,{}), "4U":(4,{},None,{}), "7U_extra_slot":(7,{"extra_rows":(3.5,)},S,{}),
         "6U_corner_inset":(6,{"corner_r":2},None,{"insets":(0.5,0.5,1,1)}), "20U_rail":(20,{"extra_rows":pb.full_rail_rows(20)},S,{})}
def facts(doc):
    r = {}
    for b in el.find_plates(doc):
        s = b.Shape; bb = s.BoundBox
        r[b.Label] = [s.isValid(), len(s.Solids), len(s.Faces), round(s.Volume,4)] + [round(v,4) for v in (bb.XMin,bb.XMax,bb.YMin,bb.YMax,bb.ZMin,bb.ZMax)]
    return r
res = {"_version": App.Version()[:3]}
for n,(u,kw,layers,skw) in cases.items():
    d = App.newDocument(n); pb.make_blank(d,u,**kw)
    ps.make_stack(d, layers, **skw) if layers else ps.make_stack(d, **skw)
    d.recompute(); res[n] = facts(d)
    f = os.path.join(out,n); os.makedirs(f, exist_ok=True); el.export_layers(el.find_plates(d), f)
    d.saveAs(os.path.join(out,n+".FCStd")); App.closeDocument(d.Name)
    if old:
        o = App.openDocument(os.path.join(old,n+".FCStd"))
        for x in o.Objects: x.touch()
        o.recompute(); res[n+"/reopened"] = facts(o)
        res[n+"/errors"] = [x.Name for x in o.Objects if "Invalid" in x.State]
        App.closeDocument(o.Name)
json.dump(res, open(os.path.join(out,"facts.json"),"w"), indent=1)
print("GOLDEN OK")
