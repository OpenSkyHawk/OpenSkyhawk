---
name: number-wheels
description: OpenSkyhawk mechanical number wheels — motor-driven drums that show digits, prototyped as the ARC-51 radio frequency display (APN-153 speed display next). Use when testing or changing the wheels, their 28BYJ-48 motors, gears, magnets and hall sensors, front lighting, printed housing or two-color drums; when bench-testing ULN2803/ShiftBus stepping or homing for them; or when designing the ARC-51 wheel driver board. Holds what is proven, what is only estimated, and where the files are.
---

# Mechanical number wheels

**Status (2026-12-27): prototype.** These wheels are being tested as an alternative to the OLED
readouts. Ticket [#171](https://github.com/OpenSkyHawk/OpenSkyhawk/issues/171) and the
`ARC-51A_UHF` schematic still describe the OLED version, which stays the production choice until
the owner decides otherwise. Don't change either because of a prototype result.

The radio comes first. The APN-153 is paused and gets the proven parts carried over once.

## Read the page for your session

| Session | Read |
|---|---|
| Any print, fit, motor, magnet or light test | [test-log.md](references/test-log.md): results so far, then the open tests with pass criteria |
| Driver board, wiring, firmware | [electronics.md](references/electronics.md) |
| Changing or reprinting a part | [parts-and-files.md](references/parts-and-files.md) |

Discipline rules stay in their own skills: `pcb-design`, `firmware`, `cad`.

**Optional personal skill:** `inventree-parts` (stock, part numbers, orders, cost) is not in this repo.
If it is in your skills list, use it for inventory work; if not, skip those steps.

## How it works

- Three 45 mm drums on one fixed axle: **tens** (22–39), **ones** (0–9 twice), **kHz** (00–95 in 5s).
  Each has 20 places of 18°. The tens drum uses 18 of them, so two are blank.
- One 28BYJ-48 **12 V** motor per drum, 30-tooth motor gear to 40-tooth drum gear. Tens and
  kHz go through a loose gear in between, which doesn't change the ratio.
- **DCS drives the drums.** The three knobs are EC11 encoders that only report turns; nothing links
  a knob to a drum.
- One 5 × 5 × 5 mm magnet per drum passes one A3144 hall switch once a turn, to find zero at each start.
- Red LEDs sit **in front** of the drums, above and below the window. There is nothing electrical inside a drum.

## Decided by the owner

- One motor per drum. Simple to print beats fewer motors.
- Everything stays within the panel's height. Extra room goes to the **back**.
- Test panel: 9 Dzus units. The real ARC-51 panel is 13; the design keeps both as a setting.
- Shift registers feed ULN2803 drivers. Surface-mount chips, JST-XH plugs, boards under 100 × 100 mm.
- Black drums with white numbers printed in (two filaments), decimal point printed into the light holder.
- M3 heat-set inserts in **4.0 mm** holes. Proven, so don't "correct" them.
- All cables leave through the housing's left side, under the wire cover.
- Not now: squelch switch, EC11 knob fit, laser-cut panel layers.

## Rules for a test session

1. Take one open test from the log. Confirm its facts are still current before starting.
2. Record the result in `test-log.md`: date, file or version, material, what was measured. Keep the
   owner's observations separate from calculated values.
3. **A figure marked _estimate_ is not a spec.** Don't put it on a board or in another document
   until a test confirms it.
4. Print a test piece in the same orientation as the real part, and check its underside for bed contact.
5. If a result changes a decision above, ask the owner before updating the decision.
6. Tickets and published docs change only when the owner chooses wheels over OLEDs.
