// StepperMotor — 28BYJ-48 bench measurements (#436: one 12 V motor + one home sensor)
//
// Measures what the 28BYJ-48 driver config and board need: coil current, highest step rate without
// lost steps, steps per output turn, home repeatability, gear play and coil state at power-up.
// Drives the coils itself, not through StepperMotor, to keep library behaviour out of the
// measurements. bench_28byj_recal checks the library driver.
//
// Wiring, steps and pass criteria: README.md beside this file. READ THE MOTOR LABEL FIRST (12 V).
//
// Two builds: bench_28byj_gpio (coils on PA0/PA1/PA4/PA5) and bench_28byj_sr (coils on a 74HC595,
// with its /OE on PB0). Commands over DiagSerial (PA9/PA10, 115200, newline). Any key stops a run
// and switches the coils off.

#include <Arduino.h>
#include <PanelGroup.h>   // unused; pulls in the SPI/Wire headers the library dependencies need
#include <STM32Board.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>

// ── Wiring ────────────────────────────────────────────────────────────────────
static constexpr uint32_t SENSE_PIN = PB1;   // A3144 output, 10 k to 3.3 V, LOW = magnet present

#ifdef BENCH_COILS_SR
static constexpr uint32_t SR_SCK = PB3, SR_MOSI = PB5, SR_LATCH = PB9;   // the J_SR pins
static constexpr uint32_t SR_OE  = PB0;                                  // 10 k pull-up on the wire
#else
static constexpr uint32_t COIL_PIN[4] = { PA0, PA1, PA4, PA5 };          // IN1..IN4
#endif

// ── Starting values. Every one is an assumption until this test has run. ──────
static constexpr float    MOTOR_STEPS   = 2037.886f; // full steps per motor output turn (gear maths)
static constexpr float    SLOW_RATE     = 200.0f;    // full steps/s for seeking and measuring
static constexpr float    ACCEL         = 800.0f;    // full steps/s^2
static constexpr uint32_t BOOT_WINDOW   = 5000;      // ms with the outputs untouched after reset
static constexpr uint32_t MAX_HOLD_S    = 900;
static constexpr uint8_t  SENSE_STABLE  = 3;         // equal reads, one per step, before an edge counts
// A slipping rotor falls back a whole coil cycle, 4 full steps. The tolerance must stay below that.
static constexpr float    LOSS_TOL      = 3.0f;      // full steps

// Bit 0 = IN1 … bit 3 = IN4
static const uint8_t FULL_TBL[4] = { 0x3, 0x6, 0xC, 0x9 };
static const uint8_t HALF_TBL[8] = { 0x1, 0x3, 0x2, 0x6, 0x4, 0xC, 0x8, 0x9 };

static Uart& out = STM32Board::diagSerial();

static bool    gHalf    = false;
static float   gGear    = 1.0f;    // motor turns per turn of the part that carries the magnet
static uint8_t gState   = 0;
static int32_t gCount   = 0;       // commanded steps, + = forward
static bool    gAborted = false;

static bool     gSense     = false;   // filtered sensor state, true = magnet present
static uint8_t  gSenseRun  = 0;
static int32_t  gEdgeAt    = 0;       // gCount where the present filtered state began
static uint16_t gAsserts   = 0;       // rising "magnet present" edges seen

static float perFull()  { return gHalf ? 2.0f : 1.0f; }         // steps per full step
static float slowRate() { return SLOW_RATE * perFull(); }
static float stepsPerTurn() { return MOTOR_STEPS * gGear * perFull(); }

// ── Coils ─────────────────────────────────────────────────────────────────────
static void writeCoils(uint8_t mask) {
#ifdef BENCH_COILS_SR
    for (int8_t b = 7; b >= 0; b--) {               // MSB first: bit n lands on Qn
        digitalWrite(SR_MOSI, (mask >> b) & 1);
        digitalWrite(SR_SCK, HIGH);
        digitalWrite(SR_SCK, LOW);
    }
    digitalWrite(SR_LATCH, HIGH);
    digitalWrite(SR_LATCH, LOW);
#else
    for (uint8_t i = 0; i < 4; i++) digitalWrite(COIL_PIN[i], (mask >> i) & 1);
#endif
}

static void coilsOff() { writeCoils(0); }
static void coilsOn()  { writeCoils(gHalf ? HALF_TBL[gState] : FULL_TBL[gState]); }

