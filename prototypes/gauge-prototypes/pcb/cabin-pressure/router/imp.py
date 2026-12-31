import pcbnew as K,sys,math
brd,out,dst=sys.argv[1:4]; b=K.LoadBoard(brd); WD=[.2,.3,.5,1.0]; N=500
P=lambda x,y:K.VECTOR2I(round((150+x)*1e6),round((100-y)*1e6)); XY=lambda c:(-25+(c%N)*.1,-25+(c//N)*.1)
nt=0;vias=set()
for l in open(out):
    q=l.split()
    if q[0]=='V':
        n,c,d=int(q[1]),int(q[2]),float(q[3])
        if (n,c) in vias: continue
        vias.add((n,c)); v=K.PCB_VIA(b); v.SetPosition(P(*XY(c))); v.SetWidth(int(d*1e6)); v.SetDrill(int((.4 if d>.7 else .3)*1e6)); v.SetNetCode(n); b.Add(v)
    if q[0]!='P': continue
    n=int(q[1]); a=list(map(int,q[3:])); p=[a[i:i+3] for i in range(0,len(a),3)]
    seg=[(p[i],p[i+1],min(p[i][2],p[i+1][2])) for i in range(len(p)-1) if p[i][1]==p[i+1][1]]
    # drop short wide bits between narrower ones
    w=[s[2] for s in seg]
    for _ in range(6):
        i=0
        while i<len(w):
            j=i
            while j<len(w) and w[j]==w[i] and seg[j][0][1]==seg[i][0][1]: j+=1
            nb=[w[k] for k in(i-1,j) if 0<=k<len(w)]
            if nb and max(nb)<w[i] and (j-i)*.1<1.0: w[i:j]=[max(nb)]*(j-i)
            i=j
    i=0
    while i<len(seg):
        d=seg[i][1][0]-seg[i][0][0]; j=i
        while j<len(seg) and seg[j][1][0]-seg[j][0][0]==d and w[j]==w[i] and seg[j][0][1]==seg[i][0][1] and (j==i or seg[j][0][0]==seg[j-1][1][0]): j+=1
        t=K.PCB_TRACK(b); t.SetStart(P(*XY(seg[i][0][0]))); t.SetEnd(P(*XY(seg[j-1][1][0]))); t.SetWidth(int(WD[w[i]]*1e6)); t.SetLayer((K.F_Cu,K.B_Cu)[seg[i][0][1]]); t.SetNetCode(n); b.Add(t); nt+=1; i=j
g=b.FindNet('GND').GetNetCode()
for l in(K.F_Cu,K.B_Cu):
    z=K.ZONE(b); z.SetLayer(l); z.SetNetCode(g); o=z.Outline(); o.NewOutline()
    for k in range(72):
        x,y=24.4*math.cos(k*math.pi/36),24.4*math.sin(k*math.pi/36); x=max(-23.95,min(23.95,x)); o.Append(P(x,y))
    z.SetLocalClearance(int(ZC*1e6)) if (ZC:=.25) else 0; z.SetMinThickness(250000); z.SetThermalReliefGap(500000); z.SetThermalReliefSpokeWidth(500000); z.SetPadConnection(K.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(K.ISLAND_REMOVAL_MODE_ALWAYS); z.SetZoneName('GND'); b.Add(z)
b.BuildConnectivity(); K.ZONE_FILLER(b).Fill(b.Zones()); K.SaveBoard(dst,b); print('tracks',nt,'vias',len(vias))
