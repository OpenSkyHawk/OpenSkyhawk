/**
 * @file StepperMotor.h
 * @brief Non-blocking 4-wire stepper driver on PinRef coils.
 *
 * @details A control-agnostic MotorDriver for instrument gauge steppers. Drives four
 * coils through PinRef, so the coils may be native STM32 GPIO, one MCP23017 port, **or**
 * ShiftBus '595 outputs with no code change. The motion engine is ported from Guy
 * Carpenter's SwitecX25 library: an integer (no-FPU) table-driven trapezoidal accel/decel — a
 * `vel` proxy ramps up one step at a time and decelerates once the steps remaining
 * to target fall below `vel`, giving smooth acceleration into and out of every move.
 *
 * One drive profile (StepPattern::SWITEC_6STATE) covers the air-core instrument
 * stepper family on hand — X27.589 / VID-29 / BKA-30 are the same motor electrically;
 * a motor that runs reversed is corrected by swapping the two pins of one coil (c1↔c2 or
 * c3↔c4), not a new profile.
 *
 * The 28BYJ-48 geared stepper, through a ULN2803, uses StepPattern::FULL_4STATE or
 * StepPattern::UNIPOLAR_HALFSTEP with make28byjConfig() (#228). It has no mechanical stop, so it
 * must home with a sensor. So must an X27 whose stop has been removed.
 *
 * Homing: HomeMode::STALL drives into a mechanical end-stop (no sensor); HomeMode::SENSOR
 * seeks a debounced digital home sensor — a micro switch, reed, hall, or opto-interrupter
 * all read identically through one PinRef + an active-level flag.
 *
 * @copyright GPL-2.0-only — see Firmware/LICENSE
 */

#pragma once
#ifdef ARDUINO_ARCH_STM32

#include <PanelGroup.h>                       // PinRef
#include <Drivers/MotorDriver/MotorDriver.h>  // MotorDriver base

