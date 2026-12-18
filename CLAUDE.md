# CLAUDE.md

Instructions for AI agents working in this repository. Read this first, then:

- `docs/owner.md`: how the owner works and what they have asked for over the autumn. **A new chat has no memory of the
  earlier ones: that file is it.**
- `docs/plan.toml`: where each part stands, what comes next, the questions waiting for the owner (the website shows it).
- `docs/grip.toml`: how grip works, in the owner's words (the website's "How grip works" page).
- `docs/lessons.md`: what we found out, and the things that bite. Read before changing grip or a run.
- `docs/history.md`: what was decided and built, and why, newest last.
- `docs/log.toml`: every piece of work in a few lines (when it began, what was asked, what came of it) and the hand's
  versions; `docs/checks.toml`: every check of all the things. The website's Timeline shows both.

## What this is

A kitchen robot, built in simulation first. The owner has split the problem in two:

- **Grip**: taking things with the hand.
- **Stability**: holding the hand still, and moving it to a position.

## The folders

```
web/            the website: the one place the owner looks. Everything is reported here first.
robot/          everything that would be on a real robot
  hardware/       the hand and the body: what they are, and the one way to tell the motors what to do
  senses/         what the robot knows about the world and itself
  bodymap/        knowing its own shape: where a fingertip ends up for these joint angles, how far the fingers reach round a thing
  grip/           taking things
  stability/      holding and moving the hand
sim/            everything that reality replaces one day
  physics/        the pretend motors, forces and contacts
  world/          the things by shape and size; later the table and the kitchen
data/           results, films, the owner's own recordings: big and private, not in version control
docs/           the plan and the history
```

**The one rule of the layout** (the owner, 2026-11-21): the code in `robot/` never asks the simulation anything. It
learns about the world only through `robot/senses`, and it moves only through `robot/hardware`. Today the senses read
the simulation directly and the hardware drives pretend motors; later both are real, and nothing else in `robot/`
changes. A sense may be made wrong on purpose (a few millimetres off) in that one place.

## Where the work is today (2026-12-02)

The move has started and is not finished. Order: the website first, then grip, then stability.

- **Grip is one function** (`robot/grip/grip.py`, the design in plain words in `docs/grip.toml`, shown on the website):
  `out, note = grip(order, given, sense, note)`, asked every tick. Three orders from outside: take, hold, put down.
  `given` is the thing as numbers (shape, how it rests, measurements, the weight it is thought to have, the direction the
  hand came from): **never a name, and no rule or number for one thing**. `note` is plain numbers handed back and given
  again; the same question gets the same answer (a test checks it). A neural network is to copy it later. Besides
  what each motor should do, its answer may ask the fingers' strings to pull harder than their place asks
  (`stop_pull_N`, `pull_N`: `robot/hardware/motors.py` sends them on).
- **The hand is Hand 3 since the night of 2026-11-23** (the owner: the thumb as long as the fingers, and strong
  enough to carry a kilogram): `robot/hardware/hand/flat/hand.toml` `[thumb]`, `[motors]`, put over the old
  project's numbers when its hand is built (`robot/hardware/motors.py`). The hand's versions are in `docs/log.toml`.
- **The order of work** (the owner, 2026-11-23): one thing at a time from the top of the grid down, each looked at
  from every side at the moments that matter; better ways of seeing a grip come before more rules; and eyes on the
  goal: every thing gripped, faster (`docs/owner.md`).
