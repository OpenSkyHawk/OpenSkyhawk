N='Gauge_Motor_Board'; NOTE='Front board: motor, driver, shift registers, zero sensor, lights'
USED=['power:+12V','power:+5V','power:+3V3','power:GND','power:PWR_FLAG','Device:R_Small','Device:C_Small','Connector_Generic:Conn_01x06','Connector:TestPoint','74xx:74HC595','74xx:74HC165','Driver_Motor:DRV8833PWP','OpenSkyhawk:X27.589_Stepper','OpenSkyhawk:LED_5050_Red','OpenSkyhawk:ITR20403']
exec(open('<scratch>/cabpcb/schlib.py').read())
N100=('CAP-CER-100NF-50V-0805','C1711','50V')

def flagged(k,x,y):   # a supply that comes in through a plug
    pwr(k,x,y); wire((x,y),(x+q(6),y)); pwr('PWR_FLAG',x+q(6),y)
def row(ref,val,x,y,names,fp,desc,dnp=False):
    n=len(names); C=sym('Connector_Generic:Conn_01x%02d'%n,ref,val,x,y,0,(x+q(2),y-q(1)),(x+q(2),y+q(1)),fp=fp,desc=desc,dnp=dnp)
    for i,t_ in enumerate(names): stub(C[str(i+1)],-1,8,t_)
LEFT=['SCK','LATCH','LOAD','GND','DATA_IN','DATA_OUT']; RIGHT=['+12V','BL_RETURN','GND','+5V','+3V3','DATA_LINK']
def srow(ref,val,x,y,names,fp,desc,dnp=False):
    n=len(names); C=sym('Connector_Generic:Conn_01x%02d'%n,ref,val,x,y,0,(x+q(2),y-q(1)),(x+q(2),y+q(1)),fp=fp,desc=desc,dnp=dnp)
    for i,t_ in enumerate(names):
        p=C[str(i+1)]
        if t_[0]=='+' or t_=='GND': wire(p,(p[0]-q(18),p[1])); LP.append((t_,p[0]-q(18),p[1]))
        elif NOTE.startswith('Front') and t_=='DATA_OUT': nc(*p); text(t_,p[0]-q(8),p[1]-q(0.5))
        else: stub(p,-1,8,t_)
    # supply pins: symbol sideways on the end of its wire
    while LP:
        k,a_,b_=LP.pop(); pn[0]+=1
        rot=90 if k!='GND' else 270
        sym('power:'+k,'#PWR%02d'%pn[0],k,a_,b_,rot,(a_-q(5),b_),(a_-q(5),b_))
LP=[]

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
def rv(ref,val,x,y,top,bot,ipn,lcsc,tol):
    r=sym('Device:R_Small',ref,val,x,y,0,fp='Resistor_SMD:R_0805_2012Metric',IPN=ipn,LCSC=lcsc,Rating='1/8W',Tolerance=tol)
    for p,k,d in((r['1'],top,-1),(r['2'],bot,1)):
        if k in('+3V3','GND'): pwr(k,*p)
        else: wire(p,(p[0],p[1]+d*q(2)),(p[0]+q(4),p[1]+d*q(2))); label(k,p[0]+q(4),p[1]+d*q(2))

def tp(ref,net,x,y):
    P=sym('Connector:TestPoint',ref,'Pad',x,y,0,(x+q(2),y-q(3)),(x+q(2),y-q(1)),fp='TestPoint:TestPoint_Pad_D1.0mm',desc='Bare solder pad')
    p=P['1']
    if net=='GND': pwr(net,*p)
    elif net=='+12V': wire(p,(p[0],p[1]+q(2)),(p[0]-q(6),p[1]+q(2))); pwr(net,p[0]-q(6),p[1]+q(2))
    else: wire(p,(p[0],p[1]+q(2)),(p[0]-q(2),p[1]+q(2))); label(net,p[0]-q(2),p[1]+q(2),180)

