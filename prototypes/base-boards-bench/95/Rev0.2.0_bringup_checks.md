# Rev 0.2.0 base boards — bench bring-up (#95)

**When:** the boards land. JLC `<order-no>` (PanelGroup_Base ×5, Gateway_Bridge ×5, PDU ×5,
plus one 130×100 top-only stencil each) and LCSC `<order-no>` both shipped against an **Oct 15–22**
arrival. Assemble one of each board on the T962, then work through this document.

**Covers:** **PanelGroup_Base 0.2.0** and **Gateway_Bridge 0.2.0** — one assembled board each.
The PDU (#202) is out of scope; it has its own bring-up.

**Why this document exists.** Rev 1's checks (`work/209/PanelGroup_Base_Rev1_bench_checks.md`,
run 2026-09-29) measured the circuits that Rev 2 *keeps*. Everything below either (a) exercises a
path that did not exist on Rev 1, or (b) re-runs a proven circuit as a **build** check on a freshly
assembled board rather than a **design** check. Keep that distinction when something fails: a
regression check failing points at the solder joint; a new-path check failing points at the
schematic.

### New in 0.2.0 — the point of this pass

| What | Rev 1 / 0.1.0 | 0.2.0 | Where it's checked |
|---|---|---|---|
| **ShiftBus `J_SR`** (JST-XH 7) | not possible — PB3/PB4 NC, no connector | PB3 SCK · PB4 MISO · PB5 MOSI · PB8 LOAD · PB9 LATCH | §5.3 — **the headline** |
| I2C2 INT_A / INT_B | PB8 / PB9 | **PA8 / PA15** | §5.2 |
| `J11` position 7 / 11 | PB5 / PA8 | **PB2 / PC14** | §5.2 |
| Backlight MOSFETs | IRLML2502 | **AO3400A** (Q2/Q3) | §5.1c |
| Input-rail TVS, PanelGroup | none | **D2 SMBJ12A** (+12 V) · **D3 SMBJ6.0A** (+5 V) | §3.2 |
| Input-rail TVS, Gateway | **no pads at all** | **D7 SMBJ12A** (+12 V) · **D6 SMBJ6.0A** (+5 V) | §3.2 |
| +12 V bus-entry bulk | 10 µF 0805 ceramic | **C15 22 µF / 35 V electrolytic** (both boards) | §3.2 |
| Series resistors, PanelGroup | 5× 33 Ω | **8× 33 Ω** (+R27 LOAD / R28 SCK / R29 LATCH) | §5.3d |
| **Gateway/Bridge, whole board** | never assembled | first assembly | §6 — **all of it is new** |

Note the TVS designators differ between the two boards: **PanelGroup D2 = +12 V, D3 = +5 V;
Gateway D7 = +12 V, D6 = +5 V.** Don't carry one board's number to the other.

### Already proven — re-run as a build check only

CAN at 500 kbps (bit time 1.99 µs ≈ 502 kbps, dominant 2.08–2.16 V, fall 24 ns / rise 56 ns),
both I²C ports with a display, backlight PWM at 1.000 kHz with the gate pull-downs holding through
reset. All measured on Rev 1 on 2026-09-29 and recorded in #209. Rev 2 keeps those circuits
unchanged, so §5.1 just confirms this particular board was built correctly — it is not re-deciding
anything, and a *design* finding there would be a surprise worth stopping for.

### Out of scope

