import zipfile,re,math,sys
D="~/Desktop/Dev Projects/A-4 Test/work/arc51-number-wheels/radio-files-v13/"
def objs(txt):
    for m in re.finditer(r'<object\b.*?</object>',txt,re.S):
        s=m.group(0); nm=re.search(r'name="([^"]*)"',s)
        v=[tuple(map(float,q)) for q in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',s)]
        t=[tuple(map(int,q)) for q in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',s)]
        if v: yield m,nm and nm.group(1),v,t
def rep(f):
    z=zipfile.ZipFile(D+f); n=[x for x in z.namelist() if x.endswith('.model')]
    for k in n:
        for m,nm,v,t in objs(z.read(k).decode()):
            z0=min(p[2] for p in v);bed=0;dn={};E={}
            for a,b,c in t:
                for e in((a,b),(b,c),(c,a)): E[e]=E.get(e,0)+1
                p,q,s=v[a],v[b],v[c];u=[q[i]-p[i] for i in(0,1,2)];w=[s[i]-p[i] for i in(0,1,2)]
                N=(u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]);L=math.hypot(*N)
                if not L: continue
                zm=(p[2]+q[2]+s[2])/3-z0
                if N[2]/L<-.99 and zm<.02: bed+=L/2
                elif N[2]/L<-.75: dn[round(zm,1)]=dn.get(round(zm,1),0)+L/2
            vol=sum(v[a][0]*(v[b][1]*v[c][2]-v[b][2]*v[c][1])-v[a][1]*(v[b][0]*v[c][2]-v[b][2]*v[c][0])+v[a][2]*(v[b][0]*v[c][1]-v[b][1]*v[c][0]) for a,b,c in t)/6
            print(f,nm,'size',[round(max(c)-min(c),1) for c in zip(*v)],'min z',z0,'bed',round(bed,1),'vol',round(vol,1),'closed',all(E.get((b,a))==1 and k==1 for (a,b),k in E.items()),'steep undersides',{k:round(x,1) for k,x in sorted(dn.items()) if x>1})
for SRC in ("fit-tie-slots.3mf","fit-lip.3mf"):
  i=zipfile.ZipFile(D+SRC); out=SRC.replace(".3mf","-flipped.3mf")
  with zipfile.ZipFile(D+out,'w',zipfile.ZIP_DEFLATED) as o:
      for n in i.namelist():
          b=i.read(n)
          if n.endswith('.model'):
              tx=b.decode()
              for m,nm,v,t in list(objs(tx)):
                  y=min(p[1] for p in v)+max(p[1] for p in v); h=max(p[2] for p in v)
                  s=re.sub(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',lambda q:'<vertex x="%s" y="%.6f" z="%.6f"'%(q[1],y-float(q[2]),h-float(q[3])),m.group(0))
                  tx=tx.replace(m.group(0),s)
              b=tx.encode()
          o.writestr(n,b)
for f in("fit-tie-slots-flipped.3mf","fit-lip-flipped.3mf"): rep(f)
