# -*- coding: utf-8 -*-
"""#291 soak rig — parametric faceplate geometry + geometry checker.

Single source of truth for the four faceplates. Everything derives from the three
spreadsheet parameters (PITCH, WIDTH, units N); no literal 4.7625 / 136.525 anywhere.

Panel-local station coordinates are kept in the SVG convention (origin = panel TOP-LEFT,
y down) because that is how work/291/gen_rig_20N_B.py was drawn. `fc_xy()` converts to the
FreeCAD convention used by the #334 panel blank (origin = panel CENTRE, y up), which is
what the ControlPoints sketch needs.

Cutout diameters are deliberately None until the real parts are measured. The checker
reports what it cannot check and prints the diameter budget each station has.
"""

# ---------------------------------------------------------------- firm geometry
# docs/hardware/mechanical-standards.md (PR #323) + #334. Exact inch fractions.
PITCH      = 9.525            # 3/8"  vertical fastener pitch
WIDTH      = 146.05           # 5-3/4" panel width
INSET      = PITCH / 2        # 3/16" — derived, never typed
STUD_X     = (round(INSET, 4), round(WIDTH - INSET, 4))   # 4.7625, 141.2875
STUD_SPAN  = round(WIDTH - PITCH, 4)       # 136.525
E_ROW      = 1.5              # outermost stud row, in units from the panel's own edge
N_MIN      = 4                # N=3 collapses to one stud per side (#334)

# Fastener: M5 socket cap (#334). NOT M6 — Ø10 head collides on 4U rows.
HOLE_D, HEAD_D = 5.6, 8.5
HOLE_R, HEAD_R = HOLE_D / 2, HEAD_D / 2

# The panel is a THREE-LAYER laminate (user, 2026-10-17): 1/16" + 1/8" + 1/8".
# Layer ORDER is not yet confirmed - which face is the 1/16" is still open.
# First two are GLUED into one faceplate laminate; the third is a separate back plate.
LAYERS     = (("face", 1.5875), ("mid", 3.175), ("back", 3.175))
BONDED     = ("face", "mid")          # cut separately, then bonded -> 4.7625 mm
LAMINATE_T = round(1.5875 + 3.175, 4)          # 4.7625 mm - what a bushing sees if it mounts
                                      # to the faceplate only, not through the back
PLATE_T    = round(sum(t for _, t in LAYERS), 4)   # 7.9375 mm total stack
# Rule: screw length <= plate + 5. 7.9375 + 5 = 12.9375 -> M5x12 is the largest
# standard length that obeys it. M5x8 (the old 3 mm figure) engages 0.06 mm of frame.
SCREW_LEN  = 12.0
CORNER_R   = 1.5875

# ---------------------------------------------------------------- printed frame
FRAME_W, FRAME_H, FRAME_T = 166.05, 210.5, 5.0
FRAME_INSET   = 10.0          # stack sits this far in from every outer frame edge
FRAME_HOLE_D  = 4.7           # M5 self-tap
FRAME_ROWS    = [1.5 + k for k in range(18)]       # 1.5 .. 18.5

# Rear window, in STACK coordinates (x from stack left, y from stack top).
REAR_X_INSET  = 13.0          # bracket flange runs behind the whole rail
REAR_Y_INSET  = 10.0          # top/bottom frame bars

MIN_WEB = 1.0                 # minimum material between two cutouts

# ---------------------------------------------------------------- the stack
# Order is top -> bottom, as drawn in gen_rig_20N_B.py.
# station: (fx, fy, kind, label, leg)   fx/fy from the panel's TOP-LEFT corner.
#
# *** THE fx/fy BELOW ARE PROVISIONAL. ***
# They are inherited from work/291/rig-20N-layoutB.svg, which is an indicative
# reference drawing, not a source of truth. The real positions come from laying the
# real parts out by hand. Replace them, then re-run check_rig_geom.py: it will test
# the new positions against stud heads, plate edges, neighbour webs and the rear
# window. What is NOT provisional is everything above this line - panel outline,
# stud grid, frame and rear window all come from mechanical-standards.md and #334.
X5 = tuple(round(WIDTH * (i + 1) / 6, 2) for i in range(5))   # 24.34 .. 121.71

