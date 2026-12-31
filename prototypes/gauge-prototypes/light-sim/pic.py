import array,zlib,struct,json,math,sys
PX,PY=680,640
def load(b):
    a=array.array('f',open(b+'.img','rb').read()); L=[json.loads(l) for l in open(b+'.out')]; nm=json.load(open(b+'.bin.json'))['names']
    im=[0]*(PX*PY); gl=[0]*(PX*PY); o=0
    for d in L:
        n=sum(1 for x in nm if x.startswith(['drift','cabin','altimeter','drums'][d['g']]+'.leds'))*2.3+(4*1.2 if d['g']==3 and any('low_leds' in x for x in nm) else 0)
        for k in range(PX*PY): im[k]+=a[o+k]*n; gl[k]+=a[o+PX*PY+k]*n
        o+=2*PX*PY
    return im,gl
def png(fn,rows,w):
    raw=b''.join(b'\0'+bytes(r) for r in rows); ch=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,len(rows),8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
A=[load(b) for b in sys.argv[2:]]
S=1; rows=[]
for which in (1,0):
    top=sorted(max(a[which][k] for a in A) for k in range(PX*PY))[int(.995*PX*PY)]
    for y in range(PY-1,-1,-1):
        r=[]
        for a in A:
            for x in range(PX):
                v=min(1,a[which][y*PX+x]/top)**.45; c=(int(255*min(1,v*1.05)),int(255*max(0,v-.35)*.55),int(255*max(0,v-.55)*.4)); r.extend(c*S)
            r.extend((60,60,60)*4)
        for _ in range(S): rows.append(r)
    for _ in range(6): rows.append([60]*len(rows[0]))
png(sys.argv[1],rows,len(rows[0])//3)
# glow in the white layer by distance from the hole, away from other gauges: panel's outer side of each
cen=json.load(open(sys.argv[2]+'.bin.json'))['cen']
for b,a in zip(sys.argv[2:],A):
    o=[]
    for g in '0123':
        cx,cy=cen[g][:2]; res=[]
        for r in (27.5,29,31):
            t=c=0
            for i in range(0,360,3):
                x,y=cx+r*math.cos(math.radians(i)),cy+r*math.sin(math.radians(i)); k=int((x+68)*5),int((y+64)*5)
                if 0<=k[0]<PX and 0<=k[1]<PY: t+=a[1][k[1]*PX+k[0]]; c+=1
            res.append(round(t/c*1e4,2))
        o.append(res)
    print(b,'white-layer glow at 27.5/29/31 mm (drift,cabin,alt,drums)',o)
