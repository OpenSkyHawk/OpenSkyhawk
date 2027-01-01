# 28BYJ-48 bench test

Step-by-step for [issue #436](https://github.com/OpenSkyHawk/OpenSkyhawk/issues/436), which also lists the pass criteria. Allow one evening. Record every `RESULT` line and reading in the issue.

## Safety first

- **Read the motor's label and measure its coils before connecting power.** The 5 V and 12 V motors look the same. About 50 Ω from the red wire to any other wire means a 5 V motor: stop.
- The A3144's output goes to **3.3 V through 10 kΩ, never to 12 V**. The STM32 pin can't take 12 V.
- Set the 12 V supply's current limit to 0.5 A if it has one.
- Turn the power off before moving a wire. Don't turn the motor's shaft by hand.
- Stay with it while the coils are held on.

## What you need

- The printed test stand: two motors side by side, each with its own dial, magnet, A3144 and ULN2003 board.
  From the front, the left dial is GEARED and the right one is DIRECT
- A spare STM32F103 board and an ST-Link, a USB serial adapter (3.3 V), a breadboard, a 10 kΩ resistor
- A 12 V supply, and a multimeter with a mA range
- For test 2 only: a 74HC595 in a DIP package, a 100 nF capacitor and a second 10 kΩ resistor
- A thermometer that can read the motor's case

**Flashing overwrites the board's bootloader.** Use a spare board. If it already runs our
bootloader, its flash protection has to be lifted first. `docs/firmware/bootloader.md` has that command
and how to put the bootloader back.

## Wiring

The sketch runs **one motor at a time**. Wire up the DIRECT side first and leave the other board without
power. To change sides, turn the power off and move the wires to the other side's board and sensor.

All grounds join: 12 V supply, STM32 board, driver board, sensor, serial adapter.

| From | To |
|---|---|
| +12 V, through the multimeter (mA) | Driver board **+** |
| Driver board **−** | Ground |
| PA0, PA1, PA4, PA5 | Driver board IN1, IN2, IN3, IN4 |
| Motor plug | Driver board socket. The jumper by the 5–12 V pins stays on |
| Sensor pin 1 (marked face toward you, left) | +12 V, before the multimeter |
| Sensor pin 2 | Ground |
| Sensor pin 3 | PB1, and 10 kΩ from PB1 to 3.3 V |
| PA9 / PA10 | Serial adapter RX / TX, 115200 baud |

The driver board's LEDs take a few mA each. `coil 1` with the motor unplugged shows how much: subtract it.

**Before connecting PB1**, measure sensor pin 3 with the resistor fitted: about 3.3 V without a magnet, near 0 V with one. Anything above 3.4 V is a wiring fault.

## Run it

Claude uploads the firmware. The motor stops and its coils go off when you press any key.

```bash
pio run -d Firmware/Tests/StepperMotor -e bench_28byj_gpio -t upload
```

| Test in #436 | Do this | Look for |
|---|---|---|
| 1 | Measure the coils, power off | Red to each other wire: well above 50 Ω |
| Sensor | `sense`, and move a magnet past the sensor | `magnet` and `clear` |
| 3 | `coil 1`, `coil 2`, `coil 3`, `coil 4`, then `hold` | Read the mA for one coil and for two |
| 4 | `hold 600` | Case temperature every 2 minutes. Press a key at 55 °C |
| 5, direct | `direct`, `turns 5` | Within 1 of 2037.9 |
| 6, direct | `zone`, `home 10` | Zone width, and a spread below 4 |
| 8, motor alone | `rate 200 700 25`, then `half`, `rate 400 1400 50` | Highest clean rate for each. If every rate says `ok`, try higher |
| 5–8, geared | Move the wires to the GEARED side, then `full`, `geared`, and repeat `turns 5`, `zone`, `home 10` and both `rate` lines | Steps per turn within 1 of 1018.9 |
| 7 | `spin 0.25 200`, read the dial, `spin 0.1 200`, `spin -0.1 200`, read it again | The difference is the gear play |

Repeat the best rate three times before you write it down, with the motor warm.

**How lost steps show up:** a motor that can't keep up falls back 4 full steps at a time, so `rate` allows 3. It also counts how often the magnet passes, so losing a whole turn can't hide.

### Test 2: coils at power-up

This needs the 74HC595 between the STM32 board and the driver board. Power off, then:

| 74HC595 pin | To |
|---|---|
| 16 (VCC) and 10 (/SRCLR) | 3.3 V, with 100 nF from pin 16 to ground |
| 8 (GND) | Ground |
| 14 (SER), 11 (SRCLK), 12 (RCLK) | PB5, PB3, PB9 |
| 13 (/OE) | See below |
| 15, 1, 2, 3 (QA to QD) | Driver board IN1 to IN4 |

```bash
pio run -d Firmware/Tests/StepperMotor -e bench_28byj_sr -t upload
```

The sketch leaves the outputs alone for the first 5 seconds, so what you see then is what the chip does by itself.

1. **`/OE` to ground:** turn both supplies off and on together, 10 times. Note each time an LED lights or the motor twitches.
2. **`/OE` to PB0, with 10 kΩ to 3.3 V:** 10 more times. Nothing may light or move until the sketch says `Outputs driven`, or after it.

Leave the power off for 10 seconds each time, or the chip may remember its last state.

### Test 9: the real driver

Back to the first wiring, on the DIRECT side.

```bash
pio run -d Firmware/Tests/StepperMotor -e bench_28byj_recal -t upload
```

It homes, makes three turns each way, rests on the magnet and then corrects a planted error. Each `READ THE DIAL` must show the same mark as the first one, within one mark (5°). An error it
failed to correct would show as about four marks. All printed lines must say `PASS`.

## Afterwards

The measured speed, homing rate and release time replace the marked block of guesses in `StepperMotor.h` (`k28byj…`). Set the speed below the highest clean rate.
