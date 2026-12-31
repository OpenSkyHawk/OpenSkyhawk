# the R16-503 pushbutton, from its datasheet and the user's model. Run in the project folder
import json
open('button.part.txt','w').write('''partdown 3
part "Lit pushbutton" {
  material "ABS"
  color "#1d1f21"
  // rough: weight is an estimate
  mass 12 g
  bought
  designation "R16-503/BD momentary pushbutton with 3 V lamp, 16 mm, green"

  // Sizes from the R16-503 datasheet. Origin is at the plate front
  param plate_t = 5 mm in 2..6 mm "Plate thickness"

  // Bezel with a softer front edge, and the green cap
  sketch bezel_plan on xy { bezel = circle(d: 18 mm) }
  bezel = extrude(bezel_plan, 1.3 mm)
  sketch rim_plan on xy(1.3 mm) { rim = circle(d: 17 mm) }
  rim = extrude(rim_plan, 0.7 mm)
  sketch cap_plan on xy(2 mm) { cap = circle(d: 12.8 mm) }
  cap = extrude(cap_plan, 3.1 mm)
  sketch cap_top_plan on xy(5.1 mm) { cap_top = circle(d: 12 mm) }
  cap_top = extrude(cap_top_plan, 0.4 mm)
  color cap "#1f9a4a"
  color cap_top "#1f9a4a"
  // Barrel, with the groove above its base
  sketch barrel_plan on xy { barrel = circle(d: 15.5 mm) }
  barrel = extrude(barrel_plan, 13.4 mm, down: true)
  sketch waist_plan on xy(-13.4 mm) { waist = circle(d: 14.5 mm) }
  waist = extrude(waist_plan, 0.8 mm, down: true)
  sketch base_plan on xy(-14.2 mm) { base = circle(d: 15.5 mm) }
  base_half = extrude(base_plan, 3.8 mm, down: true)
  // Four legs: two for the switch, and two marked + and - for the lamp
  // rough: the datasheet gives their size and 6 mm between them. Where they sit is from a downloaded model, not measured
  sketch pins_plan on xy(-18 mm) { pins = repeat(rect(2 mm, 0.6 mm), at: [[0, -3.1 mm], [0, 3.1 mm], [-5.9 mm, -3.8 mm], [-5.9 mm, 3.8 mm]]) - repeat(circle(d: 0.1 mm), at: [[0, 9 mm]]) }
  pins = extrude(pins_plan, 6 mm, down: true)
  color pins "#c9ccd0"
  // Ribbed ring nut behind the plate, with its notched front edge
  sketch notch_plan on xy(-plate_t) { notched = circle(d: 18.2 mm) - spin(rect(1.4 mm, 1.1 mm, center: [8.8 mm, 0]), count: 24) }
  nut_front = extrude(notch_plan, 1.2 mm, down: true)
  sketch nut_plan on xy(-plate_t - 1.2 mm) { nut = circle(d: 18.5 mm) - spin(circle(d: 0.7 mm, center: [9.35 mm, 0]), count: 48) }
  nut = extrude(nut_plan, 5.8 mm, down: true)
  color nut "#2a2c2f"

  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
'''.replace(' - repeat(circle(d: 0.1 mm), at: [[0, 9 mm]])',''))
json.dump({"title":"Realistic pushbutton","reason":"The R16-503 now has its black bezel, barrel and ribbed nut, a green cap, and its four legs where your model has them. The panel hasn't changed."},open('change.json','w'))
