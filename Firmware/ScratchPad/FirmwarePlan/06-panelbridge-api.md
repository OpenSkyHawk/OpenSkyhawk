# 06 — PanelBridge API

**Owns:** Node tracking, `ExportStreamListener` contract, input dispatch orchestration,
sequential `SYNC_REQ` (one node at a time), DCS session change detection, and DCS output submission to CAN.
**Does not own:** CAN frame IDs or queue implementation details (→ 02), DCS-BIOS entry struct
and generator rules (→ 04), boot sequence steps (→ 09), UART/HID protocol (→ 03).

---

## Role

PanelBridge is the single STM32F103 CAN master that:

1. Runs the DCS-BIOS library on UART2 (`Serial`, PA2/PA3 — the link to SimGateway).
2. Receives all DCS-BIOS export values and submits them to CANProtocol's `CTRL_BCAST`
   batching path.
3. Receives CAN EVTs from PanelGroup nodes and routes them:
   - `0x8000 <= controlId <= 0x86FF` → binary search in generated input map → `sendDcsBiosMessage()`
   - `controlId < 0x8000` → wrap in HID frame → UART → SimGateway
4. Tracks node liveness from `HB_1`-`HB_63`, and sends its own `HB_0` master beacon and
   `HEALTH_0` through `CANProtocol::serviceNodeStatus()` like every node (#93/#340), announcing
   board kind `BRIDGE` (#344).

---

## Node Tracking

PanelBridge tracks sub-node liveness via heartbeat frames:

```cpp
void onNodeAlive(uint8_t nodeId) { /* fires when a node transitions dead/unseen → alive */ }
void onNodeDead(uint8_t nodeId)  { /* fires if no HB seen for 3 seconds */ }

PanelBridge::onNodeAlive(onNodeAlive);
PanelBridge::onNodeDead(onNodeDead);
```

Node alive/dead callbacks are optional; PanelBridge continues to function without them.

**A node in its bootloader stays alive (#365).** Its `BOOT_RSP_n` frames — the bootloader announces
every second, also during a stalled transfer — refresh liveness like a heartbeat (without the
SYNC_REQ a revived node gets: a bootloader takes none), so it never times out, never drops
`present`, and never drives WARNING while it is being flashed. The bridge caches its bootloader
version and `BootState` for `_NODE_STATUS` (`04`); a heartbeat or READY from the app clears them back
to "app running".

## Bootloader Relay (#365)

The bridge is a dumb relay between the host and the boards' bootloaders (`12-bootloader.md`):

- **Down:** `BootRelay` (fed by the export dispatcher for `0xFF10`–`0xFF4F`, #389) decodes each record as a
  stream of whole frames (`04`: mark + len, id, data, `0x55` / `0x56` escaped; a record starts on a frame
  boundary, so the decoder resets at the window's first word) and sends each frame as it completes —
  only `BOOT_CMD_1`–`63` and `0x7C0`. `handleDcsBiosExport()` drops the window, so it never reaches
  `CTRL_BCAST`.
- **Up:** every `BOOT_RSP_n` / `0x7C1` frame goes to the host as `_BOOT_RSP <id><len><data>`.
- **UPDATING:** relayed traffic for node n sets bit 7 of its `bootState` for 3 s (pushed as a delta when
  it starts and when it lapses) — replies from its bootloader always; commands to it only once a
  bootloader has been seen for it, so a CONNECT to a board without one (which ignores it) never shows
  it as updating.
- **Not the bridge itself:** it never acts on `BOOT_CMD_0`. The bridge is updated over USART2 by the
  Gateway's uploader (#367): the export dispatcher, on a write to `0xFF02` (dropped by
  `handleDcsBiosExport()`) calls `STM32Board::enterBootloader(TRANSPORT_SERIAL)`, and the `bridge`
  bootloader takes it from there (`12-bootloader.md`).

**Dead-node WARNING (#393, D34).** A tracked node's death raises the status LED's WARNING at once. It ends:
- `DEAD_WARN_MS` (default 120000) after the last death — each new death raises it again and restarts
  the time;
- at once, when no tracked node is dead any more (the last one returned or was forgotten).

Only the LED times out: the node stays dead in tracking and `present 00` in the roster. The bridge's own
overheat (`NODE_OVERHEAT_C` builds) shares the LED latch and is left up while it is true.

**Forgetting a node (#384).** A node that is gone on purpose stops counting as dead: its tracking
is cleared, a WARNING it held clears, and the roster leaves it out.
- **Automatic on an ID change:** `onBootRsp()` sees the bootloader's `NODE_SET` reply with status OK
  on the old ID's `BOOT_RSP_n` (the Gateway uploader's `SET_NODE_ID`), forgets that ID and re-sends
  the roster. The board comes back under its new ID through its own announcements.
- **On request:** the export dispatcher, on a write to `NODE_FORGET_REQ_ADDR` (`0xFF04`,
  value = the NODE_ID) forgets a node only while it is dead, then re-sends the roster. A live node
  is ignored, and one that comes back later reappears as new.

**Timeout clock (elapsed is signed):** `checkNodeTimeouts` samples `now` **after** `CANProtocol::drain()` (which stamps each node's `lastSeenMs` from `onCanRx`) and compares `(int32_t)(now - lastSeenMs) > HB_TIMEOUT_MS`. Both guard the same hazard — a millisecond ticking between the loop's `now` and the in-drain `lastSeenMs` would make the *unsigned* difference wrap to ~4.29e9 and declare a live node dead for one loop (a split-second false `present=00`→`present=01` flicker). Signed elapsed reads a small negative as "not yet elapsed" (#225).

**Heartbeat recovery handling:** When PanelBridge receives `HB_n` from a node that was
previously unseen or marked dead, it marks the node alive, fires `onNodeAlive(nodeId)`, and
queues it for a sync (§ Sequential sync, #387): a `SYNC_REQ` naming that node alone asks it to
re-poll its inputs and send its current state. No other node answers.

**READY frame handling:** When PanelBridge receives a READY frame (`0x400+n`) from node n,
the node is confirmed online and ready to answer a full-state request. PanelBridge logs the
READY event, updates `lastSeenMs` like a heartbeat, marks the node alive if needed, and queues it
for a sync. The READY frame carries no input state itself; the EVTs the node emits in answer to its
`SYNC_REQ` are the state snapshot, and its READY(RESYNC) after them ends the sync.

**Node-status reporting to the host (#86; `PANELBRIDGE_NODE_STATUS`, on by default since #295, `=0` compiles it out):**
PanelBridge surfaces the roster + per-node health to OpenSkyhawk Client over DCS-BIOS (see
`04-dcs-bios-integration.md`). It caches each node's last `HeartbeatPayload` (`NodeState::last`,
populated in the `HB_n` handler) plus its last `HEALTH_n` fields (`dieTempC` + health/fault +
`nodeKind`, cached in the `HEALTH_n` handler, #221/#344) and the firmware version from its last
`READY_n` (`fwMajor`/`fwMinor`/`fwPatch`, cached in the `READY_n` handler, #295) and emits a
`_NODE_STATUS <hex>` DCS-BIOS command message (proto v4):

- on every alive/dead transition — a single bare `_NODE_STATUS` (a live delta; the 3 s heartbeat
  timeout in `checkNodeTimeouts` emits `present=00` for a silently-dead node),
- when an alive node's cached `nodeKind` changes (#344) — normally its first `HEALTH_n`, ~1 s after
  the alive delta, which went out with kind `00`,
- when a `READY_n` changes an alive node's cached firmware version (#295) — a `RESYNC` READY
  (#383, the answer to the bridge's own `SYNC_REQ`) is cached the same way but never triggers a
  `SYNC_REQ` of its own — a reflash inside the
  heartbeat timeout, and
- at boot, and in response to a host request — a DCS-BIOS export write to `NODE_STATUS_REQ_ADDR`
  (`0xFF00`; `0x86FE` before v4), handled by the export dispatcher (§ ExportStreamListener), excluded from the CAN broadcast. A
  request/boot reply is the bridge's own node-0 row (its live heartbeat state +
  `CANProtocol::lastNodeHealth()`, the `HEALTH_0` it last sent), then the full roster, then
  `_NODE_STATUS_END <count>` (count includes node 0), so the host can tell the burst is complete
  and prune nodes absent from it.

SimGateway is unchanged — the ASCII messages and the binary request pass through transparently.

**Node telemetry to the host (#216, same flag):** every `TELEM_n` frame (`0x181`–`0x1BF`) is
forwarded unread as `_NODE_TELEM <nodeId><8 frame bytes>` as soon as it arrives — no cache, no
decode, so a new `TelemPage` needs no bridge change. Page-`0x00` and short frames are dropped; a
`TELEM_n` frame never marks a node alive. Contract: `04-dcs-bios-integration.md`.

---

## ExportStreamListener

PanelBridge registers **exactly one** DCS-BIOS `ExportStreamListener` (`ExportDispatcher`, #389),
covering `0x0002`–`0xFFFE`. It is file-scope, so no sketch declarations are needed.

> **One listener, never more.** The DCS-BIOS library keeps listeners sorted by *last* address and
> assumes their ranges never overlap: for each word it stops at the first listener that starts above
> it. Until #389 the reserved-address listeners (`0xFF00` roster, `0xFF02` bridge enter, `0xFF04`
> forget, the `0xFF10`–`0xFF4F` boot relay) and the model-time `StringBuffer` sat inside the
> whole-stream range, so every word below `0xFF00` was cut off and only `0xFFFE` reached CAN. The
> dispatcher routes those addresses itself; a `StringBuffer` / `IntegerBuffer` is a listener too, so
> none may be added to PanelBridge.

The listener overrides the DCS-BIOS Arduino library callback:

```cpp
void onDcsBiosWrite(unsigned int address, unsigned int data);
```

For every DCS-BIOS export address the stream carries (`0x0002`–`0xFFFE`: whatever aircraft is
flying, CommonData and the metadata; #295, D24), the listener builds a `ControlPacket` and calls:

```cpp
CANProtocol::sendBatched(CAN_ID_CTRL_BCAST, packet);
```

CANProtocol owns `ControlPacketPair` construction, the half-full batch deadline, mailbox
handling, and TX queue overflow policy. PanelBridge does not maintain a pending output queue.
All PanelGroup nodes receive every broadcast and each output object checks whether each
non-null packet's registered address matches.

---

## Input Dispatch

`PanelBridge::loop()` drains the CAN event queues each iteration. The dispatch **form is the frame**
the value arrived on (#147) — the map carries only `controlId → name`:

```
Receive a ControlPacketPair on one of the event frames:
  EVT_n (canIdEvt, ABS) / EVT_REL_n (canIdEvtRel, REL) / EVT_DIR_n (canIdEvtDir, DIR)
  / EVT_ACTION_n (canIdEvtAction, ACTION)
│
├── for each non-null slot:
│
│   ├── 0x8000 <= controlId <= 0x86FF  →  binary search in A4EC_InputMap (name)
│   │     ABS → sendDcsBiosMessage(name, "%u")         (set_state)
│   │     REL → sendDcsBiosMessage(name, "%+d")        (variable_step, signed step)
│   │     DIR → sendDcsBiosMessage(name, "INC"/"DEC")  (fixed_step, sign of ±1)
│   │     ACTION → sendDcsBiosMessage(name, "TOGGLE")  (action, selector 0 only)
│   │     → raw ASCII on UART → SimGateway → USB CDC → DCS
│   │     (REL/DIR/ACTION are DCS-routed only; a HID-range controlId on those frames is dropped)
│
│   └── controlId < 0x8000   →  wrap in HID frame (ABS frame only; see 03-uart-usb-hid-protocol.md)
│         send over UART to SimGateway
│         SimGateway sees HID_MAGIC → dispatch to HIDAxis / HIDButton
```

The input map (`A4EC_InputMap.h`) is included by PanelBridge only — not by PanelGroup sketches.
See `04-dcs-bios-integration.md` for the `{cmdId, name}` struct and the dispatch-by-frame model.
Slot B with `controlId = 0x0000` is the null sentinel and is ignored. Values above
`0x86FF`, including `0xFFFF`, are not DCS-BIOS inputs and are dropped/logged locally.

---

## Sequential sync (#387)

A node answers `SYNC_REQ` with every input as an EVT frame, then READY(RESYNC). When the bridge
broadcast `SYNC_REQ` to every node at once, the answers overflowed its RX ring — 3 nodes already
lost frames (a node's version, and control state), and 20–30 nodes would send ~1,500 frames in one
burst. So the bridge syncs **one node at a time**:

- **The queue** (`_syncQueue`, a bit per NODE_ID) gets a node when it is seen alive — its first
  heartbeat (which covers the bridge's own boot: no broadcast), its boot READY, or a recovery
  after a timeout — and every alive node on a **DCS session change** (`model_time` backward).
  A forgotten node (#384) leaves it.
- **`serviceSync()`** (every `loop()`) sends `SYNC_REQ` naming the lowest queued node, then waits
  for that node's READY(RESYNC) — the end of its answer — or `SYNC_TIMEOUT_MS` (150 ms) for a node
  that doesn't answer (older firmware, or busy), and moves to the next. A node's answer takes tens
  of ms (its EVT burst on the bus, then the bridge forwarding each to the host at 250 kbaud), so a
  30-node cockpit syncs in ~1–2 s; 4.5 s if none answered.
- The bridge's RX ring is 128 frames (`CAN_RX_RING_SIZE`, nodes keep 8; ~2 KB of RAM) and
  `rxDropCount()` counts overflow on the board (not reported over the bus). Sequential sync alone
  drops nothing on the bench, even with the old 8-frame ring; the 128 is for the bridge's own stalls
  under load — at 63 nodes ~440 frames/s keep arriving (heartbeats, health, ~500 inputs/s). The 5 s
  roster reply that once held its loop ~130 ms is written a row at a time since #388.

Each PanelGroup node that receives a `SYNC_REQ` for it re-reports every registered input's current
state as CAN EVTs — an input with no absolute state (`ActionButton`, the encoders) sends nothing
(`05` § Re-reporting) — then ends with READY(RESYNC). PanelBridge routes each EVT normally.

> **Note:** `DcsBios::resetAllStates()` re-sends panel input states to DCS and is useful when
> DCS-BIOS input handlers are registered locally on the running MCU. In the OpenSkyhawk
> architecture, input handling is distributed across PanelGroup nodes, so a `SYNC_REQ` to each
> node is the correct equivalent.

---

## DCS Session Change Detection

The DCS-BIOS binary stream includes a five-character model-time seconds string exported by
CommonData as `CommonData_MOD_TIME_A` (`0x0440` in the current generated `Addresses.h`).
PanelBridge uses the generated symbol, not a hard-coded number:

The export dispatcher assembles its 5 characters (`CommonData_MOD_TIME_A` … `+4`) and latches them
once the stream has moved past them in the same frame — words arrive in ascending order and
MetadataEnd closes every frame — so a half-updated value can never read as a rewind (#389; it was a
`DcsBios::StringBuffer`, which overlapped the whole-stream listener).

`onModelTimeChange(char* value)` converts the string to seconds and compares it with the
previous value. The first valid value only seeds the previous-value state. When a later value
decreases, PanelBridge queues every alive node for a sync (§ Sequential sync).

`SYNC_REQ` only asks PanelGroup nodes to re-send their physical input states. PanelBridge does
not run an active output refresh task; a DCS output arrives when the export stream next carries
it — on its next change, or DCS-BIOS's autosync, which re-sends every value every few seconds. LEDs
and gauges then update naturally from the usual export dispatcher path. Late outputs that catch up
are accepted.

---

## Sketch Structure

DCS-BIOS library is configured to use `Serial` (UART2, PA2/PA3) via the `DCSBIOS_DEFAULT_SERIAL`
define. The sketch calls `PanelBridge::setup()` then `DcsBios::setup()` and loops both.
No per-control declarations are needed — the generated input map covers everything.

```cpp
#define DCSBIOS_DEFAULT_SERIAL   // DCS-BIOS → Serial (UART2 PA2/PA3 → SimGateway)
#include <DcsBios.h>
#include <PanelBridge.h>

void setup() {
    PanelBridge::onNodeAlive(onNodeAlive);
    PanelBridge::onNodeDead(onNodeDead);
    PanelBridge::setup();                 // CAN init; DCS-BIOS stream on Serial
    DcsBios::setup();
}

void loop() {
    DcsBios::loop();       // receive DCS-BIOS stream; fire ExportStreamListener
    PanelBridge::loop();   // drain CAN EVTs; service batching deadlines; route inputs
}
```

`PanelBridge.h` must expose `PanelBridge::setup()` with no UART argument. `Serial` maps to
UART2 (PA2/PA3) in this STM32duino configuration and is owned directly by DCS-BIOS.

The sketch only needs `#include <STM32Board.h>` if it explicitly calls board-level helpers
such as `STM32Board::setDebug(true)`. `PanelBridge::setup()` uses STM32Board internally.

---

## TEST_SEQ

A single command byte (e.g. `'T'`) received on DiagSerial causes PanelBridge to broadcast
`TEST_SEQ` (0x011) and collect ECHO responses for RTT measurement. SimGateway is not involved.
PanelBridge does not publish diagnostics onto CAN; it only consumes ECHO responses and may
print local debug/test output on its own DiagSerial header.
