# StepperMotor — Technical Specification

**Status:** Done
**FirmwarePlan ref:** `FirmwarePlan/05-panelgroup-api.md#switecx25output-new`, `FirmwarePlan/08-hardware-firmware-contracts.md#drv8833pw--sleep-pin-contract`
**Depends on:** `PanelGroup.md`, `PinRef.md`, `Drivers/MotorDriver.md`
**GitHub:** #122, #228 (28BYJ-48; bench values pending #436)

---

## Responsibility

A `MotorDriver` for instrument gauge steppers. Drives four coils through `PinRef`, so the coils
may be native STM32 GPIO, an MCP23017 expander **or** ShiftBus '595 outputs with no code change. The motion engine is the
integer (no-FPU) table-driven trapezoidal accel/decel ported from Guy Carpenter's **SwitecX25**
library. Owns homing (mechanical stop or digital sensor), an anti-jitter deadband, continuous-rotation
wrap, and optional sensor auto-recalibration.

Does **not** decode DCS-BIOS or map values — that is `NeedleGauge`'s job. Does **not** self-register
on the OutputBase list — it is ticked by its owning control.

One drive profile (`SWITEC_6STATE`) covers the air-core family on hand: **X27.589 / VID-29 / BKA-30
are the same motor electrically.** A coil that runs reversed is corrected by swapping two constructor
pins (the AHN "BKA-30 reorder"), **not** a separate profile.

The **28BYJ-48** geared stepper runs from `FULL_4STATE` or `UNIPOLAR_HALFSTEP` through a ULN2803, set up
by `make28byjConfig()` (#228). It has no mechanical stop, so it homes with a sensor. **Any motor that can
turn past a full circle must home with a sensor**, an X27 with its stop removed included: STALL homing
only works against a stop.

---

## File Layout

```
Firmware/Libraries/PanelGroup/
└── Drivers/StepperMotor/StepperMotor.{h,cpp}
```

No new 3rd-party dependency (own PinRef stepping) — so it stays inside PanelGroup, safe under the
`deep+` LDF, and adds **0 bytes** to nodes that don't instantiate it (verified flash-Δ on
`Center_Armament`).

### Test project — `Firmware/Tests/StepperMotor/`

