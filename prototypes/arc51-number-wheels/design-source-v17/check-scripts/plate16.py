import zipfile,re,json,struct,math,os,sys
W="~/Desktop/Dev Projects/A-4 Test/work/arc51-number-wheels/"; V=W+'radio-files-v15/'
def load(f):
    z=zipfile.ZipFile(f); t=z.read('3D/3dmodel.model').decode(); cf=z.read('Metadata/model_settings.config').decode(); o=[]
    for m in re.finditer(r'<object id="(\d+)" name="([^"]+)"[^>]*>(.*?)</object>',t,re.S):
        v=[tuple(map(float,q)) for q in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',m[3])]
        tr=[tuple(map(int,q)) for q in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',m[3])]
        c=re.search(rf'<object id="{m[1]}">(.*?)<part',cf,re.S)[1]; p=dict(re.findall(r'key="([^"]+)" value="([^"]+)"',c)); p.pop('name')
        o.append((m[2],v,tr,p))
    return o
hd=load('exp16/hd.3mf'); H=hd[0]; D=hd[1]
R=[o for o in load('exp16/rails.3mf') ]
hs=load(V+'radio-print-housing-v15.3mf'); wc=load(V+'wire-cover.3mf')[0]; sb=load(V+'sensor-bar.3mf')[0]
bb=lambda v:([min(c) for c in zip(*v)],[max(c) for c in zip(*v)])
# where the hole is: bed-level corners 1.2 mm from the expected centre, both ways round
lo,hi=bb(H[1]); cx,cy=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2
best=[(sum(abs(math.hypot(p[0]-cx-s*7.4,p[1]-cy+s*2.4)-1.2)<.01 for p in H[1]),s) for s in(1,-1)]; n,s=max(best); assert n>20 and min(best)[0]==0,best
dl,dh=bb(D[1]); mv=(cx+s*7.4-(dl[0]+dh[0])/2,cy-s*2.4-(dl[1]+dh[1])/2)
Dv=[(p[0]+mv[0],p[1]+mv[1],p[2]) for p in D[1]]
print('hole found',best,'dot at',bb(Dv),'holder',lo,hi)
def rot(v): return [(-p[1],p[0],p[2]) for p in v]
def put(v,x,y,ref=None):
    l,_=bb(ref or v); return [(p[0]-l[0]+x,p[1]-l[1]+y,p[2]-l[2]) for p in v]
def stl(n,v,t):
    with open(f'exp16/stl/{n}.stl','wb') as f:
        f.write(b'\0'*80+struct.pack('<I',len(t)))
        for a,b,c in t: f.write(struct.pack('<12fH',0,0,0,*v[a],*v[b],*v[c],0))
items=[('Housing right half',put(hs[1][1],22,30),hs[1][2],hs[1][3],1,1),('Housing left half',put(hs[0][1],22,88.5),hs[0][2],hs[0][3],1,2),
 ('Wire cover',put(rot(wc[1]),175,30),wc[2],wc[3],1,3),('Light holder',put(H[1],22,148),H[2],H[3],1,4),('Decimal point',put(Dv,22,148,H[1]),D[2],H[3],2,4),
 ('Sensor bar',put(sb[1],97,148),sb[2],sb[3],1,5),('Light holder rail A',put(R[0][1],97,161),R[0][2],R[0][3],1,6),('Light holder rail B',put(R[1][1],97,173),R[1][2],R[1][3],1,7)]
def alone(): return [('Light holder',put(H[1],93,120),H[2],H[3],1,1),('Decimal point',put(Dv,93,120,H[1]),D[2],H[3],2,1),('Light holder rail A',put(R[0][1],97,106),R[0][2],R[0][3],1,2),('Light holder rail B',put(R[1][1],97,94),R[1][2],R[1][3],1,3)]
for tag,it in(('plate',items),('holder',alone())):
    B=[]
    ob=[];ap={}
    for n,v,t,p,f,g in it:
        q=dict(p); q['layer_height']='0.2'; l,h=bb(v); print(tag,n,[round(x,1) for x in l],[round(x,1) for x in h],q); fn=tag+'-'+n.replace(' ','_'); stl(fn,v,t)
        ob.append(dict(path=os.path.abspath(f'exp16/stl/{fn}.stl'),count=1,filaments=[f],assemble_index=[g],pos_x=[0],pos_y=[0],pos_z=[0],print_params=q)); ap[str(g)]=q
        if f==1: B.append((n,l,h))
    for i,(n,l,h) in enumerate(B):
        assert l[0]>=18 or l[1]>=28; assert min(l[:2])>=5 and max(h[:2])<=251
        for m,a,b in B[i+1:]: assert a[0]-h[0]>5.9 or l[0]-b[0]>5.9 or a[1]-h[1]>5.9 or l[1]-b[1]>5.9,(n,m)
    json.dump({"plates":[{"plate_name":tag,"need_arrange":False,"objects":ob,"assembled_params":[dict(assemble_index=int(k),print_params=v) for k,v in ap.items()],"plate_params":{}}]},open(f'exp16/{tag}.json','w'),indent=1)
# full presets from the bundled ones
G='/Applications/BambuStudio.app/Contents/Resources/profiles/BBL/'
def flat(k,n):
    d=json.load(open(G+k+'/'+n+'.json')); o={}
    if d.get('inherits'): o=flat(k,d['inherits'])
    for i in d.get('include',[]):
        x=flat(k,i); [x.pop(q,None) for q in('name','type','from','instantiation','setting_id')]; o.update(x)
    o.update(d); o.pop('include',None); return o
def sv(n,d,**k): d.update(k); d['from']='system'; json.dump(d,open('exp16/'+n,'w'),indent=1)
sv('m.json',flat('machine','Bambu Lab X1 Carbon 0.4 nozzle')); sv('p.json',flat('process','0.20mm Standard @BBL X1C'),enable_prime_tower='1',enable_support='0',brim_type='no_brim',wipe_tower_x=['185'],wipe_tower_y=['160'])
for n,c in(('f1','#161616'),('f2','#FFFFFF')): sv(n+'.json',flat('filament','Bambu PLA Basic @BBL X1C'),filament_colour=[c])
