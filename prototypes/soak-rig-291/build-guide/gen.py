import json,html,re,sys,base64,io
S='<scratch>/'; sys.path.insert(0,S)
import mods
from PIL import Image
d=json.load(open(S+'full_build.json')); rig=json.load(open(S+'cad-74f0/project/build_it.tab.txt'))
# panel steps from the whole build, everything else as the rig's own Build it now says it
R={x['title']:x for x in rig['steps']}; d['steps']=[R.get(x['title'],x) for x in d['steps']]
for x in d['steps']: x['note']='\n'.join(q for q in x['note'].split('\n') if not q.startswith("It's wired exactly like")); G=json.load(open(S+'groups.json'))
N={x['title']:x['note'] for x in d['steps']}
C={'3.3 V':'#ffffff','GND':'#111111','SDA':'#2f6fe0','SCL':'#f2c500','5 V':'#f07c12','12 V':'#d3221c','green':'#1f9d4d','purple':'#8142c9','gray':'#8b8f94','brown':'#8a4b1c'}
# ---- boards, from the same pin tables as the 3D models. x right, y down, in mm
def board(kind,name,x,y):
    m=mods.M[kind]; return dict(name=name,x=x,y=y,L=m['L'],W=m['W'],col=m['color'],pins={p[0]:(p[1],-p[2],p[3]) for p in m['pins']},mcp=kind=='mod_mcp')
def block(name,x,y,L,W,pins,col='#6d5634'): return dict(name=name,x=x,y=y,L=L,W=W,col=col,pins=pins,mcp=False)
def hdr(names,side='b',v=0,p=4): return {n:((i-(len(names)-1)/2)*p,v,side) for i,n in enumerate(names)}
W=lambda a,b,c,n='':dict(a=a,b=b,c=c,n=n)
def drv(): 
    B={'M':block('Motor, from behind',0,-24,36,14,{'coil 1 A':(13.5,4.5,'b'),'coil 1 B':(4.8,4.5,'b'),'coil 2 A':(-4.8,4.5,'b'),'coil 2 B':(-13.5,4.5,'b')},'#8d8a80'),'D':board('mod_drv','Motor driver, DRV8833',0,6)}
    # the driver's outputs are along its bottom edge, so the motor sits below it
    B['D']['y']=-14; B['M']['y']=16
    for k,(x,y,s) in list(B['M']['pins'].items()): B['M']['pins'][k]=(x,-4.5,'t')
    return B
