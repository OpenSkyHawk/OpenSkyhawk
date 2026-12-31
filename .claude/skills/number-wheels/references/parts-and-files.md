# ARC-51 radio wheels: parts and files

For the drift gauge's drums, see [one-motor-drums.md](one-motor-drums.md).

## Where things live

- **3D design:** [Radio frequency wheels](https://claude.ai/artifact/VTnkXg2XgrGqgMDj9X7t32) (private to the
  owner). This is the source of truth for geometry. Change it there; don't edit print files.
- **Print files:** `work/arc51-number-wheels/` in the **main checkout**. `work/` is gitignored, so
  linked worktrees and fresh clones don't have it. The first line of `git worktree list` gives the main checkout.
- **Backup of the design's text files and generator:** `work/arc51-number-wheels/radio-files-v18/design-source/`.
- **UV jig:** [design](https://claude.ai/artifact/6VM6kkn7WJLGadeYdaMFx3) (private to the owner), files in `work/uv-rotary-jig/jig-v2/`. Shelved.
- **APN-153 display, one motor per drum:** [design](https://claude.ai/artifact/7Hytwn9DmyCXWnH3bV1bzi) (private to the owner). Paused; don't print
  its housing, since a long motor post fails the strength check.

## Which file to print

| Part | File | Notes |
|---|---|---|
| Housing halves, light holder, rails, wire cover, sensor bar | `print-files-default-settings/shell-and-lights-one-plate.3mf` | X1C, 0.2 mm PLA, about 4 h 35 min. Its light holder is the old three-window one |
| Light holder, five windows (v18) | `radio-files-v18/light-holder-five-windows.3mf` | X1C, about 32 min, 7 g black, 2 g white. Replaces the three-window holder; fits the v16 shell and its two rails, which are not in this file |
| Drums, two-color | `print-files-default-settings/drums-two-color-h2c.3mf` | H2C, 2 h 9 min, 28 g black, 2 g white |
| Drums, two-color | `print-files-default-settings/drums-two-color-x1c.3mf` | X1C, 2 h 46 min, 30 g black, 18 g white |
| One test drum (0–9) | `print-files-default-settings/drum-color-test.3mf` | X1C, 1 h 9 min |
| Gears | `print-files-default-settings/five-gears.3mf` | Five gears, on the plain 0.12 mm profile. Motor gears alone: `motor-gears-plain/`. Test one on a motor first |
| Front panel, one piece | `print-files-default-settings/front-panel.3mf` | Replaces the three laser-cut layers for testing |
| Light strips, printed | `print-files-default-settings/light-strips.3mf` | Optional |

These files carry no walls, infill or layer settings of their own, so the slicer's profile decides.
They have the same shapes as the v8, v14, v16 and v17 files they came from.

Other version folders are superseded. The motor seat and slot test pieces in `tonight/` and
`radio-files-v13/` are finished; only the `-flipped` ones there have the right orientation.

Drums print gear side down with no supports. The housing's zip tie slots need no supports either.
PLA is a trial choice for the housing: test T5 decides whether it must be PETG.

## Key sizes

| Item | Value |
|---|---|
| Drum | 45 mm across, wall 1.6 mm; 18.9 mm wide (tens, kHz) or 7.7 mm (ones) |
| Digits | 6.5 mm high, 0.9 mm strokes, inlaid 0.8 mm deep |
| Gears | Module 1; drum 40 teeth, motor 30, backlash 0.15 mm |
| Axle | 10 mm, 0.3 mm play |
| Magnet to sensor | 0.8 mm (_estimate_, untested) |
| Window | 62.8 × 12.5 mm, centered on the numbers |
| Panel | 146.05 × 85.725 mm (9 units); mounting holes 136.525 × 57.15 mm, 5.6 mm for M5 |
| Knobs | 50 mm apart, 28.5 mm below the numbers |
| Motor | Body 28 × 19 mm, screws 35 mm apart, shaft 8 mm off center |

## Inserts and screws

Hole sizes, the lip, tie slots and other shared shapes are in the `cad` skill's
[building blocks](../../cad/references/building-blocks.md). This is only what the radio uses.

- 21 × M3 inserts: **5 mm** long in the 4 faceplate holes and the 5 that join the halves, **3 mm** in the other 12.
- 4 × M2 inserts for the board.
- Screws: M3 × 12 joins the halves, M3 × 14 with 7 mm washers holds the panel layers, M3 × 16 the
  wire cover, M3 × 8 the tens and kHz motors, **M3 × 6 the ones motor**, **M3 × 5 the kHz loose gear**
  (longer hits the bottom), M2 × 6 the board.

The design's **Build it** tab has the full assembly order. Three points that are easy to miss:

- The light holder goes in **before** the kHz drum, arrow up.
- The ones motor's gear goes on with its recessed, toothed end **toward** the motor.
- Don't turn a drum by hand with its motor geared in. It can strip the motor's gearbox.

## Bench mounting

The drums go on the [deep rig test rack](../../../../docs/_source/deep-rig-test-rack.md), below the
AS5600 sensor rig. There they use a printed 6-unit face without knobs, drawn in the rack's design.
That page lists which units they take, the bus cable, the shared 5 A fuse on 12 V and the motor checks to do before power. The rack is designed, not printed.
