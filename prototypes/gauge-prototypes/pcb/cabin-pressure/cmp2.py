import re
def nets(f):
    t=open(f).read(); N=[]
    for x in re.split(r'\(net\s',t[t.find('(nets'):])[1:]: N.append([a+'.'+b for a,b in re.findall(r'\(ref "([^"]*)"\)\s*\(pin "([^"]*)"',x)])
    return N
par={}
def f(x):
    while par.setdefault(x,x)!=x: x=par[x]
    return x
def nm(b,p):
    r,n=p.split('.')
    if b=='m': return {'J1':'hA.','J2':'hB.'}[r]+n if r in('J1','J2') else p
    if r in('J2','J3'): return {'J2':'hA.','J3':'hB.'}[r]+n
    if r=='J1': return 'J1.'+n if int(n)<7 else 'J2.%d'%(int(n)-6)
    return {'U1':'U5','R1':'xR1','R2':'xR2','C3':'xC3','R3':'xR3','D3':'xD3','J4':'hJ4','TP1':'xTP1','TP2':'xTP2'}.get(r,r)+'.'+n
for b,F in(('m','motor.net'),('a','main.net')):
    for ps in nets(F):
        for p in ps: par[f(nm(b,ps[0]))]=f(nm(b,p))
par[f('hJ4.1')]=f('hJ4.2')
new={}
for x in list(par): new.setdefault(f(x),set()).add(x)
drop=('h','JP','TP','x','D1','D2','R7','R8','R9')
A={frozenset(p for p in s if not p.startswith(drop)) for s in new.values()}-{frozenset()}
O={frozenset(s) for s in nets('cab.net')}
print('same',len(A&O),'of',len(O)); print('approved only',[sorted(s) for s in O-A]); print('new only',[sorted(s) for s in A-O])
