# PanelGroup_Base Rev 2 — schematic change notes (#209)

Branch `pcb/panelgroup-base-rev2-209` in the main tree. Starting point: the current 0.2.0 schematic
(ERC 0 / DRC 0 today). Every "today" value below is from its netlist.

---

## 1. Re-map (existing pins that change job)

| # | MCU pin | Today | Rev 2 | What to do in the schematic |
|---|---|---|---|---|
| 1 | **PA8** (29) | label `PA8` → J11.11 | **`INT_A2`** → R16 100 Ω → J3.6 | Move the `INT_A2` label from PB8 to PA8. R16 and J3.6 stay as they are. |
| 2 | **PA15** (38) | NC flag | **`INT_B2`** → R17 100 Ω → J3.7 | Remove the NC flag. Move the `INT_B2` label from PB9 to PA15. R17 and J3.7 stay as they are. |
| 3 | **PB5** (41) | label `PB5` → J11.7 | **`SR_MOSI`** → J_SR.2 (direct) | Rename the label, connect it to J_SR pin 2. No resistor. |
| 4 | **PB8** (45) | `INT_A2` → R16 | **`SR_LOAD`** → new 33 Ω → J_SR.6 | New label. |
| 5 | **PB9** (46) | `INT_B2` → R17 | **`SR_LATCH`** → new 33 Ω → J_SR.7 | New label. |
| 6 | **PB3** (39) | NC flag | **`SR_SCK`** → new 33 Ω → J_SR.1 | Remove the NC flag, new label. |
| 7 | **PB4** (40) | NC flag | **`SR_MISO`** → J_SR.3 (direct) | Remove the NC flag, new label. No resistor, no pull-up. |
| 8 | **PB2** (20) | NC flag | **J11.7** | Remove the NC flag. Takes PB5's old place on J11. |
| 9 | **PC14** (3) | NC flag | **J11.11** | Remove the NC flag. Takes PA8's old place on J11. |

Net names follow ASN-41 (`SR_SCK`, `SR_MISO`, `SR_LOAD`) plus `SR_MOSI` / `SR_LATCH`.

---

## 2. Add (new parts)

### J_SR — ShiftBus connector (1×)

| Field | Value |
|---|---|
| Symbol | `Connector_Generic:Conn_01x07` |
| Footprint | `Connector_JST:JST_XH_B7B-XH-A_1x07_P2.50mm_Vertical` (exists in the KiCad library) |
| Value | `J_SR` |
| Ref | J10 is free (the only gap in J1–J11) |
| IPN / LCSC | Leave blank until you pick the XH-7 listing — not in InvenTree yet (stocked XH-4/8 are the GT-A2501WVD series) |

| J_SR pin | Net at the MCU | How it reaches the pin |
|---|---|---|
| 1 | `SR_SCK` — PB3 (39) | via 33 Ω |
| 2 | `SR_MOSI` — PB5 (41) | direct |
| 3 | `SR_MISO` — PB4 (40) | direct |
| 4 | `GND` | direct |
| 5 | `+3.3V` | direct |
| 6 | `SR_LOAD` — PB8 (45) | via 33 Ω |
| 7 | `SR_LATCH` — PB9 (46) | via 33 Ω |

On the three series legs the `SR_*` name stays on the **MCU side**; the connector side is a separate net that
KiCad auto-names (`Net-(J10-Pin_1)` and so on), exactly like the I²C legs today (`Net-(J3-Pin_1)` etc.).
Pins 2 and 3 have no resistor, so `SR_MOSI` and `SR_MISO` run straight through to J_SR.

### Series resistors (3×)

| Field | Value |
|---|---|
| Value | 33 |
| IPN / LCSC | `RES-33R-1PCT-0805` / C2090807 (95 in stock) |
| Footprint | `Resistor_SMD:R_0805_2012Metric` |
| Where | SCK, LOAD, LATCH — MCU side on the `SR_*` net, connector side to J_SR (same pattern as the I²C legs) |
| Refs | R7, R8, R14, R15 are free; let the annotator pick |

---

## 3. J11 (J_BREAKOUT, 2×7) — Rev 2 pinout

Only positions 7 and 11 change. Nothing becomes NC.

| Pos | Pin | Pos | Pin |
|---|---|---|---|
| 1 | +3V3 | 2 | +3V3 |
| 3 | PB0 | 4 | PA0 |
| 5 | PB1 | 6 | PA1 |
| 7 | **PB2** (was PB5) | 8 | PA2 |
| 9 | PA5 | 10 | PA3 |
| 11 | **PC14** (was PA8) | 12 | PA4 |
| 13 | GND | 14 | GND |

- **PC14 is a weak pin:** max 3 mA sink, must not source current — inputs (switches/buttons) only, no LEDs.
- **PB2 is BOOT1:** only read at reset when BOOT0 is high; BOOT0 is tied low (R_BOOT1 10k), so it is a normal GPIO.
- **Interrupt-line sharing (sketch rule, not schematic):** PB2 shares line 2 with PA2; PA0/PB0 and PA1/PB1 share lines 0 and 1 — don't use both pins of a pair as interrupts.

