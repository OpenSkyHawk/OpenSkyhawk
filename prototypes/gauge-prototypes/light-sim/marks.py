import json,base64,array,math,sys
for a in sys.argv[1:]:
    b,src=a.split(':'); j=json.load(open(src+'.json'))
    d=[json.loads(l) for l in open(b+'.out') if '"g":3' in l][0]
    bd=[x for x in j['bodies'] if x['id'].endswith('#drums.dial')][0]; s=j['shapes'][bd['shape']]; m=bd['matrix']
    P=array.array('f',base64.b64decode(s['positions'])); I=array.array('I',base64.b64decode(s['indices'])); cen=[-33.5,-28.9]; ar=[0]*8
    for f in s['faces']:
        if f.get('color')!='#f4f1e6': continue
        for t in range(f['first'],f['first']+f['count']):
            v=[P[3*i:3*i+3] for i in I[3*t:3*t+3]]; A=abs((v[1][0]-v[0][0])*(v[2][1]-v[0][1])-(v[1][1]-v[0][1])*(v[2][0]-v[0][0]))/2
            x=sum(q[0] for q in v)/3;y=sum(q[1] for q in v)/3; X=m[0]*x+m[4]*y+m[12]-cen[0]; Y=m[2]*x+m[6]*y+m[14]-65-cen[1]; ar[int((math.degrees(math.atan2(Y,X))%360)/45)]+=A
    fl=[sum(d['dang'][i:i+9]) for i in range(0,72,9)]; print(b,'marks per mm2 (45 deg from right, ccw) x1e6',[round(1e6*f/a) if a>1 else 0 for f,a in zip(fl,ar)])
