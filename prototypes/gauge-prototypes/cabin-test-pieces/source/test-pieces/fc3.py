import zipfile,xml.etree.ElementTree as E,numpy as np,re,math,Part,Mesh
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
T='<scratch>/cad-f783/test-pieces/'
for n in ('lower','upper'):
    m=Mesh.Mesh(T+'stl/'+n+'.stl'); q=sorted({(round(p.x,2),round(p.y,2)) for p in m.Topology[0] if 24.4<p.x<27 and -.01<=p.y<2.6 and abs(p.z+.65)<8}); print(n,q)
N='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'
r=E.fromstring(zipfile.ZipFile(T+'out/cabin-test-print.3mf').read('3D/3dmodel.model'))
fig=plt.figure(figsize=(14,8)); ax=fig.add_axes([0,0,1,.95],projection='3d',proj_type='ortho'); L=np.array([.3,-.5,.8]);L/=np.linalg.norm(L)
F=[];C=[]
for o in r.iter(N+'object'):
    v=np.array([[float(p.get(k)) for k in 'xyz'] for p in o.iter(N+'vertex')]); t=np.array([[int(q.get(k)) for k in('v1','v2','v3')] for q in o.iter(N+'triangle')])
    f=v[t]; n=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    c=np.array([.35,.85,.5] if 'CLEAR' in o.get('name') else [.55,.6,.68]); F+=list(f); C+=list(np.clip(c*(.45+.6*np.clip(n@L,0,1))[:,None],0,1))
    m=v.mean(0); ax.text(m[0],v[:,1].min()-5,0,o.get('name').replace(' - ','\n'),fontsize=9,ha='center')
ax.add_collection3d(Poly3DCollection(F,facecolors=C)); ax.set_xlim(55,190);ax.set_ylim(55,165);ax.set_zlim(0,30);ax.set_box_aspect((135,110,30));ax.view_init(50,-80);ax.set_title('One plate, print orientation (bed coordinates, mm)');fig.savefig(T+'out/plate.png',dpi=100)
s=open(T+'out/cabin-test-panel.dxf').read().split('\n'); q=list(zip(s[0::2],s[1::2])); fig,ax=plt.subplots(figsize=(8,8)); cur=None; V=[]
def dr(c):
    if c and c['t']=='CIRCLE': ax.add_patch(plt.Circle((float(c['10']),float(c['20'])),float(c['40']),fill=False,color='r',lw=.8)); ax.text(float(c['10']),float(c['20']),'%.1f mm'%(2*float(c['40'])),ha='center',va='center',fontsize=8)
    if c and c['t']=='VERTEX': V.append((float(c['10']),float(c['20']),float(c['42'])))
for a,b in q[q.index(('2','ENTITIES'))+1:]:
    if a=='0': dr(cur); cur={'t':b}
    else: cur[a]=b
X=[];Y=[]
for i,(x,y,b) in enumerate(V):
    x2,y2,_=V[(i+1)%len(V)]; X.append(x);Y.append(y)
    if b:
        th=4*math.atan(b);d=math.hypot(x2-x,y2-y);R=d/2/math.sin(th/2);h=R*math.cos(th/2);cx=(x+x2)/2-(y2-y)/d*h;cy=(y+y2)/2+(x2-x)/d*h;a0=math.atan2(y-cy,x-cx)
        for k in range(1,9): X.append(cx+R*math.cos(a0+th*k/9));Y.append(cy+R*math.sin(a0+th*k/9))
X.append(X[0]);Y.append(Y[0]);ax.plot(X,Y,'r',lw=.8);ax.set_aspect('equal');ax.set_xlim(-3,71);ax.set_ylim(-3,71);ax.set_title('Panel cut read back from the DXF (mm), cut once per layer');ax.grid(alpha=.3);fig.savefig(T+'out/panel-cut.png',dpi=100)
