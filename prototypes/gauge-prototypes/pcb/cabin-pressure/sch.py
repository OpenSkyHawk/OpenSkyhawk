import re,uuid,os
R='~/Desktop/Dev Projects/A-4 Test/PCB/'
S='/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/'
D=R+'Center_Console/Instrument_Panel/Cabin_Pressure/'; N='Cabin_Pressure'
root=open('<scratch>/cabpcb/root_uuid').read().strip()
ns=uuid.UUID(root); uid=lambda k:str(uuid.uuid5(ns,k))   # same ids on every run
def blk(t,i):
    d=0;q=False
    for j in range(i,len(t)):
        c=t[j]
        if c=='"' and t[j-1]!='\\': q=not q
        if q: continue
        if c=='(':d+=1
        elif c==')':
            d-=1
            if d==0:return t[i:j+1]
def get(f,n): t=open(f).read(); i=t.find('(symbol "%s"'%n); assert i>=0,n; return blk(t,i)
LIB=R+'Libraries/OpenSkyhawk.kicad_sym'
# --- ITR20403 symbol, from KiCad's own ITR9608-F drawing with this part's pins
if '(symbol "ITR20403"' not in open(LIB).read():
    f=S+('Sensor_Optical' if 'ITR9608-F' in open(S+'Sensor_Optical.kicad_sym').read() else 'Sensor_Proximity')+'.kicad_sym'
    b=get(f,'ITR9608-F').replace('ITR9608-F','ITR20403')
    b=b.replace('OptoDevice:Everlight_ITR20403','OpenSkyhawk:Everlight_ITR20403').replace('https://www.everlighteurope.com/custom/files/datasheets/DRX-0000076.pdf','https://en.everlight.com/wp-content/plugins/ItemRelationship/product_files/pdf/ITR20403.pdf')
    b=re.sub(r'"Photointerrupter infrared LED with photo IC[^"]*"','"Slotted photointerrupter, IR LED and phototransistor, 3 mm slot, through-hole"',b)
    b=re.sub(r'5mm gap','3mm gap',b).replace('*ITR9608*','*ITR20403*')
    num={(-7.62,2.54):'2',(-7.62,-2.54):'1',(7.62,2.54):'4',(7.62,-2.54):'3'}; out='';i=0
    for m in list(re.finditer(r'\(pin \w+ \w+',b)):
        p=blk(b,m.start()); x,y=map(float,re.search(r'\(at ([-\d.]+) ([-\d.]+)',p).groups())
        q=re.sub(r'\(number "\d+"','(number "%s"'%num[(x,y)],re.sub(r'^\(pin \w+','(pin passive',p))
        out+=b[i:m.start()]+q; i=m.start()+len(p)
    b=out+b[i:]
    t=open(LIB).read().rstrip(); assert t.endswith(')')
    open(LIB,'w').write(t[:-1].rstrip()+'\n\t'+b+'\n)\n')
src={'Connector_Generic:Conn_01x06':S+'Connector_Generic.kicad_sym','Connector_Generic:Conn_01x03':S+'Connector_Generic.kicad_sym','74xx:74HC595':S+'74xx.kicad_sym','74xx:74HC165':S+'74xx.kicad_sym','Driver_Motor:DRV8833PWP':S+'Driver_Motor.kicad_sym','Regulator_Linear:AMS1117-3.3':S+'Regulator_Linear.kicad_sym','power:+5V':S+'power.kicad_sym','power:+3V3':S+'power.kicad_sym','Device:C_Polarized_Small':S+'Device.kicad_sym','Device:C_Small':S+'Device.kicad_sym','Device:R_Small':S+'Device.kicad_sym',
 'OpenSkyhawk:X27.589_Stepper':LIB,'OpenSkyhawk:LED_5050_Red':LIB,'OpenSkyhawk:ITR20403':LIB,'power:+12V':S+'power.kicad_sym','power:GND':S+'power.kicad_sym','power:PWR_FLAG':S+'power.kicad_sym'}
