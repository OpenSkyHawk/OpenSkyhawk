// DcsBios.h defines tryToSendDcsBiosMessage only under DCSBIOS_DEFAULT_SERIAL.
// Pre-declare it so the inline sendDcsBiosMessage() in DcsBios.h compiles without the flag.
// The definition is provided by the sketch TU (compiled with -DDCSBIOS_DEFAULT_SERIAL).
namespace DcsBios {
    bool tryToSendDcsBiosMessage(const char* msg, const char* arg);
}

// Include DcsBios.h WITHOUT DCSBIOS_DEFAULT_SERIAL to avoid ODR violations.
// The sketch TU owns ProtocolParser, DcsBios::setup(), DcsBios::loop(), and the definition
// of tryToSendDcsBiosMessage(). This TU only needs the types and constants.
#ifdef DCSBIOS_DEFAULT_SERIAL
#  undef DCSBIOS_DEFAULT_SERIAL
#  define _PBRIDGE_RESTORE_DCSBIOS
#endif
#include <DcsBios.h>
#ifdef _PBRIDGE_RESTORE_DCSBIOS
#  define DCSBIOS_DEFAULT_SERIAL
#  undef _PBRIDGE_RESTORE_DCSBIOS
#endif

#ifdef ARDUINO_ARCH_STM32

#include "PanelBridge.h"
#include <CANProtocol.h>   // CAN types + NodeHealthPayload
#include <NodeStatus.h>    // NODE_STATUS_REQ_ADDR / NODE_STATUS_MSG_NAME (node-status reporting, #86)
#include <STM32Board.h>
#include <FirmwareVersion.h>  // OPENSKYHAWK_FW_* — the bridge's own node-0 row version (#295)
#include <FirmwareImage.h>    // the image identity block (#362)
#include <BootProtocol.h>     // relaying bootloader frames to and from the Gateway (#365)
#include <A4EC_InputMap.h>
#include <string.h>

// This image's identity block — the bootloader and the uploader check it (#362).
OSH_FIRMWARE_IDENTITY(NodeKind::BRIDGE);

