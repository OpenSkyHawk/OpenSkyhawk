import json,re,sch,mods
P='<scratch>/'
kind={'driver_':'mod_drv','i2c_switch':'mod_mux','expander_':'mod_mcp','shift_in':None,'shift_out':None}
ks=[k for k in mods.M]; 
def k165(): return next(k for k in ks if '165' in k or k.endswith('_in')),next(k for k in ks if '595' in k or k.endswith('_out'))
print(ks); K1,K5=k165(); kind['shift_in'],kind['shift_out']=K1,K5
mm=lambda v:float(str(v).replace(' mm',''))
miss=set()
def pin(e):
    if isinstance(e,str) or not isinstance(e[0],str) or e[0][0] in '-0123456789': return None
    part=e[0].split('.')[-1]
    for a,b in kind.items():
        if part.startswith(a):
            for p in mods.M[b]['pins']:
                if abs(p[1]+mm(e[1]))<.06 and abs(p[2]+mm(e[2]))<.06: return part+' '+re.sub(r'^[LRS]\.','',p[0])
            miss.add((part,e[1],e[2])); return None
    if part.startswith('display_'):
        o=['GND','VCC','SCL','SDA']; return part+' @%.1f,%.1f'%(mm(e[1]),mm(e[2]))
    return part+' @%.1f,%.1f'%(mm(e[1]),mm(e[2]))
par={}
def f(a):
    par.setdefault(a,a)
    while par[a]!=a: a=par[a]
    return a
def load(*F):
    par.clear()
    for x in F:
        for s in json.load(open(P+x+'/build_it.tab.txt'))['steps']:
            for w in s.get('wires',[]):
                a,b=w['from'],w['to']
                if isinstance(a[0],str) or isinstance(a,str): a,b=[a],[b]
                for q,r in zip(a,b):
                    m,n=pin(q),pin(r)
                    if m and n: par[f(m)]=f(n)
def cmp(name,fn,F):
    load(*F); S=fn(); ok=bad=lone=0
    G={}
    for net,pins in S.nets.items():
        real=[p for p in pins if p in par]; lone+=len(pins)-len(real)
        for p in pins:
            if p not in par and len(pins)>1: print('   no wire on',net,p)
        r={f(p) for p in real}
        if len(r)>1: bad+=1; print('   SPLIT',net,{x:[p for p in real if f(p)==x] for x in r})
        for x in r: G.setdefault(x,set()).add(net)
        ok+=len(real)
    for x,n in G.items():
        if len(n)>1: bad+=1; print('   JOINED in build',n)
    drawn={p for v in S.nets.values() for p in v}
    print(name,'pins matched',ok,'bad',bad,'| wired in build, not drawn:',sorted(p for p in par if p not in drawn and not re.search('panel_group|expander',p))); return S
R='cad-74f0/project'
cmp('p2',sch.gauges,['p2_gauges_only']); cmp('p3',sch.displays,['p3_displays_only']); cmp('p4',sch.shiftbus,['p4_only_new'])
print('unmatched',miss)
# tags against the page's own checked lists
h=open(P+'page/index.html').read(); d=json.loads(re.search(r'<script id="d"[^>]*>(.*?)</script>',h,re.S)[1]); L=d['lists']
norm=lambda t:re.sub(r'[^a-z0-9]','',t.lower().replace('port expander','').replace('analog module','ads').replace('through a 0.5 a fuse','').replace('pins','pin').replace('never to gnd',''))
t={n:to for n,to in sch.controls().tags}
for a,b,c in L['ctlout']:
    n=a.split(',')[0]; to=re.sub(r'^A ','',t[n]); to=re.sub(r', (P[AB]\d|\+12 V)$','',to); print('ok ' if norm(to)==norm(b) else '?? ',n,'|',t[n],'|',b)
print(len(t),len(L['ctlout']))
print([(n,to) for n,to in sch.gauges().tags]); print([(r[0],r[1]) for r in L['mot']])
