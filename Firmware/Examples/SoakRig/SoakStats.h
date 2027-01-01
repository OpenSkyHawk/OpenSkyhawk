#pragma once
// SoakStats — the per-node numbers the #290 soak reads, shared by BoardA and BoardB.
//
// Prints one line on J_DIAG (115200) every 10 s:
//
//   SOAK 3600 loop_us=5210 rxov=0 rxdrop=0 txdrop=0
//
//   3600     seconds since boot
//   loop_us  longest PanelGroup::loop() since the previous line
//   rxov     frames lost in the CAN hardware FIFO, since boot
//   rxdrop   frames lost because the node's 8-frame software ring was full, since boot
//   txdrop   frames this node failed to send, since boot. Must stay 0.
//
// Nothing else may print during the soak. DiagSerial has a 64-byte buffer and blocks once it is
// full, so a line per event slows the loop being measured (#389). The usual line fits the buffer.

#include <OpenSkyhawk.h>

namespace SoakStats {

/// Set true for the smoke test only: every input, output and SYNC event then prints its own line.
/// Leave false for the soak. Boot messages print either way.
constexpr bool LOG_EVENTS = false;

constexpr uint32_t REPORT_MS = 10000;

/// Call last in setup(), once the boot messages are out.
inline void begin() { STM32Board::setDebug(LOG_EVENTS); }

/// Runs PanelGroup::loop(), times it, and prints the line when it is due.
inline void loop() {
    static uint32_t longestUs    = 0;
    static uint32_t lastReportMs = 0;

    const uint32_t startUs = micros();
    PanelGroup::loop();
    const uint32_t tookUs = micros() - startUs;
    if (tookUs > longestUs) longestUs = tookUs;

    const uint32_t nowMs = millis();
    if (nowMs - lastReportMs < REPORT_MS) return;
    lastReportMs = nowMs;

    // Printed outside the timed section, and directly: STM32Board::log() is silent in the soak.
    // print() rather than snprintf(), which would cost board B about 2 KB of flash.
    Uart& d = STM32Board::diagSerial();
    d.print(F("SOAK "));     d.print(nowMs / 1000);
    d.print(F(" loop_us=")); d.print(longestUs);
    d.print(F(" rxov="));    d.print(CANProtocol::rxOverrunCount());
    d.print(F(" rxdrop="));  d.print(CANProtocol::rxDropCount());
    d.print(F(" txdrop="));  d.println(CANProtocol::txDropCount());
    longestUs = 0;
}

}  // namespace SoakStats
