S='<scratch>/cabpcb/'
t=open(S+'sch.py').read()
a=t.index('src={'); b=t.index('def flat('); 
lib=t[:a]+'''src={k:(LIB if k.startswith('OpenSkyhawk') else S+k.split(':')[0]+'.kicad_sym') for k in USED}
'''+t[b:t.index('# plugs\n')]
lib=lib.replace("D=R+'Center_Console/Instrument_Panel/Cabin_Pressure/'; N='Cabin_Pressure'","D=R+'Center_Console/Instrument_Panel/'+N+'/'").replace("cabpcb/root_uuid')","cabpcb/uuid_'+N)")
lib=lib.replace('(dnp no) (uuid "%s") %s %s','(dnp %s) (uuid "%s") %s %s').replace("'no' if pw else 'yes',uid(ref)","'no' if pw else 'yes','yes' if kw.get('dnp') else 'no',uid(ref)")
lib=lib.replace("def cap(ref,val,x,y,top,ipn,lcsc,volt,pol=False,bottom='GND'):","def cap(ref,val,x,y,top,ipn,lcsc,volt,pol=False,bottom='GND',dnp=False):").replace('IPN=ipn,LCSC=lcsc,Rating=volt)','IPN=ipn,LCSC=lcsc,Rating=volt,dnp=dnp)')
assert lib.count('dnp')>=5 and "uuid_'+N" in lib and "+N+'/'" in lib
open(S+'schlib.py','w').write(lib)
tail='''
t=''.join('\\n\\t'+x for x in items).replace('TENUFLCSC','C669099')
def lb(k):
    b=libs[k]; return '\\n\\t\\t'+b.replace('(symbol "%s"'%k.split(':')[1],'(symbol "%s"'%k,1)
open(D+N+'.kicad_sch','w').write('(kicad_sch (version 20260306) (generator "eeschema") (generator_version "10.0") (uuid "%s") (paper "A4")\\n(title_block (title "%s") (date "2026-12-29") (rev "0.1.0") (company "OpenSkyhawk") (comment 1 "%s"))\\n(lib_symbols%s\\n)%s\\n(sheet_instances (path "/" (page "1")))\\n(embedded_fonts no)\\n)\\n'%(root,N,NOTE,''.join(lb(k) for k in libs),t))
'''
P="['power:+12V','power:+3V3','power:GND','power:PWR_FLAG','Device:R_Small',"
old=t
def cut(a,b): return old[old.index(a):old.index(b)]
row='''
def flagged(k,x,y):   # a supply that comes in through a plug
    pwr(k,x,y); wire((x,y),(x+q(6),y)); pwr('PWR_FLAG',x+q(6),y)
def row(ref,val,x,y,names,fp,desc,dnp=False):
    n=len(names); C=sym('Connector_Generic:Conn_01x%02d'%n,ref,val,x,y,0,(x+q(2),y-q(1)),(x+q(2),y+q(1)),fp=fp,desc=desc,dnp=dnp)
    for i,t_ in enumerate(names): stub(C[str(i+1)],-1,8,t_)
LEFT=['M1','M2','GND','M3','M4','GND']; RIGHT=['+12V','BL_RETURN','GND','SENSOR','+3V3','GND']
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
'''
motor="N='Gauge_Motor_Board'; NOTE='Same front board for every gauge: motor, zero sensor, lights'\nUSED="+P+"'Connector_Generic:Conn_01x06','OpenSkyhawk:X27.589_Stepper','OpenSkyhawk:LED_5050_Red','OpenSkyhawk:ITR20403']\nexec(open('"+S+"schlib.py').read())\n"+row+'''
text('TO THE MAIN BOARD: one row at each side',q(12),q(12),2,True)
SK='Connector_PinSocket_2.54mm:PinSocket_1x06_P2.54mm_Vertical'
srow('J1','LEFT ROW',q(44),q(28),LEFT,SK,'2.54 mm socket, 1x6, on the back')
srow('J2','RIGHT ROW',q(88),q(28),RIGHT,SK,'2.54 mm socket, 1x6, on the back')
text('Sockets on the back. Pin 1 meets pin 1 of the main board\\'s J2 and J3.\\n9 signals and 3 spare grounds.',q(12),q(42))
text('SUPPLIES',q(120),q(12),2,True)
flagged('+12V',q(124),q(27)); flagged('+3V3',q(144),q(27)); flagged('GND',q(164),q(27))
text('MOTOR',q(12),q(62),2,True)
'''+cut("MT=sym(","cap('C5'").replace("'MOT1','X27.589',q(84),q(98),0,(q(90),q(97)),(q(90),q(99))","'MOT1','X27.589',q(44),q(88),0,(q(50),q(87)),(q(50),q(89))").replace(cut("for n,t_ in(('2','M1')","for n,t_ in(('1','M1')"),'')+cut('# sensor\n',"text('One data loop").replace('q(70)','q(62)').replace('q(88)','q(80)').replace('q(83)','q(75)').replace('q(93)','q(85)').replace('q(106)','q(98)')+cut('# lights\n',"t=''.join(")+tail
main="N='Gauge_Main_Board'; NOTE='Same rear board for every gauge: drivers, shift registers, plug'\nUSED="+P+"'power:+5V','Connector_Generic:Conn_01x09','Connector_Generic:Conn_01x06','Connector_Generic:Conn_01x05','74xx:74HC595','74xx:74HC165','Driver_Motor:DRV8833PWP','Regulator_Linear:AMS1117-3.3','Device:C_Polarized_Small','Device:C_Small','Jumper:SolderJumper_3_Bridged12']\nexec(open('"+S+"schlib.py').read())\n"+row+cut("N100=(","# plugs\n")+'''
text('ONE 9-PIN PLUG',q(12),q(12),2,True)
J=sym('Connector_Generic:Conn_01x09','J1','J_GAUGE',q(44),q(28),0,(q(46),q(27)),(q(46),q(29)),fp='Connector_JST:JST_XH_B9B-XH-A_1x09_P2.50mm_Vertical',desc='JST-XH 9-pin header')
for n,t_ in zip('123456',['SCK','LATCH','LOAD','DATA_IN','DATA_OUT','BL_RETURN']): stub(J[n],-1,8,t_)
def feed(n,k,xv,dy,xs):
    p=J[n]; y=p[1]+q(dy); pts=[p,(xv,p[1])]+([(xv,y)] if dy else [])+[(xs,y),(xs-q(6),y)]; wire(*pts); junction(xs,y); pwr(k,xs,y); pwr('PWR_FLAG',xs-q(6),y)
feed('7','+12V',q(36),0,q(20)); feed('8','GND',q(36),6,q(30)); feed('9','+5V',q(38),16,q(26))
text('+12 V is on pin 7 and only passes\\nthrough to the lights.',q(12),q(56))
'''+cut('# regulator\n','# input register\n')
main=main.replace("('AIN1','AIN2','BIN1','BIN2','SLEEP')): stub(A[n],1,3,t_)\nfor n in '567': nc(*A[n])","('AIN1','AIN2','BIN1','BIN2','CIN1')): stub(A[n],1,3,t_)\nfor n,t_ in zip('567',('CIN2','DIN1','DIN2')): stub(A[n],1,3,t_)")
inp=cut('# input register\n','# driver and motor\n').replace("un=[B[n] for n in('12','13'","stub(B['12'],-1,3,'SENSOR2'); un=[B[n] for n in('13'")
main+=inp+'''
text('SLEEP LINK',q(70),q(44),2,True)
JP=sym('Jumper:SolderJumper_3_Bridged12','JP1','SLEEP',q(88),q(52),0,(q(88),q(50)),(q(83),q(55)),ctr=True,fp='Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm',desc='Solder link: 1-2 one motor (as made), 2-3 two motors')
stub(JP['1'],-1,3,'CIN1'); toP('+3V3',JP['3'],4); wire(JP['2'],(JP['2'][0],JP['2'][1]+q(2)),(JP['2'][0]+q(3),JP['2'][1]+q(2))); label('SLEEP',JP['2'][0]+q(3),JP['2'][1]+q(2))
text('1-2, as made: one motor, SLEEP from U2.\\n2-3 (cut 1-2): two motors, always on.',q(70),q(60))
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
text('PULLS',q(76),q(98),2,True)
rv('R3','10k',q(80),q(108),'SLEEP','GND','RES-10K-1PCT-0805','C844937','1%')
rv('R4','33k',q(96),q(108),'+3V3','SENSOR2','RES-33K-0P1PCT-0805','C2828767','0.1%')
text('Always fit R4: stops the unused input floating.',q(76),q(115))
text('ROWS TO THE BOARDS IN FRONT',q(12),q(118),2,True)
HD='Connector_PinHeader_2.54mm:PinHeader_1x%02d_P2.54mm_Vertical'
srow('J2','LEFT ROW',q(44),q(132),LEFT,HD%6,'2.54 mm pin header, 1x6, on the front. Snap from a 1x40 strip')
srow('J3','RIGHT ROW',q(88),q(132),RIGHT,HD%6,'2.54 mm pin header, 1x6, on the front. Snap from a 1x40 strip')
srow('J4','SECOND MOTOR',q(122),q(132),['M5','M6','M7','M8','SENSOR2'],HD%5,'2.54 mm pin header, 1x5, on the front. Two-motor gauges only. CONN-HDR-5P',True)
text('Leave J4 off on one-motor gauges.',q(100),q(142))
'''+tail
main=main.replace("cut('","")
open(S+'motor.py','w').write(motor); open(S+'main.py','w').write(main)