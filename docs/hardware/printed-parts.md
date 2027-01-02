---
status: new
---

# Printed Parts Library

The cockpit's 3D-printed parts, each with its rig part number. It starts with the knobs. Brackets, handles and
other parts will join them.

!!! warning "Not printed yet"
    These pictures are of the 3D models. No knob has been printed or tried on a real shaft, so sizes and holes may
    still change. The files will be published once the fit is proven.

## Part numbers

Every shape has one number, such as `OSH-KNOB-16C`:

- **KNOB-16** is a family of knobs that look alike.
- **C** is the shape within that family. A family with a single shape has no letter.

The hole and the lettering are options, not separate parts. A knob has the same number whether it fits a splined
or a D shaft, and whether it is lettered or plain.

## Shaft types

Knobs that go on a 6 mm shaft come in two versions. Look at the end of the shaft on your switch, encoder or
potentiometer, and use the version that matches. The outside of the knob is the same.

<div class="os-part-pictures os-shafts" markdown>

<figure markdown>
![Underside of a knob with a round hole](../assets/images/parts/osh-knob-24-splined.webp){ width=360 height=360 }
<figcaption><strong>Splined:</strong> round 6.0 mm hole, for a round shaft with fine grooves</figcaption>
</figure>

<figure markdown>
![Underside of a knob with a D-shaped hole](../assets/images/parts/osh-knob-24-d.webp){ width=360 height=360 }
<figcaption><strong>D:</strong> 6 mm hole with a flat, 4.5 mm across, for a shaft with one flat side</figcaption>
</figure>

</div>

A splined shaft can go in at any angle, so you can line up the pointer as you press the knob on. A D shaft fits
only one way.

### Where the files will be

Both versions will be published under the same part number:

