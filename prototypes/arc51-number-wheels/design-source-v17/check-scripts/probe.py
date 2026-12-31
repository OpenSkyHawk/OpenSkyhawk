import struct
for f in ('L1.stl','L2.stl'):
    d=open(f,'rb').read(); n=struct.unpack('<I',d[80:84])[0]
    T=[struct.unpack('<9f',d[84+50*i+12:84+50*i+48]) for i in range(n)]
    print(f)
    for z in [-18.93 for i in (0,)]:
        row=''
        for y in [70.6+j*.5 for j in range(20)]:
            h=[]
            for t in T:
                ax,ay,az,bx,by,bz,cx,cy,cz=t
                dd=(by-ay)*(cz-az)-(cy-ay)*(bz-az)
                if abs(dd)<1e-9: continue
                u=((y+.013-ay)*(cz-az)-(cy-ay)*(z-az))/dd; v=((by-ay)*(z-az)-(y+.013-ay)*(bz-az))/dd
                if u>=0 and v>=0 and u+v<=1: h.append(ax+u*(bx-ax)+v*(cx-ax))
            row+='#' if h and min(h)<-36.5 else '.'
        print('%6.1f'%z,row)
