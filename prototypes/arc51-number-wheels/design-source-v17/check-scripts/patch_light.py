p='<scratch>/gen-e67d/gen.py'
t=open(p).read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a); t=t.replace(a,b)
r("[[-4.8 mm, 0]], [[-15 mm, 0], [-4.8 mm, 0]]","[[-3.8 mm, 0]], [[-15 mm, 0], [-3.8 mm, 0]]")
r("origin: [-4.8 mm, -9.5 mm, 0]","origin: [-3.8 mm, -9.5 mm, 0]")
r("let box_end = -2.2 mm","let box_end = -1.6 mm")
r('''  sketch point_plan on xz(-deep) { point = circle(d: 1.85 mm, center: [6.3 mm, -2.4 mm]) }
  point = cut(point_plan, depth: 2 mm)
  sketch led_plan on xz(22.7 mm) { led_hole = circle(d: s.led_d + 0.15 mm, center: [6.3 mm, -2.4 mm]) }
  led_hole = cut(led_plan, depth: 6 mm)
  frame led = place(origin: [6.3 mm, -17.3 mm, -2.4 mm]''','''  // why: the decimal point's LED goes right through, so that its tip touches the short white plug in the faceplate
  sketch led_plan on xz(-deep) { led_hole = circle(d: s.led_d + 0.15 mm, center: [6.3 mm, -2.4 mm]) }
  led_hole = cut(led_plan, depth: 8 mm)
  // Notch that the LED's rim sits in
  sketch notch_plan on xz(19.25 mm) { notch = rect(4.4 mm, 4.4 mm, center: [6.3 mm, -2.4 mm]) }
  led_notch = cut(notch_plan, depth: 3 mm)
  frame led = place(origin: [6.3 mm, -18.25 mm, -2.4 mm]''')
r("sketch plan on xz(22.7 mm) { dot","sketch plan on xz(-s.face_back) { dot")
r("dot = extrude(plan, s.face_t - s.face_back - 22.7 mm)","dot = extrude(plan, s.face_t)")
r("1.75 mm white PLA filament, 2.5 mm long","1.75 mm white PLA filament, 1.6 mm long")
r("point = circle(d: 1.9 mm, center: [6.3 mm, -2.4 mm])","// White paint on this hole's edge keeps the light in the plug\n    point = circle(d: 2 mm, center: [6.3 mm, -2.4 mm])")
r("rect(12 mm, 14.4 mm, center: [-10.7 mm, -19.4 mm]) }}","(rect(12 mm, 14.4 mm, center: [-10.7 mm, -19.4 mm]) & polygon({OUT}, corner: 5 mm)) }}",2)
r("feet = repeat(circle(d: 9 mm + 2 * foot), at: {pts(mot['a']['ears']+mot['b']['ears']+ce)}) }}","feet = repeat(circle(d: 9 mm + 2 * foot), at: {pts(mot['a']['ears']+mot['b']['ears']+ce)}) & polygon({OUT}, corner: 5 mm) }}")
open(p,'w').write(t)
g='<scratch>/cad-e67d/project'
import subprocess;subprocess.check_call(['python3','-I',p,g])
