import json
J=("hundreds","tens","ones")
def dr(t,j,to,frm=None): return {"t":f"{t} s","for":"1.5 s","drive":j,"to":f"{to} deg","most":"0.03 N·m"}
st=[]
for t,v,b in [(0.8,(72,180,0),"Set 250"),(3.2,(108,252,180),"Set 375"),(5.6,(324,324,324),"Set 999")]:
    for n,(j,to) in enumerate(zip(J,v)):
        d=dr(t,j,to)
        if n==0: d["button"]=b
        st.append(d)
def look(t,op,b):
    a=[{"t":f"{t} s","for":"0.6 s","change":p,"opacity":op} for p in("faceplate","bezel")]
    a[0]["button"]=b; return a
cam={"from":["-7 deg","5 deg"],"at":["design",0,"-16 mm",0],"span":"84 mm"}
tab={"title":"Try it","show":"world","format":"4.160","physics":8,"result":"simulated","place":"workbench",
"design":{"fixed":True},
"joints":{j:{"sound":"motor","start":0,"friction":"0.001 N·m"} for j in J},
"camera":cam,
"scenes":[
 {"title":"Set a number","duration":"7.6 s","expect":["joint hundreds is 324 deg"],"inputs":[],"steps":st},
 {"title":"Look inside","duration":"6 s","expect":[],"inputs":[],
  "camera":{"from":["-28 deg","12 deg"],"at":["design",0,"4 mm",0],"span":"130 mm"},
  "steps":look(0.3,0.12,"Fade the front")+[dict(dr(1.4,"hundreds",72),button="Set 250"),dr(1.4,"tens",180),dr(1.4,"ones",36*10-36*10)]+[dict(dr(3.6,"hundreds",324),button="Set 987"),dr(3.6,"tens",288),dr(3.6,"ones",252)]}]}
tab["scenes"][0]["expect"]=["joint of hundreds over 320 deg","joint of tens over 320 deg","joint of ones over 320 deg"]
open('<scratch>/scene-32f5/project/try_it.tab.txt','w').write(json.dumps(tab,indent=1,ensure_ascii=False)+'\n')
