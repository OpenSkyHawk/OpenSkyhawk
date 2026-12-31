import sys;sys.path.insert(0,sys.argv[1])
from mc import *
L=float(sys.argv[2])
for ls in (.1,.2,.4,.8,1.5):
    print(L,ls,*[round(rod(30,ls,L=L,N=int(sys.argv[3]),wall=w),5) for w in('air','touch','white')],flush=True)
