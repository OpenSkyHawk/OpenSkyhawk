import re,json,sys
for tag in('plate','holder'):
    r=json.load(open(f'exp16/re-{tag}/result.json')); p=r['sliced_plates'][0]; print('##',tag,r['error_string'],'time h',round(p['total_predication']/3600,2),'g',[(f['main_used_g'],f['total_used_g']) for f in p['filaments']],'warn',p['warning_message'],[o['name'] for o in p['objects']])
    zc=0;tool='?';F='';E={}
    for l in open(f'exp16/re-{tag}/plate_1.gcode'):
        l=l.strip()
        if l.startswith('; Z_HEIGHT'): zc=float(l.split(':')[1])
        elif l.startswith('; FEATURE'): F=l[11:]
        elif re.match(r'T\d+$',l) and int(l[1:])<16: tool=l[1:]; print('  tool',tool,'after z',zc)
        elif l.startswith('G1') and re.search(r' E\d*\.\d',l):
            x=re.search(r'X([\d.]+)',l);y=re.search(r'Y([\d.]+)',l)
            if x and y: E.setdefault((tool,'tower' if F=='Prime tower' else 'part',zc),[]).append((float(x[1]),float(y[1])))
        elif re.search('^; (curr_bed_type|brim_type|enable_support|wall_loops|sparse_infill_density) =',l): print('  ',l)
    for k,v in E.items():
        if k[0]=='1' or k[1]=='tower': print('  ',k,len(v),[round(min(c),1) for c in zip(*v)],[round(max(c),1) for c in zip(*v)])
    print('  layers',len({k[2] for k in E}))
