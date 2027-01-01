# Number wheels: electronics and firmware

Written for the ARC-51 radio. The motor, driver and sensor inputs apply to both types; for the
single-motor drums, also read [one-motor-drums.md](one-motor-drums.md).

Nothing here has been built or bench-tested as a circuit. The board in the 3D model is a stand-in
that reserves space. Tests T3–T9 in [test-log.md](test-log.md) come first.

## Fixed inputs to the design

- Motors: 28BYJ-48, **12 V** version (owner). Read the label on each
  one before powering it, since the 5 V version looks the same. Red wire and the
  drivers' COM pin go to **+12 V**.
- The 28BYJ-48 uses a **ULN2803** (or ULN2003 on the bench), never a DRV8833. The "steppers never on
  12 V" row in `hardware-standards.md` is about the DRV8833 and doesn't apply here.
- [#228](https://github.com/OpenSkyHawk/OpenSkyhawk/issues/228) is the ticket for this driver and its
  firmware, including the number multiplier below. It starts with a bench test of one 12 V motor.
- Closest precedent: `Firmware/ScratchPad/ADI/adi-3axis-design.md` on `main` (same motor, driver and
  sensor). Its magnet sizes and gaps are estimates too.
- Hall sensors: A3144, powered from +12 V. Its output is open-collector and gets a 10 kΩ pull-up to
  **3.3 V, never 12 V**. The magnet's south pole faces the sensor.
- Logic runs at 3.3 V. No 5 V is needed.

## Channel count

| Function | Lines | Suggested parts |
|---|---|---|
| Three motors, 4 coils each | 12 outputs | 2 × 74HC595 → 2 × ULN2803 (16 channels) |
| Three hall sensors | 3 inputs | 2 × 74HC165 (16 inputs, 9 used) |
| Three EC11 encoders, A and B | 6 inputs | same 74HC165s |

- An MCP23017 is a poor fit for the motors: one measured about 490 steps/s, shared across all of them.
- #228 asks for a 10 kΩ pull-up on the 74HC595's `/OE`, so that coils stay off until the first clean frame.
- `hardware-standards.md` asks for bias resistors on all eight inputs of every 74HC165, used or not.
- This count covers the frequency display only. The real panel also has preset channel, mode,
  volume and squelch controls: see #171.

## Board space

| Item | Value |
|---|---|
| Outline | 66 × 47 mm × 1.6 mm. The settings allow up to 95 mm, but the housing sets the real limit |
| Mounting | Four M2 screws into M2 inserts, holes 3.5 mm in from the edges. The two holes on the right half are slots, 3.4 × 2.8 mm |
| Cable notches | Left edge 9.8 × 8.7 mm for motors, sensors and lights. Bottom edge 9 × 5.6 mm for the knobs |
| Behind the board | 8 mm, where the cables come in |
| Plugs | Face out of the open back; the rim stands 3.4 mm past the board |

Take exact positions from `board.part` in the 3D design, not from this table.

## Connectors (proposed, not confirmed by the owner)

| Plug | Pins | Carries |
|---|---|---|
| 3 × JST-XH | 5 | One motor each. Check that the motor's own plug fits |
| JST-XH | 8 | Sensors: 12 V, ground, 3 signals. Lights: 12 V, 2 returns |
| JST-XH | 10 | Three encoders |
| JST-XH | 7 | Shift register leg from the host (`J_SR` in `hardware-standards.md`) |
| Mini-Fit Jr 2 × 2 | 4 | Power |

The sensors are daisy chained: one shared 12 V, one shared ground, three separate signals, so five
wires in the sensor bar.

## Lights

Two strings of five red 3 mm LEDs, one above and one below the window. Each runs from
`+12V_BACKLIGHT` through its own 150 Ω to `BACKLIGHT_SW_RETURN`. At 2.0 V per LED that gives about
13 mA. Measure the LEDs first; if five of them add up to less than 9.7 V, use a larger resistor.

## Motion

| Quantity | Value |
|---|---|
| Motor, full steps per output turn | 2037.886 (use this, not 2048) |
| Motor turns per drum turn | 40 / 30 = 1.3333 |
| Full steps per drum turn | 2717.18 |
| Full steps per number (18°) | 135.86 |
| Drum turn at 400 steps/s | about 6.8 s; one number about 0.34 s |

- Count from zero and round only at the end, or the errors add up.
- The ones drum carries 0–9 twice, so a digit has two places. Take the nearer one.
- Skip the tens drum's two blank places.
- Save one offset per drum: steps from the sensor switching to its first number (22, 0, 00).
- Always approach the sensor from the same direction, so that gear play doesn't move zero.
- The ones motor is mounted facing the other way from the tens motor. Confirm each direction on the bench.

### Work in numbers, not steps

**Owner's direction (2026-12-31), not written yet (#228, second PR).** The drum code keeps its position
as the **number shown** and works out the motor steps. Changing the motor or gears then changes only
the setup.

| Setup | Motor steps per turn | Gear ratio, motor turns per drum turn | Positions per drum turn | Steps per position |
|---|---|---|---|---|
| Radio drum (40:30 gears) | 2037.886 | `40.0 / 30.0` | 20 | 135.86 |
| One-motor drums, ones drum | 2037.886 | `(1.0 / 2.0) * (1.0 / 2.0)` | 10 | 50.95 |

- Write the gear ratio as a formula, one fraction per gear stage, not a rounded number: 1.33 instead of
  `40.0 / 30.0` drifts. Keep the `.0`, because `40 / 30` is 1 in C++.
- Always work out the target from zero, then round once. Adding rounded moves together drifts.
- `StepperMotor` still counts single steps underneath, for speed control and stopping between numbers.
- The loop length (20 places, or 1,000 counts) belongs in the same setup, for the shorter way round.

## DCS-BIOS outputs

From #171: `ARC51_FREQ_XX000` (tens drum), `ARC51_FREQ_00X00` (ones drum) and `ARC51_FREQ_000XX`
(kHz drum). Check the scaling of each before trusting it; the ticket already flags the preset
channel's. The knobs are `ARC51_FREQ_10MHZ`, `ARC51_FREQ_1MHZ` and `ARC51_FREQ_50KHZ`, planned as
`RotaryEncoder` in DIR mode.

## Firmware state

- `StepperMotor` has `make28byjConfig(gearRatio)`, full and half steps, sensor homing for any magnet
  width, `wrap`, `autoRecal` and `releaseAfterMs` (#228). ShiftBus pins go in through `PinRef`.
- Speed, homing rate and release time are guesses until the bench test (#436).
- Not written yet: the position code above.
- The coil order is IN1, IN3, IN2, IN4 for both step types.
- **Unsettled:** full or half steps. The ADI notes chose full steps; the bench test decides (T4, #436).

## Settle before layout

1. Host connection. The radio is planned as a sub-panel of Right_Navigation (node 2) on an I²C leg.
   Wheels need a shift register leg and 12 V, which that plan lacks.
2. Ground return: `J_SR` has a single ground pin. Work out the motor current's path once T7 gives real figures.
3. Whether the encoders and the other ARC-51 controls live on this board or stay on the MCP23017 board.
4. Coil current, supply and fuse size, from T7.
5. Whether 66 × 47 mm holds all the plugs. If not, the housing can grow to the back.