PANELS = [
    ("P2_gauges", 6, [
        ( 36.50, 28.60, "gauge", "X27 · GPIO",  "J11"),
        ( 73.03, 28.60, "gauge", "X27 · MCP",   "I2C1"),
        (109.50, 28.60, "gauge", "X27 · '595",  "J_SR"),
    ]),
    ("P1_boardA", 6, [
        (X5[0], 16.00, "knob", "pot",           "J11"),
        (X5[1], 16.00, "knob", "ladder rotary", "J11"),
        (X5[2], 16.00, "knob", "encoder",       "J11"),
        # ONE 16 mm hole carrying TWO stations: the momentary (ActionButton /
        # Switch2Pos) and an independently driven status LED off the caution ladder.
        # Replaced the separate momentary + J11 LED cutouts (user, via milestone-7
        # session, 2026-10-15). X5[4] is now free: re-space row 1 to four across, or
        # leave the slot empty - that is a placement call, so it is left as-is here.
        (X5[3], 16.00, "pushlit", "R16-503 illum", "J11"),
        (X5[0], 40.00, "knob", "encoder",       "I2C1"),
        (X5[1], 40.00, "tog",  "2-pos",         "I2C1"),
        (X5[2], 40.00, "knob", "5-pos",         "I2C1"),
        (X5[3], 40.00, "led",  "LED",           "I2C1"),
        (X5[4], 40.00, "knob", "pot",           "I2C2"),
    ]),
    ("P3_displays", 4, [
        # UNRESOLVED - which trunk carries the mux is not settled. Nothing is built:
        # the Rev 2 board has not arrived, and all three sources are specs written at
        # different times that disagree.
        #   SoakRig/BoardB/src/main.cpp:32-34 (untracked) : mux I2C1, bare 0x3C I2C2
        #   #291 body ("The direct OLED sits on J_I2C1")   : mux I2C2, bare 0x3C I2C1
        #   gen_rig_20N_B.py LEG dict                      : same as #291
        # Set to the firmware's version below on the milestone-7 session's say-so, but
        # that is a preference, not a verified fact. Harmless either way for this file:
        # the leg is a label, it drives no geometry. Confirm at bring-up.
        ( 34.00, 19.05, "oled", "SSD1306 · mux",    "I2C1"),
        ( 73.00, 19.05, "oled", "SSD1306 · mux",    "I2C1"),
        (112.00, 19.05, "oled", "SSD1306 · direct", "I2C2"),
    ]),
    ("P4_shiftbus", 4, [
        ( 30.00, 19.05, "knob", "encoder",   "J_SR"),
        ( 62.00, 19.05, "tog",  "ON-OFF-ON", "J_SR"),
        ( 92.00, 19.05, "led",  "'595 LED1", "J_SR"),
        (102.00, 19.05, "led",  "'595 LED2", "J_SR"),
        (112.00, 19.05, "led",  "'595 LED3", "J_SR"),
        (122.00, 19.05, "led",  "'595 LED4", "J_SR"),
    ]),
]

