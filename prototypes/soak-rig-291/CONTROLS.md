# #291 soak rig — panel control dimensions

Compiled 2026-10-19, revised 2026-10-25. Sources: InvenTree (read-only), the datasheets in
`work/291/datasheets/`, your verified `test-cutout-AN153.lbrn2`, and the DAIER supplier
catalogues. **Going to cut something? Use `CUTOUT-SPEC.md` — this file is the reference behind it.**

`work/291/rig_geom.py` and `check_rig_geom.py` were not read; no number here comes from them.

## Confidence

**measured** cut and fitted against the real part · **datasheet** off a dimensioned drawing ·
**distributor-spec** a parametric field for the exact code · **series-nominal** the series
implies it, your part unverified · **unknown** blank.

Nothing is estimated. A missing figure is left blank rather than guessed.

### Part identities (added 2026-10-19, from you)

You named the families and sent two supplier orders. That closes the identification gap, though
it does **not** close the dimension gap — most of these are generic Chinese parts whose vendor
drawings are not on the open web.

| Rig part | Identity you gave | Source |
|---|---|---|
| Pots | **R097 · RK097 · WH148** | your list |
| Encoders | **EC11 · EC16 · EC11EBB24** | your list |
| Ladder rotary | **SR26-1-1-12-20V**, with stop loop — 1 pole, **12 positions**, 20 mm shaft | Alibaba quotation, 150 off @ <price> |
| 5-pos rotary | **SR16-1-1-8-20V**, with stop loop — 1 pole, **8 positions**, 20 mm shaft | same quotation, 50 off @ <price> |
| Pushbutton | **R16-503** | your list + repo datasheet |
| Indicator LEDs | **5 mm LED holder** | your list |
| Toggles | **Wintai-Tech** — `MTS-102` 12 mm ON-ON big head · `M12` ON-OFF-ON shaking-head · mini metal ON-OFF-ON · 12 mm ON-ON screw-terminal · `KN3C-223` | Wintai-Tech order screenshot |

The Wintai-Tech order maps cleanly onto InvenTree, so the toggle IPNs are confirmed correct:

| Order line | Qty | IPN |
|---|---|---|
| 12 mm ON-ON, 3 pin, screw terminal 15 A | 50 | `SW-TOGGLE-3POS-ONONON-12MM` · 50 |
| 3 pin metal brown ON-OFF-ON, screw terminal 15 A | 25 | `SW-TOGGLE-3POS-ONOFFON-MINI` · 25 |
| M12 3 pin ON-OFF-ON shaking head | 50 | `SW-TOGGLE-3POS-ONOFFON-M12` · 50 |
| KN3C-223 3-way momentary, 6 pin | 25 | `SW-TOGGLE-MOM-KN3C223` · 25 |
| 12 mm 3 pin ON-ON big head MTS-102 | 50 | `SW-TOGGLE-2POS-ONON-MTS102` · 50 |

**None of this is in InvenTree.** Every one of these parts still has a blank manufacturer and
MPN field. Worth back-filling — Wintai-Tech and the band-switch supplier are now known, and the
two order screenshots are the only record.

## 2. The table

Stations are per #291's four-plate split: **P1** board A, **P2** gauges, **P3** displays,
**P4** ShiftBus.

¹ **Bushing length, as the part's own limit.** With the two-nut arrangement (§3.10) the usable
plate is this **minus both nut heights**. Depth-behind-panel figures are likewise **minima** —
a rear-nut standoff adds to them.

**The "Panel cutout" column is the dimension the *part* imposes, not a hole to cut.** A bushing
station has a different opening on each layer — BackPlate, Diffuser, FacePlate — and the
verified figures below are **Diffuser-layer** holes. See §3.9.

