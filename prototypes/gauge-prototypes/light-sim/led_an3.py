import json,math
G=lambda n:[json.loads(l) for l in open('L%s.out'%n)][0]
R=[G('ref%d'%k) for k in range(4)]
for key,name in(('dang','dial markings'),('ang','side light')):
    ref=[sum(r[key][i] for r in R)/4 for i in range(72)]
    for n in('now','even','fitA','fitB','fitC','fitD','fitE','fitF','fitG'):
        d=G(n); o=[]
        for i in range(72):
            a=sum(d[key][(i+j)%72] for j in range(-1,2)); b=sum(ref[(i+j)%72] for j in range(-1,2)); o.append(a/b if b>1e-7 else None)
        v=[x for x in o if x is not None]; m=sum(v)/len(v); v2=[x/m for x in v]; sd=(sum((x-1)**2 for x in v2)/len(v2))**.5
        ks=[i for i,x in enumerate(o) if x is not None]; lo=min(ks,key=lambda i:o[i]); hi=max(ks,key=lambda i:o[i])
        mir=[abs(o[i]-o[(35-i)%72])/m for i in ks if o[(35-i)%72] is not None]
        print(name,n,'total vs ring %.2f'%m,'min %.2f at %d deg'%(o[lo]/m,lo*5+2),'max %.2f at %d deg'%(o[hi]/m,hi*5+2),'spread(sd) %.2f'%sd,'left-right noise %.2f'%(sum(mir)/len(mir)))
for n in('now','even','fitA','fitB','fitC','fitD','fitE','fitF','fitG'): q=G(n)['q']; print(n,'side net lm %.3f dial lm %.3f'%((q[0]-q[1])*2.3*8,q[2]*2.3*8))