text('TO THE REAR BOARD: one row at each side',q(12),q(12),2,True)
SK='Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical'
srow('J1','LEFT ROW',q(44),q(28),LEFT,SK,'2.54 mm pin header, 1x6, on the back. Snap from a 1x40 strip')
srow('J2','RIGHT ROW',q(88),q(28),RIGHT,SK,'2.54 mm pin header, 1x6, on the back. Snap from a 1x40 strip')
text('Pins on the back. Pin 1 meets pin 1 of the rear board\'s J2 and J3.\nData: DATA_IN > U2 > U3 > DATA_LINK. DATA_OUT is for a second motor board.',q(12),q(40))
text('SUPPLIES',q(12),q(48),2,True)
for k_,x_ in(('+12V',14),('+5V',34),('+3V3',54),('GND',74)): flagged(k_,q(x_),q(58))
text('MOTOR OUTPUTS',q(120),q(12),2,True)
A=sym('74xx:74HC595','U2','74HC595',q(140),q(38),0,(q(142),q(24)),(q(142),q(54)),fp='Package_SO:SOIC-16_3.9x9.9mm_P1.27mm',IPN='IC-74HC595-SOIC',LCSC='')
stub(A['14'],-1,3,'DATA_IN'); stub(A['11'],-1,3,'SCK'); stub(A['12'],-1,3,'LATCH'); toP('+3V3',A['10'],-11); toP('GND',A['13'],-3,1)
for n,t_ in zip(('15','1','2','3','4'),('AIN1','AIN2','BIN1','BIN2','OUT5')): stub(A[n],1,3,t_)
for n,t_ in zip('567',('OUT6','OUT7','OUT8')): stub(A[n],1,3,t_)
stub(A['9'],1,3,'CHAIN'); toP('+3V3',A['16'],0,-1); toP('GND',A['8'],0,1)
cap('C3','100nF',q(122),q(54),'+3V3',*N100)
text('SENSOR INPUT',q(172),q(12),2,True)
B=sym('74xx:74HC165','U3','74HC165',q(198),q(38),0,(q(202),q(21)),(q(200),q(56)),fp='Package_SO:SOIC-16_3.9x9.9mm_P1.27mm',IPN='IC-74HC165-SOIC',LCSC='C22384789')
stub(B['10'],-1,3,'CHAIN'); stub(B['1'],-1,3,'LOAD'); stub(B['2'],-1,3,'SCK'); toP('GND',B['15'],-3,1); stub(B['11'],-1,3,'SENSOR')
stub(B['13'],-1,3,'KNOB_A'); stub(B['14'],-1,3,'KNOB_B'); stub(B['3'],-1,3,'BUTTON'); toP('+3V3',B['12'],-14); un=[B[n] for n in('4','5','6')]; xb=un[0][0]-q(3)
for p in un: wire(p,(xb,p[1]))
ys_=sorted(p[1] for p in un)
for a_,b_ in zip(ys_,ys_[1:]): wire((xb,a_),(xb,b_))
for v_ in ys_[1:-1]: junction(xb,v_)
wire((xb,ys_[-1]),(xb-q(8),ys_[-1])); junction(xb,ys_[-1]); pwr('+3V3',xb-q(8),ys_[-1])
p=B['9']; r1=sym('Device:R_Small','R6','33',p[0]+q(4),p[1],90,(p[0]+q(4),p[1]-q(3)),(p[0]+q(4),p[1]+q(3)),ctr=True,**res(0,'C2090807','RES-33R-1PCT-0805')); a_,b_=sorted(r1.values()); wire(p,a_); stub(b_,1,2,'DATA_LINK')
nc(*B['7']); toP('+3V3',B['16'],0,-1); toP('GND',B['8'],0,1)
cap('C4','100nF',q(176),q(56),'+3V3',*N100)

