import sys,time; sys.path.insert(0,'scripts'); from hang import *
def ringfront(CX,CZ):
    o=(CX>-36.9)&(CX<34.4)&(CZ>-22.5)&(CZ<22); return o&~((abs(CX)<30.9)&(abs(CZ)<15))&~((abs(CX)<10)&(CZ>18.6))
S0=[(-18,21.9),(18,21.9),(-32.6,-22),(30,-22)]
W0=0.50*9.81*72.7; P=20*157.7   # N mm: 0.5 kg at y 50, push at y 135, about the panel's back
cases={'rest':(0,W0,0),'20 N down':(0,W0+P,0),'20 N up':(0,W0-P,0),'20 N right':(0,W0,P),'20 N left':(0,W0,-P)}
def run(name,m):
    print('==',name)
    for c,l in cases.items():
        T,R5,o,rb,it=solve(m,*l)
        print(f"{c:11s} M3 {[round(x) for x in T]} M5 {[round(x) for x in R5]} MPa f/w/b "+' '.join(f'{a:.1f}({b:.1f})@{x:.0f},{z:.0f}' for a,b,x,z,_ in o)+f"  move {158*rb[1]:.2f}/{158*rb[2]:.2f} it{it}",flush=True)
T8,B8,T13,B13=36.4875,-49.2375,78.6125,-45.2125
if __name__=='__main__':
    # self-check: uniform check of plate element with cantilever-like strip is done in hang_chk
    t=time.time(); run('9 units, 4 screws',model(T8,B8,screws=S0,front=ringfront)); print(time.time()-t)
    run('13 units + switch',model(T13,B13,full=True,screws=S0,front=ringfront))
