# ARC-51 radio wheels: one motor per drum

Ticket [#171](https://github.com/OpenSkyHawk/OpenSkyhawk/issues/171) and the `ARC-51A_UHF` schematic
still describe the OLED version. Don't change either because of a prototype result.

The motor-per-drum display once drawn for the APN-153 is paused. That gauge's speed readout is now
tried with [one-motor drums](one-motor-drums.md).

## How it works

- Three 45 mm drums on one fixed axle: **tens** (22–39), **ones** (0–9 twice), **kHz** (00–95 in 5s).
  Each has 20 places of 18°. The tens drum uses 18 of them, so two are blank.
- One 28BYJ-48 per drum, 30-tooth motor gear to 40-tooth drum gear. Tens and kHz go through a loose
  gear in between, which doesn't change the ratio.
- One 5 × 5 × 5 mm magnet per drum passes one A3144 hall switch once a turn, to find zero.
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