namespace OpenSkyhawk {

/** @brief How the driver establishes its zero reference at boot. */
enum class HomeMode : uint8_t {
    STALL,   ///< Drive into a mechanical end-stop, then call that position home. No sensor.
    SENSOR   ///< Seek a digital home sensor (switch / reed / hall / opto), then offset to park.
    // ABSOLUTE — future: read an absolute encoder (AS5600); reports position, no seek.
};

/** @brief Coil energising sequence. */
enum class StepPattern : uint8_t {
    SWITEC_6STATE,  ///< 6-state air-core drive (X27.589 / VID-29 / BKA-30).
    FULL_4STATE,    ///< 4-state full-step, two coils energised (generic geared 4-wire).
    UNIPOLAR_HALFSTEP ///< 8-state half-step, one and two coils alternating (28BYJ-48 via ULN2803).
};

/**
 * @brief One point on the acceleration curve (SwitecX25 form).
 * @details `delayUs` is the inter-step delay once cumulative accel-steps reach
 * `stepThreshold`. The last entry's `delayUs` sets the maximum angular velocity.
 */
struct AccelPoint {
    uint16_t stepThreshold;  ///< cumulative steps under acceleration
    uint16_t delayUs;        ///< inter-step delay at/above that threshold
};

/**
 * @brief Home-sensor parameters (HomeMode::SENSOR only).
 * @details Any digital home detector reduces to a debounced level read; the sensor
 * type is purely a wiring/polarity choice handled by @c activeLow.
 */
struct HomeSensor {
    bool     activeLow;     ///< true: sensor asserts LOW; false: asserts HIGH
    uint8_t  debounceMs;    ///< stable-assert confirmation window
    uint32_t maxSeekSteps;  ///< abort a seek, or a back-off, after this many steps (mis-wired safety)
};

/** @brief Default SwitecX25 acceleration table; fits the X27/VID-29/BKA-30 air-core family. */
extern const AccelPoint kSwitecDefaultAccel[5];
constexpr uint8_t kSwitecDefaultAccelN = 5;

/**
 * @brief Full per-instance stepper configuration. Authored per sketch (panel wiring).
 *
 * Every field has a default — the X27 / VID-29 / BKA-30 air-core family's — so a sketch sets only
 * what differs, by name (#295):
 * @code
 * const OpenSkyhawk::StepperConfig OIL_MOTOR = { .maxPos = 960, .rangeSteps = 960 };  // 320° BKA-30
 * @endcode
 * Fields are only ever appended, each with a default, so a new setting never breaks a sketch; a
 * positional `{…}` initialiser that stops early gets the defaults for the rest.
 *
 * @note @c accel must point at storage that outlives the StepperMotor (e.g. a static
 * const table). @c homePosition / @c parkPosition / @c minPos / @c maxPos are in steps;
 * a sketch may compute them from degrees as @c round(deg*stepsPerRev/360).
 */
struct StepperConfig {
    uint32_t          stepsPerRev       = 1080;  ///< steps per full revolution of the driven part, gears included (X27/BKA datasheet, 1/3°/step; calibrate empirically)
    StepPattern       pattern           = StepPattern::SWITEC_6STATE;  ///< coil drive sequence
    const AccelPoint* accel             = kSwitecDefaultAccel;   ///< acceleration curve (not owned)
    uint8_t           accelN            = kSwitecDefaultAccelN;  ///< entries in accel[]
    HomeMode          home              = HomeMode::STALL;       ///< homing strategy
    bool              homeSeekClockwise = false;  ///< direction to seek the home reference
    HomeSensor        sensor            = { true, 5, 2000 };  ///< SENSOR-mode params (ignored for STALL)
    int32_t           homePosition      = 0;      ///< step index assigned at the home reference
    int32_t           parkPosition      = 0;      ///< step to rest at after homing
    int32_t           minPos            = 0;      ///< lower travel clamp for moveTo (ignored if wrap)
    int32_t           maxPos            = 945;    ///< upper travel clamp for moveTo (ignored if wrap); default = rangeSteps
    bool              wrap              = false;  ///< continuous-rotation gauge (shortest-path, no clamp)
    uint8_t           deadband          = 1;      ///< ignore target changes within this many steps
    bool              autoRecal         = false;  ///< correct the position each time the sensor is passed in the homing direction
    uint32_t          recalDebounceMs   = 0;      ///< minimum interval between auto-recals
    uint32_t          rangeSteps        = 945;    ///< mechanical stop-to-stop travel in steps; STALL home drives this (+margin). 945 = X27.589 ~315°; 0 → stepsPerRev
    uint16_t          homeStepUs        = 0;      ///< homing seek rate µs/step; MUST stay under the motor start-stop rate or the seek slips. 0 → library default (2000)
    uint32_t          releaseAfterMs    = 0;      ///< coils off after this long at rest. 0 = never: REQUIRED for the X27 family, whose pointer drops without current. When set, coils are also off until home() and, whatever moveTo() asks, after a failed one
};

/**
 * @brief Build a StepperConfig for an X27-family gauge from its travel.
 *
 * Every other field keeps the StepperConfig default (1080 steps/rev, SWITEC_6STATE, the SwitecX25
 * accel table, 945-step stop-to-stop range, deadband 1, …). To change one of those, write the
 * config by name instead: `{ .homePosition = 0, .maxPos = 960, .rangeSteps = 960 }`.
 *
 * @param homePosition  step index at the home reference.
 * @param parkPosition  rest position after homing.
 * @param minPos        lower moveTo travel clamp (ignored if wrap).
 * @param maxPos        upper moveTo travel clamp (ignored if wrap).
 * @param home          homing strategy. Default STALL.
 * @return Populated StepperConfig.
 */
StepperConfig makeX27Config(int32_t homePosition, int32_t parkPosition,
                            int32_t minPos, int32_t maxPos,
                            HomeMode home = HomeMode::STALL);

/** @brief 28BYJ-48 full steps per output-shaft turn: 32 × 567424/8910, the gearbox tooth counts. */
constexpr double k28byjFullStepsPerTurn = 32.0 * 567424.0 / 8910.0;   // 2037.886

/**
 * @name 28BYJ-48 values NOT MEASURED YET
 * Careful guesses for a light load, to be replaced by the bench results (#436). Keep every
 * bench-dependent 28BYJ-48 value in this one block.
 * @{
 */
constexpr AccelPoint k28byjFullStepAccel[3] = { { 10, 4000 }, { 30, 3200 }, { 60, 2500 } };  ///< full steps, top 400 steps/s
constexpr AccelPoint k28byjHalfStepAccel[3] = { { 20, 2000 }, { 60, 1600 }, { 120, 1250 } }; ///< the same motion in half steps
constexpr uint8_t    k28byjAccelN           = 3;     ///< entries in each 28BYJ-48 table
constexpr uint16_t   k28byjFullStepHomeUs   = 4000;  ///< homing rate, µs per full step; half steps use half of it
constexpr uint32_t   k28byjReleaseAfterMs   = 2000;  ///< coils off after this long at rest, to limit heat
/** @} */

/**
 * @brief Build a StepperConfig for a 28BYJ-48 geared stepper with a home sensor (#228).
 *
 * The motor has no stop, so the config homes with a sensor (active LOW, as an A3144) and wraps: the
 * driven part turns freely and takes the shorter way round. The 5 V and 12 V motors use the same
 * config. Change any field on the returned value.
 * @code
 * const OpenSkyhawk::StepperConfig DRUM = OpenSkyhawk::make28byjConfig(40.0 / 30.0);
 * // ULN2803 inputs IN1, IN3, IN2, IN4, in this order
 * OpenSkyhawk::StepperMotor drum(IN1, IN3, IN2, IN4, DRUM, HALL);
 * @endcode
 *
 * @param motorTurnsPerTurn  Motor-shaft turns for one turn of the driven part. Write it as a
 *                           formula, one fraction per gear stage: @c 40.0/30.0, not @c 1.33 (a
 *                           rounded ratio drifts) and not @c 40/30 (C++ makes that 1).
 * @param pattern            FULL_4STATE or UNIPOLAR_HALFSTEP. Half steps double stepsPerRev.
 * @return Populated StepperConfig. stepsPerRev is rounded to a whole step.
 * @note autoRecal is off until the bench check (#436) has passed.
 */
constexpr StepperConfig make28byjConfig(double motorTurnsPerTurn = 1.0,
                                        StepPattern pattern = StepPattern::FULL_4STATE) {
    const bool half = (pattern == StepPattern::UNIPOLAR_HALFSTEP);
    const uint32_t rev = (uint32_t)(k28byjFullStepsPerTurn * (half ? 2.0 : 1.0) * motorTurnsPerTurn + 0.5);
    StepperConfig c{};
    c.stepsPerRev         = rev;
    c.pattern             = pattern;
    c.accel               = half ? k28byjHalfStepAccel : k28byjFullStepAccel;
    c.accelN              = k28byjAccelN;
    c.home                = HomeMode::SENSOR;
    c.sensor.maxSeekSteps = rev + rev / 8;   // any start reaches the sensor, with a margin
    c.maxPos              = (int32_t)rev;
    c.wrap                = true;
    c.rangeSteps          = 0;               // no mechanical stop
    c.homeStepUs          = half ? k28byjFullStepHomeUs / 2 : k28byjFullStepHomeUs;
    c.releaseAfterMs      = k28byjReleaseAfterMs;
    return c;
}

/**
 * @brief Non-blocking instrument-gauge stepper driven through PinRef coils.
 */
class StepperMotor : public MotorDriver {
public:
    /**
     * @brief Construct a stepper over four coil pins.
     * @param c1..c4     Coil PinRefs — c1/c2 drive one coil, c3/c4 the other. GPIO, one MCP23017
     *                   port, or one ShiftBus's '595s (writeDeferred() stages the frame bits
     *                   and one transfer() publishes all four — an atomic coil flip).
     *                   Swap c1↔c2 (or c3↔c4) to reverse direction. For a 28BYJ-48 on a ULN2803
     *                   pass IN1, IN3, IN2, IN4.
     * @param cfg        Per-instance configuration (copied; cfg.accel must outlive this).
     * @param homeSense  Home-sensor PinRef for HomeMode::SENSOR (NC default for STALL).
     * @param sleepEn    Optional driver ~SLEEP/enable PinRef, driven HIGH in configure().
     */
    StepperMotor(PinRef c1, PinRef c2, PinRef c3, PinRef c4, const StepperConfig& cfg,
                 PinRef homeSense = PinRef(), PinRef sleepEn = PinRef());

