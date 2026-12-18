# bodymap

The robot's picture of its own body: if the joints bend like this, where does the fingertip end up, and does the hand fit
round the thing? Grip and stability both need it.

- `reach.py`: how far the fingers reach round a standing thing held against the palm, how much of their press goes into
  the palm, and how hard their tendon must pull to curl that tightly. Plain geometry from `robot/hardware/hand`: the
  first piece that asks the physics engine nothing. `python3 -m unittest robot.bodymap.test_reach`.
- `pinch.py`: the hand's shape for a pinch from above with the thumb's last segment upright against the thing's side
  and the fingertips partway up it; and, for a heavier thing, the shape the thumb settles into when it presses
  (`settle`, `firm`: its middle joint straight), with the row of fingertips level along the thing. Worked out on the
  old hand map (through `old.py`): to be rebuilt from the description alone.
- `old.py`: the old grip project's calculation of where the hand goes, used as it is. It asks the physics engine for
  distances, which nothing in `robot/` should do; it must come to work from `hardware`'s description alone. This is the
  biggest piece of the move.
