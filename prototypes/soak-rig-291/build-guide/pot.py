# the WH148 pot from the user's STEP file, and the slots and pockets it needs. Run after ctl.py
s='''partdown 3
part "Potentiometer" {
  material "304 stainless"
  color "#b9bcc0"
  // rough: weight is an estimate
  mass 10 g
  bought
  designation "WH148 potentiometer, M7 x 0.75 neck, 6 mm shaft"

  // rough: sizes from a STEP file of the WH148. Neck and depth agree with the supplier's drawing, but none are measured
  param plate_t = 5 mm in 2..6 mm "Plate thickness"
  param web = 2.6 mm in 1.6..3 mm "Plate under the nut"
  // Front plate with its raised ring, the board with the legs, and the can behind
  sketch ring_plan on xy { ring = circle(d: 10.9 mm) }
  ring = extrude(ring_plan, 1.3 mm, down: true)
  sketch cap_plan on xy(-0.8 mm) { cap = rect(17 mm, 12.6 mm, corner: 4.5 mm) }
  cap = extrude(cap_plan, 1.2 mm, down: true)
  sketch wafer_plan on xy(-2 mm) { wafer = circle(d: 17 mm) + rect(15.1 mm, 11.5 mm, center: [0, -5.75 mm]) }
  wafer = extrude(wafer_plan, 1.2 mm, down: true)
  color wafer "#8a5a33"
  sketch can_plan on xy(-3.2 mm) { can = circle(d: 17 mm) - rect(18 mm, 5 mm, center: [0, -8.6 mm]) }
  can = extrude(can_plan, 2.1 mm, down: true)
  sketch rear_plan on xy(-5.2 mm) { rear = circle(d: 17 mm) }
  rear = extrude(rear_plan, 4 mm, down: true)
  // Legs 1, 2 and 3
  // why: at full length, 16.5 mm from the shaft, the upper pot's legs almost reach the encoder below. Bent straight back works too
  sketch root_plan on xy(-3.1 mm) { roots = repeat(rect(3.6 mm, 4.6 mm), at: [[-5.1 mm, -9.6 mm], [0, -9.6 mm], [5.1 mm, -9.6 mm]]) }
  roots = extrude(root_plan, 0.5 mm, down: true)
  sketch leg_plan on xy(-3.5 mm) { legs = repeat(rect(1 mm, 2 mm), at: [[-5.1 mm, -11.5 mm], [0, -11.5 mm], [5.1 mm, -11.5 mm]]) }
  legs = extrude(leg_plan, 0.4 mm, down: true)
  // Tab that stops the body turning
  sketch tab_plan on xy(-1.9 mm) { tab = rect(1 mm, 2.8 mm, center: [-7.95 mm, 0]) }
  tab = extrude(tab_plan, 3.55 mm)
  // Threaded neck and ribbed shaft with a slot across its end
  sketch neck_plan on xy { neck = circle(d: 6.9 mm) }
  neck = extrude(neck_plan, 6.6 mm)
  sketch shaft_plan on xy { shaft = circle(d: 6 mm) - spin(circle(d: 0.8 mm, center: [3.1 mm, 0]), count: 18) }
  shaft = extrude(shaft_plan, 19.8 mm)
  sketch slot_plan on xy(19.8 mm) { slot_shape = rect(7 mm, 1 mm) }
  shaft_slot = cut(slot_plan, depth: 11 mm)
  // Nut, tightened against the plate
  sketch nut_plan on xy(web) { nut = ngon(6, across: 10 mm) }
  nut = extrude(nut_plan, 2 mm)

  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame knob = place(origin: [0, 0, plate_t + 1 mm], z: [0, 0, 1], x: [1, 0, 0])
}
'''
open('pot.part.txt','w').write(s)
def ed(fn,L):
    s=open(fn).read()
    for a,b in L:
        assert s.count(a)==1,(fn,a[:90],s.count(a)); s=s.replace(a,b)
    open(fn,'w').write(s)
ed('controls.part.txt',[
('rect(13.000 mm, 13.600 mm, center: [-48.700 mm, 34.200 mm]) + rect(12.900 mm, 13.600 mm, center: [-24.350 mm, 10.200 mm])','repeat(rect(16.2 mm, 13.6 mm), at: [[-48.685 mm, 35.55 mm], [-24.345 mm, 11.55 mm]])'),
('  // rough: tab distance from the pot shaft is a guess\n  param tab_r = 7.8 mm in 6..9 mm "Pot tab distance"\n','  // rough: from the supplier\'s drawing and a STEP file, not measured\n  param tab_r = 7.85 mm in 6..9 mm "Pot tab distance"\n'),
('    tabs = repeat(rect(1.4 mm, 2.8 mm, center: [-tab_r, 0]), at:','    // why: a tab on either side of the shaft fits\n    tabs = repeat(rect(1.6 mm, 3.1 mm, center: [-tab_r, 0]) + rect(1.6 mm, 3.1 mm, center: [tab_r, 0]), at:'),
('  tab_slots = cut(tab_plan, depth: 1.4 mm)','  // why: the pot\'s tab stands about 1.7 mm proud\n  tab_slots = cut(tab_plan, depth: 1.9 mm)')])
ed('lights.part.txt',[('param tab_r = 7.8 mm','param tab_r = 7.85 mm'),
('tab = rect(1.4 mm, 2.8 mm, center: [43.025 mm - tab_r, row_z])','tab = rect(1.6 mm, 3.1 mm, center: [43.025 mm - tab_r, row_z]) + rect(1.6 mm, 3.1 mm, center: [43.025 mm + tab_r, row_z])'),
('  tab_slot = cut(tab_plan, depth: 1.4 mm)','  tab_slot = cut(tab_plan, depth: 1.9 mm)')])
