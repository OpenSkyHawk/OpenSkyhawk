# After joined.py. Draws every wire in the whole rig: the ones inside the finished panels, and each wire of the cables
import json,sys
P='<scratch>/'; sys.path.insert(0,P)
import mods; PN=mods.build()
F=P+'cad-74f0/project/build_it.tab.txt'; d=json.load(open(F)); st=d['steps']
def T(k):
    r=[x for x in st if k in x['title']]; assert len(r)==1,(k,len(r)); return r[0]
mm=lambda *v:[f'{round(x,2)} mm' for x in v]; pt=lambda p,*v:[p,*mm(*v)]
pin=lambda part,kind,ns,z=5.72:[pt(part,*PN[kind][n],z) for n in ns]
def w(c,a,b,d='1.4 mm',ends=('solder','solder'),**k): return {"color":c,"d":d,"from":a,"to":b,"ends":list(ends),**k}
V3,GN,CL,DA='white','black','yellow','blue'
def bus(b,x0,y0,step=4.2): return [pt(b,x0-(5.5 if n>4 else 0),y0-step*((n-1)%4),14.4) for n in range(1,9)]
OUT_B,IN_A=bus('panel_group_b',12.23,-17.3),bus('panel_group_a',12.16,-38.45)
BUSC=['red','red','orange',GN,'green','gray',GN,GN]
# jumpers on the modules
x=T("solder board A's modules")
def jump(e): return [w([GN]*3,pin(e,'mod_mcp',['S.A2','S.A1','S.A0']),pin(e,'mod_mcp',['S.A1','S.A0','S.GND']),'1 mm'),w(V3,pin(e,'mod_mcp',['S.RESET'])[0],pin(e,'mod_mcp',['S.VCC'])[0],'1 mm')]
x['wires']+=jump('expander_a')+[w(GN,pin('analog_in','mod_ads',['ADDR'])[0],pin('analog_in','mod_ads',['GND'])[0],'1 mm')]
x['note']=x['note'].replace("\nThe drawing shows only the two plug cables.","")
T("solder board B's port expander")['wires']+=jump('expander_b')
J=lambda n:pt('panel_group_a',88.52 if n%2 else 91.06,-49.3-2.54*((n-1)//2),10.1)
AP=('attached','plug')
c,g,s,l='p1_controls.','p2_gauges.','p3_displays.','p4_shiftbus.'
x=T('connect the controls panel to board A')
x['wires']+=[w('purple',c+'button',J(3),ends=AP),w([V3]*2,c+'pots[0]',[J(1),J(2)],ends=AP),w([GN]*2,c+'encoders[1]',[J(13),J(14)],ends=AP)]
x['note']='\n'.join(q for q in x['note'].split('\n') if not q.startswith('The drawing leaves out'))
x=T('connect the gauges panel')
x['wires']+=[w('red',pt(g+'led_resistor',7.5,0,0),pt('panel_group_b',68.46,-8.01,14.4),'1.6 mm',AP),w(GN,pt(g+'mark_leds[0]',-1.27,0,-4),pt('panel_group_b',68.46,-13.51,14.4),'1.6 mm',AP)]
x['note']='\n'.join(q for q in x['note'].split('\n') if not q.startswith('The drawing leaves out'))
x=T('connect the displays and ShiftBus'); q=x['wires'][1]; assert q['color']=='gray'
x['wires'][1]=w([GN,V3,CL,DA],[pt(s+'display_c',17.8,y,-2.7) for y in(-3.81,-1.27,1.27,3.81)],[pt('panel_group_b',v,-68.33,9) for v in(43.66,48.66,41.16,38.66)],ends=AP)
x=T('feed 5 V to the motor'); x['wires'].insert(0,w(BUSC,OUT_B,IN_A,'2 mm',('plug','plug')))
x=T('plug in and tie the cables'); W=x['wires']; assert len(W)==4 and W[3]['to'][0]=='panel_group_a'; W.pop(3)
W[0]=w(['red','orange',GN,GN],[pt('psu',a,-135,43+b) for a,b in((-2.1,2.1),(-2.1,-2.1),(2.1,2.1),(2.1,-2.1))],[pt('pdu',71.94,-11.51,14.4),pt('pdu',71.94,-7.3,14.4),pt('pdu',77.44,-11.51,14.4),pt('pdu',77.44,-7.3,14.4)],'2 mm',('plug','plug'))
# the page draws 100 wires at most, and the panels hold 86 more, which their own builds show
y=T('mount the controls'); y['note']+="\nThe finished panels are drawn here without the wires inside them. Each panel's own build shows those."
x=st[0]; L=x['note'].split('\n'); L=[("A thick gray line in a drawing is a bus cable with eight wires inside. Every wire gets its own pin, and no two pins may touch." if q.startswith('A thick gray line') else q) for q in L]; x['note']='\n'.join(L)
n=sum(len(q['color']) if isinstance(q['color'],list) else 1 for x in st for q in x.get('wires',[]))
assert n<=100; print('all wires',n,'entries',sum(len(x.get('wires',[])) for x in st),{x['title'][:16]:sum(len(q['color']) if isinstance(q['color'],list) else 1 for q in x['wires']) for x in st if x.get('wires')})
open(F,'w').write(json.dumps(d,indent=1,ensure_ascii=False))
# ShiftBus build: the jumpers that hold the shift registers' fixed pins
F4=P+'p4_only_new/build_it.tab.txt'; e=json.load(open(F4)); x=[q for q in e['steps'] if 'solder the shift registers' in q['title'].lower()]; assert len(x)==1; x=x[0]
def jp(col,m,kind,a,b): return w(col,pin('p4_shiftbus.'+m,kind,[a])[0],pin('p4_shiftbus.'+m,kind,[b])[0],'1 mm')
if not any(q['d']=='1 mm' for q in x['wires']):
    x['wires']+=[jp(GN,'shift_in[0]','mod_165','R.CE','R.GND'),jp(GN,'shift_in[1]','mod_165','L.SER_IN','L.GND')]
    for m,S_ in(('shift_out[0]','L'),('shift_out[1]','R')): x['wires']+=[jp(GN,m,'mod_595',S_+'.OE',S_+'.GND'),jp(V3,m,'mod_595',S_+'.SRCLR',S_+'.VCC')]
    open(F4,'w').write(json.dumps(e,indent=1,ensure_ascii=False))
