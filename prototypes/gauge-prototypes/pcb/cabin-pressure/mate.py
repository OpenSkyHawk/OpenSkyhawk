import pcbnew as K,math,json
D='~/Desktop/Dev Projects/A-4 Test/PCB/Center_Console/Instrument_Panel/'
m=K.LoadBoard(D+'Gauge_Motor_Board/Gauge_Motor_Board.kicad_pcb'); r=K.LoadBoard(D+'Gauge_Main_Board/Gauge_Main_Board.kicad_pcb')
def pads(b,ref): return {p.GetNumber():(p.GetPosition().x/1e6-150,100-p.GetPosition().y/1e6,p.GetNetname()) for p in b.FindFootprintByReference(ref).Pads()}
ok=0
for a,c in(('J1','J2'),('J2','J3')):
    A,C=pads(m,a),pads(r,c)
    for n in A:
        same=math.dist(A[n][:2],C[n][:2])<1e-3 and (A[n][2]==C[n][2] or 'unconnected' in A[n][2]); ok+=same
        if not same or 'unconn' in A[n][2]: print(a,n,A[n],C[n])
print('mating pins that line up with the same signal:',ok,'of 12')
# holes the 3D model needs
want=[(0,0,4.6),(8.48,-2.49,3),(-8.48,-2.49,3),(0,16.75,3),(13.5,6,1.8),(-13.5,6,1.8),(11.4,2.19,.8),(11.4,9.81,.8),(-11.4,2.19,.8),(-11.4,9.81,.8)]
h=[(p.GetPosition().x/1e6-150,100-p.GetPosition().y/1e6,p.GetDrillSize().x/1e6) for f in m.GetFootprints() for p in f.Pads() if p.GetDrillSize().x]
print('motor holes matching the 3D model:',sum(any(math.dist(w[:2],q[:2])<.05 and abs(w[2]-q[2])<.15 for q in h) for w in want),'of',len(want))
for n,b in(('motor',m),('rear',r)):
    o=[]
    for f in b.GetFootprints():
        for l in(K.F_CrtYd,K.B_CrtYd):
            c=f.GetCourtyard(l)
            for a in range(c.OutlineCount()):
                R=max(math.hypot(c.Outline(a).CPoint(i).x/1e6-150,100-c.Outline(a).CPoint(i).y/1e6) for i in range(c.Outline(a).PointCount()))
                if R>22.75: o.append((f.GetReference(),round(R,1)))
    print(n,'outlines past radius 22.7:',o)
