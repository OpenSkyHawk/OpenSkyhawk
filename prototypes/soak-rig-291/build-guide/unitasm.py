# One time: the four M5 screws belong to the rig, not to the panel
import re
S='<scratch>/cad-74f0/project/'
m=open(S+'main.asm.txt').read()
for n,b in(('p1_controls','controls'),('p2_gauges','gauges'),('p3_displays','displays'),('p4_shiftbus','lights')):
    t=open(f'{S}{n}.asm.txt').read()
    t,k=re.subn(r"\n  // Its own four M5 screws\n  use mount_screws[^\n]*\n  joint mounted[^\n]*\n",'\n',t); assert k==1
    open(f'{S}{n}.asm.txt','w').write(t)
    a=f'  fit {n}_threads = threaded({n}.mount_screws, {n}_inserts)\n'; assert a in m
    m=m.replace(a,f'  use {n}_screws = part("screw5.part", copies: 4)\n  joint {n}_screwed = fixed({n}.{b}.mounts, {n}_screws.seat, same_way: true)\n  fit {n}_threads = threaded({n}_screws, {n}_inserts)\n')
open(S+'main.asm.txt','w').write(m)
b=open('<scratch>/build_it.base').read(); b=re.sub(r'"(p\d_[a-z]+)\.mount_screws"',r'"\1_screws"',b); open('<scratch>/build_it.base','w').write(b)
