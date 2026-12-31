import re,sys,glob,os
import xml.etree.ElementTree as ET
for f in sorted(glob.glob(sys.argv[1]+"/*.svg")):
    r=ET.parse(f).getroot(); print(os.path.basename(f),r.get("width"),r.get("height"),r.get("viewBox"))
    st={};op=0;xs=[];ys=[]
    for e in r.iter():
        t=e.tag.split('}')[-1]
        k=(t,e.get("stroke"),e.get("fill")); st[k]=st.get(k,0)+1
        d=e.get("d")
        if d:
            subs=[s for s in re.split(r'(?=[Mm])',d) if s.strip()]
            if e.get("stroke") not in(None,"none"): op+=sum(1 for s in subs if not s.strip().lower().endswith('z'))
    print("  ",st,"open:",op)
