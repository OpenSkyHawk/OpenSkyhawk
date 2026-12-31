# Soak rig plan, from Monday 2027-01-04

Build guide: https://claude.ai/artifact/WnpJ98fSraLv3pbrW2Y5he

## Monday evening
1. Check the M5 x 12 and M3 x 12 flat heads arrived, then the "find or order" list.
2. Measure (send Claude anything that doesn't fit; the design changes before the print):
   - [ ] Pot (WH148) and encoder (EC11) necks and locating tabs (limits are in the build guide)
   - [ ] 8-position switch (SR16): neck length, tab
   - [ ] Toggle neck and body; flat-top LED body, base ring, length
   - [ ] Displays: lit area, whether it is centered, pin order
   - [ ] Gauge motor: its two rear pegs
   - [ ] M5 insert: 7 mm wide, 6 mm long or shorter
   - [ ] M5 flat head: under 10.6 mm wide, 12 mm long overall
   - [ ] Bridge: board top to middle of USB socket, 7.5 mm at most; your USB plug's body
   - [ ] Power supply: size, rear screws, socket, switch, how far the cable plugs stick out (54 mm room)
3. Print a small test piece: 6.4 mm hole for an M5 insert, 6.5 mm hole in 3 mm plate for an LED clip.
4. If all fits, start panel 1 (controls) overnight: black, clear, white PETG, face down, no supports.

## Then, in this order
1. Check panel 1: labels glow through the black, every control fits. Fix sizes before printing more.
2. Print the gauge clamp bar alone and try a motor in it, then panels 2, 3, 4, seven knobs, needles.
3. Solder panel 1 while the others print, then 2, 3, 4.
4. Print the stand: right wall, base frame, deck, PDU cover. Left wall and Bridge cover only after the USB height passes.
5. Load firmware on boards A and B before the covers go on.
6. Assemble the stand, mount panels, make cables, meter everything.
7. Someone qualified checks the supply wiring. First power-up, watched for an hour.
8. Live DCS smoke test. Right gauge must run to its low stop at power-up (#423).

## Find or order (not listed in InvenTree on 2026-12-30)
- [ ] Modules: MCP23017 x2, ADS1115, TCA9548A, 74HC165 x2, 74HC595 x2
- [ ] Leaded: 1 kΩ 1% x11, 1 kΩ x9, 10 kΩ x18, 120 Ω x2, 100 nF x3
- [ ] LEDs: red 3 mm flat-top x10, green 5 mm x5
- [ ] M5 inserts x36, M3 x 5 set screws x7, M5 x 10 cap heads x22, M2.5 x 8 and M2.5 x 10 screws, rubber feet
- [ ] Genuine Molex 5556 contacts for 18 AWG (the 5557-T ones in stock take 20 AWG or thinner)
- [ ] 2 x 7 socket housings x2, 2.54 mm jumper caps x2, 5 A and 2 A blade fuses
- [ ] 4 mm foam tape, 1 mm foam tape, heat-shrink, black/clear/white PETG

## Notes
- Test piece: no print file yet. Ask Claude to make it first thing Monday (user's choice, 2026-12-31).
- Second rack (separate session, after this rig): one-gauge panel added and both side walls changed. Use only the wall files in work/deep-rig-rack/ dated 2026-12-30 21:12 or later. Its updated docs/_source/deep-rig-test-rack.md is not committed.
