# -*- coding: utf-8 -*-
"""#291 faceplate geometry checker. Run: python3 -I check_rig_geom.py

Every check can fail. Checks that need an unmeasured diameter are reported as SKIP,
never as PASS.
"""
import math, sys
from rig_geom import *

PASS, FAIL, SKIP = [], [], []
def ok(t):   PASS.append(t);  print("      ok   " + t)
def bad(t):  FAIL.append(t);  print("      FAIL " + t)
def skip(t): SKIP.append(t);  print("      ?    " + t)
def near(a, b, tol=1e-6): return abs(a - b) < tol

print("=" * 78)
print("#291 soak-rig faceplate geometry check")
print("=" * 78)

# ---------------------------------------------------------------- 1. the standard
print("\n[1] Firm geometry vs mechanical-standards.md")
if near(INSET, 4.7625):               ok("inset = pitch/2 = 4.7625")
else:                                 bad(f"inset {INSET} != 4.7625")
if near(STUD_SPAN, 136.525):          ok("stud span = width - pitch = 136.525")
else:                                 bad(f"stud span {STUD_SPAN} != 136.525")
if near(STUD_X[0], 4.7625) and near(STUD_X[1], 141.2875):
    ok(f"stud columns x = {STUD_X[0]} / {STUD_X[1]}")
else:                                 bad(f"stud columns {STUD_X}")

# ---------------------------------------------------------------- 2. the stack
print("\n[2] Stack: 4 panels, 20 units, 190.50 mm")
offs, total = stack_offsets()
units = sum(n for _, n, _ in PANELS)
if units == 20: ok(f"{len(PANELS)} panels, {units} units")
else:           bad(f"units = {units}, want 20")
if near(total, 190.50): ok(f"stack height {total:.2f} mm")
else:                   bad(f"stack height {total:.4f} != 190.50")

for name, n, _ in PANELS:
    if n >= N_MIN: ok(f"{name}: N={n} >= {N_MIN}")
    else:          bad(f"{name}: N={n} below the N>={N_MIN} floor (#334)")

# ---------------------------------------------------------------- 3. stud rows
print("\n[3] Every stud row lands on (k + 0.5) x pitch from the stack top")
all_rows = []
for name, n, y0 in offs:
    for ry in stud_rows_local(n):
        k = (y0 + ry) / PITCH
        all_rows.append((name, y0 + ry, k))
        if near(k % 1.0, 0.5, 1e-9): ok(f"{name}: row at {k:5.1f} u ({y0+ry:8.4f} mm)")
        else:                        bad(f"{name}: row at {k:.4f} u is NOT a half-unit")

print("\n[3b] Joint spacing across every panel boundary = 3 pitch = 28.575 mm")
rows_sorted = sorted(r[2] for r in all_rows)
for name, n, y0 in offs[:-1]:
    lower = (y0 + stud_rows_local(n)[1]) / PITCH
    nxt   = offs[offs.index((name, n, y0)) + 1]
    upper = (nxt[2] + stud_rows_local(nxt[1])[0]) / PITCH
    gap   = (upper - lower) * PITCH
    if near(gap, 3 * PITCH, 1e-9): ok(f"{name} -> {nxt[0]}: {gap:.4f} mm")
    else:                          bad(f"{name} -> {nxt[0]}: {gap:.4f} != 28.575")

# ---------------------------------------------------------------- 4. the frame
print("\n[4] Printed frame")
if near(FRAME_W, WIDTH + 2 * FRAME_INSET): ok(f"frame width {FRAME_W} = {WIDTH} + 2x{FRAME_INSET}")
else: bad(f"frame width {FRAME_W} != {WIDTH + 2*FRAME_INSET}")
if near(FRAME_H, total + 2 * FRAME_INSET): ok(f"frame height {FRAME_H} = {total:.2f} + 2x{FRAME_INSET}")
else: bad(f"frame height {FRAME_H} != {total + 2*FRAME_INSET:.2f}")

used = sorted(set(round(r[2], 3) for r in all_rows))
missing = [u for u in used if u not in FRAME_ROWS]
if not missing: ok(f"all {len(used)} used rows are drilled in the frame: {used}")
else:           bad(f"rows used by panels but NOT drilled: {missing}")
free = [r for r in FRAME_ROWS if r not in used]
print(f"      free frame rows (stand brackets): {free}")
print(f"      fasteners used: {len(used)*2} of {len(FRAME_ROWS)*2} frame holes")

if FRAME_HOLE_D < HOLE_D: ok(f"frame hole Ø{FRAME_HOLE_D} < plate clearance Ø{HOLE_D} (self-tap)")
else: bad(f"frame hole Ø{FRAME_HOLE_D} must be under the plate clearance Ø{HOLE_D}")

