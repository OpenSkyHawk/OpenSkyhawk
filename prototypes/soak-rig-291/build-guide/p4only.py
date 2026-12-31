import json,re,os,shutil
P='<scratch>/'; src=P+'cad-74f0/project'; dst=P+'p4only'
shutil.rmtree(dst,ignore_errors=True); os.makedirs(dst)
asm=open(src+'/p4_shiftbus.asm.txt').read()
open(dst+'/main.asm.txt','w').write('''partdown 3
assembly "ShiftBus panel" {
  // Panel 4 of the soak rig, by itself, for its own soldering steps. The whole rig is in the design "Soak rig test panels"
  use p4_shiftbus = assembly("p4_shiftbus.asm")
}
''')
shutil.copy(src+'/p4_shiftbus.asm.txt',dst)
t=open(dst+'/p4_shiftbus.asm.txt').read()
t=re.sub(r"  // Its own four M5 screws\n  use mount_screws[^\n]*\n  joint mounted[^\n]*\n",'',t); assert 'mount_screws' not in t
keep4=t
todo=['p4_shiftbus.asm']; seen=set()
while todo:
    f=todo.pop(); 
    if f in seen: continue
    seen.add(f); t=open(f'{src}/{f}.txt').read(); 
    if f.endswith(('.part','.asm')): shutil.copy(f'{src}/{f}.txt',dst); todo+=re.findall(r'(?:part|assembly|import)\("([^"]+)"',t)
    else: shutil.copy(f'{src}/{f}.txt',dst)
for f in('design.json','printer.txt','manifest.txt'): shutil.copy(src+'/'+f,dst)
open(dst+'/p4_shiftbus.asm.txt','w').write(keep4)
for f in('screw5.part.txt',):
    if os.path.exists(dst+'/'+f): os.remove(dst+'/'+f)
print(sorted(os.listdir(dst)))
