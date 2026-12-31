import pcbnew as K,math,collections,re
COP=[('P1','Motor',0,(-25.25,-25.65)),('P2','Motor',1,(25.25,25.65)),('P3','Main',0,(-25.25,25.25)),('P4','Main',0,(25.65,-25.65))]
P=K.LoadBoard('Gauge_Boards_Panel.kicad_pcb')
def key(b,sfx,turn,c):
    C=collections.Counter()
    def t(p):
        x,y=p.x/1e6,p.y/1e6
        if sfx is None:
            x-=150;y-=100
            if turn:x,y=-x,-y
            x+=150+c[0]; y+=100-c[1]
        return round(x,3),round(y,3)
    nn=lambda i:i.GetNetname()+('_'+c2 if sfx is None and i.GetNetname() else '')
    for i in b.GetTracks():
        n=nn(i)
        if sfx and not n.endswith('_'+sfx): continue
        if i.GetClass()=='PCB_VIA': C[('via',n,t(i.GetPosition()),i.GetDrillValue(),i.GetWidth(K.F_Cu))]+=1
        else: C[('trk',n,i.GetLayer(),i.GetWidth(),tuple(sorted((t(i.GetStart()),t(i.GetEnd())))))]+=1
    for f in b.GetFootprints():
        if f.GetReference()=='BREAK1': continue
        for p in f.Pads():
            n=nn(p); q=t(p.GetPosition())
            if sfx and math.hypot(q[0]-150-c[0],q[1]-100+c[1])>25.0: continue
            C[('pad',f.GetReference(),p.GetNumber(),n,q,p.GetDrillSize().x,p.GetSize(K.F_Cu if p.IsOnLayer(K.F_Cu) else K.B_Cu).x,p.IsOnLayer(K.F_Paste),p.IsOnLayer(K.B_Paste))]+=1
    return C
for sfx,n,turn,c in COP:
    c2=sfx; a=key(K.LoadBoard('src_%s.kicad_pcb'%n),None,turn,c); b=key(P,sfx,turn,c)
    A=list(a.elements());Bq=list(b.elements());bad=0
    def flat(k): 
        o=[];n=[]
        def w(v):
            if isinstance(v,tuple): [w(z) for z in v]
            elif isinstance(v,float): n.append(v)
            else: o.append(v)
        w(k); return tuple(o),n
    D=collections.defaultdict(list)
    for k in Bq: o,v=flat(k); D[o].append(v)
    for k in A:
        o,v=flat(k); m=[w for w in D[o] if max(abs(x-y) for x,y in zip(v,w))<0.0021]
        if not m and k[0]=='trk': v=v[2:]+v[:2]; m=[w for w in D[o] if max(abs(x-y) for x,y in zip(v,w))<0.0021]
        if m: D[o].remove(m[0])
        else: bad+=1; print('   no match',k)
    print(sfx,n,'items',len(A),'unmatched',bad,'left over',sum(map(len,D.values())))
