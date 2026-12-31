// SoakRig — board B (STM32F103C8 on a PanelGroup base Rev 0.2.0, NODE_ID=2)
// PLACEHOLDER — pin and bit assignments, DCS bindings and all stepper/sensor calibration numbers
// below are provisional and expected to move once the panel is physically wired. What must NOT
// drift is the class-to-backend pairing: that is the coverage contract #291's gate checks.
//
// The second of the two permanent nodes behind the #291 soak test panel: 13 of the 27 stations.
// Board B REQUIRES a 0.2.0 base — J_SR does not exist on 0.1.0, and everything ShiftBus lives
// here. The rest of the rig's classes are on board A.
//
// Three X27.168 needles, one per PinRef backend, each answering a different question:
//   * MCP23017  — the only stepper configuration that SHIPS today (APN-153's DRIFT needle, chosen
//                 because that needle is slow: hardware-standards puts slow needles ≈163 °/s on
//                 I²C-class). This is the one to put under the soak.
//   * '595      — the FAST path: 1,137 steps/s measured in #197 gate 2, and what the standard
//                 names for gauges above ≈150 °/s. No board drives coils from a shift register
//                 yet, so this is where that gets proven before a board commits copper.
//   * direct GPIO — no shipping consumer at all (the only other DRV8833 board, Armament_MCU, is
//                 deprecated). Kept as a diagnostic baseline that isolates StepperMotor from an
//                 expander fault, and because this board's J11 is otherwise idle. First station
//                 to cut if those pins are ever needed.
//
// Wiring assumptions, from #291's construction notes:
//   * EXTERNAL 10 kΩ pull-ups on every used input; unused '165 inputs tie to 3.3 V.
//   * 33 Ω series on SCK / LOAD / LATCH is on the 0.2.0 base; the panel adds none.
//   * '595 LEDs ≤ 4 mA direct with series R.
//   * DRV8833 VM = 5 V (absolute max 10.8 V — never the 12 V rail). Fit the module's EEP→VCC
//     jumper: the generic board's silk is backwards and nSLEEP floats otherwise.
//   * J11 position 11 is PC14 on 0.2.0 — an OSC32 pin with ~3 mA of drive. No outputs there; the
//     coils below use PA0–PA3 instead.
//
//   J11 (4 GPIO)            PA0–PA3 = X27 coils (direct-GPIO needle)
//   J_BL1                   PA6 = PWM_BL1 → Q2 → 12 V LED string  (sync pair with board A)
//   J_I2C1  (PB6/PB7)       MCP23017 @0x20 (X27 coils on port B) + TCA9548A @0x70
//                           + 0.91" SSD1306 (ch 0) + 1.3" SH1106 (ch 1), both @0x3C behind the mux
//   J_I2C2  (PB10/PB11)     1× SSD1306 @0x3C direct — bare 0x3C may not share the mux's trunk
//   J_SR    (PB3/4/5/8/9)   '165 chip 0: encoder and its push button
//                           '165 chip 1: ON-OFF-ON
//                           '595 chip 0: X27 coils + 2 caution LEDs
//                           '595 chip 1: 2 caution LEDs
//
// Declaring an SR-backed PinRef is normally the whole ShiftBus opt-in, and
// PanelGroup::setup() begin()s the bus. '165 inputs and '595 outputs are indexed separately, so
// chip 0 bit 0 as an input (encoder A) and chip 0 bit 0 as an output (an LED) are different pins.
//
// BOTH chains are TWO chips deep. The chain auto-sizes: configureAsInput()/configureAsOutput()
// call noteInput(chip)/noteOutput(chip), which grow _nIn/_nOut to cover the highest chip declared
// (MAX_CHAIN = 8 per direction). Declaring a chip-1 PinRef is the entire opt-in — there is no
// chain length to configure.
//
// Both chips in each chain carry live bits on purpose, so a dead cascade hop cannot pass as
// healthy: a QH'->DS ('595) or QH->SER ('165) fault that silently drops the far chip would show
// up as two dark lamps and a dead toggle, not as a rig that merely looks quiet.

#include <Wire.h>
#include <MCP23017.h>
#include <OpenSkyhawk.h>
#include "../../SoakStats.h"          // the soak's 10-second counter line
#include <DrumDisplay.h>            // separate opt-in library (not in the OpenSkyhawk umbrella)
#include <Helpers/I2cMux/I2cMux.h>
#include <Helpers/ShiftBus/ShiftBus.h>

using namespace OpenSkyhawk;

