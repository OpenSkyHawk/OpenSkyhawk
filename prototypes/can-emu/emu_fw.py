"""Emulate idle cockpit boards on the CANable for the #173 Firmware sheet (no inputs, no actions).
Each board: HB_n every 500 ms, HEALTH_n every 1 s (its kind), a boot READY_n with its firmware
version + bootloader byte, and READY_n (RESYNC) whenever the bridge sends SYNC_REQ (0x012).
  emu_fw.py PORT [--skip 3,4]      runs until Ctrl-C
"""
import argparse, struct, time, can
PDU, PG = 2, 1
# node: (kind, fw tuple or None = never sends READY, bootloader)
BOARDS = {
    3:  (PDU, (0, 3, 0), 1),   # up to date (with 0.3.0 saved)
    4:  (PDU, (0, 2, 0), 1),   # update available 0.2.0 -> 0.3.0
    5:  (PDU, (0, 3, 1), 1),   # newer than release
    6:  (PDU, (0, 3, 0), 1),   # custom firmware: no image for #6
    10: (PG,  (0, 3, 0), 1),   # custom firmware: panel group
    11: (PG,  (1, 0, 0), 1),   # major mismatch (Gateway on 0.x)
    12: (PG,  None,      1),   # version not reported (no READY)
    13: (PG,  (0, 3, 0), 0),   # manual update only (no bootloader)
}
ap = argparse.ArgumentParser(); ap.add_argument("port"); ap.add_argument("--skip", default="")
a = ap.parse_args()
for s in filter(None, a.skip.split(",")): BOARDS.pop(int(s), None)
bus = can.interface.Bus(interface="slcan", channel=a.port, bitrate=500000)
def send(i, d): bus.send(can.Message(arbitration_id=i, is_extended_id=False, data=bytes(d)))
def ready(n, flags):
    kind, fw, bl = BOARDS[n]
    if fw: send(0x400 + n, [fw[0], fw[1], fw[2], bl, flags, 0, 0, 0])
t0 = time.monotonic()
for n in BOARDS: ready(n, 0); time.sleep(0.002)
print("emulating", sorted(BOARDS), flush=True)
next_hb = next_health = 0.0
try:
    while True:
        now = time.monotonic()
        if now >= next_hb:
            up = int(now - t0) & 0xFFFF
            for n in BOARDS: send(0x100 + n, struct.pack("<BBHHH", n, 0, up, 0, 0)); time.sleep(0.001)
            next_hb = now + 0.5
        if now >= next_health:
            for n, (kind, _, _) in BOARDS.items(): send(0x140 + n, [n, 30, 0, 0, 0, kind, 0, 0]); time.sleep(0.001)
            next_health = now + 1.0
        m = bus.recv(timeout=0.05)
        if m and m.arbitration_id == 0x012:
            tgt = m.data[0] if len(m.data) else 0
            for n in BOARDS:
                if tgt in (0, n): ready(n, 0x01)
except KeyboardInterrupt:
    pass
finally:
    bus.shutdown()