- **The ways of gripping, each a rule on measurements** (`robot/grip/ways.py`, numbers in `robot/grip/grip.toml`,
  the closings in `robot/grip/closing.py`):
  - from the side: a narrow standing thing (`ways.narrow`: fingers first, the thumb over them); a heavy one, round
    or a box (`ways.heavy`: drawn against the thumb as a wall, the fingers held at their stop as hard as the thumb
    presses); a box by its side between thumb and fingers (`ways.box_place_m`), pressed harder if it sticks out past
    the fingers (`ways.box_turn`), and pressed by its fingertips' own string where it stands square against fingers
    at their stop (`[side] box_fingers_share`: a stop does not squeeze); a wide box (`ways.wide_box`). Closing:
    `closing.FingersFirst`. A wide round light thing (a toilet roll, a grapefruit): the old claw with one thing put
    right, fingers that lose the thing go on closing (`closing.Claw`).
  - from above, up to about 45 mm wide: the level pinch (`ways.level_pinch`, `ways._level`, the shape
    `robot/bodymap/pinch.py` `level`): palm level, fingers straight down at their stop as a wall, the thumb's tip
    opposite. Closing: `closing.LeanIn`. It feels its way in three small things (2026-12-01, `docs/lessons.md`):
    an end that touches early, or on the side that is not the hand's lowest, has come down on the thing, and the
    hand lifts (on its way in: straight up until that end feels nothing), steps aside and comes down again
    (`LeanIn._land`, `grip._aside`, `[level] probe_…`, `[take] aside_…`); the hand sinks as the thumb leans in, so that the
    fingertips' ends reach the table (`ride_take`); and it rises as the thumb opens to let go (`_leave_level`).
    Against upright sides the thumb is swung at least 10 degrees (`[level] square_swing_deg`): pressed, its point
    gives way along the arc it leans on, and with its face square to a wide thing that arc is 44 degrees off
    square (`docs/lessons.md`, "About the toothpaste box").
  - from above, wider, up to about 110 mm: the wide grip (`ways._wide_plan`, `ways._span`, `[span]` in grip.toml):
    the thumb straight down as a post, the fingers opened wide and curled (their tips no further down an upright
    side than the fingertip is long); the hand slides to the thing, the fingers
    squeeze by their string's pull. Closing: `closing.Span`. Where the hand goes is the old calculation's wide
    pinch, asked with the fingers curled.
  - from above, a low thing lying down (a marker, a grape, a table knife: where straight fingers would put the
    thumb's point over its middle or at its top): the fingertips curled and a few degrees short of their stop, the
    bent thumb standing still; the shape planned for the hand as it presses (`ways.level_or_low`, `low_shape`,
    `_low`, `[low]` in grip.toml; `pinch.level(..., settled, base, hooked)`), the hand turned 5 degrees to the
    thing. Closing: `closing.Span` with its additions for this (`_ride`, `_follow`, `both`, the strings held by the
    joints). **Read `docs/lessons.md`, "About thin things lying down", before touching it**: it says how this hand
    is built (three strings for the fingers' twelve joints) and what each trace showed.
  - from above, one of the lowest things (under 9 mm high: a chocolate button): the very ends of the thumb and
    the fingertips. The fingers straight at their stop, the whole hand tilted about the row of fingertips, its
    wrist's side lower, until the thumb's round end comes down to the table beside theirs; the thumb's end sweeps
    the thing along the table to them (`ways.ends_shape`, `_level` with `rest_mm`, `[ends]` in grip.toml; the
    shape by `pinch.ends`, which works out where each end really meets the thing). Closing: `closing.LeanIn` with
    `ride`. **It lifts nothing with the simulation's skin as it is** (too soft: `docs/lessons.md`, "About the
    lowest things"; a question for the owner in `docs/plan.toml`).
  - the pinches shaped round the long thumb (`ways.flat_pinch`, `firm_pinch`, `_upright`, `pinch.upright`, `firm`)
    are still in the files, unused: to be taken out.
- **Three kinds of thing** (the owner, 2026-12-01, `docs/owner.md`): taken with one hand straight off the table
  (44 things: the work now); drawn to the table's edge and taken from below, not built (a chopstick, a stick of
  gum, a book, a table knife, a chocolate button, a grape: `later = "edge"` in `sim/world/things.toml`, shown
  apart on the website, not counted, no work on them); too big for one hand (two hands, later, not thought about).
- **Where it stands**: all 44 pass every try (2026-12-02: 42 clean, a tape roll on its edge and a big bottle moved
  on the table). A bread loaf and a food box pass, but the thumb holds them
  by the top edge and a heavier one slips (`docs/lessons.md`, "About a high wide box from above"). A marker and a
  grape pass but roll away when let go. The owner wants the hand to feel its way to a
  thing that stands a little off (`docs/owner.md`): a first piece, the wall of fingers going to the thing first, is
  built and switched off (`[level] wall_first`).
- **The function has to bear a rough world: goal 1 since 2026-12-17** (the owner; `docs/owner.md`). `sim/rough.py`
  makes the wrist, the motors, the senses and the thing a little wrong (`sim/rough.toml`: each trouble one pass of
  88 tries, about 4 minutes; `--set fragile` 36 runs; the page In a rough world). Everything at once: 82 of 88 tries
  (69 before the first evening). Left: the pinch of a small light thing between the thumb's tip and one fingertip
  when the thumb's motors stand a degree or two off (`docs/lessons.md`, "About a rough world"). The networks wait,
  and were taught from the function as it was before.
- **The neural network that copies grip is begun** (the owner, 2026-12-02: "Network now", the grip as it is, not
  simplified first): `robot/grip/network.py` (`out, note = network(order, given, sense, note)`, the same question
  and answer as grip; numbers in `network.toml`; its note is only the order's clock, where the thing was first
  seen and its own last answer), taught from `data/grip/examples/` (`sim/examples.py`), fitted with **PyTorch in
  this project's own `.venv`** (`sim/fit.py`, run by `sim/train.py`; installed on the owner's word, who wants
  ordinary tools used and not rebuilt: `docs/owner.md`), tried in grip's place (`sim/trynet.py`, and
  `sim/check.py --by network` for the website's results and films), taught in turns with grip saying beside it
  what it would do (`sim/teach.py`). **Tested on 17 things in between** that it is never trained on
  (`sim/world/between.toml`, `--set between`). After two turns (the network kept): a half of the tries, 14 of the 44 things every try, 324 of 616
  tries; the 17 in between 4 every try, 109 of 238. A third turn makes it worse, cause not found; `sim/fit.py`
  counted the rare answer "done" 450 times a motor until noon on 2026-12-03 (put right; the network shown was
  taught before that and not again: `docs/lessons.md`). **Read `docs/lessons.md`, "About the network that copies grip", first**, and when reporting say apart:
  the things it was taught, the tries kept out, the things in between. **The wrist's step is bounded** in what it
  is taught and what it may say (`network.toml [limit]`): the first night's turns taught it to jump and spoilt it
  (320 tries of 616, then 167, 23). `sim/teach.py` keeps every turn's network and puts the best back. Six turns
  were started again at 00:06 on 2026-12-03 (`data/grip/network/night.log`, `turns.json`). Grip itself stays what the check checks; **it cannot
  lift two of the 17 in-between things** (lying, about 50 mm wide: a gap between its pinch and its wide grip).
