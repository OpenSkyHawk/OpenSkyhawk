import struct,json,os
def rd(n):
    d=open(f'exp17/{n}.stl','rb').read(); c=struct.unpack('<I',d[80:84])[0]; return [struct.unpack('<12f',d[84+50*i:132+50*i])[3:] for i in range(c)]
def bb(T):
    P=[t[j:j+3] for t in T for j in(0,3,6)]; return [min(c) for c in zip(*P)],[max(c) for c in zip(*P)]
S=dict(wall_loops='4',sparse_infill_density='25%',layer_height='0.2',enable_support='0',brim_type='no_brim'); PO=dict(S,wall_loops='5',sparse_infill_density='100%',brim_type='outer_only',brim_width='3')
I=[('Grip end','grip',54,62,S),('First spacer','base',105,62,S),('Wide spacer','wide_spacer',156,62,S),('Narrow spacer','narrow_spacer',54,113,S),('End cap','cap',105,113,S),('Post','post',89,167,PO)]
ob=[];ap=[];B=[]
for g,(n,f,x,y,q) in enumerate(I,1):
    T=rd(f); l,_=bb(T); T=[tuple(v-l[i%3]+(x,y,0)[i%3] for i,v in enumerate(t)) for t in T]; l,h=bb(T); print(n,[round(a,1) for a in l],[round(a,1) for a in h]); B.append((n,l,h))
    fn=os.path.abspath(f'exp17/stl/plate-{f}.stl')
    with open(fn,'wb') as o:
        o.write(b'\0'*80+struct.pack('<I',len(T)))
        for t in T: o.write(struct.pack('<12fH',0,0,0,*t,0))
    ob.append(dict(path=fn,count=1,filaments=[1],assemble_index=[g],pos_x=[0],pos_y=[0],pos_z=[0],print_params=q)); ap.append(dict(assemble_index=g,print_params=q))
for i,(n,l,h) in enumerate(B):
    assert min(l[:2])>=28 and max(h[:2])<=251
    for m,a,b in B[i+1:]: assert a[0]-h[0]>5.9 or l[0]-b[0]>5.9 or a[1]-h[1]>5.9 or l[1]-b[1]>5.9,(n,m)
json.dump({"plates":[{"plate_name":"plate","need_arrange":False,"objects":ob,"assembled_params":ap,"plate_params":{}}]},open('exp17/plate.json','w'),indent=1)
for n in('m','p','f1'):
    d=json.load(open(f'exp16/{n}.json'))
    if n=='p': d['enable_prime_tower']='0'
    json.dump(d,open(f'exp17/{n}.json','w'),indent=1)
