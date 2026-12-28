# User operation

Firmware 0.10.0 opens the lock when a button or contact is PRESSED. The Learn
button still acts when it is released. Times below include the 30 ms debounce
interval to normal human accuracy.

## Status LED

- Normal idle: OFF.
- Waiting to learn a remote: slow blink (1 Hz).
- Relay output active: steady ON for the relay pulse duration.
- Delay configuration: fast blink (4 Hz).

## Normal triggering

- Manual input (exit button or door phone): one pulse about 30 ms after the
  contact closes.
- RF: one pulse about 0.2 s after a learned remote button is pressed.
- Holding either input, for any length of time, gives one pulse only. It must be
  released before it can fire again. A remote counts as released after 1 s
  without its signal.
- Cool period: for 2 s after a pulse ends, every trigger is ignored. A press in
  this time is not remembered; press again afterwards.
- An input or remote that is already active at power-up does not fire.

The optional `onrelease` build keeps the 0.9.1 behaviour: one pulse after release.

## Learn a remote button

1. Short-press Learn for less than 4 seconds.
2. Within 15 seconds, press and hold the desired remote button long enough to
   send at least three repeated frames.
3. The full 24-bit button code is saved and learn mode exits. Relearning an
   existing code does not create a duplicate or rewrite flash.

A short Learn press while already waiting cancels learn mode. Up to 10 codes
can be stored. Releasing the button used during learning is suppressed and does
not operate the relay.

## Set relay pulse duration

1. Hold Learn for 4-10 seconds and release to enter delay configuration.
2. Each subsequent short press advances one step through:
   `200 ms -> 500 ms -> 1 s -> 2 s -> 5 s -> 10 s -> 200 ms`.
3. Stop pressing. After 5 seconds of inactivity the selected value is saved
   and normal operation resumes.

The factory default is 500 ms. This low-cost board has no dedicated indicator,
so count presses from the known current setting during setup.

## Erase learned remotes

Hold Learn for at least 10 seconds and release. All learned RF codes are
erased. The selected pulse duration is retained.
