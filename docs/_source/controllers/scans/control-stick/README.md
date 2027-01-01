# Control stick scan

The A-4E-C control stick, measured in the DCS Model Viewer on 2027-01-01. Screenshots plus readings,
for designing the stick geometry and grip.

- [`readings-mm.csv`](readings-mm.csv): positions in mm from the pivot shaft centre (forward, up, right),
  at 1 model unit = 1000 mm × 1.107.
- [`readings-model-units.csv`](readings-model-units.csv): the raw coordinates and which view each came from.

## Key sizes

| What | Value |
|---|---|
| Pivot shaft above the floor | 40.5 mm |
| Top of the grip above the pivot | 631 mm |
| Start of the grip above the pivot | 453 mm |
| Grip width at its widest (without thumb button and head) | about 50 mm |
| Switch head width | about 132 mm |
| Upright tube at half height | about 51 mm wide, 47.5 mm front to back |
| Pitch travel | 7.9° forward, 17.0° aft |
| Roll travel | about 15° each way |

Travel angles are calculated from where the top of the grip moves. Roll is rougher, because its axis
was not measured directly.

## How it moves

- The stick does not go through the floor. Its lower end is a cross shaft just above the floor, and the
  whole stick pitches around that shaft.
- Roll happens higher up, at the joint between the bent lower arm and the upright tube, about
  195 to 220 mm above the pivot. The lower arm stays still in roll.
- Model arguments: `2` is pitch (-1 forward, +1 aft), `3` is roll (-1 pilot's left, +1 pilot's right).

## Limits

- Rough values. The three bend centres were judged by eye.
- The 1.107 scale was checked on the right console only. The stick may be modelled at another scale, so
  check one size against a real grip before making parts.
- Not captured: the size and position of each button on the grip, and the grip's cross-sections.

## Screenshots

| Files | Show |
|---|---|
| `01-*` | Whole stick, neutral |
| `02-*` | Full pitch, from the left |
| `03-*` | Full roll, from the front |
| `04-*` | Grip and switch head |
| `05-*` | Base, pivot and floor |
| `06-*` | Upright tube |

Views are straight-on with no perspective. In front views, the pilot's left is on the right of the image.
