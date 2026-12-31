p='<scratch>/gen-e67d/gen.py'
t=open(p).read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
r('  param led_d = 3 mm in 2.8..3.2 mm "LED diameter"\n','''  param led_d = 3 mm in 2.8..3.2 mm "LED diameter"
  // rough: the circuit board doesn't exist yet. Its connectors, not its chips, set this size
  // why: boards under 100 x 100 mm are much cheaper to have made, so these stop at 95
  param board_w = 70 mm in 70..95 mm "Circuit board's width"
  param board_h = 50 mm in 50..95 mm "Circuit board's height"
  param board_t = 1.6 mm in 0.8..2 mm "Circuit board's thickness"
  param board_hole_in = 3.5 mm in 3..4 mm "From the board's edges to its screw holes"
  param board_gap = 5 mm in 4..10 mm "Space under the circuit board"
  // rough: a common M2 heat-set insert. Measure yours
  param small_insert_d = 3.6 mm in 3..4 mm "M2 insert's outside diameter"
  param small_insert_l = 4 mm in 2.5..4 mm "M2 insert length"
  param small_insert_hole = 3.2 mm in 2.8..3.6 mm "Hole that an M2 insert melts into"
''')
r("  let split = 5.8 mm\n","""  let split = 5.8 mm
  // Housing's flat back, and the bracket on it that carries the circuit board
  let back = 64 mm
  let bracket_t = 3.2 mm
  let board_y = back + bracket_t + board_gap
""")
r("  // Ribs from the short posts,","""  // Fin that stiffens the longest post the other way
  sketch fin_3_plan on xz(-49.646 mm) {{ fin_3 = polygon([[-s.half_w + 1 mm, 12.5 mm], [17.4 mm, 12.5 mm], [17.4 mm, 17.4 mm], [2 mm, 23.5 mm], [-s.half_w + 1 mm, 23.5 mm]]) }}
  fin_3 = extrude(fin_3_plan, rib_t, both: true)
  // Ribs from the short posts,""")
