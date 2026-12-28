# Firmware 0.10.0: fire once on press

> **RESUME HERE (updated 2026-12-28)**
> State: written, host tests and simulation pass, release image built, pushed to GitHub. NOT tested on hardware.
> Board: JNX-NPG-1L rev 1.9.
> Next: flash 1 assembled board, do the bench check below, tune the two times if needed.

## Behaviour
1. One pulse as soon as the input is active: 30 ms for wired inputs, about 0.2 s for the remote.
2. A hold of any length gives one pulse (owner's case: a child keeps the button pressed).
   The input must be released before it can fire again.
3. A remote counts as released after 1 s without signal, so a weak signal does not re-fire.
4. Cool period of 2 s after each pulse. Presses in it are ignored and not remembered.
5. An input or remote already active at power-up does not fire.
6. Learn button unchanged (acts on release).

## Settings in `include/config.h`
- `CONFIG_TRIGGER_ON_PRESS` 1 = press (default), 0 = release as in 0.9.1.
- `RELAY_COOLDOWN_MS` 2000, `RF_RELEASE_TIMEOUT_MS` 1000, `RF_STARTUP_GUARD_MS` 1000.

## Builds
- `scripts/build.ps1` -> `release/` (press).
- `scripts/build.ps1 -Environment onrelease` -> `build/onrelease/` (release).
- 0.9.1 images: `release/v0.9.1/` (its source is on the build PC only).
- `scripts/test.ps1` runs unit tests and `tests/sim_app.c`, which runs the real main.c.

## Which firmware for which board (owner decision, 2026-12-28)
- JNX-NPG-1L rev 1.9: 0.10.0 from `release/` (fires on press).
- Older RF relay daughter board: stays on release. Keep 0.9.1; do not flash `release/firmware.bin`
  or run `scripts/flash.ps1` on it, both are the press version.

## Bench check on rev 1.9
- Exit button held 60 s: one pulse. Remote held 60 s, near and at the longest range: one pulse.
- IP door phone relay set to 5 s: the lock fires at the start, once.
- 4 V and 12 V on CTR+/CTR-, and an exit button on the longest cable.
- Power up with the input held: no pulse.
- C5 voltage 2 s after a pulse: is it recharged enough to open the lock? If not, raise RELAY_COOLDOWN_MS.
- Fire the lock 50 times: no false second trigger and no MCU reset.
