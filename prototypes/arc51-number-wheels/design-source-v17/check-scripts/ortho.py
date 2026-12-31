import numpy as np,struct,sys
from matplotlib import pyplot as plt
d=open('whole.stl','rb').read(); n=struct.unpack('<I',d[80:84])[0]
a=np.frombuffer(d,dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('c','<u2')]),offset=84,count=n)['v'].astype(float)
def view(name,u,v,w,su,box,s=8):
    P=np.stack([a[...,u]*su,a[...,v],a[...,w[0]]*w[1]],-1); x0,x1,y0,y1=box; W=int((x1-x0)*s);H=int((y1-y0)*s); Zb=np.full((H,W),-1e9); C=np.ones((H,W))
    N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); L=np.linalg.norm(N,axis=1); ok=L>1e-9; sh=np.where(ok,np.abs(N@np.array([.35,.5,.8]))/np.maximum(L,1e-9),0)
    for t,q in zip(P[ok],sh[ok]):
        X=(t[:,0]-x0)*s; Y=(y1-t[:,1])*s; i0,i1=max(int(X.min()),0),min(int(X.max())+1,W-1); j0,j1=max(int(Y.min()),0),min(int(Y.max())+1,H-1)
        if i1<i0 or j1<j0: continue
        D=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0])
        if abs(D)<1e-9: continue
        gx,gy=np.meshgrid(np.arange(i0,i1+1)+.5,np.arange(j0,j1+1)+.5); b=((gx-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(gy-Y[0]))/D; c=((X[1]-X[0])*(gy-Y[0])-(gx-X[0])*(Y[1]-Y[0]))/D
        z=t[0,2]+b*(t[1,2]-t[0,2])+c*(t[2,2]-t[0,2]); m=(b>=0)&(c>=0)&(b+c<=1)&(z>Zb[j0:j1+1,i0:i1+1]); Zb[j0:j1+1,i0:i1+1][m]=z[m]; C[j0:j1+1,i0:i1+1][m]=.15+.75*q
    plt.imsave(name,C,cmap='gray',vmin=0,vmax=1)
view('side.png',1,2,(0,1),1,(-50,150,-52,40),6)
view('back.png',0,2,(1,1),-1,(-76,76,-52,40),7)
