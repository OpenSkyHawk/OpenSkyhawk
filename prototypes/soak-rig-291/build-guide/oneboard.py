# each circuit board becomes one part: board, plugs and chips together. Run in the project folder
import re,os
for f in('bridge','panelgroup','pdu'):
    b=open(f+'.part.txt').read()
    if 'import(' in b: continue
    pl=open(f+'_plugs.part.txt').read(); ch=open(f+'_chips.part.txt').read()
    k=b.index('  sketch outline_plan'); 
    def extra(t):
        m=re.search(r'pins_off = cut\(below: xy\(1\.6 mm\)\)\n(.*?)  frame mount',t,re.S); return m[1]
    imp=f'''  // rough: only the larger parts of the KiCad model. Small surface-mount parts are left out
  plugs = import("{f}_plugs.step")
  chips = import("{f}_chips.step")
  // Pins cut off at the board's face. They stick out about 3.5 mm on the other side
  pins_off = cut(below: xy(1.6 mm))
  color plugs "#ddd8c8"
  color chips "#3f444a"
'''
    ep,ec=extra(pl),extra(ch); ex=ep+ec
    for n in re.findall(r'^  (\w+) = extrude',ep,re.M): ex+=f'  color {n} "#ddd8c8"\n'
    for n in re.findall(r'^  (\w+) = extrude',ec,re.M): ex+=f'  color {n} "#3f444a"\n'
    j=b.index('  // Status lights'); b=b[:k]+imp+b[k:j]+ex+b[j:]
    b=b.replace('. The other small parts are left out','')
    open(f+'.part.txt','w').write(b); os.remove(f+'_plugs.part.txt'); os.remove(f+'_chips.part.txt')
m=open('main.asm.txt').read()
m=re.sub(r'  use (\w+)_(plugs|chips) = part\("\w+_(?:plugs|chips)\.part"\)\n  joint \1_\2_on = [^\n]*\n','',m)
assert '_plugs' not in m and '_chips' not in m; open('main.asm.txt','w').write(m)
