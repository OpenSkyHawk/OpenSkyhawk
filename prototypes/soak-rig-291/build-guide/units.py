# After guide.py. Splits the whole build into one Build it for each panel and one for the rig, which mounts finished panels
import json,re,os,shutil,copy
P='<scratch>/'; S=P+'cad-74f0/project/'
full=json.load(open(S+'build_it.tab.txt')); assert full['steps'][1]['title'].startswith('Panel 1'),'run guide.py first'
json.dump(full,open(P+'full_build.json','w'),indent=1,ensure_ascii=False)
import sys; sys.path.insert(0,P)
import mods; PN=mods.build()
F=[0,-0.9397,0.342]; K=[0,0.9397,-0.342]; U=[0,0.342,0.9397]
V3,GN,CL,DA='white','black','yellow','blue'; COIL=["green","purple","gray","brown"]; IN=['IN1','IN2','IN3','IN4']
mm=lambda *v:[f'{round(x,2)} mm' for x in v]; pt=lambda p,*v:[p,*mm(*v)]
pin=lambda part,kind,ns,z=5.72:[pt(part,*PN[kind][n],z) for n in ns]
def w(c,a,b=None,d='1.4 mm',ends=('solder','solder'),**k): return {"color":c,"d":d,"from":a,"to":b,"ends":list(ends),**k}
LED=lambda n,i,x:pt(f'{n}[{i}]',x,0,-4)
def string(n,res,e1,e2): return [w('green',LED(n,i,-1.27),LED(n,i-1,1.27),'1.6 mm') for i in(4,3,2,1)]+[w('red',pt(res,-7.5,0,0),LED(n,4,1.27),'1.6 mm'),w('red',pt(res,7.5,0,0),mm(*e1),'1.6 mm',['solder']),w('black',LED(n,0,-1.27),mm(*e2),'1.6 mm',['solder'])]
PL=[x.split('|') for x in open(P+'vp.txt') if x.startswith('PLACES "main')]
O={re.search(r'#([^"]+)"',x[0])[1]:[json.loads(v) for v in x[2:6]] for x in PL}
CFG={
'p1_controls':dict(body='controls',n='Panel 1',title='Controls panel build',name='Controls panel',about='Solder, fit and wire the controls panel'),
'p2_gauges':dict(body='gauges',n='Panel 2',title='Gauges panel build',name='Gauges panel',about='Fit, clamp and solder the three gauges'),
'p3_displays':dict(body='displays',n='Panel 3',title='Displays panel build',name='Displays panel',about='Fit and solder the three displays'),
'p4_shiftbus':dict(body='lights',n='Panel 4',title='ShiftBus panel build',name='ShiftBus panel',about='Fit, solder and close up the ShiftBus panel')}
COLORS={'p1_controls':['controls_clear','controls_white'],'p2_gauges':['gauges_clear','gauges_white'],'p3_displays':['displays_white'],'p4_shiftbus':['lights_white']}
SOLDER=[{"name":"Heat-shrink, foam tape and small zip ties"}]
WIRE=lambda n:{"name":"Wire, 24 AWG silicone","note":n}
BUY={
'p1_controls':[{"name":"3 mm flat-top red LEDs","note":"The string behind the labels","count":5},{"name":"120 Ω resistor","note":"In line with the LED string's red wire","count":1},{"name":"1 kΩ resistor, 1%, leaded","note":"For the 12-position ladder","count":11},{"name":"1 kΩ resistor, leaded","note":"Three for the filters, one for the 5 mm LED and one for the button's lamp","count":5},{"name":"10 kΩ resistor, leaded","note":"Pull-ups: one on each switch and encoder signal","count":13},{"name":"100 nF ceramic capacitor, leaded","note":"For the three filters","count":3},{"name":"M3 × 5 mm set screw, cup point","note":"One for each knob","count":6},WIRE("White 3.3 V, black ground, red for the LED string, and a few colors for the signals"),*SOLDER],
'p2_gauges':[{"name":"3 mm flat-top red LEDs","note":"The string behind the dials","count":5},{"name":"120 Ω resistor","note":"In line with the LED string's red wire","count":1},{"name":"Wire, 22 AWG silicone","note":"Orange and black, for the drivers' 5 V and ground"},WIRE("Green, purple, gray and brown for the motors, red and black for the LED string"),*SOLDER],
'p3_displays':[{"name":"8-pin JST XH plug and crimps","note":"For the right display's cable, B I2C2","count":1},WIRE("White 3.3 V, black ground, blue SDA, yellow SCL"),*SOLDER],
'p4_shiftbus':[{"name":"1 kΩ resistor, leaded","note":"One in line with each LED","count":4},{"name":"10 kΩ resistor, leaded","note":"Pull-ups for the encoder, its button and the toggle","count":5},{"name":"7-pin JST XH plug and crimps","note":"For the cable to board B's J_SR","count":1},WIRE("White 3.3 V, black ground, yellow, blue, green, purple and gray"),*SOLDER]}
TOOLS={'p1_controls':["Soldering iron","Multimeter","Wire strippers","Heat gun","Hot glue gun","M3 tap","1.5 mm hex key for the set screws","Small socket set or needle-nose pliers for the nuts","Current-limited bench supply"],
'p2_gauges':["Soldering iron","Multimeter","Wire strippers","Heat gun","Hot glue gun","2 mm hex key for the M3 flat screws","Crimp tool for JST XH contacts","Current-limited bench supply"],
'p3_displays':["Soldering iron","Multimeter","Wire strippers","2 mm hex key for the M3 flat screws","Crimp tool for JST XH contacts"],
'p4_shiftbus':["Soldering iron","Multimeter","Wire strippers","2 mm hex key for the M3 flat screws","1.5 mm hex key for the set screw","Crimp tool for JST XH contacts","Heat gun"]}
DROP=('The drawing shows the left','The drawing leaves out the middle',"It's wired exactly like")
def panel(p):
    c=CFG[p]; l=p+'.'; o,X,Y,Z=O[l+c['body']]
    def loc(v):
        q=[float(a.split()[0])-b for a,b in zip(v,o)]; return [f'{sum(a*b for a,b in zip(q,A)):.2f} mm' for A in(X,Y,Z)]
    def fix(v):
        if v in(F,K,U): return {str(F):'-y',str(K):'+y',str(U):'+z'}[str(v)]
        if isinstance(v,dict): return {k:fix(q) for k,q in v.items()}
        if isinstance(v,list):
            if len(v)==3 and all(isinstance(q,str) and q.endswith(' mm') for q in v): return loc(v)
            return [fix(q) for q in v]
        return v
    st=fix(copy.deepcopy([x for x in full['steps'] if x['title'].startswith(c['n']+' (')]))
    for x in st:
        t=x['title'].split(': ',1)[1]; x['title']=t[0].upper()+t[1:]
        x['note']='\n'.join(q for q in x['note'].split('\n') if not q.startswith(DROP))
    def T(k):
        r=[x for x in st if x['title'].startswith(k)]; assert len(r)==1,k; return r[0]
    st[0].setdefault('moves',[]).insert(0,{"add":[l+q for q in COLORS[p]],"on":l+c['body'],"from":'-y',"up":'-y'}); st[0].pop('show',None)
    def free(q):  # a point in a part's own axes, as a plain point, for a loose end
        x,y,z=[float(a.split()[0]) for a in q[1:]]; po=[a-b for a,b in zip(O[q[0]][0],o)]; e=[sum(a*b for a,b in zip(po,A)) for A in(X,Y,Z)]
        return mm(e[0]+x,e[1]-z,e[2]+y)
    # wires that the whole rig's drawing has no room for. Pigtails run straight back, a short way
    def tail(names,part,cols,z,z2=-46,spread=1.0): return w(cols,[pt(l+part,*q,z) for q in names],[pt(l+part,q[0]*spread,q[1]*spread,z2) for q in names],'1.4 mm',['solder'])
    if p=='p1_controls':
        bt,le,en,ew,tg=l+'button',l+'led',l+'encoders',l+'eight_way',l+'toggle'
        # a signal wire leaves its leg sideways, clear of the resistor that stands on it
        def side(part,a,z,b,z2,c): return w(c,pt(part,*a,z),free(pt(part,*b,z2)),'1.4 mm',['solder'],via=[free(pt(part,*b,z-3))])
        def far(part,a,z,z2,c): return w(c,pt(part,*a,z),free(pt(part,*a,z2)),'1.4 mm',['solder'])
        up=lambda i: pt(f'{l}pull_ups[{i}]',0,0,12.2)
        one=lambda n: pt(l+n,1.27,0,-28.1)
        end=lambda fr,part,a,z2,c: w(c,fr,free(pt(part,*a,z2)),'1.4 mm',['solder'])
        link=lambda i,j,**k: w(V3,up(i),up(j),'1 mm',**k)
        T('Fit the button')['wires']=[side(bt,(0,-3.1),-23.5,(2.6,-5.2),-46,'green'),far(bt,(0,3.1),-23.5,-46,GN),end(one('lamp_resistors[1]'),bt,(-5.9,-3.8),-46,'purple'),far(bt,(-5.9,3.8),-23.5,-46,GN),end(up(12),bt,(0,-3.1),-46,V3),end(one('lamp_resistors[0]'),le,(1.27,0),-36,'green'),far(le,(-1.27,0),-12.5,-36,GN)]
        T('Fit the button')['note']+="\nIn the drawing, green and black are the button's switch, and purple and black its lamp. Go by the + and - marks on yours."
        T('Fit the pots')['wires']=[q for i in(0,1) for q in(far(f'{l}pots[{i}]',(-5.1,-12),-3.9,-36,GN),end(one(f'filter_resistors[{i}]'),f'{l}pots[{i}]',(0,-12),-36,'green'),far(f'{l}pots[{i}]',(5.1,-12),-3.9,-36,V3))]
        for i in(0,1):
            e=f'{en}[{i}]'
            T('Fit the pots')['wires']+=[side(e,(-2.45,-7.75),-9.4,(-4.6,-9.6),-36,'green'),far(e,(0,-7.75),-9.6,-36,GN),side(e,(2.45,-7.75),-9.4,(4.6,-9.6),-36,'purple'),side(e,(2.45,7.15),-9.4,(4.6,9),-36,'gray'),far(e,(-2.45,7.15),-9.6,-36,GN),end(up(3*i+1),e,(2.45,-7.75),-36,V3),link(3*i+1,3*i+2),link(3*i,3*i+1,via=[free(pt(e,0,-5.4,-22.2))])]
        from math import cos,sin,radians as r
        E=[(7.1*cos(r(a)),7.1*sin(r(a))) for a in(67.5,112.5,157.5,202.5,247.5)]
        T('Fit the switches')['wires']=[side(ew,q,-14.1,(q[0]*1.5,q[1]*1.5),-36,cc) for q,cc in zip(E,('green','blue','yellow','purple','gray'))]+[link(6+i,7+i) for i in range(4)]+[end(up(6),ew,E[0],-36,V3),far(ew,(2.65,0),-14.2,-36,GN),side(tg,(0,-10),-27.9,(3,-11.5),-46,'green'),end(up(11),tg,(0,-10),-46,V3),far(tg,(0,0),-28,-46,GN)]
        for k in('Fit the button','Fit the pots','Fit the switches'): T(k)['note']+="\nThe drawing adds each part's wires here. You already soldered them on. It leaves out the heat-shrink, and white is the 3.3 V wire that joins the pull-ups."
        T('Fit the button')['note']=T('Fit the button')['note'].replace('You already soldered them on. It leaves','It leaves')
        T('Fit the switches')['note']+="\nThe drawing shows five legs of the small switch in a row. Go by the numbers on yours."
    if p=='p2_gauges':
        T('Fit and wire')['wires']=string(l+'mark_leds',l+'led_resistor',(56,20,45),(56,20,41))
        T('Solder the motors')['wires']=[w(COIL,[pt(f'{l}motors[{i}]',x,y,-14.6) for x,y in((-11.27,-2.5),(-11.27,-9.5),(11.27,-9.5),(11.27,-2.5))],pin(f'{l}driver_{n}','mod_drv',['OUT1','OUT2','OUT3','OUT4']),'1.2 mm') for i,n in enumerate('abc')]
        T('Solder the motors')['wires']+=[w(['orange'],pin(f'{l}driver_{n}','mod_drv',['EEP']),pin(f'{l}driver_{n}','mod_drv',['VCC']),'1 mm') for n in 'abc']
        O5='orange'; dv=lambda n,q:pin(f'{l}driver_{n}','mod_drv',[q])[0]
        T("Join the drivers")['wires']=[w(cc,dv(a_,q),dv(b_,q),'1.7 mm') for a_,b_ in('ab','bc') for cc,q in((O5,'VCC'),(GN,'GND'))]+[w(cc,dv('a',q),mm(-36.52+x_,44,27),'1.7 mm',['solder']) for cc,q,x_ in((O5,'VCC',1.27),(GN,'GND',-1.27))]
        a=T("Solder the drivers"); b=a['wires'][0]; dx=O[l+'driver_b'][0][0]-O[l+'driver_a'][0][0]
        def sh(q,i): return [f'{float(q[0].split()[0])+dx*i:.2f} mm',*q[1:]]
        a['wires']=[w(COIL,pin(f'{l}driver_{n}','mod_drv',IN),[sh(q,i) for q in b['to']],ends=['solder']) for i,n in enumerate('abc')]
        a['note']=a['note'].replace('These are four separate wires, and no two pins may touch. Do all three the same way.','')
        a['note']='\n'.join(q for q in a['note'].split('\n') if q)+"\nNo two pins may touch."
    if p=='p3_displays':
        MX=l+'i2c_switch'; a=T('Solder the displays')
        a['wires'][1]=w([V3,GN,CL,DA],[pt(l+'display_b',x,14.75,-4.6) for x in(-3.81,-1.27,1.27,3.81)],pin(MX,'mod_mux',['VIN','GND','SC1','SD1']))
        a['wires'].append(w([V3],pin(MX,'mod_mux',['RST']),pin(MX,'mod_mux',['VIN']),'1 mm'))
        a['wires']+=[w([GN],pin(MX,'mod_mux',[x]),pin(MX,'mod_mux',['GND']),'1 mm') for x in('A0','A1','A2')]
    if p=='p4_shiftbus':
        a=T('Solder the controls and LEDs'); I1,I2,O1,O2=l+'shift_in[0]',l+'shift_in[1]',l+'shift_out[0]',l+'shift_out[1]'
        up=lambda i:pt(f'{l}pull_ups[{i}]',0,0,11.6); lo=lambda i:pt(f'{l}pull_ups[{i}]',0,0,2); q='mod_165'
        T('Add the pull-ups')['wires']=[
          w([V3]*3,[up(0),up(1),up(2)],[up(1),up(2),*pin(I1,q,['D'])],'0.8 mm'),
          w([V3]*2,[up(3),up(4)],[up(4),*pin(I2,q,['C'])],'0.8 mm'),
          w([V3]*5,pin(I1,q,list('DEFGH')),pin(I1,q,[*'EFGH','R.VCC']),'0.8 mm'),
          w([V3]*6,pin(I2,q,list('CDEFGH')),pin(I2,q,[*'DEFGH','R.VCC']),'0.8 mm')]
        led=lambda i,x:pt(f'{l}bus_leds[{i}]',x,0,-12); res=lambda i:pt(f'{l}bus_resistors[{i}]',1.27,0,-27.6)
        enc=[pt(l+'bus_encoder',x,-7.75,-9.6) for x in(-2.45,2.45,0)]; sw=[pt(l+'bus_encoder',x,7.15,-9.6) for x in(2.45,-2.45)]; tog=[pt(l+'bus_toggle',0,y,-28) for y in(-10,10,0)]
        a['wires']=[
          w([CL,DA,'purple'],[*enc[:2],sw[0]],[lo(0),lo(1),lo(2)]),
          w([CL,DA],tog[:2],[lo(3),lo(4)]),
          w(['green']*2,pin(O1,'mod_595',['A','B']),[res(0),res(1)],via=[pt(l+'carrier',44,17,56),pt(l+'carrier',36,17,42)]),
          w(['green']*2,pin(O2,'mod_595',['A','B']),[res(2),res(3)]),
          w([GN]*4,[*pin(I1,'mod_165',['R.GND']),enc[2],sw[1],tog[2]],[enc[2],sw[1],tog[2],led(0,-1.27)]),
          w([GN]*3,[led(i,-1.27) for i in(0,1,2)],[led(i,-1.27) for i in(1,2,3)])]
        x=T('Make its board cable'); g=pin(O1,'mod_595',list('EFGH'))
        x['wires'].append(w(COIL,g,[mm(u,80,8) for u in(41.73,39.19,36.65,34.11)],ends=['solder']))
        x['note']+="\nThe four loose wires on OUT 1's E, F, G and H show where the right gauge's motor driver connects: IN1 to E, IN2 to F, IN3 to G, IN4 to H. They're the braid already on the gauges panel, so add no new wires here. You solder it on once both panels are on the stand."
    for x in st:
        for q in x.get('wires',[]):
            if len(q['ends'])==1 and isinstance(q['to'][0],list) and len(q['to'][0])==4: q['to']=[free(v) for v in q['to']]
    buy=BUY[p]; D=P+p+'_only/'
    if p=='p4_shiftbus': D=P+'p4_only_new/'
    shutil.rmtree(D,ignore_errors=True); os.makedirs(D)
    open(D+'main.asm.txt','w').write(f'partdown 3\nassembly "{c["name"]}" {{\n  // {c["n"]} of the soak rig, by itself, for its own soldering steps. The whole rig is in the design "Soak rig test panels"\n  use {p} = assembly("{p}.asm")\n}}\n')
    todo=[p+'.asm']; seen=set()
    while todo:
        f=todo.pop()
        if f in seen: continue
        seen.add(f); shutil.copy(f'{S}{f}.txt',D)
        if f.endswith(('.part','.asm')): todo+=re.findall(r'(?:part|assembly|import)\("([^"]+)"',open(f'{S}{f}.txt').read())
    for f in('printer.txt','manifest.txt'): shutil.copy(S+f,D)
    j=json.load(open(S+'design.json')); j['title']=c['title']; j.pop('suggest',None); j.pop('createdOnFiles',None); json.dump(j,open(D+'design.json','w'))
    json.dump({"title":"One panel by itself","reason":f"The {c['name'][0].lower() if p!='p4_shiftbus' else c['name'][0]}{c['name'][1:]} from the soak rig, alone, so that its build steps show nothing else."},open(D+'change.json','w'))
    json.dump({"title":"Build it","about":c['about'],"show":"build","format":full['format'],"buy":buy,"tools":TOOLS[p],"steps":st,"flexible":[f for f in full['flexible'] if f.startswith(l)]},open(D+'build_it.tab.txt','w'),indent=1,ensure_ascii=False)
    print(p,len(st),'steps',sum(len(q['color']) if isinstance(q['color'],list) else 1 for x in st for q in x.get('wires',[])),'wires')
