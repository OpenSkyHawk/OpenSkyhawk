# After guide.py, before units.py. The ShiftBus panel has no perfboard strip: LED resistors are in line, the right gauge's wires are soldered straight to OUT 1
import json,re
P='<scratch>/'; F=P+'cad-74f0/project/build_it.tab.txt'; l='p4_shiftbus.'
s=open(F).read(); OLD='solder the strip, controls and LEDs'; NEW='solder the controls and LEDs'; assert OLD in s
d=json.loads(s.replace(OLD,NEW)); g=open(P+'groups.json').read(); open(P+'groups.json','w').write(g.replace(OLD,NEW))
def T(k):
    r=[x for x in d['steps'] if k in x['title']]; assert len(r)==1,(k,len(r)); return r[0]
def rep(x,a,b): assert x['note'].count(a)==1,(x['title'],a); x['note']=x['note'].replace(a,b)
rep(T("Panel 2 (6 of 7)"),"put them on a 4-pin XH plug, IN1 on pin 1 to IN4 on pin 4. Label it P4.","braid the four wires and leave the ends bare. Tag them E, F, G and H in that order. They get soldered to the ShiftBus panel's OUT 1 later.")
x=T('fit the ShiftBus controls'); rep(x,"Solder on the wires first, about 150 mm long.","Solder the encoder's and toggle's wires on first, about 150 mm long.")
rep(x," LEDs: the long leg is the signal, and join all four short legs to ground."," The LEDs get their resistors and wires in a later step.")
rep(x,"Encoder: A, C and B, with C to ground.","Encoder: A, C and B, with C to ground, and the push button's two legs on the other side.")
x=T('prepare the controls'); rep(x,"C goes to ground. If yours also has two legs on the other side, those are its push switch. Leave them empty.","C goes to ground. The two legs on the other side are its push button: either one is the signal, and the other goes to ground. To check, meter across them: it beeps only while you press the shaft. Tag the signals SW1 for the upper encoder and SW2 for the lower one.")
x=T("solder board A's strip"); a,b=x['note'].index('The strip holds these parts:'),x['note'].index('Port expander: VCC and RESET'); x['note']=x['note'][:a]+x['note'][b:]
rep(x,"\nGive the strip 3.3 V and ground from the port expander's VCC and GND.\nThe drawing shows only the two plug cables, not the strip's own wires.","\nThe pull-ups, filters and LED resistors are already on the controls panel. Nothing else goes here.\nThe drawing shows only the two plug cables.")
x['show']=[q for q in x['show'] if q!='pull_ups']; g=open(P+'groups.json').read(); assert "solder board A's strip and modules" in g; open(P+'groups.json','w').write(g.replace("solder board A's strip and modules","solder board A's modules")); x['title']=x['title'].replace("solder board A's strip and modules","solder board A's modules")
x=T('fit the boards to the walls'); rep(x,"The top slot holds a strip of perfboard with the pull-ups, the panel LED's resistor and the three analog filters.\n","")
for m in x['moves']: m['add']=[q for q in m['add'] if q!='pull_ups']
x=T('connect the controls panel to board A')
rep(x,"Pin 12, PA4: the pushbutton switch. These three also go to their pull-ups.","Pin 12, PA4: the pushbutton switch. Pin 9, PA5: encoder 1's push button, SW1.")
for a,b in((", through its 1 kΩ on the strip.","."),("pot 1, through its filter.","pot 1."),("the 12-position ladder, through its filter.","the 12-position ladder."),("and B7 through 1 kΩ to the 5 mm LED.","and B7 to the 5 mm LED."),("pot 2 to A0, through its filter.","pot 2 to A0.")): rep(x,a,b)
x['note']+="\nEach wire goes straight to its pin. The resistors and capacitors are already on the panel."
for q in x['wires']:
    if q['from']=='p1_controls.led': q['to']=['expander_a','-11.43 mm','-6.26 mm','5.72 mm']
    if q['from']=='p1_controls.pots[1]': q['to']=['analog_in','-3.81 mm','7 mm','5.72 mm']
