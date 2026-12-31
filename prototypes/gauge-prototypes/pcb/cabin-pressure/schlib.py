import re,uuid,os
R='~/Desktop/Dev Projects/A-4 Test/PCB/'
S='/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/'
D=R+'Center_Console/Instrument_Panel/'+N+'/'
root=open('<scratch>/cabpcb/uuid_'+N).read().strip()
ns=uuid.UUID(root); uid=lambda k:str(uuid.uuid5(ns,k))   # same ids on every run
def blk(t,i):
    d=0;q=False
    for j in range(i,len(t)):
        c=t[j]
        if c=='"' and t[j-1]!='\\': q=not q
        if q: continue
        if c=='(':d+=1
        elif c==')':
            d-=1
            if d==0:return t[i:j+1]
def get(f,n): t=open(f).read(); i=t.find('(symbol "%s"'%n); assert i>=0,n; return blk(t,i)
LIB=R+'Libraries/OpenSkyhawk.kicad_sym'
# --- ITR20403 symbol, from KiCad's own ITR9608-F drawing with this part's pins
if '(symbol "ITR20403"' not in open(LIB).read():
    f=S+('Sensor_Optical' if 'ITR9608-F' in open(S+'Sensor_Optical.kicad_sym').read() else 'Sensor_Proximity')+'.kicad_sym'
    b=get(f,'ITR9608-F').replace('ITR9608-F','ITR20403')
    b=b.replace('OptoDevice:Everlight_ITR20403','OpenSkyhawk:Everlight_ITR20403').replace('https://www.everlighteurope.com/custom/files/datasheets/DRX-0000076.pdf','https://en.everlight.com/wp-content/plugins/ItemRelationship/product_files/pdf/ITR20403.pdf')
    b=re.sub(r'"Photointerrupter infrared LED with photo IC[^"]*"','"Slotted photointerrupter, IR LED and phototransistor, 3 mm slot, through-hole"',b)
    b=re.sub(r'5mm gap','3mm gap',b).replace('*ITR9608*','*ITR20403*')
    num={(-7.62,2.54):'2',(-7.62,-2.54):'1',(7.62,2.54):'4',(7.62,-2.54):'3'}; out='';i=0
    for m in list(re.finditer(r'\(pin \w+ \w+',b)):
        p=blk(b,m.start()); x,y=map(float,re.search(r'\(at ([-\d.]+) ([-\d.]+)',p).groups())
        q=re.sub(r'\(number "\d+"','(number "%s"'%num[(x,y)],re.sub(r'^\(pin \w+','(pin passive',p))
        out+=b[i:m.start()]+q; i=m.start()+len(p)
    b=out+b[i:]
    t=open(LIB).read().rstrip(); assert t.endswith(')')
    open(LIB,'w').write(t[:-1].rstrip()+'\n\t'+b+'\n)\n')
src={k:(LIB if k.startswith('OpenSkyhawk') else S+k.split(':')[0]+'.kicad_sym') for k in USED}
def flat(f,n):
    b=get(f,n); m=re.search(r'\(extends "([^"]*)"\)',b)
    if not m: return b
    base=flat(f,m[1]).replace('(symbol "%s'%m[1],'(symbol "%s'%n)
    for pm in re.finditer(r'\(property "([^"]*)" "((?:[^"\\]|\\.)*)"',b):
        base=re.sub(r'\(property "%s" "(?:[^"\\]|\\.)*"'%re.escape(pm[1]),lambda _:pm[0],base,count=1)
    return base
libs={k:flat(f,k.split(':')[1]) for k,f in src.items()}
pins={}
for k,b in libs.items():
    assert '(extends' not in b,k; pins[k]={}
    for m in re.finditer(r'\(pin \w+ \w+',b):
        p=blk(b,m.start()); x,y=map(float,re.search(r'\(at ([-\d.]+) ([-\d.]+)',p).groups()); pins[k][re.search(r'\(number "([^"]*)"',p)[1]]=(x,y)
