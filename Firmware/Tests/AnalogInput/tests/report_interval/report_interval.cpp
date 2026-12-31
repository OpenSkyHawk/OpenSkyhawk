// AnalogInput — report_interval test
//
// reportMs limits how often an input REPORTS, separately from how often it reads (#391, D35). A raw
// value jumping between two far-apart readings stands in for a floating wiper: without a limit it
// clears the hysteresis on nearly every read. Four inputs run over one wall-clock window:
//
//   gDcs   DCSIN_* id, defaults     → REPORT_AUTO = 20 ms → a report every 24 ms (3 × the 8 ms poll)
//   gHid   CTRL_* id, defaults      → REPORT_AUTO = no limit → a report on every read
//   gSlow  DCSIN_* id, reportMs 100 → an explicit value wins
//   gFree  DCSIN_* id, reportMs 0   → no limit
//
// Then the properties that make the limit safe: the first movement after a quiet moment goes out on
// the next read, a value that stops moving inside the interval still arrives, and so does a step that
// happened entirely while the input was waiting (counted, since value() alone can't show a report).
//
// NOTHING PRINTS INSIDE A WINDOW, and debug is off: a blocking USART1 write would slow the loop below
// the rates asserted here (see poll_rate.cpp).
//
// Rig: this STM32 alone, CAN in silent loopback (no bus, no PanelBridge, no pot). Do NOT run it
// on a board wired to a live bus: a loopback node never ACKs, which drives the bridge
// error-passive. PASS/FAIL comes from the input's own test seams, not from CAN.

#include <Arduino.h>
#include <STM32Board.h>
#include <Inputs/AnalogInput/AnalogInput.h>

using OpenSkyhawk::AnalogInput;

static constexpr uint16_t DCS_ID    = 0x8001;   // DCS-BIOS route
static constexpr uint16_t HID_ID    = 0x0010;   // HID route (CTRL_ROLL)
static constexpr uint16_t RAW_LOW   = 10000;
static constexpr uint16_t RAW_HIGH  = 55000;
static constexpr uint32_t WINDOW_MS = 1000;

AnalogInput gDcs (DCS_ID,     PinRef(PA0));
AnalogInput gHid (HID_ID,     PinRef(PA1));
AnalogInput gSlow(DCS_ID + 1, PinRef(PA2), { .reportMs = 100 });
AnalogInput gFree(DCS_ID + 2, PinRef(PA3), { .reportMs = 0 });
// No smoothing, so a step settles in one read: isolates a change that lands wholly inside the wait.
AnalogInput gHeld(DCS_ID + 3, PinRef(PA4), { .ewmaShift = 0, .reportMs = 100 });

static AnalogInput* const ALL[] = { &gDcs, &gHid, &gSlow, &gFree };

static void setRaw(uint16_t raw) { for (auto* a : ALL) a->debugSetRaw(raw); }
static void runFor(uint32_t ms) {
    const uint32_t t0 = millis();
    while (millis() - t0 < ms) for (auto* a : ALL) a->poll();
}
static uint16_t distance(uint16_t a, uint16_t b) { return a > b ? a - b : b - a; }

void setup() {
    STM32Board::setDebug(false);
    STM32Board::begin();
    auto& d = STM32Board::diagSerial();
    d.println("=== AnalogInput report_interval ===");

    bool pass = true;
    auto check = [&](const char* label, bool ok) {
        if (!ok) pass = false;
        d.print(label);
        d.println(ok ? ": PASS" : ": FAIL");
    };

    CANProtocol::startLoopback();
    setRaw(RAW_LOW);
    for (auto* a : ALL) { a->configure(); a->forceReport(); }

    // A noisy input: the raw value swaps ends every 40 ms, so every read moves the smoothed value by
    // far more than either route's hysteresis.
    uint16_t before[4], sent[4];
    for (uint8_t i = 0; i < 4; i++) before[i] = ALL[i]->emitCount();
    const uint32_t t0 = millis();
    while (millis() - t0 < WINDOW_MS) {
        setRaw(((millis() - t0) / 40) & 1 ? RAW_LOW : RAW_HIGH);
        for (auto* a : ALL) a->poll();
    }
    for (uint8_t i = 0; i < 4; i++) sent[i] = ALL[i]->emitCount() - before[i];

    d.print(F("reports in 1 s: dcs="));  d.print(sent[0]);
    d.print(F(" hid="));                 d.print(sent[1]);
    d.print(F(" reportMs=100: "));       d.print(sent[2]);
    d.print(F(" reportMs=0: "));         d.println(sent[3]);
    check("DCS default: about 41/s, never over 50", sent[0] >= 36 && sent[0] <= 50);
    check("HID default: not limited",               sent[1] >= 100);
    check("reportMs 100: at most 10/s",             sent[2] >= 8 && sent[2] <= 10);
    check("reportMs 0 on a DCS id: not limited",    sent[3] >= 100);

    // Settle, then one step: the first report must go out on the next read, not after an interval.
    setRaw(RAW_LOW);
    runFor(800);
    const uint16_t quiet = gSlow.emitCount();
    setRaw(RAW_HIGH);
    runFor(12);   // one 8 ms poll, with margin; far less than gSlow's 100 ms
    check("first movement goes out at once", gSlow.emitCount() == quiet + 1);

    // The value keeps moving inside gSlow's interval and then stops: the last report must be the
    // final position, within the hysteresis (plus the EWMA's integer residue).
    runFor(1000);
    check("final value arrives (DCS)",          distance(gDcs.value(),  RAW_HIGH) <= 1024 + 8);
    check("final value arrives (HID)",          distance(gHid.value(),  RAW_HIGH) <= 128 + 8);
    check("final value arrives (reportMs 100)", distance(gSlow.value(), RAW_HIGH) <= 1024 + 8);

    const uint16_t settled = gSlow.emitCount();
    runFor(300);
    check("then silent", gSlow.emitCount() == settled);

    // gHeld alone: a step that reports at once, then a second one 20 ms later, inside its interval.
    gHeld.configure();
    gHeld.debugSetRaw(RAW_LOW);
    gHeld.forceReport();
    auto runHeld = [](uint32_t ms) { const uint32_t t = millis(); while (millis() - t < ms) gHeld.poll(); };
    runHeld(150);
    const uint16_t h0 = gHeld.emitCount();
    gHeld.debugSetRaw(RAW_HIGH);
    runHeld(20);
    const uint16_t h1 = gHeld.emitCount();
    gHeld.debugSetRaw(RAW_HIGH - 5000);
    runHeld(20);
    const uint16_t h2 = gHeld.emitCount();
    runHeld(150);
    check("a step inside the interval waits", h1 == h0 + 1 && h2 == h1);
    check("then goes out, once",
          gHeld.emitCount() == h2 + 1 && distance(gHeld.value(), RAW_HIGH - 5000) <= 1);

    CANProtocol::flushBatched(canIdEvt(NODE_ID));
    d.println(pass ? "=== ALL PASS ===" : "=== FAIL ===");
}

void loop() {}
