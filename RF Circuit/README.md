# CH32V003 RF Relay Daughter Board

Production-oriented firmware for a 5 V CH32V003J4M6 (SOP-8) board with an
LC126-RM-5V 433 MHz ASK/OOK receiver and EV1527/EV1537-compatible remotes.

## Project status

Firmware version 0.10.0 builds for the CH32V003J4M6 using only the internal HSI
and PLL. RF decoding, fire-once-on-press behavior, learning, delay selection,
dual-slot CRC-protected flash storage, and watchdog handling are implemented.
Host-side logic tests pass. Physical RF timing and programmer operation still
require confirmation on the production PCB; no hardware-flash success is
claimed without a connected programmer response.

**Which board:** `release/` and `scripts/flash.ps1` are the fire-on-press version, for
JNX-NPG-1L only. The older RF relay daughter board stays on release: keep 0.9.1 on it.

## Commands

```powershell
.\scripts\setup_toolchain.ps1
.\scripts\test.ps1
.\scripts\build.ps1
.\scripts\build.ps1 -Environment onrelease   # fires on release, as 0.9.1
.\scripts\build.ps1 -Environment debug
.\scripts\flash.ps1
.\scripts\clean.ps1
```

Read [docs/PINOUT.md](docs/PINOUT.md) before laying out the PCB and
[docs/FLASHING.md](docs/FLASHING.md) before connecting a programmer. Flash
journaling is described in [docs/STORAGE.md](docs/STORAGE.md).

## Layout

- `firmware/src`: target firmware modules
- `firmware/include`: product configuration and board mapping
- `firmware/tests`: host-side unit tests
- `docs`: hardware, protocol, operation, and programming documentation
- `scripts`: Windows PowerShell setup/build/flash/clean entry points
- `tools/ch32`: local toolchain state and version documentation

## Current resource/configuration summary

- Target flash: 16 KiB; final 128 bytes reserved as two storage pages
- Maximum learned full 24-bit codes: 10
- Default relay pulse: 500 ms
- Trigger: once on press; remote re-arms after 1 s of silence
- Cool period after each pulse: 2 s
- Firmware version: 0.10.0 (0.9.1 images and source: `release/v0.9.1`)
- Release image: 3,124 bytes flash and 312 bytes RAM (built, not yet hardware tested)

The latest measured image usage is written to `release/size.txt` after
each build. Generated `.bin`, `.hex`, and `.elf` files are placed in
`release`. GitHub holds only the `.bin` and `.hex`.
