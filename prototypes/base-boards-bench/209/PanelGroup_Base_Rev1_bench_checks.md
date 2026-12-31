# PanelGroup_Base Rev 1 — bench checks before the Rev 2 order (#209)

**When:** Tue Sep 29, 20:00. Rev 2 keeps these circuits unchanged, so they are measured on Rev 1. The
schematic and layout are already done and committed, so a problem found here means a change before the
order (Wed Sep 30) — not a respin.

**Covers:** CAN (clock, bit time, signal quality), both I²C ports, backlight PWM.
**Out of scope:** MCP23017 / ADS1115 / interrupt lines / ShiftBus — those are #291, #290 and #95.

**Test firmware:** three small envs, **one check each, flashed one at a time** — `base_can`, `base_i2c`,
`base_pwm`. Throwaway: a scratch PlatformIO project in `work/209/bench/` (untracked, never committed).
**Built and compiling clean** (2026-09-29): `work/209/bench/`, flash 24.5 KB / RAM 2.1 KB at the largest. Untracked, never committed. This document defines what each env does and prints;
the envs will match it.

---

## 1. What you need

| Item | Notes |
|---|---|
| Rev 1 PanelGroup, assembled | No second CAN node on the bus |
| **Bench supply — SKY TOPPOWER STP3005DH** (one output) | **5.00 V, current limit 0.15–0.2 A.** One output feeds the whole board through the bench cable below. The current limit takes the place of a fuse: a fault or a probe slip just hits the limit (the C.C. light comes on). |
| **Bus pigtail** — one Mini-Fit Jr 2×4 plug on **J8 *or* J9** (same nets, the bus passes through) | Pins **1, 2, 3 tied → supply red (+)**, **4 → supply black (−)**, **5 = CANH**, **6 = CANL** (analyzer screw terminal + a loop on each for the scope hooks), **7 = GND** for the analyzer. Pin 8 unused. **Label it "BENCH 5 V ONLY" — never plug it into the ATX supply**, it ties +12V to +5V. One cable does power, CAN and the probe taps |
| 2× LED strings sized for **5 V** | On Mini-Fit Jr **2-pin** mating plugs — **two, one per zone**, so `base_pwm` can show both tracking in one capture (one plug moved between J2/J6 also works, at two runs). Each string needs its own resistor. White / blue (~3 V each): **1 LED** + a resistor for the ~2 V left. Red / yellow / green (~2 V each): **2 LEDs** + a resistor for the ~1 V left. |
| Solder link across J5 (`J_CAN_TERM`) | Closes the termination (R13, 120 Ω is already on the board). No header or jumper cap needed |
| **MKS CANable V2.0 Pro** (if it has arrived) | The second node: it ACKs the frames, so the bus behaves normally. **120 Ω switch ON** — it is the far end. Windows laptop running CANgaroo or SavvyCAN at 500 kbps. Optional; §5.1 gives the lone-node fallback |
| **XHP-8 pigtail** for `J_I2C` | XHP-8 housing + SXH crimps (both in stock), 4 crimps. One is enough — it moves between `J_I2C1` and `J_I2C2` with the display, and doubles as the display cable. Wiring below |
| 1× I²C display | Must run from 3.3 V. SSD1306 OLED answers at `0x3C` (some modules `0x3D`) |
| USB-serial adapter, 3.3 V logic | For `J_DIAG`, 115200 8N1 |
| ST-Link | For `J_SWD` — SWDIO, SWCLK, GND only |
| Multimeter | Short check, cable check, termination, 3.3 V |
| Rigol DS1054Z (4 ch, 100 MHz) | I²C / SPI / RS232 decode + triggers unlocked. **No CAN decode on this model** — the CAN checks use cursors instead. **2 probes** per check, in **10×** — 1× cuts the bandwidth and hides ringing. Ground clips on board GND only |
| USB stick | Screenshots — the scope's **Print** key saves the screen as PNG |

