# Writes the test pieces into the working copy only. Every size comes from the gauge's own part files
P='<scratch>/cad-f783/test-pieces/project/'
def w(n,t): open(P+n,'w').write('partdown 3\n'+t)
CUT='''  sketch away_plan on xy(20 mm) { away = rect(80 mm, 120 mm, center: [cut_x - 40 mm, 0]) }
  away = cut(away_plan, depth: 90 mm)
'''
for h in ('lower','upper'):
    w(f'fit_case_{h}.part.txt',f'''part "Test: case corner, {h}" {{
  // The real {h} half, cut off beside its connector opening. Full height, so the real 20 mm screw fits
  material "PETG"
  made by print
  param row_up = 0.635 mm in 0..1.3 mm "Pin rows, above the shaft"
  use case = part("case_{h}.part", row_up: row_up)
  use front = part("front_section.part")
  param cut_x = 14 mm in 13.6..16 mm "Keeps what lies beyond"
  body = import(case)
'''+CUT+'''  frame front_face = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame main_seat = place(origin: [0, 0, case.main_z], z: [0, 0, 1], x: [1, 0, 0])
  frame screw = place(origin: [front.strap_x, '''+('-' if h=='lower' else '')+'''front.strap_y, -case.screw_seat], z: [0, 0, -1], x: [1, 0, 0])
  frame print_bed = place(origin: [20 mm, 0, case.end_z], z: [0, 0, -1], x: [1, 0, 0])
}
''')
w('fit_front.part.txt','''part "Test: front section" {
  // The cabin gauge's real front section, whole
  material "PETG"
  made by print
  use real = part("front_section.part", stack_t: 7.9375 mm, hollow: 8.975 mm, side_pocket_r: 23.85 mm, side_pocket_h: 19.7 mm)
  body = import(real)
  frame front = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame back = place(origin: [0, 0, real.rear_z], z: [0, 0, 1], x: [1, 0, 0])
  frame insert_a = place(origin: [real.strap_x, real.strap_y, real.rear_z + 0.1 mm], z: [0, 0, -1], x: [1, 0, 0])
  frame insert_b = place(origin: [real.strap_x, -real.strap_y, real.rear_z + 0.1 mm], z: [0, 0, -1], x: [1, 0, 0])
  frame print_bed = place(origin: [0, 0, real.rear_z], z: [0, 0, -1], x: [1, 0, 0])
}
''')
w('fit_skirt.part.txt','''part "Test: bezel skirt" {
  // The round bezel, cut off just in front of the panel and without its ears. The skirt is whole and at full depth, with its clear end in the same filament
  material "PETG"
  made by print
  use bezel = part("cabin_bezel.part")
  use band = part("bezel_band.part", stack_t: 7.9375 mm)
  use rim = part("bezel.part")
  param flange_t = 1.2 mm in 1..2.4 mm "What is left of the bezel"
  let depth = band.stack_t - band.foot
  body = import(bezel)
  sketch above_plan on xy(20 mm) { above = rect(90 mm, 90 mm) }
  above = cut(above_plan, depth: 20 mm - flange_t)
  sketch ears_plan on xy(20 mm) { ears = rect(90 mm, 90 mm) - circle(d: bezel.outer_d) }
  ears = cut(ears_plan, depth: 40 mm)
  sketch skirt_plan on xy(-1 mm) { skirt = circle(d: rim.guide_d) - circle(d: rim.gauge_d) }
  skirt = extrude(skirt_plan, depth - 1 mm, down: true)
  frame rear = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [0, 0, flange_t], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('fit_board.part.txt','''part "Test: board edge" {
  // A piece of a board's edge, to try in the case's groove until the real boards are here
  material "PETG"
  made by print
  use board = part("gauge_board.part")
  param cut_x = 14 mm in 13.6..16 mm "Keeps what lies beyond"
  let board_r = board.board_d / 2
  sketch plan on xy { shape = circle(r: board_r) & rect(20 mm, 34 mm, center: [cut_x + 10 mm, 0]) }
  body = extrude(plan, board.board_t, down: true)
  frame front = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(body.end, at: [18 mm, 0])
}
''')
L='''  param row_up = 0.635 mm in 0..1.3 mm "Pin rows, above the shaft"
  use case = part("case_lower.part", row_up: row_up)
  use light = part("light_guide.part", stack: case.stack)
  let low_z = light.end_z + light.skin
'''
w('fit_channel.part.txt','''part "Test: light channel" {
  // The real shaft and window of the 12 V light, cut out of the lower half. The thin skin with the number is left off, so the guide can go in from the back
  // The plate round it is only there to hold
  material "PETG"
  made by print
'''+L+'''  body = import(case)
  sketch low_plan on xy(low_z) { low = rect(90 mm, 90 mm) }
  low = cut(low_plan, depth: 20 mm)
  sketch high_plan on xy(20 mm) { high = rect(90 mm, 90 mm) }
  high = cut(high_plan, depth: 20 mm - light.tip_z)
  // Ends where the next shaft begins, and at the slot for the jumper
  let left = -1.25 mm
  let right = light.led_x[1] - light.rod / 2 - light.air
  sketch round_plan on xy(20 mm) { others = rect(90 mm, 90 mm) - rect(right - left, 8.4 mm, center: [(left + right) / 2, -23.7 mm]) }
  others = cut(round_plan, depth: 90 mm)
  sketch plate_plan on xy(low_z) { plate = rect(13 mm, 10 mm, center: [light.pad_x[0], light.pad_y - 0.6 mm]) - rect(3.7 mm, 3.8 mm, center: [light.pad_x[0], light.pad_y]) }
  plate = extrude(plate_plan, light.floor_z - low_z)
  frame front_face = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [light.pad_x[0], light.pad_y, low_z], z: [0, 0, -1], x: [1, 0, 0])
}
''')
w('fit_guide.part.txt','''part "Test: light guide, clear" {
  // The real rod and window of the 12 V light, without the number. Its foot is smaller by the rod's own air gap, so that it slides out again
  material "Clear PETG" (density: 1270 kg/m3)
  color "#8fe3a0"
  made by print
'''+L+'''  body = import(light)
  sketch low_plan on xy(low_z) { low = rect(90 mm, 90 mm) }
  low = cut(low_plan, depth: 20 mm)
  sketch others_plan on xy(20 mm) { others = rect(20 mm, 90 mm, center: [light.led_x[1] - light.rod / 2 - 0.3 mm + 10 mm, 0]) }
  others = cut(others_plan, depth: 90 mm)
  // Its upper edge follows the rod, so nothing overhangs
  let foot_low = light.pad_y - 1.9 mm + light.air
  let foot_top = light.base_y + light.rod / 2
  sketch foot_plan on xy(light.floor_z) { round = rect(12 mm, 12 mm, center: [light.pad_x[0], light.pad_y]) - rect(3.7 mm - 2 * light.air, foot_top - foot_low, center: [light.pad_x[0], (foot_top + foot_low) / 2]) }
  foot = cut(foot_plan, depth: 20 mm)
  frame front_face = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [light.pad_x[0], light.pad_y, low_z], z: [0, 0, -1], x: [1, 0, 0])
}
''')
w('fit_panel.part.txt','''part "Test: panel cut" {
  // One gauge's holes, with the same edge round them as the panel piece in the design has
  material "Black acrylic" (density: 1190 kg/m3)
  made by laser
  use panel = part("panel_back.part")
  use rim = part("bezel.part")
  sketch plan on xy {
    one = circle(d: rim.panel_hole) + repeat(circle(d: rim.panel_screw_d), at: mirrored([[rim.screw_x, rim.screw_y]], across: both))
    outline = rect(68 mm, 68 mm, corner: 2 mm) - one
  }
  plate = extrude(plan, 7.9375 mm)
  frame rear = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('main.asm.txt','''assembly "Cabin gauge test pieces" {
  use front = part("fit_front.part")
  use lower = part("fit_case_lower.part")
  use upper = part("fit_case_upper.part")
  use skirt = part("fit_skirt.part")
  use board_edge = part("fit_board.part")
  use channel = part("fit_channel.part")
  use guide = part("fit_guide.part")
  use panel = part("fit_panel.part")
  use screws = part("bezel_screw.part", thread: 3 mm, head_d: 5.6 mm, head_h: 2.4 mm, length: 20 mm, copies: 2)
  use inserts = part("bezel_insert.part", thread: 3 mm, outer: 4 mm, length: 3 mm, copies: 2)
  joint lower_on = fixed(front.back, lower.front_face, same_way: true)
  joint upper_on = fixed(front.back, upper.front_face, same_way: true)
  joint board_on = fixed(lower.main_seat, board_edge.front, same_way: true)
  joint panel_on = fixed(front.front, panel.rear, same_way: true)
  joint skirt_on = fixed(front.front, skirt.rear, same_way: true, offset_a: place(origin: [0, 0, 7.9375 mm], z: [0, 0, 1], x: [1, 0, 0]))
  joint channel_on = fixed(front.back, channel.front_face, same_way: true, offset_a: place(origin: [-60 mm, 0, 0], z: [0, 0, 1], x: [1, 0, 0]))
  joint guide_on = fixed(channel.front_face, guide.front_face, same_way: true)
  joint screw_0 = fixed(upper.screw, screws[0].seat, same_way: true)
  joint screw_1 = fixed(lower.screw, screws[1].seat, same_way: true)
  joint insert_0 = fixed(front.insert_a, inserts[0].seat, same_way: true)
  joint insert_1 = fixed(front.insert_b, inserts[1].seat, same_way: true)
}
''')
