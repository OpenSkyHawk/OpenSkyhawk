# the drum's outer skin from g-code, unrolled: white and black as extruded, red where nothing is laid
import re,math,sys
from PIL import Image
f,out,cx,cy,H=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:6])
S=20; N=int(2*math.pi*22.5*S); im=Image.new('RGB',(N,int(H*S)+1),(200,60,60)); px=im.load()
xy=[0,0];z=0;lh=.2;col=0;w=.42;typ='';ch=0
for l in open(f):
    l=l.strip()
    m=re.match(r'^T([01])( H-?\d+)?$',l)
    if m: ch+=int(m[1])!=col; col=int(m[1])
    if l.startswith('; Z_HEIGHT:'): z=float(l.split(':')[1])
    elif l.startswith('; LAYER_HEIGHT:'): lh=float(l.split(':')[1])
    elif l.startswith('; FEATURE:'): typ=l[11:]
    elif l.startswith('; LINE_WIDTH:'): w=float(l.split(':')[1])
    elif l[:3] in('G1 ','G2 ','G3 ','G0 '):
        d=dict((a,float(b)) for a,b in re.findall(r'([XYEIJ])(-?\d*\.?\d+)',l.split(';')[0])); p=[d.get('X',xy[0]),d.get('Y',xy[1])]
        if d.get('E',0)>0 and p!=xy and 'tower' not in typ.lower():
            if l[1]=='1':
                n=max(2,int(math.dist(p,xy)/.03)); P=[(xy[0]+(p[0]-xy[0])*i/n,xy[1]+(p[1]-xy[1])*i/n) for i in range(n+1)]
            else:
                c=(xy[0]+d.get('I',0),xy[1]+d.get('J',0)); r=math.dist(c,xy); a=math.atan2(xy[1]-c[1],xy[0]-c[0]); b=math.atan2(p[1]-c[1],p[0]-c[0])
                if l[1]=='3' and b<=a: b+=2*math.pi
                if l[1]=='2' and b>=a: b-=2*math.pi
                n=max(2,int(abs(b-a)*r/.03)); P=[(c[0]+r*math.cos(a+(b-a)*i/n),c[1]+r*math.sin(a+(b-a)*i/n)) for i in range(n+1)]
            for x,y in P:
                r=math.hypot(x-cx,y-cy)
                if 22.05<r<22.6:
                    A=int((math.atan2(y-cy,x-cx)%(2*math.pi))*22.5*S)
                    for k in range(-int(w*S/2)+1,int(w*S/2)):
                        for q in range(int((z-lh)*S+.5),int(z*S+.5)):
                            if 0<=q<=int(H*S): px[(A+k)%N,int(H*S)-q]=(245,245,245) if col else (30,30,30)
        xy=p
im.save(out); print(out,im.size,'filament changes',ch)
