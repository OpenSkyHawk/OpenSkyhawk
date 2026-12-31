N='Gauge_Main_Board'; NOTE='Same rear board for every gauge: drivers, shift registers, plug'
USED=['power:+12V','power:+3V3','power:GND','power:PWR_FLAG','Device:R_Small','power:+5V','Connector_Generic:Conn_01x09','Connector_Generic:Conn_01x06','Connector_Generic:Conn_01x05','74xx:74HC595','74xx:74HC165','Driver_Motor:DRV8833PWP','Regulator_Linear:AMS1117-3.3','Device:C_Polarized_Small','Device:C_Small']
exec(open('<scratch>/cabpcb/schlib.py').read())

def flagged(k,x,y):   # a supply that comes in through a plug
    pwr(k,x,y); wire((x,y),(x+q(6),y)); pwr('PWR_FLAG',x+q(6),y)
def row(ref,val,x,y,names,fp,desc,dnp=False):
    n=len(names); C=sym('Connector_Generic:Conn_01x%02d'%n,ref,val,x,y,0,(x+q(2),y-q(1)),(x+q(2),y+q(1)),fp=fp,desc=desc,dnp=dnp)
    for i,t_ in enumerate(names): stub(C[str(i+1)],-1,8,t_)
LEFT=['M1','M2','KNOB_A','M3','M4','KNOB_B']; RIGHT=['+12V','BL_RETURN','GND','SENSOR','+3V3','BUTTON']
def srow(ref,val,x,y,names,fp,desc,dnp=False):
    n=len(names); C=sym('Connector_Generic:Conn_01x%02d'%n,ref,val,x,y,0,(x+q(2),y-q(1)),(x+q(2),y+q(1)),fp=fp,desc=desc,dnp=dnp)
    for i,t_ in enumerate(names):
        p=C[str(i+1)]
        if t_[0]=='+' or t_=='GND': wire(p,(p[0]-q(18),p[1])); LP.append((t_,p[0]-q(18),p[1]))
        else: stub(p,-1,8,t_)
    # supply pins: symbol sideways on the end of its wire
    while LP:
        k,a_,b_=LP.pop(); pn[0]+=1
        rot=90 if k!='GND' else 270
        sym('power:'+k,'#PWR%02d'%pn[0],k,a_,b_,rot,(a_-q(5),b_),(a_-q(5),b_))
LP=[]
N100=('CAP-CER-100NF-50V-0805','C1711','50V')

text('ONE 9-PIN PLUG',q(12),q(12),2,True)
J=sym('Connector_Generic:Conn_01x09','J1','J_GAUGE',q(44),q(28),0,(q(46),q(27)),(q(46),q(29)),fp='Connector_JST:JST_XH_B9B-XH-A_1x09_P2.50mm_Vertical',desc='JST-XH 9-pin header')
for n,t_ in zip('123456',['SCK','LATCH','LOAD','DATA_IN','DATA_OUT','BL_RETURN']): stub(J[n],-1,8,t_)
def feed(n,k,xv,dy,xs):
    p=J[n]; y=p[1]+q(dy); pts=[p,(xv,p[1])]+([(xv,y)] if dy else [])+[(xs,y),(xs-q(6),y)]; wire(*pts); junction(xs,y); pwr(k,xs,y); pwr('PWR_FLAG',xs-q(6),y)