r("""  // Key for the axle's slot
  sketch key_plan on yz(-s.half_w + 1 mm) {{ key = rect(s.slot_w - 0.3 mm, 2 mm, center: [0, s.axle_d / 2 - 0.2 mm]) }}
  key = extrude(key_plan, 10.15 mm)
  // Way out for the wires in the axle
  sketch wires_plan on yz(-s.half_w + 4 mm) {{ wire_hole = rect(3.4 mm, 5.2 mm, center: [0, 0.8 mm], corner: 1 mm) }}
  wire_hole = cut(wires_plan, depth: 5 mm)
""","""  // Opening in the socket's side, where the wires leave the axle
  sketch turn_plan on yz(-29 mm) {{ turn_out = rect(4.4 mm, 5 mm, center: [0, 7 mm]) }}
  turn_out = cut(turn_plan, depth: 7.4 mm)
  // why: fills the axle's slot, so it keeps the axle from turning, and its slope turns the wires outward
  sketch ramp_plan on xz {{ ramp = polygon([[-s.half_w + 1 mm, -0.7 mm], [-31 mm, -0.7 mm], [-36 mm, 4.6 mm], [-s.half_w + 1 mm, 4.6 mm]]) }}
  ramp = extrude(ramp_plan, s.slot_w - 0.3 mm, both: true)
  // Low walls that lead the axle's wires along the floor, under the wheels
  sketch channel_plan on yz(-s.half_w + 1 mm) {{ channel = stroke([[5 mm, 14.4 mm], [27 mm, 3.1 mm]], width: 1.6 mm) + stroke([[6 mm, 6.4 mm], [25 mm, -3.4 mm]], width: 1.6 mm) }}
  channel = extrude(channel_plan, 7 mm)
""")
r(""" + rect(8 mm, 14 mm, center: [25 mm, -7 mm], corner: 2 mm) }}
  vents = cut(vents_plan, depth: 5 mm)
""",""" }}
  vents = cut(vents_plan, depth: 5 mm)
  // why: the one way out for all wires from inside. It is open at this half's edge, so the wires are laid in with their plugs on, and the other half closes it
  sketch exit_plan on place(origin: [0, 45.6 mm, 44.8 mm], z: [0, 0.70710678, 0.70710678], x: [1, 0, 0]) {{ exit = rect(40 mm, 24 mm, center: [4 mm, 0], corner: 6 mm) }}
  wire_exit = cut(exit_plan, both: true, depth: 12 mm)
  // Slots for cable ties: beside the way out, on the wall between the tall posts, and under the floor
  sketch exit_ties_plan on yz(-19.6 mm) {{ exit_ties = stroke([[45 mm, 35.4 mm], [55 mm, 45.4 mm]], width: 5 mm) + stroke([[38.5 mm, 41.9 mm], [48.5 mm, 51.9 mm]], width: 5 mm) }}
  exit_ties = cut(exit_ties_plan, depth: 2.6 mm)
  sketch web_ties_plan on yz(-25 mm) {{ web_ties = stroke([{w1a}, {w1b}], width: 2 mm) + stroke([{w2a}, {w2b}], width: 2 mm) }}
  web_ties = cut(web_ties_plan, depth: 3.6 mm)
  sketch floor_ties_plan on xy(-23.5 mm) {{ floor_ties = repeat(rect(2 mm, 3.6 mm), at: [[-16 mm, 27 mm], [-6 mm, 27 mm]]) }}
  floor_ties = cut(floor_ties_plan, depth: 5 mm)
  // Inserts that hold the circuit board's bracket sink into the case screws' bosses
  sketch bracket_plan on xz(-s.back) {{ bracket_holes = repeat(circle(d: s.insert_hole), at: [[-24 mm, 21.5 mm], [-6 mm, 21.5 mm], [-24 mm, -20 mm], [-6 mm, -20 mm]]) }}
  bracket_holes = extrude_cut
""")
# xz planes face -Y: a positive depth goes the way that the existing face_holes (cut from the front into +Y) go
r("  bracket_holes = extrude_cut\n","  bracket_holes = cut(bracket_plan, down: true, depth: 8 mm)\n")
r("ce=mot['c']['ears']\n","""ce=mot['c']['ears']
_u=(ce[0][0]-ce[1][0],ce[0][1]-ce[1][1]); _l=(_u[0]**2+_u[1]**2)**.5; _u=(_u[0]/_l,_u[1]/_l)
def _w(q,k): return pt((ce[1][0]+q*_u[0]+k*_u[1],ce[1][1]+q*_u[1]-k*_u[0]))
w1a,w1b,w2a,w2b=_w(12.2,-4),_w(12.2,4),_w(20.7,-4),_w(20.7,4)
""")
r("""  vents = cut(vents_plan, depth: 5 mm)
  // Room for the bodies and pins of the three encoders
  sketch encoder_plan on xy(-17.7 mm) {{ rooms = repeat(rect(12.8 mm, 8.4 mm, center: [0, -13.8 mm]), at: [[0, 0], [s.knob_gap, 0]]) }}""","""  vents = cut(vents_plan, depth: 5 mm)
  // Slots for a cable tie that holds the knobs' wires under the floor
  sketch floor_ties_plan on xy(-23.5 mm) {{ floor_ties = repeat(rect(2 mm, 3.6 mm), at: [[14 mm, 27 mm], [24 mm, 27 mm]]) }}
  floor_ties = cut(floor_ties_plan, depth: 5 mm)
  // Room for the bodies and pins of the three encoders
  sketch encoder_plan on xy(-17.7 mm) {{ rooms = repeat(rect(12.8 mm, 8.4 mm, center: [0, -13.8 mm]), at: [[0, 0], [s.knob_gap, 0]]) }}""")