assert 'pull_ups' not in json.dumps(x)
rep(x,"Leave pins 5, 7, 9 and 11 empty.","Leave pins 5, 7 and 11 empty.")
rep(x,"and the toggle to A2.","the toggle to A2, and encoder 2's push button, SW2, to A3.")
x=[q for q in d['steps'] if 'know the cockpit' in q['title'] or 'Start SkyHawkClient' in q['note']]; assert len(x)==1
x[0]['note']+="\nThe three encoders' push buttons do nothing yet. They are wired for a later firmware version."
x=T('solder the shift registers'); rep(x," OUT 2 goes on the carrier's front, beside the perfboard strip."," OUT 2 goes on the carrier's front.")
x['moves']=[m for m in x['moves'] if m['add']!=l+'header']; x['moves'][0]['add']=[l+'shift_out[1]']
x=T(NEW)
x['note']="""Encoder: A to IN 1's input A, B to IN 1's input B. On its other side are the push button's two legs: either one to IN 1's input C, and the other to ground.
Toggle: one outer terminal to IN 2's input A, the other to IN 2's input B.
LEDs: solder a leaded 1 kΩ resistor to each long leg, then a wire to the resistor, and cover both joints with heat-shrink. LED 1 goes to OUT 1's A, 2 to OUT 1's B, 3 to OUT 2's A, 4 to OUT 2's B.
Ground is one black wire that goes from part to part: IN 1's GND, the encoder's C, the button's ground leg, the toggle's middle terminal, then the short legs of LEDs 1, 2, 3 and 4.
Leave OUT 1's E, F, G and H empty. The right gauge's braid is soldered there when you connect the panels.
The inputs' holes already hold the pull-ups. Solder each signal wire to the resistor's lower lead, right at the board.
Tie the wires that stay in this panel into one bundle. Keep it apart from the board cable.
Solder with the carrier lying loose behind the panel. Screw it on in the next step.
The drawing shows the carrier already in its place, so that the wires look the way they end up. It leaves out the heat-shrink."""
x['show']=[l+q for q in('bus_encoder','bus_toggle','bus_leds')]; x['wires']=[]
x['moves'].insert(0,{"add":[l+'bus_resistors'],"on":l+'lights',"from":[0,0.9397,-0.342],"up":[0,0.9397,-0.342]})
k=d['steps'].index(x)
kw=T('Panel 1 (8 of 8)'); kw['note']=kw['note'].replace('Its port expander and analog input go','The port expander and analog input go'); assert kw['note'].count('Check that every wire is tagged')==1; kw['note']+="\n22 wires leave this panel. Tag each one like this. They get connected once the panel is on the stand.\nTo board A's J11: POT 1 to pin 4. 12-POS, the big switch's middle contact, to pin 6. ENC 1 A to pin 8, ENC 1 B to pin 10, SW1 to pin 9. PUSH to pin 12. LAMP + to pin 3.\nTo the port expander on the right wall: ENC 2 A to A0, ENC 2 B to A1, TOGGLE to A2, SW2 to A3. The 5-position switch's 5P-1 to 5P-5 go to B0 to B4. LED to B7.\nTo the analog module on the right wall: POT 2 to A0.\nShared: 3V3 to J11 pins 1 and 2, GND to pins 13 and 14.\nBacklight: BL + to J_BL1 pin 1, through a 0.5 A inline fuse. BL - to J_BL1 pin 2. Never join BL - to GND."
sb=T('make its board cable and close it up'); assert sb['title'].startswith('Panel 4'); sb['note']+="\nWhat leaves this panel: only the 7-wire cable, labeled B SR, which plugs into J_SR on board B. Its wires need no tags of their own, since each has its place in the plug.\nWhat arrives later: the right gauge's four wires from the gauges panel, tagged E, F, G and H to match OUT 1's pins."
c='p1_controls.'; B=[0,0.9397,-0.342]
q1=T('prepare the controls')
rep(q1,"Solder a wire about 300 mm long to each leg listed, with heat-shrink over each joint, and tag it.","Solder a wire about 300 mm long to each leg listed, with heat-shrink over each joint, and tag it.\nRead “Add the resistors” first. Four wires don't go on the leg itself, but on the far end of a resistor: both pots' middle legs, the big switch's middle contact and the LED's long leg.")
i=q1['note'].index('Pushbutton: two pins'); j=q1['note'].index('\n',i); q1['note']=q1['note'][:i]+"Pushbutton: leave it bare for now. Its wires and two resistors go on once it's in the panel, because the resistors don't fit through its hole."+q1['note'][j:]
bt=T('fit the button and LED'); i=bt['note'].index('Button: take off'); j=bt['note'].index('\n',i)
bt['note']=bt['note'][:i]+"Button: take off its ring nut, push it in from the front, and tighten the nut from behind.\nThen solder its four pins. Two are the switch, and the two marked + and - are its 3 V lamp. To check, meter across the switch pair: it beeps only while you press.\nSwitch: one pin gets the signal wire PUSH and a 10 kΩ to the white 3.3 V wire. The other goes to ground.\nLamp: + gets a 1 kΩ, with the wire LAMP + on its far end. - goes to ground."+bt['note'][j:]
bt['moves'].append({"add":[c+'pull_ups[12]',c+'lamp_resistors[1]'],"on":c+'button',"from":B,"up":B})
x={"title":"Panel 1 (3 of 9): add the resistors","note":"""All of these are leaded, and each one stands on the control's own leg, pointing straight back. There is no perfboard. Cover every joint and bare lead with heat-shrink.
10 kΩ pull-ups, 12 of them here: one on each signal leg of both encoders (A, B and the push button), on the toggle's outer terminal, and on positions 1 to 5 of the small switch. Solder the leg's signal wire to the same joint.
Join their far ends with one white 3.3 V wire, which goes from control to control. Leave a spare end on it for the pushbutton, whose resistors come later. The pots' right legs and the big switch's leg 12 are on it too.
1 kΩ for the light: one on the 5 mm LED's long leg. Solder the signal wire to the resistor's far end.
Filters, 3 of them: a 1 kΩ on each pot's middle leg, and one on the big switch's middle contact. Solder the signal wire to the resistor's far end. Then solder a 100 nF capacitor from that same end to the ground wire beside it.
Never join a signal leg straight to 3.3 V. Turning or pressing that control would short 3.3 V to ground.
Meter from the white wire to each of the 12 signal wires, with that switch open: about 10 kΩ. From the white wire to ground: not a short. The pots and the ladder make it read a few kΩ.""",
"moves":[{"add":[c+q for q in a],"on":c+o,"from":B,"up":B} for o,a in(('encoders[0]',['pull_ups[0]','pull_ups[1]','pull_ups[2]']),('encoders[1]',['pull_ups[3]','pull_ups[4]','pull_ups[5]']),('eight_way',[f'pull_ups[{i}]' for i in range(6,11)]),('toggle',['pull_ups[11]']),('led',['lamp_resistors[0]']),('pots[0]',['filter_resistors[0]','pot_caps[0]']),('pots[1]',['filter_resistors[1]','pot_caps[1]']),('twelve_way',['filter_resistors[2]','ladder_cap']))],
"show":[c+q for q in('pots','encoders','twelve_way','ladder','eight_way','toggle','led')]}
k=d['steps'].index(T('Panel 1 (2 of 8)')); d['steps'].insert(k+1,x)
v=T('Panel 1 (2 of 8)')
for q in v['wires']:
    if q['color']=='green': q['from']=[c+'filter_resistors[2]','1.27 mm','0 mm','-28.1 mm']
