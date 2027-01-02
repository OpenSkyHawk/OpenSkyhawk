# Panel scans

Measured panels, in mm. Each panel has a readings file (CSV) and a dimensioned drawing (SVG) generated from
it. All sizes come from the DCS model and are good to about ±0.3 mm.

On the consoles, positions start at the panel's front-left corner: x to the right, y toward the rear. The
[main panel](#main-panel) uses other zero points, given there.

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

## Main panel

[Where everything sits](Main_Panel_Layout.svg) · [layout readings](Main_Panel_Layout.csv)

The layout also shows the lights and handles. Its zero point is the centreline at the bottom edge of the
panel, with Y up.

### Plates

Measured from the top left corner of each plate, with Y down.

| Plate | Size (mm) | Files | Note |
|---|---|---|---|
| Armament Panel | 288.1 × 134.3 | [Drawing](Armament_Panel.svg) · [Readings](Armament_Panel.csv) | – |
| Misc Switch Panel | 187.3 × 74.6 | [Drawing](Misc_Switch_Panel.svg) · [Readings](Misc_Switch_Panel.csv) | – |
| Gunsight Panel | 97.9 × 83.9 | [Drawing](Gunsight_Panel.svg) · [Readings](Gunsight_Panel.csv) | Plate only, not the gunsight |
| AWRS Panel | 162.8 × 50.7 | [Drawing](AWRS_Panel.svg) · [Readings](AWRS_Panel.csv) | Tilted 45° below the main panel |
| Chaff Panel | 36.7 × 89.4 | [Drawing](Chaff_Panel.svg) · [Readings](Chaff_Panel.csv) | Turned 35° clockwise, 136 mm in front of the main panel |
| ECM Panel | 41.2 × 98.4 | [Drawing](ECM_Panel.svg) · [Readings](ECM_Panel.csv) | Turned 35° clockwise, 144 mm in front of the main panel |

### Gauges

Measured from the centre of the bezel, or of the dial for the stopwatch, with Y up. Drums, flags and bars
that move behind the dial are not drawn. The windows they show through are.

On some round gauges the corner knob or screw sits outside the ring. In the model that corner is part of the
main panel, not of the gauge.

| Gauge | Size (mm) | Bezel | Files |
|---|---|---|---|
| Airspeed | 98.4 × 98.4 | BEZEL-04 | [Drawing](Airspeed.svg) · [Readings](Airspeed.csv) |
| Pressure Altimeter | 94.3 × 94.3 | BEZEL-06 | [Drawing](Pressure_Altimeter.svg) · [Readings](Pressure_Altimeter.csv) |
| Vertical Velocity | 61.1 × 61.1 | BEZEL-02 | [Drawing](Vertical_Velocity.svg) · [Readings](Vertical_Velocity.csv) |
| ADI | 146.3 × 146.3 | One-off | [Drawing](ADI.svg) · [Readings](ADI.csv) |
| Standby Attitude Indicator | 72.7 × 72.7 | BEZEL-08 | [Drawing](Standby_Attitude_Indicator.svg) · [Readings](Standby_Attitude_Indicator.csv) |
| BDHI | 96.9 × 96.9 | BEZEL-07 | [Drawing](BDHI.svg) · [Readings](BDHI.csv) |
| AOA Indicator | 71.9 × 71.9 | BEZEL-03 | [Drawing](AOA_Indicator.svg) · [Readings](AOA_Indicator.csv) |
| Accelerometer | 71.9 × 71.9 | BEZEL-03 | [Drawing](Accelerometer.svg) · [Readings](Accelerometer.csv) |
| APN-141 Radar Altimeter | 98.4 × 98.4 | BEZEL-04 | [Drawing](APN-141_Radar_Altimeter.svg) · [Readings](APN-141_Radar_Altimeter.csv) |
| APG-53A Radar Indicator | 174.5 × 177.4 | One-off | [Drawing](APG-53A_Radar_Indicator.svg) · [Readings](APG-53A_Radar_Indicator.csv) |
| Tachometer | 64.6 × 64.6 | BEZEL-02 | [Drawing](Tachometer.svg) · [Readings](Tachometer.csv) |
| Pressure Ratio | 64.7 × 64.7 | BEZEL-02 | [Drawing](Pressure_Ratio.svg) · [Readings](Pressure_Ratio.csv) |
| Exhaust Temperature | 64.6 × 64.6 | BEZEL-02 | [Drawing](Exhaust_Temperature.svg) · [Readings](Exhaust_Temperature.csv) |
| Fuel Flow | 64.6 × 64.6 | BEZEL-02 | [Drawing](Fuel_Flow.svg) · [Readings](Fuel_Flow.csv) |
| Fuel Quantity | 64.6 × 64.6 | BEZEL-02 | [Drawing](Fuel_Quantity.svg) · [Readings](Fuel_Quantity.csv) |
| Oil Pressure | 35.3 × 35.3 | BEZEL-05 | [Drawing](Oil_Pressure.svg) · [Readings](Oil_Pressure.csv) |
| Liquid Oxygen | 61.1 × 61.1 | BEZEL-02 | [Drawing](Liquid_Oxygen.svg) · [Readings](Liquid_Oxygen.csv) |
| 8-Day Clock | 52.8 × 52.8 | BEZEL-05 | [Drawing](8-Day_Clock.svg) · [Readings](8-Day_Clock.csv) |
| LABS Timer | 74.9 × 74.9 | One-off | [Drawing](LABS_Timer.svg) · [Readings](LABS_Timer.csv) |
| Stopwatch | 129.6 × 63.5 | Shared plate | [Drawing](Stopwatch.svg) · [Readings](Stopwatch.csv) |

The control stick has [its own folder](control-stick/).
