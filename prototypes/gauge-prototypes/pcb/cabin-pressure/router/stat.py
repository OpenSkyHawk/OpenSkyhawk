import pcbnew as K,sys,collections
b=K.LoadBoard(sys.argv[1]); d=collections.defaultdict(lambda:collections.Counter())
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA': d[t.GetNetname()]['via%.1f'%(t.GetWidth(K.F_Cu)/1e6)]+=1
    else: d[t.GetNetname()][t.GetWidth()/1e6]+=t.GetLength()/1e6
for n in sorted(d): 
    if n in('+12V','+5V','+3V3','GND','/BL_RETURN') or n.startswith('Net-(LED'): print(n,{str(k):round(v,1) for k,v in sorted(d[n].items(),key=lambda q:str(q[0]))})
for z in b.Zones(): print('fill',b.GetLayerName(z.GetFirstLayer()),round(z.GetFilledArea()/1e12),'mm2 pieces',z.GetFilledPolysList(z.GetFirstLayer()).OutlineCount())