static void coilsBegin() {
#ifdef BENCH_COILS_SR
    // Order matters: latch zeros while /OE is still pulled up, and only then enable the outputs.
    pinMode(SR_SCK, OUTPUT);   digitalWrite(SR_SCK, LOW);
    pinMode(SR_MOSI, OUTPUT);  digitalWrite(SR_MOSI, LOW);
    pinMode(SR_LATCH, OUTPUT); digitalWrite(SR_LATCH, LOW);
    coilsOff();
    digitalWrite(SR_OE, LOW);
    pinMode(SR_OE, OUTPUT);
#else
    for (uint8_t i = 0; i < 4; i++) { digitalWrite(COIL_PIN[i], LOW); pinMode(COIL_PIN[i], OUTPUT); }
#endif
}

// ── Sensor ────────────────────────────────────────────────────────────────────
static bool senseRaw() { return digitalRead(SENSE_PIN) == LOW; }

static void senseSync() { gSense = senseRaw(); gSenseRun = 0; gEdgeAt = gCount; }

// One read per step. An edge counts after SENSE_STABLE equal reads and is dated to the first one.
static void senseTick(int8_t dir) {
    if (senseRaw() == gSense) { gSenseRun = 0; return; }
    if (++gSenseRun < SENSE_STABLE) return;
    gSense    = !gSense;
    gSenseRun = 0;
    gEdgeAt   = gCount - dir * (SENSE_STABLE - 1);
    if (gSense) gAsserts++;
}

// ── Motion ────────────────────────────────────────────────────────────────────
static bool aborted() {
    if (!gAborted && out.available()) {
        while (out.available()) out.read();
        gAborted = true;
        coilsOff();
        out.println(F("!! stopped, coils off"));
    }
    return gAborted;
}

static void stepOnce(int8_t dir) {
    const uint8_t n = gHalf ? 8 : 4;
    gState = (uint8_t)((gState + n + dir) % n);
    gCount += dir;
    coilsOn();
}

// Move n steps in dir with a trapezoid up to rate. until: 0 = all steps, 1 = stop when the magnet
// appears, 2 = when it leaves. Steps run on an absolute schedule, so work done between them doesn't
// slow the motor. Returns true if it finished (or found its edge).
static bool run(int32_t n, int8_t dir, float rate, uint8_t until = 0) {
    const float v0    = rate < slowRate() ? rate : slowRate();
    const float accel = ACCEL * perFull();
    float v = v0;
    coilsOn();
    // One slow step time before the first step: a rotor at rest first has to line up with the coils.
    uint32_t next = micros() + (uint32_t)(1000000.0f / v0);
    for (int32_t i = 0; i < n; i++) {
        if (aborted()) return false;
        while ((int32_t)(micros() - next) < 0) {}
        stepOnce(dir);
        senseTick(dir);
        if ((until == 1 && gSense) || (until == 2 && !gSense)) return true;

        const float brake = sqrtf(v0 * v0 + 2.0f * accel * (float)(n - i - 1));
        v += accel / v;
        if (v > rate)  v = rate;
        if (v > brake) v = brake;
        next += (uint32_t)(1000000.0f / v);
    }
    return until == 0;
}

// Forward to the edge where the magnet appears, always from clear of it. False = none found.
static bool seekEdge(int32_t& edge) {
    const int32_t limit = (int32_t)(stepsPerTurn() * 1.3f);
    if (gSense && !run(limit, +1, slowRate(), 2)) return false;
    if (!run(limit, +1, slowRate(), 1)) return false;
    edge = gEdgeAt;
    return true;
}

static bool needEdge(int32_t& edge) {
    senseSync();
    if (seekEdge(edge)) return true;
    if (!gAborted) out.println(F("FAIL: no magnet edge in 1.3 turns. Check the sensor, the magnet side, and geared/direct"));
    return false;
}

static void rest() { delay(200); }

// ── Tests ─────────────────────────────────────────────────────────────────────
static void doHold(uint8_t mask, uint32_t sec) {
    if (sec > MAX_HOLD_S) sec = MAX_HOLD_S;
    out.print(F("coils on, mask 0x")); out.print(mask, HEX);
    out.print(F(", ")); out.print(sec); out.println(F(" s. Any key stops."));
    writeCoils(mask);
    const uint32_t t0 = millis();
    while (millis() - t0 < sec * 1000UL) if (aborted()) return;
    coilsOff();
    out.println(F("coils off"));
}

