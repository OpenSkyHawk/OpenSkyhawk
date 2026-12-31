import json
M='cad-74f0/project/build_it.tab.txt';F='full_build.json';A='p1_controls_only/build_it.tab.txt';B='p2_gauges_only/build_it.tab.txt'
def ed(files,a,b):
    a=json.dumps(a,ensure_ascii=False)[1:-1]; b=json.dumps(b,ensure_ascii=False)[1:-1]
    for f in files:
        t=open(f).read(); assert t.count(a)==1,(f,t.count(a),a); open(f,'w').write(t.replace(a,b))
ed([F,A],'Backlight: BL + to J_BL1 pin 1, through a 0.5 A inline fuse.','Backlight: BL + to J_BL1 pin 1, in 22 AWG wire.')
ed([F,B],"Backlight: BL + to board B's J_BL1 pin 1, through a 0.5 A inline fuse.","Backlight: BL + to board B's J_BL1 pin 1, in 22 AWG wire.")
ed([M,F],'Put a 0.5 A inline fuse in BL +, right by the plug. Pin 2',"Use 22 AWG for BL +, since the power board's 5 A fuse is what protects it. Pin 2")
ed([M,F],'BL + to pin 1 through a 0.5 A inline fuse right by the plug, BL - to pin 2.','BL + to pin 1 in 22 AWG wire, BL - to pin 2.')
ed([M,F],'Put a 7.5 A fuse in the +12 V wire and a 3 A fuse in the +5 V wire, each close to the supply. Label the plug',"This cable has no fuse, so only the supply's own cutoff protects it. Keep it short, cover every joint with heat-shrink, and keep it clear of sharp edges.\nLabel the plug")
ed([M,F],'Tie the two fuse holders and the spare plugs into one bundle','Tie the spare plugs into one bundle')
ed([M,F],"22 AWG for the motor drivers' 5 V and ground, 24 AWG","22 AWG for the motor drivers' 5 V and ground and each backlight's BL + wire, 24 AWG")
ed([M,F],"For the motor drivers' 5 V and ground","For the motor drivers' 5 V and ground, and each backlight's BL + wire")
for f in(M,F,A):
    d=json.load(open(f)); 
    def lists(o):
        if isinstance(o,dict):
            for v in o.values(): yield from lists(v)
        elif isinstance(o,list):
            yield o
            for v in o: yield from lists(v)
    bad=('0.5 A inline fuse with','Inline blade fuse holder','Blade fuses for the supply cable'); n=0
    for L in lists(d):
        k=[i for i in L if not(isinstance(i,dict) and str(i.get('name','')).startswith(bad))]; n+=len(L)-len(k); L[:]=k
        for i,x in enumerate(L):
            if f==A and isinstance(x,dict) and x.get('name')=='Wire, 24 AWG silicone': L.insert(i,{'name':'Wire, 22 AWG silicone','note':"For the backlight's BL + wire"}); break
    raw=open(f).read(); same=json.dumps(json.loads(raw),indent=1,ensure_ascii=False)==raw.rstrip('\n'); print(f,'removed',n,'format kept',same)
    open(f,'w').write(json.dumps(d,indent=1,ensure_ascii=False)+('\n' if raw.endswith('\n') else ''))
def e2(f,prs):
    t=open(f).read()
    for a,b,n in prs: assert t.count(a)==n,(f,a,t.count(a)); t=t.replace(a,b)
    open(f,'w').write(t)
e2('sch.py',[("s.l((X+80,y),(X+124,y)); s.rect(X+124,y-6,44,12); s.l((X+118,y),(X+174,y)); s.t(X+146,y-11,'0.5 A fuse','middle',12); s.l((X+174,y),(X+200,y))","s.l((X+80,y),(X+200,y))",1),("The fuse goes right by the plug. BL - is","BL + is 22 AWG. BL - is",1),("2 wires, BL + through a 0.5 A fuse","2 wires, BL + in 22 AWG",2)])
e2('pics.py',[("'Supply, two fuses'","'Power supply'",1),("Controls backlight, 0.5 A fuse","Controls backlight, 2 wires",1),("Gauges backlight, 0.5 A fuse","Gauges backlight, 2 wires",1)])
e2('page/gen.py',[("LEDs red, fused","LEDs red, 22 AWG",2),("J_BL1 pin 1, through a 0.5 A fuse","J_BL1 pin 1, in 22 AWG wire",t.count("J_BL1 pin 1, through a 0.5 A fuse") if (t:=open('page/gen.py').read()) else 0)])
