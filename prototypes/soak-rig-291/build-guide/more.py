def apply(d,T,rep):
    x=T['Stand: fit the Bridge and power board to the deck']
    rep(x,"To change a fuse, pull the mains cord before you take the cover off.","Its two windows leave room for the fuses, which stand taller than the roof. They also leave them open, so pull the mains cord before you touch or change one.")
    x=T['Stand: fit the boards to the walls']
    rep(x,"The top slot holds","Keep the analog input no further back than its slots, or the deck won't lower past it.\nThe top slot holds")
    x=T['Stand: join the walls with the panel frame']
    x['note']+="\nTry one screw in a spare frame hole first. If it doesn't grip firmly, stop: the holes need to be smaller, or need threaded inserts."
    x=T['Make and test the supply cable']
    x['note']+="\nTie the two fuse holders and the spare plugs into one bundle with the cable, beside the supply. Nothing should lie in the fan's way."
    b=d['before'][1]
    b['note']+="\nBridge: how high its small USB module sits. From the board's top to the middle of the USB socket should be 7.5 mm at most. If it's higher, don't print the left wall or the Bridge's cover yet\nA fitted fuse on the power board: its cover now has a window over each"
def mid(e):
    if isinstance(e,str) or not e: return e
    if isinstance(e[0],str) and not e[0].endswith(' mm'): return e
    if isinstance(e[0],str): return e
    f=lambda q:float(str(q).split()[0])
    named=not e[0][0].endswith(' mm') if isinstance(e[0][0],str) else False
    k=1 if named else 0
    m=[f'{round(sum(f(p[i]) for p in e)/len(e),2)} mm' for i in range(k,k+3)]
    return ([e[0][0]] if named else [])+m
def bundle(o,dia='2.6 mm'):
    if isinstance(o['color'],list): o.update(color='gray',d=dia); o['from']=mid(o['from']); o['to']=mid(o['to'])
