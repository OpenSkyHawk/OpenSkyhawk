# CAN idle-board emulator (gitignored, bench only)

Emulates idle cockpit boards on the CANable for client testing (Firmware sheet chips, counts, banner).
Each board sends HB_n (500 ms), HEALTH_n (1 s, its kind), a boot READY_n with its firmware version and
bootloader byte, and READY_n (RESYNC) on SYNC_REQ. No inputs, no bootloader: updates to these boards
end *No response* — real boards are needed for update testing (#175/#176).

Setup (once): `python3 -m venv .venv && .venv/bin/pip install python-can pyserial`
Run: `.venv/bin/python emu_fw.py /dev/cu.usbmodem207838AC38461 [--skip 3,4]` (Ctrl-C to stop)

Boards: #3 PDU 0.3.0 (up to date) · #4 PDU 0.2.0 (update available) · #5 PDU 0.3.1 (newer) ·
#6 PDU 0.3.0 (custom, no image) · #10 PG 0.3.0 (custom) · #11 PG 1.0.0 (major mismatch) ·
#12 PG no READY (not reported) · #13 PG 0.3.0 bootloader 0 (manual update only).
Listen first: only node 0 (the Gateway) should be heartbeating, or use --skip for real boards.
