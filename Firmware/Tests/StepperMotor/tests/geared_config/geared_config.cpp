// StepperMotor — make28byjConfig() and long travel (tier 1: deterministic, #228)
//
// Checks the step counts worked out from the gear ratio, that they are worked out at compile time,
// and that travel beyond 32,767 steps works: the drift gauge's 1,000 counts are 50,947 full steps.

#include <Arduino.h>
#include <STM32Board.h>
#include <Drivers/StepperMotor/StepperMotor.h>

using namespace OpenSkyhawk;

static constexpr StepperConfig MOTOR = make28byjConfig();
static constexpr StepperConfig RADIO = make28byjConfig(40.0 / 30.0);
static constexpr StepperConfig RADIO_HALF = make28byjConfig(40.0 / 30.0, StepPattern::UNIPOLAR_HALFSTEP);
static constexpr StepperConfig DRIFT = make28byjConfig(100.0 * (1.0 / 2.0) * (1.0 / 2.0));

static_assert(MOTOR.stepsPerRev == 2038, "2,037.886 full steps per motor turn");
static_assert(RADIO.stepsPerRev == 2717, "2,717.18 full steps per radio drum turn");
static_assert(RADIO_HALF.stepsPerRev == 5434, "twice that in half steps");
static_assert(DRIFT.stepsPerRev == 50947, "50,947.2 full steps per 1,000 counts");

void setup() {
    STM32Board::setDebug(true);
    STM32Board::begin();
    STM32Board::diagSerial().println("=== StepperMotor geared_config ===");

    bool pass = true;
    auto check = [&](const char* label, bool ok) {
        if (!ok) pass = false;
        STM32Board::diagSerial().print(label);
        STM32Board::diagSerial().println(ok ? ": PASS" : ": FAIL");
    };

    check("homes with a sensor and wraps", MOTOR.home == HomeMode::SENSOR && MOTOR.wrap);
    check("a seek covers more than one turn", DRIFT.sensor.maxSeekSteps > DRIFT.stepsPerRev);
    check("half steps home at the same speed", RADIO_HALF.homeStepUs * 2 == RADIO.homeStepUs);
    check("autoRecal off until bench-checked (#436)", !MOTOR.autoRecal);

    // Not constexpr: travel limits past 16 bits, both ways.
    StepperConfig far;
    far.minPos = -60000;
    far.maxPos = 60000;
    StepperMotor m(PinRef(), PinRef(), PinRef(), PinRef(), far);
    m.configure();
    m.moveTo(60000);
    for (uint32_t i = 0; i < 200000 && !m.debugStopped(); i++) m.debugAdvance();
    check("reaches +60000", m.position() == 60000);
    m.moveTo(-60000);
    for (uint32_t i = 0; i < 400000 && !m.debugStopped(); i++) m.debugAdvance();
    check("reaches -60000", m.position() == -60000);

    // Shorter way round a loop longer than 16 bits: 10 → 50,900 is 57 steps back.
    StepperMotor d(PinRef(), PinRef(), PinRef(), PinRef(), DRIFT);
    d.debugSetCurrentStep(10);
    d.moveTo(50900);
    check("short way round 1,000 counts", d.debugTargetStep() == -47);

    STM32Board::diagSerial().println(pass ? "=== ALL PASS ===" : "=== FAIL ===");
}

void loop() {}
