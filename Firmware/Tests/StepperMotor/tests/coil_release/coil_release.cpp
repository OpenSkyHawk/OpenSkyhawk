// StepperMotor — coils off at rest (tier 1: deterministic, #228)
//
// releaseAfterMs switches the coils off once the motor has rested that long. They are then also off
// before homing and after a failed home. 0, the default, never releases: an X27 pointer drops
// without current.

#include <Arduino.h>
#include <STM32Board.h>
#include <Drivers/StepperMotor/StepperMotor.h>

using namespace OpenSkyhawk;

static constexpr uint32_t RELEASE_MS = 30;

static StepperConfig cfg(uint32_t releaseMs) {
    StepperConfig c;
    c.home           = HomeMode::SENSOR;
    c.sensor         = { true, 0, 1300 };
    c.homeStepUs     = 20;
    c.releaseAfterMs = releaseMs;
    return c;
}
static const StepperConfig RELEASE = cfg(RELEASE_MS);
static const StepperConfig HOLD    = cfg(0);

static void pump(StepperMotor& m, uint32_t ms) {
    const uint32_t t0 = millis();
    while ((uint32_t)(millis() - t0) < ms) m.update();
}
static void runToStop(StepperMotor& m) {
    for (uint32_t i = 0; i < 5000 && !m.debugStopped(); i++) m.debugAdvance();
}

void setup() {
    STM32Board::setDebug(true);
    STM32Board::begin();
    STM32Board::diagSerial().println("=== StepperMotor coil_release ===");

    bool pass = true;
    auto check = [&](const char* label, bool ok) {
        if (!ok) pass = false;
        STM32Board::diagSerial().print(label);
        STM32Board::diagSerial().println(ok ? ": PASS" : ": FAIL");
    };

    StepperMotor m(PinRef(), PinRef(), PinRef(), PinRef(), RELEASE);
    m.debugSetSensorZone(500, 560, 1080);
    m.configure();
    check("off before homing", m.debugCoils() == 0);
    m.home();
    check("homed, and on right after", m.homed() && m.debugCoils() != 0);
    pump(m, RELEASE_MS / 2);
    check("still on before the time is up", m.debugCoils() != 0);
    pump(m, RELEASE_MS);
    check("off once it has rested", m.debugCoils() == 0);

    // The next move first energises the state it stopped on, and only then steps.
    const int32_t shaft = m.debugShaft();
    m.moveTo(200);
    m.update();
    check("on again before the first step", m.debugCoils() != 0 && m.debugShaft() == shaft);
    runToStop(m);
    check("reaches the target", m.position() == 200);
    m.update();
    check("does not switch off straight away", m.debugCoils() != 0);

    StepperMotor bad(PinRef(), PinRef(), PinRef(), PinRef(), RELEASE);
    bad.debugSetSensorOverride(1);          // active-LOW + HIGH = the sensor never asserts
    bad.configure();
    bad.home();
    check("off after a failed home", !bad.homed() && bad.debugCoils() == 0);
    const int32_t badShaft = bad.debugShaft();
    bad.moveTo(200);                        // a gauge value arrives anyway
    pump(bad, RELEASE_MS);
    check("and stays off when told to move", bad.debugCoils() == 0 && bad.debugShaft() == badShaft);

    StepperMotor x(PinRef(), PinRef(), PinRef(), PinRef(), HOLD);
    x.debugSetSensorZone(500, 560, 1080);
    x.configure();
    check("default: on from configure()", x.debugCoils() != 0);
    x.home();
    pump(x, RELEASE_MS * 3);
    check("default: never switches off", x.debugCoils() != 0);

    STM32Board::diagSerial().println(pass ? "=== ALL PASS ===" : "=== FAIL ===");
}

void loop() {}