| # | Control | Plate · station(s) | Qty | IPN · stock | Mfr / P/N | Panel cutout | Anti-rotation | Body Ø × depth behind panel | Max panel thickness it can clamp ¹ | Conf. |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Potentiometer | P1 · `J11` PA0 (`AnalogInput`) | 1 | `POT-B10K-WH148` · 11 (`POT-B10K-RK097` · 10 alt) | **WH148** B10K | **M7×0.75** bushing, **6.5 mm** long | **anti-rotation tab**, 1.2 × 2.6, at 7.8 / 30° — §3.7 | body **⌀16.90** · **9.3 mm** behind the mounting face + terminals | **bushing 6.5 mm** less washer + nut | datasheet (your drawing) |
| 2 | Potentiometer | P1 · ADS1115 ch (`AnalogInput`) | 1 | `POT-B10K-WH148` · 11 (`POT-B10K-RK097` · 10 alt) | **WH148** B10K | **M7×0.75** bushing, **6.5 mm** long | **anti-rotation tab**, 1.2 × 2.6, at 7.8 / 30° — §3.7 | body **⌀16.90** · **9.3 mm** behind the mounting face + terminals | **bushing 6.5 mm** less washer + nut | datasheet (your drawing) |
| 3 | Rotary switch — resistor ladder | P1 · `J11` PA1 (`AnalogMultiPos`, 16 declared) | 1 | `SW-ROTARY-12POS` · 4 | **SR26-1-1-12-20V** = DAIER **RTS-01** | **M9.3×0.75** bushing (DAIER cat.) — **not M10**, §3.12 | **key pin ⌀3.1, at 9.5 mm from the shaft axis**; pin stands 1.8 proud | body **⌀26.3**, across corners **⌀27.8** · **18.3 mm** behind the flange | bushing **8 mm** less washer + nut | datasheet (your vendor drawing) |
| 4 | Rotary switch, 5 of 8 used | P1 · MCP23017 (`SwitchMultiPos`) | 1 | `SW-ROTARY-8POS` · 4 | **SR16-1-1-8-20V** = DAIER **RS16-1-8** | **M9×0.75** bushing · panel hole **⌀9.0** (DAIER cat.) | **key slot 2.1 × 1.0**, located by a **7.5** dim — §3.12 | body **⌀16 ±0.1** · overall **26.2 ±0.2** · shaft ⌀**6.0 ±0.05**, 30°/position | bushing **4.6 mm** less washer + nut | datasheet (your vendor drawing) |
| 5 | Rotary encoder | P1 · `J11` PA2/PA3 | 1 | `ENC-EC11` · 5 (`ENC-EC16` · 5 also held) | **EC11 / EC11EBB24**; EC16 alt | **M7×0.75** — same thread as the WH148 pot, §3.7 | **same vertical key as the pot**, 1.2 × 2.6 — §3.7 | EC11 body 11 mm sq nominal; depth not given | not given | series-nominal |
| 6 | Rotary encoder | P1 · MCP23017 GPA0/GPA1 | 1 | `ENC-EC11` · 5 (`ENC-EC16` · 5 also held) | **EC11 / EC11EBB24**; EC16 alt | **M7×0.75** — same thread as the WH148 pot, §3.7 | **same vertical key as the pot**, 1.2 × 2.6 — §3.7 | EC11 body 11 mm sq nominal; depth not given | not given | series-nominal |
| 7 | Rotary encoder | P4 · `'165` | 1 | `ENC-EC11` · 5 (`ENC-EC16` · 5 also held) | **EC11 / EC11EBB24**; EC16 alt | **M7×0.75** — same thread as the WH148 pot, §3.7 | **same vertical key as the pot**, 1.2 × 2.6 — §3.7 | EC11 body 11 mm sq nominal; depth not given | not given | series-nominal |
| 8 | R16-503 illuminated pushbutton | P1 · `J11` PA4 momentary **+** `J11` PB0 lamp — one hole, two stations | 1 | `SW-PUSH-R16503-RED` · 6 · (`-YELLOW` · 6; `-BLUE`/`-GREEN`/`-WHITE` · 1 each) | generic R16-503 (no mfr named) | **⌀15.8** fitted (§3.6) · DAIER says **⌀16 with a 15 mm flat** | **D-flat, 15 across** — §3.12 | bezel **⌀18.0** (sits in front) · body **18.0 mm** below the bezel **+ ~6 mm terminals ≈ 24 mm** | not given | **measured** (hole) · datasheet (bezel/body) |
| 9 | Toggle, 2-position ON-ON | P1 · MCP23017 (`Switch2Pos`) | 1 | `SW-TOGGLE-2POS-ONON-MTS102` · 50 | DAIER **MTS-102-L1** (12 mm big head) | **⌀12** bushing hole | **⌀3.2 key hole at 9.5 mm centres** | | | datasheet (DAIER cat.) |
| 10 | Toggle, ON-OFF-ON | P4 · `'165` (`Switch3Pos`) | 1 | `SW-TOGGLE-3POS-ONOFFON-M12` · 50 (alt `-MINI` · 25) | DAIER **MTS-103-L1** (M12 ON-OFF-ON) | **⌀12** bushing hole | **⌀3.2 key hole at 9.5 mm centres** — same as row 9 | | | datasheet (DAIER cat.) |
| 11 | Panel indicator LED | P1 · MCP23017 GPB7 | 1 | **MISSING** | **5 mm LED holder** (metal bezel) | panel hole clusters **7.7–8.2** by vendor; one explicit thread M6×0.75 | none | bezel body ~⌀10–11, ~18 deep on one vendor | **4–8 mm, vendor-dependent** | series-nominal |
| 12 | Panel indicator LED | P4 · `'595` × 4 | 4 | **MISSING** | **5 mm LED holder** (metal bezel) | as row 11 — and see §3.3 for the 10 mm pitch problem | none | as row 11 | as row 11 | series-nominal |
| 13 | X27.589 gauge stepper | P2 · `J11` PA0–PA3 · MCP port B · `'595` | 3 | `STEP-X27-589` · 10 | Juken Swiss Technology **X27** (`SP-X27-e-C`) | **shaft clearance ⌀4.6**, offset **6.0 mm** from the body centre | n/a — located by 2 × ⌀1.85 mounting pegs | body **⌀30.4**, envelope **31.7** wide incl. pegs · **9 mm** thick; shaft stands ~8.7–10.9 proud | n/a — not panel-clamped | datasheet |
| 14 | SSD1306 0.91″ OLED | P3 · 2 behind TCA9548A + 1 direct on `J_I2C1` | 3 | `OLED-0.91-I2C` · 10 | generic module, SSD1306 driver | module PCB **38 × 12 mm**; **glass window not given** | n/a | PCB 38 × 12, thickness + header stack not given | n/a — not panel-clamped | datasheet (PCB) · unknown (glass) |
| 15 | Micro limit switch (stepper home) | P2 · `'165`, **behind the plate, no cutout** | 1 | **MISSING** | user stock, not catalogued | no panel opening | | | | n/a |
| 16 | 12 V LED string (Dimmer zone) | `J_BL1` board A and board B, **behind the plates, no cutout** | 2 | **MISSING** | user stock, not catalogued | no panel opening | | | | n/a |

