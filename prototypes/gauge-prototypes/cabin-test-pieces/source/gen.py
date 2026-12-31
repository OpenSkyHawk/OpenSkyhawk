import re
A0='<scratch>/claude-0/a/00000000-0000-0000-0000-000000000000/scratchpad/artifact-files/79e00893-7e98-4915-ae45-07c480dd0ca4/project/'
P='<scratch>/cad-f783/project/'
t=open('<scratch>/claude-0/a/00000000-0000-0000-0000-000000000000/scratchpad/artifact-files/79e00893-7e98-4915-ae45-07c480dd0ca4/project/plain_rear.part.txt').read()
def rep(a,b,n=1):
    global t
    assert t.count(a)>=1,a
    t=t.replace(a,b)
rep('part "Rear half, plain" {\n  // An open ring for every gauge with no screen or drums. The gauge board closes its back and carries the motor',
    'part "Front section" {\n  // One unsplit piece at the panel. It holds the dial, the window ring and the lights. The split case screws on behind it')
rep('  let strap_y = 13 mm\n','  // why: four screws, two for each half of the case. They stand far enough out to clear the boards\n  let strap_x = 23.5 mm\n  let strap_y = 13.3 mm\n')
rep('ears = circle(d: 9 mm, center: [23 mm, strap_y]) + circle(d: 9 mm, center: [-23 mm, strap_y])',
    'ears = repeat(circle(d: 8.4 mm), at: mirrored([[strap_x, strap_y]], across: both))')
rep('insert_shape = circle(d: insert_d, center: [23 mm, strap_y]) + circle(d: insert_d, center: [-23 mm, strap_y])',
    'insert_shape = repeat(circle(d: insert_d), at: mirrored([[strap_x, strap_y]], across: both))')
i=t.index('  frame strap_insert_a'); j=t.index('  frame print_bed')
fr=''
for n,(sx,sy) in zip('abcd',[('','') ,('-',''),('','-'),('-','-')]):
    fr+=f'  frame strap_insert_{n} = place(origin: [{sx}strap_x, {sy}strap_y, rear_z + 0.1 mm], z: [0, 0, -1], x: [1, 0, 0])\n'
t=t[:i]+fr+t[j:]

# --- panel zone closed by a skirt on the bezel, screws through the panel
L=t.split('\n'); o=[]
for l in L:
    if re.match(r'  (sketch post_b_plan|posts_b =|sketch post_c_plan|posts_c =|// Joins each pair)',l): continue
    if l.startswith('  sketch post_a_plan'):
        l=l.replace('rect(30 mm, 2.4 mm','rect(30 mm, 3 mm')
        o.append("  // why: the bezel's skirt closes this zone, so there are no outer posts. These are a little wider for it")
    if l.startswith('  // The outer tube fills'):
        l="  // The outer tube centers the gauge in the panel's hole. The bezel's skirt comes down to meet it"
    if l.startswith('  sketch guide_low_plan'):
        l='  sketch guide_low_plan on xy(0) { guide_low = circle(d: rim.guide_d) - circle(r: tube_r - 0.3 mm) }'
    if l.startswith('  sketch outer_plan'):
        l='  sketch outer_plan on xy(min(1.6 mm, seat - 0.2 mm)) { guide_shape = circle(d: rim.guide_d) - circle(r: tube_r + 0.2 mm) }'
    l=l.replace('extrude(outer_plan, 5 mm - ','extrude(outer_plan, 3.3 mm - ')
    if l.startswith('  // Inserts for the four front screws'):
        l='  // Inserts for the four front screws, which pass through the panel itself'
    if l.startswith('  sketch post_plan on'):
        l='  sketch post_plan on xy(0) { post_shape = repeat(circle(d: rim.screw_insert_d), at: mirrored([[rim.screw_x, rim.screw_y]], across: both)) }'
    if l.startswith('  post_holes = cut(post_plan, both'):
        o.append('  post_holes = cut(post_plan, depth: 8 mm)')
        o.append('  sketch lead_plan on xy(0) { leads = repeat(circle(d: rim.screw_insert_d + 0.7 mm), at: mirrored([[rim.screw_x, rim.screw_y]], across: both)) }')
        l='  insert_leads = cut(lead_plan, depth: 0.5 mm)'
    o.append(l)
t='\n'.join(o)
t=re.sub(r'corners = .*','corners = repeat(circle(d: rim.screw_insert_d + 2 * rim.boss_wall), at: mirrored([[rim.screw_x, rim.screw_y]], across: both))',t)
open(P+'front_section.part.txt','w').write(t)