| Scenario | Type | Verifies |
|---|---|---|
| `motion_profile` | CI | accel ramp up→down, top-speed clamp, **stop-at-target no overshoot**, triangular short move, reversal |
| `home_stall`     | CI | STALL homing → `homed()`, parks at `parkPosition` |
| `home_sensor`    | CI | active-LOW/HIGH polarity, `maxSeekSteps` abort (no hang), a sensor that never releases aborts, successful home+park |
| `home_zone`      | CI | the same zero from every start, inside a magnet zone wider than the back-off margin included, seeking either way (#228) |
| `deadband`       | CI | sub-deadband target changes ignored |
| `wrap`           | CI | continuous-rotation shortest signed path; `position()` wraps |
| `full_turn`      | CI | with `wrap` + `autoRecal`, X27 and 28BYJ-48: whole turns both ways stop on target, lost steps are recovered on the next pass, a correction that lands after stopping, travel past one turn without `wrap`, at most one step per `update()` (#228) |
| `step_pattern`   | CI | every pattern reaches target; the half-step coil order, and that it contains the full-step one |
| `coil_release`   | CI | `releaseAfterMs`: off before homing, at rest and after a failed home; back on before the first step; 0 never releases (#228) |
| `geared_config`  | CI | `make28byjConfig` step counts at compile time; travel and loops beyond 16 bits (#228) |
| `config_defaults`| CI | `StepperConfig` defaults; `makeX27Config` = defaults + its arguments; a by-name initialiser changes only what it names (#295) |
| `recal_guard`    | CI | auto-recal needs `homed()` **and** a sensor asserted continuously for `sensor.debounceMs`; a mid-window glitch restarts the wait; a motor resting on the sensor is left alone |
| `coil_port_check`| CI | coils split across MCP ports/chips are refused and stay inert; one port — or all direct GPIO — is accepted |
| `bringup`        | bench | sweep a real X27 on 4 GPIO at 3.3 V |
| `mcp23017`       | bench | coils on an MCP23017 expander |
| `cal_steps_per_rev` | bench | empirical steps/rev via a zero sensor (AHN method) |
| `motor_compat`   | bench | X27 / VID-29 / BKA-30 all on the one profile |
| `accuracy_sweep` | bench | step-rate envelope + missed-step / re-home drift |
| `bench_28byj_gpio`, `bench_28byj_sr` | bench | 28BYJ-48 measurements for #436, driving the coils directly; steps in `tests/bench_28byj/README.md` |
| `bench_28byj_recal` | bench | the driver on a real 28BYJ-48: whole turns with `autoRecal` (#436) |

CI scenarios are deterministic via `-DSTEPPERMOTOR_TEST` accessors (`debugAdvance()`,
`debugCurrentStep()`, `debugVel()`, `debugMicroDelay()`, `debugStopped()`, `debugSensorAsserted()`,
`debugSetSensorOverride()`, `debugSetCurrentStep()`, `debugCoilsOk()`, `debugCoils()`, `debugHoldStep()`,
and the simulated shaft and magnet: `debugShaft()`, `debugSetShaft()`, `debugSetSensorZone()`) — driven
with NC coils, no motor required.

---

## Public API

```cpp
namespace OpenSkyhawk {

enum class HomeMode    : uint8_t { STALL, SENSOR };                 // ABSOLUTE = backlog
enum class StepPattern : uint8_t { SWITEC_6STATE, FULL_4STATE, UNIPOLAR_HALFSTEP };

struct AccelPoint { uint16_t stepThreshold; uint16_t delayUs; };    // SwitecX25 (cumstep → delay)
struct HomeSensor { bool activeLow; uint8_t debounceMs; uint32_t maxSeekSteps; };

extern const AccelPoint kSwitecDefaultAccel[5];   // {20,3000},{50,1500},{100,1000},{150,800},{300,600}
constexpr uint8_t       kSwitecDefaultAccelN = 5;

// Every field defaulted to the X27 / VID-29 / BKA-30 family (#295): a sketch names only what differs,
// `{ .maxPos = 960, .rangeSteps = 960 }`. Fields are only ever appended, each with a default — a
// positional initialiser that stops early gets the defaults for the rest.
struct StepperConfig {
    uint32_t          stepsPerRev       = 1080;                  // of the driven part, gears included; X27/BKA datasheet, 1/3°/step; calibrate (cal_steps_per_rev)
    StepPattern       pattern           = StepPattern::SWITEC_6STATE;
    const AccelPoint* accel             = kSwitecDefaultAccel;   // last delayUs = top speed
    uint8_t           accelN            = kSwitecDefaultAccelN;
    HomeMode          home              = HomeMode::STALL;
    bool              homeSeekClockwise = false;
    HomeSensor        sensor            = { true, 5, 2000 };     // SENSOR only
    int32_t           homePosition      = 0;                     // step index at the home reference
    int32_t           parkPosition      = 0;                     // rest position after homing
    int32_t           minPos            = 0;                     // moveTo clamp (ignored if wrap)
    int32_t           maxPos            = 945;                   //   … default = rangeSteps
    bool              wrap              = false;                 // continuous-rotation, shortest path
    uint8_t           deadband          = 1;
    bool              autoRecal         = false;
    uint32_t          recalDebounceMs   = 0;
    uint32_t          rangeSteps        = 945;                   // stop-to-stop = STALL home distance; X27.589 ~315°; 0 → stepsPerRev
    uint16_t          homeStepUs        = 0;                     // homing seek µs/step; 0 → 2000 (≈ 500 steps/s); keep under ~774 steps/s
    uint32_t          releaseAfterMs    = 0;                     // coils off after this long at rest; 0 = never (required for X27)
};

// Factory for the common case: the defaults plus the gauge's travel. Anything else — a BKA-30's
// range, a different step count — is written by name instead.
StepperConfig makeX27Config(int32_t homePosition, int32_t parkPosition, int32_t minPos, int32_t maxPos,
                            HomeMode home = HomeMode::STALL);

// 28BYJ-48 with a home sensor. The ratio is motor turns per turn of the driven part, as a formula:
// 40.0/30.0. constexpr, so a const config costs no floating-point code on the chip.
constexpr StepperConfig make28byjConfig(double motorTurnsPerTurn = 1.0,
                                        StepPattern pattern = StepPattern::FULL_4STATE);

class StepperMotor : public MotorDriver {
public:
    StepperMotor(PinRef c1, PinRef c2, PinRef c3, PinRef c4, const StepperConfig& cfg,
                 PinRef homeSense = PinRef(), PinRef sleepEn = PinRef());
    void    configure() override;   void home() override;
    void    moveTo(int32_t) override; void update() override;
    int32_t position() const override;
    bool    homed() const;
};

} // namespace OpenSkyhawk
```

---

## Key Data Structures

- **`AccelPoint[]` accel table** — the tuning knob. `vel` (steps under acceleration since rest) indexes
  it; the matching `delayUs` is the inter-step delay. Last `delayUs` sets top speed. The three air-core
  motors share `kSwitecDefaultAccel`; a higher-torque geared motor gets its own (gentler) table.
- **Coil state tables** (private): `SWITEC_6STATE = {0x9,0x1,0x7,0x6,0xE,0x8}`,
  `FULL_4STATE = {0x5,0x6,0xA,0x9}`, `UNIPOLAR_HALFSTEP = {0x5,0x4,0x6,0x2,0xA,0x8,0x9,0x1}`. Bit *i*
  (LSB-first) drives coil *i*. The half-step table is the full-step one with a single-coil state between
  each pair, so both use the same wiring and direction. On a ULN2803, c1..c4 are **IN1, IN3, IN2, IN4**:
  c1/c2 are the two halves of one winding.
- **28BYJ-48 bench values** (`k28byj…`, `StepperMotor.h`): accel tables, homing rate and release time sit
  in one block and are **not measured yet**. #436 replaces them. The step count (2,037.886 per motor
  turn) is exact, from the gearbox tooth counts.

---

## Implementation Notes

### Motion engine (ported from `SwitecX25::advance`)

`update()` is the non-blocking gate: `if (!stopped && micros()-t0 ≥ microDelay) advance()`. `advance()`
steps one detent toward the target, then adjusts `vel`:
`if (stepsToTarget < vel) vel--` (decelerate into the target) `else if (vel < maxVel) vel++`
(accelerate) `else` cruise; moving away → `vel--`. `vel` then indexes the accel table for the next
delay. Integer-only — no FPU. Per SwitecX25, the needle may dither ≤1–2 steps onto the target before
settling exactly (`currentStep == targetStep && vel == 0`).

### Homing (reduced speed for accuracy)

Both modes seek at `homeStepUs` per step (0 → library default 2000 µs ≈ 500 steps/s). The rate must
stay under the motor's start-stop rate (~774 steps/s for the X27 family) or the seek slips.

- **STALL** — step into the mechanical end-stop `rangeSteps + rangeSteps/8` times (the mechanical
  stop-to-stop range plus a 1/8 margin, which seats from any start), set `pos = homePosition`. No
  sensor. Driving the range rather than a full revolution matters: over-driving a stop-limited gauge
  by the rev/range difference grinds the seated rotor and desyncs it, so the zero lands differently
  each home. `rangeSteps == 0` falls back to `stepsPerRev` (legacy positional configs).
- **SENSOR** (two-pass, à la AHN) — seek `homeSeekClockwise` until the debounced read asserts (at once if
  the motor starts on the sensor), back off until it **releases** plus 40 steps, then seek again. The
  second pass always meets the same edge in the same direction, so a wide magnet zone and a start on the
  magnet give the same zero (#228). That edge becomes `homePosition`; then move to `parkPosition`.
  `maxSeekSteps` bounds both seeks and the back-off, so a sensor that never asserts, or never releases,
  gives `homed() == false` and no hang.
  **Sensor-agnostic:** micro switch / reed / hall / opto all reduce to one debounced level read;
  `activeLow` sets polarity. The home sensor may be on **native GPIO or an MCP23017** — blocking homing
  reads it via `PinRef::readLive()` (a fresh I2C read on MCP, because `loop()` isn't refreshing the cache
  yet during `setup()`); auto-recal in `update()` uses the cached `read()` (the ~20 ms poll keeps it fresh).

### Coil drive & MCP23017

`writeIO()` sets the four coils with `PinRef::writeDeferred()` — immediate for native GPIO,
cache-only for MCP23017 — then calls `PanelGroup::flushExpanderWrites()`, which pushes **one
`writePort()` per dirty port**. One step is therefore one I2C transaction (8 per-pin writes → 1)
and the whole coil pattern changes at once: ≈ 490 steps/s on a 400 kHz bus. Quantify per board with
`accuracy_sweep`.

**Single-port coil contract (#137).** That atomicity only holds while all four coils sit on one MCP
port. Split across two ports — or two chips — the flush becomes two transactions and the pattern is
half-applied in between: shoot-through and lost steps. `configure()` checks the placement first,
via `PinRef::isMcp()` / `PinRef::sameMcpPortAs()` (the backend union is private, so the comparison
lives in `PinRef`):

- no MCP coils at all — four direct GPIO, or NC in tests → **accepted**; a GPIO write is never
  deferred, so it cannot split.
- all four MCP on the same chip *and* the same port → **accepted**.
- anything else — a mixed GPIO/MCP set, two ports, two chips → **refused**: logged on DiagSerial
  (`[STEP] coils are not on one MCP23017 port — motor disabled`), coils are not configured as
  outputs, and `update()` returns immediately so the motor stays inert instead of stepping
  erratically. Same "log and disable" precedent as `Dimmer::configure()` — a silently erratic gauge
  is worse than a dead one. `debugCoilsOk()` reads the verdict.

### Other

- **moveTo** clamps to `[minPos, maxPos]` (or computes the shortest signed path when `wrap`), then
  applies `deadband` (ignore target changes within N steps of the current target — anti-jitter).
- **auto-recal** — when `autoRecal` is set, passing the home sensor corrects accumulated step error and the
  move continues. All of it runs in `update()` without blocking (#137, #228):
  1. **`homed()` is true.** After an aborted home the count means nothing.
  2. **The sensor goes from clear to asserted while the motor moves in the homing direction.** That is the
     edge homing used; the zone's other edge is a zone's width away. A motor resting on the sensor is never
     corrected.
  3. **It then stays asserted for `sensor.debounceMs`.** The count at the edge is remembered, so the wait
     adds no error. A clear read drops the pass. `sensorSteady()` busy-waits, so only homing uses it.
  4. **`recalDebounceMs` has elapsed since the last recal.**

  The correction is the count at the edge minus `homePosition`, **taken within one turn**:
  `_currentStep` and `_targetStep` both keep counting past a full turn, and zeroing only the first left the
  motor chasing a target it never reached. On an MCP23017 the cached read can be ~20 ms old, so a sensor
  used for auto-recal belongs on GPIO or a ShiftBus input.
- **coil release** — with `releaseAfterMs` set, all four coils go off once the motor has rested that long.
  They are also off from `configure()` until `home()`, and after a failed home, when `moveTo()` no
  longer moves the motor. A released motor first
  energises the state it stopped on for one slow step time, then steps. **Leave it 0 for the X27 family.**
- **stepping rate** — `update()` takes at most one step per call, so a long move never holds up the node's
  loop. Only `home()` blocks, at start-up.
- **`sleepEn`** (optional) is driven HIGH in `configure()` to enable a driver IC's `~SLEEP`/enable;
  NC for bare air-core drive at 3.3 V.

---

## Dependencies

| Dependency | Source | Notes |
|---|---|---|
| PanelGroup | `Firmware/Libraries/PanelGroup` | `PinRef`, MCP23017 write/read cache |
| MotorDriver | `PanelGroup/Drivers/MotorDriver` | abstract base |

No external stepper library — the SwitecX25 *algorithm* is ported (BSD-2), not its code, because the
stock library does direct GPIO `digitalWrite` and cannot target an MCP23017.