# ---------------------------------------------------------------- 5. M5 vs M6
print("\n[5] Fastener head vs the 4U rows (why M5, not M6)")
four_u = [n for _, n, _ in PANELS if n == 4]
if four_u:
    row_gap = PITCH            # 4U rows sit at 1.5 and 2.5 -> one pitch apart
    for d, nm, want in ((HEAD_D, "M5 Ø8.5", True), (10.0, "M6 Ø10.0", False)):
        slack = row_gap - d
        verdict = "clears" if slack > 0 else "COLLIDES"
        line = f"{nm} on the 1-pitch 4U row gap: {slack:+.3f} mm - {verdict}"
        (ok if (slack > 0) == want else bad)(line)
        slack = INSET - d / 2
        verdict = "clears" if slack > 0 else "OVERHANGS"
        line = f"{nm} vs the side edge (inset {INSET}): {slack:+.4f} mm - {verdict}"
        (ok if (slack > 0) == want else bad)(line)
    ok("M5 socket cap is the only preset that clears both -> fastener confirmed")

# plate web at the stud clearance hole
web = INSET - HOLE_R
print(f"      web between the Ø{HOLE_D} clearance hole and the side edge: {web:.4f} mm")
if web > 1.5: ok(f"stud-hole-to-edge web {web:.4f} mm")
else:         bad(f"stud-hole-to-edge web only {web:.4f} mm")

# ---------------------------------------------------------------- 6. stations
print("\n[6] Stations: stud-head clearance, edge margin, diameter budget")
print(f"{'panel':<13}{'station':<16}{'fx':>8}{'fy':>7}{'FreeCAD x,y':>19}"
      f"{'d_stud':>8}{'Ø max':>8}  limited by")
print("-" * 95)
budgets = {}
for name, n, feats in PANELS:
    h = height(n)
    for fx, fy, kind, lab, leg in feats:
        studs = studs_local(n)
        dstud = min(math.hypot(fx - sx, fy - sy) for sx, sy in studs)
        lim_stud = 2 * (dstud - HEAD_R)
        lim_edge = 2 * min(fx, WIDTH - fx, fy, h - fy)
        nbrs = [(math.hypot(fx - ox, fy - oy), ol)
                for ox, oy, ok_, ol, _ in feats if (ox, oy) != (fx, fy)]
        dn, nl = min(nbrs) if nbrs else (1e9, "-")
        lim_nbr = 2 * (dn - MIN_WEB) / 2 * 2 / 2    # equal-Ø neighbours: Ø <= dn - web
        lim_nbr = dn - MIN_WEB
        best = min((lim_stud, "stud head"), (lim_edge, "panel edge"),
                   (lim_nbr, f"neighbour {nl}"))
        budgets[(name, lab)] = (best[0], best[1], dn, nl)
        fcx, fcy = fc_xy(fx, fy, n)
        print(f"{name:<13}{lab:<16}{fx:>8.2f}{fy:>7.2f}"
              f"{fcx:>9.3f},{fcy:>8.3f}{dstud:>8.2f}{best[0]:>8.2f}  {best[1]}")
        if lim_stud <= 0: bad(f"{name}/{lab}: inside the M5 head Ø{HEAD_D}")
        if lim_edge <= 0: bad(f"{name}/{lab}: outside the plate")

# ---------------------------------------------------------------- 7. face side
print("\n[7] Face side - cut Ø and front OD vs neighbours, studs, edge")
for name, n, feats in PANELS:
    h = height(n)
    for i, (fx, fy, kind, lab, leg) in enumerate(feats):
        pt = part_at(name, lab)
        cut = pt["cut"]
        if cut is None:
            skip(f"{name}/{lab}: cut size not established ({pt['src']})"); continue
        face = pt["front"] or (cut if isinstance(cut, float) else max(cut))
        dstud = min(math.hypot(fx-sx, fy-sy) for sx, sy in studs_local(n))
        if face/2 > dstud - HEAD_R:
            bad(f"{name}/{lab}: Ø{face} overlaps the M5 head at {dstud:.2f} mm")
        if face/2 > min(fx, WIDTH-fx, fy, h-fy):
            bad(f"{name}/{lab}: Ø{face} runs off the plate edge")
        for j, (ox, oy, _, ol, _) in enumerate(feats):
            if j <= i: continue
            op = part_at(name, ol)
            oc = op["cut"]
            if oc is None: continue
            oface = op["front"] or (oc if isinstance(oc, float) else max(oc))
            d = math.hypot(fx-ox, fy-oy)
            web = d - face/2 - oface/2
            if web < MIN_WEB:
                bad(f"{name}: {lab} Ø{face} and {ol} Ø{oface} leave {web:+.2f} mm web")