---

## 4. Do NOT change

- I²C buses: I2C1 PB6/PB7, I2C2 PB10/PB11, their 33 Ω series + 4.7 k pull-ups.
- I2C1 INT: PB12/PB13 via R19/R20 → J4.6/J4.7.
- J3 / J4 (J_I2C2 / J_I2C1) pinouts — same cables fit Rev 1 and Rev 2.
- Backlight PA6/PA7 → Q2/Q3 (AO3400A); status LEDs PB14/PB15; CAN PA11/PA12; DIAG PA9/PA10; SWD PA13/PA14 (J7).
- **VDDA:** unchanged — stays on +3.3V with C10 1 µF + C9 100 nF. No ferrite, no 0 Ω, no new net.
- Protection parts from 0.2.0 (D2 SMBJ12A, D3 SMBJ6.0A, C15 22 µF/35 V).
- **Stay NC:** PC13, PC15.

---

## 5. Housekeeping

- Title block: update the date. Rev stays **0.2.0** (= Rev 2 in InvenTree).
- J11 IPN (currently `CONN-HDR-2P`, the 1×2 part): your call — optional for this build.

---

## 6. Self-check before calling the schematic done

- [ ] ERC 0.
- [ ] 9 re-maps from section 1, and nothing else, moved.
- [ ] J_SR has 7 pins wired per the table; 3 new 33 Ω on SCK / LOAD / LATCH only.
- [ ] R16 / R17 still sit between the MCU and J3.6 / J3.7.
- [ ] Only PC13 / PC15 left as MCU NC pins.

Then tell me — I'll export the netlist and diff it against 0.2.0. Expected delta: the 9 re-maps,
J_SR + 3× 33 Ω added, and nothing else.

---

## 7. Heads-up for layout (Wed)

- PB3–PB9 (pins 39–46) plus I2C1 (PB6/PB7) form one run along a single edge of the chip → put
  **J_SR next to J_I2C1**.
- Put the three 33 Ω **right next to U1** (pins 39 / 45 / 46), not at the connector — series
  termination only works at the driver.
- INT_A2 now leaves from PA8 (pin 29) and INT_B2 from PA15 (pin 38) → reroute to J3.6 / J3.7.
- PB2 (pin 20) and PC14 (pin 3) → J11 positions 7 / 11.
- Optional: nudge C9 / C10 closer to VDDA/VSSA (pins 9 / 8) — ~8 mm today.

## 8. Sketch-level pin changes (for later, not the schematic)

| Use | Rev 1 | Rev 2 |
|---|---|---|
| I2C2 INT_A / INT_B | PB8 / PB9 | PA8 / PA15 |
| J11 pos 7 / 11 | PB5 / PA8 | PB2 / PC14 |
| ShiftBus | not available | PB3 / PB4 / PB5 / PB8 / PB9 on J_SR |

## 9. Silkscreen gate (before gerbers)

Every connector pin gets a silk label. Rev 1 only did this for some of them, and a wrong or missing label
costs an hour at the bench — `J_I2C1` / `J_I2C2` carry the connector name and nothing else today, which is
why probing SDA/SCL meant counting pins.

| Connector | Rev 1 silk | Rev 2 must have |
|---|---|---|
| **`J_SR`** (new, J10) | — | `SCK` `MOSI` `MISO` `GND` `3V3` `LOAD` `LATCH` + pin-1 marker |
| **`J_I2C1`** / **`J_I2C2`** | name only | `SDA` `SCL` `GND` `GND` `3V3` `INT_A` `INT_B` `NC` + pin-1 marker |
| **J11** `J_BREAKOUT` | pin labels present | **`PB5` → `PB2`** and **`PA8` → `PC14`** — the rest unchanged |
| **`J_BUS_IN`** / **`J_BUS_OUT`** | `12V` `5V` `GND` `CANH` `CANL` | unchanged, plus a pin-1 marker if missing |
| **`J_BL1`** / **`J_BL2`** | `12V` `RETURN` | unchanged |
| **`J_DIAG`** | `RX` `TX` `GND` | unchanged (`RX`/`TX` are the board's own direction) |
| **`J_SWD`** | `3.3V` `SWDIO` `SWDCLK` `RST` `GND` | unchanged |
| **`J_CAN_TERM`** | `CAN TERM` | unchanged |
| Title text | `REVISION 0.1.0 · PANEL GROUP BREAKOUT BOARD` | **`REVISION 0.2.0`**, rest unchanged |

- [ ] Every connector above has a label per pin, or a labelled pin-1 marker plus a legible order.
- [ ] Nothing is hidden under a connector body or a mating plug once assembled.
- [ ] Silk doesn't sit on pads (DRC's silk-over-pad check catches this).

Tell me when the layout is saved and I'll read the board file back: I can list every silk string with its
position and check it against each connector's pin locations, so a missing or stale label shows up before
the gerbers go out.