for p in CFG: panel(p)
# ---------------- the rig, with finished panels
d=copy.deepcopy(full); st=[x for x in d['steps'] if not re.match(r'Panel \d \(',x['title'])]; d['steps']=st
def T(k):
    r=[x for x in st if k in x['title']]; assert len(r)==1,(k,len(r)); return r[0]
x=st[0]; x['title']='Read first: build the four panels, then the stand'
L=x['note'].split('\n'); i=next(i for i,q in enumerate(L) if q.startswith('The build goes')); j=next(i for i,q in enumerate(L) if q.startswith('Power, '))
L[i:j+1]=["Build each panel first, in its own design. Each opens by itself, with nothing else on the table:",f"Controls panel build, {sum(q['title'].startswith('Panel 1 (') for q in full['steps'])} steps",f"Gauges panel build, {sum(q['title'].startswith('Panel 2 (') for q in full['steps'])} steps",f"Displays panel build, {sum(q['title'].startswith('Panel 3 (') for q in full['steps'])} steps",f"ShiftBus panel build, {sum(q['title'].startswith('Panel 4 (') for q in full['steps'])} steps","The Soak rig build guide links to each one. Here, each panel arrives finished, as one unit. This build then has three parts:",*[q for q in x['note'].split('\n') if q.startswith(('Stand,','Connect,','Power,'))]]
L=[q.replace("The drawing first joins each printed part's white, black and clear pieces. Yours come off the printer as one piece.","The drawing first joins each cover's white, black and clear pieces. Yours come off the printer as one piece.") for q in L]
x['note']='\n'.join(L); x['moves']=[m for m in x['moves'] if m['on'] in('bridge_cover','pdu_cover')]
for n,k in(('p1_controls','mount the controls'),('p2_gauges','mount the gauges'),('p3_displays','mount the displays'),('p4_shiftbus','mount the ShiftBus')):
    T(k)['moves']=[{"add":n,"on":"rails","from":F},{"add":n+'_screws',"on":f"{n}.{CFG[n]['body']}","from":F,"by":"screw","with":"hex_key"}]