r("w('main.asm','''partdown 3\n","""HOLES='[[s.board_hole_in - s.board_w / 2, s.board_h / 2 - s.board_hole_in], [s.board_w / 2 - s.board_hole_in, s.board_h / 2 - s.board_hole_in], [s.board_hole_in - s.board_w / 2, s.board_hole_in - s.board_h / 2], [s.board_w / 2 - s.board_hole_in, s.board_hole_in - s.board_h / 2]]'
w('bracket.part','''partdown 3
// why: a part of its own, since posts on the housing's back would print hanging in the air
part "Circuit board bracket" {
  use s = part("module.part")
  material "PETG"
  made by print(walls: 4, infill: 40, layer: 0.2 mm)
  color "#76857c"
  sketch plan on xz(-s.back) { plate = rect(s.board_w + 4 mm, s.board_h - 1 mm, corner: 4 mm) }
  plate = extrude(plan, s.bracket_t, down: true)
  sketch posts_plan on xz(-s.back - s.bracket_t + 0.5 mm) { posts = repeat(circle(d: 7 mm), at: '''+HOLES+''') }
  posts = extrude(posts_plan, s.board_gap + 0.5 mm, down: true)
  sketch inserts_plan on xz(-s.board_y) { insert_holes = repeat(circle(d: s.small_insert_hole), at: '''+HOLES+''') }
  insert_holes = cut(inserts_plan, down: true, depth: s.small_insert_l + 1.5 mm)
  sketch screws_plan on xz(-s.back) { screw_holes = repeat(circle(d: 3.4 mm), at: [[-24 mm, 21.5 mm], [-6 mm, 21.5 mm], [-24 mm, -20 mm], [-6 mm, -20 mm]]) }
  screw_holes = cut(screws_plan)
  // Air for the back of the board
  sketch air_plan on xz(-s.back) { air = repeat(slot(from: [0, -9 mm], to: [0, 9 mm], width: 6 mm), at: [[-15 mm, 0], [0, 0], [15 mm, 0]]) }
  air = cut(air_plan)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(plate.start, at: [0, 0])
}
''')
def con(n): return 2.5*(n-1)+4.9
def row(ns):
    L=sum(map(con,ns))+2.4*(len(ns)-1); a=-L/2; o=[]
    for n in ns: o.append((a+con(n)/2,con(n))); a+=con(n)+2.4
    return o
top='+'.join(f' rect({l:.2f} mm, 5.75 mm, center: [{a:.2f} mm, up]) ' for a,l in row([5,5,5]))
bot='+'.join(f' rect({l:.2f} mm, 5.75 mm, center: [{a:.2f} mm, -up]) ' for a,l in row([4,3,3,3]))
lef='+'.join(f' rect(5.75 mm, {l:.2f} mm, center: [-out, {a:.2f} mm]) ' for a,l in row([3,3,3]))
rig='+'.join(f' rect(5.75 mm, {l:.2f} mm, center: [out, {a:.2f} mm]) ' for a,l in row([7]))
w('board.part','''partdown 3
// rough: a stand-in for a circuit board that isn't designed yet. It shows the room that its plugs and chips need
part "Circuit board, placeholder" {
  use s = part("module.part")
  material "FR4" (density: 1850 kg/m3)
  bought
  designation "Circuit board to be designed, about 70 x 50 mm, with JST-XH connectors"
  color "#1f5a3a"
  let up = s.board_h / 2 - 1 mm - 2.875 mm
  let out = s.board_w / 2 - 1 mm - 2.875 mm
  let sx = s.board_w / 2 - s.board_hole_in
  let sz = s.board_h / 2 - s.board_hole_in
  let py = s.board_y
  let pt = s.board_t
  sketch plan on xz(-s.board_y) { plate = rect(s.board_w, s.board_h, corner: 1 mm) - repeat(circle(d: 2.4 mm), at: '''+HOLES+''') }
  plate = extrude(plan, s.board_t, down: true)
  // JST-XH connectors with their plugs in, 10 tall. Top: three motors. Left: three sensors. Bottom: lights and three knobs. Right: power and data
  sketch plugs_plan on xz(-s.board_y - s.board_t + 0.1 mm) { plugs ='''+top+'+'+bot+'+'+lef+'+'+rig+'''}
  plugs = extrude(plugs_plan, 10.1 mm, down: true)
  color plugs.sides + plugs.end "#e9e6da"
  // Two 8-channel motor drivers, two chips that feed them and two that read the knobs
  sketch chips_plan on xz(-s.board_y - s.board_t + 0.1 mm) { chips = repeat(rect(11.6 mm, 10.3 mm), at: [[-13 mm, 8 mm], [13 mm, 8 mm]]) + repeat(rect(10 mm, 6 mm), at: [[-18 mm, -7 mm], [-6 mm, -7 mm], [6 mm, -7 mm], [18 mm, -7 mm]]) }
  chips = extrude(chips_plan, 2.6 mm, down: true)
  color chips.sides + chips.end "#1b1c1e"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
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
P=lambda l:'['+', '.join(f'[{a} mm, {b} mm, {d} mm]' for a,b,d in l)+']'
J=(-6,46.5,43.6)
w('wires.part','''partdown 3
// Stand-in for the wires inside, laid along the way that they should take
part "Wires" {
  material "PVC" (density: 1400 kg/m3)
  bought
  designation "The wires inside: three motor cables and 12 thin wires from the axle"
  color "#8a3f3a"
  axle_wires = tube(path: '''+P([(-33.6,0,7.6),(-34.4,0,12.2),(-34.4,30,-3.4),(-34.4,37,-1.8),(-14,37.6,-1.2),(-13,43.2,13),(-10,44.6,27),J,(-6,52,49.5)])+''', d: 4.6 mm, bend: 2.5 mm)
  motor_a = tube(path: '''+P([(-18,50.5,28.5),(-13,50.5,36),J])+''', d: 4 mm, bend: 2.5 mm)
  motor_b = tube(path: '''+P([(-9,10,54.8),(-9,19,50.4),(-8,31,47.4),J])+''', d: 4 mm, bend: 2.5 mm)
  motor_c = tube(path: '''+P([(20.8,56.5,-6),(20.8,58.6,8),(18,54.1,17.6),(8,50.5,28),J])+''', d: 4 mm, bend: 2.5 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
q2=q
for x,z in [(-24,21.5),(-6,21.5),(-24,-20),(-6,-20)]:
    fr(f'insert_{q2}',(x,64,z),(0,1,0),(1,0,0)); j.append(f'  joint insert{q2}_on = fixed(insert_{q2}, inserts[{q2}].seat, same_way: true)')
    fr(f'bracket_{q2-q}',(x,67.2,z),(0,1,0),(1,0,0)); j.append(f'  joint bracket_screw{q2-q}_on = fixed(bracket_{q2-q}, bracket_screws[{q2-q}].seat, same_way: true)'); q2+=1
for k,(x,z) in enumerate([(-1,1),(1,1),(-1,-1),(1,-1)]):
    f.append(f'  frame small_{k} = place(origin: [{x} * board.sx, board.py, {z} * board.sz], z: [0, 1, 0], x: [1, 0, 0])')
    f.append(f'  frame board_screw_{k} = place(origin: [{x} * board.sx, board.py + board.pt, {z} * board.sz], z: [0, 1, 0], x: [1, 0, 0])')
    j.append(f'  joint small{k}_on = fixed(small_{k}, small_inserts[{k}].seat, same_way: true)')
    j.append(f'  joint board_screw{k}_on = fixed(board_screw_{k}, board_screws[{k}].seat, same_way: true)')
for p in ['bracket','board','wires']: j.append(f'  joint {p}_on = fixed(home, {p}.seat, same_way: true)')
w('main.asm','''partdown 3
""")
r('''inserts = part("insert.part", copies: 15)''','''inserts = part("insert.part", copies: 19)''')
r('''  use face_screws = part("screw.part", length: 16 mm, copies: 4)
''','''  use face_screws = part("screw.part", length: 16 mm, copies: 4)
  use bracket = part("bracket.part")
  use board = part("board.part")
  use bracket_screws = part("screw.part", length: 8 mm, copies: 4)
  use small_inserts = part("small_insert.part", copies: 4)
  use board_screws = part("small_screw.part", copies: 4)
  use wires = part("wires.part")
''')
r("  fit inserts_left = pressed","  fit bracket_threads = threaded(bracket_screws, inserts)\n  fit board_threads = threaded(board_screws, small_inserts)\n  fit small_inserts_in = pressed(small_inserts, bracket, by: 0.25 mm)\n  fit inserts_left = pressed")
open(p,'w').write(t)
