# Schematics for the build guide. Each call draws a symbol and notes which net each real pin is on, so that check_sch.py can compare them with the 3D builds
from html import escape as esc
BOLD=' font-weight="700"'; DASH=' stroke-dasharray="5 4"'
class Sheet:
    def __init__(s,w,h): s.w,s.h,s.o,s.nets,s.tags=w,h,[],{},[]
    def on(s,net,*pins): s.nets.setdefault(net,[]).extend(pins)
    def t(s,x,y,v,a='start',z=14,b=0,c=''): s.o.append(f'''<text x="{x}" y="{y}" text-anchor="{a}" font-size="{z}"{BOLD if b else ''} fill="{c or 'currentColor'}">{esc(v)}</text>''')
    def l(s,*p,w=1.6,dash=0): s.o.append(f'''<path d="M{'L'.join(f'{x} {y}' for x,y in p)}" fill="none" stroke="currentColor" stroke-width="{w}"{DASH if dash else ''}/>''')
    def dot(s,x,y): s.o.append(f'<circle cx="{x}" cy="{y}" r="3.6" fill="currentColor"/>')
    def rect(s,x,y,w,h,r=0,sw=1.6): s.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="none" stroke="currentColor" stroke-width="{sw}"/>')
    def gnd(s,x,y): s.l((x,y),(x,y+8)); s.l((x-9,y+8),(x+9,y+8),w=2); s.l((x-5.5,y+12),(x+5.5,y+12),w=2); s.l((x-2,y+16),(x+2,y+16),w=2)
    def pwr(s,x,y,n='3V3'): s.l((x,y),(x,y-9)); s.l((x-9,y-9),(x+9,y-9),w=2); s.t(x,y-14,n,'middle',12,1)
    def rh(s,x,y,v): s.rect(x,y-6,40,12); s.t(x+20,y-11,v,'middle',12)          # resistor, lying, 40 long
    def rv(s,x,y,v=''): s.rect(x-6,y,12,34); v and s.t(x+11,y+21,v,z=12)       # standing, 34 long
    def cv(s,x,y,v): s.l((x,y),(x,y+12)); s.l((x-10,y+12),(x+10,y+12),w=2.2); s.l((x-10,y+18),(x+10,y+18),w=2.2); s.l((x,y+18),(x,y+26)); s.gnd(x,y+26); s.t(x+15,y+20,v,z=12)
    def led(s,x,y,flip=0):                                                      # 24 long, conducts to the right, or to the left if flipped
        a,b=(x+22,x+2) if flip else (x+2,x+22); s.o.append(f'<path d="M{a} {y-9}L{a} {y+9}L{b} {y}Z" fill="none" stroke="currentColor" stroke-width="1.6"/>'); s.l((b,y-9),(b,y+9),w=2)
        s.l((x,y),(x+24,y)); s.o.append(f'<path d="M{x+9} {y-13}l7 -8m0 0l-5 1.5m5 -1.5l-1 5M{x+17} {y-11}l7 -8m0 0l-5 1.5m5 -1.5l-1 5" fill="none" stroke="currentColor" stroke-width="1.2"/>')
    def tag(s,x,y,n,to,left=0,w=74):
        k=-1 if left else 1; s.o.append(f'<path d="M{x} {y}l{8*k} -11h{(w-8)*k}v22h{-(w-8)*k}Z" fill="none" stroke="var(--red)" stroke-width="1.6"/>')
        s.t(x+k*(w/2+3),y+5,n,'middle',13,1); s.t(x+k*(w+7),y+5,to,'end' if left else 'start',13); s.tags.append((n,to))
    def lab(s,x,y,n,left=0): s.t(x+(-4 if left else 4),y+5,n,'end' if left else 'start',13,1)
    def box(s,x,y,w,title,left=(),right=(),p=26,sub='',top=30):
        n=max(len(left),len(right)); h=top+p*n-4; s.rect(x,y,w,h,3,2); s.t(x+w/2,y-(24 if sub else 8),title,'middle',15,1)
        if sub: s.t(x+w/2,y-8,sub,'middle',12.5)
        Q={}
        for i,q in enumerate(left):
            if q: s.t(x+7,y+top+p*i-1,q,z=13); s.l((x-14,y+top+p*i-6),(x,y+top+p*i-6)); Q[q]=(x-14,y+top+p*i-6)
        for i,q in enumerate(right):
            if q: s.t(x+w-7,y+top+p*i-1,q,'end',13); s.l((x+w,y+top+p*i-6),(x+w+14,y+top+p*i-6)); Q[('R',q)]=(x+w+14,y+top+p*i-6)
        return Q
    def nc(s,x,y): s.l((x-4,y-4),(x+4,y+4)); s.l((x-4,y+4),(x+4,y-4))
    def head(s,x,y,v): s.t(x,y,v,z=17,b=1)
    def svg(s,label): return f'<svg class="w" style="--mw:{int(s.w*.86)}px" viewBox="0 0 {s.w} {s.h}" role="img" aria-label="{esc(label)}">'+"".join(s.o)+"</svg>"

