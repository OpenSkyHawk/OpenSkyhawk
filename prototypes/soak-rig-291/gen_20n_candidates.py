# -*- coding: utf-8 -*-
"""Two 20-unit candidate layouts for the #291 rig. Units = mm, 1 SVG unit = 1 mm."""
W, PITCH, STUD_X, STUD_D = 146.05, 9.525, (4.7625, 141.2875), 6.6

# feature = (x, y, kind, label, leg)
A = [  # 5 panels x 4u
 ("P1  J11 — board A", 4, [
   (24.34,19.05,"knob","pot","J11"),(48.68,19.05,"knob","ladder","J11"),
   (73.03,19.05,"knob","encoder","J11"),(97.37,19.05,"push","momentary","J11"),
   (121.71,19.05,"led","LED","J11")]),
 ("P2  MCP + ADS — board A", 4, [
   (20.86,19.05,"knob","enc","I2C1"),(41.73,19.05,"tog","2-pos","I2C1"),
   (62.59,19.05,"knob","5-pos","I2C1"),(83.46,19.05,"led","LED","I2C1"),
   (104.32,19.05,"knob","pot","I2C2"),(125.19,19.05,"knob","AS5600","I2C2")]),
 ("P3  Gauges — board B", 4, [
   (48.68,19.05,"gauge","X27 GPIO","J11"),(97.37,19.05,"gauge","X27 MCP","I2C1")]),
 ("P4  ShiftBus — board B", 4, [
   (28.0,19.05,"gauge","X27 '595","J_SR"),(66.0,19.05,"knob","encoder","J_SR"),
   (94.0,19.05,"tog","ON-OFF-ON","J_SR"),
   (110.0,19.05,"led","","J_SR"),(118.0,19.05,"led","","J_SR"),
   (126.0,19.05,"led","","J_SR"),(134.0,19.05,"led","'595 LEDs","J_SR")]),
 ("P5  Displays — board B", 4, [
   (36.5,19.05,"oled","mux","I2C2"),(73.03,19.05,"oled","mux","I2C2"),
   (109.5,19.05,"oled","direct","I2C1")]),
]
B = [  # 4 panels: 6,6,4,4
 ("P1  all of board A", 6, [
   (24.34,16.0,"knob","pot","J11"),(48.68,16.0,"knob","ladder","J11"),
   (73.03,16.0,"knob","encoder","J11"),(97.37,16.0,"push","momentary","J11"),
   (121.71,16.0,"led","LED","J11"),
   (20.86,40.0,"knob","enc","I2C1"),(41.73,40.0,"tog","2-pos","I2C1"),
   (62.59,40.0,"knob","5-pos","I2C1"),(83.46,40.0,"led","LED","I2C1"),
   (104.32,40.0,"knob","pot","I2C2"),(125.19,40.0,"knob","AS5600","I2C2")]),
 ("P2  Gauges — board B", 6, [
   (36.5,28.6,"gauge","X27 GPIO","J11"),(73.03,28.6,"gauge","X27 MCP","I2C1"),
   (109.5,28.6,"gauge","X27 '595","J_SR")]),
 ("P3  Displays — board B", 4, [
   (36.5,19.05,"oled","mux","I2C2"),(73.03,19.05,"oled","mux","I2C2"),
   (109.5,19.05,"oled","direct","I2C1")]),
 ("P4  ShiftBus — board B", 4, [
   (30.0,19.05,"knob","encoder","J_SR"),(60.0,19.05,"tog","ON-OFF-ON","J_SR"),
   (90.0,19.05,"led","","J_SR"),(100.0,19.05,"led","","J_SR"),
   (110.0,19.05,"led","","J_SR"),(120.0,19.05,"led","'595 LEDs","J_SR")]),
]
R = {"knob":7.5,"tog":6.0,"push":6.0,"led":2.5,"gauge":14.0}
LEG = {"J11":"#1d4e74","I2C1":"#7a4b16","I2C2":"#2d6a35","J_SR":"#6b2d6a"}

