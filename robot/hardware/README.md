# hardware

What the robot physically is (`hand/` and `body/`, a subfolder per version: empty so far), and the one way out:
`motors.py`, through which the rest of `robot/` tells the fingers' motors and the wrist what to do. Today that drives the
pretend motors of the simulation; later real ones.

One hand from here on (the owner, 2026-11-21): the flat-fingered one with soft fingertips. Most of its description is
still in the old grip project (`old.toml`); what has moved is `hand/flat/hand.toml`: the measurements the calculations
use, and since 2026-11-22 the motors' strength (`[motors]`: the owner's "stronger hand first"), which `motors.py` puts
over the old project's numbers when its hand is built. `motors.send` also passes on how hard a closing wants the
fingers to stand at their stop (`stop_pull_N`).