def string(s,x,y,board):  # five LEDs in series, BL + at the right
    s.head(x,y-52,'Backlight, five 3 mm red LEDs in series'); s.tag(x+128,y,'BL -',f'{board} J_BL1 pin 2',1)
    X=x+128
    for i in range(5): s.l((X,y),(X+36,y)); s.led(X+36,y,1); X+=60
    s.l((X,y),(X+40,y)); s.rh(X+40,y,'120 Ω'); s.l((X+80,y),(X+200,y)); s.tag(X+200,y,'BL +',f'{board} J_BL1 pin 1, +12 V')
    s.t(X+20,y+30,'BL - is a switched return: never join it to GND.','middle',13)

def controls():
    s=Sheet(1180,1210); TX=390
    def analog(y,kind,name,to,title):
        s.head(20,y-66,title); x=70
        if kind=='pot':
            s.pwr(x,y-22); s.l((x,y-22),(x,y+13)); s.rv(x,y+13); s.l((x,y+47),(x,y+72)); s.gnd(x,y+72); s.t(x-12,y+34,'10 kΩ'if 0 else '','end',12); wy=y+30
        else:
            s.pwr(x,y-22); s.l((x,y-22),(x,y-10))
            for i,(yy,n) in enumerate(((y-10,'12'),(y+34,'11'),(y+92,'2'))): s.rv(x,yy+5,''); s.l((x,yy),(x,yy+5)); s.l((x,yy+39),(x,yy+44)); s.dot(x,yy); s.t(x-12,yy+5,n,'end',12)
            s.l((x,y+78),(x,y+92),dash=1); s.dot(x,y+136); s.t(x-12,y+141,'1','end',12); s.l((x,y+136),(x,y+146)); s.gnd(x,y+146); s.t(x-12,y+58,'11 × 1 kΩ','end',12) if 0 else s.t(20,y+182,'11 × 1 kΩ, one from each leg to the next',z=12.5); wy=y+34
        s.o.append(f'<path d="M{x+(9 if kind=="pot" else 6)} {wy}l11 -5v10Z" fill="currentColor"/>'); s.l((x+18,wy),(x+80,wy))
        s.rh(x+80,wy,'1 kΩ'); s.l((x+120,wy),(TX,wy)); s.dot(x+200,wy); s.cv(x+200,wy,'100 nF'); s.tag(TX,wy,name,to)
        s.t(x+20,wy+19,'middle leg' if kind=='pot' else 'middle contact',z=12)
    analog(90,'pot','POT 1','A J11 pin 4, PA0','Pot 1'); analog(270,'pot','POT 2','A analog module, A0','Pot 2'); analog(455,'lad','12-POS','A J11 pin 6, PA1','12-position switch')
    y=725; s.head(20,y-52,'Lit pushbutton')
    s.gnd(60,y); s.l((60,y),(110,y)); s.o.append(f'<circle cx="113" cy="{y}" r="3" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="147" cy="{y}" r="3" fill="none" stroke="currentColor" stroke-width="1.6"/>'); s.l((108,y-10),(152,y-10),w=2); s.l((130,y-10),(130,y-20),w=2); s.l((150,y),(TX,y)); s.dot(270,y); s.l((270,y),(270,y-6)); s.rv(270,y-40,'10 kΩ'); s.pwr(270,y-40); s.t(130,y+20,'switch','middle',12); s.tag(TX,y,'PUSH','A J11 pin 12, PA4')
    def light(y,n,to,cap):
        s.gnd(60,y); s.l((60,y),(118,y)); s.led(118,y,1); s.l((142,y),(190,y)); s.rh(190,y,'1 kΩ'); s.l((230,y),(TX,y)); s.t(130,y+24,cap,'middle',12); s.tag(TX,y,n,to)
    light(y+70,'LAMP +','A J11 pin 3, PB0','lamp'); s.head(20,858,'5 mm LED'); light(900,'LED','A port expander, B7','green')
    s.head(20,962,'Shared supply'); s.pwr(60,1010); s.l((60,1010),(TX,1010)); s.tag(TX,1010,'3V3','A J11 pins 1 and 2'); s.gnd(60,1048); s.l((60,1048),(TX,1048)); s.tag(TX,1048,'GND','A J11 pins 13 and 14')
    # switch inputs with pull-ups from a rail
    def inputs(y,title,rows,gnds,part,sub=''):
        X=690; s.head(640,y-(66),title); n=len(rows); Q=s.box(X-50,y,120,part,right=[r[0] for r in rows]+gnds,sub=sub); ry=y-12
        s.l((X+116,ry),(X+116+28*(n-1),ry)); s.pwr(X+116+14*(n-1),ry)
        for i,(pn,nm,to) in enumerate(rows):
            a=Q[('R',pn)]; rx=X+116+28*(n-1-i); s.l(a,(940,a[1])); s.l((rx,ry),(rx,ry+2)); s.rect(rx-5,ry+2,10,22); s.l((rx,ry+24),(rx,a[1])); s.dot(rx,a[1]); s.tag(940,a[1],nm,to)
        for q in gnds: a=Q[('R',q)]; s.l(a,(a[0]+14,a[1])); s.gnd(a[0]+14,a[1]) if q==gnds[-1] else (s.l((a[0]+14,a[1]),(a[0]+14,a[1]+26)))
        s.t(X+124+28*(n-1),ry-4 if n>1 else ry+17,f'{n} × 10 kΩ' if n>1 else '10 kΩ',z=12)
    for y,k,L in((90,'1',[('A','ENC 1 A','A J11 pin 8, PA2'),('B','ENC 1 B','A J11 pin 10, PA3'),('SW','SW1','A J11 pin 9, PA5')]),(350,'2',[('A','ENC 2 A','A port expander, A0'),('B','ENC 2 B','A port expander, A1'),('SW','SW2','A port expander, A3')])): inputs(y,'Encoder '+k,L,['C',"other SW"],'EC11')
    inputs(610,'Toggle, two positions',[('outer','TOGGLE','A port expander, A2')],['middle'],'MTS')
    inputs(790,'5-position switch',[(str(i),f'5P-{i}',f'A port expander, B{i-1}') for i in range(1,6)],['middle'],'SR16')
    string(s,170,1160,'A'); return s

