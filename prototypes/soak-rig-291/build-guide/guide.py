import json,sys
P='<scratch>/'
def one(o):
    if isinstance(o,dict): return {k:one(v) for k,v in o.items()}
    if isinstance(o,list): return [r for r in(one(v) for v in o if not(isinstance(v,dict) and v.get('add') and all(isinstance(q,str) and q.endswith(('_plugs','_chips')) for q in(v['add'] if isinstance(v['add'],list) else [v['add']]))))]
    return re.sub(r'^(panel_group_[ab]|bridge|pdu)_(plugs|chips)$',r'\1',o) if isinstance(o,str) else o
import re
d=one(json.load(open(P+'build_it.base'))); T={x['title']:x for x in d['steps']}
mm=lambda *v:[f'{round(x,2)} mm' for x in v]
pt=lambda p,*v:[p,*mm(*v)]
row=lambda p,xs,y,z:[pt(p,x,y,z) for x in xs]
P4=[-3.81,-1.27,1.27,3.81]
SIG='1.4 mm'
ORG={'g':(40.91,148.877),'c':(21.363,95.174)}
def world(k,x,y,z):
    oy,oz=ORG[k]; return mm(x,oy+.9397*y+.342*z,oz-.342*y+.9397*z)
def w(c,a,b,dia=SIG,ends=("solder","solder"),via=None):
    o={"color":c,"d":dia,"from":a,"to":b,"ends":list(ends)}
    if via:o["via"]=via
    return o
