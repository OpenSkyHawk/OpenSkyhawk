import sys; sys.path.insert(0,'scripts'); from hang_run import *
from multiprocessing import Pool
def sqf(CX,CZ):
    o=(CX>-36.9)&(CX<34.4)&(CZ>-26.2)&(CZ<25.7); return o&~((abs(CX)<30.9)&(abs(CZ)<15))&~((abs(CX)<10)&(CZ>18.6))&~((abs(CX)<6.4)&(CZ<-22))&~((CX<-26.5)&(CX+54-CZ<0))
def top(x,z=21.9): return [(-x,z),(x,z),(-32.6,-22),(30,-22)]
opts={}
for u,(t,b,full) in {'9':(T8,B8,False),'13':(T13,B13,True)}.items():
    opts[u+' base']=(t,b,dict(full=full,screws=S0,front=ringfront))
    opts[u+' x24']=(t,b,dict(full=full,screws=top(24),front=ringfront))
    opts[u+' x24 square front']=(t,b,dict(full=full,screws=top(24),front=sqf))
    opts[u+' x24 z22.6 square front']=(t,b,dict(full=full,screws=top(24,22.6),front=sqf))
    opts[u+' x24 z22.6 square, washer 7']=(t,b,dict(full=full,screws=top(24,22.6),front=sqf,wash=7))
def go(n):
    t,b,o=opts[n]; m=model(t,b,h=.7,**o); r=[]
    for c in ('rest','20 N down','20 N up','20 N right','20 N left'):
        T,R5,out,rb,it=solve(m,*cases[c]); w=out[1]; k=out[2]; r.append(f"  {c:10s} M3 {[round(x) for x in T]} f{out[0][0]:.1f} w{w[0]:.1f}({w[1]:.1f})@{w[2]:.0f},{w[3]:.0f} b{k[0]:.1f}({k[1]:.1f})@{k[2]:.0f},{k[3]:.0f} M5max {max(-x for x in R5):.0f} it{it}")
    return n+'\n'+'\n'.join(r)
if __name__=='__main__':
    with Pool(10) as p:
        for x in p.imap(go,opts): print(x,flush=True)
