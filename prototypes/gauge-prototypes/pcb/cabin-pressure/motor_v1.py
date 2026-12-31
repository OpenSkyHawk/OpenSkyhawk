N='Gauge_Motor_Board'; NOTE='Same front board for every gauge: motor, zero sensor, lights'
USED=['power:+12V','power:+3V3','power:GND','power:PWR_FLAG','Device:R_Small','Connector_Generic:Conn_01x06','OpenSkyhawk:X27.589_Stepper','OpenSkyhawk:LED_5050_Red','OpenSkyhawk:ITR20403']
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
        elif t_ in('KNOB_A','KNOB_B','BUTTON'): nc(*p); text(t_,p[0]-q(8),p[1]-q(0.5))
        else: stub(p,-1,8,t_)
    # supply pins: symbol sideways on the end of its wire
    while LP:
        k,a_,b_=LP.pop(); pn[0]+=1
        rot=90 if k!='GND' else 270
        sym('power:'+k,'#PWR%02d'%pn[0],k,a_,b_,rot,(a_-q(5),b_),(a_-q(5),b_))
LP=[]

text('TO THE MAIN BOARD: one row at each side',q(12),q(12),2,True)
SK='Connector_PinSocket_2.54mm:PinSocket_1x06_P2.54mm_Vertical'
srow('J1','LEFT ROW',q(44),q(28),LEFT,SK,'2.54 mm socket, 1x6, on the back')
srow('J2','RIGHT ROW',q(88),q(28),RIGHT,SK,'2.54 mm socket, 1x6, on the back')
text('Sockets on the back. Pin 1 meets pin 1 of the main board\'s J2 and J3.\nKNOB_A, KNOB_B, BUTTON: kept for a front board with a control.',q(12),q(42))
text('SUPPLIES',q(120),q(12),2,True)
flagged('+12V',q(124),q(27)); flagged('+3V3',q(144),q(27)); flagged('GND',q(164),q(27))
text('MOTOR',q(12),q(62),2,True)
MT=sym('OpenSkyhawk:X27.589_Stepper','MOT1','X27.589',q(44),q(88),0,(q(50),q(87)),(q(50),q(89)),IPN='STEP-X27-589')
for n,t_ in(('1','M1'),('2','M2')):
    x,y=MT[n]; wire((x,y),(x,y-q(3))); items.append('(label "%s" (at %s %s 90) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "%s"))'%(t_,g(x),g(y-q(3)),uid('ml'+t_)))
stub(MT['3'],-1,3,'M3'); stub(MT['4'],-1,3,'M4')
# sensor
text('ZERO SENSOR',q(120),q(62),2,True)
U=sym('OpenSkyhawk:ITR20403','U1','ITR20403',q(152),q(80),0,(q(148),q(75)),(q(148),q(85)),LCSC='C5135')
p=U['2']; r3=sym('Device:R_Small','R4','100',p[0]-q(6),p[1],90,(p[0]-q(6),p[1]-q(2)),(p[0]-q(6),p[1]+q(2)),ctr=True,**res(0,'C844936','RES-100R-1PCT-0805')); a_,b_=sorted(r3.values()); wire(b_,p); toP('+3V3',a_,-4)
toP('GND',U['1'],-2,3); toP('GND',U['4'],24)
p=U['3']; x=p[0]+q(6); wire(p,(x,p[1]),(x+q(10),p[1])); label('SENSOR',x+q(10),p[1]); junction(x,p[1])
r4=sym('Device:R_Small','R5','33k',x,p[1]+q(4),0,fp='Resistor_SMD:R_0805_2012Metric',IPN='RES-33K-0P1PCT-0805',LCSC='C2828767',Rating='1/8W',Tolerance='0.1%'); wire((x,p[1]),r4['1']); wire(r4['2'],(x,r4['2'][1]+q(2)),(x+q(8),r4['2'][1]+q(2))); pwr('+3V3',x+q(8),r4['2'][1]+q(2))
text('IR LED about 21 mA from 3.3 V.\nSENSOR is LOW with the slot clear, HIGH with the tab in it.',q(120),q(98))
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

t=''.join('\n\t'+x for x in items).replace('TENUFLCSC','C669099')
def lb(k):
    b=libs[k]; return '\n\t\t'+b.replace('(symbol "%s"'%k.split(':')[1],'(symbol "%s"'%k,1)
open(D+N+'.kicad_sch','w').write('(kicad_sch (version 20260306) (generator "eeschema") (generator_version "10.0") (uuid "%s") (paper "A4")\n(title_block (title "%s") (date "2026-12-29") (rev "0.1.0") (company "OpenSkyhawk") (comment 1 "%s"))\n(lib_symbols%s\n)%s\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no)\n)\n'%(root,N,NOTE,''.join(lb(k) for k in libs),t))