namespace {

// ── Node tracking ─────────────────────────────────────────────────────────────

static constexpr uint8_t  MAX_NODE_ID         = 63;
static constexpr uint32_t HB_TIMEOUT_MS       = 3000;

struct NodeState {
    bool     alive;
    bool     everSeen;
    uint32_t lastSeenMs;
#if PANELBRIDGE_NODE_STATUS
    HeartbeatPayload last;          // last HB payload, surfaced to the host (#86)
    // Cached NodeHealthPayload fields from the node's last HEALTH_n frame (#221 contract):
    int8_t   dieTempC    = DIE_TEMP_UNAVAILABLE; // internal die temp °C, unseen until HEALTH_n — #213
    uint8_t  healthFlags = 0;        // overheat (#213) / degraded (#163) bits
    uint8_t  faultMask   = 0;        // fault source/domain bitmap — reserved #163
    uint8_t  faultId     = 0;        // NodeFaultCode (NodeStatus.h) — #163
    uint8_t  nodeKind    = 0;        // NodeKind (NodeStatus.h), 0 = unseen/unknown — #344
    // Firmware version from the node's last READY_n (#295); 0.0.0 = not reported (no READY seen
    // since the bridge booted, or an empty READY from older firmware). Kept across timeouts.
    uint8_t  fwMajor     = 0;
    uint8_t  fwMinor     = 0;
    uint8_t  fwPatch     = 0;
    // Bootloader (#365): its protocol version (READY_n byte 3, or its own announcement; 0 = none),
    // NODE_BOOT_STATE_APP while the app runs or the BootState it announces, and when update traffic
    // for the node last passed through here (→ NODE_BOOT_STATE_UPDATING).
    uint8_t  bootloader  = 0;
    uint8_t  bootState   = NODE_BOOT_STATE_APP;
    bool     updating    = false;
    uint32_t lastBootMs  = 0;
#endif
};

static NodeState      _nodes[MAX_NODE_ID] = {};   // index = nodeId - 1
static void (*_cbAlive)(uint8_t)          = nullptr;
static void (*_cbDead)(uint8_t)           = nullptr;
static uint8_t        _deadCount          = 0;    // tracked nodes currently timed-out
static bool           _deadWarn           = false; // WARNING is up for a dead node (#393)
static uint32_t       _lastDeathMs        = 0;    // when the last node died, valid while _deadWarn

#if PANELBRIDGE_NODE_STATUS
// ── Node-status reporting (#86) ──────────────────────────────────────────────
// Surface node presence + health to the host (OpenSkyhawk Client) as DCS-BIOS
// command messages on a reserved control name. Owned entirely by PanelBridge;
// SimGateway relays the ASCII verbatim. See NodeStatus.h for the wire format.

// Emit one status row (proto v4, NODE_STATUS_ROW_BYTES = 19 bytes as 38 hex chars):
//   _NODE_STATUS <nodeId present flags uptime rxCount esr dieTempC hFlags faultMask faultId nodeKind
//                 fwMajor fwMinor fwPatch bootloader bootState>
// The next five come from the node's HEALTH_n frame (#221 contract), the next three from its READY_n
// (#295; 000000 = not reported), the last two from its bootloader (#365). DIE_TEMP_UNAVAILABLE + nodeKind
// 00 = not-yet-seen; hFlags (DEGRADED) + faultId are populated per node by aggregateFaults (#163);
// faultMask stays 0 (reserved for future fault-domain bits); nodeKind is the board kind (#344).
// The format string is the row layout: each field's width must match NodeStatusField (NodeStatus.h).
using NSF = NodeStatusField;
static_assert((uint8_t)NSF::ID == 0 && (uint8_t)NSF::PRESENT == 1 && (uint8_t)NSF::HB_FLAGS == 2
              && (uint8_t)NSF::UPTIME == 3 && (uint8_t)NSF::RX_COUNT == 5 && (uint8_t)NSF::ESR == 7
              && (uint8_t)NSF::DIE_TEMP_C == 9 && (uint8_t)NSF::HEALTH_FLAGS == 10
              && (uint8_t)NSF::FAULT_MASK == 11 && (uint8_t)NSF::FAULT_ID == 12
              && (uint8_t)NSF::NODE_KIND == 13 && (uint8_t)NSF::FW_MAJOR == 14
              && (uint8_t)NSF::FW_MINOR == 15 && (uint8_t)NSF::FW_PATCH == 16
              && (uint8_t)NSF::BOOTLOADER == 17 && (uint8_t)NSF::BOOT_STATE == 18
              && NODE_STATUS_ROW_BYTES == 19,
              "NodeStatusField moved: update emitRow's snprintf format to match");
static void emitRow(uint8_t nodeId, bool present, const HeartbeatPayload& hb,
                    int8_t dieTempC, uint8_t hFlags, uint8_t faultMask, uint8_t faultId,
                    uint8_t nodeKind, uint8_t fwMajor, uint8_t fwMinor, uint8_t fwPatch,
                    uint8_t bootloader, uint8_t bootState) {
    char hex[2 * NODE_STATUS_ROW_BYTES + 1];
    snprintf(hex, sizeof(hex), "%02X%02X%02X%04X%04X%04X%02X%02X%02X%02X%02X%02X%02X%02X%02X%02X",
             (unsigned)nodeId, present ? 1u : 0u, (unsigned)hb.flags,
             (unsigned)hb.uptime, (unsigned)hb.rxCount, (unsigned)hb.esr,
             (unsigned)(uint8_t)dieTempC, (unsigned)hFlags, (unsigned)faultMask,
             (unsigned)faultId, (unsigned)nodeKind,
             (unsigned)fwMajor, (unsigned)fwMinor, (unsigned)fwPatch,
             (unsigned)bootloader, (unsigned)bootState);
    DcsBios::sendDcsBiosMessage(NODE_STATUS_MSG_NAME, hex);
}

// One CAN node's row (nodeId 1–63), from its cached HB_n + HEALTH_n.
static void emitNode(uint8_t nodeId, bool present) {
    const NodeState& ns = _nodes[nodeId - 1];
    emitRow(nodeId, present, ns.last, ns.dieTempC, ns.healthFlags, ns.faultMask, ns.faultId,
            ns.nodeKind, ns.fwMajor, ns.fwMinor, ns.fwPatch, ns.bootloader,
            ns.bootState | (ns.updating ? NODE_BOOT_STATE_UPDATING : 0));
}

// The bridge's own row, GATEWAY_NODE_ID (#344): its heartbeat state now, and the HEALTH_0 it last
// sent (kind BRIDGE once the first HEALTH_0 has gone out), and the version this build carries (#295).
// Always present — it is the one reporting.
static void emitSelf() {
    const HeartbeatPayload hb = CANProtocol::makeHeartbeatPayload(GATEWAY_NODE_ID, 0);
    const NodeHealthPayload& h = CANProtocol::lastNodeHealth();
    emitRow(GATEWAY_NODE_ID, true, hb, h.dieTempC, h.flags, h.faultMask, h.faultId, h.nodeKind,
            OPENSKYHAWK_FW_MAJOR, OPENSKYHAWK_FW_MINOR, OPENSKYHAWK_FW_PATCH,
            STM32Board::bootloaderVersion(), NODE_BOOT_STATE_APP);
}

// Emit the full roster (request response / boot seed): the bridge's own node-0 row, one
// _NODE_STATUS per alive node, then _NODE_STATUS_END <count> so the host knows the burst is
// complete and can reconcile (prune nodes absent from it). count includes the node-0 row, so
// count=1 = bridge only, no other nodes connected.
//
// Written a row at a time (#388, in #389): one call wrote every row, and Serial.write() blocks once
// the 64-byte UART TX buffer is full — ~130 ms with 63 nodes, every 5 s (the client's poll), while
// the 256-byte RX buffer overflowed and lost ~100 sim updates. emitAllNodes() only arms the reply;
// serviceRoster() writes the next row when the TX buffer has room for a whole line, so loop() never
// waits. A request while a reply is going out restarts it.
static bool    _rosterPending = false;
static int16_t _rosterNext    = -1;   // -1: the node-0 row next; 0..MAX_NODE_ID-1: next node; MAX_NODE_ID: END
static uint8_t _rosterCount   = 0;
static constexpr int ROSTER_LINE_BYTES = sizeof(NODE_STATUS_MSG_NAME) + 2 * NODE_STATUS_ROW_BYTES + 1;   // "name " + hex + '\n'

static void emitAllNodes() {
    _rosterPending = true;
    _rosterNext    = -1;
    _rosterCount   = 0;
}

// @param drain true: write the whole reply now, blocking (tests only).
static void serviceRoster(bool drain = false) {
    while (_rosterPending && (drain || Serial.availableForWrite() >= ROSTER_LINE_BYTES)) {
        if (_rosterNext < 0) { emitSelf(); _rosterCount = 1; _rosterNext = 0; continue; }
        while (_rosterNext < MAX_NODE_ID && !_nodes[_rosterNext].alive) _rosterNext++;
        if (_rosterNext < MAX_NODE_ID) {
            emitNode((uint8_t)(_rosterNext + 1), true);
            _rosterCount++;
            _rosterNext++;
            continue;
        }
        char arg[4];
        snprintf(arg, sizeof(arg), "%u", (unsigned)_rosterCount);
        DcsBios::sendDcsBiosMessage(NODE_STATUS_END_MSG_NAME, arg);
        _rosterPending = false;
    }
}

// Forward one TELEM_n frame to the host, unread (#216):
//   _NODE_TELEM <nodeId(2 hex)><8 frame bytes, wire order, 16 hex>
// No cache and no decode — the page byte tells the client the layout, so a new TelemPage needs no
// bridge change. Contract: NODE_TELEM_* + NodeTelemField in NodeStatus.h.
static_assert((uint8_t)NodeTelemField::ID == 0 && (uint8_t)NodeTelemField::FRAME == 1
              && NODE_TELEM_ROW_BYTES == 1 + sizeof(TelemPayload),
              "NodeTelemField moved: update emitTelem's snprintf format to match");
static void emitTelem(uint8_t nodeId, const uint8_t* data) {
    char hex[2 * NODE_TELEM_ROW_BYTES + 1];
    snprintf(hex, sizeof(hex), "%02X%02X%02X%02X%02X%02X%02X%02X%02X",
             (unsigned)nodeId, data[0], data[1], data[2], data[3],
             data[4], data[5], data[6], data[7]);
    DcsBios::sendDcsBiosMessage(NODE_TELEM_MSG_NAME, hex);
}
#endif // PANELBRIDGE_NODE_STATUS

// ── TEST_SEQ state ─────────────────────────────────────────────────────────────

static uint16_t _testSeqNum    = 0;
static uint32_t _testSeqSentMs = 0;

// ── DCS session change ─────────────────────────────────────────────────────────

static int32_t _lastModelTimeSec = -1;  // -1 = unseeded

// ── Helpers ────────────────────────────────────────────────────────────────────

// ── Sequential sync (#387) ─────────────────────────────────────────────────────
// A node answers SYNC_REQ with every input as EVT frames, then READY(RESYNC). All nodes at once
// overflowed the RX ring (and scales with the cockpit), so nodes are synced one at a time: ask
// node n, move on when its READY(RESYNC) arrives — the end of its answer — or after
// SYNC_TIMEOUT_MS for a node that doesn't answer (older firmware, or busy).
static constexpr uint32_t SYNC_TIMEOUT_MS = 150;
static uint64_t _syncQueue  = 0;   // bit n-1: node n waits for a sync
static uint8_t  _syncing    = 0;   // the node asked last, 0 = none
static uint32_t _syncSentMs = 0;

static void queueSync(uint8_t nodeId) { _syncQueue |= 1ull << (nodeId - 1); }

static void serviceSync(uint32_t now) {
    if (_syncing && (int32_t)(now - _syncSentMs) < (int32_t)SYNC_TIMEOUT_MS) return;
    _syncing = 0;
    if (!_syncQueue) return;
    uint8_t i = 0;
    while (!(_syncQueue & (1ull << i))) i++;
    _syncQueue &= ~(1ull << i);
    _syncing    = (uint8_t)(i + 1);
    _syncSentMs = now;
    CANProtocol::sendSyncReq(_syncing);
}

static void sendHidFrame(uint16_t controlId, uint16_t value) {
    uint8_t frame[6] = {
        0xAA, 0x55,
        (uint8_t)(controlId & 0xFF), (uint8_t)(controlId >> 8),
        (uint8_t)(value     & 0xFF), (uint8_t)(value     >> 8)
    };
    Serial.write(frame, 6);
}

// Internal helper called by ExportDispatcher — separated for testability.
void handleDcsBiosExport(uint16_t address, uint16_t value) {
    if (address == 0x0000) return;   // the ControlPacket empty-slot sentinel; never carried
#if PANELBRIDGE_NODE_STATUS
    // Reserved: the host's node-status request — routed by ExportDispatcher,
    // never broadcast onto CAN.
    if (address == NODE_STATUS_REQ_ADDR) return;
#endif
    // Reserved: the host's "forget this node" (#384) — routed by ExportDispatcher.
    if (address == NODE_FORGET_REQ_ADDR) return;
    // Reserved: the host's "bridge, enter your bootloader" (#367) — routed by ExportDispatcher.
    if (address == OpenSkyhawk::Boot::BRIDGE_ENTER_EXPORT_ADDRESS) return;
    // Reserved: the bootloader relay window (#365, #366) — routed by ExportDispatcher to BootRelay.
    if (address >= OpenSkyhawk::Boot::RELAY_EXPORT_ADDRESS
        && address < OpenSkyhawk::Boot::RELAY_EXPORT_ADDRESS + 2 * OpenSkyhawk::Boot::RELAY_EXPORT_WORDS) return;
    // A real DCS-BIOS export → data is flowing → CONNECTED (green solid). The reserved
    // node-status poll above is excluded so it does not masquerade as live DCS data.
    STM32Board::setLinkActive(true);
    ControlPacket pkt;
    pkt.controlId = address;
    pkt.value     = value;
    CANProtocol::sendBatched(CAN_ID_CTRL_BCAST, pkt);
}

// Binary search A4EC_INPUT_MAP (sorted ascending by cmdId) -> entry, or nullptr.
static const DcsBiosInputEntry* lookupDcsEntry(uint16_t controlId) {
    int lo = 0, hi = (int)A4EC_INPUT_MAP_SIZE - 1;
    while (lo <= hi) {
        int mid = (lo + hi) / 2;
        if      (A4EC_INPUT_MAP[mid].cmdId == controlId) return &A4EC_INPUT_MAP[mid];
        else if (A4EC_INPUT_MAP[mid].cmdId <  controlId)   lo = mid + 1;
        else                                                hi = mid - 1;
    }
    return nullptr;
}

#ifdef PANELBRIDGE_TEST
// Counts DCS-BIOS commands actually put on the wire — not drops, not unknown-controlId. A test
// that only inspects the diag log cannot tell "routed" from "logged and discarded"; this lets one
// assert the command was emitted.
static uint32_t _testDcsSends = 0;
#endif

// Resolve controlId -> DCS-BIOS name and send it with the given arg string. The dispatch FORM
// (the arg) is decided by the caller from the CAN frame the value arrived on (#147); the map
// carries only the name.
static void sendDcs(uint16_t controlId, const char* arg) {
    const DcsBiosInputEntry* entry = lookupDcsEntry(controlId);
    if (!entry) {
        if (STM32Board::isDebug()) {
            auto& d = STM32Board::diagSerial();
            d.print(F("[BRIDGE] unknown DCS ctrl=0x")); d.println(controlId, HEX);
        }
        return;
    }
    DcsBios::sendDcsBiosMessage(entry->name, arg);
#ifdef PANELBRIDGE_TEST
    ++_testDcsSends;
#endif
    if (STM32Board::isDebug()) {
        auto& d = STM32Board::diagSerial();
        d.print(F("[BRIDGE] DCS -> \"")); d.print(entry->name);
        d.print(F("\" \"")); d.print(arg); d.println('"');
    }
}

// ABS frame (canIdEvt): value is an absolute uint16 -> set_state. Switches, selectors, pots.
static void dispatchDcsInput(uint16_t controlId, uint16_t value) {
    char buf[7];                                        // "65535\0" + guard
    snprintf(buf, sizeof(buf), "%u", (unsigned)value);
    sendDcs(controlId, buf);
}

// REL frame (canIdEvtRel): value is a signed +-step -> variable_step (e.g. "+3200").
static void dispatchDcsRel(uint16_t controlId, uint16_t value) {
    char buf[8];                                        // "-32768\0" + guard
    snprintf(buf, sizeof(buf), "%+d", (int)(int16_t)value);
    sendDcs(controlId, buf);
}

// DIR frame (canIdEvtDir): value is strictly +-1 -> fixed_step (INC / DEC). Anything else is a
// malformed slot -> drop + log, so a corrupt value never turns into a real cockpit step.
static void dispatchDcsDir(uint16_t controlId, uint16_t value) {
    const int16_t v = (int16_t)value;
    if      (v ==  1) sendDcs(controlId, "INC");
    else if (v == -1) sendDcs(controlId, "DEC");
    else if (STM32Board::isDebug()) {
        auto& d = STM32Board::diagSerial();
        d.print(F("[BRIDGE] bad dir ctrl=0x")); d.print(controlId, HEX);
        d.print(F(" val=")); d.println(v);
    }
}

// ACTION frame (canIdEvtAction): value is a selector, not a magnitude -> action (TOGGLE).
// 0 is the only defined selector; anything else is a malformed slot -> drop + log, so a corrupt
// value never flips a real cockpit switch.
static void dispatchDcsAction(uint16_t controlId, uint16_t value) {
    if (value == 0) sendDcs(controlId, "TOGGLE");
    else if (STM32Board::isDebug()) {
        auto& d = STM32Board::diagSerial();
        d.print(F("[BRIDGE] bad action ctrl=0x")); d.print(controlId, HEX);
        d.print(F(" val=")); d.println(value);
    }
}

static void dispatchEvtSlot(uint16_t controlId, uint16_t value) {
    if (controlId == 0x0000)                                            return;  // null sentinel
    if (controlId >= CTRL_ID_DCS_MIN && controlId <= CTRL_ID_DCS_MAX)
        dispatchDcsInput(controlId, value);
    else if (controlId < CTRL_ID_DCS_MIN)
        sendHidFrame(controlId, value);
    else {
        if (STM32Board::isDebug()) {
            auto& d = STM32Board::diagSerial();
            d.print(F("[BRIDGE] drop ctrl=0x")); d.println(controlId, HEX);
        }
    }
}

// Relative (canIdEvtRel) slot — DCS-routed only; value reinterpreted signed -> %+d (variable_step).
static void dispatchRelSlot(uint16_t controlId, uint16_t value) {
    if (controlId == 0x0000) return;                                    // null sentinel
    if (controlId >= CTRL_ID_DCS_MIN && controlId <= CTRL_ID_DCS_MAX)
        dispatchDcsRel(controlId, value);
    else if (STM32Board::isDebug()) {
        auto& d = STM32Board::diagSerial();
        d.print(F("[BRIDGE] drop rel ctrl=0x")); d.println(controlId, HEX);
    }
}

// Directional (canIdEvtDir) slot — DCS-routed only; value +-1 -> INC/DEC (fixed_step).
static void dispatchDirSlot(uint16_t controlId, uint16_t value) {
    if (controlId == 0x0000) return;                                    // null sentinel
    if (controlId >= CTRL_ID_DCS_MIN && controlId <= CTRL_ID_DCS_MAX)
        dispatchDcsDir(controlId, value);
    else if (STM32Board::isDebug()) {
        auto& d = STM32Board::diagSerial();
        d.print(F("[BRIDGE] drop dir ctrl=0x")); d.println(controlId, HEX);
    }
}

// Action (canIdEvtAction) slot — DCS-routed only; value 0 -> TOGGLE (action).
static void dispatchActionSlot(uint16_t controlId, uint16_t value) {
    if (controlId == 0x0000) return;                                    // null sentinel
    if (controlId >= CTRL_ID_DCS_MIN && controlId <= CTRL_ID_DCS_MAX)
        dispatchDcsAction(controlId, value);
    else if (STM32Board::isDebug()) {
        auto& d = STM32Board::diagSerial();
        d.print(F("[BRIDGE] drop action ctrl=0x")); d.println(controlId, HEX);
    }
}

// End the dead-node WARNING (#393). The LED latch is shared with the bridge's own overheat
// (NODE_OVERHEAT_C builds), so leave it up while that is still true.
static void clearDeadWarning() {
    if (!_deadWarn) return;   // already timed out: whatever holds the latch now isn't ours
    _deadWarn = false;
    if (!(CANProtocol::lastNodeHealth().flags & static_cast<uint8_t>(NodeHealthFlag::OVERHEAT)))
        STM32Board::setWarning(false);
}

// Update liveness state and fire alive callback on dead/unseen → alive transition.
// Returns true if this call caused a transition (caller queues the sync — queueSync()).
static bool markNodeAlive(uint8_t nodeId, uint32_t now) {
    uint8_t idx     = nodeId - 1;
    bool wasAlive   = _nodes[idx].alive;
    bool wasDead    = _nodes[idx].everSeen && !_nodes[idx].alive;  // timed-out, not just unseen
    _nodes[idx].alive      = true;
    _nodes[idx].everSeen   = true;
    _nodes[idx].lastSeenMs = now;
    if (!wasAlive) {
        if (STM32Board::isDebug()) {
            auto& d = STM32Board::diagSerial();
            d.print(F("[BRIDGE] node=")); d.print(nodeId); d.println(F(" alive"));
        }
        // A previously-dead node recovered — clear WARNING once none remain dead.
        if (wasDead && _deadCount > 0 && --_deadCount == 0) clearDeadWarning();
        if (_cbAlive) _cbAlive(nodeId);
#if PANELBRIDGE_NODE_STATUS
        emitNode(nodeId, true);   // push presence on dead/unseen → alive (#86)
#endif
        return true;
    }
    return false;
}

// A node that's gone on purpose (#384): drop it from tracking, so a dead one no longer holds
// WARNING and the roster leaves it out.
static void forgetNode(uint8_t nodeId) {
    NodeState& ns = _nodes[nodeId - 1];
    const bool wasDead = ns.everSeen && !ns.alive;
    ns = NodeState{};
    _syncQueue &= ~(1ull << (nodeId - 1));
    if (wasDead && _deadCount > 0 && --_deadCount == 0) clearDeadWarning();
    if (STM32Board::isDebug()) {
        auto& d = STM32Board::diagSerial();
        d.print(F("[BRIDGE] node=")); d.print(nodeId); d.println(F(" forgotten"));
    }
}

// ── Bootloader relay (#365) ───────────────────────────────────────────────────

// Update traffic for node n passed through here: UPDATING on, pushed as a delta when it starts.
static void noteBootTraffic(uint8_t nodeId, uint32_t now) {
#if PANELBRIDGE_NODE_STATUS
    NodeState& ns = _nodes[nodeId - 1];
    ns.lastBootMs = now;
    if (!ns.updating) {
        ns.updating = true;
        if (ns.alive) emitNode(nodeId, true);
    }
#else
    (void)nodeId; (void)now;
#endif
}

// A bootloader frame from the bus → the host, as `_BOOT_RSP <id(3)><len(1)><data hex>`.
static void emitBootRsp(uint32_t canId, const uint8_t* data, uint8_t len) {
    char hex[3 + 1 + 16 + 1];
    int n = snprintf(hex, sizeof(hex), "%03X%X", (unsigned)canId, (unsigned)len);
    for (uint8_t i = 0; i < len && i < 8; i++) n += snprintf(hex + n, sizeof(hex) - n, "%02X", data[i]);
    DcsBios::sendDcsBiosMessage(BOOT_RSP_MSG_NAME, hex);
}

// A node's bootloader spoke: relay it, and keep the node alive in its bootloader state — no
// false-offline, no WARNING while it is being flashed. No SYNC_REQ: a bootloader takes none.
static void onBootRsp(uint32_t canId, const uint8_t* data, uint8_t len, uint32_t now) {
    using namespace OpenSkyhawk::Boot;
    emitBootRsp(canId, data, len);
    if (canId == UNCONFIGURED_RSP_ID) return;   // no NODE_ID yet: nothing to track
    const uint8_t nodeId = (uint8_t)(canId - RSP_ID_BASE);
    // SET_NODE_ID done (#384): the board restarts under its new ID, so this one is gone on purpose —
    // forget it rather than let it time out into a WARNING. The new ID shows up on its own.
    if (len >= 2 && data[0] == (uint8_t)Reply::NODE_SET && data[1] == (uint8_t)Status::OK) {
        forgetNode(nodeId);
#if PANELBRIDGE_NODE_STATUS
        emitAllNodes();
#endif
        return;
    }
#if PANELBRIDGE_NODE_STATUS
    NodeState& ns = _nodes[nodeId - 1];
    bool changed = false;
    if (len > (uint8_t)AnnounceField::STATE
        && (data[0] == (uint8_t)Reply::ANNOUNCE || data[0] == (uint8_t)Reply::CONNECTED)) {
        changed = data[(uint8_t)AnnounceField::PROTOCOL] != ns.bootloader
               || data[(uint8_t)AnnounceField::STATE] != ns.bootState;
        ns.bootloader = data[(uint8_t)AnnounceField::PROTOCOL];
        ns.bootState  = data[(uint8_t)AnnounceField::STATE];
    } else if (len >= 2 && data[0] == (uint8_t)Reply::BEGUN && data[1] == (uint8_t)Status::OK) {
        // BEGIN erased the old app — say so now, not at the next announcement.
        changed = ns.bootState != (uint8_t)BootState::APP_INVALID;
        ns.bootState = (uint8_t)BootState::APP_INVALID;
    }
    if (data[0] != (uint8_t)Reply::ANNOUNCE) noteBootTraffic(nodeId, now);   // a reply: a session is on
    if (!markNodeAlive(nodeId, now) && changed) emitNode(nodeId, true);
#else
    markNodeAlive(nodeId, now);
#endif
}

static void onCanRx(uint32_t canId, const uint8_t* data, uint8_t len) {
    uint32_t now = millis();

    // BOOT_RSP_1 – BOOT_RSP_63 + the unconfigured announce: a bootloader talking (#365).
    if ((canId >= OpenSkyhawk::Boot::canIdBootRsp(1) && canId <= OpenSkyhawk::Boot::canIdBootRsp(MAX_NODE_ID))
        || canId == OpenSkyhawk::Boot::UNCONFIGURED_RSP_ID) {
        onBootRsp(canId, data, len, now);
        return;
    }

    // HB_1 – HB_63: update liveness; queue a sync (#387) only on a dead/unseen → alive transition
    if (canId >= canIdHb(1) && canId <= canIdHb(MAX_NODE_ID)) {
        uint8_t nodeId = (uint8_t)(canId - canIdHb(0));
#if PANELBRIDGE_NODE_STATUS
        NodeState& ns = _nodes[nodeId - 1];
        if (len >= 8) memcpy(&ns.last, data, 8);  // cache health for #86 reporting
        // A heartbeat comes from the app: the node has left its bootloader (#365).
        const bool leftBoot = ns.bootState != NODE_BOOT_STATE_APP || ns.updating;
        ns.bootState = NODE_BOOT_STATE_APP;
        ns.updating  = false;
        if (markNodeAlive(nodeId, now)) queueSync(nodeId);
        else if (leftBoot) emitNode(nodeId, true);
#else
        if (markNodeAlive(nodeId, now)) queueSync(nodeId);
#endif
        return;
    }

    // HEALTH_1 – HEALTH_63: cache internal die temp + health/fault fields for host reporting (#213).
    // Cache only — HB owns liveness/SYNC, so a health frame never triggers markNodeAlive.
    if (canId >= canIdHealth(1) && canId <= canIdHealth(MAX_NODE_ID)) {
#if PANELBRIDGE_NODE_STATUS
        if (len >= sizeof(NodeHealthPayload)) {
            uint8_t nodeId = (uint8_t)(canId - canIdHealth(0));
            NodeHealthPayload h;
            memcpy(&h, data, sizeof(h));
            NodeState& ns = _nodes[nodeId - 1];
            ns.dieTempC    = h.dieTempC;
            ns.healthFlags = h.flags;
            ns.faultMask   = h.faultMask;
            ns.faultId     = h.faultId;
            // Board kind (#344): push a live delta when it changes — the alive delta went out on
            // the node's first HB, before any HEALTH_n, with kind 00.
            if (h.nodeKind != ns.nodeKind) {
                ns.nodeKind = h.nodeKind;
                if (ns.alive) emitNode(nodeId, true);
            }
        }
#endif
        return;
    }

    // TELEM_1 – TELEM_63: paged node telemetry — forwarded to the host unread (#216). Like HEALTH,
    // never a liveness signal (HB owns that).
    if (canId >= canIdTelem(1) && canId <= canIdTelem(MAX_NODE_ID)) {
#if PANELBRIDGE_NODE_STATUS
        if (len == sizeof(TelemPayload) && data[0] != 0)
            emitTelem((uint8_t)(canId - canIdTelem(0)), data);
#endif
        return;
    }

    // EVT_1 – EVT_63: 8-byte ControlPacketPair, dispatch each non-null slot
    if (canId >= canIdEvt(1) && canId <= canIdEvt(MAX_NODE_ID)) {
        if (len < 8) return;
        ControlPacketPair pair;
        memcpy(&pair, data, 8);
        dispatchEvtSlot(pair.a.controlId, pair.a.value);
        if (pair.b.controlId != 0x0000)
            dispatchEvtSlot(pair.b.controlId, pair.b.value);
        return;
    }

    // EVT_REL_1 – EVT_REL_63: 8-byte ControlPacketPair; value reinterpreted signed -> %+d (variable_step)
    if (canId >= canIdEvtRel(1) && canId <= canIdEvtRel(MAX_NODE_ID)) {
        if (len < 8) return;
        ControlPacketPair pair;
        memcpy(&pair, data, 8);
        dispatchRelSlot(pair.a.controlId, pair.a.value);
        if (pair.b.controlId != 0x0000)
            dispatchRelSlot(pair.b.controlId, pair.b.value);
        return;
    }

    // EVT_DIR_1 – EVT_DIR_63: 8-byte ControlPacketPair; value +-1 -> INC/DEC (fixed_step)
    if (canId >= canIdEvtDir(1) && canId <= canIdEvtDir(MAX_NODE_ID)) {
        if (len < 8) return;
        ControlPacketPair pair;
        memcpy(&pair, data, 8);
        dispatchDirSlot(pair.a.controlId, pair.a.value);
        if (pair.b.controlId != 0x0000)
            dispatchDirSlot(pair.b.controlId, pair.b.value);
        return;
    }

    // EVT_ACTION_1 – EVT_ACTION_63: 8-byte ControlPacketPair; value 0 -> TOGGLE (action)
    if (canId >= canIdEvtAction(1) && canId <= canIdEvtAction(MAX_NODE_ID)) {
        if (len < 8) return;
        ControlPacketPair pair;
        memcpy(&pair, data, 8);
        dispatchActionSlot(pair.a.controlId, pair.a.value);
        if (pair.b.controlId != 0x0000)
            dispatchActionSlot(pair.b.controlId, pair.b.value);
        return;
    }

    // ECHO_1 – ECHO_63: consume TEST_SEQ RTT response, log locally
    if (canId >= canIdEcho(1) && canId <= canIdEcho(MAX_NODE_ID)) {
        if (!STM32Board::isDebug() || len < 8) return;
        uint16_t seq;    memcpy(&seq,    data,     2);
        uint32_t sentMs; memcpy(&sentMs, data + 2, 4);
        uint32_t rtt = now - sentMs;
        auto& d = STM32Board::diagSerial();
        d.print(F("[BRIDGE] ECHO node=")); d.print((uint8_t)(canId - canIdEcho(0)));
        d.print(F(" seq="));              d.print(seq);
        d.print(F(" rtt="));              d.print(rtt); d.println(F("ms"));
        return;
    }

    // READY_1 – READY_63: node boot-complete — mark alive and queue it for a sync (#387), whatever
    // its prior state: READY signals a fresh boot. A READY flagged RESYNC is a node finishing its
    // answer to our SYNC_REQ (#383, #387): cache its version and move on to the next node — never
    // queue it again, or the two would answer each other forever.
    if (canId >= canIdReady(1) && canId <= canIdReady(MAX_NODE_ID)) {
        uint8_t nodeId = (uint8_t)(canId - canIdReady(0));
        const bool resync = len > 4 && (data[4] & static_cast<uint8_t>(ReadyFlag::RESYNC));
        if (STM32Board::isDebug()) {
            auto& d = STM32Board::diagSerial();
            d.print(resync ? F("[BRIDGE] READY (resync) node=") : F("[BRIDGE] READY node=")); d.println(nodeId);
        }
#if PANELBRIDGE_NODE_STATUS
        // Firmware version (#295): every boot re-announces it, so a reflash is seen at once. Cache
        // it before markNodeAlive() so an alive delta already carries it; a node that rebooted
        // inside the heartbeat timeout stays alive, so push the change as its own delta. An empty
        // READY is older firmware: not reported.
        NodeState& ns = _nodes[nodeId - 1];
        ReadyPayload r = {};
        if (len >= 3) memcpy(&r, data, len < sizeof(r) ? len : sizeof(r));
        const bool fwChanged = r.fwMajor != ns.fwMajor || r.fwMinor != ns.fwMinor
                             || r.fwPatch != ns.fwPatch || r.bootloader != ns.bootloader
                             || ns.bootState != NODE_BOOT_STATE_APP;
        ns.fwMajor = r.fwMajor;
        ns.fwMinor = r.fwMinor;
        ns.fwPatch = r.fwPatch;
        ns.bootloader = r.bootloader;   // READY byte 3 (#365); 0 from firmware without it
        ns.bootState  = NODE_BOOT_STATE_APP;
        ns.updating   = false;
        if (!markNodeAlive(nodeId, now) && fwChanged) emitNode(nodeId, true);
#else
        markNodeAlive(nodeId, now);
#endif
        if (!resync) queueSync(nodeId);                  // a fresh boot: sync it (#387)
        else if (nodeId == _syncing) _syncing = 0;       // its answer is complete: next node
        return;
    }
    // All other IDs discarded silently
}

static void checkNodeTimeouts(uint32_t now) {
    for (uint8_t i = 0; i < MAX_NODE_ID; i++) {
#if PANELBRIDGE_NODE_STATUS
        // Update traffic stopped (#365): UPDATING off — a board left in its bootloader now reads as
        // waiting, which the host shows as stuck when it is APP_INVALID / APP_UNSTABLE.
        if (_nodes[i].updating && (int32_t)(now - _nodes[i].lastBootMs) > (int32_t)NODE_BOOT_UPDATING_MS) {
            _nodes[i].updating = false;
            if (_nodes[i].alive) emitNode(i + 1, true);
        }
#endif
        if (!_nodes[i].alive) continue;
        // Signed elapsed: if `now` is (slightly) behind lastSeenMs — e.g. a millisecond ticked
        // between sampling `now` and onCanRx stamping lastSeenMs during the same loop — the unsigned
        // difference would wrap to ~4.29e9 and trip a false timeout. Cast to signed so a small
        // negative reads as "not yet elapsed", not "long overdue" (#225).
        if ((int32_t)(now - _nodes[i].lastSeenMs) > (int32_t)HB_TIMEOUT_MS) {
            _nodes[i].alive = false;
            uint8_t nodeId  = i + 1;
            if (STM32Board::isDebug()) {
                auto& d = STM32Board::diagSerial();
                d.print(F("[BRIDGE] node=")); d.print(nodeId); d.println(F(" dead"));
            }
            _deadCount++;
            _deadWarn    = true;            // a tracked node died → WARNING (red/green alternating),
            _lastDeathMs = now;             // for DEAD_WARN_MS from the latest death (#393)
            STM32Board::setWarning(true);
            if (_cbDead) _cbDead(nodeId);
#if PANELBRIDGE_NODE_STATUS
            emitNode(nodeId, false);   // push removal on alive → dead (#86)
#endif
        }
    }
    // No new death for DEAD_WARN_MS: the LED goes back to green, the node stays tracked as dead
    // (#393). Signed elapsed, as above.
    if (_deadWarn && (int32_t)(now - _lastDeathMs) >= (int32_t)(DEAD_WARN_MS)) clearDeadWarning();
}

static void onModelTimeChange(char* value) {
    int32_t sec = 0;
    for (uint8_t i = 0; i < 5 && value[i] != '\0'; i++) {
        if (value[i] == '.') break;
        if (value[i] >= '0' && value[i] <= '9')
            sec = sec * 10 + (value[i] - '0');
    }
    if (_lastModelTimeSec < 0) {
        _lastModelTimeSec = sec;  // seed — no SYNC_REQ on first value
        return;
    }
    if (sec < _lastModelTimeSec) {
        STM32Board::log("[BRIDGE] DCS session change — sync every node");
        for (uint8_t i = 0; i < MAX_NODE_ID; i++)
            if (_nodes[i].alive) queueSync(i + 1);
    }
    _lastModelTimeSec = sec;
}

// DCS-BIOS export listener — forwards the whole export stream to CTRL_BCAST (#295): every address
// of whatever aircraft is flying, plus CommonData and the metadata, so the nodes decide what they
// use. It starts at 0x0002 because a ControlPacket's controlId 0x0000 is the empty-slot sentinel —
// the one address CAN can't carry (the first two characters of MetadataStart's _ACFT_NAME).
// ExportStreamListener::firstExportStreamListener (Protocol.cpp) is zero-initialized
// before any constructors run, so file-scope registration is safe.
static constexpr uint16_t EXPORT_FIRST_ADDR = 0x0002;
static constexpr uint16_t EXPORT_LAST_ADDR  = 0xFFFE;

// The listener itself is ExportDispatcher, below the handlers it calls.

#if PANELBRIDGE_NODE_STATUS
// Host roster request (#86): the client writes NODE_STATUS_REQ_ADDR on the DCS-BIOS
// export stream; PanelBridge replies with the full roster. handleDcsBiosExport()
// drops this address so it is never broadcast onto CAN.
// (Handled by ExportDispatcher below — #389.)
#endif

// Host "forget this node" (#384): value = a NODE_ID that is gone on purpose. Only a dead node is
// dropped — a live one would just come back — then the roster goes out so the host reconciles.
static void onForgetRequest(unsigned int value) {
    const uint8_t nodeId = (uint8_t)value;
    if (nodeId < 1 || nodeId > MAX_NODE_ID || !_nodes[nodeId - 1].everSeen || _nodes[nodeId - 1].alive) return;
    forgetNode(nodeId);
#if PANELBRIDGE_NODE_STATUS
    emitAllNodes();
#endif
}

// The Gateway asks the bridge itself to update (#367): reset into the bootloader, which then talks to
// the RP2040 over this same UART. Only with a bootloader that speaks serial installed — otherwise the
// request is ignored (STM32Board::enterBootloader()).
// (BRIDGE_ENTER_EXPORT_ADDRESS → STM32Board::enterBootloader(TRANSPORT_SERIAL), in ExportDispatcher.)

// Host → bootloader relay (#365, stream encoding #366): each export record in the reserved window is
// a byte stream of whole CAN frames — mark|len, id lo, id hi, data, with 0x55 / 0x56 escaped
// (BootProtocol.h says why). A record always starts on a frame boundary, so a lost record costs only
// its own frames. Only BOOT_CMD_1-63 and the unconfigured command ID go on the bus: the host can't
// inject anything else onto CAN.
class BootRelay {
public:
    void onWrite(unsigned int address, unsigned int data) {
        if (address == OpenSkyhawk::Boot::RELAY_EXPORT_ADDRESS) _need = 0;   // a record starts a frame
        feed((uint8_t)data);
        feed((uint8_t)(data >> 8));
    }
private:
    void feed(uint8_t b) {
        using namespace OpenSkyhawk::Boot;
        if (!_need) {                                    // between frames: a mark, or padding
            if ((b & 0xF0) == RELAY_FRAME_MARK && (b & 0x0F) <= 8) { _need = 2 + (b & 0x0F); _pos = 0; _esc = false; }
            return;
        }
        if (_esc) {
            _esc = false;
            if (b == RELAY_ESC_55) b = 0x55;
            else if (b == RELAY_ESC_56) b = 0x56;
            else { _need = 0; return; }                  // a broken escape: drop the frame
        } else if (b == RELAY_ESCAPE) { _esc = true; return; }
        _f[_pos++] = b;
        if (_pos < _need) return;
        _need = 0;
        const uint16_t id  = _f[0] | (_f[1] << 8);
        const bool toNode  = id >= canIdBootCmd(1) && id <= canIdBootCmd(MAX_NODE_ID);
        if (!toNode && id != UNCONFIGURED_CMD_ID) return;
        CANProtocol::send(id, _f + 2, (uint8_t)(_pos - 2));
#if PANELBRIDGE_NODE_STATUS
        // Only a node with a bootloader can be updated: a CONNECT to one without (it ignores it)
        // must not show it as UPDATING.
        if (toNode && _nodes[id - CMD_ID_BASE - 1].bootloader) noteBootTraffic((uint8_t)(id - CMD_ID_BASE), millis());
#endif
    }
    uint8_t _f[2 + 8];
    uint8_t _need = 0, _pos = 0;   // _need = 2 + len while a frame is open, else 0
    bool    _esc  = false;
};
static BootRelay _bootRelay;

// THE one ExportStreamListener on the bridge (#389). The DCS-BIOS library assumes listener ranges
// never overlap: it keeps them sorted by last address and, for each word, stops at the first one
// that starts above it — so a reserved-address listener nested inside the whole-stream range cut off
// every word below it, and almost no sim output reached CAN. Everything the bridge reads from the
// export stream is therefore routed here. Do NOT register another ExportStreamListener (or a
// DcsBios::StringBuffer / IntegerBuffer, which are listeners too) in PanelBridge.
class ExportDispatcher : public DcsBios::ExportStreamListener {
public:
    ExportDispatcher() : DcsBios::ExportStreamListener(EXPORT_FIRST_ADDR, EXPORT_LAST_ADDR) {
        memset(_modelTime, ' ', MODEL_TIME_LEN);
        _modelTime[MODEL_TIME_LEN] = '\0';
    }
    void onDcsBiosWrite(unsigned int address, unsigned int data) override {
        // Model time (CommonData, 5 chars): latch it once the stream has moved past it — words come
        // in ascending address order and MetadataEnd closes every frame — so a half-updated value
        // can never read as a rewind (a false DCS session change).
        if (_modelTimeDirty && address > MODEL_TIME_LAST) {
            _modelTimeDirty = false;
            onModelTimeChange(_modelTime);
        }
        if (address >= CommonData_MOD_TIME_A && address <= MODEL_TIME_LAST) {
            const unsigned int i = address - CommonData_MOD_TIME_A;
            setChar(i, (char)(data & 0xFF));
            if (i + 1 < MODEL_TIME_LEN) setChar(i + 1, (char)(data >> 8));
        }
#if PANELBRIDGE_NODE_STATUS
        if (address == NODE_STATUS_REQ_ADDR) { emitAllNodes(); return; }   // the host's roster request (#86)
#endif
        if (address == NODE_FORGET_REQ_ADDR) { onForgetRequest(data); return; }   // #384
        if (address == OpenSkyhawk::Boot::BRIDGE_ENTER_EXPORT_ADDRESS) {           // #367
            STM32Board::enterBootloader(OpenSkyhawk::Boot::TRANSPORT_SERIAL);
            return;
        }
        if (address >= OpenSkyhawk::Boot::RELAY_EXPORT_ADDRESS
            && address < OpenSkyhawk::Boot::RELAY_EXPORT_ADDRESS + 2 * OpenSkyhawk::Boot::RELAY_EXPORT_WORDS) {
            _bootRelay.onWrite(address, data);   // #365 / #366
            return;
        }
        handleDcsBiosExport((uint16_t)address, (uint16_t)data);   // everything else → CTRL_BCAST
    }
private:
    static constexpr unsigned int MODEL_TIME_LEN  = 5;
    static constexpr unsigned int MODEL_TIME_LAST = CommonData_MOD_TIME_A + MODEL_TIME_LEN - 1;
    void setChar(unsigned int i, char c) {
        if (_modelTime[i] == c) return;   // DCS-BIOS resends unchanged words (autosync)
        _modelTime[i] = c;
        _modelTimeDirty = true;
    }
    char _modelTime[MODEL_TIME_LEN + 1];
    bool _modelTimeDirty = false;
};
static ExportDispatcher _exportDispatcher;

} // anonymous namespace

