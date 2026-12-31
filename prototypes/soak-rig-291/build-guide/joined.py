# After units.py. Makes each cover and panel face one unit with its white and clear pieces, so that none lies loose in Build it
import json,re
P='<scratch>/'; S=P+'cad-74f0/project/'
FACE={'p1_controls':('controls',['controls_white','controls_clear'],'Controls plate with its labels','p1_controls_only'),
'p2_gauges':('gauges',['gauges_white','gauges_clear'],'Gauges plate with its labels','p2_gauges_only'),
'p3_displays':('displays',['displays_white'],'Displays plate with its labels','p3_displays_only'),
'p4_shiftbus':('lights',['lights_white'],'ShiftBus plate with its labels','p4_only_new')}
COVER={'pdu_cover':['pdu_cover_dots','pdu_cover_labels'],'bridge_cover':['bridge_cover_guides','bridge_cover_labels']}
WHY='  // why: these print as one object, so they are a set of their own\n'
def take(t,names):
    out=[];keep=[]
    for q in t.split('\n'):
        (out if any(re.match(rf'\s*(use|joint) {n}(_in)? =',q) for n in names) else keep).append(q)
    return '\n'.join(keep),'\n'.join(out)+'\n'
def rd(f): return open(f).read()
def wr(f,t): open(f,'w').write(t)
for a,(b,cs,title,folder) in FACE.items():
    f=S+a+'.asm.txt'; t=rd(f)
    if f'{a}_plate.asm' not in t:
        t=re.sub(r'\n  // (White labels|Clear layer behind)[^\n]*','',t)
        t,inner=take(t,cs)
        m=re.search(rf'  use {b} = part\("{b}\.part"[^\n]*\n',t)
        wr(S+a+'_plate.asm.txt',f'partdown 3\nassembly "{title}" {{\n{WHY}  param plate_t = 5 mm in 4..6 mm "Plate thickness"\n{m[0]}{inner}}}\n')
        t=t.replace(m[0],f'  // The plate with its labels and clear layer, which print as one object\n  use plate = assembly("{a}_plate.asm", plate_t: plate_t)\n')
        t=re.sub(rf'(?<![\w."]){b}\.(?!part")',f'plate.{b}.',t); wr(f,t)
        m_=rd(S+'main.asm.txt'); wr(S+'main.asm.txt',m_.replace(f'{a}.{b}.',f'{a}.plate.{b}.'))
    for q in(a,a+'_plate'): wr(P+folder+f'/{q}.asm.txt',rd(S+q+'.asm.txt'))
# the lit labels hide behind one black layer, so the picture gets a thin red film over them, as if the backlight were on
for a,b,name in(('p1_controls','controls','Controls panel'),):
    m=re.search(r'  sketch lit_plan on xz\(-cover_t\) \{\n(.*?)\n  \}\n',rd(S+b+'_clear.part.txt'),re.S)
    wr(S+b+'_glow.part.txt',f'''partdown 3
part "{name}, backlight on (picture only)" {{
  // why: shows where the hidden labels light up. It is no real part: don't print or buy it
  material "PETG"
  color "#ff4a32"
  mass 0.001 g
  bought
  designation ""

  sketch lit_plan on xz(0) {{
{m[1]}
  }}
  glow = extrude(lit_plan, 0.05 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])
}}
''')
    f=S+a+'_plate.asm.txt'; q=rd(f)
    if '_glow.part' not in q: wr(f,q.rstrip()[:-1]+f'  // Only for the picture: the hidden labels, as they look with the backlight on\n  use glow = part("{b}_glow.part")\n  joint glow_on = fixed({b}.face, glow.seat, same_way: true)\n}}\n')
    fo=FACE[a][3]; wr(P+fo+f'/{a}_plate.asm.txt',rd(f)); wr(P+fo+f'/{b}_glow.part.txt',rd(S+b+'_glow.part.txt'))
t=rd(S+'main.asm.txt')
for c,cs in COVER.items():
    if f'"{c}.asm"' in t: continue
    t,inner=take(t,cs); m=re.search(rf'  use {c} = part\(("[^"]+")\)\n',t)
    t=re.sub(rf'(?<![\w.]){c}\.(?!part")',f'{c}.shell.',t)
    t=t.replace(m[0],f'  use {c} = assembly("{c}.asm")\n')
    inner=re.sub(rf'(?<![\w."]){c}\.(?!part")','shell.',inner).replace(c+'_','')
    inner=re.sub(r'(part\(")(?!cover|bridge)',r'\1',inner)
    for q in('clear.part','white.part'): inner=inner.replace(f'part("{q}"',f'part("{c}_{q}"')
    wr(S+c+'.asm.txt',f'partdown 3\nassembly "{"Power board" if c[0]=="p" else "Bridge"} cover with its labels and lights" {{\n{WHY}  use shell = part({m[1]})\n{inner}}}\n')
wr(S+'main.asm.txt',t)
SUB={f'{a}.{b}':f'{a}.plate' for a,(b,*_) in FACE.items()}
LOOSE={f'{a}.{q}':f'{a}.plate.{q}' for a,(b,cs,*_) in FACE.items() for q in cs}|{q:c+'.'+q[len(c)+1:] for c,cs in COVER.items() for q in cs}
def fix(v):
    if isinstance(v,dict): return {k:(v[k] if k in('note','title') else fix(q)) for k,q in v.items()}
    if isinstance(v,list): return [fix(q) for q in v]
    return LOOSE.get(v,SUB.get(v,v)) if isinstance(v,str) else v
for D in [S]+[P+f[3]+'/' for f in FACE.values()]:
    d=json.load(open(D+'build_it.tab.txt'))
    for x in d['steps']:
        mv=[]
        for m in x.get('moves',[]):
            ad=m.get('add'); 
            if ad:
                L=[q for q in(ad if isinstance(ad,list) else [ad]) if q not in LOOSE]
                if not L: continue
                m={**m,'add':L if isinstance(ad,list) else ad}
            mv.append(m)
        if 'moves' in x: x['moves']=mv
        if x.get('moves')==[]:
            del x['moves']
        x['note']='\n'.join(q for q in x['note'].split('\n') if not q.startswith("The drawing first joins each"))
    d=fix(d); s=json.dumps(d,indent=1,ensure_ascii=False)
    for x in d['steps']:
        for m in x.get('moves',[]): assert not any(q in LOOSE.values() for q in(m.get('add') if isinstance(m.get('add'),list) else [m.get('add')])),x['title']
    wr(D+'build_it.tab.txt',s)
