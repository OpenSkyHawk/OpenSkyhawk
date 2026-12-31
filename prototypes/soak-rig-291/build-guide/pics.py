# Close-ups of the controls, plug faces and the opened-out cable map for the build guide
import math
from html import escape as esc
C={'3.3 V':'#ffffff','GND':'#111111','SDA':'#2f6fe0','SCL':'#f2c500','5 V':'#f07c12','12 V':'#d3221c','green':'#1f9d4d','purple':'#8142c9','gray':'#8b8f94','brown':'#8a4b1c'}
def T(x,y,v,a='middle',z=15,b=0,c='currentColor',rot=None): return f'<text x="{x:g}" y="{y:g}" text-anchor="{a}" font-size="{z}"'+(' font-weight="700"' if b else '')+f' fill="{c}"'+(f' transform="rotate({rot} {x:g} {y:g})"' if rot else '')+f'>{esc(v)}</text>'
def path(p,r=12):   # polyline with rounded corners
    d=f'M{p[0][0]:g} {p[0][1]:g}'
    for a,b,c in zip(p,p[1:],p[2:]):
        k1=math.hypot(a[0]-b[0],a[1]-b[1]); k2=math.hypot(c[0]-b[0],c[1]-b[1]); q=min(r,k1/2,k2/2)
        if q==0: continue
        s=(b[0]+(a[0]-b[0])*q/k1,b[1]+(a[1]-b[1])*q/k1); e=(b[0]+(c[0]-b[0])*q/k2,b[1]+(c[1]-b[1])*q/k2); d+=f'L{s[0]:.1f} {s[1]:.1f}Q{b[0]:g} {b[1]:g} {e[0]:.1f} {e[1]:.1f}'
    return d+f'L{p[-1][0]:g} {p[-1][1]:g}'
def wire(c,*p,w=6): d=path(p); return f'<path d="{d}" fill="none" stroke="#6d7175" stroke-width="{w+3}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{C[c]}" stroke-width="{w}" stroke-linecap="round"/>'
def joint(x,y,r=7): return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="#d9b45a" stroke="#5a5e62" stroke-width="1.5"/>'
def res(x,y,v,ang=0,side=1,col='#5b8fc4'):   # body 44 long, centred, with its value beside it
    a=math.radians(ang); lx,ly=x-math.sin(a)*24*side*-1,y+math.cos(a)*24*side*-1
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang})"><path d="M-36 0H36" stroke="#8b8f94" stroke-width="3"/><rect x="-22" y="-9" width="44" height="18" rx="6" fill="{col}" stroke="#33506b"/></g>'+(T(lx,ly+5,v,z=14) if v else '')
def card(t,sub,vb,o): return dict(t=t,sub=sub,svg=f'<svg viewBox="{vb}" role="img" aria-label="{esc(t)}, seen from behind. {esc(sub)}">{o}</svg>')
def pot():
    o='<circle cx="190" cy="100" r="85" fill="#b9bcc0" stroke="#6d7175"/><rect x="114" y="120" width="152" height="50" rx="6" fill="#8a5a33"/><circle cx="190" cy="100" r="72" fill="#c9ccd0"/>'
    for x in(139,190,241): o+=f'<rect x="{x-6}" y="160" width="12" height="28" fill="#dfe1e3" stroke="#6d7175"/>'
    o+=wire('3.3 V',(139,186),(139,345))+wire('GND',(241,186),(241,345))+res(190,226,'')+'' if 0 else wire('3.3 V',(139,186),(139,345))+wire('GND',(241,186),(241,345))
    o+=wire('green',(190,272),(190,345))+res(190,232,'',90)+'<path d="M190 280H241" stroke="#8b8f94" stroke-width="3"/><circle cx="215" cy="280" r="13" fill="#d99a2b" stroke="#7d5615"/>'+''.join(joint(*q) for q in((139,186),(190,186),(241,186),(190,280),(241,280)))
    o+='<path d="M205 232H275M215 293V306H275" fill="none" stroke="currentColor"/>'+T(280,237,'1 kΩ','start')+T(280,311,'100 nF','start')
    return card('Pot 1 and Pot 2','Seen from behind, ground is on the right.','0 0 380 385',o+T(139,370,'3.3 V',b=1)+T(190,370,'signal',b=1)+T(243,370,'GND',b=1))
