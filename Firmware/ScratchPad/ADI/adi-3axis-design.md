# 3-Axis ADI (AJB-3A ball) — design notes

Physical, motor-driven replica of the A-4E-C main ADI: true 3-axis all-attitude
ball (roll / pitch / yaw-azimuth), same mechanism family as the F-4 attitude
indicator reverse-engineered by Ken Shirriff
(<https://www.righto.com/2024/09/f4-attitude-indicator.html>).

**State at 2026-12-31:** the whole mechanism exists as a 3D model with simulated
movement. **Nothing has been printed, wired or measured.** The model is linked
from the "All Attitude (ADI)" draft on Project #1, which also holds the task list.

## How to read the values

Every design value here carries one of three labels:

| Label | Meaning |
|---|---|
| **Decided** | Chosen for the build. Stays until deliberately changed. |
| **Modeled** | Comes from the 3D model, a calculation, a datasheet or listing, or an assumption. Can still change. |
| **Measured** | Read from real hardware on our bench. **No ADI value has this label yet.** |

Facts about the real instrument and the DCS module are not design values; those
sections name their source instead. Designs that were replaced are only in
[Superseded options](#superseded-options).

## Open review findings

From the 2026-07 design review. The design was revised for #1 (singularity) and
#2 (joint geometry), but each still has a gate to pass: the DCS trace under
[Singularity behavior](#singularity-behavior-pitch-90), and dimensioned
cross-sections of both slip-ring joints before the first structural print. These
five are **still open**:

| # | Finding | Where it stands | What closes it |
|---|---|---|---|
| **#3** | Gear ratio is a torque decision | Modeled at 3:1 for roll and pitch. Margin is only about 1.5× at 0.06 N·m of ring drag and about 1.3× at 0.07 N·m; the goal is 2× | Measure the drag of a real 12-wire ring, then confirm or change the gears |
| **#4** | Worst-case simultaneous coil current | Calculated only: about 0.26–0.37 A for the two motors in the ball, 0.4–0.55 A for all three | Measure with every motor slewing |
| **#5** | DCS value contract | Ranges read from the module source; endpoints, scale and behavior through vertical unverified | Capture an `ADI_*` trace through a loop and an Immelmann |
| **#6** | Homing order | One constraint known: pitch must be level before heading homes. No full sequence specified or tested | Write the sequence for all three axes and prove it on the bench |
| **#7** | Wording pass | This revision replaces the outdated wiring, ring and gear text | Review of this document |

## Design summary

| Topic | Value | Label |
|---|---|---|
| Motors | 3× 28BYJ-48, **12 V** version, one per axis | Decided |
| Nesting | Roll outermost (motor on the case) → pitch → yaw innermost (only the two shells turn) | Decided |
| Motors in the ball | Pitch and yaw motors both on the inner frame, balancing each other | Decided |
| Electronics in the ball | **None: no PCB.** Two motors, one slip ring, two magnets and wire | Decided |
| Drivers | All on one board in the case | Decided |
| Slip rings | **Two, 12-wire, 6.5 mm body**: one for roll, one for pitch, none for yaw | Decided |
| Homing sensors | Pitch and yaw Halls on the yoke, their magnets in the ball; roll Hall on the case | Decided |
| Gear ratios | Roll 3:1, pitch 3:1, yaw 2:1 | Modeled (finding #3) |
| Flag, bars, needle, slip ball | Five 2 g servos on the bezel, one per DCS value | Decided |
| Trim knob | EC11 encoder; firmware use only, DCS-BIOS has no control for it | Decided |
| Mounting | From the front, bezel over the panel opening | Decided |
| Structure | Printed parts, cut rod and tube, laser-cut acrylic; no machined aluminum | Decided |
| Ball | Ø100 mm, with a window smaller than the ball | Decided |

## Dimensions

| Element | Value | Label |
|---|---|---|
| Ball | Ø100 mm | Decided |
| Window | Ø90 mm | Modeled |
| Bezel face, W × H | 127 × 133.4 mm (real unit: 5.00 × 5.25") | Modeled |
| Window glass | Ø96 × 3 mm clear acrylic | Modeled |
| Shells | Two, 2.5 mm wall, 6 mm seam gap | Modeled |
| Seam ring | Ø99.2 × 5 mm, part of the inner frame | Modeled |
| Depth behind the panel face | 166.5 mm to the rear cover, 169.5 mm to the hatch | Modeled |
| Rails | 4× Ø6 × 135 mm | Modeled |

Check the 127 mm face and the window against the DCS Model Viewer before
printing the bezel (ticket sub-task).

## Mechanism

![Gimbal sections — front + side](gimbal-sections.svg)

- **Case:** bezel and rear frame, joined by four rails and two printed side
  walls. The rear frame holds the roll bearings, the roll motor and the driver
  board.
- **Roll:** a U-shaped printed yoke goes round the back of the ball and bolts to
  a printed roll shaft. An acrylic ring ties its two arms together at the front.
- **Pitch:** the inner frame turns on two brass pivots fixed in the yoke. The
  right pivot is solid rod and carries the fixed pitch gear; the pitch motor,
  on the inner frame, walks round it. The left pivot is tube and carries the
  wires.
- **Yaw:** a vertical shaft through the inner frame carries both shells, four
  screws per pole. The seam ring between the shells belongs to the inner frame
  and does not turn in yaw.

### Gears

Printed spur gears, 16-tooth pinions throughout. All **Modeled**.

| Axis | Gear : pinion | Module | Ratio | Motor steps per axis turn | Step size | Speed at 400 steps/s |
|---|---|---|---|---|---|---|
| Roll | 48 : 16 | 1 mm | 3:1 | 6113.7 | 0.059° | 23.6°/s |
| Pitch | 48 : 16 | 0.75 mm | 3:1 | 6113.7 | 0.059° | 23.6°/s |
| Yaw | 32 : 16 | 1 mm | 2:1 | 4075.8 | 0.088° | 35.3°/s |

Speed is the price of the torque: a fast roll will visibly lag. The pitch gear
uses 0.75 mm teeth to keep the 24 mm shaft spacing, so print one early to check
that the printer makes teeth that small cleanly. Keep backlash under 1° at the
ball.

**Torque margin (finding #3).** The estimate assumes 0.034 N·m of motor torque,
92 % gear efficiency, and 10 g of wire and glue 25 mm off the axis.

| Assumed ring drag | Basis | Margin, roll and pitch |
|---|---|---|
| 0.06 N·m | Spec figure for an 8-wire ring, used in the model | about 1.5× |
| 0.07 N·m | The same maker's rule for 12 wires: 0.05 + 0.01 per 6 | about 1.3× |

**Do not print the final gears before a real ring's drag is measured.** Yaw has
no ring, so its ratio can stay low.

### Bearings and shafts

| Item | Qty | Size | Label |
|---|---|---|---|
| Roll bearings | 2 | 6804ZZ, 20 × 32 × 7 mm | Modeled |
| Pitch bearings | 4, two per side | MR85ZZ, 5 × 8 × 2.5 mm | Modeled |
| Yaw bearings | 2 | MR85ZZ, 5 × 8 × 2.5 mm | Modeled |
| Roll shaft | 1 | Printed, Ø19.95 mm; bore Ø5.5 mm, ring seat Ø6.65 × 15.8 mm | Modeled |
| Left pitch pivot | 1 | Brass tube, 5 mm outside, 4 mm inside, 23.5 mm long | Material decided, size modeled |
| Right pitch pivot | 1 | Solid brass rod, Ø5 × 42.5 mm | Material decided, size modeled |
| Yaw shaft | 1 | Solid brass rod, Ø5 × 86 mm | Material decided, size modeled |
| Balance rods in the yoke | 3 | Solid brass rod, Ø5 × 16.7 mm | Modeled |
| Rails | 4 | Ø6 × 135 mm rod; the model still shows brass, and strength in aluminum is not checked | Aluminum decided, size modeled |

Solid rod is used wherever a set screw bites, because it would crush a thin
tube. Shim any loose bearing seat until the shaft has no play you can feel; thin
tape works.

### Balance

A balanced ball lets the motors work against friction alone, so each stage's
weight must sit on its own axis. The model puts all three within about 0.3 mm
(Modeled, without wires and glue). Trim screws go in the lower plate and the
three brass rods balance the pitch gear. On the real unit, the ball should stay
at any angle with the power off, tested before the yoke's set screw is tightened.

### Known weak points

All from simulation (Modeled):

- **Roll shaft:** safety factor 0.73 at a deliberately high test load of about
  120 N, against a goal of 2.
- **Yoke:** strong enough at its raised test load, but bends 1.5 mm against a
  0.5 mm limit.
- **ILS bars:** 1 mm brass wire, which could bend if a bar jams while its servo
  keeps pushing.
- **Slip slider:** may stick, because its link pushes off-center. Print and test
  it first.
- **Overlap checks:** each axis alone and a few mixed poses showed no overlap.
  That is a sample, not proof for every pose.

## Wiring through the joints

![Slip-ring wire plan](slip-ring-wire-plan.svg)

A unipolar 28BYJ-48 needs four coil wires plus a 12 V common. The roll motor sits
on the case, so only the pitch and yaw motors are wired through the rings.

| Wires | Roll ring (case → yoke) | Pitch ring (yoke → ball) |
|---|---|---|
| Pitch motor coils | 4 | 4 |
| Yaw motor coils | 4 | 4 |
| +12 V | 1 | 4, sharing the load |
| GND | 1 | 0 |
| Pitch Hall signal | 1 | 0 |
| Yaw Hall signal | 1 | 0 |
| **Total** | **12 of 12** | **12 of 12** |

The allocation is **Decided**. The ball needs no ground, because the drivers
switch the coils to ground in the case. The two Halls on the yoke take 12 V and
ground from the roll ring. Neither ring has a spare circuit, so one bad contact
stops a motor or a sensor.

### Slip ring

| Property | Value | Label |
|---|---|---|
| Type | 12-wire capsule, WX6.5-12PS class, both joints the same | Decided |
| Body | Ø6.5 × 15.6 mm, plus a thin end Ø2.4 × 2 mm | Modeled, from a supplier drawing |
| Rating | 1 A per circuit | Modeled, from the listing |
| Leads | AWG32 | Modeled, from the listing |
| Turning drag | 0.06–0.07 N·m | Modeled; not stated for this ring |

No ring had been bought as of 2026-12-29. **Measure one ring's drag, body and thin end before** cutting its leads or
printing the roll shaft, the inner frames or the end sleeve.

Mounting (Modeled):

- **Roll:** the body sits in the back of the roll shaft and turns with it. The
  thin end is held by an anchor on the rear cover.
- **Pitch:** the body sits in the inner frame and turns with the ball. The thin
  end is glued through a small printed sleeve into the brass tube, and its wires
  run through the tube to the yoke.
- Hold each body with a drop of soft silicone. A tight press fit can bind it.
  Keep side load off the thin end.
- Run all 12 pitch wires right through the tube before splicing. Splice to
  thicker wire soon after, stagger the joints, and tie the bundle down.

### Current (finding #4)

All **Modeled**, with both coils of each motor energized and 12 V motors:

| Path | Estimate |
|---|---|
| One coil wire | under 0.1 A |
| Roll ring, single 12 V wire | 0.26 A with about 185 Ω coils, 0.37 A with 130 Ω |
| Pitch ring, each of four 12 V wires | about 0.07–0.09 A |
| 12 V feed to the driver board, three motors | 0.4 A with about 185 Ω coils, 0.55 A with 130 Ω |

A 5 V motor draws more, so check the marking on every motor.

**Heat in the ball:** two motors holding with their coils on turn that current
into roughly 3–4.5 W inside a closed sphere (Modeled). The plan is to switch the
coils off after a few seconds at the target and let the gearbox friction hold
the ball. `StepperMotor` has no such timeout today. Measure the temperature
first, and skip it if it is not needed.

## Homing

One A3144 and one magnet per axis. All positions and sizes are **Modeled**.

| Axis | Magnet | Sensor | Ring circuits used |
|---|---|---|---|
| Roll | Roll gear, south pole to the rear | Rear cover's anchor | 0 |
| Pitch | Inner frame's seam ring, at the rear, south pole outward | Yoke, at the rear | 1, roll ring |
| Yaw | Inside the sky shell, north pole outward | Yoke, right arm | 1, roll ring |

- Magnets are Ø4 × 3 mm discs. **A sensor's marked face must see a south pole.**
  Marked faces point forward for roll, toward the ball for pitch, and **away from
  the ball for yaw**, which is why the yaw magnet is the other way round. The two
  magnets in the ball face opposite ways, so that one should not trip the other's
  sensor.
- **Pitch homes before yaw** (finding #6). The yaw sensor lines up with its
  magnet only near level pitch. Roll can home at any time.
- Halls run from +12 V, with their open-collector outputs pulled up to 3.3 V
  through 10 kΩ on the driver board. Filter their signals in firmware; cheap rings drop out for
  microseconds.
- **Booting on a sensor is the normal case** (finding #6): roll and pitch sit on
  theirs when level. The firmware then backs off a fixed 40 steps, only 2.4° at
  3:1. If that does not clear the sensor, zero lands wherever the ball stopped.
  Measure how wide each sensor's zone is; homing may need to back off until the
  sensor releases.
- Home at every boot. The gearbox is 63.684:1, so position never survives a
  power cycle.

## Driver board

One board in the case, behind a hatch in the rear cover. The model has only an
88 × 31 mm outline (Modeled). **There is no schematic yet.**

- Coil drive for three motors: '595 → ULN2803 on ShiftBus, the standing choice
  for 28BYJ-48 motors (Decided).
- Three Hall inputs with their pull-ups.
- A 7-pin plug for the servos: 5 V, ground and five signals.
- A 5-pin plug for the EC11.

## Flag, bars, needle and slip ball

Five 2 g servos on the back of the bezel, each moving its part through a 1 mm
brass wire link. None of these wires crosses a slip ring.

| Movement | ID / Addr | How it moves (Modeled) |
|---|---|---|
| OFF flag | `ADI_OFF` 0x8450 | Swings 90° into the window |
| ILS glideslope bar | `BDHI_ILS_GS` 0x846C | Swings on a pivot at the right of the window |
| ILS localizer bar | `BDHI_ILS_LOC` 0x846E | Swings on a pivot below the window |
| Turn needle | `ADI_TURN` 0x8454 | Swings ±25° on the localizer bar's pivot; its tip shows through a slot |
| Slip ball | `ADI_SLIP` 0x8452 | Slides along a curved slot |

- **ILS bars park out of sight at −1.** The module sends −1 to both when nothing
  drives them (source: its `adi_needles_api.lua` and `adi_ajb3a.lua`). Each bar
  swings 25° one way for the display and 61° the other way to park.
- **Known gap:** the OFF flag has no spring, so it does not fall to OFF when
  power is lost.
- **Servo size is not settled** (Modeled). Two seller drawings give 14.4 and
  16.5 mm bodies. The mounts take either, but measure one servo before printing.
- **Wiring (Decided):** shared 5 V and ground plus five signals, seven wires in
  all.
- **Supply:** its own fused 5 V branch, never the logic rail (Decided). A
  470–1000 µF capacitor sits where the servo wires join. The 1 A continuous and
  1.5–2 A PTC figures were sized for larger 9 g servos, so recheck them against a
  measured 2 g servo (Modeled).
- **Firmware:** `ServoMotor`, a MotorDriver backend that does not exist yet
  (issue #132). It should start the servos one after another, to limit the
  current peak, and release the signal at the target, to stop buzz and idle
  current. `NeedleGauge` then drives all five.

## Mounting

The indicator goes in from the front, like the real one, and the bezel covers
the edge of the opening (Decided). Details are **Modeled**:

- **Panel opening:** 123 × 129.4 mm with 15 mm corner cuts, estimated from
  photos. Cut it in scrap first.
- **Fixing:** four M4 × 20 mm screws at 115 × 121.4 mm centers go through the
  bezel and the three-layer panel into M4 heat-set inserts. The inserts sit in a
  printed ring, 147 × 153.4 × 8 mm, glued behind the panel, so the acrylic
  carries no thread.
- **Rear support:** two M4 inserts under the rear frame take a strap or shelf.
  The panel should not carry the whole weight.

## DCS-BIOS addresses (already in repo ledger — do not re-derive)

`docs/_source/controllers/a4e-c-dcsbios-addresses.md`, `Firmware/Libraries/A4EC/A4EC_OutputIds.h`.
All 16-bit, mask 0xFFFF, 0..65535 normalized.

| ID | Addr | Use |
|---|---|---|
| `ADI_PITCH` | 0x844A | ball pitch |
| `ADI_ROLL` | 0x844C | ball roll |
| `ADI_HDG` | 0x844E | ball yaw/azimuth |
| `ADI_OFF` | 0x8450 | OFF flag |
| `ADI_SLIP` | 0x8452 | inclinometer ball |
| `ADI_TURN` | 0x8454 | rate-of-turn pointer |
| `BDHI_ILS_GS` | 0x846C | ADI ILS glideslope bar (arg 381 — module files it under "BDHI") |
| `BDHI_ILS_LOC` | 0x846E | ADI ILS localizer bar (arg 382 — same naming quirk) |
| `ATTGYRO_STBY_PITCH` | 0x841A | standby ADI pitch (separate 2-axis panel) |
| `ATTGYRO_STBY_ROLL` | 0x841C | standby ADI roll |

Float ranges (from `A-4E-C.lua`): ball axes + slip/turn are `{-1, 1}` →
**32768 = exact center/level**, endpoints empirical; `ADI_OFF` is `{0, 1}`.
The trim knob is animation argument 386 and has no DCS-BIOS control.

### Singularity behavior (pitch ±90°)

The three axes run independently, straight from the DCS-BIOS values, with no
Euler chaining. The mechanism never *locks*: each motor drives its own gimbal at
any attitude. But at pitch ±90° the roll and yaw axes align, so this is a classic
Euler **rate singularity**: a smooth flight path through vertical needs fast,
large roll/heading swings. The real AJB-3A ball did the same, its servos slewing
hard through vertical.

The effect is **display lag near vertical that recovers by itself** once pitch
leaves the singular zone, with no jam and no lost zero. It was accepted when the
axes were expected to turn at 50–70°/s. **The gears now modeled give only 24–35°/s, so
the lag can be up to three times longer.** The check below decides whether that
is still acceptable.

**Validation gate (bench, before the gears are final; also finding #5):** capture
an `ADI_*` trace (SkyHawkClient or DiagSerial log) while flying a loop and an
Immelmann through vertical. Record the worst commanded °/s per axis and confirm
that the lag-then-catch-up behavior is acceptable. If DCS produces step
discontinuities (±180° flips) rather than fast sweeps, revisit: shortest-path
wrap absorbs single flips, but oscillating flips would buzz the motors, and a
rate limiter in the sketch would then be the fix.

Working assumption (Modeled): 0..65535 is one full turn on each ball axis.
Calibrate every axis on the bench and record the mapping here.

## Firmware

No new class is needed for the ball, but `StepperMotor` needs changes first (see
`autoRecal` and homing below). Each axis is a `StepperMotor`
(`StepPattern::FULL_4STATE`, `HomeMode::SENSOR`, `wrap`) under a `NeedleGauge`. Full step is **Decided**. The gears change these settings, all
**Modeled** until the bench run:

| Setting | Roll, pitch | Yaw | Why |
|---|---|---|---|
| `stepsPerRev` | 6114 | 4076 | One axis turn is 2037.886 motor steps × the gear ratio, not 2048 |
| `GaugeCal` travel | 0..6114 | 0..4076 | Must match one axis turn |
| `homePosition` | about 3057 | calibrate | DCS value 32768 is level, the middle of the travel. The default of 0 would put level half a turn out. The yaw magnet also sits 15° off a cardinal heading |
| `parkPosition` | the level step, about 3057 | calibrate | Pitch has to rest level for yaw to home |
| `sensor.maxSeekSteps` | above 6114 | above 4076 | The default of 2000 gives up before a full turn |
| `deadband` | 8 | 6 | About 0.5° at the ball, so DCS jitter does not buzz the motors |
| `homeStepUs` | 2500 | 2500 | 400 steps/s; the default is 500, above the reported safe rate |
| `accel` table | custom, final delay 2500 µs | same | The default tops out near 1667 steps/s, far too fast for this motor |

- **Step rate:** start at 400 steps/s. Reported figures for the 5 V motor are
  stable to about 410 and stalling at about 444. Find the 12 V motor's limit on
  the bench.
- **Homing order (finding #6):** `PanelGroup::setup()` homes the gauges one after
  another, **last constructed first**. As the code stands, pitch must therefore
  be constructed *after* yaw, and must park level. Homing blocks: a full turn at
  400 steps/s takes about 15 s for roll or pitch and 10 s for yaw.
- **Keep `autoRecal` off on these axes for now.** It was meant to absorb the
  rounding in `stepsPerRev`, but it resets the position without correcting a
  target that has gone past one turn, so a wrapped axis can keep spinning. It
  also resets repeatedly while the ball rests on a sensor, which is level flight.
  Found by reading the code, not on hardware. Until `StepperMotor` handles both,
  drift is corrected only at boot. For yaw, a re-zero can work only near level
  pitch.
- **Coil order:** wire the constructor as **IN1, IN3, IN2, IN4**, because
  `FULL_4STATE` pairs non-adjacent coils.

## Manufacturing

FDM covers every structural part, and resin is not required anywhere.

| Part | Process | Label |
|---|---|---|
| Bezel, rear frame, side walls, yoke, roll shaft, inner frames, plates, hubs | FDM, PETG | Modeled |
| Shells and gears | FDM, PLA | Modeled |
| Shafts, pivots, balance rods, rails | Cut rod and tube | Decided |
| Window glass, rear cover, hatch, front roll ring | Laser-cut 3 mm acrylic | Modeled |

**Ball markings are open.** The model engraves the lines 0.4 mm deep for white
paint. A test piece comparing two-color printing with recessed decals has been
drawn but not printed. Compare them before printing the shells.

**Lighting is open.** The first idea was 3 mm warm-white LEDs around the dial. The
model has none.

## Build order (recommendation)

1. **Get and measure one of each:** slip ring (drag and size), servo, EC11.
2. **Roll bench rig** (planned: a `Firmware/Tests/NeedleGauge` scenario in the
   drift_sim style): one motor, a ULN2003 module and a Hall, driven through the
   real `NeedleGauge` + `StepperMotor` path with synthetic `ADI_ROLL` values.
   Covers float→step calibration, homing repeatability, deadband, 12 V motor
   speed, wrap and simultaneous current.
3. **Small test prints:** slip slider, one servo mount, encoder mount, one pitch
   gear and pinion, the marking test piece.
4. **Ball and gimbal,** then the case and bezel.
5. **Production integration:** PanelGroup STM32 node, driver board, `ADI_*`
   outputs over CAN.

The 2-axis standby ADI is a separate, simpler panel and not a step toward this
one.

## Superseded options

**None of these is current.** They are kept so that they are not proposed again.

### Replaced by the 3D-model decisions (2026-12)

| Was | Now | Why |
|---|---|---|
| ShiftBus board in the ball ('595, ULN2803, '165), 3.3 V fed through the rings | No PCB in the ball, drivers in the case | No custom board to fit and service inside the ball. A brief contact dropout only weakens one motor step, where it could corrupt shift-register data. The space goes to pivots, balance and wire joints |
| STM32 and CAN node in the ball, 4 wires (proposed only) | Same | Too much circuitry for the ball |
| Two 8-wire rings (WX7.9-8PS, Ø7.9 × 11.8 mm) | Two 12-wire rings, 6.5 mm body | Raw coil wires and two Hall signals need 12 circuits |
| Pitch and yaw Halls in the ball | Halls on the yoke, magnets in the ball | Sensor wires stay out of the pitch ring |
| 5 mm cube magnets | Ø4 × 3 mm discs | Small enough to hide in the shell and the seam ring |
| ~1.4:1 gears, module 1.25–1.5, herringbone | 3:1, 3:1 and 2:1 spur gears, module 1 and 0.75 | Ring drag could exceed what the motor gives through 1.4:1 |
| Hollow Ø13 mm pitch trunnions on two 6802ZZ bearings | 5 mm brass pivots on four MR85ZZ bearings | The ring now sits in the inner frame, so the pivot only has to pass wires |
| Roll shaft bore of at least Ø9 mm | Ø5.5 mm bore with a Ø6.65 mm ring seat | The chosen ring is thinner |
| Full roll gimbal ring | U-shaped yoke with an acrylic front ring | Current model layout |
| Steel shafts | Brass | Steel is harder to cut by hand |
| Four 9 g servos | Five 2 g servos | 2 g servos are in hand and the parts are very light |
| Curved-tube fluid slip ball, no actuator | Servo-driven slip ball | DCS sends a slip value, so it gets an actuator |
| ILS needle parallel to its servo shaft, moving sideways without tilting ([old drawing](ils-needle-drive.svg)) | Bars that swing on a pivot | The bars must also leave the window to park at −1 |

### Rejected earlier (2026-07)

| Option | Roll-ring wires | Why not |
|---|---|---|
| Raw coils and in-ball sensors on an 18-way, 22 mm ring | 13 | The ring forced a Ø30 mm shaft and 6806 bearings. The current plan also passes raw coils, but fits 12 wires in a 6.5 mm ring |
| ShiftBus board on the gimbal with its own regulator | 7 | Put about 70 g of board and motor on the gimbal ring |
| I2C MCP23017 board on the gimbal | 4 | Measured stepper throughput over I2C was about 490 steps/s in total, where two motors need about 800. A glitch can also hang the bus |
| Step/dir drivers on the gimbal | 9 | Needs converted motors and a new driver class. A glitched step is silently lost |
| Both motors on the gimbal, bevel differential through the pivot | 7 | Couples pitch and yaw, needs concentric pivots, stacks backlash |
| Pitch motor on the gimbal | 7 | Adds about 70 g at the gimbal ring. Was the fallback if two motors did not fit in the ball; in the model they do |
| 12-wire ring with a 12.5 mm body | 12 | Fits roll only with changes, and does not fit the pitch joint |

## Real-unit proportions (research)

Researched 2026-07-14 (sources: righto.com F-4 + Apollo-FDAI teardowns,
NSN records).

**A-4E unit identified: ID-1329/A** (spec MIL-I-23524, white OFF flags),
used with the AN/AJB-3A on the A-4 — Shirriff's F-4 article footnote 9
names it explicitly; his teardown unit is likely this exact variant.
NSN 6610-00-134-1322.

| Fact | Value | Source |
|---|---|---|
| ID-1329/A case | **5.000" W × 5.250" H × 9.710" D** (127 × 133 × 247 mm) | nsndepot NSN 6610-00-134-1322 |
| F-4 ARU-11/A case (same family) | 5.000 × 5.000 × 8.391", 8.5 lb, 32-pin rear connector | nsnlookup NSN 6610-00-055-8535 |
| Ball diameter | never stated; **inferred 3.75–4.25" (95–108 mm)** from the "almost identical" Apollo FDAI ball (spec min 3.75", replica estimate 4.25") | righto.com/2025/06 + therpf.com (uncertain) |
| Ball : case ratio | ≈ 0.8 | inferred |
| Hemisphere attachment | two shell caps bolt to vertical-shaft poles, **4 screws per pole**, split ⊥ shaft; caps rotate around a fixed equatorial ring on the internal mechanism | righto.com/2025/06 |
| Real slip rings | roll set at base (stationary brushes, rotating striped shaft, wires exit through hollow shaft); pitch set hidden inside ball; **none on azimuth**. FDAI roll stack = **23 rings** | righto.com/2024/09 |
| Real servo loops | 3 identical: synchro in → control transformer → transistor amp → 2-phase AC induction motor + eddy-current tach on one rotor | righto.com/2024/09 |
| Lineage | X-15 (Lear 1959) → ARU-11/A (F-4) → Apollo FDAI → Shuttle ADI | righto.com/2025/06 |

The 0.8 ball-to-face ratio and the 5" face are where the Ø100 mm ball and
127 mm bezel come from. The real 247 mm depth held servo amplifiers that this
design does not need.

## Variant strategy (design constraint from day one)

The mechanism is the ARU-11/A family ball — the **F-4E's instrument**
(Heatblur F-4E = far larger pit-building market than the A-4). Keep the
design split so the F-4 SKU is an artwork job, not a redesign:

- **Variant-neutral core**: gimbals, ball chassis, shells, slip rings,
  motors, driver board, homing — no aircraft identity anywhere.
- **Variant layer**: bezel/faceplate, ball artwork, flag set (A-4 ID-1329/A
  = white flags), knob, case depth trim.
- **Firmware**: identical classes; per-SKU address table only (Heatblur
  F-4E has its own DCS-BIOS module). A4EC generated-IDs pattern ports 1:1.

**Reference provenance:** every mechanical fact in this doc traces to the
F-4 (ARU-11/A teardown) or the Apollo FDAI — A-4-specific data so far is
NSN paper dims + "white flags" only. The variant-neutral core is
therefore what the references actually support; the **A-4 variant layer
must come from DCS A-4E-C ModelViewer** (faceplate proportions, ball art,
flag geometry, knob) — that ticket sub-task defines the A-4 skin, not just
a size check.

F-4E SKU itself: directional — tracked in Notion, not actionable until the
A-4 unit works.
