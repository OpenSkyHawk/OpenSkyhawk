# Plate estimate: 3 loose acrylic layers (sharing deflection), rigid housing front held by M3 screws, compression-only
# contact housing/plate and rail/plate, M5 screws clamp to the rails. MITC4 quads, 1 mm grid
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
E=3000.; nu=.37
def model(top,bot,full=False,screws=None,front=None,wash=5.5,h=1.0,extra=None):
    X=np.linspace(-73,73,int(round(146/h))+1); Z=np.linspace(bot,top,int(round((top-bot)/h))+1); nx,nz=len(X),len(Z); hz=Z[1]-Z[0]
    CX,CZ=np.meshgrid((X[:-1]+X[1:])/2,(Z[:-1]+Z[1:])/2,indexing='ij')
    circ=lambda x,z,d:(CX-x)**2+(CZ-z)**2<d*d/4
    rect=lambda x,z,w,hh:(abs(CX-x)<w/2)&(abs(CZ-z)<hh/2)
    M5=[(sx*68.2625,z) for sx in(-1,1) for z in(top-14.2875,bot+14.2875)]
    knobs=[(-50,-28.5),(0,-28.5),(50,-28.5)]
    f=np.ones_like(CX,bool); d=f.copy(); b=f.copy()
    f&=~rect(0,1.85,62.8,12.5); d&=~rect(-1.1,0,68.2,36.4); b&=~rect(-1.1,0,69,37.4)
    for k in knobs: f&=~circ(*k,12.6); d&=~circ(*k,7.2); b&=~rect(*k,12.6,12.6)
    for m in M5: f&=~circ(*m,9.5); d&=~circ(*m,5.6); b&=~circ(*m,5.6)
    for q in screws:
        for L in (f,d,b): L&=~circ(*q,3.4)
    if full: f&=~circ(0,27.3,18.6); d&=~circ(0,27.3,12); b&=~rect(0,26.1,17.2,17)
    return dict(X=X,Z=Z,hx=X[1]-X[0],hz=hz,CX=CX,CZ=CZ,L=[(f,1.5875),(d,3.175),(b,3.175)],M5=M5,scr=screws,front=front(CX,CZ),nx=nx,nz=nz,wash=wash)