PA=("attached","plug"); AS=("attached","solder"); SP=("solder","plug"); PP=("plug","plug")
V3,GN,CL,DA="white","black","yellow","blue"
COIL=["green","purple","gray","brown"]
c,g,s,l='p1_controls.','p2_gauges.','p3_displays.','p4_shiftbus.'
A,B='panel_group_a','panel_group_b'
Ap,Bp,Ac,Bc=A,B,A,B
J4={1:54.72,2:52.22,3:49.72,4:47.22,5:44.72,6:42.22,7:39.72}; J3={1:38.66,2:41.16,3:43.66,4:46.16,5:48.66,6:51.16,7:53.66}
def j11(b,ns): return [pt(b,88.52 if n%2 else 91.06,-49.3-2.54*((n-1)//2),10.1) for n in ns]
j4=lambda b,ns:[pt(b,J4[n],-8.04,9) for n in ns]
j3=lambda b,ns:[pt(b,J3[n],-68.33,9) for n in ns]
SRY={1:-39.66,2:-37.16,3:-34.66,4:-32.16,5:-29.66,6:-27.16,7:-24.66}
jsr=lambda ns:[pt(Bp,90.03,SRY[n],9) for n in ns]
grid=lambda x1,x5,ys:[(x1,y) for y in ys]+[(x5,y) for y in ys]
PGIN=grid(12.16,6.66,(-38.45,-42.65,-46.85,-51.05)); PGOUT=grid(12.23,6.73,(-17.3,-21.5,-25.7,-29.9))
BRIN=grid(12.48,6.98,(-34.32,-38.52,-42.72,-46.92)); BROUT=grid(12.56,7.06,(-13.17,-17.37,-21.57,-25.77))
PDOUT=grid(13.3,7.8,(-15.68,-19.88,-24.08,-28.28))
BUS=["red","red","orange","black","yellow","green","black","black"]
bus=lambda p,L:[pt(p,x,y,14.4) for x,y in L]
def string(leds,res,k,ends):
    n=f'{leds}['; L=lambda i,x:pt(f'{n}{i}]',x,0,-4)
    return [w("green",L(i,-1.27),L(i-1,1.27),'1.6 mm') for i in(4,3,2,1)]+[
      w("red",pt(res,-7.5,0,0),L(4,1.27),'1.6 mm'),
      w("red",pt(res,7.5,0,0),world(k,*ends[0]),'1.6 mm',("solder",),[world('g',58,14,45)] if k=='g' else None),
      w("black",L(0,-1.27),world(k,*ends[1]),'1.6 mm',("solder",))]
GE=[(59,15.5,20),(59,19,20)]; CE=[(49,16,44.2),(49,19.5,44.2)]
STR=("Turn each LED so that its long leg points to the side with the zip-tie post.\n"
"Start at the LED nearest that post. Solder one end of the 120 Ω resistor to its long leg, and a red wire to the resistor's other end. The resistor sits in line with the wire.\n"
"Join the five in a row with short wires, each short leg to the next LED's long leg. Solder a black wire to the last LED's short leg and bring it back to the post.\n"
"Slide the heat-shrink on before you solder each joint. Clip the spare legs.\n"
"Leave about 300 mm on the red and black wires.")
def step(title,note,**k): return {"title":title,"note":note,**k}
import re
AX={}
for ln in open(P+'vp.txt'):
    m=re.match(r'PLACES "main.asm#([^"]+)" \| "[^"]*" \| (\[.*)',ln)
    if m: AX[m[1]]=[json.loads(q) for q in m[2].split(' | ')]
def tail(pts,out):
    r_=[]
    for p,*v in pts:
        v=[float(str(q).split()[0]) for q in v]; v[2]+=out
        o,x_,y_,z_=AX[p]; r_.append(mm(*[o[i]+v[0]*x_[i]+v[1]*y_[i]+v[2]*z_[i] for i in range(3)]))
    return r_
def cable(col,pts,to,out=14):
    t_=tail(pts,out)
    return w(col,pts,t_,ends=("solder",)), w(col,t_,to,ends=("attached","plug"))
MX=s+'i2c_switch'; EX='expander_b'
SRY={1:-39.66,2:-37.16,3:-34.66,4:-32.16,5:-29.66,6:-27.16,7:-24.66}
R1=l+'shift_in[0]'; ST=l+'strip'
D1=cable(COIL,row(g+'driver_a',P4,-6.6,5.7),j11(Bc,[4,6,8,10]))
D2=cable(COIL,row(g+'driver_b',P4,-6.6,5.7),row(EX,P4,0,5.7))
D3=cable(COIL,row(g+'driver_c',P4,-6.6,5.7),row(ST,P4,0,25.6))
K1=cable([DA,CL,GN,V3],row(MX,[-14,-11.5,-9,-6.5],9,5.7),j4(Bp,[1,2,3,5]))
K2=cable(["green","gray"],row(EX,[6.4,8.9],-8.6,5.7),j4(Bp,[6,7]))
K3=cable([DA,CL,GN,V3],[pt(s+'display_c',17.8,y,-2.7) for y in P4],j3(Bp,[1,2,3,5]),-5)
K4=cable([CL,"green",DA,GN,V3,"gray","purple"],row(R1,[-9,-6.5,-4,-1.5,1,3.5,6],-8.6,5.7),[pt(Bp,90.03,SRY[n],9) for n in range(1,8)])
N=[]; add=N.append
def keep(t,**k):
    x=T[t]; x.update(k); add(x); return x
def rep(x,a,b):
    assert a in x['note'],(x['title'],a); x['note']=x['note'].replace(a,b)

add(step("Read first: wires and colors",
"Every wiring step lists the exact pins. Follow the pin numbers and the names printed on each module, not the place where a wire is drawn. The drawings show the route.\n"
"Wire: 18 AWG for the supply and bus power, 22 AWG for the motor drivers' 5 V and ground, 24 AWG for everything else.\n"
"Colors in the drawings: red is 12 V, orange is 5 V, white is 3.3 V, black is ground, blue is SDA, yellow is SCL. If you run out of a color, tag both ends with the pin name.\n"
"On a JST XH or Mini-Fit plug, the housing mirrors the board's header. Find pin 1 on the board first, crimp one cable, and check it end to end before you make the rest.\n"
"Never plug or unplug a wire with the power on. After each step, meter that 3.3 V and ground aren't shorted.",show=[c+"controls",g+"gauges",s+"displays",l+"lights"]))

x=keep('Panel 1: prepare the controls')
x['note']=("Start with this panel, since it tests every hole size. Solder a wire about 300 mm long to each leg listed, with heat-shrink over each joint, and tag it.\n"
"Each pot: hold it with the shaft toward you and the legs down. Left leg to ground, middle leg is the signal, right leg to 3.3 V.\n"
"Bend both pots' legs straight back, away from the panel, or trim about 4 mm off them. At full length the upper pot's legs almost touch the encoder below it.\n"
"Each encoder: the side with three legs is A, C, B. C goes to ground. If yours also has two legs on the other side, those are its push switch. Leave them empty.\n"
"5-position switch, the smaller one: its middle leg to ground, and one wire from each of positions 1 to 5. Put its stop ring under the nut for five positions, and the big switch's for twelve.\n"
"Toggle: middle terminal to ground, and one wire from one outer terminal.\n"
"Pushbutton: two pins are the switch, and the two marked + and - are its 3 V lamp. Wire all four. To check, meter across the switch pair: it beeps only while you press. Slide the ring nut over the wires from behind when you fit it.\n"
"5 mm LED: long leg is the signal, short leg to ground.\n"
"Join the ground wires into one, and the pots' 3.3 V wires into one.")
x=keep('Panel 1: solder the resistor ladder')
x['note']=("Look at the back of the big switch. Its 12 outer legs are numbered 1 to 12, and one more leg sits inside the ring. That one is the middle contact.\n"
"Use 11 leaded 1 kΩ, 1% resistors, one from each leg to the next. Put none between 12 and 1.\n"
"They are longer than the gap, so stand each on end: one lead along leg 1, then fold the other lead over and down to leg 2. Go on round to leg 12.\n"
"Solder each leg once, with both its leads on it. Let no bare lead touch another leg.\n"
"Leg 1 also gets the ground wire, leg 12 the 3.3 V wire, and the middle contact the signal wire. If the positions count backward, swap the two end wires.\n"
"Keep it all within about 12 mm behind the legs and 36 mm across.\n"
"Meter from ground to the middle contact: it should rise by about 1 kΩ per position, from 0 to 11 kΩ.")
x=keep('Panel 1: fit the five red LEDs',title='Panel 1: fit and wire the five red LEDs')
x['note']="Do this first, while the sockets are easy to reach.\nPush each LED in from behind, flat top first, until its base ring stops. Hold it with a dab of hot glue. "+STR
x['moves'].append({"add":c+"led_resistor","on":c+"controls","from":"+y"})
x['wires']=string(c+'label_leds',c+'led_resistor','c',CE)
SL="Slide a {} piece of heat-shrink along the wire until it covers the resistor and both its joints, then shrink it.\nCover the other joints the same way. No bare metal should show.\nMeter from the red wire to the black one: it must not be a short. To test the string, feed it 12 V from a current-limited supply set to 20 mA. All five should light evenly."
add(step("Panel 1: cover the resistor",SL.format('24 mm'),moves=[{"add":c+"led_sleeve","on":c+"controls","from":"+y"}]))
for t in('Panel 1: fit the button and LED','Panel 1: fit the pots and encoders','Panel 1: fit the switches'): keep(t)
x=keep('Panel 1: knobs and wires')
rep(x,"Label this panel's wires, leave about 300 mm to spare, and zip-tie","Check that every wire is tagged, then zip-tie")

keep('Panel 2: seat the gauge motors')
x=keep('Panel 2: fit and wire the five red LEDs')
x['note']="Push them in from behind and glue them, as on the first panel: two on each outer dial and one on the middle dial. "+STR
x['wires']=string(g+'mark_leds',g+'led_resistor','g',GE)
add(step("Panel 2: cover the resistor",SL.format('24 mm'),moves=[{"add":g+"led_sleeve","on":g+"gauges","from":"+y"}]))
keep('Panel 2: clamp the motors')
x=keep('Panel 2: wire and fit the motor drivers',title='Panel 2: solder the motors to their drivers')
x['note']=("Each motor has two coils with two pins each. Meter to find the pairs: the two pins of one coil read a few hundred ohms, and pins of different coils read open.\n"
"Solder one coil's two pins to OUT1 and OUT2, and the other coil's to OUT3 and OUT4. Never split a pair.\n"
"On each driver, join EEP to VCC with a short wire. Leave ULT unconnected.\n"
"Cover each motor pin with heat-shrink. Stick each driver over its motor on 4 mm foam, labels to the rear and clear of the motor pins, and zip-tie it through the four slots.\n"
"If a needle later turns the wrong way, swap IN1 and IN2 on that driver.")
x['wires']=[w(COIL,[pt(f'{g}motors[{i}]',px,py,-14.6) for px,py in((-11.27,-2.5),(-11.27,-9.5),(11.27,-9.5),(11.27,-2.5))],row(f'{g}driver_{n}',P4,6.6,5.7)) for i,n in enumerate('abc')]
add(step("Panel 2: solder the drivers' input wires",
"Solder four 24 AWG wires, about 400 mm long, to IN1, IN2, IN3 and IN4 on each driver.\n"
"Left gauge, marked GPIO: the four wires get single contacts for board B's J11. Tag them PA0, PA1, PA2 and PA3 in that order.\n"
"Middle gauge, marked MCP: leave the ends bare. Tag them B0, B1, B2 and B3 in that order. They get soldered to board B's port expander later.\n"
"Right gauge, marked 595: put them on a 4-pin XH plug, IN1 on pin 1 to IN4 on pin 4. Label it P4. The two plugs fit each other's headers, so check the labels each time.\n"
"Leave VCC and GND for the 5 V step. VCC is the 5 V motor supply: never give it 12 V.\n"
"Zip-tie the wires to the post at the panel's edge.",show=[g+"driver_a",g+"driver_b",g+"driver_c"],wires=[D1[0],D2[0],D3[0]]))
x=keep('Panel 2: press on the needles')
x['note']+="\nThe right gauge doesn't find its zero by itself, so expect to set its needle again at the first power-up."

x=keep('Panel 3: fit the displays')
x=keep('Panel 3: fit the two modules',title='Panel 3: solder the displays and modules')
x['note']=("Stick the I2C switch and the port expander to the retainer's back on 4 mm foam, pins to the rear, and zip-tie them. Stick the small perfboard strip beside them, with a 4-pin XH header on it labeled P3.\n"
"Left display, 0.91 inch: SDA to SD0 and SCL to SC0 on the switch.\n"
"Middle display, 1.3 inch: SDA to SD1 and SCL to SC1. The switch counts from 0, and the panel's labels match it.\n"
"Port expander to the P3 header: GPB0 to pin 1, GPB1 to pin 2, GPB2 to pin 3, GPB3 to pin 4.\n"
"I2C switch: VIN to 3.3 V, GND to ground, A0, A1 and A2 to ground, RST to 3.3 V.\n"
"Port expander: VCC to 3.3 V, GND to ground, A0, A1 and A2 to ground, RESET to 3.3 V.\n"
"Join SDA to SDA and SCL to SCL between the switch and the expander.\n"
"Both displays' VCC to 3.3 V and GND to ground. Check each display's pin order, since some put GND first and others VCC.\n"
"Check that no screw tip or solder joint touches a module.")
MX=s+'i2c_switch'; EX='expander_b'
x['wires']=[w([V3,GN,CL,DA],[pt(s+'display_a',-17.8,y,-2.7) for y in P4],row(MX,P4,9,5.7)),
 w([V3,GN,CL,DA],row(s+'display_b',P4,14.75,-4.6),row(MX,P4,-9,5.7)),
 w(COIL,row(EX,P4,8.6,5.7),row('link_strip',P4,-6.5,5.7)),
 w([V3,GN,CL,DA],row(MX,[5,7.5,10,12.5],9,5.7),row(EX,P4,-8.6,5.7))]
add(step("Panel 3: make its two board cables",
"Cable 1 joins the I2C switch and the port expander to board B. Put an 8-pin XH plug on it and label it B I2C1:\n"
"Pin 1: SDA. Pin 2: SCL. Pin 3: ground. Pin 5: 3.3 V. Pin 6: the expander's INTA. Pin 7: its INTB. Leave pins 4 and 8 empty.\n"
"Cable 2 comes from the right display, marked DIRECT. Put an 8-pin XH plug on it and label it B I2C2:\n"
"Pin 1: SDA. Pin 2: SCL. Pin 3: ground. Pin 5: 3.3 V. Leave the rest empty.\n"
"Don't join the two cables' SDA or SCL wires. All three displays share one address, so they must stay apart.\n"
"Leave about 300 mm on each and zip-tie them at the retainer.",show=[MX,EX,s+"display_c"],wires=[K1[0],K2[0],K3[0]]))

x=keep('Panel 4: fit the ShiftBus controls')
x['note']=("Solder on the wires first, about 150 mm long.\n"
"Encoder: A, C and B, with C to ground. Toggle: middle terminal to ground, and one wire from each outer terminal. LEDs: the long leg is the signal, and join all four short legs to ground.\n"
"The encoder and toggle go in from behind.\n"
"Push the four LED clips in from the front until they click. Then push each LED into its clip from behind until it snaps in. The LED also locks the clip.\n"
"The toggle lies on its side, so it throws left and right. That keeps its body inside the panel.\n"
"Tighten the encoder's and toggle's nuts on the front face.")
keep('Panel 4: knob')
x=T['Panel 4: fit the shift register modules']; mv=x['moves']
R1,R2,O1,O2,ST=l+'shift_in[0]',l+'shift_in[1]',l+'shift_out[0]',l+'shift_out[1]',l+'strip'
def names(m): return m['add'] if isinstance(m['add'],list) else [m['add']]
car=[m for m in mv if l+'carrier' in names(m) or l+'carrier_screws' in names(m)]; mods=[m for m in mv if m not in car]
add(step('Panel 4: solder the shift registers',
"Stick two red 74HC165 input modules and one purple 74HC595 output module to the back of the carrier on 4 mm foam. The other 74HC595 goes on the front, beside the perfboard strip. Zip-tie each. Mark them IN 1, IN 2, OUT 1 and OUT 2.\n"
"All four modules: VCC to 3.3 V, GND to ground. They never get 5 V.\n"
"Clock: join CLK on IN 1 and IN 2 to SRCLK on OUT 1 and OUT 2.\n"
"Load: join SH/LD on IN 1 and IN 2. Latch: join RCLK on OUT 1 and OUT 2.\n"
"Input chain: IN 2's QH to IN 1's SER. IN 2's own SER to ground. CE on both to ground.\n"
"Output chain: OUT 1's QH' to OUT 2's SER. OE on both to ground, SRCLR on both to 3.3 V.\n"
"Some modules join a few of these pins already, and some use other names. Check yours with a meter.\n"
"Add no resistors to the clock, load and latch wires. The board already has them.",
moves=mods,wires=[w([V3,GN,CL,"gray"],row(R1,P4,-8.6,5.7),row(R2,P4,-8.6,5.7)),
 w([V3,GN,CL,"gray"],row(R2,[x_+8 for x_ in P4],-8.6,5.7),row(O1,P4,-7.8,5.7)),
 w([V3,GN,CL,"gray"],row(O1,P4,7.8,5.7),row(O2,P4,7.8,5.7))]))
add(step('Panel 4: solder the strip, controls and LEDs',
"The strip holds the 10 kΩ pull-ups, the four LED resistors and a 4-pin XH header labeled P4. Keep the header's plug side clear.\n"
"Pull-ups: all 16 inputs, A to H on IN 1 and IN 2, each get 10 kΩ to 3.3 V. Skip them if your modules have their own.\n"
"Encoder: A to IN 1's input A, B to IN 1's input B, C to ground.\n"
"Toggle: one outer terminal to IN 2's input A, the other to IN 2's input B, middle to ground.\n"
"Leave IN 1's input E with only its pull-up. The firmware expects a home switch there, and this rig has none.\n"
"LEDs, each through its own 1 kΩ resistor: 1 to OUT 1's QA, 2 to OUT 1's QB, 3 to OUT 2's QA, 4 to OUT 2's QB.\n"
"P4 header: OUT 1's QE to pin 1, QF to pin 2, QG to pin 3, QH to pin 4. Use the output QH, not the chain pin QH'.",
show=[l+"strip",l+"bus_encoder",l+"bus_toggle",l+"bus_leds"],wires=[
 w([CL,DA,GN],[pt(l+'bus_encoder',x_,-7,-11) for x_ in(-2.5,2.5,0)],row(R1,[-3.81,-1.27,1.27],8.6,5.7)),
 w([CL,DA,GN],[pt(l+'bus_toggle',0,y,-28) for y in(-10,10,0)],row(R2,[-3.81,-1.27,1.27],8.6,5.7)),
 w(COIL,row(O2,P4,-7.8,5.7),row(ST,P4,-7.5,5.7)),
 w(["green"]*4,row(ST,P4,7.5,5.7),[pt(f'{l}bus_leds[{i}]',1.27,0,-12) for i in range(4)])]
 +[w(GN,pt(f'{l}bus_leds[{i}]',-1.27,0,-12),pt(f'{l}bus_leds[{i+1}]',-1.27,0,-12)) for i in range(3)]))
add(step('Panel 4: make its board cable and close it up',
"Put a 7-pin XH plug on the cable to board B and label it B SR:\n"
"Pin 1: the clock wires. Pin 2: OUT 1's SER. Pin 3: IN 1's QH. Pin 4: ground. Pin 5: 3.3 V. Pin 6: the load wires. Pin 7: the latch wires.\n"
"Meter every wire end to end, and 3.3 V to ground for a short.\n"
"Hold the carrier's posts to the panel's back and drive four M3 screws in from the front until snug.\n"
"Leave about 300 mm of cable and zip-tie it at the post behind the panel.",moves=car,wires=[K4[0]]))

x=keep('Stand: fit the boards to the walls')
rep(x,"Board A goes on the right wall, seen from the front, and board B on the left.","Board A goes on the right wall, seen from the front, and board B on the left. Board B must be a 0.2.0 board, because only that one has J_SR. Board A can be 0.1.0 or 0.2.0.")
add(step("Stand: solder board A's strip and modules",
"The strip holds these parts:\n"
"10 kΩ from 3.3 V to each of 11 inputs: GPA0, GPA1, GPA2 and GPB0 to GPB4 on the port expander, and PA2, PA3 and PA4 on J11.\n"
"Three filters: a 1 kΩ resistor in line, then 100 nF from its board side to ground. One each for PA0, PA1 and the analog module's A0.\n"
"1 kΩ in line for the pushbutton's lamp, and 1 kΩ in line for the 5 mm LED.\n"
"Port expander: VCC and RESET to 3.3 V. GND, A0, A1 and A2 to ground.\n"
"Analog module: VDD to 3.3 V. GND and ADDR to ground.\n"
"Cable A I2C1, an 8-pin XH plug from the port expander. Pin 1: SDA. Pin 2: SCL. Pin 3: ground. Pin 5: 3.3 V. Pin 6: INTA. Pin 7: INTB.\n"
"Cable A I2C2, an 8-pin XH plug from the analog module. Pin 1: SDA. Pin 2: SCL. Pin 3: ground. Pin 5: 3.3 V.",
show=["pull_ups","expander_a","analog_in",A],wires=[
 w([V3,GN,"green"],row('pull_ups',[-10,-7.5,-5],-5,5.6),row('expander_a',[-3.81,-1.27,1.27],8.6,5.6)),
 w([V3,GN,"green"],row('pull_ups',[5,7.5,10],-5,5.6),row('analog_in',[-3.81,-1.27,1.27],7,5.6)),
 w([DA,CL,GN,V3,"green","gray"],row('expander_a',[-6.3,-3.8,-1.3,1.2,3.7,6.2],-8.6,5.6),j4(Ap,[1,2,3,5,6,7]),ends=SP),
 w([DA,CL,GN,V3],row('analog_in',P4,-7,5.6),j3(Ap,[1,2,3,5]),ends=SP)]))
add(step("Load and check the firmware, before the covers go on",
"The covers hide the programming headers, so do this now. Power one board at a time from a current-limited bench supply, with no panel plugged in. On the ST-Link, leave its 3.3 V wire off while the board has its own power.\n"
"Board A is node 1 and board B is node 2. From the firmware branch's Firmware/Examples/SoakRig folder, run “pio run -d BoardA -t bootstrap” for a blank board, or “-t upload” for one that already has the bootloader. Do the same with BoardB. This writes each board's node number too.\n"
"Board A waits forever at startup if its analog module isn't connected, so plug in A I2C2 before you power it.\n"
"Check that the power board and both halves of the Bridge already run their own firmware.\n"
"To watch a board start, connect a USB-serial adapter to J_DIAG at 115200 baud: pin 1 is the board's RX, pin 2 its TX, pin 3 ground.\n"
"A single board on its own shows an error light, because nothing answers on the CAN bus. That is normal here.",show=[A,B,"bridge","pdu"]))
x=keep('Stand: fit the Bridge and power board to the deck')
rep(x,"Check its two fuses","If the power board is a 0.2.0, check that it has the ground wire fix at C21 and C22.\nCheck its two fuses")
for t in('Stand: join the walls with the panel frame','Stand: stick on the rubber feet','Stand: screw on the base frame','Stand: put in the power supply','Stand: fit the deck','Mount the controls panel','Mount the gauges panel','Mount the displays panel','Mount the ShiftBus panel'): keep(t)

LOOP="Leave a loose loop, so that the panel can come off and lie face down in front of the rig. "
def lead(k,E,brd,dx): return [w(cc,world(k,*e),pt(brd,68.46,y,14.4),'1.6 mm',("attached","plug"),[world(k,e[0]+dx*i,36,e[2]-2)]) for i,(cc,e,y) in enumerate((("red",E[0],-8.01),("black",E[1],-13.51)))]
add(step("Connect the controls panel to board A",
"Mains cord out. "+LOOP+"\n"
"J11 on board A takes a 2 × 7 housing:\n"
"Pins 1 and 2: 3.3 V. Pins 13 and 14: ground.\n"
"Pin 3, PB0: the pushbutton lamp's +, through its 1 kΩ on the strip.\n"
"Pin 4, PA0: pot 1, through its filter. Pin 6, PA1: the 12-position ladder, through its filter.\n"
"Pin 8, PA2: encoder 1's A. Pin 10, PA3: its B. Pin 12, PA4: the pushbutton switch. These three also go to their pull-ups.\n"
"Leave pins 5, 7, 9 and 11 empty.\n"
"Port expander: encoder 2's A to GPA0 and B to GPA1, the toggle to GPA2, positions 1 to 5 of the small rotary switch to GPB0 to GPB4, and GPB7 through 1 kΩ to the 5 mm LED.\n"
"Analog module: pot 2 to A0, through its filter.\n"
"LED string to J_BL1: red to pin 1, which is +12 V, and black to pin 2. Put a 0.5 A inline fuse in the red wire, right by the plug. Pin 2 is a switched return, not ground, so join it to nothing else.",
show=[c+"controls",A,"right_wall"],wires=lead('c',CE,Ap,3)+[
 w(["green"],c+'pots[0]',j11(Ac,[4])[0],ends=PA),
 w("green",c+'twelve_way',j11(Ac,[6])[0],ends=PA),
 w(["green","purple"],c+'encoders[0]',j11(Ac,[8,10]),ends=PA),
 w(["gray","brown"],c+'button',j11(Ac,[12,3]),ends=PA),
 w([V3,GN],c+'pots[0]',j11(Ac,[1,13]),ends=PA),
 w(["green","purple"],c+'encoders[1]',row('expander_a',[-9,-6.5],8.6,5.6),ends=AS),
 w("gray",c+'toggle',pt('expander_a',8.5,8.6,5.6),ends=AS),
 w(["green","purple","gray","brown","blue"],c+'eight_way',row('expander_a',[2.5,3.7,4.9,6.1,7.3],8.6,5.6),ends=AS),
 w("green",c+'led',pt('pull_ups',0,5,5.6),ends=AS),
 w("green",c+'pots[1]',pt('analog_in',5,7,5.6),ends=AS)]))
add(step("Connect the gauges panel",
"Mains cord out. "+LOOP+"\n"
"Left gauge to board B's J11: IN1 to pin 4, IN2 to pin 6, IN3 to pin 8, IN4 to pin 10. This plug goes on board B, not A, although the panel's post is on the other side.\n"
"Middle gauge: plug P3 into the header on the displays panel.\n"
"Right gauge: plug P4 into the header on the ShiftBus panel.\n"
"LED string to board B's J_BL1: red to pin 1 through a 0.5 A inline fuse right by the plug, black to pin 2.",
show=[g+"gauges",B,"left_wall"],wires=lead('g',GE,Bp,2.2)+[
 D1[1],D2[1],D3[1]]))
add(step("Connect the displays and ShiftBus panels to board B",
"Mains cord out. "+LOOP+"\n"
"Plug B I2C1, from the I2C switch, into J_I2C1.\n"
"Plug B I2C2, from the right display, into J_I2C2. The two plugs are the same size, so check the labels.\n"
"Plug B SR into J_SR.\n"
"Zip-tie the bundles to the posts above the boards. Let nothing hang below the base frame or behind the fan.",
show=[s+"displays",l+"lights",B,"left_wall"],wires=[
 K1[1],K2[1],K3[1],K4[1]]))
x=keep('Feed 5 V to the motor drivers')
x['wires']=[w(["orange",GN],[pt(Bp,12.23,-25.7,14.4),pt(Bp,12.23,-29.9,14.4)],row(g+'driver_a',[-1.27,1.27],-6.6,5.7),'1.7 mm'),
 w(["orange",GN],row(g+'driver_a',[-1.27,1.27],-6.6,5.7),row(g+'driver_b',[-1.27,1.27],-6.6,5.7),'1.7 mm'),
 w(["orange",GN],row(g+'driver_b',[-1.27,1.27],-6.6,5.7),row(g+'driver_c',[-1.27,1.27],-6.6,5.7),'1.7 mm')]
x=keep('Make and test the supply cable')
rep(x,"Fit the switch or jumper between the green PS_ON# wire and a black wire on the 24-pin plug.","Fit the switch or jumper on the 24-pin plug between pin 16, PS_ON#, and pin 15 or 17, both ground. PS_ON# is usually green, but some cables are all black, so go by the pin number.")
x=keep('Plug in and tie the cables')
rep(x,"Make the bus cables with 18 AWG for power and ground.","Make three bus cables with an 8-pin Mini-Fit plug on each end, wired pin to pin: 1 and 2 are 12 V, 3 is 5 V, 4, 7 and 8 are ground, 5 is CANH and 6 is CANL. Use 18 AWG for power and ground, and twist the CAN pair in 24 AWG or thicker.")
x['wires']=[w(["red","orange",GN,GN],row('psu',[-3.75,-1.25,1.25,3.75],-135,43),[pt('pdu',a,b,14.4) for a,b in((71.94,-11.5),(71.94,-7.3),(77.44,-11.5),(77.44,-7.3))],'2.3 mm',PP),
 w(BUS,bus('pdu',PDOUT),bus('bridge',BRIN),'2.2 mm',PP),
 w(BUS,bus('bridge',BROUT),bus(Bp,PGIN),'2.2 mm',PP),
 w(BUS,bus(Bp,PGOUT),bus(Ap,PGIN),'2.2 mm',PP)]
keep('Set it on the bench')
x=keep('Check it, then power it up')
rep(x,"Power it up with one panel connected at a time, and try each control.","Connect everything before you power it. Board A won't start without its analog module, and inputs left unplugged send false signals.\nTurn the right gauge's needle to its low stop by hand while the power is off, since it doesn't find its own zero.")
i=x['note'].index("The third gauge, marked 595"); j=x['note'].index("\n",i)
x['note']=x['note'][:i]+"The left and middle gauges find zero at their stops when they start. The right one, marked 595, takes wherever its needle is as zero. The needles sweep about a third of a turn, not the whole dial."+x['note'][j:]
rep(x,"Unplug the USB cable to see GW ERR light up.","GW ERR lights when the USB plug has power but no computer, as on a phone charger. With USB unplugged, both GW lights go dark.")
rep(x,"turns everything off.","turns off everything but the Bridge's USB side, so unplug USB too.")
add(step("Test every control",
"Start SkyHawkClient and DCS with the A-4E-C, and check that the client lists the power board, board A and board B with no errors.\n"
"Turn or press each control on the controls and ShiftBus panels, and watch it move in the cockpit.\n"
"Pot 1 sets the instrument lights: both backlit panels should dim together, and the right display should show the same value.\n"
"Press the pushbutton, which is Master Test: all the caution LEDs on both panels should light together.\n"
"Open the canopy: the left gauge and left display should follow. Lower the hook: the middle gauge and middle display. Move the flaps: the right gauge.\n"
"Nothing should be hot after an hour. Then start the long run that ticket #291 describes.",show=[c+"controls",g+"gauges",s+"displays",l+"lights"]))
d['steps']=N
exec(open(P+'more.py').read()); apply(d,T,rep)
for f in(c+'led_resistor',c+'led_sleeve',g+'led_resistor',g+'led_sleeve'):
    if f not in d['flexible']: d['flexible'].append(f)
def walk(o):
    if isinstance(o,dict):
        yield o
        for v in o.values(): yield from walk(v)
    elif isinstance(o,list):
        for v in o: yield from walk(v)
buy=d['buy']
def item(n): return next(b for b in walk(buy) if b.get('name','').startswith(n))
item('10 kΩ')['note']="Pull-ups: 11 on board A's strip and 16 for the two 74HC165 modules. Fewer if those modules have their own. 0805 or leaded"
def drop(o):
    if isinstance(o,list): o[:]=[v for v in o if not(isinstance(v,dict) and v.get('name','').startswith(('120 Ω','Home switch')))]; [drop(v) for v in o]
    elif isinstance(o,dict): [drop(v) for v in o.values()]
drop(buy)
item('Plug housings')['name']='Mini-Fit Jr plugs and crimps'
item('Plug housings' if False else 'Mini-Fit Jr plugs').update(note="Six 8-pin for the three bus cables, one 4-pin for the supply cable and two 2-pin for the LED strings. Allow 60 contacts. For 18 AWG wire use genuine Molex 5556 contacts. The XD-5557-T contacts only take 20 AWG or thinner")
def lst(o,n):
    if isinstance(o,list):
        if any(isinstance(v,dict) and v.get('name','').startswith(n) for v in o): return o
        for v in o:
            r=lst(v,n)
            if r is not None: return r
    elif isinstance(o,dict):
        for v in o.values():
            r=lst(v,n)
            if r is not None: return r
Lx=lst(buy,'Mini-Fit Jr plugs')
Lx+= [{"name":"8-pin JST XH plug and crimps","note":"Two for board A and two for board B","count":4},
 {"name":"7-pin JST XH plug and crimps","note":"For board B's J_SR","count":1},
 {"name":"2 × 7 socket housing, 2.54 mm, and crimps","note":"One for J11 on each of boards A and B","count":2},
 {"name":"Blade fuses for the supply cable: 7.5 A and 3 A","note":"One of each, to match the holders"},
 {"name":"Blade fuses for the power board: 5 A and 2 A","note":"One of each, if they aren't fitted already"},
 {"name":"Jumper cap, 2.54 mm","note":"CAN termination on the power board and board A","count":2}]
for tl in("Multimeter","Crimp tool for Mini-Fit and JST XH contacts","Hot glue gun","Heat gun","Current-limited bench supply","ST-Link programmer","USB-serial adapter with a 3-pin XH lead","USB-C data cable"):
    if not any(tl.split()[0].lower() in str(q).lower() for q in d['tools']): d['tools'].append(tl)
trim(d)
exec(open(P+'views.py').read()); views(d)
json.dump(d,open('build_it.tab.txt','w'),indent=1,ensure_ascii=False)