namespace PanelBridge {

void onNodeAlive(NodeCallback cb) { _cbAlive = cb; }
void onNodeDead(NodeCallback cb)  { _cbDead  = cb; }

void setup() {
    STM32Board::begin();
    if (STM32Board::isDebug()) {
        auto& d = STM32Board::diagSerial();
        d.println(F("=============================="));
        d.println(F("  PanelBridge  NODE_ID=0"));
        d.println(F("=============================="));
    }
    Serial.begin(250000);
    CANProtocol::onStatusChange(STM32Board::onCanStatus);
    CANProtocol::filterAcceptAll();
    CANProtocol::onReceive(onCanRx);
    CANProtocol::start();
    // No SYNC_REQ here (#387): each node is queued for a sync as its first heartbeat arrives.
#if PANELBRIDGE_NODE_STATUS
    emitAllNodes();   // seed the host with the current roster (node-0 row only at cold boot) (#86)
    // It goes out from loop() (serviceRoster), after the sketch's DcsBios::setup() — whose
    // Serial.begin() restart once stranded a boot row written here (#367 bench).
#endif
    STM32Board::markBootHealthy();   // the bootloader's crash-loop counter back to 0 (#364)
}

void loop() {
    STM32Board::tick();
    CANProtocol::drain();
    // Sample `now` AFTER draining CAN RX. onCanRx (called from drain) stamps each node's
    // lastSeenMs with its own millis(); if `now` were sampled before drain, a millisecond ticking
    // over during drain leaves now < lastSeenMs, and the unsigned `now - lastSeenMs` in
    // checkNodeTimeouts underflows to ~4.29e9 > HB_TIMEOUT_MS — a false one-loop "dead" flap on a
    // node that is transmitting normally (#225).
    uint32_t now = millis();
    checkNodeTimeouts(now);
    serviceSync(now);
#if PANELBRIDGE_NODE_STATUS
    serviceRoster();
#endif

    // Node status (#340): HB_0 every 500 ms and HEALTH_0 every 1 s. HB_0 is an unconditional
    // liveness beacon — unlike CTRL_BCAST, which only moves when a DCS export changes — so nodes
    // detect master loss even when the sim is idle/paused. The bridge is a node too: its own
    // FaultSources (e.g. a future host-link watchdog) roll up into HEALTH_0. No master watchdog
    // runs here (NODE_ID 0 is the master); the bridge keeps no RX count for its heartbeat.
    CANProtocol::serviceNodeStatus(NodeKind::BRIDGE);

    auto& diag = STM32Board::diagSerial();
    while (diag.available()) {
        char c = (char)diag.read();
        if (c != 'T') continue;
        _testSeqNum++;
        _testSeqSentMs = millis();
        uint8_t payload[8] = {};
        payload[0] = (uint8_t)(_testSeqNum & 0xFF);
        payload[1] = (uint8_t)(_testSeqNum >> 8);
        payload[2] = (uint8_t)(_testSeqSentMs & 0xFF);
        payload[3] = (uint8_t)((_testSeqSentMs >>  8) & 0xFF);
        payload[4] = (uint8_t)((_testSeqSentMs >> 16) & 0xFF);
        payload[5] = (uint8_t)((_testSeqSentMs >> 24) & 0xFF);
        // payload[6..7] = reserved = 0
        CANProtocol::send(CAN_ID_TEST_SEQ, payload, 8);
        if (STM32Board::isDebug()) {
            diag.print(F("[BRIDGE] TEST_SEQ seq=")); diag.println(_testSeqNum);
        }
    }
}

} // namespace PanelBridge

