import Part,glob
for f in glob.glob('<scratch>/cad-f783/test-pieces/slidecopy/t_*.step'):
    s=Part.read(f);b=s.BoundBox;print('CHK',f[-8:],len(s.Solids),round(b.XLength,2),round(b.YLength,2),'area',round(s.Volume,2))
