import math,sys,os,re
P=sys.argv[1]
# 'full' as the second word gives the radio's real 13-unit panel, with its squelch switch. Without it: the small display panel, no switch
FULL='full' in sys.argv[2:]
SW=lambda t: t if FULL else ''
def w(n,t): open(os.path.join(P,n+'.txt'),'w').write(t)
c=lambda a:math.cos(math.radians(a)); s=lambda a:math.sin(math.radians(a))
# ---------- shared sizes
w('module.part','''partdown 3
// Every size that more than one part needs
part "Sizes" {
  material "PLA"
  // rough: wheel sizes scaled from a photo of the real radio, taking its plate as 146.05 wide
  param wheel_d = 45 mm in 40..50 mm "Number wheel diameter"
  param ring_t = 1.6 mm in 1.2..2.4 mm "Number wheel wall"
  param digit_h = 6.5 mm in 5..6.8 mm "Digit height"
  param digit_line = 0.9 mm in 0.6..1.2 mm "Digit line width"
  // why: two white lines deep, with as much black left behind them
  param digit_deep = 0.8 mm in 0.6..0.9 mm "Depth of the white numbers"
  param tooth = 1 mm in 0.9..1.05 mm "Gear module"
  param wheel_teeth: count = 40 in 40..60 "Teeth on a wheel"
  param pinion_teeth: count = 30 in 20..40 "Teeth on a motor gear"
  param gear_w = 2.2 mm in 2..3 mm "Wheel gear width"
  param axle_d = 10 mm in 9..11 mm "Axle"
  param run_play = 0.3 mm in 0.1..0.6 mm "Play between wheel and axle"
  param slip_play = 0.2 mm in 0.05..0.4 mm "Play where parts slide on"
  // The kit's M3 inserts, sold as M3 x 3 x 4 and M3 x 5 x 4. The hole and its 0.5 mm lead-in fitted on the printed motor seat, so leave them. rough: the outside is drawn at the widest it may be
  param insert_d = 4.6 mm in 4..5.4 mm "Insert's outside diameter"
  param insert_l = 5 mm in 3..6 mm "Length of the longer inserts"
  param insert_hole = 4 mm in 3.7..4.8 mm "Hole that an insert melts into"
  param led_d = 3 mm in 2.8..3.2 mm "LED diameter"
  // The light holder's slots take 1.4 to 1.8, since real 1/16 in sheet varies
  param strip_t = 1.6 mm in 1.4..1.8 mm "Light strip's sheet"
  // rough: the circuit board doesn't exist yet. Its connectors, not its chips, set this size
  // why: boards under 100 x 100 mm are much cheaper to have made, so these stop at 95
  param board_w = 66 mm in 60..95 mm "Circuit board's width"
  param board_h = 47 mm in 45..95 mm "Circuit board's height"
  param board_t = 1.6 mm in 0.8..2 mm "Circuit board's thickness"
  param board_hole_in = 3.5 mm in 3..4 mm "From the board's edges to its screw holes"
  param board_gap = 8 mm in 7..12 mm "Space behind the circuit board, where the cables come in"
  // rough: a common M2 heat-set insert. Measure yours
  param small_insert_d = 3.6 mm in 3..4 mm "M2 insert's outside diameter"
  param small_insert_l = 4 mm in 2.5..4 mm "M2 insert length"
  param small_insert_hole = 3.2 mm in 2.8..3.6 mm "Hole that an M2 insert melts into"
  param magnet_w = 5 mm in 4..5 mm "Magnet cube"
  param face_t = 1.5875 mm in 1..3 mm "Faceplate thickness"
  param diffuser_t = 3.175 mm in 2..5 mm "Diffuser thickness"
  param backplate_t = 3.175 mm in 2..5 mm "Backplate thickness"
  // rough: 45 in the photo of the real radio. One more leaves 2 mm of plastic between an outer knob's body and the insert beside it
  param knob_gap = 50 mm in 48..52 mm "Knob spacing"
  param knob_drop = 28.5 mm in 27..30 mm "Knobs below the numbers"
  // Solid end of a wheel, beside its gear
  let web_t = 1.6 mm
  // Magnet's outer face, from the axle. This leaves at least 1.5 mm of plastic outside it
  let magnet_out = wheel_d / 2 - 1.7 mm
  // Sensors' faces, from the axle
  let sensor_r = wheel_d / 2 + 0.8 mm
  let ring_in = wheel_d / 2 - ring_t
  let split = 5.8 mm
  // Housing's inner back wall. Its outer walls run on past it, as a rim round the circuit board
  let back = 111 mm
  let rim_wall = 2 mm
  let board_y = back + board_gap
  // The rim ends a little past the board, so that its edges and chips are hidden, but fingers still reach the plugs
  let rim = board_y + board_t + 3.4 mm
  let wall = 2.4 mm
  // The lip that lines up the housing's halves. It stands on the left half, inside a thinner edge of the right half
  param lip_h = 2 mm in 1.5..2.5 mm "Height of the housing's lip"
  param lip_play = 0.2 mm in 0.1..0.3 mm "Play beside the housing's lip"
  // The right half's thinner edge outside the lip
  let lip_skin = 0.9 mm
  // why: the lip must never touch the bottom, or the halves would stay apart
  let lip_deep = lip_h + 0.4 mm
  let half_w = 36.9 mm
  // Rails that hold the light holder to the housing: half their length, and the slots for them just behind the housing's front wall
  let rail_x = 30.3 mm
  let rail_slot_deep = 2 mm
  let rail_slot_top = 17.7 mm
  // why: narrower on this side, since a selector of the real panel sits right beside it
  let right_w = 34.4 mm
  // Housing's roof and floor, outside
  let house_top = 26 mm
  let house_low = -26.5 mm
  // The circuit board sits in the middle of the housing's back
  let board_z = (house_top + house_low) / 2
  let board_x = (right_w - half_w) / 2
  // The cables' one open way through the left wall. why: just big enough for all of them, with a third to spare
  let side_low = 4 mm
  let side_top = 14.8 mm
  // The knob cables' open way into the front end of the wire cover. It is open toward the housing, so the cables are laid in
  let knob_in_low = -15.5 mm
  let knob_in_top = -7.5 mm
  let knob_in_deep = 6 mm
  // Slots for cable ties: their width, and the clear height all along their curve. Ties up to 3.6 mm wide pass
  let tie_w = 4 mm
  let tie_gap = 2 mm
  // The width that all the cockpit's panels share
  param panel_w = 146.05 mm in 146..146.1 mm "Panel width"
  // From the motor's dimensioned drawing. The motor and all its seats follow these
  param motor_can = 28 mm in 27..30 mm "Motor body across"
  param motor_depth = 19 mm in 17..22 mm "Motor body depth"
  param motor_off = 8 mm in 7..9 mm "Shaft to body's middle"
  param motor_ears = 35 mm in 33..37 mm "Motor screw spacing"
  param motor_ear_w = 7 mm in 6..9 mm "Motor ear width"
  param motor_ear_t = 1 mm in 0.5..1.5 mm "Motor ear thickness"
  param motor_cap_w = 14.6 mm in 13..18 mm "Cable box width"
  param motor_cap_r = 17 mm in 15..20 mm "Cable box from body's middle"
  // rough: this and the lips are scaled from the drawing, give or take 0.3 mm
  param motor_cap_t = 17 mm in 14..19 mm "Cable box depth"
  param motor_lip_w = 16.6 mm in 15..20 mm "Across the box's side lips"
  param motor_lip_r = 13.6 mm in 12..16 mm "Side lips from body's middle"
  param seat_play = 0.3 mm in 0..1 mm "Gap round motor body"
  param cap_play = 1 mm in 0..2 mm "Gap beside cable box and lips"
  // why: Dzus rails take a panel in whole steps of 3/8 in. 9 leaves about the same open space above the display and below the knobs. 13 is the real radio's panel, counted on a picture of it
  param panel_units: count = '''+('13' if FULL else '9')+''' in 9..13 "Panel height in Dzus units"
  let pitch = 9.525 mm
  let panel_h = panel_units * pitch
  // Middle of the panel, above the middle of the numbers. At 9 units there's the same 11.3 mm above the top screws' washers as below the knobs, and at 13 the numbers sit where the real radio has them
  let panel_mid = -5.9 mm + (panel_units - 9) * 5.65 mm
  // Mounts, the same as in the panel plugin: half a step in from each side, and 1.5 steps from the top and the bottom
  let mount_x = panel_w / 2 - pitch / 2
  let mount_up = panel_mid + panel_h / 2 - 1.5 * pitch
  let mount_low = panel_mid - panel_h / 2 + 1.5 * pitch
  param mount_hole = 5.6 mm in 5.2..6 mm "Hole for an M5 mount screw"
  param mount_recess = 9.5 mm in 9..9.5 mm "Faceplate hole round an M5 head"
  // why: 5.4 mm further from the wheels than it could be, so that the lights fit in between, in the two layers behind the faceplate
  let face_back = -29 mm
  let diffuser_back = face_back + diffuser_t
  // Housing's front, against the backplate
  let front = diffuser_back + backplate_t
  // Inner side of the light strips' slots, above and below the middle of the numbers, and their outer side
  let strip_in = 8.2 mm
  let strip_out = 10.1 mm
  sketch token_plan on xy { outline = circle(d: 5 mm) }
  token = extrude(token_plan, 1 mm)
}
''')
# ---------- numbers: the same outlines are cut from the black wheel and kept as white plastic
def digits(cols):
    o=[]; n=0
    for x,ds in cols:
        for k,ch in enumerate(ds):
            kk=k if k<=10 else k-20
            o.append((n,-kk,f'    n{n} = text("{ch}", height: tall, stroke: s.digit_line, at: [{x} mm, {-kk} * step + low], align: center)\n')); n+=1
    return o
LET='''  let step = pi * s.wheel_d / 20
  let tall = s.digit_h - s.digit_line
  let low = -tall / 2
'''
def ink(name,title,width,cols,piece):
    D=digits(cols); w_=width-1
    # two halves of the ring that overlap only in the gaps between numbers
    halves=[('front',-5,4),('rear',5,14)]
    t=f'''partdown 3
// White numbers, printed together with the black wheel. They fill the hollows in it exactly
part "{title}" {{
  use s = part("module.part")
  material "PLA"
  made by print(walls: 4, infill: 100, layer: 0.2 mm, multicolor: true, piece: "{piece}")
  color "#f1efe6"
{LET}  sketch ring_plan on yz(-{width:.1f} mm) {{ ring = circle(d: s.wheel_d) }}
  ring = extrude(ring_plan, {w_:.1f} mm)
  // Numbers rise going down the wheel, as on the real radio
'''
    for h,a,b in halves:
        L=[(n,k if h=='front' else (k if k>=0 else k+20),x) for n,k,x in D]
        L=[(n,k,x) for n,k,x in L if a<=k<=b]
        t+=f'''  // Everything but the numbers goes, one half of the ring at a time
  sketch {h}_plan on xz {{
'''
        for n,k,x in L:
            t+=x.replace(re.search(r', (-?\d+) \* step',x)[0],f', {k} * step')
        t+=f'''    rest = rect({width+4:.1f} mm, {b-a+1.02:.2f} * step, center: [{-width/2:.2f} mm, {(a+b)/2} * step]) - '''+' - '.join(f'n{n}' for n,_,_ in L)+f'''
  }}
  {h} = cut({h}_plan, depth: s.digit_deep + 0.1 mm, wrap: ring.sides{'' if h=='front' else f'.near([{-width/2:.2f} mm, s.wheel_d / 2, 0])'})
'''
    t+='''  // Hollow, so that only the numbers stay
  sketch core_plan on yz { core = circle(d: s.wheel_d - 2 * s.digit_deep) }
  core = cut(core_plan)
  frame axle = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
}
'''
    w(name+'.part',t)
A=[str(v) for v in range(22,40)]; C=['%02d'%(5*k) for k in range(20)]
DIG={'tens':[(-15,[a[0] for a in A]),(-3.8,[a[1] for a in A])],'ones':[(-3.8,[str(k%10) for k in range(20)])],'khz':[(-15,[a[0] for a in C]),(-3.8,[a[1] for a in C])]}
ink('ink_tens','White numbers 22 to 39',18.9,DIG['tens'],'tens wheel')
ink('ink_ones','White numbers 0 to 9',7.7,DIG['ones'],'ones wheel')
ink('ink_khz','White numbers 00 to 95',18.9,DIG['khz'],'kHz wheel')
# ---------- wheel
BLK='[[12.799 mm, 7.283 mm], [18.314 mm, 12.799 mm], [12.799 mm, 18.314 mm], [7.283 mm, 12.799 mm]]'
PKT='[[12.905 mm, 9.228 mm], [16.546 mm, 12.869 mm], [12.869 mm, 16.546 mm], [9.228 mm, 12.905 mm]]'
def wheel(q,title,width,inner,piece): w(q+'_wheel.part','''partdown 3
// One piece: the number drum, its gear, its bearing and a hidden pocket for the magnet. Black, with hollows that the white numbers fill in the same print
// The three wheels differ only in their numbers, width and bearing length
part "'''+title+'''" {
  use s = part("module.part")
  material "PLA"
  made by print(walls: 4, infill: 100, layer: 0.2 mm, multicolor: true, piece: "'''+piece+'''")
  color "#1d1e20"
  param width = '''+width+''' mm in 7.5..25 mm "Drum width"
  param inner = '''+inner+''' mm in 3..14 mm "Bearing length inside the wheel"
  // Turns about X. x = 0 is where the drum meets its gear
  sketch gear_plan on yz { teeth = gear(s.wheel_teeth, module: s.tooth, backlash: 0.15 mm) }
  teeth = extrude(gear_plan, s.gear_w)
  sketch drum_plan on yz(-width) { drum = circle(d: s.wheel_d) }
  drum = extrude(drum_plan, width)
  // why: this edge hangs a little past the teeth when printed, and the slope makes that easy
  slope = chamfer(edges(drum.end, drum.sides), 1 mm)
  // Open end
  sketch hollow_plan on yz(-s.web_t) { hollow = circle(d: 2 * s.ring_in) }
  hollow = cut(hollow_plan, depth: width)
  // Long bearing, so that the wheel doesn't wobble
  sketch boss_plan on yz(-inner) { boss = circle(d: 12.8 mm) }
  boss = extrude(boss_plan, inner)
  // Pocket for the magnet, open toward the wheel's open end
  sketch block_plan on yz(-6.9 mm) { block = polygon('''+BLK+''') & circle(r: s.ring_in + 0.5 mm) }
  block = extrude(block_plan, 6 mm)
  sketch pocket_plan on yz(-1.7 mm) { pocket = polygon('''+PKT+''') }
  pocket = cut(pocket_plan, depth: 5.8 mm)
  sketch bore_plan on yz { bore = circle(d: s.axle_d + s.run_play) }
  bore = cut(bore_plan)
  // Hollows for the white numbers. They rise going down the wheel, as on the real radio
'''+LET+'''  sketch digits_plan on xz {
'''+''.join(x for _,_,x in digits(DIG[q]))+'''  }
  digits = cut(digits_plan, depth: s.digit_deep, wrap: drum.sides)
  frame axle = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  // Teeth down, open end up, so that nothing needs supports
  frame print_bed = place(teeth.end, at: [0, 0])
  frame magnet_seat = place(origin: [-4.25 mm, (s.magnet_out - s.magnet_w) * 0.70711, (s.magnet_out - s.magnet_w) * 0.70711], z: [0, 0.70711, 0.70711], x: [1, 0, 0])
}
''')
wheel('tens','Tens wheel, 22 to 39','18.9','11.25','tens wheel')
wheel('ones','Ones wheel, 0 to 9','7.7','4.05','ones wheel')
wheel('khz','kHz wheel, 00 to 95','18.9','11.25','kHz wheel')
if os.path.exists(os.path.join(P,'number_wheel.part.txt')): os.remove(os.path.join(P,'number_wheel.part.txt'))
# ---------- carrier
w('sensor_bar.part','''partdown 3
// Holds all three sensors just behind the wheels. Its ends sit in the two housing halves, like the axle's
part "Sensor bar" {
  use s = part("module.part")
  material "PETG"
  made by print(walls: 4, infill: 100, layer: 0.12 mm)
  or made by print, material "PLA"
  color "#33363a"
  // x runs along the axle, y points away from it
  let spots = [-13.85 mm, -2.65 mm, 24.15 mm]
  sketch bar_plan on yz(-34.3 mm) { bar = rect(4.3 mm, 6.6 mm, center: [s.sensor_r + 2.15 mm, 0]) }
  bar = extrude(bar_plan, 67 mm)
  // Wide groove for the wires and their solder joints, on the side away from the wheels. It runs out at the long plain end
  param groove_w = 4.6 mm in 3..5 mm "Wire groove width"
  sketch groove_plan on yz(28.5 mm) { groove = rect(3 mm, groove_w, center: [s.sensor_r + 3.9 mm, 0]) }
  groove = cut(groove_plan, depth: 65 mm)
  // Deeper wherever no sensor sits in front of it
  sketch deep_plan on yz(28.5 mm) { deep = rect(4 mm, groove_w, center: [s.sensor_r + 3.2 mm, 0]) }
  deep = cut(deep_plan, depth: 65 mm)
  // Thicker again behind each sensor, so that its seat has a floor
  sketch backs_plan on xz(-s.sensor_r - 1 mm) { backs = repeat(rect(4.9 mm, 6 mm), at: [[spots[0], 0], [spots[1], 0], [spots[2], 0]]) }
  backs = extrude(backs_plan, 1.4 mm, down: true)
  // Seats for the sensors, facing the wheels
  sketch seats_plan on xz(1 mm - s.sensor_r) { seats = repeat(rect(3.3 mm, 4.4 mm), at: [[spots[0], 0], [spots[1], 0], [spots[2], 0]]) }
  seats = cut(seats_plan, depth: 2.6 mm)
  // Their legs go through to the back, bent away from the wheels
  sketch legs_plan on xz(1 mm - s.sensor_r) { legs = repeat(rect(3 mm, 4.4 mm, center: [-2.9 mm, 0]), at: [[spots[0], 0], [spots[1], 0], [spots[2], 0]]) }
  legs = cut(legs_plan, depth: 8 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  // Groove down, sensor seats up
  frame print_bed = place(origin: [0, s.sensor_r + 4.3 mm, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame sensor_0 = place(origin: [-13.85 mm, s.sensor_r + 1.55 mm, 0], z: [0, -1, 0], x: [0, 0, 1])
  frame sensor_1 = place(origin: [-2.65 mm, s.sensor_r + 1.55 mm, 0], z: [0, -1, 0], x: [0, 0, 1])
  frame sensor_2 = place(origin: [24.15 mm, s.sensor_r + 1.55 mm, 0], z: [0, -1, 0], x: [0, 0, 1])
}
''')
w('axle.part','''partdown 3
// Fixed axle. The wheels turn on it, and its flat keeps it from turning
part "Axle" {
  use s = part("module.part")
  material "PLA"
  made by print(walls: 5, infill: 100, layer: 0.12 mm)
  or made by print, material "PETG"
  color "#b9bcc0"
  let long = 68.4 mm
  sketch round_plan on yz(-35.4 mm) {
    round_part = circle(d: s.axle_d)
    // Narrow flat to lie on the printer's bed
    flat_cut = rect(12 mm, 2 mm, center: [0, -s.axle_d / 2 - 0.4 mm])
    outline = round_part - flat_cut
  }
  axle = extrude(round_plan, long)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(axle.bottom, at: [0, 0])
}
''')
w('motor_gear.part','''partdown 3
part "Motor gear" {
  use s = part("module.part")
  material "PLA"
  made by print(walls: 4, infill: 60, layer: 0.12 mm)
  or made by print(process: "SLA"), material "Tough resin" (density: 1200 kg/m3)
  color "#c98a2b"
  param length = 7.6 mm in 6..12 mm "Length along the shaft"
  param shaft_d = 5 mm in 4.8..5.4 mm "Motor shaft"
  param shaft_flat = 3 mm in 2.8..3.4 mm "Across the shaft's flats"
  param play = 0.15 mm in 0..0.4 mm "Extra in the shaft hole"
  param relief_t = 0.01 mm in 0.01..3 mm "Round recess, for the ones motor only"
  let face_w = 1.6 mm
  // why: thin, so that it stays clear of the wheels on both sides. Teeth at the far end from the motor
  sketch gear_plan on xy(length - face_w) { teeth = gear(s.pinion_teeth, module: s.tooth, backlash: 0.15 mm) - spin(circle(d: 5.5 mm, center: [9 mm, 0]), count: 6) }
  teeth = extrude(gear_plan, face_w)
  sketch hub_plan on xy { hub = circle(d: 10 mm) }
  hub = extrude(hub_plan, length)
  sketch bore_plan on xy { bore = circle(d: shaft_d + play) & rect(8 mm, shaft_flat + play) }
  bore = cut(bore_plan)
  // why: lets the round part of the shaft in, where the gear sits right up against its motor
  sketch relief_plan on xy(length) { relief = circle(d: shaft_d + play + 0.1 mm) }
  relief = cut(relief_plan, depth: relief_t)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(teeth.end, at: [0, 0])
}
''')
src=os.path.join(P,'../../cad-32f5/project/')
for f in ['motor.part','motor_shaft.part','magnet.part']:
    w(f,open('gen-e67d/project_before_flat/'+f+'.txt').read())