def enc():
    o='<rect x="125" y="125" width="130" height="130" rx="10" fill="#2a2c2f" stroke="#6d7175"/>'+T(190,195,'EC11',c='#fff')
    for x in(145,190,235): o+=f'<rect x="{x-5}" y="252" width="10" height="22" fill="#dfe1e3" stroke="#6d7175"/>'
    for x in(145,235): o+=f'<rect x="{x-5}" y="106" width="10" height="22" fill="#dfe1e3" stroke="#6d7175"/>'
    o+=wire('3.3 V',(42,107),(42,365))+wire('3.3 V',(338,273),(338,365))+wire('green',(145,273),(145,365))+wire('GND',(190,273),(190,365))+wire('green',(235,273),(235,365))+wire('green',(145,107),(145,35))+wire('GND',(235,107),(235,35))
    o+='<path d="M42 107H145M42 273H145M235 273H338" stroke="#8b8f94" stroke-width="3"/>'+res(93,107,'10 kΩ')+res(93,273,'10 kΩ')+res(287,273,'10 kΩ')+''.join(joint(*q) for q in((145,107),(235,107),(145,273),(190,273),(235,273),(42,107),(42,273),(338,273)))
    return card('Encoder 1 and Encoder 2','The side with three legs is A, C, B. From behind, A is on the right.','0 0 380 410',o+T(42,390,'3.3 V',b=1)+T(145,390,'B',b=1)+T(190,390,'GND',b=1)+T(235,390,'A',b=1)+T(338,390,'3.3 V',b=1)+T(145,22,'SW',b=1)+T(237,22,'GND',b=1))
def sw5():
    cx,cy=205,215; at=lambda r,a:(cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a))); A=[-112.5,-67.5,-22.5,22.5,67.5]; col=['green']*5
    o=f'<circle cx="{cx}" cy="{cy}" r="84" fill="#e4e2da" stroke="#6d7175"/>'
    pts=[at(158,a) for a in [x/2 for x in range(-225,136,5)]]; d='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)
    e=at(158,67.5); o+=f'<path d="{d}" fill="none" stroke="#6d7175" stroke-width="9"/><path d="{d}" fill="none" stroke="#fff" stroke-width="6"/>'+wire('3.3 V',e,(e[0],430))
    for i,a in enumerate(A):
        g=at(68,a); q=at(196,a+21); o+=wire(col[i],g,at(98,a+21),q); m=at(112,a); f=at(158,a); o+=f'<path d="M{g[0]:.1f} {g[1]:.1f}L{f[0]:.1f} {f[1]:.1f}" stroke="#8b8f94" stroke-width="3"/>'+res(*at(116,a),'',a)+joint(*g)+joint(*f)
        t=at(218,a+21); o+=T(t[0],t[1]+5,f'5P-{i+1}',b=1); n=at(47,a); o+=T(n[0],n[1]+6,str(i+1),z=17,b=1,c='#111')
    for a in(112.5,157.5,202.5): o+=joint(*at(68,a),5)
    o+=wire('GND',(cx-20,cy),(28,cy))+joint(cx-20,cy)+T(30,cy-14,'GND',b=1)+T(e[0],452,'3.3 V',b=1)
    return card('5-position switch','Each blue resistor is 10 kΩ. Go by the leg numbers on yours, since they may run the other way. Legs 6 to 8 stay empty.','-10 -22 470 487',o)
