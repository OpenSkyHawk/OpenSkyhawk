# rear board, seen from behind (x mirrored for drawing only). Rectangles = courtyards, mm
import math,itertools
R=24.7
def inside(r):
    x,y,w,h=r; return all(math.hypot(x+sx*w/2,y+sy*h/2)<=R-.3 for sx in(-1,1) for sy in(-1,1)) and x+w/2<=24 and y-h/2>=-24
parts=dict(
 PLUG=(0,-17.8,25.4,6.4), HDR_A=(0,-12.2,12.7,4.4), HDR_B=(0,22.2,8.2,2.9),
 U2_595=(-14.6,2.6,7.5,10.5), U3_165=(-6.6,2.6,7.5,10.5), U2B_spare=(1.4,2.6,7.5,10.5), U4_DRV=(14.0,-4.2,7.8,5.6), U4B_spare=(14.0,7.0,7.8,5.6),
 U5_REG=(-11.4,-7.2,9.3,7.2), C2=(-8.6,13.6,6.4,4.8))
# passives 3.4x2.0 / 2.0x3.4 placed greedily near their chip
want=[('C3','U2_595'),('C4','U3_165'),('R6','U3_165'),('C5','U4_DRV'),('C6','U4_DRV'),('C7','U4_DRV'),('C8','U4_DRV'),('R3','U4_DRV'),('C1','U5_REG'),('C3b','U2B_spare'),
 ('C5b','U4B_spare'),('C6b','U4B_spare'),('C7b','U4B_spare'),('C8b','U4B_spare'),('R3b','U4B_spare')]
hit=lambda a,b:abs(a[0]-b[0])<(a[2]+b[2])/2 and abs(a[1]-b[1])<(a[3]+b[3])/2
def gapd(a,b): return math.hypot(max(0,abs(a[0]-b[0])-(a[2]+b[2])/2),max(0,abs(a[1]-b[1])-(a[3]+b[3])/2))
for a,b in itertools.combinations(parts,2):
    if hit(parts[a],parts[b]): print('OVERLAP',a,b)
for n,r in parts.items():
    if not inside(r): print('OUTSIDE',n,r)
for n,c in want:
    best=None
    for i in range(-92,93):
        for j in range(-92,93):
            for w,h in((3.4,2),(2,3.4)):
                r=(i*.25,j*.25,w,h); d=gapd(r,parts[c])
                if d>6 or (best and d+.02*math.hypot(r[0]-parts[c][0],r[1]-parts[c][1])>=best[0]) or not inside(r) or any(hit(r,q) for q in parts.values()): continue
                best=(d+.02*math.hypot(r[0]-parts[c][0],r[1]-parts[c][1]),r)
    if best: parts[n]=best[1]; print(n,'next to',c,'gap %.1f'%gapd(best[1],parts[c]))
    else: print('NO ROOM',n)
used=sum(w*h for _,_,w,h in parts.values()); print('used area %d of %d mm2'%(used,math.pi*R*R))
import json; json.dump(parts,open('rear.json','w'))
