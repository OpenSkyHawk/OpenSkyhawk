# -*- coding: utf-8 -*-
"""#291 rig — layout B on a 20-unit frame. Units = mm, 1 SVG unit = 1 mm."""
W, PITCH, STUD_X, STUD_D = 146.05, 9.525, (4.7625, 141.2875), 5.6   # M5 clearance (#334)
LEG = {"J11":("#1d4e74","J11 — direct MCU GPIO"),
       "I2C1":("#7a4b16","J_I2C1 — MCP23017 / bare-bus OLED"),
       "I2C2":("#2d6a35","J_I2C2 — ADS1115 / muxed OLEDs"),
       "J_SR":("#6b2d6a","J_SR — ShiftBus '165 / '595")}
R = {"knob":7.5,"tog":6.0,"push":6.0,"led":2.5,"gauge":14.0}
X5 = (24.34,48.68,73.03,97.37,121.71)

PANELS = [
 ("P2 — gauges  ·  J11 + J_I2C1 + J_SR", 6, [
   (36.5,28.6,"gauge","X27 · GPIO","J11"),(73.03,28.6,"gauge","X27 · MCP","I2C1"),
   (109.5,28.6,"gauge","X27 · '595","J_SR")]),
 ("P1 — board A  ·  J11 + J_I2C1 + J_I2C2", 6, [
   (X5[0],16,"knob","pot","J11"),(X5[1],16,"knob","ladder rotary","J11"),
   (X5[2],16,"knob","encoder","J11"),(X5[3],16,"push","momentary","J11"),
   (X5[4],16,"led","LED","J11"),
   (X5[0],40,"knob","encoder","I2C1"),(X5[1],40,"tog","2-pos","I2C1"),
   (X5[2],40,"knob","5-pos","I2C1"),(X5[3],40,"led","LED","I2C1"),
   (X5[4],40,"knob","pot","I2C2")]),
 ("P3 — displays  ·  J_I2C2 + J_I2C1", 4, [
   (34.0,19.05,"oled","SSD1306 · mux","I2C2"),(73.0,19.05,"oled","SSD1306 · mux","I2C2"),
   (112.0,19.05,"oled","SSD1306 · direct","I2C1")]),
 ("P4 — ShiftBus  ·  J_SR", 4, [
   (30.0,19.05,"knob","encoder","J_SR"),(62.0,19.05,"tog","ON-OFF-ON","J_SR"),
   (92.0,19.05,"led","","J_SR"),(102.0,19.05,"led","","J_SR"),
   (112.0,19.05,"led","","J_SR"),(122.0,19.05,"led","'595 LEDs","J_SR")]),
]
BEHIND = ["12 V LED string — Dimmer (board A), behind P1",
          "12 V LED string — Dimmer (board B), behind P2",
          "'165 home microswitch — behind the X27 it homes, P2",
          "TCA9548A mux @0x70 — behind P3",
          "MCP23017 / ADS1115 / DRV8833 modules, '165+'595 perfboard"]
FRAME = ["M5 socket cap \u2014 \u00d85.6 clearance, \u00d88.5 head. M6 heads collide on the 4U rows (1 pitch apart)",
         "Screw length \u2264 plate thickness + 5 mm (M5\u00d78 for a 3 mm plate) \u2014 bracket flange runs behind the rail",
         "Frame holes \u00d84.7 M5 self-tap, every half-unit row 1.5\u201318.5, both columns",
         "Free rows for the stand brackets: 3.5 and 5.5 (top), 15.5 and 16.5 (bottom)"]
ABSENT = ["AngleSensorInput (#294) — needs a magnet knob + jig; own fixture, not a plate station",
          "ServoMotor (#132) and 28BYJ-48 — no firmware yet; reserved",
          "IntegerOutput — no hardware, logs CANOPY_POS to DiagSerial"]
ALT = ["board A alt — SwitchWithCover2Pos (#293) on the MCP 2-pos toggle, same pin",
       "board B alt — StepPattern::FULL_4STATE on the GPIO X27, same motor"]

LX, TOP = 200.0, 42.0
o=[]; a=o.append
H = TOP + 20*PITCH + 46
a('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 %.1f" width="1180" '
  'font-family="Helvetica,Arial,sans-serif">'%H)
a('<style>.pl{fill:#f7f5f0;stroke:#2b2b2b;stroke-width:0.6}'
  '.stud{fill:#fff;stroke:#2b2b2b;stroke-width:0.45}'
  '.grid{stroke:#c9c2b4;stroke-width:0.18;stroke-dasharray:1.2 1.2}'
  '.t{font-size:3.1px;fill:#111;font-weight:bold}.s{font-size:2.6px;fill:#5a5a5a}'
  '.lb{font-size:2.5px}.h{font-size:5.4px;fill:#111;font-weight:bold}'
  '.lh{font-size:3.4px;fill:#111;font-weight:bold}.n{font-size:2.7px;fill:#444}'
  '.fr{font-size:2.6px;fill:#b03030}.dim{stroke:#9a7b2f;stroke-width:0.3}.dimt{font-size:2.6px;fill:#9a7b2f}</style>')