def gauges():
    s=Sheet(1180,1010)
    for (x,y,n,drv,L,where) in((0,90,'Left gauge, marked GPIO','driver_a',['PA0','PA1','PA2','PA3'],['B J11 pin %d'%i for i in(4,6,8,10)]),(600,90,'Middle gauge, marked MCP','driver_b',['B0','B1','B2','B3'],['B port expander, B%d'%i for i in range(4)]),(0,400,'Right gauge, marked 595','driver_c',list('EFGH'),['ShiftBus OUT 1, %s'%i for i in 'EFGH'])):
        s.head(x+20,y-60,n); m=s.box(x+20,y,96,'Motor',right=['coil 1','coil 1 ','coil 2','coil 2 ']); d=s.box(x+190,y,110,'DRV8833',left=['OUT1','OUT2','OUT3','OUT4','EEP','ULT'],right=['IN1','IN2','IN3','IN4','VCC','GND'])
        for a,b in zip(('coil 1','coil 1 ','coil 2','coil 2 '),('OUT1','OUT2','OUT3','OUT4')): s.l(m[('R',a)],d[b])
        for i,(q,to) in enumerate(zip(L,where)): a=d[('R','IN%d'%(i+1))]; s.l(a,(x+350,a[1])); s.tag(x+350,a[1],q,to,w=54); s.on(q,f'{drv} IN{i+1}')
        a=d['EEP']; s.l(a,(x+164,a[1])); s.lab(x+164,a[1],'5V',1); s.nc(*d['ULT']); a=d[('R','VCC')]; s.l(a,(x+345,a[1])); s.pwr(x+345,a[1],'5V') if 0 else s.lab(x+345,a[1],'5V'); a=d[('R','GND')]; s.l(a,(x+345,a[1])); s.gnd(x+345,a[1]); s.on('5V',f'{drv} EEP',f'{drv} VCC'); s.on('GND',f'{drv} GND')
        for j,k in enumerate('ABCD'): s.on(f'{drv} coil {k}',f'{drv} OUT{j+1}')
    s.head(620,340,'Motor supply'); s.lab(640,400,'5V',1); s.l((640,400),(770,400)); s.tag(770,400,'5V','bus cable at board B, pin 3'); s.gnd(630,440); s.l((630,440),(770,440)); s.tag(770,440,'GND','bus cable at board B, pin 4')
    for i,q in enumerate(('EEP wakes the driver. Join it to VCC on the same board.','Leave the J2 pads open, and ULT unconnected.','Both pins of a coil go to one pair of outputs: OUT1 and OUT2,','or OUT3 and OUT4. Find the pairs with a meter.','VCC is 5 V. Never give it 12 V.')): s.t(620,500+22*i,q,z=13)
    string(s,170,700,'B'); s.h=755; return s

