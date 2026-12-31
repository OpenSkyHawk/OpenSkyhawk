# #291 faceplates — what blocks the DXF

> **2026-10-15:** P1's separate momentary and J11 indicator LED were merged into one
> R16-503 16 mm illuminated pushbutton (`SW-PUSH-R16503-*`). P1 drops from 10 cutouts to 9,
> the rig from 22 to 21 — but still 19 face stations, because the one hole carries both the
> momentary and its independently driven LED. `X5[4]` on row 1 is now free: re-space row 1 to
> four across, or leave the slot empty. That is a placement call, so the model leaves it.

Geometry is verified (`check_rig_geom.py`: 31 pass, 0 fail). What is left is **measurement**.
Fill the `PARTS` table in `rig_geom.py` and re-run; the checker turns each `?` into a pass or
a fail. Nothing below is invented — every blank is a real unknown.

## Column meaning

**Ø budget** is the largest diameter that station can take before it hits its nearest
neighbour, the M5 head (Ø8.5) or the plate edge, with a 1 mm web.

The station positions it is computed from are **provisional** — inherited from the indicative
layout drawing, to be replaced when you lay the real parts out. So read the budget as *what the
drawn spacing would allow*, not as a limit you have to design to. The three rules in §4 are what
actually bind, whatever spacing you choose.

## 1. Plate openings

| Panel | Station | ×  | Ø budget | Need |
|---|---|---|---|---|
| P2 | X27 gauge | 3 | **35.47** | shaft hole Ø **and** dial/bezel OD — two numbers, the dial is what the budget binds |
| P1 | pot | 2 | 23.00 | bushing Ø |
| P1 | ladder rotary | 1 | 23.00 | bushing Ø + locating-tab hole (position + Ø) |
| P1 | encoder (EC11) | 1 | 23.00 | bushing Ø |
| P1 | 5-pos rotary | 1 | 23.00 | bushing Ø + locating tab |
| P1 | encoder (MCP) | 1 | 23.00 | bushing Ø |
| P1 | R16-503 illuminated pushbutton | 1 | 23.00 | panel hole Ø — series nominal **16**, unconfirmed like the rest. One hole, two stations |
| P1 | LED (MCP-driven) | 1 | 23.00 | hole Ø — **bare LED or a bezel holder?** |
| P4 | encoder | 1 | 31.00 | bushing Ø |
| P4 | '595 LED | 4 | **9.00** | hole Ø — 10 mm pitch, so a 5 mm bezel holder (typ. Ø8–9) leaves ≤1 mm web |
| P3 | SSD1306 window | 3 | **38.00** | glass window w×h **and** module PCB w×h |
| P1/P4 | toggle 12 mm | 2 | 23.00 / 29.00 | **known: Ø12.6** (`Toggle12` library part) |

## 2. Behind-panel bodies — the rear window

Rear window, in stack coordinates: **x 13.00 → 133.05** (120.05 wide) for every panel, and
**y 10.00 → 180.50** for the stack. Per panel that works out to:

| Panel | Position | Usable local y | Lost |
|---|---|---|---|
| P2 gauges | top | 10.00 → 57.15 | **top 10 mm** behind a frame bar |
| P1 board A | — | 0 → 57.15 | none |
| P3 displays | — | 0 → 38.10 | none |
| P4 ShiftBus | bottom | 0 → **28.10** | **bottom 10 mm** behind a frame bar |

Bounding box (w × h × depth) still needed for: X27.589 motor, DRV8833 module, SSD1306
module PCB, EC11 body, pot body, R16-503 body (16 mm panel-mounts are deep, and the body is
wider than the hole — measure across the terminals), TCA9548A breakout, MCP23017 module,
ADS1115 module, and the '165/'595 perfboard.

**P4 is the tight one.** The perfboard carrying two DIP-16s, eight bussed 10 k bias
resistors, three 33 Ω series resistors and the LED series resistors has to live in
120.05 × 28.10 mm. Measure the perfboard you intend to use before this plate is cut — if it
does not fit, the fix is to move P4 off the bottom of the stack, which is free (the stud
rows stay half-integer whatever the order).

## 3. Two decisions, not measurements

- **Plate thickness.** Taken as 1.5875 mm (1/16", per `mechanical-standards.md`), but the
  screw rule quotes "M5×8 for a 3 mm plate". At 1.5875 mm, M5×8 drives 6.41 mm into a 5 mm
  frame and protrudes 1.41 mm out the back. Either go to a 3 mm plate and keep M5×8, or stay
  at 1.5875 mm and use M5×6.
- **Corner radius.** 1.5875 mm was specified, but #334's `BlankOutline` is a plain closed
  rectangle. Either add a fillet parameter to the generator (its own session) or fillet the
  outline per panel after running the blank.

## 4. Placement rules — these bind whatever spacing you pick

Three constraints govern every station. `check_rig_geom.py` tests all three; put your real
positions into `PANELS` in `rig_geom.py` and run it.

1. **Neighbour web.** For two openings a distance `d` apart: `Ø_a + Ø_b ≤ 2·(d − 1)`.
   The 1 mm is the minimum material left between them; raise it if the plate is acrylic.
2. **Fastener head.** Every opening must clear the Ø8.5 M5 head at all four stud positions:
   `Ø ≤ 2·(d_stud − 4.25)`. The studs are fixed at x = 4.7625 / 141.2875 and y = 1.5 /
   (N−1.5) units, so this is the one constraint you cannot move.
3. **Rear window.** Anything with a body behind the plate must sit inside x 13.00 → 133.05,
   and inside the per-panel y range in §2.

Two consequences worth knowing before you start placing:

- **A Ø30 knob needs ≥ 31 mm centres.** The project's A-4E pointer knob is Ø30, so at most
  four fit across a 146.05 mm plate with edge margin. Plain COTS knobs give you five.
- **Three OLEDs in a row are limited by the rear window, not the plate.** The modules sit
  behind the plate, so all three PCBs must fit the 120.05 mm window, not the 146.05 mm
  width. A 38 mm module: 3 × 38 = 114 mm, fits with about 2 mm each side after a 1 mm web.
  A 41 mm module: 3 × 41 = 123 mm — **wider than the window even touching**, so three in one
  row is impossible whatever the spacing. Measure the module first. If it is the wide
  variant the options are two per row with the third relocated, or two staggered rows if the
  module is short enough to clear the screws — moving P3 within the stack does **not** help,
  because the 13 mm x inset applies to every panel regardless of its position.