def flat(f,n):
    b=get(f,n); m=re.search(r'\(extends "([^"]*)"\)',b)
    if not m: return b
    base=flat(f,m[1]).replace('(symbol "%s'%m[1],'(symbol "%s'%n)
    for pm in re.finditer(r'\(property "([^"]*)" "((?:[^"\\]|\\.)*)"',b):
        base=re.sub(r'\(property "%s" "(?:[^"\\]|\\.)*"'%re.escape(pm[1]),lambda _:pm[0],base,count=1)
    return base
libs={k:flat(f,k.split(':')[1]) for k,f in src.items()}
pins={}
for k,b in libs.items():
    assert '(extends' not in b,k; pins[k]={}
    for m in re.finditer(r'\(pin \w+ \w+',b):
        p=blk(b,m.start()); x,y=map(float,re.search(r'\(at ([-\d.]+) ([-\d.]+)',p).groups()); pins[k][re.search(r'\(number "([^"]*)"',p)[1]]=(x,y)
items=[];g=lambda v:('%.4f'%v).rstrip('0').rstrip('.')
ef='(effects (font (size %s %s))%s)'
def sym(lib,ref,val,x,y,rot=0,rp=None,vp=None,**kw):
    pr=dict(re.findall(r'\(property "([^"]*)" "((?:[^"\\]|\\.)*)"',libs[lib])); pw=lib.startswith('power:')
    rp=rp or (x+2,y-1.3); vp=vp or (x+2,y+1.3); L=[]
    def prop(n,v,p,hide,j=' (justify left)'): L.append('(property "%s" "%s" (at %s %s %d)%s %s)'%(n,v,g(p[0]),g(p[1]),rot%180,' (hide yes)' if hide else '',ef%('1.27','1.27',j)))
    cj='' if pw or kw.get('ctr') else ' (justify left)'
    prop('Reference',ref,rp,pw,cj); prop('Value',val,vp,ref.startswith('#FLG'),cj)
    prop('Footprint',kw.get('fp',pr.get('Footprint','')),(x,y),True); prop('Datasheet',pr.get('Datasheet','').replace('~',''),(x,y),True)
    prop('Description',kw.get('desc',pr.get('Description','')),(x,y),True)
    for n in('IPN','LCSC','Rating','Tolerance'):
        if kw.get(n): prop(n,kw[n],(x,y),True)
    items.append('(symbol (lib_id "%s") (at %s %s %d) (unit 1) (body_style 1) (exclude_from_sim no) (in_bom %s) (on_board yes) (in_pos_files yes) (dnp no) (uuid "%s") %s %s (instances (project "%s" (path "/%s" (reference "%s") (unit 1)))))'%(lib,g(x),g(y),rot,'no' if pw else 'yes',uid(ref),' '.join(L),' '.join('(pin "%s" (uuid "%s"))'%(n,uid(ref+n)) for n in pins[lib]),N,root,ref))
    P={}
    for n,(a,b) in pins[lib].items():
        a,b=a,-b
        for _ in range(rot//90): a,b=b,-a
        P[n]=(x+a,y+b)
    return P
nw=0
def wire(*p):
    global nw
    for a,b in zip(p,p[1:]): nw+=1; items.append('(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid "%s"))'%(g(a[0]),g(a[1]),g(b[0]),g(b[1]),uid('w%d'%nw)))
def label(t,x,y,r=0): items.append('(label "%s" (at %s %s %d) (effects (font (size 1.27 1.27)) (justify %s bottom)) (uuid "%s"))'%(t,g(x),g(y),r,'right' if r==180 else 'left',uid('l%s%s%s'%(t,x,y))))
def text(t,x,y,s=1.27,bold=False): items.append('(text "%s" (exclude_from_sim no) (at %s %s 0) (effects (font (size %s %s)%s) (justify left top)) (uuid "%s"))'%(t.replace('\n','\\n'),g(x),g(y),s,s,' (bold yes)' if bold else '',uid('t%s%s'%(x,y))))
def junction(x,y): items.append('(junction (at %s %s) (diameter 0) (color 0 0 0 0) (uuid "%s"))'%(g(x),g(y),uid('j%s%s'%(x,y))))
pn=[0]
def pwr(k,x,y,rot=0):
    pn[0]+=1; o=-3.81 if k!='GND' else 5.08
    sym('power:'+k,('#FLG' if k=='PWR_FLAG' else '#PWR')+'%02d'%pn[0],k,x,y,rot,(x,y+o),(x,y+o))
u=1.27; q=lambda n:n*u
res=lambda v,l,i:dict(fp='Resistor_SMD:R_0805_2012Metric',IPN=i,LCSC=l,Rating='1/8W',Tolerance='1%')

def nc(x,y): items.append('(no_connect (at %s %s) (uuid "%s"))'%(g(x),g(y),uid('nc%s%s'%(x,y))))
def stub(p,d,n,t):   # wire from pin p outward by n units, then a label
    e=(p[0]+d*q(n),p[1]); wire(p,e); label(t,e[0],e[1],180 if d<0 else 0)
def toP(k,p,dx=0,dy=0):  # power symbol dx,dy units away from pin p
    e=(p[0]+q(dx),p[1]); f=(e[0],e[1]+q(dy))
    if dx: wire(p,e)
    if dy: wire(e,f)
    pwr(k,*f)
def cap(ref,val,x,y,top,ipn,lcsc,volt,pol=False,bottom='GND'):
    c=sym('Device:C_Polarized_Small' if pol else 'Device:C_Small',ref,val,x,y,0,fp='Capacitor_SMD:CP_Elec_4x5.4' if pol else 'Capacitor_SMD:C_0805_2012Metric',IPN=ipn,LCSC=lcsc,Rating=volt)
    if top: pwr(top,*c['1'])
    if bottom: pwr(bottom,*c['2'])
    return c
N100=('CAP-CER-100NF-50V-0805','C1711','50V')
# plugs
text('TWO PLUGS, ONE 9-WIRE CABLE',q(12),q(12),2,True)
J=sym('Connector_Generic:Conn_01x06','J1','J_DATA',q(44),q(27),0,(q(46),q(27)),(q(46),q(29)),fp='Connector_JST:JST_XH_B6B-XH-A_1x06_P2.50mm_Vertical',IPN='CONN-XH-6P',LCSC='C23067546',desc='JST-XH 6-pin header, data')
for n,t_ in zip('123456',['SCK','LATCH','LOAD','DATA_IN','DATA_OUT','BL_RETURN']): stub(J[n],-1,8,t_)
H=sym('Connector_Generic:Conn_01x03','J2','J_POWER',q(44),q(47),0,(q(46),q(46)),(q(46),q(48)),fp='Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical',IPN='CONN-XH-3P',LCSC='C51940188',desc='JST-XH 3-pin header, power')
def feed(p,k,x):
    wire(p,(x,p[1])); wire((x,p[1]),(x-q(6),p[1])); junction(x,p[1]); pwr(k,x,p[1]); pwr('PWR_FLAG',x-q(6),p[1])
def bent(p,k,dy,xs):
    y=p[1]+q(dy); xv=q(36) if dy else p[0]
    if dy: wire(p,(xv,p[1]),(xv,y))
    wire((xv,y),(xs,y),(xs-q(6),y)); junction(xs,y); pwr(k,xs,y); pwr('PWR_FLAG',xs-q(6),y)
bent(H['1'],'+12V',-2,q(20)); bent(H['3'],'+5V',6,q(20))
y=H['2'][1]; wire(H['2'],(q(30),y),(q(26),y)); junction(q(30),y); pwr('GND',q(30),y); pwr('PWR_FLAG',q(26),y)
text('Interface board end: one 9-pin plug. Pins 1-6 = J1, pins 7-9 = J2 pins 1-3.\n+12 V is on J2 pin 1: label the cable.',q(12),q(60))
# regulator
text('3.3 V FOR THE CHIPS',q(70),q(12),2,True)
V=sym('Regulator_Linear:AMS1117-3.3','U5','AMS1117-3.3',q(88),q(26),0,(q(84),q(21)),(q(90),q(21)),fp='Package_TO_SOT_SMD:SOT-223-3_TabPin2',IPN='IC-AMS1117-3V3-SOT223',LCSC='C347222')
a=V['3']; e=(q(76),a[1]); wire(a,e); pwr('+5V',*e); c=cap('C1','10uF',e[0],e[1]+q(4),None,'CAP-CER-10UF-25V-0805','TENUFLCSC','25V'); wire(e,c['1']); junction(*e)
a=V['2']; e=(q(100),a[1]); wire(a,e); pwr('+3V3',*e); c=cap('C2','22uF',e[0],e[1]+q(4),None,'CAP-ELEC-22UF-16V-D4','C72502','16V',True); wire(e,c['1']); junction(*e)
toP('GND',V['1'],0,1)
# output register
text('MOTOR OUTPUTS',q(120),q(12),2,True)
A=sym('74xx:74HC595','U2','74HC595',q(140),q(38),0,(q(142),q(24)),(q(142),q(54)),fp='Package_SO:SOIC-16_3.9x9.9mm_P1.27mm',IPN='IC-74HC595-SOIC',LCSC='')
stub(A['14'],-1,3,'DATA_IN'); stub(A['11'],-1,3,'SCK'); stub(A['12'],-1,3,'LATCH'); toP('+3V3',A['10'],-11); toP('GND',A['13'],-3,1)
for n,t_ in zip(('15','1','2','3','4'),('AIN1','AIN2','BIN1','BIN2','SLEEP')): stub(A[n],1,3,t_)
for n in '567': nc(*A[n])
stub(A['9'],1,3,'CHAIN'); toP('+3V3',A['16'],0,-1); toP('GND',A['8'],0,1)
cap('C3','100nF',q(122),q(54),'+3V3',*N100)
# input register
text('SENSOR INPUT',q(172),q(12),2,True)
B=sym('74xx:74HC165','U3','74HC165',q(198),q(38),0,(q(202),q(21)),(q(200),q(56)),fp='Package_SO:SOIC-16_3.9x9.9mm_P1.27mm',IPN='IC-74HC165-SOIC',LCSC='C22384789')
stub(B['10'],-1,3,'CHAIN'); stub(B['1'],-1,3,'LOAD'); stub(B['2'],-1,3,'SCK'); toP('GND',B['15'],-3,1); stub(B['11'],-1,3,'SENSOR')
un=[B[n] for n in('12','13','14','3','4','5','6')]; xb=un[0][0]-q(3)
for p in un: wire(p,(xb,p[1]))
ys_=sorted(p[1] for p in un)
for a_,b_ in zip(ys_,ys_[1:]): wire((xb,a_),(xb,b_))
for v_ in ys_[1:-1]: junction(xb,v_)
wire((xb,ys_[-1]),(xb-q(8),ys_[-1])); junction(xb,ys_[-1]); pwr('+3V3',xb-q(8),ys_[-1])
p=B['9']; r1=sym('Device:R_Small','R6','33',p[0]+q(4),p[1],90,(p[0]+q(4),p[1]-q(3)),(p[0]+q(4),p[1]+q(3)),ctr=True,**res(0,'C2090807','RES-33R-1PCT-0805')); a_,b_=sorted(r1.values()); wire(p,a_); stub(b_,1,2,'DATA_OUT')
nc(*B['7']); toP('+3V3',B['16'],0,-1); toP('GND',B['8'],0,1)
cap('C4','100nF',q(176),q(56),'+3V3',*N100)
# driver and motor
text('MOTOR DRIVER AND MOTOR',q(12),q(70),2,True)
M4=sym('Driver_Motor:DRV8833PWP','U4','DRV8833PWP',q(46),q(94),0,(q(48),q(107)),(q(48),q(109)),fp='Package_SO:HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.46x2.31mm',IPN='IC-DRV8833-SSOP',LCSC='C53055901')
for n,t_ in zip(('16','15','9','10'),('AIN1','AIN2','BIN1','BIN2')): stub(M4[n],-1,3,t_)
p=M4['1']; x=p[0]-q(8); wire(p,(x,p[1])); label('SLEEP',p[0]-q(7),p[1]); r2=sym('Device:R_Small','R3','10k',x,p[1]+q(3),0,(x-q(6),p[1]+q(2)),(x-q(6),p[1]+q(4)),fp='Resistor_SMD:R_0805_2012Metric',IPN='RES-10K-1PCT-0805',LCSC='C844937',Rating='1/8W',Tolerance='1%'); wire((x,p[1]),r2['1']); pwr('GND',*r2['2'])
p=M4['11']; stub(p,-1,3,'VCP')
p,o=M4['3'],M4['6']; wire(p,(p[0]-q(3),p[1])); wire(o,(o[0]-q(3),o[1])); wire((p[0]-q(3),p[1]),(o[0]-q(3),o[1])); wire((o[0]-q(3),o[1]),(o[0]-q(14),o[1])); junction(o[0]-q(3),o[1]); pwr('GND',o[0]-q(14),o[1])
nc(*M4['8']); toP('GND',M4['13'],0,1); toP('+5V',M4['12'],0,-1)
p=M4['14']; stub((p[0],p[1]),-1,6,'VINT')
MT=sym('OpenSkyhawk:X27.589_Stepper','MOT1','X27.589',q(84),q(98),0,(q(90),q(97)),(q(90),q(99)),IPN='STEP-X27-589')
for n,t_ in(('2','M1'),('4','M2'),('7','M3'),('5','M4')): stub(M4[n],1,3,t_)
for n,t_ in(('1','M1'),('2','M2')):
    x,y=MT[n]; wire((x,y),(x,y-q(3))); items.append('(label "%s" (at %s %s 90) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "%s"))'%(t_,g(x),g(y-q(3)),uid('ml'+t_)))
stub(MT['3'],-1,3,'M3'); stub(MT['4'],-1,3,'M4')
cap('C5','10uF',q(70),q(84),'+5V','CAP-CER-10UF-25V-0805','TENUFLCSC','25V'); cap('C6','100nF',q(80),q(84),'+5V',*N100)
c=cap('C7','10nF',q(90),q(84),'+5V','CAP-CER-10NF-50V-0805','C1710','50V',False,None); wire(c['2'],(c['2'][0],c['2'][1]+q(2))); label('VCP',c['2'][0],c['2'][1]+q(2))
c=cap('C8','2.2uF',q(100),q(84),None,'CAP-CER-2P2UF-25V-0805','C87994','25V'); wire(c['1'],(c['1'][0],c['1'][1]-q(2)),(c['1'][0]+q(6),c['1'][1]-q(2))); label('VINT',c['1'][0],c['1'][1]-q(2)); pwr('PWR_FLAG',c['1'][0]+q(6),c['1'][1]-q(2))
# sensor
text('ZERO SENSOR',q(120),q(70),2,True)
U=sym('OpenSkyhawk:ITR20403','U1','ITR20403',q(152),q(88),0,(q(148),q(83)),(q(148),q(93)),LCSC='C5135')
p=U['2']; r3=sym('Device:R_Small','R4','100',p[0]-q(6),p[1],90,(p[0]-q(6),p[1]-q(2)),(p[0]-q(6),p[1]+q(2)),ctr=True,**res(0,'C844936','RES-100R-1PCT-0805')); a_,b_=sorted(r3.values()); wire(b_,p); toP('+3V3',a_,-4)
toP('GND',U['1'],-2,3); toP('GND',U['4'],24)
p=U['3']; x=p[0]+q(6); wire(p,(x,p[1]),(x+q(10),p[1])); label('SENSOR',x+q(10),p[1]); junction(x,p[1])
r4=sym('Device:R_Small','R5','33k',x,p[1]+q(4),0,fp='Resistor_SMD:R_0805_2012Metric',IPN='RES-33K-0P1PCT-0805',LCSC='C2828767',Rating='1/8W',Tolerance='0.1%'); wire((x,p[1]),r4['1']); wire(r4['2'],(x,r4['2'][1]+q(2)),(x+q(8),r4['2'][1]+q(2))); pwr('+3V3',x+q(8),r4['2'][1]+q(2))
text('IR LED about 21 mA from 3.3 V.\nSENSOR is LOW with the slot clear, HIGH with the tab in it.',q(120),q(106))
text('One data loop: DATA_IN > U2 > U3 > DATA_OUT > next gauge.\nLast gauge returns to the controller.',q(120),q(62))
# lights
text('LIGHTS: 2 strings of 4 red 5050s, about 18 mA each',q(12),q(118),2,True)
names=['A: fit first','B: if too dim']; X0=q(24); XR=q(24)+4*q(16)+q(26)
ys=[q(130),q(142)]
for s,y in enumerate(ys):
    text(names[s],q(12),y-q(8)); prev=(X0,y)
    for i in range(4):
        n=s*4+i+1; x=X0+q(8)+i*q(16)
        P=sym('OpenSkyhawk:LED_5050_Red','LED%d'%n,'LED_5050_Red',x,y,0,(x,y-q(4)),(x,y+q(4)),ctr=True,desc='Red 5050 LED, XINGLIGHT XL-5050SURC. Check polarity with a meter before soldering')
        wire(prev,P['1']); prev=P['2']
    x=X0+4*q(16)+q(14); p=sym('Device:R_Small','R%d'%(s+1),'240',x,y,90,(x,y-q(2)),(x,y+q(2)),ctr=True,fp='Resistor_SMD:R_0805_2012Metric',IPN='RES-240R-5PCT-0805',LCSC='C3013236',Rating='1/8W',Tolerance='5%')
    a,b=sorted(p.values()); wire(prev,a); wire(b,(XR,y))
wire((X0,ys[0]),(X0,ys[1])); wire((XR,ys[0]-q(3)),(XR,ys[0]),(XR,ys[1])); pwr('+12V',XR,ys[0]-q(3))
junction(X0,ys[1]); junction(XR,ys[0]); wire((X0,ys[1]),(X0,ys[1]+q(4))); wire((X0,ys[1]+q(4)),(X0-q(9),ys[1]+q(4))); label('BL_RETURN',X0-q(9),ys[1]+q(4))
text('BL_RETURN is switched to ground by the panel group (gauge light line).\n240 ohm per string is calculated, not bench tested.',q(120),q(124))
t=''.join('\n\t'+x for x in items)
def lb(k):
    b=libs[k]; return '\n\t\t'+b.replace('(symbol "%s"'%k.split(':')[1],'(symbol "%s"'%k,1)
import sys
lc=dict(a.split('=') for a in sys.argv[1:])
for k,v in lc.items(): t=t.replace(k,v)
assert 'TENUF' not in t
o='(kicad_sch (version 20260306) (generator "eeschema") (generator_version "10.0") (uuid "%s") (paper "A4")\n(title_block (title "Cabin_Pressure") (date "2026-12-28") (rev "0.1.0") (company "OpenSkyhawk") (comment 1 "Gauge test board: motor and driver, zero sensor, lights"))\n(lib_symbols%s\n)%s\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no)\n)\n'%(root,''.join(lb(k) for k in libs),t)
open(D+N+'.kicad_sch','w').write(o)
