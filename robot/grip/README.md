# grip

Taking things with the hand: one function (`grip.py`; `docs/grip.toml` says it in plain words, and the website shows
that page).

- `grip.py`: `out, note = grip(order, given, sense, note)`. Orders: take, hold, put down. Its own numbers: `grip.toml`.
- `ways.py`: the way of gripping from the thing's measurements and the direction the hand comes from, and the rules on
  measurements. From the side: `narrow`, `heavy`, `thumb_waits`, `squeeze`, `box_place_m`, `box_turn`, `wide_box`.
  From above: `level_pinch`, `level_shape`, `_level` (up to about 45 mm wide: palm level, fingers straight down as a
  wall, the thumb's tip opposite); `level_or_low`, `low_shape`, `_low` (a low thing lying down: the fingertips curled
  and short of their stop, planned for the hand as it presses, the hand turned a little to the thing); `ends_shape`
  (one of the lowest things, under 9 mm: the fingers straight, the whole hand tilted until the thumb's round end
  comes down beside theirs, the thumb's end sweeping the thing along the table to them; it goes through `_level`);
  `_wide_plan`,
  `_span`, `_under` (wider, up to about 110 mm: the thumb a post, the fingers opened wide and curled). `flat_pinch`, `upright_shape`, `_upright`, `firm_pinch`, `firm_shape` were shaped
  round the long thumb of Hands 1 and 2 and are no longer used: to be taken out.
- `closing.py`: closings of grip's own. `Claw`: the old claw, whose fingers now go on closing when they lose the thing. `FingersFirst`: the fingers close and wrap, then the thumb; fingers told fully
  closed are held there as hard as the thumb will press them. `LeanIn`: the level pinch: the thumb leans in until it
  presses as asked, its string keeping its last segment at the planned tilt. `Span`: the wide grip: the hand slides
  until the straight thumb touches, the fingers close and squeeze by their string's pull, the thumb told to lean in
  by what they press. For a low thing it also keeps the hand's tips at a steady height over the table by the
  hand's own joint angles (`_ride`), follows the bent thumb's give with the whole hand (`_follow`), squeezes to the
  lesser of the two sides' press, and holds the hooked tips' strings by what the joints say.
- `levels.py`, `levels.toml`: the three levels a thing's result is reported in (clean, moved on the table, fails).

Never a thing's name. The calculation of where the hand goes, and the closing by feel for everything the rules do not
name, are still the old project's (`robot/bodymap/old.py`).

`network.py`, `network.toml`: the neural network that is to answer as grip does (begun 2026-12-02), with the same
question and answer; trained and tried by `sim/examples.py`, `sim/train.py`, `sim/trynet.py`, `sim/teach.py`. Its weights
are in `data/`.
