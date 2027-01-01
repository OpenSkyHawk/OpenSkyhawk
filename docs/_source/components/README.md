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
The IDs are short and stable so they can become InvenTree parts later.

## Survey

Types seen in the Model Viewer on 2027-01-01, from top views of both consoles and straight-on views of
the instrument panel. **Sizes are rough, about ±1 mm, for sorting only.** Measure a type before building
it. Parts are grouped by look, so two in one group may still differ in height or side profile.

IDs are proposed until the type has an entry above.

### Knobs

| ID | Look | Size | Where |
|---|---|---|---|
| KNOB-01 | Grey disc, raised bar, white arrow | Ø30 to 34 | Radar antenna tilt and mode; GCBS code and channel; instrument and console lights; cabin temperature |
| KNOB-02 | KNOB-01, larger | Ø40 | Weapon function selector |
| KNOB-03 | Grey disc, raised bar, no arrow | Ø26 to 31 | ASN-41 mode; emergency bomb select |
| KNOB-04 | Black skirt, curved grip, white pointer line | Ø33.9 | APN-153 mode |
| KNOB-05 | Black disc, raised block, white arrow | Ø31 | IFF code and master |
| KNOB-06 | KNOB-05, larger | Ø38 | UHF auxiliary receiver, main and channel |
| KNOB-07 | Fluted cylinder, white pointer line | Ø16.3 and Ø19 | APN-153 DA and GS; TACAN volume |
| KNOB-08 | Small fluted cylinder, pointer line | Ø10 | ARC-51 volume |
| KNOB-09 | Fluted cylinder marked PUSH or PULL | Ø14 and Ø20 | ASN-41: large ×4, small ×3; AFCS heading set |
| KNOB-10 | Disc with square teeth | Ø18 | ARC-51 preset channel and three frequency knobs |
| KNOB-11 | Round base with a long thin lever | Ø24 base | ARC-51 frequency mode and function; TACAN mode |
| KNOB-12 | Teardrop pointer | 15 to 28 long | Compass set heading and free/slaved; AFCS aileron trim and test selector; GCBS pulse |
| KNOB-13 | Wavy edge, lettered top, some stacked in pairs | Ø18 to 24 | Radar scope: storage/brilliance, detail/gain, reticle |
| KNOB-14 | Plain cylinder, white pointer | Ø15 to 21 | Radar obstacle volume; ECM volume; rudder trim is a larger relative (Ø35) |
| KNOB-15 | Six-sided skirted knob | Ø22 | UHF auxiliary receiver volume |
| KNOB-16 | Small black gauge knob | Ø12 to 13 | Altimeter, airspeed, accelerometer, clock, radar altimeter |
| KNOB-17 | Large serrated dial | Ø20 | Compass latitude |

One-offs: TACAN channel selector, Walleye/Shrike selector with its VOL cap, gun sight light, nosewheel
and throttle friction wheels, oxygen and anti-G fittings, manual fuel and canopy handles.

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

### Buttons, switches and lights

| ID | Look | Where |
|---|---|---|
| BTN-01 | Lit button in a ring, Ø15.7 | APN-153 MEMORY |
| BTN-02 | Round button in a raised ring | IFF replay and test; ECM test row; JATO; master test |
| BTN-03 | Large mushroom button, about Ø30 | Engine start |
| SW-01 | Small bat-handle toggle with round nut | Most toggles, on nearly every panel |
| SW-02 | Larger bat-handle toggle | IFF mode 4; oxygen; suit blower |
| SW-03 | Toggle with a flat tab cap | AFCS standby and heading select |
| SW-04 | Cylinder cap with a white line | Armament stations 1 to 5 |
| GUARD-01 | Bent wire guard | AFCS engage (pair); angle of attack compensation (single) |
| LIGHT-01 | Post light: round hood with four slots | Most lit panels, usually two or more each |
| LIGHT-02 | Rectangular warning light | Ladder lights, glareshield row, fire |
| LIGHT-03 | Domed lamp in a square plate | Next to the radar altimeter |
| HANDLE-01 | Yellow and black striped T-handle | Emergency gear, emergency bomb, manual flight control, emergency generator |

### Screws

| ID | Look | Where |
|---|---|---|
| SCREW-01 | Slotted panel fastener, Ø9.1 | Most console panels |
| SCREW-02 | Slotted screw with a dished head | Gauge corners, instrument panel placards |
| SCREW-03 | Plain domed head, Ø5.6 | BEZEL-01 |

### Not covered

- Part of the outer right console is hidden behind the cockpit wall in the top view: the right half of
  the exterior lights, air conditioning and the rear strip.
- The misc switch panel's left end, the far rear of both consoles, the stick grip and the throttle grip.
- Heights and side profiles, for everything except the APN-153.

### What to measure first

1. **SW-01, LIGHT-01 and SCREW-01**: by far the most common.
2. **KNOB-01**: covers about seven controls.
3. **BEZEL-02**: covers seven gauges.
