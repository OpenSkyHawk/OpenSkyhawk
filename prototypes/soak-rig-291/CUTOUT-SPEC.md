# #291 cutouts — first-cut numbers

One number per hole, from the datasheets. Cut a coupon, try the parts, adjust, re-cut.
Provenance and the long reasoning are in `CONTROLS.md` if a number ever looks wrong.

## Cut these as-is

| Part | Hole | Locating feature |
|---|---|---|
| **R16-503** pushbutton | **Ø15.8** | none (round, decided) |
| **SR26** rotary 12-pos | **Ø9.75** | **Ø3.2 at 9.5** |
| **Toggle** ×2 (MTS-10x-L1) | **Ø12** | **Ø3.2 at 9.5** |
| **SR16** rotary 8-pos | **Ø9.0** | slot **2.1 × 1.0 at 7.5** |
| **X27** gauge | **Ø4.6** shaft | offset **6.0** from body centre — not concentric |
| **SSD1306** module | **38 × 12** rear clearance | glass window: measure |

SR26 and R16-503 are already proven in material. The rest are datasheet figures.

## Put a size ladder on the coupon

No datasheet number, so cut three and keep the one that fits:

| Part | Try |
|---|---|
| **Pot / encoder** (M7×0.75) | **7.0 · 7.2 · 7.4** |
| **5 mm LED holder** | **7.8 · 8.0 · 8.2** |
| **Nut recess** (FacePlate) | measure one nut across corners, then ±0.5 |

The pot and encoder share the M7 bushing, so one ladder covers five stations.

## Also worth putting on the first coupon

- **Kerf witness** — a known square and a known circle, measured after cutting. Everything
  above shifts by the kerf, and your verified Ø15.8 and Ø9.75 already carry *your* kerf from
  the APN-153 cut. Different material or thickness moves them.
- **The SR26 key at Ø3.2 / 9.5** — small and offset, so it shows kerf error as both a
  diameter and a position error at once.
- **A pot and an encoder in the same hole** — confirms the shared M7 assumption in one test.

## What a coupon can't tell you

Depth. The frame leaves 10 mm bands top and bottom behind bars, and the deep parts are the
**R16-503 (~24 mm plus terminals, widest across them)**, the **LED bezels (~18 mm)** and the
**perfboard**. Those need a dry fit against the frame, not a flat coupon.
