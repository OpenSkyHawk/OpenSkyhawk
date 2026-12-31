import os,json,hashlib
R='<scratch>/site'; o=[]
for d,_,fs in os.walk(R,followlinks=True):
    for f in fs:
        p=os.path.join(d,f); r=os.path.relpath(p,R)
        if r=='_files.json': continue
        b=open(p,'rb').read(); o.append(dict(path=r,sha256=hashlib.sha256(b).hexdigest(),size=len(b)))
json.dump({'ver':'1','files':{x['path']:x for x in o}},open(R+'/_files.json','w'))