PARAMS='''  use front = part("front_section.part")
  use board = part("gauge_board.part")
  // Front of the motor board to the front of the main board
  param stack = 13.6 mm in 13..36 mm "Front board to rear board"
  // The radar altimeter has a third board between them. 0 is none
  param middle = 0 mm in 0..24 mm "Front board to middle board"
  // why: 5.4 for the tall capacitor and 2 of air
  param room = 7.5 mm in 7..14 mm "Room behind the rear board"
  param back_t = 2.6 mm in 2.4..4 mm "Back thickness"
'''
LETS='''  let main_z = -stack
  let main_back = main_z - board.board_t
  let floor_z = main_back - room
  let end_z = floor_z - back_t
'''
def half(which):
    low = which=='lower'
    s=f'''partdown 3
part "Case, {which} half" {{
  // {"Lower" if low else "Upper"} half of the case behind the front section. The boards are plugged together first, laid in the lower half, and closed in by the upper one
  // Height 0 is the front of the motor board. Prints standing on its closed back
  material "PETG"
  color "{'#5b626b' if low else '#77808a'}"
  made by print{'(multicolor: true, piece: "lower half")' if low else ''}
  or made by print(process: "SLS"), material "PA12"
{PARAMS}  param outer_d = 55.4 mm in 54..56 mm "Outside diameter"
  param bore_d = 46.4 mm in 45..47 mm "Inside diameter"
  // Above 0 where the pin rows are off the middle, as on the real boards
  param row_up = 0 mm in 0..1.3 mm "Pin rows, above the shaft"
  // Under the screw heads, from the front
  param screw_seat = 17.5 mm in 14..40 mm "Under the screw heads"
  param lap = 2 mm in 1..3 mm "Lip, height"
  // why: the lip can't bottom out and hold the halves open
  param lap_deep = 2.4 mm in 1.2..3.4 mm "Lip groove, depth"
  param lap_gap = 0.2 mm in 0.1..0.4 mm "Lip, play beside it"
{LETS}  // why: shallower than the thinnest board, so the four screws always grip the motor board's edge
  let rim_z = 1.35 mm - board.board_t
  let bore_r = bore_d / 2
  // The boards are 24.7 mm in radius
  let slot_r = 24.9 mm
  sketch plan on xy(end_z) {{ outline = offset(offset(circle(d: outer_d) + repeat(circle(d: 8.4 mm), at: mirrored([[front.strap_x, front.strap_y]], across: both)), 2 mm), -2 mm) }}
  body = extrude(plan, rim_z - end_z)
  // Wider beside the two rows of pins, for 2 mm of room
  sketch inside_plan on xy(floor_z) {{ inside = circle(r: bore_r) + (circle(r: 24.7 mm) & offset(rect(42.24 mm, 15.24 mm, center: [0, row_up]), 2 mm)) }}
  sketch inside_top on xy(5 mm) {{ inside = circle(r: bore_r) + (circle(r: 24.7 mm) & offset(rect(42.24 mm, 15.24 mm, center: [0, row_up]), 2 mm)) }}
  inside = cut(inside_top, depth: 5 mm - floor_z)
  // why: small parts and joints stand near the lower edge between the real boards
  sketch low_plan on xy(5 mm) {{ low_room = circle(r: 24.2 mm) & rect(27 mm, 12 mm, center: [0, -20 mm]) }}
  low_room = cut(low_plan, depth: 5 mm - main_z)
  sketch pocket_plan on xy(5 mm) {{ pocket = circle(r: slot_r) }}
  motor_pocket = cut(pocket_plan, depth: 5 mm + board.board_t)
  // Groove for the rear board. It rests on the lower step, and its front edge meets a 45 degree slope, which prints without supports
  sketch main_groove_plan on xz {{ groove = polygon([[20 mm, main_back - 0.1 mm], [slot_r, main_back - 0.1 mm], [slot_r, main_z + 0.3 mm], [slot_r - 4 mm, main_z + 4.3 mm], [20 mm, main_z + 4.3 mm]]) }}
  main_groove = cut(main_groove_plan, axis: y)
'''
    s=s.replace('  sketch inside_plan on xy(floor_z) { inside = circle(r: bore_r) + (circle(r: 24.7 mm) & offset(rect(42.24 mm, 15.24 mm, center: [0, row_up]), 2 mm)) }\n','')
    s+='MIDDLE'
    s+='''  // why: the boards have one short flat at the bottom. This key meets it, so they can't go in turned
  sketch key_plan on xy(floor_z) { key = circle(r: 25.5 mm) & rect(8 mm, 2 mm, center: [0, -25.5 mm]) }
  key = extrude(key_plan, rim_z - floor_z)
  screws = hole(body.start, at: mirrored([[front.strap_x, front.strap_y]], across: both), d: 2.9 mm)
  // The screw heads sit in deep wells, so 20 mm screws do for the cabin gauge
  sketch well_plan on xy(-screw_seat) { wells = repeat(circle(d: 5.6 mm), at: mirrored([[front.strap_x, front.strap_y]], across: both)) }
  wells = cut(well_plan, depth: 60 mm)
  // why: two thin steps let the printer bridge each well before the smaller hole starts, with no supports
  sketch bridge_a_plan on xy(0.2 mm - screw_seat) { bridge_a = repeat(rect(5 mm, 2.9 mm), at: mirrored([[front.strap_x, front.strap_y]], across: both)) }
  bridge_a = cut(bridge_a_plan, depth: 0.3 mm)
  sketch bridge_b_plan on xy(0.4 mm - screw_seat) { bridge_b = repeat(rect(2.9 mm, 2.9 mm), at: mirrored([[front.strap_x, front.strap_y]], across: both)) }
  bridge_b = cut(bridge_b_plan, depth: 0.4 mm)
'''
    if low:
        s+='''  // why: only as large as the 9-pin connector, 0.3 mm clear all round. The user asked for no more than that
  param plug_gap = 0.3 mm in 0.2..0.6 mm "Connector opening, clearance"
  sketch plug_plan on xy { plug_way = rect(24.9 mm + 2 * plug_gap, 5.75 mm + 2 * plug_gap, center: [0, -16.075 mm]) }
  sketch plug_cut_plan on body.start { plug_way = rect(24.9 mm + 2 * plug_gap, 5.75 mm + 2 * plug_gap, center: [0, 16.075 mm]) }
  plug_opening = cut(plug_cut_plan, depth: back_t + 1 mm)
  // why: the 2-pin jumper stands 8.5 mm behind the board, 1 mm more than the room there. This slot lets it slide down into place
  sketch jumper_plan on xy(main_back) { jumper_room = rect(5.9 mm, 25 mm, center: [-4.25 mm, -11.2 mm]) }
  jumper_room = cut(jumper_plan, depth: room + back_t - 0.8 mm)
  // The three power lights. Each has a shaft of its own to the back, and a clear rod stands loose in it
  use light = part("light_guide.part", stack: stack, room: room, back_t: back_t)
  // why: the step under the rear board would nearly touch the lights' solder, so it is cut away there
  sketch relief_plan on xy(main_back + 1 mm) { relief = circle(r: 24.6 mm) & rect(12 mm, 6 mm, center: [5 mm, -22 mm]) }
  relief = cut(relief_plan, depth: main_back + 1 mm - light.tip_z)
  sketch block_plan on xy(floor_z) { block = circle(r: 24.8 mm) & rect(13.4 mm, 5 mm, center: [6 mm, -21.95 mm]) }
  block = extrude(block_plan, light.tip_z - floor_z)
  LOFTS
  light_window = cut(import: light)
'''
        s=s.replace('  sketch plug_plan on xy { plug_way = rect(24.9 mm + 2 * plug_gap, 5.75 mm + 2 * plug_gap, center: [0, -16.075 mm]) }\n','')
        l='// Shafts, wider than the rods by an air gap\n'
        for n in range(3):
            l+=f'''  sketch shaft_low_{n} on xy(floor_z - 0.2 mm) {{ s = rect(light.rod + 2 * light.air, light.rod + 2 * light.air, center: [light.pad_x[{n}], light.base_y]) }}
  sketch shaft_high_{n} on xy(light.tip_z + 0.1 mm) {{ s = rect(light.rod + 2 * light.air, light.rod + 2 * light.air, center: [light.led_x[{n}], light.led_y]) }}
  shaft_{n} = cut(loft: [shaft_low_{n}, shaft_high_{n}])
'''
        s=s.replace('LOFTS\n',l)
    if low:
        s+='''  low_half = cut(above_plane, depth: 40 mm)
'''.replace('  low_half = cut(above_plane, depth: 40 mm)\n','''  sketch other_plan on xy(5 mm) { other = rect(90 mm, 50 mm, center: [0, 25 mm]) }
  other_half = cut(other_plan)
  // why: the lip only lines the halves up, and the screws hold them. Light through the seam doesn't matter behind the panel, the user said. Its sizes come from a lip that the user printed and tried
  sketch lip_plan on xy(end_z) { lip = polygon([[25 mm, -1 mm], [26.3 mm, -1 mm], [26.3 mm, lap - 0.4 mm], [26.07 mm, lap], [25.23 mm, lap], [25 mm, lap - 0.4 mm]]) + mirror(polygon([[25 mm, -1 mm], [26.3 mm, -1 mm], [26.3 mm, lap - 0.4 mm], [26.07 mm, lap], [25.23 mm, lap], [25 mm, lap - 0.4 mm]]), across: y) }
  lip = extrude(lip_plan, rim_z - end_z - 0.4 mm)
''')
    else:
        s+='''  sketch other_plan on xy(5 mm) { other = rect(90 mm, 50 mm, center: [0, -25 mm]) }
  other_half = cut(other_plan)
  // The step that the lower half's lip slides into
  sketch step_plan on xy(5 mm) { step = rect(26.3 mm + lap_gap - 24 mm, 2 * lap_deep, center: [(26.3 mm + lap_gap + 24 mm) / 2, 0]) + rect(26.3 mm + lap_gap - 24 mm, 2 * lap_deep, center: [-(26.3 mm + lap_gap + 24 mm) / 2, 0]) }
  step = cut(step_plan)
'''
    # air holes
    ys={'upper':'[[16 mm, 5 mm], [-16 mm, 5 mm], [16 mm, 9.5 mm], [-16 mm, 9.5 mm]]','lower':'[[16 mm, -4 mm], [-16 mm, -4 mm], [16 mm, -8.5 mm], [-16 mm, -8.5 mm]]'}[which]
    s+=f'''  sketch air_plan on xy(floor_z) {{ air = repeat(circle(d: 3 mm), at: {ys}) }}
  air_holes = cut(air_plan, depth: back_t)
  frame front_face = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame main_seat = place(origin: [0, 0, main_z], z: [0, 0, 1], x: [1, 0, 0])
  frame screw_right = place(origin: [front.strap_x, {'-' if low else ''}front.strap_y, -screw_seat], z: [0, 0, -1], x: [1, 0, 0])
  frame screw_left = place(origin: [-front.strap_x, {'-' if low else ''}front.strap_y, -screw_seat], z: [0, 0, -1], x: [1, 0, 0])
  frame print_bed = place(origin: [0, 0, end_z], z: [0, 0, -1], x: [1, 0, 0])
}}
'''
    return s