MAPS={
'motor':dict(title='Motor to driver',sub='The same for all three gauges. Names face you, as they do from behind.',B=drv(),w=[
 W('M.coil 1 A','D.OUT1','green'),W('M.coil 1 B','D.OUT2','purple'),W('M.coil 2 A','D.OUT3','gray'),W('M.coil 2 B','D.OUT4','brown'),W('D.EEP','D.VCC','5 V','Short wire on the board')]),
'p3':dict(title='Displays panel, from behind',sub='The switch sits with its names facing you. Check each display’s own pin order. The right display isn’t here, because it goes straight to board B.',B={
 'SW':board('mod_mux','I2C switch, TCA9548A',0,2),
 'L':block('Left display, 0.91 inch, MUX 0',18,34,28,11,hdr(['VCC','GND','SCL','SDA'],'t',-2.5),'#24509c'),'Mid':block('Middle display, 1.3 inch, MUX 1',-18,34,28,11,hdr(['VCC','GND','SCL','SDA'],'t',-2.5),'#24509c')},w=[
 W('SW.VIN','L.VCC','3.3 V'),W('SW.GND','L.GND','GND'),W('SW.SC0','L.SCL','SCL'),W('SW.SD0','L.SDA','SDA'),
 W('SW.VIN','Mid.VCC','3.3 V'),W('SW.GND','Mid.GND','GND'),W('SW.SC1','Mid.SCL','SCL'),W('SW.SD1','Mid.SDA','SDA'),
 W('SW.RST','SW.VIN','3.3 V','Fixed'),W('SW.A0','SW.GND','GND','Fixed'),W('SW.A1','SW.GND','GND','Fixed'),W('SW.A2','SW.GND','GND','Fixed')]),
'bexp':dict(title='Board B’s port expander',sub='The expander’s names face you.',B={
 'EX':dict(board('mod_mcp','Port expander, MCP23017',0,4),side=1),
 'J':block('Plug B I2C1, into J_I2C1 on board B',-21,38,42,11,hdr(['1','2','3','4','5','6','7','8'],'t',-2.5,4.6),'#6d7175')},w=[
 W('EX.S.SDA/SI','J.1','SDA'),W('EX.S.SCL/SCK','J.2','SCL'),W('EX.S.GND','J.3','GND'),W('EX.S.VCC','J.5','3.3 V'),dict(W('EX.ITA','J.6','green'),o=64),dict(W('EX.ITB','J.7','gray'),o=40),
 W('EX.S.RESET','EX.S.VCC','3.3 V','Fixed'),W('EX.S.A0','EX.S.GND','GND','Fixed'),W('EX.S.A1','EX.S.GND','GND','Fixed'),W('EX.S.A2','EX.S.GND','GND','Fixed')]),
'bexp2':dict(title='Middle gauge to board B’s port expander',sub='The expander’s names face you. B0 to B3 are in the inner row.',B={
 'G':block('Middle gauge, wires from its driver',0,-30,30,11,hdr(['IN1','IN2','IN3','IN4'],'b',2.5)),
 'EX':dict(board('mod_mcp','Port expander, MCP23017',0,4),side=1)},w=[
 W('G.IN1','EX.B0','green'),W('G.IN2','EX.B1','purple'),W('G.IN3','EX.B2','gray'),W('G.IN4','EX.B3','brown')]),
'bexp3':dict(title='I2C switch to board B’s port expander',sub='The expander’s names face you. SDA and SCL join wires that are already there. Ground is the outer pin of the VCC/GND pair and 3.3 V is the inner one.',B={
 'EX':dict(board('mod_mcp','Port expander, MCP23017',0,4),side=1),
 'C':block('Cable from the displays panel’s I2C switch',0,38,42,11,hdr(['SDA','SCL','GND','3.3 V'],'t',-2.5),'#6d7175')},w=[
 W('EX.S.SDA/SI','C.SDA','SDA'),W('EX.S.SCL/SCK','C.SCL','SCL'),dict(W('EX.GND','C.GND','GND'),o=64),dict(W('EX.B.VCC','C.3.3 V','3.3 V'),o=40)]),
'p4a':dict(title='Shift registers, from behind',sub='OUT 2 is really on the carrier’s other side. It is drawn below here so that you can see its pins. A name on a module’s left and right side is the same pin, so use whichever is nearer.',B={
 'OUT1':board('mod_595','OUT 1',-50,0),'IN2':board('mod_165','IN 2',0,0),'IN1':board('mod_165','IN 1',40,0),'OUT2':board('mod_595','OUT 2',2,38)},w=[
 W('IN2.R.SER_OUT','IN1.L.SER_IN','purple'),W('IN2.R.SH/LD','IN1.L.SH/LD','gray'),W('IN2.R.CLK','IN1.L.CLK','SCL'),W('IN2.R.CE','IN1.L.CE','GND'),W('IN2.R.GND','IN1.L.GND','GND'),W('IN2.R.VCC','IN1.L.VCC','3.3 V'),
 W('OUT1.R.SRCLK','IN2.L.CLK','SCL'),W('OUT1.R.GND','IN2.L.GND','GND'),W('OUT1.R.VCC','IN2.L.VCC','3.3 V'),
 W('OUT1.R.SEROUT','OUT2.L.SERIN','purple'),W('OUT1.R.RCLK','OUT2.L.RCLK','gray'),W('OUT1.R.SRCLK','OUT2.L.SRCLK','SCL'),W('OUT1.R.GND','OUT2.L.GND','GND'),W('OUT1.R.VCC','OUT2.L.VCC','3.3 V'),
 W('IN2.L.CE','IN2.L.GND','GND','Fixed'),W('IN2.L.SER_IN','IN2.L.GND','GND','Fixed'),W('OUT1.R.OE','OUT1.R.GND','GND','Fixed'),W('OUT1.R.SRCLR','OUT1.R.VCC','3.3 V','Fixed'),W('OUT2.R.OE','OUT2.R.GND','GND','Fixed'),W('OUT2.R.SRCLR','OUT2.R.VCC','3.3 V','Fixed')]),
}
LIST={ # wires with no map
'mot':[(f'{g} driver, IN{i+1}',f'Tag {t}',c) for g,ts in(('Left',('PA0','PA1','PA2','PA3')),('Middle',('B0','B1','B2','B3')),('Right',('E','F','G','H'))) for i,(t,c) in enumerate(zip(ts,('green','purple','gray','brown')))],
'braid':[(f'Right gauge, IN{i+1}',f'OUT 1, output {t}',c) for i,(t,c) in enumerate(zip('EFGH',('green','purple','gray','brown')))],
'p4b':[('Encoder A','IN 1, input A','SCL'),('Encoder B','IN 1, input B','SDA'),('Encoder button, either leg','IN 1, input C','purple'),('IN 1, GND','Encoder C','GND'),('Encoder C','Encoder button, other leg','GND'),('Toggle, one outer terminal','IN 2, input A','SCL'),('Toggle, other outer terminal','IN 2, input B','SDA'),('Encoder button, ground leg','Toggle, middle terminal','GND'),
 ('OUT 1, output A','1 kΩ, then LED 1 long leg','green'),('OUT 1, output B','1 kΩ, then LED 2 long leg','green'),('OUT 2, output A','1 kΩ, then LED 3 long leg','green'),('OUT 2, output B','1 kΩ, then LED 4 long leg','green'),('Toggle, middle terminal','LED 1 short leg','GND'),('LED 1 short leg','LED 2, then 3, then 4 short leg','GND'),
 ],
'pull':[(f'IN {m}, input {q}','10 kΩ, then '+t,'3.3 V') for m,q,t in((1,'A','IN 1, input D'),(1,'B','IN 1, input D'),(1,'C','IN 1, input D'),(2,'A','IN 2, input C'),(2,'B','IN 2, input C'))]+[('IN 1, D to E, F, G and H','IN 1, VCC','3.3 V'),('IN 2, C to D, E, F, G and H','IN 2, VCC','3.3 V')],
'mods':[('Port expander VCC','3.3 V','3.3 V'),('Port expander GND','Ground','GND'),('Port expander RESET','3.3 V','3.3 V'),('Port expander address pins A0, A1, A2','Ground','GND'),('Analog module VDD','3.3 V','3.3 V'),('Analog module GND','Ground','GND'),('Analog module ADDR','Ground','GND')],
'btn':[('Pushbutton switch, one pin','Wire PUSH','green'),('The same pin','10 kΩ, then the white 3.3 V wire','3.3 V'),('Pushbutton switch, other pin','Ground','GND'),('Pushbutton lamp, +','1 kΩ, then wire LAMP +','green'),('Pushbutton lamp, -','Ground','GND')],
'res':[(f'Encoder {i}, {q}','10 kΩ, then the white 3.3 V wire','3.3 V') for i in(1,2) for q in('A','B',f'button SW{i}')]+[('Toggle, outer terminal','10 kΩ, then the white 3.3 V wire','3.3 V')]+[(f'5-position switch, {i}','10 kΩ, then the white 3.3 V wire','3.3 V') for i in range(1,6)]+[('5 mm LED, long leg','1 kΩ, then wire LED','green')]+[q for n,t in(('Pot 1, middle leg','POT 1'),('Pot 2, middle leg','POT 2'),('12-position switch, middle contact','12-POS')) for q in((n,f'1 kΩ, then wire {t}','green'),(f'Wire {t}, at the resistor','100 nF, then ground','GND'))],
'ctlout':[('POT 1, middle leg', 'J11 pin 4', 'green'), ('12-POS, middle contact', 'J11 pin 6', 'green'), ('ENC 1 A', 'J11 pin 8', 'green'), ('ENC 1 B', 'J11 pin 10', 'green'), ('SW1, encoder 1’s button', 'J11 pin 9', 'green'), ('PUSH, pushbutton switch', 'J11 pin 12', 'green'), ('LAMP +, pushbutton lamp', 'J11 pin 3', 'green'), ('ENC 2 A', 'Port expander A0', 'green'), ('ENC 2 B', 'Port expander A1', 'green'), ('TOGGLE, outer terminal', 'Port expander A2', 'green'), ('SW2, encoder 2’s button', 'Port expander A3', 'green'), ('5P-1, 5-position switch, 1', 'Port expander B0', 'green'), ('5P-2, 5-position switch, 2', 'Port expander B1', 'green'), ('5P-3, 5-position switch, 3', 'Port expander B2', 'green'), ('5P-4, 5-position switch, 4', 'Port expander B3', 'green'), ('5P-5, 5-position switch, 5', 'Port expander B4', 'green'), ('LED, 5 mm LED’s long leg', 'Port expander B7', 'green'), ('POT 2, middle leg', 'Analog module A0', 'green'), ('3V3, pots, 12-position switch and pull-ups', 'J11 pins 1 and 2', '3.3 V'), ('GND, every control', 'J11 pins 13 and 14', 'GND'), ('BL +, backlight red', 'J_BL1 pin 1', '12 V'), ('BL -, backlight black', 'J_BL1 pin 2, never to GND', 'GND')],
'ctl':[('Pot 1, middle leg','J11 pin 4','green'),('12-position switch, middle contact','J11 pin 6','green'),('Encoder 1, A','J11 pin 8','green'),('Encoder 1, B','J11 pin 10','green'),('Encoder 1, button SW1','J11 pin 9','green'),('Pushbutton, one switch pin','J11 pin 12','green'),('Pushbutton lamp, +','J11 pin 3','green'),
 ('Encoder 2, A','Port expander A0, outer row','green'),('Encoder 2, B','Port expander A1, outer row','green'),('Toggle, outer terminal','Port expander A2, outer row','green'),('Encoder 2, button SW2','Port expander A3, outer row','green'),('5-position switch, 1','Port expander B0, inner row','green'),('5-position switch, 2','Port expander B1, inner row','green'),('5-position switch, 3','Port expander B2, inner row','green'),('5-position switch, 4','Port expander B3, inner row','green'),('5-position switch, 5','Port expander B4, inner row','green'),('5 mm LED, long leg','Port expander B7, inner row','green'),
 ('Pot 2, middle leg','Analog module A0','green'),('The white 3.3 V wire','J11 pins 1 and 2','3.3 V'),('Every control’s ground wire','J11 pins 13 and 14','GND')],
'v5':[('Gauges panel, 5V','Board B, J_BUS_OUT pin 3','5 V'),('Gauges panel, GND','Board B, J_BUS_OUT pin 4','GND')],
'v5p':[('Left driver VCC','Middle driver VCC','5 V'),('Left driver GND','Middle driver GND','GND'),('Middle driver VCC','Right driver VCC','5 V'),('Middle driver GND','Right driver GND','GND'),('Left driver VCC','Wire 5V, 400 mm','5 V'),('Left driver GND','Wire GND, 400 mm','GND')],
}
I2C=lambda x:[(1,'SDA','SDA'),(2,'SCL','SCL'),(3,'Ground','GND'),(4,'','') ,(5,'3.3 V','3.3 V')]+x+[(8,'','')]
PL={
'p3plug':[dict(n='B I2C2, from the right display',cols=8,p=I2C([(6,'',''),(7,'','')]))],
'p4plug':[dict(n='B SR',cols=7,p=[(1,'IN 1 CLK','SCL'),(2,'OUT 1 SERIN','green'),(3,'IN 1 SER_OUT','SDA'),(4,'IN 1 GND','GND'),(5,'IN 1 VCC','3.3 V'),(6,'IN 1 SH/LD','gray'),(7,'OUT 1 RCLK','purple')])],
'aplug':[dict(n='A I2C1, from the port expander',cols=8,p=I2C([(6,'ITA','green'),(7,'ITB','gray')])),dict(n='A I2C2, from the analog module',cols=8,p=I2C([(6,'',''),(7,'','')]))],
'j11a':[dict(n='J11 on board A',cols=7,two=True,p=[(1,'3.3 V','3.3 V'),(2,'3.3 V','3.3 V'),(3,'Button lamp','green'),(4,'Pot 1','green'),(5,'',''),(6,'12-position','green'),(7,'',''),(8,'Encoder 1 A','green'),(9,'Encoder 1 SW1','green'),(10,'Encoder 1 B','green'),(11,'',''),(12,'Button','green'),(13,'Ground','GND'),(14,'Ground','GND')]),dict(n='J_BL1 on board A',cols=2,p=[(1,'LEDs red','12 V'),(2,'LEDs black','GND')])],
'j11b':[dict(n='J11 on board B, left gauge',cols=7,two=True,p=[(k,{4:'IN1',6:'IN2',8:'IN3',10:'IN4'}.get(k,''),{4:'green',6:'purple',8:'gray',10:'brown'}.get(k,'')) for k in range(1,15)]),dict(n='J_BL1 on board B',cols=2,p=[(1,'LEDs red','12 V'),(2,'LEDs black','GND')])],
'supply':[dict(n='J1 on the power board',cols=2,two=True,p=[(1,'+12 V','12 V'),(2,'+5 V','5 V'),(3,'Ground','GND'),(4,'Ground','GND')])],
'bus':[dict(n='Each end of all three bus cables',cols=8,p=[(1,'12 V','12 V'),(2,'12 V','12 V'),(3,'5 V','5 V'),(4,'Ground','GND'),(5,'CANH','green'),(6,'CANL','gray'),(7,'Ground','GND'),(8,'Ground','GND')])],
}
# step title ending -> what to show, and the starts of note lines that it replaces
X={
'fit and wire the five red LEDs':dict(leds=1),
'knobs and wires':dict(list='ctlout',drop=["To board A's J11: POT 1",'To the port expander on','To the analog module on','Shared: 3V3','Backlight: BL']),
'solder the resistor ladder':dict(ladder=1),
'add the resistors':dict(cards=['pot','enc','sw5','tog','led'],list='res'),
'fit the button and LED':dict(cards=['btn'],list='btn'),
'solder the motors to their drivers':dict(map='motor',drop=["Solder one coil's","The drawing shows"]),
"join the drivers' 5 V":dict(list='v5p'),
"solder the drivers' input wires":dict(list='mot',drop=['The drawing shows']),
'solder the displays and I2C switch':dict(map='p3',drop=['Left display, 0.91','I2C switch: VIN','Both displays','The drawing leaves']),
"solder board B's port expander":dict(map='bexp',drop=['Port expander: RESET']),
'make its two board cables':dict(plugs='p3plug',drop=['Pin 1']),
'solder the shift registers':dict(map='p4a',drop=['IN 2 to IN 1','OUT 1 to OUT 2','Then the fixed pins']),
'add the pull-ups':dict(list='pull'),
'solder the controls and LEDs':dict(list='p4b',drop=['Encoder: A','Toggle: one','The drawing shows']),
'make its board cable and close it up':dict(plugs='p4plug',drop=['Pin 1']),
"solder board A's modules":dict(list='mods',plugs='aplug',drop=['Analog module: VDD','Cable A I2C']),
'connect the controls panel to board A':dict(list='ctl',plugs='j11a',drop=['J11 on board A takes','Pins 1 and 2','Pin 3, PB0','Pin 4, PA0','Pin 8, PA2','Port expander: outer','Analog module: POT 2']),
'connect the gauges panel':dict(map='bexp2',list='braid',plugs='j11b'),
'connect the displays and ShiftBus panels to board B':dict(map='bexp3'),
'feed 5 V to the motor drivers':dict(list='v5'),
'make and test the supply cable':dict(plugs='supply'),
'make the three bus cables':dict(plugs='bus',drop=['Make three bus' if 0 else '~']),
}
KEEP={'solder the displays and I2C switch':['Check each display’s pin order, since some put GND first and others VCC.'],"solder the drivers' input wires":['These are four separate wires, and no two pins may touch. Do all three drivers the same way.']}
used=set()
def step(t):
    note=N[t]; m=re.match(r'(.+) \((\d+) of (\d+)\): (.*)',t); key=m[4]; x=X.get(key,{}); L=note.split('\n')
    if x: used.add(key)
    out=[]
    for l in L:
        if any(l.startswith(p) for p in x.get('drop',[])): continue
        out.append(l)
    for p in x.get('drop',[]): assert p=='~' or any(l.startswith(p) for l in L),(t,p)
    out+= {k:v for k,v in KEEP.items()}.get(key,[])
    return dict(id=re.sub(r'[^a-z0-9]+','-',(m[1]+' '+key).lower()).strip('-'),t=key[0].upper()+key[1:],n=out,**{k:v for k,v in x.items() if k!='drop'})