MCP23017 / ADS1115 modules on the I²C legs, the analog-noise characterisation (#263 / #261 / #262,
runs alongside the #278 hall bench), the 24-station soak panel (#291) and the v1.0 soak itself
(#290). This pass hands those a board that is known good.

---

## 1. What you need

| Item | Notes |
|---|---|
| **Assembled PanelGroup_Base 0.2.0** and **Gateway_Bridge 0.2.0** | One each. Silk reads `REVISION 0.2.0 \| PANEL GROUP BREAKOUT BOARD` / `REVISION 0.2.0 \| GATEWAY BRIDGE` — check that first, the Rev 1 boards look similar |
| **Bench supply — SKY TOPPOWER STP3005DH** (one output) | **5.00 V, current limit 0.15–0.2 A.** The limit takes the place of a fuse: a fault or a probe slip just hits the limit and the C.C. light comes on |
| **Bus pigtail** — one Mini-Fit Jr 2×4 plug | Pins **1, 2, 3 tied → supply red (+)**, **4 → supply black (−)**, **5 = CANH**, **6 = CANL** (analyzer screw terminal + a scope loop on each), **7 = GND** for the analyzer. Pin 8 unused. **Label it "BENCH 5 V ONLY"** — it ties +12 V to +5 V. Both boards use the same J8/J9 pinout, so one cable serves both |
| 2× LED strings sized for **5 V**, on Mini-Fit Jr **2-pin** mating plugs | One per backlight zone so both can be seen tracking in one capture. Each string needs its own resistor. White / blue (~3 V each): 1 LED + a resistor for the ~2 V left. Red / yellow / green (~2 V each): 2 LEDs + a resistor for the ~1 V left. Mini-Fit cable-side housings (`CONN-MFP-2P` C19193336) + terminals (`CONN-MFT` C19193346) came in on <po> |
| Solder link across **J5** on each board (`J_CAN_TERM`) | Closes the on-board 120 Ω (R13) |
| **MKS CANable V2.0 Pro** | The second node — it ACKs, so the bus behaves normally. **120 Ω switch ON**. Windows laptop running CANgaroo or SavvyCAN at 500 kbps. Both lone-node fallbacks are given below |
| **XHP-8 pigtail** for `J_I2C` | XHP-8 housing + SXH crimps, 4 wires. One is enough — it moves between ports and doubles as the display cable |
| **XHP-7 pigtail** for `J_SR` — **new, make this one** | `CONN-XHP-7P` (C144406) + SXH-001T crimps (C140573), both on <po>. **All 7 positions crimped.** Wiring in §2.1. Keep it short — the standard allows ~12″ on this bus, but a long first cable only adds variables |
| **A 74HC165 / 74HC595 chain on a breadboard** | The #197 spike bench. Minimum: 1× '165 + 1× '595. Better: **2× '165** so the `QH → SER` cascade hop is exercised, which is the ARC-51 shape. Chips run at **3V3 from `J_SR` pin 5** — never 5 V (a 74HC at VCC 5 V wants VIH 3.5 V, above what the STM32 drives). 100 nF per chip. **TBD — confirm which '165/'595 parts are actually on that breadboard; the #197 bench DIPs were deliberately kept out of InvenTree as throwaways.** |
| 10 kΩ resistor array (or discretes) for the '165 inputs | **10 k to 3V3 on every used input**, per the design rule. The #197 bench used pull-*downs* + active-high for breadboard convenience; production is pull-up / active-low. Either reads fine on the probe sketch — just know which you wired |
| 1× I²C display, 3.3 V | SSD1306 OLED answers at `0x3C` (some modules `0x3D`) |
| USB-serial adapter, 3.3 V logic | `J_DIAG`, 115200 8N1 |
| **USB-C cable + a PC** | Gateway only — the RP2040-Zero's own USB. §6.4 |
| ST-Link | `J_SWD` — SWDIO, SWCLK, GND only. The bench unit is **V2J48S7**, so the `set CPUTAPID 0` clone override is not needed |
| Multimeter with a **diode-test** range | Short check, cable check, termination, 3.3 V, and the new TVS orientation check |
| Rigol DS1054Z (4 ch, 100 MHz) | I²C / SPI / RS232 decode + triggers unlocked. **No CAN decode on this model** — CAN uses cursors. **10×** probes, ground clips on board GND only |
| USB stick | Screenshots — the **Print** key saves the screen as PNG |

**Why 5 V on the 12 V pins is still fine on 0.2.0.** The +12 V net reaches only C15, `J_BL` pin 1,
the J9 pass-through and the TVS. **SMBJ12A** has a 12 V standoff, so at 5 V it does not conduct —
same as Rev 1. **SMBJ6.0A** sits on the +5 V rail with a 6.0 V standoff, so 5.00 V is inside its
standoff with margin. Nothing on +12 V needs 12 V to work: the regulator (U3) takes +5 V, and the
backlight check proves gate drive, FET switching and the gate pull-downs, none of which depend on
the rail voltage.

**Regulator headroom:** AMS1117 rated 1 A; at 5 V in, heat limits it to ~0.55–0.7 A continuous. The
project budget is ≤ 175 mA on +3V3. A bare board draws tens of mA, so the supply's A display is
effectively the 3.3 V load.

---

## 2. Connectors and probe points

### 2.1 PanelGroup_Base 0.2.0

| Connector | Pins |
|---|---|
| **J8 `J_BUS_IN`** / **J9 `J_BUS_OUT`** (Mini-Fit Jr 2×4) | 1, 2 = +12 V · 3 = +5 V · 4, 7, 8 = GND · 5 = CANH · 6 = CANL. Bench cable: 1–3 = +5 V, 4 = GND |
| **J5 `J_CAN_TERM`** | Link closed = R13 120 Ω across CANH–CANL |
| **J2 `J_BL1`** / **J6 `J_BL2`** (Mini-Fit Jr 2-pin) | 1 = +12 V net (+5 V on the bench cable) = string + · 2 = FET drain (`BL1_RETURN` / `BL2_RETURN`) = string −. Q2 on PA6, Q3 on PA7 |
| **J4 `J_I2C1`** (JST-XH 8) | 1 = SDA (PB7 via R22) · 2 = SCL (PB6 via R21) · 3, 4 = GND · 5 = +3V3 · 6 = `INT_A1` (**PB12** via R19 100 Ω) · 7 = `INT_B1` (**PB13** via R20) · 8 = NC |
| **J3 `J_I2C2`** (JST-XH 8) | 1 = SDA (PB11 via R12) · 2 = SCL (PB10 via R11) · 3, 4 = GND · 5 = +3V3 · 6 = **`INT_A2` (PA8** via R16 100 Ω — *moved*) · 7 = **`INT_B2` (PA15** via R17 — *moved*) · 8 = NC |
| **J10 `J_SR`** (JST-XH 7) — **new** | 1 = `SR_SCK` (PB3 via R28 33 Ω) · 2 = `SR_MOSI` (PB5, direct) · 3 = `SR_MISO` (PB4, direct) · 4 = GND · 5 = +3V3 · 6 = `SR_LOAD` (PB8 via R27 33 Ω) · 7 = `SR_LATCH` (PB9 via R29 33 Ω) |
| **J11 `J_BREAKOUT`** (2×7) | 1, 2 = +3V3 · 3 = PB0 · 4 = PA0 · 5 = PB1 · 6 = PA1 · **7 = PB2** · 8 = PA2 · 9 = PA5 · 10 = PA3 · **11 = PC14** · 12 = PA4 · 13, 14 = GND |
| **J1 `J_DIAG`** (JST-XH 3) | 1 = board RX (PA10) · 2 = board TX (PA9) · 3 = GND |
| **J7 `J_SWD`** (1×5 header) | 1 = +3V3 · 2 = SWDIO (PA13 via R18 33 Ω) · 3 = SWCLK (PA14) · 4 = NRST · 5 = GND |

`J_SR` is **7 pins on purpose** — it cannot mate with the 8-pin I²C leg. The three series resistors
sit on the driven lines only (SCK, LOAD, LATCH); MOSI and MISO run straight through.

**XHP-7 pigtail → shift-register chain.** Signal names are the datasheet names; take the DIP pin
numbers from the chip's own datasheet rather than from here.

| `J_SR` pin | Wire | '165 chain | '595 chain |
|---|---|---|---|
| 1 `SCK` | clock, shared | `CLK` | `SHCP` |
| 2 `MOSI` | — | — | first `DS` (chip 0); `QH'` → next chip's `DS` |
| 3 `MISO` | — | first `QH` (chip 0); next `QH` → previous `SER` | — |
| 4 `GND` | chip GND, probe ground | `GND`, `CLK_INH` → GND, first `SER` → GND | `GND`, `OĒ` → GND |
| 5 `+3V3` | chip VCC — **3.3 V, never 5 V** | `VCC`, 10 k pull-ups on used inputs | `VCC`, `MR̄` → VCC |
| 6 `LOAD` | strobe | `SH/LD̄` (idles HIGH, pulsed LOW to capture) | — |
| 7 `LATCH` | strobe | — | `STCP` (pulsed HIGH to publish) |

100 nF per chip. Tie-offs above are the ones the ShiftBus contract specifies
(`Firmware/ScratchPad/TechSpec/PanelGroup/Helpers/ShiftBus.md`) — a floating `SER` on chip 0 flaps
the whole byte between `00` and `FF`, and a missing `SH/LD̄` gives solid zeros that ignore the
inputs. Both were seen on the #197 bench.

### 2.2 Gateway_Bridge 0.2.0

| Connector | Pins |
|---|---|
| **J8 `J_BUS_IN`** / **J9 `J_BUS_OUT`** (Mini-Fit Jr 2×4) | Identical pinout to PanelGroup — same bench cable |
| **J5 `J_CAN_TERM`** | Link closed = R13 120 Ω across CANH–CANL |
| **J6 `J_I2C1`** (JST-XH **4**) | 1 = SDA (PB7 via R15) · 2 = SCL (PB6 via R14) · 3 = +3V3 · 4 = GND. **No INT lines on this board** |
| **J2 `J_I2C2`** (JST-XH **4**) | 1 = SDA (PB11 via R12) · 2 = SCL (PB10 via R11) · 3 = +3V3 · 4 = GND |
| **J1 `J_DIAG`** (JST-XH 3) | 1 = board RX (PA10) · 2 = board TX (PA9) · 3 = GND. Silk now reads `RX`/`TX` — the Rev 1 silk said `SDA`/`SCL`, which the 0.2.0 silkscreen gate caught |
| **J7 `J_SWD`** (1×5 header) | 1 = +3V3 · 2 = SWDIO (PA13 via R18 33 Ω) · 3 = SWCLK (PA14) · 4 = NRST · 5 = GND |
| **J3 STM32 breakout** (1×20) | 1 = GND · 2 = PA0 · 3 = PA1 · 4 = PA4 · 5 = PA5 · 6 = PA6 · 7 = PA7 · 8 = +3V3 · 9 = PA8 · 10 = PB0 · 11 = PB1 · 12 = PB5 · 13 = +3V3 · 14 = PB8 · 15 = PB9 · 16 = PB12 · 17 = PB13 · 18, 19, 20 = GND |
| **U4 RP2040-Zero** | USB-C on the module. GP0 → STM32 PA3 (via R16 33 Ω), GP1 ← STM32 PA2 (via R17), GP2 = `SIMGW_GREEN`, GP3 = `SIMGW_RED`, GND shared. **The module's `3V3` and `5V` pads are not connected to the board** — it is powered from its own USB-C only |

**Two power domains, GND-only shared.** The STM32 half runs from bus +5 V through the AMS1117; the
RP2040 runs from USB VBUS through the module's own LDO. Bench supply alone → the RP2040 half is
dead. USB-C alone → the STM32 half is dead. Both at once is correct and safe; the bench supply
floats and GND is common through the board.

| Probe | Where |
|---|---|
| CANH / CANL / GND | Bus pigtail: pin 5 / pin 6 / pin 7 |
| SDA / SCL / GND | I²C pigtail loops |
| ShiftBus SCK / LOAD / LATCH / MISO | XHP-7 pigtail loops: pin 1 / 6 / 7 / 3, ground on pin 4 |
| Backlight FET drains | `J_BL1` / `J_BL2` pin 2 — the string's − wire at the plug |
| +3.3 V (meter) | J7 pin 1 vs J7 pin 5 (PanelGroup also: J11 pin 1 vs pin 13) |

---

## 3. Before power — both boards

### 3.1 Visual

- [ ] Silk revision text reads **0.2.0** on the board in your hand.
- [ ] `J_SR` is present on the PanelGroup and its pin labels read `SCK MOSI MISO GND 3V3 LOAD LTCH`.
- [ ] `J11` silk reads **PB2** at position 7 and **PC14** at position 11 (not PB5 / PA8).
- [ ] Every connector has a pin-1 marker and per-pin labels. The 0.2.0 silkscreen gate added these;
      if one is missing it is a silk finding for the next revision, not a stop.

### 3.2 The new protection parts — check before you apply power

These are the parts Rev 1 never had. A reversed TVS is a short across the rail the moment you
switch on, and a reversed electrolytic is worse.

- [ ] **C15 polarity** (22 µF / 35 V electrolytic, +12 V bus entry, both boards): the can's stripe /
      the long lead goes to the **GND** pad. Check the silk `+` marking against the part.
- [ ] **TVS orientation, meter in diode mode, board unpowered.**
      PanelGroup: **D2** across +12 V→GND, **D3** across +5 V→GND. Gateway: **D7** across
      +12 V→GND, **D6** across +5 V→GND. Probe each rail to GND **both ways**. A correctly fitted
      unidirectional TVS reads **open (OL) in both directions** — the meter's test voltage is far
      below the 6.0 V / 12 V standoff. A reading of roughly a diode drop in one direction means the
      part is fitted backwards: stop and rework it.
      *(Rails with bulk capacitance may show a brief charging reading before settling to OL —
      wait for it to settle rather than reading the first number.)*
- [ ] **Short check**, ohmmeter: J8 pin 3 → pin 4 (+5 V → GND) and J8 pin 1 → pin 4 (+12 V → GND).
      Neither near 0 Ω; a slow climb as the caps charge is normal.
- [ ] **Termination:** solder a link across J5. Power off, ohmmeter CANH–CANL on J9 pins 5–6 →
      **≈ 120 Ω**. Open = the link isn't making contact.

### 3.3 Supply and cable

1. **Current limit:** both CURR knobs fully counter-clockwise → clip red and black together →
   switch on → turn CURR up until the A display reads **0.15 A** (0.2 A once LED strings are on) →
   switch off → unclip.
2. **Voltage:** nothing connected, switch on, VOLT to **5.00 V**, switch off.
3. **Bench cable check** (board unplugged, supply on): pins **1, 2, 3 → pin 4 = 5.00 V**; pins
   **5–8 → pin 4 = 0 V** (CANH/CANL must be dead). Match the pin numbers to the pin-1 mark on J8's
   silkscreen — Mini-Fit Jr numbering is easy to mirror. Supply off.
4. **ST-Link:** SWDIO → J7.2, SWCLK → J7.3, GND → J7.5 (NRST → J7.4 optional). **Leave J7.1
   unconnected** — the board makes its own 3.3 V; a second source would fight the regulator.
5. **USB-serial:** board TX J1.2 → adapter RX, GND → J1.3. Leave J1.1 unconnected unless a check
   below needs board RX. 115200 8N1.
   **PL2303 note:** on macOS these replay their buffer — the same line can appear many times over.
   The content is valid, the volume isn't. Read the board's own counters, never a line count.

**There is no BOOT0 jumper on either board** — BOOT0 is a plain 10 k pull-down (R_BOOT1) to GND.
SWD is the only flash path for the STM32s, and PB2/BOOT1 is therefore an ordinary GPIO.

---

## 4. Test firmware

Three of the five envs already exist and are proven; two are new.

| Env | Where | Status | What it does |
|---|---|---|---|
| `base_can` | `work/209/bench/` | **exists, ran on Rev 1** | `STM32Board` + `CANProtocol` at 500 kbps; one frame every 10 ms, ID `0x555`, 8 × `0x55` |
| `base_i2c` | `work/209/bench/` | **exists, ran on Rev 1** | Idle-level check on both buses against the MCU's internal pull-down, then continuous address scans |
| `base_pwm` | `work/209/bench/` | **exists, ran on Rev 1** | Ramps PA6 and PA7 together, 0 → 100 → 0 % over 10 s, 1 kHz |
| `base_pins` | `work/95/bench/` | **NEW — not written yet**, spec below | Reads the six re-mapped / previously untested connector pins as `INPUT_PULLUP` and prints their levels |
| `bench_probe595`, `bench_probe165` | `Firmware/Tests/ShiftBus/` | **exist, ran on the #197 breadboard** | Walking bit across the '595 chain; live dump of the '165 chain |
| `E2E_PanelBridge` | `Firmware/Examples/E2E_DCS_Test/PanelBridge/` | exists | The bridge firmware — Gateway STM32 half |
| `E2E_SimGateway` | `Firmware/Examples/E2E_DCS_Test/SimGateway/` | exists | The gateway firmware — Gateway RP2040 half |

**Copying the Rev 1 bench project.** `cp -R work/209/bench work/95/bench` works unchanged: the
`file://../../../Firmware/Libraries/...` dependency paths sit at the same depth from `work/95/bench`
as from `work/209/bench`. The project targets `genericSTM32F103C8`, which is what both these boards
carry, and it already omits the clone `CPUTAPID` override.

**Flashing the existing ShiftBus envs.** `Firmware/Tests/ShiftBus/platformio.ini` declares
`board = genericSTM32F103CB` and carries `upload_flags = -c / set CPUTAPID 0` for clone ST-Links.
Both probe sketches are small, so a CB-linked image flashes onto the C8 without trouble, and the
bench ST-Link (V2J48S7) does not need the override. If OpenOCD objects, copy the two sketches into
`work/95/bench/` beside the `base_*` envs rather than editing the committed test project.

**Common to every STM32 env:** `STM32Board::begin()` with debug on prints the clock line first, then
a banner, then one status line per second on `J_DIAG`:

```
CLOCK OK: SYSCLK=72MHz PCLK1=36MHz CAN=500000bps ADC=12000kHz
```

`CLOCK FAULT` means the 8 MHz crystal did not start (Y1, C7/C8 22 pF). CAN then comes up listen-only
and every CAN check below is void. Red/green alternating on the status LEDs is `WARNING`, which for
these envs means the same thing.

**Status LED vocabulary** (`STM32Board`, PB14 red / PB15 green on every STM32 board):

| State | LEDs |
|---|---|
| `BOOTING` | red slow blink, 1000 ms |
| `NORMAL` | green slow blink, 1000 ms — CAN healthy, no data flowing |
| `CONNECTED` | green solid — CAN healthy and data flowing |
| `CAN_ERROR` | red fast blink, 250 ms — TEC > 0 |
| `BUS_OFF` | red solid |
| `WARNING` | red/green alternating, 500 ms |

### `base_pins` — specification for the new env

Six pins, all configured `INPUT_PULLUP` after `STM32Board::begin()`, printed once a second and on
every change:

```
PanelGroupBase bench — base_pins (#95)
t=12  INT_A1(PB12)=H  INT_B1(PB13)=H  INT_A2(PA8)=H  INT_B2(PA15)=H  J11.7(PB2)=H  J11.11(PC14)=H
```

No CAN, no I²C, nothing driven. The status LED sits at `BOOTING` (red slow) throughout, which is
expected — CAN never starts.

Two things the env must get right:

- **PA15, PB3 and PB4 are JTAG pins at reset.** `STM32Board::begin()` releases JTAG while keeping
  SWD on PA13/PA14 (#299), so the env must call it (directly or via `PanelGroup::setup()`) before
  reading PA15. Without that, `INT_B2` reads whatever JTDI is doing.
- **PC14 belongs to the backup domain.** It is an ordinary GPIO as long as nothing enables the LSE
  or RTC, and nothing on this board does. If PC14 reads stuck or floats with the internal pull-up,
  that is the first thing to check — and the fallback is an external 10 k from J11.11 to +3V3.

---

## 5. PanelGroup_Base 0.2.0

### 5.0 Power-up (test 0)

Bench cable into J8, supply on. `J_BUS_IN` carries **power only — no CAN cable yet.**

- [ ] A display ≈ **30–60 mA**, C.V. light on. The C.C. light = the board wants more than the limit
      → switch off. (Rev 1 measured **52 mA at 5.02 V**.)
- [ ] **3.3 V ± 0.1 V** at J7 pin 1 vs J7 pin 5. (Rev 1 measured **3.21–3.23 V**.)
- [ ] Power LED D1 on; D4/D5 dark until firmware runs.

### 5.1 Regression — the circuits Rev 1 already proved

Flash each env from `work/95/bench/`, one at a time. Setup stays as it is between envs. The full
step-by-step for each of these — scope menu paths, trigger settings, cursor procedure — is in
`work/209/PanelGroup_Base_Rev1_bench_checks.md` §5. Don't re-derive it; this section lists only what
has to come out the same.

If the Rigol has not been used since, do its one-time setup first: Storage → Default, probe switches
to **10×**, compensate each probe against the Compensation Signal Output, USB stick in for **Print**.

**a. `base_can`**

```bash
~/.platformio/penv/bin/pio run -e base_can -t upload
```

- [ ] Boot line reads **`CLOCK OK`**, `SYSCLK=72MHz`, `CAN=500000bps`.
- [ ] Status lines arrive once a second and are legible → the core 3 `Uart` works.
- [ ] With the CANable attached (120 Ω switch ON, **≈ 60 Ω** measured across the bus):
      `drop=0 TEC=0 REC=0 LEC=NONE ACTIVE`, `sent` climbing ~100/s, green slow blink.
      Detached: `TEC=128 REC=0 LEC=ACK EPASS`, steady, red fast blink — expected, nothing ACKs it.
- [ ] Analyzer decodes **ID `0x555`, 8 × `0x55`, ~100 frames/s**.
- [ ] **Bit time 2.00 µs** by cursor (CH1 on CANH, CH2 on CANL, 1 V/div, 2 µs/div, rising-edge
      trigger with 1 ms holdoff). 2.25 µs = 444 kbps = wrong clock. *Print.*
- [ ] Differential (MATH A−B): dominant **1.5–3 V**, recessive ≈ 0 V, ringing gone well before the
      sample point at **1.56 µs** (77.8 % into the bit). *Print.*

Rev 1's figures for comparison: 1.99 µs ≈ 502 kbps · dominant 2.08–2.16 V · recessive −80 mV ·
fall 24 ns / rise 56 ns.

**b. `base_i2c`** — with **both ports empty**, then a display on each in turn, powering off between
moves. Display modules carry their own pull-ups and would hide a missing one on the board.

- [ ] Ports empty: all four lines HIGH (`I2C1 SDA=H I2C1 SCL=H I2C2 SDA=H I2C2 SCL=H  PASS`) →
      R2–R5 fitted, nothing shorted. Scan shows `I2C1: --   I2C2: --`.
- [ ] Display on `J_I2C1` (J4): `I2C1: 3C   I2C2: --`.
- [ ] Display on `J_I2C2` (J3): `I2C1: --   I2C2: 3C`.
- [ ] *(Optional)* SCL rise time under **1 µs** at 100 kHz. *Print* on each port.

**c. `base_pwm`** — the first exercise of the **AO3400A** FETs; Rev 1 carried IRLML2502 on the same
gate circuit (PA6/PA7 → 100 Ω → gate, 100 k to GND).

- [ ] Strings stayed **dark** through `base_can` and `base_i2c`, and stay dark **while flashing** —
      the 100 k gate pull-downs (R24 / R26) alone hold the FETs off.
- [ ] Both strings ramp smoothly 0 → 100 → 0 %, in step with `BL=` on the status line, no flicker.
- [ ] Strings go dark **while RESET (SW1) is held**, and stay dark at power-up while RESET is held.
- [ ] Scope on both drains (`J_BL1` / `J_BL2` pin 2): **≈ 1 kHz**, −Duty tracking `BL=`, CH1 and CH2
      moving together. At 0 % and 100 % there are no edges and the readings show `*****` — normal.
      *Print* at about 50 %.

A string that glows while the pin isn't driven = gate pull-down or FET leakage, and on this board
that would be a finding about the AO3400A swap rather than about the drive circuit.

### 5.2 `base_pins` — the re-mapped pins

```bash
~/.platformio/penv/bin/pio run -e base_pins -t upload
```

Power off before changing jumpers; nothing here is hot-plug. With everything unplugged, all six
print `H`. Then ground one connector pin at a time with a jumper to a GND pin on the same connector
and watch exactly that one line go `L`.

| Jumper | Expected | Proves |
|---|---|---|
| — (nothing connected) | all six `H` | Internal pull-ups reach every pin; no line shorted to GND |
| `J_I2C2` (J3) pin 6 → pin 3/4 (GND) | `INT_A2(PA8)=L` only | **New path:** PA8 → R16 100 Ω → J3.6 |
| `J_I2C2` (J3) pin 7 → GND | `INT_B2(PA15)=L` only | **New path:** PA15 → R17 → J3.7, and that JTAG release works |
| `J_I2C1` (J4) pin 6 → GND | `INT_A1(PB12)=L` only | PB12 → R19 → J4.6 (unchanged, never bench-tested) |
| `J_I2C1` (J4) pin 7 → GND | `INT_B1(PB13)=L` only | PB13 → R20 → J4.7 (unchanged, never bench-tested) |
| `J11` pin 7 → pin 13 (GND) | `J11.7(PB2)=L` only | **New:** J11 position 7 is PB2, not PB5 |
| `J11` pin 11 → pin 13 (GND) | `J11.11(PC14)=L` only | **New:** J11 position 11 is PC14, not PA8 |

- [ ] Each jumper moves **exactly one** line. Two lines moving together means a solder bridge; the
      wrong line moving means the re-map didn't land the way the netlist says it did.
- [ ] `PC14` responds at all. It is the weakest pin on the board (~3 mA sink, inputs only, never a
      source) and the only one whose GPIO availability depends on the backup domain.

**Not tested here, and deliberately:** nothing drives PC14 as an output, and nothing should ever be
asked to. The soak rig's own rule is "no output on J11 position 11 of a 0.2.0 board".

### 5.3 ShiftBus on `J_SR` — the headline check

Nothing in this section has ever run on a PCB. The #197 bench proved the firmware and the chips on a
breadboard with flying leads straight to the MCU pins; what is new is **the connector, the three
33 Ω series resistors, and the PB3/PB4/PB5 routing** — the parts Rev 1 could not host at all.

Remove the I²C display and the J11 jumpers first. The backlight strings can stay.

**a. Wire the chain** (board unpowered, supply off)

1. Crimp the XHP-7 pigtail per §2.1 — all seven positions.
2. Wire the chips per the table in §2.1: shared SCK, MOSI into the first '595 `DS`, first '165 `QH`
   back to MISO, LOAD to `SH/LD̄`, LATCH to `STCP`, and all four tie-offs (`CLK_INH`→GND, first
   `SER`→GND, `MR̄`→VCC, `OĒ`→GND). 100 nF across each chip's VCC/GND.
3. **Chip VCC comes from `J_SR` pin 5 (+3V3)** and nothing else. Measure it before you trust it:
   with the board powered and the pigtail plugged in, J_SR pin 5 → pin 4 should read 3.3 V ± 0.1 V.
4. 10 k pull-ups from each used '165 input to 3V3; switch or jumper commons to GND.
5. One LED + series resistor on a '595 output (the #197 bench used a mid-chain output; any works).
   Keep it ≤ 4 mA — direct '595 drive, no MOSFET.
- [ ] Before plugging the pigtail into the board: ohmmeter from the pigtail's pin 5 wire to its pin 4
      wire. Not a short. A shorted 3V3 at the far end of a 7-way cable is a tedious thing to find
      after it has pulled the rail down.

**b. `bench_probe595` — outputs**

```bash
~/.platformio/penv/bin/pio run -e bench_probe595 -t upload
```

Walks a single HIGH bit across 16 output positions, one per second, printing as it goes:

```
=== '595 cascade walking-bit probe: chip 0..1, Q0..Q7, 1 s each ===
[probe] chip 0 bit 0 HIGH
[probe] chip 0 bit 1 HIGH
```

- [ ] The LED lights exactly when its own chip/bit index comes round, once every 16 s, and is dark
      otherwise. That one observation covers SCK, MOSI and LATCH end to end — through the connector,
      through R28 and R29, down the cable.
- [ ] With two '595s wired, an LED on the **far** chip also lights in its slot → the `QH' → DS`
      cascade hop works.
- [ ] No flicker on a lit output while the walk continues elsewhere.

**c. `bench_probe165` — inputs**

```bash
~/.platformio/penv/bin/pio run -e bench_probe165 -t upload
```

Prints both input bytes on any change plus a 2 s heartbeat:

```
=== '165 cascade probe: poke inputs, watch bits ===
[beat]   chip0 D7..D0 = 11111111   chip1 D7..D0 = 11111111
[change] chip0 D7..D0 = 11111110   chip1 D7..D0 = 11111111
```

- [ ] Idle reads all `1` with the 10 k pull-ups fitted (all `0` if you wired the #197 bench's
      pull-downs instead — know which, and say which in the results).
- [ ] Jumpering one input to GND flips **exactly that bit**, and it returns when released.
- [ ] With two '165s, bits on **chip 1** respond too → the `QH → SER` hop works. This is the part the
      #197 bench could only demonstrate intermittently, because the breadboard contacts were flaky;
      a soldered connector and a crimped cable is exactly the thing that was supposed to fix it.
- [ ] No phantom changes while you are not touching anything. A whole byte flapping between `00` and
      `FF` is a floating `SER` on chip 0; solid zeros that ignore the inputs is a missing `SH/LD̄`.

**d. Scope — the bus itself**

The transfer runs at **1 MHz, MSB-first, SPI mode 0** (`SPISettings(1000000, MSBFIRST, SPI_MODE0)`),
so one SCK period is **1.00 µs**. Leave `bench_probe165` running — it transfers continuously.

| Channel | Probe tip | Ground clip |
|---|---|---|
| CH1 | `SR_SCK` — XHP-7 loop, pin 1 | XHP-7 loop, pin 4 (GND) |
| CH2 | `SR_LOAD` — pin 6 | Same |
| CH3 | `SR_MISO` — pin 3 | Same |
| CH4 | `SR_LATCH` — pin 7 | Same |

1. **Channels:** all four on, **2 V/div**, positioned so they don't overlap. MATH off, any decode off.
2. **Trigger:** Trigger MENU → Type: **Edge** → Source: **CH2** (LOAD) → Slope: **falling** →
   Sweep: **Normal**. LOAD idles HIGH and pulses LOW once per transfer, so this puts the start of a
   frame at the trigger every time.
3. **Timebase:** HORIZONTAL SCALE → **5 µs/div** to see a whole 2-byte frame; **1 µs/div** for edges.
- [ ] **Order:** LOAD pulses LOW then returns HIGH, *then* the SCK burst runs, *then* LATCH pulses
      HIGH. One LATCH per frame. Anything overlapping is a finding.
- [ ] **Clock period 1.00 µs**, 8 clocks per byte (16 for a two-chip chain in each direction).
- [ ] **Logic levels:** SCK, LOAD and LATCH swing the full 0 → 3.3 V at the far end of the cable.
      MISO returns a clean 0/3.3 V. The 33 Ω series resistors are there to damp the edges, not to
      divide them — a visibly reduced swing means a load on the line that shouldn't be there.
- [ ] **Edges at 1 µs/div:** ringing settled well inside half a clock period (500 ns). Series
      damping is on SCK, LOAD and LATCH only; **MOSI and MISO have none**, so if anything rings it
      will be those two.
- [ ] *Print* — one frame at 5 µs/div, one edge at 1 µs/div.
- [ ] *(Optional)* **SPI decode:** MATH → Decode1 → Decoder: **SPI** → CLK: CH1 → MISO: CH3 →
      Mode: **Timeout** (there is no chip-select on this bus — LOAD and LATCH are strobes, not CS).
      The decoded input bytes should match what `bench_probe165` prints.

**e. Optional — loopback self-test**

The ShiftBus TechSpec describes a wiring trick for boards that carry both families: tie the last
'595's `QH'` into a spare '165 input, shift a pattern out and verify it comes back. It validates
both chains in one go and costs one wire on the breadboard. Worth doing once here, while the chain
is already on the bench, even though no production panel has to carry it.

**f. Note, unproven — ISR timer**

`SHIFTBUS_ISR_HZ` sampling (the mode encoder panels use) defaults to **TIM2**. On this board the
backlight PWM is PA6/PA7 on **TIM3**, so there is no clash with the backlight. `J11` positions
PA0–PA3 are TIM2 channels, so a future sketch using both ISR sampling *and* PWM on those breakout
pins could collide. Neither probe sketch enables ISR sampling, so nothing here exercises it — this
is a note for whoever hits unexplained dimming or servo glitches later, not a check.

---

## 6. Gateway_Bridge 0.2.0

The whole board is new: it has never been assembled in any revision. Rev 1's bare PCB was ordered in
June 2026 and deliberately never populated, because it has no pads for the input-rail TVS and
carries an 0805 where C15 now wants an electrolytic.

Move the bench cable, the ST-Link and the USB-serial adapter across. The CANable can stay where it
is if you want both boards on the bus at once — see §6.3.

### 6.0 Power rails (test 0)

Run §3.1 and §3.2 against this board first — the TVS are **D6 (+5 V)** and **D7 (+12 V)** here.

Bench cable into J8, supply on, **USB-C not yet connected**.

- [ ] Supply comes up in C.V. at 5.00 V without hitting the 0.15 A limit.
- [ ] **3.3 V ± 0.1 V** at J7 pin 1 vs J7 pin 5.
- [ ] Power LED **D1** (yellow-green, tied to +3V3) is on. D2–D5 dark — nothing is driving them.
- [ ] Current draw: **TBD — no Gateway figure has ever been measured.** The STM32 domain is the same
      circuit as the PanelGroup's with the same three rail-side LEDs (PWR + BRIDGE red/green), so
      the Rev 1 PanelGroup's **52 mA at 5.02 V** is the right order of magnitude. The two SIMGW LEDs
      hang off the RP2040's rail and do not load the bench supply. **Record what you read as the new
      baseline** — it is the number every later Gateway bring-up will be compared against.

### 6.1 SWD, clock and `J_DIAG`

```bash
~/.platformio/penv/bin/pio run -e E2E_PanelBridge -t upload
```

The env declares `genericSTM32F103CB`; this board carries an **STM32F103C8T6** and the compiled
bridge is ≈ 26 KB, so it fits a C8 with room to spare. The clone `CPUTAPID` override in that
`platformio.ini` is commented out and the bench ST-Link does not need it.

- [ ] ST-Link attaches and the flash verifies — this is the first proof the SWD path (PA13 through
      R18 33 Ω → J7.2, PA14 → J7.3, NRST → J7.4) is wired and soldered.
- [ ] Boot line reads **`CLOCK OK: SYSCLK=72MHz PCLK1=36MHz CAN=500000bps ADC=12000kHz`** → Y1,
      C7/C8 and the HSE path are good. `CLOCK FAULT` is a crystal-circuit finding and voids §6.3.
- [ ] The bridge banner follows on `J_DIAG` at 115200:

```
==============================
  PanelBridge  NODE_ID=0
==============================
```

- [ ] `SW1` (RESET) restarts the board and the banner reprints.

### 6.2 Status LEDs

Five 0805 LEDs in one cluster: **D1 `PWR`** (always on, off +3V3) · **D2 `SIMGW` red** (RP2040 GP3) ·
**D3 `SIMGW` green** (GP2) · **D4 `BRIDGE` red** (STM32 PB14) · **D5 `BRIDGE` green** (PB15).
All active-high. The SIMGW pair is covered in §6.4 — it needs the RP2040 powered.

- [ ] **D4/D5 at boot:** red slow blink (`BOOTING`) for the moment before CAN initialises.
- [ ] **With no CAN partner:** red fast blink (`CAN_ERROR`) — the bridge is transmitting HB_0 that
      nothing ACKs, so TEC climbs. Expected, and the same mechanism as the PanelGroup's lone-node
      behaviour.
- [ ] **With the CANable or a PanelGroup node on the bus:** green slow blink (`NORMAL`).
- [ ] Neither LED is stuck on or dark in every state, and the silk labels match which one lights.

### 6.3 CAN

The bridge is NODE_ID 0 and **broadcasts HB_0 on ID `0x100` every 500 ms** (`MASTER_HB_PERIOD_MS`),
independently of any DCS traffic — so there is always something to look at even with nothing else
connected. *(The comment at the top of `E2E_DCS_Test/PanelBridge/src/main.cpp` says the bridge does
not transmit HB_0. It does; the comment is stale. Worth a one-line fix in a firmware PR, not here.)*

Close J5 with a solder link, check **≈ 120 Ω** CANH–CANL with the power off, attach the CANable with
its 120 Ω switch ON and re-check: **≈ 60 Ω**.

- [ ] Analyzer at 500 kbps shows **ID `0x100` arriving at 2 Hz**. It decoding at all means its clock
      agreed with ours — an independent check on the bit timing.
- [ ] **ID `0x140` arriving at 1 Hz** as well — HEALTH_0, the bridge's own node-health/die-temp
      telemetry (default-on, `-DNODE_HEALTH_TELEM=0` disables it). Two unprompted frame streams at
      different rates is a better liveness signal than one.
- [ ] **Bit time 2.00 µs** on CANH, cursors, same method as §5.1a (1 V/div, 2 µs/div, rising-edge
      trigger). HB_0 is 500 ms apart rather than 10 ms, so use **Normal** sweep and a longer holdoff
      — or run `base_can` on the PanelGroup alongside and trigger on its 10 ms stream instead.
- [ ] Differential (MATH A−B): dominant **1.5–3 V**, recessive ≈ 0 V, ringing settled before the
      **1.56 µs** sample point. *Print.*
- [ ] **Two-node check, the one that matters:** put the PanelGroup (running `base_can`) and the
      Gateway on the same bus, exactly two terminators — one board's J5 link plus the other board's,
      or one board plus the CANable, never three. The bridge prints `[BRIDGE] node=1 alive` when it
      sees the PanelGroup's heartbeat, both boards' green LEDs settle, and both report `TEC=0 /
      LEC=NONE / ACTIVE`.

That last item is the real goal of this board: two of our own nodes talking, with no analyzer in
the middle.

### 6.4 RP2040 USB-C — the #95 open item

**Check the mechanics before plugging anything in.** U4 is inset on the board; the open question
this ticket has carried since the design is whether the module's USB-C connector actually reaches a
board edge, and whether a real cable's overmould clears whatever is next to it.

- [ ] A USB-C cable seats fully in the module's socket **with the board flat on the bench**.
- [ ] Measure and record the clearance: how far the socket face sits from the board edge, and
      whether the plug body fouls any neighbouring part or the board outline.
      **TBD until the physical board is in hand** — this cannot be settled from the CAD. If it
      fails, the finding is a connector/outline change for the next Gateway revision, and the
      workaround for the bench is a right-angle or slim-overmould cable.
- [ ] Note whether a panel cutout is feasible at that position, since the production cockpit needs
      the cable reachable from outside the enclosure.

Then flash the gateway half:

```bash
~/.platformio/penv/bin/pio run -e E2E_SimGateway -t upload
```

The module has its own BOOT and RESET buttons: hold BOOT, tap RESET (or plug USB in while holding
BOOT), the mass-storage drive appears, and `-t upload` via picotool takes it from there. No SWD
header is needed on the RP2040 side.

That env declares `board = rpipico` with a comment to match it to your module. It runs correctly on
the RP2040-Zero as-is — the SimGateway library drives GP2/GP3 explicitly and `Serial1` is GP0/GP1 on
both — the only casualty is the sketch's `LED_BUILTIN` blink, which points at a pin the Zero does
not expose and is simply invisible. The board's own SIMGW LEDs are what you watch. Set
`board = waveshare_rp2040_zero` in a scratch copy if you want the blink too.

- [ ] The PC enumerates a USB HID device with **VID `0x2E8A` / PID `0x4134`**.
- [ ] **SIMGW LEDs** (GP2 green / GP3 red, active-high) follow the SimGateway state machine:
      red slow at `INIT`, red solid at `NO_HOST` before enumeration, **green slow (1 Hz) at
      `USB_IDLE`** once mounted with no DCS data, green solid at `STREAMING`, red fast (4 Hz) at
      `FAULT`.
- [ ] Unplug the USB-C with the bench supply still on: the SIMGW LEDs go to `NO_HOST` / dark and
      **the STM32 half keeps running** — banner still printing, CAN unaffected. That is the two
      domains behaving as designed.
- [ ] Plug the USB-C in with the bench supply **off**: the RP2040 enumerates, D1/D4/D5 stay dark.
      Confirms the module's `3V3` and `5V` pads really are isolated from the board rails.

### 6.5 The UART link between the two MCUs

GP0 → R16 33 Ω → PA3 (`SIMGW_TO_BRIDGE`) and PA2 → R17 → GP1 (`BRIDGE_TO_SIMGW`), 250000 baud,
3.3 V both sides, GND shared. This is the crossover that a TX–TX miswire would break, and it is the
one path on the board that needs both domains alive at once.

- [ ] Both halves powered (bench supply **and** USB-C). The bridge prints no UART errors on
      `J_DIAG`, and the SimGateway LEDs do not go to `FAULT` (which is latched from the uart0 `RSR`
      error flags for ≥ 2 s — a framing or overrun error on this link would show up there within
      seconds).
- [ ] *(Stretch, only if DCS is to hand)* Run DCS with the client connected: SIMGW goes green solid
      (`STREAMING`), BRIDGE goes green solid (`CONNECTED`), and `[BRIDGE] DCS -> "…"` lines appear on
      `J_DIAG`. This is really the E2E rig's job (`Firmware/Examples/E2E_DCS_Test/`), not a
      board-level check — do it only if it is free.

### 6.6 I²C ports

Both buses are brought out as **4-pin** headers here (no INT lines on this board), with 4.7 k
pull-ups and 33 Ω series. The bridge firmware does not drive I²C itself, so this needs the
`base_i2c` env rather than `E2E_PanelBridge`.

`base_i2c` scans PB6/PB7 and PB10/PB11 — the same MCU pins on both boards — so it runs here
unmodified. The only difference is the cable: these are **XHP-4**, and the pinout is
1 = SDA · 2 = SCL · 3 = +3V3 · 4 = GND (note +3V3 and GND are **swapped relative to the PanelGroup's
8-pin leg**, where 3/4 are GND and 5 is +3V3 — do not reuse the XHP-8 pigtail by trimming it).

- [ ] Ports empty: all four lines idle HIGH → the pull-ups are fitted.
- [ ] Display on `J_I2C1` (J6) → `I2C1: 3C`; moved to `J_I2C2` (J2) → `I2C2: 3C`. Power off between
      moves.
- [ ] Re-flash `E2E_PanelBridge` afterwards so the board is left in its normal state.

---

## 7. Record in #95

One comment, posted once at the end — not a running commentary.

| Check | Board | Result |
|---|---|---|
| Silk revision 0.2.0, connector labels, pin-1 markers | both | |
| C15 polarity · TVS orientation (diode test, both directions) | both | |
| Short check · supply current · 3.3 V rail | PG | |
| Boot clock line | PG | |
| `base_can`: status line after 1 min (`sent`, `drop`, `TEC`, `REC`, `LEC`, state) | PG | |
| `base_can`: bit time (µs) · dominant / recessive differential (V) · ringing at sample point | PG | |
| `base_i2c`: idle (ports empty) · address on `J_I2C1` / `J_I2C2` | PG | |
| `base_pwm`: ramp smooth both zones · frequency · −Duty tracks `BL=` · dark through reset (AO3400A) | PG | |
| `base_pins`: six pins, one jumper → one line, each | PG | |
| **`J_SR` 3V3 present · '595 walking bit (near + far chip)** | PG | |
| **`J_SR` '165 idle byte · single-bit response · cascade (chip 1) · no phantoms** | PG | |
| **ShiftBus timing: LOAD → SCK burst → LATCH order · SCK period · full-swing levels · edges** | PG | |
| Short check · supply current (**new baseline**) · 3.3 V rail | GW | |
| SWD attach + verify · boot clock line · bridge banner | GW | |
| BRIDGE LEDs: BOOTING → CAN_ERROR → NORMAL | GW | |
| HB_0 `0x100` at 2 Hz · HEALTH_0 `0x140` at 1 Hz · bit time · differential | GW | |
| **Two of our own nodes on one bus: `[BRIDGE] node=1 alive`, both TEC=0** | GW + PG | |
| **USB-C: cable seats · clearance measured (mm) · enumerates 0x2E8A/0x4134** | GW | |
| SIMGW LEDs follow INIT / NO_HOST / USB_IDLE | GW | |
| Domain isolation: each half runs with the other unpowered | GW | |
| UART link: no `FAULT`, no bridge UART errors | GW | |
| `base_i2c` on the 4-pin legs: idle · address on each port | GW | |
| Scope screenshots (CAN bit time + differential, ShiftBus frame + edge, PWM, I²C decode) | both | |

Ticking these closes the four open fabrication/validation boxes in #95:
*Receive the three Rev 2 board sets*, *Assemble 1× Gateway/Bridge rev 0.2.0*, *Assemble PanelGroup
base rev 0.2.0 — ShiftBus bring-up through `J_SR`*, and the **RP2040 USB-C access** open item.

Scope captures stay local in `work/95/` and are not attached — record the figures in the table,
which is what anyone would actually reference. (Same call as #209.)

---

## 8. What this unblocks

- **#291 soak test panel** — `Firmware/Examples/SoakRig/` is already written for two nodes, and
  **Board B needs a 0.2.0 board** because its stations sit on the ShiftBus. §5.3 is the gate in
  front of it.
- **#290 v1.0 soak** — needs one assembled Gateway/Bridge. §6 is that.
- **The published base-boards docs page** (#95, "only after the boards are received and checked") —
  board photos become possible once both boards are assembled and known good.
- The 0.2.0 **PDU** (#202) is in the same JLC order and has its own bring-up; nothing here blocks or
  covers it.

---

## 9. Open / TBD before this can be run end to end

| # | Item | Resolve by |
|---|---|---|
| 1 | **`base_pins` env does not exist.** Spec is in §4; it has not been written or compiled. | Write it into `work/95/bench/` (copied from `work/209/bench/`) before the bench session |
| 2 | **Which '165 / '595 parts are on the #197 breadboard** — the bench DIPs were deliberately kept out of InvenTree as throwaways, so no part number is recorded anywhere in the repo | Look at the chips; note what they are in the results |
| 3 | **Gateway/Bridge quiescent current on +5 V** — never measured, no figure exists for any revision | Record it in §6.0 as the new baseline |
| 4 | **RP2040-Zero USB-C edge clearance** — the standing #95 open item; cannot be settled from CAD | Measure on the physical board in §6.4 |
| 5 | Whether the ShiftBus **TIM2** ISR clashes with PWM on the J11 PA0–PA3 breakout pins | Unproven and not exercised here. Check first if unexplained dimming or servo glitches show up later |
| 6 | **XH-7 mating housings and crimps** arrived on <po> but no `J_SR` pigtail has been built yet | Crimp one before the session (§1) |
| 7 | Whether the `Firmware/Tests/ShiftBus` envs flash cleanly onto a **C8** (they declare `genericSTM32F103CB`) | Try it; fall back to copying the two probe sketches into `work/95/bench/` (§4) |

Nothing on this list blocks ordering or assembly — items 1, 6 and 7 are bench prep, and 2–5 are
things that only the physical board can answer.