def tog():
    o='<rect x="70" y="30" width="140" height="235" rx="8" fill="#b4b8ba" stroke="#6d7175"/>'
    for y in(65,147,230): o+=f'<rect x="118" y="{y-16}" width="44" height="32" rx="3" fill="#dfe1e3" stroke="#6d7175"/>'
    o+=wire('GND',(140,147),(300,147))+wire('green',(140,230),(300,230))+wire('3.3 V',(140,330),(300,330))+'<path d="M140 230V330" stroke="#8b8f94" stroke-width="3"/>'+res(140,288,'',90)+joint(140,147)+joint(140,230)+joint(140,330)+T(108,293,'10 kΩ','end')
    return card('Toggle','Use the middle terminal and one outer one. The other outer terminal stays empty.','20 0 390 360',o+T(225,70,'empty','start',14)+T(312,152,'GND','start',b=1)+T(312,235,'TOGGLE','start',14,1)+T(312,335,'3.3 V','start',b=1))
def led():
    o='<path d="M190 90m-55 0a55 55 0 1 1 101 30v-60a55 55 0 0 0 -101 30" fill="none"/><path d="M233 56A55 55 0 1 0 233 124Z" fill="#3ecf5a" stroke="#1c7a33" stroke-width="2"/>'
    o+=wire('green',(168,215),(168,290))+wire('GND',(212,90),(212,290))+'<path d="M168 90V215" stroke="#8b8f94" stroke-width="3"/>'+res(168,178,'',90)+joint(168,90)+joint(212,90)+joint(168,215)+T(140,183,'1 kΩ','end')
    return card('5 mm LED','The long leg gets the resistor. The flat edge marks the short leg.','0 0 380 330',o+T(120,95,'long leg','end',14)+T(250,95,'short leg','start',14)+T(164,315,'LED',b=1)+T(216,315,'GND',b=1))
def btn():
    cx,cy=160,140; o=f'<circle cx="{cx}" cy="{cy}" r="96" fill="#2a2c2f" stroke="#6d7175"/><circle cx="{cx}" cy="{cy}" r="80" fill="#3a3d41"/>'
    s1,s2,lp,lm=(cx,cy+31),(cx,cy-31),(cx+59,cy+38),(cx+59,cy-38)
    o+=T(cx-14,cy+5,'switch','end',14,c='#fff')+T(lp[0]-14,lp[1]+6,'+',z=19,b=1,c='#fff')+T(lm[0]-14,lm[1]+6,'−',z=19,b=1,c='#fff')+T(cx+59,cy+5,'lamp',z=14,c='#fff')
    o+=wire('GND',s2,(cx,24),(340,24))+wire('GND',lm,(lm[0],24))+wire('green',s1,(cx,345))+wire('green',(310,lp[1]),(335,lp[1]),(335,345))+wire('3.3 V',(46,282),(46,345))
    o+=f'<path d="M{lp[0]} {lp[1]}H310M46 282H{cx}" stroke="#8b8f94" stroke-width="3"/>'+res(277,lp[1],'1 kΩ')+res(102,282,'10 kΩ')+''.join(joint(*q) for q in(s1,s2,lp,lm,(cx,282),(46,282),(310,lp[1]),(lm[0],24)))
    return card('Lit pushbutton','Go by the + and − marks on yours. The other two pins are the switch, and either one can be the signal.','0 0 400 385',o+T(46,370,'3.3 V',b=1)+T(cx,370,'PUSH',b=1)+T(330,370,'LAMP +',b=1)+T(350,29,'GND','start',14,1))
CARDS=dict(pot=pot(),enc=enc(),sw5=sw5(),tog=tog(),led=led(),btn=btn())
# ---- plug faces, from the wire side. Same view as the board's header from above. Pin places from the KiCad footprints
def wrap(v):
    a=v.replace(', ',' ').split(' '); 
    if len(v)<9 or len(a)<2: return [v]
    k=min(range(1,len(a)),key=lambda i:abs(len(' '.join(a[:i]))-len(' '.join(a[i:])))); return [' '.join(a[:k]),' '.join(a[k:])]