// J_I2C2. The STM32 core does not predefine Wire1 for this variant, so the sketch declares it —
// which is also the symbol U8g2's _2ND_HW_I2C constructors bind to.
TwoWire Wire1(PB11, PB10);   // SDA=PB11, SCL=PB10

MCP23017 exp1(0x20, Wire);

// ── Needle 1 — direct GPIO (diagnostic baseline) ──────────────────────────────
// Canopy position is a full 16-bit value that sweeps while the canopy travels: easy to drive
// parked, and a genuine continuous-value check. STALL homing — no sensor on this one.
static const StepperConfig CANOPY_MOTOR =
    makeX27Config(/*home*/0, /*park*/0, /*minPos*/0, /*maxPos*/300);
StepperMotor canopyMotor(PinRef(PA0), PinRef(PA1), PinRef(PA2), PinRef(PA3), CANOPY_MOTOR);
static const GaugeCal CANOPY_CAL = { 0, 300, /*reverse=*/false, nullptr, nullptr, 0 };
NeedleGauge  canopyNeedle(A_4E_C_CANOPY_POS, A_4E_C_CANOPY_POS_AM, canopyMotor, CANOPY_CAL);

#if 0
// StepPattern::FULL_4STATE — a REFLASH of the needle above, not extra hardware.
// #295 freezes the API at 1.0.0, and this enum member would otherwise ship unexercised. Driving
// an X27 with the 4-state table proves the TABLE and the SEQUENCER, NOT the geared-motor profile
// it is meant for — say so in the result. Swap CANOPY_MOTOR for this config to run it.
//
// StepperConfig carries the X27 family defaults per field (#359), so this is a plain designated
// initializer — every field not named keeps its default. Before that, makeX27Config() hardcoded
// StepPattern::SWITEC_6STATE with no pattern parameter, so this block had to overwrite the field
// after the call; a version that merely passed the helper's other arguments would have compiled,
// looked right, and run the 6-state table while reporting FULL_4STATE proven.
//
// stepsPerRev stays at the X27 default, which under a 4-state table no longer describes this
// motor, so the needle's travel will be wrong. That is expected and is not what this build
// measures.
static const StepperConfig CANOPY_MOTOR_4STATE = {
    .pattern = StepPattern::FULL_4STATE,
    .maxPos  = 300,
};
#endif

// ── Needle 2 — MCP23017 port B (the configuration that ships) ─────────────────
// Four coil pins on ONE port so each step is a single batched writePort() with an atomic coil
// flip — ~490 steps/s at 400 kHz, bus-limited. Moved here from #137.
static const StepperConfig HOOK_MOTOR =
    makeX27Config(/*home*/0, /*park*/0, /*minPos*/0, /*maxPos*/300);
StepperMotor hookMotor(PinRef(exp1, 1, 0), PinRef(exp1, 1, 1),
                       PinRef(exp1, 1, 2), PinRef(exp1, 1, 3), HOOK_MOTOR);
static const GaugeCal HOOK_CAL = { 0, 300, /*reverse=*/false, nullptr, nullptr, 0 };
NeedleGauge  hookNeedle(A_4E_C_EXT_HOOK, A_4E_C_EXT_HOOK_AM, hookMotor, HOOK_CAL);

// ── Needle 3 — '595 ShiftBus ──────────────────────────────────────────────────
// The fast path. STALL homing: the panel has no home switch. setup() starts the ShiftBus early
// so that this motor's homing steps reach the coils; see the note there.
static const StepperConfig FLAPS_MOTOR =
    makeX27Config(/*home*/0, /*park*/0, /*minPos*/0, /*maxPos*/300);
StepperMotor flapsMotor(PinRef(ShiftBus1, 0, 4), PinRef(ShiftBus1, 0, 5),
                        PinRef(ShiftBus1, 0, 6), PinRef(ShiftBus1, 0, 7), FLAPS_MOTOR);

#if 0
// ── HomeMode::SENSOR — reflash of the needle above, and it NEEDS A SWITCH FITTED ──
// Disable FLAPS_MOTOR and flapsMotor first. '165 chip 0 input E (bit 4) is tied to 3.3 V on the
// panel: free it, then add a switch to ground and a 10 kΩ pull-up. Without this build,
// HomeMode::SENSOR is not exercised on this rig.
static const StepperConfig FLAPS_MOTOR =
    makeX27Config(/*home*/0, /*park*/0, /*minPos*/0, /*maxPos*/300, HomeMode::SENSOR);
StepperMotor flapsMotor(PinRef(ShiftBus1, 0, 4), PinRef(ShiftBus1, 0, 5),
                        PinRef(ShiftBus1, 0, 6), PinRef(ShiftBus1, 0, 7), FLAPS_MOTOR,
                        /*homeSense=*/PinRef(ShiftBus1, 0, 4));   // '165 bit 4 — separate chain
