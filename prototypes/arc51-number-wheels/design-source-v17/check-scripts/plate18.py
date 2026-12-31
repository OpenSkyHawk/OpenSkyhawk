# two-color drums: python3 plate18.py LAYER
import zipfile,re,json,struct,os,sys
LH=sys.argv[1]; os.makedirs('exp18/stl',exist_ok=True)
def load(f):
    t=zipfile.ZipFile(f).read('3D/3dmodel.model').decode(); o=[]
    for m in re.finditer(r'<object id="(\d+)"([^>]*)>(.*?)</object>',t,re.S):
        v=[tuple(map(float,q)) for q in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',m[3])]
        if v: o.append((v,[tuple(map(int,q)) for q in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',m[3])]))
    return o
bb=lambda v:([min(c) for c in zip(*v)],[max(c) for c in zip(*v)])
def stl(n,v,t):
    with open(n,'wb') as f:
        f.write(b'\0'*80+struct.pack('<I',len(t)))
        for a,b,c in t: f.write(struct.pack('<12fH',0,0,0,*v[a],*v[b],*v[c],0))
P={'wall_loops':'4','sparse_infill_density':'100%','layer_height':LH,'enable_support':'0','brim_type':'no_brim'}
POS={'drums':{'tens':(70,150),'khz':(130,150),'ones':(100,95)},'test':{'ones':(128,128)}}
NM={'tens':'Tens drum','ones':'Ones drum','khz':'kHz drum'}
for tag,pos in POS.items():
    ob=[];ap=[]
    for g,(q,(cx,cy)) in enumerate(pos.items(),1):
        O=load(f'exp18/{q}.3mf'); assert len(O)==2; O.sort(key=lambda o:-(bb(o[0])[1][2]-bb(o[0])[0][2]))
        l,h=bb(O[0][0]); d=(cx-(l[0]+h[0])/2,cy-(l[1]+h[1])/2,-l[2])
        for f,(v,t) in enumerate(O,1):
            v=[tuple(a+b for a,b in zip(p,d)) for p in v]; a,b=bb(v)
            if g and LH=='0.2': print(tag,q,'black' if f==1 else 'white',[round(x,2) for x in a],[round(x,2) for x in b])
            n=os.path.abspath(f"exp18/stl/{tag}-{NM[q].replace(' ','_')}{'_numbers' if f==2 else ''}.stl"); stl(n,v,t)
            ob.append(dict(path=n,count=1,filaments=[f],assemble_index=[g],pos_x=[0],pos_y=[0],pos_z=[0],print_params=P))
        ap.append(dict(assemble_index=g,print_params=P))
    json.dump({"plates":[{"plate_name":tag,"need_arrange":False,"objects":ob,"assembled_params":ap,"plate_params":{}}]},open(f'exp18/{tag}-{LH}.json','w'),indent=1)
G='/Applications/BambuStudio.app/Contents/Resources/profiles/BBL/'
def flat(k,n):
    d=json.load(open(G+k+'/'+n+'.json')); o={}
    if d.get('inherits'): o=flat(k,d['inherits'])
    for i in d.get('include',[]):
        x=flat(k,i); [x.pop(q,None) for q in('name','type','from','instantiation','setting_id')]; o.update(x)
    o.update(d); o.pop('include',None); return o
def sv(n,d,**k): d.update(k); d['from']='system'; json.dump(d,open('exp18/'+n,'w'),indent=1)
pn={'0.2':'0.20mm Standard','0.12':'0.12mm High Quality'}[LH]
have=[f[:-5] for f in os.listdir(G+'process')]
for pr,mn in(('X1C','Bambu Lab X1 Carbon 0.4 nozzle'),('H2C','Bambu Lab H2C 0.4 nozzle')):
    c=[x for x in have if x.startswith(pn.split()[0]) and x.endswith('@BBL '+pr)]; print(pr,c)
    use=[x for x in c if 'Standard' in x or 'High Quality' in x][0]
    sv(f'm-{pr}.json',flat('machine',mn)); sv(f'p-{pr}-{LH}.json',flat('process',use),enable_prime_tower='1',enable_support='0',brim_type='no_brim',wipe_tower_x=['185'],wipe_tower_y=['80'])
    for n,col in(('f1','#161616'),('f2','#FFFFFF')): sv(f'{n}-{pr}.json',flat('filament','Bambu PLA Basic @BBL '+pr),filament_colour=[col])