#ifdef PANELBRIDGE_TEST
namespace PanelBridge {

void testDispatchEvt(uint16_t controlId, uint16_t value) {
    dispatchEvtSlot(controlId, value);
}

void testDispatchRel(uint16_t controlId, uint16_t value) {
    dispatchRelSlot(controlId, value);
}

void testDispatchDir(uint16_t controlId, uint16_t value) {
    dispatchDirSlot(controlId, value);
}

void testDispatchAction(uint16_t controlId, uint16_t value) {
    dispatchActionSlot(controlId, value);
}

void testFeedCanFrame(uint32_t canId, const uint8_t* data, uint8_t len) {
    onCanRx(canId, data, len);
}

uint32_t testDcsSendCount() {
    return _testDcsSends;
}

void testHandleExport(uint16_t address, uint16_t value) {
    handleDcsBiosExport(address, value);
}

#if PANELBRIDGE_NODE_STATUS
void testFeedHeartbeat(uint8_t nodeId, uint8_t flags, uint16_t uptime,
                       uint16_t rxCount, uint16_t esr) {
    HeartbeatPayload hb{ nodeId, flags, uptime, rxCount, esr };
    memcpy(&_nodes[nodeId - 1].last, &hb, sizeof(hb));
    markNodeAlive(nodeId, millis());
}

void testFeedHealth(uint8_t nodeId, int8_t dieTempC,
                    uint8_t hFlags, uint8_t faultMask, uint8_t faultId, uint8_t nodeKind) {
    // Mirrors the HEALTH_n branch of onCanRx: no liveness change; a kind change pushes a delta.
    NodeState& ns = _nodes[nodeId - 1];
    ns.dieTempC    = dieTempC;
    ns.healthFlags = hFlags;
    ns.faultMask   = faultMask;
    ns.faultId     = faultId;
    if (nodeKind != ns.nodeKind) {
        ns.nodeKind = nodeKind;
        if (ns.alive) emitNode(nodeId, true);
    }
}

void testRequestNodeStatus() { emitAllNodes(); serviceRoster(true); }

void testCheckTimeouts(uint32_t now) { checkNodeTimeouts(now); }
#endif // PANELBRIDGE_NODE_STATUS

} // namespace PanelBridge
#endif // PANELBRIDGE_TEST

#endif // ARDUINO_ARCH_STM32
