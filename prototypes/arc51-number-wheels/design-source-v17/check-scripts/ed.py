import sys,json
P=sys.argv[1]
def sub(s,a,b):
    assert s.count(a)==1,(a,s.count(a)); return s.replace(a,b)
k=open(P+"/knob.part.txt").read()
i=k.index('  material "Tough'); j=k.index('  param skirt_d')
k=k[:i]+'''  material "PLA"
  color "#2c2e30"
  made by print(walls: 4, infill: 60, multicolor: true, piece: "knob")
  or made by print(process: "SLA"), material "Tough resin" (density: 1180 kg/m3), warning "Needs less clearance, and a separate or painted line"

'''+k[j:]
k=sub(k,'param clearance = 0.05 mm in 0..0.3 mm','param clearance = 0.15 mm in 0..0.35 mm')
k=sub(k,'  param shaft_tip_d','  param line_w = 1.4 mm in 1.2..2 mm "Indicator line width"\n  param line_depth = 1 mm in 0.8..1.4 mm "Indicator line depth"\n  param shaft_tip_d')
k=sub(k,'  let bore_top','''  let fin_w = 3.2 mm
  let tip_y = 13.4 mm
  let tip_z = skirt_h + 0.6 mm
  let slope = (height - 0.8 mm - tip_z) / (tip_y - 5 mm)
  // The line's floor, straight below its face, and its upper end just short of the cone
  let line_drop = line_depth * sqrt(1 + slope * slope)
  let line_end_y = 6.8 mm
  let line_end_z = tip_z + (tip_y - line_end_y) * slope
  let line_foot_y = tip_y - (skirt_h - tip_z + line_drop) / slope
  let bore_top''')
k=sub(k,'[[0, 1 mm], [13.4 mm, 1 mm], [13.4 mm, skirt_h + 0.6 mm], [5 mm, height - 0.8 mm], [0, height - 0.8 mm]]','[[0, 1 mm], [tip_y, 1 mm], [tip_y, tip_z], [5 mm, height - 0.8 mm], [0, height - 0.8 mm]]')
k=sub(k,'extrude(pointer_side, 2.8 mm, both: true)','''extrude(pointer_side, fin_w, both: true)

  // A groove down the pointer's slope and out through its tip, filled by the light line
  // why: 1.4 mm is three passes of a 0.4 mm nozzle, and leaves two passes of the fin on each side
  sketch groove_side on yz { groove = polygon([[line_foot_y, skirt_h], [tip_y + 2 mm, skirt_h], [tip_y + 2 mm, line_end_z + 2 mm], [line_end_y, line_end_z + 2 mm], [line_end_y, line_end_z - line_drop]]) }
  line_groove = cut(groove_side, depth: line_w, both: true)''')
k=sub(k,'  frame print_bed','  frame axis_seat = place(origin: [0, 0, 0], z: [0, 0, 1])\n  frame print_bed')
open(P+"/knob.part.txt","w").write(k)
open(P+"/line.part.txt","w").write('''partdown 3
part "Indicator line" {
  use knob = part("knob.part")
  material "PLA"
  color "#f3efe2"
  made by print(walls: 4, infill: 60, multicolor: true, piece: "knob")
  or made by print(process: "SLA"), material "Tough resin" (density: 1180 kg/m3)

  // Fills the knob's groove exactly, flush with the pointer's slope and its tip
  sketch side on yz { profile = polygon([[knob.line_foot_y, knob.skirt_h], [knob.tip_y, knob.skirt_h], [knob.tip_y, knob.tip_z], [knob.line_end_y, knob.line_end_z], [knob.line_end_y, knob.line_end_z - knob.line_drop]]) }
  strip = extrude(side, knob.line_w, both: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
}
''')
g=open(P+"/fit_gauge.part.txt").read()
i=g.index('  material "Tough'); j=g.index('  param pitch')
g=g[:i]+'''  material "PLA"
  color "#c8ccc4"
  made by print(walls: 4, infill: 60)
  or made by print(process: "SLA"), material "Tough resin" (density: 1180 kg/m3)

'''+g[j:]
g=sub(g,'5 * pitch + 3 mm','6 * pitch + 3 mm'); g=sub(g,'all five','all six'); g=sub(g,'// Five holes','// Six holes')
g=g.replace('row(from: [-2 * pitch, 0], to: [2 * pitch, 0], count: 5)','row(from: [-2.5 * pitch, 0], to: [2.5 * pitch, 0], count: 6)')
g="\n".join(l for l in g.split("\n") if not l.strip().startswith(("hole_","mark_")))
ti=[l for l in g.split("\n") if "tooth_ring = " in l][0]
g=g.replace(ti,ti+"\n"+"\n".join(f"    hole_{i} = move(offset(tooth_ring, {i+1} * step), by: [{i-2.5} * pitch, 0])" for i in range(6)))
g=sub(g,"sketch marks_plan on bar.front {\n","sketch marks_plan on bar.front {\n"+"\n".join(f'    mark_{i} = text("{(i+1)*.05:.2f}", height: 3.6 mm, font: bold, at: [{i-2.5} * pitch, bar_h / 2 - 1.8 mm], align: center)' for i in range(6))+"\n")
open(P+"/fit_gauge.part.txt","w").write(g)
m=open(P+"/main.asm.txt").read()
m=sub(m,'  use fit_gauge','  use line = part("line.part")\n  use fit_gauge')
m=sub(m,'  frame gauge_place','  joint line_seat = fixed(knob.axis_seat, line.seat, same_way: true)\n  frame gauge_place')
open(P+"/main.asm.txt","w").write(m)
json.dump({"title":"Add a light indicator line","reason":"The pointer needs a light line, printed in a second color."},open(P+"/change.json","w"))
