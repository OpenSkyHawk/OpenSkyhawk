# Knob and handle mechanisms

Some controls can't go straight onto a bought switch, encoder or potentiometer. Four printed mechanisms cover
most of them. Use this page to plan how much room a panel needs, and which parts and signals to count.

**Designs only.** Nothing here has been printed or test-fitted, so treat every size as provisional. The models are
3D Builds designs. Their files are not published yet.

## Which controls need one

| Mechanism | Controls | Knob or handle |
|---|---|---|
| [Stacked pair](#stacked-pair) | TACAN channel, Shrike selector with missile volume, two radar indicator pairs | KNOB-28, KNOB-25, KNOB-13 |
| [20-position clicker](#20-position-clicker) | MCL channel | KNOB-27 |
| [Spring-return knob](#spring-return-knob) | AFCS 1-N-2, compass heading set | KNOB-20, KNOB-19 |
| [Pull handle](#pull-handle) | Emergency generator, landing gear and stores release, manual flight control | HANDLE-01 |

## Space behind the panel

In mm, seen from the front, measured from the axis of the knob or handle. Depth is from the panel's back face,
without wires.

| Mechanism | Width × height | Left | Right | Up | Down | Depth | Panel hole |
|---|---|---|---|---|---|---|---|
| Stacked pair | 61.6 × 22 | 20.8 | 40.8 | 11 | 11 | 32.1 | 12.1 |
| 20-position clicker | 45.3 × 29.8 | 24.8 | 20.5 | 14.9 | 14.9 | 21.3 | 13 |
| Spring-return knob | 52.7 × 33.6 | 37.2 | 15.5 | 16.8 | 16.8 | 21.7 | 13 |
| Pull handle | 35 × 33.3 | 17.5 | 17.5 | 18.5 | 14.8 | 75.2 | 19.6 |

- **Clearance:** allow another 2 to 3 mm all round, plus room behind for wires and a screwdriver.
- **Turning:** a mechanism can be turned around its axis if its long side hits something.
- **Accuracy:** sizes are measured from the models. The encoder and potentiometer in them are drawn from
  datasheets and typical sizes, so depths may change by a few mm.

## Parts and signals

Quantities are for one mechanism. Every one also needs ground, and potentiometers need a supply.

| Mechanism | Electrical parts | Signals |
|---|---|---|
| Stacked pair, encoders | 2 × EC11 encoder | 5 digital: A and B for each, and one push switch on the inner knob |
| Stacked pair, potentiometers | 2 × WH148 | 2 analog |
| 20-position clicker | 1 × WH148 | 1 analog |
| Spring-return knob | 2 × 6 × 6 × 5 mm tact switch | 2 digital |
| Pull handle | 1 × 6 × 6 × 5 mm tact switch | 1 digital |

## Stacked pair

Two knobs on one spot, each turning its own part. The inner knob sits directly on one encoder. The outer one turns
a second encoder beside it, 20 mm away, through gears. It replaces a dual-shaft encoder, which costs much more.

- **Radar indicator:** these knobs have marks, so they need potentiometers to stay true to them. Two WH148 fit the
  same bracket, but that was only checked with a stand-in model.
- **TACAN and Shrike:** these have fixed positions, and an encoder doesn't know its position at power-up. How the
  knob stays true to its marks is open.
- **ECM pair:** does not fit. The panel is narrow and its outer knob is only 2.6 mm tall.
- **ASN-41 destination pairs:** the outer slew knob has to spring back to center. That version is not designed.
- **Outer knobs:** KNOB-09D and KNOB-13C still need an opening for the inner shaft.

## 20-position clicker

A notched wheel and a printed spring give a potentiometer 20 clicks. Stops just past each end protect it.

- **Steps are 13.85° apart,** to stay clear of the potentiometer's ends. The sim spans 300° in all, so the numbers on
  the skirt of KNOB-27 need new spacing.
- **Before printing:** measure the real potentiometer's rotation and turning force.

## Spring-return knob

Turns left or right, presses a switch at each end and springs back to center. The AFCS version turns 30° each way
and the compass version 45°. Both take the same space.

- **Center may be slightly off:** in simulation it stopped 1 to 2° short when friction was high.

## Pull handle

The handle clicks in and out, and the switch is pressed only when it is out. It travels 17 mm.

- **In front of the panel:** the grip stands 66 mm off the panel, and pulling adds another 17 mm.
- **Wide grips:** the 97 mm grips (stores release and manual flight control) are weaker than the 74 mm ones if pulled
  by one tip. They need to be thicker.
- **Emergency speedbrake knob (HANDLE-02):** needs a longer version, for 33 mm of travel. It is not designed. Allow
  about 108 mm of depth, which is a rough figure.

## Controls that need no mechanism

- **Push-to-set knobs:** the seven ASN-41 set knobs, radar altimeter and airspeed index each use one EC11 with its
  push switch: 3 digital signals. Two of the ASN-41 knobs are also the inner knob of a destination pair.
- **Standby attitude, PULL TO CAGE:** starts the same way, as a push. A real pull could come later.
- **AFCS heading, PULL TO SET:** a plain encoder. The marking is only a label.

## Still open

- **Fastening to a real panel.** All four were modeled on one solid 7.94 mm panel. The planned
  [front panel stack](../../../.claude/skills/cad/references/building-blocks.md#front-panel-stack) is as thick, but
  in three layers. Its 3.2 mm backplate is too thin for the insert holes, so don't plan screw positions yet.
- **Fit on each panel.** Check the space above against the neighboring controls.
- **Not designed:** ECM pair, ASN-41 destination pairs, speedbrake knob and lift-to-unlock toggles.