**Why 5 V on the 12 V pins is fine:** the +12 V net only reaches C15, `J_BL` pin 1 and the J9 pass-through
(plus the D2 TVS on 0.2.0, which doesn't conduct at 5 V) — nothing on it needs 12 V to work. The regulator
(U3) takes +5 V, and everything else runs from its 3.3 V. The backlight check proves the gate drive, the FET
switching and the gate pull-downs, which don't depend on the rail voltage.

**Regulator headroom:** the AMS1117 is rated 1 A (current limit 0.9 A min); with 5 V in, heat limits it to
~0.55–0.7 A continuous. The project budget is ≤ 175 mA on +3V3 (`hardware-standards.md`). The bare board draws
~30–60 mA, so the supply's A display is effectively the 3.3 V load.

---

## 2. Connectors and probe points

| Connector | Pins |
|---|---|
| **J8 `J_BUS_IN`** (Mini-Fit Jr 2×4) | 1, 2 = +12 V · 3 = +5 V · 4, 7, 8 = GND · 5 = CANH · 6 = CANL. Bench cable: 1–3 = +5 V, 4 = GND |
| **J9 `J_BUS_OUT`** (Mini-Fit Jr 2×4) | Same pinout as J8 — the CAN probe plug goes here |
| **J5 `J_CAN_TERM`** | Pads closed = 120 Ω (R13) across CANH–CANL |
| **J2 `J_BL1`** / **J6 `J_BL2`** (Mini-Fit Jr 2-pin) | 1 = +12 V net (+5 V on the bench cable) = string + · 2 = FET drain = string −. Q2 on PA6, Q3 on PA7 |
| **J4 `J_I2C1`** / **J3 `J_I2C2`** (JST-XH 8) | 1 = SDA · 2 = SCL · 3, 4 = GND · 5 = +3V3 · 6 / 7 = INT (not used here) · 8 = NC |
| **J1 `J_DIAG`** (JST-XH 3) | 1 = board RX (PA10) · 2 = board TX (PA9) · 3 = GND |
| **J7 `J_SWD`** (1×5 header) | 1 = +3V3 · 2 = SWDIO · 3 = SWCLK · 4 = NRST · 5 = GND |

| Probe | Where |
|---|---|
| CANH / CANL / GND | Bus pigtail: pin 5 / pin 6 / pin 7 |
| SDA / SCL / GND | Pigtail loops: pin 1 / pin 2 / pin 3 |
| Backlight FET drains | `J_BL1` / `J_BL2` pin 2 — the LED string's − wire at the plug |
| +3.3 V (meter) | J7 pin 1 vs J7 pin 5 (or J11 pin 1 vs pin 13) |

**XHP-8 pigtail wiring** — the OLED's four pins map straight onto it:

| XHP-8 pin | Signal | Far end |
|---|---|---|
| 1 | SDA | Display SDA + a short loop for the probe hook |
| 2 | SCL | Display SCL + a loop |
| 3 | GND | Display GND + a loop (the probe ground) |
| 5 | +3V3 | Display VCC |

Any 3.3 V I²C device that answers works as well (ADS1115 at `0x48`, MCP23017 at `0x20`); the OLED is simplest
because its address is fixed and it needs no configuration. The Mini-Fit Jr mating plugs are on hand but not
in InvenTree yet — only the board-side headers are.

---

## 3. Setup and power-up (test 0)

1. **Short check** (board unpowered, ohmmeter): J8 pin 3 → pin 4 (+5 V → GND) and J8 pin 1 → pin 4
   (+12 V → GND). Neither should read near 0 Ω — a slow climb as the capacitors charge is normal. (+3.3 V is
   already proven by the ST-Link run.)
2. **Supply current limit:** both CURR knobs fully counter-clockwise → clip the red and black leads together
   → switch on → turn CURR up until the A display reads **0.15 A** (0.2 A once the LED strings are on) →
   switch off → unclip.
3. **Supply voltage:** nothing connected, switch on, turn VOLT to **5.00 V**, switch off.
4. **Bench cable check** (board unplugged, supply on): pins **1, 2, 3 → pin 4 = 5.00 V**; pins
   **5–8 → pin 4 = 0 V** (CANH/CANL must be dead). Match the pin numbers to the pin-1 mark on J8's silkscreen — Mini-Fit Jr numbering
   is easy to mirror. Supply off.
5. **Termination:** solder a link across J5's two pads (R13 = 120 Ω). Check with the power off: ohmmeter
   CANH–CANL on J9 pins 5–6 → **≈ 120 Ω**. Open = the link isn't making contact.
   The link makes this board a fixed bus end. On a real bus later (#291 with the PanelBridge), put it at one
   end of the bus, or wick the link off — a bus has exactly two 120 Ω terminators, one per end.
6. **Probe points:** make the bus pigtail (power + CAN in one plug) and the XHP-8 I²C pigtail.
7. **LED strings:** on their 2-pin plugs, + to pin 1, − to pin 2 into `J_BL1` and `J_BL2`. They stay connected for all three envs.
8. **I²C ports:** leave **both empty** until step 5.2b.
9. **USB-serial:** board TX J1.2 → adapter RX, GND → J1.3. Leave J1.1 unconnected — no env reads input,
   so receive-only keeps a 5 V adapter off PA10. Open a terminal at 115200.
   **PL2303 note:** on macOS these adapters replay their buffer — the same line can appear many times over.
   The content is valid, the volume isn't. Read the board's own counters (`sent`, `TEC`), never a line count.
10. **ST-Link:** SWDIO → J7.2, SWCLK → J7.3, GND → J7.5 (NRST → J7.4 optional). **Leave J7.1 (3.3 V)
    unconnected** — the board makes its own 3.3 V from `J_BUS_IN`; a second 3.3 V source would fight the
    regulator.
11. **Power on (test 0):** bench cable into J8, supply on. `J_BUS_IN` carries **power only — no CAN cable.**
- [ ] A display ≈ **30–60 mA**, C.V. light on. The C.C. light = the board wants more than the limit → switch off.
- [ ] **3.3 V ± 0.1 V** at J7 pin 1 vs J7 pin 5.

Each check in section 5 starts by flashing its env from `work/209/bench/`. Setup stays as it is between envs.

---

## 4. What the envs do

**Common to all three:** `STM32Board::begin()` with debug on, so every boot prints the clock line, then a
banner naming the env, then one status line per second on `J_DIAG`.

```
CLOCK OK: SYSCLK=72MHz PCLK1=36MHz CAN=500000bps ADC=12000kHz
PanelGroupBase bench — base_can (#209)
```

The first line comes from `STM32Board::begin()` itself. No env ever drives PB8 / PB9 (Rev 1 INT lines) or J11.

| Env | Does | Status line (once a second) | Status LED |
|---|---|---|---|
| **`base_can`** | Normal `STM32Board` + `CANProtocol` startup at 500 kbps — the timing path every node uses. One frame every **10 ms**: ID **0x555**, 8 data bytes of **0x55** (alternating bits → clean single-bit pulses). Nothing else goes on the bus. | With the analyzer: `t=12 sent=1187 drop=0 TEC=0 REC=0 LEC=NONE ACTIVE` · lone node: `… TEC=128 REC=0 LEC=ACK EPASS` | With the analyzer: green slow blink (`NORMAL`). Lone node: red fast blink (`CAN_ERROR`) — **expected**, nothing ACKs it |
| **`base_i2c`** | At boot, before I²C starts: reads SDA and SCL on both buses against the MCU's internal **pull-down** (HIGH = the board's 4.7 k pull-up is there). Then scans I2C1 (PB6/PB7) and I2C2 (PB10/PB11) continuously. The display is only probed, never initialised — its screen stays blank. CAN is not started. | Boot: `I2C idle  I2C1 SDA=H I2C1 SCL=H I2C2 SDA=H I2C2 SCL=H  PASS` · then `t=12  I2C1: 3C   I2C2: --` | Red slow blink (1 s) = `BOOTING` — **expected**, CAN never starts |
| **`base_pwm`** | Ramps PA6 (`J_BL1`) and PA7 (`J_BL2`) together: 0 → 100 % over 5 s, 100 → 0 % over 5 s, repeat. 1 kHz, 8-bit (core default). CAN is not started. | `t=12 BL=37% up` | Red slow blink (1 s) = `BOOTING` — **expected** |

Any env: red/green alternating = `WARNING` = clock fault (see 5.1).

### `base_can` status fields

| Field | Meaning | Lone node — expected |
|---|---|---|
| `sent` | 0x555 frames handed to `CANProtocol::send()` | Climbs ~100 per second |
| `drop` | `CANProtocol::txDropCount()` | **0** and stays 0 |
| `TEC` / `REC` | Transmit / receive error counters | **0 / 0** with the analyzer · TEC **128**, steady, lone node |
| `LEC` | Last error code: NONE / STUFF / FORM / ACK / BIT1 / BIT0 / CRC | **NONE** with the analyzer · **ACK** lone node |
| state | ACTIVE / EPASS / BUSOFF | **ACTIVE** with the analyzer · **EPASS** lone node |

**Why TEC sits at 128 with no analyzer:** nothing ACKs a lone node, and auto-retransmission is off (`STM32Board.cpp`), so each
frame goes out **once** and fails at the ACK slot. Each failure adds 8 to TEC until it reaches 128
(error-passive) after ~16 frames. From there the ACK errors stop counting, so TEC stays at 128 and the node
never reaches bus-off. The 10 ms send rate is what gives you a steady stream of frames on the scope.

---

## 5. The checks

### 5.0 Scope — once, before the first check

Menu names below are the DS1000Z User's Guide names. **Softkeys** = the buttons down the right side of the
screen. The **multifunction knob** (top right) scrolls menu values and moves cursors — turn to choose, push to
confirm. Pressing a channel key (CH1–CH4) turns that channel on and selects it; the VERTICAL SCALE and
POSITION knobs then act on it. Press the key again to turn the channel off.

1. **Start clean:** Storage → Default. Every channel's probe ratio is now 10X (check: press CH1 — the Probe
   softkey reads 10X).
