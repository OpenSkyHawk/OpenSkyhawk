# #291 panel controls — STEP file hunt list

From InvenTree 2026-10-24 + the dimensions established in `CONTROLS.md`. Dimensions are what to
**validate a downloaded STEP against** — if a model disagrees with these, it is the wrong variant.

## Already in the repo — do not hunt

| Part | File |
|---|---|
| X27.589 / X27.168 stepper | `PCB/Libraries/OS_3DModels/x27168.step` — both footprints share it (`kicad.md:36-37`) |

Also present, non-switch: `RP2040-ZERO`, `0039310088.stp`, `0469990139.stp` (Molex), `FUSE-TH_4P`.

**That is the whole of it — five files.** The KiCad libraries carry **no toggle, rotary, pot,
encoder or pushbutton** symbol, footprint or 3D model, so every row below needs an outside
source. Checked 2026-10-24.

`Toggle12.FCStd` was **never a file in this repo** — the only `.FCStd` ever committed is
`CAD/.../APN-153_Doppler.FCStd`, which lives on branch `cad/apn153-doppler-b3`, not on `main`.
Nothing to recover; the name only ever appeared in the cutout-library how-to pages.

## Found models

Links as they turn up. **Check each against the "Validate against" column before trusting it** —
these are community uploads, not vendor data.