M=open('gen-e67d/project_before_flat/motor.part.txt').read().replace('stepper, 5 V, with driver board','stepper, 12 V version')
for a,b in [('  // rough: typical 28BYJ-48 sizes, not measured from a real one\n','  use s = part("module.part")\n  // Its sizes are the motor settings in the shared settings file\n'),
 ('circle(d: 28 mm, center: [0, -8 mm])','circle(d: s.motor_can, center: [0, -s.motor_off])'),('can_plan, 19 mm','can_plan, s.motor_depth'),
 ('slot(from: [-17.5 mm, -8 mm], to: [17.5 mm, -8 mm], width: 7 mm)','slot(from: [-s.motor_ears / 2, -s.motor_off], to: [s.motor_ears / 2, -s.motor_off], width: s.motor_ear_w)'),
 ('at: [[-17.5 mm, -8 mm], [17.5 mm, -8 mm]]','at: [[-s.motor_ears / 2, -s.motor_off], [s.motor_ears / 2, -s.motor_off]]'),('ear_plan, 0.8 mm','ear_plan, s.motor_ear_t'),
 ('rect(14.6 mm, 11 mm, center: [0, -19.5 mm])','rect(s.motor_cap_w, s.motor_cap_r - 6 mm, center: [0, -s.motor_off - s.motor_cap_r / 2 - 3 mm])'),('cap_plan on xy(-2 mm)','cap_plan on xy'),('circle(d: 4.2 mm)','circle(d: 4 mm)'),
 ('  color cap.sides + cap.start + cap.end "#2f6db3"','  // Thin lips on both sides of the box, against the can\n  sketch lip_plan on xy(-3.5 mm) { lips = rect(s.motor_lip_w, 2.3 mm, center: [0, 1.15 mm - s.motor_off - s.motor_lip_r]) }\n  lips = extrude(lip_plan, s.motor_cap_t - 3.5 mm, down: true)\n  // The wires come out here, away from the can\n  sketch wire_slot_plan on xy(-1 mm) { wire_slot = rect(6.5 mm, 2 mm, center: [0, 1 mm - s.motor_off - s.motor_cap_r]) }\n  wire_slot = cut(wire_slot_plan, depth: 1.5 mm)\n  color cap.sides + cap.start + cap.end + lips.sides + lips.start + lips.end "#2f6db3"'),('cap_plan, 16.5 mm','cap_plan, s.motor_cap_t')]:
    assert M.count(a)==1,a; M=M.replace(a,b)
