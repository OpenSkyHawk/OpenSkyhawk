# Measuring a panel in the DCS Model Viewer

How to read panel coordinates from the Model Viewer and turn them into panel sizes. Written for
an agent using computer control; a person can follow the same steps by hand.

**Windows only.** It needs a PC with DCS, the A-4E-C mod and the Model Viewer.

**Never save, export or convert a model.** Stay out of the *Edm Tools* menu and don't press
Ctrl+Shift+S, Ctrl+Shift+W, Ctrl+Shift+Backspace or Ctrl+Alt+C. If the window can't be
controlled, stop and tell the user.

## Set up

1. Ask the user to open `DCSWorld\bin\ModelViewer2.exe` with
   `mods/aircraft/a-4e-c/cockpit/shapes/cockpit_a-4e.edm` and the Object Mover plugin.
2. In the Camera menu: **Ortho on**, **Rotate model off**.
3. Use **Shift+F11** (Diffuse light). It shows panel edges and studs best. F1 is the default shading.

Model axes: **X** forward, **Y** up, **Z** to the pilot's right.

## Pick a view and a cut

Zooming in, or moving the model toward the camera, cuts away whatever is in front. That is how to
get past the canopy, seat and side walls.

1. Choose the view in the Camera menu **first**.
2. Then retype **all three** Object Mover fields and check the picture changed. After a view change,
   a field that wasn't retyped still shows its value but isn't applied.
3. Move the mouse before trusting a reading. The readout is stale until it moves.

The centre of the view is model point (−moverX, 10000 − moverY, −moverZ). With D = *Camera distance*
in the status bar (it changes with zoom), the cut is at:

| View | Cut plane | On screen |
|---|---|---|
| Top | Y = D − (moverY − 10000) | up = forward, right = +Z |
| Back | X = −D − moverX | right = +Z |
| Front | X = D − moverX | left = +Z |
| Left | Z = −D − moverZ | left = forward |
| Right | Z = D − moverZ | right = forward |

Side-console panels face up and aft, so use **Top** and **Back**. They can't be seen from Front.

## Take the readings

The red numbers beside the pointer are model X, Y, Z. **The axis you are looking along is only the
cut plane, not the surface.** Take the other two from this view, and the third from another view.
They only appear in the fixed views (Top, Back and so on), not with the Default camera.

