# split the shared 1/8 in sheet, copy all to radio-out, then measure from the written files
import re,os,shutil
def split(src,out,H):
    t=open(src).read(); ps=re.findall(r'<path [^>]*/>',t); W,hh=map(float,re.search(r'width="([\d.]+)mm" height="([\d.]+)mm"',t).groups()); vh=float(re.search(r'viewBox="0 0 [\d.]+ ([\d.]+)"',t).group(1)); half=vh/2
    g=[[],[]]
    for p in ps: g[int(float(re.search(r'd="M[\d.]+ ([\d.]+)',p).group(1))>half)].append(p)
    for k,L in enumerate(g): open(out[k],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:g}mm" height="{hh/2:g}mm" viewBox="0 {k*half:.3f} {re.search("viewBox=.0 0 ([0-9.]+)",t).group(1)} {half:.3f}">\n<g>\n'+'\n'.join(L)+'\n</g>\n</svg>\n')
def circ(f):
    t=open(f).read(); W=float(re.search(r'width="([\d.]+)mm',t).group(1)); k=W/float(re.search(r'viewBox="0 [\d.]+ ([\d.]+)',t).group(1)); o=[]
    for d in re.findall(r' d="([^"]+)"',t):
        for s in re.split(r'(?=M)',d):
            n=[float(x) for x in re.findall(r'-?[\d.]+',s)]
            if n: x=[v*k for v in n[0::2]]; y=[v*k for v in n[1::2]]; o.append((min(x),max(x),min(y),max(y)))
    return o
for src,dst in (('exp2','radio-out'),('expf','radio-out/full-panel')):
    os.makedirs(dst,exist_ok=True); shutil.copy(src+'/l-1.svg',dst+'/laser-faceplate.svg'); 
    split(src+'/l-2.svg',[dst+'/s0.svg',dst+'/s1.svg'],0)
    # the backplate's encoder holes are square; tell the two apart by the 69 mm opening
    for s in ('s0','s1'):
        f=f'{dst}/{s}.svg'; w=[b-a for a,b,_,_ in circ(f)]; n='backplate' if any(abs(v-12.45)<.03 for v in w) else 'diffuser'; os.replace(f,f'{dst}/laser-{n}.svg')
    for k,n in ((1,'faceplate'),(2,'diffuser'),(3,'backplate'),(4,'light_strips')): shutil.copy(f'{src}/l-{k}.dxf',f'{dst}/laser-{n}.dxf')
    shutil.copy(src+'/l-3.svg',dst+'/laser-light_strips.svg')
    for n in ('faceplate','diffuser','backplate'):
        B=circ(f'{dst}/laser-{n}.svg'); big=max(B,key=lambda b:b[1]-b[0]); D=9.35 if n=='faceplate' else 5.45
        m=[b for b in B if abs(b[1]-b[0]-D)<.03 and abs(b[3]-b[2]-D)<.03]; P=sorted((round((b[0]+b[1])/2-big[0],3),round((b[2]+b[3])/2-big[2],3)) for b in m)
        print(dst,n,'SVG size',round(big[1]-big[0],3),'x',round(big[3]-big[2],3),'mounts from left/top',P)
        L=open(f'{dst}/laser-{n}.dxf',errors='ignore').read().split('\n'); L=[x.strip() for x in L]; C=[];i=0
        while i<len(L)-1:
            if L[i]=='0' and L[i+1]=='CIRCLE':
                v={};i+=2
                while L[i]!='0': v[L[i]]=L[i+1]; i+=2
                C.append((float(v['10']),float(v['20']),2*float(v['40'])))
            else: i+=1
        q=sorted((round(x,3),round(y,3)) for x,y,d in C if abs(d-D)<.17); print('   DXF circles',q, 'spacing', round(q[-1][0]-q[0][0],3) if q else None, round(max(y for _,y in q)-min(y for _,y in q),3) if q else None)
