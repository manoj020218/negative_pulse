# JNX-NPG-1L project status

> **RESUME HERE (updated 2026-12-30)**
> PCB: Rev 1.9 sent to the fabricator for bare boards (2026-12-28). Waiting for questions or confirmation. Answers: `PCB_LowCost_1Layer_Rev1_9/README.md`, "Fabricator questions".
> Firmware: 0.10.0 (fires once on press) built, passes PC tests, NOT tested on hardware. Folder `..\RF Circuit`, image `release\firmware.bin`.
> Older RF relay daughter board: stays on 0.9.1, fires on release (`..\RF Circuit\release\v0.9.1`).
> GitHub https://github.com/manoj020218/negative_pulse: PCB Rev 1.4, 1.8, 1.9 and firmware 0.10.0 (`13275ee`), firmware 0.9.1 (images and source) and this status file. Only on the PC: `.elf` files, build tools.
> Stencil: `Stencil_Rev1_9/JNX-NPG-1L_rev1.9_STENCIL_bottom.zip` (bottom side, 0.12 mm steel). Hot plate: SMT first, through-hole after, Sn63/Pb37 paste, try one board first (CEM-1 is heat sensitive).
> Quote received 2026-12-29 (CEM-1, 35 um, green mask, black legend); open points are in the board README log.
> BOM FROZEN 2026-12-30: `BOM_Rev1_9/JNX-NPG-1L_rev1.9_BOM_FREEZE.csv` replaces the older BOM in the board `fab` folder. Owner chose CH32V002J4M6, 16 mm C5, IPS300 soldered directly, button 6x6x5 mm. Check the height of the 16 mm C5 against the enclosure before buying. Final for 100 boards after the bench test of 3 to 5.
> Firmware: V002 build NOT started; it is the next software job, in one go (BOM is now frozen). 0.10.0 is for V003 only; do not load it on V002.
> Next: 1) answer the fabricator, 2) buy parts for 3 to 5 boards (freeze BOM, column "Buy for 5 boards"), 3) assemble 3 to 5, 4) make and flash the V002 firmware, 5) bench test (board README and `..\RF Circuit\firmware\NEXT_VERSION_FIRE_ON_PRESS.md`), 6) assemble the rest.
> Not confirmed: H3/H4 against the enclosure as a separate measurement (overall paper fit was OK), C5 recharge 2 s after a pulse, relay life at 44 V.

---

Older record: first schematic stage

# Negative Pulse Generator schematic progress

- [x] Confirm requested new project and connector pitches.
- [x] Record user correction: L1 = GND; L2 = relay NO.
- [x] Inspect installed KiCad 10.0.4 and existing CH32/RF project references.
- [x] Verify SOP-8 pin mapping against the installed KiCad WCH symbol and existing verified project documentation.
- [x] Select shared PC2 active-low EXIT/opto input and active-low PA2 relay driver.
- [x] Confirm IDS300 from user and existing labelled receiver photo.
- [x] Generate native schematic sheets, project, BOM and engineering notes.
- [x] Export netlist and verify all 122 component pins in 31 connectivity groups independently.
- [x] Verify RS1MF SMAF manufacturer drawing; include project-local footprint.
- [x] Record user requirement: D3 on PCB bottom side for manual soldering; no layout yet.
- [x] Run ERC and inspect the rendered two-page PDF schematic.
- [x] Rerun exports/checks after final bottom-side assembly note: ERC 0 errors / 0 warnings; 122/122 pins PASS.
- [x] Copy the reviewed project into the requested new folder; 27 copied files verified against the staging originals.

Delivered to `D:\IOT Device\Ch32 RF PCB\Negative Pulse Generator`.
Native schematic, PDF and BOM are complete for review. No PCB layout, hardware
testing, firmware changes or flashing were performed.

Engineering review items: real isolated-secondary T1 waveform, pulse voltage/current,
relay contact/DC pulse rating, 22-ohm resistor pulse rating, C5 reverse excursion,
T1 branch fault protection, actual purchased mechanical drawings, AMS1117 source
and thermal/transient qualification. PCB layout and firmware flashing are outside
this task. These are release blockers, not unfinished schematic drafting tasks.
