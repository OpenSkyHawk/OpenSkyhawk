# mesh -> tracer input, in the panel's own frame (x right, y up, z toward the pilot, 0 = panel's back)
import json,base64,array,struct,sys
src,out=sys.argv[1:3]; opt=sys.argv[3].split(',') if len(sys.argv)>3 else []; hide=[]
CFG=json.loads(sys.argv[4])
import math
j=json.load(open(src))
TURN='turning' in opt
mc=[b for b in j['bodies'] if b['id'].endswith('#cabin.rear')][0]['matrix']; mt=[b for b in j['bodies'] if b['id'].endswith('#turning.rear')][0]['matrix']
def lin(h):
    v=int(h[1:3],16)/255; return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
G=['drift','cabin','altimeter','drums']; P=['back','diffuser','face']
T=array.array('f'); A=array.array('i'); R=array.array('f'); names=[]; med=[]; cen={}
for b in j['bodies']:
    k=b['id'].split('#',1)[-1]; top=k.split('.')[0].split('[')[0]
    isT=top=='turning'
    if TURN and top=='cabin': continue
    if TURN and isT: k=k.replace('turning','cabin',1); top='cabin'
    if not(top in G or top in P or top=='panel_screws') or any(h and h in k for h in hide): continue
    if any(o.startswith('small') for o in opt) and (k in('drums.leds[4]','drums.leds[5]','drums.leds[6]','drums.leds[7]') or 'lamp_board' in k): continue
    if 'only3' in opt and top in G and top!='drums': continue
    if top in G and top!='cabin': continue
    g=G.index(top) if top in G else -1
    rot=None
    if k.startswith('cabin.leds['):
        i=k[11:-1]
        if i not in CFG: continue
        rot=math.radians(CFG[i])
    s=j['shapes'][b['shape']]; m=b['matrix']
    p=array.array('f',base64.b64decode(s['positions'])); I=array.array('I',base64.b64decode(s['indices']))
    def tr(v): 
        w=[m[0+i]*v[0]+m[4+i]*v[1]+m[8+i]*v[2]+m[12+i] for i in range(3)]
        if isT: return (w[0]-mt[12]+mc[12], w[1]-mt[13]+mc[14]-65, w[2]-mt[14])
        return (w[0],w[2]-65,-w[1])
    V=[tr(p[i:i+3]) for i in range(0,len(p),3)]
    if k=='cabin.deflector' and 'sidegap' in opt: rot=math.pi/2
    if rot is not None:
        cx,cy=mc[12],mc[14]-65; c_,s_=math.cos(rot),math.sin(rot)
        V=[(cx+(x-cx)*c_-(y-cy)*s_,cy+(x-cx)*s_+(y-cy)*c_,z) for x,y,z in V]
        if k.startswith('cabin.leds['):
            mx=(max(v[0] for v in V)+min(v[0] for v in V))/2-cx; my=(max(v[1] for v in V)+min(v[1] for v in V))/2-cy
            r_=math.hypot(mx,my); d_=json.loads(sys.argv[5]).get(i,18)-r_; print('LED',i,'angle %.1f r %.2f -> 18'%(math.degrees(math.atan2(my,mx)),r_)); V=[(x+mx/r_*d_,y+my/r_*d_,z) for x,y,z in V]
    if k.endswith('.rear') and g>=0: o=tr((0,0,0)); cen[g]=o
    mat=b.get('material') or ''
    M=0
    if 'Clear' in mat or 'clear' in mat.lower(): M=1
    elif mat=='White acrylic': M=2
    elif 'Two-ply' in mat: M=3
    elif 'White PETG' in mat: M=4
    zmax=max(v[2] for v in V); bid=len(names); names.append(k); med.append(M)
    bf=b.get('faces') 
    for fi,f in enumerate(s['faces']):
        col=f.get('color') or b['color']
        if isinstance(bf,list) and fi<len(bf) and isinstance(bf[fi],dict) and bf[fi].get('color'): col=bf[fi]['color']
        r=lin(col)
        if 'wboard' in opt and '.board' in k+'' or 'wboard' in opt and 'needle_board' in k:
            if col.lower()=='#2f6b4a': r=.8
        if 'wrear' in opt and k.endswith('.rear'): r=.8
        for t in range(f['first'],f['first']+f['count']):
            a,c,d=[V[i] for i in I[3*t:3*t+3]]
            u=[c[i]-a[i] for i in range(3)]; w=[d[i]-a[i] for i in range(3)]
            n=(u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]); L=sum(x*x for x in n)**.5
            if L<1e-12: continue
            fl=0
            if M in(3,4) and r<.1 and n[2]/L>.999 and a[2]>zmax-.05: fl=1       # black front skin
            if 'leds' in k and '#' not in k and col.lower()=='#ff3a26': fl=2                      # light window
            T.extend(a+c+d); A.extend((bid,g,fl)); R.append(max(.02,min(.92,r)) if fl!=2 else .5)
import math
sm=[o for o in opt if o.startswith('small')]
if sm:
    cx,cy,_=cen[3]; bid=len(names); names.append('drums.smallled'); med.append(0); N=24
    pts=[(14.7,-9.7),(-14.7,-9.7)]+([(14.7,-15.3),(-14.7,-15.3)] if sm[0]=='smallA' else [(12.4,-19.2),(-12.4,-19.2)])
    for px,py in pts:
        for i in range(N):
            q=lambda r,k,z:(cx+px+r*math.cos(2*math.pi*k/N),cy+py+r*math.sin(2*math.pi*k/N),z)
            zt,zb=0.4,-4.0; c0=(cx+px,cy+py,zt)
            T.extend(c0+q(1.5,i,zt)+q(1.5,i+1,zt)); A.extend((bid,3,2)); R.append(.4)
            for t in((q(1.5,i,zb),q(1.5,i+1,zb),q(1.5,i+1,zt)),(q(1.5,i,zb),q(1.5,i+1,zt),q(1.5,i,zt))): T.extend(t[0]+t[1]+t[2]); A.extend((bid,3,0)); R.append(.4)
with open(out,'wb') as f:
    f.write(struct.pack('iii',len(R),len(names),4)); f.write(array.array('i',med).tobytes())
    f.write(array.array('f',[c for g in range(4) for c in cen.get(g,(0,0,0))]).tobytes()); f.write(T.tobytes()); f.write(A.tobytes()); f.write(R.tobytes())
json.dump({'names':names,'med':med,'cen':cen},open(out+'.json','w'))
print(len(R),'tris',len(names),'bodies',{G[g]:[round(x,2) for x in c] for g,c in cen.items()},'skin',sum(1 for i in range(2,len(A),3) if A[i]==1),'led',sum(1 for i in range(2,len(A),3) if A[i]==2))