x['wires']=[q for q in v['wires'] if q['color']=='green']; v['wires']=[q for q in v['wires'] if q['color']!='green']; v['note']+="\nThe drawing leaves out the middle contact's wire. It goes on in the next step, with its resistor."
ns=[q for q in d['steps'] if q['title'].startswith('Panel 1 (')]; G=json.load(open(P+'groups.json')); assert len(ns)==9
for i,q in enumerate(ns): q['title']=f"Panel 1 ({i+1} of 9): "+q['title'].split(': ',1)[1]
G['Panel 1']=[q['title'] for q in ns]; json.dump(G,open(P+'groups.json','w'),ensure_ascii=False)
pc=T('prepare the controls'); pc['note']+="\nThree labels are hidden on purpose: ENC MCP, 5-POS MCP and LED MCP, along the bottom edge. They sit under one thin black layer, and are meant to show only when the backlight is on. Before you print the full panel, print a scrap with one black layer over a clear letter, and hold it over a lit LED."
d['steps'].insert(next(i for i,q in enumerate(d['steps']) if q['title'].startswith('Panel 4') and 'solder the controls and LEDs' in q['title']),{"title":"Panel 4 (4 of 6): add the pull-ups","note":"The red modules have no pull-ups of their own. Without them, an open switch leaves its input floating, and it reads at random.\nStand a leaded 10 kΩ resistor in each input that's in use: A, B and C on IN 1, and A and B on IN 2. Solder it, and leave about 2 mm of lead between the board and the resistor.\nIN 1: run one bare wire along the three top leads, then down to D.\nIN 2: run one bare wire along the two top leads, then down to C.\nTie the unused inputs together: D to H on IN 1, and C to H on IN 2. Then join H to the VCC pin beside it.\nNever join IN 1's A, B or C, or IN 2's A or B, straight to VCC. Turning or pressing that control would short 3.3 V to ground.\nMeter from each input in use to VCC: about 10 kΩ. From VCC to GND there must be no short.",
"moves":[{"add":[l+'pull_ups'],"on":l+'carrier',"from":[0,0.9397,-0.342],"up":[0,0.9397,-0.342]}],"show":[l+'shift_in']})
ns=[q for q in d['steps'] if q['title'].startswith('Panel 4 (')]; G=json.load(open(P+'groups.json')); assert len(ns)==6
for i,q in enumerate(ns): q['title']=f"Panel 4 ({i+1} of 6): "+q['title'].split(': ',1)[1]
G['Panel 4']=[q['title'] for q in ns]; json.dump(G,open(P+'groups.json','w'),ensure_ascii=False)
x=T('connect the gauges panel')
rep(x,"Right gauge: plug P4 into the header on the ShiftBus panel.","Right gauge: solder its braid to OUT 1 on the back of the ShiftBus panel: IN1 to E, IN2 to F, IN3 to G, IN4 to H. Use the pin named H, not SEROUT. Zip-tie the braid to the ShiftBus panel's carrier, so that nothing pulls on the joints. From then on, those two panels come off together.")
x['moves']=[m for m in x.get('moves',[]) if m.get('add')!='plug_p4']
if not x['moves']: del x['moves']
x=T('Panel 2 (6 of 7)'); rep(x,"Leave VCC and GND for the 5 V step. VCC is the 5 V motor supply: never give it 12 V.\n","")
x['note']+="\n16 wires leave this panel. They get connected once it's on the stand.\nLeft gauge: PA0, PA1, PA2 and PA3 to board B's J11, pins 4, 6, 8 and 10.\nMiddle gauge: B0 to B3 to the same names on board B's port expander.\nRight gauge: E to H to the same names on the ShiftBus panel's OUT 1.\nMotor supply: 5V and GND to the bus cable at board B.\nBacklight: BL + to board B's J_BL1 pin 1, through a 0.5 A inline fuse. BL - to pin 2. Never join BL - to GND."
y={"title":"Panel 2 (6 of 8): join the drivers' 5 V","note":"Use 22 AWG wire: orange for 5 V, black for ground.\nJoin the three drivers' VCC pins, left to middle to right. Join their GND pins the same way.\nSolder one more pair to the left driver's VCC and GND, long enough to reach board B on the left wall with slack, about 400 mm. Tag them 5V and GND.\nVCC is the 5 V motor supply. Never give it 12 V.\nMeter it: 5V to every VCC and to every EEP beeps, GND to every GND beeps, and 5V to GND is not a short.","show":['p2_gauges.driver_a','p2_gauges.driver_b','p2_gauges.driver_c'],"moves":[{"on":"p2_gauges.gauges","up":[0,0.9397,-0.342]}]}
d['steps'].insert(d['steps'].index(x),y)
ns=[q for q in d['steps'] if q['title'].startswith('Panel 2 (')]; G=json.load(open(P+'groups.json')); assert len(ns)==8
for i,q in enumerate(ns): q['title']=f"Panel 2 ({i+1} of 8): "+q['title'].split(': ',1)[1]
G['Panel 2']=[q['title'] for q in ns]; json.dump(G,open(P+'groups.json','w'),ensure_ascii=False)
x=T('feed 5 V to the motor drivers'); L=x['note'].split('\n')
i=next(i for i,q in enumerate(L) if q.startswith('At board B')); L[i]="At board B's J_BUS_OUT plug, splice the gauges panel's 5 V pair into the cable that goes on to board A: the wire tagged 5V to pin 3, and GND to pin 4. Leave some slack, and cover each splice with heat-shrink."
L=[("Never use pins 1 and 2, which are 12 V. The three drivers are already joined on the panel." if q.startswith('Run the pair') else "Before you solder the splice, meter which cable wires go to pins 3 and 4." if q.startswith('Meter it before') else q) for q in L if not q.startswith('The drawing')]
x['note']='\n'.join(L)
for b in list(d['buy']):
    n=b['name']
    if n=='Perfboard, 2.54 mm pitch': d['buy'].remove(b)
    if n.startswith('4-pin JST XH'): d['buy'].remove(b)
    if n.startswith('10 kΩ'): b['count']=18; b['name']='10 kΩ resistor, leaded, 1/4 W'; b['note']="Pull-ups: 13 on the controls panel's switches and encoders, and 5 on the ShiftBus panel's two 74HC165 modules"
    if n.startswith('1 kΩ resistor for the green LEDs'): b['name']='1 kΩ resistor for the green LEDs, leaded'; b['note']="One in line with each of the five 5 mm LEDs. If they are too dim, go down to 470 Ω at the lowest. Keep each at 4 mA or less"
    if n.startswith("1 kΩ resistor for the pushbutton's") or n.startswith('1 kΩ resistor for the analog') or n.startswith('100 nF'): b['name']=n.replace('0805 or leaded','leaded')

