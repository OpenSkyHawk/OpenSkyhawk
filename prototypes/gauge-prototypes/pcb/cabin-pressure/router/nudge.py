import pcbnew as K,math
f='t/Gauge_Motor_Board.kicad_pcb'; b=K.LoadBoard(f)
for r,dx,dy in(('C5',-.4,0),('R3',-.4,0),('R6',-.4,0),('C7',.6,0),('C8',.6,0),('C6',.6,0)):
    p=b.FindFootprintByReference(r); v=p.GetPosition(); p.SetPosition(K.VECTOR2I(v.x+int(dx*1e6),v.y-int(dy*1e6)))

K.SaveBoard(f,b)
