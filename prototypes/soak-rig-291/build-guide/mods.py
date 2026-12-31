import json
PR='<scratch>/cad-74f0/project/'
p_=2.54
def row(names,u0,v,side,off=1.5): return [(n,round(u0+p_*i,2),v,side,off) for i,n in enumerate(names)]
def col(names,u,v0,side): return [(n,u,round(v0-p_*i,2),side,1.5) for i,n in enumerate(names)]
# u is right and v is up, as you face the module's labels with them the right way up
M={}
M['mod_165']=dict(name='Input shift register module',des='74HC165 shift register module, red',color='#a3262a',L=29.5,W=19.5,chip=(9.9,5.3,0,2.2),title=('74HC165',0,-3.2,1.3),
 pins=[('L.'+n,*r) for n,*r in col(['SER_IN','SH/LD','CLK','CE','GND','VCC'],-13.6,7.5,'l')]+[('R.'+n,*r) for n,*r in col(['SER_OUT','SH/LD','CLK','CE','GND','VCC'],13.6,7.5,'r')]+row('ABCDEFGH',-8.89,-8.6,'b'),
 why='names and order from the seller\'s photo. CE and LD work when low')
M['mod_595']=dict(name='Output shift register module',des='74HC595 shift register module, CJMCU-595',color='#5b3a86',L=30.1,W=17.8,chip=(5,4.4,0,1.2),title=('74HC595',0,4.6,1.3),small=0.8,
 pins=[('L.'+n,*r) for n,*r in col(['SERIN','RCLK','SRCLK','OE','SRCLR','GND','VCC'],-13.8,7.62,'l')]+[('R.'+n,*r) for n,*r in col(['SEROUT','RCLK','SRCLK','OE','SRCLR','GND','VCC'],13.8,7.62,'r')]+row('ABCDEFGH',-8.89,-7.62,'b'),
 why='names and order from the seller\'s photo')
M['mod_ads']=dict(name='Analog input module',des='ADS1115 analog input module, 10-pin row',color='#24509c',L=28,W=17,chip=(3,3,6,1.5),title=('ADS1115',-2.5,3.6,1.5),holes=[(-11.5,6),(11.5,6)],
 pins=row(['VDD','GND','SCL','SDA','ADDR','ALRT','A0','A1','A2','A3'],-11.43,-7,'b'),why='names and order from the seller\'s photo')
M['mod_drv']=dict(name='Motor driver module',des='DRV8833 motor driver module, HW-627',color='#17191c',L=16,W=16,title=('J2',6.1,0,1.2),jump=(3.6,0),
 pins=row(['IN1','IN2','VCC','GND','IN3','IN4'],-6.35,6.7,'td')+row(['ULT','OUT4','OUT3','OUT2','OUT1','EEP'],-6.35,-6.7,'bd'),
 why='the names are on the back, so the back faces you and the chip faces the foam. Order from the seller\'s photo of the back')
M['mod_mcp']=dict(name='Port expander module',des='MCP23017 port expander module, CJMCU-2317',color='#17191c',L=25.8,W=20.2,title=('MCP23017',-8.55,-3.4,1.05),th=0.95,
 pins=[(n,u,8.8,None,0) for n,u,*_ in row(['GND','ITA','A0','A1','A2','A3','A4','A5','A6','A7'],-11.43,0,None)]+[('B.'+n if n=='VCC' else n,u,6.26,None,0) for n,u,*_ in row(['VCC','ITB','B0','B1','B2','B3','B4','B5','B6','B7'],-11.43,0,None)]
 +[('S.'+n,*r) for n,*r in row(['A2','A1','A0','RESET','NC/SO','NC/CS','SDA/SI','SCL/SCK','GND','VCC'],-11.43,-9.0,'b',1.4)],
 extra=[(t,round(-11.43+p_*i,2),6.26,'t',1.4) for i,t in enumerate(['VCC/GND','ITB/ITA']+[f'B{k}/A{k}' for k in range(8)])],
 why='the names are on the back, so the back faces you and the chip faces the foam. In the two-row side the inner row is port B and the outer row is port A')
M['mod_mux']=dict(name='I2C switch module',des='TCA9548A I2C switch module, HW-617',color='#5d2350',L=31,W=21,chip=(7.8,4.4,0,1.2),title=('TCA9548A',0,3.3,1.1),holes=[],
 pins=row(['VIN','GND','SDA','SCL','RST','A0','A1','A2','SD0','SC0','SD1','SC1'],-13.97,-9.1,'b')+row(['SC7','SD7','SC6','SD6','SC5','SD5','SC4','SD4','SC3','SD3','SC2','SD2'],-13.97,9.1,'t'),
 why='names and order from the seller\'s photo')
