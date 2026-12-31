N='Gauge_Main_Board'; NOTE='Rear board: 9-pin plug, 3.3 V supply, links to the motor boards'
USED=['power:+12V','power:+5V','power:+3V3','power:GND','power:PWR_FLAG','Device:R_Small','Device:C_Small','Device:C_Polarized_Small','Device:LED','Connector_Generic:Conn_01x09','Connector_Generic:Conn_01x06','Connector:TestPoint','Regulator_Linear:AMS1117-3.3','Connector_Generic:Conn_01x02']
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


def tp(ref,net,x,y):
    P=sym('Connector:TestPoint',ref,'Pad',x,y,0,(x+q(2),y-q(3)),(x+q(2),y-q(1)),fp='TestPoint:TestPoint_Pad_D1.0mm',desc='Bare solder pad')
    p=P['1']
    if net=='GND': pwr(net,*p)
    elif net=='+12V': wire(p,(p[0],p[1]+q(2)),(p[0]-q(6),p[1]+q(2))); pwr(net,p[0]-q(6),p[1]+q(2))
    else: wire(p,(p[0],p[1]+q(2)),(p[0]-q(2),p[1]+q(2))); label(net,p[0]-q(2),p[1]+q(2),180)
text('ONE 9-PIN PLUG',q(12),q(12),2,True)
J=sym('Connector_Generic:Conn_01x09','J1','J_GAUGE',q(44),q(28),0,(q(46),q(27)),(q(46),q(29)),fp='Connector_JST:JST_XH_B9B-XH-A_1x09_P2.50mm_Vertical',desc='JST-XH 9-pin header')
for n,t_ in zip('123456',['SCK','LATCH','LOAD','DATA_IN','DATA_OUT','BL_RETURN']): stub(J[n],-1,8,t_)
def feed(n,k,xv,dy,xs):
    p=J[n]; y=p[1]+q(dy); pts=[p,(xv,p[1])]+([(xv,y)] if dy else [])+[(xs,y),(xs-q(6),y)]; wire(*pts); junction(xs,y); pwr(k,xs,y); pwr('PWR_FLAG',xs-q(6),y)
feed('7','+12V',q(36),0,q(20)); feed('8','GND',q(36),6,q(30)); feed('9','+5V',q(38),16,q(26))
text('+12 V is on pin 7 and only passes\nthrough to the lights.',q(12),q(56))
# regulator
text('3.3 V FOR THE CHIPS',q(70),q(12),2,True)
V=sym('Regulator_Linear:AMS1117-3.3','U1','AMS1117-3.3',q(88),q(26),0,(q(84),q(21)),(q(90),q(21)),fp='Package_TO_SOT_SMD:SOT-223-3_TabPin2',IPN='IC-AMS1117-3V3-SOT223',LCSC='C347222')
a=V['3']; e=(q(76),a[1]); wire(a,e); pwr('+5V',*e); c=cap('C1','10uF',e[0],e[1]+q(4),None,'CAP-CER-10UF-25V-0805','TENUFLCSC','25V'); wire(e,c['1']); junction(*e)
a=V['2']; e=(q(100),a[1]); wire(a,e); pwr('+3V3',*e); c=cap('C2','22uF',e[0],e[1]+q(4),None,'CAP-ELEC-22UF-16V-D4','C72502','16V',True); wire(e,c['1']); junction(*e)
toP('GND',V['1'],0,1)
# output register

cap('C3','22uF',q(112),q(26),'+5V','CAP-ELEC-22UF-16V-D4','C72502','16V',True)
text('POWER LIGHTS',q(130),q(12),2,True)
for k_,(r_,d_,v_,o_,i_,l_) in enumerate((('R3','D3','+12V','4.7k','RES-4K7-1PCT-0805','C844941'),('R1','D1','+5V','1.5k','RES-1K5-1PCT-0805','C49254235'),('R2','D2','+3V3','1k','RES-1K-1PCT-0805','C844939'))):
    x_=q(134+17*k_); y_=q(24)
    r1=sym('Device:R_Small',r_,o_,x_,y_,0,fp='Resistor_SMD:R_0805_2012Metric',IPN=i_,LCSC=l_,Rating='1/8W',Tolerance='1%'); pwr(v_,*r1['1'])
    L=sym('Device:LED',d_,'GREEN',x_,y_+q(7),90,(x_+q(9),y_+q(6)),(x_+q(9),y_+q(8)),fp='LED_SMD:LED_0805_2012Metric',IPN='LED-GREEN-0805',LCSC='C19171393')
    wire(r1['2'],L['2']); pwr('GND',*L['1'])
tp('TP1','+12V',q(186),q(26)); tp('TP2','GND',q(200),q(26))
text('Same lights and resistors as the PDU, about 2 mA or less each.',q(130),q(40))
text('DATA PATH',q(130),q(48),2,True)
JP=sym('Connector_Generic:Conn_01x02','J4','J_ONE_MOTOR',q(150),q(58),0,(q(153),q(57.5)),(q(153),q(60)),fp='Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',IPN='CONN-HDR-2P',LCSC='',desc='2-pin header with a jumper cap. Cap on for one motor board, off for two. Same part as J_CAN_TERM')
stub(JP['1'],-1,3,'DATA_LINK'); stub(JP['2'],-1,3,'DATA_OUT')
text('Same header and cap as the CAN termination.\nOne motor board: cap ON.\nTwo motor boards: cap OFF. The second board then joins DATA_LINK to DATA_OUT.',q(130),q(67))
text('ROWS TO THE BOARDS IN FRONT',q(12),q(80),2,True)
HD='Connector_PinSocket_2.54mm:PinSocket_1x%02d_P2.54mm_Vertical'
srow('J2','LEFT ROW',q(44),q(96),LEFT,HD%6,'2.54 mm socket, 1x6, 8.5 mm tall, on the front. LCSC C40877')
srow('J3','RIGHT ROW',q(88),q(96),RIGHT,HD%6,'2.54 mm socket, 1x6, 8.5 mm tall, on the front. LCSC C40877')

t=''.join('\n\t'+x for x in items).replace('TENUFLCSC','C669099')
def lb(k):
    b=libs[k]; return '\n\t\t'+b.replace('(symbol "%s"'%k.split(':')[1],'(symbol "%s"'%k,1)
open(D+N+'.kicad_sch','w').write('(kicad_sch (version 20260306) (generator "eeschema") (generator_version "10.0") (uuid "%s") (paper "A4")\n(title_block (title "%s") (date "2026-12-29") (rev "0.1.0") (company "OpenSkyhawk") (comment 1 "%s"))\n(lib_symbols%s\n)%s\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no)\n)\n'%(root,N,NOTE,''.join(lb(k) for k in libs),t))
