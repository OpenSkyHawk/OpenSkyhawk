# Soak Rig

Four small test panels, two PanelGroup boards, the Gateway/Bridge, the PDU and a PC power supply on
one printed desk stand. It puts every v1 control class on real hardware for the #290 soak
([#291](https://github.com/OpenSkyHawk/OpenSkyhawk/issues/291)).

**Status (2026-12-30): designed and documented. Nothing is printed, soldered or powered yet.**

This page holds the decisions and the wiring. Step-by-step instructions are in the build guide.
The guide and the 3D designs are private to the owner:

| What | Link |
|---|---|
| Build guide: wiring maps, schematics, checklists | [Soak rig build guide](https://claude.ai/artifact/WnpJ98fSraLv3pbrW2Y5he) |
| Whole rig and stand | [Soak rig test panels](https://claude.ai/artifact/FSY51BqmrEk1RDAg9XNfp5) |
| Panel 1 | [Controls panel build](https://claude.ai/artifact/5zzFUD3kPXPpLDJk8MM8QC) |
| Panel 2 | [Gauges panel build](https://claude.ai/artifact/7MTU3VrKP2ogXByGSMPWng) |
| Panel 3 | [Displays panel build](https://claude.ai/artifact/X7Fy7DaPncv741z3viLAVa) |
| Panel 4 | [ShiftBus panel build](https://claude.ai/artifact/3xqx5MDCqANAecuBdNAHyd) |

> This is a test instrument, not a reference design. Don't copy its wiring into a panel PCB; use
> [hardware-standards.md](hardware-standards.md).

## Panels

All panels are 146.05 mm wide on the Dzus grid and fill one 20-unit frame.

| Panel | Units | On the front | Behind it | Board |
|---|---|---|---|---|
| 1, controls | 6 | 2 pots, 2 encoders, 12-position switch, 5-position switch, toggle, lit pushbutton, 5 mm LED | Nothing but the controls and their resistors | A (node 1) |
| 2, gauges | 6 | 3 X27.168 gauges | 3 DRV8833 modules | B (node 2) |
| 3, displays | 4 | Two 0.91 in displays, one 1.3 in display | TCA9548A module | B |
| 4, ShiftBus | 4 | Encoder, ON-OFF-ON toggle, 4 LEDs | Two 74HC165 and two 74HC595 modules | B |

Panels 1 and 2 are backlit. Each panel is finished on its own and then bolted to the stand.

## Decisions

| Topic | Choice |
|---|---|
| Boards | A can be 0.1.0 or 0.2.0. B must be 0.2.0, because only that has `J_SR` |
| Modules | Ready-made modules for every chip, the shift registers included. No new PCB and no perfboard |
| Resistors | Leaded, in line or on the control's own legs, in heat-shrink |
| Module mounting | 4 mm foam tape and zip ties; the modules have no usable holes |
| Connections | Solder straight to the module where possible, then zip-tie. Plugs only at the base boards |
| Wire | 24 AWG everywhere, except 18 AWG for bus and supply power and ground |
| Supply | Golden Field NX650 |
| Fuses | Only the PDU's: 5 A on 12 V and 2 A on 5 V. No in-line fuses |
| Backlight | Five 3 mm flat-top red LEDs in series with 120 Ω per panel, on `J_BL1` |
| Printing | Black, clear and white PETG for the panels. White only in the first layer |
| Screws | Panels: M5 × 10 cap heads. Stand sides: M5 × 12 flat heads. M5 heat-set inserts |

The supply cable has no fuse ahead of the PDU, so only the supply's own cutoff protects it. Keep it
short and insulated. Have someone qualified check the supply wiring before the first power-up.

## Cables

| # | Cable | From | To |
|---|---|---|---|
| 1 | Supply | Power supply | PDU `J1` |
| 2 | Bus | PDU `J_BUS_OUT` | Bridge `J_BUS_IN` |
| 3 | Bus | Bridge `J_BUS_OUT` | Board B `J_BUS_IN` |
| 4 | Bus | Board B `J_BUS_OUT` | Board A `J_BUS_IN` |
| 5 | 5 V and ground for the motor drivers | Gauges panel | Spliced into cable 4 at board B, pins 3 and 4 |
| 6 | 8-pin XH | Board A's MCP23017 | Board A `J_I2C1` |
| 7 | 8-pin XH | ADS1115 | Board A `J_I2C2` |
| 8 | 11 wires | Controls panel | Board A `J11` |
| 9 | 10 wires | Controls panel | Board A's MCP23017 |
| 10 | 1 wire | Controls panel, pot 2 | ADS1115 |
| 11 | Backlight pair | Controls panel | Board A `J_BL1` |
| 12 | 8-pin XH | Board B's MCP23017 | Board B `J_I2C1` |
| 13 | 4 wires | Gauges panel, left gauge | Board B `J11` |
| 14 | 4 wires | Gauges panel, middle gauge | Board B's MCP23017 |
| 15 | Backlight pair | Gauges panel | Board B `J_BL1` |
| 16 | 4 wires | Displays panel, TCA9548A | Board B's MCP23017, same I²C pins |
| 17 | 8-pin XH | Displays panel, right display | Board B `J_I2C2` |
| 18 | 7-pin XH | ShiftBus panel | Board B `J_SR` |
| 19 | 4 wires | Gauges panel, right gauge | ShiftBus panel, first 74HC595 |
| 20 | Bus, spare | Board A `J_BUS_OUT` | Out of the right wall, for the [deep rig rack](deep-rig-test-rack.md) |

Bus plug pins: 1, 2 = 12 V; 3 = 5 V; 4, 7, 8 = ground; 5 = CANH; 6 = CANL.
PDU `J1`: 1 = 12 V; 2 = 5 V; 3, 4 = ground.

CAN termination jumpers go on the PDU and board A, the two ends of the bus. With the rack connected,
move board A's to the rack's board.

## Pin tables

"Pull-up" means an external 10 kΩ to 3.3 V. The firmware turns on no internal ones.

### Board A

| Control | Pin | Parts |
|---|---|---|
| Pot 1 | `PA0`, `J11` pin 4 | 1 kΩ + 100 nF filter |
| 12-position switch, 11 × 1 kΩ ladder | `PA1`, `J11` pin 6 | 1 kΩ + 100 nF filter |
| Encoder 1, A and B | `PA2` and `PA3`, `J11` pins 8 and 10 | Pull-ups |
| Encoder 1's push button | `PA5`, `J11` pin 9 | Pull-up |
| Pushbutton | `PA4`, `J11` pin 12 | Pull-up |
| Pushbutton's lamp | `PB0`, `J11` pin 3 | 1 kΩ in series |
| Encoder 2, A and B | MCP23017 `GPA0`, `GPA1` | Pull-ups |
| Toggle | MCP23017 `GPA2` | Pull-up |
| Encoder 2's push button | MCP23017 `GPA3` | Pull-up |
| 5-position switch | MCP23017 `GPB0`–`GPB4` | Pull-ups |
| 5 mm LED | MCP23017 `GPB7` | 1 kΩ in series |
| Pot 2 | ADS1115 `A0` | 1 kΩ + 100 nF filter |

3.3 V comes from `J11` pins 1 and 2, and ground from pins 13 and 14. The MCP23017 is at 0x20 on
`J_I2C1`, and the ADS1115 at 0x48 on `J_I2C2`.

A missing or unseated ADS1115 does **not** stop the board. `PanelGroup::setup()` calls the ADC's
`begin()` and discards its result, so startup runs straight through; each poll then transacts with
an absent chip, bounded to about 10 ms by `-DI2C_TIMEOUT_TICK=10`. The rig stays alive and the loop
just slows down, while both pots read 0. Confirm those two stations move early in a run — two dead
pots on an otherwise healthy rig is the symptom of this, not of a firmware fault.

### Board B

| Item | Pin | Notes |
|---|---|---|
| Left gauge, IN1–IN4 | `PA0`–`PA3`, `J11` pins 4, 6, 8, 10 | |
| Middle gauge, IN1–IN4 | MCP23017 `GPB0`–`GPB3` | MCP23017 at 0x20 on `J_I2C1` |
| Right gauge, IN1–IN4 | First 74HC595, outputs E–H | |
| Left display, 0.91 in | TCA9548A channel 0 | TCA9548A at 0x70 on `J_I2C1` |
| Middle display, 1.3 in SH1106 | TCA9548A channel 1 | |
| Right display, 0.91 in | `J_I2C2` directly | |

- **The right display must stay off the TCA9548A's bus.** All three displays share address 0x3C.
- **On each DRV8833, join EEP to VCC** and leave the J2 pads open. Without it, the driver stays asleep.
- The drivers run on 5 V. Never connect them to 12 V.

### ShiftBus

All four modules run on 3.3 V. The board has the series resistors for clock, load and latch, so the
panel adds none.

| Item | Pin |
|---|---|
| Encoder A, B | First 74HC165, inputs A, B |
| Encoder's push button | First 74HC165, input C |
| ON-OFF-ON toggle | Second 74HC165, inputs A, B |
| LEDs 1, 2 | First 74HC595, outputs A, B |
| LEDs 3, 4 | Second 74HC595, outputs A, B |
| Right gauge | First 74HC595, outputs E–H |

- The red 74HC165 modules have no pull-ups, so the five used inputs each need one. The unused inputs
  tie straight to 3.3 V.
- Each LED has 1 kΩ in series.

| `J_SR` pin | Goes to |
|---|---|
| 1 | First 74HC165, CLK |
| 2 | First 74HC595, SERIN |
| 3 | First 74HC165, SER_OUT |
| 4 | Ground |
| 5 | 3.3 V |
| 6 | First 74HC165, SH/LD |
| 7 | First 74HC595, RCLK |

## Firmware

The rig runs the `SoakRig` sketches from PR #339. They match the wiring on this page and compile, but
haven't run on the boards yet.

- **Homing:** all three gauges run to their stops at start-up. The panel has no home switch, so
  `HomeMode::SENSOR` isn't tested here.
- **Check the right gauge at power-up:** it's driven through a 74HC595, which the library used to start
  too late for homing (#423, fixed in #424). Its needle must run to its low stop like the other two.

## Measure before printing

Several sizes come from listings, photos or model files. Check them against the real parts first:

- [ ] M5 insert in a scrap 6.4 mm hole, and an M5 flat head under 10.6 mm wide and 12 mm long
- [ ] Bridge: middle of the USB socket at most 7.5 mm above the board
- [ ] LED clip in a 6.5 mm hole in 3 mm plate
- [ ] SR16 switch: neck length and locating tab
- [ ] EC11 encoder and WH148 pot: neck and locating tab
- [ ] Displays: lit area and pin order
- [ ] Power supply: size, rear screws, socket and switch

## Related

- [Base boards](base-boards.md): connectors and pinouts
- [Hardware standards](hardware-standards.md): wire, crimps and parts
- [Deep rig test rack](deep-rig-test-rack.md): the separate rack for deeper rigs