    void    configure() override;            ///< coils OUTPUT, ~SLEEP HIGH, sensor INPUT; energise unless releaseAfterMs is set.
    void    home() override;                 ///< blocking homing (STALL or SENSOR), then park.
    void    moveTo(int32_t pos) override;    ///< retarget (clamp/wrap + deadband); non-blocking.
    void    update() override;               ///< at most one step toward the target if due; auto-recal; coil release.
    int32_t position() const override;       ///< current step (wrapped to 0..stepsPerRev if wrap).

    /** @brief True once homing has completed successfully (false if a SENSOR seek aborted). */
    bool homed() const { return _homed; }

#ifdef STEPPERMOTOR_TEST
    void    debugAdvance()            { advance(); }             ///< force one engine step (no micros gate)
    int32_t debugCurrentStep() const  { return _currentStep; }
    int32_t debugTargetStep() const   { return _targetStep; }
    uint16_t debugVel() const         { return _vel; }
    uint16_t debugMicroDelay() const  { return _microDelay; }
    bool    debugStopped() const      { return _stopped; }
    bool    debugSensorAsserted() const { return sensorAsserted(false); }
    void    debugSetSensorOverride(int8_t level) { _sensorOverride = level; } ///< -1 pin, 0/1 forced
    void    debugSetCurrentStep(int32_t s) { _currentStep = s; }  ///< plant a position to detect a re-zero
    bool    debugCoilsOk() const { return _coilsOk; }             ///< false = coil placement refused
    void    debugHoldStep()           { _time0 = micros(); }      ///< put off the next step by one step time
    uint8_t debugCoils() const { return _debugCoils; }            ///< last coil bits written, c1 = bit 0
    int32_t debugShaft() const { return _debugShaft; }            ///< steps really taken; never re-zeroed
    void    debugSetShaft(int32_t s) { _debugShaft = s; }         ///< turn the simulated shaft by hand
    /** @brief Simulate a home magnet: asserted while the shaft is in [from, to) of each @p period steps. */
    void    debugSetSensorZone(int32_t from, int32_t to, int32_t period) {
        _zoneFrom = from; _zoneTo = to; _zonePeriod = period;
    }
#endif

private:
    // collaborators / config (plain // — EXTRACT_PRIVATE NO, not in API docs)
    PinRef       _coil[4];        // coil pins
    PinRef       _homeSense;      // home sensor (NC if unused)
    PinRef       _sleepEn;        // driver enable / ~SLEEP (NC if unused)
    StepperConfig _cfg;           // copied config (accel table referenced, not owned)
    uint16_t     _maxVel;         // last accel threshold = top speed gate