def panels(spec, x0, y0, o):
    y = y0
    for title, n, feats in spec:
        h = n*PITCH
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" class="pl"/>'%(x0,y,W,h))
        k=1
        while k*PITCH < h-0.01:
            o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="grid"/>'%(x0,y+k*PITCH,x0+W,y+k*PITCH)); k+=1
        for ry in (1.5*PITCH, h-1.5*PITCH):
            for sx in STUD_X:
                o.append('<circle cx="%.2f" cy="%.2f" r="%.2f" class="stud"/>'%(x0+sx,y+ry,STUD_D/2))
        o.append('<text x="%.2f" y="%.2f" class="t">%s</text>'%(x0, y-1.6, title))
        o.append('<text x="%.2f" y="%.2f" class="s">%dU · %.2f mm</text>'%(x0+W-26, y-1.6, n, h))
        for fx,fy,kind,lab,leg in feats:
            X,Y=x0+fx,y+fy; c=LEG[leg]
            if kind=="oled":
                o.append('<rect x="%.2f" y="%.2f" width="26" height="8" rx="0.8" fill="%s" fill-opacity="0.18" stroke="%s" stroke-width="0.45"/>'%(X-13,Y-4,c,c)); dy=8.5
            else:
                r=R[kind]
                o.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s" fill-opacity="0.18" stroke="%s" stroke-width="0.45"/>'%(X,Y,r,c,c)); dy=r+3.0
            if lab:
                o.append('<text x="%.2f" y="%.2f" class="lb" fill="%s" text-anchor="middle">%s</text>'%(X,Y+dy,c,lab))
        y += h
    return y

o=[]
o.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 260" width="1240" font-family="Helvetica,Arial,sans-serif">')
o.append('<style>.pl{fill:#f7f5f0;stroke:#2b2b2b;stroke-width:0.6}'
         '.stud{fill:#fff;stroke:#2b2b2b;stroke-width:0.45}'
         '.grid{stroke:#c9c2b4;stroke-width:0.18;stroke-dasharray:1.2 1.2}'
         '.t{font-size:3.1px;fill:#111;font-weight:bold}.s{font-size:2.6px;fill:#5a5a5a}'
         '.lb{font-size:2.5px}.h{font-size:5px;fill:#111;font-weight:bold}'
         '.n{font-size:2.7px;fill:#5a5a5a}</style>')
o.append('<rect width="420" height="260" fill="#fff"/>')
o.append('<text x="20" y="12" class="h">#291 on a 20-unit frame — two candidates</text>')
o.append('<text x="20" y="19" class="n">20 mounting positions = 190.50 mm. Both fill it exactly. '
         'Colour = harness leg: J11 · J_I2C1 · J_I2C2 · J_SR</text>')
o.append('<text x="20" y="31" class="h">A — 5 x 4U</text>')
o.append('<text x="240" y="31" class="h">B — 6,6,4,4</text>')
ya=panels(A,20,40,o); yb=panels(B,240,40,o)
o.append('<text x="20" y="%.1f" class="n">5 panels, every one at the N=4 floor. '
         'Gauges get 38.10 mm — the real APN-153 gives one needle 6U.</text>'%(ya+7))
o.append('<text x="240" y="%.1f" class="n">4 panels. Board A is one plate (11 cutouts, two rows); '
         'board B is three. Gauges get 57.15 mm.</text>'%(yb+7))
o.append('</svg>')
open("rig-20N-candidates.svg","w").write("\n".join(o))
for nm,spec in (("A",A),("B",B)):
    u=sum(n for _,n,_ in spec); f=sum(len(x) for _,_,x in spec)
    print("%s: %d panels, %d units (%.2f mm), %d cutouts" % (nm,len(spec),u,u*PITCH,f))
