# Deep Rig Test Rack

Free-standing, almost vertical bench rack for the deeper test rigs that don't fit the soak-rig
stand ([#291](https://github.com/OpenSkyHawk/OpenSkyhawk/issues/291)). It joins that stand by one
bus cable and nothing else.

**Status (2026-12-29): designed, not printed or tested.** Strength, tipping and print figures are
estimates and don't prove the rack safe. Design, build steps and shopping list:
[Deep rig test rack](https://claude.ai/artifact/7rh3PVL6tj1q9USTs9dXRX) (3D Builds, private to the
owner). STL files go in `work/deep-rig-rack/`, which is gitignored.

> **Clamp it before use.** The rack is light and tips under a few newtons at the top. Support the
> front clamp pad from below first; see [Clamping](#clamping).

## Layout

| Item | Value |
|---|---|
| Frame | 20 Dzus units, opening 120.05 × 170.5 mm, 4.7 mm holes that M5 screws cut into |
| Lean | 5° back, frame 26 mm above the tray |
| Tray | 180 × 232 mm, mostly behind the frame |
| Controller | "Board C", a `PanelGroup_Base` 0.2.0, flat on the tray: bus plugs to the rear, `J11` forward |

| Units from the bottom (0–19) | Fitted |
|---|---|
| 0–6 | One gauge on a 7-unit panel (the cabin gauge has the homing sensor) |
| 7–12 | Number wheel drums behind a 6-unit face without knobs |
| 13–18 | AS5600/MT6701 sensor rig (6 units) |
| 19 | Free |

- All three rigs fit at once in the model. The gaps are small: about 2.6 mm between the drum housing and
  the sensor rig's shelf, 2.6 mm between the drum housing and the gauge, and 0.7 mm between the gauge
  and the frame's lower bar. Plugs, wires, screw ends under the shelf and hand access weren't modeled.
- Without the gauge, the drums can go one unit lower (6–11), which gives about 12 mm to the sensor rig.
- **The four-gauge prototype panel doesn't fit this frame.** See [Four-gauge panel](#four-gauge-panel).

Depths, from the design files:

| Rig | Depth |
|---|---|
| Drums | about 155 mm to the housing rim, 174 mm to its power plug |
| Sensor rig | shelf reaches 75 mm behind the panel's front face, 62 mm behind the frame |
| Cabin gauge | 29.3 mm behind the panel's back face, plus its cable |
| Four-gauge panel | 63.4 mm behind the panel's back face, plus room for the cable to bend |

## Drum face without knobs

On the rack the drums use one printed face instead of the ARC-51 test panel's three acrylic layers.
It has no knobs, so it is 6 units high instead of 9. DCS drives the drums, so the knobs aren't needed
to turn them.

| Item | Value |
|---|---|
| Size | 146.05 × 57.15 × 7.94 mm, about 26 g in black PLA |
| Window, light holder pocket, four M3 housing holes | same places as in the "Radio frequency wheels" design |
| Mounting | four M5 screws on the Dzus grid, 28.6 mm apart in height |
| Print | front side down, no supports |

It lives in the rack's own design; the radio's design is unchanged. The fit to the real housing comes
from that design's sizes and hasn't been tried in plastic.

## One-gauge panel

One printed piece in place of the gauge design's three acrylic layers.

| Item | Value |
|---|---|
| Size | 146.05 × 66.68 × 7.94 mm (7 units), about 28 g in PLA |
| Hole | 53.4 mm, its middle 38.4 mm above the panel's lower edge |
| Mounting | four M5 screws, in the frame's 1st and 5th holes from the bottom |
| Print | front side down, no supports |

- It is 7 units because a 6-unit panel's lower screws would need the holes that hold the frame to the walls.
- It takes gauges made for the round holes in the "Gauge motor prototypes" panel. Only the **cabin
  gauge** was checked, using its outer sizes.
- The **drum gauge doesn't fit**: its case would hit the frame's lower bar.
- Being one black piece, the panel itself doesn't glow around the gauge as the layered one does.

## Four-gauge panel

Worked out from the outlines in the "Gauge motor prototypes" design (13 units, four gauges). Not
tried in CAD or plastic.

- **Too wide:** each gauge's flange reaches 61.2 mm from the panel's center line, and one lug on the
  drum gauge reaches 65.6 mm. The frame's opening ends at 60.0 mm, and the rack's walls start at
  60.5 mm behind it.
- **Must sit alone:** the drum gauge's case ends 0.2 mm above the panel's bottom edge, but the opening
  starts 10 mm above the bottom of the stack. The gauges clear the opening only with the panel's
  bottom edge 2 to 6 units up, which leaves no room for the sensor rig or the drum panel.
- The one-gauge panel above is used instead.

## Bus cable and power

One cable, box to box, from the main stand to the rack.

| Item | Value |
|---|---|
| Plugs | 2×4 Mini-Fit Jr (8-pin) at both ends, wired pin to pin |
| From | Soak-rig board A, `J_BUS_OUT` (J9) |
| To | Board C, `J_BUS_IN` (J8) |
| Pins | 1, 2 = +12 V; 3 = +5 V; 4, 7, 8 = GND; 5 = CANH; 6 = CANL |
| Length | As long as the route needs, plus about 150 mm for a loop at board C's plug |
| Exit from the main stand | Right side wall, seen from the front |
| Strain relief | Tied to the tray at two points behind board C |

- **Fuses:** the main stand's PDU fuses 12 V at 5 A and 5 V at 2 A. All the rigs share those limits.
- **CAN termination:** the 120 Ω belongs only at the two ends of the bus. With the rack connected,
  fit board C's `J_CAN_TERM` jumper (J5) and remove board A's. CANH to CANL should read about 60 Ω
  with the power off.
- **Wire:** still open. The main stand uses 18 AWG for power and ground with genuine Molex 5556
  terminals. The stocked crimps take 20–28 AWG only.
- Check the cable pin by pin before connecting it. A swapped wire can put 12 V on the CAN or 5 V lines.

Sensor wiring on board C's `J11` (planned):

| Signal | Connection |
|---|---|
| Supply | 3.3 V, pin 1 or 2 |
| Ground | Pin 13 or 14 |
| OUT | Through 1 kΩ to pin 4 (`PA0`), with 100 nF from `PA0` to ground |

## Printed parts

Sliced for the X1C with Bambu Studio's 0.20 mm Standard profile, Bambu PETG Basic and a 5 mm brim.
No part needs supports.

| Part | Size (mm) | Weight | Time |
|---|---|---|---|
| Floor tray | 180 × 232 × 21 | 103 g | 2 h 40 min |
| Side wall, two mirrored | about 196 × 221 × 30 | 56 g each | 1 h 39 min each |
| Panel frame | 166 × 210.5 × 5 | 43 g | 1 h 14 min |

The frame is the owner's own `frame_20U_h4.7_rounded.stl`, or the design's copy of it. The walls
fasten to the tray with M3 × 12 screws into eight M3 × 5 × 4 heat-set inserts, and to the frame with
six M5 × 10 screws.

## Clamping

- The pad at the front of the tray sits 2.3 mm above the bench. A 100 N clamp on the unsupported pad
  gave a strength margin of only 0.64, so it could crack the tray.
- Put packing about 2.3 mm thick under it, tighten only until snug, and recheck during long tests.
- A fifth rubber foot under the pad is the recommended permanent fix. It isn't in the design yet.

## Estimated checks

Rig weights are **estimates from each rig's own design**. Nothing has been weighed. Each includes four
M5 mounting screws. A lighter rig makes the rack easier to tip, so rounding these up isn't cautious.

| Rig | Weight | Balance point |
|---|---|---|
| Drums, with the face without knobs | about 421 g | about 67 mm behind the panel, in line with the numbers |
| Sensor rig | 131 g | 13 mm behind the panel, 23 mm above its bottom edge |
| Cabin gauge with its one-gauge panel | about 108 g | about 3 mm behind the panel, 37 mm above its bottom edge |
| Four-gauge panel | 486 g (450–600 g suggested as a range) | about 12 mm behind the panel |

The cabin gauge's weight is worked out from its model's volumes. The motors and driver board in the drums' weight are themselves guesses.

Push at the top edge that tips the unclamped rack:

| Fitted | Forward | Back | Sideways |
|---|---|---|---|
| All three rigs | 3.7 N | 6.2 N | 3.7 N |
| Drums and sensor rig | 3.5 N | 5.2 N | 3.3 N |
| Drums only | 3.2 N | 4.3 N | 2.8 N |
| Sensor rig only | 1.6 N | 3.0 N | 1.7 N |
| One gauge only | 1.5 N | 3.0 N | 1.7 N |

With all three fitted, a backward push tips it at about 7.7 N at the sensor knob and 16 N lower down, at
86 mm above the bench. The twist from turning a knob wasn't calculated.

Strength, against a target margin of 3 for brief loads (PETG, 2 walls, 15 % infill):

| Load | Margin | Result |
|---|---|---|
| 36 N up on each front foot | 3.04 | Just passes |
| 30 N forward pull on one top frame screw, across the layers | 4.5 | Passes |
| 15 N backward at the top, feet held | 5.9 | Passes, moves 2.3 mm |
| 15 N sideways at the top, feet held | 2.0 at worst | **Fails**, moves 1.7 mm; about 10 N meets the target |
| 60 N down and 30 N back on the frame's top bar | 1.5, on an earlier tray | **Fails**: don't lean on it |

The last three treat the screwed joints as solid.

## Before the drum panel runs on 12 V

1. Check that every 28BYJ-48 label says 12 V, and measure the coils. About 50 Ω means the 5 V type,
   which would overheat.
2. Measure the motor current. With the main stand's load, it must stay under the shared 5 A fuse.
3. Stay with it for a first run with the coils held on. Don't leave it running alone until the motors
   and drivers are known to stay well below 55 °C, where PLA softens.

## Still open

- Measured weights of the drum panel, sensor rig and gauge panel.
- Trial fit of the gauge in its one-gauge panel, and of its flange above the frame's lower bar.
- Trial fit of the drum face on the real housing.
- Wire size for the bus cable.
- PETG for the printed parts (recommended over PLA near warm motors and under a clamp).
- Screws and feet: M3 × 12, M5 × 10, M5 × 16, M2.5 × 8 and stick-on rubber feet aren't confirmed in
  stock.
- Board C isn't assembled yet. Its four M2.5 screws cut into the plastic, although the owner prefers
  inserts; no M2.5 insert has been chosen.
- Which sensor magnets (8 × 3 and 4 × 2 mm) are diametric.

## Related

- [Base boards](base-boards.md): connectors and pinouts
- [Hardware standards](hardware-standards.md): wire, crimps and screws
- [Mechanical standards](../hardware/mechanical-standards.md): Dzus grid