// Steps per turn, from the first to the last edge, so rounding of one edge is spread over all turns.
static void doTurns(uint8_t turns) {
    int32_t first, e, prev;
    if (!needEdge(first)) return;
    prev = first;
    for (uint8_t i = 1; i <= turns; i++) {
        if (!seekEdge(e)) { if (!gAborted) out.println(F("FAIL: edge lost")); return; }
        out.print(F("turn ")); out.print(i); out.print(F(": ")); out.println(e - prev);
        prev = e;
    }
    coilsOff();
    out.print(F("RESULT steps/turn = ")); out.print((float)(prev - first) / turns, 3);
    out.print(F("   expected "));         out.println(stepsPerTurn(), 3);
}

// Width of the magnet zone, and gear play plus sensor hysteresis (the sensor can't separate the two,
// so this is an upper bound; read the pointer for play alone).
static void doZone() {
    int32_t on, e;
    if (!needEdge(on)) return;
    const int32_t limit = (int32_t)stepsPerTurn();
    const int32_t past  = (int32_t)(stepsPerTurn() / 10);
    if (!run(limit, +1, slowRate(), 2)) return;
    e = gEdgeAt;
    const float midF = (on + e) / 2.0f;
    out.print(F("RESULT zone forward = ")); out.print(e - on);
    out.print(F(" steps = ")); out.print((e - on) * 360.0f / stepsPerTurn(), 2); out.println(F(" deg"));
    if (!run(past, +1, slowRate())) return;
    rest();
    if (!run(limit, -1, slowRate(), 1)) return;
    const int32_t bOn = gEdgeAt;
    if (!run(limit, -1, slowRate(), 2)) return;
    const float midB = (bOn + gEdgeAt) / 2.0f;
    out.print(F("RESULT play + hysteresis = ")); out.print(midF - midB, 1);
    out.print(F(" steps = ")); out.print((midF - midB) * 360.0f / stepsPerTurn(), 2); out.println(F(" deg (upper bound)"));
    coilsOff();
}

// Repeated homes from different starting points. Each edge is compared with the whole number of
// turns since the first, so the spread is the sensor's repeatability, not the turn length.
static void doHome(uint8_t times) {
    int32_t first, e;
    if (!needEdge(first)) return;
    float lo = 0, hi = 0;
    const float turn = stepsPerTurn();
    for (uint8_t i = 1; i <= times; i++) {
        if (!run((int32_t)(turn * (0.12f + 0.07f * (i % 10))), -1, slowRate())) return;
        coilsOff(); rest();
        senseSync();
        if (!seekEdge(e)) { if (!gAborted) out.println(F("FAIL: edge lost")); return; }
        const float d   = (float)(e - first);
        const float err = d - roundf(d / turn) * turn;
        if (err < lo) lo = err;
        if (err > hi) hi = err;
        out.print(F("home ")); out.print(i); out.print(F(": ")); out.println(err, 1);
    }
    coilsOff();
    out.print(F("RESULT home spread = ")); out.print(hi - lo, 1);
    out.print(F(" steps = ")); out.print((hi - lo) * 360.0f / turn, 2); out.println(F(" deg"));
}

// One run at a rate, then a slow seek. Every passing of the magnet is counted too, so a loss of
// exactly one turn can't hide. Returns 1 = clean, 0 = lost steps, -1 = stopped or no sensor.
static int8_t tryRate(float rate, float turns, float tol) {
    int32_t a, b;
    if (!needEdge(a)) return -1;
    coilsOn(); rest();
    gAsserts = 0;
    if (!run((int32_t)(stepsPerTurn() * turns), +1, rate)) return -1;
    rest();
    const float turn = stepsPerTurn();
    const bool found = seekEdge(b);
    if (gAborted) return -1;
    const int32_t whole = (int32_t)roundf((b - a) / turn);
    const float   err   = (b - a) - whole * turn;
    const bool    ok    = found && fabsf(err) <= tol && gAsserts == (uint16_t)whole;
    out.print(rate, 0); out.print(F(" steps/s: "));
    if (!found) out.print(F("no edge (stalled)"));
    else { out.print(F("off by ")); out.print(err, 1); out.print(F(", passes ")); out.print(gAsserts);
           out.print('/'); out.print(whole); }
    out.println(ok ? F("  ok") : F("  LOST STEPS"));
    return ok ? 1 : 0;
}

