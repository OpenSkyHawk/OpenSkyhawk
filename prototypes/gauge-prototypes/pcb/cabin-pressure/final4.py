import pickle,math,json,itertools
M=pickle.load(open('alt.pkl','rb')); G=.25
near=lambda S,x0,x1,y0,y1: min((math.hypot(max(0,x0-a*G,a*G-x1),max(0,y0-b*G,b*G-y1)) for a,b in S),default=99)
hard=('needle_motor','index_motor','spacers[0]','spacers[1]','index_disc','zero_sensors[0]','zero_sensors[1]','index_drive','can_screws[0]','can_screws[1]')
for X in(21.5,21.75,22.0):
    print('X',X,'body corner r %.2f'%math.hypot(X+1.27,7.62),'pad r %.2f'%(math.hypot(X,6.35)+.85),'flat margin %.2f'%(24.3-X-1.27))
    for sg in(1,-1):   # -1 = whole stack turned, front board upright
        w=[]
        for (z,k),S0 in M.items():
            if z=='front' or k not in hard: continue
            S={(a*sg,b*sg) for a,b in S0}
            d=min(near(S,s*X-1.27,s*X+1.27,-7.62,7.62) for s in(1,-1)); w.append((round(d,2),z,k))
        print('   turned' if sg<0 else '   as drawn',min(w))
S={(-a,-b) for (z,k),s in M.items() if z=='joint2' and k in hard for a,b in s}
for y in(10,10.5,11,12): print('extra 1x5 at y',y,'gap %.2f'%near(S,-6.35,6.35,y-1.27,y+1.27))
# LED pads (both 2.4+-1.0 along, 1.7+-.55 across) to header pads, front side, upright board
def ledgap(a,X,r=18):
    t=math.radians(a); g=9
    for s in(1,-1):
        for i in range(6):
            x,y=s*X,(i-2.5)*2.54; u=x*math.cos(t)+y*math.sin(t)-r; v=-x*math.sin(t)+y*math.cos(t)
            g=min(g,math.hypot(max(0,abs(u)-2.5),max(0,abs(v)-3.4))-.85)
    return g
for X in(21.5,21.75,22): print('LED gap',X,{a:round(ledgap(a,X),2) for a in(60,8,-28,-60,120,172,-150,-120)})
# main board, seen in dial frame, parts on the back
R=24.7; X=22.0
P=dict(H_L=(-X,0,2.8,15.5),H_R=(X,0,2.8,15.5),PLUG=(0,-17.55,25.4,6.4),EXTRA=(0,11,13,3),U3=(-13.0,-5.8,7.5,10.5),U2=(-4.6,-6.6,7.5,10.5),U5=(12.6,-9.0,9.3,7.2),U4=(8,2.4,7.8,5.6),U4B=(-9,4.4,7.8,5.6),C2=(0,18.6,6.4,4.8))
P['U3']=(-13.4,-6.2,7.5,10.5) if 0 else (-13.2,-5.6,7.5,10.5)
ins=lambda r:all(math.hypot(r[0]+a*r[2]/2,r[1]+b*r[3]/2)<=R-.1 for a in(-1,1) for b in(-1,1))
hit=lambda a,b:abs(a[0]-b[0])<(a[2]+b[2])/2 and abs(a[1]-b[1])<(a[3]+b[3])/2
gd=lambda a,b:math.hypot(max(0,abs(a[0]-b[0])-(a[2]+b[2])/2),max(0,abs(a[1]-b[1])-(a[3]+b[3])/2))
for a,b in itertools.combinations(P,2):
    if hit(P[a],P[b]): print('OVERLAP',a,b)
for n,r in P.items():
    if not ins(r): print('OUT',n)
for n,c in [('C3','U2'),('C4','U3'),('R6','U3'),('C1','U5')]+[(c+s,u) for u,s in(('U4',''),('U4B','b')) for c in('C5','C6','C7','C8')]+[('R3','U4')]:
    best=None
    for i in range(-92,93):
        for j in range(-92,93):
            for q in((3.4,2),(2,3.4)):
                r=(i*.25,j*.25,*q); d=gd(r,P[c])
                if d>4 or not ins(r) or any(hit(r,z) for z in P.values()): continue
                s=d+.02*math.hypot(r[0]-P[c][0],r[1]-P[c][1])
                if best is None or s<best[0]: best=(s,r,d)
    if best: P[n]=best[1]; 
    else: print('NO ROOM',n)
print('placed',len(P),'area %.0f%%'%(100*sum(r[2]*r[3] for r in P.values())/(math.pi*R*R))); json.dump(P,open('rear4.json','w'))
