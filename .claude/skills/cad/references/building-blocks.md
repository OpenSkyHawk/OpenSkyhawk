# CAD building blocks

Reusable shapes and preferences for panels, housings and small mechanisms. They came out of the
APN-153 knob and ARC-51 number wheel prototypes (December 2026), so use these sizes first instead
of working them out again. They apply in any CAD tool.

**How sure is each one?**

- **Proven**: printed and tried by the owner.
- **Drawn**: used in a finished design and checked in CAD or the slicer, but not tried in plastic.
- **Preference**: the owner's choice.

When a print settles a **Drawn** entry, change its label here and add the date. All sizes in mm.

## Defaults

| Topic | Preference |
|---|---|
| Making | Simple to print or laser-cut beats clever or fewer parts |
| Supports | Design them out. See [Printing without supports](#printing-without-supports) |
| Fasteners | Brass heat-set inserts wherever a screw enters a printed part. No self-tapping screws, except where a part is a throwaway |
| Printers | Bambu H2C and X1C, 0.4 nozzle, AMS. 0.2 layers for housings and multi-color parts. The H2C's swappable right side also has a 0.2 nozzle for finer detail and a 0.6 for larger parts |
| Print settings | The slicer's default profile. Don't build walls, infill, layer height or brim into a print file. If a part needs something else, say so in words. Color assignments stay in the file |
| Material | PETG for housings near motors or other warm parts. PLA is fine for tests |
| Color | Black where light or looks matter. Two-color parts instead of glued-in pieces |
| Laser stock | Acrylic 1/16, 1/8, 1/4 in for mechanisms and panels; 3 mm plywood for structures. Bed is 11 × 20 in |
| Room to grow | To the back. Panel height is fixed by the cockpit |
| Looks | Housing walls run on, flush, around a rear circuit board. No visible step or gap |
| PCB | Under 100 × 100 to keep cost down |
| Flimsy tabs | Not acceptable as brackets. Make them part of the wall or frame |

## Front panel stack

**Decided for every panel; laser-cut version drawn.** Three acrylic layers, front to back. Each gets
its **own** hole for the same control.

| Layer | Stock | Its job | Openings |
|---|---|---|---|
| Faceplate | 1/16 in (1.5875) black two-ply engraving acrylic | Legends, and the visible edge of every window | Smallest window. Clears nuts and M5 heads |
| Diffuser | 1/8 in (3.175) white 2447 acrylic | Spreads the backlight; **carries the load** | Control bushings clamp here; M5 heads bear here |
| Backplate | 1/8 in (3.175) black acrylic | Blocks stray light, spaces the parts behind | Clears control bodies; one hole per LED |

Total: 7.9375.

| Feature | Faceplate | Diffuser | Backplate |
|---|---|---|---|
| M5 panel mount | 9.5 recess for the 8.5 head | 5.6 | 5.6 |
| M3 through screw | 3.4 | 3.4 | 3.4 |
| EC11 encoder (not test-fitted) | 12.6 for the nut | 7.2, plus a key slot | 12.6 square for the body |

- Width, Dzus grid and mount positions are in `docs/hardware/mechanical-standards.md`. Start from
  the CockpitPanels workbench instead of redrawing them.
- Legends use the MS33558 font. Letter heights and spacing are under *Panel lettering* in the same file.
- Knob, switch and button shapes are in `docs/_source/components/`: `panels.md` for what a panel needs,
  `README.md` for sizes, markings and CAD status.
- Panel height must be a whole number of 9.525 units. Leave clear space round controls: the owner
  found 8 units crowded on the number wheel panel and chose 9.
- Put a 7 mm washer under each M3 head on acrylic, and tighten only until snug, or it cracks.
- Center a window on what it shows. An offset that suited one viewing angle looked wrong to the owner.
- Anything lit behind a window needs a black surround that fills the diffuser's opening. Otherwise
  red light leaks into the white layer's cut edges.

### One-piece printed stand-in

**Proven for test fitting** (owner printed one with supports; the version that needs none is only
drawn). All three layers in one part, for trying a panel before cutting acrylic.

- Print it face down.
- Add 0.2 to 0.4 to round holes, since printed holes come out small: M3 3.6, M5 5.8, M5 recess 9.9.
- Run the M5 recesses out through the side edge. Only 0.01 of plastic would be left there.
- Small holes above larger recesses need the two bridge layers described below.

## Heat-set inserts

**M3 is proven** (owner: "perfect"). M2 is drawn.

| | M3 | M2 |
|---|---|---|
| Hole | **4.0** | 3.2 |
| Lead-in at the mouth | 4.7 across × 0.5 deep | none |
| Hole depth | Insert length plus at least 2 | Insert length plus 2 |
| Round boss | 8.6 if joined to a wall, 9.6 if freestanding | 7 square, grown from a wall |
| On hand | M3 × 3, × 4, × 5 long, all sold as 4 wide | Assortment, not measured |

- Use 5 long where it holds a panel or joins halves, and 3 long for light loads.
- **Check the screw against the hole.** The screw must catch most of the insert and still stop
  before the bottom. A screw 2 mm too long bottoms out and feels tight without clamping.
- The insert sits flush, never proud, or it holds the parts apart.
- Tie a long post to the wall with a rib. Thin freestanding posts were changed for this reason.

## Joining two housing halves

### Lip

**Proven**: lines up, no wobble, doesn't snap. It only aligns; screws do the holding.

| Item | Value |
|---|---|
| Wall | 2.4 |
| Lip, on the inner half of the wall | 1.3 thick × 2.0 tall |
| Outer skin of the other half | 0.9, so the outside stays flush |
| Play beside the lip | 0.2 |
| Groove depth | 2.4, so the lip never bottoms out and holds the halves open |
| Tip | Last 0.4 tapers at 30° |
| Gaps | Stop the lip at screw bosses and openings, with 0.4 clearance at each end |

### Screws

**Drawn.** Insert in one half; 3.4 through hole in the other, with a 6.6 bore that sinks an M3
button head (5.7 across) deep enough for a short M3 × 12. Five screws hold a box about 150 × 52.

### Trapping an inner part

**Drawn.** For a part that must stay put without relying on the front panel's pressure, let the
halves trap it. A rail slides through a dovetail groove in the part, and its ends sit in slots in
both halves. Groove play is 0.2. Open two grooves at opposite ends so that the part can't slide out
either way.

## Cable ties and wires

### Curved tie slot

**Proven** in both print directions, without supports.

| Item | Value |
|---|---|
| Path | An arc, in at one mouth and out at the other |
| Arc | 5.6 inner radius, 7.6 outer, so the tie has 2.0 of height |
| Center of the arc | 4 mm outside the wall's surface |
| Slot width | 4.0, for ties up to 3.6 |
| Bridge's edges | Rounded 0.5 |
| Wall behind it | The arc goes 3.6 deep, so thicken the wall there and keep it closed inside |

Straight slots with sharp corners catch the tie's tip.

### Wire routes

- **Plugs must pass, not just wires.** Use open notches that a finished harness lays into, closed
  later by a cover or the board. Small closed holes failed.
- **Exception:** a hole split between two housing halves closes round the wires, so the plug never
  passes through it. It can be much smaller. The housing must then be opened to change that harness.
- Send all cables out through one side, under one screwed-on cover. Avoid a second route.
- Keep wires in a walled channel away from anything that turns.
- Don't put a tie point where a hand or tool can't reach.
- Daisy chain power and ground between sensors, so that fewer wires need room.

## Moving parts

| Fit | Extra on the diameter | Status |
|---|---|---|
| Wheel turning on a 10 mm printed axle | 0.3 | Proven, slight wobble |
| Parts that slide on by hand | 0.2 | Drawn |
| Gear pressed on a 28BYJ-48 shaft (5 mm, flats 3 mm) | 0.15 round, 0.15 across flats | **Not reliable**: one PLA print fit well, a later print of the same hole was far too tight, and the latest went on but took more force than they should (2026-12-31). Print a size ladder on the printer and filament you will use |
| Knob on a splined 6 mm shaft | Plain round **6.0** hole, no teeth modelled | Proven: grips, doesn't slip |

- **Printed gears:** module 1, 0.15 backlash. Meshed freely by hand. Face width 1.6 to 2.2.
- Keep turning parts at least 0.8 mm from fixed ones.
- Put a thin spacer ring between wheels, so that they rub only near the axle.
- No bearings for slow, light wheels. A little dry PTFE lubricant is enough.
- Give a printed axle a flat: it lies on the bed, and also keeps the axle from turning.
- These fits are from PLA. Try them again in another material.

### 28BYJ-48 motor seat

**Proven** (seat v2).

| Item | Value |
|---|---|
| Body | 28 across × 19 deep, plus 0.3 play all round |
| Mounting ears | 35 between screws, 7 wide, 1 thick |
| Shaft | 8 off the body's center |
| Blue cable box | 14.6 wide, reaches 17 from the body's center |
| **Side lips on that box** | About 16.6 wide, 11.3 to 13.6 from the center. **Easy to miss, and why the first seat didn't fit** |
| Slot for the box | 18.6 wide near the body, 16.6 farther out |
| Wires | Leave the outer face of the box. Allow about 8 to bend |

## Lights

- **LED pocket, 3 mm:** 3.3 hole, plus 4.2 × 1.3 for the rim. Takes round and flat-topped ones. *Drawn.*
- Light numbers from the **front**, hidden above and below the window. It is simpler than lighting
  from inside, and lets the numbers sit on solid black. *Preference.*
- Backlight is red. Strings run on 12 V, five red LEDs in series.
- **Lit pointer line on a knob:** 1.4 wide light-colored core, at least 1.2 of dark wall beside it. *Drawn; the glow isn't tested.*

## Two-color parts

**Drawn and sliced.** For numbers, pointers and marks.

- Two bodies that share faces exactly: no gap, no overlap, flush outside.
- Export them as a **3MF, never as STL**: an STL has no colors and no parts, so the slicer shows the knob in one
  color with empty recesses. Single-color parts stay STL.
- In the 3MF, make **one object with two named parts**, so that they can't move apart in the slicer. The body is
  on filament 1 and the markings are on filament 2, set by `extruder` in `Metadata/model_settings.config`. Bambu
  Studio 2.9 reads this correctly (checked from the command line 2027-01-01, not printed).
- Inlay 0.8 deep with at least 0.8 of dark plastic behind it. Strokes 0.9 or wider.
- Put parts that need the same colors on one plate, so that they share the color changes.
- Prefer the H2C when most layers use both colors. Three drums wasted about 4 g there and 24 g on the X1C.
- Never leave a second color as a loose piece to glue in. One went missing from a print.

## Printing without supports

- Choose the print direction first, then shape the part for it. Say which face goes on the bed.
- Overhangs: slope them at 45°.
- **Hole lying sideways:** add a small flat-topped peak above the circle, so that its roof doesn't sag.
- **Small hole above a larger recess:** make two single-layer (0.2) steps. The first bridges straight
  across, as wide as the small hole. The second is a square the size of the small hole. The round
  hole then starts on solid plastic.
- Bridges of 8 mm or less are fine. Leave about 0.5 spare where something must seat against one.
- Supports inside slots are hard to remove, and blocked one of the tie slots.
- **A test piece must load in the slicer the same way up as the real feature prints.** Otherwise it
  proves nothing.

## Knobs

**Drawn.** From the 44 cockpit knob models. None is printed yet.

- The sim is inspiration. Keep a knob's overall size and recognizable shape, then choose what looks and
  feels best.
- Model the outside first. Cut the shaft hole afterwards, to fit the part behind the panel. One knob may need
  several hole variants.
- Print plain and ribbed knobs face down, so the hole opens upward. Print pointer knobs on their skirt.

| Detail | Size |
|---|---|
| Bevel on exposed and bottom edges | 0.4, or 0.3 on a skirt about 1 thick |
| Ribs | 1.4 from one to the next, 0.4 deep |
| Underside past a skirt | Slope up at least 40° from the bed |
| White arrows, letters and numbers | Flush inlay in a second color, 0.4 deep. Strokes 0.5 or wider |
| White mark on an upright face | 0.8 deep |
| Letters cut in, such as PUSH | 0.6 deep, strokes 0.58 or wider |
| Skirt | At least 1.0 thick |

## Avoiding wrong assembly

- If a part also fits upside down, engrave a 0.4 deep "up" arrow, or better, shape it so that it can't.
  One light holder was fitted upside down.
- Make parts that must line up fit only one way, with a flat, key or block.
- Use slots for two of a board's four screw holes when the board spans both housing halves.

## Bench racks

**Drawn; strength estimated only.** From the [deep rig test rack](../../../../docs/_source/deep-rig-test-rack.md).

- Three flat prints: a tray and two mirrored triangular walls. Stand the walls on a 6 ledge, so that
  the tray carries the load instead of the screws.
- The front feet are the weak spot when someone leans on the rack. Side rails 18 wide and 14 high,
  21 high beside the frame, just met the target.
- Always support a clamp pad from below. A pad hanging above the bench bends the tray and can crack it.
- Light racks tip at a few newtons. Plan for a clamp or added weight from the start.

## Order of work

1. Read the project's standards, tickets and InvenTree before assuming a voltage, part or connector.
2. Measure bought parts, or use a dimensioned drawing. Catalog "typical" sizes missed the motor's lips.
3. Print the risky fit alone first: seat, gear, insert, lip.
4. For an unknown shaft or hole, print a ladder of sizes in 0.1 steps and let the owner pick.
5. Then print the full part.