- **Grip keeps nothing inside, but its note is its memory** (2026-12-03, `docs/lessons.md`, "About what the function
  remembers"): the plan, the step and its clock, the path, the closing's 40 to 70 entries. The network above is not
  given that note. The owner, the same day: **the network is to be asked and to answer exactly what the function
  does, the note too** (and, apart from that, wishes the function needed no memory: not decided, not begun).
  `robot/grip/twin.py` (`out, note = twin(order, given, sense, note)`, numbers in `twin.toml`) is that network: the
  note as one row of 218 numbers, laid out and taught by `sim/twin.py` (`notes`: grip asked again every recorded
  moment, without the simulation, and the moments just after a change its note missed; `tables`; `fit`
  (`sim/twinfit.py`); `off`; `try`), everything in `data/grip/network/twin/`. It is two networks (the first
  decides the note's yes-or-no entries, words and clocks, each as a choice among the few values seen:
  `robot/grip/decide.py`, taught with the moments of change shown often, `python sim/twin.py fit first`, a minute;
  the second, told that, answers the motors and the numbers). **It is taught by leading** (the owner, the night of
  2026-12-03): `python sim/twinteach.py teach --turns N` puts it in charge of the hand with its own notebook, asks the
  function at every tick what it would do with that notebook, fits both networks on everything and tries it alone
  (`kinds`, `back`, `lead`, `try` are its parts; numbers in `twin.toml [teach]`; each turn's networks kept, the best
  put back, `turns.json` says where each stands; 35 to 65 minutes a turn). **The night of 2026-12-03 (eight turns,
  23:43 to 05:35) made it worse after every turn** (alone, of 616 tries: 2 passed and 76 lifted before, at most 4
  and 12 after): 118 of the notebook's 144 numbers are written at a few moments and then only carried, the network
  wears them away a little every tick, and the function, asked with that notebook, believes it. **Do not run
  `teach` again as it is.** The networks in place are the ones from before the night (`*_turn0`), every turn's kept
  beside them (24 GB in that folder). The owner does not want the function rewritten
  (2026-12-04, `docs/owner.md`): small networks are to take its place piece by piece, each first matched exactly to
  its piece. Much of the notebook is not memory (the plan, made at the first tick and never changed; each closing's
  fixed settings, copied in with its state): handing those in at every tick needs no rewrite. Of its 274 numbers only 66 are memory (2026-12-04, `sim/notebook.py`); proposed: a network that moves the hand, one that decides when a step ends, one that makes the plan, the mover first.
  **The mover is built** (2026-12-05, `robot/grip/mover.py`, numbers in `mover.toml`): the function runs every tick and
  keeps its notebook; the mover is told that notebook as it leaves the tick, without what the function told the hand
  (`mover.TOLD`), with where the wrist was told to be seen from the plan's places and its own last answer, and answers
  the motors; the function says when an order is done. `python sim/mover.py tables | same | fit | off | try | beside`
  (tables from the twin's, seconds; fitting 40 s), `python sim/practice.py look` (teaching it by doing, a short look of about 40 minutes; 2026-12-17: it made it worse, `docs/lessons.md`), `python sim/check.py --by mover [--set between]` for the website
  (the Grip page's third way, `#mover`). Taught only by watching: 462 of 616 tries, 22 things every try; the small
  pinch from above and the heavy grip fail. Made-up shifted moments made it worse (`[shift] copies = 0`). **Read
  `docs/lessons.md`, "About the mover", first.** Next, asked in `docs/plan.toml`: teaching it by doing. **Read `docs/lessons.md`, "About
  the network that answers the notebook too" and under it "What the night of leading showed", before touching it**;
  where it stands is in `docs/plan.toml`. It is not on the website's switch.
- **Reading a run instead of watching it** (`sim/story.py`): every contact between hand and thing, every 20 ms,
  told as events in plain words and the hold in numbers, with a force drawing. The check stores each filmed run's
  story; the website shows it under the film. Use it before any film: it is what found every fault of the night.
- **Inside, it still leans on the old grip project** `/Users/oloftingskull/Eget/hand-sim` (`old.toml` says where; read
  its `CLAUDE.md` before touching it, and change nothing there): its closing by feel and its calculation of where the
  hand goes (`robot/bodymap/old.py`, with the old default numbers), and its simulated hand, table and things
  (`sim/physics/old.py`). Each bridge says what must replace it.
- **The things are a designed set** (`sim/world/things.toml`): 50, one or two of every kind and size
  (`sim/world/groups.toml`: the owner's sorting). Names are labels for people. The old 81 things and their results are
  the website's archive (`python3 web/import_handsim.py` brings them in; it runs no simulation).
- **A run** (`sim/run.py`): the set-up (the thing, the hand's start place, where to put it: given, not grip's choice),
  the outside's part (lifting and carrying while it says "hold"), the measuring and the old project's judging.
  **The check** (`python3 sim/check.py [things] [--workers N] [--no-film]`): every thing seen exactly and 5 mm off each
  way, put down in two places (14 runs: nothing random, the same try always goes the same way), and filmed: one run of
  a thing that passes every try, every one of the 14 of a thing that fails any (the owner, 2026-11-30; each with its
  story; `--every-try` films them all of a thing that passes too), none where there is no way of gripping; it writes
  `data/grip/results.json` and `data/grip/new/*.mp4`, which the website shows (a try's mark is a button there).
  About 25 minutes for all 50 on 6 processes, and half a minute more for each thing that fails. **Change no code or config under `robot/` or
  `sim/` while it runs.**
- **The simulated joints stop firmly at their stops since 2026-12-02** (`sim/physics/physics.toml` `[stops]`):
  the engine had made every end stop a spring (a finger held at its stop stood 2.5 degrees past it, a fingertip
  bent 9 degrees backwards under 2 N), and several grips leant on that without anyone knowing. **A stop holds a
  place; only a string that still has travel presses, and only a string presses several fingers alike**
  (`docs/lessons.md`, "About the joints' end stops"). Where a joint stands under 0 or over its stop in a trace, a
  stop is giving way.
- **The simulated skin sinks 1 to 2 mm since 2026-12-01** (the owner, pressing their own fingertip):
  `sim/physics/physics.toml` `[skin]`, put over the old project's softer guess. Sinking in holds nothing here: the
  skin is a spring between rigid shapes, it does not fold round an edge (`docs/lessons.md`, "About the skin"). A
  hold that rests on an edge or a corner is a fault of the grip; find it with `sim/trace.py --touches`.
- **The chocolate button is set aside** (the owner, 2026-11-30: they cannot pick it up with their own fingers
  either). It stays in the set; no work on it.
- **A chopstick, a stick of gum and a book get a wholly new grip, not built** (the owner, 2026-12-01): drawn along
  the table to its edge, round the other things on it, and taken from below; a book along its shortest side. Not
  the focus now: ask before starting it, and do no more work on taking these three straight off the table. The
  simulation has no table edge and no second thing on the table yet (`docs/owner.md`, `docs/grip.toml`).
- **Stability still lives in** `/Users/oloftingskull/Eget/takrobot-sim` (Rust and Python), untouched.

## The website

```bash
python3 web/server.py
```

http://localhost:8780 (this computer, and since 2026-12-03 the owner's own devices on Tailscale, for the phone:
the same port on this computer's Tailscale address, which the server only asks for, `web/site.toml` `tailscale`; it
does not listen on the home network, and nothing in Tailscale is changed. It runs for as long as that command does,
so check that it is up when you start, and start it if not). The pages: the front (Grip, Stability, the design, what waits for the owner); the Timeline
(`docs/log.toml`, `docs/checks.toml`, and where each piece of work's time went: `web/worklog.py` measures it from the
chat program's own record under `~/.claude/projects/`, the owner asked for it on 2026-11-23); Grip (the
designed things in a grid by shape, proportions, how they rest, and size, a level and a film each; **a switch at
the top between the ways of gripping**, the function, the network and the mover, each with its own grid and films and the
things in between under it: the owner, 2026-12-02, `web/status.py` `WAYS`, the pages `#grip`, `#net` and `#mover`); "How grip works"
(`docs/grip.toml`); "How it is built" (the owner, 2026-12-03: for the function and each network every value that
goes in and comes out, sorted and counted by kind, each network's size, the function as a machine (the three orders' steps, each with the decision that ends it, coloured by what makes it, and the four closings with their own steps: `inside.flow`), and at the
top one tick drawn with lines: where what it is asked comes from, what it goes through, what comes back the next tick;
under it what the notebook holds, every entry sorted by how it changes and in plain words (`python sim/notebook.py`, half a minute, writes `data/grip/notebook.json` from the recorded notebooks; `inside.holds`, `GROUP_WORDS`, `TOLD`; run it again after grip changes); further down everything in the notebook that is not an ordinary number, each with the answers it may have (`inside.WORDS`, `VALUES`: a new word in the notebook gets its plain words there);
`web/inside.py` lists it, `web/test_inside.py` checks it against the trained networks; a new network gets its map
there, and every value plain words, never its name in the code); the Archive (the old 81 things); Stability; the owner's page (the questions). They show
`docs/plan.toml`, `docs/grip.toml` and `data/`, built afresh on every request, so an edit shows at once
(`web/status.py` builds it, `web/page/` draws it). The owner cannot answer on the page yet: answers come in the chat.

- A result the owner should know about goes on the website, not only in the chat.
- The words on the site are the owner's words: what a person watching would see. Never a name from the code.
- **Little text, one title a page** (the owner, 2026-11-23): no small label above a title, no subtitle under it, no
  paragraph that a number or a mark made from data could replace. Only what will be kept true stays on the site: a
  question comes off "For you" the moment it is answered, also in passing. "How grip works" is the documentation
  and may be long.
- The Grip page says in a few lines what it does not show and what the simulation leaves out.
- The Timeline is one unbroken line down the middle, newest at the top, with ticks and small boxes beside it (the
  owner's design, `docs/owner.md`): never rows, cards, a table or totals.

## How to do the usual things

- **Try a change to grip on a few things**: `python3 sim/check.py "salt shaker" "wine bottle"` (14 runs and a film each,
  about a minute a thing), then look at them on the website. Every thing: `python3 sim/check.py --workers 6`, about 25
  minutes; fine by day, but not while the owner is doing something heavy.
- **Look closely at a run**: `python3 sim/look.py "salt shaker" 2.6 4.4 6.5` writes stills at those seconds from four
  sides (the side, behind the fingers, straight above, the front where the thumb shows) to `data/grip/looks/`, drawn
  without perspective and without glare from above (the owner, 2026-11-21).
- **Read a run** before looking at it: a scratch script that gives `sim.run.run` the `frame` of a `sim.story.Story`
  and prints `tell()` (events, the hold in numbers) and, with `sim.story.draw`, the force drawing. A sentence there
  ("the thumb presses 36 mm up its 36 mm, pointing 11 degrees down") says what many films do not.
- **A thing with no way of gripping yet: lift it a little first** (the owner, 2026-11-24):
  `python sim/lift.py "chocolate button"` takes it and raises it 2 cm, seen exactly and 5 mm off each way (7 tries,
  about a minute), and says for each how far it rose and who pressed where, how hard and which way at the moment
  that decided it. `--set ends.press_deg=3` changes a number of grip.toml for that try only, `--sim
  hand.soft_pads.solref=[0.004,1.0]` a number of the simulation (an experiment, never a result). One change at a
  time, read each loss, then `sim/trace.py` for the ticks round it.
- **A thing with no way of gripping, for the owner to look at**: `python sim/beside.py` draws every such thing
  beside the open hand, from four sides and to scale, as the hand would take the nearest thing it does have a way
  for (one measurement changed; the words under the picture say which). The website shows it on the thing's page.
  Run it again after a change to the ways or to the things.
- **Try a rule on the same shape at other weights and widths** before believing it: a scratch script that calls
  `sim.run.run` with the thing's `weight_g` or `size_mm` changed, all 14 placements. One thing at 14 of 14 can be luck.
  And **one change at a time**: five changes at once took a thing from 14 to 7, and only apart did they show which
  two helped.
- **Look at a run yourself**: stills from its film, for example
  `ffmpeg -i data/grip/new/can.mp4 -vf "fps=1,scale=320:-1,tile=5x2" -frames:v 1 <scratch>/can.png`, then read the
  picture. The film's corner says which order is being carried out.
- **A rule for a kind of thing**: a `[[rule]]` in `docs/grip.toml` first (the owner reads it on the website), then an if
  on the measurements in `robot/grip/ways.py` or `robot/grip/grip.py`, its numbers in `robot/grip/grip.toml`. Never on a
  name. Calculate it first: `robot/bodymap/reach.py` is the map of how far the fingers get round a thing.
- **Look inside a run** when a film and its story do not say why: `python sim/trace.py "table knife" 2.2 6.0` prints,
  tick by tick, what the hand is told beside what every joint on both sides really does, where each side stands
  against the thing, what it feels and how the thing has moved; `python sim/trace.py "marker" --touches 4.9 5.3`
  prints every contact at those seconds (the file's top says the rest). What the hand feels can be its own fingers,
  or the table.
- **The network**: `python sim/examples.py` records grip's own tries (once, and again whenever grip or the things
  change: the old examples are then of another grip); `python sim/train.py` trains on everything recorded;
  `python sim/trynet.py [things]` runs the 14 tries with the network in grip's place; `python sim/teach.py --turns N`
  does N turns of teaching (each: the network in charge with grip beside it, train, try; half an hour and more).
  `python sim/check.py --by network [--set between]` writes the network's own results and films for the website's
  switch. **Its size is found by growing it, not by guessing** (the owner, 2026-12-03): `python sim/grow.py` begins
  with two small layers, trains until flat, widens or deepens without changing an answer, trains again
  (`sim/grow.toml`, `sim/growfit.py`; `--small` is a minute's rehearsal), on the function's own tries only, and
  writes `data/grip/network/grow/grow.json`: the miss at each size and, for some, the tries passed in charge. It
  does not touch the network the website shows. Run on the night of 2026-12-03 (36 minutes): size buys little,
  the miss is at the ticks where grip starts a new step (`docs/lessons.md`); "How grip works" draws it. What it measured is in `data/grip/network/` and on "How grip works". Do not edit `robot/grip/network.py`
  or anything under `robot/` or `sim/` while a night of teaching runs.
- **A new thing, or the hand coming from the other direction**: `sim/world/things.toml`. The website sorts it by itself.
- **The sorting or the size limits**: `sim/world/groups.toml`. **The five levels' limits**: `robot/grip/levels.toml`.
- **A question for the owner**: a `[[question]]` in `docs/plan.toml`, in plain words, with why it matters. Take it out
  when it is answered, and write the answer where it belongs (`docs/owner.md`, `docs/history.md`).
- **The old 81 things on the Archive page**: `python3 web/import_handsim.py` (no simulation; it copies their last
  results and films into `data/`).
- **`data/` is not in version control.** On a fresh copy of the repository, run the import and the check to fill it.

## How to report to the owner

The owner does not read the code. They say what to do and read a report (2026-11-21, after asking three times):

- **The big picture and a conclusion first.** What it adds up to, in two or three sentences.
- **Plain physical words**: what the hand and the thing do. Never a code name, a switch's name or a coined word.
- **Few points.** No list of what was tried; one line on what did not work.
- **Things by the owner's sorting** (`sim/world/groups.toml`): cylinder, cuboid or sphere; flat or thin, long or
  proportional; standing or lying; then a size ("a medium long cylinder, lying"). A name like "cucumber" is only a
  label for one thing. In the five levels (clean, moved on the table, done untidily, lifted, fails; the
  third and fourth since 2026-12-03: every try gets the thing lifted and set down near its place but some break a
  rule on the way, or every try gets it off the table but one does not finish; `robot/grip/levels.py` `did`,
  `lifted`; on the website green, yellow-green, yellow, orange, red, each with its own shape). Never lead with "N of 81 at 14 of 14".
- The chat reply after a piece of work is short: what changed, what it means, what comes next. The detail is on the
  website.

## Language

Answer the owner in English (asked 2026-10-28). The owner mostly sends Swedish voice notes, transcribed automatically
and full of errors: interpret the meaning, ask only when it matters. Everything in the repository is in English.

## Hard rules

- **The owner's computer runs hot**: at most 6 worker processes; long runs only at night and only when asked.
- **Every number in a config file**, tagged (`GUESS`, `SIM`, `PHYSICS`, …). Nothing physical is hard-coded.
- **Deterministic**: no wall-clock time in a simulation, randomness only from a seeded config value.
- **No GUI windows** while the owner may be using the computer; pictures and films are made off-screen.
- **MuJoCo 3.3.2.** Do not upgrade. Download nothing without the owner's OK; **but ask for an ordinary tool at once**
  rather than build round it (the owner, 2026-12-02, about PyTorch).
- **Be honest about what the simulation does not capture**, on the website and in every report.
- **Do not commit unless the owner asks.** Never push without being asked.
- The owner's recordings are private and stay on this computer, in `data/`. Their Tailscale setup stays untouched.
- A grip is judged against a person's hand: the thumb never backwards, the inside faces press, from above is a pinch,
  long things stay straight.

## Verify before saying "done"

```bash
/Users/oloftingskull/Eget/hand-sim/.venv/bin/python -m unittest discover -p "test_*.py"
```

(That Python has the physics engine; with plain `python3` the grip tests are skipped.) After a change to grip, run the
check on the things it may affect and compare with their last result on the website. And in a rough world:
`python sim/rough.py all` (88 tries), or `--set fragile` between changes; a change that helps there must leave the
exact check of every thing as it was (`python3 sim/check.py --no-film`, 9 minutes). Then look at the pages the change
touches, at desktop and phone width, and at the films: a run is good only if it looks like a person's hand doing it.

## Handover at the end of every session

Update `docs/log.toml` (an entry when a piece of work begins, with the clock time of the owner's message; its result
when it is reported), `docs/plan.toml` (the website shows it), `docs/history.md`, `docs/lessons.md`, `docs/grip.toml` if the design
moved, `docs/owner.md` if the owner said something that will still hold next month, and this file if the layout, the
commands or the rules changed, so that the next chat can start from the repository alone.
