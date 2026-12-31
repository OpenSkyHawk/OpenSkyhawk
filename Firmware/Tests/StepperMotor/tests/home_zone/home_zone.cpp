// StepperMotor — sensor homing with a wide magnet zone (tier 1: deterministic, #228)
//
// A magnet asserts the sensor over many steps, not one. Home must be the same edge of that zone
// wherever the motor starts, including on the magnet. The old fixed 40-step back-off could stop
// inside a wide zone and call that spot home.
//
// Rig: this STM32 alone. The sensor is simulated from the steps really taken (debugSetSensorZone).

#include <Arduino.h>
#include <STM32Board.h>
#include <Drivers/StepperMotor/StepperMotor.h>

using namespace OpenSkyhawk;

static constexpr int32_t REV  = 1080;
static constexpr int32_t FROM = 300;    // zone 300..419: 120 steps wide, 3x the back-off margin
static constexpr int32_t TO   = 420;

static StepperConfig cfg(bool clockwise) {
    StepperConfig c;
    c.home              = HomeMode::SENSOR;
    c.homeSeekClockwise = clockwise;
    c.sensor            = { true, 0, 1300 };
    c.wrap              = true;
    c.homeStepUs        = 20;           // nothing turns, so homing need not be slow
    return c;
}
static const StepperConfig UP   = cfg(true);
static const StepperConfig DOWN = cfg(false);

// Home from `start`; true when the shaft ends exactly on `edge`.
static bool homesAt(const StepperConfig& c, int32_t start, int32_t edge) {
    StepperMotor m(PinRef(), PinRef(), PinRef(), PinRef(), c);
    m.debugSetSensorZone(FROM, TO, REV);
    m.debugSetShaft(start);
    m.configure();
    m.home();
    const int32_t at = ((m.debugShaft() % REV) + REV) % REV;
    return m.homed() && at == edge && m.position() == 0;
}

void setup() {
    STM32Board::setDebug(true);
    STM32Board::begin();
    STM32Board::diagSerial().println("=== StepperMotor home_zone ===");

    bool pass = true;
    auto check = [&](const char* label, bool ok) {
        if (!ok) pass = false;
        STM32Board::diagSerial().print(label);
        STM32Board::diagSerial().println(ok ? ": PASS" : ": FAIL");
    };

    // Before the zone, on its first step, in the middle, on its last step, just past it.
    static const int32_t STARTS[] = { 0, 299, 300, 360, 419, 420, 1000 };
    bool up = true, down = true;
    for (int32_t s : STARTS) {
        up   &= homesAt(UP,   s, FROM);      // rising into the zone
        down &= homesAt(DOWN, s, TO - 1);    // falling into it from the other side
    }
    check("seeking up: same zero from every start", up);
    check("seeking down: same zero from every start", down);

    STM32Board::diagSerial().println(pass ? "=== ALL PASS ===" : "=== FAIL ===");
}

void loop() {}
