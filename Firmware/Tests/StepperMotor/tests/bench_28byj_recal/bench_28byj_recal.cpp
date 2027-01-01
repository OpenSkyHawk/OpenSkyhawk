// StepperMotor — 28BYJ-48 whole turns with autoRecal (bench, #436 check 9)
//
// Runs the real driver on a real motor: home, three dial turns each way with autoRecal on, a rest on
// the magnet, then a pass with a planted error. The sketch checks what it can count; you read the
// dial, because only the dial knows where the shaft really is.
//
// Wire up the stand's DIRECT side, or build with -DBENCH_GEARED for its geared side. Wiring is the GPIO wiring in
// ../bench_28byj/README.md.

#include <Arduino.h>
#include <STM32Board.h>
#include <Drivers/StepperMotor/StepperMotor.h>

using namespace OpenSkyhawk;

#ifdef BENCH_GEARED
static constexpr double MOTOR_TURNS_PER_DIAL_TURN = 12.0 / 24.0;
#else
static constexpr double MOTOR_TURNS_PER_DIAL_TURN = 1.0;
#endif

static StepperConfig cfg() {
    StepperConfig c = make28byjConfig(MOTOR_TURNS_PER_DIAL_TURN);
    c.autoRecal = true;
    return c;
}
static const StepperConfig CFG = cfg();

// Constructor order is IN1, IN3, IN2, IN4.
static const PinRef IN1 = PinRef(PA0), IN2 = PinRef(PA1), IN3 = PinRef(PA4), IN4 = PinRef(PA5);
static const PinRef HALL = PinRef(PB1);   // A3144 output, 10 k to 3.3 V
StepperMotor motor(IN1, IN3, IN2, IN4, CFG, HALL);

static bool allOk = true;

static void result(const char* label, bool ok) {
    if (!ok) allOk = false;
    auto& d = STM32Board::diagSerial();
    d.print(label);
    d.println(ok ? ": PASS" : ": FAIL");
}

static bool go(int32_t pos) {                       // false = still running after 60 s
    motor.moveTo(pos);
    const uint32_t t0 = millis();
    do {
        motor.update();
        if ((uint32_t)(millis() - t0) > 60000) return false;
    } while (!motor.debugStopped());
    return true;
}

static bool turns(bool up) {
    const int32_t rev = (int32_t)CFG.stepsPerRev;
    int32_t at = motor.position();
    for (uint8_t i = 0; i < 9; i++) {               // thirds, so the short way round is never in doubt
        at = (at + (up ? rev / 3 : rev - rev / 3)) % rev;
        if (!go(at)) return false;
    }
    return go(0);
}

static void readDial(const char* what) {
    auto& d = STM32Board::diagSerial();
    d.print("READ THE DIAL: ");
    d.println(what);
    const uint32_t t0 = millis();
    while ((uint32_t)(millis() - t0) < 10000) motor.update();
}

void setup() {
    STM32Board::setDebug(true);
    STM32Board::begin();
    auto& d = STM32Board::diagSerial();
    d.println("=== 28BYJ-48 autoRecal bench (#436) ===");

    motor.configure();
    motor.home();
    result("homed", motor.homed());
    if (!motor.homed()) return;
    readDial("note this mark, it is home");

    result("3 turns up, stopped", turns(true));
    readDial("same mark as home?");
    result("3 turns down, stopped", turns(false));
    readDial("same mark as home?");

    // At home the magnet is at the sensor. Nothing may move or be corrected while it rests there.
    const int32_t shaft = motor.debugShaft();
    const uint32_t t0 = millis();
    while ((uint32_t)(millis() - t0) < 20000) motor.update();
    result("20 s on the magnet, no step", motor.debugShaft() == shaft);

    // Tell the driver it is 120 steps from where it is, then pass the sensor in the homing direction
    // (down). It must take those 120 steps back out: 21 degrees on the direct dial.
    motor.debugSetCurrentStep(motor.debugCurrentStep() + 120);
    const int32_t rev = (int32_t)CFG.stepsPerRev;
    bool ok = go(rev / 3) && go(2 * (rev / 3)) && go(rev / 3) && go(0) && go(2 * (rev / 3)) && go(0);
    result("planted error, stopped", ok);
    readDial("same mark as home?");

    d.println(allOk ? "=== COUNTED CHECKS PASS, the dial decides the rest ===" : "=== FAIL ===");
}

void loop() { motor.update(); }
