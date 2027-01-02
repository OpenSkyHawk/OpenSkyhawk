# Control Stick Design

Floor-mounted A-4E stick with two centering axes, geared angle sensors and a grip shaped after the cockpit
model. Straight metal conduit carries the load, printed parts join it and give it its shape.

**Status (2027-01-01): designed, nothing printed, built or load tested.** Every strength, flex and force
figure here is an estimate and doesn't prove the stick safe. Have someone qualified check it before use.

![The stick from the seat, the left and the front](control-stick-design/views.png)

- **Design:** [A-4 stick and base, rough layout](https://claude.ai/artifact/75Su7nK53KD1FXk5jSianW)
  (3D Builds, private to the owner). This page describes version `1798838938-005a`.
- **Saved sources, parts list and DXFs:** [`prototypes/control-stick/`](../../prototypes/control-stick/README.md)
- **Measurements it is based on:** [control stick scan](controllers/scans/control-stick/README.md)

> **Before anyone uses it:** bolt it to the floor, since it is estimated to tip at only 1 to 2 lb at the grip.
> It is not a handhold for getting in or out. If a roll plate breaks, the upper stick can fall toward the pilot,
> so do the [load test](#load-test) first.

## Goals and decisions

| Decision | Why |
|---|---|
| Centering only: an even push of about 1 lb, then it glides back and stops | The owner doesn't want a springy feel. Motors were considered and left out |
| Built for 10 lb at the grip, target factor 2 | Normal use is 1 to 2 lb. An earlier 60 lb goal made it far too heavy and was dropped |
| Straight 1 in EMT as the core | Easy to buy in inch sizes. The owner has no tube bender, so printed parts make the angles |
| Printed parts instead of aluminum plates | Avoids machining. Metal plates stay as a [fallback](#metal-fallback) |
| No exposed metal | Printed covers are painted and weathered |
| Sensors geared 10:1 | The stick only moves 25° and 30°, which would use a small part of the sensor's range |
| Grip close to the cockpit model, not exact | About 2 mm is close enough. Small changes that help printing or fit are fine |
| Small springs return the trigger | Magnets didn't work well on an earlier stick. Magnets may still be tried as a comparison |
| Hand-wired switches first, custom board later | Gets a working grip sooner |

## Layout

Forward is toward the instrument panel. Heights are from the pitch shaft, which sits 41.3 mm above the underside of the base.

| Item | Value |
|---|---|
| Pitch | 8° forward, 17° aft, on a 5/8 in cross shaft in two pillow blocks |
| Roll | 15° each way, on a 5/8 in shaft in two bronze bushings |
| Roll joint | 166.2 mm forward and 196.6 mm above the pitch shaft |
| Lower tube | 1 in EMT, 202 mm, straight. Its printed cover keeps the bent look of the real arm |
| Upright tube | 1 in EMT, 278 mm, ends hidden inside the grip |
| Base | 203 × 203 mm, printed in one piece with the bearing risers |

1 in EMT measures 29.5 mm (1.163 in) outside, not 1 in.

![Cut through the middle; the red line is the wiring](control-stick-design/cut.png)

## Centering and balance

Each axis has one extension spring between two arms. Moving the stick either way opens one arm, so the push is
nearly even and both directions return to the same center. A drum turning in thick silicone fluid slows the return.

| Spring | Outside | Wire | Free length, inside hooks | Rate |
|---|---|---|---|---|
| Pitch | 12 mm | 1.4 mm | 66 mm | 0.93 N/mm |
| Roll | 10 mm | 1.3 mm | 50 mm | 1.59 N/mm |
| Balance | 12 mm | 1.6 mm | 62 mm | 2.0 N/mm |

- **Push:** designed for about 1 lb at the grip on both axes.
- **Balance spring:** the stick leans forward, so its own weight pulls it over. This spring cancels that. It pulls
  with about 55 N (12 lb) at rest. The balance is about 0.1 lb off now; trim it with the eye bolt.
- **Fluid:** modeled as 1,000,000 cSt, which is a rough guess. The damper seals are not designed.

## Sensors

| Item | Value |
|---|---|
| Sensor | AS5600 or MT6701, not chosen. The holder takes boards up to 23 × 23 mm |
| Gearing | 120-tooth inside gear on the axis, 12-tooth pinion on the magnet, module 0.8 |
| Magnet travel | 250° pitch, 300° roll |
| Counts over full travel, AS5600 (12-bit) | about 2,840 pitch, 3,410 roll |
| Counts over full travel, MT6701 (14-bit) | about 11,380 pitch, 13,650 roll |
| Magnet | 6 × 2.5 mm disc, magnetized across its diameter, 1 mm from the chip |

The pinion sits on a spring-loaded arm that keeps the teeth pressed together, so play in the printed gears doesn't
show up as lost movement.

## Grip

Sizes come from the sim model at a scale of 1.107, which was never checked on a real grip. In the table, Z runs up
along the tube, Y is forward and X is to the pilot's right.

| Z | Front Y | Rear Y | Half width X | |
|---|---|---|---|---|
| 236 | 17.8 | −19.1 | 18.4 | bottom |
| 243 | 19.7 | −21.6 | 20.4 | |
| 252 | 25.4 | −27.1 | 25.3 | |
| 262 | 25.5 | −27.1 | 24.9 | |
| 272 | 32.4 | −26.6 | 24.5 | ridge |
| 282.5 | 27.1 | −25.8 | 24.2 | hollow |
| 292 | 34.7 | −24.9 | 23.9 | ridge |
| 303 | 30.0 | −23.2 | 23.5 | hollow |
| 312 | 38.3 | −21.8 | 23.2 | ridge |
| 320 | 35.1 | −20.2 | 22.9 | |
| 331 | 32.6 | −17.3 | 22.5 | |
| 342 | 30.6 | −11.5 | 20.1 | |
| 352 | 27.2 | −3.2 | 15.9 | neck |

Cross-sections are ovals. The ridges shape only the front; the back is one smooth curve.

| Control | Size and place |
|---|---|
| Head | 53 mm tall, from X −69 to +64, tapering to the right. Face tilted 14° from the tube |
| Step in the face | The trim side stands 12.6 mm closer to the pilot than the left side |
| Left button | 17 mm, on a 45 mm round base, X −42.5. No label |
| Trim knob | 40 mm stepped cone, 24.7 mm tall, on a 45 mm base, X 10.2. NOSE DOWN, NOSE UP, LWD, RWD |
| Right button | 19 mm, X 46.7. Label AP |
| Thumb button | 10.6 mm, on a flat-topped housing on the left, angled 45° up and out. Label B |
| Trigger | 9.5 mm wide, Z 323 to 353, curved front |

**Still off by more than 1 mm:** some trim knob steps (up to 3.3 mm at the last detailed comparison), the back of the
neck under the head (1.7 mm) and the bottom edge of the face at the neck (1.2 mm). The ribbed ring is wider than
the model.

**Planned switches:** four 12 × 12 mm flat switches around a center pivot for trim, and one 6 × 6 mm switch each for
the trigger, thumb, left and right buttons. A 5-way switch is an alternative for the trim. The left button needs its own
small board because it sits 12.6 mm lower. Measure the 12 mm switches before printing: the owner also called them
10 mm.

The grip contains **space only** for the switches, boards and trigger spring. Nothing holds the buttons, trim knob
or trigger in yet.

## Parts

The full list is in [`parts.csv`](../../prototypes/control-stick/parts.csv). Metal that has to be cut:

| Part | Stock | Length | Holes |
|---|---|---|---|
| Lower tube | 1 in EMT | 202 mm | four 1/4 in cross holes |
| Upright tube | 1 in EMT | 278 mm | two 1/4 in and one M4 cross hole |
| Pitch shaft | 5/8 in steel rod | 173.5 mm | one M5 cross hole |
| Roll shaft | 5/8 in steel rod | 105.6 mm | two 1/4 in cross holes |
| Pins | 1/4 in, 5/16 in, 8, 4 and 3 mm steel; 3 mm brass | see `parts.csv` | none |

**Never weld, heat or grind the galvanized conduit:** the zinc fumes are harmful. Remove the burrs inside the cut ends,
where the wires run.

![Exploded view; orange is metal](control-stick-design/exploded.png)

### Strength estimates

At 10 lb at the grip, worst direction, for a short load unless noted. "Standard" means PLA with 6 walls and 40% infill,
"solid" means 8 walls and 100%. The slicer's default profile is weaker than both.

| Printed part | Standard | Solid | Use |
|---|---|---|---|
| Foot block | 2.0 | 2.4 | **Solid.** The weakest part |
| Rear roll plate (`yoke_r`) | 2.0 to 2.3, by direction | 3.2 in the better direction | **Solid, and load test first** |
| Base | 2.3 | | Standard, bolted down with wide washers |
| Stick block | 2.3 | | Standard |
| Balance spring bracket, 42-day load | 3.0 | | Standard |
| Grip neck | 6.8 | | Standard |
| Front roll plate (`yoke_f`) | about 7 | | Standard |

- If one foot block half carries the whole side load alone, the estimate drops to about 1.6, or 1.8 solid.
- PETG is too weak for the rear roll plate at standard settings (1.3), and marginal solid (2.1). Use PLA.
- The grip may move roughly 10 to 12 mm from flex at 10 lb against the stop, and about 1 mm in normal use.
- PLA slowly relaxes under bolts. Keep the plugs over the stick block bolts removable and retighten them.

## Load test

Do this before printing the whole stick. It uses the real roll plates, a 150 mm conduit stub and a printed lever.

![Load test piece; orange is the printed lever](control-stick-design/load-test.png)

**Print:** all three parts in PLA, 8 walls and 100% infill, flat side down. Set this in the slicer, because the print files
carry no settings. At 2 walls and 15% the lever is expected to break first.

**Drill:** the stub through both walls, 18 and 54 mm from one end, and the shaft 12.8 mm from one end.

**Bolts:** use M4 x 40 for the three yoke bolts and 1/4-20 x 1-3/4 in for the lever. The lengths in the 3D Builds design and
`parts.csv` (M4 x 35 and 1-1/2 in) are too short to fill the nuts.

1. Push a wood dowel into the free end of the stub so the vise doesn't crush it. Glue or tape the 5/16 in pin into the lever,
   because only friction holds it.
2. Clamp the stub upright, with the shaft level. The lever swings freely about 15° (50 mm at the hole) before the pin reaches
   its stop. Tilt the stub until the lever is level when it rests on the stop.
3. Wear eye protection. Keep your face and feet clear, and the weight just above the floor. Lower it by hand, never drop it.
4. Measure the lever tip height with the lever resting on the stop. This is zero.
5. Hang the weight from the hole 195 mm from the shaft, and hold each step for 5 minutes:

   | Weight | Roughly the same as, at the hand |
   |---|---|
   | 10 lb | 5 lb |
   | 20 lb | 10 lb, the goal |
   | 30 lb | 15 lb |

6. After the 10 lb step, retighten the bolts and set zero again.
7. Turn the joint upside down in the vise, so it hangs below the jaws, and repeat. That loads the other end of the slot.
8. Leave 20 lb on overnight, unload and measure again.

| Result | What it looks like |
|---|---|
| Pass | No cracks, white lines or slipping. Lever tip moves 12 mm or less at 20 lb, and returns to within 0.5 mm after each step and 1 mm after the night |
| Fail | Any crack or sudden noise, or movement that keeps growing. Stop, find what gave way, then thicken or rib it. Metal roll plates are the last resort |

The lever loads the rear plate more gently than a hand on the real stick does. By estimate, 10 lb at the hand matches 18 to
21 lb here, so a pass at 30 lb shows only about 1.5 times the goal, not the target of 2. These limits are judgment, not a
standard. The test doesn't cover the foot block or the stick block. They need a sideways test that isn't designed yet.

## Metal fallback

Four DXF files in [`prototypes/control-stick/dxf/`](../../prototypes/control-stick/dxf/README.txt) cover the base
plate, two foot side plates and both roll plates, in 1/4 in 6061 aluminum. They are for **price quotes only**. They use
the same shaft and tube-bolt positions, but they aren't drop-in swaps: the printed spacer blocks they need aren't drawn.

## Checks

| Check | Result |
|---|---|
| Parts touching, at rest and in 10 stick positions | None |
| Full sweep of every moving part | **Fails.** Four spring arms overlap their pins when each joint moves alone. Probably a false alarm, since the pins push those arms in real life, but not proven |
| Release from each side | Returned to center in the simulation |
| Safety review | Done by a separate reviewer. The bolt and wall changes it led to were not reviewed again |
| Repeated stop hits, fatigue, heat, whole stick under load | Not run |

## Open items

- [ ] Load test the roll plates
- [ ] Choose the yoke bolt length for the real stick: M4 x 35 is too short, and M4 x 40 sticks out about 2.7 mm
- [ ] Design and run a sideways test for the foot and stick blocks
- [ ] Print the grip shape and check the size in the hand
- [ ] Choose the sensor and measure its board
- [ ] Measure the flat switches, then design the switch mounts, trigger spring and button retention
- [ ] Split the trim knob into a cap and a rocker; its base is wider than its hole
- [ ] Trim labels: 2 mm letters are too fine for a normal print. Use the UV printer or a decal
- [ ] Design the damper seals and choose the fluid
- [ ] Hide the last bolt ends, in the 1 mm side slots and above the left cover at full aft
- [ ] Decide how it mounts outside the cockpit
- [ ] Draw the spacer blocks, if metal plates are needed

**Servicing:** support the stick and unhook the balance spring before loosening anything in the base.