# ------------------------------------------------- parts (work/291/CUTOUT-SPEC.md)
# Established 2026-10-25 from DAIER/Juken/Alpha datasheets + verified test cuts.
#   cut    panel hole: Ø, or (w,h) for a rectangle
#   front  largest diameter ON the face (bezel/knob) - drives face-side spacing
#   body   behind-panel bounding (w,h)
#   off    body centre offset from the HOLE centre (dx,dy) - X27 only, 6.0 mm
#   depth  behind the mounting face, excluding terminals
#   key    locating feature
V, D = "verified cut", "datasheet"
PARTS = {
 "pot_enc": dict(bush=None, cut=7.2,  front=None, body=(11.0,11.0), off=(0,0), depth=None,
                 key="vertical key 1.2 x 2.6", src="M7x0.75 - LADDER 7.0/7.2/7.4, 7.2 assumed"),
 "sr26":    dict(cut=9.75, front=None, body=(27.8,27.8), off=(0,0), depth=18.3,
                 bush=8.0, key="key pin Ø3.1 at 9.5 (hole Ø3.2)", src=V+" - M9.3x0.75 NOT M10"),
 "sr16":    dict(cut=9.0,  front=None, body=(16.0,16.0), off=(0,0), depth=26.2,
                 bush=4.6, key="slot 2.1 x 1.0 at 7.5", src=D),
 "r16503":  dict(cut=15.8, front=18.0, body=(18.0,18.0), off=(0,0), depth=24.0,
                 key="none - round", src=V+" - bezel Ø18.0, +terminals behind"),
 "toggle":  dict(cut=12.0, front=None, body=None, off=(0,0), depth=None,
                 key="Ø3.2 at 9.5", src=D+" - Ø12.6/Toggle12 WITHDRAWN"),
 "led":     dict(cut=8.0,  front=None, body=None, off=(0,0), depth=18.0,
                 key="none", src="LADDER 7.8/8.0/8.2, 8.0 assumed"),
 "x27":     dict(cut=4.6,  front=None, body=(31.7,30.4), off=(0.0,6.0), depth=9.0,
                 key="2 x Ø1.85 pegs", src=D+" - shaft 6.0 OFF-CENTRE; dial is ours to draw"),
 "oled":    dict(bush=None, cut=None, front=None, body=(38.0,12.0), off=(0,0), depth=None,
                 key="none", src="38x12 rear clearance; GLASS WINDOW not measured"),
}

# Which part sits at each station, by (panel, label).
PART_OF = {
 ("P2_gauges","X27 · GPIO"):"x27", ("P2_gauges","X27 · MCP"):"x27",
 ("P2_gauges","X27 · '595"):"x27",
 ("P1_boardA","pot"):"pot_enc", ("P1_boardA","ladder rotary"):"sr26",
 ("P1_boardA","encoder"):"pot_enc", ("P1_boardA","R16-503 illum"):"r16503",
 ("P1_boardA","2-pos"):"toggle", ("P1_boardA","5-pos"):"sr16",
 ("P1_boardA","LED"):"led",
 ("P3_displays","SSD1306 · mux"):"oled", ("P3_displays","SSD1306 · direct"):"oled",
 ("P4_shiftbus","encoder"):"pot_enc", ("P4_shiftbus","ON-OFF-ON"):"toggle",
 ("P4_shiftbus","'595 LED1"):"led", ("P4_shiftbus","'595 LED2"):"led",
 ("P4_shiftbus","'595 LED3"):"led", ("P4_shiftbus","'595 LED4"):"led",
}
def part_at(panel, label):
    return PARTS.get(PART_OF.get((panel, label)))

# ---------------------------------------------------------------- derived helpers
def height(n):
    return n * PITCH

def stud_rows_local(n):
    """Stud row y positions from the panel's own top edge."""
    return (E_ROW * PITCH, (n - E_ROW) * PITCH)

def studs_local(n):
    return [(x, y) for y in stud_rows_local(n) for x in STUD_X]

def stack_offsets():
    """Cumulative y offset (mm) of each panel's top edge from the stack top."""
    out, y = [], 0.0
    for name, n, _ in PANELS:
        out.append((name, n, y))
        y += height(n)
    return out, y

def fc_xy(fx, fy, n):
    """SVG top-left coords -> FreeCAD centre-origin coords (y up)."""
    return (round(fx - WIDTH / 2, 4), round(height(n) / 2 - fy, 4))

def rear_window_stack():
    _, total = stack_offsets()
    return (REAR_X_INSET, WIDTH - REAR_X_INSET, REAR_Y_INSET, total - REAR_Y_INSET)
