// StepperMotor — whole turns with wrap and autoRecal (tier 1: deterministic, #228)
//
// A motor without a stop may turn for ever: a 28BYJ-48, or an X27 with its stop removed. Checks that
//   - autoRecal corrects only the error, so a target several turns away is still reached. It used to
//     re-zero the count but not the target, and the motor never stopped
//   - lost steps are recovered on the next pass, and passes in the other direction change nothing
//   - a long move sends at most one step per update(), so it never holds up the node's loop
//
// Rig: this STM32 alone. The sensor is simulated from the steps really taken (debugSetSensorZone).

#include <Arduino.h>
#include <STM32Board.h>
#include <Drivers/StepperMotor/StepperMotor.h>

using namespace OpenSkyhawk;

// Fast enough to test quickly, slow enough that the sensor debounce fits inside the zone.
static const AccelPoint FAST[1] = { { 20, 100 } };

static StepperConfig cfg(StepperConfig c) {
    c.home              = HomeMode::SENSOR;
    c.homeSeekClockwise = true;
    c.wrap              = true;
    c.autoRecal         = true;
    c.accel             = FAST;
    c.accelN            = 1;
    c.homeStepUs        = 20;
    c.sensor.debounceMs = 3;            // longer than the last few steps of a move
    c.deadband          = 0;
    return c;
}
static const StepperConfig X27   = cfg(StepperConfig());
static const StepperConfig GEARED = cfg(make28byjConfig());
static StepperConfig limited() {                    // several turns, but not endless: no wrap
    StepperConfig c = cfg(make28byjConfig());
    c.wrap   = false;
    c.maxPos = 10000;
    return c;
}
static const StepperConfig LIMITED = limited();
static const StepperConfig HALF  = cfg(make28byjConfig(1.0, StepPattern::UNIPOLAR_HALFSTEP));

struct Run {
    StepperMotor m;
    int32_t      rev;
    int32_t      zero;              // shaft step where homing found zero
    bool         oneStep = true;    // no update() took more than one step

    explicit Run(const StepperConfig& c)
        : m(PinRef(), PinRef(), PinRef(), PinRef(), c, PinRef(PB1)), rev((int32_t)c.stepsPerRev) {
        m.debugSetSensorZone(200, 260, rev);
        m.configure();
        m.home();
        zero = m.debugShaft();
    }
    bool go(int32_t pos) {          // false = did not stop within 2 s
        m.moveTo(pos);
        const uint32_t t0 = millis();
        do {
            const int32_t before = m.debugShaft();
            m.update();
            const int32_t d = m.debugShaft() - before;
            if (d > 1 || d < -1) oneStep = false;
            if ((uint32_t)(millis() - t0) > 2000) return false;
        } while (!m.debugStopped());
        const uint32_t t1 = millis();
        while ((uint32_t)(millis() - t1) < 5) m.update();   // let a pending correction land
        while (!m.debugStopped()) m.update();
        return true;
    }
    int32_t dial() const { return (((m.debugShaft() - zero) % rev) + rev) % rev; }  // true position
};

// `turns` whole turns in thirds. Returns true if every move stopped on target.
static bool spin(Run& r, int turns, bool up) {
    bool ok = true;
    int32_t at = r.m.position();
    for (int i = 0; i < turns * 3 && ok; i++) {
        at = (at + (up ? r.rev / 3 : r.rev - r.rev / 3)) % r.rev;
        ok = r.go(at) && r.dial() == at;
    }
    return ok;
}

void setup() {
    STM32Board::setDebug(true);
    STM32Board::begin();
    STM32Board::diagSerial().println("=== StepperMotor full_turn ===");

    bool pass = true;
    auto check = [&](const char* label, bool ok) {
        if (!ok) pass = false;
        STM32Board::diagSerial().print(label);
        STM32Board::diagSerial().println(ok ? ": PASS" : ": FAIL");
    };

    const struct { const char* name; const StepperConfig& cfg; } MOTORS[] = {
        { "X27, no stop", X27 }, { "28BYJ-48 full", GEARED }, { "28BYJ-48 half", HALF },
    };
    for (const auto& t : MOTORS) {
        STM32Board::diagSerial().println(t.name);
        Run r(t.cfg);
        check("  homed", r.m.homed());
        check("  3 turns up, every stop on target", spin(r, 3, true));
        check("  3 turns down, every stop on target", spin(r, 3, false));

        // 9 lost steps: the shaft is behind the count until the next pass puts it right.
        r.go(r.rev / 3);
        r.m.debugSetShaft(r.m.debugShaft() - 9);
        check("  9 steps lost", r.dial() == r.rev / 3 - 9);
        r.go(2 * (r.rev / 3));
        check("  not corrected before the sensor", r.dial() == 2 * (r.rev / 3) - 9);
        r.go(100);
        check("  corrected after passing it", r.dial() == 100);

        // Backwards over the sensor: that is the zone's other edge, so nothing may change.
        r.m.debugSetShaft(r.m.debugShaft() - 9);
        r.go(2 * (r.rev / 3));
        check("  a backward pass corrects nothing", r.dial() == 2 * (r.rev / 3) - 9);

        // Stopping just past the edge: the correction lands after the motor has stopped, and must
        // start it again.
        r.go(r.rev - 100);                          // one more pass clears the 9 steps above...
        r.go(100);
        r.go(r.rev - 100);
        r.m.debugSetShaft(r.m.debugShaft() + 3);    // ...and 3 steps too far this time
        r.go(1);
        check("  corrected after stopping on the edge", r.dial() == 1);

        check("  never more than one step per update()", r.oneStep);
    }

    Run l(LIMITED);
    const int32_t from = l.m.debugShaft();
    check("no wrap: stops after 5,000 steps, past two sensor passes",
          l.go(5000) && l.m.debugShaft() - from == 5000);

    STM32Board::diagSerial().println(pass ? "=== ALL PASS ===" : "=== FAIL ===");
}

void loop() {}
