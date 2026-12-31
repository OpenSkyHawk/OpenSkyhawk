import sys; sys.path.insert(0,'scripts'); from hang_run import *; from hang_opt2 import sqf
from multiprocessing import Pool
T,B=-5.9+42.8625,-5.9-42.8625; S=[(-24,22.2),(24,22.2),(-32.6,-22),(30,-22)]
O={'9 final':(T,B,dict(screws=S,front=sqf,wash=7,h=.7)),'9 final fine':(T,B,dict(screws=S,front=sqf,wash=7,h=.5)),'13 final':(T13,B13,dict(full=True,screws=S,front=sqf,wash=7,h=.8)),'13 before':(T13,B13,dict(full=True,screws=S0,front=ringfront,h=.8))}
def go(a):
    n,c=a; t,b,o=O[n]; m=model(t,b,**o); Tt,R5,out,rb,it=solve(m,*cases[c]); w=out[1];k=out[2]
    return f"{n:13s} {c:10s} M3 {[round(x) for x in Tt]} f{out[0][0]:.1f} w{w[0]:.1f}({w[1]:.1f})@{w[2]:.0f},{w[3]:.0f} b{k[0]:.1f} M5max {max(-x for x in R5):.0f} rear {158*rb[1]:.2f}/{158*rb[2]:.2f}mm it{it}"
if __name__=='__main__':
    J=[(n,c) for n in O for c in (cases if n!='9 final fine' else ['20 N down'])]
    with Pool(8) as p:
        for x in p.imap(go,J): print(x,flush=True)
