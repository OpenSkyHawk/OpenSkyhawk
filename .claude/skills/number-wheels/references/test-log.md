# Number wheels: test log

Dates are 2026-12. "Owner" means the owner tried the physical part. "Calculated" and "sliced" mean
nobody has seen it in plastic. Results are from the ARC-51 radio wheels unless a row says otherwise.

## Proven on real parts

| What | Result | Source |
|---|---|---|
| Motor gear on the 28BYJ-48 shaft | Bore 5.15 mm round, 3.15 mm across the flats. **Mixed.** First test gear: good fit, stable, pushes on until the shaft's shoulder. Gears from the five-gear plate: far too tight, would not go on. Both files have the same hole. Owner printed the test gear with the slicer's plain 0.12 mm profile, and suspects the plate's built-in settings (4 walls, 60% infill). Not confirmed; next try is `motor-gears-plain/1-motor-gear-try-first.3mf`, which has no built-in settings. 2026-12-31: the latest gears do go on, but take more force than they should. T11 picks a better hole | Owner, PLA |
| Motor seat v2 | Fits. v1 didn't: the blue cable box has side lips about 16.6 mm wide against the can | Owner |
| M3 inserts | 4.0 mm hole, 4.7 × 0.5 mm lead-in. "Perfect". Kit is M3 × 3, 4 and 5 long, all sold as 4 wide; true outside diameter not measured | Owner |
| Drums on the axle | Spin fine, slight wobble. 0.3 mm play | Owner, v8 white drums |
| Gear mesh | Small gear turned the first drum with no resistance; motors and gears fit the shell | Owner, v8 shell |
| Housing's lip | Lines up, no wobble, not snappy | Owner, test piece |
| Curved zip tie slots | Ties slide through in both directions. Print **without** supports, which block them | Owner, test piece |
| Cable holes | JST plugs pass through the large side opening. The two small closed holes were too small, so they became one open notch | Owner, v8 shell |
| Faceplate opening | Sat 1.85 mm too high for the numbers. Centered since v15; the corrected panel is not printed | Owner, v8–v14 panel |
| Light holder | Can be fitted upside down. An "up" arrow was added in v15 | Owner |
| Knob bore (APN-153 knob, 6 mm splined shaft) | 6.0 mm was best: snappy, no slip | Owner |
| Drift gauge drums, first version (12.4 mm across) | Size OK, "printed decently". Fit, mesh and play not reported. Its carry could not count and was replaced | Owner, PLA, 0.12 mm |
| Two-color drums behind the light holder | Digits read clearly, white on black. Drums set by hand, so they sat about 1 mm low; parts of the next numbers show above and below. Digit spacing 3-9 and 9-6 measured equal within about 0.2 mm (drawn 11.2 mm center to center). The decimal point was drawn 0.35 mm lower than the digits' bottom edge; fixed in v18 | Photo from owner, 2026-12-28 |

## Known only from calculation or slicing

- Window shows whole digits from about 19.8° above or below. Light strips start to show at about 23°.
- Ones gear to drum: smallest gap about 0.15 mm over one tooth pitch. The CAD tool's own full-turn check stays inconclusive.
- Two-color drums (v17) sliced clean at 0.2 mm; digits come out complete, with open middles.
- Drum, inlay and housing do not overlap in the 9-unit assembly.
- Light holder v18 (not printed): five windows 7.3 wide × 7.6 tall, like the DCS panel, with 3.9 mm bars. Straight on it just hides the neighboring numbers; whole digits still show to about 19.9° above or below.
- That shorter window costs light: about 10% less on the digits, and the outer 0.2 mm or so of each digit's top and bottom gets only the farther LED row (bare LEDs, estimate). Check in T8. If the ends look dark, make the windows taller (8.0 mm), and accept a sliver of the next number.
- Decimal point v18: 1.8 mm across, bottom level with the digits.

## Open tests

Each row is meant to be its own session.

| # | Test | Setup | Pass when | Then |
|---|---|---|---|---|
| T1 | **v16 shell** | `shell-and-lights-one-plate.3mf` | Halves close empty, then with the light holder; rails slide by hand; cover and sensor bar lie flat | Fit inserts, motors, gears, drums |
| T2 | **Two-color drums** | `drums-two-color-h2c.3mf`, or the X1C file | White looks solid, no black smeared in the digits, drums spin freely on the axle | Settle color and layer height |
| T3 | **Magnet and hall sensor** | One drum, 5 × 5 × 5 magnet with its south pole outward, A3144 0.8 mm away on 12 V, 10 kΩ from output to 3.3 V | One clean switch per turn; the same zero from the same direction, over many turns | Confirms the gap, the sensor bar and the homing method |
| T4 | **Motor stepping** | One motor, ULN2003 board, 12 V, full step | Finds the fastest speed without lost steps, with a drum fitted. Start at 400 steps/s | Sets the speed limit and how long a frequency change takes |
| T5 | **Motor heat** | Motor in its seat, coils held on for 10 min or more, then with coils off when still | Housing stays well below where its material softens (PLA about 55 °C) | PLA or PETG; whether coils must switch off at rest |
| T6 | **Holding with coils off** | Drum with its magnet fitted, coils off, tap and shake | Number stays put | Allows coils off at rest |
| T7 | **Coil current and driver** | Measure coil resistance and current at 12 V; ULN2803 fed by a 3.3 V 74HC595 | All coils switch fully; driver stays cool with three motors | Board supply, fuse and copper sizes |
| T8 | **Lighting** | Ten 3 mm red LEDs, two rows of five, 150 Ω each row, 12 V; with and without light strips | Digits evenly lit at normal viewing angles, decimal point visible | LED type, resistor, strips or none |
| T9 | **All three drums** | T3, T4 and T7 together, run from the shift registers | All three find zero, then show any frequency from 225.00 to 399.95 without drifting | Go or no-go for the board |
| T10 | **DCS** | T9 plus the frequency outputs in [electronics.md](electronics.md) | Drums follow the sim both ways, including at 0/9 and 00/95 | Wheels or OLED: owner decides |

| T11 | **Motor shaft fit** | `work/motor-shaft-fit-test/motor-shaft-fit-test.3mf`: five hubs, 1 to 5 dots = hole 0.15, 0.20, 0.25, 0.30 and 0.35 mm oversize. Use the gears' filament, printer and 0.12 mm profile. Start with 5 dots, the loosest | One pushes on by hand, all the way, and doesn't slip or wobble | One hole size for every 28BYJ-48 gear, both wheel types |
| T12 | **One-motor carry** | `drum-carry-and-oled-test-v2-x1c-pla.3mf`, turned by hand first, then by the motor | Counts 000 to 999 and back without a skipped or half digit | Drums or OLED in the drift gauge: owner decides |

Do T3, T4 and T7 before the board layout. They can change its parts.

## Shelved

- **UV printing the numbers:** printer clogged on 2026-12-27. The rotary jig (v2) is designed but not
  printed, and its grip end uses guessed rotary sizes. Not needed for two-color drums.
- **Laser-cut panel layers:** a one-piece printed panel stands in for all three.
