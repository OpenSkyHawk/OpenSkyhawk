import sys,json,os
P=sys.argv[1]
SLA='''  or made by print(process: "SLA"), material "Tough resin" (density: 1180 kg/m3)'''
k=open(P+"/knob.part.txt").read()
grip=k[k.index('  // The tall finger grip'):k.index('  // A groove down')].replace('The skirt sits just above the panel','The low skirt')
soft=k[k.index('  // Soft edges'):k.index('  // Clears the end')]
open(P+"/knob.part.txt","w").write('''partdown 3
part "Selector knob" {
  material "PLA"
  color "#2c2e30"
  made by print(walls: 4, infill: 100, multicolor: true, piece: "knob")
'''+SLA+''', warning "One color only, so the light guide would need casting in clear resin"

  param skirt_d = 30 mm in 28..40 mm "Skirt diameter"
  param height = 13.2 mm in 11..18 mm "Height"
  // rough: the shaft is 6.0 mm over its teeth in a catalog model, and printed holes come out a little small
  param bore_d = 6 mm in 5.6..6.5 mm "Shaft hole diameter"
  param roof = 2 mm in 1.2..4 mm "Roof over the shaft"
  param grip_w = 6 mm in 4..9 mm "Grip width at the top"
  param relief_d = 10.5 mm in 9.5..11 mm "Bushing relief diameter"
  param line_w = 1.4 mm in 1.2..2 mm "Indicator line width"
  param dark_wall = 1.2 mm in 0.8..2 mm "Dark wall beside the line"

  let skirt_h = 2.4 mm
  let fin_w = line_w + 2 * dark_wall
  let tip_y = 13.4 mm
  let tip_z = skirt_h + 0.6 mm
  let slope = (height - 0.8 mm - tip_z) / (tip_y - 5 mm)
  // The line's upper end, just short of the cone
  let line_end_y = 6.8 mm
  let line_end_z = tip_z + (tip_y - line_end_y) * slope
  // The light ring is wider at its top, so it can't drop out
  let ring_h = 1.2 mm
  let ring_in = 7 mm
  let ring_out = skirt_d / 2 - 1.8 mm
  let ring_lock = 0.4 mm
  let bore_top = height - roof
  let mouth = 1.2 mm + (relief_d - bore_d) / 2

'''+grip+'''  // Slot for the light, straight up through the pointer from the ring to its slope
  // why: 1.4 mm is three passes of a 0.4 mm nozzle, and 1.2 mm is three dark passes on each side
  sketch slot_side on yz { slot = polygon([[line_end_y, ring_h / 2], [tip_y, ring_h / 2], [tip_y, skirt_h], [tip_y + 2 mm, skirt_h], [tip_y + 2 mm, line_end_z + 2 mm], [line_end_y, line_end_z + 2 mm]]) }
  light_slot = cut(slot_side, depth: line_w, both: true)

'''+soft+'''  // Ring-shaped channel under the skirt for the light guide
  // why: a full ring can catch a light below it at every knob position
  sketch ring_section on xz { channel = polygon([[ring_in, 0], [ring_out, 0], [ring_out + ring_lock, ring_h], [ring_in - ring_lock, ring_h]]) }
  ring_channel = cut(ring_section, axis: y)

  // Clears the end of the switch's threaded bushing, then leads the shaft into its hole
  // why: the 45 degree cone needs no support when printed flat side down
  sketch relief_section on xz { half = polygon([[0, 0], [relief_d / 2, 0], [relief_d / 2, 1.2 mm], [bore_d / 2, mouth], [0, mouth]]) }
  relief = cut(relief_section, axis: y)

  // Plain blind hole: the shaft's toothed end bites into it, at any angle
  sketch bore_plan on xy(bore_top) { bore = circle(d: bore_d) }
  shaft_bore = cut(bore_plan, depth: bore_top)
  frame axis_seat = place(origin: [0, 0, 0], z: [0, 0, 1])
}
''')
if os.path.exists(P+"/line.part.txt"): os.remove(P+"/line.part.txt")
open(P+"/light.part.txt","w").write('''partdown 3
part "Light guide" {
  use knob = part("knob.part")
  // Print in clear PLA, or in white if the line looks patchy
  material "PLA"
  color "#eef3f2"
  made by print(walls: 4, infill: 100, multicolor: true, piece: "knob")
'''+SLA+''', warning "Would have to be cast or glued into the knob"

  // Gathers light under the skirt, at any knob position
  sketch ring_section on xz { half = polygon([[knob.ring_in, 0], [knob.ring_out, 0], [knob.ring_out + knob.ring_lock, knob.ring_h], [knob.ring_in - knob.ring_lock, knob.ring_h]]) }
  ring = revolve(ring_section, axis: y)

  // Carries it straight up to the line, flush with the pointer's slope and tip
  sketch riser_side on yz { profile = polygon([[knob.line_end_y, knob.ring_h / 2], [knob.tip_y, knob.ring_h / 2], [knob.tip_y, knob.tip_z], [knob.line_end_y, knob.line_end_z]]) }
  riser = extrude(riser_side, knob.line_w, both: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
}
''')
D=["5.8","5.9","6.0","6.1","6.2","6.3"]
open(P+"/fit_gauge.part.txt","w").write('''partdown 3
part "Bore fit gauge" {
  use knob = part("knob.part")
  // why: print it in the knob's dark filament, since fit differs between spools
  material "PLA"
  color "#2c2e30"
  made by print(walls: 4, infill: 100)
'''+SLA+'''

  param pitch = 12 mm in 11..16 mm "Spacing"

  let lead = 0.6 mm
  // why: each hole grips the shaft over the same length as the knob does
  let grip_h = knob.bore_top - knob.mouth
  let bar_h = grip_h + 2 * lead

  // One bar holds all six trial holes, and gives leverage to pull it off
  sketch bar_plan on xy { outline = rect(6 * pitch + 3 mm, 12 mm, corner: 2 mm) }
  bar = extrude(bar_plan, bar_h)
  foot_edge = chamfer(edges(bar.bottom, bar.sides), 0.4 mm)

  // Round holes from tight to loose
  // why: fixed sizes, since the engraved figures state them
  sketch holes_plan on bar.top {
'''+"\n".join(f"    hole_{i} = circle(d: {d} mm, center: [{i-2.5} * pitch, 0])" for i,d in enumerate(D))+'''
  }
  holes = cut(holes_plan)

  // Both ends lead the shaft in, and absorb a spread first layer
  top_leads = chamfer(edges(bar.top, holes.walls), lead)
  bottom_leads = chamfer(edges(bar.bottom, holes.walls), lead)

  // Each hole's diameter in mm
  sketch marks_plan on bar.front {
'''+"\n".join(f'    mark_{i} = text("{d}", height: 4 mm, font: bold, at: [{i-2.5} * pitch, bar_h / 2 - 2 mm], align: center)' for i,d in enumerate(D))+'''
  }
  marks = cut(marks_plan, depth: 0.5 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
  frame print_bed = place(bar.bottom, at: [0, 0])
}
''')
m=open(P+"/main.asm.txt").read()
m=m.replace('use line = part("line.part")','use light = part("light.part")').replace('joint line_seat = fixed(knob.axis_seat, line.seat','joint light_seat = fixed(knob.axis_seat, light.seat')
open(P+"/main.asm.txt","w").write(m)
json.dump({"title":"Backlight the pointer line","reason":"The line should glow from a light below, and a round hole is enough to grip the shaft."},open(P+"/change.json","w"))
d=json.load(open(P+"/design.json"))
d["suggest"]=[{"title":"Try it","about":"Turn the lit knob through five clicks"},{"title":"Trace light","about":"Estimate: how bright is the line?"},{"title":"Build it","about":"Print the gauge, then the knob"}]
json.dump(d,open(P+"/design.json","w"))