mid='''  sketch mid_groove_plan on xz { groove = polygon([[20 mm, -middle - board.board_t - 0.1 mm], [slot_r, -middle - board.board_t - 0.1 mm], [slot_r, -middle + 0.3 mm], [slot_r - 4 mm, -middle + 4.3 mm], [20 mm, -middle + 4.3 mm]]) }
  mid_groove = cut(mid_groove_plan, axis: y)
'''
for w in ('upper','lower'):
    b=half(w)
    # why two files: the altimeter alone has the middle groove
    c=b.replace('MIDDLE','')
    c=c.replace('  // The radar altimeter has a third board between them. 0 is none\n  param middle = 0 mm in 0..24 mm "Front board to middle board"\n','')
    open(P+f'case_{w}.part.txt','w').write(c)
    a=b.replace('MIDDLE','  // Groove for the middle board, made like the rear one\n'+mid).replace('The radar altimeter has a third board between them. 0 is none','The index board').replace('0 mm in 0..24 mm "Front board to middle','20 mm in 18..24 mm "Front board to middle')
    a=a.replace(f'part "Case, {w} half"',f'part "Altimeter case, {w} half"').replace('stack = 13.6 mm','stack = 34.6 mm').replace('screw_seat = 17.5 mm','screw_seat = 37.5 mm').replace('so 20 mm screws do for the cabin gauge','so 40 mm screws do')
    open(P+f'alt_case_{w}.part.txt','w').write(a)

