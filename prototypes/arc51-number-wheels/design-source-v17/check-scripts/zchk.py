import zipfile,re,sys
z=zipfile.ZipFile(sys.argv[1])
for f in z.namelist():
    if f.endswith('.config'): print(f,sorted(set(re.findall(r'key="layer_height" value="([^"]+)"',z.read(f).decode('utf8','ignore')))))