def plug(p):
    n=len(p['p']); nm=p['n']; kind='j11' if n==14 else 'xh' if n in(7,8) and not p.get('fit') else 'bl' if n==2 else 'mf'
    D={x[0]:x for x in p['p']}; o=''; S=76
    def cav(x,y,k,sq=1):
        c=D[k][2]; full=bool(D[k][1]); r=f'<rect x="{x-21}" y="{y-21}" width="42" height="42" rx="{7 if sq else 3}" fill="#17191b" stroke="#8b8f94" stroke-width="1.5"/>'
        if full: r+=f'<circle cx="{x}" cy="{y}" r="15" fill="{C[c]}" stroke="#8b8f94" stroke-width="1.5"/>'
        return r+T(x,y+5.5,str(k),z=15,b=1,c='#111' if c in('3.3 V','SCL','5 V','gray') and full else '#fff')
    def lab(x,y,k,a='middle',up=0):
        v=wrap(D[k][1] or 'empty') if a=='middle' else [D[k][1] or 'empty']; return ''.join(T(x,y+(i-(len(v)-1)*up)*16,q,a,13.5) for i,q in enumerate(v))
    tri=lambda x,y:f'<path d="M{x} {y}h18l-18 18Z" fill="#e0392f"/>'
    if kind=='xh':
        w=S*n+16; o+=f'<rect x="20" y="40" width="{w}" height="66" rx="5" fill="#ebe8df" stroke="#6d7175"/>'
        for x in(20+8+S/2,20+8+S/2+S*(n-1)): o+=f'<rect x="{x-9}" y="30" width="18" height="12" fill="#ebe8df" stroke="#6d7175"/>'
        o+=tri(22,42)+T(20+w/2,24,'two ribs on this side',z=13)
        for i in range(n): x=28+S/2+S*i; o+=cav(x,75,i+1)+lab(x,126,i+1)
        vb=(w+40,152)
    elif kind=='mf':
        q=n//2; S=96; w=S*q+10; o+=f'<rect x="20" y="48" width="{w}" height="116" rx="6" fill="#ebe8df" stroke="#6d7175"/><rect x="{20+w/2-34}" y="164" width="68" height="16" rx="3" fill="#cfcbbf" stroke="#6d7175"/>'+tri(22,50)+T(20+w/2+44,178,'latch','start',13)
        for i in range(q): x=25+S/2+S*i; o+=cav(x,79,i+1)+cav(x,133,i+1+q)+lab(x,38,i+1,up=1)+lab(x,202,i+1+q)
        vb=(w+40,226)
    elif kind=='bl':
        o+='<rect x="20" y="16" width="66" height="116" rx="6" fill="#ebe8df" stroke="#6d7175"/><rect x="33" y="132" width="40" height="16" rx="3" fill="#cfcbbf" stroke="#6d7175"/>'+tri(22,18)+cav(53,47,1)+cav(53,101,2)+lab(100,52,1,'start')+lab(100,106,2,'start')+T(82,146,'latch','start',13); vb=(240,160)
    else:
        o+=f'<rect x="150" y="14" width="112" height="{7*50+10}" rx="5" fill="#2a2c2f" stroke="#6d7175"/>'+tri(152,16)
        for r in range(7): y=44+50*r; o+=cav(181,y,2*r+1)+cav(231,y,2*r+2)+lab(140,y+5,2*r+1,'end')+lab(272,y+5,2*r+2,'start')
        vb=(412,384)
    al=esc(', '.join('pin %s %s'%(x[0],x[1] or 'empty') for x in p['p']))
    return f'<svg style="width:{vb[0]}px" viewBox="0 0 {vb[0]:g} {vb[1]:g}" role="img" aria-label="{esc(nm)}, seen from the wire side. {al}">{o}</svg>'
