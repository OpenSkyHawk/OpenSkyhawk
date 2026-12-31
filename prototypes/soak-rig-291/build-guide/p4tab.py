import json
P='<scratch>/'; S=P+'cad-74f0/project/'; D=P+'p4only/'
d=json.load(open(S+'build_it.tab.txt')); l='p4_shiftbus.'
st=[x for x in d['steps'] if x['title'].startswith('Panel 4')]
first=d['steps'][0]
st[0]['moves'].insert(0,{**next(m for m in first['moves'] if m['on']==l+'lights')})
def names(o):
    if isinstance(o,str) : return o
for x in st:
    x['title']=x['title'].split(': ',1)[1]; x['title']=x['title'][0].upper()+x['title'][1:]
O,X,Y,Z=json.loads('[[0,-4.69846,23.56925],[1,0,0],[0,0.9396926,-0.3420201],[0,0.3420201,0.9396926]]')
def loc(v):
    v=[float(q.split()[0])-o for q,o in zip(v,O)]; return [f'{sum(a*b for a,b in zip(v,A)):.2f} mm' for A in(X,Y,Z)]
F=[0,-0.9397,0.342]; K=[0,0.9397,-0.342]; U=[0,0.342,0.9397]
def fix(o):
    if o==F: return '-y'
    if o==K: return '+y'
    if o==U: return '+z'
    if isinstance(o,dict): return {k:fix(v) for k,v in o.items()}
    if isinstance(o,list):
        if len(o)==3 and all(isinstance(q,str) and q.endswith(' mm') for q in o): return loc(o)
        return [fix(v) for v in o]
    return o
st=fix(st)
buy=[{"name":"10 kΩ resistors","note":"One pull-up for each of the 16 inputs. Skip them if your input modules have their own","count":16},{"name":"1 kΩ resistors","note":"One for each LED","count":4},{"name":"7-pin JST XH plug and crimps","note":"For the cable to board B's J_SR","count":1},{"name":"Wire, 24 AWG silicone","note":"White 3.3 V, black ground, yellow, blue, green, purple and gray"},{"name":"Heat-shrink, foam tape and small zip ties"}]
t={"title":"Build it","about":"Fit, solder and close up the ShiftBus panel","show":"build","format":d['format'],"buy":buy,"tools":["Soldering iron","Multimeter","Wire strippers","Crimp tool for JST XH contacts","Heat gun"],"steps":st,"flexible":[f for f in d['flexible'] if f.startswith(l)]}
json.dump(t,open(D+'build_it.tab.txt','w'),indent=1,ensure_ascii=False)
