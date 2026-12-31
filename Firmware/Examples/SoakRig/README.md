# SoakRig — firmware for the #291 soak test panel

Two PanelGroup node sketches, one per board, behind the permanent soak/smoke-test panel
described in [#291](https://github.com/OpenSkyHawk/OpenSkyhawk/issues/291). Between them they
carry **one instance of every v1 control class on every PinRef backend**, with a single
deliberate exception: `AngleSensorInput` (#294) is compiled out, because #291 moved it off the
faceplate onto its own magnet-knob fixture. #290's gate is still met — the live check happens
there instead.

This is separate from `../E2E_DCS_Test/`, which keeps its own purpose (it is what #137 was
verified through) and is not changed by this.

| | Board A | Board B |
|---|---|---|
| `NODE_ID` | 1 | 2 |
| Base revision | 0.1.0 **or** 0.2.0 | **0.2.0** — it holds the ShiftBus stations |
| MCU | `genericSTM32F103C8` | `genericSTM32F103C8` — `-flto`, see below |
| Flash | 49,324 B — 80.3 % | 57,076 B — **92.9 %** |
| RAM | 19.4 % | 32.7 % |

Flash is measured against the **61,440 B app region**, not the chip's 64 KB: the 4 KB bootloader
(#362–#367) owns `0x08000000` and apps start at `0x08001000`. PlatformIO still prints a
percentage of 65,536, so ignore its bar and use the byte count — the linker script is what
actually enforces the limit.

Board A deliberately uses only `J11` pins that exist on **both** base revisions — positions 7
and 11 (`PB5`/`PA8` on 0.1.0, `PB2`/`PC14` on 0.2.0) are left alone — so it runs on the
already-assembled 0.1.0 board today.

## These are placeholders

Expect to move things around when the panel is actually wired. What is safe to change and what
is not:

| Provisional — move freely | Fixed |
|---|---|
| **Which board a station sits on** | A station on the ShiftBus needs a **0.2.0** board (`J_SR` does not exist on 0.1.0) |
| Which `J11` pin, MCP port/bit or `'165`/`'595` bit it sits on | No output on `J11` position 11 of a 0.2.0 board (`PC14`, ~3 mA) |
| The DCS control each station is bound to | One instance per **class × PinRef backend** — the coverage contract #291's gate checks |
| Stepper `home`/`park`/`minPos`/`maxPos` and `GaugeCal` | Only one deliberate duplicate: the two Dimmers, both on the same value, as a sync check |
| `AngleSensorInput` `centerDeg` / `travelDeg` | External pull-ups on every input |
| `DrumReadout` digit geometry (copied from APN-153) | |

The stepper and angle-sensor numbers are **invented starting values**, not bench results — both
need calibrating against real hardware.

### If you redistribute stations, watch the flash

Both nodes are C8s, and the flash budget follows the *grouping*, not the board letter. Board A
links at **49.3 KB with no displays at all**, and U8g2 is roughly 15 KB — so keep all the OLEDs on
one node, and keep that node's other stations light. It cannot also carry the full MCP + ADS
input stack. Re-measure after any move; both projects build in a few seconds.

## Board B is a C8 with `-flto`

The assembled 0.2.0 base carries an STM32F103**C8**, and once the bootloader took the app region
to 61,440 B this image no longer fit: it was **2,316 B over**. `-flto` links it at **57,076 B**,
92.9 % of the region, with 4,364 B spare. That includes 468 B for the 1.3" SH1106 on mux channel 1,
which needs its own U8g2 driver beside the two 0.91" SSD1306 panels.

**LTO was chosen to buy margin, not to clear 2.3 KB once.** None of board B's growth is this
sketch's own code — it arrives with the libraries. The alternatives were measured and rejected: an
F103CB means reworking an assembled board, and trimming the unused DrumDisplay font (≈2.3 KB)
leaves **39 bytes**, so it only ever works stacked on something else, never on its own.

**The growth is lumpy, not a rate.** It tracks *library* changes, not merge count: the #295 API
freeze and the bootloader each cost ~280 bytes, while a later 13-commit merge cost **4 bytes**,
because its library changes were an RP2040 USB PID fix and release plumbing that this node does
not link. So don't budget headroom per merge — check whether a merge touched
`Firmware/Libraries/` on the STM32 side, and re-measure when it did.

> **Bench this deliberately.** LTO can expose latent undefined behaviour that a non-LTO build
> hides. Board B carries the ShiftBus ISR (`SHIFTBUS_ISR_HZ` on TIM2) and U8g2's shared statics,
> so give the `'165` encoder capture and the drum rendering a real pass during the soak rather
> than a glance. It compiles and links clean, which is not the same as running.

Re-measure after every merge from `main`, not at the end.

## Flashing

Both projects pull `Firmware/shared/stm32.ini`, which supplies the identity-block linker script,
the post-build stamp, the app offset and the `bootstrap` target. A **blank** board needs the
bootloader first:

```
pio run -d Firmware/Examples/SoakRig/BoardA -t bootstrap   # bootloader + app, once
pio run -d Firmware/Examples/SoakRig/BoardA -t upload      # app only, thereafter
```

The bootloader write-protects itself, so a sketch that writes from address 0 — anything under
`Firmware/Tests/` — needs the protection cleared first:

```
openocd ... -c "init; reset halt; flash protect 0 0 0 off; reset halt; shutdown"
```

CAN IDs **0x740–0x7FF** are bootloader traffic (`BOOT_CMD_n` / `BOOT_RSP_n`, and 0x7C0/0x7C1 for
an unconfigured node). Nothing here uses a raw CAN ID, but keep them out of any traffic generator
or filter you point at the rig.

## Reading the soak log

Each board prints one line every 10 seconds on `J_DIAG` (115200 baud):

```
SOAK 3600 loop_us=5210 rxov=0 rxdrop=0 txdrop=0
```

| Field | Meaning | #290 pass rule |
|---|---|---|
| `SOAK n` | Seconds since boot. If it goes back to a low number, the board restarted | Must not restart |
| `loop_us` | Longest `PanelGroup::loop()` since the previous line, in microseconds | Short enough that a switch has no noticeable delay |
| `txdrop` | Frames this board failed to send, since boot | Must stay 0 |
| `rxdrop` | Frames lost because the board's 8-frame receive ring was full, since boot | Record it, not a failure |
| `rxov` | Frames lost in the CAN hardware, since boot | Record it, not a failure |

The values in the example are made up. Both boards share this code, in `SoakStats.h`.

**Event logging is off after boot.** Printing a line for every event blocks the loop, which would
spoil the numbers above. For the smoke test, set `LOG_EVENTS` to `true` in `SoakStats.h` to see each
switch and output as it changes. Set it back to `false` for the soak.

## Soak traffic — what to expect on the bus

Beyond the per-station events, the bus carries: `HB_n` heartbeats, `HEALTH_n` (0x140+n),
`CTRL_BCAST` — which since the PanelBridge change now relays the **whole** DCS-BIOS export stream,
not a filtered subset — and, since #383, one extra **8-byte `READY_n` (0x400+n) per node per
`SYNC_REQ`**, with `ReadyPayload` byte 4 = `ReadyFlag::RESYNC`. The bridge does not answer those
with another `SYNC_REQ`, so nothing loops. Two nodes means two such frames per request. Count
them in any bus-load figure taken from this rig.

If a fix or another alternate build overflows, in order:

1. **Move a non-display station to board A** (say the MCP23017 needle), which has ~12 KB free.
2. **Rework board B to an STM32F103CB** — pin-compatible on the same LQFP-48 footprint — and set
   `board = genericSTM32F103CB`.

## Using both I²C trunks

Both nodes use `J_I2C1` and `J_I2C2`. Every bus choice is made through our own API —
`PanelGroup::registerADC(adc, addr, bus)`, `I2cMux(addr, bus)`, `MCP23017(addr, bus)` — and
`PinRef` abstracts the backend entirely, so no control class needs to know which trunk it is on.
The STM32 core does not predefine a second `TwoWire` for these variants, so each sketch declares
one.

Board B's bare 0x3C panel sits on `J_I2C2`, the **non-default** trunk, and that is deliberate.
`DrumDisplay` gained a `(U8G2&, const DrumReadout&, TwoWire&, DrumFont, …)` overload in #318
(`c37f475b`), alongside the no-bus constructor that probes the first trunk. Putting the bare panel
on `Wire` would select the no-bus form and leave the new overload unexercised against hardware —
the same "frozen API that nothing runs" trap that the `StepPattern::FULL_4STATE` build is on this
rig to avoid. So the mux and
its two panels take `J_I2C1` and the bare panel takes `J_I2C2`.

`hardware-standards` only requires that a bare 0x3C device not share a trunk with 0x3C behind a
mux. Both arrangements satisfy that, so it does not pick a side — the overload coverage does.

## `StepperMotor`'s coil documentation is out of date

The constructor comment says coils are "GPIO or MCP23017", but `PinRef::writeDeferred()` handles
`Type::SR` (shift-register writes are already deferred, so a `'595` gauge gets an atomic
four-coil flip in one SPI frame). Board B drives a needle that way.

## Reflash variants, not extra hardware

Firmware-only differences are `#if 0` blocks in the sketches rather than duplicated stations:

| Variant | Where |
|---|---|
| `SwitchWithCover2Pos` (#293) | board A — reflash of the MCP 2-pos toggle |
| `Switch2Pos` | board A — reflash of the `J11` momentary (the GPIO backend) |
| `AnalogMultiPos` on a pot | board A — reflash of the `J11` pot; disable `instrPot` and `tacanMaj` first |
| `EncoderMode::Rel` on a plain `RotaryEncoder` | board A — reflash of the `J11` encoder; disable `brightKnob` first |
| `StepPattern::FULL_4STATE` | board B — reflash of the direct-GPIO needle |
| `HomeMode::SENSOR` | board B — the `'595` needle. **Also needs a home switch**, which the panel doesn't have |
| `AngleSensorInput` (#294) | board A — **not a rig station**; see below |

The three encoder push buttons are live stations: `ActionButton` on GPIO (`PA5`, taxi light) and on
the MCP23017 (`GPA3`, ARC-51 squelch), and `Switch2Pos` on the ShiftBus (`'165` chip 0 input C, the
ASN-41 latitude knob's push-to-set button).

`ActionButton` and `Switch2Pos` are **siblings** off `InputBase`, not a hierarchy — edge-triggered
`EVT_ACTION` versus absolute 0/1 from the level — so they cannot share a pin and the second one
has to be a reflash. (`SwitchWithCover2Pos` is the class that derives from `Switch2Pos`.)

`FULL_4STATE` is a plain designated initializer over `StepperConfig`, whose fields now default to
the X27 family (#359) — everything it does not name keeps its default. It is spelled out rather
than built from `makeX27Config()` because that helper fixes the pattern and takes no pattern
argument: the older form had to overwrite the field after the call, and a version that merely
passed the helper's other parameters compiled, looked right, and ran the **6-state** table while
reporting the enum proven.

`AngleSensorInput` is the odd one out: it is not a reflash of anything, it is a station this rig
does not carry. It stays in the source, disabled, because board A's ADS is where it would land if
it ever came back. Leave it off while the rig soaks — nothing is wired to ADS channel 1, so a live
instance reads a floating input and streams `DCSIN_GUNSIGHT_KNB` noise onto the bus for hours.

`SwitchWithCover2Pos` takes a single pin and fakes the cover in firmware, so it is electrically
the same input as `Switch2Pos`; no guarded switch is fitted. The A-4E-C uses that class **0×** —
its only cover guards a 3-position switch the mod does not gate, and that cover has its own
`DCSIN`. It is kept for DCS-BIOS parity, and the check pairs the two armament station selects
(same broadcast word 0x8500, masks 0x0020/0x0040) so the 200 ms ordering is visible both on
screen and as two bit changes in one word.

## Wiring

Both sketches set plain `INPUT` on GPIO and leave `GPPU=0` on the MCP23017 — **every input needs
an external 10 kΩ pull-up**. Analog legs want the 1 kΩ + 100 nF RC at the connector end. The
per-pin map is in the header comment of each `src/main.cpp`; the panel-level drawing and the full
station list live on #291.

`ShiftBus1` needs no setup code: declaring an SR-backed `PinRef` is the whole opt-in, and
`PanelGroup::setup()` begins the bus. **Board B begins it itself, first thing in `setup()`**:
`PanelGroup::setup()` homes each gauge while configuring it and starts the ShiftBus only afterwards,
so without this the `'595` needle would never move while homing. Drop the three lines once the
library starts the bus first.

**Both ShiftBus chains are two chips deep**, and both chips in each chain carry live bits. The
chain auto-sizes — `configureAsInput()` / `configureAsOutput()` call `noteInput(chip)` /
`noteOutput(chip)`, which grow the chain to cover the highest chip declared (`MAX_CHAIN` = 8 per
direction) — so a chip-1 `PinRef` is the entire opt-in.

| | chip 0 | chip 1 |
|---|---|---|
| `'165` | encoder and its push button | ON-OFF-ON |
| `'595` | X27 coils, 2 caution LEDs | 2 caution LEDs |

The caution ladder is split deliberately. All four lamps come from one broadcast word, so a single
`MASTER_TEST` press has to fan out across the cascade hop inside one transfer; a tidy
chip-per-function split would not test that. The coils stay together on chip 0 so a step is still
one atomic four-bit flip. The ON-OFF-ON goes on the far
`'165`, so a dead `QH->SER` hop shows up at once.

Note this is *not* the first exercise of the cascade: `Firmware/Tests/ShiftBus` already has
`bench_probe595` and `bench_probe165`, both two-chip walking-bit probes, and `frame_map` spans
chips 0 and 1. What is new here is the cascade carrying **live control classes under the soak**
rather than a standalone probe sketch.

Board A's momentary and its J11 LED are **one R16-503 illuminated pushbutton**
(`SW-PUSH-R16503-*`) — a single 16 mm hole, but still two independent stations, since the lamp is
driven from the sim rather than from the button contacts. Pressing it and watching its own lamp
light from the returning broadcast is the whole round trip in one part.
