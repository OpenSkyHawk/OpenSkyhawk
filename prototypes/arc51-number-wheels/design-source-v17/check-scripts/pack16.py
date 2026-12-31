import zipfile,re,json
W="~/Desktop/Dev Projects/A-4 Test/work/arc51-number-wheels/radio-files-v16/"
NM={'plate':['Housing, right half','Housing, left half','Wire cover','Light holder with decimal point','Sensor bar','Light holder rail A','Light holder rail B'],'holder':['Light holder with decimal point','Light holder rail A','Light holder rail B']}
for tag,out in(('plate','radio-one-plate-v16.3mf'),('holder','light-holder-two-color.3mf')):
    z=zipfile.ZipFile(f'exp16/out-{tag}/{tag}.3mf')
    with zipfile.ZipFile(W+out,'w',zipfile.ZIP_DEFLATED) as o:
        for n in z.namelist():
            b=z.read(n)
            if 'plate_1.gcode' in n or n in('Metadata/_rels/model_settings.config.rels','Metadata/slice_info.config','Metadata/filament_sequence.json'): continue
            if n=='Metadata/model_settings.config':
                t=b.decode()
                for i,x in enumerate(NM[tag],1): assert t.count(f'"assemble_{i}"')==1; t=t.replace(f'"assemble_{i}"',f'"{x}"')
                t=re.sub(r'\n[^\n]*key="gcode_file"[^\n]*','',t); t=re.sub(rf'value="{tag}-([^"]+?)_1"',lambda m:'value="'+m[1].replace('_',' ')+'"',t); t=t.replace(f'"plater_name" value="{tag}"','"plater_name" value="Radio parts"'); b=t.encode()
            if n=='Metadata/project_settings.config':
                s=json.loads(b); s['curr_bed_type']='Textured PEI Plate'; s['different_settings_to_system'][0]='brim_type'; b=json.dumps(s,indent=4).encode()
            if n=='3D/3dmodel.model':
                t=b.decode()
                for i,x in enumerate(NM[tag],1): t=t.replace(f'"assemble_{i}"',f'"{x}"')
                b=t.encode()
            o.writestr(n,b)
