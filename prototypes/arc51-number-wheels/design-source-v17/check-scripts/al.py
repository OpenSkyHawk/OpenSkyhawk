import zipfile,re,sys
z=zipfile.ZipFile(sys.argv[1]); mods={n:z.read(n).decode() for n in z.namelist() if n.endswith(".model")}
for n,t in mods.items():
    for m in re.finditer(r'<object id="(\d+)".*?</object>',t,re.S):
        v=[tuple(map(float,a)) for a in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',m[0])]
        if v: print(n,m[1],[(round(min(c),2),round(max(c),2)) for c in zip(*v)])
    print(n,re.findall(r'<component [^>]*>|<item [^>]*>',t))
c=z.read("Metadata/model_settings.config").decode(); print(re.findall(r'<(?:object|part) [^>]*>|key="(?:name|extruder|matrix)" value="[^"]*"',c))