# ---- stand and wiring review
def one(k):
    r=[q for q in d['steps'] if k in q['title']]; assert len(r)==1,(k,len(r)); return r[0]
def line(x,start,new):
    L=x['note'].split('\n'); r=[i for i,q in enumerate(L) if q.startswith(start)]; assert len(r)==1,(x['title'],start,len(r)); L[r[0]]=new; x['note']='\n'.join(L)
x=one('solder the motors to their drivers'); line(x,'On each driver, join EEP',"On each driver, join EEP to VCC with a short wire. Without it the driver stays asleep and its motor is dead. Leave ULT unconnected.\nLeave the small J2 pads on the board open, since the EEP wire does their job. Ignore the seller's card, which mixes up EEP and ULT.")
x=one('fit the boards to the walls')
line(x,'Zip-tie the controls panel',"Hold the controls panel's port expander and analog input on the right wall, through the slots above board A, with one loose zip tie each and no foam tape yet. They come out again when you solder the panel's wires to them.")
line(x,'The second port expander goes',"The second port expander goes on the left wall, above board B. Hold it the same way.\nFit board A's CAN termination jumper, J_CAN_TERM, now. Leave board B's off.")
x=one('load and check the firmware')
line(x,'The covers hide',"The covers hide the programming headers, so do this now. Power one board at a time from a current-limited bench supply, with no panel plugged in.\nBoards A and B run on 5 V. Make a test lead: an 8-pin Mini-Fit plug with +5 V on pin 3 and ground on pin 4, and nothing on pins 1 and 2, which are 12 V. Set the supply to 5.0 V and 0.3 A, and plug it into J_BUS_IN.\nThe ST-Link goes on J_SWD: pin 2 is SWDIO, pin 3 SWCLK, pin 4 reset, pin 5 ground. Leave pin 1, 3.3 V, off while the board has its own power.")
x=one('know the lights on the covers'); assert x['note'].startswith('Its five clear light guides show'); x['note']=x['note'].replace("Its five clear light guides show the board's lights","The power board's cover has five clear light guides for its lights",1)
x=one('join the walls with the panel frame'); assert x['note'].startswith('Take the old stand off the frame.\n'); x['note']=x['note'].split('\n',1)[1]
x=one('connect the controls panel to board A')
line(x,'Pin 3, PB0',"Pin 3, PB0: LAMP +, the pushbutton's lamp.")
line(x,'Pin 4, PA0',"Pin 4, PA0: POT 1. Pin 6, PA1: 12-POS, the ladder.")
line(x,'Pin 8, PA2',"Pin 8, PA2: ENC 1 A. Pin 10, PA3: ENC 1 B. Pin 12, PA4: PUSH, the pushbutton switch. Pin 9, PA5: SW1, encoder 1's push button.")
line(x,'Port expander: outer',"Port expander: outer row, ENC 2 A to A0, ENC 2 B to A1, TOGGLE to A2 and SW2, encoder 2's push button, to A3. Inner row, 5P-1 to 5P-5 to B0 to B4, and LED to B7.")
line(x,'Analog module: pot 2',"Analog module: POT 2 to A0.\nTo reach these two modules, unplug A I2C1 and A I2C2 from board A, slip the modules out of their zip ties and bring them out through the open rear. When they're soldered, put them back on 4 mm foam, zip-tie them at both ends, and plug both cables in again: the port expander's into J_I2C1, the analog module's into J_I2C2. Keep the analog input no further back than its slots.")
line(x,'LED string to J_BL1',"Backlight to J_BL1: BL + to pin 1, which is +12 V, and BL - to pin 2. Put a 0.5 A inline fuse in BL +, right by the plug. Pin 2 is a switched return, not ground, so join it to nothing else.")
x=one('connect the gauges panel')
line(x,'Left gauge to board B',"Left gauge to board B's J11, by tag: PA0 to pin 4, PA1 to pin 6, PA2 to pin 8, PA3 to pin 10. This plug goes on board B, not A, although the panel's post is on the other side.")
line(x,'Middle gauge: solder',"Middle gauge: solder its four wires, tagged B0 to B3, straight to the pins of the same names on board B's port expander, in the inner row.")
line(x,'Right gauge: solder',"Right gauge: solder its braid to OUT 1 on the back of the ShiftBus panel, tags E, F, G and H to the pins of the same names. Use the pin named H, not SEROUT. Zip-tie the braid to the ShiftBus panel's carrier, so that nothing pulls on the joints. From then on, those two panels come off together.")
line(x,'LED string to board B',"Backlight to board B's J_BL1: BL + to pin 1 through a 0.5 A inline fuse right by the plug, BL - to pin 2.\nTie the pair tagged 5V and GND out of the way. It gets connected two steps after the next one.".replace('two steps after the next one','in the last Connect step'))
# the bus cables must exist before the 5 V pair is spliced into one
b=one('make the three bus cables'); f=one('feed 5 V to the motor drivers'); d['steps'].remove(b); d['steps'].insert(d['steps'].index(f),b)
b['title']='Connect (8 of 9): make the three bus cables'
b['note']+="\nCut each to length against the rig, with enough slack to unplug it. Label them: power board to Bridge, Bridge to board B, and board B to board A. Don't plug them in yet."
line(f,"At board B's J_BUS_OUT","Take the bus cable labeled board B to board A. At its board B end, which goes into J_BUS_OUT, splice in the gauges panel's pair: 5V to the pin 3 wire, and GND to the pin 4 wire. Leave some slack, and cover each splice with heat-shrink.")
x=one('plug in and tie the cables')
line(x,'Run the bus from',"Plug in the bus cables: the power board's J_BUS_OUT to the Bridge's J_BUS_IN, the Bridge's J_BUS_OUT to board B's J_BUS_IN, and board B's J_BUS_OUT to board A's J_BUS_IN. The end with the 5 V splice goes into board B. Zip-tie each cable near its plug.")
# wire the panels before the supply and deck go in: a clear view, and room to work
ps,dk=one('put in the power supply'),one('fit the deck'); cab=one('make and test the supply cable')
for q in(ps,dk): d['steps'].remove(q)
i=d['steps'].index(cab); d['steps'][i:i]=[ps,dk]
ps['title']='Power (1 of 8): put in the power supply'; dk['title']='Power (2 of 8): fit the deck'
ps['note']="First tie every bundle toward the front and the walls, clear of the supply's space at the back. Nothing may be pinched under or behind it.\n"+ps['note']
dk['note']="Look down from above first. No wire may lie across the walls' screw holes or under the deck's edge.\n"+dk['note']
for k in('connect the controls panel to board A','connect the gauges panel','connect the displays and ShiftBus','feed 5 V to the motor'):
    q=one(k); assert 'Mains cord out. ' in q['note'],k; q['note']=q['note'].replace('Mains cord out. ','',1)
