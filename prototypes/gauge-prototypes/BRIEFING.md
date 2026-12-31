# Cabin pressure gauge: pick-up briefing

Written 2026-12-31, while the boards and parts were on order. Goal: build and test **one** gauge, then
decide on the other nine.

## Where it stands

- **Boards:** `Gauge_Motor_Board` and `Gauge_Main_Board` 0.1.0, in `PCB/Center_Console/Instrument_Panel/`,
  match the fabrication files. 5 panels ordered, each with 2 motor and 2 main boards: 10 gauges' worth.
  `Cabin_Pressure` in the same folder is the old single-board design. Don't build it.
- **Case:** the split case is designed, not printed. The design is the private "Split gauge case" 3D Builds
  artifact.
- **Nothing has been built, powered, printed or weighed.** Fits and light levels are model results.
- **Files:** test pieces in `cabin-test-pieces/`, board scripts and the ordered panel in `pcb/`. The ready
  print file `cabin-test-print.3mf` is only in the local `work/gauge-prototypes/cabin-test-pieces/`.

## Before the boards arrive

1. **LED polarity.** Meter-test one red 5050 from each reel in diode mode. When it lights, the red probe is
   on plus. Note which side the cut corner is on. The board's triangle marks **plus**. The datasheet and
   `docs/_source/kicad.md` disagree about the corner, so go by the meter, then fix whichever is wrong.
2. **Test print** (`cabin-test-print.3mf`, PETG, about 14 g, no supports). Check the lip, the front section,
   the bezel skirt, the board groove and the light guide. **Watch the 0.25 mm wall beside the 12 V light
   shaft:** if it doesn't print, thicken it before printing a full case.
3. **Panel test cut** (`cabin-test-panel.dxf`): 68 × 68 mm, 51.2 mm hole, four 3.4 mm holes. No kerf
   allowance is included. Check the 0.98 mm strip between the hole and the light channels.

## When the parts arrive

1. Receive both purchase orders in InvenTree and count the parts.
2. Find a 2-pin jumper cap for J4 and enough XH crimps for one 9-wire cable. All ten gauges need 90 to 180
   crimps; 140 were on hand.
3. Look over the bare boards. Try one bare board in the printed groove before soldering.

## Build one gauge

1. **Motor board front:** hand-paste and reflow the 8 LEDs, using the meter result.
2. **Back of both boards:** paste through the bottom stencil, place and reflow. The LEDs hang underneath in
   this pass, so don't bump the panel.
3. **By hand:** zero sensor, motor, pin rows, sockets, 9-pin plug, J4 header.
4. Check for shorts from 12 V, 5 V and 3.3 V to GND and to each other **before** any power.
5. Put the cap on **J4** (one motor board).

The pin rows are offset so a board turned 180° won't plug in, but it can still go in one pin off. Check that
all 12 pins are seated.

## Cable: PanelGroup `J_SR` to gauge J1

| Gauge J1 | Signal | Goes to |
|---|---|---|
| 1 | SCK | `J_SR` 1 |
| 2 | LATCH | `J_SR` 7 |
| 3 | LOAD | `J_SR` 6 |
| 4 | DATA_IN | `J_SR` 2 (MOSI) |
| 5 | DATA_OUT | `J_SR` 3 (MISO) |
| 6 | BL_RETURN | `J_BL1` 2 (dimmed return) |
| 7 | +12 V | `J_BL1` 1 |
| 8 | GND | `J_SR` 4, and the supply's ground |
| 9 | +5 V | 5 V supply; `J_SR` has no 5 V |

Leave `J_SR` 5 (3.3 V) unconnected: the gauge makes its own. It isn't a straight-through cable.

## Power-up test, case open

Use a current-limited supply, and have someone qualified check the wiring first.

1. **Main board alone, 5 V:** the 5 V light (D1) and 3.3 V light (D2) come on. Measure 3.3 V.
2. **Add 12 V:** D3 comes on.
3. **Both boards, power off to plug in:** repeat. Nothing should get hot.
4. **Dial lights:** ground BL_RETURN. Expect two strings at very roughly 17 mA each (calculated).
5. **Motor, then sensor, then DCS**, with the firmware below.
6. **Closed case:** run about 1 hour, checking the temperature.

## Firmware

- **One gauge should work with today's `ShiftBus`** (from reading the code, not tested). The '595 is first
  after DATA_IN and the '165 is last before DATA_OUT, so a one-byte frame reaches both.
- **Two or more gauges on one loop won't work yet.** `ShiftBus` expects separate input and output chains. Our
  loop alternates them, two bytes per motor board. Do this work before any two-board or multi-gauge setup.
- **Use firmware with the #423 fix** (merged): before it, a '595 gauge never homed at power-up.

| Function | `PinRef` |
|---|---|
| Coils 1 to 4 (AIN1, AIN2, BIN1, BIN2) | '595 chip 0, bits 0 to 3 |
| Zero sensor | '165 chip 0, bit 0 |
| Spare inputs: KNOB_A, KNOB_B, BUTTON | '165 chip 0, bits 2, 3, 4 |
| Spare outputs OUT5 to OUT8 | '595 chip 0, bits 4 to 7 |

- The sleep pin is always on, so pass no sleep pin. Motor off means all four coil bits low.
- The sensor should read **HIGH when the arm blocks it**, so set `activeLow = false` (the default is `true`).
  Confirm with `bench_probe165` before homing.
- Start with `HomeMode::STALL`, then try `SENSOR`.
- Useful tests: `bench_probe595`, `bench_probe165` (ShiftBus); `step_pattern`, `home_stall`, `home_sensor`,
  `cal_range` (StepperMotor). Their pins may need changing to the table above.
- DCS-BIOS control: `CABIN_ALT`. The dial needs calibrating.

## Go or no-go for the other nine

- [ ] Needle homes every time and follows DCS smoothly
- [ ] Dial lighting is even and dims cleanly
- [ ] Status lights are visible through the clear guides
- [ ] Case closes without forcing, and the screws and inserts hold
- [ ] Nothing overheats in the 1-hour closed test
- [ ] LED mark and any other fixes are listed for the next board revision

For the nine: order more XH crimps and a few spare X27.589 motors (exactly 10 on hand), and carry the split
case into the main gauge model, which still has M2 bezel screws and the older panel hole.

## To resume

Say: *"Read `prototypes/gauge-prototypes/BRIEFING.md`. The boards arrived; let's build the first gauge."*
Include the LED meter result and what happened with the test print and panel cut.
