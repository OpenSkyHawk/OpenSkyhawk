# Prototype sources

Scripts, design files and notes behind the prototypes, saved from the gitignored `work/` folder on
2026-12-31 so they aren't kept on one computer only. This is a snapshot: later changes in `work/` are
not copied here automatically.

| Folder | What it is |
|---|---|
| `soak-rig-291/` | Soak rig panels: control sizes, cutout notes, layout scripts, wiring guide generator |
| `gauge-prototypes/pcb/` | Scripts that drew, placed, routed and panelled the gauge boards, and the ordered panel |
| `gauge-prototypes/light-sim/` | Dial lighting simulation |
| `gauge-prototypes/cabin-test-pieces/` | Cabin gauge test print and panel test cut |
| `gauge-prototypes/BRIEFING.md` | **Start here to build and test the first cabin gauge** |
| `arc51-number-wheels/` | ARC-51 number wheels: v17 design and check scripts, and the v18 generator |
| `deep-rig-rack/` | Upright bench rack design |
| `sim-frame-1to4/` | 1:4 cockpit frame model |
| `apn153-knob/` | APN-153 backlit knob |
| `base-boards-bench/` | Bench check notes and test firmware for the base boards |
| `can-emu/` | CAN emulator that plays eight idle boards |

- `.part.txt`, `.asm.txt` and `.tab.txt` files are 3D Builds design sources.
- Print files, vendor 3D models, datasheets and generated meshes are left out.
- Order numbers, prices and network addresses are replaced by placeholders such as `<order-no>`.
  `<scratch>` stands for a temporary folder; set it to a real path before running a script.
- The finished gauge boards are in `PCB/Center_Console/Instrument_Panel/`.