j11=lambda b,ns:[pt(b,88.52 if n%2 else 91.06,-49.3-2.54*((n-1)//2),10.1) for n in ns]
SRY={1:-39.66,2:-37.16,3:-34.66,4:-32.16,5:-29.66,6:-27.16,7:-24.66}; jsr=lambda ns:[pt('panel_group_b',90.03,SRY[n],9) for n in ns]
AP=['attached','plug']; AS=['attached','solder']; g,s,l,c='p2_gauges.','p3_displays.','p4_shiftbus.','p1_controls.'
def bl(n,b,via): return [w('red',pt(n+'led_resistor',7.5,0,0),pt(b,68.46,-8.01,14.4),'1.6 mm',AP,**({'via':[via[0]]} if via else {})),w('black',LED(n+('label_leds' if n==c else 'mark_leds'),0,-1.27),pt(b,68.46,-13.51,14.4),'1.6 mm',AP,**({'via':[via[1]]} if via else {}))]
x=T('connect the controls panel'); W=x['wires']
x['wires']=[W[0],W[1],W[2],W[3],w(['green','purple'],c+'encoders[0]',j11('panel_group_a',[8,10]),ends=AP),w('green',c+'button',j11('panel_group_a',[12])[0],ends=AP),w('gray',c+'encoders[0]',j11('panel_group_a',[9])[0],ends=AP),W[4],w('gray',c+'encoders[1]',pin('expander_a','mod_mcp',['A3'])[0],ends=AS),w(['green','blue','yellow','purple','gray'],c+'eight_way',pin('expander_a','mod_mcp',['B0','B1','B2','B3','B4']),ends=AS),w('green',c+'toggle',pin('expander_a','mod_mcp',['A2'])[0],ends=AS),W[6],W[7]]
x['wires'][2]=w('green',c+'pots[0]',j11('panel_group_a',[4])[0],ends=AP)
for q in x['wires'][:2]: q['ends']=AP
x['wires'][0]['from']=pt(c+'led_resistor',7.5,0,0); x['wires'][1]['from']=LED(c+'label_leds',0,-1.27)
N=x['note'].split('\n'); N=[q for q in N if not q.startswith(('The drawing shows the small','It leaves out encoder 1'))]+["The drawing leaves out the 3.3 V and ground wires and the button's lamp, whose pins are listed here."]; x['note']='\n'.join(N)
x=T('connect the gauges panel')
x['wires']=[w(COIL,pin(g+'driver_a','mod_drv',IN),j11('panel_group_b',[4,6,8,10]),ends=AP),w(COIL,pin(g+'driver_b','mod_drv',IN),pin('expander_b','mod_mcp',['B0','B1','B2','B3']),ends=AS),w(COIL,pin(g+'driver_c','mod_drv',IN),pin(l+'shift_out[0]','mod_595',['E','F','G','H']),ends=AS)]
x['note']=x['note'].replace("The drawing shows the left gauge's cable and the middle gauge's four wires.","The drawing leaves out the LED string's two wires.")
x=T('connect the displays'); MX=s+'i2c_switch'
J4=None
x['wires'][0]=w([DA,CL,GN,V3],pin(MX,'mod_mux',['SDA','SCL','GND','VIN']),pin('expander_b','mod_mcp',['S.SDA/SI','S.SCL/SCK','GND','B.VCC']),ends=AS)
x['note']=x['note'].replace("\nThe drawing leaves out the switch cable's 3.3 V wire.","")
J3={}
x['wires'][2]=w([CL,'green',DA,GN,V3,'gray','purple'],[*pin(l+'shift_in[0]','mod_165',['R.CLK']),*pin(l+'shift_out[0]','mod_595',['L.SERIN']),*pin(l+'shift_in[0]','mod_165',['R.SER_OUT','R.GND','R.VCC','R.SH/LD']),*pin(l+'shift_out[0]','mod_595',['L.RCLK'])],jsr(range(1,8)),ends=AP)
k3=x['wires'][1]; k3['from']=pt(s+'display_c',17.8,0,-2.7)
x=T('feed 5 V'); D=[g+f'driver_{n}' for n in 'abc']
x['wires'][0]['ends']=['solder','attached']
n=sum(len(q['color']) if isinstance(q['color'],list) else 1 for x in st for q in x.get('wires',[])); print('rig',len(st),'steps',n,'wires'); assert n<=100
d['about']='Mount the finished panels on the stand and connect everything'
# end each wiring step on the parts at the back, where the wires are
T('connect the controls panel')['show']=['panel_group_a','analog_in','expander_a','p1_controls.twelve_way']
T('connect the gauges panel')['show']=['panel_group_b','expander_b','p2_gauges.driver_b']
T('connect the displays')['show']=['panel_group_b','expander_b','p3_displays.i2c_switch','p4_shiftbus.shift_in[0]']
json.dump(d,open(S+'build_it.tab.txt','w'),indent=1,ensure_ascii=False)
