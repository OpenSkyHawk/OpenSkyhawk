# every cable's ends on the map against the rig's wire ends, and card legs against the part files
import re,json
P='<scratch>/'
d=json.loads(re.search(r'<script id="d"[^>]*>(.*?)</script>',open(P+'page/index.html').read(),re.S)[1])
# plugs against the KiCad nets
import subprocess
t=open('~/Desktop/Dev Projects/A-4 Test/PCB/Base/PanelGroup_Base/PanelGroup_Base.kicad_pcb').read()
def nets(ref):
    i=t.index(f'"Reference" "{ref}"'); j=t.find('(footprint ',i); b=t[i:j if j>0 else None]
    return {m[1]:m[2] for m in re.finditer(r'\(pad "(\d+)".*?\(net (?:\d+ )?"([^"]+)"',b,re.S)}
want={'3.3 V':'+3.3V','GND':'GND','12 V':'+12V','5 V':'+5V'}
for key,idx,ref in(('p3plug',0,'J3'),('p4plug',0,'J10'),('aplug',0,'J4'),('aplug',1,'J3'),('j11a',0,'J11'),('j11a',1,'J2'),('j11b',0,'J11'),('j11b',1,'J2'),('bus',0,'J8'),('bus',0,'J9')):
    n=nets(ref); bad=[]
    for k,name,c in d['plugs'][key][idx]['p']:
        if not name: continue
        w=want.get(c); have=n[str(k)]
        if ref=='J2' and k==2: w='/BL1_RETURN'
        if name=='CANH': w='/CANH'
        if name=='CANL': w='/CANL'
        if w and have!=w: bad.append((k,name,have))
        if not w and have in want.values(): bad.append((k,name,have))
    print(key,idx,ref,'OK' if not bad else bad)
