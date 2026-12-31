# -*- coding: utf-8 -*-
"""Rough faceplate breakout for the #291 soak rig. Units = mm, 1 SVG unit = 1 mm."""
W, STUD_X, STUD_D, U = 146.05, (4.76, 141.29), 6.6, 9.525

# control = (x, y, kind, dia, label, binding)
P = [
 ("P1","GPIO  → J11  (board A)",6,"A",[
   (24.34,20,"knob",None,"pot","LIGHT_INT_INSTR"),
   (48.68,20,"knob",None,"rotary + ladder","TACAN_CHAN_MAJ  16-pos"),
   (73.03,20,"knob",None,"encoder","LIGHT_INT_BRIGHT  DIR"),
   (97.37,20,"push",None,"momentary","MASTER_TEST"),
   (121.71,20,"led",None,"LED","caution bit"),
 ]),
 ("P2","MCP23017  → J_I2C1  (board A)",6,"A",[
   (29.21,20,"knob",None,"encoder","ARC51_FREQ_1MHZ"),
   (58.42,20,"tog",12.0,"2-pos toggle  (also #293)","LIGHT_EXT_ANTICOLL  / ARM_STATION1+2"),
   (87.63,20,"knob",None,"5-pos rotary","NAV_SEL  8-state"),
   (116.84,20,"led",None,"LED","caution bit"),
 ]),
 ("P3","ADS1115  → J_I2C2  (board A)",4,"A",[
   (48.68,16,"knob",None,"pot","LIGHT_INT_FLOOD_WHT"),
   (97.37,16,"knob",None,"AS5600 knob","GUNSIGHT_KNB  #294"),
 ]),
 ("P4","Gauges + direct OLED  → J11 + J_I2C1  (board B)",8,"B",[
   (48.68,22,"gauge",None,"X27.589  GPIO","CANOPY_POS"),
   (97.37,22,"gauge",None,"X27.589  MCP port","EXT_HOOK"),
   (73.03,56,"oled",None,"SSD1306  direct @0x3C","LIGHT_INT_INSTR = sync target"),
 ]),
 ("P5","ShiftBus  → J_SR  (board B)",6,"B",[
   (30.0,24,"gauge",None,"X27.589  '595","D_FLAPS_IND"),
   (78.0,16,"knob",None,"encoder","DEST_LAT_KNB"),
   (112.0,16,"tog",12.0,"ON-OFF-ON","LIGHT_EXT_NAV  3-state"),
   (72.0,42,"led",None,"",""),(86.0,42,"led",None,"",""),
   (100.0,42,"led",None,"",""),(114.0,42,"led",None,"'595 LEDs","caution bits"),
 ]),
 ("P6","Muxed displays  → J_I2C2  (board B)",4,"B",[
   (48.68,16,"oled",None,"SSD1306  behind mux","CANOPY_POS"),
   (97.37,16,"oled",None,"SSD1306  behind mux","EXT_HOOK"),
 ]),
]
BEHIND = {"P4":"behind: home microswitch (HomeMode::SENSOR, wired to the '165)  ·  J_BL1 12 V LED string — Dimmer → LIGHT_INT_INSTR   [sync pair B]  ·  MCP23017 @0x20",
          "P6":"behind: TCA9548A mux @0x70 — both OLEDs on its channels",
          "P2":"behind: MCP23017 module on standoffs",
          "P3":"behind: ADS1115 module on standoffs",
          "P5":"behind: '165 / '595 perfboard",
          "P1":"behind: J_BL1 12 V LED string — Dimmer → LIGHT_INT_INSTR   [sync pair A]"}

COLX={"A":20.0,"B":240.0}; GAP=22.0; TOP=50.0
PLACE={}; y={"A":TOP,"B":TOP}
for key,title,n,board,ctl in P:
    h=n*U; PLACE[key]=(COLX[board],y[board],h,title,n,board,ctl); y[board]+=h+GAP

o=[]; a=o.append
HGT=max(y.values())+70
a('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 %.1f" width="1240" '
  'font-family="Helvetica,Arial,sans-serif">'%HGT)