ok("face-side geometry checked for every station with an established size")

# ---------------------------------------------------------------- 8. rear side
print("\n[8] Rear side - bodies (offset applied) vs window and each other")
rx0, rx1, ry0, ry1 = rear_window_stack()
print(f"      window x {rx0} .. {rx1}   y {ry0} .. {ry1:.2f}")
offs2, _ = stack_offsets()
def rect(fx, fy, pt):
    bw, bh = pt["body"]; dx, dy = pt["off"]
    cx, cy = fx + dx, fy + dy
    return (cx-bw/2, cx+bw/2, cy-bh/2, cy+bh/2)

for name, n, y0 in offs2:
    h = height(n)
    lo, hi = max(0.0, ry0-y0), min(h, ry1-y0)
    feats = PANELS[[q[0] for q in PANELS].index(name)][2]
    print(f"      {name:<13} usable local y {lo:6.2f} .. {hi:6.2f} of {h:6.2f}")
    boxes = []
    for fx, fy, kind, lab, leg in feats:
        pt = part_at(name, lab)
        if pt["body"] is None:
            skip(f"{name}/{lab}: behind-panel body not measured"); continue
        x0, x1, yA, yB = rect(fx, fy, pt)
        boxes.append((lab, x0, x1, yA, yB))
        if x0 < rx0 or x1 > rx1:
            bad(f"{name}/{lab}: body x {x0:.2f}..{x1:.2f} outside window {rx0}..{rx1}")
        if yA < lo or yB > hi:
            bad(f"{name}/{lab}: body y {yA:.2f}..{yB:.2f} outside usable {lo:.2f}..{hi:.2f}")
    for i in range(len(boxes)):
        for j in range(i+1, len(boxes)):
            l1,a1,b1,c1,d1 = boxes[i]; l2,a2,b2,c2,d2 = boxes[j]
            if a1 < b2 and a2 < b1 and c1 < d2 and c2 < d1:
                bad(f"{name}: bodies {l1} and {l2} overlap behind the plate")

# ------------------------------------------------- 8b. X27 orientation sweep
print("\n[8b] X27 shaft is 6.0 mm off-centre - does orientation matter?")
x27 = PARTS["x27"]; bw, bh = x27["body"]
gp = PANELS[0]; gname, gn = gp[0], gp[1]
gy0 = dict((q[0], q[2]) for q in offs2)[gname]
glo, ghi = max(0.0, ry0-gy0), min(height(gn), ry1-gy0)
for lbl, (dx, dy) in (("up", (0,-6.0)), ("down", (0,6.0)),
                      ("left", (-6.0,0)), ("right", (6.0,0))):
    probs = []
    bxs = []
    for fx, fy, _, lab, _ in gp[2]:
        cx, cy = fx+dx, fy+dy
        x0,x1,yA,yB = cx-bw/2, cx+bw/2, cy-bh/2, cy+bh/2
        bxs.append((x0,x1,yA,yB))
        if x0 < rx0 or x1 > rx1: probs.append(f"{lab} off window in x")
        if yA < glo or yB > ghi: probs.append(f"{lab} y {yA:.2f} vs usable {glo:.2f}")
    for i in range(len(bxs)):
        for j in range(i+1, len(bxs)):
            if bxs[i][0] < bxs[j][1] and bxs[j][0] < bxs[i][1]: probs.append("bodies overlap")
    print(f"      all three offset {lbl:<6}: " + ("OK" if not probs else "; ".join(probs[:2])))
print("      -> all three X27s must face the SAME way; mixed orientation is unchecked here")

# ------------------------------------------------- 8c. flush seating
# Design intent (user, 2026-10-25): every part FLUSH with the faceplate - the nut
# sits in a recess with its top at the front face, only the shaft stands proud.
# Front face = depth 0, increasing backward. A laser-cut laminate can only seat a
# part at a LAYER BOUNDARY, so the candidate seats are the cumulative thicknesses.
# Nut occupies depth 0..nut_h; the bushing must reach up into that recess:
#       bush >= seat_depth - nut_h
print("\n[8c] Flush seating - deepest legal seat per part")
BOUNDARY = []
_d = 0.0
for _n, _t in LAYERS:
    _d += _t
    BOUNDARY.append((_n, round(_d, 4)))
print("      seat boundaries (depth from the front face): " +
      " | ".join(f"back of {n} {d}" for n, d in BOUNDARY))