feed('7','+12V',q(36),0,q(20)); feed('8','GND',q(36),6,q(30)); feed('9','+5V',q(38),16,q(26))
text('+12 V is on pin 7 and only passes\nthrough to the lights.',q(12),q(56))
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
for n,t_ in zip(('15','1','2','3','4'),('AIN1','AIN2','BIN1','BIN2','CIN1')): stub(A[n],1,3,t_)
for n,t_ in zip('567',('CIN2','DIN1','DIN2')): stub(A[n],1,3,t_)
stub(A['9'],1,3,'CHAIN'); toP('+3V3',A['16'],0,-1); toP('GND',A['8'],0,1)
cap('C3','100nF',q(122),q(54),'+3V3',*N100)
# input register
text('SENSOR INPUT',q(172),q(12),2,True)
B=sym('74xx:74HC165','U3','74HC165',q(198),q(38),0,(q(202),q(21)),(q(200),q(56)),fp='Package_SO:SOIC-16_3.9x9.9mm_P1.27mm',IPN='IC-74HC165-SOIC',LCSC='C22384789')
stub(B['10'],-1,3,'CHAIN'); stub(B['1'],-1,3,'LOAD'); stub(B['2'],-1,3,'SCK'); toP('GND',B['15'],-3,1); stub(B['11'],-1,3,'SENSOR')
stub(B['12'],-1,3,'SENSOR2'); stub(B['13'],-1,3,'KNOB_A'); stub(B['14'],-1,3,'KNOB_B'); stub(B['3'],-1,3,'BUTTON'); un=[B[n] for n in('4','5','6')]; xb=un[0][0]-q(3)
for p in un: wire(p,(xb,p[1]))
ys_=sorted(p[1] for p in un)
for a_,b_ in zip(ys_,ys_[1:]): wire((xb,a_),(xb,b_))
for v_ in ys_[1:-1]: junction(xb,v_)
wire((xb,ys_[-1]),(xb-q(8),ys_[-1])); junction(xb,ys_[-1]); pwr('+3V3',xb-q(8),ys_[-1])
p=B['9']; r1=sym('Device:R_Small','R6','33',p[0]+q(4),p[1],90,(p[0]+q(4),p[1]-q(3)),(p[0]+q(4),p[1]+q(3)),ctr=True,**res(0,'C2090807','RES-33R-1PCT-0805')); a_,b_=sorted(r1.values()); wire(p,a_); stub(b_,1,2,'DATA_OUT')
nc(*B['7']); toP('+3V3',B['16'],0,-1); toP('GND',B['8'],0,1)
cap('C4','100nF',q(176),q(56),'+3V3',*N100)

text('One data loop: DATA_IN > U2 > U3 > DATA_OUT > next gauge.',q(120),q(64))
def drv(u,x,names,outs,cs,dnp,title):
    text(title,x-q(34),q(70),2,True); y=q(94)
    M4=sym('Driver_Motor:DRV8833PWP',u,'DRV8833PWP',x,y,0,(x+q(2),y+q(13)),(x+q(2),y+q(15)),fp='Package_SO:HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.46x2.31mm',IPN='IC-DRV8833-SSOP',LCSC='C53055901',dnp=dnp)
    s=u[1:]
    for n,t_ in zip(('16','15','9','10'),names): stub(M4[n],-1,3,t_)
    stub(M4['1'],-1,6,'SLEEP'); stub(M4['11'],-1,3,'VCP'+s)
    p,o=M4['3'],M4['6']; wire(p,(p[0]-q(3),p[1])); wire(o,(o[0]-q(3),o[1])); wire((p[0]-q(3),p[1]),(o[0]-q(3),o[1])); wire((o[0]-q(3),o[1]),(o[0]-q(14),o[1])); junction(o[0]-q(3),o[1]); pwr('GND',o[0]-q(14),o[1])
    nc(*M4['8']); toP('GND',M4['13'],0,1); toP('+5V',M4['12'],0,-1); stub(M4['14'],-1,6,'VINT'+s)
    for n,t_ in zip(('2','4','7','5'),outs): stub(M4[n],1,3,t_)
    yc=q(84); x+=q(24)
    if cs[0]: cap(cs[0],'10uF',x,yc,'+5V','CAP-CER-10UF-25V-0805','TENUFLCSC','25V')
    cap(cs[1],'100nF',x+q(10),yc,'+5V',*N100,dnp=dnp)
    c=cap(cs[2],'10nF',x+q(20),yc,'+5V','CAP-CER-10NF-50V-0805','C1710','50V',False,None,dnp); wire(c['2'],(c['2'][0],c['2'][1]+q(2))); label('VCP'+s,c['2'][0],c['2'][1]+q(2))
    c=cap(cs[3],'2.2uF',x+q(30),yc,None,'CAP-CER-2P2UF-25V-0805','C87994','25V',dnp=dnp); wire(c['1'],(c['1'][0],c['1'][1]-q(2)),(c['1'][0]+q(6),c['1'][1]-q(2))); label('VINT'+s,c['1'][0],c['1'][1]-q(2)); pwr('PWR_FLAG',c['1'][0]+q(6),c['1'][1]-q(2))
