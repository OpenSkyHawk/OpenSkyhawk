# Mechanical Standards

The mechanical conventions for panels and mounts. Some of this is settled (screws, gauge sizes);
panel-level dimensions are still being worked out and are marked TBD — don't invent them.

## Screws

| Screw | Use | Clearance |
|-------|-----|-----------|
| M2 | PCB mounts, small standoffs | — |
| M3 | Instrument bezels, gauge mounts, placards, light rings, small brackets | Ø3.4 mm |
| M4 | ADI bezel (the largest gauge) | Ø4.3–4.5 mm |
| M5 | Panel mounting (the default, see [Dzus rail mounting](#dzus-rail-mounting-mil-f-25173a)), panel-to-subpanel, corner mounts | Ø5.6 mm for panel mounts, Ø5.3–5.5 mm otherwise |

## Gauges

| Gauge | Size | Drive |
|-------|------|-------|
| LOX gauge | 2-5/8″ (~67 mm) | — |
| Radar altimeter | 3-1/8″ (~100 mm with bezel) | — |
| Cabin pressure | — | X27.589 Switec stepper, shaft-through-PCB mount |

## Switches & controls

- Toggle switches: **12 mm** standard; **~6 mm** on the ECM modules.

## Panel dimensions, cutouts, bezels, light rings

### Panel layers

Every panel is a stack of three acrylic layers, front to back:

| Layer | Material | Job |
|---|---|---|
| **Faceplate** | 1⁄16″ (1.59 mm) black two-ply engraving acrylic | Carries the lettering |
| **Diffuser** | 1⁄8″ (3.18 mm) white acrylic | Spreads the backlight and carries the load |
| **Backplate** | 1⁄8″ (3.18 mm) black acrylic | Blocks stray light and spaces the parts behind |

The stack is **7.94 mm (5⁄16″)** thick. Each layer gets its own hole for the same control. Screw heads and control
bushings clamp on the diffuser, through a larger opening in the faceplate.

### Dzus rail mounting — MIL-F-25173A

Left/right console panels mount on standard **Dzus rails** (MIL-F-25173A — see
[`docs/References/`](../References/index.md)). The width and mounting pattern are now settled:

| Dimension | Value |
|-----------|-------|
| **Panel width** — global default for L/R console panels | **146.05 mm** (5¾″) |
| **Mounting-stud centers**, left ↔ right | **136.525 mm** (5⅜″) — 4.7625 mm (3⁄16″) inboard of each edge |
| **Vertical fastener pitch** (rail receptacle grid) | **9.525 mm** (3⁄8″); ≥ 2 studs/side |
| **Panel height** | N × 9.525 mm ("Dzus units"), per panel |
| **Stud rows**, from the panel's own top edge | outermost at **1.5 × pitch**; every row at a **half-integer** multiple |
| **Panel thickness** | 7.94 mm (5⁄16″), in [three acrylic layers](#panel-layers) |

Work from the exact inch fractions, not the rounded millimetres: the inset is exactly half a
pitch, so the stud span is `panel width − pitch` = 146.05 − 9.525 = **136.525 mm**. Rounding the
inset to 4.76 does not close against a 146.05 panel.

### Where the stud rows go

The outermost stud sits **1.5 pitch units** from each end of the panel (`e = 1.5`) — the
convention these panels are built to, verified against the A-4's Doppler panel, which has an
independent height. So a panel of N units carries its outer studs `(N − 3) × 9.525 mm` apart.

Because `e` is a half-integer and panel heights are whole units, **every stud in a stack lands at
`(k + 0.5) × 9.525 mm` from the top of the stack**. Any additional row must therefore also be at a
half-integer position (2.5, 4.5, 6.5 …); a row at a whole unit misses the rail by half a pitch.
Across a joint the spacing is always `(N − 1.5) → (N + 1.5)` = **3 pitch = 28.575 mm**, whatever
the two panels' heights, and panels butt with no gap.

Worked example — a 6-unit panel (57.15 mm): rows at 1.5 and 4.5, i.e. **14.2875** and
**42.8625 mm** from the top edge, both rails at x = **4.7625** and **141.2875 mm**. That is the
`136.525 × 28.575 mm` pattern the APN-153 panel uses.

**Fastener** — quarter-turn stud + receptacle strip:

- **Stud:** head Ø **.375″ (9.53 mm)** · body Ø **.257″ (6.53 mm)** · panel hole **~.26″ (6.6 mm)** ·
  .050″ screwdriver slot · 1⁄16″-panel grip · quarter-turn lock (85–135°). Detail design per
  MIL-F-25173A Fig 2 — **no single mandated stud P/N**; use any conforming quarter-turn stud
  (Dzus / Southco / Skybolt), chosen by head style + grip.
- **Receptacle strip (the rail):** Dzus **`PR 3½-L`** (or equal), cut to length · .051″ music-wire
  spring · aluminum · cadmium plated.

**Panel-mount fastener (the default)**: the stud above is the authentic part, made for a 1⁄16″ panel. Our panels
are thicker, so a stud would need a longer grip. Our panels default to
an **M5 socket cap screw** (ISO 4762, or the DIN 7984 low-head version) with a Ø8.5 mm head, in a
**Ø5.6 mm** clearance hole, at the same grid positions. The head has to fit the grid: it must stay
inside the side edge, where the column sits 4.7625 mm in, and clear its neighbour on rows one pitch
(9.525 mm) apart, as on the UHF panel and every 4-unit panel. An M5 head sits 0.51 mm inside the
edge with about 1 mm to its neighbour. Every M6 head is 10 mm or more, so it overhangs the edge and
collides. Where a printed part takes the thread, an M5 cuts its own in a Ø4.7 mm hole (found on test
prints, so tune it to your printer).

**Exceptions** (non-standard width — measured individually): throttle quadrant, lighting panel, and
any panel not on the standard Dzus rail.

### Per-panel cutouts / bezels / light rings

!!! note "TBD — driven by the CAD models"
    Switch/gauge cutout templates, bezel profiles, and light-ring geometry come from the
    Fusion/FreeCAD panel models, which are early-stage. These are documented per panel as they
    are modelled. CAD tooling is still under evaluation — see [CAD Workflow](cad-workflow.md).

## Panel lettering

Panel labels use the **MS33558** letter style, the US military standard for numerals and letters on
aircraft instrument dials. Use it for everything printed or engraved on a panel face, in capitals.
The font file in use is *MS33558* by Flanker, version 1.100. It isn't in this repository: it is marked
"All rights reserved", so get your own copy and check its terms.

- **Letter spacing:** add 10% of the letter height between letters (0.36 mm at 3.57 mm). With the font's
  own spacing, words come out narrower than on the A-4E mod's panels.
- **Font size:** capitals are 70% of the font size, so 3.57 mm letters need a 5.1 mm font size. Measure a
  flat letter such as `H` to confirm.

Letter heights, chosen to match the mod and rounded to the nearest 1⁄64″:

| Use | Letter height |
|---|---|
| Control and position labels (`STBY`, `OFF`), the default | **3.57 mm** (9⁄64″) |
| Headings inside a panel (`MASTER`, `PRESENT POSITION`) | **4.37 mm** (11⁄64″) |
| Panel name down the side (`NAV`, `ECM`) | **4.76 mm** (3⁄16″) |
| Labels where space is tight | **2.78 mm** (7⁄64″) |

!!! note "Not engraved yet"
    These come from measuring 344 labels on 20 areas of the A-4E mod's panels, to about ±0.3 mm.
    A test file imports into LightBurn at the right size, but nothing has been engraved, so check that
    the 2.78 mm size reads well with the backlight on.

## Board-level placement

Mechanical placement on the PCB itself — LEDs on the front face, everything else on the back,
through-hole connectors accessible from the panel side — is part of the
[PCB Design Rules](pcb-design-rules.md).