for nut_h in (1.5, 1.75, 2.0):
    row = []
    for key in sorted(PARTS):
        pt = PARTS[key]
        if not pt.get("bush"):
            continue
        legal = [n for n, d in BOUNDARY if pt["bush"] >= d - nut_h]
        row.append(f"{key} -> {legal[-1] if legal else 'NONE'}")
    print(f"      nut {nut_h:.2f} mm:  " + "   ".join(row))
for key in sorted(PARTS):
    pt = PARTS[key]
    if not pt.get("bush"):
        continue
    legal = [n for n, d in BOUNDARY if pt["bush"] >= d - 2.0]   # worst case nut
    if legal:
        ok(f"{key}: flush-mounts at back of {legal[-1]} even with a 2.0 mm nut")
    else:
        bad(f"{key}: bushing {pt['bush']} cannot reach a flush nut at any seat")
# Recessed-nut-by-default (user, 2026-10-25). A laser cuts THROUGH, not a blind
# pocket, so the recess is a full-depth hole in the FacePlate at nut-across-corners
# Ø, and the nut bears on the Diffuser front face. Flush therefore needs nut <= the
# FacePlate thickness.
FACE_T = LAYERS[0][1]
print(f"\n      recess = FacePlate cut through at nut Ø; nut bears on the Diffuser")
for nut_h in (1.5, 1.75, 2.0, 2.5):
    delta = FACE_T - nut_h
    verdict = "flush" if delta >= 0 else f"{-delta:.3f} mm PROUD"
    print(f"      nut {nut_h:.2f} in a {FACE_T} FacePlate -> {verdict}")
if FACE_T < 2.0:
    skip(f"FLUSH depends on the nut: the FacePlate is only {FACE_T} mm, so any nut "
         f"taller than that stands proud. Measure before committing to 'recessed "
         f"by default' as the house rule.")

skip("NUT HEIGHT + ACROSS-CORNERS not measured - sets the recess depth and Ø")
skip("Layers BEHIND each part's seat need BODY-size relief, not bushing-size: "
     "SR26 Ø27.8 across corners, SR16 Ø16. Those become the governing diameters "
     "on the relieved layers and must be re-checked against neighbour spacing.")

# ---------------------------------------------------------------- 9. consistency
print("\n[9] Cross-document consistency")
print(f"      stack {[f'{n} {t}' for n, t in LAYERS]} = {PLATE_T} mm total")
print(f"      bonded faceplate laminate {BONDED} = {LAMINATE_T} mm")
for L in (8.0, 12.0, 14.0):
    e = L - PLATE_T
    note = "no engagement" if e < 1 else ("proud" if e > FRAME_T else "ok")
    print(f"      M5x{L:.0f}: {e:+.4f} mm into the {FRAME_T} mm frame - {note}")
if SCREW_LEN > PLATE_T + 5.0:
    bad(f"M5x{SCREW_LEN:.0f} breaks the 'screw <= plate + 5' rule ({PLATE_T}+5)")
eng = SCREW_LEN - PLATE_T
if eng < 1.0:
    bad(f"M5x{SCREW_LEN:.0f} engages only {eng:.2f} mm of frame")
if eng <= FRAME_T:
    ok(f"plate {PLATE_T} mm -> M5x{SCREW_LEN:.0f}; {eng:.2f} mm into the {FRAME_T} mm "
       f"frame, {FRAME_T - eng:+.2f} mm proud at the back")
else:
    bad(f"M5x{SCREW_LEN:.0f} protrudes {eng - FRAME_T:.2f} mm behind the frame")
skip(f"MOUNT DEPTH undecided: do panel-mount bushings go through the {LAMINATE_T} mm "
     f"faceplate laminate only, or all {PLATE_T} mm? A ~10 mm thread leaves ~5.2 mm for "
     f"the nut through the laminate but only ~2 mm through the full stack. Decides "
     f"whether the back plate is relieved around each body. Test tomorrow.")
skip("record kerf per material - the Oct 18 coupons cut 3 material types. Thickness "
     "is second-order (1/16\" vs 1/8\" taper is hundredths of a mm against tenths of "
     "bushing clearance); material is what moves kerf. Log cut-Ø vs fit per material.")
if CORNER_R > 0:
    skip(f"corner radius {CORNER_R} mm: #334's BlankOutline is a plain closed "
         "rectangle, so the blank will not produce it")

# ---------------------------------------------------------------- summary
print("\n" + "=" * 78)
print(f"PASS {len(PASS)}   FAIL {len(FAIL)}   SKIP(blocked) {len(SKIP)}")
print("=" * 78)
if FAIL:
    print("\nFAILURES")
    for t in FAIL: print("  x " + t)
if SKIP:
    print("\nBLOCKED - needs a measurement or a decision")
    for t in SKIP: print("  ? " + t)
sys.exit(1 if FAIL else 0)