Behind-plate modules with no cutout, for depth budgeting only: DRV8833 ×3
(`DRV8833 Motor Driver Module (10-pack)` · 10), TCA9548A (`IC-TCA9548A-SSOP` · 10),
MCP23017 (`IC-MCP23017-SSOP` · 2), ADS1115 (not in InvenTree as a module), and the
`'165`/`'595` perfboard (`IC-74HC165-SOIC` · 50; no `'595` part in InvenTree).

---

## 3. Decisions and gotchas

Each cost time to establish or caused a wrong turn. Kept short so they are not re-litigated;
the full working notes are in `.CONTROLS-long.md`.

### Settled

- **SR26 bushing is M9.3×0.75, not M10.** The Alibaba quotation says M10; DAIER's RTS-01 says
  M9.3 and its body matches your drawing exactly (⌀26.3 / ⌀27.8 / key ⌀3 @ 9.5).
  M9.3 is what makes your verified ⌀9.75 hole fit. The quotation figure is the outlier.
- **Index angles:** SR26 12-pos @ **30°** (5 used = 120° span) · SR16 8-pos @ **45°** (180°).
  SR26 cross-checks against your APN-153 legend at 119.5°.
- **R16-503 rotation does not matter** — round cap, round lamp. Plain round ⌀15.8; the
  ⌀16-with-a-15-flat in the DAIER sheet exists but is unused.
- **Pot and encoder share M7×0.75** and the same vertical key (1.2 × 2.6) — one geometry for
  five stations.
- **>12-position rotary does not exist** in anything you own: SR26 is 12, SR16 is 8, the Alpha
  SR26 reference caps at 12. Firmware declares 16. Drop to 12 or buy; does not block P1.

### Do not reuse these

- **`Toggle12.FCStd` was a test file** and never existed in this repo — ⌀12.6 is withdrawn.
  The toggle cutout is ⌀12 + ⌀3.2 @ 9.5 from DAIER.
