import pcbnew as K, math, itertools, os
nm=lambda v:int(round(v*1e6)); CX,CY=150,100
P=lambda x,y:K.VECTOR2I(nm(CX+x),nm(CY-y))
b=K.LoadBoard('last.kicad_pcb'); F={f.GetReference():f for f in b.GetFootprints()}
keep=[f for r,f in F.items() if r.startswith('LED') or r in('U1','MOT1')]
def pins(rows,cols,x,y,vert=False):
    o=[]
    for r in range(rows):
        for c in range(cols):
            a,d=(c-(cols-1)/2)*2.54,(r-(rows-1)/2)*2.54
            o.append((x+(d if vert else a),y+(a if vert else d)))
    return o
def gap(ps):
    m=9;w=''
    for x,y in ps:
        for f in keep:
            for p in f.Pads():
                for L in(K.F_Cu,K.B_Cu):
                    if not p.IsOnLayer(L) and p.GetAttribute()!=K.PAD_ATTRIB_NPTH: continue
                    lo=0
                    for g in(3,2,1.5,1,.8,.6,.5,.4,.3,.25,.2,.1,0):
                        if p.GetEffectiveShape(L).Collide(P(x,y),nm(.85+g)): lo=g; 
                        else: break
                    else: g=-1
                    if g<m: m=g; w=f.GetReference()
    return m,w
edge=lambda ps:max(math.hypot(x,y) for x,y in ps)+.85
# motor outline behind the front board: circle fitted from the 3D model, plus the two ears
mot=lambda x,y: math.hypot(x,y-5.6)-14.9
for n,ps,h in(('bottom 2x5',(2,5),12.7),('bottom 2x4',(2,4),10.2)):
    for y in(-11.4,-11.8,-12.2,-12.6):
        q=pins(*ps,0,y); body=[(sx*h/2,y+sy*2.54) for sx in(-1,0,1) for sy in(-1,1)]
        print(n,'y',y,'pad gap',gap(q),'edge r',round(edge(q),1),'socket to motor',round(min(mot(*c) for c in body),2))
for c in(3,4):
    for y in(21.9,22.2,22.5):
        q=pins(1,c,0,y); print('top 1x%d'%c,y,'pad gap',gap(q),'edge r',round(edge(q),1),'socket to motor',round(min(mot(s*c*1.27,y-1.27) for s in(-1,0,1)),2))
