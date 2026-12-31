import json,math
from PIL import Image,ImageDraw,ImageFont
S=11.5; W,H=1960,1560; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
ft=lambda n:ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',n); G='#1f4a35'; X=20.0
def T(x,y,t,n=22,c='black'): d.multiline_text((x,y),t,font=ft(n),fill=c,anchor='mm',align='center')
def board(cx,cy,t):
    p=[(cx+S*min(24.3,24.7*math.cos(i*math.pi/360)),cy-S*max(-24.3,24.7*math.sin(i*math.pi/360))) for i in range(720)]; d.polygon(p,fill=G); T(cx,cy-24.7*S-44,t,26)
def box(cx,cy,r,t,c,n=17,rot=0,tc='black'):
    x,y,w,h=r; a=math.radians(rot); q=[(u*w/2,v*h/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]
    d.polygon([(cx+S*(x+u*math.cos(a)-v*math.sin(a)),cy-S*(y+u*math.sin(a)+v*math.cos(a))) for u,v in q],fill=c,outline='white'); 
    if t: T(cx+S*x,cy-S*y,t,n,tc)
def holes(cx,cy,ps):
    for x,y in ps:
        for r,c in((.85,'#e6b84a'),(.45,'#222')): d.ellipse((cx+S*(x-r),cy-S*(y+r),cx+S*(x+r),cy-S*(y-r)),fill=c)
side=[(s*X,(i-2.5)*2.54) for s in(-1,1) for i in range(6)]; ext=[((i-2)*2.54,11.75) for i in range(5)]
yc=390; c=(330,980,1630)
board(c[0],yc,'1  Motor board (every gauge)')
for k,a in enumerate((60,120,-32,-148,0,180,-60,-120)): box(c[0],yc,((15.75 if a in(0,180) else 18)*math.cos(math.radians(a)),18*math.sin(math.radians(a))*(a not in(0,180)),5,5.4),'','#e88',rot=a)
box(c[0],yc,(0,6,4.5,6.5),'sensor','#ddd',15); d.ellipse((c[0]-26,yc-26,c[0]+26,yc+26),fill='white'); T(c[0],yc,'shaft',15); holes(c[0],yc,side)
T(c[0],yc-12*S,'LEDs and sensor,\nmotor behind',17,'white')
board(c[1],yc,'2  Second motor (altimeter only)'); d.ellipse((c[1]-S*14.9,yc-S*8.5,c[1]+S*14.9,yc+S*21.3),fill='#2f6b4a',outline='#aaa'); T(c[1],yc+S*3,'index motor\nbehind',20,'white'); holes(c[1],yc,side+ext); T(c[1],yc-S*15.6,'its own 5 wires',18,'white')
board(c[2],yc,'3  Main board (every gauge)')
N=dict(PLUG='9-pin XH plug',U2='shift\nregister',U3='shift\nregister',U4='motor\ndriver',U4B='2nd driver\n(altimeter)',U5='3.3 V\nregulator',C2='22 uF')
for k,q in json.load(open('rear5.json')).items():
    if k in('H_L','H_R','EXTRA'): continue
    box(c[2],yc,q,N.get(k,''),'#9bb8a8' if k=='U4B' or k.endswith('b') else '#f4f1e8' if k=='PLUG' else '#c9d6e8' if k in N else '#d9b38c',16)
holes(c[2],yc,side+ext)
T(W/2,yc+24.7*S+34,'All three drawn as seen from the dial. The parts on board 3 are on its back.',22)
def sv(x0,title,two):
    Z=lambda z:x0+z*20; Y=lambda y:1010-y*6.4
    def b(z0,z1,a,e,col,t='',tc='black',n=18):
        d.rectangle((Z(z0),Y(e),Z(z1),Y(a)),fill=col,outline='black'); 
        if t: T((Z(z0)+Z(z1))/2,(Y(a)+Y(e))/2,t,n,tc)
    T(Z(14 if two else 7),Y(24.7)-44,title,26); b(-1.6,0,-24.3,24.7,G); b(-3.2,-1.6,13,18,'#e88'); b(-3.2,-1.6,-18,-13,'#e88')
    b(.4,10,-9.3,20.5,'#ddd','motor'); g=0
    def join(z,g,ex):
        for s in(-1,1):
            u=s*20.6; b(z,z+8.5,u-1.3,u+1.3,'#333'); 
            if ex: b(z+8.5,z+17,u-1.3,u+1.3,'#777')
            else: b(z+9.5,z+g,u-1.3,u+1.3,'#777'); b(z+8.5,z+9.5,u-1.3,u+1.3,'#f0a030')
    if two:
        join(0,17.4,1); b(17.4,19,-24.3,24.7,G); b(19.4,29,-21.3,8.5,'#ddd','index\nmotor'); join(19,12,0); b(19,27.5,10.4,13,'#333'); b(28.5,31,10.4,13,'#777'); b(27.5,28.5,10.4,13,'#f0a030'); m=31
        T(Z(8.7),Y(-24.3)+24,'17.4 mm',20); T(Z(25),Y(-24.3)+24,'12 mm',20)
    else: join(0,12,0); m=12; T(Z(6),Y(-24.3)+24,'12 mm',20)
    b(m,m+1.6,-24.3,24.7,G); b(m+1.6,m+3.3,-4,8,'#c9d6e8'); b(m+1.6,m+8.6,-19,-13.2,'#f4f1e8','plug',n=16)
    T(Z(-.8),Y(-24.3)+54,'1',22); T(Z(m+.8),Y(-24.3)+54,'3',22)
    if two: T(Z(18.2),Y(-24.3)+54,'2',22)
sv(250,'Cabin pressure, from the side',0); sv(1000,'Altimeter, from the side',1)
T(W/2,1010+24.3*6.4+122,'The side rows are really left and right of the motor. They are drawn above and below it here only to show their height.',20)
T(W/2,1010+24.3*6.4+92,'Dark: standard sockets.  Orange: 1 mm printed spacer.  Grey: header base, or the extra stacking socket in the altimeter\'s wide gap.',20)
im.crop((0,0,W,1310)).save('stack3.png')
