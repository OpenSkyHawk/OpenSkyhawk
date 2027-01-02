# Component catalog

The visible parts that repeat across the cockpit: knobs, bezels, buttons, lights. Each type is measured
once and then reused. A panel scan points to a type in its `component` column and only records where
the part sits.

This is about the **shape you see**. Holes behind a part belong in the
[cutout library](../../../CAD/Shared/Cutouts/README.md).

## Entries

| ID | What | Measured on |
|---|---|---|
| [BEZEL-01](BEZEL-01.md) | Square gauge bezel with bowed sides | APN-153 Doppler |

To add one, measure it with the
[measuring guide](../../../.claude/skills/panel-mapping/references/model-viewer-measuring.md), then add
`<ID>.md` with a drawing. Record the outline, height, side profile, markings, screws and where it is used.
The IDs are short and stable, and they are the basis of the [part numbers](#part-numbers).

## Part numbers

- **KNOB-01 to KNOB-30 are families** of knobs that look alike.
- **Each geometry has one number.** A family with several shapes adds a letter, such as KNOB-16A and KNOB-16C.
  A family with one shape has no letter.
- **Sizes never go in the number.** Give the size beside it.
- **Never reuse or reorder a letter,** even after a number is retired. A new shape in a family gets the next
  free one.
- **Merge knobs that differ by less than 1 mm,** unless they clearly look different. Fewer knobs are easier to
  manage, so some larger differences were merged too: see [Shared knobs](#shared-knobs).
- **Retired numbers:** KNOB-16B and KNOB-16E.
- **The rig part number** is the ID with `OSH-` in front: `OSH-KNOB-16C`. Use it on the docs site, in pictures and
  on downloads.
- **Shaft type and lettering are options, not part of the number.** The splined and D versions of a knob are the
  same part: use the one that fits your shaft. STOR and DETAIL are both `OSH-KNOB-13C`.

## How the types were found

Every part the sim lets you move was read from the cockpit model and the mod's control list on 2027-01-01
with [`edm_controls.py`](../../../.claude/skills/panel-mapping/scripts/edm_controls.py): 145 controls.
Parts with the same shape were grouped by the numbers, then checked by eye with the mod's textures on.

- [`controls.csv`](controls.csv) has one row per control: type, size, movement, markings and switch size.
- [`panels.md`](panels.md) lists the types needed for each panel.
- [`mechanisms.md`](mechanisms.md) has the space, parts and signals for controls that need a printed mechanism.

Sizes are real-world mm, width × height, good to about ±0.5 mm. They were checked against only two parts
measured in the Model Viewer. Heights include the part of a knob that sits inside the panel. Knobs have
one row per shape. In the toggle, button and handle tables one row can still cover several sizes.

**Painted on** marks are flat in the mod: engrave, print or paint them. **Needs relief** is texture that the
mod only draws, so it has to be modeled to be felt.

**CAD** goes Not started → 3D Builds model → Test printed → FreeCAD. Convert to FreeCAD only after a test
print fits.

**Models differ from this table** where a knob had to print on a filament printer without supports: overhangs
became slopes, fine ribs got wider and small marks got larger. The sim is a guide, not an exact target. The
print rules are in the [CAD building blocks](../../../.claude/skills/cad/references/building-blocks.md#knobs).

**Shaft holes** are not part of a type. Model the outside shape first, then cut the hole. A knob that goes on a
bought 6 mm shaft gets two versions: a plain round 6.0 mm hole for splined shafts, and a D hole, 4.5 mm across
the flat plus 0.1 mm play. No hole has been test printed in a knob yet.

Knob IDs are settled. Other IDs are proposed until the type has an entry above.

### Knobs

| ID | Shape | Size (mm) | Painted on | Needs relief | Controls | CAD |
|---|---|---|---|---|---|---|
| KNOB-01A | Grey disc with a raised wedge | 24.6 × 17.4 | White arrow | None | 1 | 3D Builds model |
| KNOB-01B | KNOB-01A, larger, with a notch at the tip | 30.4 × 21.4 | White arrow | None | 2 | 3D Builds model |
| KNOB-02A | Grey disc with a raised straight bar, notch at the tip | 34.4 × 17.6 | White arrow over the top and down the front | None | 2 | 3D Builds model |
| KNOB-02B | KNOB-02A, larger | 41.4 × 21 | White arrow over the top and down the front | None | 1 | 3D Builds model |
| KNOB-03 | Grey disc with a thin upright tab, notch as pointer | 26.1 × 18.5 | None | None | 1 | 3D Builds model |
| KNOB-04 | Black skirt, curved grip | 34.4 × 15.2 | White line on the skirt | None | 1 | 3D Builds model |
| KNOB-07 | Black cylinder | 19.4 × 17.5 | White arrow | None | 1 | 3D Builds model |
| KNOB-08 | Small black cylinder | 11 × 14.7 | White arrow | None | 1 | 3D Builds model |
| KNOB-09A | Silver cylinder on a narrower neck | 14.1 × 13.7 | None | PUSH cut into the top, straight ribs on the side | 3 | 3D Builds model |
| KNOB-09B | KNOB-09C, smaller | 16.7 × 15.5 | None | PUSH cut into the top, straight ribs on the side | 2 | 3D Builds model |
| KNOB-09C | Silver cylinder on a narrower neck | 20.1 × 18.6 | None | PUSH cut into the top, straight ribs on the side | 2 | 3D Builds model |
| KNOB-09D | KNOB-09C, shorter | 20.1 × 15.7 | None | PUSH cut into the top, straight ribs on the side | 2 | 3D Builds model |
| KNOB-10 | Black disc with 12 rounded notches | 19.3 × 9.9 | None | None | 4 | 3D Builds model |
| KNOB-11 | Black disc and dome with a long thin lever | 31.5 × 11.6 | White triangle on the skirt | None | 3 | 3D Builds model |
| KNOB-12 | Black disc with a teardrop pointer, notch in the skirt | 29 × 12.6 | None | None | 1 | 3D Builds model |
| KNOB-13A | Black, 7 lobes | 16.5 × 8.9 | BRIL or GAIN, and an arrow | None | 2 | 3D Builds model |
| KNOB-13B | Black, 7 lobes | 17.6 × 11.9 | RET and an arrow | None | 1 | 3D Builds model |
| KNOB-13C | Black, 7 lobes | 25.2 × 14.8 | STOR or DETAIL | None | 2 | 3D Builds model |
| KNOB-14A | Black tapered cylinder on a thin grey flange | 16.4 × 15.2 | White arrow | None | 1 | 3D Builds model |
| KNOB-14B | Grey tapered cylinder on a thin flange | 23.3 × 19.7 | White arrow | None | 1 | 3D Builds model |
| KNOB-16A | Small black gauge knob on a narrow stepped neck | 13.2 × 15 | PULL TO CAGE, or plain on the accelerometer | None | 2 | 3D Builds model |
| KNOB-16C | Small black gauge knob on a neck | 13.6 × 16.5 | White arrow, or plain on the radar altimeter | None | 2 | 3D Builds model |
| KNOB-16D | Wider, shorter black gauge knob | 15.5 × 13.7 | White arrow | None | 1 | 3D Builds model |
| KNOB-16F | Smallest black gauge knob, on a short neck | 9 × 10.6 | None | None | 1 | 3D Builds model |
| KNOB-17 | Flat dial with a ribbed knob in the middle | 46 × 20.5 | Latitude scale, NORTH, SOUTH | None | 1 | 3D Builds model |
| KNOB-18A | Grey cone on a disc with a thin blade across it | 16.2 × 8.2 | Dark tip | None | 1 | 3D Builds model |
| KNOB-18B | KNOB-18A, about twice the size | 32.2 × 17.4 | None | None | 1 | 3D Builds model |
| KNOB-19 | Black disc with an oval post, notch in the skirt | 25.5 × 21.6 | None | None | 1 | 3D Builds model |
| KNOB-20 | Black disc with a tapered bar | 26.2 × 14 | White triangle on the skirt | None | 1 | 3D Builds model |
| KNOB-21 | Grey teardrop lever, no disc | 29.9 × 12.7 | None | None | 1 | 3D Builds model |
| KNOB-22A | Grey ribbed knob, inner knob of a pair | 10.1 × 5 | White arrow | Straight ribs on the side | 1 | 3D Builds model |
| KNOB-22B | Low dished grey ring, outer knob of a pair | 17.9 × 2.6 | White arrow | None | 1 | 3D Builds model |
| KNOB-23 | Wide, low grey disc with a raised rim | 31.1 × 13 | Long white arrow | None | 1 | 3D Builds model |
| KNOB-24 | Low black cylinder | 15.3 × 8.6 | PULL TO SET | None | 1 | 3D Builds model |
| KNOB-25A | Black cylinder, inner knob of a pair | 15.1 × 20.2 | VOL | None | 1 | 3D Builds model |
| KNOB-25B | Grey ring, notch as pointer, outer knob of a pair | 29.8 × 11 | None | Straight ribs on the side | 1 | 3D Builds model |
| KNOB-26 | Black disc, grey cylinder with a raised pointer | 32.4 × 20.3 | None | None | 3 | 3D Builds model |
| KNOB-27 | Black dial with a half-round grip | 28.7 × 15.6 | Numbers 1 to 20 and ticks | None | 1 | 3D Builds model |
| KNOB-28A | Dome with a lever on a numbered skirt, inner knob of a pair | 38.3 × 12.6 | Numbers | None | 1 | 3D Builds model |
| KNOB-28B | Wide ring, outer knob of a pair | 54.2 × 16.6 | Numbers | Fine ribs on the side | 1 | 3D Builds model |
| KNOB-29 | Thin black shaft | 5.8 × 16.9 | None | None | 2 | 3D Builds model |
| KNOB-30 | Tall grey cylinder | 22.5 × 27.8 | White arrow | None | 1 | 3D Builds model |
| WHEEL-01 | Thin thumbwheel, only the rim shows | 29.7 × 1.1 | None | Fine ribs on the rim | 1 | 3D Builds model |
| WHEEL-02 | Large two-step wheel | 69.1 × 25.1 | Number scale | Straight ribs on the rim | 1 | 3D Builds model |

**Not clickable in the sim.** Sizes were measured from the cockpit model. All have a 3D Builds model:

| ID | Shape | Size (mm) | Where |
|---|---|---|---|
| KNOB-05 | Black disc, raised block with upright sides and curved ends, white arrow on top | 32.2 × 15.7 | IFF code and master |
| KNOB-06 | KNOB-05, larger | 40.4 × 17.7 | UHF auxiliary receiver, main and channel |
| KNOB-15 | Six-sided knob on a sloped skirt, white triangle on the skirt | 23.7 wide, stands 11.5 off the panel | UHF auxiliary receiver volume |
| KNOB-16G | Plain black cylinder on a neck 13 wide and about 3.5 tall | 16.5 × 19.1 | APN-153 drift gauge, DA and GS |

### Shared knobs

These controls use a knob that differs from the sim, so there are fewer knobs to make.

| Panel | Control | Size in the sim (mm) | Uses |
|---|---|---|---|
| Accelerometer | Reset | 13.3 × 14.3 | KNOB-16A, plain |
| Radar altimeter | Set knob | 13.6 × 18.7 | KNOB-16C, plain |
| GCBS | CODE and CHAN | 31 × 15.7 | KNOB-02A |
| GCBS | PULSE | 26.7 × 9.5 | KNOB-20 |
| 8-day clock | Winding knob | 8.4 × 6.9 | KNOB-16F |
| Pressure ratio | Setting knob | 9.9 × 13.7 | KNOB-16F |
| BDHI | Corner knob, does not move | 10.6 × 8.2 | KNOB-16F |
| Angle of attack | Corner knob, decoration only | 7.6 × 10.6 | KNOB-16F |

**Check on the first print:** in the sim, the radar altimeter knob pulls out 2.2 mm and pushes in 2.5 mm, and the
accelerometer knob pushes in 6.5 mm. Their necks are now shorter, so make sure the heads don't hit the bezel.

### Two knobs on one shaft

Each needs a dual-shaft part, or two parts [stacked with gears](mechanisms.md#stacked-pair).

| Panel | Outer or lower | Inner or upper | Type |
|---|---|---|---|
| Radar indicator | Storage | Brilliance | KNOB-13C, KNOB-13A |
| Radar indicator | Detail | Gain | KNOB-13C, KNOB-13A |
| ASN-41 | Destination latitude slew | Destination latitude set | KNOB-09D, KNOB-09B |
| ASN-41 | Destination longitude slew | Destination longitude set | KNOB-09D, KNOB-09B |
| TACAN | Channel tens | Channel ones | KNOB-28B, KNOB-28A |
| Misc switch | Shrike selector | Missile volume | KNOB-25B, KNOB-25A |
| ECM | Missile alert volume | PRF volume | KNOB-22B, KNOB-22A |

### Push, pull and lift

- **Push and turn:** seven ASN-41 set knobs, airspeed index, radar altimeter.
- **Marked PULL:** AFCS heading set (PULL TO SET) and standby attitude (PULL TO CAGE). The sim only turns
  the AFCS one, so the pull has to come from the real aircraft.
- **Lift-to-unlock:** the sim never lifts a toggle. SW-02 and SW-08 have the cap and thin stem of a locking
  toggle, which is the only evidence. **Confirm each one before ordering locking switches.**

### Toggles

Lengths run from the hinge to the tip.

| ID | Shape | Cap width × length (mm) | Switch | Controls | CAD |
|---|---|---|---|---|---|
| SW-01 | Plain tapered bat | 4.4 × 14, 5.3 × 16.6, 5.5 × 17.3, 5.7 × 18, 6.4 × 20.1 | 12 mm | 28 | Not started |
| SW-02 | Wide cap on a thin stem. **Looks like lift-to-unlock** | 8.2 × 24.2, 9.5 × 25.9, 10.9 × 30.5 | 12 mm | 9 | Not started |
| SW-03 | Flat wedge cap | 9.9 × 31.6, 15.3 × 28.8 | 12 mm | 2 | Not started |
| SW-04 | Large round cap, white bar on top | 15.9 × 35.4 | 12 mm | 5 | Not started |
| SW-05 | Small tapered bat | 3.3 × 11 | 6 mm | 3 | Not started |
| SW-06 | Long tapered bat | 8.3 × 26.7, 8.9 × 33.8 | 12 mm | 7 | Not started |
| SW-07 | Flared paddle on a ball | 10.5 × 23 | 12 mm | 1 | Not started |
| SW-08 | Three-sided cap on a thin stem. **Looks like lift-to-unlock** | 10.8 × 34.6 | 12 mm | 1 | Not started |

The model agrees with the 12 mm standard and 6 mm on the ECM panel in
[Mechanical Standards](../../hardware/mechanical-standards.md). Two cases are open:

- **Chaff panel** (select and power): 14 mm bats, halfway between the two sizes. Listed as 12 mm.
- **Navigation and tail lights**: hinges only 17.6 mm apart. Check the switch body and nut before using 12 mm.

### Buttons, handles and guards

| ID | Shape | Size (mm) | Painted on | Needs relief | Controls | CAD |
|---|---|---|---|---|---|---|
| BTN-01 | Lit button in a raised ring | 16.2 × 11.3 | Amber cap | None | 1 | Not started |
| BTN-02 | Domed button | 12.2 × 7.4 | None | None | 2 | Not started |
| BTN-03 | Large mushroom button | 31.5 × 27.9 | None | Brushed rings on the face, optional | 1 | Not started |
| BTN-04 | Small domed button | 8.3 × 5.1, 9.7 × 4.4 | None | Straight ribs on the compass one | 2 | Not started |
| BTN-05 | Square lit button, split into panes | 13.4 × 4.7 | TEST, GO, NO GO on one. Four plain colored panes on the other | None | 2 | Not started |
| HANDLE-01 | Curved T-handle on a rod | 74 × 66.1, 97.1 × 48.7, 97.1 × 66.1 | Yellow and black stripes, name in white | None | 4 | Not started |
| HANDLE-02 | Round pull knob on a rod | 45.6 × 64.7 | Yellow and black stripes, EMER SPEED BRAKE | None | 1 | Not started |
| GUARD-02 | Hinged flat cover | 56.2 × 36.3 | None | None | 1 | Not started |

One-offs: landing gear, hook, flap, canopy, harness, ejection and manual fuel handles, fuel catch, throttle,
speedbrake slide, radar filter plate and control stick.

**Seen by eye only:**

| ID | Look | Where |
|---|---|---|
| GUARD-01 | Bent wire guard | AFCS engage (pair); angle of attack compensation (single) |
| LIGHT-01 | Post light: round hood with four slots | Most lit panels, usually two or more each |
| LIGHT-02 | Rectangular warning light | Ladder lights, glareshield row, fire |
| LIGHT-03 | Domed lamp in a square plate | Next to the radar altimeter |

### Gauge bezels

| ID | Look | Size | Where |
|---|---|---|---|
| BEZEL-01 | Square, bowed sides, four screws | 51 × 51 | APN-153 drift gauge. **Measured** |
| BEZEL-02 | Round dial, one or two square corners holding a screw or knob | Dial about Ø62 | P.R., RPM, exhaust temperature, fuel flow, fuel quantity, liquid oxygen, vertical speed |
| BEZEL-03 | BEZEL-02, larger | Dial about Ø70 | Angle of attack, accelerometer |
| BEZEL-04 | BEZEL-02, largest | Dial about Ø95 | Airspeed, radar altimeter |
| BEZEL-05 | BEZEL-02, small | Dial about Ø36 to 51 | Oil pressure, clock |
| BEZEL-06 | Full square | About 93 × 93 | Altimeter |
| BEZEL-07 | Square with cut corners | About 88 across | BDHI |
| BEZEL-08 | Full square, thick frame | About 71 × 71 | Standby attitude |
| BEZEL-09 | Round, two screw ears | Dial about Ø61 | Cabin pressure |
| BEZEL-10 | Rounded square plate, four screws | About 56 × 56 | Left console thumbwheel unit |

One-offs: main attitude indicator, radar scope, LABS timer. The nose trim and flap gauges are set into
their panels with no separate bezel.

### Screws

| ID | Look | Where |
|---|---|---|
| SCREW-01 | Slotted panel fastener, Ø9.1 | Most console panels |
| SCREW-02 | Slotted screw with a dished head | Gauge corners, instrument panel placards |
| SCREW-03 | Plain domed head, Ø5.6 | BEZEL-01 |

### Not covered

- IFF, GCBS and the UHF auxiliary receiver, beyond the by-eye notes: the sim does not let you click them.
- Trigger, trim and other buttons on the stick grip, and the throttle grip.
- Side profiles, except for BEZEL-01.

### What to model first

Every knob is modeled. Still to do:

1. **SW-01 and SW-02** (37 controls). Bought switches may cover SW-01 without a printed part.
2. **Buttons, handles and guards.**