2. **Probes:** slide the switch on each probe body to **10×**.
3. **Probe compensation**, one probe at a time, each on its own channel input: ground clip on the scope's
   **Ground Terminal**, probe tip on the **Compensation Signal Output** terminal just above it. Press **AUTO** —
   a square wave appears. Turn the trimmer on the probe with a small plastic tool until the corners are square:
   no spike at the corner (over-compensated) and no rounding (under-compensated).
4. **Screenshots:** USB stick in the front USB port; the **Print** key saves the screen as PNG. Take one where
   each check says *Print*.
   *(Optional, from the Mac:* Utility → IO Setting → LAN Conf. → DHCP, then the `ds1054z` Python tool
   (`ds1054z save-screen <scope-IP>`) pulls screenshots over the network, and PulseView can read the waveform
   and decode CAN — the scope itself can't.)*
5. **RUN/STOP** freezes and resumes the display. **SINGLE** takes one capture and stops.

### 5.1 `base_can` — clock, `J_DIAG`, CAN

```bash
~/.platformio/penv/bin/pio run -e base_can -t upload
```

**Clock and `J_DIAG`**
- [ ] The boot line reads **`CLOCK OK`** with `SYSCLK=72MHz` and `CAN=500000bps`.
- [ ] Status lines arrive once a second and are legible → the core 3 `Uart` works.
- [ ] Status line settles at `drop=0 TEC=0 REC=0 LEC=NONE ACTIVE` with the analyzer connected
      (`TEC=128 … LEC=ACK EPASS` if it isn't), `sent` climbing ~100/s.

**`CLOCK FAULT`** = the 8 MHz crystal did not start (Y1, C7/C8 22 pF). CAN then comes up listen-only and
sends nothing, so the two CAN checks below cannot run. This is a crystal-circuit finding for the Rev 2
schematic/layout.

**The analyzer as second node** (skip if it hasn't arrived — the lone-node numbers still apply)

1. The bus pigtail's CAN wires land on the analyzer's screw terminal: **pin 7 GND, pin 5 CANH, pin 6 CANL**.
2. Analyzer **120 Ω switch ON** — it is the far end of the bus, the board's J5 link is the near end.
3. **Power off, meter across CANH–CANL: ≈ 60 Ω** — two 120 Ω terminators in parallel. 120 Ω = only one is in
   circuit; check the switch and the J5 link.
4. On the Windows laptop, open CANgaroo (or SavvyCAN) at **500 kbps**, listen only — don't transmit.
- [ ] The analyzer decodes **ID `0x555`, 8 × `0x55`, ~100 frames/s**. It decoding at all means its clock
      agreed with ours, which is an independent check on the bit timing.
- [ ] Its received count tracks the board's `sent` — a gap means frames are being lost, not just unACKed.

**Probes** — two probes, bus side only. CAN TX / RX have no test points and aren't needed: `LEC` on the status
line already shows whether the node reads its own bits back correctly.

| Channel | Probe tip | Ground clip |
|---|---|---|
| CH1 | CANH — bus pigtail, pin 5 | Bus pigtail, pin 7 (GND) |
| CH2 | CANL — bus pigtail, pin 6 | Same |

**Bit time**

1. **Channels:** press CH1 and CH2 (on); CH3 / CH4 off. Both **1 V/div**. Use POSITION to put both ground
   markers near the bottom of the screen, so the two traces overlap.
2. **Trigger:** Trigger MENU → Type: **Edge** → Source: **CH1** → Slope: **rising** → Sweep: **Normal**.
   Turn LEVEL to **≈ 2.7 V** — halfway between CANH's resting level (~2.3 V) and its high level (the value shows
   at the lower left while you turn). Nudge it until the picture stands still.
3. **Holdoff:** Trigger MENU → Setting → Holdoff → **1 ms** (multifunction knob). After each trigger the
   scope waits 1 ms, so the next trigger is always the start of the next frame (frames are 10 ms apart).
4. **Timebase:** HORIZONTAL SCALE → **2 µs/div**. Turn HORIZONTAL POSITION so the trigger marker (top of the
   screen) sits about 2 divisions from the left edge.

   You should see: left of the trigger, both lines resting together (bus idle). At the trigger, the start bit
   (CANH up, CANL down), then ID `0x555` — the lines split apart and come back together, over and over,
   **each step exactly one division (2 µs) wide.**
5. **Cursors:** Cursor → Mode: **Manual** → Select: **X** → Source: **CH1**. Press CursorA and turn the
   multifunction knob onto the rising edge at the trigger. Press CursorB and move it onto the next falling
   edge of CH1. Read **BX−AX** at the upper left.
- [ ] BX−AX = **2.00 µs** (1/|dX| = 500 kHz) → **PASS**. 2.25 µs = 444 kbps (wrong clock).
- [ ] *Print.*

6. **Whole frame:** Cursor → Mode: **OFF**. HORIZONTAL SCALE → **25 µs/div**.
- [ ] Alternating ID bits at the start, a long run of alternating data bits (8 × `0x55`) in the middle, a
      short irregular stretch (the CRC), then **one more dominant bit — the analyzer's ACK** — before the
      lines rest together again. With no analyzer there is no ACK bit, which is expected on a lone node.
- [ ] *Print.*

**Signal quality** (same trigger, same probes)

1. **Math:** MATH → Math → Operator: **A-B** → Source A: **CH1** → Source B: **CH2** → Display: **ON** →
   Scale: **1 V/div**. Use Offset to put the `M` trace in a clear band above CH1 / CH2.
2. **Timebase:** HORIZONTAL SCALE → **2 µs/div**.
- [ ] **Recessive:** CANH and CANL lie on top of each other (about 2.3 V); `M` ≈ **0 V**.
- [ ] **Dominant:** CANH steps up, CANL steps down; `M` = **1.5–3 V**. Read it with Cursor → Mode: Manual →
      Select: **Y** → Source: **MATH** — CursorA on the recessive level, CursorB on the dominant level →
      BY−AY. With the analyzer the bus is a proper **60 Ω**, the datasheet's own test condition; with the
      board's terminator alone (120 Ω) expect the top of that range.
3. **Edges:** Cursor → Mode: OFF. HORIZONTAL SCALE → **200 ns/div**, look at one edge of `M`.
- [ ] Any ringing is gone well before **1.5 µs** after the edge (7–8 divisions) — the sample point is 77.8 %
      into the bit (≈ 1.56 µs). Rs (U2 pin 8) is tied to GND = full slew rate, so a little overshoot is normal.
- [ ] *Print* — one at 2 µs/div, one at 200 ns/div.

A dominant differential under 1.5 V, or ringing still going at the sample point = termination or layout —
bring the screenshot to the Rev 2 schematic.

### 5.2 `base_i2c` — pull-ups and both ports

```bash
~/.platformio/penv/bin/pio run -e base_i2c -t upload
```

a. **Both ports empty** (as flashed)
- [ ] `I2C idle  I2C1 SDA=H I2C1 SCL=H I2C2 SDA=H I2C2 SCL=H  PASS` — all four lines HIGH. A LOW line
      prints `FAIL — pull-up missing or line shorted`.
- [ ] `I2C1: --` and `I2C2: --`.

Do this with the ports empty: display modules carry their own pull-ups and would hide a missing one on the board.

b. **Power off → display on `J_I2C1` → power on**
- [ ] `I2C1:` shows the display address (e.g. `3C`), `I2C2: --`.

c. **Power off → move the display to `J_I2C2` → power on**
- [ ] `I2C2:` shows the address, `I2C1: --`.

Always power off before moving the display. Remove it before 5.3.

**On the scope** (display connected, on the port under test)

| Channel | Probe tip | Ground clip |
|---|---|---|
| CH1 | SDA — pigtail loop, pin 1 | Pigtail loop, pin 3 (GND) |
| CH2 | SCL — pigtail loop, pin 2 | Same |

1. **Channels:** CH3, CH4 off; MATH → Math → Display: OFF. CH1 and CH2 on, **2 V/div**, POSITION so they
   don't overlap.
2. **Decode:** MATH → Decode1 → Decoder: **I2C** → Decode: **ON** → CLK: **CH2** → SDA: **CH1**. If the
   decoded values look like garbage, turn on the auto threshold (Auto Thre., in the decode options).
3. **Trigger** (the unlocked I²C trigger): Trigger MENU → Type: **I2C** → SCL: **CH2** → SDA: **CH1** →
   When: **Address** → AddrBits: **7 bits** → Address: **0x3C** (your display's address) → Direction:
   **R/W**. Sweep: **Normal**.
4. **Timebase:** HORIZONTAL SCALE → **20 µs/div** (one address probe takes ~100 µs at 100 kHz).
- [ ] Decode shows the display's address followed by **ACK**. It may show as `3C`, or as `78` (the same
      address shifted left with the write bit). With When: **Start** instead, you see the scan walking the
      other addresses, each ending in NACK.
- [ ] *(Optional)* **Rise time:** HORIZONTAL SCALE → **1 µs/div**. Measure → Source: **CH2**, press MENU (left
      of the screen) until **Rise Time** shows, press it. **Under 1 µs** → PASS (the 100 kHz I²C limit) —
      checks pull-up strength plus the cable.
- [ ] *Print* on each port.

| Result | Points to |
|---|---|
| Idle LOW on a line | Pull-up missing (R2–R5) or line shorted to GND |
| Idle PASS but the address never shows | 33 Ω series resistor, connector, or cable pinout |

### 5.3 `base_pwm` — backlight

- [ ] **Already seen:** both strings stayed **dark** through 5.1 and 5.2 — neither env touches PA6/PA7, so
      the 100 k gate pull-downs (R24 / R26) alone held the FETs off.

```bash
~/.platformio/penv/bin/pio run -e base_pwm -t upload
```

- [ ] Strings stay dark **while flashing**.
- [ ] Both strings ramp smoothly 0 → 100 → 0 %, in step with `BL=` on the status line. No visible flicker.
- [ ] Strings go **dark while RESET (SW1) is held**, and stay dark at power-up while RESET is held.

**On the scope**

| Channel | Probe tip | Ground clip |
|---|---|---|
| CH1 | `J_BL1` pin 2 — string 1's − wire (Q2 drain) | Bus pigtail, pin 7 (GND) |
| CH2 | `J_BL2` pin 2 — string 2's − wire (Q3 drain) | Same |

1. **Channels:** MATH → Decode1 → Decode: OFF. CH3, CH4 off. CH1 and CH2 on, **2 V/div**.
2. **Trigger:** Trigger MENU → Type: **Edge** → Source: **CH1** → Slope: **falling** → Sweep: **Auto**.
   Turn LEVEL until the orange line sits halfway between the low and high parts of CH1. The low part is ≈ 0 V
   (FET on); the high part is wherever the string lets the drain float — anywhere from about 1 V up to 5 V.
3. **Timebase:** HORIZONTAL SCALE → **500 µs/div**.
4. **Measure:** Measure → Source: **CH1**, press MENU (left of the screen) until **Freq** and **-Duty** show,
   press both. Then Source: **CH2** and add -Duty again.
- [ ] Frequency **≈ 1 kHz**.
- [ ] -Duty tracks `BL=` on the status line (the drain is low while the FET is on), and CH1 / CH2 move
      together. At 0 % and 100 % there are no edges and the readings show `*****` — normal.
- [ ] *Print* at about 50 %.

A string that glows while the pin isn't driven = gate pull-down or FET leakage. Rev 1 carries IRLML2502;
Rev 2 carries AO3400A on the same gate circuit (PA6/PA7 → 100 Ω → gate, 100 k to GND), so this checks the
drive circuit Rev 2 keeps.

---

## 6. Record in #209

| Check | Result |
|---|---|
| Test 0: short check · supply current · 3.3 V | |
| Boot clock line | |
| `base_can` status line after 1 min (`sent`, `drop`, `TEC`, `REC`, `LEC`, state) | |
| CAN frame shape (idle before the start bit, alternating ID / data, no ACK) | |
| Bit width (µs) | |
| Dominant differential (V) · recessive differential (V) | |
| Ringing at the sample point | |
| I²C idle (ports empty) | |
| Display address on `J_I2C1` / `J_I2C2` (status line + decode ACK) | |
| SCL rise time (optional) | |
| Strings dark through `base_can` / `base_i2c` / flashing / reset | |
| PWM ramp smooth, both strings · frequency · −Duty tracks `BL=` | |
| Scope screenshots (CAN bit time + whole frame + CANH/CANL/differential + edge, I²C decode, PWM) | |

One pass covers the fleet (shared `STM32Board::begin()` timing). It closes #290's "500 kbps on a real bus"
gate item and #95's 500 kbps item.

Then the schematic — see `PanelGroup_Base_Rev2_schematic_notes.md`.
