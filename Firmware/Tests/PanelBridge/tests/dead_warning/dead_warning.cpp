// PanelBridge — dead-node WARNING timeout (#393)
//
// A node's death raises WARNING at once; DEAD_WARN_MS after the last death the LED goes back to green,
// and the node stays tracked as dead. A new death raises it again. A node that returns, or a forget
// (0xFF04), clears it as soon as no node is dead. The bridge's own overheat shares the LED latch and
// must not time out (env test_dead_warning_overheat).
//
// The sketch sets the millisecond clock (uwTick) itself, so two minutes take no time and the
// millis() rollover can be tested. Pure logic on a bare STM32F103CB, no CAN bus.
//
// Pass: every line [PASS]; prints "=== ALL PASS ===".

#define DCSBIOS_DEFAULT_SERIAL
#include <DcsBios.h>
#include <PanelBridge.h>
#include <STM32Board.h>
#include <CANProtocol.h>

static uint8_t deaths = 0;
static uint8_t alives = 0;
static void onDead(uint8_t)  { deaths++; }
static void onAlive(uint8_t) { alives++; }

static bool pass = true;
static void check(const char* label, bool ok) {
    if (!ok) pass = false;
    auto& d = STM32Board::diagSerial();
    d.print(ok ? F("[PASS] ") : F("[FAIL] "));
    d.println(label);
}

// A bare board has nobody to ACK its frames, and a CAN fault outranks WARNING on the LED.
static bool warning() {
    STM32Board::onCanStatus(CanStatus::NORMAL);
    return STM32Board::currentState() == LedState::WARNING;
}

// Every time below is an offset from `base`, well clear of the 3 s heartbeat timeout's edge.
static uint32_t base = 0;
static void at(uint32_t offset) { uwTick = base + offset; }
static void beat(uint8_t node)  { PanelBridge::testFeedHeartbeat(node, 0x00, 10, 0, 0x0000); }
static void sweep()             { PanelBridge::testCheckTimeouts(millis()); }
// The host's 0xFF04 write, through the real export dispatcher.
static void forget(uint8_t node) {
    for (auto* l = DcsBios::ExportStreamListener::firstExportStreamListener; l; l = l->nextExportStreamListener)
        l->onDcsBiosWrite(NODE_FORGET_REQ_ADDR, node);
}

#ifndef NODE_OVERHEAT_C
static void timeoutAndReturn() {
    at(0); beat(1); beat(2); sweep();
    check("nodes alive -> no WARNING", !warning());

    // Node 1 dies at 4 s; node 2 lives on.
    at(3000); beat(2);
    at(4000); deaths = 0; sweep();
    check("death -> WARNING at once", deaths == 1 && warning());

    at(4000 + DEAD_WARN_MS - 1000); beat(2); sweep();
    check("just before DEAD_WARN_MS -> still WARNING", warning());
    at(4000 + DEAD_WARN_MS + 100); sweep();
    check("after DEAD_WARN_MS -> green", !warning());
    check("no second death reported", deaths == 1);

    // Node 1 still counts as dead: its return is a dead -> alive transition.
    alives = 0; beat(1); sweep();
    check("timed-out node returns -> alive event, still green", alives == 1 && !warning());
    forget(1);
    alives = 0; beat(1);
    check("forget ignores a live node", alives == 0);
}

static void newDeathRestarts() {
    base += 1000000;
    at(0); beat(1); beat(2); beat(3);
    at(4000); beat(2); beat(3); sweep();                          // node 1 dies at 4 s
    check("first death -> WARNING", warning());
    at(4000 + DEAD_WARN_MS / 2); beat(3); sweep();                // node 2 dies half way through
    at(4000 + DEAD_WARN_MS + 100); beat(3); sweep();
    check("second death restarts the timer", warning());
    at(4000 + DEAD_WARN_MS / 2 + DEAD_WARN_MS + 100); beat(3); sweep();
    check("DEAD_WARN_MS after the second death -> green", !warning());

    const uint32_t t = 4000 + 2 * DEAD_WARN_MS;
    at(t); beat(3);
    at(t + 4000); sweep();                                        // node 3 dies after the green
    check("new death after the timeout -> WARNING again", warning());
    beat(3);
    check("returns while others are dead -> WARNING runs its time", warning());
    beat(1); beat(2);
    check("last dead node returns -> green at once", !warning());
}

static void forgetClears() {
    base += 1000000;
    at(0); beat(1); beat(2); beat(3);
    at(3000); beat(2); beat(3);
    at(4000); sweep();                                            // node 1 dies
    check("death before a forget -> WARNING", warning());
    forget(1);
    check("forget the only dead node -> green at once", !warning());

    // The timer that forget stopped must not cut the next death short.
    at(4000 + DEAD_WARN_MS - 2000); beat(2); beat(3); sweep();
    at(4000 + DEAD_WARN_MS + 2000); beat(3); sweep();             // node 2 dies
    check("next death -> WARNING", warning());
    at(4000 + DEAD_WARN_MS + 4000); beat(3); sweep();
    check("it gets its own full time", warning());
    forget(2); forget(3);
    beat(2); sweep();
}

static void rollover() {
    // Death 1 s before millis() wraps; the timeout ends after the wrap.
    base = 0xFFFFFFFFu - 5000 + 1;
    at(0); beat(1); beat(2); beat(3);
    at(4000); deaths = 0; sweep();
    check("death just before the wrap -> WARNING", deaths == 3 && warning());
    at(6000); sweep();
    check("just after the wrap -> still WARNING", warning());
    at(4000 + DEAD_WARN_MS + 100); sweep();
    check("DEAD_WARN_MS later, across the wrap -> green", !warning());
    at(0x90000000u); sweep();
    check("weeks later -> still green, no new death", deaths == 3 && !warning());
}
#else
// Every HEALTH sample is hot in this build. loop() sends one a second.
static void overheatStays() {
    PanelBridge::loop();                                          // arms the HEALTH timer
    base = millis();
    at(1100); PanelBridge::loop();
    check("own overheat -> WARNING", warning());

    at(2000); beat(1);
    at(6000); deaths = 0; sweep();
    check("a node dies on top of it", deaths == 1 && warning());
    at(6000 + DEAD_WARN_MS + 100); sweep();
    check("dead-node timeout leaves the overheat WARNING up", warning());

    beat(1);
    check("a returning node leaves it up too", warning());
    at(12000 + DEAD_WARN_MS); sweep();
    beat(1);
    check("...also when it returns before the timeout", warning());
}
#endif

void setup() {
    STM32Board::setDebug(true);
    PanelBridge::onNodeDead(onDead);
    PanelBridge::onNodeAlive(onAlive);
    PanelBridge::setup();
    DcsBios::setup();
    STM32Board::diagSerial().println(F("=== PanelBridge dead_warning (#393) ==="));
    base = millis();

#ifndef NODE_OVERHEAT_C
    timeoutAndReturn();
    newDeathRestarts();
    forgetClears();
    rollover();
#else
    overheatStays();
#endif

    STM32Board::diagSerial().println(pass ? F("=== ALL PASS ===") : F("=== FAIL ==="));
}

void loop() {}
