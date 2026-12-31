// PanelGroup — STM32F103C8
//
// CAN sub-node. NODE_ID is set in platformio.ini build_flags, not here.
// A #define in main.cpp would be invisible to library translation units.
//
// Reads switches and analog inputs; sends CAN EVT {controlId, value} frames.
// Receives CAN CTRL_BCAST frames and drives outputs (LEDs, dimmers, steppers).
// controlId range determines routing at PanelBridge:
//   DCSIN_* (0x8001–0x86FF) → DCS-BIOS sendDcsBiosMessage()
//   CTRL_*  (0x0010–0x00FF) → HID frame → SimGateway → USB HID report

#include <OpenSkyhawk.h>

// ── Hardware ──────────────────────────────────────────────────────────────────
// Declare MCP23017 expanders and ADS1115 ADCs here.
// Address and I2C bus are passed to registerADC/registerExpander — not to the
// constructor. ADS1115 takes address via begin(addr, wire) (Adafruit v2 API).
// MCP23017 exp1(0x20, Wire);
// ADS1115   adc1;

// ── Wiring map ────────────────────────────────────────────────────────────────
// One PinRef per net label from the schematic. No magic numbers below this section.
// const PinRef PIN_<NET>(PB0);                       // direct STM32 GPIO
// const PinRef PIN_<NET>(exp1, PORT_A, 0);           // MCP23017 expander pin
// const PinRef PIN_<NET>(adc1, 0);                   // ADS1115 channel

// ── Outputs (DCS → hardware) ─────────────────────────────────────────────────
// #include <Outputs/LED/LED.h>
// OpenSkyhawk::LED <name>(A_4E_C_<ID>, A_4E_C_<ID>_AM, PIN_<NET>);
// OpenSkyhawk::LED <name>(A_4E_C_<ID>, A_4E_C_<ID>_AM, PIN_<NET>, /*reverse=*/true);

// ── Inputs → DCS-BIOS (DCSIN_* controlIds, 0x8001–0x86FF) ───────────────────
// OpenSkyhawk::Switch2Pos     <name>(DCSIN_<ID>, PIN_<NET>);
// OpenSkyhawk::Switch3Pos     <name>(DCSIN_<ID>, PIN_<NET_A>, PIN_<NET_B>);
// OpenSkyhawk::AnalogInput    <name>(DCSIN_<ID>, PIN_<NET>);
//
// Momentary button for a control that latches in the sim (DCS-BIOS defineToggleSwitch): one
// TOGGLE per press, nothing on release, 20 ms debounce. Not for definePushButton controls —
// use Switch2Pos for those (a TOGGLE would latch them on).
// OpenSkyhawk::ActionButton   <name>(DCSIN_<ID>, PIN_<NET>);
//
// N-position selector. `pins` is a pointer to a caller-owned array that must outlive the
// object, so declare it alongside the wiring map. PIN_NC marks a mechanical-only detent.
// const PinRef PINS_<NAME>[] = { PIN_<NET_0>, PIN_<NET_1>, PIN_<NET_2> };
// OpenSkyhawk::SwitchMultiPos <name>(DCSIN_<ID>, PINS_<NAME>, 3);
//
// One pin, resistor ladder — for selectors with more positions than spare GPIO.
// OpenSkyhawk::AnalogMultiPos <name>(DCSIN_<ID>, PIN_<NET>, <numPos>);
//
// Rel = sends a signed delta per detent; Dir = sends INC/DEC. Pick per what the DCS
// control expects — a variable value wants Rel, a fixed-step frequency knob wants Dir.
// OpenSkyhawk::RotaryEncoder  <name>(DCSIN_<ID>, PIN_<NET_A>, PIN_<NET_B>,
//                                    OpenSkyhawk::EncoderStepsPerDetent::Four,
//                                    OpenSkyhawk::EncoderMode::Rel, /*step=*/1600);

// ── Inputs → HID (CTRL_* controlIds, 0x0010–0x00FF) ─────────────────────────
// OpenSkyhawk::Switch2Pos  <name>(CTRL_<ID>, PIN_<NET>);   // routes to HID button
// OpenSkyhawk::AnalogInput <name>(CTRL_<ID>, PIN_<NET>);   // routes to HID axis
//
// AnalogInput's defaults are ported from DCS-BIOS PotentiometerEWMA: an 8 ms read throttle
// (125 Hz/axis) and a hysteresis picked from the controlId — 1024 counts for a DCSIN_* pot
// (sized for the bandwidth-constrained serial link), 128 for a CTRL_* axis. The HID path has
// far more headroom, and a flight control wants finer steps and a faster read than that:
//
//   OpenSkyhawk::AnalogInput <name>(CTRL_<ID>, PIN_<NET>,
//                                   { .hysteresis = 32, .ewmaShift = 4, .pollMs = 2 });
//
// That is the measured stick config (assembled PanelGroup Rev 1): both axes emitted zero
// times in 100 consecutive seconds at rest. 2 ms = 500 Hz/axis, which is exactly SimGateway's
// USB HID report interval — a faster axis is discarded at the USB boundary, so there is no
// point going below it. The gain is LATENCY (~6 ms less per movement), not throughput: real
// flying is 40-200 Hz per axis, already under the stock 125 Hz.
//
// Two preconditions, both of which bind:
//   * A 1k + 100nF RC at the MCU end of the analog input. Without it that channel's raw noise
//     doubles (48 -> 96), well over a hysteresis of 32, and the axis chatters at rest. The
//     PanelGroup base board doesn't fit it — its PA0–PA5 go straight from J_BREAKOUT to the
//     MCU — so fit it yourself at the board's end of the wire, as close to J_BREAKOUT as you can.
//   * setDebug(false) — see the note below. With debug on the chain caps near 285 Hz.
//
// pollMs and ewmaShift are coupled: the filter time constant is 2^ewmaShift x pollMs. The
// defaults give 64 ms; the stick config above gives 32 ms. ewmaShift 4 at the default 8 ms
// poll would give 128 ms, which is unusable. Change one, check the other.
//
// For a DCS-BIOS-routed pot (DCSIN_*) leave pollMs at the default. Its reports are limited to one
// every 20 ms (reportMs), because they cross PanelBridge as ASCII on the shared 250000-baud host
// link (~1450 lines/s for the whole cockpit), so reading it faster only shortens the filter.
//
// Not fitting the RC? hysteresis 64 is the safe HID value — it halves the motion step size
// and still calibrates cleanly (measured on the bench rig; 8 does not, at any rate — rest
// noise crosses the threshold constantly and the calibration hold never completes). Raise it
// instead — 1024 — for a control whose dispatch rate should stay calm.
//
// Hysteresis is a *change* threshold on the smoothed value, so a still axis emits nothing at
// all. Silence is the resting state, not a fault.

void setup() {
    // DiagSerial log off by default (#389). Turn it on for the bench only: every input's emit()
    // then blocks on a ~20-char USART1 write at 115200, which costs ~1.8 ms per emission and caps
    // the whole node's dispatch rate around 285 Hz regardless of anything else.
    // STM32Board::setDebug(true);
    // Wire.begin();              // uncomment if using MCP23017 or ADS1115
    // PanelGroup::registerExpander(exp1, <INTA_pin>, <INTB_pin>);  // interrupt-driven
    // PanelGroup::registerExpander(exp1);                           // polling fallback
    // PanelGroup::registerADC(adc1, 0x48, Wire);
    PanelGroup::setup();
}

void loop() {
    PanelGroup::loop();
}