def solve(m,F,Mx,Mz):
    nx,nz=m['nx'],m['nz']; nid=np.arange(nx*nz).reshape(nx,nz); N=nx*nz*3+3; hx,hz=m['hx'],m['hz']; g=1/3**.5
    def shp(s,t):
        ds=np.array([-(1-t),(1-t),(1+t),-(1+t)])/4*2/hx; dt=np.array([-(1-s),-(1+s),(1+s),(1-s)])/4*2/hz
        return np.array([(1-s)*(1-t),(1+s)*(1-t),(1+s)*(1+t),(1-s)*(1+t)])/4,ds,dt
    def Bk(s,t):
        n,dx,dz=shp(s,t); B=np.zeros((3,12)); B[0,1::3]=dx; B[1,2::3]=dz; B[2,1::3]=dz; B[2,2::3]=dx; return B
    D0=E/(12*(1-nu**2))*np.array([[1,nu,0],[nu,1,0],[0,0,(1-nu)/2]]); G=E/2/(1+nu)*5/6
    def row(s,t,k):
        n,dx,dz=shp(s,t); r=np.zeros(12); r[0::3]=dx if k==0 else dz; r[1+k::3]=n; return r
    Kb=np.zeros((12,12)); Ks=Kb.copy()
    for s in(-g,g):
        for t in(-g,g):
            B=Bk(s,t); Kb+=B.T@D0@B*hx*hz/4
            gx=(1-t)/2*row(0,-1,0)+(1+t)/2*row(0,1,0); gz=(1-s)/2*row(-1,0,1)+(1+s)/2*row(1,0,1)
            Ks+=G*(np.outer(gx,gx)+np.outer(gz,gz))*hx*hz/4
    t3=sum(L*t**3 for L,t in m['L']).astype(float); t1=sum(L*t for L,t in m['L']).astype(float)
    ix,iz=np.nonzero(t1>0)
    en=np.stack([nid[ix,iz],nid[ix+1,iz],nid[ix+1,iz+1],nid[ix,iz+1]],1); ed=np.stack([en*3,en*3+1,en*3+2],2).reshape(len(ix),12)
    vals=t3[ix,iz][:,None,None]*Kb+t1[ix,iz][:,None,None]*Ks
    K=sp.csr_matrix((vals.ravel(),(np.repeat(ed,12,1).ravel(),np.tile(ed,(1,12)).ravel())),shape=(N,N))+sp.diags(np.full(N,1e-6))
    XX,ZZ=np.meshgrid(m['X'],m['Z'],indexing='ij'); U=np.zeros(nx*nz,bool); U[en.ravel()]=True; U=U.reshape(nx,nz)
    def ring(p,r0,r1): r=np.hypot(XX-p[0],ZZ-p[1]); return U&(r<=r1)&(r>=r0)
    A=hx*hz; kc=2000.; fr=np.zeros((nx,nz)); bs=fr.copy()
    for a in(0,1):
        for b in(0,1): fr[a:nx-1+a,b:nz-1+b]+=(m['front']&m['L'][2][0])/4; bs[a:nx-1+a,b:nz-1+b]+=m['L'][2][0]/4
    cont=np.argwhere((fr>0)&U); rail=np.argwhere(U&(abs(XX)>=63.5)&(bs>0)); ca=fr[cont[:,0],cont[:,1]]*A
    S=[np.argwhere(ring(p,1.2,m['wash']/2+.35)) for p in m['scr']]; M=[np.argwhere(ring(p,2.4,4.6)) for p in m['M5']]
    rb=nx*nz*3; ks=20000.; con=np.ones(len(cont),bool); ron=np.zeros(len(rail),bool); f=np.zeros(N); f[rb:]=F,Mx,Mz
    cn=nid[cont[:,0],cont[:,1]]*3; rn=nid[rail[:,0],rail[:,1]]*3
    def G_(rows):  # list of (idx,val) -> sparse
        r=np.concatenate([np.full(len(i),k) for k,(i,v) in enumerate(rows)]); return sp.csr_matrix((np.concatenate([v for i,v in rows]),(r,np.concatenate([i for i,v in rows]))),shape=(len(rows),N))
    Gc=G_([([n,rb,rb+1,rb+2],[1,-1,-m['Z'][j],-m['X'][i]]) for n,(i,j) in zip(cn,cont)])
    Gs=G_([(list(nid[s[:,0],s[:,1]]*3)+[rb,rb+1,rb+2],[1/len(s)]*len(s)+[-1,-m['Z'][s[:,1]].mean(),-m['X'][s[:,0]].mean()]) for s in S])
    mn=np.concatenate([nid[s[:,0],s[:,1]]*3 for s in M])
    fix=np.zeros(N); fix[mn]+=kc*A
    for it in range(60):
        d=fix.copy(); np.add.at(d,rn[ron],kc*A)
        KK=K+sp.diags(d)+Gc.T@sp.diags(kc*ca*con)@Gc+ks*Gs.T@Gs
        u=sl.spsolve(KK.tocsc(),f); nc=Gc@u>0; nr=u[rn]>0; ch=(nc!=con).sum()+(nr!=ron).sum(); con,ron=nc,nr
        if ch<=1: break
    T=-ks*(Gs@u); R5=[kc*A*u[nid[s[:,0],s[:,1]]*3].sum() for s in M]
    st=D0*12@Bk(0,0)@u[ed].T; out=[]
    for L,t in m['L']:
        sg=np.zeros((nx-1,nz-1)); a,b,c=st*t/2; sg[ix,iz]=np.abs((a+b)/2)+np.sqrt(((a-b)/2)**2+c*c); sg[~L]=0
        k=np.unravel_index(np.argmax(sg),sg.shape); out.append((sg.max(),np.sort(sg.ravel())[-9],m['CX'][k],m['CZ'][k],sg))
    return T,R5,out,u[rb:],it
