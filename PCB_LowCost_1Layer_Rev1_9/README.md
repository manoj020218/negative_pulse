# JNX-NPG-1L rev 1.9 - single-sided negative pulse lock driver

> **RESUME HERE (handoff, updated 2026-12-28)**
> **Rev 1.9 = Rev 1.8 with fewer different SMT parts (9 types, was 14). From Rev 1.8: the final Rev 1.4 circuit, H1 and H2 moved to match the enclosure, through-hole optocoupler, 2 x 3-way terminals, relay turned 90 degrees (owner, 2026-12-28).** The optocoupler stays, for old and IP door phones.
> State: Rev 1.9 SENT TO THE PCB FABRICATOR for bare boards (owner, 2026-12-28), waiting for their questions or confirmation. ERC and DRC clean, paper fit OK (Rev 1.8, same top side). No hardware built or tested.
> Next: answer the fabricator from "Fabricator questions" below. When the boards arrive: assemble 3 to 5 first, flash firmware 0.10.0, do the bench test below, then assemble the rest. Planned quantity 100.
> Do not: change the 1206 parts to 0805 (tracks run under them), fit C5 below 63 V, assemble the full lot before the bench test.
> Rev 1.9 is frozen while at the fabricator: do not edit or regenerate this folder. Any change becomes Rev 1.10 in a new folder, and the fabricator must be told.
> Rev 1.1 (2026-12-27, owner): 5 mm holes 5 mm from the edges on the terminal side, terminals 6 mm inside the edge with names in that strip, 5.00 / 5.08 pitch terminals and 2-leg button also fit, D2 not fitted. 70 x 56 mm. Rev 1.0 is superseded.
> Rev 1.2 (2026-12-27, owner): text reads from the wire side, JP1 beside CTR+ (default OFF = 4-12 V, CTR- = VDP ground), all user items inside a front zone 20 mm deep. Rev 1.1 is superseded.
> Rev 1.3 (2026-12-27, owner photo of the enclosure): front block centred for a 45 x 20 mm opening (x 12.5 to 57.5), JP1 in front of the button, LEDs behind it, relay body 8.4 mm behind the terminal block. Board is now 70 x 64 mm. Rev 1.2 is superseded.
> Rev 1.4 (2026-12-27, owner, cost): JP1, its shunt and R11 removed; a negative-pulse door phone now uses S2 and S1. R4, R12, C2 and J1 stay by owner decision. PCB material CEM-1, 1.6 mm recommended (owner also accepts 1.2 or 1.4 mm). Rev 1.3 is superseded. Still open: maximum board length in the enclosure.
> Rev 1.5 (2026-12-28, owner): H1 to H2 58 mm (was 60), H1 and H2 7 mm from the terminal edge (was 5). Routing, parts and H3 / H4 unchanged. H3 / H4 (62 mm apart, 53.5 mm behind H1 / H2) are NOT yet checked against the enclosure. Rev 1.4 is superseded.
> Rev 1.6 (2026-12-28, owner, cost): J2 = 2 x KF301-3P (same holes, BOM change only). U3 = SMD on the copper side; pads take EL357N(C) SOP-4 (2.0 mm high, preferred) or EL817S(C) SMD-4 (up to 4.6 mm high, check the space under the board). R10, D4, R13 moved and the trigger input tracks re-routed. Rev 1.5 is superseded.
> Rev 1.7 (2026-12-28, owner): K1 turned 90 degrees so the gap from terminal block to relay body is 12.6 mm (was 8.4), board still 70 x 64 mm. R2 moved 3.5 mm sideways, D3 moved, relay, lock and C5 copper re-laid. Same circuit and BOM. Rev 1.6 is superseded.
> Rev 1.8 (2026-12-28, owner): only 3 mm free under the board, so U3 is the through-hole PC817C DIP-4 on top again. All solder tails must be cut to 2 mm or less. If D2 is ever fitted, check its height too. Relay, holes and terminals as Rev 1.7. Rev 1.7 is superseded.
> Rev 1.9 (2026-12-28, owner, cost): R1 and R10 = 1k, R6 and R12 = 22k, C2 and C7 = 1206, D3 and D4 = RS1MF, both LEDs green. R9 10R kept (RF supply filter), D5 kept (input protection), R3 / R4 must stay 22k (10k would run too hot). Bench test the exit input on the longest cable because R12 is now 22k.
> Rev0.3 and the unfinished Rev0.4 work folder were not touched. Rev 1.4, 1.8 and 1.9 are in git at https://github.com/manoj020218/negative_pulse; Rev 1.5 to 1.7 were steps in between and are only on the PC.

