# Panel scans

Measured panels, in mm from the panel's front-left corner: x to the right, y toward the rear. Each panel has
a readings file (CSV) and a dimensioned drawing (SVG) generated from it. All sizes come from the DCS model
and are good to about ±0.3 mm.

How to measure, and what the columns mean:
[model-viewer-measuring.md](../../../../.claude/skills/panel-mapping/references/model-viewer-measuring.md).
Never edit an SVG by hand. Change the CSV and run the script again.

- **Rail panels** are drawn at their build size, 146.05 mm wide and a whole number of Dzus units tall. The
  model is up to 5 mm off that, so every position is moved to stay centred. The first CSV row gives the
  measured size and the move.
- **Fasteners** are drawn where the model has them. Build them at the nominal positions in the note column,
  with M5 screws ([Mechanical Standards](../../../hardware/mechanical-standards.md)).
- **Switches** show the lever size. X and Y are the centre of the switch, which is where the hole goes.
- **Height not settled** means the model does not point to one whole number of units. Check those panels
  against their neighbours before cutting.

## Left console

[Where each panel sits](Left_Console_Layout.svg) · [layout readings](Console_Layout.csv)

| Panel | Size (mm) | Units | Files | Height |
|---|---|---|---|---|
| Wheels and Flaps Indicator | 146.05 × 57.15 | 6 | [Drawing](Wheels_and_Flaps_Indicator.svg) · [Readings](Wheels_and_Flaps_Indicator.csv) | Settled |
| Gunpod | 146.05 × 47.625 | 5 | [Drawing](Gunpod.svg) · [Readings](Gunpod.csv) | Settled |
| Throttle Panel | 146.05 × 200.025 | 21 | [Drawing](Throttle_Panel.svg) · [Readings](Throttle_Panel.csv) | Settled |
| APC JATO Spoiler Flap Plate | 90.2 × 110.8 | – | [Drawing](APC_JATO_Spoiler_Flap_Plate.svg) · [Readings](APC_JATO_Spoiler_Flap_Plate.csv) | As measured |
| Engine Control | 146.05 × 57.15 | 6 | [Drawing](Engine_Control.svg) · [Readings](Engine_Control.csv) | Settled |
| Left Console Square Unit | 146.05 × 66.675 | 7 | [Drawing](Left_Console_Square_Unit.svg) · [Readings](Left_Console_Square_Unit.csv) | Not settled |
| APG-53A Radar Control | 146.05 × 66.675 | 7 | [Drawing](APG-53A_Radar_Control.svg) · [Readings](APG-53A_Radar_Control.csv) | Settled |
| AFCS Autopilot Control | 146.05 × 85.725 | 9 | [Drawing](AFCS_Autopilot_Control.svg) · [Readings](AFCS_Autopilot_Control.csv) | Settled |
| GCBS | 146.05 × 76.2 | 8 | [Drawing](GCBS.svg) · [Readings](GCBS.csv) | Not settled |
| Oxygen Switch | 107.5 × 144.9 | – | [Drawing](Oxygen_Switch.svg) · [Readings](Oxygen_Switch.csv) | As measured |

## Right console

[Where each panel sits](Right_Console_Layout.svg) · [layout readings](Console_Layout.csv)

| Panel | Size (mm) | Units | Files | Height |
|---|---|---|---|---|
| Trim Position Indicator | 146.05 × 47.625 | 5 | [Drawing](Trim_Position_Indicator.svg) · [Readings](Trim_Position_Indicator.csv) | Settled |
| APN-153 Doppler | 146.05 × 57.15 | 6 | [Drawing](APN-153_Doppler.svg) · [Readings](APN-153_Doppler.csv) | Settled |
| ASN-41 Navigation Computer | 146.05 × 133.35 | 14 | [Drawing](ASN-41_Navigation_Computer.svg) · [Readings](ASN-41_Navigation_Computer.csv) | Settled |
| ARC-51A UHF Radio | 146.05 × 123.825 | 13 | [Drawing](ARC-51A_UHF_Radio.svg) · [Readings](ARC-51A_UHF_Radio.csv) | Settled |
| ARN-52 TACAN | 146.05 × 76.2 | 8 | [Drawing](ARN-52_TACAN.svg) · [Readings](ARN-52_TACAN.csv) | Not settled |
| IFF Control | 146.05 × 133.35 | 14 | [Drawing](IFF_Control.svg) · [Readings](IFF_Control.csv) | Settled |
| ECM Test | 146.05 × 66.675 | 7 | [Drawing](ECM_Test.svg) · [Readings](ECM_Test.csv) | Not settled |
| Compass Control | 146.05 × 66.675 | 7 | [Drawing](Compass_Control.svg) · [Readings](Compass_Control.csv) | Settled |
| UHF Auxiliary Receiver | 146.05 × 57.15 | 6 | [Drawing](UHF_Auxiliary_Receiver.svg) · [Readings](UHF_Auxiliary_Receiver.csv) | Settled |
| Interior Lights | 146.05 × 66.675 | 7 | [Drawing](Interior_Lights.svg) · [Readings](Interior_Lights.csv) | Settled |
| Right Console Aft Switch | 146.05 × 47.625 | 5 | [Drawing](Right_Console_Aft_Switch.svg) · [Readings](Right_Console_Aft_Switch.csv) | Not settled |
| AFCS Test | 146.05 × 38.1 | 4 | [Drawing](AFCS_Test.svg) · [Readings](AFCS_Test.csv) | Settled |
| Exterior Lights | 33.8 × 248.7 | – | [Drawing](Exterior_Lights.svg) · [Readings](Exterior_Lights.csv) | As measured |
| Air Conditioning | 45.9 × 168.5 | – | [Drawing](Air_Conditioning.svg) · [Readings](Air_Conditioning.csv) | As measured |
| Stall Warning | 49.1 × 62.8 | – | [Drawing](Stall_Warning.svg) · [Readings](Stall_Warning.csv) | As measured |
| Right Outboard Aft Switch | 58.1 × 149.8 | – | [Drawing](Right_Outboard_Aft_Switch.svg) · [Readings](Right_Outboard_Aft_Switch.csv) | As measured |

The control stick has [its own folder](control-stick/).
