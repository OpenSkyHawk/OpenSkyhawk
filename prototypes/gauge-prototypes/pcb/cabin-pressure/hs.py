import pickle,math
M=pickle.load(open('alt.pkl','rb')); G=.25
soft=('ring','can','rear','deflector')
hard={}
for (z,k),s in M.items():
    if z!='front' and k not in soft: hard.setdefault(k,set()).update(s)
H=set().union(*hard.values())
# cabin (not turned): its own motor is the needle motor turned half a turn
H|={(-a,-b) for a,b in hard['needle_motor']}
print('motor radius check',max(math.hypot(a*G,b*G+5.6) for a,b in hard['needle_motor']))
def boxhit(x0,x1,y0,y1,c=.3):
    for a in range(math.floor((x0-c)/G),math.ceil((x1+c)/G)+1):
        for b in range(math.floor((y0-c)/G),math.ceil((y1+c)/G)+1):
            if (a,b) in H: return True
    return False
def pins(cx,cy,nx,ny): return [(cx+(i-(nx-1)/2)*2.54,cy+(k-(ny-1)/2)*2.54) for i in range(nx) for k in range(ny)]
def led_ok(ps,ang,r=18.0):   # LED with pads 5.0 radial x 6.2 round the ring; .3 to the pads
    a=math.radians(ang)
    for s in(1,-1):   # also for the turned board
        for x,y in ps:
            x,y=x*s,y*s; u=x*math.cos(a)+y*math.sin(a)-r; v=-x*math.sin(a)+y*math.cos(a)
            if math.hypot(max(0,abs(u)-2.6),max(0,abs(v)-3.2))<.85+.3: return False
    return True
res=[]
for nx,ny in((1,8),(1,7),(1,6),(2,4),(2,5),(8,1),(7,1),(6,1),(5,1),(4,1),(8,2),(6,2),(5,2),(4,2)):
    good=[]
    for i in range(0,97):
        for k in range(-97,98):
            x,y=i*.25,k*.25
            if nx>=ny and (x!=0 or y<0): continue
            hw,hh=nx*1.27,ny*1.27; ps=pins(x,y,nx,ny)
            if max(math.hypot(*p) for p in ps)+.85>24.2 or max(abs(p[0]) for p in ps)+.85>23.9 or max(abs(p[1]) for p in ps)+.85>23.9: continue
            if math.hypot(abs(x)+hw,abs(y)+hh)>24.7: continue
            if boxhit(x-hw,x+hw,y-hh,y+hh) or boxhit(-x-hw,-x+hw,-y-hh,-y+hh): continue
            free=[a for a in range(-180,180,2) if led_ok(ps,a)]
            good.append((x,y,round(math.hypot(abs(x)+hw,abs(y)+hh),1),free))
    print('%dx%d'%(nx,ny),len(good),'places'); 
    if good:
        good.sort(key=lambda g:(-len(g[3]),abs(g[1]))); 
        for g in good[:2]:
            bl=[a for a in range(-90,91,2) if a not in g[3]]
            print('   ',g[:3],'LED angles blocked (right half)',(min(bl),max(bl)) if bl else None)