a('<rect width="400" height="%.1f" fill="#fff"/>'%H)
a('<rect x="10" y="32" width="166.05" height="210.5" rx="2" fill="none" stroke="#b03030" stroke-width="0.7"/>')
a('<rect x="33" y="52" width="120.05" height="170.5" fill="none" stroke="#b03030" stroke-width="0.4" stroke-dasharray="2 1.6"/>')
a('<text x="10" y="30" class="fr">printed frame 166.05 \u00d7 210.5 \u00d7 5 \u2014 stack inset 10 mm</text>')
a('<text x="33" y="226.5" class="fr">dashed = rear window \u2014 anything protruding behind a panel must fit inside</text>')
a('<text x="20" y="13" class="h">#291 soak rig — 20-unit frame</text>')
a('<text x="20" y="20.5" class="s">4 panels · 20 mounting positions · 190.50 mm · '
  '22 cutouts, 19 face stations</text>')
a('<text x="20" y="26" class="s">Cutout diameters are NOT specified — every opening below is '
  'drawn at a plausible size only. Toggles at 12 mm are the one documented figure.</text>')

y = TOP
for title,n,feats in PANELS:
    h=n*PITCH
    a('<rect x="20" y="%.2f" width="%.2f" height="%.2f" class="pl"/>'%(y,W,h))
    k=1
    while k*PITCH < h-0.01:
        a('<line x1="20" y1="%.2f" x2="%.2f" y2="%.2f" class="grid"/>'%(y+k*PITCH,20+W,y+k*PITCH)); k+=1
    for ry in (1.5*PITCH, h-1.5*PITCH):
        for sx in STUD_X:
            a('<circle cx="%.2f" cy="%.2f" r="%.2f" class="stud"/>'%(20+sx,y+ry,STUD_D/2))
    a('<text x="20" y="%.2f" class="t">%s</text>'%(y-1.7,title))
    a('<text x="%.2f" y="%.2f" class="s">%dU · %.2f mm</text>'%(20+W-30,y-1.7,n,h))
    for fx,fy,kind,lab,leg in feats:
        X,Y=20+fx,y+fy; c=LEG[leg][0]
        if kind=="oled":
            a('<rect x="%.2f" y="%.2f" width="26" height="8" rx="0.8" fill="%s" fill-opacity="0.18" stroke="%s" stroke-width="0.5"/>'%(X-13,Y-4,c,c)); dy=8.6
        else:
            r=R[kind]
            a('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s" fill-opacity="0.18" stroke="%s" stroke-width="0.5"/>'%(X,Y,r,c,c)); dy=r+3.1
        a('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.25"/>'%(X-2.5,Y,X+2.5,Y,c))
        a('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.25"/>'%(X,Y-2.5,X,Y+2.5,c))
        if lab: a('<text x="%.2f" y="%.2f" class="lb" fill="%s" text-anchor="middle">%s</text>'%(X,Y+dy,c,lab))
    y += h
a('<line x1="20" y1="%.2f" x2="%.2f" y2="%.2f" class="dim"/>'%(TOP-9,20+W,TOP-9))
a('<text x="%.2f" y="%.2f" class="dimt" text-anchor="middle">146.05 mm — studs 136.525 ctr, '
  'Ø6.6, rows at 1.5 and N−1.5 units</text>'%(20+W/2,TOP-10.3))
a('<text x="20" y="%.2f" class="s">stack 20 units = 190.50 mm = 7.50 in</text>'%(y+4.5))

def block(ly, head, items, chips=None):
    a('<text x="%.1f" y="%.1f" class="lh">%s</text>'%(LX,ly,head)); ly+=5.2
    if chips:
        for key,(c,lab) in chips:
            a('<circle cx="%.1f" cy="%.1f" r="2.6" fill="%s" fill-opacity="0.18" stroke="%s" stroke-width="0.5"/>'%(LX+2.6,ly-1,c,c))
            a('<text x="%.1f" y="%.1f" class="n" fill="%s">%s</text>'%(LX+8,ly,c,lab)); ly+=5.4
    for it in items:
        a('<text x="%.1f" y="%.1f" class="n">• %s</text>'%(LX,ly,it)); ly+=4.6
    return ly+4.5

ly = TOP-10
ly = block(ly, "Harness leg — colour", [], chips=list(LEG.items()))
a('<text x="%.1f" y="%.1f" class="lh">Marker shape</text>'%(LX,ly)); ly+=5.4
for kind,lab in (("knob","knob — pot, encoder, rotary"),("tog","toggle"),("push","momentary"),
                 ("led","LED"),("gauge","X27 gauge"),("oled","SSD1306 OLED")):
    if kind=="oled":
        a('<rect x="%.1f" y="%.1f" width="7" height="2.8" rx="0.4" fill="#555" fill-opacity="0.16" stroke="#555" stroke-width="0.4"/>'%(LX,ly-2.6))
    else:
        rr=min(R[kind],3.0)
        a('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#555" fill-opacity="0.16" stroke="#555" stroke-width="0.4"/>'%(LX+3.5,ly-1.2,rr))
    a('<text x="%.1f" y="%.1f" class="n">%s</text>'%(LX+10,ly,lab)); ly+=5.0
ly+=3
ly = block(ly, "Frame + fastener", FRAME)
ly = block(ly, "Behind the plate — no cutout", BEHIND)
ly = block(ly, "Not on the faceplate", ABSENT)
ly = block(ly, "Alternate firmware builds", ALT)
a('</svg>')
open("rig-20N-layoutB.svg","w").write("\n".join(o))
u=sum(n for _,n,_ in PANELS); c=sum(len(f) for _,_,f in PANELS)
print("layout B: %d panels, %d units (%.2f mm), %d cutouts"%(len(PANELS),u,u*PITCH,c))