TH=1.15
def build():
    pins={}
    for f,m in M.items():
        o=[f'partdown 3\npart "{m["name"]}" {{\n  material "FR-4" (density: 1850 kg/m3)\n  color "{m["color"]}"\n  bought\n  designation "{m["des"]}"\n']
        o.append(f'  // why: {m["why"]}\n  // rough: size scaled from the pins in the photo, to within about 1 to 2 mm. Heights are guesses. Check names against yours')
        o.append(f'  param long = {m["L"]} mm in {m["L"]-3:g}..{m["L"]+3:g} mm "Module length"\n  param wide = {m["W"]} mm in {m["W"]-3:g}..{m["W"]+1.5:g} mm "Module width"')
        o.append('  // rough: stands on a foam pad, which gives the solder joints room\n  param pad = 4 mm in 3..8 mm "Foam pad under it"\n  sketch pad_plan on xy { pad_shape = rect(long - 9 mm, wide - 7 mm) }\n  pad_block = extrude(pad_plan, pad)\n  sketch board_plan on xy(pad) { board = rect(long, wide) }\n  board = extrude(board_plan, 1.6 mm)')
        o.append('  // As you face the names, right way up\n  let top = pad + 1.6 mm\n  frame face = place(origin: [0, 0, top], z: [0, 0, 1], x: [-1, 0, 0])\n  frame up = place(origin: [0, 0, top], z: [0, 0, 1], x: [0, -1, 0])\n  frame down = place(origin: [0, 0, top], z: [0, 0, 1], x: [0, 1, 0])')
        at=', '.join(f'[{u:g} mm, {v:g} mm]' for _,u,v,*_ in m['pins'])
        o.append(f'  sketch ring_plan on face {{ rings = repeat(circle(d: 1.9 mm) - circle(d: 1 mm), at: [{at}]) }}\n  rings = extrude(ring_plan, 0.12 mm)\n  sketch bore_plan on face {{ bores = repeat(circle(d: 1 mm), at: [{at}]) }}\n  bores = extrude(bore_plan, 0.03 mm)')
        cs=['pad_block "#1d1f21"','rings "#d9b45a"','bores "#0c0d0e"']
        if m.get('chip'):
            a,b,cx,h=m['chip']; cy=0.8 if f=='mod_165' else (4.6 if f=='mod_ads' else 0)
            o.append(f'  sketch chip_plan on face {{ chip = rect({a} mm, {b} mm, center: [{cx} mm, {cy} mm]) }}\n  chip = extrude(chip_plan, {h} mm)'); cs.append('chip "#202225"')
        if m.get('jump'):
            u,v=m['jump']; o.append(f'  // The open solder bridge. Joining EEP to VCC does the same job\n  sketch jump_plan on face {{ jump = repeat(rect(0.8 mm, 1.4 mm), at: [[{u-.6:g} mm, {v} mm], [{u+.6:g} mm, {v} mm]]) }}\n  jump = extrude(jump_plan, 0.12 mm)'); cs.append('jump "#d9b45a"')
        if m.get('holes'): 
            h=', '.join(f'[{u} mm, {v} mm]' for u,v in m['holes']); o.append(f'  sketch hole_plan on face {{ holes = repeat(circle(d: 2.6 mm), at: [{h}]) }}\n  holes = cut(hole_plan, depth: 1.6 mm)')
        F={'face':[],'up':[],'down':[]}
        HH=[TH]
        def T(fr,s,x,y,al): F[fr].append(f'    t{len(F[fr])+1} = text("{s}", height: {HH[0]} mm, stroke: {min(.2,HH[0]*.19):.2f} mm, at: [{x:.2f} mm, {y:.2f} mm], align: {al})')
        for n,u,v,side,off in m['pins']+m.get('extra',[]):
            s=n.split('.')[-1]; H=m.get('small') if (m.get('small') and s in('VCC','GND')) else m.get('th',TH); h=H/2; HH[0]=H
            if side=='l': T('face',s,u+off,v-h,'left')
            if side=='r': T('face',s,u-off,v-h,'right')
            if side=='b': T('up',s,v+off,-u-h,'left')
            if side=='t': T('up',s,v-off,-u-h,'right')
            if side=='bd': T('down',s,-(v+off),u-h,'right')
            if side=='td': T('down',s,-(v-off),u-h,'left')
        if m['title']: s,u,v,h=m['title']; F['face'].append(f'    chip_name = text("{s}", height: {h} mm, stroke: {h*.18:.2f} mm, at: [{u} mm, {v-h/2:.2f} mm], align: center)')
        for k,t in F.items():
            if t: o.append(f'  sketch {k}_names on {k} {{\n'+'\n'.join(t)+f'\n  }}\n  {k}_text = extrude({k}_names, 0.1 mm)'); cs.append(f'{k}_text "#f2f2ee"')
        o+=['  color '+c for c in cs]
        o.append('  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n  // The same seat turned half round, so that the names read upright from the panel\'s front\n  frame seat_turned = place(origin: [0, 0, 0], z: [0, 0, 1], x: [-1, 0, 0])\n'+(''.join(f'  frame input_{q} = place(origin: [{x} mm, 8.6 mm, top], z: [0, 0, 1], x: [1, 0, 0])\n' for q,x in(('a',8.89),('b',6.35),('c',3.81))) if f=='mod_165' else '')+'}\n')
        open(PR+f+'.part.txt','w').write('\n'.join(o))
        pins[f]={n:(-u,-v) for n,u,v,*_ in m['pins']}
    return pins
if __name__=='__main__': build()