drv('U4',q(46),('AIN1','AIN2','BIN1','BIN2'),('M1','M2','M3','M4'),('C5','C6','C7','C8'),False,'MOTOR DRIVER AND MOTOR')
MT=sym('OpenSkyhawk:X27.589_Stepper','MOT1','X27.589',q(84),q(102),0,(q(90),q(101)),(q(90),q(103)),IPN='STEP-X27-589')
for n,t_ in(('1','M1'),('2','M2')):
    x,y=MT[n]; wire((x,y),(x,y-q(3))); items.append('(label "%s" (at %s %s 90) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "%s"))'%(t_,g(x),g(y-q(3)),uid('ml'+t_)))
stub(MT['3'],-1,3,'M3'); stub(MT['4'],-1,3,'M4')
# sensor
rv('R3','10k',q(108),q(100),'+3V3','SLEEP','RES-10K-1PCT-0805','C844937','1%')
text('R3 keeps the driver on.\nTo stop the motor, set\nits 4 outputs low.',q(100),q(108))
text('ZERO SENSOR',q(120),q(70),2,True)
U=sym('OpenSkyhawk:ITR20403','U1','ITR20403',q(144),q(88),0,(q(140),q(83)),(q(140),q(93)),LCSC='C5135')
p=U['2']; r3=sym('Device:R_Small','R4','100',p[0]-q(6),p[1],90,(p[0]-q(6),p[1]-q(2)),(p[0]-q(6),p[1]+q(2)),ctr=True,**res(0,'C844936','RES-100R-1PCT-0805')); a_,b_=sorted(r3.values()); wire(b_,p); toP('+3V3',a_,-4)
toP('GND',U['1'],-2,3); toP('GND',U['4'],24)
p=U['3']; x=p[0]+q(6); wire(p,(x,p[1]),(x+q(10),p[1])); label('SENSOR',x+q(10),p[1]); junction(x,p[1])
r4=sym('Device:R_Small','R5','33k',x,p[1]+q(4),0,fp='Resistor_SMD:R_0805_2012Metric',IPN='RES-33K-0P1PCT-0805',LCSC='C2828767',Rating='1/8W',Tolerance='0.1%'); wire((x,p[1]),r4['1']); wire(r4['2'],(x,r4['2'][1]+q(2)),(x+q(8),r4['2'][1]+q(2))); pwr('+3V3',x+q(8),r4['2'][1]+q(2))
text('IR LED about 21 mA from 3.3 V.\nSENSOR is LOW with the slot clear, HIGH with the tab in it.',q(120),q(106))
# lights

text('SPARES FOR A KNOB, BUTTON OR FLAG',q(178),q(70),1.6,True)
for k_,(r_,n_) in enumerate((('R7','KNOB_A'),('R8','KNOB_B'),('R9','BUTTON'))): rv(r_,'10k',q(182+14*k_),q(82),'+3V3',n_,'RES-10K-1PCT-0805','C844937','1%')
for k_,n_ in enumerate(('KNOB_A','KNOB_B','BUTTON','GND')): tp('TP%d'%(k_+1),n_,q(186+11*k_),q(97))
for k_,n_ in enumerate(('OUT5','OUT6','OUT7','OUT8')): tp('TP%d'%(k_+5),n_,q(186+11*k_),q(108))
text('Bare pads. Outputs: 4 mA each at most.',q(178),q(114))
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

t=''.join('\n\t'+x for x in items).replace('TENUFLCSC','C669099')
def lb(k):
    b=libs[k]; return '\n\t\t'+b.replace('(symbol "%s"'%k.split(':')[1],'(symbol "%s"'%k,1)
open(D+N+'.kicad_sch','w').write('(kicad_sch (version 20260306) (generator "eeschema") (generator_version "10.0") (uuid "%s") (paper "A4")\n(title_block (title "%s") (date "2026-12-29") (rev "0.1.0") (company "OpenSkyhawk") (comment 1 "%s"))\n(lib_symbols%s\n)%s\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no)\n)\n'%(root,N,NOTE,''.join(lb(k) for k in libs),t))
