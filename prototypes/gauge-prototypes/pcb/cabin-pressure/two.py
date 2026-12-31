import math
s=open('final4.py').read(); i=s.index('for X in(21.5'); exec(s[:i])
body=[near]
for X in(19.9,20.0,20.05,20.1):
    w=99
    for sg in(1,-1):
        for (z,k),S0 in M.items():
            if z=='front' or k not in hard: continue
            S={(a*sg,b*sg) for a,b in S0}; w=min(w,min((near(S,q*X-1.27,q*X+1.27,-7.62,7.62),k) for q in(1,-1))[0])
    print('X',X,'edge room: body %.2f pad %.2f flat %.2f'%(24.7-math.hypot(X+1.27,7.62),24.7-math.hypot(X,6.35)-.85,24.3-X-1.27),'nearest part %.2f'%w)
S={(-a,-b) for (z,k),q in M.items() if z=='joint2' and k in hard for a,b in q}
for y in(11.5,11.6,11.75,12): print('extra row y',y,'%.2f'%near(S,-6.35,6.35,y-1.27,y+1.27))
X=20.0
holes=[(0,0,2.3),(8.48,-2.49,1.5),(0,16.75,1.5),(0,-12,2.7),(11.4,2.19,.8),(11.4,9.81,.8),(13.5,6,.9)]+[(X,(i-2.5)*2.54,.85) for i in range(6)]
def g(a,r):
    t=math.radians(a); m=9
    for x,y,h in holes:
        u=x*math.cos(t)+y*math.sin(t)-r; v=-x*math.sin(t)+y*math.cos(t); m=min(m,math.hypot(max(0,abs(u)-2.5),max(0,abs(v)-3.4))-h)
    return m
b=sorted(((g(a,r/20),a,r/20) for a in range(-12,14) for r in range(290,360)),reverse=True)[:4]; print('side LED best',b)
print('others at r18',{a:round(g(a,18),2) for a in(60,-28,-30,-32,-60)},'r17',{a:round(g(a,17),2) for a in(-28,-30,-32)})
print('side LED at',{(a,r):round(g(a,r),2) for a in(-4,0,3) for r in(15.5,15.75,16,16.25)})
def corners(a,r):
    t=math.radians(a); return [((r+u)*math.cos(t)-v*math.sin(t),(r+u)*math.sin(t)+v*math.cos(t)) for u in(-2.5,2.5) for v in(-3.4,3.4)]
def sep(A,B):   # separating axis gap
    best=-9
    for a,_ in(A,B):
        for t in(math.radians(a),math.radians(a)+math.pi/2):
            p=[x*math.cos(t)+y*math.sin(t) for x,y in corners(*A)]; q=[x*math.cos(t)+y*math.sin(t) for x,y in corners(*B)]; best=max(best,min(q)-max(p),min(p)-max(q))
    return best
L=[(60,18),(0,15.75),(-32,18),(-60,18)]
print('LED to LED',[round(sep(L[i],L[i+1]),2) for i in range(3)])
# main board, 2 mm inside the edge for the plug and header bodies
t=s[s.index('R=24.7; X='):]
t=t.replace("X=22.0","X=20.0").replace("(-X,0,2.8,15.5)","(-X,0,2.6,15.3)").replace("(X,0,2.8,15.5)","(X,0,2.6,15.3)").replace("PLUG=(0,-17.55,25.4,6.4)","PLUG=(0,-16.05,24.9,5.8)").replace("EXTRA=(0,11,13,3)","EXTRA=(0,11.75,13,3)").replace("P['U3']=(-13.4,-6.2,7.5,10.5) if 0 else (-13.2,-5.6,7.5,10.5)","P.update(U3=(-13.4,-6.3,7.5,10.5),U2=(-5.2,-6.8,7.5,10.5),U5=(8.5,-8.6,9.3,7.2),U4=(8.5,3.6,7.8,5.6),U4B=(-9,4.6,7.8,5.6))").replace("rear4","rear5")
P=None; exec(t)
for n in('PLUG','H_L'): r=P[n]; print(n,'edge room %.2f'%(R-math.hypot(abs(r[0])+r[2]/2,abs(r[1])+r[3]/2)))