# ---- opened-out cable map. World places in mm, from the rig: x right as seen from the front, y back, z up
def rear():
    K=2.55; X=lambda u:round(16+K*u,1); Z=lambda z:round(452+(207-z)*K,1); DY=lambda y:round(66+(y-108)*K,1)
    RW=lambda y,z:(X(160-y),Z(z)); CE=lambda x,z:(X(225-x),Z(z)); LW=lambda y,z:(X(290+y),Z(z)); DK=lambda x,y:(X(225-x),DY(y))
    o='';
    def rect(a,b,f='none',s='currentColor',r=4,w=1.6): 
        x0,x1=sorted((a[0],b[0])); y0,y1=sorted((a[1],b[1])); return f'<rect x="{x0:g}" y="{y0:g}" width="{x1-x0:g}" height="{y1-y0:g}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="{w}"/>'
    # faces
    o+=rect(DK(97,112),DK(-97,236),'var(--bg)')+rect(RW(160,20),RW(40,207),'var(--bg)')+rect(CE(75,22),CE(-75,205),'var(--bg)')+rect(LW(40,20),LW(160,207),'var(--bg)')
    o+=T(X(225),40,'Deck, from above',z=17,b=1)+T(X(60),Z(207)-12,'Right wall, inside',z=17,b=1)+T(X(225),Z(207)-12,'Backs of the panels',z=17,b=1)+T(X(390),Z(207)-12,'Left wall, inside',z=17,b=1)
    for z in(59.4,95.2,148.9): a,b=CE(75,z),CE(-75,z); o+=f'<path d="M{a[0]} {a[1]}H{b[0]}" stroke="currentColor" stroke-width="1.2"/>'
    G='#1f5a3c'
    o+=rect(RW(131.5,30.8),RW(53,128.8),G,'#6d7175')+rect(LW(131.5,30.8),LW(53,128.8),G,'#6d7175')+rect(DK(86,138),DK(20,230),'#34373a','#6d7175')+rect(DK(2.9,126.2),DK(-97,195.5),'#34373a','#6d7175')
    w='#fff'; o+=T(*(lambda p:(p[0],p[1]))(RW(92,92)),'Board A',z=16,b=1,c=w)+T(*LW(92,92),'Board B',z=16,b=1,c=w)+T(*DK(50,190),'Power board',z=16,b=1,c=w)+T(*DK(-55,175),'Bridge',z=16,b=1,c=w)
    o+=T(*CE(0,150.7),'Gauges panel',z=13,b=1)+T(*CE(0,120),'Controls panel',z=15,b=1)+T(*CE(8.5,78),'Displays',z=13,b=1)+T(*CE(10,24.5),'ShiftBus panel',z=13,b=1)
    W=[];B=[]
    def mod(a,b,t,c='#17191c'): 
        r=rect(a,b,c,'#8b8f94',3); return r+(T((a[0]+b[0])/2,(a[1]+b[1])/2+5,t,z=12.5,c='#fff') if t else '')
    o+=mod(RW(92,143),RW(66,163),'expander')+mod(RW(122,144),RW(94,161),'analog','#24509c')+mod(LW(66,143),LW(92,163),'expander')
    for x,t in((36.5,'right'),(0,'middle'),(-36.5,'left')): o+=mod(CE(x+9,155),CE(x-9,171),t)
    o+=mod(CE(-9,70),CE(-41,88),'I2C switch','#5d2350')+mod(CE(58,74),CE(26,88),'right display','#24509c')
    o+=mod(CE(57,30),CE(29,46),'OUT 1','#5b3a86')+mod(CE(24,30),CE(-4,46),'IN 2','#a3262a')+mod(CE(-8,30),CE(-36,46),'IN 1','#a3262a')
    # sockets
    def sock(a,b,t,dx=0,dy=0,an='middle',c='#fff'): return rect(a,b,'#ebe8df','#6d7175',2,1.2)+(T((a[0]+b[0])/2+dx,(a[1]+b[1])/2+dy,t,an,12.5,c=c) if t else '')
    o+=sock(RW(125,68),RW(122,88),'I2C1',16,4,'start')+sock(RW(64.5,58),RW(61.5,80),'I2C2',-10,30,'end')+sock(RW(123,96),RW(116,102),'BL1',14,5,'start')+sock(RW(83,118),RW(66,123),'J11',30,5,'start')+sock(RW(94,37),RW(79,45),'BUS IN',0,-13)+sock(RW(115,37),RW(100,45),'BUS OUT',0,-13)
    o+=sock(LW(59.5,68),LW(62.5,88),'I2C1',12,16,'start')+sock(LW(119.5,58),LW(122.5,80),'I2C2',-10,-8,'end')+sock(LW(60,96),LW(67,102),'BL1',14,14,'start')+sock(LW(102,118),LW(119,123),'J11',0,22)+sock(LW(77,118),LW(93,123),'SR',0,22)+sock(LW(90,37),LW(105,45),'BUS IN',0,-13)+sock(LW(69,37),LW(84,45),'BUS OUT',0,-13)
    o+=sock(DK(81,151),DK(72,160),'J1',-4,28)+sock(DK(68,212),DK(60,227),'BUS OUT',16,5,'start')+sock(DK(-3,159),DK(-11,175),'IN',16,5,'start')+sock(DK(-3,137),DK(-11,153),'OUT',16,5,'start')+sock(DK(-90,150),DK(-97,167),'USB',-14,5,'end')
    # cables: number, kind, points
    RED,GRY,BLU,GRN,PUR='#d3221c','#8b8f94','#3f7ff0','#24a855','#a15ff0'
    def cab(n,c,pts,badge,w=4.5):
        d=path(pts,14); W.append(f'<path d="{d}" fill="none" stroke="var(--bg)" stroke-width="{w+4}"/><path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'); x,y=badge; B.append(f'<circle cx="{x:g}" cy="{y:g}" r="12.5" fill="{c}" stroke="var(--bg)" stroke-width="2"/>'+T(x,y+5,str(n),z=13.5,b=1,c='#111' if c in(GRY,GRN) else '#fff'))
    p=lambda f,*q:[f(*a) for a in q]
    j=DK(76.5,155); cab(1,RED,[(j[0],DY(100)),j],(j[0],DY(116)),7)
    a=DK(64,219.6); b=DK(-6.8,167); cab(2,GRY,[a,(a[0],DY(233)),(X(209),DY(233)),(X(209),b[1]),b],(X(209),DY(212)),8)
    a=DK(-6.9,145.5); b=LW(97.8,41); cab(3,GRY,[a,(a[0],DY(119)),(X(326),DY(119)),(X(326),Z(210)),(X(326),Z(26)),(b[0],Z(26)),b],(X(326),Z(192)),8)
    a=LW(76.5,41); b=RW(86.5,41); cab(4,GRY,[a,(a[0],Z(12)),(b[0],Z(12)),b],(X(225),Z(12)),8)
    e=RW(107.5,41); f=(X(18),Z(48)); cab(20,GRY,[e,(e[0],Z(25)),(f[0],Z(25)),f],(f[0],Z(30)),8)
    # board A
    cab(6,BLU,[RW(80,143),RW(80,140),RW(136,140),RW(136,78),RW(123.5,78)],RW(136,112)); cab(7,BLU,[RW(116,144),RW(116,133),RW(47,133),RW(47,69),RW(63,69)],RW(47,84))
    S=lambda z:CE(49,z)
    cab(8,BLU,[S(122),(X(135),Z(122)),(X(135),Z(126)),RW(74.5,126),RW(74.5,121)],(X(140),Z(122))); cab(11,BLU,[S(114),(X(130),Z(114)),RW(56,114),RW(56,107),RW(119.5,107),RW(119.5,99)],(X(140),Z(114)))
    cab(9,BLU,[S(130),(X(130),Z(130)),(X(130),Z(153)),RW(66,153)],(X(130),Z(144))); cab(10,BLU,[S(138),(X(139),Z(138)),(X(139),Z(172)),RW(104,172),RW(104,161)],(X(139),Z(160)))
    # board B
    cab(12,GRN,[LW(68,143),LW(68,139),LW(47,139),LW(47,78),LW(61,78)],LW(47,108))
    cab(13,GRN,[CE(-30,171),CE(-30,195),LW(136,195),LW(136,121),LW(119,121)],LW(136,172)); cab(14,GRN,[CE(0,171),CE(0,188),LW(79,188),LW(79,163)],LW(79,176))
    cab(5,'#f07c12',[CE(-43,171),CE(-43,179),(X(318),Z(179)),(X(318),Z(33)),LW(72,33),LW(72,37)],(X(318),Z(170)))
    cab(15,GRN,[CE(51,184),CE(51,201),(X(312),Z(201)),(X(312),Z(99)),LW(60,99)],(X(312),Z(153)))
    cab(16,GRN,[CE(-41,79),(X(305),Z(79)),(X(305),Z(153)),LW(66,153)],(X(305),Z(118))); cab(17,GRN,[CE(42,74),CE(42,65),LW(140,65),LW(140,69),LW(122,69)],CE(-25,65))
    cab(18,GRN,[CE(-36,38),(X(299),Z(38)),(X(299),Z(134)),LW(85,134),LW(85,122)],(X(299),Z(52)))
    cab(19,PUR,[CE(43,155),CE(66,151),CE(66,52),CE(43,52),CE(43,46)],CE(66,88))
    u=DK(-97,158.4); W.append(f'<path d="M{u[0]} {u[1]}H{X(362)}" stroke="currentColor" stroke-width="4"/>'); B.append(T(X(366),u[1]+5,'USB to the PC','start',14))
    # tie points
    tie=lambda q:f'<g transform="translate({q[0]:g} {q[1]:g})"><rect x="-10" y="-4.5" width="20" height="9" rx="4.5" fill="#f2c500" stroke="#111" stroke-width="1.5"/></g>'
    ties=[RW(71,136.8),RW(101,136.8),LW(71,136.8),LW(101,136.8),LW(79,181.3),(f[0],Z(56)),DK(16,145),DK(16,178),DK(16,211),DK(-40,115),DK(-70,115),CE(54,126),CE(54,190)]
    o+=''.join(W)+''.join(tie(q) for q in ties)+''.join(B)
    o+=T(j[0]-22,DY(104)+0,'from the supply, below','end',13)+T(X(10),DY(120),'Yellow: zip-tie point','start',14)+tie((X(4),DY(120)-5))
    return f'<svg class="w" style="--mw:1010px" viewBox="0 0 1180 975" role="img" aria-label="The rig opened out flat: deck on top, right wall, panel backs and left wall below, with the 20 cables numbered as in the table.">{o}</svg>'
