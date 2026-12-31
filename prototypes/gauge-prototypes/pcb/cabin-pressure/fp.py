P='~/Desktop/Dev Projects/A-4 Test/PCB/Libraries/OpenSkyhawk.pretty/Everlight_ITR20403.kicad_mod'
L=lambda a,b,c,d,l,w:'\t(fp_line (start %s %s) (end %s %s) (stroke (width %s) (type solid)) (layer "%s"))\n'%(a,b,c,d,w,l)
def box(x,y,l,w): return L(-x,-y,x,-y,l,w)+L(x,-y,x,y,l,w)+L(x,y,-x,y,l,w)+L(-x,y,-x,-y,l,w)
s='(footprint "Everlight_ITR20403"\n\t(version 20260206)\n\t(generator "pcbnew")\n\t(layer "F.Cu")\n\t(descr "Everlight ITR20403 slotted photointerrupter, 3 mm slot. Pins from the maker drawing DRX-0000138 Rev.11, seen from the top")\n\t(tags "photointerrupter optical sensor slot")\n'
for n,y,l in(('Reference',-3.6,'F.SilkS'),('Value',3.6,'F.Fab')):
    s+='\t(property "%s" "%s" (at 0 %s 0) (layer "%s") (effects (font (size 1 1) (thickness 0.15))))\n'%(n,'REF**' if n=='Reference' else 'Everlight_ITR20403',y,l)
s+='\t(attr through_hole)\n'+box(3.2,2.1,'F.Fab',.1)+box(3.6,2.5,'F.CrtYd',.05)
s+=L(-1.5,-2.1,-1.5,2.1,'F.Fab',.1)+L(1.5,-2.1,1.5,2.1,'F.Fab',.1)
s+=L(-3.31,-2.21,3.31,-2.21,'F.SilkS',.12)+L(-3.31,2.21,3.31,2.21,'F.SilkS',.12)+L(-3.31,-2.21,-3.31,2.21,'F.SilkS',.12)+L(3.31,-2.21,3.31,2.21,'F.SilkS',.12)
s+='\t(fp_circle (center -2.5 -2.65) (end -2.35 -2.65) (stroke (width 0.2) (type solid)) (fill yes) (layer "F.SilkS"))\n'
for n,x,y in((1,-2.5,-1.27),(2,-2.5,1.27),(3,2.5,1.27),(4,2.5,-1.27)):
    s+='\t(pad "%d" thru_hole %s (at %s %s) (size 1.5 1.5) (drill 0.8) (layers "*.Cu" "*.Mask"))\n'%(n,'rect' if n==1 else 'circle',x,y)
for y,d in((1.25,1.6),(-1.25,1.2)): s+='\t(pad "" np_thru_hole circle (at 0 %s) (size %s %s) (drill %s) (layers "*.Cu" "*.Mask"))\n'%(y,d,d,d)
open(P,'w').write(s+')\n')
