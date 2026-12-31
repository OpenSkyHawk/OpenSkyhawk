/**
 * @file PanelBridge.h
 * @brief STM32 CAN master and DCS-BIOS processing node for OpenSkyhawk.
 *
 * PanelBridge bridges the RP2040 SimGateway (UART2, PA2/PA3) and the PanelGroup CAN
 * cluster. It runs the DCS-BIOS library on Serial, batches DCS output to CAN CTRL_BCAST
 * frames, routes CAN EVTs to DCS-BIOS commands or HID frames, and tracks PanelGroup
 * node liveness.
 *
 * Minimal production sketch:
 * @code
 * #define DCSBIOS_DEFAULT_SERIAL
 * #include <DcsBios.h>
 * #include <PanelBridge.h>
 *
 * void setup() {
 *     PanelBridge::setup();
 *     DcsBios::setup();
 * }
 * void loop() {
 *     DcsBios::loop();
 *     PanelBridge::loop();
 * }
 * @endcode
 *
 * @copyright GPL-2.0-only — see Firmware/LICENSE
 */

#pragma once
#ifdef ARDUINO_ARCH_STM32

#include <stdint.h>

// Node-status reporting to the host (#86) — `_NODE_STATUS` / `_NODE_STATUS_END` / `_NODE_TELEM` and
// the `0xFF00` roster request. On by default (#295): the client depends on it. Compile it out with
// `-DPANELBRIDGE_NODE_STATUS=0`; node tracking itself (liveness, SYNC_REQ, WARNING, callbacks)
// never depends on it. Test with `#if PANELBRIDGE_NODE_STATUS`, never `#ifdef`.
#ifndef PANELBRIDGE_NODE_STATUS
#define PANELBRIDGE_NODE_STATUS 1
#endif

// How long the status LED shows WARNING after the last node death (#393), in ms. Then it goes back to
// green; the node stays in the roster as offline. Override with `-DDEAD_WARN_MS=N`.
#ifndef DEAD_WARN_MS
#define DEAD_WARN_MS 120000
#endif

namespace PanelBridge {

    /** @brief Callback type for node liveness events. Parameter is PanelGroup node ID (1–63). */
    using NodeCallback = void(*)(uint8_t nodeId);

    /**
     * @brief Register a callback fired when a node transitions from dead/unseen to alive.
     *
     * Passing nullptr clears the callback. Set before calling setup().
     *
     * @param cb Function called with the PanelGroup node ID (1–63).
     */
    void onNodeAlive(NodeCallback cb);

    /**
     * @brief Register a callback fired when a live node misses the heartbeat timeout (3 s).
     *
     * Passing nullptr clears the callback. Set before calling setup().
     *
     * @param cb Function called with the PanelGroup node ID (1–63).
     */
    void onNodeDead(NodeCallback cb);

    /**
     * @brief Initialise STM32 board services, UART2, CANProtocol, and PanelBridge internals.
     *
     * Performs in order: STM32Board::begin(), Serial.begin(250000), CANProtocol::onStatusChange(),
     * CANProtocol::filterAcceptAll(), CANProtocol::onReceive() registration, CANProtocol::start(),
     * arming the boot roster reply (written from loop()), and STM32Board::markBootHealthy() (#364).
     * No SYNC_REQ: each node is queued for a sync as its first heartbeat arrives (#387). The
     * DCS-BIOS export listener is a file-scope object, registered before setup() runs.
     *
     * @note Sketch must call DcsBios::setup() immediately after this.
     */
    void setup();

    /**
     * @brief Run PanelBridge work not owned by DcsBios::loop().
     *
     * Drains CANProtocol RX, dispatches EVT packets, services CANProtocol batching deadlines,
     * checks node heartbeat timeouts (3 s; a death shows WARNING for DEAD_WARN_MS, #393),
     * sends the next queued SYNC_REQ (one node at a time, #387), writes the next roster row when the UART has room (#388), sends its own HB_0 /
     * HEALTH_0 through CANProtocol::serviceNodeStatus() (#340), and handles DiagSerial 'T' bytes
     * for TEST_SEQ.
     *
     * @note Call after DcsBios::loop() each iteration.
     */
    void loop();

} // namespace PanelBridge

// ── Test hooks (PANELBRIDGE_TEST builds only) ─────────────────────────────────
// Analogous to SimGateway::feedByte(). Allow unit tests to exercise dispatch logic
// without a physical CAN bus or a live DCS-BIOS connection.
#ifdef PANELBRIDGE_TEST
namespace PanelBridge {