def displays():
    s=Sheet(1180,720); s.head(20,30,'Left and middle displays, through the I2C switch')
    A=s.box(40,90,150,'0.91 inch, left',right=['VCC','GND','SCL','SDA'],sub='') ; M=s.box(40,300,150,'1.3 inch, middle',right=['VCC','GND','SCL','SDA'])
    d=s.box(470,142,150,'TCA9548A',left=['SC0','SD0','','','SC1','SD1','','other SC, SD'],right=['SDA','SCL','VIN','GND','RST','A0','A1','A2'],sub='I2C switch')
    for B,n,k in((A,'0','display_a'),(M,'1','display_b')):
        v,g=B[('R','VCC')],B[('R','GND')]; s.l(v,(240,v[1])); s.pwr(240,v[1]); s.l(g,(262,g[1])); s.gnd(262,g[1])
        a,b=B[('R','SCL')],B[('R','SDA')]; X=(330,350) if n=='0' else (350,330); s.l(a,(X[1 if n=='0' else 0],a[1]),(X[1 if n=='0' else 0],d['SC'+n][1]),d['SC'+n]); s.l(b,(X[0 if n=='0' else 1],b[1]),(X[0 if n=='0' else 1],d['SD'+n][1]),d['SD'+n]); s.on('SC'+n,'i2c_switch SC'+n,k+' SCL'); s.on('SD'+n,'i2c_switch SD'+n,k+' SDA'); s.on('3V3',k+' VCC'); s.on('GND',k+' GND')
    q=d['other SC, SD']; s.nc(*q)
    for n,to in(('SDA','B port expander, SDA/SI'),('SCL','B port expander, SCL/SCK')): a=d[('R',n)]; s.l(a,(760,a[1])); s.tag(760,a[1],n,to); s.on(n,'i2c_switch '+n)
    v,g,r=(d[('R',k)] for k in('VIN','GND','RST')); s.l(v,(760,v[1])); s.tag(760,v[1],'3.3 V','B port expander, VCC inner pin'); s.l(g,(760,g[1])); s.tag(760,g[1],'GND','B port expander, GND outer pin'); s.l((700,v[1]),(700,r[1]),r) ; s.dot(700,v[1])
    s.pwr(730,v[1]-0) if 0 else None
    for k in('A0','A1','A2'): a=d[('R',k)]; s.l(a,(672,a[1])); s.dot(672,a[1])
    a2=d[('R','A2')]; s.l((672,g[1]),(672,a2[1])); s.dot(672,g[1]); s.gnd(672,a2[1]); s.on('3V3','i2c_switch VIN','i2c_switch RST'); s.on('GND','i2c_switch GND','i2c_switch A0','i2c_switch A1','i2c_switch A2')
    s.t(1160,440,'The two displays take 3V3 and GND from this cable too.','end',13)
    s.head(20,520,'Right display, marked DIRECT'); D=s.box(40,570,150,'0.91 inch, right',right=['VCC','GND','SCL','SDA'])
    for k,n,p in(('VCC','3.3 V',5),('GND','GND',3),('SCL','SCL',2),('SDA','SDA',1)): a=D[('R',k)]; s.l(a,(330,a[1])); s.tag(330,a[1],n,f'B I2C2 plug pin {p}, board B J_I2C2'); s.on('direct '+n,'display_c '+k)
    for i,q in enumerate(('Keep this cable apart from the other one. All three','displays share one address, so their SDA and SCL','wires must never be joined.','Check each display’s own pin order before you solder.')): s.t(760,610+22*i,q,z=13)
    return s