def val(s): return re.sub(r'\{([^}]+)\}',lambda m:VAL[m[1]],s)
VAL={'controls.m7_d as length:1':'7.2 mm','controls.led_d as length:1':'6.5 mm','controls.toggle_d as length:1':'12.0 mm','toggle.body_w as length':'18 mm','toggle.body_l as length':'28.5 mm','displays.window_w as length':'24 mm','displays.window_h as length':'7 mm','controls.lamp_d as length:1':'3.2 mm','controls.lamp_flange_d as length:1':'4.1 mm','controls.lamp_l as length':'4 mm','psu.case_w as length':'150 mm','psu.case_d as length':'140 mm','psu.case_h as length':'86 mm','54 mm as length':'54 mm','30 mm as length':'30 mm','17 mm as length':'17 mm','displays.big_w as length:1':'36.3 mm','displays.big_h as length:1':'34.3 mm'}
mk=[(s['title'],s.get('note','')) for m in d['making'] for s in m['steps']]
def pr(f): return [dict(id='print-'+re.sub(r'[^a-z0-9]+','-',t.lower()).strip('-'),t=t.split(': ')[-1][0].upper()+t.split(': ')[-1][1:],n=val(n).split('\n')) for t,n in mk if f(t)]
img={}
for k,f in dict(all='f_all',p1='f_p1_controls',p2='f_p2_gauges',p3='f_p3_displays',p4='f_p4_shiftbus').items():
    im=Image.open(S+f+'.png').convert('RGBA'); px=im.load(); bg=px[2,2][:3]
    a=Image.new('L',im.size,255)
    from PIL import ImageDraw,ImageChops
    r=im.convert('RGB'); flood=r.copy()
    for c in((0,0),(im.width-1,0),(0,im.height-1),(im.width-1,im.height-1)): ImageDraw.floodfill(flood,c,(255,0,255),thresh=6)
    mask=ImageChops.difference(flood,Image.new('RGB',im.size,(255,0,255))).convert('L').point(lambda v:255 if v>0 else 0)
    im.putalpha(mask); im=im.crop(mask.getbbox()); im.thumbnail((900,700)); b=io.BytesIO(); im.quantize(128).save(b,'PNG',optimize=True); img[k]='data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
