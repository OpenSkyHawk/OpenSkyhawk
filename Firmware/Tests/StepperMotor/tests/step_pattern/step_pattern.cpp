// StepperMotor — step pattern (tier 1: deterministic)
//
// Every sequence advances the position identically (the pattern only changes which coils
// energise). Exercises each state-count modulo to the same target, and checks the half-step
// sequence coil by coil: it must contain the full-step one, in the same direction, or a motor
// would need different wiring for each (#228).

#include <Arduino.h>
#include <STM32Board.h>
#include <Drivers/StepperMotor/StepperMotor.h>

using namespace OpenSkyhawk;

static StepperConfig cfg(StepPattern pattern) {
    StepperConfig c = {
        /* stepsPerRev       */ 720,
        /* pattern           */ pattern,
        /* accel             */ kSwitecDefaultAccel,
        /* accelN            */ kSwitecDefaultAccelN,
        /* home              */ HomeMode::STALL,
        /* homeSeekClockwise */ false,
        /* sensor            */ { false, 0, 0 },
        /* homePosition      */ 0,
        /* parkPosition      */ 0,
        /* minPos            */ 0,
        /* maxPos            */ 720,
        /* wrap              */ false,
        /* deadband          */ 0,
        /* autoRecal         */ false,
        /* recalDebounceMs   */ 0,
        /* rangeSteps        */ 0,   // 0 = stepsPerRev, as before the #295 default (945)
    };
    return c;
}

static const StepperConfig CFG_6 = cfg(StepPattern::SWITEC_6STATE);
static const StepperConfig CFG_4 = cfg(StepPattern::FULL_4STATE);
static const StepperConfig CFG_8 = cfg(StepPattern::UNIPOLAR_HALFSTEP);

StepperMotor g6(PinRef(), PinRef(), PinRef(), PinRef(), CFG_6);
StepperMotor g4(PinRef(), PinRef(), PinRef(), PinRef(), CFG_4);
StepperMotor g8(PinRef(), PinRef(), PinRef(), PinRef(), CFG_8);

static void runToStop(StepperMotor& m) {
    for (uint32_t i = 0; i < 5000 && !m.debugStopped(); i++) m.debugAdvance();
}

void setup() {
    STM32Board::setDebug(true);
    STM32Board::begin();
    STM32Board::diagSerial().println("=== StepperMotor step_pattern ===");

    bool pass = true;
    auto check = [&](const char* label, bool ok) {
        if (!ok) pass = false;
        STM32Board::diagSerial().print(label);
        STM32Board::diagSerial().println(ok ? ": PASS" : ": FAIL");
    };

    g6.configure();
    g4.configure();

    g6.moveTo(100); runToStop(g6);
    check("6-state reaches target (100)", g6.position() == 100 && g6.debugStopped());

    g4.moveTo(100); runToStop(g4);
    check("4-state reaches target (100)", g4.position() == 100 && g4.debugStopped());

    // Coil bits: c1 = bit 0. A ULN2803 board passes IN1, IN3, IN2, IN4 as c1..c4, so the motor
    // sees IN1+IN2, IN2, IN2+IN3, IN3, IN3+IN4, IN4, IN4+IN1, IN1.
    static const uint8_t HALF[8] = { 0x5, 0x4, 0x6, 0x2, 0xA, 0x8, 0x9, 0x1 };
    static const uint8_t FULL[4] = { 0x5, 0x6, 0xA, 0x9 };
    g8.configure();
    bool halfOk = (g8.debugCoils() == HALF[0]);
    g8.moveTo(100);
    for (uint8_t i = 1; i <= 16; i++) { g8.debugAdvance(); halfOk &= (g8.debugCoils() == HALF[i % 8]); }
    check("8-state half-step coil order", halfOk);
    runToStop(g8);
    check("8-state reaches target (100)", g8.position() == 100 && g8.debugStopped());

    StepperMotor f(PinRef(), PinRef(), PinRef(), PinRef(), CFG_4);
    f.configure();
    f.moveTo(100);
    bool fullOk = true;
    for (uint8_t i = 1; i <= 8; i++) { f.debugAdvance(); fullOk &= (f.debugCoils() == FULL[i % 4]); }
    check("full step = every second half step", fullOk && HALF[0] == FULL[0] && HALF[2] == FULL[1]
                                                 && HALF[4] == FULL[2] && HALF[6] == FULL[3]);

    STM32Board::diagSerial().println(pass ? "=== ALL PASS ===" : "=== FAIL ===");
}

void loop() {}