#endif

static const GaugeCal FLAPS_CAL = { 0, 300, /*reverse=*/false, nullptr, nullptr, 0 };
NeedleGauge  flapsNeedle(A_4E_C_D_FLAPS_IND, A_4E_C_D_FLAPS_IND_AM, flapsMotor, FLAPS_CAL);

// ── J_SR '165 — inputs ────────────────────────────────────────────────────────
// Encoder on the ISR-sampled path (SHIFTBUS_ISR_HZ): loop-polling captured only ~34 % of
// fast-spin detents under a 25 ms stall, the 1 kHz ISR captured 100 %.
// RotaryAcceleratedEncoder in Rel mode is #287's acceptance station: a fast spin must send
// fastStep, and a reverse blip mid-spin must be swallowed by the momentum filter.
// step 1600 (½ the JSON suggested_step) = 1 digit per detent on the DEST_LAT readout.
RotaryAcceleratedEncoder destLat(DCSIN_DEST_LAT_KNB, PinRef(ShiftBus1, 0, 0),
                                 PinRef(ShiftBus1, 0, 1), EncoderStepsPerDetent::Four,
                                 /*step=*/1600, /*fastStep=*/6400);

// The encoder's push button → the same knob's push-to-set button. It is momentary in the
// cockpit, so Switch2Pos (level) fits: hold it, turn the knob, let go.
Switch2Pos destLatPush(DCSIN_DEST_LAT_BTN, PinRef(ShiftBus1, 0, 2));

// ON-OFF-ON → navigation lights. LIGHT_EXT_NAV's 2-bit mask (0x00c0) is a genuine 3-state
// switch, so this is a real class fit rather than a position left unused. Confirm in F2.
//
// On '165 CHIP 1 — the far side of the cascade hop, so a cascade fault shows as a dead toggle.
Switch3Pos navLights(DCSIN_LIGHT_EXT_NAV, PinRef(ShiftBus1, 1, 0), PinRef(ShiftBus1, 1, 1));

// ── J_SR '595 — outputs ───────────────────────────────────────────────────────
// The caution ladder is ONE word at 0x845c with a mask per lamp, so board A's master-test press
// lights all four of these together with its own GPIO and MCP LEDs — multi-mask fan-out from a
// single broadcast, which nothing else on the rig does.
//
// Split ACROSS the cascade — two lamps per chip. The coils stay together on chip 0 so a step is
// still one atomic four-bit flip. Splitting the LADDER is the point: all four lamps come from the
// same broadcast word, so one MASTER_TEST press has to fan out to bits on both chips within a
// single transfer. A clean chip-per-function split would not test that.
LED srUtilHyd (A_4E_C_D_UTILHYD_CAUTION,  A_4E_C_D_UTILHYD_CAUTION_AM,  PinRef(ShiftBus1, 0, 0));
LED srContHyd (A_4E_C_D_CONTHYD_CAUTION,  A_4E_C_D_CONTHYD_CAUTION_AM,  PinRef(ShiftBus1, 0, 1));
LED srFuelBst (A_4E_C_D_FUELBOOST_CAUTION,A_4E_C_D_FUELBOOST_CAUTION_AM,PinRef(ShiftBus1, 1, 0));
LED srRadarWarn(A_4E_C_D_RADAR_WARN,      A_4E_C_D_RADAR_WARN_AM,       PinRef(ShiftBus1, 1, 1));

// ── J_BL1 — PWM backlight zone (sync pair with board A) ───────────────────────
// Bound to the SAME value board A's pot drives. Both nodes receive that broadcast independently
// and must light to the same brightness; divergence between them is a decode or timing fault that
// no single-node station can show. The direct OLED below displays the same value as a number, so
// the expected duty is readable next to the two actual brightnesses.
Dimmer instrZone(A_4E_C_LIGHT_INT_INSTR, PinRef(PA6));

// ── Drum readouts ─────────────────────────────────────────────────────────────
// Whole-word 0xFFFF sources: one source feeding all five digit columns from place 0.
static const DrumSource CANOPY_SRC[] = {
    { A_4E_C_CANOPY_POS, A_4E_C_CANOPY_POS_AM, 5, 0 },
};
static const DrumReadout CANOPY_READOUT = {
    .sources = CANOPY_SRC, .nSources = 1, .nDigits = 5,
    .digitWidthMm = 4.5f, .digitHeightMm = 8.0f, .interDigitGapMm = 1.0f,
};