SEC=[
dict(id='start',name='Before you print',lead='Measure your real parts first. Several sizes in the design are still guesses.',img='all',steps=[dict(id='before-%d'%i,t=b['title'],n=val(b['note']).split('\n')) for i,b in enumerate(d['before'],1)]),
dict(id='panel-1',name='Panel 1, controls',lead='Print this one first. It tests every hole size the other panels use.',img='p1',view='5zzFUD3kPXPpLDJk8MM8QC',make=pr(lambda t:t.startswith('Panel 1') or 'knobs' in t),g='Panel 1'),
dict(id='panel-2',name='Panel 2, gauges',lead='Three motors, each with its own driver board stuck behind it.',img='p2',view='7MTU3VrKP2ogXByGSMPWng',make=pr(lambda t:t.startswith('Panel 2') or 'needle' in t),g='Panel 2'),
dict(id='panel-3',name='Panel 3, displays',lead='The left and middle displays share an I2C switch. The right one goes straight to board B.',img='p3',view='X7Fy7DaPncv741z3viLAVa',make=pr(lambda t:t.startswith('Panel 3')),g='Panel 3'),
dict(id='panel-4',name='Panel 4, ShiftBus',lead='Four shift registers on a carrier behind the panel.',img='p4',view='3xqx5MDCqANAecuBdNAHyd',make=pr(lambda t:t.startswith('Panel 4')),g='Panel 4'),
dict(id='stand',name='Stand',lead='Walls, base and boards. The deck and power supply go in after the wiring.',img='all',make=pr(lambda t:t.startswith('Stand')),g='Stand'),
dict(id='connect',name='Connect',lead='Each finished panel goes on as one unit. Mount all four, then join them to the two boards.',g='Connect'),
dict(id='power',name='Power up',lead='The supply and deck go in, then the cables, the last checks and the first start.',g='Power')]
for s in SEC:
    if 'g' in s: s['steps']=[step(t) for t in G[s.pop('g')]]