def shiftbus():
    s=Sheet(1180,1040)
    IN=['SER_OUT','SER_IN','SH/LD','CLK','CE','VCC','GND']; OUT=['SERIN','SEROUT','RCLK','SRCLK','SRCLR','OE','VCC','GND']
    def pins(d,x,L,name):
        for k,net in L:
            a=d[('R',k)]; s.l(a,(x,a[1]))
            if net=='GND': s.o.append(f'<path d="M{x} {a[1]-7}v14m4 -11v8m4 -5.5v3" fill="none" stroke="currentColor" stroke-width="2"/>')
            elif net is None: s.nc(x,a[1])
            else: s.lab(x,a[1],net)
            if net: s.on(net,f'{name} {k}')
    def inp(x,y,title,m,part,rows,g,rest,ser):
        s.head(x+20,y-66,title); c=s.box(x+20,y,92,part,right=[r[0] for r in rows]+g); d=s.box(x+300,y,110,'74HC165',left=[r[1] for r in rows]+[rest],right=IN,sub='')
        n=len(rows); ry=y-14; s.l((x+190,ry),(x+190+28*(n-1),ry)); s.pwr(x+190+14*(n-1),ry); s.t(x+180,ry+4,f'{n} × 10 kΩ','end',12)
        for i,(a,b) in enumerate(rows):
            p,q=c[('R',a)],d[b]; s.l(p,q); rx=x+190+28*(n-1-i); s.l((rx,ry),(rx,ry+3)); s.rect(rx-5,ry+3,10,22); s.l((rx,ry+25),(rx,p[1])); s.dot(rx,p[1]); s.on(f'{m} {b}',f'{m} {b}')
        for q in g: a=c[('R',q)]; s.l(a,(a[0]+14,a[1])); s.gnd(a[0]+14,a[1]) if q==g[-1] else s.l((a[0]+14,a[1]),(a[0]+14,a[1]+26))
        a=d[rest]; s.l(a,(a[0]-12,a[1])); s.lab(a[0]-12,a[1],'3V3',1); s.on('3V3',*[f'{m} {k}' for k in 'ABCDEFGH' if k>rows[-1][1]])
        pins(d,x+450,[('SER_OUT',ser[0]),('SER_IN',ser[1]),('SH/LD','LOAD'),('CLK','CLK'),('CE','GND'),('VCC','3V3'),('GND','GND')],m)
    inp(0,100,'Encoder, on IN 1','shift_in[0]','EC11',[('A','A'),('B','B'),('SW','C')],['C ',"other SW"],'D to H',('DATA IN','IN 2 to 1')); inp(590,100,'Toggle, on IN 2','shift_in[1]','MTS',[('left','A'),('right','B')],['middle'],'C to H',('IN 2 to 1','GND'))
    def outp(x,y,title,m,names,extra,rest,ser):
        s.head(x+20,y-50,title); d=s.box(x+300,y,110,'74HC595',left=['A','B']+list(extra)+[rest],right=OUT)
        for i,(k,n) in enumerate(zip('AB',names)):
            a=d[k]; X=x+60; s.gnd(X-16,a[1]) if i else s.l((X-16,a[1]),(X-16,a[1]+26)); s.l((X-16,a[1]),(X+44,a[1])); s.o.append(f'<path d="M{X+24} {a[1]-7}v14L{X+12} {a[1]}Z" fill="none" stroke="currentColor" stroke-width="1.6"/>'); s.l((X+12,a[1]-7),(X+12,a[1]+7),w=2); s.t(X+28,a[1]-5,n,z=12); s.l((X+44,a[1]),(X+110,a[1])); s.rect(X+110,a[1]-6,36,12); s.t(X+154,a[1]-4,'1 kΩ',z=12); s.l((X+146,a[1]),a); s.on(f'{m} {k}',f'{m} {k}')
        for i,k in enumerate(extra): a=d[k]; s.l(a,(x+240,a[1])); s.tag(x+240,a[1],k,f'right gauge, IN{i+1}',1,44); s.on(f'gauge {k}',f'{m} {k}')
        s.nc(*d[rest]); pins(d,x+450,[('SERIN',ser[0]),('SEROUT',ser[1]),('RCLK','LATCH'),('SRCLK','CLK'),('SRCLR','3V3'),('OE','GND'),('VCC','3V3'),('GND','GND')],m)
    outp(0,430,'LEDs 1 and 2, and the right gauge, on OUT 1','shift_out[0]',('LED 1','LED 2'),'EFGH','C, D',('DATA OUT','OUT 1 to 2')); outp(590,430,'LEDs 3 and 4, on OUT 2','shift_out[1]',('LED 3','LED 4'),'','C to H',('OUT 1 to 2',None))
    y=770; s.head(20,y,'Cable B SR, to J_SR on board B')
    for i,(n,w) in enumerate((('CLK','clock'),('DATA OUT','to the outputs'),('DATA IN','from the inputs'),('GND','ground'),('3V3','3.3 V, never 5 V'),('LOAD','loads the inputs'),('LATCH','latches the outputs'))):
        yy=y+34+i*28; s.lab(130,yy,n,1); s.l((130,yy),(230,yy)); s.tag(230,yy,f'pin {i+1}',w)
    for i,q in enumerate(('Wires with the same name are joined: every CLK is one wire that goes','from module to module. LOAD goes to SH/LD on the two red modules,','and LATCH to RCLK on the two purple ones. Never join LOAD to LATCH.')): s.t(620,y+40+22*i,q,z=13)
    s.h=1000; return s