g=f'''partdown 3
part "Light guide" {{
  // Clear windows for the three power lights, with the numbers 12, 5 and 3.3 on the back of the case, and a loose rod from each window to just above its light
  // Prints in one piece with the lower half, as its second filament. Height 0 is the front of the motor board
  material "Clear PETG" (density: 1270 kg/m3)
  color "#8fe3a0"
  made by print(multicolor: true, piece: "lower half")
{PARAMS.replace('  use front = part("front_section.part")'+chr(10),'').replace('  // The radar altimeter has a third board between them. 0 is none'+chr(10)+'  param middle = 0 mm in 0..24 mm "Front board to middle board"'+chr(10),'')}  param skin = 0.6 mm in 0.4..1 mm "Case in front of the windows"
  param rod = 2 mm in 1.6..2.2 mm "Rod, across"
  // why: air round a rod keeps more of the light in it than plastic against plastic would
  param air = 0.35 mm in 0.3..0.4 mm "Air round the rods"
  param tip_gap = 0.6 mm in 0.3..1.5 mm "Above the lights"
{LETS}  // The lights stand 0.8 mm off the back of the board, in the order 12 V, 5 V, 3.3 V as seen from the front
  let tip_z = main_back - 0.8 mm - tip_gap
  let led_x = [0.9 mm, 4.4 mm, 7.9 mm]
  let led_y = -20.55 mm
  // why: the lights are 3.5 mm apart, too close for readable numbers, so the rods lean apart
  let pad_x = [0.9 mm, 5.55 mm, 10.9 mm]
  let pad_y = -21.8 mm
  let base_y = -21.2 mm
  sketch pad_plan on xy(end_z + skin) {{ pads = rect(3.7 mm, 3.8 mm, center: [pad_x[0], pad_y]) + rect(2.8 mm, 3.8 mm, center: [pad_x[1], pad_y]) + rect(4.7 mm, 3.8 mm, center: [pad_x[2], pad_y]) }}
  pads = extrude(pad_plan, back_t - skin)
'''
for n in range(3):
    g+=f'''  sketch rod_low_{n} on xy(floor_z - 0.2 mm) {{ r = rect(rod, rod, center: [pad_x[{n}], base_y]) }}
  sketch rod_high_{n} on xy(tip_z) {{ r = rect(rod, rod, center: [led_x[{n}], led_y]) }}
  rod_{n} = loft([rod_low_{n}, rod_high_{n}])
'''
g+='''  // The numbers go through the skin and are flush with the back
  frame back_view = place(origin: [0, 0, end_z], z: [0, 0, -1], x: [-1, 0, 0])
  sketch number_plan on back_view { numbers = text("12", height: 2.6 mm, stroke: 0.52 mm, at: [-pad_x[0], pad_y - 1.3 mm], align: center) + text("5", height: 2.6 mm, stroke: 0.52 mm, at: [-pad_x[1], pad_y - 1.3 mm], align: center) + text("3.3", height: 2.6 mm, stroke: 0.52 mm, at: [-pad_x[2], pad_y - 1.3 mm], align: center) }
  numbers = extrude(number_plan, skin + 0.1 mm, down: true)
  frame front_face = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
'''
open(P+'light_guide.part.txt','w').write(g)