assert used==set(X),set(X)-used
ids=[x['id'] for s in SEC for x in s.get('make',[])+s['steps']]; assert len(ids)==len(set(ids))
# every wire end must name a real pin
for k,m in MAPS.items():
    for w in m['w']:
        for e in(w['a'],w['b']): b,p=e.split('.',1); assert p in m['B'][b]['pins'],(k,e)
import sch
for s in SEC: s['sch']={'start':'system','connect':'system'}.get(s['id'],s['id'])
READ=[l for l in N['Read first: the order, wires and colors'].split('\n') if not re.match(r'(The build goes|Panel \d,|Stand,|Connect,|Power,|A thick gray|Every wiring step|Colors in|The drawing first)',l)]
import pics
for k,v in PL.items():
    for p in v:
        if k=='bus': p['fit']=1
        p['svg']=pics.plug(p)
for s in SEC:
    if s['id'] in('connect','power'): s['cable']=1
data=dict(cards=pics.CARDS,rear=pics.rear(),cables=pics.CABLES,sec=SEC,maps=MAPS,lists=LIST,plugs=PL,colors=C,read=READ,sheets=sch.build())
t=open(S+'page/tpl.html').read().replace('/*DATA*/',json.dumps(data,ensure_ascii=False).replace('<','\\u003c')).replace('/*IMG*/',json.dumps(img))
open(S+'page/index.html','w').write(t); print(len(t),{s['id']:len(s['steps'])+len(s.get('make',[])) for s in SEC})