a('<style>.pl{fill:#f7f5f0;stroke:#2b2b2b;stroke-width:0.6}'
  '.stud{fill:#fff;stroke:#2b2b2b;stroke-width:0.45}'
  '.cut{fill:#dfe9f3;stroke:#1d4e74;stroke-width:0.45}'
  '.cutx{fill:none;stroke:#1d4e74;stroke-width:0.25}'
  '.grid{stroke:#c9c2b4;stroke-width:0.18;stroke-dasharray:1.2 1.2}'
  '.t{font-size:3px;fill:#2b2b2b}.ti{font-size:4.2px;fill:#111;font-weight:bold}'
  '.s{font-size:2.5px;fill:#5a5a5a}.d{font-size:2.3px;fill:#1d4e74}'
  '.bind{font-size:2.5px;fill:#7a4b16;font-weight:bold}'
  '.bh{font-size:2.4px;fill:#6b6b6b;font-style:italic}'
  '.h{font-size:6px;fill:#111;font-weight:bold}'
  '.dim{stroke:#9a7b2f;stroke-width:0.3}.dimt{font-size:2.6px;fill:#9a7b2f}</style>')
a('<rect width="420" height="%.1f" fill="#fff"/>'%HGT)
a('<text x="20" y="13" class="h">#291 soak rig — rough faceplate breakout</text>')
a('<text x="20" y="21" class="s">24 classes, 24 stations. Dzus grid to scale and settled: 146.05 mm wide, '
  'stud centres 136.5 mm apart, 9.525 mm pitch, 1.59 mm plate.</text>')
a('<text x="20" y="27" class="s">Cutout Ø all TBD — mechanical-standards.md does not set them '
  'yet. Positions are a starting arrangement, not a spec. Toggles 12 mm is the one documented size.</text>')
a('<text x="20" y="33" class="bind">Brown = DCS binding, picked for reach: lighting works cold and '
  'parked, confirmed in cockpit or F2. Only the two radio/doppler encoders need the set powered.</text>')
a('<text x="20" y="44" class="ti">Board A — 0.1.0  (assembled)</text>')
a('<text x="240" y="44" class="ti">Board B — 0.2.0  (on order)</text>')

for key,(x0,y0,h,title,n,board,ctl) in PLACE.items():
    a('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="1.2" class="pl"/>'%(x0,y0,W,h))
    k=1
    while k*U<h-0.01:
        a('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="grid"/>'%(x0,y0+k*U,x0+W,y0+k*U)); k+=1
    rows=[U,h-U] if h<=6*U else [U,h/2,h-U]
    for ry in rows:
        for sx in STUD_X:
            a('<circle cx="%.2f" cy="%.2f" r="%.2f" class="stud"/>'%(x0+sx,y0+ry,STUD_D/2))
    a('<text x="%.2f" y="%.2f" class="t">%s</text>'%(x0,y0-4.4,title))
    a('<text x="%.2f" y="%.2f" class="s">%d units · %.2f × %.2f mm</text>'%(x0,y0-1.1,n,W,h))
    if key in BEHIND:
        a('<text x="%.2f" y="%.2f" class="bh">%s</text>'%(x0,y0+h+3.6,BEHIND[key]))
    for cx,cy,kind,dia,lab,bind in ctl:
        X,Y=x0+cx,y0+cy
        if kind=="oled":
            a('<rect x="%.2f" y="%.2f" width="26" height="8" rx="0.8" class="cut"/>'%(X-13,Y-4)); dy=10
        elif kind=="gauge":
            a('<circle cx="%.2f" cy="%.2f" r="14" class="cut"/>'%(X,Y))
            a('<circle cx="%.2f" cy="%.2f" r="1.2" class="cutx"/>'%(X,Y)); dy=19
        elif kind=="guard":
            a('<rect x="%.2f" y="%.2f" width="15" height="20" rx="1.5" class="cut"/>'%(X-7.5,Y-10))
            a('<circle cx="%.2f" cy="%.2f" r="5.5" class="cutx"/>'%(X,Y)); dy=14
        elif kind=="led":
            a('<circle cx="%.2f" cy="%.2f" r="2.5" class="cut"/>'%(X,Y)); dy=7
        elif kind=="tog":
            a('<circle cx="%.2f" cy="%.2f" r="%.2f" class="cut"/>'%(X,Y,dia/2)); dy=10
        elif kind=="push":
            a('<circle cx="%.2f" cy="%.2f" r="6" class="cut"/>'%(X,Y)); dy=10
        else:
            a('<circle cx="%.2f" cy="%.2f" r="7.5" class="cut"/>'%(X,Y))
            a('<circle cx="%.2f" cy="%.2f" r="3.5" class="cutx"/>'%(X,Y)); dy=11.5
        a('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="cutx"/>'%(X-3,Y,X+3,Y))
        a('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="cutx"/>'%(X,Y-3,X,Y+3))
        if lab:
            a('<text x="%.2f" y="%.2f" class="t" text-anchor="middle">%s</text>'%(X,Y+dy,lab))
            a('<text x="%.2f" y="%.2f" class="d" text-anchor="middle">%s</text>'
              %(X,Y+dy+3.1,("Ø%.1f"%dia) if dia else "Ø TBD"))
        if bind:
            a('<text x="%.2f" y="%.2f" class="bind" text-anchor="middle">%s</text>'%(X,Y+dy+6.3,bind))