    /**
     * @brief Dispatch one EVT slot directly, bypassing CAN.
     *
     * Equivalent to receiving a CAN EVT frame with one non-null slot.
     * controlId < 0x8000 → 6-byte HID frame on Serial.
     * controlId 0x8000–0x86FF → DCS-BIOS ASCII command on Serial.
     * Other controlIds or 0x0000 (null sentinel) → dropped.
     *
     * @param controlId  Routing key (same semantics as CAN EVT slot).
     * @param value      Payload value.
     */
    void testDispatchEvt(uint16_t controlId, uint16_t value);

    /** @brief Test seam — dispatch one relative (canIdEvtRel) slot: value signed → `%+d` (variable_step). */
    void testDispatchRel(uint16_t controlId, uint16_t value);

    /** @brief Test seam — dispatch one directional (canIdEvtDir) slot: value ±1 → INC/DEC (fixed_step). */
    void testDispatchDir(uint16_t controlId, uint16_t value);

    /** @brief Test seam — dispatch one action (canIdEvtAction) slot: value 0 → TOGGLE (action). */
    void testDispatchAction(uint16_t controlId, uint16_t value);

    /**
     * @brief Test seam — feed a raw CAN frame through the full RX path.
     *
     * Enters *above* the frame-ID range branches, unlike the per-slot seams above. That is the
     * point: a testDispatch*() seam calls its dispatcher directly and cannot detect a frame range
     * that was never wired into onCanRx(). This one exercises length validation, range
     * recognition, ControlPacketPair decoding, slot-B null-sentinel handling, and dispatch.
     *
     * @param canId  11-bit standard CAN ID, as received.
     * @param data   Frame payload.
     * @param len    Payload length in bytes.
     */
    void testFeedCanFrame(uint32_t canId, const uint8_t* data, uint8_t len);

    /**
     * @brief Test seam — count of DCS-BIOS commands actually emitted since boot.
     *
     * Counts only commands put on the wire: a dropped slot, a malformed value and an unknown
     * controlId all leave it unchanged. Sample it either side of a dispatch to assert that the
     * command was routed, rather than reading the diag log by eye.
     */
    uint32_t testDcsSendCount();

    /**
     * @brief Submit one DCS-BIOS export update directly, bypassing DcsBios::loop().
     *
     * Equivalent to the ExportDispatcher receiving an ordinary address/value from DCS-BIOS.
     * Calls CANProtocol::sendBatched(CAN_ID_CTRL_BCAST, ...) with the given pair.
     *
     * @param address  DCS-BIOS export address — any address the export stream carries (#295);
     *                 0x0000 is dropped (the CAN empty-slot sentinel).
     * @param value    16-bit export value.
     */
    void testHandleExport(uint16_t address, uint16_t value);

#if PANELBRIDGE_NODE_STATUS
    /**
     * @brief Cache a heartbeat and mark a node alive (bypassing CAN) (#86).
     *
     * Mirrors the HB branch of onCanRx: stores the payload as the node's last
     * heartbeat, then transitions it to alive — which emits one `_NODE_STATUS`
     * status message on Serial on the dead/unseen → alive edge.
     */
    void testFeedHeartbeat(uint8_t nodeId, uint8_t flags, uint16_t uptime,
                           uint16_t rxCount, uint16_t esr);

    /**
     * @brief Cache a node's HEALTH_n telemetry without changing liveness (#213/#163/#344).
     *
     * Mirrors the HEALTH_n branch of onCanRx across all cached fields. hFlags/faultMask/faultId
     * default to 0 (healthy); pass non-zero to exercise degraded forwarding into `_NODE_STATUS`.
     * nodeKind defaults to 0 (unknown); a change on an alive node emits one `_NODE_STATUS` delta,
     * as a real HEALTH_n does.
     */
    void testFeedHealth(uint8_t nodeId, int8_t dieTempC,
                        uint8_t hFlags = 0, uint8_t faultMask = 0, uint8_t faultId = 0,
                        uint8_t nodeKind = 0);

    /** @brief Emit the current roster (node-0 row, one `_NODE_STATUS` per alive node, then
     *         `_NODE_STATUS_END`) — the request/boot path. */
    void testRequestNodeStatus();

    /** @brief Run the timeout sweep with an injected clock; expires nodes and emits removals. */
    void testCheckTimeouts(uint32_t now);
#endif // PANELBRIDGE_NODE_STATUS

} // namespace PanelBridge
#endif // PANELBRIDGE_TEST

#endif // ARDUINO_ARCH_STM32