def system():
    s=Sheet(1180,1155)
    def blk(x,y,w,h,title,*sub): s.rect(x,y,w,h,5,2); s.t(x+w/2,y+24,title,'middle',15.5,1); [s.t(x+w/2,y+44+18*i,q,'middle',12.5) for i,q in enumerate(sub)]
    def link(p,label,w=1.8,at=None,a='middle'): s.l(*p,w=w); (x1,y1),(x2,y2)=p[0],p[1]; at=at or ((x1+x2)/2,y1-7); s.t(*at,label,a,12.5)
    pin=lambda x,y,n,right=1: s.t(x-8 if right else x+8,y+4.5,n,'end' if right else 'start',12.5)
    # power and bus
    blk(20,40,200,110,'Power supply','Golden Field NX650','drive cable +12 V, +5 V','on/off switch at PS_ON#'); blk(480,40,220,110,'Power board, PDU','J1 in, J_BUS_OUT out','fuses and power switching','CAN termination jumper on'); blk(900,40,220,110,'Gateway Bridge','J_BUS_IN, J_BUS_OUT','USB to the PC','CAN termination jumper off')
    for i,(t,f) in enumerate((('+12 V, pin 1',''),('+5 V, pin 2',''),('GND, pins 3 and 4',''))):
        y=62+30*i; s.l((220,y),(480,y),w=2.4); s.t(460,y-6,t,'end',12.5)
        if f: s.o.append(f'<rect x="250" y="{y-7}" width="44" height="14" fill="var(--bg)" stroke="currentColor" stroke-width="1.6"/>'); s.l((250,y),(294,y),w=2.4); s.t(300,y-6,f,z=12.5)
    s.l((700,95),(900,95),w=6); s.t(800,84,'bus cable, 8 wires','middle',12.5)
    s.l((1010,40),(1010,18)); s.t(1018,24,'USB to the PC, for DCS',z=12.5)
    s.l((1010,150),(1010,186),(20,186),(20,302),(50,302),w=6); s.t(515,177,'bus cable, 8 wires: 1 and 2 are 12 V, 3 is 5 V, 4, 7 and 8 are ground, 5 is CANH, 6 is CANL','middle',12.5)
    # board B
    blk(50,220,190,520,'Board B'); s.t(145,262,'PanelGroup 0.2.0','middle',12.5); s.t(145,280,'CAN jumper off','middle',12.5); 
    R=850; blk(R,220,280,250,'Gauges panel'); blk(R,510,280,90,'Displays panel'); blk(R,640,280,100,'ShiftBus panel')
    def wire(y,conn,label,to,x0=240,x1=R):
        pin(x0,y,conn); s.l((x0,y),(x1,y)); s.t(x0+12,y-7,label,z=12.5); s.t(x1+10,y+4.5,to,z=12.5)
    wire(300,'J_BUS_OUT 3, 4','5 V and GND, spliced into the bus cable at this plug','motor drivers’ 5 V'); wire(336,'J_BL1','2 wires, BL + and BL -','five backlight LEDs'); wire(372,'J11','4 wires, PA0 to PA3 on pins 4, 6, 8, 10','left gauge, driver IN1 to IN4')
    blk(500,395,180,130,'Port expander B','MCP23017, 0x20','RESET to VCC','address pins to GND')
    pin(240,470,'J_I2C1'); s.l((240,470),(500,470)); s.t(252,463,'6 wires: SDA, SCL, GND, 3.3 V, INT',z=12.5); s.l((680,425),(R,425)); s.t(765,418,'4 wires, B0 to B3','middle',12.5); s.t(R+10,429.5,'middle gauge, driver IN1 to IN4',z=12.5)
    s.l((680,500),(760,500),(760,556),(R,556)); s.t(768,549,'4, I2C',z=12.5); s.t(R+10,560.5,'I2C switch: left, middle',z=12.5)
    wire(584,'J_I2C2','4 wires, plug B I2C2','right display'); wire(690,'J_SR','7 wires, plug B SR','four shift registers')
    s.l((1130,690),(1160,690),(1160,455),(1130,455)); s.t(R+10,459.5,'right gauge, driver IN1 to IN4',z=12.5); s.t(1122,694.5,'OUT 1, E to H','end',12.5); s.o.append('<text x="1154" y="575" text-anchor="middle" font-size="12.5" fill="currentColor" transform="rotate(-90 1154 575)">4 wires</text>')
    # to board A
    s.l((50,715),(20,715),(20,885),(50,885),w=6); s.t(30,775,'bus cable, 8 wires. The gauges’ 5 V and GND are spliced into it',z=12.5)
    s.t(58,719.5,'J_BUS_OUT',z=12.5); s.t(58,266.5,'',z=12.5); s.t(58,306.5,'J_BUS_IN',z=12.5); s.t(58,889.5,'J_BUS_IN',z=12.5)
    blk(50,790,190,326,'Board A'); s.t(145,832,'PanelGroup','middle',12.5); s.t(145,850,'CAN jumper on','middle',12.5)
    blk(R,790,280,326,'Controls panel'); wire(885,'J11','11 wires','pot 1, 12-position, encoder 1,'); s.t(R+10,905,'pushbutton and its lamp',z=12.5); wire(930,'J_BL1','2 wires, BL + and BL -','five backlight LEDs')
    blk(500,936,180,90,'Port expander A','MCP23017, 0x20','RESET to VCC','address pins to GND'); blk(500,1036,180,72,'Analog module A','ADS1115, 0x48','ADDR to GND')
    pin(240,981,'J_I2C1'); s.l((240,981),(500,981)); s.t(252,974,'6 wires: SDA, SCL, GND, 3.3 V, INT',z=12.5); s.l((680,981),(R,981)); s.t(765,974,'10 wires','middle',12.5); s.t(R+10,985.5,'encoder 2, 5-position switch,',z=12.5); s.t(R+10,1003.5,'toggle and 5 mm LED',z=12.5)
    pin(240,1055,'J_I2C2'); s.l((240,1055),(500,1055)); s.t(252,1048,'4 wires: SDA, SCL, GND, 3.3 V',z=12.5); s.l((680,1055),(R,1055)); s.t(765,1048,'1 wire','middle',12.5); s.t(R+10,1059.5,'pot 2',z=12.5)
    s.l((145,1116),(145,1140),dash=1); s.t(155,1138,'J_BUS_OUT: spare, for a second rack',z=12.5)
    return s