static const DrumSource HOOK_SRC[] = {
    { A_4E_C_EXT_HOOK, A_4E_C_EXT_HOOK_AM, 5, 0 },
};
static const DrumReadout HOOK_READOUT = {
    .sources = HOOK_SRC, .nSources = 1, .nDigits = 5,
    .digitWidthMm = 4.5f, .digitHeightMm = 8.0f, .interDigitGapMm = 1.0f,
};

static const DrumSource INSTR_SRC[] = {
    { A_4E_C_LIGHT_INT_INSTR, A_4E_C_LIGHT_INT_INSTR_AM, 5, 0 },
};
static const DrumReadout INSTR_READOUT = {
    .sources = INSTR_SRC, .nSources = 1, .nDigits = 5,
    .digitWidthMm = 4.5f, .digitHeightMm = 8.0f, .interDigitGapMm = 1.0f,
};

// Two panels behind the TCA9548A on I2C1 (Wire). They differ on purpose: channel 0 is a 0.91"
// 128×32 SSD1306, channel 1 a 1.3" 128×64 SH1106. The larger one flushes twice the pixels per
// frame on the trunk the MCP needle shares. If its picture sits ~2 px off with noise along one
// edge, that module is an SSD1306: use U8G2_SSD1306_128X64_NONAME_F_HW_I2C instead.
U8G2_SSD1306_128X32_UNIVISION_F_HW_I2C oledCanopy(U8G2_R0, U8X8_PIN_NONE);
U8G2_SH1106_128X64_NONAME_F_HW_I2C     oledHook  (U8G2_R0, U8X8_PIN_NONE);
I2cMux drumMux(0x70, Wire);

DrumDisplay canopyDrum(oledCanopy, CANOPY_READOUT, drumMux, /*channel*/ 0, DrumFont::LARGE);
DrumDisplay hookDrum  (oledHook,   HOOK_READOUT,   drumMux, /*channel*/ 1, DrumFont::LARGE);

// … and one on a BARE bus — the DrumDisplay path with no I2cMux in front of it.
//
// It sits on I2C2, the trunk WITHOUT the mux: hardware-standards forbids a bare 0x3C device on a
// trunk that also carries 0x3C behind a mux, because it is shadowed whenever a channel is open.
// The bus is passed to the ctor so the reachability probe talks to I2C2 too — the U8G2 object
// carries its own bus, and without a matching handle the probe would test I2C1 and the health
// breaker would fault a working panel.
U8G2_SSD1306_128X32_UNIVISION_F_2ND_HW_I2C oledInstr(U8G2_R0, U8X8_PIN_NONE);
DrumDisplay instrDrum(oledInstr, INSTR_READOUT, Wire1, DrumFont::LARGE);

void setup() {
    // Start the ShiftBus before PanelGroup::setup(). That function homes each gauge as it
    // configures it, and only starts the bus afterwards, so the '595 needle's homing steps would
    // go nowhere and wherever it sat would become zero. Both chains are 2 chips long.
    // Keep this ahead of setDebug(true): begin() logs when debug is on, and DiagSerial isn't up yet.
    ShiftBus1.noteInput(1);
    ShiftBus1.noteOutput(1);
    ShiftBus1.begin();

    STM32Board::setDebug(true);

    // I2C1 = PB6/PB7 on the PanelGroup base — the STM32 default, no remap. (E2E_DCS_Test remaps
    // I2C1 to PB8/PB9 for a bare Blue Pill; on a base board those two pins are the ShiftBus
    // SR_LOAD / SR_LATCH, which this node uses.)
    Wire.begin();
    Wire1.begin();

    // Each OLED must begin() on its own mux channel BEFORE PanelGroup::setup() calls configure()
    // on every output.
    drumMux.select(0);
    oledCanopy.setI2CAddress(0x3C << 1);
    oledCanopy.begin();
    drumMux.select(1);
    oledHook.setI2CAddress(0x3C << 1);
    oledHook.begin();

    // The bare-bus panel on I2C2 has no channel to select.
    oledInstr.setI2CAddress(0x3C << 1);
    oledInstr.begin();

    PanelGroup::registerExpander(exp1, PB12, PB13);  // INT_A → PB12, INT_B → PB13 (J_I2C1)

    PanelGroup::setup();   // boots the board + CAN, begin()s ShiftBus1, configure()s every control
    SoakStats::begin();    // event logging off for the soak; see SoakStats.h
}

void loop() {
    SoakStats::loop();     // PanelGroup::loop(), timed: polls inputs, dispatches CTRL_BCAST, drives update() on the drums
}
