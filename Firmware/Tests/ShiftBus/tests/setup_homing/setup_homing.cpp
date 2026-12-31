// ShiftBus — setup_homing test (#423: PanelGroup::setup() homes gauges only once the bus runs)
//
// A gauge's motor homes inside PanelGroup::setup(). Until its ShiftBus has begun, '595 coil
// writes go nowhere and a '165 home switch reads 0, which an active-low switch takes as
// "pressed". This runs the real setup() and checks what homing saw.
//
// Rig: bare STM32 (SHIFTBUS_TEST bypass) — no shift registers, motors or CAN bus needed.

#include <Arduino.h>
#include <STM32Board.h>
#include <PanelGroup.h>
#include <Drivers/StepperMotor/StepperMotor.h>
#include <Outputs/NeedleGauge/NeedleGauge.h>

using namespace OpenSkyhawk;

// Passes everything on to a real StepperMotor and records the bus activity during home().
class HomingProbe : public MotorDriver {
public:
    explicit HomingProbe(StepperMotor& motor) : _motor(motor) {}
    void configure() override { _motor.configure(); }
    void home() override {
        const uint16_t before = ShiftBus1.testTransferCount();
        isrDuringHome = ShiftBus1.isrActive();
        _motor.home();
        transfers = ShiftBus1.testTransferCount() - before;
        homeCalls++;
    }
    void moveTo(int32_t pos) override { _motor.moveTo(pos); }
    void update() override { _motor.update(); }
    int32_t position() const override { return _motor.position(); }
    bool homed() const { return _motor.homed(); }

    uint16_t transfers     = 0;
    uint8_t  homeCalls     = 0;
    bool     isrDuringHome = false;

private:
    StepperMotor& _motor;
};

// STALL drives rangeSteps + 1/8 = 27 steps. Short, so the test is quick.
constexpr uint16_t STALL_STEPS = 27;
static const StepperConfig STALL_CFG  = [] {
    StepperConfig c; c.rangeSteps = 24; c.homeStepUs = 100; return c;
}();
static const StepperConfig SENSOR_CFG = [] {
    StepperConfig c; c.home = HomeMode::SENSOR; c.sensor = { true, 0, 10 }; c.homeStepUs = 100;
    return c;
}();
static const GaugeCal CAL = { 0, 24, false, nullptr, nullptr, 0 };

// Coils on the '595, homing against the stop.
StepperMotor srMotor(PinRef(ShiftBus1, 0, 0), PinRef(ShiftBus1, 0, 1),
                     PinRef(ShiftBus1, 0, 2), PinRef(ShiftBus1, 0, 3), STALL_CFG);
HomingProbe  srProbe(srMotor);
NeedleGauge  srGauge(0x5001, 0xFFFF, srProbe, CAL);

// Coils on the '595, home switch on the '165. The switch is never pressed.
StepperMotor switchMotor(PinRef(ShiftBus1, 0, 4), PinRef(ShiftBus1, 0, 5),
                         PinRef(ShiftBus1, 0, 6), PinRef(ShiftBus1, 0, 7), SENSOR_CFG,
                         /*homeSense=*/PinRef(ShiftBus1, 0, 0));
NeedleGauge  switchGauge(0x5002, 0xFFFF, switchMotor, CAL);

// Coils on direct GPIO: homing must work as it always has.
StepperMotor gpioMotor(PinRef(PA0), PinRef(PA1), PinRef(PA2), PinRef(PA3), STALL_CFG);
HomingProbe  gpioProbe(gpioMotor);
NeedleGauge  gpioGauge(0x5003, 0xFFFF, gpioProbe, CAL);

void setup() {
    ShiftBus1.testSetBypass(true);
    ShiftBus1.testInjectIn(0, 0xFF);   // every '165 input HIGH: the home switch is open

    PanelGroup::setup();

    auto& d = STM32Board::diagSerial();
    d.println("=== ShiftBus setup_homing (#423) ===");
    bool pass = true;
    auto check = [&](const char* label, bool ok) {
        if (!ok) pass = false;
        d.print(label);
        d.println(ok ? ": PASS" : ": FAIL");
    };

    check("'595 gauge homed once",                 srProbe.homeCalls == 1 && srProbe.homed());
    check("every homing step reached the '595",    srProbe.transfers >= STALL_STEPS);
    check("open '165 home switch not seen pressed", !switchMotor.homed());
    check("GPIO gauge homed once",                 gpioProbe.homeCalls == 1 && gpioProbe.homed());
#ifdef SHIFTBUS_ISR_HZ
    check("timer sampling off while homing",       !srProbe.isrDuringHome);
    check("timer sampling on after setup",         ShiftBus1.isrActive());
#endif

    d.println(pass ? "=== ALL PASS ===" : "=== FAIL ===");
}

void loop() {}