| Part | Link | Verified? | Watch |
|---|---|---|---|
| **EC11** | **already on disk:** `~/Downloads/ec11-rotary-encoder-with-switch-1.snapshot.6/EC11_Rotary_Encoder_Switched.step` | not yet | It is the **switched** (push) variant; the rig does not use the push, but the envelope should match. Confirm 11 mm body, **M7×0.75**, shaft ⌀6.0 — and that its bushing length matches your part. Covers rows 5–7. |
| **SR26** | [grabcad: 20mm 12-position RS26](https://grabcad.com/library/20mm-12-position-rs26-rotary-switch-1) | not yet | Titled **RS26**, not SR26 — likely the same part under a variant name. "20 mm" is probably the **shaft** (your code is `SR26-1-1-12-20V`). Confirm body **⌀26.3**, **M10×0.75** bushing **8** long, key pin ⌀3.1 @ **9.5**. |
| **R16-503** | [grabcad: R16-503 16mm red](https://grabcad.com/library/r16-503-16mm-red-1/files) | not yet | Confirm bezel **⌀18.0**, cap ⌀12.8, body **18.0** below the bezel, and the **terminal span** — that last one is the clearance driver and uploaders often omit or guess it. |
| **SR16** | [grabcad: SR16 16mm 7-state](https://grabcad.com/library/sr16-16mm_7-state_rotary_switch-1) | not yet | **⚠ Titled 7-state; yours is 8** (`SR16-1-1-8-20V`). Body and bushing envelope are probably identical across position counts, so it is fine for **clearance**; do **not** take detent angles or the stop-loop geometry from it. Confirm body **⌀16**, **M9×0.75** bushing **4.6** long, shaft ⌀6.0. |

## The list

**⚠ = beefy back.** Depths are behind the mounting face, excluding terminals unless noted.

| IPN · stock | Search as | Behind panel | Validate against |
|---|---|---|---|
| `SW-PUSH-R16503-*` · 6 red / 6 yel / 1 ea blu·grn·wht | **R16-503** (also R16-503BD) | **⚠ ~24 mm + terminals** | bezel Ø18.0 · cap Ø12.8 · body 18.0 below bezel · panel hole **Ø15.8** (verified) |
| `SW-ROTARY-12POS` · 4 | **SR26 band switch** / Alpha SR2611F | **⚠ 18.3 mm** | body **Ø26.3**, corners Ø27.8 · **M10×0.75** bushing 8 long · key pin Ø3.1 @ 9.5 · 12 pos @ 30° |
| `SW-ROTARY-8POS` · 4 | **SR16 band switch** | 26.2 overall | body **Ø16 ±0.1** · **M9×0.75** bushing **4.6** long · shaft Ø6.0 · 8 pos @ 45° |
| `SW-TOGGLE-3POS-ONONON-12MM` · 50 | Wintai 12 mm ON-ON 3-pin **screw terminal** 15 A | **⚠ screw-terminal body** | 12 mm bushing class; no drawing yet |
| `SW-TOGGLE-MOM-KN3C223` · 25 | **KN3C-223** 6-pin momentary, screw terminal 15 A | **⚠ screw-terminal body** | no drawing yet |
| `SW-TOGGLE-3POS-ONOFFON-MINI` · 25 | Wintai mini ON-OFF-ON metal, screw terminal 15 A | **⚠** | no drawing yet |
| `SW-TOGGLE-2POS-ONON-MTS102` · 50 | **MTS-102** 12 mm big-head | modest | 12 mm bushing class; no drawing yet |
| `SW-TOGGLE-3POS-ONOFFON-M12` · 50 | Wintai **M12** ON-OFF-ON shaking-head | modest | no drawing yet |
| `POT-B10K-WH148` · 11 | **WH148** B10K | 9.3 mm | body **Ø16.90** · **M7×0.75** bushing 6.5 long · key 1.2 × 2.6 · shaft Ø6 |
| `POT-B10K-RK097` · 10 | **Alps RK097** (e.g. RK0971110D88) | ~9.5 mm | body 11.35 × 9.5 · M7×0.75 · shaft Ø6 — Alps publishes 3D data |
| `ENC-EC11` · 5 | **EC11** / EC11EBB24 | not measured | 11 mm body · **M7×0.75** · shaft Ø6 — confirm your exact suffix |
| `ENC-EC16` · 5 | **EC16** | not measured | 16 mm body |
| `SW-PUSH-16MM-2PIN` · 5 | 16 mm 2-pin momentary (non-illuminated) | likely ⚠ like R16-503 | not on the rig; same 16 mm family |
| `SW-TACT-6MM` · 16 | HOOYA **TC-00104-050E** (LCSC C2939600) | tiny | PCB part, has an LCSC datasheet already |
| 5 mm LED holder | metal bezel LED holder | **⚠ ~18 mm** | Ø10–11 body · panel hole 7.7–8.2 by vendor — **not in InvenTree** |

## Toggle families — probably two, not one

You asked whether KN3C covers all the toggles. **Probably not — the five Wintai lines look like
two different families**, and that changes how many STEPs you need.

| Order line | IPN | Likely family | Why |
|---|---|---|---|
| 12 mm ON-ON 3-pin, **screw terminal 15 A 250 VAC** | `SW-TOGGLE-3POS-ONONON-12MM` | **KN3** | screw terminals + 15 A rating + bakelite body |
| 3-pin metal brown ON-OFF-ON, **screw terminal 15 A** | `SW-TOGGLE-3POS-ONOFFON-MINI` | **KN3** | same signature |
| **KN3C-223** 6-pin momentary, **screw terminal 15 A** | `SW-TOGGLE-MOM-KN3C223` | **KN3** — named outright | the only one the vendor actually labels |
| **M12** 3-pin ON-OFF-ON shaking-head | `SW-TOGGLE-3POS-ONOFFON-M12` | **MTS / mini** | no screw terminals quoted |
| 12 mm 3-pin ON-ON big head **MTS-102** | `SW-TOGGLE-2POS-ONON-MTS102` | **MTS** — named outright | MTS-102 is its own well-known series |

In the KN3 series the letter is the pole/throw variant — KN3B tends to be the 3-pin SPDT and
KN3C the 6-pin DPDT — so `KN3C-223` being 6-pin fits. If that holds, **one KN3 body STEP covers
all three screw-terminal toggles** for envelope purposes, differing only in terminal count.
That collapses three hunts into one.

**This is inference from the vendor's own descriptions, not from the parts.** Two seconds each
with the switches in hand settles it:

| Test | KN3 | MTS |
|---|---|---|
| Terminals | **screw** | solder lugs |
| Body | bakelite, bulky | metal, slim |
| Rating on the body | 15 A 250 VAC | typically 3–6 A |

Sort them into two piles on those three checks, then hunt one STEP per pile rather than five.
The KN3s are also the ⚠ beefy ones, so they are the pile that actually matters for clearance.

## Where the hunt is likely to fail

The **two band switches** (SR16, SR26) and the **Wintai toggles** are generic Chinese parts with
no manufacturer STEP. For those you probably already have the faster route: you hold
**dimensioned vendor drawings** for SR16A and SR26, so modelling the envelope from those beats
searching. The toggles have no drawing yet — they need measuring first either way.

The **Alps parts** (RK097, EC11) are the opposite case: Alps publishes real 3D data, so those
should be findable by exact ordering code.

## Can these go in the repo?

**The downloaded GrabCAD three: no, keep them local.** Not a licence you have.

- GrabCAD's terms let you **download and use** library models; they do not grant
  **redistribution**. Most uploaders attach no licence of their own, so there is nothing to
  fall back on.
- This repo licenses CAD under **CC BY-NC-SA 4.0** (root `LICENSE`). Committing someone else's
  model here would relicense their work under terms they never agreed to — the problem is the
  same whether the repo is public or not.

*(Not legal advice — but "no explicit grant" is the normal state for GrabCAD uploads, and that
is enough to leave them out.)*

**The X27 precedent does not apply — and not mainly for licence reasons.**
`PCB/Libraries/OS_3DModels/` is a **KiCad** library: the models in it exist to back **footprints**.
`x27168.step` is there because the X27 **mounts on the PCB** (shaft-through-PCB, per
`mechanical-standards.md:21`), so it has a footprint that needs a 3D body. Same for the
RP2040-Zero and the two Molex connectors.

The faceplate controls are the opposite case. They are **panel-mounted and reach the board
through connectors** — the APN-153 rotary is explicitly "panel-mounted … wired to PCB via J2
(not PCB-soldered)" (`APN-153_Doppler.md:23`). **No footprint, so no reason to be in a KiCad
3D-model folder**, whatever their licence said.

Which leaves them without an established home in this repo at all: the CAD side has the cutout
library, and that holds **sketches**, not vendor solids. There is no convention for panel-part
solids yet, and inventing one to house un-redistributable files is the wrong way round.

**What to do instead**, in order of preference:

1. **Reference only.** The Found-models table above records the links and what to check them
   against. That is the durable part; the files are a local convenience.
2. **Draw your own envelope** from the dimensions in `CONTROLS.md`. Your work, committable,
   far lighter than a 4 MB community model, and sufficient for the clearance question these
   are wanted for.

### Where to keep the downloaded models

**STEP files are not gitignored, and that is deliberate** — they are inputs as often as
outputs, and `PCB/Libraries/OS_3DModels/` is committed on purpose. A blanket rule would hide
legitimate additions, so exclusion is case by case.

The three GrabCAD downloads sit in `work/291/step/`, which `.gitignore:95` already covers via
`work/`. Nothing further needed — they are out of the repo's way and they persist between
sessions, unlike a session scratchpad.

*(`CLAUDE.md:9` still says "STL/STEP exports are gitignored". Stale for STEP; worth a word when
the release/export convention settles.)*

## Source notes

**McMaster-Carr** publishes excellent STEPs, free and without a login — but its catalogue is
industrial MRO, and **none of these controls are in it**. Its toggle switches are industrial
brands with different bodies and bushings; a McMaster toggle STEP would give a confidently
wrong envelope, which is the one failure mode that actually bites here. Same for the rotaries,
pots, encoders and the R16-503.

Where McMaster *is* the right call on this project: the **M5 socket-cap fasteners** (⌀8.5 head
/ ⌀5.6 clearance, per #334), standoffs for the module boards behind the plates, and plate
stock. For those its models are better than anything else available.

For the controls, the realistic sources are:

| Source | Good for |
|---|---|
| **GrabCAD** | the generic Chinese parts — where the SR16/SR26/R16-503 links came from |
| **Alps Alpine** | RK097 and EC11, by exact ordering code — real vendor 3D data |
| **Your own drawings** | SR16A and SR26, where you already hold dimensioned views |
| **Measuring** | the Wintai toggles, which have no drawing and no likely model |

Whatever the source, run the "Validate against" column. A model from the right *family* but the
wrong *variant* is the trap — the SR16 7-state link above is already an example.

## For clearance work, envelope beats detail

Everything with a ⚠ is there because the body eats depth behind the plate, and #291's frame
leaves only so much (the stack sits 10 mm in from every outer edge, and the top and bottom
10 mm bands sit behind frame bars). For that check a simple extruded envelope is as good as a
detailed model — and faster to make from the drawings you have than to find.

The **R16-503 is the worst case**: ~24 mm deep *and* wider across the terminals than its own
Ø15.8 hole, so measure across the terminals before trusting any model's bounding box.