SHEETS=[('system','Whole system',system,'Every box is one board, module or panel. Thick lines are the 8-wire bus cables.','Block schematic of the rig: supply to power board, Bridge, board B and board A by bus cables, with each board’s modules and panels.'),
('panel-1','Panel 1, controls',controls,'Every red tag is a wire that leaves the panel, with the pin it goes to. A in a destination means board A.','Schematic of the controls panel: two pots, resistor ladder, pushbutton, LED, two encoders, toggle, 5-position switch and backlight.'),
('panel-2','Panel 2, gauges',gauges,'Three motors, each with its own driver. The same driver wiring repeats, and only the four input wires differ.','Schematic of the gauges panel: three motors with DRV8833 drivers, their 5 V supply and the backlight.'),
('panel-3','Panel 3, displays',displays,'Two displays share the I2C switch, and the third has its own cable.','Schematic of the displays panel: two displays on a TCA9548A switch and one straight to board B.'),
('panel-4','Panel 4, ShiftBus',shiftbus,'Four shift registers in two chains, on one 7-wire cable.','Schematic of the ShiftBus panel: encoder and toggle on two input registers, four LEDs and a gauge on two output registers.')]
def build(): return [dict(id=i,name=n,cap=c,svg=f().svg(a)) for i,n,f,c,a in SHEETS]
if __name__=='__main__':
    P='<scratch>/page/sch.html'
    open(P,'w').write('<meta charset=utf-8><style>:root{--red:#c4231c;--bg:#fff}body{font-family:Verdana;margin:10px;width:1180px}svg{width:1180px;display:block;border-bottom:2px solid red}</style>'+''.join(f'<div id="{x["id"]}">{x["svg"]}</div>' for x in build()))
