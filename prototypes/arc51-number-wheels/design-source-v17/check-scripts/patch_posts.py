p='<scratch>/gen-e67d/gen.py'
t=open(p).read()
a=t.index("  // Webs that stiffen the tall posts of the lowest motor"); b=t.index("  // Socket for the end of the axle",a)
new='''  // Wall between the tall posts, under the lowest motor, and ribs from each to the housing's wall
  sketch web_plan on yz(-s.half_w + 1 mm) {{ web = stroke({pts(ce)}, width: rib_t) }}
  webs = extrude(web_plan, 38 mm)
  sketch brace_plan on yz(-s.half_w + 1 mm) {{ brace = rect(15 mm, rib_t, center: [55.5 mm, {ce[0][1]:.3f} mm]) + rect(rib_t, 6 mm, center: [{ce[1][0]:.3f} mm, -23.5 mm]) + rect(16 mm, 3.6 mm, center: [42 mm, -20.6 mm]) + rect(rib_t, 6 mm, center: [48 mm, -23.5 mm]) }}
  braces = extrude(brace_plan, 45 mm)
  // why: the tall posts stand clear above this half's edge, so sloping fins carry on up to the motor
  sketch fin_1_plan on xy({ce[0][1]:.3f} mm) {{ fin_1 = polygon([[4 mm, 50 mm], [4 mm, 61 mm], [5.6 mm, 61 mm], [17.4 mm, 54.8 mm], [17.4 mm, 50 mm]]) }}
  fin_1 = extrude(fin_1_plan, rib_t, both: true)
  sketch fin_2_plan on xy(-20.6 mm) {{ fin_2 = polygon([[4 mm, 35 mm], [4 mm, 50 mm], [5.6 mm, 50 mm], [17.4 mm, 39.8 mm], [17.4 mm, 35 mm]]) }}
  fin_2 = extrude(fin_2_plan, 3.6 mm, both: true)
  // Ribs from the short posts, to the sloping wall and to the wall between the tall posts
  sketch short_rib_plan on yz(-s.half_w + 1 mm) {{ short_ribs = stroke([[33 mm, 43.39 mm], [39 mm, 49.4 mm]], width: rib_t) + stroke([[37 mm, 6.55 mm], [45.1 mm, 2.77 mm]], width: rib_t) }}
  short_ribs = extrude(short_rib_plan, 19.6 mm)
  // Flared feet, so that no post meets the floor at a sharp corner
  sketch feet_plan on yz(-s.half_w + s.wall - 0.4 mm) {{ feet = repeat(circle(d: 9 mm + 2 * foot), at: {pts(mot['a']['ears']+mot['b']['ears']+ce)}) }}
  feet = extrude(feet_plan, foot, draft: 45 deg)
  // The feet must leave the motors' seats free
  sketch seats_plan on yz(-s.half_w + s.wall + 6 mm) {{ seats = repeat(circle(r: 14.3 mm), at: {pts([mot['a']['can'],mot['b']['can']])}) }}
  seats = cut(seats_plan, depth: 6 mm)
'''
t=t[:a]+new+t[b:]
t=t.replace("rect(8 mm, 14 mm, center: [28.2 mm, -15 mm], corner: 2 mm)","rect(8 mm, 14 mm, center: [25 mm, -7 mm], corner: 2 mm)")
h='''  color "#76857c"
\'\'\'+common(-1)'''
assert h in t
t=t.replace(h,'''  color "#76857c"
  param rib_t = 4 mm in 2.4..5 mm "Thickness of the posts' ribs"
  param foot = 3 mm in 1..4 mm "Flare at the foot of each post"
\'\'\'+common(-1)''')
open(p,'w').write(t)
