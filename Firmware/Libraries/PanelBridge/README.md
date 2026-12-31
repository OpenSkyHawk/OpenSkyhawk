# PanelBridge

STM32 CAN master and DCS-BIOS processing node for OpenSkyhawk.

`PanelBridge` turns an STM32F103C8T6 into the CAN cluster master. It runs the DCS-BIOS
library on `Serial` (UART2, PA2/PA3 — wired to SimGateway), batches DCS cockpit-output
updates to `CTRL_BCAST` CAN frames, and routes panel input events (CAN EVTs) to either
DCS-BIOS ASCII commands or 6-byte HID frames back on the same UART.

## Architecture

```
SimGateway (RP2040)
    ↕ UART2 (PA2/PA3) @ 250000 baud
PanelBridge (STM32F103C8T6)    ← this library
    ↕ CAN @ 500 kbps
    ├── PanelGroup #1
    └── PanelGroup #N
```

**DCS-BIOS exports (sim → cockpit):** `ExportDispatcher`, the bridge's one DCS-BIOS listener (#389),
forwards the whole DCS-BIOS export
stream — every address of whatever aircraft is flying, plus CommonData and the metadata, except
`0x0000` (the CAN empty-slot sentinel) — and batches each value as a `ControlPacket` to
`CANProtocol::sendBatched(CAN_ID_CTRL_BCAST)`. PanelGroup nodes subscribe to these frames
to drive LEDs, gauges, and other outputs.

**Panel inputs (cockpit → sim):** CAN EVT frames from PanelGroup nodes carry pairs of
`ControlPacket` values. PanelBridge dispatches each slot:
- `controlId 0x8000–0x86FF` → binary search in `A4EC_INPUT_MAP` → `sendDcsBiosMessage()`
  → DCS-BIOS ASCII command on UART (forwarded by SimGateway to PC)
- `controlId < 0x8000` → 6-byte HID frame (`0xAA 0x55 controlId[2LE] value[2LE]`) on UART
  → SimGateway routes to USB HID axis/button report

## Dependencies

- [STM32Board](../STM32Board/README.md)
- [CANProtocol](../CANProtocol/CANProtocol.h)
- A4EC — input map and command IDs
- DCS-BIOS — `ExportStreamListener` (exactly one; no `StringBuffer` / `IntegerBuffer`, #389),
  `sendDcsBiosMessage()`

## UART wiring

| Signal | STM32 (PanelBridge) | RP2040 (SimGateway) |
|---|---|---|
| TX | PA2 (UART2 TX) | UART RX pin |
| RX | PA3 (UART2 RX) | UART TX pin |
| GND | GND | GND |

Both sides 3.3 V — no level shifter required. Baud rate: **250000**.

## Usage

```cpp
#define DCSBIOS_DEFAULT_SERIAL
#include <DcsBios.h>
#include <PanelBridge.h>
#include <STM32Board.h>

void onAlive(uint8_t nodeId) { /* node came online */ }
void onDead(uint8_t nodeId)  { /* node timed out  */ }

void setup() {
    // STM32Board::setDebug(true);       // bench only — off by default; with it on every input is
                                         // also logged, blocking (~300 inputs/s instead of ~1,450, #389)
    PanelBridge::onNodeAlive(onAlive);   // optional
    PanelBridge::onNodeDead(onDead);     // optional
    PanelBridge::setup();
    DcsBios::setup();
}

void loop() {
    DcsBios::loop();
    PanelBridge::loop();
}
```

`DCSBIOS_DEFAULT_SERIAL` must be defined **before** `#include <DcsBios.h>` in the sketch.
It makes the DCS-BIOS library own `Serial` (UART2). `PanelBridge.h` must be included
**after** `DcsBios.h`.

## Node tracking

PanelBridge tracks up to 63 PanelGroup nodes. A node is marked alive on first heartbeat
or READY frame; dead after 3 s without a heartbeat. A death shows WARNING on the status LED until
2 minutes (`DEAD_WARN_MS`) after the last one; the node stays tracked as dead (#393).

On each alive transition, and on a boot READY, PanelBridge queues the node for a sync: it sends `SYNC_REQ` naming one node at a time, and
the node re-reports its current input state and ends with READY(RESYNC) (#383, #387). A DCS session
change queues every alive node.

### Reporting nodes to the host (#86)

On by default (`-DPANELBRIDGE_NODE_STATUS=0` compiles it out), PanelBridge surfaces the roster + per-node
health to OpenSkyhawk Client over DCS-BIOS — no bespoke sideband, SimGateway untouched:

- **Response:** a DCS-BIOS command message `_NODE_STATUS <hex>` per node (proto v4: 19 bytes =
  38 hex chars — heartbeat, health, board kind, firmware version and bootloader fields; layout in
  `NodeStatusField`). A bare message is a live delta (on each
  alive/dead transition; a 3 s heartbeat timeout reports `present=00` for silent death). A
  request/boot reply is the full roster terminated by `_NODE_STATUS_END <count>` so the host can
  reconcile/prune; it goes out a row at a time as the UART has room (#388). The node-0 row is the
  bridge itself. PanelBridge caches each node's last `HB_n`, `HEALTH_n` and `READY_n`.
- **Request:** the client writes a DCS-BIOS export to the reserved address `0xFF00`
  (`NODE_STATUS_REQ_ADDR`); `ExportDispatcher` routes it and the bridge replies with the full roster.
- **Forget:** a write to `0xFF04` (`NODE_FORGET_REQ_ADDR`, value = a NODE_ID) drops a dead node that
  is gone on purpose, then re-sends the roster (#384).

Reserved IDs live in `NodeStatus.h`. See `FirmwarePlan/04-dcs-bios-integration.md`.

## DiagSerial test sequence

Sending `'T'` on DiagSerial (USART1, PA9/PA10, 115200) triggers a `TEST_SEQ` CAN frame
to all nodes. Each node replies with an `ECHO` frame; PanelBridge logs the RTT.

## API

See [`PanelBridge.h`](PanelBridge.h) for full Doxygen documentation.

| Function | Description |
|---|---|
| `PanelBridge::setup()` | Init board services, UART, CAN; arm the boot roster reply; clear the bootloader's crash-loop counter |
| `PanelBridge::loop()` | Drain CAN, check heartbeat timeouts, sync nodes one at a time, write roster rows, send HB_0/HEALTH_0, handle DiagSerial |
| `PanelBridge::onNodeAlive(cb)` | Callback fired when a node transitions to alive |
| `PanelBridge::onNodeDead(cb)` | Callback fired after 3 s with no heartbeat |
