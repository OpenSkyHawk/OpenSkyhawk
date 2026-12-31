ma=open('main_v1.py').read(); mo=open('motor_v1.py').read()
def cut(s,a,b): i=s.index(a); return s[i:s.index(b,i)]
tail=ma[ma.index("\nt=''.join("):]
helpers=cut(mo,'def flagged(','text(\'TO THE MAIN')
helpers=helpers.replace("LEFT=['M1','M2','KNOB_A','M3','M4','KNOB_B']; RIGHT=['+12V','BL_RETURN','GND','SENSOR','+3V3','BUTTON']","LEFT=['SCK','LATCH','LOAD','GND','DATA_IN','DATA_OUT']; RIGHT=['+12V','BL_RETURN','GND','+5V','+3V3','DATA_LINK']").replace("t_ in('KNOB_A','KNOB_B','BUTTON')","NOTE.startswith('Front') and t_=='DATA_OUT'")
assert 'DATA_LINK' in helpers and "NOTE.startswith" in helpers
N1=cut(ma,"N100=(","text('ONE 9-PIN")
drv=cut(ma,'def drv(',"drv('U4'"); rv=cut(ma,'def rv(',"text(")
ex="exec(open('<scratch>/cabpcb/schlib.py').read())\n"
tp='''
def tp(ref,net,x,y):
    P=sym('Connector:TestPoint',ref,'Pad',x,y,0,(x+q(2),y-q(3)),(x+q(2),y-q(1)),fp='TestPoint:TestPoint_Pad_D1.0mm',desc='Bare solder pad')
    p=P['1']
    if net=='GND': pwr(net,*p)
    elif net=='+12V': wire(p,(p[0],p[1]+q(2)),(p[0]-q(6),p[1]+q(2))); pwr(net,p[0]-q(6),p[1]+q(2))
    else: wire(p,(p[0],p[1]+q(2)),(p[0]-q(2),p[1]+q(2))); label(net,p[0]-q(2),p[1]+q(2),180)
'''
motor="N='Gauge_Motor_Board'; NOTE='Front board: motor, driver, shift registers, zero sensor, lights'\nUSED=['power:+12V','power:+5V','power:+3V3','power:GND','power:PWR_FLAG','Device:R_Small','Device:C_Small','Connector_Generic:Conn_01x06','Connector:TestPoint','74xx:74HC595','74xx:74HC165','Driver_Motor:DRV8833PWP','OpenSkyhawk:X27.589_Stepper','OpenSkyhawk:LED_5050_Red','OpenSkyhawk:ITR20403']\n"+ex+N1+helpers+drv+rv+tp
motor+='''
text('TO THE REAR BOARD: one row at each side',q(12),q(12),2,True)
SK='Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical'
srow('J1','LEFT ROW',q(44),q(28),LEFT,SK,'2.54 mm pin header, 1x6, on the back. Snap from a 1x40 strip')
srow('J2','RIGHT ROW',q(88),q(28),RIGHT,SK,'2.54 mm pin header, 1x6, on the back. Snap from a 1x40 strip')
text('Pins on the back. Pin 1 meets pin 1 of the rear board\\'s J2 and J3.\\nData: DATA_IN > U2 > U3 > DATA_LINK. DATA_OUT is for a second motor board.',q(12),q(40))
text('SUPPLIES',q(12),q(48),2,True)
for k_,x_ in(('+12V',14),('+5V',34),('+3V3',54),('GND',74)): flagged(k_,q(x_),q(58))
'''
o=cut(ma,"text('MOTOR OUTPUTS'","# input register") if '# input register' in ma else cut(ma,"text('MOTOR OUTPUTS'","text('SENSOR INPUT'")
o=o.replace("('CIN1')","").replace("'CIN1'","'OUT5'").replace("'CIN2','DIN1','DIN2'","'OUT6','OUT7','OUT8'")
i_=cut(ma,"text('SENSOR INPUT'","text('One data loop").replace("stub(B['12'],-1,3,'SENSOR2'); ","").replace("un=[B[n] for n in('4','5','6')]","un=[B[n] for n in('12','4','5','6')]").replace("'DATA_OUT'","'DATA_LINK'")
# D1 (pin 12) sits apart from D5-D7: tie it on its own
i_=i_.replace("un=[B[n] for n in('12','4','5','6')]","toP('+3V3',B['12'],-14); un=[B[n] for n in('4','5','6')]")
motor+=o+i_+"drv('U4',q(46),('AIN1','AIN2','BIN1','BIN2'),('M1','M2','M3','M4'),('C5','C6','C7','C8'),False,'MOTOR DRIVER AND MOTOR')\n"
m=cut(mo,"MT=sym(","text('ZERO SENSOR'").replace("q(44),q(88),0,(q(50),q(87)),(q(50),q(89))","q(84),q(102),0,(q(90),q(101)),(q(90),q(103))"); motor+=m
motor+="rv('R3','10k',q(108),q(100),'+3V3','SLEEP','RES-10K-1PCT-0805','C844937','1%')\ntext('R3 keeps the driver on.\\nTo stop the motor, set\\nits 4 outputs low.',q(100),q(108))\n"
z=cut(mo,"text('ZERO SENSOR'","text('LIGHTS:"); z=z.replace('q(62)','q(70)').replace('q(80)','q(88)').replace('q(75)','q(83)').replace('q(85)','q(93)').replace('q(98)','q(106)').replace('q(152)','q(144)').replace('q(148)','q(140)'); motor+=z
motor+='''
text('SPARES FOR A KNOB, BUTTON OR FLAG',q(178),q(70),1.6,True)
for k_,(r_,n_) in enumerate((('R7','KNOB_A'),('R8','KNOB_B'),('R9','BUTTON'))): rv(r_,'10k',q(182+14*k_),q(82),'+3V3',n_,'RES-10K-1PCT-0805','C844937','1%')
for k_,n_ in enumerate(('KNOB_A','KNOB_B','BUTTON','GND')): tp('TP%d'%(k_+1),n_,q(186+11*k_),q(97))
for k_,n_ in enumerate(('OUT5','OUT6','OUT7','OUT8')): tp('TP%d'%(k_+5),n_,q(186+11*k_),q(108))
text('Bare pads. Outputs: 4 mA each at most.',q(178),q(114))
'''+mo[mo.index("text('LIGHTS:"):mo.index("\nt=''.join(")]+tail
open('motor.py','w').write(motor)
main="N='Gauge_Main_Board'; NOTE='Rear board: 9-pin plug, 3.3 V supply, links to the motor boards'\nUSED=['power:+12V','power:+5V','power:+3V3','power:GND','power:PWR_FLAG','Device:R_Small','Device:C_Small','Device:C_Polarized_Small','Device:LED','Connector_Generic:Conn_01x09','Connector_Generic:Conn_01x06','Connector:TestPoint','Regulator_Linear:AMS1117-3.3','Connector_Generic:Conn_01x02']\n"+ex+N1+helpers+tp
main+=cut(ma,"text('ONE 9-PIN","text('MOTOR OUTPUTS'").replace("'U5'","'U1'").replace('AMS1117','AMS1117')
main+='''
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
text('Same header and cap as the CAN termination.\\nOne motor board: cap ON.\\nTwo motor boards: cap OFF. The second board then joins DATA_LINK to DATA_OUT.',q(130),q(67))
text('ROWS TO THE BOARDS IN FRONT',q(12),q(80),2,True)
HD='Connector_PinSocket_2.54mm:PinSocket_1x%02d_P2.54mm_Vertical'
srow('J2','LEFT ROW',q(44),q(96),LEFT,HD%6,'2.54 mm socket, 1x6, 8.5 mm tall, on the front. LCSC C40877')
srow('J3','RIGHT ROW',q(88),q(96),RIGHT,HD%6,'2.54 mm socket, 1x6, 8.5 mm tall, on the front. LCSC C40877')
'''+tail
open('main.py','w').write(main)
