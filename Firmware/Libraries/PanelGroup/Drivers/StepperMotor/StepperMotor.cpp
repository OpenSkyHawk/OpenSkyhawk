#ifdef ARDUINO_ARCH_STM32

#include <Drivers/StepperMotor/StepperMotor.h>
#include <STM32Board.h>   // log() — coil-placement refusal (#137)

namespace OpenSkyhawk {

// SwitecX25 default acceleration table (cumulative accel-step → inter-step delay µs).
// Last delayUs (600) sets the top speed; last stepThreshold (300) is maxVel.
const AccelPoint kSwitecDefaultAccel[5] = {
    {  20, 3000 },
    {  50, 1500 },
    { 100, 1000 },
    { 150,  800 },
    { 300,  600 },
};

namespace {
// Homing seek rate (µs/step). MUST stay under the air-core motor's start-stop speed (X27 family
// ωss ≈ 258°/s ≈ 774 steps/s ≈ 1290 µs/step) or the open-loop seek slips and the zero wanders
// between homes. The former 800 µs (1250 steps/s) sat right at that edge — the cause of the
// "home left, then home right" band-swap. Overridable per motor via StepperConfig::homeStepUs.
constexpr uint16_t kHomeStepUsDefault = 2000;  // ≈ 500 steps/s — safe margin; homing is boot-only
constexpr uint8_t  REFINE_BACKOFF     = 40;    // steps to keep backing off once the sensor has released
constexpr uint8_t  HOMING_MARGIN_DIV  = 8;     // STALL over-drive = range/8 — guarantees the stop is reached

// Coil energising sequences. Bit i (LSB first) drives coil i.
const uint8_t SWITEC_6[6] = { 0x9, 0x1, 0x7, 0x6, 0xE, 0x8 };
const uint8_t FULL_4[4]   = { 0x5, 0x6, 0xA, 0x9 };
// The FULL_4 states with a single-coil state between each pair: same wiring, same direction.
const uint8_t HALF_8[8]   = { 0x5, 0x4, 0x6, 0x2, 0xA, 0x8, 0x9, 0x1 };

inline const uint8_t* stateTable(StepPattern p, uint8_t& count) {
    if (p == StepPattern::FULL_4STATE) { count = 4; return FULL_4; }
    if (p == StepPattern::UNIPOLAR_HALFSTEP) { count = 8; return HALF_8; }
    count = 6; return SWITEC_6;
}
} // namespace

StepperMotor::StepperMotor(PinRef c1, PinRef c2, PinRef c3, PinRef c4, const StepperConfig& cfg,
                           PinRef homeSense, PinRef sleepEn)
    : _coil{ c1, c2, c3, c4 }, _homeSense(homeSense), _sleepEn(sleepEn), _cfg(cfg),
      _maxVel(cfg.accelN ? cfg.accel[cfg.accelN - 1].stepThreshold : 1),
      _currentStep(0), _targetStep(0), _vel(0), _dir(0), _stopped(true),
      _state(0), _microDelay(0), _time0(0), _homed(false),
      _lastRecalMs(0), _recalAssertMs(0), _recalEdgeStep(0), _recalPending(false),
      _recalClear(false), _settledMs(0), _released(false), _sensorOverride(-1), _coilsOk(true) {}

void StepperMotor::writeCoils(uint8_t mask) {
#ifdef STEPPERMOTOR_TEST
    _debugCoils = mask;
#endif
    for (uint8_t i = 0; i < 4; i++) {
        _coil[i].writeDeferred(mask & 0x1);   // MCP coils: cache-only; GPIO coils: immediate
        mask >>= 1;
    }
    // Push all four coils in one writePort() per MCP port (8 per-pin I2C writes → 1). For GPIO
    // coils nothing is dirty, so this just scans the (small) expander list — negligible.
    PanelGroup::flushExpanderWrites();
}

void StepperMotor::writeIO() {
    uint8_t count;
    writeCoils(stateTable(_cfg.pattern, count)[_state]);
    _released = false;
}

void StepperMotor::releaseCoils() {
    writeCoils(0);
    _released = true;
}

void StepperMotor::settle() {
    _stopped   = true;
    _dir       = 0;
    _settledMs = millis();
}

uint16_t StepperMotor::homeStepUs() const {
    return _cfg.homeStepUs ? _cfg.homeStepUs : kHomeStepUsDefault;
}

void StepperMotor::stepOnce(bool up) {
    uint8_t count;
    stateTable(_cfg.pattern, count);
    if (up) { _currentStep++; _state = (_state + 1) % count; }
    else    { _currentStep--; _state = (_state + count - 1) % count; }
#ifdef STEPPERMOTOR_TEST
    _debugShaft += up ? 1 : -1;
#endif
    writeIO();
}

// Ported from SwitecX25::advance — integer trapezoidal accel/decel. Steps once toward
// the target, then adjusts the velocity proxy and looks up the next inter-step delay.
void StepperMotor::advance() {
    if (_currentStep == _targetStep && _vel == 0) {   // settled
        settle(); _time0 = micros();
        return;
    }
    if (_vel == 0) {                                  // start from rest: pick a direction
        _dir = (_currentStep < _targetStep) ? 1 : -1;
        _vel = 1;
    }
    stepOnce(_dir > 0);

    // steps remaining toward target in the travel direction (negative if past it)
    int32_t delta = (_dir > 0) ? (_targetStep - _currentStep) : (_currentStep - _targetStep);
    if (delta > 0) {
        if (delta < (int32_t)_vel)  _vel--;           // close in → decelerate
        else if (_vel < _maxVel)    _vel++;           // far    → accelerate
        // else cruise at max
    } else {
        _vel--;                                       // at/past target → bleed speed to reverse
    }

    uint8_t i = 0;
    while (i + 1 < _cfg.accelN && _cfg.accel[i].stepThreshold < _vel) i++;
    _microDelay = _cfg.accel[i].delayUs;
    _time0 = micros();
}

// All four coils must flush in ONE writePort(): writeIO() caches them with writeDeferred() and
// PanelGroup::flushExpanderWrites() pushes one transaction per dirty port. Coils split across two
// ports (or two chips) flush as two transactions, so the four-bit coil pattern is briefly
// half-applied — that is how you get shoot-through and lost steps. Direct GPIO coils are written
// immediately and are always fine.
bool StepperMotor::coilsShareOnePort() const {
    uint8_t mcpCount = 0;
    for (uint8_t i = 0; i < 4; i++) if (_coil[i].isMcp()) mcpCount++;

    if (mcpCount == 0) return true;   // direct GPIO (or NC in tests): written immediately, never deferred
    if (mcpCount != 4) return false;  // a mixed set cannot flip in one transaction either

    for (uint8_t i = 1; i < 4; i++)
        if (!_coil[0].sameMcpPortAs(_coil[i])) return false;
    return true;
}

void StepperMotor::configure() {
    _coilsOk = coilsShareOnePort();
    if (!_coilsOk) {
        // Refuse to drive rather than move erratically: a silently wrong gauge reads as a sim or
        // calibration fault, and costs far more to chase than a dead one. Same choice Dimmer makes.
        STM32Board::log("[STEP] coils are not on one MCP23017 port — motor disabled");
        return;
    }
    for (uint8_t i = 0; i < 4; i++) _coil[i].configureAsOutput();
    if (!_sleepEn.isNC())   { _sleepEn.configureAsOutput(); _sleepEn.write(true); } // enable driver
    if (_cfg.home == HomeMode::SENSOR && !_homeSense.isNC()) _homeSense.configureAsInput();
    if (_cfg.releaseAfterMs) releaseCoils();  // stays off until home()
    else                     writeIO();       // energise the initial coil state
}

// live=true bypasses the MCP cache (fresh I2C read) — needed during blocking homing, before
// PanelGroup::loop() starts refreshing the cache. GPIO/ADS reads are already live either way.
bool StepperMotor::sensorAsserted(bool live) const {
    bool raw;
#ifdef STEPPERMOTOR_TEST
    if (_zonePeriod > 0) {
        const int32_t at = ((_debugShaft % _zonePeriod) + _zonePeriod) % _zonePeriod;
        return at >= _zoneFrom && at < _zoneTo;
    }
#endif
    if (_sensorOverride >= 0) raw = (_sensorOverride != 0);
    else                      raw = live ? _homeSense.readLive() : _homeSense.read();  // true = HIGH
    return _cfg.sensor.activeLow ? !raw : raw;
}

bool StepperMotor::sensorSteady(bool asserted) const {
    if (sensorAsserted(true) != asserted) return false;
    uint32_t t0 = millis();
    while ((uint32_t)(millis() - t0) < _cfg.sensor.debounceMs) {
        if (sensorAsserted(true) != asserted) return false;   // bounced → not stable
    }
    return true;
}

bool StepperMotor::seekHomeBlocking() {
    for (uint32_t i = 0; i < _cfg.sensor.maxSeekSteps; i++) {
        if (sensorSteady(true)) return true;
        stepOnce(_cfg.homeSeekClockwise);
        delayMicroseconds(homeStepUs());
    }
    return false; // sensor never confirmed — mis-wired / disconnected
}

// Leave the sensor on the side the seek comes from, however wide the asserted zone is, so the
// refine pass always meets the same edge. A fixed back-off would stop inside a wide zone and call
// that spot home.
bool StepperMotor::backOffSensorBlocking() {
    uint32_t i = 0;
    while (!sensorSteady(false)) {
        if (i++ >= _cfg.sensor.maxSeekSteps) return false;    // never releases — stuck or shorted
        stepOnce(!_cfg.homeSeekClockwise);
        delayMicroseconds(homeStepUs());
    }
    for (uint8_t n = 0; n < REFINE_BACKOFF; n++) {
        stepOnce(!_cfg.homeSeekClockwise);
        delayMicroseconds(homeStepUs());
    }
    return true;
}

void StepperMotor::runToStopBlocking() {
    while (!_stopped) {
        advance();
        delayMicroseconds(_microDelay);
    }
}

void StepperMotor::home() {
    _vel = 0; _dir = 0; _stopped = true;
    _recalPending = false; _recalClear = false;
    if (_released) {                       // let the rotor line up with the coils before stepping
        writeIO();
        delayMicroseconds(homeStepUs());
    }

    if (_cfg.home == HomeMode::STALL) {
        // Drive into the mechanical end-stop. Drive the mechanical RANGE (+ a small margin),
        // NOT a full revolution — over-driving a stop-limited gauge by the rev/range difference
        // grinds the already-seated rotor and desyncs it, so the zero lands differently each home.
        // rangeSteps == 0 falls back to stepsPerRev (legacy configs).
        uint32_t range = _cfg.rangeSteps ? _cfg.rangeSteps : _cfg.stepsPerRev;
        uint32_t drive = range + range / HOMING_MARGIN_DIV;
        for (uint32_t i = 0; i < drive; i++) {
            stepOnce(_cfg.homeSeekClockwise);
            delayMicroseconds(homeStepUs());
        }
        _currentStep = _cfg.homePosition;
        _homed = true;
    } else { // SENSOR — two-pass for accuracy
        _homed = seekHomeBlocking()          // find the sensor (at once if already on it)
              && backOffSensorBlocking()      // clear it
              && seekHomeBlocking();          // refine: always the same edge, in the same direction
        if (!_homed) {                        // aborted: don't drive blind
            _targetStep = _currentStep;
            settle();
            if (_cfg.releaseAfterMs) releaseCoils();
            return;
        }
        _currentStep = _cfg.homePosition;
    }

    // settle to the resting position
    _targetStep = _currentStep;
    settle();
    moveTo(_cfg.parkPosition);
    runToStopBlocking();
    _lastRecalMs = millis();
}

// Start moving toward _targetStep from rest. Released coils are energised first and get one slow step
// time to pull the rotor back in line; stepping straight from "off" could lose a step.
void StepperMotor::wake() {
    if (!_stopped) return;
    if (_cfg.releaseAfterMs && !_homed) return;          // no home found: the coils stay off
    _stopped    = false;
    _microDelay = 0;
    if (_released) {
        writeIO();
        _microDelay = _cfg.accelN ? _cfg.accel[0].delayUs : 0;
    }
    _time0 = micros();
}

void StepperMotor::moveTo(int32_t pos) {
    int32_t t;
    if (_cfg.wrap && _cfg.stepsPerRev > 0) {
        int32_t range = _cfg.stepsPerRev;
        int32_t cur   = ((_currentStep % range) + range) % range;
        int32_t tgt   = ((pos % range) + range) % range;
        int32_t diff  = (tgt - cur) % range;
        if (diff < 0)        diff += range;
        if (diff > range / 2) diff -= range;            // shortest signed path
        t = _currentStep + diff;
    } else {
        t = constrain(pos, (int32_t)_cfg.minPos, (int32_t)_cfg.maxPos);
    }

    int32_t d = t - _targetStep;
    if (d < 0) d = -d;
    if (d <= (int32_t)_cfg.deadband) return;            // within deadband of the current target

    _targetStep = t;
    wake();
}

void StepperMotor::update() {
    if (!_coilsOk) return;                               // configure() refused this motor

    if (!_stopped && (uint32_t)(micros() - _time0) >= _microDelay) advance();

    serviceRecal();
    serviceRelease();
}

void StepperMotor::serviceRelease() {
    if (!_cfg.releaseAfterMs || !_stopped || _released) return;
    if ((uint32_t)(millis() - _settledMs) >= _cfg.releaseAfterMs) releaseCoils();
}

// Correct the position when the sensor is passed. Only the edge homing itself used counts: clear →
// asserted, while moving in the homing direction. The other edge is a zone's width away, and a motor
// resting on the sensor has nothing to report.
void StepperMotor::serviceRecal() {
    // Only against a home we actually found: an aborted home leaves _currentStep meaningless.
    if (!_cfg.autoRecal || _homeSense.isNC() || !_homed) { _recalPending = false; return; }

    if (!sensorAsserted(false)) { _recalPending = false; _recalClear = true; return; }

    // Non-blocking debounce: remember where the edge was, then require the sensor to STAY asserted.
    // sensorSteady() busy-waits, which is fine while homing but not in a function called every loop.
    const uint32_t now = millis();
    if (_recalClear) {
        _recalClear    = false;
        _recalPending  = !_stopped && _dir == (_cfg.homeSeekClockwise ? 1 : -1);
        _recalEdgeStep = _currentStep;
        _recalAssertMs = now;
        return;
    }
    if (!_recalPending) return;
    if ((uint32_t)(now - _recalAssertMs) < _cfg.sensor.debounceMs) return;
    _recalPending = false;
    if ((uint32_t)(now - _lastRecalMs) <= _cfg.recalDebounceMs) return;

    // How far off the count was at the edge. The motor may have made any number of whole turns
    // since home, and _targetStep counts them too, so only the part within one turn is error.
    int32_t error = _recalEdgeStep - _cfg.homePosition;
    if (_cfg.stepsPerRev > 0) {
        const int32_t rev = (int32_t)_cfg.stepsPerRev;
        error %= rev;
        if (error > rev / 2)       error -= rev;
        else if (error < -rev / 2) error += rev;
    }
    _currentStep -= error;
    _lastRecalMs  = now;
    if (_currentStep != _targetStep) wake();             // it may have stopped during the debounce
}

int32_t StepperMotor::position() const {
    if (_cfg.wrap && _cfg.stepsPerRev > 0) {
        int32_t range = _cfg.stepsPerRev;
        return ((_currentStep % range) + range) % range;
    }
    return _currentStep;
}

StepperConfig makeX27Config(int32_t homePosition, int32_t parkPosition,
                            int32_t minPos, int32_t maxPos, HomeMode home) {
    StepperConfig c;   // the X27-family defaults
    c.home         = home;
    c.homePosition = homePosition;
    c.parkPosition = parkPosition;
    c.minPos       = minPos;
    c.maxPos       = maxPos;
    return c;
}

} // namespace OpenSkyhawk

#endif // ARDUINO_ARCH_STM32
