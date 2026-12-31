import json,base64,array,math,pickle
j=json.load(open('sim/low5.json')); B={b['id'].split('#',1)[-1]:b for b in j['bodies'] if 'altimeter.' in b['id']}
def tris(k):
    b=B[k]; s=j['shapes'][b['shape']]; m=b['matrix']; p=array.array('f',base64.b64decode(s['positions'])); I=array.array('I',base64.b64decode(s['indices'])); V=[]
    for q in range(0,len(p),3):
        w=[m[i]*p[q]+m[4+i]*p[q+1]+m[8+i]*p[q+2]+m[12+i] for i in range(3)]; V.append((w[0]-o[0],w[2]-o[2],-(w[1]-o[1])))
    return [(V[I[t]],V[I[t+1]],V[I[t+2]]) for t in range(0,len(I),3)]
o=B['altimeter.needle_board']['matrix'][12:15]
T={k[10:]:tris(k) for k in B if not any(x in k for x in('dial','window','bezel','index_disc.x'))}
G=.25; N=110; M={}
for k,ts in T.items():
    zs=[v[2] for t in ts for v in t]; xs=[v[0] for t in ts for v in t]; ys=[v[1] for t in ts for v in t]
    print('%-16s z %.2f..%.2f x %.1f..%.1f y %.1f..%.1f'%(k,min(zs),max(zs),min(xs),max(xs),min(ys),max(ys)))
zb=lambda k:(min(v[2] for t in T[k] for v in t),max(v[2] for t in T[k] for v in t))
f0=zb('needle_board')[1]; i0=zb('index_board')[1]
Z={'front':(f0+.05,f0+1.5),'joint1':(i0+.05,f0-1.65),'joint2':(i0-12.6,i0-1.65)}
for zn,(a,b) in Z.items():
    for k,ts in T.items():
        if 'board' in k or k in('link','plug') : continue
        S=M.setdefault((zn,k),set())
        for t in ts:
            if max(v[2] for v in t)<a or min(v[2] for v in t)>b: continue
            L=max(math.dist(t[0][:2],t[1][:2]),math.dist(t[1][:2],t[2][:2]),math.dist(t[0][:2],t[2][:2])); n=min(240,int(L/.2)+1)
            for u in range(n+1):
                for v in range(n+1-u):
                    c=(n-u-v)/n; z=t[0][2]*c+t[1][2]*u/n+t[2][2]*v/n
                    if a<=z<=b: S.add((round((t[0][0]*c+t[1][0]*u/n+t[2][0]*v/n)/G),round((t[0][1]*c+t[1][1]*u/n+t[2][1]*v/n)/G)))
pickle.dump({k:v for k,v in M.items() if v},open('cabpcb/alt.pkl','wb')); print(Z); print({k:len(v) for k,v in M.items() if v})