- **The ⌀6.1 holes in `test-cutout-AN153` are cosmetic knobs**, not pots or encoders.
  `APN-153_Doppler.md:24-25` lists DA and GS as non-interactive, no I/O.
- **The tick marks in that file are legend artwork**, not detent positions. Position-1-vs-key
  comes from the datasheet front views plus where the stop loop is set.

### Geometry worth knowing

- **Keys are the alignment datum.** A bushing 0.2 mm out is a loose nut; a key 2 mm out is a
  scrapped plate. SR26 and both toggles use a round hole at **9.5**; **SR16 is a 2.1 × 1.0
  slot at 7.5** and shares nothing.
- **Layer stack** (back to front): BackPlate pass-through → Diffuser (bushing passes, nut
  bears on its front face) → nut → FacePlate (clears the nut, recessed). **Diameters are not
  monotonic** — the FacePlate jumps back up where a nut hides. **All verified cuts are
  Diffuser-layer.**
- **Seating is a design lever.** Open the BackPlate hole to pass the whole body and the part
  seats forward on the Diffuser, so the bushing spans only Diffuser + nut. Buys a layer of
  bushing, costs plate material. **SR16 at 4.6 mm bushing is the likely forward-seat.**
- **Two nuts** on pots and encoders — bushing splits rear-nut + plate + front-nut. Part limits
  stay bare: **WH148 6.5 · SR16 4.6 · SR26 8**. No stack assumed; the faceplate is not settled.
- **Count the GPIO LED once.** Board A's GPIO LED station *is* the R16-503's lamp — 5 discrete
  LED holes or 6, not both.
- **Zero-position dot** (proposed): FacePlate engrave; angle derives from key position plus the
  stop-loop start.

## 4. Depth against the frame

The frame's panel stack sits **10 mm in from every outer edge**, and the top and bottom 10 mm
bands sit behind frame bars. Parts whose body is deep enough to be worth checking:

| Part | Depth behind the plate | Why it matters |
|---|---|---|
| **R16-503** | **≈24 mm** (18.0 body + ~6 mm terminals) | Deepest panel-mount part on the rig, and the body is wider than its hole — the 18.0 mm figure in the plan view is across the bezel, so measure across the **terminals** before trusting clearance. On P1. |
| **X27.589** | 9 mm motor **+ the DRV8833 module behind it** | The motor itself is shallow; the stack is not. Body ⌀30.4 with the shaft **6 mm off-centre**, so the dial centre and the body centre are not the same point — see §5. On P2, which already loses its top 10 mm. |
| **SSD1306 module** | PCB 38 × 12 mm **+ header stack**, not given | Three in a row on P3 are limited by the rear window, not the plate width. 38 mm is the narrow variant, which is the good case. |
| **`'165`/`'595` perfboard** | not measured | P4 is the bottom plate, so it loses its bottom 10 mm. Measure the perfboard you intend to use before P4 is cut. |

## 5. X27 gauge — no dial, and the shaft is off-centre

| | |
|---|---|
| Shaft clearance | **⌀4.6**, offset **6.0 mm** from the body centre |
| Body | **⌀30.4**, **31.7** across the mounting pegs, **9 mm** thick |
| Shaft | ⌀1.0 tip, ⌀2 boss |

There is **no dial or bezel OD to look up** — the X27 is a bare stepper. The dial is yours to
draw, and must be concentric with the **shaft**, not the body. Behind the plate the motor is
only 9 mm but the DRV8833 sits behind it.

Datasheet Figure 12 shows two unlabelled variants; the figures above are common to both or
come from the layout matching our own `X27.589_Stepper` footprint (`kicad.md:36`).

## 6. MISSING from InvenTree entirely

| Item | Qty on the rig | Note |
|---|---|---|
| Panel indicator LEDs + **5 mm LED holders** | 5 or 6 — see §3.4 | In your drawer, not catalogued. Only `LED-RED-0805` / `LED-GREEN-0805` SMD parts exist. |
| Micro limit switch (stepper home, not optical) | 1 | Not catalogued. `SW-TACT-6MM` is a 6 mm tact switch, not this. |
| 12 V LED strings (Dimmer zones) | 2 | Not catalogued. |
| ADS1115 breakout module | 1 | No module part; only bare ICs are catalogued. |
| 74HC595 | 1+ | No part at all. `IC-74HC165-SOIC` exists (50). |
| Rotary switch with >12 positions | 1 | **Confirmed unavailable** — your SR26 is a 12-position part and the SR16 an 8 — §3.1. |