def words(d,S,rep):
    x=S["Panel 2: solder the motors to their drivers"]
    rep(x,"Stick each driver over its motor on 4 mm foam, labels to the rear","The pin names are on the board's back, so stick each driver over its motor with its chip against the 4 mm foam and the names facing you, upright")
    x['note']+="\nThe drawing shows the left motor's wires. Do all three the same way."
    x=S["Panel 2: solder the drivers' input wires"]
    rep(x,"on each driver.","on each driver. Along the top edge the pins read IN1, IN2, VCC, GND, IN3, IN4, so the four aren't all side by side.")
    x=S['Panel 3: solder the displays and modules']
    x['note']=("Only the left and middle displays go through the I2C switch. The right one, marked DIRECT, gets its own cable to board B in the next step.\n"
"Stick the I2C switch, the purple TCA9548A board, to the retainer's back on 4 mm foam, names facing you and upright, and zip-tie it.\n"
"Left display, 0.91 inch: SDA to SD0 and SCL to SC0 on the switch.\n"
"Middle display, 1.3 inch: SDA to SD1 and SCL to SC1. The switch counts from 0, and the panel's labels match it.\n"
"I2C switch: VIN to 3.3 V, GND to ground, A0, A1 and A2 to ground, RST to 3.3 V. Leave its other SD and SC pins empty.\n"
"Both displays' VCC to 3.3 V and GND to ground. Check each display's pin order, since some put GND first and others VCC.\n"
"Check that no screw tip or solder joint touches the switch.")
    for m in x['moves']: m['add']=[a for a in(m['add'] if isinstance(m['add'],list) else [m['add']]) if a not in('expander_b','link_strip','p3_displays.expander_b','p3_displays.strip')]
    x['moves']=[m for m in x['moves'] if m['add']]
    x=S["Panel 3: make its two board cables"]; x['show']=['p3_displays.i2c_switch','p3_displays.display_c']
    x['note']=("Cable 1 comes from the I2C switch. Leave its other end bare, and tag the four wires SDA, SCL, GND and 3.3 V, from VIN. They get soldered to board B's port expander later.\n"
"Cable 2 comes straight from the right display, marked DIRECT, and skips the switch. Put an 8-pin XH plug on it and label it B I2C2.\n"
"Pin 1: SDA. Pin 2: SCL. Pin 3: ground. Pin 5: 3.3 V. Leave the rest empty.\n"
"Don't join the two cables' SDA or SCL wires. All three displays share one address, so they must stay apart.\n"
"Leave about 400 mm on cable 1 and 300 mm on cable 2, and zip-tie them at the retainer.")
    S['Panel 1: solder the resistor ladder']['show']=['p1_controls.twelve_way','p1_controls.ladder']
    x=S['Panel 1: fit the button and LED']; x['note']="Do these before their neighbors, while there is finger room.\nButton: take off its ring nut, feed the wires through from the front, and tighten the nut from behind.\nLED: push its plastic clip in from the front until it clicks. Then push the LED into the clip from behind until it snaps in. The LED also locks the clip."
    F=[0,-0.9397,0.342]; K=[0,0.9397,-0.342]
    x['moves']=[{"add":["p1_controls.button","p1_controls.led_clip"],"on":"p1_controls.controls","from":F},{"add":"p1_controls.led","on":"p1_controls.led_clip","from":K}]
    x=S['Panel 4: fit the ShiftBus controls']; x['moves']=[m for m in x['moves'] if m['add']!='p4_shiftbus.bus_leds']+[{"add":"p4_shiftbus.bus_clips","on":"p4_shiftbus.lights","from":F},{"add":"p4_shiftbus.bus_leds","on":"p4_shiftbus.lights","from":K}]
    d['flexible']+=['p1_controls.led_clip','p4_shiftbus.bus_clips']
    b0=d['before'][0] if isinstance(d['before'],list) else d['before']; L="LED holder barrel: under {controls.led_d as length:1}"
    assert L in json.dumps(b0,ensure_ascii=False)
    b0['note']=b0['note'].replace(L,"LED clip: its neck under {controls.led_d as length:1}, and its shoulder at least 3.1 mm behind its rim. The plate is 3 mm there")
    for x in d['steps']:
        for m in x.get('moves',[]):
            if isinstance(m['add'],list) and 'p1_controls.twelve_way' in m['add'] and 'p1_controls.ladder' not in m['add']: m['add'].append('p1_controls.ladder')
    rep(S["Panel 2: solder the drivers' input wires"]," The two plugs fit each other's headers, so check the labels each time.","")
    x=S['Stand: fit the boards to the walls']
    x['moves'].append({"add":["expander_b"],"on":"left_wall","from":"+x"})
    x['note']+="\nThe second port expander goes on the left wall, above board B. Hold it there with one loose zip tie and no glue or foam tape yet. It comes out again when you solder the panels' wires to it."
    y={"title":"Stand: solder board B's port expander","show":["expander_b","panel_group_b"],"note":("This black MCP23017 board drives the middle gauge's motor from board B. Its names face you, with its chip against the foam.\n"
"It has two rows of pins on one side. The inner row is port B, and the outer row is port A. Check with a meter first: the outer pin of the VCC/GND pair should beep to GND.\n"
"Port expander: RESET to VCC. The address pins A0, A1 and A2, beside RESET, to GND.\n"
"Cable B I2C1, an 8-pin XH plug from the port expander into J_I2C1. Pin 1: SDA. Pin 2: SCL. Pin 3: ground. Pin 5: 3.3 V. Pin 6: ITA. Pin 7: ITB. Leave pins 4 and 8 empty.\n"
"Two more sets of wires get soldered to this board after the panels are mounted: the middle gauge's four and the displays panel's four.")}
    k=d['steps'].index(S["Stand: solder board A's strip and modules"]); d['steps'].insert(k+1,y); S[y['title']]=y
    rep(S["Connect the gauges panel"],"plug P3 into the header on the displays panel.","solder its four wires straight to board B's port expander, B0 to B3 in the inner row: IN1 to B0, IN2 to B1, IN3 to B2, IN4 to B3.\nTo reach it, unplug B I2C1 from board B, slip the port expander out of its zip tie and bring it out through the open rear.")
    rep(S["Connect the displays and ShiftBus panels to board B"],"Plug B I2C1, from the I2C switch, into J_I2C1.\nPlug B I2C2, from the right display, into J_I2C2. The two plugs are the same size, so check the labels.","Solder the I2C switch's cable to board B's port expander while it's still out. SDA goes to SDA/SI and SCL to SCL/SCK, onto the joints that already hold cable B I2C1's wires. For power use the VCC/GND pair beside ITA and ITB: ground to the outer pin, 3.3 V to the inner one.\nMeter 3.3 V to ground for a short. Then put the port expander back on the left wall on 4 mm foam, zip-tie it at both ends, and plug B I2C1 into J_I2C1 again. Put a tie round its new wires through the slot above it, so that nothing pulls on the joints.\nPlug B I2C2, from the right display, into J_I2C2. It's the same size as B I2C1, so check the labels.")
    for b_ in d['buy']:
        if b_['name']=='Perfboard, 2.54 mm pitch': assert '20 × 18 mm for the displays panel' in b_['note']; b_['note']=b_['note'].replace('Three strips','Two strips').replace(', 20 × 18 mm for the displays panel','')
        if b_['name'].startswith('4-pin JST XH'): b_['count']=1; b_['note']='On the ShiftBus panel, for the right gauge'
    x=S['Panel 4: solder the shift registers']
    x['note']=("Stick IN 1, IN 2 and OUT 1 to the back of the carrier on 4 mm foam, names facing you and upright. From left to right they are OUT 1, IN 2, IN 1. IN is a red 74HC165 and OUT is a purple 74HC595. OUT 2 goes on the carrier's front, beside the perfboard strip. Zip-tie each and mark its number on it.\n"
"IN 2 to IN 1: join the six pins that face each other with short wires. SER_OUT goes to SER_IN, and the other five go to the pin with the same name.\n"
"OUT 1 to IN 2: join VCC to VCC, GND to GND, and SRCLK to CLK. Don't join RCLK to SH/LD: they are different signals.\n"
"OUT 1 to OUT 2: SEROUT to SERIN, then RCLK, SRCLK, GND and VCC each to the same name.\n"
"Then the fixed pins. On the IN modules, CE to GND, and IN 2's SER_IN to GND. On both OUT modules, OE to GND and SRCLR to VCC.\n"
"VCC here is 3.3 V. These four never get 5 V.\n"
"The same name on a module's left and right side is one pin. Check that with a meter, and that your modules have these names.\n"
"Add no resistors to the clock, load and latch wires. The board already has them.")
    x=S['Panel 4: solder the strip, controls and LEDs']
    for a,b in(("1 to OUT 1's QA, 2 to OUT 1's QB, 3 to OUT 2's QA, 4 to OUT 2's QB.","1 to OUT 1's A, 2 to OUT 1's B, 3 to OUT 2's A, 4 to OUT 2's B."),("OUT 1's QE to pin 1, QF to pin 2, QG to pin 3, QH to pin 4. Use the output QH, not the chain pin QH'.","OUT 1's E to pin 1, F to pin 2, G to pin 3, H to pin 4. Use the pin named H, not SEROUT.")): rep(x,a,b)
    x=S['Panel 4: make its board cable and close it up']
    rep(x,"Pin 1: the clock wires. Pin 2: OUT 1's SER. Pin 3: IN 1's QH. Pin 4: ground. Pin 5: 3.3 V. Pin 6: the load wires. Pin 7: the latch wires.","Pin 1: CLK on IN 1. Pin 2: SERIN on OUT 1. Pin 3: SER_OUT on IN 1. Pin 4: GND on IN 1. Pin 5: VCC on IN 1. Pin 6: SH/LD on IN 1. Pin 7: RCLK on OUT 1.\nPins 2 and 7 go to OUT 1, at the other end of the row. The rest are all on IN 1's right side.")
    x=S["Stand: solder board A's strip and modules"]
    for a,b in(("GPA0, GPA1, GPA2 and GPB0 to GPB4 on the port expander","A0, A1, A2 and B0 to B4 on the port expander's two-row side"),
      ("GND, A0, A1 and A2 to ground.","GND to ground. The address pins A0, A1 and A2, on the single-row side beside RESET, also go to ground. Don't mix them up with port A's A0, A1 and A2, in the outer row of the other side."),
      ("Pin 6: INTA. Pin 7: INTB.","Pin 6: ITA. Pin 7: ITB.")): rep(x,a,b)
    rep(x,"The strip holds these parts:","The black board is the MCP23017 port expander, and the blue one is the ADS1115 analog module. The port expander's names face you, with its chip against the foam. Its inner row is port B and its outer row is port A.\nThe strip holds these parts:")
    x=S["Connect the controls panel to board A"]
    rep(x,"encoder 2's A to GPA0 and B to GPA1, the toggle to GPA2, positions 1 to 5 of the small rotary switch to GPB0 to GPB4, and GPB7 through 1 kΩ to the 5 mm LED.","outer row, encoder 2's A to A0 and B to A1, and the toggle to A2. Inner row, positions 1 to 5 of the small rotary switch to B0 to B4, and B7 through 1 kΩ to the 5 mm LED.")
    x=S['Stand: join the walls with the panel frame']
    x['note']=("Take the old stand off the frame.\nLay the frame face down and stand the walls on it, with the holes lined up. Have someone steady them.\nDrive three M5 × 10 screws from behind on each side, into the inserts, until snug.")
    x=S['Stand: fit the deck']
    rep(x,"Drive two M5 × 12 screws in from each side.","Drive two M5 × 12 flat screws in from each side, until their heads are level with the wall.")
    x=S['Stand: screw on the base frame']
    rep(x,"They cut their own threads, so go slowly and stop when snug. Longer ones would break through.","Their heads end up level with the wall. Start all ten by hand in their inserts before you tighten any, because the cones pull each hole into line.\nTighten only until the heads are level, since more can crack the wall. Don't use longer ones.")
    b=d['before'][1]
    b['note']+="\nM5 inserts: the design takes 7 mm wide ones, 6 mm long or shorter. If yours are another width, change “Hole for the M5 threaded inserts” to about 0.6 mm less"
    n=S['Stand: fit the boards to the walls']; k=d['steps'].index(n)
    AN=[f'{a}_inserts' for a in('p1_controls','p2_gauges','p3_displays','p4_shiftbus')]; FR=[f'{q}_{r}_insert' for q in('left','right') for r in('low','mid','high')]
    d['steps'][k:k]=[{"title":"Stand: press the M5 inserts into the frame","note":("Try one insert in a scrap print with the same hole first.\n"
"The frame has 4.7 mm holes. Drill out the 22 that the drawing fills to 6.4 mm, straight and slowly, with the frame flat on scrap wood. PLA melts if the bit gets hot.\n"
"Set the iron to about 220 °C for PLA. Press each insert in straight, and let it sink by itself. Lay the frame face down on a flat piece of metal or tile, and press until the insert touches it.\n"
"All 22 go in from the back like this. The front must end up flush, or the panels won't sit flat.\n"
"A 6 mm insert then stands 1 mm out of the back. The walls have a pocket for each one. Scrape off any plastic that squeezed out."),
"moves":[{"add":FR+AN,"on":"rails","from":[0,0.9397,-0.342],"by":"press"}]},
{"title":"Stand: press the M5 inserts into the base and deck","note":("Set the iron to about 250 °C for PETG.\nPress five inserts into each side of the base frame and two into each side of the deck, flush with the outside face.\nLet them cool, then run a screw into each by hand to check that it goes in straight."),
"moves":[{"add":["left_floor_inserts"],"on":"floor","from":"-x","by":"press"},{"add":["right_floor_inserts"],"on":"floor","from":"+x","by":"press"},{"add":["left_deck_inserts"],"on":"deck","from":"-x","by":"press"},{"add":["right_deck_inserts"],"on":"deck","from":"+x","by":"press"}]}]
    if "Drill with a bit for the M5 inserts' holes" not in d['tools']: d['tools'].append("Drill with a bit for the M5 inserts' holes")
