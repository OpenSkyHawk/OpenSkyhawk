import zipfile,re,json,os
W="~/Desktop/Dev Projects/A-4 Test/work/arc51-number-wheels/radio-files-v17/"; os.makedirs(W,exist_ok=True)
NM={'drums':['Tens drum, 22 to 39','kHz drum, 00 to 95','Ones drum, 0 to 9'],'test':['Ones drum, 0 to 9']}
for src,tag,out in(('drums-0.2-X1C','drums','drums-two-color.3mf'),('test-0.2-X1C','test','drum-color-test.3mf'),('drums-0.2-H2C','drums','drums-two-color-h2c.3mf')):
    z=zipfile.ZipFile(f'exp18/out-{src}/x.3mf')
    with zipfile.ZipFile(W+out,'w',zipfile.ZIP_DEFLATED) as o:
        for n in z.namelist():
            b=z.read(n)
            if 'plate_1.gcode' in n or n in('Metadata/_rels/model_settings.config.rels','Metadata/slice_info.config','Metadata/filament_sequence.json'): continue
            if n=='Metadata/model_settings.config':
                t=b.decode()
                for i,x in enumerate(NM[tag],1): assert t.count(f'"assemble_{i}"')==1; t=t.replace(f'"assemble_{i}"',f'"{x}"')
                t=re.sub(r'\n[^\n]*key="gcode_file"[^\n]*','',t); t=re.sub(rf'value="{tag}-([^"]+?)_1"',lambda m:'value="'+m[1].replace('_',' ')+'"',t)
                t=t.replace(f'"plater_name" value="{tag}"','"plater_name" value="Number drums"'); b=t.encode(); print(re.findall(r'<object id.*?(?=<part)|<part.*?(?=<mesh_stat|</part>)',t,re.S)[:3] if tag=='test' else re.findall(r'key="(?:name|extruder)" value="([^"]*)"',t))
            if n=='Metadata/project_settings.config':
                s=json.loads(b); s['curr_bed_type']='Textured PEI Plate'; s['different_settings_to_system'][0]='brim_type'; b=json.dumps(s,indent=4).encode()
            if n=='3D/3dmodel.model':
                t=b.decode()
                for i,x in enumerate(NM[tag],1): t=t.replace(f'"assemble_{i}"',f'"{x}"')
                b=t.encode()
            o.writestr(n,b)