## BOM
Use `../BOM_Rev1_9/JNX-NPG-1L_rev1.9_BOM_FREEZE.csv` (frozen 2026-12-30, MCU CH32V002J4M6). The BOM in `fab` is older and lists the V003.

## Fabricator questions
Order file: `fab/JNX-NPG-1L_rev1.9_GERBERS.zip`, sha256 starts `c319a16a`, same file on GitHub (commit `fc8973b`).

| Question | Answer |
|---|---|
| Size, thickness | 70 x 64 mm, 1.6 mm (owner also accepts 1.2 or 1.4 mm) |
| Layers | Single sided, copper on the BOTTOM only, 1 oz (35 um). No top copper file is correct |
| Material | CEM-1 (FR-4 also accepted). Not FR-1 |
| Holes | ALL non-plated (NPTH), 0.8 to 5.0 mm, one drill file. No vias |
| Track / gap | Minimum track 0.5 mm, minimum gap 0.4 mm |
| Solder mask | Bottom only |
| Legend | White on top; bottom optional |
| Mirroring | Do not mirror. Files are KiCad standard, all seen from the top |
| Changes to tracks, holes or outline | Not without owner approval |

Log: 2026-12-28 sent by owner. No questions yet.
2026-12-29 quote received: CEM-1 (supplier wrote "CM1"), 35 um copper, green mask, black legend. Black legend is good: the top has no mask and CEM-1 is light coloured. Still to confirm: thickness 1.6 mm, NPTH holes, bottom-only mask, HASL finish, one-time charges, single boards or panel. Not confirmed as ordered.

## Customer row
Seen from the wire side: LEARN button (STATUS and PWR LEDs behind it) | CTR+ | CTR- | S2 (exit input) | S1 (GND) | L2 (relay NO, about -44 V) | L1 (GND)

| Site wiring | Connect |
|---|---|
| Exit button | S1 and S2 |
| Video door phone gives negative pulse / open collector | signal to S2, common ground to S1 |
| Video door phone gives 4 to 12 V | + to CTR+, - to CTR- |

## Firmware
The frozen BOM uses CH32V002J4M6, which needs its own firmware build (not made yet). Firmware 0.10.0 is for CH32V003 only (PA2 HIGH = relay ON). It fires once when the input is PRESSED, a long hold gives one pulse only, and a 2 s cool period follows each pulse. Not yet tested on hardware: see `RF Circuit/firmware/NEXT_VERSION_FIRE_ON_PRESS.md`.

## Bench test before production
1. T1 open, 12 V on J1: 5 V rail, LEDs, learn, relay click. No click during power up or programming.
2. T1 connected: C5 voltage at least and most, at light and full adaptor load. Stop if it goes above 55 V.
3. Pulse into the real 4 ohm lock with short and longest cable: unlock result, peak current, C5 reverse voltage (D2 is not fitted: if C5 goes more than 1.5 V in reverse, fit D2 = M7 on its pads).
4. R2 and D1 temperature after 50 operations at the fastest repeat rate.
5. Relay: 10,000 operations. Its published DC limit is 30 V, this circuit uses 44 V on the owner's own test.
6. CTR input at 4 V and 12 V. Negative-pulse door phone on S2 and S1, together with an exit button, on the longest cable. RF range with the board in its enclosure.

There is no input fuse or reverse-polarity diode (owner's decision at Rev0.3). The polarised J1 prevents a reversed plug.

## Rebuild
`make_footprints.py` (KiCad python) > `net.sh W` > `route.py W` > `check.sh W` > `make_fab.sh W` > `make_bom.py` > `make_fitcheck.py W`, where W is an empty work folder.
