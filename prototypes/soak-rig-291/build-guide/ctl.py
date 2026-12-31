# the two rotary switches, the ladder and the EC11, from the user's STEP files and the DAIER catalogue. Run in the project folder
from math import sin,cos,radians as R
f=lambda v:f"{v:.2f} mm"
p=lambda r,a:f"[{f(r*cos(R(a)))}, {f(r*sin(R(a)))}]"
SHAFT='circle(d: 6 mm) - spin(circle(d: 0.8 mm, center: [3.1 mm, 0]), count: 18)'
FR='''
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame knob = place(origin: [0, 0, plate_t + 1 mm], z: [0, 0, 1], x: [1, 0, 0])
}
'''
names="\n".join(f'    n{n} = text("{n}", height: 1.9 mm, stroke: 0.3 mm, at: [{f(8.4*cos(R(105+30*(n-1))))}, {f(8.4*sin(R(105+30*(n-1)))-0.95)}], align: center)' for n in range(1,13))
open('rotary12.part.txt','w').write('''partdown 3
part "12-way rotary switch" {
  material "PA66"
  color "#1d1f21"
  // rough: weight is an estimate
  mass 28 g
  bought
  designation "SR26-1-1-12-20V rotary switch, 12 positions"

  // rough: shape from a STEP file of the RS26. Neck, pin and depth agree with the DAIER RTS-01 drawing, but none are measured
  param plate_t = 5 mm in 2..6 mm "Plate thickness"
  param web = 2.6 mm in 1.6..3 mm "Plate under the nut"
  // Raised ring that sits against the plate, then the black and white halves of the body
  sketch ring_plan on xy { ring = circle(d: 17.4 mm) }
  ring = extrude(ring_plan, 2 mm, down: true)
  sketch top_plan on xy(-2 mm) { cap = circle(d: 26 mm) }
  top_half = extrude(top_plan, 5.4 mm, down: true)
  sketch base_plan on xy(-7.4 mm) { base = circle(d: 26 mm) }
  base_half = extrude(base_plan, 5.1 mm, down: true)
  color base_half "#e4e2da"
  sketch clip_plan on xy(-5.4 mm) { clips = repeat(circle(d: 3 mm), at: [%s]) }
  clips = extrude(clip_plan, 7.6 mm, down: true)
  sketch pin_plan on xy(-2 mm) { pin = circle(d: 3 mm, center: [0, 9.5 mm]) }
  pin = extrude(pin_plan, 3.8 mm)
  // Twelve solder legs in a ring, and the middle contact's leg nearer the center
  sketch root_plan on xy(-12.5 mm) { roots = turn(spin(rect(0.5 mm, 2.9 mm, center: [11.05 mm, 0]), count: 12), 15 deg) }
  roots = extrude(root_plan, 0.6 mm, down: true)
  sketch leg_plan on xy(-12.5 mm) { legs = turn(spin(rect(0.5 mm, 1.3 mm, center: [11.05 mm, 0]), count: 12), 15 deg) + turn(rect(0.5 mm, 1.6 mm, center: [4 mm, 0]), 45 deg) }
  legs = extrude(leg_plan, 5.6 mm, down: true)
  color roots "#c9ccd0"
  color legs "#c9ccd0"
  // Leg numbers, as molded on the back
  frame back = place(origin: [0, 0, -12.5 mm], z: [0, 0, -1], x: [-1, 0, 0])
  sketch number_plan on back {
%s
  }
  numbers = extrude(number_plan, 0.12 mm)
  color numbers "#1d1f21"
  // Threaded neck and ribbed shaft
  sketch neck_plan on xy { neck = circle(d: 9.2 mm) }
  neck = extrude(neck_plan, 8 mm)
  sketch shaft_plan on xy { shaft = %s }
  shaft = extrude(shaft_plan, 20 mm)
  // Nut, tightened against the plate
  sketch nut_plan on xy(web) { nut = ngon(6, across: 14 mm) }
  nut = extrude(nut_plan, 2 mm)
  color nut "#b9bcc0"
  // The ladder's resistors are soldered to the legs
  frame legs_at = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
'''%(", ".join(p(12.4,a) for a in(60,120,240,300)),names,SHAFT)+FR.lstrip('\n'))
open('rotary8.part.txt','w').write('''partdown 3
part "8-way rotary switch" {
  material "PA66"
  color "#1d1f21"
  // rough: weight is an estimate
  mass 13 g
  bought
  designation "SR16-1-1-8-20V rotary switch, 8 positions"

  // rough: shape from a STEP file of the SR16, with the DAIER RS16-1-8 drawing's lengths. Nothing here is measured
  param plate_t = 5 mm in 2..6 mm "Plate thickness"
  param web = 2 mm in 1.6..3 mm "Plate under the nut"
  // why: the drawings give a neck of 4.6 or 6.5 mm, so this is the shorter
  param neck_l = 4.6 mm in 4..7 mm "Threaded neck length"
  sketch body_plan on xy { can = circle(d: 16 mm) }
  body = extrude(body_plan, 9.5 mm, down: true)
  sketch base_plan on xy(-9.5 mm) { base = circle(d: 15.4 mm) }
  base_half = extrude(base_plan, 0.6 mm, down: true)
  color base_half "#e4e2da"
  // rough: tab height is 1.2, 1.7 or 2 mm, depending on the drawing
  sketch tab_plan on xy { tab = rect(2 mm, 0.9 mm, center: [0, 7.45 mm]) }
  tab = extrude(tab_plan, 1.7 mm)
  // Eight solder legs in a ring, and the middle contact's leg
  sketch leg_plan on xy(-9.5 mm) { legs = turn(spin(rect(0.5 mm, 1 mm, center: [7.1 mm, 0]), count: 8), 22.5 deg) + rect(0.5 mm, 1 mm, center: [2.65 mm, 0]) }
  legs = extrude(leg_plan, 5 mm, down: true)
  color legs "#c9ccd0"
  // Threaded neck and ribbed shaft
  sketch neck_plan on xy { neck = circle(d: 8.8 mm) }
  neck = extrude(neck_plan, neck_l)
  sketch shaft_plan on xy { shaft = %s }
  shaft = extrude(shaft_plan, 20 mm)
  // Nut, tightened against the plate
  sketch nut_plan on xy(web) { nut = ngon(6, across: 12 mm) }
  nut = extrude(nut_plan, 2 mm)
  color nut "#b9bcc0"
'''%SHAFT+FR)
open('encoder.part.txt','w').write('''partdown 3
part "Rotary encoder" {
  material "304 stainless"
  color "#2a2c2f"
  // rough: weight is an estimate
  mass 8 g
  bought
  designation "EC11 rotary encoder, M7 x 0.75 neck, 6 mm shaft"

  // rough: sizes from a STEP file of an EC11 with a push switch, not measured on yours
  param plate_t = 5 mm in 2..6 mm "Plate thickness"
  param web = 2.6 mm in 1.6..3 mm "Plate under the nut"
  // Metal cap, plastic base with feet, and the two side clips
  sketch cap_plan on xy { cap = rect(11.8 mm, 12 mm, corner: 1 mm) }
  cap = extrude(cap_plan, 1.5 mm, down: true)
  color cap "#b9bcc0"
  sketch base_plan on xy(-1.5 mm) { base = rect(11.8 mm, 12 mm, corner: 1 mm) }
  base = extrude(base_plan, 3 mm, down: true)
  sketch feet_plan on xy(-4.4 mm) { feet = repeat(rect(1.9 mm, 1.5 mm), at: [[-4.95 mm, -5.25 mm], [4.95 mm, -5.25 mm], [-4.95 mm, 5.25 mm], [4.95 mm, 5.25 mm]]) }
  feet = extrude(feet_plan, 2.06 mm, down: true)
  sketch clip_plan on xy { clips = repeat(rect(0.5 mm, 2 mm), at: [[-6.1 mm, 0], [6.1 mm, 0]]) }
  clips = extrude(clip_plan, 9.4 mm, down: true)
  color clips "#b9bcc0"
  // Three legs, A, C and B, on the tab's side, and the push switch's two legs on the other
  sketch bend_plan on xy(-2.7 mm) { bends = repeat(rect(1.5 mm, 2 mm), at: [[-2.45 mm, -6.9 mm], [0, -6.9 mm], [2.45 mm, -6.9 mm], [-2.45 mm, 6.3 mm], [2.45 mm, 6.3 mm]]) }
  bends = extrude(bend_plan, 0.3 mm, down: true)
  sketch leg_plan on xy(-2.7 mm) { legs = repeat(rect(0.8 mm, 0.3 mm), at: [[-2.45 mm, -7.75 mm], [0, -7.75 mm], [2.45 mm, -7.75 mm], [-2.45 mm, 7.15 mm], [2.45 mm, 7.15 mm]]) }
  legs = extrude(leg_plan, 7.2 mm, down: true)
  color bends "#c9ccd0"
  color legs "#c9ccd0"
  // Tab that stops the body turning
  sketch tab_plan on xy(-1.4 mm) { tab = rect(1.9 mm, 0.7 mm, center: [0, -6.15 mm]) }
  tab = extrude(tab_plan, 1.95 mm)
  color tab "#b9bcc0"
  // Threaded neck and ribbed shaft with a slot across its end
  sketch neck_plan on xy { neck = circle(d: 6.9 mm) }
  neck = extrude(neck_plan, 7 mm)
  color neck "#b9bcc0"
  sketch shaft_plan on xy { shaft = %s }
  shaft = extrude(shaft_plan, 20.2 mm)
  sketch slot_plan on xy(20.2 mm) { slot_shape = rect(7 mm, 1 mm) }
  shaft_slot = cut(slot_plan, depth: 11 mm)
  color shaft "#b9bcc0"
  // Nut, tightened against the plate
  sketch nut_plan on xy(web) { nut = ngon(6, across: 10 mm) }
  nut = extrude(nut_plan, 2 mm)
  color nut "#b9bcc0"
'''%SHAFT+FR)
r=11.8; A=lambda n:75-30*(n-1)
C=lambda L:", ".join(L)
S1=C(p(r,A(n)) for n in range(1,12)); M=C(p(r,A(n)-15) for n in range(1,12))
sl=lambda a,b:f"slot(from: {p(r,a)}, to: {p(r,b)}, width: 0.6 mm)"
top=" + ".join(sl(A(n),A(n)-15) for n in range(1,12)); bot=" + ".join(sl(A(n)-15,A(n)-30) for n in range(1,12))
open('ladder.part.txt','w').write(f'''partdown 3
part "Resistor ladder, 11 of 1 kilohm" {{
  material "Steatite"
  mass 3 g
  color "#5b8fc4"
  bought
  designation ""

  // why: a quarter-watt body is longer than the 5.7 mm between legs, so each stands on end behind its leg and its other lead folds down to the next leg
  sketch body_plan on xy(-19.4 mm) {{ bodies = repeat(circle(d: 2.4 mm), at: [{S1}]) }}
  bodies = extrude(body_plan, 6.4 mm, down: true)
  // Lead along each leg and up through the body
  sketch lead_plan on xy(-15.2 mm) {{ leads = repeat(circle(d: 0.6 mm), at: [{S1}]) }}
  leads = extrude(lead_plan, 12.2 mm, down: true)
  // Fold over the top, down between two legs, and across to the next one
  sketch top_plan on xy(-26.8 mm) {{ tops = {top} }}
  tops = extrude(top_plan, 0.6 mm, down: true)
  sketch down_plan on xy(-15.8 mm) {{ downs = repeat(circle(d: 0.6 mm), at: [{M}]) }}
  downs = extrude(down_plan, 11.6 mm, down: true)
  sketch across_plan on xy(-15.8 mm) {{ acrosses = {bot} }}
  acrosses = extrude(across_plan, 0.6 mm, down: true)
  color leads "#c9ccd0"
  color tops "#c9ccd0"
  color downs "#c9ccd0"
  color acrosses "#c9ccd0"
  // Color bands: brown, black, black, brown
  sketch band_plan_1 on xy(-20.2 mm) {{ band_1 = repeat(circle(d: 2.6 mm), at: [{S1}]) }}
  band_1 = extrude(band_plan_1, 0.6 mm, down: true)
  color band_1 "#6b3a1e"
  sketch band_plan_2 on xy(-21.4 mm) {{ band_2 = repeat(circle(d: 2.6 mm), at: [{S1}]) }}
  band_2 = extrude(band_plan_2, 1.4 mm, down: true)
  color band_2 "#111214"
  sketch band_plan_3 on xy(-24.4 mm) {{ band_3 = repeat(circle(d: 2.6 mm), at: [{S1}]) }}
  band_3 = extrude(band_plan_3, 0.6 mm, down: true)
  color band_3 "#6b3a1e"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}
''')
def ed(fn,L):
    s=open(fn).read()
    for a,b in L:
        if b in s: continue
        assert a in s,(fn,a[:80]); s=s.replace(a,b)
    open(fn,'w').write(s)
