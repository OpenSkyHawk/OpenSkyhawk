import json,sys
G=['drift','cabin','altimeter','drums']
for b in sys.argv[1:]:
    nm=json.load(open(b+'.bin.json'))['names']
    for l in open(b+'.out'):
        d=json.loads(l);q=d['q'];a=d['ang'];n=sum(1 for x in nm if x.startswith(G[d['g']]+'.leds'))
        s=[sum(a[i:i+6]) for i in range(0,72,6)]  # 30 deg sectors from right, ccw
        m=sum(s)/12
        print(b,G[d['g']],'LEDs',n,'side net %.2f%% = %.3f lm'%(100*(q[0]-q[1]),(q[0]-q[1])*2.3*n),'dial %.2f%% = %.3f lm'%(100*q[2],q[2]*2.3*n),'ring %.2f front-other %.3f back %.3f'%(100*q[4],100*q[5],100*q[6]),'sectors',[round(x/m,2) for x in s])
        print('    ',sorted(d['abs'].items(),key=lambda x:-x[1])[:5])