def asm(f,alt):
    t=open(P+f).read()
    t=t.replace('part("plain_rear.part"','part("front_section.part"')
    lines=t.split('\n'); out=[]
    pre='alt_' if alt else ''
    for l in lines:
        if re.match(r'\s*use (ring|can|low_ring) = ',l):
            if 'use can =' in l:
                p='row_up: 0 mm' if alt else 'row_up: 0.635 mm'
                out.append(f'  // The case behind the front section splits along the middle. Four long screws hold both halves to the front section')
                out.append(f'  use lower_half = part("{pre}case_lower.part", {p})')
                out.append(f'  use upper_half = part("{pre}case_upper.part", {p})')
                out.append(f'  use light = part("light_guide.part", stack: lower_half.stack)')
            continue
        if re.match(r'\s*joint (ring_on_rear|can_on|low_ring_on|can_screw_\d|can_insert_\d) = ',l):
            if 'ring_on_rear' in l:
                out+=['  joint lower_on = fixed(rear.back, lower_half.front_face, same_way: true)','  joint upper_on = fixed(lower_half.front_face, upper_half.front_face, same_way: true)','  joint light_on = fixed(lower_half.front_face, light.front_face, same_way: true)']
            if 'can_screw_0' in l:
                for k,(h,side,ins) in enumerate([('upper','right','a'),('upper','left','b'),('lower','right','c'),('lower','left','d')]):
                    out.append(f'  joint case_screw_{k} = fixed({h}_half.screw_{side}, case_screws[{k}].seat, same_way: true)')
                    out.append(f'  joint case_insert_{k} = fixed(rear.strap_insert_{ins}, case_inserts[{k}].seat, same_way: true)')
            continue
        l=re.sub(r'use can_(screws|inserts) = (.*)copies: 2\)',r'use case_\1 = \2copies: 4)',l)
        l=re.sub(r'fixed\(ring\.back, main_board\.pcb_front','fixed(lower_half.main_seat, main_board.pcb_front',l)
        l=re.sub(r'fixed\(low_ring\.back, main_board\.front','fixed(lower_half.main_seat, main_board.front',l)
        l=re.sub(r'fixed\(ring\.back, index_board\.front, same_way: true\)','fixed(rear.back, index_board.front, same_way: true, offset_a: place(origin: [0, 0, -lower_half.middle], z: [0, 0, 1], x: [1, 0, 0]))',l)
        l=l.replace('ring.length','lower_half.middle')
        out.append(l)
    t='\n'.join(out)
    # the original altimeter has screw + insert lengths already
    open(P+f,'w').write(t)
import shutil
A='<scratch>/claude-0/a/00000000-0000-0000-0000-000000000000/scratchpad/artifact-files/79e00893-7e98-4915-ae45-07c480dd0ca4/project/'
for f,a in (('cabin_gauge.asm.txt',False),('altimeter.asm.txt',True)):
    shutil.copy(A+f,P+f); asm(f,a)

SK='''  // Skirt through the panel's hole, down to the panel's white layer. The clear band goes on from there
  // why: the user wants the gauge closed all round where it passes the panel, and suggested that the bezel do it
  sketch skirt_plan on xy { skirt = circle(d: GG) - circle(d: gauge_d) }
  skirt = extrude(skirt_plan, 1.6375 mm, down: true)
'''
def sub(b,x,y):
    assert x in b,x
    return b.replace(x,y)