q=one('mount the controls panel'); q['note']="The supply and deck go in later, so that you can see and reach all the wiring from the back and from above. Without the supply's weight the rig is light, so steady it with a hand.\n"+q['note']
q=one('connect the displays and ShiftBus'); assert 'behind the fan.' in q['note']; q['note']=q['note'].replace('Let nothing hang below the base frame or behind the fan.',"Let nothing hang below the base frame or in the supply's space at the back.")
q=one('make the three bus cables'); q['note']=q['note'].replace(" Don't plug them in yet.",'')
q=one('feed 5 V to the motor'); q['note']+="\nThen plug in what you can reach now: the spliced end into board B's J_BUS_OUT, its other end into board A's J_BUS_IN, and the Bridge to board B cable into board B's J_BUS_IN. Leave that one's Bridge end loose."
q=one('plug in and tie the cables'); line(q,'Plug in the bus cables',"Plug in the rest of the bus cables: the power board's J_BUS_OUT to the Bridge's J_BUS_IN, and the loose cable from board B's J_BUS_IN to the Bridge's J_BUS_OUT. Check that board B's J_BUS_OUT still goes to board A's J_BUS_IN. Zip-tie each cable near its plug.")
line(d['steps'][0],'Stand, 14 steps','Stand, 12 steps: inserts, boards, covers and base')
x=d['steps'][0]; line(x,'Connect, 8 steps','Connect, 9 steps: mount the panels and join them to the boards'); line(x,'Power, 7 steps','Power, 8 steps: supply, deck, cables, checks and first start')
G=json.load(open(P+'groups.json'))
for g_ in('Stand','Connect','Power'):
    ns=[q for q in d['steps'] if q['title'].startswith(g_+' (')]; assert len(ns)=={'Stand':12,'Connect':9,'Power':8}[g_]
    for i,q in enumerate(ns): q['title']=f"{g_} ({i+1} of {len(ns)}): "+q['title'].split(': ',1)[1]
    G[g_]=[q['title'] for q in ns]
json.dump(G,open(P+'groups.json','w'),ensure_ascii=False)
for b in d['buy']:
    if b['name']=='Mini-Fit Jr plugs and crimps':
        o=b['note']; b['note']=o.replace('Six 8-pin for the three bus cables','Seven 8-pin, for the three bus cables and the test lead').replace('60 contacts','65 contacts'); assert b['note'].count('Seven')==1 and '65' in b['note']
t=json.dumps(d,indent=1,ensure_ascii=False)
for q in('perfboard strip','the strip','0805',"A's strip",'P4','plug_p4',l+'strip',l+'header'): assert q not in t,q
open(F,'w').write(t)
