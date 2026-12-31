import zipfile,re,math
z=zipfile.ZipFile("~/Desktop/Dev Projects/A-4 Test/work/uv-rotary-jig/jig-v2/jig-one-plate-v2.3mf")
names=re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="([^"]+)"',z.read('Metadata/model_settings.config').decode()); print(names)
for n in z.namelist():
    if not n.endswith('.model'): continue
    for s in re.findall(r'<object\b.*?</object>',z.read(n).decode(),re.S):
        v=[tuple(map(float,q)) for q in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',s)]
        t=[tuple(map(int,q)) for q in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',s)]
        if not v: continue
        z0=min(p[2] for p in v); r={}
        for a,b,c in t:
            p,q,w=v[a],v[b],v[c];u=[q[i]-p[i] for i in(0,1,2)];k=[w[i]-p[i] for i in(0,1,2)]
            N=(u[1]*k[2]-u[2]*k[1],u[2]*k[0]-u[0]*k[2],u[0]*k[1]-u[1]*k[0]);L=math.hypot(*N)
            if L and N[2]/L<-.72:
                h=round((p[2]+q[2]+w[2])/3-z0,1)
                e=r.setdefault((h,round(N[2]/L,2)),[0,[],[]]);e[0]+=L/2;e[1]+=[p[0],q[0],w[0]];e[2]+=[p[1],q[1],w[1]]
        cx=(min(p[0] for p in v)+max(p[0] for p in v))/2;cy=(min(p[1] for p in v)+max(p[1] for p in v))/2
        print(n,[round(max(c)-min(c),1) for c in zip(*v)]);[print('   h',k[0],'nz',k[1],'area',round(e[0],1),'x',round(min(e[1])-cx,1),round(max(e[1])-cx,1),'y',round(min(e[2])-cy,1),round(max(e[2])-cy,1)) for k,e in sorted(r.items()) if e[0]>1]
