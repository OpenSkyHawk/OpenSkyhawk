import json,base64,array,math
j=json.load(open('<scratch>/sim/low5.json')); B={b['id'].split('#',1)[-1]:b for b in j['bodies']}; o=B['cabin.rear']['matrix'][12:15]
def tris(k):
    b=B[k]; s=j['shapes'][b['shape']]; m=b['matrix']; p=array.array('f',base64.b64decode(s['positions'])); I=array.array('I',base64.b64decode(s['indices']))
    V=[]
    for q in range(0,len(p),3):
        w=[m[i]*p[q]+m[4+i]*p[q+1]+m[8+i]*p[q+2]+m[12+i] for i in range(3)]; V.append((w[0]-o[0],w[2]-o[2],-(w[1]-o[1])))
    return [(V[I[t]],V[I[t+1]],V[I[t+2]]) for t in range(0,len(I),3)]
pins={'J1.%d'%(i+1):(-6.25+2.5*i,-20.5) for i in range(6)}|{'J2.%d'%(i+1):(-20.35,y) for i,y in enumerate(YS)} if (YS:=(-1.75,-4.25,-6.75)) else 0
def solid(T,x,y,z):   # ray cast along +x
    n=0
    for a,b,c in T:
        lo=min(a[1],b[1],c[1]);hi=max(a[1],b[1],c[1])
        if not lo<=y<hi: continue
        d=(b[1]-a[1])*(c[2]-a[2])-(b[2]-a[2])*(c[1]-a[1])
        if abs(d)<1e-12: continue
        u=((y-a[1])*(c[2]-a[2])-(z-a[2])*(c[1]-a[1]))/d; v=((b[1]-a[1])*(z-a[2])-(b[2]-a[2])*(y-a[1]))/d
        if u>=0 and v>=0 and u+v<=1 and a[0]+u*(b[0]-a[0])+v*(c[0]-a[0])>x: n+=1
    return n%2==1
for k in ('cabin.deflector','cabin.rear','cabin.front_ring','cabin.dial'):
    T=tris(k)
    for n,(x,y) in pins.items():
        res=[]
        for z in(-3.8,-3.3,-2.8,-2.3):
            best=9
            for R in(0,.3,.6,.85,1.1,1.5,2.0,2.5):
                if any(solid(T,x+R*math.cos(t*math.pi/12)+1e-4,y+R*math.sin(t*math.pi/12)+1e-4,z) for t in range(24)): best=R; break
            res.append(best)
        if min(res)<9: print(k,n,'gap from pin centre at 0.2/0.7/1.2/1.7 mm above the board:',res)