    // motion state (SwitecX25 model)
    int32_t      _currentStep;    // absolute step position
    int32_t      _targetStep;     // commanded target
    uint16_t     _vel;            // accel-steps proxy for velocity
    int8_t       _dir;            // +1 / -1 / 0
    bool         _stopped;        // true when settled at target
    uint8_t      _state;          // coil-state index (0..stateCount-1)
    uint16_t     _microDelay;     // delay until next step, µs
    uint32_t     _time0;          // micros() at last step
    bool         _homed;          // homing succeeded

    // auto-recal
    uint32_t     _lastRecalMs;    // millis() of last recal
    uint32_t     _recalAssertMs;  // millis() when the sensor asserted (debounce latch)
    int32_t      _recalEdgeStep;  // _currentStep at that moment
    bool         _recalPending;   // a pass in the homing direction is being timed
    bool         _recalClear;     // sensor read clear last time, so an assert now is a real edge

    // coil release
    uint32_t     _settledMs;      // millis() when the motor came to rest
    bool         _released;       // coils are off

    int8_t       _sensorOverride; // -1 = read pin; 0/1 = forced (test seam)
    bool         _coilsOk;        // false = coils not on one MCP port; refuse to drive
#ifdef STEPPERMOTOR_TEST
    uint8_t      _debugCoils = 0; // last coil bits written
    int32_t      _debugShaft = 0; // steps taken since construction
    int32_t      _zoneFrom = 0, _zoneTo = 0, _zonePeriod = 0;  // simulated magnet; period 0 = none
#endif

    // helpers
    void     writeCoils(uint8_t mask);     // put one bit per coil on the pins, as one change
    void     writeIO();                    // energise coils for _state
    void     releaseCoils();               // all coils off
    void     wake();                       // start moving from rest; re-energises released coils
    void     settle();                     // note the moment the motor came to rest
    void     serviceRelease();             // coils off once at rest for releaseAfterMs
    void     serviceRecal();               // correct the position on a sensor pass
    uint16_t homeStepUs() const;           // homing step time, default resolved
    void     stepOnce(bool up);            // one detent in a direction
    void     advance();                    // SwitecX25 accel/step kernel
    bool     sensorAsserted(bool live) const; // single read through activeLow; live=true → bypass cache
    bool     coilsShareOnePort() const;    // all 4 coils direct GPIO, or one MCP chip+port
    bool     sensorSteady(bool asserted) const; // sensor reads this way for debounceMs
    bool     seekHomeBlocking();           // step toward sensor until confirmed or maxSeekSteps
    bool     backOffSensorBlocking();      // step away until the sensor releases, plus a margin
    void     runToStopBlocking();          // advance() + delay until stopped (homing/park moves)
};

} // namespace OpenSkyhawk

#endif // ARDUINO_ARCH_STM32
