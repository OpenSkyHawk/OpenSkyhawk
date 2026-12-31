import zipfile,re,json
W="~/Desktop/Dev Projects/A-4 Test/work/uv-rotary-jig/jig-v2/"
NM={'plate':['Grip end','First spacer','Wide spacer','Narrow spacer','End cap','Post']}
for tag,out in(('plate','jig-one-plate-v2.3mf'),):
    z=zipfile.ZipFile(f'exp17/out-{tag}/{tag}.3mf')
    with zipfile.ZipFile(W+out,'w',zipfile.ZIP_DEFLATED) as o:
        for n in z.namelist():
            b=z.read(n)
            if 'plate_1.gcode' in n or n in('Metadata/_rels/model_settings.config.rels','Metadata/slice_info.config','Metadata/filament_sequence.json'): continue
            if n=='Metadata/model_settings.config':
                t=b.decode()
                for i,x in enumerate(NM[tag],1): assert t.count(f'"assemble_{i}"')==1; t=t.replace(f'"assemble_{i}"',f'"{x}"')
                t=re.sub(r'\n[^\n]*key="gcode_file"[^\n]*','',t); t=re.sub(rf'value="{tag}-([^"]+?)_1"',lambda m:'value="'+m[1].replace('_',' ')+'"',t); t=t.replace(f'"plater_name" value="{tag}"','"plater_name" value="Wheel printing jig"'); b=t.encode()
            if n=='Metadata/project_settings.config':
                s=json.loads(b); s['curr_bed_type']='Textured PEI Plate'; s['different_settings_to_system'][0]='brim_type'; b=json.dumps(s,indent=4).encode()
            if n=='3D/3dmodel.model':
                t=b.decode()
                for i,x in enumerate(NM[tag],1): t=t.replace(f'"assemble_{i}"',f'"{x}"')
                b=t.encode()
            o.writestr(n,b)