CABLES=[(1,'Supply cable','Power supply','Power board J1','Beside the supply'),(2,'Bus cable, power board to Bridge','Power board J_BUS_OUT','Bridge J_BUS_IN','Between the two boards'),(3,'Bus cable, Bridge to board B','Bridge J_BUS_OUT','Board B J_BUS_IN','Deck, in front of the Bridge'),(4,'Bus cable, board B to board A','Board B J_BUS_OUT','Board A J_BUS_IN','Near each plug'),(5,'Pair tagged 5V and GND','Gauges panel','Spliced into cable 4, at board B','Near the splice'),
(6,'A I2C1','Expander A','Board A J_I2C1','Expander’s own ties'),(7,'A I2C2','Analog module A','Board A J_I2C2','Module’s own ties'),(8,'Controls, 11 wires','Controls panel','Board A J11','Panel post, wall post'),(9,'Controls, 10 wires','Controls panel','Expander A','Panel post, wall post'),(10,'POT 2, 1 wire','Controls panel','Analog module A','Panel post, wall post'),(11,'Controls backlight, 2 wires','Controls panel','Board A J_BL1','Panel post, wall post'),
(12,'B I2C1','Expander B','Board B J_I2C1','Expander’s own ties'),(13,'Left gauge, PA0 to PA3','Gauges panel','Board B J11','Panel post, wall post'),(14,'Middle gauge, B0 to B3','Gauges panel','Expander B','Slot above expander B'),(15,'Gauges backlight, 2 wires','Gauges panel','Board B J_BL1','Panel post, wall post'),(16,'I2C switch cable, 4 wires','Displays panel','Expander B','Slot above expander B'),(17,'B I2C2','Right display','Board B J_I2C2','Displays panel, wall post'),(18,'B SR, 7 wires','ShiftBus panel','Board B J_SR','Wall post'),(19,'Braid, E to H','Right gauge','ShiftBus OUT 1','ShiftBus carrier'),(20,'Spare bus cable, for a second rack','Board A J_BUS_OUT','Out through the right wall','Two slots above the opening')]