Also absent, though the parts themselves exist and are now identified: **a manufacturer or MPN
field on any panel-mount control.** No longer blocking — you supplied the identities — but the
only record of them is two order screenshots and this file.

---

## 7. What is still open

Revised 2026-10-25 after the DAIER catalogues. **Nothing is blocking a cut any more** — the
⌀9.75 / M10 conflict is resolved (§3.12) and every station has at least a working cutout.

### A — free: read off documents already in hand

| # | Item | Where |
|---|---|---|
| **A1** | **SR16 key datum** — probable reading below; needs your eye on the PDF | `DAIER_Rotary-switch.pdf`, RS16 cutout detail |
| **A2** | **WH148 key position** — tab is 1.2 × 2.6; the locating dim (7.8 / 30°) is unresolved | your WH148 drawing |

### B — calipers, all parts in stock

| # | Item | Why |
|---|---|---|
| **B1** | **Encoder**: does it carry the pot's vertical key? body ⌀ and depth? confirm the EC11EBB24 suffix | decides §3.8 support and whether a pass-through is needed |
| **B2** | **Both toggles**: bushing length, body depth, key projection | cutout is closed (⌀ 12 + ⌀ 3.2 @ 9.5); the depth side is not |
| **B3** | **R16-503**: clamp range, and width **across the terminals** | deepest part on the rig, terminals wider than the hole |
| **B4** | **SSD1306**: glass window w × h, depth with headers | only the 38 × 12 PCB is known |
| **B5** | **5 mm LED holder**: panel hole, clamp depth | vendor spread 7.7–8.2 / 4–8 mm is too wide to cut against |
| **B6** | **`'165`/`'595` perfboard**: outline | before P4 is cut |
| **B7** | **Key projection heights** — all keyed parts | §3.13 |
| **B8** | **Nuts: across-corners AND height** — all bushing parts | §3.9 recess + §3.10 two-nut span |

### C — decisions, once B is in

| # | Item |
|---|---|
| **C1** | **Seating per part**: BackPlate or Diffuser (§3.13). Needs B7 + B8. The **SR16 at 4.6 mm bushing** is the likely forward-seat. |
| **C2** | **Encoder support** (§3.8) — may dissolve if a rear-nut standoff carries it (§3.10) |
| **C3** | **GPIO LED counted twice** — 5 LED holes or 6 (§3.4) |
| **C4** | **>12-position rotary** — drop to 12 or buy (§3.1). Does not block the P1 cut. |

### D — housekeeping

| # | Item |
|---|---|
| **D1** | **`.gitignore` gap**: `CLAUDE.md:9` claims STEP exports are ignored; only `*.stl` is. Needs scoping so `CAD/**/*.step` is ignored while `PCB/Libraries/OS_3DModels/` stays committed. |
| **D2** | **Back-fill InvenTree** — no manufacturer or MPN on any panel control; the DAIER model numbers are now known |

## 8. Datasheets copied to `work/291/datasheets/`

All six are copies of files already committed at `docs/References/datasheets/`; no new file was
downloaded, because no panel-mount control on this rig has a fetchable datasheet tied to it.

| File | Covers | Rig use |
|---|---|---|
| `Switec_X27_stepper_JukenSwiss.pdf` | Juken X27, doc `SP-X27-e-C` | the 3 gauges — §2 row 13, §5 |
| `SSD1306_OLED_0.91in_128x32_I2C.pdf` | 0.91″ module (a vendor listing, not a mechanical drawing) | the 3 displays — §2 row 14 |
| `ALPHA_SR26_rotary-switch.pdf` | ALPHA SR26 series | the 5-pos rotary **if** it is an SR2611F — §2 row 4 |
| `R16-503_illuminated_pushbutton.pdf` | generic R16-503 | the pushbutton — §2 row 8 |
| `DRV8833_TI_motor-driver.pdf` | TI DRV8833 | behind-plate depth on P2 |
| `MCP23017_Microchip_DS20001952C.pdf` | Microchip MCP23017 | behind-plate depth on P1/P2 |
