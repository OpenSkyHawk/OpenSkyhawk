# Chanzon "5mm Plastic B" clips and separate 5 mm LEDs. Run once in the project folder
import json,re
P='<scratch>/'
def ed(f,L):
    s=open(f).read()
    for a,b in L:
        assert s.count(a)==1,(f,a[:90],s.count(a)); s=s.replace(a,b)
    open(f,'w').write(s)
open('led_clip.part.txt','w').write('''partdown 3
part "5 mm LED clip" {
  material "PA66"
  color "#1d1f21"
  // rough: weight is an estimate
  mass 0.3 g
  bought
  designation "LED clip, 5 mm, black plastic, Chanzon type B, 6.2 mm neck"

  // Sizes from the seller's drawing, good to 0.25 mm. Origin is at the plate front
  sketch rim_plan on xy { rim = circle(d: 7.9 mm) - circle(d: 5.1 mm) }
  rim = extrude(rim_plan, 0.63 mm)
  sketch neck_plan on xy { neck = circle(d: 6.2 mm) - circle(d: 5.1 mm) }
  neck = extrude(neck_plan, 1.6 mm, down: true)
  // Four fingers. Their shoulders catch behind the plate, and a groove inside holds the LED's base ring
  // rough: the shoulder's and the groove's distances are scaled off the drawing
  sketch finger_plan on xy(-1.5 mm) { fingers = circle(d: 6.2 mm) - circle(d: 5.1 mm) - spin(rect(1.5 mm, 1 mm, center: [3 mm, 0]), count: 4) }
  fingers = extrude(finger_plan, 1.7 mm, down: true)
  sketch catch_plan on xy(-3.15 mm) { catches = circle(d: 7.1 mm) - circle(d: 5.1 mm) - spin(rect(1.8 mm, 1 mm, center: [3.1 mm, 0]), count: 4) }
  catches = extrude(catch_plan, 1.1 mm, down: true)
  sketch groove_plan on xy(-4.2 mm) { groove = circle(d: 7.1 mm) - circle(d: 6 mm) - spin(rect(1.8 mm, 1 mm, center: [3.1 mm, 0]), count: 4) }
  groove = extrude(groove_plan, 1.2 mm, down: true)
  sketch tip_plan on xy(-5.35 mm) { tips = circle(d: 6.6 mm) - circle(d: 5.6 mm) - spin(rect(1.8 mm, 1 mm, center: [3.1 mm, 0]), count: 4) }
  tips = extrude(tip_plan, 0.72 mm, down: true)

  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
open('led.part.txt','w').write('''partdown 3
part "5 mm LED" {
  material "PMMA"
  color "#3ecf5a"
  // rough: weight is an estimate
  mass 0.3 g
  bought
  designation "LED, 5 mm round, green"

  // rough: usual sizes of a 5 mm LED, not measured. Origin is at the plate front, and the clip holds the base ring
  sketch ring_plan on xy(-4.25 mm) { ring = circle(d: 5.8 mm) - rect(1 mm, 6 mm, center: [-3 mm, 0]) }
  ring = extrude(ring_plan, 1 mm, down: true)
  sketch body_plan on xy(-4.25 mm) { lens = circle(d: 4.9 mm) }
  lens = extrude(body_plan, 7.6 mm)
  lens_round = fillet(edges(lens.end), 2.2 mm)
  // Legs, trimmed. The long one, +, is at +x
  sketch leg_plan on xy(-5.2 mm) { legs = repeat(rect(0.5 mm, 0.5 mm), at: [[-1.27 mm, 0], [1.27 mm, 0]]) }
  legs = extrude(leg_plan, 7.8 mm, down: true)
  color legs "#c9ccd0"

  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
com=('  // rough: LED holder hole is a guess; try 7.8, 8.0 and 8.2\n','  // rough: the clip\'s neck is 6.2 mm and its fingers 7.1 mm, from the seller\'s drawing. Try 6.4, 6.5 and 6.6\n')
par=('  param led_d = 8 mm in 7.6..8.4 mm "LED holder holes"','  param led_d = 6.5 mm in 6.2..6.9 mm "LED clip holes"')
ed('controls.part.txt',[com,par,
('center: [48.685 mm, 17.15 mm]) }\n  seats =','center: [48.685 mm, 17.15 mm]) + circle(d: 13.4 mm, center: [24.345 mm, 17.15 mm]) }\n  seats ='),
('  // Raised seats, 3 mm in all, where a switch has a locating pin\n','  // Raised seats, 3 mm in all, where a switch has a locating pin and where the LED clip grips\n'),
('  // LED holder\n','  // LED clip\n')])
ed('lights.part.txt',[com,par,
('center: [-11.025 mm, 24.7 mm]) }\n  seat_pad','center: [-11.025 mm, 24.7 mm]) + repeat(circle(d: 13.4 mm), at: row(from: [17.975 mm, 24.7 mm], to: [53.975 mm, 24.7 mm], count: 4)) }\n  seat_pad'),
("  // Raised seat, 3 mm in all, for the toggle's locating pin\n","  // Raised seats, 3 mm in all, for the toggle's locating pin and for the LED clips to grip\n"),
('  // why: 12 mm apart, so that the nuts behind don\'t touch\n','  // 12 mm apart, which leaves room for fingers\n')])
ed('p1_controls.asm.txt',[('  use led = part("led.part", plate_t: controls.face_t)\n','  use led_clip = part("led_clip.part")\n  joint led_clip_on = fixed(controls.led, led_clip.seat, same_way: true)\n  use led = part("led.part")\n')])
ed('p4_shiftbus.asm.txt',[('  use bus_leds = part("led.part", copies: 4, plate_t: lights.face_t)\n','  use bus_clips = part("led_clip.part", copies: 4)\n  joint bus_clips_on = fixed(lights.leds, bus_clips.seat, same_way: true)\n  use bus_leds = part("led.part", copies: 4)\n')])
# glow covers in Try it
t=json.load(open('try_it.tab.txt')); n=0
def walk(o):
    global n
    if isinstance(o,dict):
        if o.get('on')=='p1_controls.led' or str(o.get('on','')).startswith('p4_shiftbus.bus_leds'):
            if o.get('at')==[0,0,'2.6 mm'] and o['shapes'][0].get('ball'): o['at']=[0,0,'1.4 mm']; o['shapes'][0]['ball']=['5.4 mm','5.4 mm','4.6 mm']; n+=1
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
walk(t); print('glow covers',n); json.dump(t,open('try_it.tab.txt','w'),indent=1,ensure_ascii=False)
# guide scripts
s=open(P+'guide.py').read(); s=re.sub(r"(bus_leds\[\{i(?:\+1)?\}\]',-?1\.27,0,)-18",r"\g<1>-12",s)
a='The encoder and toggle go in from behind, and the four LEDs from the front.\\n"'; assert s.count(a)==1
s=s.replace(a,'The encoder and toggle go in from behind.\\n"\n"Push the four LED clips in from the front until they click. Then push each LED into its clip from behind until it snaps in. The LED also locks the clip.\\n"')
i=s.index("x=keep('Panel 4: fit the ShiftBus controls')"); b='Tighten the nuts on the front face for those two, and behind for the LEDs.'; print('nuts',s.count(b),i>0)
s=s.replace(b,"Tighten the encoder's and toggle's nuts on the front face."); open(P+'guide.py','w').write(s)
s=open(P+'pins.py').read(); s=s.replace("bus_leds[{i}]',1.27,0,-18)","bus_leds[{i}]',1.27,0,-12)"); open(P+'pins.py','w').write(s)
s=open(P+'more.py').read(); a="    for x in d['steps']:\n        for m in x.get('moves',[]):\n"; assert s.count(a)==1
s=s.replace(a,'''    x=S['Panel 1: fit the button and LED']; x['note']="Do these before their neighbors, while there is finger room.\\nButton: take off its ring nut, feed the wires through from the front, and tighten the nut from behind.\\nLED: push its plastic clip in from the front until it clicks. Then push the LED into the clip from behind until it snaps in. The LED also locks the clip."
    F=[0,-0.9397,0.342]; K=[0,0.9397,-0.342]
    x['moves']=[{"add":["p1_controls.button","p1_controls.led_clip"],"on":"p1_controls.controls","from":F},{"add":"p1_controls.led","on":"p1_controls.led_clip","from":K}]
    x=S['Panel 4: fit the ShiftBus controls']; x['moves']=[m for m in x['moves'] if m['add']!='p4_shiftbus.bus_leds']+[{"add":"p4_shiftbus.bus_clips","on":"p4_shiftbus.lights","from":F},{"add":"p4_shiftbus.bus_leds","on":"p4_shiftbus.lights","from":K}]
    d['flexible']+=['p1_controls.led_clip','p4_shiftbus.bus_clips']
    b0=d['before'][0] if isinstance(d['before'],list) else d['before']; L="LED holder barrel: under {controls.led_d as length:1}"
    assert L in json.dumps(b0,ensure_ascii=False)
    b0['note']=b0['note'].replace(L,"LED clip: its neck under {controls.led_d as length:1}, and its shoulder at least 3.1 mm behind its rim. The plate is 3 mm there")
'''+a); open(P+'more.py','w').write(s)
