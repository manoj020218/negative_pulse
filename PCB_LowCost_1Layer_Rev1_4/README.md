# JNX-NPG-1L rev 1.4 - single-sided negative pulse lock driver

> **RESUME HERE (handoff, updated 2026-12-27)**
> State: schematic, BOM, PCB and fab files done. ERC and DRC clean. No hardware built or tested.
> Next: paper fit check at 1:1 (relay, C5, R2, terminals, RF module), then 5 sample boards, then the bench test below.
> Do not: change the 1206 parts to 0805 (tracks run under them), fit C5 below 63 V, order production before the bench test.
> Rev 1.1 (2026-12-27, owner): 5 mm holes 5 mm from the edges on the terminal side, terminals 6 mm inside the edge with names in that strip, 5.00 / 5.08 pitch terminals and 2-leg button also fit, D2 not fitted. 70 x 56 mm. Rev 1.0 is superseded.
> Rev 1.2 (2026-12-27, owner): text reads from the wire side, JP1 beside CTR+ (default OFF = 4-12 V, CTR- = VDP ground), all user items inside a front zone 20 mm deep. Rev 1.1 is superseded.
> Rev 1.3 (2026-12-27, owner photo of the enclosure): front block centred for a 45 x 20 mm opening (x 12.5 to 57.5), JP1 in front of the button, LEDs behind it, relay body 8.4 mm behind the terminal block. Board is now 70 x 64 mm. Rev 1.2 is superseded.
> Rev 1.4 (2026-12-27, owner, cost): JP1, its shunt and R11 removed; a negative-pulse door phone now uses S2 and S1. R4, R12, C2 and J1 stay by owner decision. PCB material CEM-1, 1.6 mm recommended (owner also accepts 1.2 or 1.4 mm). Rev 1.3 is superseded. Still open: maximum board length in the enclosure.
> Rev0.3 and the unfinished Rev0.4 work folder were not touched. Rev 1.4 is kept in git at https://github.com/manoj020218/negative_pulse.

## Customer row
Seen from the wire side: LEARN button (STATUS and PWR LEDs behind it) | CTR+ | CTR- | S2 (exit input) | S1 (GND) | L2 (relay NO, about -44 V) | L1 (GND)

| Site wiring | Connect |
|---|---|
| Exit button | S1 and S2 |
| Video door phone gives negative pulse / open collector | signal to S2, common ground to S1 |
| Video door phone gives 4 to 12 V | + to CTR+, - to CTR- |

## Firmware
Pins and polarity match firmware 0.9.1 (PA2 HIGH = relay ON). It fires when the input is RELEASED, once per press.

## Bench test before production
1. T1 open, 12 V on J1: 5 V rail, LEDs, learn, relay click. No click during power up or programming.
2. T1 connected: C5 voltage at least and most, at light and full adaptor load. Stop if it goes above 55 V.
3. Pulse into the real 4 ohm lock with short and longest cable: unlock result, peak current, C5 reverse voltage (D2 is not fitted: if C5 goes more than 1.5 V in reverse, fit D2 = M7 on its pads).
4. R2 and D1 temperature after 50 operations at the fastest repeat rate.
5. Relay: 10,000 operations. Its published DC limit is 30 V, this circuit uses 44 V on the owner's own test.
6. CTR input at 4 V and 12 V. Negative-pulse door phone on S2 and S1, together with an exit button, on the longest cable. RF range with the board in its enclosure.

There is no input fuse or reverse-polarity diode (owner's decision at Rev0.3). The polarised J1 prevents a reversed plug.

## Rebuild
`make_footprints.py` (KiCad python) > `net.sh W` > `route.py W` > `check.sh W` > `make_fab.sh W` > `make_bom.py`, where W is an empty work folder.