| Files | Where | What you get |
|---|---|---|
| CAD source | `CAD/Shared/Knobs/` in the repository | One file per part number, with both holes |
| Print files | `STL/Knobs/` in the download on [GitHub Releases](https://github.com/OpenSkyHawk/OpenSkyhawk/releases) | One file per hole: `OSH-KNOB-16F-splined.stl` and `OSH-KNOB-16F-D.stl` |

Knobs in one color are **STL** files. Knobs with white markings are **3MF** files, such as
`OSH-KNOB-16C-splined.3mf`, because an STL can't hold colors. The 3MF has the knob and its markings as two parts
that are already lined up: the knob uses filament 1 and the markings use filament 2. Choose your two filaments in
the slicer, and don't move the parts separately.

Knobs with lettering add the word, such as `OSH-KNOB-13A-BRIL-splined.3mf`. None of these files are published yet.

## Find a knob by panel

=== "Left"

    | Panel | Parts |
    |---|---|
    | AN/APG-53A Radar Control Panel | [OSH-KNOB-01B](#osh-knob-01b) ×2, [OSH-KNOB-14A](#osh-knob-14a) |
    | Auto Pilot Control Panel (AFCS) | [OSH-KNOB-21](#osh-knob-21), [OSH-KNOB-24](#osh-knob-24) |
    | Trim Position Indicator panel | [OSH-KNOB-23](#osh-knob-23) |

=== "Center"

    | Panel | Parts |
    |---|---|
    | 8-day clock | [OSH-KNOB-16F](#osh-knob-16f) |
    | APC / AOA Indicator | [OSH-WHEEL-01](#osh-wheel-01) |
    | AN/APG-53A Radar Indicator | [OSH-KNOB-13A](#osh-knob-13a) ×2, [OSH-KNOB-13B](#osh-knob-13b), [OSH-KNOB-13C](#osh-knob-13c) ×2 |
    | AN/APN-141 Radar Altimeter | [OSH-KNOB-16C](#osh-knob-16c) |
    | APN-153 drift gauge | [OSH-KNOB-16G](#osh-knob-16g) ×2 |
    | Accelerometer | [OSH-KNOB-16A](#osh-knob-16a) |
    | Aircraft Weapons Release System Panel | [OSH-KNOB-26](#osh-knob-26) ×3 |
    | Airspeed | [OSH-KNOB-16C](#osh-knob-16c) |
    | Angle of attack | [OSH-KNOB-16F](#osh-knob-16f) |
    | Armament Panel | [OSH-KNOB-02B](#osh-knob-02b), [OSH-KNOB-18B](#osh-knob-18b) |
    | BDHI | [OSH-KNOB-16F](#osh-knob-16f) |
    | Chaff Panel | [OSH-KNOB-29](#osh-knob-29) ×2 |
    | ECM Panel | [OSH-KNOB-18A](#osh-knob-18a), [OSH-KNOB-22A](#osh-knob-22a), [OSH-KNOB-22B](#osh-knob-22b) |
    | Gunsight Panel | [OSH-KNOB-30](#osh-knob-30), [OSH-WHEEL-02](#osh-wheel-02) |
    | Misc Switch Panel | [OSH-KNOB-25A](#osh-knob-25a), [OSH-KNOB-25B](#osh-knob-25b) |
    | Pressure Altimeter | [OSH-KNOB-16D](#osh-knob-16d) |
    | Pressure ratio | [OSH-KNOB-16F](#osh-knob-16f) |
    | Standby Attitude Indicator | [OSH-KNOB-16A](#osh-knob-16a) |
    | Stopwatch | [OSH-KNOB-16F](#osh-knob-16f) |

=== "Right"

    | Panel | Parts |
    |---|---|
    | AFCS Test | [OSH-KNOB-20](#osh-knob-20) |
    | AN/APN-153 Doppler Navigation | [OSH-KNOB-04](#osh-knob-04) |
    | AN/ARC-51A UHF Radio Control Panel | [OSH-KNOB-08](#osh-knob-08), [OSH-KNOB-10](#osh-knob-10) ×4, [OSH-KNOB-11](#osh-knob-11) ×2 |
    | AN/ARN-52 Tacan Control Panel | [OSH-KNOB-07](#osh-knob-07), [OSH-KNOB-11](#osh-knob-11), [OSH-KNOB-28A](#osh-knob-28a), [OSH-KNOB-28B](#osh-knob-28b) |
    | AN/ASN-41 Navigation Computer | [OSH-KNOB-03](#osh-knob-03), [OSH-KNOB-09A](#osh-knob-09a) ×3, [OSH-KNOB-09B](#osh-knob-09b) ×2, [OSH-KNOB-09C](#osh-knob-09c) ×2, [OSH-KNOB-09D](#osh-knob-09d) ×2 |
    | Air Conditioning | [OSH-KNOB-01A](#osh-knob-01a) |
    | Compass Control Panel | [OSH-KNOB-12](#osh-knob-12), [OSH-KNOB-17](#osh-knob-17), [OSH-KNOB-19](#osh-knob-19) |
    | Interior Lights Panel | [OSH-KNOB-02A](#osh-knob-02a) ×2 |
    | Right Console Aft Switches | [OSH-KNOB-27](#osh-knob-27) |
    | White Flood Light Control | [OSH-KNOB-14B](#osh-knob-14b) |

=== "Other"

    | Panel | Parts |
    |---|---|
    | GCBS | [OSH-KNOB-02A](#osh-knob-02a) ×2, [OSH-KNOB-20](#osh-knob-20) |
    | IFF | [OSH-KNOB-05](#osh-knob-05) ×2 |
    | UHF auxiliary receiver | [OSH-KNOB-06](#osh-knob-06) ×2, [OSH-KNOB-15](#osh-knob-15) |

**Other** lists panels that can't be clicked in the sim.

## Knobs for a 6 mm shaft

Each of these comes in both [shaft types](#shaft-types). The underside is shown with the splined hole, which is
6 mm wide on every knob, so you can use it to judge the size. Sizes are width × height.

<div class="os-parts" markdown>

<article class="os-part" id="osh-knob-01a" markdown>

**OSH-KNOB-01A**{ .os-part-number } <span class="os-part-size">24.6 × 17.4 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-01A](../assets/images/parts/osh-knob-01a-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-01A, underside with a 6 mm round hole](../assets/images/parts/osh-knob-01a-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Cabin Temperature.

</article>

<article class="os-part" id="osh-knob-01b" markdown>

**OSH-KNOB-01B**{ .os-part-number } <span class="os-part-size">30.4 × 21.4 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-01B](../assets/images/parts/osh-knob-01b-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-01B, underside with a 6 mm round hole](../assets/images/parts/osh-knob-01b-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Radar Mode, Radar Antenna Tilt.

</article>

<article class="os-part" id="osh-knob-02a" markdown>

**OSH-KNOB-02A**{ .os-part-number } <span class="os-part-size">34.5 × 17.8 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-02A](../assets/images/parts/osh-knob-02a-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-02A, underside with a 6 mm round hole](../assets/images/parts/osh-knob-02a-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Instrument Lights, Console Lights, GCBS CODE and CHAN.

</article>

<article class="os-part" id="osh-knob-02b" markdown>

**OSH-KNOB-02B**{ .os-part-number } <span class="os-part-size">41.4 × 21 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-02B](../assets/images/parts/osh-knob-02b-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-02B, underside with a 6 mm round hole](../assets/images/parts/osh-knob-02b-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Weapon Function selector.

</article>

<article class="os-part" id="osh-knob-03" markdown>

**OSH-KNOB-03**{ .os-part-number } <span class="os-part-size">26.1 × 18.5 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-03](../assets/images/parts/osh-knob-03-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-03, underside with a 6 mm round hole](../assets/images/parts/osh-knob-03-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: ASN-41 Function selector.

</article>

<article class="os-part" id="osh-knob-04" markdown>

**OSH-KNOB-04**{ .os-part-number } <span class="os-part-size">34.4 × 15.2 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-04](../assets/images/parts/osh-knob-04-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-04, underside with a 6 mm round hole](../assets/images/parts/osh-knob-04-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: APN-153 Mode.

</article>

<article class="os-part" id="osh-knob-05" markdown>

**OSH-KNOB-05**{ .os-part-number } <span class="os-part-size">32.2 × 15.7 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-05](../assets/images/parts/osh-knob-05-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-05, underside with a 6 mm round hole](../assets/images/parts/osh-knob-05-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: IFF CODE and MASTER.

</article>

<article class="os-part" id="osh-knob-06" markdown>

**OSH-KNOB-06**{ .os-part-number } <span class="os-part-size">40.4 × 17.7 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-06](../assets/images/parts/osh-knob-06-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-06, underside with a 6 mm round hole](../assets/images/parts/osh-knob-06-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: UHF auxiliary receiver, two large knobs.

</article>

<article class="os-part" id="osh-knob-07" markdown>

**OSH-KNOB-07**{ .os-part-number } <span class="os-part-size">19.4 × 17.5 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-07](../assets/images/parts/osh-knob-07-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-07, underside with a 6 mm round hole](../assets/images/parts/osh-knob-07-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: TACAN Volume.

</article>

<article class="os-part" id="osh-knob-08" markdown>

**OSH-KNOB-08**{ .os-part-number } <span class="os-part-size">11 × 14.7 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-08](../assets/images/parts/osh-knob-08-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-08, underside with a 6 mm round hole](../assets/images/parts/osh-knob-08-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: ARC-51 volume.

</article>

<article class="os-part" id="osh-knob-09a" markdown>

**OSH-KNOB-09A**{ .os-part-number } <span class="os-part-size">14.1 × 13.7 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-09A](../assets/images/parts/osh-knob-09a-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-09A, underside with a 6 mm round hole](../assets/images/parts/osh-knob-09a-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Magnetic Variation, Wind Speed, Wind Direction.

</article>

<article class="os-part" id="osh-knob-09c" markdown>

**OSH-KNOB-09C**{ .os-part-number } <span class="os-part-size">20.1 × 18.6 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-09C](../assets/images/parts/osh-knob-09c-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-09C, underside with a 6 mm round hole](../assets/images/parts/osh-knob-09c-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Present Latitude, Present Longitude.

</article>

<article class="os-part" id="osh-knob-10" markdown>

**OSH-KNOB-10**{ .os-part-number } <span class="os-part-size">19.3 × 9.9 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-10](../assets/images/parts/osh-knob-10-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-10, underside with a 6 mm round hole](../assets/images/parts/osh-knob-10-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Radio Preset Channel Selector, Radio Frequency 10 MHz, Radio Frequency 1 MHz, Radio Frequency 50 kHz.

</article>

<article class="os-part" id="osh-knob-11" markdown>

**OSH-KNOB-11**{ .os-part-number } <span class="os-part-size">31.5 × 11.6 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-11](../assets/images/parts/osh-knob-11-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-11, underside with a 6 mm round hole](../assets/images/parts/osh-knob-11-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: ARC-51 frequency mode, ARC-51 mode, TACAN Mode.

</article>

<article class="os-part" id="osh-knob-12" markdown>

**OSH-KNOB-12**{ .os-part-number } <span class="os-part-size">29 × 12.6 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-12](../assets/images/parts/osh-knob-12-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-12, underside with a 6 mm round hole](../assets/images/parts/osh-knob-12-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Compass Mode.

</article>

<article class="os-part" id="osh-knob-13b" markdown>

**OSH-KNOB-13B**{ .os-part-number } <span class="os-part-size">17.6 × 11.9 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-13B](../assets/images/parts/osh-knob-13b-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-13B, underside with a 6 mm round hole](../assets/images/parts/osh-knob-13b-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Radar Indicator Reticle.

</article>

<article class="os-part" id="osh-knob-14a" markdown>

**OSH-KNOB-14A**{ .os-part-number } <span class="os-part-size">16.4 × 15.2 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-14A](../assets/images/parts/osh-knob-14a-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-14A, underside with a 6 mm round hole](../assets/images/parts/osh-knob-14a-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Radar Obstacle Tone Volume.

</article>

<article class="os-part" id="osh-knob-14b" markdown>

**OSH-KNOB-14B**{ .os-part-number } <span class="os-part-size">23.3 × 19.7 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-14B](../assets/images/parts/osh-knob-14b-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-14B, underside with a 6 mm round hole](../assets/images/parts/osh-knob-14b-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: White Floodlights.

</article>

<article class="os-part" id="osh-knob-15" markdown>

**OSH-KNOB-15**{ .os-part-number } <span class="os-part-size">23.7 × 11.5 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-15](../assets/images/parts/osh-knob-15-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-15, underside with a 6 mm round hole](../assets/images/parts/osh-knob-15-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: UHF auxiliary receiver volume.

</article>

<article class="os-part" id="osh-knob-16a" markdown>

**OSH-KNOB-16A**{ .os-part-number } <span class="os-part-size">13.2 × 15 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-16A Lettered](../assets/images/parts/osh-knob-16a-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Lettered</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-16A Plain](../assets/images/parts/osh-knob-16a-plain-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Plain</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-16A, underside with a 6 mm round hole](../assets/images/parts/osh-knob-16a-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Standby attitude, Accelerometer (plain).

</article>

<article class="os-part" id="osh-knob-16c" markdown>

**OSH-KNOB-16C**{ .os-part-number } <span class="os-part-size">13.6 × 16.5 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-16C Arrow](../assets/images/parts/osh-knob-16c-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Arrow</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-16C Plain](../assets/images/parts/osh-knob-16c-plain-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Plain</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-16C, underside with a 6 mm round hole](../assets/images/parts/osh-knob-16c-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Airspeed index, Radar altimeter (plain).

</article>

<article class="os-part" id="osh-knob-16d" markdown>

**OSH-KNOB-16D**{ .os-part-number } <span class="os-part-size">15.5 × 13.7 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-16D](../assets/images/parts/osh-knob-16d-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-16D, underside with a 6 mm round hole](../assets/images/parts/osh-knob-16d-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Altimeter Pressure.

</article>

<article class="os-part" id="osh-knob-16f" markdown>

**OSH-KNOB-16F**{ .os-part-number } <span class="os-part-size">9 × 10.6 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-16F](../assets/images/parts/osh-knob-16f-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-16F, underside with a 6 mm round hole](../assets/images/parts/osh-knob-16f-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Stopwatch, 8-day clock winding knob, Pressure ratio setting knob, BDHI and angle of attack corner knobs.

Thin wall around the hole, for light use only.

</article>

<article class="os-part" id="osh-knob-16g" markdown>

**OSH-KNOB-16G**{ .os-part-number } <span class="os-part-size">16.5 × 19.1 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-16G](../assets/images/parts/osh-knob-16g-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-16G, underside with a 6 mm round hole](../assets/images/parts/osh-knob-16g-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: APN-153 DA and GS.

</article>

<article class="os-part" id="osh-knob-17" markdown>

**OSH-KNOB-17**{ .os-part-number } <span class="os-part-size">46 × 20.5 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-17](../assets/images/parts/osh-knob-17-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-17, underside with a 6 mm round hole](../assets/images/parts/osh-knob-17-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Compass Latitude.

</article>

<article class="os-part" id="osh-knob-18a" markdown>

**OSH-KNOB-18A**{ .os-part-number } <span class="os-part-size">16.2 × 8.2 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-18A](../assets/images/parts/osh-knob-18a-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-18A, underside with a 6 mm round hole](../assets/images/parts/osh-knob-18a-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: APR-25 Function selector.

Shallow hole and a thin wall.

</article>

<article class="os-part" id="osh-knob-18b" markdown>

**OSH-KNOB-18B**{ .os-part-number } <span class="os-part-size">32.2 × 17.4 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-18B](../assets/images/parts/osh-knob-18b-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-18B, underside with a 6 mm round hole](../assets/images/parts/osh-knob-18b-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Emergency selector.

</article>

<article class="os-part" id="osh-knob-21" markdown>

**OSH-KNOB-21**{ .os-part-number } <span class="os-part-size">29.9 × 12.7 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-21](../assets/images/parts/osh-knob-21-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-21, underside with a 6 mm round hole](../assets/images/parts/osh-knob-21-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: AFCS Aileron Trim.

Thin wall around the hole near the bottom.

</article>

<article class="os-part" id="osh-knob-23" markdown>

**OSH-KNOB-23**{ .os-part-number } <span class="os-part-size">31.1 × 13 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-23](../assets/images/parts/osh-knob-23-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-23, underside with a 6 mm round hole](../assets/images/parts/osh-knob-23-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Rudder Trim.

</article>

<article class="os-part" id="osh-knob-24" markdown>

**OSH-KNOB-24**{ .os-part-number } <span class="os-part-size">15.3 × 8.6 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-24](../assets/images/parts/osh-knob-24-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-24, underside with a 6 mm round hole](../assets/images/parts/osh-knob-24-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: AFCS Heading Select (PULL TO SET).

</article>

<article class="os-part" id="osh-knob-26" markdown>

**OSH-KNOB-26**{ .os-part-number } <span class="os-part-size">32.4 × 20.3 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-26](../assets/images/parts/osh-knob-26-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-26, underside with a 6 mm round hole](../assets/images/parts/osh-knob-26-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: AWRS Quantity selector, AWRS Drop Interval, AWRS Mode selector.

</article>

<article class="os-part" id="osh-knob-30" markdown>

**OSH-KNOB-30**{ .os-part-number } <span class="os-part-size">22.5 × 27.8 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-30](../assets/images/parts/osh-knob-30-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-30, underside with a 6 mm round hole](../assets/images/parts/osh-knob-30-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Gunsight Light.

</article>

</div>

## Knobs that work in pairs

Two knobs on one spot: the inner one turns inside the outer one. The inner knobs come in both
[shaft types](#shaft-types). How the
outer knobs attach isn't settled yet, because it depends on the mechanism behind the pair.

<div class="os-parts" markdown>

<article class="os-part" id="osh-knob-09b" markdown>

**OSH-KNOB-09B**{ .os-part-number } <span class="os-part-size">16.7 × 15.5 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-09B](../assets/images/parts/osh-knob-09b-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-09B, underside with a 6 mm round hole](../assets/images/parts/osh-knob-09b-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Destination Latitude, Destination Longitude.

Pairs with [OSH-KNOB-09D](#osh-knob-09d).

</article>

<article class="os-part" id="osh-knob-09d" markdown>

**OSH-KNOB-09D**{ .os-part-number } <span class="os-part-size">20.1 × 15.7 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-09D](../assets/images/parts/osh-knob-09d-front.webp){ loading=lazy width=360 height=360 }
</figure>

</div>

Used for: Destination Latitude Slew, Destination Longitude Slew.

Pairs with [OSH-KNOB-09B](#osh-knob-09b).

</article>

<article class="os-part" id="osh-knob-13a" markdown>

**OSH-KNOB-13A**{ .os-part-number } <span class="os-part-size">16.5 × 8.9 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-13A BRIL](../assets/images/parts/osh-knob-13a-bril-front.webp){ loading=lazy width=360 height=360 }
<figcaption>BRIL</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-13A GAIN](../assets/images/parts/osh-knob-13a-gain-front.webp){ loading=lazy width=360 height=360 }
<figcaption>GAIN</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-13A, underside with a 6 mm round hole](../assets/images/parts/osh-knob-13a-bril-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Radar Indicator Brilliance, Radar Indicator Gain.

Pairs with [OSH-KNOB-13C](#osh-knob-13c).

</article>

<article class="os-part" id="osh-knob-13c" markdown>

**OSH-KNOB-13C**{ .os-part-number } <span class="os-part-size">25.2 × 14.8 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-13C STOR](../assets/images/parts/osh-knob-13c-stor-front.webp){ loading=lazy width=360 height=360 }
<figcaption>STOR</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-13C DETAIL](../assets/images/parts/osh-knob-13c-detail-front.webp){ loading=lazy width=360 height=360 }
<figcaption>DETAIL</figcaption>
</figure>

</div>

Used for: Radar Indicator Storage, Radar Indicator Detail.

Pairs with [OSH-KNOB-13A](#osh-knob-13a).

</article>

<article class="os-part" id="osh-knob-22a" markdown>

**OSH-KNOB-22A**{ .os-part-number } <span class="os-part-size">10.1 × 5 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-22A](../assets/images/parts/osh-knob-22a-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-22A, underside with a 6 mm round hole](../assets/images/parts/osh-knob-22a-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: PRF Volume.

Pairs with [OSH-KNOB-22B](#osh-knob-22b). Hole is only 3 mm deep, so the grip is weak.

</article>

<article class="os-part" id="osh-knob-22b" markdown>

**OSH-KNOB-22B**{ .os-part-number } <span class="os-part-size">17.9 × 2.6 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-22B](../assets/images/parts/osh-knob-22b-front.webp){ loading=lazy width=360 height=360 }
</figure>

</div>

Used for: Missile Alert Volume.

Pairs with [OSH-KNOB-22A](#osh-knob-22a).

</article>

<article class="os-part" id="osh-knob-25a" markdown>

**OSH-KNOB-25A**{ .os-part-number } <span class="os-part-size">15.1 × 20.2 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-25A](../assets/images/parts/osh-knob-25a-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-25A, underside with a 6 mm round hole](../assets/images/parts/osh-knob-25a-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: Missile volume.

Pairs with [OSH-KNOB-25B](#osh-knob-25b).

</article>

<article class="os-part" id="osh-knob-25b" markdown>

**OSH-KNOB-25B**{ .os-part-number } <span class="os-part-size">29.8 × 11 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-25B](../assets/images/parts/osh-knob-25b-front.webp){ loading=lazy width=360 height=360 }
</figure>

</div>

Used for: Shrike selector.

Pairs with [OSH-KNOB-25A](#osh-knob-25a).

</article>

<article class="os-part" id="osh-knob-28a" markdown>

**OSH-KNOB-28A**{ .os-part-number } <span class="os-part-size">38.3 × 12.6 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-28A](../assets/images/parts/osh-knob-28a-front.webp){ loading=lazy width=360 height=360 }
<figcaption>Front</figcaption>
</figure>

<figure markdown>
![OSH-KNOB-28A, underside with a 6 mm round hole](../assets/images/parts/osh-knob-28a-splined.webp){ loading=lazy width=360 height=360 }
<figcaption>Underside</figcaption>
</figure>

</div>

Used for: TACAN Channel 1s.

Pairs with [OSH-KNOB-28B](#osh-knob-28b).

</article>

<article class="os-part" id="osh-knob-28b" markdown>

**OSH-KNOB-28B**{ .os-part-number } <span class="os-part-size">54.2 × 16.6 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-28B](../assets/images/parts/osh-knob-28b-front.webp){ loading=lazy width=360 height=360 }
</figure>

</div>

Used for: TACAN Channel 10s.

Pairs with [OSH-KNOB-28A](#osh-knob-28a).

</article>

</div>

## Knobs and wheels with their own mechanism

These don't go straight onto a 6 mm shaft, so they have no shaft hole yet.

<div class="os-parts" markdown>

<article class="os-part" id="osh-knob-19" markdown>

**OSH-KNOB-19**{ .os-part-number } <span class="os-part-size">25.5 × 21.6 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-19](../assets/images/parts/osh-knob-19-front.webp){ loading=lazy width=360 height=360 }
</figure>

</div>

Used for: Compass Heading Set.

Spring-return, on its own mechanism.

</article>

<article class="os-part" id="osh-knob-20" markdown>

**OSH-KNOB-20**{ .os-part-number } <span class="os-part-size">26.2 × 14 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-20](../assets/images/parts/osh-knob-20-front.webp){ loading=lazy width=360 height=360 }
</figure>

</div>

Used for: AFCS 1-N-2, GCBS PULSE.

Spring-return, on its own mechanism.

</article>

<article class="os-part" id="osh-knob-27" markdown>

**OSH-KNOB-27**{ .os-part-number } <span class="os-part-size">28.7 × 15.6 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-27](../assets/images/parts/osh-knob-27-front.webp){ loading=lazy width=360 height=360 }
</figure>

</div>

Used for: MCL Channel selector.

Goes on a 20-position click mechanism.

</article>

<article class="os-part" id="osh-knob-29" markdown>

**OSH-KNOB-29**{ .os-part-number } <span class="os-part-size">5.8 × 16.9 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-KNOB-29](../assets/images/parts/osh-knob-29-front.webp){ loading=lazy width=360 height=360 }
</figure>

</div>

Used for: Dispenser 1 Counter, Dispenser 2 Counter.

Too thin for a 6 mm shaft.

</article>

<article class="os-part" id="osh-wheel-01" markdown>

**OSH-WHEEL-01**{ .os-part-number } <span class="os-part-size">29.7 × 1.1 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-WHEEL-01](../assets/images/parts/osh-wheel-01-front.webp){ loading=lazy width=360 height=360 }
</figure>

</div>

Used for: AoA Indexer Dimming Wheel.

Only the rim shows.

</article>

<article class="os-part" id="osh-wheel-02" markdown>

**OSH-WHEEL-02**{ .os-part-number } <span class="os-part-size">69.1 × 25.1 mm</span>

<div class="os-part-pictures" markdown>

<figure markdown>
![OSH-WHEEL-02](../assets/images/parts/osh-wheel-02-front.webp){ loading=lazy width=360 height=360 }
</figure>

</div>

Used for: Gunsight Elevation.

Two-step wheel with a number scale.

</article>

</div>

## Shared knobs

Some controls share a knob that differs slightly from the real one, so there are fewer shapes to make.