drv('U4',q(46),('AIN1','AIN2','BIN1','BIN2'),('M1','M2','M3','M4'),('C5','C6','C7','C8'),False,'MOTOR 1 DRIVER')
drv('U6',q(154),('CIN1','CIN2','DIN1','DIN2'),('M5','M6','M7','M8'),(None,'C9','C10','C11'),True,'MOTOR 2 DRIVER: leave off on one-motor gauges')
def rv(ref,val,x,y,top,bot,ipn,lcsc,tol):
    r=sym('Device:R_Small',ref,val,x,y,0,fp='Resistor_SMD:R_0805_2012Metric',IPN=ipn,LCSC=lcsc,Rating='1/8W',Tolerance=tol)
    for p,k,d in((r['1'],top,-1),(r['2'],bot,1)):
        if k in('+3V3','GND'): pwr(k,*p)
        else: wire(p,(p[0],p[1]+d*q(2)),(p[0]+q(4),p[1]+d*q(2))); label(k,p[0]+q(4),p[1]+d*q(2))
text('FRONT CONTROL PULL-UPS',q(178),q(98),2,True); text('For a control on a front board. Always fit.',q(178),q(115))
text('PULL-UPS',q(76),q(98),2,True)
rv('R3','10k',q(80),q(108),'+3V3','SLEEP','RES-10K-1PCT-0805','C844937','1%')
rv('R7','10k',q(182),q(108),'+3V3','KNOB_A','RES-10K-1PCT-0805','C844937','1%')
rv('R8','10k',q(196),q(108),'+3V3','KNOB_B','RES-10K-1PCT-0805','C844937','1%')
rv('R9','10k',q(210),q(108),'+3V3','BUTTON','RES-10K-1PCT-0805','C844937','1%')
rv('R4','33k',q(96),q(108),'+3V3','SENSOR2','RES-33K-0P1PCT-0805','C2828767','0.1%')
text('R3 keeps the drivers on. To stop a motor, set its 4 outputs low.\nAlways fit R4: stops the unused input floating.',q(76),q(114))
text('ROWS TO THE BOARDS IN FRONT',q(12),q(118),2,True)
HD='Connector_PinHeader_2.54mm:PinHeader_1x%02d_P2.54mm_Vertical'
srow('J2','LEFT ROW',q(44),q(132),LEFT,HD%6,'2.54 mm pin header, 1x6, on the front. Snap from a 1x40 strip')
srow('J3','RIGHT ROW',q(88),q(132),RIGHT,HD%6,'2.54 mm pin header, 1x6, on the front. Snap from a 1x40 strip')
srow('J4','SECOND MOTOR',q(122),q(132),['M5','M6','M7','M8','SENSOR2'],HD%5,'2.54 mm pin header, 1x5, on the front. Two-motor gauges only. CONN-HDR-5P',True)
text('Leave J4 off on one-motor gauges.',q(100),q(142))

t=''.join('\n\t'+x for x in items).replace('TENUFLCSC','C669099')
def lb(k):
    b=libs[k]; return '\n\t\t'+b.replace('(symbol "%s"'%k.split(':')[1],'(symbol "%s"'%k,1)
open(D+N+'.kicad_sch','w').write('(kicad_sch (version 20260306) (generator "eeschema") (generator_version "10.0") (uuid "%s") (paper "A4")\n(title_block (title "%s") (date "2026-12-29") (rev "0.1.0") (company "OpenSkyhawk") (comment 1 "%s"))\n(lib_symbols%s\n)%s\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no)\n)\n'%(root,N,NOTE,''.join(lb(k) for k in libs),t))