w('motor.part',M)
w('hall_sensor.part',open('gen-e67d/project_before_flat/hall_sensor.part.txt').read().replace('Linear hall sensor, 3-leg TO-92','A3144 on/off hall sensor, 3 legs'))
w('led.part','''partdown 3
part "Red LED" {
  use s = part("module.part")
  material "Epoxy" (density: 1200 kg/m3)
  bought
  // rough: usual 3 mm LED sizes
  designation "3 mm red LED, round and diffused"
  color "#d8352a"
  sketch flange_plan on xy { flange = circle(d: s.led_d + 0.8 mm) }
  flange = extrude(flange_plan, 1 mm)
  sketch body_plan on xy { body = circle(d: s.led_d) }
  body = extrude(body_plan, 5.3 mm)
  dome = fillet(edges(body.end, body.sides), 1.4 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('screw.part','''partdown 3
part "Screw" {
  material "304 stainless"
  bought
  param length = 10 mm in 5..40 mm "Length"
  designation "ISO 7380 M3 x {length:mm} button head"
  color "#4b4e52"
  // z = 0 is under the head, and the shank points along -Z
  sketch head_plan on xy { head = circle(d: 5.7 mm) }
  head = extrude(head_plan, 1.65 mm)
  crown = fillet(edges(head.end, head.sides), 1.2 mm)
  sketch shank_plan on xy { shank = circle(d: 3 mm) }
  shank = extrude(shank_plan, length, down: true)
  sketch hex_plan on head.top { hex = ngon(6, across: 2 mm) }
  hex = cut(hex_plan, depth: 1 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
hs=open(os.path.join(P,'hall_sensor.part.txt')).read()
for a,b in [('legs = repeat(rect(0.45 mm, 5 mm, center: [0, 3.9 mm])','legs = repeat(rect(0.45 mm, 1.8 mm, center: [0, 2.2 mm])'),('  color legs.sides','  // Bent back, away from the wheel\n  sketch bend_plan on xy(1 mm) { bends = repeat(rect(0.45 mm, 0.4 mm, center: [0, 2.9 mm]), at: [[-1.27 mm, 0], [0, 0], [1.27 mm, 0]]) }\n  bends = extrude(bend_plan, 1.9 mm, down: true)\n  color legs.sides')]:
    assert hs.count(a)==1; hs=hs.replace(a,b)
w('hall_sensor.part',hs)
# ---------- motors: all lie behind the wheels, on the wheels' own level
# a: 20-tooth idler, motor pointing +x with its gear turned round; b: direct, motor pointing -x; c: 40-tooth idler
mot={}
for n,ys,face,flip,g0,gz,ni,yi in [('a',55,-12.9,1,-1.3,-1,20,30),('b',35,5.6,-1,-4.0,1,0,0),('c',75,19.0,1,23.1,1,40,40)]:
    mot[n]=dict(face=face,flip=flip,g0=g0,gz=gz,ni=ni,yi=yi,sh=(ys,0),uu=(1,0),can=(ys+8,0),ears=[(ys+8,17.5),(ys+8,-17.5)])
CS=[(24.8,21),(94,21.1),(19,-21.4),(73,-21.4),(94,-21.4)]
# screws that hold the wire cover on the housing's left side
WS=[(43,18.5),(43,-18.5),(105,19.5),(105,-18.5)]
pt=lambda p:f'[{p[0]:.3f} mm, {p[1]:.3f} mm]'
pts=lambda l:'['+', '.join(pt(p) for p in l)+']'
TOP=26;BOT=-26.5  # same as house_top and house_low in the sizes
TZ=27.3  # squelch toggle's middle; the real one is 26.3 above the window's middle
def toggle_fill(x0,l): return f'''  // Thicker roof at the front, so that it can dip below the squelch switch
  sketch dip_fill_plan on yz({x0}) {{ dip_fill = polygon([[-21.65 mm, 15 mm], [-14 mm, 15 mm], [-3 mm, 22 mm], [-3 mm, 25 mm], [-21.65 mm, 25 mm]]) }}
  dip_fill = extrude(dip_fill_plan, {l})
'''
def toggle_dip(x0,l): return f'''  // Dip in the roof for the squelch switch's body, and a slope under its pins
  sketch dip_plan on yz({x0}) {{ dip = polygon([[s.front - 1 mm, 18.6 mm], [-20.8 mm, 18.6 mm], [-18.8 mm, 21.7 mm], [-12.1 mm, 21.7 mm], [-3.965 mm, 27 mm], [s.front - 1 mm, 27 mm]]) }}
  dip = cut(dip_plan, depth: {l})
'''
OUT_=f'[[s.front, {BOT} mm], [s.rim, {BOT} mm], [s.rim, {TOP} mm], [s.front, {TOP} mm]]'
# square at the front, so that it bears on the backplate right to its edges, which halves the pull on the front screws
OUT=f'polygon({OUT_}, corner: 4 mm) + rect(8 mm, {TOP-BOT} mm, center: [s.front + 4 mm, {(TOP+BOT)/2} mm])'
common=lambda sg:'''  sketch outline_plan on yz(%s) { outline = %s }
''' % ('-s.half_w' if sg<0 else 's.split',OUT)
# corners of the front that hold the faceplate's inserts, hollowed for the wheels
def corners(z0,x0,l): return f'''  // Solid front corners for the faceplate's inserts, hollowed out round the wheels
  sketch corner_plan on yz({x0}) {{ corners = (rect(13.4 mm, 10 mm, center: [-14.95 mm, 20 mm]) + rect(13.4 mm, 10 mm, center: [-14.95 mm, -20.5 mm])) & ({OUT}) }}
  corners = extrude(corner_plan, {l} mm)
'''
# ---------- the lip round the seam, on every stretch of wall that both halves share there.
# Left out: near the screw posts, the dip in the roof, the window, the room of the middle encoder, and the rounded corners at the back
LIP_ROOF=[(-2.2,20.2),(29.4,89.4),(98.6,None)]; LIP_FLOOR=[(-13.4,14.4),(23.6,68.4),(77.6,89.4),(98.6,None)]; LIP_END=119.4; LIP_FRONT=(-21.5,-15.2)
def lip(tongue):
    # e: how much longer each groove is than its stretch of lip. i: play on the inside, where the wall beside it is solid
    e='' if tongue else ' + 0.4 mm'; b='' if tongue else ' - 0.4 mm'; o='s.lip_skin'+(' + s.lip_play' if tongue else ''); i='' if tongue else ' + s.lip_play'
    box=lambda y0,z0,y1,z1: f'polygon([[{y0}, {z0}], [{y1}, {z0}], [{y1}, {z1}], [{y0}, {z1}]])'
    P_=[]
    for runs,edge,sg in ((LIP_ROOF,'s.house_top','-'),(LIP_FLOOR,'s.house_low','+')):
        q=lambda d: f'{edge} {sg} ({d})'
        for a,z in runs:
            P_.append(box(f'{a} mm{b}',q(o),f'{z} mm{e}' if z else 's.back - ('+o+')',q('s.wall'+i)))
            if z is None: P_.append(box('s.back - s.wall',q(o),f'{LIP_END} mm{e}',q('s.rim_wall'+i)))
    P_.append(box('s.back - s.wall'+(' - s.lip_play' if not tongue else ''),'s.house_low + s.wall - 0.5 mm','s.back - ('+o+')','s.house_top - s.wall + 0.5 mm'))
    z0,z1=LIP_FRONT if tongue else (LIP_FRONT[0]-1.5,LIP_FRONT[1]+1.2)
    P_.append(box(f's.front + {o}',f'{z0:g} mm','s.front + s.wall'+i,f'{z1:g} mm'))
    u=' + '.join(P_)
    if tongue: return f'''  // Lip that lines up the two halves as they close. It takes the inner part of the wall, so the outside stays flush
  sketch lip_plan on yz(s.split - 0.5 mm) {{ lip = {u} }}
  lip = extrude(lip_plan, s.lip_h + 0.1 mm)
  // Its tip is narrower, to find its way in
  sketch lip_tip_plan on yz(s.split + s.lip_h - 0.4 mm) {{ lip_tip = {u} }}
  lip_tip = extrude(lip_tip_plan, 0.4 mm, draft: 30 deg)
'''
    return f'''  // Step round the edge that the left half's lip goes into
  sketch lip_plan on yz(s.split + s.lip_deep) {{ lip_step = {u} }}
  lip_step = cut(lip_plan, depth: s.lip_deep + 1 mm)
'''
def epts(n):
    o=' + 0.4 mm' if n=='b' else ''; y=f"{mot[n]['sh'][0]} mm + s.motor_off"
    return f"[[{y}, s.motor_ears / 2{o}], [{y}, -(s.motor_ears / 2{o})]]"
def post(n,x1):
    y=mot[n]['can'][0]; d=9.6
    ys=mot[n]['sh'][0]; can=f' - circle(r: s.motor_can / 2 + s.seat_play, center: [{ys} mm + s.motor_off, 0])' if n!='b' else ''
    et=' - s.motor_ear_t' if n!='b' else ''; x1=mot[n]['face']
    return f'''  sketch posts_{n}_plan on yz(-s.half_w + 1 mm) {{ posts_{n} = repeat(circle(d: {d} mm), at: {epts(n)}){can} }}
  posts_{n} = extrude(posts_{n}_plan, {x1+35.9:.2f} mm{et})
  sketch ties_{n}_plan on yz(-s.half_w + 1 mm) {{ ties_{n} = rect({d+.4:.1f} mm, 7 mm, center: [{ys} mm + s.motor_off, 21.2 mm]) + rect({d+.4:.1f} mm, 7 mm, center: [{ys} mm + s.motor_off, -21.5 mm]) }}
  ties_{n} = extrude(ties_{n}_plan, {min(x1,5.6)+35.9:.2f} mm{et if n=='a' else ''})
'''
def pilots(n):
    m=mot[n]; f=f"{m['face']} mm"+('' if n=='b' else ' - s.motor_ear_t')
    return f'''  sketch pilots_{n}_plan on yz({f}) {{ pilots_{n} = repeat(circle(d: s.insert_hole), at: {epts(n)}) }}
  pilots_{n} = cut(pilots_{n}_plan, depth: {5.6 if n=='b' else 8.5} mm)
  sketch leads_{n}_plan on yz({f}) {{ leads_{n} = repeat(circle(d: s.insert_d + 0.1 mm), at: {epts(n)}) }}
  leads_{n} = cut(leads_{n}_plan, depth: 0.5 mm)
'''
def relief(x,z,u): return f'polygon([[{x+u*1.414:.3f} mm, {z-1.414:.3f} mm], [{x+u*2.35:.3f} mm, {z-.478:.3f} mm], [{x+u*2.35:.3f} mm, {z+.478:.3f} mm], [{x+u*1.414:.3f} mm, {z+1.414:.3f} mm]])'
def facecut(x1,x2): return f'''  // why: these holes lie flat in the print, so each has a small flat relief where its top would sag
  sketch face_plan on xz(-s.front) {{ face_holes = repeat(circle(d: s.insert_hole), at: [[{x1} mm, 22.2 mm], [{x2} mm, -22 mm]]) + {relief(x1,22.2,1 if x1<0 else -1)} + {relief(x2,-22,1 if x1<0 else -1)} }}
  face_holes = cut(face_plan, depth: 7.5 mm)
  sketch face_leads_plan on xz(-s.front) {{ face_leads = repeat(circle(d: s.insert_d + 0.1 mm), at: [[{x1} mm, 22.2 mm], [{x2} mm, -22 mm]]) }}
  face_leads = cut(face_leads_plan, depth: 0.5 mm)
'''
# ---------- cable tie slots: a round path in at one mouth, under a bridge, and out at the other
# (name, where across the tie, middle along it, bridge, arc centre's height above the face, solid thickness from the face inward)
TIES=[('s1','side',37.4,-10,1.6,4,4.8),('s2','side',56,2.5,1.5,4,4.4),('s3','side',76.8,-10,1.6,4,4.8),('s4','side',106,9.2,1.6,4,4.8),
      ('r1','roof',43,-4,1.6,5,8.3),('r2','roof',83,-4,1.6,5,8.3)]
TW,TG=4.0,2.0
def ties():
    HW,HT,HL,RF=36.9,26.0,-26.5,106.6
    o="""  // Anchors for cable ties. A tie goes in at one mouth, follows the round slot under a bridge, and comes out at the other. All are closed toward the inside, so no tie can reach a gear.
  // The roof's sit in the solid blocks beside the motors' posts, the side's in thicker spots of the wall
"""
    for n,k,a,m,*_,s_ in TIES:
        if k=='side': o+=f"""  sketch pad_{n}_plan on yz(-s.half_w + 1 mm) {{ pad_{n} = rect(7.2 mm, 12.4 mm, center: [{a} mm, {m} mm], corner: 1 mm) }}
  pad_{n} = extrude(pad_{n}_plan, {s_-1:.2f} mm)
"""
    for n,k,a,m,b,c,s_ in TIES:
        Ri,Ro=b+c,b+c+TG; L=2*Ro+2
        ao=(Ro*Ro-c*c)**.5; ai=(Ri*Ri-c*c)**.5
        # u: inward from the face; v: along the tie. P gives the sketch's two coordinates
        F={'side':-HW,'floor':HL,'roof':HT,'back':RF}[k]; sg=-1 if k=='roof' else 1
        P={'side':lambda u,v:(F+u,m+v),'floor':lambda u,v:(m+v,F+u),'roof':lambda u,v:(m+v,F-u),'back':lambda u,v:(F+u,m+v)}[k]
        pt_=lambda u,v:'[%.3f mm, %.3f mm]'%P(u,v)
        box_=lambda u0,u1,v0,v1:'polygon(['+', '.join(pt_(*q) for q in((u0,v0),(u1,v0),(u1,v1),(u0,v1)))+'])'
        pl=f'yz({a} mm + s.tie_w / 2)' if k=='back' else f'xz(s.tie_w / 2 - {a} mm)'
        o+=f"""  sketch tie_{n}_plan on {pl} {{ tie_{n} = circle(r: {Ro} mm, center: {pt_(-c,0)}) & {box_(-.6,Ro,-L/2,L/2)} - round(circle(r: {Ri} mm, center: {pt_(-c,0)}) & {box_(0,Ro,-L/2,L/2)}, 0.5 mm) }}
  tie_{n} = cut(tie_{n}_plan, depth: s.tie_w)
"""
        # wider mouths, so that the tip finds its way in
        q=ai-.6; w=ao+.3-q; z=(ao+.3+q)/2; W=TW+1; out_=k in('side','floor')
        if out_: w-=1; W-=1
        cs=[]
        for e in(1,-1):
            v=m+e*z
            cs.append({'side':f'rect({W} mm, {w:.3f} mm, center: [{a} mm, {v:.3f} mm])','floor':f'rect({w:.3f} mm, {W} mm, center: [{v:.3f} mm, {a} mm])','roof':f'rect({w:.3f} mm, {W} mm, center: [{v:.3f} mm, {a} mm])','back':f'rect({W} mm, {w:.3f} mm, center: [{a} mm, {v:.3f} mm])'}[k])
        # why: the side's and the floor's cuts run outward, so they start 0.5 mm inside and widen on the way
        mp,dp={'side':('yz(0.5 mm - s.half_w)','-45'),'floor':('xy(s.house_low + 0.5 mm)','-45'),'roof':('xy(s.house_top)','45'),'back':('xz(-106.6 mm)','45')}[k]
        o+=f"""  sketch mouth_{n}_plan on {mp} {{ mouth_{n} = {' + '.join(cs)} }}
  mouth_{n} = cut(mouth_{n}_plan, depth: 0.5 mm, draft: {dp} deg)
"""
    return o
BZ=[('hi','s.board_z + s.board_h / 2 - s.board_hole_in - 3.5 mm','s.house_top - 1 mm'),('lo','s.house_low + 1 mm','s.board_z + s.board_hole_in - s.board_h / 2 + 3.5 mm')]
def rim(sg):
    left=sg<0; pl='-s.half_w + 1 mm' if left else 's.split'; ln='s.half_w - 1 mm + s.split' if left else 's.right_w - 1 mm - s.split'
    hx='s.board_x + s.board_hole_in - s.board_w / 2' if left else 's.board_x + s.board_w / 2 - s.board_hole_in'
    pp='-s.half_w + 1 mm' if left else hx+' - 3.5 mm'; pln=f'{hx} + 3.5 mm + s.half_w - 1 mm' if left else f's.right_w - 1 mm - ({hx} - 3.5 mm)'
    return f'''  // The back wall, and behind it the open rim that the circuit board sits in
  sketch back_plan on yz({pl}) {{ back_wall = polygon([[s.back - s.wall, s.house_low + 1 mm], [s.back, s.house_low + 1 mm], [s.back, s.house_top - 1 mm], [s.back - s.wall, s.house_top - 1 mm]]) }}
  back_wall = extrude(back_plan, {ln})
  sketch rim_plan on yz({'s.split' if left else 's.right_w - s.rim_wall'}) {{ rim_room = polygon([[s.back, s.house_low + s.rim_wall], [s.rim + 1 mm, s.house_low + s.rim_wall], [s.rim + 1 mm, s.house_top - s.rim_wall], [s.back, s.house_top - s.rim_wall]]) }}
  rim_room = cut(rim_plan, depth: {'s.split + s.half_w - s.rim_wall' if left else 's.right_w - s.rim_wall - s.split + 1 mm'})
  // Posts for the board. Each grows from the side wall, so that it prints standing on the bed
  sketch board_posts_plan on yz({pp}) {{ board_posts = '''+' + '.join(f'polygon([[s.back - 1 mm, {a}], [s.board_y, {a}], [s.board_y, {b}], [s.back - 1 mm, {b}]])' for _,a,b in BZ)+f''' }}
  board_posts = extrude(board_posts_plan, {pln})
  sketch board_holes_plan on xz(s.small_insert_l + 2 mm - s.board_y) {{ board_holes = repeat(circle(d: s.small_insert_hole), at: [[{hx}, s.board_z + s.board_h / 2 - s.board_hole_in], [{hx}, s.board_z + s.board_hole_in - s.board_h / 2]]) }}
  board_holes = cut(board_holes_plan, depth: s.small_insert_l + 3 mm)
'''
w('left_half.part','''partdown 3
// why: all three motors, the axle and every wire sit in this half, so that everything can be put in before the other half closes
part "Housing, left half" {
  use s = part("module.part")
  let ear = s.motor_ears / 2
  // why: a little outside the ear's middle, for more plastic beside the turning gear
  let ear_b = s.motor_ears / 2 + 0.4 mm
  let off = s.motor_off
  let ear_t = s.motor_ear_t
  // why: PETG, since these motors run warm and PLA would soften
  material "PETG"
  made by print(walls: 4, infill: 25, layer: 0.2 mm)
  or made by print(process: "SLS"), material "PA12"
  color "#76857c"
'''+common(-1)+'''  shell_body = extrude(outline_plan, s.half_w + s.split)
  hollow = shell(open: shell_body.end, wall: s.wall)
'''+corners(0,'-s.half_w + 1 mm',28.0)+f'''  // The front's upper corner leans back here, to leave room for a knob of the radio beside it
  sketch lean_fill_plan on xz(-s.front - 0.5 mm) {{ lean_fill = polygon([[-s.half_w + 1 mm, 15 mm], [-34 mm, 15 mm], [-25.5 mm, 23.5 mm], [-25.5 mm, 25 mm], [-s.half_w + 1 mm, 25 mm]]) }}
  lean_fill = extrude(lean_fill_plan, 32.6 mm, down: true)
'''+toggle_fill('-s.half_w + 1 mm','s.half_w - 1 mm + s.split')+f'''  sketch wheels_plan on yz(s.split) {{ wheels = circle(r: 23.2 mm) }}
  wheel_room = cut(wheels_plan, depth: 35.4 mm)
  // Round seat for the first motor's body, open where its cable comes out
  sketch seat_a_plan on yz(-s.half_w + 1 mm) {{ seat_a = move(circle(r: s.motor_can / 2 + s.seat_play + 1.8 mm) - circle(r: s.motor_can / 2 + s.seat_play) - rect(20 mm, max(s.motor_lip_w, s.motor_cap_w) + 2 * s.cap_play, center: [18 mm, 0]) - rect(11.2 mm, 20 mm, center: [11.5 mm, 10 mm]), by: [55 mm + s.motor_off, 0]) }}
  seat_a = extrude(seat_a_plan, 23 mm - s.motor_ear_t)
  // Posts for the motors' screws. Each is one with the housing's wall beside it, so that it can't bend
'''+post('a',-13.7)+post('b',5.6)+post('c',18.2)+f'''  // Room for the ones motor's gear, which turns past its own posts. Open upward, so that the motor drops in with its gear on
  sketch gear_room_plan on xy {{ gear_room = rect(4.6 mm, 16.4 mm, center: [3.7 mm, 43.2 mm]) }}
  gear_room = cut(gear_room_plan, axis: x, at: 35 mm)
  // Pin that the tens idler turns on
  sketch idler_post_plan on yz(-s.half_w + 1 mm) {{ idler_post = circle(d: 12.6 mm, center: [30 mm, 0]) }}
  idler_post = extrude(idler_post_plan, 19.4 mm)
  sketch idler_pin_plan on yz(-17 mm) {{ idler_pin = circle(d: 7.8 mm, center: [30 mm, 0]) }}
  idler_pin = extrude(idler_pin_plan, 7 mm)
  sketch idler_hole_plan on yz(-10 mm) {{ idler_hole = circle(d: s.insert_hole, center: [30 mm, 0]) }}
  idler_hole = cut(idler_hole_plan, depth: 8.5 mm)
  // Socket for the end of the axle
  sketch socket_plan on yz(-s.half_w + 1 mm) {{ socket = circle(d: 17 mm) }}
  // Reaches into the first wheel, and stops it sliding this way
  socket = extrude(socket_plan, 14.95 mm)
  // Bosses for the screws that close the housing
  sketch bosses_plan on yz(-s.half_w + 1 mm) {{ bosses = repeat(circle(d: 8.6 mm), at: {pts(CS)}) & ({OUT}) }}
  bosses = extrude(bosses_plan, s.half_w - 1 mm + s.split)
  // Thick blocks round the back two inserts of the wire cover
  sketch anchor_plan on yz(-s.half_w + 1 mm) {{ anchors = (rect(9.5 mm, 10.5 mm, center: [105.25 mm, 19.75 mm]) + rect(9.5 mm, 12.5 mm, center: [105.25 mm, -20.25 mm])) & ({OUT}) }}
  anchors = extrude(anchor_plan, 10 mm)
'''+rim(-1)+f''''''+pilots('a')+pilots('b')+pilots('c')+f'''  sketch case_plan on yz(s.split) {{ case_holes = repeat(circle(d: s.insert_hole), at: {pts(CS)}) }}
  // Holes go deeper than the inserts, so that no screw touches the bottom
  case_holes = cut(case_plan, depth: 7.5 mm)
  sketch case_leads_plan on yz(s.split) {{ case_leads = repeat(circle(d: s.insert_d + 0.1 mm), at: {pts(CS)}) }}
  case_leads = cut(case_leads_plan, depth: 0.5 mm)
  // Flat on one side, like the axle, so that the axle can't turn
  sketch axle_plan on yz(-15.5 mm) {{ axle_hole = circle(d: s.axle_d + s.slip_play) - rect(12 mm, 2 mm, center: [0, -s.axle_d / 2 - 0.55 mm]) }}
  axle_hole = cut(axle_plan, depth: 20 mm)
  // Socket for the sensor bar's end, with room for its wires beside it
  sketch bar_socket_plan on yz(-s.half_w + 1 mm) {{ bar_socket = polygon([[18.738 mm, 11.526 mm], [25.032 mm, 17.819 mm], [17.819 mm, 25.032 mm], [11.526 mm, 18.738 mm]]) & rect(40 mm, 48 mm, center: [20 mm, 0]) }}
  bar_socket = extrude(bar_socket_plan, 6.1 mm)
  sketch bar_hole_plan on yz(-28 mm) {{ bar_hole = polygon([[18.809 mm, 13.930 mm], [22.062 mm, 17.183 mm], [17.183 mm, 22.062 mm], [13.930 mm, 18.809 mm]]) + polygon([[19.304 mm, 16.051 mm], [22.203 mm, 18.950 mm], [18.950 mm, 22.203 mm], [16.051 mm, 19.304 mm]]) }}
  bar_hole = cut(bar_hole_plan, depth: 6.5 mm)
  // Closed tunnel that leads the lights' wires from the front, past the first wheel, to the opening in the wall
  sketch tunnel_plan on yz(-s.half_w + 1 mm) {{ tunnel = rect(41.5 mm, 1.2 mm, center: [-0.25 mm, -9.6 mm]) + rect(41.5 mm, 1.2 mm, center: [-0.25 mm, -14.8 mm]) }}
  tunnel = extrude(tunnel_plan, 4.8 mm)
  sketch tunnel_roof_plan on yz(-32 mm) {{ tunnel_roof = rect(41.5 mm, 6.4 mm, center: [-0.25 mm, -12.2 mm]) }}
  tunnel_roof = extrude(tunnel_roof_plan, 1.2 mm)
  sketch light_way_plan on xz(-s.front) {{ light_way = rect(2.2 mm, 4 mm, center: [-33.3 mm, -12.2 mm]) }}
  light_way = cut(light_way_plan, depth: 5 mm)
  // Wall between the ones motor's cable and the turning gear beside it. The cable drops in from the open side
  sketch guard_plan on yz(-s.half_w + 1 mm) {{ guard = stroke([[67.9 mm, 25 mm], [67.9 mm, 15 mm], [75 mm, 10.6 mm], [79 mm, 10.6 mm], [81 mm, 14 mm]], width: 1.6 mm) - circle(r: s.motor_can / 2 + s.seat_play, center: [55 mm + s.motor_off, 0]) }}
  guard = extrude(guard_plan, 34.6 mm)
  // Window for the numbers
  sketch window_plan on xz(-s.front) {{ window = rect(61.8 mm, 30 mm) }}
  window = cut(window_plan, depth: 4 mm)
  // Slots just behind the front wall, above and below the window. The light holder's two rails slide in here, and closing the halves traps them
  sketch rail_plan on yz(s.split) {{ rail_slots = polygon([[s.front + s.wall, 14 mm], [s.front + s.wall, s.rail_slot_top], [s.front + s.wall + s.rail_slot_deep, s.rail_slot_top], [s.front + s.wall + s.rail_slot_deep, 14 mm]]) + polygon([[s.front + s.wall, -14 mm], [s.front + s.wall, -s.rail_slot_top], [s.front + s.wall + s.rail_slot_deep, -s.rail_slot_top], [s.front + s.wall + s.rail_slot_deep, -14 mm]]) }}
  rail_slots = cut(rail_plan, depth: s.split + s.rail_x + 0.3 mm)
'''+toggle_dip('s.split','s.split + 10 mm')+facecut(-24,-32.6)+f'''  // Openings in the side for the wires: the sensors', the lights', the ones motor's, and the two other motors'. Plugs fit through the last two
  sketch side_ways_plan on yz(-s.half_w) {{ side_ways = rect(5.6 mm, 5.6 mm, center: [19.1 mm, 19.1 mm], corner: 1.5 mm) + rect(6 mm, 5 mm, center: [26.5 mm, -12.2 mm], corner: 1.5 mm) + rect(8.6 mm, 10 mm, center: [73.3 mm, 17.6 mm], corner: 1.5 mm) + rect(17 mm, 13 mm, center: [89.5 mm, 0], corner: 2 mm) }}
  side_ways = cut(side_ways_plan, both: true, depth: 7 mm)
  // Rounded, so that they can't cut the wires
  soft_ways = fillet(edges(side_ways, shell_body.start), 0.8 mm)
  sketch flare_plan on yz(s.wall - s.half_w) {{ flare = rect(7.4 mm, 6.4 mm, center: [26.5 mm, -12.2 mm], corner: 2.2 mm) + rect(10 mm, 11.4 mm, center: [73.3 mm, 17.6 mm], corner: 2.2 mm) + rect(18.4 mm, 14.4 mm, center: [89.5 mm, 0], corner: 2.7 mm) }}
  flare = cut(flare_plan, depth: 0.7 mm, draft: 45 deg)
'''+ties()+f'''  // Way into the rim for all the cables.
  // why: open to the back, so that finished cables are laid in with their plugs on. The circuit board and the wire cover close them
  sketch side_in_plan on yz(-s.half_w) {{ side_in = rect(s.rim - s.back + 4 mm, s.side_top - s.side_low, center: [(s.back + s.rim) / 2 + 2 mm, (s.side_top + s.side_low) / 2], corner: 1.5 mm) }}
  side_in = cut(side_in_plan, both: true, depth: 7 mm)
  soft_side_in = fillet(edges(side_in, shell_body.start), 0.6 mm)
  // Inserts for the wire cover, melted in from outside
  sketch cover_plan on yz(-s.half_w + 8 mm) {{ cover_holes = repeat(circle(d: s.insert_hole), at: {pts(WS)}) }}
  cover_holes = cut(cover_plan, depth: 9 mm)
  // why: one narrower layer, so that the holes' ends print as short bridges
  sketch cover_ends_plan on yz(-s.half_w + 8.2 mm) {{ cover_ends = '''+' + '.join(f'(circle(d: s.insert_hole, center: {pt(w_)}) & rect(5 mm, 2.2 mm, center: {pt(w_)}))' for w_ in WS)+f''' }}
  cover_ends = cut(cover_ends_plan, depth: 0.3 mm)
  // Room for a knob beside the front's upper corner
  sketch lean_plan on xz(-s.front + 1 mm) {{ lean = polygon([[-s.half_w - 1 mm, 19.4 mm], [-34.6 mm, 19.4 mm], [-26.5 mm, 27.5 mm], [-s.half_w - 1 mm, 27.5 mm]]) }}
  lean = cut(lean_plan, depth: 31.5 mm)
  // Room for the body and pins of the middle encoder
  sketch encoder_plan on xy(-22 mm) {{ rooms = rect(12.8 mm, 8.4 mm, center: [0, s.front + 3.45 mm]) }}
  encoder_rooms = cut(encoder_plan, depth: 20 mm)
'''+lip(True)+f'''  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(shell_body.start, at: [0, 0])
}}
''')
w('right_half.part','''partdown 3
part "Housing, right half" {
  use s = part("module.part")
  material "PETG"
  made by print(walls: 4, infill: 25, layer: 0.2 mm)
  or made by print(process: "SLS"), material "PA12"
  color "#76857c"
'''+common(1)+f'''  shell_body = extrude(outline_plan, s.right_w - s.split)
  hollow = shell(open: shell_body.start, wall: s.wall)
'''+corners(0,'13.5 mm',19.9)+toggle_fill('s.split','s.right_w - 1 mm - s.split')+f'''  sketch wheels_plan on yz(31.3 mm) {{ wheels = circle(r: 23.2 mm) }}
  wheel_room = cut(wheels_plan, depth: 30 mm)
  sketch socket_plan on yz(30.8 mm) {{ socket = circle(d: 17 mm) }}
  // Its end also keeps the last wheel in place
  socket = extrude(socket_plan, 2.6 mm)
  // Pin that the kHz idler turns on
  sketch idler_pin_plan on yz(28.8 mm) {{ idler_pin = circle(d: 8 mm, center: [40 mm, 0]) }}
  idler_pin = extrude(idler_pin_plan, 5.2 mm)
  sketch idler_hole_plan on yz(33.3 mm) {{ idler_hole = circle(d: s.insert_hole, center: [40 mm, 0]) }}
  idler_hole = cut(idler_hole_plan, depth: 6 mm)
  sketch idler_lead_plan on yz(29.3 mm) {{ idler_lead = circle(d: s.insert_d + 0.1 mm, center: [40 mm, 0]) }}
  idler_lead = cut(idler_lead_plan, depth: 1 mm)
  // Hollow in the wall for the idler's hub, round its pin
  sketch hub_room_plan on yz(32.7 mm) {{ hub_room = circle(d: 15.4 mm, center: [40 mm, 0]) - circle(d: 8 mm, center: [40 mm, 0]) }}
  hub_room = cut(hub_room_plan, depth: 2 mm)
  sketch bosses_plan on yz(s.split) {{ bosses = repeat(circle(d: 8.6 mm), at: {pts(CS)}) & ({OUT}) }}
  bosses = extrude(bosses_plan, s.right_w - s.split - 1 mm)
'''+rim(1)+f'''  // Screw heads go deep into these holes, so that short screws reach the other half
  sketch case_plan on yz {{ case_holes = repeat(circle(d: 3.4 mm), at: {pts(CS)}) }}
  case_holes = cut(case_plan)
  sketch heads_plan on yz(s.right_w + 1 mm) {{ head_holes = repeat(circle(d: 6.6 mm), at: {pts(CS)}) }}
  head_holes = cut(heads_plan, depth: s.right_w - s.split - 5.2 mm)
  // why: two shallow steps, so that the screw seats print as short bridges, not in the air
  sketch bridge_a_plan on yz(s.split + 6.2 mm) {{ bridge_a = repeat(rect(7 mm, 3.4 mm), at: {pts(CS)}) & repeat(circle(d: 6.6 mm), at: {pts(CS)}) }}
  bridge_a = cut(bridge_a_plan, depth: 0.2 mm)
  sketch bridge_b_plan on yz(s.split + 6 mm) {{ bridge_b = repeat(rect(3.4 mm, 3.4 mm), at: {pts(CS)}) }}
  bridge_b = cut(bridge_b_plan, depth: 0.2 mm)
  sketch axle_plan on yz(33.2 mm) {{ axle_hole = circle(d: s.axle_d + s.slip_play) }}
  axle_hole = cut(axle_plan, depth: 20 mm)
  // Socket for the sensor bar's other end
  sketch bar_socket_plan on yz(31.3 mm) {{ bar_socket = polygon([[18.738 mm, 11.526 mm], [24.324 mm, 17.112 mm], [17.112 mm, 24.324 mm], [11.526 mm, 18.738 mm]]) & rect(40 mm, 48 mm, center: [20 mm, 0]) }}
  bar_socket = extrude(bar_socket_plan, 2.1 mm)
  sketch bar_hole_plan on yz(33 mm) {{ bar_hole = polygon([[18.809 mm, 13.930 mm], [22.062 mm, 17.183 mm], [17.183 mm, 22.062 mm], [13.930 mm, 18.809 mm]]) }}
  bar_hole = cut(bar_hole_plan, depth: 3 mm)
  sketch window_plan on xz(-s.front) {{ window = rect(61.8 mm, 30 mm) }}
  window = cut(window_plan, depth: 4 mm)
  // Slots just behind the front wall, above and below the window. The light holder's two rails slide in here, and closing the halves traps them
  sketch rail_plan on yz(s.rail_x + 0.3 mm) {{ rail_slots = polygon([[s.front + s.wall, 14 mm], [s.front + s.wall, s.rail_slot_top], [s.front + s.wall + s.rail_slot_deep, s.rail_slot_top], [s.front + s.wall + s.rail_slot_deep, 14 mm]]) + polygon([[s.front + s.wall, -14 mm], [s.front + s.wall, -s.rail_slot_top], [s.front + s.wall + s.rail_slot_deep, -s.rail_slot_top], [s.front + s.wall + s.rail_slot_deep, -14 mm]]) }}
  rail_slots = cut(rail_plan, depth: 30 mm)
'''+toggle_dip('10 mm','10 mm')+facecut(24,30)+'''  // Air holes beside the last motor
  sketch vents_plan on yz(s.right_w) { vents = repeat(slot(from: [86 mm, 0], to: [98 mm, 0], width: 3 mm), at: [[0, -10 mm], [0, -4 mm], [0, 2 mm], [0, 8 mm]]) }
  vents = cut(vents_plan, depth: 5 mm)
  // Room for the body and pins of the middle encoder
  sketch encoder_plan on xy(-22 mm) { rooms = rect(12.8 mm, 8.4 mm, center: [0, s.front + 3.45 mm]) }
  encoder_rooms = cut(encoder_plan, depth: 20 mm)
'''+lip(False)+'''  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(shell_body.end, at: [0, 0])
}
''')
CO='[[13 mm, s.house_top], [s.rim, s.house_top], [s.rim, s.house_low], [13 mm, s.house_low]]'
w('wire_cover.part','''partdown 3
// why: a part of its own, so that the wires are laid in from the side with their plugs on, away from everything that turns
part "Wire cover" {
  use s = part("module.part")
  material "PETG"
  made by print(walls: 4, infill: 25, layer: 0.2 mm)
  or made by print(process: "SLS"), material "PA12"
  color "#76857c"
  param deep = 9.1 mm in 8..10 mm "Cover depth"
  let skin = 1.6 mm
  // Starts behind the selector switches of the real panel, and ends level with the housing's rim. It is closed at the back
  sketch outer_plan on yz(-s.half_w - deep) { outer = polygon('''+CO+''', corner: 4 mm) }
  outer = extrude(outer_plan, deep)
  sketch inner_plan on yz(-s.half_w) { inner = polygon([[14.6 mm, 23 mm], [s.rim - skin, 23 mm], [s.rim - skin, -23 mm], [14.6 mm, -23 mm]], corner: 2.5 mm) }
  inner = cut(inner_plan, depth: deep - skin)
  // Open notch in the front end, where the knobs' three cables come in from behind the panel
  sketch knob_way_plan on yz(-s.half_w) { knob_way = polygon([[10 mm, s.knob_in_low], [17 mm, s.knob_in_low], [17 mm, s.knob_in_top], [10 mm, s.knob_in_top]]) }
  knob_way = cut(knob_way_plan, depth: s.knob_in_deep)
  sketch pillars_plan on yz(-s.half_w - deep + 1 mm) { pillars = repeat(circle(d: 8 mm), at: '''+pts(WS)+''') }
  pillars = extrude(pillars_plan, deep - 1 mm)
  sketch holes_plan on yz { holes = repeat(circle(d: 3.4 mm), at: '''+pts(WS)+''') }
  holes = cut(holes_plan)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(outer.start, at: [0, 0])
}
''')
def idler(name,title,why,teeth,body): w(name+'.part',f'''partdown 3
// why: {why}
part "{title}" {{
  use s = part("module.part")
  material "PLA"
  made by print(walls: 4, infill: 100, layer: 0.12 mm)
  or made by print(process: "SLA"), material "Tough resin" (density: 1200 kg/m3)
  color "#d9a441"
  // why: fixed, since the shafts' places and the wheel's speed depend on it
  let teeth_n = {teeth}
  let face_w = 1.6 mm
  // z = 0 is the toothed face, which prints on the bed
  sketch gear_plan on xy {{ teeth = gear(teeth_n, module: s.tooth, backlash: 0.15 mm) }}
  teeth = extrude(gear_plan, face_w)
{body}  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(teeth.start, at: [0, 0])
}}
''')
idler('tens_idler','Tens idler gear','reaches the tens motor, which has no room beside the wheels','20'and 20,'''  sketch hub_plan on xy { hub = circle(d: 12.6 mm) }
  hub = extrude(hub_plan, 9 mm)
  sketch bore_plan on xy { bore = circle(d: 8.1 mm) }
  bore = cut(bore_plan)
  // Hollow for the washer and the screw's head
  sketch head_plan on xy { head_room = circle(d: 9.8 mm) }
  head_room = cut(head_plan, both: true, depth: 5.8 mm)
''')
idler('khz_idler','kHz idler gear','reaches the kHz motor, which sits furthest back',40,'''  sketch hub_plan on xy { hub = circle(d: 14 mm) }
  hub = extrude(hub_plan, 3.5 mm)
  sketch bore_plan on xy { bore = circle(d: 8.2 mm) }
  bore = cut(bore_plan)
''')
w('face_washer.part','''partdown 3
// why: spreads the front screws' pull, since acrylic cracks where a small head presses on it
part "Front washer" {
  material "304 stainless"
  bought
  designation "ISO 7089 M3 x 7 washer, black"
  color "#2b2c2f"
  sketch plan on xy { washer = circle(d: 7 mm) - circle(d: 3.2 mm) }
  washer = extrude(plan, 0.5 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('washer.part','''partdown 3
part "Wide washer" {
  material "304 stainless"
  bought
  designation "ISO 7093 M3 x 9 washer"
  color "#a9adb1"
  sketch plan on xy { washer = circle(d: 9 mm) - circle(d: 3.2 mm) }
  washer = extrude(plan, 0.8 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')

LAY='rect(s.panel_w, s.panel_h, center: [0, s.panel_mid])'
MP='[[-s.mount_x, s.mount_up], [s.mount_x, s.mount_up], [-s.mount_x, s.mount_low], [s.mount_x, s.mount_low]]'
SCR='[[-24 mm, 22.2 mm], [24 mm, 22.2 mm], [-32.6 mm, -22 mm], [30 mm, -22 mm]]'
KN='''  let knobs = [[-s.knob_gap, -s.knob_drop], [0, -s.knob_drop], [s.knob_gap, -s.knob_drop]]
'''
END='''  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
'''
w('faceplate.part','''partdown 3
'''+("// The radio's front at its full size. Its legends and its other knobs' holes aren't drawn yet" if FULL else '// A small front for the display alone. Set to 13 units, it is as tall as the real radio')+'''
part "Faceplate" {
  use s = part("module.part")
  material "Acrylic"
  made by laser
  color "#1b1c1e"
  param nut_room = 12.6 mm in 12..15 mm "Hole that clears an encoder's nut"
'''+KN+'''  // why: centered on the numbers, so they sit even in the opening from straight ahead. From above, whole numbers show up to about 20 degrees. The black light holder behind it hides everything else
  sketch plan on xz(-s.face_back) {
    plate = '''+LAY+'''
    windows = rect(62.8 mm, 12.5 mm, center: [0, 0], corner: 0.8 mm)
    nuts = repeat(circle(d: nut_room), at: knobs)
    screws = repeat(circle(d: 3.4 mm), at: '''+SCR+''')
'''+SW('''    // Clears the squelch switch's nut and washer. Kept small at the bottom, so that no red light shows there
    switch_room = circle(d: 18.6 mm, center: [0, 27.3 mm]) - rect(20 mm, 2 mm, center: [0, 17.2 mm]) + rect(4 mm, 3.4 mm, center: [-8.1 mm, 27.3 mm])
''')+'''    // The M5 heads pass through this layer, and bear on the white one
    mounts = repeat(circle(d: s.mount_recess), at: '''+MP+''')
    outline = plate - windows - nuts - screws - mounts'''+SW(' - switch_room')+'''
  }
  plate = extrude(plan, s.face_t)
'''+END)
w('diffuser.part','''partdown 3
part "Diffuser" {
  use s = part("module.part")
  material "Acrylic"
  made by laser
  color "#eeeeea"
  // Test holes of 7.0, 7.2 and 7.4 mm first, as the best size isn't known yet
  param bush_hole = 7.2 mm in 7..7.6 mm "Hole for an encoder's thread"
  // rough: measure where your encoder's key sits
  param key_at = 6.5 mm in 5.5..7 mm "From an encoder's shaft to its key"
'''+KN+'''  sketch plan on xz(-s.diffuser_back) {
    plate = '''+LAY+'''
    // The black light holder fills this opening, and keeps the red light out of its cut edges
    opening = rect(68.2 mm, 36.4 mm, center: [-1.1 mm, 0])
    bushes = repeat(circle(d: bush_hole) + rect(1.2 mm, 2.6 mm, center: [key_at, 0]), at: knobs)
    screws = repeat(circle(d: 3.4 mm), at: '''+SCR+''')
'''+SW('''    // Squelch switch: its thread, and the small hole that stops it turning
    switch_hole = circle(d: 12 mm, center: [0, 27.3 mm]) + circle(d: 3.2 mm, center: [-9.5 mm, 27.3 mm])
''')+'''    mounts = repeat(circle(d: s.mount_hole), at: '''+MP+''')
    outline = plate - opening - bushes - screws - mounts'''+SW(' - switch_hole')+'''
  }
  plate = extrude(plan, s.diffuser_t)
  // The encoders' bodies seat on the back of this layer, and their nuts on its front
'''+SW('''  // The squelch switch's rear nut bears on this layer's back, and its keyed washer and front nut on its front
  frame switch_nut = place(origin: [0, s.diffuser_back + 2.5 mm, 27.3 mm], z: [0, -1, 0], x: [1, 0, 0])
  frame switch_front = place(origin: [0, s.face_back, 27.3 mm], z: [0, -1, 0], x: [1, 0, 0])
  frame switch_front_nut = place(origin: [0, s.face_back - 0.8 mm, 27.3 mm], z: [0, -1, 0], x: [1, 0, 0])
''')+'''  frame encoder_0 = place(origin: [-s.knob_gap, s.diffuser_back, -s.knob_drop], z: [0, -1, 0], x: [1, 0, 0])
  frame encoder_1 = place(origin: [0, s.diffuser_back, -s.knob_drop], z: [0, -1, 0], x: [1, 0, 0])
  frame encoder_2 = place(origin: [s.knob_gap, s.diffuser_back, -s.knob_drop], z: [0, -1, 0], x: [1, 0, 0])
  frame nut_0 = place(origin: [-s.knob_gap, s.face_back - 0.5 mm, -s.knob_drop], z: [0, -1, 0], x: [1, 0, 0])
  frame nut_1 = place(origin: [0, s.face_back - 0.5 mm, -s.knob_drop], z: [0, -1, 0], x: [1, 0, 0])
  frame nut_2 = place(origin: [s.knob_gap, s.face_back - 0.5 mm, -s.knob_drop], z: [0, -1, 0], x: [1, 0, 0])
  frame knob_0 = place(origin: [-s.knob_gap, s.face_back - 2.4 mm, -s.knob_drop], z: [0, -1, 0], x: [1, 0, 0])
  frame knob_1 = place(origin: [0, s.face_back - 2.4 mm, -s.knob_drop], z: [0, -1, 0], x: [1, 0, 0])
  frame knob_2 = place(origin: [s.knob_gap, s.face_back - 2.4 mm, -s.knob_drop], z: [0, -1, 0], x: [1, 0, 0])
  frame front_0 = place(origin: [-s.knob_gap, s.face_back, -s.knob_drop], z: [0, -1, 0], x: [1, 0, 0])
  frame front_1 = place(origin: [0, s.face_back, -s.knob_drop], z: [0, -1, 0], x: [1, 0, 0])
  frame front_2 = place(origin: [s.knob_gap, s.face_back, -s.knob_drop], z: [0, -1, 0], x: [1, 0, 0])
'''+END)
w('backplate.part','''partdown 3
part "Backplate" {
  use s = part("module.part")
  material "Acrylic"
  made by laser
  color "#232427"
  param body_hole = 12.6 mm in 12..14 mm "Hole for an encoder's body"
'''+KN+'''  sketch plan on xz(-s.front) {
    plate = '''+LAY+'''
    // A little larger than the diffuser's, since the light holder's step sits in it
    opening = rect(69 mm, 37.4 mm, center: [-1.1 mm, 0])
    bodies = repeat(rect(body_hole, body_hole), at: knobs)
    screws = repeat(circle(d: 3.4 mm), at: '''+SCR+''')
'''+SW('''    // Room for the squelch switch's rear nut, whose flat side it holds. It joins the opening, since the strip between them would be too thin
    switch_room = rect(17.2 mm, 17 mm, center: [0, 26.1 mm])
''')+'''    mounts = repeat(circle(d: s.mount_hole), at: '''+MP+''')
    outline = plate - opening - bodies - screws - mounts'''+SW(' - switch_room')+'''
  }
  plate = extrude(plan, s.backplate_t)
'''+END)
# ---------- the same three layers as one printed piece, for a trial without the laser cutter. It takes the layers' own sizes, and adds the room that printed holes need
def lay_of(n,k):
    s_=open(os.path.join(P,n+'.part.txt')).read(); import re as r_
    m=r_.search(r'^    '+k+r' = (.*)$',s_,r_.M); return m.group(1)
def grow(e,d):
    # a rect or circle from a layer's plan, made larger by d across
    import re as r_
    if e.startswith('rect('): return r_.sub(r'^rect\(([\d.]+) mm, ([\d.]+) mm',lambda q:f'rect({float(q[1])+d:g} mm, {float(q[2])+d:g} mm',e)
    raise SystemExit('cannot grow '+e)
if not FULL:
    w('print_panel.part','''partdown 3
// why: a stand-in for the three laser-cut layers, to try the fit before cutting acrylic. It lies on its front, so nothing needs supports
part "Front panel, one printed piece" {
  use s = part("module.part")
  use face = part("faceplate.part")
  use mid = part("diffuser.part")
  use rear = part("backplate.part")
  material "PLA"
  made by print(walls: 4, infill: 25, layer: 0.2 mm, supports: false)
  color "#1b1c1e"
  // why: printed holes come out a little small, so each is wider than its laser-cut one
  param hole_play = 0.2 mm in 0..0.4 mm "Extra width of printed holes"
  // Layer height, since the bridges below are one layer each
  let step = 0.2 mm
  let bush = mid.bush_hole + hole_play
  let nut = face.nut_room + 2 * hole_play
  let body = rear.body_hole + 1.5 * hole_play
  let screw_hole = 3.4 mm + hole_play
  let mount = s.mount_hole + hole_play
  let recess = s.mount_recess + 2 * hole_play
'''+KN+'''  let mounts_at = '''+MP+'''
  let screws_at = '''+SCR+'''
  sketch face_plan on xz(-s.face_back) {
    plate = '''+LAY+'''
    windows = '''+lay_of('faceplate','windows')+'''
    nuts = repeat(circle(d: nut), at: knobs)
    screws = repeat(circle(d: screw_hole), at: screws_at)
    // why: open to the panel's side edges, as only 0.01 mm would be left there
    heads = repeat(circle(d: recess), at: mounts_at) + repeat(rect(12 mm, recess), at: [[-s.mount_x - 6 mm, s.mount_up], [s.mount_x + 6 mm, s.mount_up], [-s.mount_x - 6 mm, s.mount_low], [s.mount_x + 6 mm, s.mount_low]])
    outline = plate - windows - nuts - screws - heads
  }
  face_layer = extrude(face_plan, s.face_t)
  sketch mid_plan on xz(-s.diffuser_back) {
    plate = '''+LAY+'''
    opening = '''+grow(lay_of('diffuser','opening'),0.3)+'''
    bushes = repeat(circle(d: bush), at: knobs)
    screws = repeat(circle(d: screw_hole), at: screws_at)
    mounts = repeat(circle(d: mount), at: mounts_at)
    outline = plate - opening - bushes - screws - mounts
  }
  mid_layer = extrude(mid_plan, s.diffuser_t)
  sketch rear_plan on xz(-s.front) {
    plate = '''+LAY+'''
    opening = '''+grow(lay_of('backplate','opening'),0.3)+'''
    bodies = repeat(rect(body, body), at: knobs)
    screws = repeat(circle(d: screw_hole), at: screws_at)
    mounts = repeat(circle(d: mount), at: mounts_at)
    outline = plate - opening - bodies - screws - mounts
  }
  rear_layer = extrude(rear_plan, s.backplate_t)
  // Pockets for the encoders' keys, open to the back. why: long, as the key's place isn't measured yet, and closed in front so that the bridges below them hold
  let key_deep = 2.75 mm
  sketch key_plan on xz(key_deep - s.diffuser_back) { keys = repeat(rect(2.8 mm, 2.8 mm, center: [6.2 mm, 0]), at: knobs) }
  keys = cut(key_plan, depth: key_deep)
  // Two narrower layers in front of each small hole. why: the first bridges straight across beside the hole, and the second rests on it, so the holes print in the air without supports
  sketch first_plan on xz(-s.face_back) { first = repeat(circle(d: nut) & rect(bush, 20 mm), at: knobs) + repeat(rect(mount, recess), at: mounts_at) }
  first = cut(first_plan, depth: step)
  sketch second_plan on xz(-s.face_back) { second = repeat(rect(bush, bush), at: knobs) + repeat(rect(mount, mount), at: mounts_at) }
  second = cut(second_plan, depth: 2 * step)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(face_layer.end, at: [0, 0])
}
''')
    w('print_strip.part','''partdown 3
// why: a printed stand-in for a light strip. Thin where the light passes, and as thick as the sheet at the ends that sit in the slots
part "Light strip, printed" {
  use s = part("module.part")
  material "PLA"
  made by print(walls: 2, infill: 100, layer: 0.2 mm, supports: false)
  color "#f3f3ee"
  param long = 62.4 mm in 61..63 mm "Strip length"
  param wide = 4 mm in 3.5..4.3 mm "Strip width"
  param thin = 0.6 mm in 0.4..1.6 mm "Thickness where light passes"
  sketch plan on xy { strip = rect(long, wide) }
  strip = extrude(plan, thin)
  sketch ends_plan on xy { ends = repeat(rect(1.1 mm, wide), at: [[0.55 mm - long / 2, 0], [long / 2 - 0.55 mm, 0]]) }
  ends = extrude(ends_plan, s.strip_t)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(strip.start, at: [0, 0])
}
''')
else:
    for n_ in ('print_panel','print_strip'):
        q_=os.path.join(P,n_+'.part.txt')
        if os.path.exists(q_): os.remove(q_)
def rail(title,why,flange,ends,bed): return '''partdown 3
'''+why+'''
part "'''+title+'''" {
  use s = part("module.part")
  material "PLA"
  made by print(walls: 4, infill: 100, layer: 0.2 mm, supports: false)
  or made by print, material "PETG"
  color "#1b1c1e"
  // Its dovetail slides into the light holder, its neck passes through the window beside the edge, and its wide side sits behind the housing's front wall
  sketch rail_plan on yz('''+ends[1]+''') { rail = polygon(['''+flange+''', [-23.15 mm, 14.8 mm], [-23.95 mm, 15.6 mm], [-24.15 mm, 15.6 mm], [-24.15 mm, 12.1 mm], [-23.95 mm, 12.1 mm], [-23.15 mm, 12.9 mm], [-20.1 mm, 12.9 mm]]) - circle(r: 23.3 mm) }
  rail = extrude(rail_plan, '''+ends[0]+''', down: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [0, '''+bed+''', 14 mm], z: [0, '''+('1' if flange.startswith('[-18.5') else '-1')+''', 0], x: [1, 0, 0])
}
'''
w('rail.part',rail('Light holder rail','// why: holds the light holder to the housing by itself, so that it stays when the panel is off. Two of these, one above the window and one below',
  '[-18.5 mm, 12.9 mm], [-18.5 mm, 17.4 mm], [-20.1 mm, 17.4 mm], [-20.1 mm, 14.8 mm]',('2 * s.rail_x','s.rail_x'),'-18.5 mm'))
w('hood.part','''partdown 3
// why: black, so that only the numbers show. It holds two rows of LEDs above and below the numbers, hidden behind the faceplate
part "Light holder" {
  use s = part("module.part")
  material "PLA"
  made by print(walls: 3, infill: 100, layer: 0.2 mm)
  or made by print, material "PETG"
  color "#1b1c1e"
  let deep = s.face_back + 0.05 mm
  let rear = s.front - 0.05 mm
  // Middle of the LEDs, just behind the faceplate
  let led_y = s.face_back + 2.1 mm
  let row_x = [-24.6 mm, -13.4 mm, -2.2 mm, 13.4 mm, 24.6 mm]
  // Step that the backplate's opening holds, and the housing presses forward
  sketch step_plan on xz(-rear) { step = rect(68.6 mm, 37 mm, center: [-1.1 mm, 0]) }
  step = extrude(step_plan, s.backplate_t - 0.05 mm)
  sketch nose_plan on xz(-s.diffuser_back) { nose = rect(67.8 mm, 36 mm, center: [-1.1 mm, 0]) }
  nose = extrude(nose_plan, s.diffuser_back - deep)
  // Open space that the light crosses. The thin wall behind it hides the gears and the wheels' edges
  sketch room_plan on xz(-deep) { room = rect(63.2 mm, 2 * s.strip_out) }
  room = cut(room_plan, depth: -23.4 mm - deep)
  // Shelves at both ends that hold the light strips. The strips slide in from the front, with the faceplate off
  sketch shelf_plan on xz(23.35 mm) { shelves = repeat(rect(1.8 mm, 1 mm), at: [[-31 mm, s.strip_in - 0.5 mm], [31 mm, s.strip_in - 0.5 mm], [-31 mm, 0.5 mm - s.strip_in], [31 mm, 0.5 mm - s.strip_in]]) }
  shelves = extrude(shelf_plan, 5.45 mm)
  // Stops behind the strips
  sketch stop_plan on xz(23.35 mm) { stops = repeat(rect(1.8 mm, 2.6 mm), at: [[-31 mm, 8.9 mm], [31 mm, 8.9 mm], [-31 mm, -8.9 mm], [31 mm, -8.9 mm]]) }
  stops = extrude(stop_plan, 1.15 mm)
  // Five windows, one for each digit, with bars between them as on the real radio. Each shows one number at a time
  // why: 7.6 mm just hides the numbers above and below. Lower would shade the tops and bottoms of the numbers from the lights, and so would a thicker edge
  sketch window_plan on xz(23.5 mm) { windows = repeat(rect(7.3 mm, 8.4 mm), at: [[-24.6 mm, 0], [-13.4 mm, 0], [-2.2 mm, 0], [13.4 mm, 0], [24.6 mm, 0]]) }
  windows = cut(window_plan, depth: 0.6 mm)
  // Wider still at the front, so that light from the far tips of flat-topped LEDs gets past too
  sketch flare_plan on xz(23.5 mm) { flares = repeat(rect(7.3 mm, 11.6 mm), at: [[-24.6 mm, 0], [-13.4 mm, 0], [-2.2 mm, 0], [13.4 mm, 0], [24.6 mm, 0]]) }
  flares = cut(flare_plan, depth: 0.4 mm)
  // The rear edge, one printed layer thick, is what frames each number
  sketch lip_plan on xz(23.5 mm) { lips = repeat(rect(7.3 mm, 7.6 mm), at: [[-24.6 mm, 0], [-13.4 mm, 0], [-2.2 mm, 0], [13.4 mm, 0], [24.6 mm, 0]]) }
  lips = cut(lip_plan, depth: 2 mm)
  sketch wheels_plan on yz(31.2 mm) { wheels = circle(d: s.wheel_d + 0.9 mm) }
  wheel_room = cut(wheels_plan, depth: 62.4 mm)
  // Flat patch between the wheels, from the back to the front of the thin wall, with a hole that the white point fills. why: printed as one piece in two colors, so nothing has to be glued
  sketch patch_plan on xz(23.4 mm) { patch = rect(4.5 mm, 6.5 mm, center: [5.6 mm, -0.5 mm]) }
  patch = extrude(patch_plan, rear + 23.4 mm, down: true)
  sketch point_plan on xz(23.4 mm) { point = circle(d: 1.8 mm, center: [5.6 mm, -2.35 mm]) }
  point = cut(point_plan, depth: 2 mm)
  // Slots that the LEDs drop into from the front, seated on their rims. Round and flat-topped 3 mm LEDs both fit
  sketch slots_plan on xy(-9 mm) { slots = repeat(circle(d: s.led_d + 0.3 mm) + rect(s.led_d + 0.3 mm, 4 mm, center: [0, -2 mm]), at: [[row_x[0], led_y], [row_x[1], led_y], [row_x[2], led_y], [row_x[3], led_y], [row_x[4], led_y]]) }
  low_slots = cut(slots_plan, depth: 6.6 mm)
  sketch high_slots_plan on xy(15.6 mm) { high = repeat(circle(d: s.led_d + 0.3 mm) + rect(s.led_d + 0.3 mm, 4 mm, center: [0, -2 mm]), at: [[row_x[0], led_y], [row_x[1], led_y], [row_x[2], led_y], [row_x[3], led_y], [row_x[4], led_y]]) }
  high_slots = cut(high_slots_plan, depth: 6.6 mm)
  sketch rims_plan on xz(-deep) { rims = repeat(rect(4.2 mm, 1.3 mm), at: [[-24.6 mm, 15.30 mm], [-13.4 mm, 15.30 mm], [-2.2 mm, 15.30 mm], [13.4 mm, 15.30 mm], [24.6 mm, 15.30 mm], [-24.6 mm, -15.30 mm], [-13.4 mm, -15.30 mm], [-2.2 mm, -15.30 mm], [13.4 mm, -15.30 mm], [24.6 mm, -15.30 mm]]) }
  rims = cut(rims_plan, depth: led_y + 2.1 mm - deep)
  // Trench for the legs and wires, along both rows and down the left side
  sketch trench_plan on xz(-deep) { trench = rect(61.5 mm, 1.4 mm, center: [-3.45 mm, 16.4 mm]) + rect(61.5 mm, 1.4 mm, center: [-3.45 mm, -16.4 mm]) + rect(1.8 mm, 34.2 mm, center: [-33.3 mm, 0]) }
  trench = cut(trench_plan, depth: 3 mm)
  // Way out for the wires, into the housing
  sketch way_plan on xz(-deep) { way_out = rect(1.8 mm, 3.6 mm, center: [-33.3 mm, -12.2 mm]) }
  way_out = cut(way_plan)
  // Grooves for the two rails that hold this part to the housing. why: open at opposite ends, so that with both rails in the housing's slots it can't slide either way
  sketch high_groove_plan on yz(40 mm) { high_groove = polygon([[-22 mm, 12.7 mm], [-23.1 mm, 12.7 mm], [-23.9 mm, 11.9 mm], [-24.35 mm, 11.9 mm], [-24.35 mm, 15.8 mm], [-23.9 mm, 15.8 mm], [-23.1 mm, 15 mm], [-22 mm, 15 mm]]) }
  high_groove = cut(high_groove_plan, depth: 40 mm + s.rail_x + 0.2 mm)
  sketch low_groove_plan on yz(s.rail_x + 0.2 mm) { low_groove = polygon([[-22 mm, -12.7 mm], [-23.1 mm, -12.7 mm], [-23.9 mm, -11.9 mm], [-24.35 mm, -11.9 mm], [-24.35 mm, -15.8 mm], [-23.9 mm, -15.8 mm], [-23.1 mm, -15 mm], [-22 mm, -15 mm]]) }
  low_groove = cut(low_groove_plan, depth: 40 mm + s.rail_x + 0.2 mm)
  // Arrow that points up. why: this part also fits upside down, and then the windows miss the wheels
  sketch arrow_plan on xz(-deep) { arrow = polygon([[5.6 mm, 14.3 mm], [3.7 mm, 12.4 mm], [4.9 mm, 12.4 mm], [4.9 mm, 10.9 mm], [6.3 mm, 10.9 mm], [6.3 mm, 12.4 mm], [7.5 mm, 12.4 mm]]) }
  arrow = cut(arrow_plan, depth: 0.4 mm)
  // Back down, so that nothing needs supports
  frame print_bed = place(step.start, at: [0, 0])
'''+END)
w('strip.part','''partdown 3
// why: loose, so that sheets can be swapped and compared, or left out
part "Light strip" {
  use s = part("module.part")
  material "Acrylic"
  made by laser
  color "#f3f3ee"
  param long = 62.6 mm in 61..63 mm "Strip length"
  param wide = 4.2 mm in 3.5..4.3 mm "Strip width"
  // Notches at the end tell the sheets apart. They sit past the last number, over the shelf
  param marks: count = 1 in 1..4 "Notches"
  sketch plan on xy { strip = rect(long, wide) - repeat(rect(0.8 mm, 0.45 mm), at: [[long / 2 - 0.3 mm, -1.35 mm], [long / 2 - 0.3 mm, -0.45 mm + max(0, 2 - marks) * 10 mm], [long / 2 - 0.3 mm, 0.45 mm + max(0, 3 - marks) * 10 mm], [long / 2 - 0.3 mm, 1.35 mm + max(0, 4 - marks) * 10 mm]]) }
  strip = extrude(plan, s.strip_t)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('encoder.part','''partdown 3
part "Rotary encoder" {
  // rough: usual EC11 sizes, not measured from a real one
  material "360 brass"
  mass 6 g
  bought
  designation "EC11 rotary encoder, M7 x 0.75 thread, 20 mm splined shaft"
  color "#b8bcc0"
  // z = 0 is the front of the body, against the panel
  sketch body_plan on xy { body = rect(12 mm, 12 mm, corner: 0.5 mm) }
  body = extrude(body_plan, 6.5 mm, down: true)
  sketch thread_plan on xy { neck = circle(d: 6.8 mm) - circle(d: 6.2 mm) }
  neck = extrude(thread_plan, 7 mm)
  // Pins at the sides, so that they stay clear of the wheels above
  sketch pin_plan on xy(-6 mm) { pins = repeat(rect(0.5 mm, 1 mm), at: [[-5.5 mm, -2.5 mm], [-5.5 mm, 0], [-5.5 mm, 2.5 mm], [5.5 mm, -2.5 mm], [5.5 mm, 2.5 mm]]) }
  pins = extrude(pin_plan, 4 mm, down: true)
  color pins.sides + pins.end "#d9b65c"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('encoder_shaft.part','''partdown 3
part "Encoder shaft" {
  material "360 brass"
  bought
  designation ""
  color "#d0d3d6"
  sketch plan on xy(0.1 mm) { shaft = circle(d: 6 mm) }
  shaft = extrude(plan, 19.9 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('encoder_washer.part','''partdown 3
part "Encoder washer" {
  material "304 stainless"
  bought
  designation ""
  color "#a9adb1"
  sketch plan on xy { washer = circle(d: 11 mm) - circle(d: 7.2 mm) }
  washer = extrude(plan, 0.5 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('encoder_nut.part','''partdown 3
part "Encoder nut" {
  material "360 brass"
  bought
  designation ""
  color "#c2c5c8"
  sketch plan on xy { nut = ngon(6, across: 10 mm) - circle(d: 7 mm) }
  nut = extrude(plan, 2 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('toggle.part','''partdown 3
part "Squelch switch" {
  // Sizes from the maker's catalog drawing, not measured from a real one
  material "304 stainless"
  mass 12 g
  bought
  designation "DAIER MTS-102-L1 toggle switch, ON-ON, 3 pins, M12 x 0.75 thread"
  color "#b4b8bc"
  // z = 0 is the front of the body
  sketch body_plan on xy { body = rect(12.8 mm, 7.9 mm, corner: 0.4 mm) }
  body = extrude(body_plan, 9.5 mm, down: true)
  color body.sides + body.end "#b3262a"
  sketch thread_plan on xy { neck = circle(d: 11.8 mm) }
  neck = extrude(thread_plan, 11.5 mm)
  sketch pin_plan on xy(-9.5 mm) { pins = repeat(rect(0.8 mm, 2 mm), at: [[-4.7 mm, 0], [0, 0], [4.7 mm, 0]]) }
  pins = extrude(pin_plan, 4 mm, down: true)
  color pins.sides + pins.end "#d9b65c"
  // Drawn to the left, which is OFF
  lever = tube(along: [[-1 mm, 0, 10.5 mm], [-4.7 mm, 0, 28 mm]], d: 5.4 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('toggle_nut.part','''partdown 3
part "Squelch switch's nut" {
  material "304 stainless"
  bought
  designation ""
  color "#a9adb1"
  sketch plan on xy { nut = ngon(6, across: 14 mm) - circle(d: 12 mm) }
  nut = extrude(plan, 2.5 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('toggle_washer.part','''partdown 3
part "Squelch switch's keyed washer" {
  material "304 stainless"
  bought
  designation ""
  color "#8f9498"
  sketch plan on xy { washer = circle(d: 18 mm) - circle(d: 12.2 mm) + rect(1.4 mm, 2.4 mm, center: [-8.9 mm, 0]) }
  washer = extrude(plan, 0.8 mm)
  // Its bent tab goes into the white layer's small hole
  sketch tab_plan on xy(0.4 mm) { tab = rect(0.8 mm, 2.4 mm, center: [-9.2 mm, 0]) }
  tab = extrude(tab_plan, 2.4 mm, down: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('toggle_wires.part','''partdown 3
// Stand-in for the squelch switch's two wires, laid along the way that they should take
part "Squelch switch's wires" {
  material "PVC" (density: 1400 kg/m3)
  bought
  designation "Two thin wires, about 40 cm"
  color "#8a3f3a"
  common_wire = tube(along: [[0, -9.7 mm, 27.3 mm], [0, -5 mm, 27.3 mm], [-1.8 mm, 8 mm, 26.8 mm], [-1.8 mm, 111 mm, 26.8 mm]], d: 1.3 mm, bend: 1.5 mm)
  on_wire = tube(along: [[-4.7 mm, -9.7 mm, 27.3 mm], [-4.7 mm, -5 mm, 27.3 mm], [-3.2 mm, 8 mm, 26.8 mm], [-3.2 mm, 111 mm, 26.8 mm]], d: 1.3 mm, bend: 1.5 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('insert.part','''partdown 3
part "Heat-set insert" {
  use s = part("module.part")
  material "360 brass"
  bought
  param length = 5 mm in 3..6 mm "Length"
  designation "M3 brass heat-set insert, {length:mm} long, for a 4 mm hole"
  color "#c9a24a"
  // z = 0 is the end that sits flush with the plastic
  sketch plan on xy { ring = circle(d: s.insert_d) - circle(d: 3 mm) }
  ring = extrude(plan, length, down: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('spacer.part','''partdown 3
// why: separate, so that each wheel prints flat on its teeth without supports
part "Axle spacer" {
  use s = part("module.part")
  material "PLA"
  made by print(walls: 4, infill: 100, layer: 0.1 mm)
  or made by print, material "PETG"
  color "#26282b"
  param length = 4.85 mm in 1..15 mm "Length"
  sketch plan on yz { tube = circle(d: 12.8 mm) - circle(d: s.axle_d + s.run_play) }
  tube = extrude(plan, length)
  frame axle = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  frame print_bed = place(tube.start, at: [0, 0])
}
''')
w('knob.part','''partdown 3
part "Knob" {
  material "PLA"
  made by print(walls: 4, infill: 40, layer: 0.12 mm)
  or made by print, material "PETG"
  color "#2a2c2f"
  // A plain round 6.0 mm hole gripped a splined 6 mm shaft best in a test print
  param bore_d = 6 mm in 5.8..6.4 mm "Shaft hole"
  param knob_d = 18 mm in 14..22 mm "Knob diameter"
  // z = 0 is the side toward the panel
  sketch plan on xy { body = round(circle(d: knob_d) - spin(circle(d: 3.4 mm, center: [knob_d / 2 + 0.6 mm, 0]), count: 14), 0.5 mm) }
  body = extrude(plan, 16.5 mm)
  crown = chamfer(edges(body.top, body.sides), 0.8 mm)
  // Hollow that hides the encoder's nut
  sketch nut_plan on body.bottom { nut_room = circle(d: 12.4 mm) }
  nut_room = cut(nut_plan, depth: 2.4 mm)
  sketch bore_plan on xy(15 mm) { bore = circle(d: bore_d) }
  bore = cut(bore_plan, depth: 16 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(body.top, at: [0, 0])
}
''')
if os.path.exists(os.path.join(P,'dot.part.txt')): os.remove(os.path.join(P,'dot.part.txt'))
w('ink_dot.part','''partdown 3
// why: its bottom is level with the numbers' bottom edges. The decimal point is printed in white together with the black light holder, and fills the hole there
part "Decimal point" {
  use s = part("module.part")
  material "PLA"
  made by print(walls: 3, infill: 100, layer: 0.2 mm)
  color "#f1efe6"
  sketch plan on xz(23.4 mm) { point = circle(d: 1.8 mm, center: [5.6 mm, -2.35 mm]) }
  point = extrude(plan, 23.4 mm + s.front - 0.05 mm, down: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(point.start, at: [0, 0])
}
''')
w('magnet.part','''partdown 3
part "Magnet" {
  use s = part("module.part")
  material "Neodymium magnet" (density: 7500 kg/m3)
  bought
  // rough: its south pole must face the numbers
  designation "Neodymium cube magnet, 5 x 5 x 5 mm"
  color "#c7cacd"
  sketch plan on xy { cube = rect(s.magnet_w, s.magnet_w) }
  cube = extrude(plan, s.magnet_w)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
# ---------- assembly
f=[];j=[]
def fr(n,o,z,x): f.append(f'  frame {n} = place(origin: [{o[0]:.4f} mm, {o[1]:.4f} mm, {o[2]:.4f} mm], z: [{z[0]:.6f}, {z[1]:.6f}, {z[2]:.6f}], x: [{x[0]:.6f}, {x[1]:.6f}, {x[2]:.6f}])')
def efr(nn,n,k,x): f.append(f"  frame {nn} = place(origin: [{x}, {mot[n]['sh'][0]} mm + left_half.off, {'-' if k else ''}left_half.ear{('_b' if n=='b' else '')}], z: [1, 0, 0], x: [0, 1, 0])")
fr('home',(0,0,0),(0,0,1),(1,0,0))
for p in ['left_half','right_half','wire_cover','axle','faceplate','diffuser','backplate','hood','ink_dot']: j.append(f'  joint {p}_on = fixed(home, {p}.seat, same_way: true)')
fr('rail_low_place',(0,0,0),(0,0,-1),(-1,0,0))
j+=['  joint rail_high_on = fixed(home, rails[0].seat, same_way: true)','  joint rail_low_on = fixed(rail_low_place, rails[1].seat, same_way: true)']
gx={'a':-9.6,'b':1.6,'c':28.4}; nm={'a':'tens','b':'ones','c':'khz'}; at={'a':-90,'b':-36,'c':-108}
hub={'a':'tens_wheel','b':'ones_wheel','c':'khz_wheel'}
pin={'a':'motor_gears[0]','b':'ones_motor_gear','c':'motor_gears[1]'}
for i,n in enumerate('abc'):
    m=mot[n]; q=nm[n]
    fr(f'{q}_place',(gx[n],0,0),(1,0,0),(0,1,0))
    j.append(f'  joint {q} = revolute({q}_place, {hub[n]}.axle, limit: -360..360 deg, at: {at[n]} deg, same_way: true)')
    j.append(f'  joint {q}_ink = fixed({hub[n]}.axle, ink_{q}.axle, same_way: true)')
    j.append(f'  joint {q}_magnet = fixed({hub[n]}.magnet_seat, magnets[{i}].seat, same_way: true)')
    j.append(f'  joint {q}_sensor = fixed(sensor_bar.sensor_{i}, sensors[{i}].seat, same_way: true)')
    if n=='b': ph=174
    else: ph=174-(180-180/m['ni'])*m['ni']/30
    X=(0,c(ph),s(ph)); y,z=m['sh']; F=m['flip']; G=m['gz']
    turn=1 if n!='b' else -1
    fr(f'{q}_gear_place',(m['g0'],y,z),(G,0,0),X)
    fr(f'{q}_shaft_place',(m['face'],y,z),(F,0,0),X)
    fr(f'{q}_motor_place',(m['face'],y,z),(F,0,0),(0,-F*m['uu'][1],F*m['uu'][0]))
    rr=lambda sg,v=4/3: f'follows: {q}, ratio: {sg*v:.9f}, at: {sg*at[n]*v:.4f} deg, same_way: true'
    j.append(f'  joint {q}_gear_turn = revolute({q}_gear_place, {pin[n]}.seat, {rr(turn*G)})')
    j.append(f'  joint {q}_shaft_turn = revolute({q}_shaft_place, shafts[{i}].seat, {rr(turn*F)})')
    j.append(f'  joint {q}_motor_on = fixed({q}_motor_place, motors[{i}].seat, same_way: true)')
    if n!='b':
        pi=180-180/m['ni']; Z=-1 if n=='a' else 1
        fr(f'{q}_idler_place',(-7.3 if n=='a' else 29.1,m['yi'],0),(Z,0,0),(0,c(pi),s(pi)))
        j.append(f'  joint {q}_idler_turn = revolute({q}_idler_place, {q}_idler.seat, {rr(-Z,40/m["ni"])})')
    for k,e in enumerate(m['ears']):
        sc=f'short_motor_screws[{k}]' if n=='b' else f'motor_screws[{k+(2 if n=="c" else 0)}]'
        efr(f'ear_{2*i+k}',n,k,f"{m['face']} mm"+(' + left_half.ear_t' if F<0 else ''))
        j.append(f'  joint ear{2*i+k}_on = fixed(ear_{2*i+k}, {sc}.seat, same_way: true)')
fr('bar_place',(0,0,0),(0,-0.7071067811865476,0.7071067811865476),(1,0,0)); j.append('  joint sensor_bar_on = fixed(bar_place, sensor_bar.seat, same_way: true)')
for k in range(10):
    up=1 if k<5 else -1; fr(f'led_{k}',([-24.6, -13.4, -2.2, 13.4, 24.6][k%5],-26.9,up*15.8),(0,0,-up),(1,0,0)); j.append(f'  joint led{k}_on = fixed(led_{k}, leds[{k}].seat, same_way: true)')
fr('strip_place_0',(0,-26.7,8.2),(0,0,1),(1,0,0)); fr('strip_place_1',(0,-26.7,-10.1),(0,0,1),(1,0,0))
for k in (0,1): j.append(f'  joint strip{k}_on = fixed(strip_place_{k}, strips[{k}].seat, same_way: true)')
for k,e in enumerate(CS):
    fr(f'case_{k}',(12.0,e[0],e[1]),(1,0,0),(0,1,0)); j.append(f'  joint case{k}_on = fixed(case_{k}, case_screws[{k}].seat, same_way: true)')
for k,(x,z) in enumerate([(-24,22.2),(24,22.2),(-32.6,-22),(30,-22)]):
    fr(f'face_{k}',(x,-31.0875,z),(0,-1,0),(1,0,0)); fr(f'face_washer_{k}',(x,-30.5875,z),(0,-1,0),(1,0,0)); j.append(f'  joint face_washer{k}_on = fixed(face_washer_{k}, face_washers[{k}].seat, same_way: true)'); j.append(f'  joint face{k}_on = fixed(face_{k}, face_screws[{k}].seat, same_way: true)')
for k,q in enumerate(['tens','ones','khz']):
    f.append(f'  // The {q} knob only tells the sim to change; it has no link to the wheel')
    j.append(f'  joint encoder{k}_on = fixed(diffuser.encoder_{k}, encoders[{k}].seat, same_way: true)')
    j.append(f'  joint washer{k}_on = fixed(diffuser.front_{k}, encoder_washers[{k}].seat, same_way: true)')
    j.append(f'  joint nut{k}_on = fixed(diffuser.nut_{k}, encoder_nuts[{k}].seat, same_way: true)')
    j.append(f'  joint {q}_knob = revolute(diffuser.encoder_{k}, encoder_shafts[{k}].seat, limit: -720..720 deg, same_way: true)')
    j.append(f'  joint {q}_knob_cap = revolute(diffuser.knob_{k}, knobs[{k}].seat, follows: {q}_knob, ratio: 1, same_way: true)')
fr('short_place',(-7.35,0,0),(1,0,0),(0,1,0)); fr('long_place',(3.85,0,0),(1,0,0),(0,1,0))
j.append('  joint short_on = fixed(short_place, short_spacer.axle, same_way: true)'); j.append('  joint long_on = fixed(long_place, long_spacer.axle, same_way: true)')
q=0
for n in 'abc':
    for e in mot[n]['ears']:
        if n=='b':
            u=4+mot[n]['ears'].index(e); efr(f'short_insert_{u-4}',n,u-4,f"{mot[n]['face']} mm"); j.append(f'  joint short_insert{u-4}_on = fixed(short_insert_{u-4}, short_inserts[{u-4}].seat, same_way: true)'); continue
        efr(f'insert_{q}',n,q%2,f"{mot[n]['face']} mm - left_half.ear_t"+(' - 0.02 mm' if n=='c' else '')); q+=1  # why: melted in a hair below level. Ends exactly level with a face of the post trip the overlap check
for e in CS: fr(f'insert_{q}',(5.8,e[0],e[1]),(1,0,0),(0,1,0)); q+=1
fr(f'insert_{q}',(-10,30,0),(1,0,0),(0,1,0)); q+=1
fr('idler_washer_place',(-10,30,0),(1,0,0),(0,1,0)); fr('idler_screw_place',(-9.2,30,0),(1,0,0),(0,1,0))
fr('khz_washer_place',(28.8,40,0),(-1,0,0),(0,1,0)); fr('khz_screw_place',(28.0,40,0),(-1,0,0),(0,1,0)); fr('short_insert_2',(28.8,40,0),(-1,0,0),(0,1,0))
j+=['  joint khz_washer_on = fixed(khz_washer_place, khz_washer.seat, same_way: true)','  joint khz_screw_on = fixed(khz_screw_place, khz_screw.seat, same_way: true)','  joint short_insert2_on = fixed(short_insert_2, short_inserts[2].seat, same_way: true)']
j.append('  joint idler_washer_on = fixed(idler_washer_place, idler_washer.seat, same_way: true)'); j.append('  joint idler_screw_on = fixed(idler_screw_place, idler_screw.seat, same_way: true)')
for k in range(q): j.append(f'  joint insert{k}_on = fixed(insert_{k}, inserts[{k}].seat, same_way: true)')
HOLES0='[[s.board_hole_in - s.board_w / 2, s.board_z + s.board_h / 2 - s.board_hole_in], [s.board_w / 2 - s.board_hole_in, s.board_z + s.board_h / 2 - s.board_hole_in], [s.board_hole_in - s.board_w / 2, s.board_z + s.board_hole_in - s.board_h / 2], [s.board_w / 2 - s.board_hole_in, s.board_z + s.board_hole_in - s.board_h / 2]]'
HOLES='[[s.board_x + s.board_hole_in - s.board_w / 2, s.board_z + s.board_h / 2 - s.board_hole_in], [s.board_x + s.board_w / 2 - s.board_hole_in, s.board_z + s.board_h / 2 - s.board_hole_in], [s.board_x + s.board_hole_in - s.board_w / 2, s.board_z + s.board_hole_in - s.board_h / 2], [s.board_x + s.board_w / 2 - s.board_hole_in, s.board_z + s.board_hole_in - s.board_h / 2]]'
def con(n): return 2.5*(n-1)+4.9
def row(ns):
    L=sum(map(con,ns))+2.4*(len(ns)-1); a=-L/2; o=[]
    for n in ns: o.append((a+con(n)/2,con(n))); a+=con(n)+2.4
    return o
top='+'.join(f' rect({l:.2f} mm, 5.75 mm, center: [{a:.2f} mm, s.board_z + up]) ' for a,l in row([5,5,5]))
bot=f' rect({con(10):.2f} mm, 5.75 mm, center: [8.7 mm, s.board_z - up])'
lef=f' rect(5.75 mm, {con(8):.2f} mm, center: [-out, s.board_z - 5.1 mm])'
rig=f' rect(5.75 mm, {con(7):.2f} mm, center: [out, s.board_z])'
w('board.part','''partdown 3
// rough: a stand-in for a circuit board that isn't designed yet. It shows the room that its plugs and chips need
part "Circuit board, placeholder" {
  use s = part("module.part")
  material "FR4" (density: 1850 kg/m3)
  bought
  designation "Circuit board to be designed, about 66 x 47 mm, with six JST-XH plugs and one Mini-Fit Jr"
  color "#1f5a3a"
  let up = s.board_h / 2 - 1 mm - 2.875 mm
  let out = s.board_w / 2 - 1 mm - 2.875 mm
  let sx = s.board_w / 2 - s.board_hole_in
  let sz = s.board_h / 2 - s.board_hole_in
  let py = s.board_y
  let cz = s.board_z
  let cx = s.board_x
  let pt = s.board_t
  // The two right holes are slots, since they screw to the other half of the housing. That half may sit a little off.
  // Cables come from behind through two open notches, so they are laid in and the board lifts off without pulling plugs through
  sketch plan on xz(-s.board_y) { plate = rect(s.board_w, s.board_h, center: [0, s.board_z], corner: 1 mm) - repeat(circle(d: 2.4 mm), at: [[-sx, s.board_z + sz], [-sx, s.board_z - sz]]) - repeat(rect(3.4 mm, 2.8 mm, corner: 1.3 mm), at: [[sx, s.board_z + sz], [sx, s.board_z - sz]]) - rect(9.8 mm, 8.7 mm, center: [-s.board_w / 2 + 3.9 mm, s.board_z + 11.55 mm], corner: 1 mm) - rect(9 mm, 5.6 mm, center: [-10.5 mm, s.board_z - s.board_h / 2 + 1.8 mm], corner: 1 mm) }
  plate = extrude(plan, s.board_t, down: true)
  // JST-XH connectors with their plugs in, 10 tall. Top: three motors, 5 pins each. Left: all sensors and lights, 8. Bottom: all knobs, 10. Right: cable from the controller, 7
  sketch plugs_plan on xz(-s.board_y - s.board_t + 0.1 mm) { plugs ='''+top+'+'+bot+'+'+lef+'+'+rig+'''}
  plugs = extrude(plugs_plan, 10.1 mm, down: true)
  color plugs.sides + plugs.end "#e9e6da"
  // rough: 2 x 2 Mini-Fit Jr for power, with its plug in
  sketch power_plan on xz(-s.board_y - s.board_t + 0.1 mm) { power = rect(9.6 mm, 9.6 mm, center: [-20.8 mm, s.board_z + 5.8 mm - s.board_h / 2]) }
  power = extrude(power_plan, 23.1 mm, down: true)
  color power.sides + power.end "#2b2c2f"
  // Two 8-channel motor drivers, two chips that feed them and two that read the knobs
  sketch chips_plan on xz(-s.board_y - s.board_t + 0.1 mm) { chips = repeat(rect(11.6 mm, 10.3 mm), at: [[-13 mm, s.board_z + 8 mm], [13 mm, s.board_z + 8 mm]]) + repeat(rect(10 mm, 6 mm), at: [[-18 mm, s.board_z - 7 mm], [-6 mm, s.board_z - 7 mm], [6 mm, s.board_z - 7 mm], [18 mm, s.board_z - 7 mm]]) }
  chips = extrude(chips_plan, 2.6 mm, down: true)
  color chips.sides + chips.end "#1b1c1e"
  frame seat = place(origin: [-s.board_x, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('small_insert.part','''partdown 3
part "Small heat-set insert" {
  use s = part("module.part")
  material "360 brass"
  bought
  designation "M2 brass heat-set insert, about 3.6 x 4 mm"
  color "#c9a24a"
  sketch plan on xy { ring = circle(d: s.small_insert_d) - circle(d: 2 mm) }
  ring = extrude(plan, s.small_insert_l, down: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('small_screw.part','''partdown 3
part "Small screw" {
  material "304 stainless"
  bought
  designation "ISO 7380 M2 x 6 button head"
  color "#a9adb1"
  sketch head_plan on xy { head = circle(d: 3.8 mm) }
  head = extrude(head_plan, 1.3 mm)
  sketch shank_plan on xy { shank = circle(d: 2 mm) }
  shank = extrude(shank_plan, 6 mm, down: true)
  sketch hex_plan on head.top { hex = ngon(6, across: 1.3 mm) }
  hex = cut(hex_plan, depth: 0.7 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
PT=lambda l:'['+', '.join(f'[{a} mm, {b} mm, {d} mm]' for a,b,d in l)+']'
LANE=dict(a=1,b=5,c=-3,s1=-7,s2=-9.3)
w('cables.part','''partdown 3
// Stand-in for the cables outside, one for each plug that serves this unit
part "Cables to the board" {
  material "PVC" (density: 1400 kg/m3)
  bought
  designation "Cables outside: three motors, one for the sensors and lights, one for all knobs"
  color "#8a3f3a"
  motor_a = tube(along: '''+PT([(-38.7, 108.1, 12.5), (-38.7, 113.2, 12.5), (-27.7, 113.2, 12.5), (-27.7, 134.5, 12.5), (-18.55, 134.5, 19.375), (-18.55, 131, 19.375)])+''', d: 3.4 mm, bend: 1.79 mm)
  motor_b = tube(along: '''+PT([(-42.3, 108.1, 12.5), (-42.3, 116.8, 12.5), (-31.3, 116.8, 12.5), (-31.3, 138.2, 12.5), (-1.25, 138.2, 19.375), (-1.25, 131, 19.375)])+''', d: 3.4 mm, bend: 1.79 mm)
  motor_c = tube(along: '''+PT([(-42.3, 108.1, 8.9), (-42.3, 116.8, 8.9), (-31.3, 116.8, 8.9), (-31.3, 138.2, 8.9), (16.05, 138.2, 10), (16.05, 138.2, 19.375), (16.05, 131, 19.375)])+''', d: 3.4 mm, bend: 1.79 mm)
  sensors = tube(along: '''+PT([(-38.7, 108.1, 8.9), (-38.7, 113.2, 8.9), (-27.7, 113.2, 8.9), (-27.7, 134.6, 8.9), (-30.375, 134.6, -5.35), (-30.375, 131, -5.35)])+''', d: 3.4 mm, bend: 2.2 mm)
  // They run behind the panel straight to the left side, and from there inside the wire cover
  left_knob = tube(along: '''+PT([(-50, -11.4, -27.9), (-50, -7, -27.9), (-41.1, -7, -27.9), (-41.1, -7, -10.4), (-41.1, 115, -10.4), (-41.1, 115, 5.55), (-14.55, 115, 5.55), (-14.55, 115, -21.6), (-14.55, 140, -21.6), (9.5, 140, -19.875), (9.5, 131, -19.875)])+''', d: 2.6 mm, bend: 1.4 mm)
  middle_knob = tube(along: '''+PT([(0, -11.4, -27.9), (0, -4.3, -27.9), (-41.1, -4.3, -27.9), (-41.1, -4.3, -13.1), (-41.1, 117.65, -13.1), (-41.1, 117.65, 5.55), (-11.75, 117.65, 5.55), (-11.75, 117.65, -21.6), (-11.75, 137, -21.6), (3, 137, -19.875), (3, 131, -19.875)])+''', d: 2.6 mm, bend: 1.4 mm)
  right_knob = tube(along: '''+PT([(50, -11.4, -27.9), (50, -1.6, -27.9), (-38.4, -1.6, -27.9), (-38.4, -1.6, -13.1), (-38.4, 112.35, -13.1), (-38.4, 112.35, 5.55), (-8.95, 112.35, 5.55), (-8.95, 112.35, -21.6), (-8.95, 134, -21.6), (-3.5, 134, -19.875), (-3.5, 131, -19.875)])+''', d: 2.6 mm, bend: 1.4 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('wires.part','''partdown 3
// Stand-in for the wires inside, laid along the way that they should take
part "Wires" {
  material "PVC" (density: 1400 kg/m3)
  bought
  designation "The wires inside: three motor cables, 5 thin wires for the sensors and 3 for the lights"
  color "#8a3f3a"
  sensor_links = tube(along: '''+PT([(19.5, 18.84, 18.84), (-22, 18.84, 18.84)])+''', d: 1.7 mm)
  sensor_wires = tube(along: '''+PT([(-19.5, 18.46, 18.46), (-38.7, 18.46, 18.46), (-38.7, 18.46, -8.3), (-38.7, 97, -7.2), (-38.7, 105, 9.1), (-38.7, 108, 9.1)])+''', d: 3 mm, bend: 1.8 mm)
  light_wires = tube(along: '''+PT([(-33.3, -26.9, -12.2), (-33.3, 20, -12.2), (-33.3, 26.5, -10.7), (-38.4, 26.5, -10.7), (-38.4, 90, -10.7), (-38.4, 98.5, -10), (-38.4, 106.5, 6.6), (-38.4, 108, 6.6)])+''', d: 1.7 mm, bend: 1.5 mm)
  motor_a = tube(along: '''+PT([(-14.65, 80.1, 0), (-14.65, 85, 0), (-38.7, 85, 1), (-38.7, 47, 1), (-42.3, 47, 1), (-42.3, 87, 1), (-38.7, 93, 1), (-38.7, 101, 12.5), (-38.7, 108, 12.5)])+''', d: 3.4 mm, bend: 1.79 mm)
  motor_b = tube(along: '''+PT([(7.35, 60.1, 0), (7.35, 64.8, 0), (7.35, 73.2, 18.2), (-38.7, 73.2, 18.2), (-38.7, 73.2, 5), (-38.7, 47, 5), (-42.3, 47, 5), (-42.3, 88, 5), (-42.3, 97, 12.5), (-42.3, 108, 12.5)])+''', d: 3.4 mm, bend: 1.79 mm)
  motor_c = tube(along: '''+PT([(17.25, 100.1, 0), (17.25, 104.6, 0), (-20, 104.6, 0), (-29, 94, -3), (-38.7, 94, -3), (-38.7, 47, -3), (-42.3, 47, -3), (-42.3, 92, -3), (-42.3, 104, 8.9), (-42.3, 108, 8.9)])+''', d: 3.4 mm, bend: 1.79 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
q2=q
for k,(x,z) in enumerate([(-24,22.2),(24,22.2),(-32.6,-22),(30,-22)]): fr(f'insert_{q2}',(x,-22.65,z),(0,-1,0),(1,0,0)); j.append(f'  joint insert{q2}_on = fixed(insert_{q2}, inserts[{q2}].seat, same_way: true)'); q2+=1
q=q2
for k,(y,z) in enumerate(WS):
    fr(f'insert_{q2}',(-36.9,y,z),(-1,0,0),(0,1,0)); j.append(f'  joint insert{q2}_on = fixed(insert_{q2}, inserts[{q2}].seat, same_way: true)'); q2+=1
    fr(f'cover_{k}',(-46,y,z),(-1,0,0),(0,1,0)); j.append(f'  joint cover_screw{k}_on = fixed(cover_{k}, cover_screws[{k}].seat, same_way: true)')

for k,(x,z) in enumerate([(-1,1),(1,1),(-1,-1),(1,-1)]):
    f.append(f'  frame small_{k} = place(origin: [board.cx + {x} * board.sx, board.py, board.cz + {z} * board.sz], z: [0, 1, 0], x: [1, 0, 0])')
    f.append(f'  frame board_screw_{k} = place(origin: [board.cx + {x} * board.sx, board.py + board.pt, board.cz + {z} * board.sz], z: [0, 1, 0], x: [1, 0, 0])')
    j.append(f'  joint small{k}_on = fixed(small_{k}, small_inserts[{k}].seat, same_way: true)')
    j.append(f'  joint board_screw{k}_on = fixed(board_screw_{k}, board_screws[{k}].seat, same_way: true)')
if FULL: j+=['  joint toggle_on = fixed(diffuser.switch_nut, toggle.seat, same_way: true)','  joint toggle_rear_nut_on = fixed(diffuser.switch_nut, toggle_nuts[0].seat, same_way: true)','  joint toggle_washer_on = fixed(diffuser.switch_front, toggle_washer.seat, same_way: true)','  joint toggle_front_nut_on = fixed(diffuser.switch_front_nut, toggle_nuts[1].seat, same_way: true)']
for p in ['board','wires','cables']+(['toggle_wires'] if FULL else []): j.append(f'  joint {p}_on = fixed(home, {p}.seat, same_way: true)')
# which insert goes where: 5 mm ones join the halves and hold the panel, 3 mm ones do the rest
INS={0: ('short_inserts', 3), 1: ('short_inserts', 4), 2: ('short_inserts', 5), 3: ('short_inserts', 6), 4: ('inserts', 0), 5: ('inserts', 1), 6: ('inserts', 2), 7: ('inserts', 3), 8: ('inserts', 4), 9: ('short_inserts', 7), 10: ('inserts', 5), 11: ('inserts', 6), 12: ('inserts', 7), 13: ('inserts', 8), 14: ('short_inserts', 8), 15: ('short_inserts', 9), 16: ('short_inserts', 10), 17: ('short_inserts', 11)}
import re as re_
j=[re_.sub(r', inserts\[(\d+)\]\.seat',lambda m:', %s[%d].seat'%INS[int(m[1])],l) for l in j]
w('main.asm','''partdown 3
// why: one stepper for each radio knob, as the sim sets each knob's number as one value. So no carry gears
assembly "Radio frequency wheels" {
  use left_half = part("left_half.part")
  use right_half = part("right_half.part")
  use faceplate = part("faceplate.part")
  use diffuser = part("diffuser.part")
  use backplate = part("backplate.part")
  use hood = part("hood.part")
  use rails = part("rail.part", copies: 2)
  use ink_dot = part("ink_dot.part")
  use axle = part("axle.part")
  use tens_wheel = part("tens_wheel.part")
  use ones_wheel = part("ones_wheel.part")
  use khz_wheel = part("khz_wheel.part")
  use short_spacer = part("spacer.part")
  use long_spacer = part("spacer.part", length: 13.25 mm)
  use ink_tens = part("ink_tens.part")
  use ink_ones = part("ink_ones.part")
  use ink_khz = part("ink_khz.part")
  use sensor_bar = part("sensor_bar.part")
  use magnets = part("magnet.part", copies: 3)
  use sensors = part("hall_sensor.part", copies: 3)
  use leds = part("led.part", copies: 10)
  use strips = part("strip.part", copies: 2)
  use motor_gears = part("motor_gear.part", copies: 2)
  use ones_motor_gear = part("motor_gear.part", relief_t: 2.2 mm)
  use tens_idler = part("tens_idler.part")
  use khz_idler = part("khz_idler.part")
  use face_washers = part("face_washer.part", copies: 4)
  use idler_washer = part("washer.part")
  use idler_screw = part("screw.part", length: 8 mm)
  use khz_washer = part("washer.part")
  use khz_screw = part("screw.part", length: 5 mm)
  use encoders = part("encoder.part", copies: 3)
  use encoder_shafts = part("encoder_shaft.part", copies: 3)
  use encoder_washers = part("encoder_washer.part", copies: 3)
  use encoder_nuts = part("encoder_nut.part", copies: 3)
  use knobs = part("knob.part", copies: 3)
  use inserts = part("insert.part", copies: 9)
  use short_inserts = part("insert.part", length: 3 mm, copies: 12)
  use motors = part("motor.part", copies: 3)
  use shafts = part("motor_shaft.part", copies: 3)
  use motor_screws = part("screw.part", length: 8 mm, copies: 4)
  use short_motor_screws = part("screw.part", length: 6 mm, copies: 2)
  use wire_cover = part("wire_cover.part")
  use cover_screws = part("screw.part", length: 16 mm, copies: 4)
  use case_screws = part("screw.part", length: 12 mm, copies: 5)
  use face_screws = part("screw.part", length: 14 mm, copies: 4)
  use board = part("board.part")
  use small_inserts = part("small_insert.part", copies: 4)
  use board_screws = part("small_screw.part", copies: 4)
'''+SW('''  use toggle = part("toggle.part")
  use toggle_nuts = part("toggle_nut.part", copies: 2)
  use toggle_washer = part("toggle_washer.part")
  use toggle_wires = part("toggle_wires.part")
''')+'''  use wires = part("wires.part")
  use cables = part("cables.part")
'''+'\n'.join(f)+'\n'+'\n'.join(j)+'''
  fit motor_threads = threaded(motor_screws, short_inserts)
  fit short_motor_threads = threaded(short_motor_screws, short_inserts)
  fit cover_threads = threaded(cover_screws, short_inserts)
  fit case_threads = threaded(case_screws, inserts)
  fit face_threads = threaded(face_screws, inserts)
  fit idler_thread = threaded(idler_screw, short_inserts)
  fit khz_idler_thread = threaded(khz_screw, short_inserts)
  fit short_left = pressed(short_inserts, left_half, by: 0.35 mm)
  fit short_right = pressed(short_inserts, right_half, by: 0.35 mm)
  fit board_threads = threaded(board_screws, small_inserts)
  fit small_left = pressed(small_inserts, left_half, by: 0.25 mm)
  fit small_right = pressed(small_inserts, right_half, by: 0.25 mm)
  fit inserts_left = pressed(inserts, left_half, by: 0.35 mm)
  fit inserts_right = pressed(inserts, right_half, by: 0.35 mm)
  pose lowest = [tens: 0 deg, ones: 0 deg, khz: 0 deg]
  check no_collisions(sweep: [])
  check no_collisions()
}
''')
if not FULL:
    for n_ in ('toggle','toggle_nut','toggle_washer','toggle_wires'):
        q_=os.path.join(P,n_+'.part.txt')
        if os.path.exists(q_): os.remove(q_)
# ---------- every gear pair, checked from the files just written. Any fault stops the build
import re
def rd(n): return open(os.path.join(P,n+'.txt')).read()
asm=rd('main.asm'); mod=rd('module.part'); bad=[]
num=lambda s,k: float(re.search(r'param '+k+r'\b[^=]*= ([\d.]+)',s).group(1))
let=lambda s,k: float(re.search(r'let '+k+r' = ([\d.]+)',s).group(1))
M_=num(mod,'tooth')
def frame(n):
    m=re.search(r'frame '+n+r' = place\(origin: \[(.*?)\], z: \[(.*?)\], x: \[(.*?)\]\)',asm)
    return [[float(v.replace('mm','')) for v in g.split(',')] for g in m.groups()]
def joint(n):
    l=re.search(r'joint '+n+r' = (.*)',asm).group(1); r=re.search(r'ratio: (-?[\d.]+)',l); a=re.search(r' at: (-?[\d.]+)',l)
    return float(r.group(1)) if r else 1.0, float(a.group(1)) if a else 0.0
def gearset(q):
    mg=rd('motor_gear.part'); L=num(mg,'length'); fw=let(mg,'face_w'); o=[]
    def add(name,N,fr_,jt,lo,hi):
        (x,y,z),Z,X=frame(fr_); r,a=joint(jt); sg=Z[0]; o.append(dict(n=name,N=N,x=sorted((x+sg*lo,x+sg*hi)),y=y,z=z,sg=sg,r=r,a=a,th=math.degrees(math.atan2(X[2],X[1]))))
    add(q+' wheel',num(mod,'wheel_teeth'),q+'_place',q,0,num(mod,'gear_w'))
    if q!='ones':
        s_=rd(q+'_idler.part'); add(q+' idler',let(s_,'teeth_n'),q+'_idler_place',q+'_idler_turn',0,let(s_,'face_w'))
    add(q+' motor gear',num(mod,'pinion_teeth'),q+'_gear_place',q+'_gear_turn',L-fw,L)
    return o
for q in ('tens','ones','khz'):
    g=gearset(q)
    for A,B in zip(g,g[1:]):
        w_=A['n']+' and '+B['n']; d=math.hypot(B['y']-A['y'],B['z']-A['z']); need=M_*(A['N']+B['N'])/2
        rat=(B['r']*B['sg'])/(A['r']*A['sg']); nr=-A['N']/B['N']
        ov=min(A['x'][1],B['x'][1])-max(A['x'][0],B['x'][0]); fw=min(A['x'][1]-A['x'][0],B['x'][1]-B['x'][0])
        ph=math.degrees(math.atan2(B['z']-A['z'],B['y']-A['y'])); off=0
        for turn in (0,7.3,101.9):
            ta=A['th']+A['sg']*(A['a']+A['r']*turn); tb=B['th']+B['sg']*(B['a']+B['r']*turn)
            e=(A['N']*(ph-ta)+B['N']*(ph+180-tb)+180)%360; e=min(e,360-e); off=max(off,e/360*math.pi*M_)
        print(f'GEARS {w_}: {A["N"]:.0f}/{B["N"]:.0f} teeth, centres {d:.3f} need {need:.3f}, ratio {rat:.4f} need {nr:.4f}, faces overlap {ov:.2f} of {fw:.2f}, out of step {off:.3f} mm')
        if abs(d-need)>0.02 or abs(rat-nr)>1e-4 or ov<0.9*fw or off>0.03: bad.append(w_)
# ---------- real stops along x: each motor gear pushed home on its shaft's shoulder, and every loose part's end play
def grab(s,pat): return float(re.search(pat,s,re.S).group(1))
lh,rh,ms,mg,sp=rd('left_half.part'),rd('right_half.part'),rd('motor_shaft.part'),rd('motor_gear.part'),rd('spacer.part')
hw=let(mod,'half_w'); L=num(mg,'length'); gw=num(mod,'gear_w'); shoulder=grab(ms,r'flat_plan on xy\(([\d.]+) mm')
rel_d=num(mg,'relief_t'); rel_o=grab(asm,r'ones_motor_gear = part\("motor_gear.part", relief_t: ([\d.]+)')
play={}; home={}
for q in ('tens','ones','khz'):
    (face,_,_),(F,_,_),_x=frame(q+'_shaft_place'); (g0,_,_),(G,_,_),_x=frame(q+'_gear_place')
    stop=face+F*shoulder; hub_end=g0; tooth_end=g0+G*(L-(rel_o if q=='ones' else rel_d))
    near=hub_end if G==F else tooth_end           # the end that meets the shoulder
    gap=F*(near-stop); home[q]=-F*gap
    print(f'STOP {q} motor gear: {"hub" if G==F else "tooth"} end toward the motor, {gap:.2f} mm off its shaft stop as drawn')
    if not -0.01<=gap<=0.205: bad.append(q+' motor gear is not on its stop')
# wheels, one behind the other on the axle between the two sockets
W0=num(rd('tens_wheel.part'),'inner'); W1=num(rd('ones_wheel.part'),'inner')
s1=num(sp,'length'); s2=grab(asm,r'long_spacer = part\("spacer.part", length: ([\d.]+)')
lo=-hw+1+grab(lh,r'socket = extrude\(socket_plan, ([\d.]+)'); hi=grab(rh,r'socket_plan on yz\(([\d.]+)')
X={q:frame(q+'_place')[0][0] for q in ('tens','ones','khz')}
stack=[('tens',X['tens']-W0,X['tens']+gw),('short spacer',frame('short_place')[0][0],frame('short_place')[0][0]+s1),('ones',X['ones']-W1,X['ones']+gw),('long spacer',frame('long_place')[0][0],frame('long_place')[0][0]+s2),('khz',X['khz']-W0,X['khz']+gw)]
gaps=[]; at_=lo
for n_,a_,b_ in stack: gaps.append(a_-at_); at_=b_
gaps.append(hi-at_)
if min(gaps)<-1e-6: bad.append('axle stack overlaps')
for i_,(n_,_,_) in enumerate(stack):
    play[n_]=(-sum(gaps[:i_+1]),sum(gaps[i_+1:]))
# loose gears, between the washer on their pin and the housing
def idl(q):
    s_=rd(q+'_idler.part'); (x,_,_),(Z,_,_),_x=frame(q+'_idler_place'); hub=grab(s_,r'hub = extrude\(hub_plan, ([\d.]+)')
    if q=='tens': fl=grab(s_,r'head_room = cut\(head_plan, both: true, depth: ([\d.]+)')/2; wall=-hw+1+grab(lh,r'idler_post = extrude\(idler_post_plan, ([\d.]+)'); wash=frame('idler_washer_place')[0][0]
    else: fl=0; wall=grab(rh,r'hub_room_plan on yz\(([\d.]+)'); wash=frame('khz_washer_place')[0][0]
    a_=Z*(wall-(x+Z*hub)); b_=Z*((x+Z*fl)-wash)   # free way toward the housing, and toward the washer
    return tuple(sorted((Z*a_,-Z*b_))),min(a_,b_)
for q in ('tens','khz'):
    play[q+' idler'],m_=idl(q)
    if m_<0.05: bad.append(q+' idler has no play')
for n_,(a_,b_) in play.items():
    print(f'END PLAY {n_}: {a_:+.2f} to {b_:+.2f} mm, {b_-a_:.2f} in all')
    if not 0.2<=b_-a_<=0.7: bad.append(n_+' end play')
for q in ('tens','ones','khz'):
    g=gearset(q); mv=[play[q]]+([play[q+' idler']] if q!='ones' else [])+[(home[q],home[q])]
    for i_ in range(len(g)-1):
        A,B=g[i_]['x'],g[i_+1]['x']; ov=lambda da,db: min(A[1]+da,B[1]+db)-max(A[0]+da,B[0]+db)
        last=i_==len(g)-2; h=ov(0,home[q] if last else 0); wst=min(ov(da,db) for da in mv[i_] for db in mv[i_+1])
        print(f'TEETH {g[i_]["n"]} and {g[i_+1]["n"]}: overlap {h:.2f} with the gear pushed home, {wst:.2f} at the worst end play, of 1.60 mm')
        if h<1.4-1e-6 or wst<1.0: bad.append(g[i_]['n']+' and '+g[i_+1]['n']+' miss along the axle')
# ---------- the lip against its step, measured from the plans just written
def V(k):
    m=re.search(r'^  (?:param|let) '+k+r'(?:: count)? = (.*)$',mod,re.M).group(1); m=re.split(r' in | "',m)[0]
    return eval(re.sub(r'[a-z]\w*',lambda q:'('+str(V(q[0]))+')',m.replace(' mm','')),{'__builtins__':{}})
def ev(x): return eval(re.sub(r's\.(\w+)',lambda q:'('+str(V(q[1]))+')',x).replace(' mm',''),{'__builtins__':{}})
def boxes(src,name):
    l=re.search(r'\{ '+name+r' = (polygon.*) \}',src).group(1); o=[]
    for m in re.finditer(r'polygon\(\[(\[.*?\])\]\)',l):
        q=[[ev(v) for v in c.split(', ')] for c in re.findall(r'\[(.*?)\]',m[1])]; ys=[c[0] for c in q]; zs=[c[1] for c in q]; o.append((min(ys),max(ys),min(zs),max(zs)))
    return o
Lb,Rb=boxes(lh,'lip'),boxes(rh,'lip_step'); lbad=[]
assert len(Lb)==len(Rb)==len(LIP_ROOF)+len(LIP_FLOOR)+4
F_,B_,R_,W_,RW=V('front'),V('back'),V('rim'),V('wall'),V('rim_wall'); sk,pl,lh_,ld=V('lip_skin'),V('lip_play'),V('lip_h'),V('lip_deep')
print(f'LIP {lh_:.2f} high in a step {ld:.2f} deep, skin {sk:.2f}, play {pl:.2f}, lip {W_-sk-pl:.2f} thick, {RW-sk-pl:.2f} round the board')
if sk<0.8 or RW-sk-pl<0.8: lbad.append('lip or its skin is under 0.8 mm')
if ld-lh_<0.3: lbad.append('lip could touch the bottom')
if not 0.1<=pl<=0.3: lbad.append('lip play')
# every spot round the lip's outline must be inside the step, or in open room of the right half
def room(y,z): return (F_+W_<=y<=B_-W_ and BOT+W_<=z<=TOP-W_) or (y>=B_ and BOT+RW<=z<=TOP-RW) or (y<=F_+W_ and abs(z)<=15)
least=9
for b in Lb:
    n1,n2=int((b[1]-b[0])/.1)+1,int((b[3]-b[2])/.1)+1
    for k in range(n1+1):
        for m_ in range(n2+1):
            if 0<k<n1 and 0<m_<n2: continue
            y=b[0]+(b[1]-b[0])*k/n1; z=b[2]+(b[3]-b[2])*m_/n2
            for d in range(8):
                for rr in (.05,pl*.5,pl*.98):
                    yy=y+rr*math.cos(d*math.pi/4); zz=z+rr*math.sin(d*math.pi/4)
                    if not (any(q[0]<=yy<=q[1] and q[2]<=zz<=q[3] for q in Rb) or room(yy,zz)): least=min(least,rr)
if least<9: lbad.append(f'less than {least:.2f} mm beside the lip somewhere')
dist=lambda b,y,z: math.hypot(max(b[0]-y,0,y-b[1]),max(b[2]-z,0,z-b[3]))
hl=min(dist(b,y,z) for b in Lb+Rb for y,z in CS)-num(mod,'insert_d')/2-.05
print(f'LIP clear by {pl:.2f} mm all round; its step stays {hl:.2f} mm from the nearest insert')
if hl<0.8: lbad.append('lip too close to an insert')
if max(b[1] for b in Rb)>R_-4: lbad.append('step runs into the rounded corner at the back')
# ---------- the cables' one open way: open to the back, clear of the board's posts and inserts, and big enough for everything
obad=[]; SL,ST,BZ_,BH,HI=V('side_low'),V('side_top'),V('board_z'),V('board_h'),V('board_hole_in')
p_hi=BZ_+BH/2-HI-3.5; p_lo=BZ_+HI-BH/2+3.5; g=[p_hi-ST,SL-p_lo]
ins=min(BZ_+BH/2-HI-ST,SL-(BZ_+HI-BH/2))-V('small_insert_hole')/2
if min(g)<1: obad.append(f'the open way is only {min(g):.2f} mm from a post of the board')
if 'side_in = rect(s.rim - s.back + 4 mm, s.side_top' not in lh: obad.append('side_in is not open to the back')
if 'floor_in' in lh: obad.append('the floor is open')
fill=(3*3.4**2+3**2+1.7**2+3*2.6**2)*math.pi/4; have=(V('board_y')-B_)*(ST-SL)
if have<1.3*fill: obad.append('side way too small for its cables')
if ST-SL>14: obad.append('side way bigger than wanted')
print(f'OPEN WAY side {ST-SL:.1f} x {R_-B_:.1f}; {min(g):.2f} from the board posts, {ins:.2f} from its insert holes; {have:.0f} mm2 for cables of {fill:.0f}, {have/fill-1:.0%} spare')
# the knob cables' way into the wire cover's front end, and the cover's room all along
wc=rd('wire_cover.part'); K0,K1,KD=V('knob_in_low'),V('knob_in_top'),V('knob_in_deep'); inn=num(wc,'deep')-1.6
kn=3*2.6**2*math.pi/4; mot3=3*3.4**2*math.pi/4; sl=(3**2+1.7**2)*math.pi/4
if 'knob_way = polygon([[10 mm, s.knob_in_low], [17 mm' not in wc: obad.append('the cover has no open way in front')
if (K1-K0)*KD<1.3*kn or KD>inn: obad.append('way in front has the wrong size')
if 'house_low - 1 mm' in wc: obad.append('the cover is open below')
for l_ in re.findall(r'_knob = tube\(along: (\[.*\]), d',rd('cables.part')):
    for q_ in re.findall(r'\[(-?[\d.]+) mm, (-?[\d.]+) mm, (-?[\d.]+) mm\]',l_):
        if float(q_[2])<BOT and float(q_[1])>0: obad.append('a cable runs along the underside')
print(f'COVER front way {K1-K0:.1f} x {KD:.1f}, {(K1-K0)*KD:.0f} mm2 for knob cables of {kn:.0f}, {(K1-K0)*KD/kn-1:.0%} spare')
for n_,h_,c_ in (('front end',46,kn+sl),('front screws',29,kn+sl),('folded motor cables',46,kn+sl+2*mot3),('back screws',46-4.5-8,kn+sl+mot3)):
    print(f'COVER {n_}: {h_*inn:.0f} mm2 for {c_:.0f}, {h_*inn/c_-1:.0%} spare')
    if h_*inn<1.3*c_: obad.append('cover too tight at the '+n_)
if not FULL:
    pp=rd('print_panel.part'); hp=num(pp,'hole_play'); pw,mr,mh=V('panel_w'),V('mount_recess')+2*hp,V('mount_hole')+hp
    side=V('pitch')/2-mh/2; reach=mr/2-V('pitch')/2
    ops=[[float(x) for x in re.search(r'opening = rect\(([\d.]+) mm, ([\d.]+) mm',q_)[0].replace('opening = rect(','').replace(' mm','').split(', ')] for q_ in pp.split('sketch ')[2:4]]
    web=min(abs(z_)-(3.4+hp)/2-ops[1][1]/2 for z_ in (22.2,22))
    th=7-V('diffuser_t')-.5-2
    w('trial_rail.part','''partdown 3
// why: only for a housing without rail slots, printed before version 14. Glue two of these to the window's edges, in place of the two light holder rails
part "Trial light rail" {
  use s = part("module.part")
  material "PLA"
  made by print(walls: 4, infill: 100, layer: 0.12 mm, supports: false)
  color "#1b1c1e"
  // Same dovetail as the real rail. Its flat top is glued to the window's edge in the left half only, so that the halves still open
  sketch rail_plan on yz(s.rail_x) { rail = polygon([[-20.3 mm, 12.9 mm], [-20.3 mm, 14.8 mm], [-23.15 mm, 14.8 mm], [-23.95 mm, 15.6 mm], [-24.15 mm, 15.6 mm], [-24.15 mm, 12.1 mm], [-23.95 mm, 12.1 mm], [-23.15 mm, 12.9 mm]]) }
  rail = extrude(rail_plan, 2 * s.rail_x, down: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [0, -24.15 mm, 14 mm], z: [0, -1, 0], x: [1, 0, 0])
}
''')
    print(f'PRINTED PANEL {V("face_t")+V("diffuser_t")+V("backplate_t"):.4f} thick; {side:.2f} mm outside each mount hole, {web:.2f} between a screw hole and the opening, {th:.2f} mm of encoder thread past its nut')
    if side<.8 or web<1.2 or th<.5: obad.append('printed panel too thin somewhere')
if obad: sys.exit('OPEN WAY WRONG, build stopped: '+'; '.join(obad))
# ---------- cable tie slots
tb=[]
if abs(V('tie_w')-TW)>1e-6 or abs(V('tie_gap')-TG)>1e-6 or TW<3.8 or TG<1.9: tb.append('slot too small')
for n,k,a,m,b,c,s_ in TIES:
    w_=s_-b-TG
    if b<1.45: tb.append(n+' bridge too thin')
    if w_<(0.85 if n=='s2' else 1.15): tb.append(f'{n} wall toward the inside only {w_:.2f}')
    if b+c<5.4: tb.append(n+' bends too tightly')
    print(f'TIE {n} {k}: bridge {b}, clear {TG}, inner wall {w_:.2f}, inner radius {b+c:.1f}, mouths {2*((b+c+TG)**2-c*c)**.5:.1f} apart outside')
if tb: sys.exit('TIE SLOTS WRONG, build stopped: '+'; '.join(tb))
if lbad: sys.exit('LIP WRONG, build stopped: '+'; '.join(lbad))
if bad: sys.exit('GEARS WRONG, build stopped: '+'; '.join(bad))

q_=os.path.join(P,'bracket.part.txt')
if os.path.exists(q_): os.remove(q_)

# Light holder rails: catch behind the wall and in the holder, room to the wheels, plastic left beside the slots
_wh=V('wheel_d')/2; _ff,_ww=V('front'),V('wall')
_catch=17.4-15; _dove=min(15.6-15.0,12.7-12.1); _room=min(23.3-_wh, 23.2-_wh); _skin=-24.35-(-24.8)
print(f'LIGHT RAILS catch {_catch:.2f} mm behind the wall and {_dove:.2f} mm each side in the holder; {23.3-_wh:.2f} mm from the wheels; {_skin:.2f} mm of holder in front of the grooves')
_e=[]
if _catch<1.5: _e.append('rails catch too little behind the wall')
if _dove<0.5: _e.append('rails catch too little in the holder')
if 23.3-_wh<0.6: _e.append('rails too close to the wheels')
if _skin<0.42: _e.append('holder too thin in front of the grooves')
if V('rail_slot_deep')<1.6+0.2 or V('rail_slot_top')<17.4+0.2: _e.append('rails do not fit their slots')
if _e: raise SystemExit('LIGHT RAILS: '+'; '.join(_e))
