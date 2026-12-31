---
name: number-wheels
description: OpenSkyhawk mechanical number wheels — motor-driven drums that show digits, as an alternative to OLED readouts. Covers both types, one motor per drum (ARC-51 radio frequency) and one motor for all drums with an odometer carry (drift gauge ground speed). Use when choosing, designing, testing or changing number wheels, their 28BYJ-48 motors, gears, carry pinions, zero sensors, front lighting, housing or two-color drums; when bench-testing ULN2803/ShiftBus stepping or homing for them; or when designing their driver board. Holds what is proven, what is only estimated, and where the files are.
---

# Mechanical number wheels

**Status (2026-12-31): prototypes.** Number wheels are being tested as an alternative to the OLED
readouts, which stay the production choice until the owner decides otherwise. Don't change a ticket
or schematic because of a prototype result.

## Two types

| | One motor per drum | One motor, odometer carry |
|---|---|---|
| Used for | ARC-51 radio frequency | Drift gauge (APN-153) ground speed |
| Drums | Three, 45 mm across | Three, 16 mm across |
| How digits carry | Each drum moves by itself | Each full turn moves the next drum one digit, as in a car's odometer |
| Zero sensors | One per drum | One, on the hundreds drum |
| Suits | Values that jump, and drums that don't count in order | Values that change gradually, and small spaces |
| Weak point | Three motors, drivers and sensors | Slow on big jumps, and small carry parts |
| State | Partly tested on real parts | Current carry design not printed |
| Read | [arc51-radio.md](references/arc51-radio.md) | [one-motor-drums.md](references/one-motor-drums.md) |

**Choosing:** work out the largest normal jump in motor steps first. At an _estimated_ 400 steps/s,
the drift gauge takes about 13 s for a change of 100. The same gearing would take the radio over
3 minutes from 225 to 399 MHz, so the radio keeps one motor per drum.

## Read the page for your session

| Session | Read |
|---|---|
| Any print, fit, motor, magnet or light test | [test-log.md](references/test-log.md): results so far, then the open tests with pass criteria |
| Driver board, wiring, firmware | [electronics.md](references/electronics.md) |
| Changing or reprinting a radio part | [parts-and-files.md](references/parts-and-files.md) |

Discipline rules stay in their own skills: `pcb-design`, `firmware`, `cad`.

**Optional personal skill:** `inventree-parts` (stock, part numbers, orders, cost) is not in this repo.
If it is in your skills list, use it for inventory work; if not, skip those steps.

## Shared by both types

- **Motor:** 28BYJ-48, **12 V** version, on a ULN2803. The seat and shaft sizes are in the `cad` skill's
  [building blocks](../cad/references/building-blocks.md).
- **DCS drives the drums.** Knobs are encoders that only report turns; nothing links a knob to a drum.
- **Zero is found at each start.** The rig is powered up before the sim, so the owner accepts a slow search.
- Every drum shows whole digits only when it stops on one, so count steps from zero without rounding as you go.
- Simple to print beats clever.

## Rules for a test session

1. Take one open test from the log. Confirm its facts are still current before starting.
2. Record the result in `test-log.md`: date, file or version, material, what was measured. Keep the
   owner's observations separate from calculated values.
3. **A figure marked _estimate_ is not a spec.** Don't put it on a board or in another document
   until a test confirms it.
4. Print a test piece in the same orientation as the real part, and check its underside for bed contact.
5. Try a carry mechanism over many turns, both ways. One turn proves nothing: the first one-motor
   drive looked right until both drums locked together.
6. If a result changes an owner decision, ask before updating it.
7. Tickets and published docs change only when the owner chooses wheels over OLEDs.