static void doLadder(float from, float to, float by, float turns, float tol) {
    float best = 0;
    for (float r = from; r <= to + 0.5f; r += by) {
        const int8_t res = tryRate(r, turns, tol);
        if (res < 0) return;
        if (res == 0) break;
        best = r;
    }
    coilsOff();
    out.print(F("RESULT highest clean rate = ")); out.print(best, 0);
    out.println(gHalf ? F(" half steps/s") : F(" full steps/s"));
}

// ── Commands ──────────────────────────────────────────────────────────────────
static void help() {
    out.println(F("full | half            step pattern"));
    out.println(F("direct | geared        which dial is fitted (gear 1 | gear 0.5)"));
    out.println(F("gear G                 any other setup: motor turns per dial turn"));
    out.println(F("coil N [s]             hold one coil, 1..4"));
    out.println(F("hold [s]               hold two coils (worst case)"));
    out.println(F("spin TURNS RATE        motor turns, minus = backward"));
    out.println(F("sense                  sensor level for 10 s"));
    out.println(F("turns [N]              steps per turn"));
    out.println(F("zone                   magnet zone and play"));
    out.println(F("home [N]               home repeatability"));
    out.println(F("rate FROM TO BY [T] [TOL]  speed ladder, T dial turns per rate, TOL full steps"));
    out.println(F("off                    coils off"));
}

static void sense() {
    const uint32_t t0 = millis();
    bool last = !senseRaw();
    while (millis() - t0 < 10000 && !aborted()) {
        if (senseRaw() != last) { last = !last; out.println(last ? F("magnet") : F("clear")); delay(5); }
    }
}

static void command(char* line) {
    char* arg[6] = {};
    uint8_t n = 0;
    for (char* t = strtok(line, " "); t && n < 6; t = strtok(nullptr, " ")) arg[n++] = t;
    if (!n) return;
    auto num = [&](uint8_t i, float dflt) { return i < n ? (float)atof(arg[i]) : dflt; };
    auto is  = [&](const char* s) { return strcmp(arg[0], s) == 0; };
    gAborted = false;

    if      (is("full") || is("half")) { gHalf = is("half"); gState = 0; coilsOff(); }
    else if (is("direct")) gGear = 1.0f;
    else if (is("geared")) gGear = 0.5f;
    else if (is("gear") && num(1, 0) > 0) gGear = num(1, 1);
    else if (is("coil") && num(1, 0) >= 1 && num(1, 0) <= 4)
        doHold((uint8_t)(1u << ((uint8_t)num(1, 1) - 1)), (uint32_t)num(2, 30));
    else if (is("hold")) doHold(0x3, (uint32_t)num(1, 30));
    else if (is("spin") && n == 3 && num(2, 0) >= 1) {
        const float t = num(1, 0) * MOTOR_STEPS * perFull();
        run((int32_t)fabsf(t), t < 0 ? -1 : +1, num(2, slowRate()));
        coilsOff();
    }
    else if (is("sense")) sense();
    else if (is("turns") && num(1, 5) >= 1) doTurns((uint8_t)num(1, 5));
    else if (is("zone"))  doZone();
    else if (is("home") && num(1, 10) >= 1) doHome((uint8_t)num(1, 10));
    else if (is("rate") && n >= 4 && num(1, 0) >= 1 && num(3, 0) >= 1)
        doLadder(num(1, 0), num(2, 0), num(3, 0), num(4, 4), num(5, LOSS_TOL) * perFull());
    else if (is("off")) {}
    else { help(); }
    coilsOff();

    out.print(F("[")); out.print(gHalf ? F("half") : F("full"));
    out.print(F(", gear ")); out.print(gGear, 3);
    out.print(F(", ")); out.print(stepsPerTurn(), 2); out.println(F(" steps/turn] >"));
}

void setup() {
    STM32Board::setDebug(true);
    STM32Board::begin();
    pinMode(SENSE_PIN, INPUT);
    out.println(F("=== 28BYJ-48 bench (#436) ==="));
    out.println(F("Outputs untouched for 5 s: read the motor current NOW (expect zero)"));
    delay(BOOT_WINDOW);
    coilsBegin();
    out.println(F("Outputs driven, coils off: current must be zero"));
    help();
}

void loop() {
    static char    buf[64];
    static uint8_t len = 0;
    while (out.available()) {
        const char c = (char)out.read();
        if (c == '\r') continue;
        if (c != '\n') { if (len < sizeof(buf) - 1) buf[len++] = c; continue; }
        buf[len] = 0;
        len = 0;
        command(buf);
    }
}