items=[];g=lambda v:('%.4f'%v).rstrip('0').rstrip('.')
ef='(effects (font (size %s %s))%s)'
def sym(lib,ref,val,x,y,rot=0,rp=None,vp=None,**kw):
    pr=dict(re.findall(r'\(property "([^"]*)" "((?:[^"\\]|\\.)*)"',libs[lib])); pw=lib.startswith('power:')
    rp=rp or (x+2,y-1.3); vp=vp or (x+2,y+1.3); L=[]
    def prop(n,v,p,hide,j=' (justify left)'): L.append('(property "%s" "%s" (at %s %s %d)%s %s)'%(n,v,g(p[0]),g(p[1]),rot%180,' (hide yes)' if hide else '',ef%('1.27','1.27',j)))
    cj='' if pw or kw.get('ctr') else ' (justify left)'
    prop('Reference',ref,rp,pw,cj); prop('Value',val,vp,ref.startswith('#FLG'),cj)
    prop('Footprint',kw.get('fp',pr.get('Footprint','')),(x,y),True); prop('Datasheet',pr.get('Datasheet','').replace('~',''),(x,y),True)
    prop('Description',kw.get('desc',pr.get('Description','')),(x,y),True)
    for n in('IPN','LCSC','Rating','Tolerance'):
        if kw.get(n): prop(n,kw[n],(x,y),True)
    items.append('(symbol (lib_id "%s") (at %s %s %d) (unit 1) (body_style 1) (exclude_from_sim no) (in_bom %s) (on_board yes) (in_pos_files yes) (dnp %s) (uuid "%s") %s %s (instances (project "%s" (path "/%s" (reference "%s") (unit 1)))))'%(lib,g(x),g(y),rot,'no' if pw or lib.endswith(':TestPoint') else 'yes','yes' if kw.get('dnp') else 'no',uid(ref),' '.join(L),' '.join('(pin "%s" (uuid "%s"))'%(n,uid(ref+n)) for n in pins[lib]),N,root,ref))
    P={}
    for n,(a,b) in pins[lib].items():
        a,b=a,-b
        for _ in range(rot//90): a,b=b,-a
        P[n]=(x+a,y+b)
    return P
nw=0
def wire(*p):
    global nw
    for a,b in zip(p,p[1:]): nw+=1; items.append('(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid "%s"))'%(g(a[0]),g(a[1]),g(b[0]),g(b[1]),uid('w%d'%nw)))
def label(t,x,y,r=0): items.append('(label "%s" (at %s %s %d) (effects (font (size 1.27 1.27)) (justify %s bottom)) (uuid "%s"))'%(t,g(x),g(y),r,'right' if r==180 else 'left',uid('l%s%s%s'%(t,x,y))))
def text(t,x,y,s=1.27,bold=False): items.append('(text "%s" (exclude_from_sim no) (at %s %s 0) (effects (font (size %s %s)%s) (justify left top)) (uuid "%s"))'%(t.replace('\n','\\n'),g(x),g(y),s,s,' (bold yes)' if bold else '',uid('t%s%s'%(x,y))))
def junction(x,y): items.append('(junction (at %s %s) (diameter 0) (color 0 0 0 0) (uuid "%s"))'%(g(x),g(y),uid('j%s%s'%(x,y))))
pn=[0]
def pwr(k,x,y,rot=0):
    pn[0]+=1; o=-3.81 if k!='GND' else 5.08
    sym('power:'+k,('#FLG' if k=='PWR_FLAG' else '#PWR')+'%02d'%pn[0],k,x,y,rot,(x,y+o),(x,y+o))
u=1.27; q=lambda n:n*u
res=lambda v,l,i:dict(fp='Resistor_SMD:R_0805_2012Metric',IPN=i,LCSC=l,Rating='1/8W',Tolerance='1%')

def nc(x,y): items.append('(no_connect (at %s %s) (uuid "%s"))'%(g(x),g(y),uid('nc%s%s'%(x,y))))
def stub(p,d,n,t):   # wire from pin p outward by n units, then a label
    e=(p[0]+d*q(n),p[1]); wire(p,e); label(t,e[0],e[1],180 if d<0 else 0)
def toP(k,p,dx=0,dy=0):  # power symbol dx,dy units away from pin p
    e=(p[0]+q(dx),p[1]); f=(e[0],e[1]+q(dy))
    if dx: wire(p,e)
    if dy: wire(e,f)
    pwr(k,*f)
def cap(ref,val,x,y,top,ipn,lcsc,volt,pol=False,bottom='GND',dnp=False):
    c=sym('Device:C_Polarized_Small' if pol else 'Device:C_Small',ref,val,x,y,0,fp='Capacitor_SMD:CP_Elec_4x5.4' if pol else 'Capacitor_SMD:C_0805_2012Metric',IPN=ipn,LCSC=lcsc,Rating=volt,dnp=dnp)
    if top: pwr(top,*c['1'])
    if bottom: pwr(bottom,*c['2'])
    return c
N100=('CAP-CER-100NF-50V-0805','C1711','50V')