ed('p1_controls.asm.txt',[('  joint twelve_way_on = fixed(controls.twelve_way, twelve_way.seat)\n','''  joint twelve_way_on = fixed(controls.twelve_way, twelve_way.seat)
  use ladder = part("ladder.part")
  joint ladder_on = fixed(twelve_way.legs_at, ladder.seat, same_way: true)
''')])
ed('controls.part.txt',[('''    rotary_tab = rect(2.1 mm, 1 mm, center: [-0.005 mm, 24.65 mm])
  }
  tab_slots = cut(tab_plan, depth: 1.4 mm)
''','''    encoder_tabs = repeat(rect(2.4 mm, 1.4 mm, center: [0, -6.2 mm]), at: [[-0.005 mm, 41.15 mm], [48.685 mm, 17.15 mm]])
  }
  tab_slots = cut(tab_plan, depth: 1.4 mm)
  // why: drawings of the 8-way switch give a tab 1.2, 1.7 or 2 mm tall. The knob covers this spot
  sketch rotary_tab_plan on plate.back { rotary_tab = rect(2.2 mm, 1.1 mm, center: [-0.005 mm, 24.6 mm]) }
  rotary_slot = cut(rotary_tab_plan, depth: 2 mm)
''')])
ed('lights.part.txt',[('  tab_slot = cut(tab_plan, depth: 1.4 mm)\n','''  tab_slot = cut(tab_plan, depth: 1.4 mm)
  sketch ec11_plan on plate.back { ec11_tab = rect(2.4 mm, 1.4 mm, center: [43.025 mm, row_z - 6.2 mm]) }
  ec11_slot = cut(ec11_plan, depth: 1.4 mm)
''')])