x0,y0,h,_,_,_,_=PLACE["P1"]
a('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="dim"/>'%(x0,y0-9.5,x0+W,y0-9.5))
a('<text x="%.2f" y="%.2f" class="dimt" text-anchor="middle">146.05 mm — studs 136.5 ctr, '
  'Ø6.6</text>'%(x0+W/2,y0-10.8))

ny=max(y.values())+2
a('<text x="20" y="%.1f" class="ti">Notes</text>'%ny)
for i,t in enumerate([
 "One panel per harness leg, so each carries a single connector tail. Wires route to whichever "
 "board owns the connector — panel grouping and board split are independent.",
 "MASTER_TEST lights the caution ladder (one word at 0x845c, a mask per lamp), so one press drives "
 "the GPIO, MCP and '595 LEDs together. Verify the mod does this on the first run.",
 "Home microswitch is not a faceplate feature — it mounts behind the X27 it homes on P4, wired to "
 "board B's '165.",
 "Every panel is buildable now. Pending is the hookup: board B has nothing to plug into until the "
 "Rev 2 boards are assembled, and the guarded toggle and angle knob have no firmware until "
 "#293 / #294 land.",
 "No guarded switch is fitted: SwitchWithCover2Pos (#293) takes a single pin and fakes the cover in firmware, so it is the same input as Switch2Pos. The MCP 2-pos toggle carries both classes, one reflash apart.",
 "Three X27.589 — one per backend. MCP is the only config that ships (APN-153 DRIFT, slow needle). '595 proves the fast path (1,137 steps/s, #197 g2) that no board uses yet. Direct GPIO has no consumer — kept as a baseline that isolates StepperMotor from expander faults, and first to cut if board B needs those J11 pins.",
 "Direct OLED is on J_I2C1, not J_I2C2: hardware-standards.md forbids a bare 0x3C device on a trunk that also carries 0x3C behind a mux (shadowed while a channel is open). J_I2C1 holds only the MCP23017 @0x20.",
 "Sync pair: one 12 V string per board on J_BL1, both bound to LIGHT_INT_INSTR, which board A's pot drives. Both nodes receive the same broadcast and must track — divergence is a decode or timing fault. J_BL2 unused on both boards.",
 "Reserved for later: a servo (#132) and a 28BYJ-48 bolt on as another Dzus-width panel when "
 "those tickets land. Keep one timer-capable J11 pin and some '595 outputs free.",
]):
    a('<text x="20" y="%.1f" class="s">• %s</text>'%(ny+6.5+i*5.0,t))
a('</svg>')
open("rig-faceplate-layout.svg","w").write("\n".join(o))
tot=sum(len(c) for _,_,_,_,c in P)
print("stations drawn: %d  (+ J_BL1 string, behind P1) = %d"%(tot,tot+1))
for k,(x0,y0,h,t,n,b,c) in PLACE.items(): print("  %s %s %du %.2fx%.2f  %d"%(k,b,n,W,h,len(c)))
