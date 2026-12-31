import json,math
from PIL import Image,ImageDraw,ImageFont
S=17; W,H=1960,1600; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
ft=lambda n:ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',n)
G='#1f4a35'
def board(cx,cy,title):
    p=[]
    for i in range(720):
        a=i*math.pi/360; p.append((cx-S*min(24.3,24.7*math.cos(a)),cy-S*max(-24.3,24.7*math.sin(a))))
    d.polygon(p,fill=G); d.text((cx,cy-24.7*S-36),title,font=ft(30),fill='black',anchor='mm')
def box(cx,cy,r,t,c,tc='black',n=19):
    x,y,w,h=r; d.rectangle((cx-S*(x+w/2),cy-S*(y+h/2),cx-S*(x-w/2),cy-S*(y-h/2)),fill=c,outline='white',width=2)
    if t: d.multiline_text((cx-S*x,cy-S*y),t,font=ft(n),fill=tc,anchor='mm',align='center')
def holes(cx,cy,ps):
    for x,y in ps: d.ellipse((cx-S*(x+.8),cy-S*(y+.8),cx-S*(x-.8),cy-S*(y-.8)),fill='#e6b84a'); d.ellipse((cx-S*(x+.45),cy-S*(y+.45),cx-S*(x-.45),cy-S*(y-.45)),fill='#222')
A=[(c*2.54-5.08,-12.2+s*1.27) for c in range(5) for s in(-1,1)]; B=[(c*2.54-3.81,22.2) for c in range(4)]
x1,x2,yc=490,1470,510
board(x1,yc,'Front board, from behind')
d.ellipse((x1-S*14.9,yc-S*20.5,x1+S*14.9,yc+S*9.3),fill='#ddd'); d.text((x1,yc-S*5.6),'motor\n(LEDs and sensor are\non the other side)',font=ft(24),fill='black',anchor='mm',align='center')
box(x1,yc,(0,-12.2,12.7,5.08),'','#333'); holes(x1,yc,A); box(x1,yc,(0,22.2,10.2,2.54),'','#333'); holes(x1,yc,B)
for x,y in((-18,-11),(-18,-13),(18,-11),(18,-13)): box(x1,yc,(x,y,3.4,1.8),'R','#d9d2c2',n=17)
board(x2,yc,'Rear board, from behind')
r=json.load(open('rear.json')); N=dict(PLUG='9-pin XH plug',U2_595='shift\nregister\n(motor)',U3_165='shift\nregister\n(sensor)',U2B_spare='spare:\n2nd motor',U4_DRV='motor driver',U4B_spare='spare:\n2nd driver',U5_REG='3.3 V regulator',C2='22 uF')
for k,q in r.items():
    if k.startswith('HDR'): continue
    sp='spare' in k or (k[-1]=='b'); box(x2,yc,q,N.get(k,''),'#f4f1e8' if k=='PLUG' else '#9bb8a8' if sp else '#c9d6e8' if k in N else '#d9b38c')
holes(x2,yc,A); holes(x2,yc,B)
# side view
y0=1130; X=lambda z:520+z*36; d.text((W/2,y0-60),'Side view (dial on the left)',font=ft(30),fill='black',anchor='mm')
Y=lambda y:y0+190-y*7
def sb(z0,z1,ya,yb,c,t='',tc='black'):
    d.rectangle((X(z0),Y(yb),X(z1),Y(ya)),fill=c,outline='black'); 
    if t: d.text(((X(z0)+X(z1))/2,(Y(ya)+Y(yb))/2),t,font=ft(22),fill=tc,anchor='mm')
sb(-1.6,0,-24.3,24.7,G); sb(12.6-1.6,12.6,-24.3,24.7,G); sb(0,9.6,-9.3,20.5,'#ddd','motor, 9.6 mm')
for a,b in((-14.7,-9.7),(20.9,23.5)): sb(0,8.5,a,b,'#333','socket','white'); sb(8.5,11,a,b,'#666')
sb(-3.2,-1.6,14,19,'#e88','LED'); sb(-3.2,-1.6,-18,-13,'#e88','LED'); sb(12.6,14.3,-2,8,'#c9d6e8'); sb(12.6,19.6,-20.6,-15,'#f4f1e8','plug')
yy=Y(-24.3)+34; d.line((X(0),yy,X(11),yy),fill='black',width=3); d.text((X(5.5),yy+22),'11 mm between boards, 1.4 mm clear behind the motor',font=ft(22),fill='black',anchor='mm')
im.crop((0,0,W,int(yy+50))).save('stack.png')