def trim(d):
    S={x['title']:x for x in d['steps']}
    exec(open(P+'pins.py').read(),globals()); words(d,S,rep); rewire(S)
    def b(t,idx=None,dia='2.6 mm'):
        ws=S[t]['wires']
        for i in(range(len(ws)) if idx is None else idx): bundle(ws[i],dia)
    def only(o,ix):
        for k in('color','from','to'):
            if isinstance(o.get(k),list) and (k=='color' or isinstance(o[k][0],list)): o[k]=[o[k][i] for i in ix]
    add=lambda t,x: S[t].__setitem__('note',S[t]['note']+"\n"+x)
    # A gray cable may end at a plug, a loose end or a control's tagged tail, but never on a board's pins
    t="Panel 2: fit and wire the five red LEDs"; S[t].pop('wires'); add(t,"It's wired exactly like panel 1's string, so see that step's drawing.")
    t="Panel 2: solder the drivers' input wires"; S[t]['wires']=S[t]['wires'][:1]
    add(t,"The drawing shows the left driver. These are four separate wires, and no two pins may touch. Do all three the same way.")
    t='Panel 3: solder the displays and modules'; only(S[t]['wires'][1],[2,3])
    add(t,"The drawing leaves out the middle display's VCC and GND, which join the switch's VIN and GND like the left one's.")
    t='Panel 4: solder the strip, controls and LEDs'; ws=S[t]['wires']; only(ws[3],[2])
    add(t,"Give the strip 3.3 V and ground from IN 1's VCC and GND.\nJoin four holes along one edge of the strip as its ground row. IN 1's GND, the encoder's C, the toggle's middle terminal and the LEDs' joined short legs each get one hole.\nLeave the encoder's other two legs empty. They are its push button, which the firmware doesn't use here.\nThe drawing shows every wire except the pull-ups'. If you need those, each input also gets a wire to its own resistor on the strip.")
    t="Stand: solder board A's strip and modules"; S[t]['wires']=S[t]['wires'][2:]
    add(t,"Give the strip 3.3 V and ground from the port expander's VCC and GND.\nThe drawing shows only the two plug cables, not the strip's own wires.")
    t="Connect the controls panel to board A"; b(t,[k for k,x in enumerate(S[t]['wires']) if isinstance(x['color'],list) and 'expander_a' not in json.dumps(x['to'])]); S[t]['wires']=[x for k,x in enumerate(S[t]['wires']) if not(k>5 and x['from']=='p1_controls.pots[0]')]
    [only(x,[0]) for x in S[t]['wires'] if x['from']=='p1_controls.eight_way']; add(t,"The drawing shows the small rotary switch's position 1. Positions 2 to 5 go to the next four pins.")
    S[t]['wires']=[x for x in S[t]['wires'] if x['from'] not in('p1_controls.encoders[0]','p1_controls.button','p1_controls.toggle')]; add(t,"It leaves out encoder 1, the pushbutton and the toggle, whose pins are listed here.")
    t="Connect the gauges panel"; b(t); S[t]['wires']=S[t]['wires'][2:3]+[D2W]; add(t,"The drawing shows the left gauge's cable and the middle gauge's four wires.")
    t="Connect the displays and ShiftBus panels to board B"; b(t); S[t]['wires'].insert(0,K1W); add(t,"The drawing leaves out the switch cable's 3.3 V wire."); b('Plug in and tie the cables',None,'6 mm')
    t='Feed 5 V to the motor drivers'; S[t]['wires']=S[t]['wires'][:1]; add(t,"The drawing shows the left driver. Go on from its VCC and GND to the middle driver's, and from there to the right one's.")
    for x in S["Connect the controls panel to board A"]['wires']:
        if x['from']=='p1_controls.toggle': x['color']='green'
    n=d['steps'][0]; n['note']=n['note'].replace("Colors in the drawings:","A thick gray line in a drawing is a cable with several wires inside. Every wire gets its own pin, and no two pins may touch.\nColors in the drawings:").replace("not the place where a wire is drawn. The drawings show the route.","since a listing's photo can differ from the board you get. On the small modules, the drawings show each wire at its named pin. Elsewhere they show only the route.")
    # Split the longest steps
    def cut(t,at,t2,first=None,mv=None):
        x=S[t]; ls=x['note'].split('\n'); k=next(i for i,l in enumerate(ls) if l.startswith(at)); y={'title':t2,'note':'\n'.join(ls[k:])}; x['note']='\n'.join(ls[:k])
        if mv is not None: y['moves']=x['moves'][:]; y['moves']=[m for m in x['moves'] if mv(json.dumps(m['add']))]; x['moves']=[m for m in x['moves'] if m not in y['moves']]
        elif x.get('show'): y['show']=x['show']
        d['steps'].insert(d['steps'].index(x)+1,y); S[t2]=y; return y
    cut('Stand: fit the Bridge and power board to the deck','Put the covers on','Stand: put the two covers on',mv=lambda a:'cover' in a or 'screws' in a)
    y=cut('Stand: put the two covers on','Its five clear light guides','Stand: know the lights on the covers'); y['show']=['pdu_cover','bridge_cover']
    x=S['Plug in and tie the cables']; ls=x['note'].split('\n')
    f=lambda a: next(l for l in ls if l.startswith(a))
    m1,m2,m3=f('Make three bus'),f('Board A\'s J_BUS_OUT'),f('The CAN termination')
    p,q=m1.split(' Run the bus from'); 
    y={'title':'Make the three bus cables','note':p+"\nMeter each cable end to end: pin 1 to pin 1, and so on. No two pins may be joined, except 4, 7 and 8 once they're plugged in.",'show':['pdu','bridge']}
    d['steps'].insert(d['steps'].index(x),y)
    x['note']='\n'.join(l if l is not m1 else 'Run the bus from'+q for l in ls)
    cut('Check it, then power it up','The left and middle gauges find zero','Power it up and read the lights')
    S['Panel 3: solder the displays and modules']['title']='Panel 3: solder the displays and I2C switch'; x=S['Check it, then power it up']; x['title']='Check it before you power it'
    # Number every step within its group, so that the list reads as chapters
    G=[('Panel 1',lambda t:t.startswith('Panel 1')),('Panel 2',lambda t:t.startswith('Panel 2')),('Panel 3',lambda t:t.startswith('Panel 3')),('Panel 4',lambda t:t.startswith('Panel 4'))]
    T=[x['title'] for x in d['steps']]
    a=next(i for i,t in enumerate(T) if t.startswith('Stand')); c=T.index('Mount the controls panel'); e=T.index('Make and test the supply cable')
    grp={}
    for i,t in enumerate(T):
        g='Start' if i==0 else next((n for n,h in G if h(t)),None) or ('Stand' if a<=i<c else 'Connect' if c<=i<e else 'Power')
        grp.setdefault(g,[]).append(d['steps'][i])
    for g,xs in grp.items():
        if g=='Start': continue
        for k,x in enumerate(xs,1):
            t=x['title'].split(': ',1)[-1] if x['title'].startswith(('Panel','Stand')) else x['title']
            x['title']=f"{g} ({k} of {len(xs)}): {t[0].lower()+t[1:] if not t.startswith('LED') else t}"; assert len(x['title'])<=80,x['title']
    n['title']='Read first: the order, wires and colors'
    n['note']="The build goes in this order. Finish one group before you start the next:\n"+'\n'.join(f"{g}, {len(grp[k])} steps: {w}" for k,g,w in [('Panel 1','Panel 1','the controls'),('Panel 2','Panel 2','the gauges'),('Panel 3','Panel 3','the displays'),('Panel 4','Panel 4','ShiftBus'),('Stand','Stand','inserts, boards, covers and supply'),('Connect','Connect','mount the panels and join them to the boards'),('Power','Power','supply cable, checks and first start')])+"\n"+n['note']
    json.dump({g:[x['title'] for x in xs] for g,xs in grp.items()},open(P+'groups.json','w'))
    c=sum(len(w['color']) if isinstance(w['color'],list) else 1 for x in d['steps'] for w in x.get('wires',[])); print('wires',c); assert c<=100
