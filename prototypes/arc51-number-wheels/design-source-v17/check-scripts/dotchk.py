import re,math
# 0.1 mm raster of the patch area, from g-code (y offset 2 mm)
zc=0;tool='0';P=(0,0);G={}
for l in open('exp16/re-plate/plate_1.gcode'):
    l=l.strip()+'\n'
    if l.startswith('; Z_HEIGHT'): zc=float(l.split(':')[1]); 
    if zc>1.2: break
    if re.match(r'T\d+$',l.strip()) and int(l[1:])<16: tool=l.strip()[1:]
    m=re.match(r'G([0123]) ',l)
    if not m: continue
    d={a:float(b) for a,b in re.findall(r'([XYEIJ])(-?\d*\.?\d+)',l)}
    Q=(d.get('X',P[0]),d.get('Y',P[1]))
    if d.get('E',0)>0 and Q!=P:
        if m[1] in '23':
            c=(P[0]+d.get('I',0),P[1]+d.get('J',0)); r=math.dist(P,c); a=math.atan2(P[1]-c[1],P[0]-c[0]); b=math.atan2(Q[1]-c[1],Q[0]-c[0])
            if m[1]=='3':
                while b<=a: b+=2*math.pi
            else:
                while b>=a: b-=2*math.pi
            k=max(2,int(abs(b-a)*r/.05)); pts=[(c[0]+r*math.cos(a+(b-a)*i/k),c[1]+r*math.sin(a+(b-a)*i/k)) for i in range(k+1)]
        else:
            k=max(1,int(math.dist(P,Q)/.05)); pts=[(P[0]+(Q[0]-P[0])*i/k,P[1]+(Q[1]-P[1])*i/k) for i in range(k+1)]
        for x,y in pts:
            y+=2
            if 60.5<x<67 and 161<y<171: G.setdefault(round(zc,2),{}).setdefault((int((x-60.5)/.2),int((y-161)/.2)),set()).add(tool)
    P=Q
for z in sorted(G):
    if z>1: break
    print('z',z)
    for j in range(49,-1,-2): print(''.join('.' if not (g:=G[z].get((i,j),set())|G[z].get((i,j-1),set())) else 'X' if len(g)>1 else 'W' if '1' in g else '#' for i in range(33)))