b=open(A0+'bezel.part.txt').read()
b=sub(b,'made by print(walls: 4, infill: 40)','made by print(multicolor: true, piece: "bezel")')
b=sub(b,"  screws = hole(ring_body.top",SK.replace('GG','guide_d')+"  screws = hole(ring_body.top")
i=b.index('  // The one hole that every gauge needs'); j=b.index('  // Inside the gauge: the ring')
b=b[:i]+'''  // The panel has one round hole for each gauge and four small ones for its screws, at 45 degrees
  // why: the user wants the screws to pass through the panel itself, not beside it in the big hole
  param panel_hole = 51.2 mm in 51..52 mm "Round hole through the panel"
  // The mounting screws. Everything round them follows these sizes
  // why: M4 is the project's standard for instrument bezels and gauge mounts, and the user wants the standard followed
  param screw_d = 4 mm in 3..4 mm "Mounting screws"
  param head_d = 8 mm in 5..9 mm "Their heads, across"
  param screw_insert_d = 5.6 mm in 3.8..5.8 mm "Their insert holes"
  param boss_wall = 1.8 mm in 1.4..2.5 mm "Wall round the inserts"
  // why: the user wants each head in the middle of its ear, and well clear of the window
  param head_rim = 2.1 mm in 1.5..3 mm "Bezel left round each head"
  let ear_r = head_d / 2 + head_rim
  let screw_r = view_d / 2 + 0.25 mm + ear_r
  let panel_screw_d = screw_d + 0.4 mm
'''+b[j:]
i=b.index('  // The rear half'); j=b.index('  let corner_r')
b=b[:i]+'''  // The skirt fills the hole, 0.15 smaller all round. The front section laps 2.1 mm behind the panel
  let guide_d = panel_hole - 0.3 mm
  let flange_d = 55.4 mm
  let screw_x = screw_r * sin(45 deg)
  let screw_y = screw_r * cos(45 deg)
'''+b[j:]
i=b.index('  // why: covers 0.85 mm of panel'); j=b.index('  // The panel has one round hole for each')
b=b[:i]+b[j:]
i=b.index('  let c = '); j=b.index('  ring_body = extrude')
b=b[:i]+"""  // Each corner is rounded about its screw, so the head sits in its middle. The sides bow out a little between them
  let c = screw_x + ear_r
  let bow_h = 0.2 mm
  let bow = (c * c + bow_h * bow_h) / (2 * bow_h)
  sketch plan on xy {
    side = path([-c, -c], arc([c, -c], radius: bow, way: ccw), arc([c, c], radius: bow, way: ccw), arc([-c, c], radius: bow, way: ccw), arc([-c, -c], radius: bow, way: ccw))
    outline = round(side, ear_r)
  }
"""+b[j:]
b=sub(b,'across: both), d: 2.4 mm)','across: both), d: panel_screw_d)')
b=re.sub(r'  let corner_r = .*\n','',b)
open(P+'bezel.part.txt','w').write(b)
b=open(A0+'cabin_bezel.part.txt').read()
b=sub(b,'made by print(walls: 4, infill: 40)','made by print(multicolor: true, piece: "bezel")')
b=sub(b,"  screws = hole(ring_body.top",SK.replace('GG','rim.guide_d')+"  screws = hole(ring_body.top")
b=sub(b,"so the bezel prints on its back with no supports","and it prints face down with no supports")
b=sub(b,"frame print_bed = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])","frame print_bed = place(ring_body.top, at: [0, 0])")
b=re.sub(r'param ear_w = .*','let ear_w = 2 * rim.ear_r',b)
b=re.sub(r'param tab_w = .*','let tab_w = 2 * rim.ear_r - 0.2 mm',b)
b=sub(b,'across: both), d: 2.4 mm)','across: both), d: rim.panel_screw_d)')
open(P+'cabin_bezel.part.txt','w').write(b)
b=open(A0+'bezel_screw.part.txt').read()
b=sub(b,'  sketch shank_plan','  param head_d = 5 mm in 3.8..9 mm "Head, across"\n  param head_h = 2 mm in 1.5..3.5 mm "Head, height"\n  sketch shank_plan')
b=sub(b,'disc = circle(d: 2 * thread)','disc = circle(d: head_d)')
b=sub(b,'thread = 2.5 mm in 2..3 mm','thread = 2.5 mm in 2..4 mm')
b=sub(b,'extrude(head_plan, 2 mm)','extrude(head_plan, head_h)')
open(P+'bezel_screw.part.txt','w').write(b)
open(P+'bezel_band.part.txt','w').write('''partdown 3
part "Clear band" {
  // The rear end of the bezel's skirt, in clear. It closes the gauge where it passes the panel, and lets its light through to the panel's white layer
  // Prints on top of the bezel, which lies face down, as its second filament
  // Height 0 is the back of the bezel, on the front of the panel
  material "Clear PETG" (density: 1270 kg/m3)
  color "#c9dbe0"
  made by print(multicolor: true, piece: "bezel")
  use rim = part("bezel.part")
  param stack_t = 7.9375 mm in 7.8..8 mm "Panel thickness, all layers together"
  // why: 0.3 short of the front section, so that a thin panel still lets the bezel sit down on it
  param foot = 3.15 mm in 3..4 mm "Lower end, above the back of the panel"
  sketch plan on xy(foot - stack_t) { band = circle(d: rim.guide_d) - circle(d: rim.gauge_d) }
  band = extrude(plan, stack_t - foot - 1.6375 mm)
  frame rear = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
for f in ('cabin_gauge.asm.txt','altimeter.asm.txt'):
    q=open(P+f).read()
    q=sub(q,'  use window = part(','  use bezel_band = part("bezel_band.part", stack_t: rear.stack_t)\n  use window = part(')
    q=sub(q,'  joint ring_on = fixed(','  joint band_on = fixed(bezel.rear, bezel_band.rear, same_way: true)\n  joint ring_on = fixed(')
    q=sub(q,'part("bezel_screw.part", thread: 2 mm, length: 16 mm, copies: 4)','part("bezel_screw.part", thread: bezel.screw_d, head_d: bezel.head_d, head_h: 0.775 * bezel.screw_d, length: 20 mm, copies: 4)')
    q=sub(q,'thread: 2 mm, outer: 3.2 mm, length: 3 mm','thread: bezel.screw_d, outer: bezel.screw_insert_d, length: 4 mm')
    q=q.replace('rear.insert_top - 0.1 mm','rear.insert_top').replace('bezel.screw_y, -0.1 mm]','bezel.screw_y, 0]')
    # the round bezel takes these sizes from the shared part
    if f.startswith('cabin'): q=q.replace('bezel.screw_d','rear.bezel_screw_d').replace('bezel.head_d','rear.bezel_head_d').replace('bezel.screw_insert_d','rear.bezel_insert_d')
    q=re.sub(r'(use case_screws = part\("bezel_screw.part", )',r'\1thread: 3 mm, head_d: 5.6 mm, head_h: 2.4 mm, ',q)
    q=re.sub(r'(use case_inserts = part\("bezel_insert.part", )',r'\1thread: 3 mm, outer: 4 mm, ',q)
    open(P+f,'w').write(q)
for f,name,mat,col,th in (('panel_back','Panel, black back layer','Black acrylic','#1b1c1e','1/8 inch'),('panel_white','Panel, white layer','White acrylic','#f3f2ee','1/8 inch'),('panel_face','Panel, faceplate','Two-ply acrylic','#26282b','1/16 inch')):
    open(P+f+'.part.txt','w').write(f'''partdown 3
part "{name}" {{
  // A piece of the panel, only to show the holes and what closes them. The two gauges stand as far apart as on the real panel
  material "{mat}" (density: 1190 kg/m3)
  color "{col}"
  made by laser
  use rim = part("bezel.part")
  param t = {th} in 1.5..3.4 mm "Thickness"
  param pitch = 67 mm in 60..100 mm "Gauge to gauge"
  sketch plan on xy {{
    one = circle(d: rim.panel_hole) + repeat(circle(d: rim.panel_screw_d), at: mirrored([[rim.screw_x, rim.screw_y]], across: both))
    outline = rect(pitch + 68 mm, 68 mm, center: [pitch / 2, 0], corner: 2 mm) - one - move(one, by: [pitch, 0])
  }}
  plate = extrude(plan, t)
  frame rear = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame top = place(origin: [0, 0, t], z: [0, 0, 1], x: [1, 0, 0])
}}
''')
open(P+'main.asm.txt','w').write('''partdown 3
assembly "Split gauge cases" {
  // Each gauge has one unsplit front section at the panel, and behind it a case in two halves. The bezel's skirt closes the gauge where it passes the panel
  use cabin = assembly("cabin_gauge.asm")
  use altimeter = assembly("altimeter.asm")
  // A piece of the panel with its three layers. Hide it to see the skirts
  use panel_back = part("panel_back.part")
  use panel_white = part("panel_white.part")
  use panel_face = part("panel_face.part")
  frame beside = place(origin: [panel_back.pitch, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  joint altimeter_on = fixed(beside, altimeter.rear.front, same_way: true)
  joint panel_on = fixed(cabin.rear.front, panel_back.rear, same_way: true)
  joint white_on = fixed(panel_back.top, panel_white.rear, same_way: true)
  joint face_on = fixed(panel_white.top, panel_face.rear, same_way: true)
}
''')

# case screws in M3, farther out
q=open(P+'front_section.part.txt').read()
q=sub(q,'param insert_d = 3.6 mm in 3.2..3.8 mm "M2.5 insert holes"','param insert_d = 4 mm in 3.8..4.4 mm "M3 insert holes"')
q=sub(q,'"M2.5 insert holes, depth"','"M3 insert holes, depth"')
q=sub(q,'  let strap_x = 23.5 mm\n  let strap_y = 13.3 mm\n','  let strap_x = 24.6 mm\n  let strap_y = 15 mm\n  let bezel_screw_d = rim.screw_d\n  let bezel_head_d = rim.head_d\n  let bezel_insert_d = rim.screw_insert_d\n')
q=sub(q,'circle(d: 8.4 mm)','circle(d: 9 mm)')
open(P+'front_section.part.txt','w').write(q)
for f in ('case_lower','case_upper','alt_case_lower','alt_case_upper'):
    q=open(P+f+'.part.txt').read()
    q=sub(q,'circle(d: 8.4 mm)','circle(d: 9 mm)')
    q=sub(q,'d: 2.9 mm)','d: 3.4 mm)')
    q=sub(q,'circle(d: 5.6 mm)','circle(d: 6.2 mm)')
    q=sub(q,'rect(5 mm, 2.9 mm)','rect(5.6 mm, 3.4 mm)')
    q=sub(q,'rect(2.9 mm, 2.9 mm)','rect(3.4 mm, 3.4 mm)')
    open(P+f+'.part.txt','w').write(q)

# --- M3 mounting screws and the slimmer bezels, 29 December
def edit(f,*ps):
    q=open(P+f).read()
    for a,b in ps: q=sub(q,a,b)
    open(P+f,'w').write(q)
q=open(P+'bezel.part.txt').read()
i=q.index('  // The mounting screws. Everything'); j=q.index("  // Inside the gauge: the ring")
q=q[:i]+'''  // The mounting screws. Everything round them follows these sizes
  // why: M3 suits this size of gauge, and the user has its inserts. A 4 mm hole for them is tested
  param screw_d = 3 mm in 2.5..4 mm "Mounting screws"
  param head_d = 5.6 mm in 4..9 mm "Their heads, across"
  param screw_insert_d = 4 mm in 3.2..5.8 mm "Their insert holes"
  param boss_wall = 1.8 mm in 1.4..2.5 mm "Wall round the inserts"
  // why: the heads must stand well clear of the window, in the middle of the corners
  param screw_at = 20 mm in 19.8..21.5 mm "Screws, sideways and up from the middle"
  param ear_r = 4.1 mm in 3.8..6.5 mm "Corner radius round each screw"
  let panel_screw_d = screw_d + 0.4 mm
'''+q[j:]
i=q.index('  let screw_x ='); j=q.index('  let glass_t')
q=q[:i]+'  let screw_x = screw_at\n  let screw_y = screw_at\n'+q[j:]
i=q.index('  // Each corner is rounded about'); j=q.index('  ring_body = extrude')
q=q[:i]+'''  // why: the real gauge is about 48 mm wide at the corners and bows out between them. 53 mm covers 0.9 mm of panel round the hole
  param middle_w = 53 mm in 52.6..55 mm "Width at the middle"
  // Each side is one long arc that runs smoothly into the round corners, which are centered on the screws
  let m = middle_w / 2
  let bow = (screw_x * screw_x + (m - screw_x) * (m - screw_x) - ear_r * ear_r) / (2 * (m - screw_x - ear_r))
  let k = bow - m
  let c = (sqrt(2 * bow * bow - k * k) - k) / 2
  sketch plan on xy {
    side = path([-c, -c], arc([c, -c], radius: bow, way: ccw), arc([c, c], radius: bow, way: ccw), arc([-c, c], radius: bow, way: ccw), arc([-c, -c], radius: bow, way: ccw))
    outline = round(side, ear_r)
  }
'''+q[j:]
open(P+'bezel.part.txt','w').write(q)
edit('cabin_bezel.part.txt',('let ear_w = 2 * rim.ear_r\n','let ear_w = rim.head_d + 3.4 mm\n'),('let tab_w = 2 * rim.ear_r - 0.2 mm','let tab_w = rim.head_d + 2.6 mm'))
q=open(P+'front_section.part.txt').read()
q=sub(q,'post_holes = cut(post_plan, depth: 8 mm)','post_holes = cut(post_plan, depth: 3.5 mm)')
q=re.sub(r'  // why: the outer pins of the connector.*\n  param row_pocket_y.*\n','',q)
q=re.sub(r'  sketch row_plan on.*\n  row_pocket = .*\n','',q)
open(P+'front_section.part.txt','w').write(q)
for f in ('cabin_gauge.asm.txt','altimeter.asm.txt'):
    edit(f,(', row_pocket_y: 0 mm',''),)
    q=open(P+f).read()
    q=re.sub(r'(use bezel_screws = .*?)length: 20 mm',r'\1length: 16 mm',q)
    q=re.sub(r'(use bezel_inserts = .*?)length: 4 mm',r'\1length: 3 mm',q)
    open(P+f,'w').write(q)
q=open(A0+'deflector.part.txt').read()
q=re.sub(r'  // Where it ends at the bottom.*\n  param low_y.*\n','',q)
q=re.sub(r'  sketch end_plan on.*\n  low_end = .*\n','',q)
open(P+'deflector.part.txt','w').write(q)

# --- room for printing error at the skirt, and the cable's plug as a part of its own
edit('bezel.part.txt',('part "Front half: bezel"','part "Square bezel"'),('// Front half of the drift gauge. It is trim','// It is trim'),
 ('0.15 smaller all round','0.25 smaller all round, so a print 0.2 mm too large in a hole 0.2 mm too small still goes in'),('let guide_d = panel_hole - 0.3 mm','let guide_d = panel_hole - 0.5 mm'))
edit('cabin_bezel.part.txt',('part "Cabin front half: round bezel"','part "Round bezel"'))
open(P+'stack_plug.part.txt','w').write('''partdown 3
part "9-pin connector" {
  // The project's 9-pin JST-XH, soldered to the back of the board. Height 0 is the board's back
  material "PA66" (density: 1140 kg/m3)
  color "#e8e2d0"
  bought
  designation "JST-XH 9-pin header, straight, for the board"
  sketch plan on xy { header = rect(24.9 mm, 5.75 mm, center: [0, 0.525 mm]) }
  header = extrude(plan, 7 mm, down: true)
  // The plug goes in here
  sketch room_plan on xy(-3 mm) { plug_room = rect(22.3 mm, 4.4 mm, center: [0, 0.525 mm]) }
  plug_room = cut(room_plan, depth: 5 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
open(P+'cable_plug.part.txt','w').write('''partdown 3
part "Cable's 9-pin plug" {
  // Goes in from behind once the case is closed. Height 0 is the back of the board
  material "PA66" (density: 1140 kg/m3)
  color "#f4f1e6"
  bought
  designation "JST-XH 9-pin plug with its 9 crimp contacts, for the cable"
  sketch plug_plan on xy(-3 mm) { plug = rect(22.3 mm, 4.4 mm, center: [0, 0.525 mm]) }
  plug = extrude(plug_plan, 6.8 mm, down: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
for f in ('cabin_gauge.asm.txt','altimeter.asm.txt'):
    edit(f,('  use plug = part("stack_plug.part")\n','  use plug = part("stack_plug.part")\n  use cable_plug = part("cable_plug.part")\n'),
     ('  joint plug_on =','  joint cable_plug_on = fixed(main_board.plug_seat, cable_plug.seat, same_way: true)\n  joint plug_on ='))
edit('stack_socket.part.txt',('designation "Pin socket row, 2.54 mm, straight"','designation "Pin socket row, 2.54 mm, {long:mm} mm long, pins {pin_l:mm} mm"')) if 'straight"' in open(P+'stack_socket.part.txt').read() else None
edit('stack_header.part.txt',('designation "Pin header row, 2.54 mm, straight"','designation "Pin header row, 2.54 mm, {long:mm} mm long"')) if 'straight"' in open(P+'stack_header.part.txt').read() else None
