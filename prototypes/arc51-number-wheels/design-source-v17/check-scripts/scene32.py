import json,math,re
p='<scratch>/scene-32f5/project/sketch-scene.txt'
s=open(p).read()
if '\n{' in s: s=s[:s.index('\n{')]+'\n'
s=s.replace(' 0 360',' -2000 2000')
def digits(w,x):
    sh=[]
    for d in range(10):
        th=90-36*d; r=12.8; t=math.radians(th)
        sh.append({"box":["4.4 mm","6.6 mm","0.3 mm"],"at":[f"{x} mm",f"{-r*math.sin(t):.2f} mm",f"{r*math.cos(t):.2f} mm"],"turn":[f"{th} deg",0,0],"text":str(d),"ink":"#f5f2e6","color":"#23262a","ghost":True})
    return {"on":w,"shapes":sh}
def dr(t,f,j,to): return {"t":f"{t} s","for":f"{f} s","drive":j,"to":f"{to} deg"}
st=[{"t":0,"for":"0.2 s","change":"faceplate","opacity":0.25}]
P=[(1.0,(72,180,360),"Set 250"),(3.6,(108,252,180),"Set 375"),(6.0,(0,0,0),"Back to 000")]
for t,v,b in P:
    for n,(w,to) in enumerate(zip(("wheel_a","wheel_b","wheel_c"),v)):
        d=dr(t,1.4,w,to)
        if n==0: d["button"]=b
        st.append(d)
tab={"title":"Try it","show":"world","format":"4.160","physics":8,"result":"illustrated","place":"workbench",
"design":{"fixed":True},
"joints":{"wheel_a":{"friction":"0.002 N·m","sound":"motor"},"wheel_b":{"friction":"0.002 N·m","sound":"motor"},"wheel_c":{"friction":"0.002 N·m","sound":"motor"}},
"props":{"digits_a":digits("wheel_a",-5.2),"digits_b":digits("wheel_b",0),"digits_c":digits("wheel_c",5.2)},
"camera":{"from":["24 deg","12 deg"],"at":["faceplate",0,"-2 mm",0],"span":"112 mm"},
"scenes":[{"title":"Set a number","duration":"8.2 s","expect":[],"steps":st}]}
open(p,'w').write(s+json.dumps(tab,indent=1)+'\n')
