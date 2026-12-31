import sys; sys.path.insert(0,P)
import mods
PN=mods.build()
PF={'drv':'mod_drv','165':'mod_165','595':'mod_595','mcp':'mod_mcp','mux':'mod_mux','ads':'mod_ads'}
def pin(part,kind,names,z=5.72):
    q=PN[PF[kind]]; return [pt(part,q[n][0],q[n][1],z) for n in names]
def rewire(S):
    g,s,l='p2_gauges.','p3_displays.','p4_shiftbus.'
    D=[g+f'driver_{n}' for n in 'abc']; MX=s+'i2c_switch'; EX='expander_b'; R1,R2,O1,O2=l+'shift_in[0]',l+'shift_in[1]',l+'shift_out[0]',l+'shift_out[1]'
    CP=["purple","gray",CL,GN,GN,V3]
    def W(t,ws): S[t]['wires']=ws
    from math import sin,cos,radians
    T=c+'twelve_way'; q=lambda r,a,z:pt(T,r*cos(radians(a)),r*sin(radians(a)),z)
    V=[x for x in open(P+'vp.txt') if '#p1_controls.twelve_way"' in x][0].split('|'); O,X_,Y_,Z_=[json.loads(v) for v in V[2:6]]
    lo=lambda x,y,z:[f"{O[i]+x*X_[i]+y*Y_[i]+z*Z_[i]:.2f} mm" for i in range(3)]
    W("Panel 1: solder the resistor ladder",[{"color":k,"d":"1.4 mm","from":q(r,a,-17.2),"to":lo(*e),"via":[lo(*v)],"ends":["solder"]} for k,r,a,v,e in(
      (GN,10.5,75,(2.4,8.6,-32),(3,24,-46)),("green",4,45,(2.6,2.6,-34),(0,24,-49)),(V3,10.5,105,(-2.4,8.6,-32),(-3,24,-46)))])
    W("Panel 2: solder the motors to their drivers",[w(COIL,[pt(f'{g}motors[{i}]',px,py,-14.6) for px,py in((-11.27,-2.5),(-11.27,-9.5),(11.27,-9.5),(11.27,-2.5))],pin(D[i],'drv',['OUT1','OUT2','OUT3','OUT4']),'1.2 mm') for i in range(1)])
    X4=[-3.75,-1.25,1.25,3.75]
    I=['IN1','IN2','IN3','IN4']
    d1=cable(COIL,pin(D[0],'drv',I),j11(Bc,[4,6,8,10])); d2=cable(COIL,pin(D[1],'drv',I),pin(EX,'mcp',['B0','B1','B2','B3'])); d3=cable(COIL,pin(D[2],'drv',I),row('plug_p4',X4,.52,9.8))
    k1=cable([DA,CL,GN,V3],pin(MX,'mux',['SDA','SCL','GND','VIN']),pin(EX,'mcp',['S.SDA/SI','S.SCL/SCK','GND','B.VCC']))
    k3=cable([DA,CL,GN,V3],[pt(s+'display_c',17.8,y,-2.7) for y in P4],j3(Bp,[1,2,3,5]),-5)
    k4=cable([CL,DA,GN,V3,'gray'],pin(R1,'165',['R.CLK','R.SER_OUT','R.GND','R.VCC','R.SH/LD']),[pt(Bp,90.03,SRY[n],9) for n in(1,3,4,5,6)])
    k5=cable(['green','purple'],pin(O1,'595',['L.SERIN','L.RCLK']),[pt(Bp,90.03,SRY[n],9) for n in(2,7)])
    W("Panel 2: solder the drivers' input wires",[d1[0],d2[0],d3[0]])
    W('Panel 3: solder the displays and modules',[
      w([V3,GN,CL,DA],[pt(s+'display_a',-17.8,y,-2.7) for y in P4],pin(MX,'mux',['VIN','GND','SC0','SD0'])),
      w([V3,GN,CL,DA],row(s+'display_b',P4,14.75,-4.6),pin(MX,'mux',['VIN','GND','SC1','SD1']))])
    W("Stand: solder board B's port expander",[
      w([DA,CL,GN,V3],pin(EX,'mcp',['S.SDA/SI','S.SCL/SCK','S.GND','S.VCC']),j4(Bp,[1,2,3,5]),ends=SP),
      w(["green","gray"],pin(EX,'mcp',['ITA','ITB']),j4(Bp,[6,7]),ends=SP)])
    W("Panel 3: make its two board cables",[k1[0],k3[0]])
    W('Panel 4: solder the shift registers',[
      w(CP,pin(R2,'165',['R.SER_OUT','R.SH/LD','R.CLK','R.CE','R.GND','R.VCC']),pin(R1,'165',['L.SER_IN','L.SH/LD','L.CLK','L.CE','L.GND','L.VCC'])),
      w([CL,GN,V3],pin(R2,'165',['L.CLK','L.GND','L.VCC']),pin(O1,'595',['R.SRCLK','R.GND','R.VCC'])),
      w(["purple","gray",CL,GN,V3],pin(O1,'595',['L.SEROUT' if 'L.SEROUT' in PN['mod_595'] else 'R.SEROUT','R.RCLK','L.SRCLK','L.GND','L.VCC']),pin(O2,'595',['L.SERIN','L.RCLK','L.SRCLK','L.GND','L.VCC']),via=[pt(l+'carrier',18,-16.5,58),pt(l+'carrier',2,-16.5,40)])])
    LEDP=[pt(f'{l}bus_leds[{i}]',1.27,0,-12) for i in range(4)]
    W('Panel 4: solder the strip, controls and LEDs',[
      w([CL,DA],[pt(l+'bus_encoder',x_,-7,-11) for x_ in(-2.5,2.5)],pin(R1,'165',['A','B'])),
      w([CL,DA],[pt(l+'bus_toggle',0,y,-28) for y in(-10,10)],pin(R2,'165',['A','B'])),
      w(["green"],pin(O2,'595',['A']),row(l+'strip',P4[2:3],-7.5,5.7)),
      w(["green"]*4,row(l+'strip',P4,7.5,5.7),LEDP)])
    W('Panel 4: make its board cable and close it up',[k4[0],k5[0]])
    t="Stand: solder board A's strip and modules"; ws=S[t]['wires']
    W(t,[w([V3]*5,row('pull_ups',[-10,-8,-6,-4,-2],-5,5.6),pin('expander_a','mcp',['B0','B1','B2','B3','B4'])),
      w("green",pt('pull_ups',7.5,-5,5.6),pin('analog_in','ads',['A0'])[0]),
      w([DA,CL,GN,V3],pin('expander_a','mcp',['S.SDA/SI','S.SCL/SCK','S.GND','S.VCC']),j4(Ap,[1,2,3,5]),ends=SP),
      w(["green","gray"],pin('expander_a','mcp',['ITA','ITB']),j4(Ap,[6,7]),ends=SP),
      w([V3,GN,CL,DA],pin('analog_in','ads',['VDD','GND','SCL','SDA']),j3(Ap,[5,3,2,1]),ends=SP)])
    for x in S["Connect the controls panel to board A"]['wires']:
        f=x['from']
        if f=='p1_controls.encoders[1]': x['to']=pin('expander_a','mcp',['A0','A1'])
        if f=='p1_controls.toggle': x['to']=pin('expander_a','mcp',['A2'])[0]
        if f=='p1_controls.eight_way': x['to']=pin('expander_a','mcp',['B0','B1','B2','B3','B4'])
        if f=='p1_controls.pots[1]': x['to']=pt('pull_ups',9,5,5.6)
    ws=S["Connect the gauges panel"]['wires']; S["Connect the gauges panel"]['wires']=ws[:2]+[d1[1],d2[1],d3[1]]
    global D2W,K1W
    D2W={**d2[1],'ends':['attached','solder']}; K1W={**k1[1],'ends':['attached','solder']}
    for q in('color','from','to'): K1W[q]=K1W[q][:3]
    S["Connect the displays and ShiftBus panels to board B"]['wires']=[k3[1],k4[1]]
    VG=['VCC','GND']; O=["orange",GN]
    S['Feed 5 V to the motor drivers']['wires']=[w(O,[pt(Bp,12.23,-25.7,14.4),pt(Bp,12.23,-29.9,14.4)],pin(D[0],'drv',VG),'1.7 mm'),w(O,pin(D[0],'drv',VG),pin(D[1],'drv',VG),'1.7 mm'),w(O,pin(D[1],'drv',VG),pin(D[2],'drv',VG),'1.7 mm')]