The digits are too small to read from a screenshot. Use
[`../scripts/modelviewer-readout.ps1`](../scripts/modelviewer-readout.ps1), which saves an enlarged
picture of each reading beside what the pointer was on:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .claude/skills/panel-mapping/scripts/modelviewer-readout.ps1 -Out "$env:TEMP\panel.png" -Seconds 30
```

Start it in the background and wait about 4 seconds. Then move the pointer to each point and rest
2 seconds. The viewer must be the front window, or nothing is captured; click its title bar first. Check in the picture that the pointer was on the
edge or stud you meant.

For a side-console panel, read:

- **Top view:** left and right edges at the same height, front and rear edges, and every stud centre.
- **Back view:** Y of the console surface at two X positions, for the slope. Also compare Y at the left
  and right of the panel. If they match, it doesn't tilt sideways and the width needs no correction.

**Fastener recess.** Also record how the faceplate is cut around each fastener, using the Plate
Stack names: *Clearance*, *Recess*, *Slot* or *Slot (open ends)*. Top view shows where the raised
faceplate's side, front and rear edges stop. For the depth, use Left view with the cut through a
fastener column and **F4** (normals), which colours the recess wall by direction.

## Work out the size

`real-world mm = √(ΔX² + ΔY² + ΔZ²) × 1.107 × 1000`

The side console slopes fore and aft (10.0° where measured on the right console), so Top view
shortens fore-aft distances. Use the slope from the Back view:
`true distance = ΔX / cos(slope)`.

For a **Dzus rail panel**, the model only tells you how many units (N) tall it is. Take the final
sizes from [Mechanical Standards](../../../../docs/hardware/mechanical-standards.md):

1. **Count from the studs.** `N = outer stud span / 9.525 + 3`, with the span in scaled mm. Studs have
   fitted the grid better than panel edges.
2. Check N against the measured height. Report a difference over 2 mm, but don't bend the scale to fit.
3. If the two disagree, or N falls halfway, add up the whole console. Panels sit edge to edge, so the front
   edge of each one should be near a whole number of units from the front of the console. TACAN looked like 8
   units by its studs, but 8 pushed every panel behind it about 10 mm too far back. 7 fits.
4. Use 146.05 mm width, N × 9.525 mm height and the standard stud positions.

Panels not on the rail have no standard to snap to, so use the scaled size and mark it as measured.

## Where 1.107 comes from

Fitted on 2027-01-01 so the COMP panel width lands on the 146.05 mm Dzus width. Don't round it back
to 1.10. Right console, in mm:

| Measurement | Standard | At 1.107 |
|---|---|---|
| COMP width | 146.05 | 146.0 |
| ECM width | 146.05 | 146.4 |
| COMP studs, left to right | 136.525 | 135.6 |
| COMP studs, fore and aft (4 units) | 38.1 | 38.2 |
| Aux UHF studs, fore and aft (3 units) | 28.575 | 28.9 |
| Aux UHF height (N = 6) | 57.15 | 56.8 |
| COMP height (N = 7) | 66.675 | **64.1** |

COMP's studs give N = 7, but the mod draws the panel about 2.6 mm short. That is why studs come first.

**Not checked yet:** the left console, the centre console and the control stick, which may be modelled
at a different scale. When you measure one against a known real size, add it here.

## Save the scan

Commit the readings and the drawing only. Keep the Model Viewer screenshots out of GitHub, including PRs
and tickets, and ask the maintainer where to save them.

Put the readings in `docs/_source/controllers/scans/<Panel>.csv`, one row per feature, in mm from the
panel's front-left corner. Copy the columns from
[`APN-153_Doppler.csv`](../../../../docs/_source/controllers/scans/APN-153_Doppler.csv). Then generate
the dimensioned drawing, and never edit the SVG by hand:

```powershell
python .claude/skills/panel-mapping/scripts/panel_drawing.py docs/_source/controllers/scans/<Panel>.csv
```

Optional columns, when a panel needs them: `outline` and `callout` on the panel row (a plate that is not a
rectangle, and a warning under the title), and `base_mm` on parts that share a centre, which adds a side view.
The header of the script explains each one.

**Main panel.** Set `origin` on the panel row: `top-left` for a plate (y down), `centre` for a gauge (y up,
from the bezel centre). Give needles the shape `needle`, with the length from pivot to tip as the width. Draw
the window in the dial, not the drum behind it.

The [scan index](../../../../docs/_source/controllers/scans/README.md) lists every measured panel. Where the
panels sit on each console is in `Console_Layout.csv`; after changing it, run
`python .claude/skills/panel-mapping/scripts/console_layout.py docs/_source/controllers/scans/Console_Layout.csv`.
The main panel has `Main_Panel_Layout.csv` and `main_panel_layout.py`, used the same way.

Anything raised above a sloped panel looks shifted toward the rear in Top view, by height × sin(slope).
Correct for it, or take the centre from a side view.

**Shared parts.** Look up each knob, bezel, button and light in the
[component catalog](../../../../docs/_source/components/README.md) and put its ID in the `component`
column. If the type has no entry yet, measure it in detail and add one.

## Label text from the mod's textures

The mod's texture sheets hold the printed labels flat and sharp, so read the wording, line art and label
positions there instead of from the viewer. They are in the mod folder, in `Cockpit/Textures/`:

| Zip | Sheet | Has |
|---|---|---|
| `a4e_cockpit_boards.zip` | `a4e_cockpit_inst_boards.dds` | Labels for the side consoles, armament panel and small panels |
| `a4e_cockpit_instruments.zip` | `a4e_cockpit_inst_1.dds` to `_6.dds` | Instruments (not checked yet) |

Extract to a folder outside the repo, and never change the mod's files. The textures are the mod authors'
work, so keep them out of GitHub like the screenshots. Commit only text and measurements. Python with
Pillow opens the DDS files directly.

1. **Crop the panel** and raise the contrast. Parts of some panels are stored rotated or in another spot.
2. **Use the scale** of 3.67 to 3.70 px per mm, at the 1.107 viewer scale. It was read from the model's own
   texture mapping and holds for the consoles, armament, AWRS, misc switch and gunsight panels. The chaff
   panel is stretched (3.8 to 4.1), so use it for the wording only. The ECM tray was not checked.
3. **Overlay the scan** and compare the controls with their marks. The artwork can sit about 1 mm off the
   modelled control, as on the APN-153 selector. In CAD, centre marks on the control, not on the artwork.
4. **Save the labels** in `docs/_source/controllers/scans/<Panel>_labels.csv`, in mm from the same corner as
   the scan. Example:
   [`APN-153_Doppler_labels.csv`](../../../../docs/_source/controllers/scans/APN-153_Doppler_labels.csv).

One pixel is about 0.27 mm, so sizes are good to about ±0.3 mm. Measured letter heights for every panel are
in [`lettering.md`](../../../../docs/_source/components/lettering.md).

Set the labels in MS33558, as in *Panel lettering* in
[Mechanical Standards](../../../../docs/hardware/mechanical-standards.md). The texture gives the wording,
position and size, not the font.

## Knobs and switches from the model file

Don't measure clickable controls by hand. [`edm_controls.py`](../scripts/edm_controls.py) reads the cockpit
model and lists each one with its movement, travel, size, position and a shape group:

```
python .claude/skills/panel-mapping/scripts/edm_controls.py "<...>/Mods/aircraft/A-4E-C/Cockpit" > raw.csv
```

It only reads the mod files. The results are in the
[component catalog](../../../../docs/_source/components/README.md). Limits:

- It covers only what the sim lets you click. IFF, GCBS and the UHF auxiliary receiver need the viewer.
- It shows how the **sim** moves a part. Pull-to-unlock toggles just tilt, and the knob marked PULL TO SET
  only turns.
- Painted marks and fake relief are in the textures, not the shape.

## Finish

Put the viewer back: Object Mover 0 / 10000 / 0, F1 shading, Default camera. Then release screen
control and record the sizes as the skill's **Record** step says.
