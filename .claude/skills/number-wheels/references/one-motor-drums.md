# One-motor drums: odometer carry

Real-size number drums for a small gauge, driven by a single 28BYJ-48. They show ground speed in the
drift gauge (APN-153). An OLED version of the same gauge is being tried beside it.

**The current carry design has not been printed.** Older drums were printed and the owner found their
size and print quality fine, but they used a different carry that doesn't work (see below).

- **Design:** "Drift gauge with drums" in [Gauge motor prototypes](https://claude.ai/artifact/G3t4Qa3jpnZuTYAZQjbf39)
  (private to the owner). It is the source of truth for sizes.
- **Test print:** `work/gauge-prototypes/drum-carry-and-oled-test-v2-x1c-pla.3mf` in the main checkout (gitignored).
  The two older plates there have the carry that failed.

## How it works

- Three drums turn on one 2 mm steel pin: hundreds, tens, ones.
- The motor turns only the **ones** drum, through two 2:1 gear steps. One motor turn is four drum
  turns, or 40 counts.
- After each full turn, two teeth on a drum push a small carry pinion a quarter turn, which moves the
  next drum by one digit. In between, a rim on the drum locks the pinion.
- A mark on the **hundreds** drum gives zero for the whole number.

| Item | Value (drawn) |
|---|---|
| Drums | 16 mm across, digits 4.4 mm high |
| Carry pinions | 8 teeth, module 0.75, 10.5 mm from the drums' pin |
| Drive gears | Module 0.8, 0.15 mm backlash |
| Pins | 2 × 20 mm steel rod, three of them |

- Print the carry pinions with their eight teeth on the bed. A plain export lays them upside down.
- Don't reuse the first drive, where a peg caught the next drum. Once caught, both drums turned
  together, so it couldn't count.

## Speed

Calculated at 400 steps/s, which is itself an _estimate_ until test T4.

| Move | Full steps | Time |
|---|---|---|
| One count | 50.95 | 0.13 s |
| 100 counts | 5,095 | 13 s |
| 0 to 600 | 30,568 | 76 s |
| Longest search for zero, all 1,000 counts | 50,947 | 127 s |

**The owner accepts this (2026-12-31).** The largest jump comes when the sim starts, and the rig is on
before the sim, so a slow zero search is fine.

## Firmware limits today

Read from `StepperMotor.h` on `main`; nothing has been run with these drums.

- `maxPos` is a 16-bit signed number, so it stops at 32,767 steps, or about 643 counts. A readout to
  999 needs a wider type. `wrap` mode does fit 50,947 full steps, but it may roll through 999 to 000.
- `sensor.maxSeekSteps` defaults to 2,000, about 39 counts. Set it above one full search.
- `home()` blocks until it finishes. Check what a two-minute search does to the node's CAN status and inputs.
- Half steps double every step count, which no longer fits any of these fields.

## Open

- Does the carry work in plastic, both ways, over many turns? One simulation stalled at the second carry.
- Zero sensor: the mark is drawn, the sensor isn't chosen. The ITR20403 used in the other gauges doesn't fit.
- Play: about half a digit, assuming 3° of play in the motor. Measure it.
- Shaft fit on the motor: same hole as the radio's motor gears. See [test-log.md](test-log.md).
