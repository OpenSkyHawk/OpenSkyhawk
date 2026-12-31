import sys; sys.path.insert(0,'scripts'); from hang_run import *
from multiprocessing import Pool
low=[(-32.6,-22),(30,-22)]
def fl(x1,z0,z1,*more):
    def f(CX,CZ):
        o=ringfront(CX,CZ)|((abs(CX)>34)&(abs(CX)<x1)&(CZ>z0)&(CZ<z1))
        for a,b,c,d in more: o|=(abs(CX)>a)&(abs(CX)<b)&(CZ>c)&(CZ<d)
        return o
    return f
opts={
 'base':dict(screws=S0,front=ringfront),
 'fine base':dict(screws=S0,front=ringfront,h=.6),
 'wide washers 9':dict(screws=S0,front=ringfront,wash=9),
 '4 top 14/26.5':dict(screws=[(-26.5,21.9),(-14,21.9),(14,21.9),(26.5,21.9)]+low,front=ringfront),
 '2 top at 26.5':dict(screws=[(-26.5,21.9),(26.5,21.9)]+low,front=ringfront),
 'top lip to 31':dict(screws=S0,front=fl(36.9,-22,20,(10,34,18,31))),
 'side flange, screws 54,17.4':dict(screws=[(-54,17.4),(54,17.4)]+low,front=fl(61,-21.5,22)),
 'side flange S0+54,17.4':dict(screws=S0+[(-54,17.4),(54,17.4)],front=fl(61,-21.5,22)),
 'side flange S0+43,17.4':dict(screws=S0+[(-43,17.4),(43,17.4)],front=fl(49,-21.5,22)),
}
def go(n):
    o=dict(opts[n]); m=model(T8,B8,**o); r=[]
    for c in ('20 N down','20 N up','20 N right','20 N left'):
        T,R5,out,rb,it=solve(m,*cases[c]); w=out[1]; r.append(f"  {c:10s} M3 {[round(x) for x in T]} f{out[0][0]:.1f} w{w[0]:.1f}({w[1]:.1f})@{w[2]:.0f},{w[3]:.0f} b{out[2][0]:.1f} M5max {max(-x for x in R5):.0f} it{it}")
    return n+'\n'+'\n'.join(r)
if __name__=='__main__':
    with Pool(9) as p:
        for x in p.imap_unordered(go,opts): print(x,flush=True)
