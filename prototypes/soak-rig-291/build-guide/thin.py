import json,re
M='cad-74f0/project/build_it.tab.txt';F='full_build.json';A='p1_controls_only/build_it.tab.txt';B='p2_gauges_only/build_it.tab.txt'
def ed(fs,a,b):
    for f in fs:
        t=open(f).read(); assert t.count(a)==1,(f,a,t.count(a)); open(f,'w').write(t.replace(a,b))
ed([M,F],"24 AWG, in several colors, for signals only. Not for the bus, the 5 V pair or the supply cable","24 AWG, in several colors, for everything except the bus and supply cables")
ed([M,F],"18 AWG for the supply and bus power, 22 AWG for the motor drivers' 5 V and ground and each backlight's BL + wire, 24 AWG for everything else.","18 AWG for the supply and bus power, 24 AWG for everything else.")
ed([F,A]," pin 1, in 22 AWG wire. BL - to J_BL1"," pin 1. BL - to J_BL1")
ed([F,B]," pin 1, in 22 AWG wire. BL - to pin 2"," pin 1. BL - to pin 2")
ed([M,F]," Use 22 AWG for BL +, since the power board's 5 A fuse is what protects it.","")
ed([M,F],"BL + to pin 1 in 22 AWG wire, BL - to pin 2.","BL + to pin 1, BL - to pin 2.")
ed([F,B],"Use 22 AWG wire: orange for 5 V","Use 24 AWG wire: orange for 5 V")
for f in(M,F,A,B):
    raw=open(f).read(); d=json.loads(raw); n=0
    def w(o):
        global n
        if isinstance(o,dict): [w(v) for v in o.values()]
        elif isinstance(o,list):
            k=[i for i in o if not(isinstance(i,dict) and '22 AWG' in str(i.get('name','')))]; n+=len(o)-len(k); o[:]=k; [w(v) for v in o]
    w(d)
    if f==B:
        for i in d['buy']:
            if i.get('name')=='Wire, 24 AWG silicone': i['note']+=". Orange and black for the drivers' 5 V and ground"; print(i['note'])
    open(f,'w').write(json.dumps(d,indent=1,ensure_ascii=False)+('\n' if raw.endswith('\n') else '')); print(f,'removed',n)
ed(['sch.py'],"BL + is 22 AWG. BL - is","BL - is")
for f,a,b in(('sch.py','2 wires, BL + in 22 AWG','2 wires, BL + and BL -'),('page/gen.py','LEDs red, 22 AWG','LEDs red'),('page/gen.py','J_BL1 pin 1, in 22 AWG wire','J_BL1 pin 1')):
    t=open(f).read(); assert a in t; open(f,'w').write(t.replace(a,b))
for d in('cad-74f0/project','p1_controls_only','p2_gauges_only'):
    json.dump({"title":"24 AWG for all panel wires","reason":"Every wire is 24 AWG now, except the supply and bus cables, which stay 18 AWG. The backlight and motor currents are small, so thicker wire isn't needed."},open(d+'/change.json','w'),ensure_ascii=False)
