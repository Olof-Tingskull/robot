# History

What was done and decided, in the order it happened (the newest at the bottom). Plain words; the why with each decision.

## 2026-11-21: this repository, its layout, and the website's first version

**Why.** The owner could no longer follow the reports from the grip work: too many details in words that only mean
something with the code open, no big picture, no conclusion, and 81 things under 81 names. They made this folder and
asked for one website that everything goes through, and for the things to be grouped by shape and size.

**Decided with the owner.**

- Two problems: Grip (taking things) and Stability (holding and moving the hand).
- The layout in `CLAUDE.md`: `web`, `robot` (hardware, senses, bodymap, grip, stability), `sim` (physics, world),
  `data`, `docs`. Hardware was first at the top, then inside `robot` (the owner: one folder less at the top; grip tells
  the motors what to do through it).
- The rule: the robot's code learns about the world only through its senses, which today read the simulation directly.
- The website first, then move grip, then stability. The old projects stay untouched until a move is finished.

**Built.**

- The website (`web/`): front page, Grip with every group, a page per group with a film per thing, Stability, and the
  owner's questions. http://localhost:8780.
- The groups (`sim/world/groups.toml`), first by my own guess (seven shapes such as "long, lying" and "round,
  standing"), then the same day **the owner's sorting, which is the one that stands**: three basic shapes (cylinder,
  cuboid, sphere); proportions as a label (flat or thin, long, proportional); standing or lying where it makes a
  difference (not for a proportional cuboid, never for a sphere); then a size. The owner: only the three shapes are
  objective; thin and long are labels to be defined; a name like "cucumber" is a label for one thing, and a fork and a
  chopstick as two different things only confuse. Every combination is shown, so that what is not covered can be seen.
  What I had to define, as guesses for the owner to change: "long" is at least twice as long as wide and "flat" or
  "thin" at most half (the stronger one counts when both); a cylinder is "lying" on its round side, where it rolls,
  also a flat one; four sizes by the middle one of a thing's three measurements, with limits at 20, 40 and 80 mm.
- The three levels (`robot/grip/levels.toml`): clean, moved on the table (pushed more than 1 cm while the hand closes,
  or ending more than 1 cm from where it was set down), fails. By the worst of a thing's 14 tries.
- The grip results brought in from hand-sim as they stood (`web/import_handsim.py`): each thing's best grip, checked on
  20 and 21 November with the flat-fingered hand.

**What it showed.** 32 of the 81 things are clean, 44 are moved on the table, 5 fail (chopstick, phone, matchbox,
orange, bell pepper). Being pushed while the hand closes is the common problem, not only for medium long cylinders
lying down (4 to 6 cm): jars and bottles are pushed 1 to 3 cm, and every middle-sized fruit is moved. Four of the 14
combinations have no thing at all: a flat cylinder on its edge, a proportional cylinder lying, a thin cuboid standing on
its edge, a flattened sphere.

**Not done that morning.** Nothing of the grip code had moved; the films of the old things are from the morning of 20
November; the owner cannot answer the questions on the website yet.

## 2026-11-21, later: grip as one function, and a designed set of things

**Why.** The owner wanted to understand how gripping works and to be its architect again. Their design: one function
that is asked every tick, given the thing as numbers and what the hand feels, answering the next small move and "done";
no hidden state; later a neural network copies it and is fine-tuned in the simulation. No names in it: "the more we put
in as numbers, the more we can try things it was never built for".

**Decided with the owner.**

- Three orders from outside: take (move in and close: they belong together), hold (grip does not move the hand; another
  system lifts and carries), put down (set down, let go, back out).
- Where the hand starts, and whether it comes from above or the side, is part of a run's set-up, like the table. Grip
  should cope with a start that is a little off.
- What I called memory is fine as inputs worked out from the past by simple helpers.
- A designed set of things instead of the 81: one or two per kind and size, spread out; names welcome as labels.
- One hand: the flat-fingered one with soft tips.
- The owner accepted that the first version would be worse than the old results.

**Built.**

- `robot/grip/grip.py`: `out, note = grip(order, given, sense, note)`. The note is plain numbers handed back and given
  again, so the same question gets the same answer (tested). `robot/grip/ways.py` picks the way of gripping from the
  measurements and the direction. Inside, the closing by feel and the calculation of where the hand goes are still the
  old project's, with its standard numbers (`robot/bodymap/old.py`).
- `robot/senses/senses.py` (in) and `robot/hardware/motors.py` (out): the only two doors between `robot/` and the
  simulation.
- `sim/world/things.toml`: 50 designed things covering all 14 kinds. `sim/run.py`: one run. `sim/check.py`: every thing
  14 times and one film. `sim/physics/old.py`: the old project's simulation, used as it is.
- The website: the 50 things in the grid with a film each, "How grip works" (the design, and what is not built), the old
  81 things as an archive.

**What it showed.**

- The new function gives the same numbers as the old project's own trial when both use the same standard grip (eight
  things compared, to a tenth of a millimetre on most): the rebuild changed the form, not the behaviour.
- With standard numbers only, 9 of the 50 things pass all 14 runs (3 clean: toilet roll, matchbox, macaron; 6 moved on
  the table: can, carrot, cork on its side, gherkin, cherry tomato, egg). 41 fail. **The old results (76 of 81) leaned
  on the numbers searched for each thing far more than was clear.**
- Seen in the films: the hand closes past a narrow standing thing (salt shaker) and lifts without it; a can taken round
  its side looks right.
- Two things found on the way: a wrist told where to be once a tick (10 ms) jumped 2 mm at a time and shook a can out
  of the hand, so the simulation now moves it smoothly through the tick; and the old calculation remembers its work by
  a thing's name, so grip labels a thing by its measurements (a marker was once worked out against the can before it).

**Not done.** Grip still knows the thing has touched the table from the simulation, does not use how the hand moves
while holding, lets go by simply opening (the 20 November gentle letting go was by rules for named fruit and is not
carried over), and is told the true weight. A start place that is a little off is not tried (the thing seen 5 mm off
is). Seven things have no way of gripping worked out at all. Nothing is committed.

## 2026-11-21, evening: the notes made complete for a new chat

The owner asked for everything to be documented so that a new chat can start in this folder. Added: `docs/owner.md`
(what the owner has asked for over the autumn, carried over from the earlier chats' memory, which a new chat does not
have), `docs/lessons.md` (what we found, and the things that bite), a how-to section and a reading list in `CLAUDE.md`,
`README.md`. Every command the notes name was run.

Open, waiting for the owner (the website's "For you" page): whether "How grip works" is how they see it; whether the 50
things are the right set; which kind to fix first (suggested: tall standing things); whether to commit.

## 2026-11-21, night: the first kind, tall standing things taken from the side

**Why.** The owner's plan from here: make grip work kind by kind with rules on measurements, starting with tall
standing things (salt shaker, bottles); look at the films, calculate, change, check the kind, check everything, update
the website and the notes, stop and report.

**What was wrong, seen in the films and inside the runs.**

- The narrow one (a small long cylinder, standing): thumb and fingers closed together, the fingers stopped on the
  thumb, and the hand made a ring wider than the thing. What it felt was its own fingers.
- The heavy medium one (a 76 mm bottle of 1200 g): gripped in a way that looks right, but every finger pushes it
  towards the wrist and only the weak thumb pushes back; when it left the table the thumb gave way and the bottle
  slid 15 mm and leaned 9 degrees.

**Calculated first** (`robot/bodymap/reach.py`, plain geometry from the hand's measurements): how far round a thing of
each width the fingers reach, how much of their last segment's press goes into the palm, and how hard their tendon
must pull against the joints' own springs to curl that tightly. From that, two rules on measurements
(`robot/grip/ways.py`, numbers in `robot/grip/grip.toml`, in plain words on the website's "How grip works"):

- **Narrow** (the fingertips come round to the front: up to about 50 mm): the fingers close first and pull hard
  enough to curl tightly; the thumb comes down over them; letting go, the thumb lifts off first.
- **Heavy and round** (more than the thumb can press its half of, about 430 g, and narrow enough for the fingers to
  press it into the palm, about 78 mm): the fingers close first and draw it in against the thumb standing at the end
  of its travel; the outer joints pull by its weight; then the thumb closes round the front.

The closing for both is grip's own (`robot/grip/closing.py`), the first that is not the old project's.

**What it showed** (the check of all 50, 14 tries each): the small long standing cylinder 0 → 14, the small long
standing cuboid 0 → 14, the 76 mm bottle 0 → 14. The other 47 things are number for number as before. 12 things now
pass every time (9 before): 4 clean, 8 moved on the table, 38 fail. A narrow jar that is not in the set (40 mm, 120 g)
is taken too (a test).

**Not solved, and why.** The 90 mm bottle of 1000 g: the fingers only just get past its far side and lever it out of
the palm; standing it nearer the wrist leaves the thumb no way in. Heavy tall boxes: closing the fingers first made
them worse (milk carton 8 → 0, pasta box 10 → 2), so the heavy rule is for round things and boxes are as they were.
The very small long standing cylinder (lip balm) is pinched from above: another kind.

**Found on the way.** The notes said grip counts on a friction of 0.6; it counts on 0.8, and the simulated hand has
0.8 against every thing. Corrected in `docs/lessons.md`.

**Open, waiting for the owner.** Which kind next (suggested: boxes); whether 1 cm of sliding on the table while the
hand draws a thing in is acceptable; the three earlier questions. Nothing is committed.

**Later the same night.** The owner saw a picture taken from straight above: all white. The scene's two lamps both
shine straight back off the table at a camera that looks down. `sim/look.py` (stills of a run from four sides) now
dims them for such a picture (`sim/film.py` `picture`, `[film] light_max`). The films are as they were.

## 2026-11-22, early: standing boxes taken from the side, and the thumb as a wall

**The owner's answers** (21 November, late): about 1 cm of sliding on the table while the hand draws a thing in is
accepted (the limit for "clean" went from 10 to 12 mm); no committing for now; "you choose" the next kind. Chosen:
boxes, starting with the standing ones taken from the side.

**What was wrong.**

- The old calculation stands every thing in the hand as if it were round, by how far it sticks out of the palm. An
  oblong box was put too far out on the fingers (pasta box 17 mm, cereal box 65 mm) and shoved or pushed over.
- A box wider than 48 mm does not stand square between the thumb and the folded fingers: the fingers go round its far
  corner and push it onto the thumb, and the pressing thumb gives way when the box is lifted (as with the bottle).

**The rules now** (`robot/grip/ways.py`; in plain words on "How grip works"):

- A box from the side is taken across its narrower side and stood in the hand by that side (`box_place_m`).
- A wide box, and a heavy round thing of any width: the hand first slides along its fingers until the standing thumb
  feels the thing (grip's new "meet" step), the fingers close first and draw the thing against the thumb, then the
  thumb closes. A wall presses nothing by itself: all of a heavy round thing's squeeze is asked of the fingers and
  the palm, and only where the fingers press into the palm.

**What it showed** (all 50, 14 tries each): tea box 12 → 14, pasta box 10 → 14, milk carton 8 → 14, all clean; the
wine bottle still 14 and pushed 8 mm instead of 12; the 90 mm bottle 0 → 11; the cereal box is lifted now but turns
nose down in every try. The other 44 things are number for number as before. 15 pass every time: 12 clean, 3 moved on
the table, 35 fail. The heavy rule was tried on the 76 mm bottle at 450, 500, 700, 900, 1050, 1200 and 1500 g: all 14
at every weight (its first form failed at 700 to 1050 g; `docs/lessons.md`).

**For looking and for the owner's questions.** `sim/look.py` draws its stills without perspective (the owner: things
should not get smaller, and the fingers were hidden behind a tall thing seen from above). The website now says what
the 14 tries are (the same thing, standing exactly where the hand believes or 5 mm off in six directions, set down in
two places; nothing random) and shows, on each thing's page, which of the 14 pass (`tries` in `data/grip/results.json`,
in the hand's own directions).

**Not solved.** The 90 mm bottle (11 of 14), the cereal box, and every box that is not standing and taken from the
side. Nothing is committed.

## 2026-11-22, later: small standing things pinched from above (half solved)

**The owner** had no time for questions and said to keep working. Chosen, as suggested: small standing things pinched
from above.

**What was wrong, seen in the stills and inside the runs.** The thumb is 3 cm longer than the fingers, so the palm
tilts and the fingers lean 35 to 45 degrees: a ramp leaning away from the thing, of which only a fingertip's lower
edge touches. The old pinch puts that edge level with the thumb's tip. A standing thing was held at two points,
turned between them and lay back against the ramp (20 to 30 degrees), and fell when set down; low ones were tipped
onto the ramp as the pinch closed.

**Calculated first** (`robot/bodymap/pinch.py`, on the old hand map): on a 16 mm thing the fingertip's edge was 4 mm
below where the thumb's flat face ends. With the thumb swung square to the fingertips and leaning in from the palm as
far as still leaves 10 mm of opening each side, and the hand turned so that the thumb's last segment points straight
down, the edge is 8 mm up that 37 mm face: a flat face and an edge opposite it.

**What the runs then showed.** The shape alone was not enough: squeezing by curling the thumb turns its last segment
(two joints on one string) and the thing with it. Squeezing by leaning the whole thumb in at its root holds: the
cork went from 0 to 14 at once. The rule (`ways.tall_pinch`) is for standing things tall enough for the thumb's
face to stand clear of the table (about 24 mm) and light enough for the lean's 0.2 N (about 33 g). The closing is
the old pinch, told to say "holds it" when the thumb has leant in (`closing.LeanIn`).

**The check of all 50**: cork 0 → 14, matchbox on its edge 0 → 12, lipstick box 0 → 9, lip balm 0 → 7. The other 46
things are number for number as before. 16 pass every time: 13 clean, 3 moved on the table, 34 fail. A peg not in the
set (22 mm, 8 g) is taken, carried and set down standing (a test).

**Not solved, and why.** The thin ones (16 and 18 mm, 15 and 20 g) when the hand is 5 mm off: the side that touches
first tips them, and the lean presses barely enough. Everything tried to press harder or more evenly made something
else worse (`docs/lessons.md`). The low things (thimble, dice, stock cube, tea light): the thumb's face cannot stand
beside them; they are as before. Nothing is committed.

## 2026-11-22, later still: the low small things

**The owner**: "Yes, go on" with the low things (thimble, dice, stock cube, tea light).

**Calculated** (`ways._reach_m`, `ways.upright_shape`): the closed thumb reaches 13 to 20 mm below the fingertips'
edge, 5 to 7 mm lower than the open thumb. Two things follow. Near the table the thumb, landed open, jammed against
the table as it closed: the hand now backs off the table by what the closing thumb will reach. And a thing lower than
that reach needs another shape: the thumb leaning in less from the palm brings the fingertips lower against it, so
the lean is taken back until the fingertips press 4 mm below the thing's top with the thumb clear of the table.

**The check of all 50**: stock cube 0 → 14, thimble 0 → 12, dice 0 → 12; of the earlier four: cork 14, matchbox on
its edge 12 → 13, lipstick box 9 → 10, lip balm 7 → 6 (the fingertips now press 21 mm below the top, not 15: at 15
the cork slipped in 2 tries). The other 43 things are number for number as before. 17 pass every time: 14 clean, 3
moved on the table, 33 fail. The rule was renamed `flat_pinch` (it is no longer only for tall things).

**Not solved.** A tea light (38 mm wide, 16 tall: the thumb reaches into the table whatever its lean) and a grape (no
upright side): pinched the old way, as before. The thimble and the dice when the hand is 5 mm to one side; the two
tall thin things. Nothing is committed.


## 2026-11-22, afternoon: should the hand change for the pinch? (calculated, nothing changed)

**The owner**: "is there reason to change the hands? its kind of important the thumb and fingers can pinch properly.
but i guess we can just change some rotations and it should work or no?" And: "why do some things fail sometimes,
what changes between simulations?" (answered in the chat: nothing is random; the 14 tries are 7 places the hand
believes the thing is, times 2 places to set it down, and the same try always goes the same way). Then: "do that if
you think that is best then continue with the other objects".

**Calculated on the hand's map** (`docs/lessons.md`, "About changing the hand"): a shorter thumb, a thumb whose root is
moved, a thumb that turns about its own first link, and arched fingers. None brings the thumb's flat face and the
fingertip's flat face parallel on a narrow thing; all stay 20 to 35 degrees apart, because the thumb's root is 71 mm
from the fingers' first joints and has to cross that distance leaning in. The old project had already tried the
shorter thumb (12 November) and the owner had kept the long one (18 November).

**Decided by me, for the owner to overrule**: the hand stays as it is for now. The question is on the "For you" page.

## 2026-11-22, evening: boxes lying down (one of four solved; the hand is the limit)

**The owner**: "do that if you think that is best then continue with the other objects". The kind chosen: boxes lying
down (toothpaste box, butter, phone, table knife), all four never lifted.

**Why they failed.** The toothpaste box: the old pinch's plan was turned away ("the thumb hit the thing on the way
in"), so the hand was laid over it and its fingers stood on the table beside it. The butter: too wide to pinch, laid
over the same way. The phone: pinched with the fingers short of their stop, too weak. The knife: rolled onto its
side by the old pinch.

**Found on the way** (`docs/lessons.md`, "About pinching something heavier"): the thumb settles when it presses (its
middle joint straightens, its last joint bends more), it slides along the row of fingers as it leans in, and the four
fingers at their stop resist only about 1.1 N in all (their string pulls 40 N when told "fully closed"). The last is
the limit of the pinch from above with this hand: about 100 g.

**Built**: the firm pinch (`ways.firm_pinch`, `ways.firm_shape`, `pinch.firm`, `pinch.settle`, `closing.LeanIn`
keeping the thumb's last segment at the planned tilt from its own joint readings): for a thing with upright sides
pinched from above, heavier than the light pinch carries (33 g) and up to about 120 g. The row of fingertips level
along the far side, the thumb inside the row opposite the middle finger, the hand placed for the settled thumb, the
squeeze capped at 1.5 N.

**The check of all 50**: toothpaste box 0 to 14 of 14 (pushed 6 mm at most; it turns 3 to 4 degrees in the hand at
lift-off). The other 49 things are number for number as before. 18 pass every time: 15 clean, 3 moved, 32 fail.
15 tests pass. On made-up boxes: 35 mm across at 50, 60 and 100 g, shorter and lower: 13 or 14 of 14; 150 g: slips;
25 mm across at 100 g: turns 8 degrees every time.

**Not solved.** Table knife (12 mm high: no shape fits), butter and phone (wider than the hand opens for a pinch, and
twice what the fingers' wall holds). The question about changing the hand on the "For you" page now says what would
help: the fingers' string pulling fully at the stop. Tried in memory only; not adopted. Nothing is committed.


## 2026-11-22, late evening: heavy round things lying down (looked into, not solved)

**The owner**: "Yes, go on" (long thick lying things and round ones that roll).

**Looked at**: the cucumber (2 of 14) and the can on its side (4 of 14), the whole hand over them. Why they fail, the
sums and the three things tried are in `docs/lessons.md` and on "How grip works". Nothing was kept: the code is as it
was after the lying boxes (the last check of all 50 stands: 18 pass every time). The plan now asks the owner to
choose between the kinds that do not depend on strength and making the hand stronger first. Nothing is committed.

## 2026-11-22, night: the hand made stronger (the owner's decision)

**The owner**, asked to choose between the kinds that do not need strength and a stronger hand: "Stronger hand first".

**Changed**: the two weakest motors twice as strong (the fingers' first joints' string 80 to 160 N, the thumb's root
0.3 to 0.6 Nm), as numbers of this repository (`robot/hardware/hand/flat/hand.toml` `[motors]`) put over the old
project's when its hand is built; the old project's files untouched. A closing may now ask how hard the fingers stand
at their stop (`stop_pull_N`); the firm pinch asks for as much as its thumb will press. And a closing that runs out
of time waits up to half a second more while what it tells the hand is still changing (`[take] rest_*`): without
that the stronger thumb cost the can one try (`docs/lessons.md`, "About the stronger hand").

**The check of all 50**, against the one before the change: no thing lost a try. Big bottle 11 to 13 of 14,
grapefruit 8 to 12, lip balm 6 to 8; the can still 14 (slips 3.0 mm instead of 4.7, pushed 11.5 mm instead of 10.9).
18 pass every time, as before; 388 of 700 tries pass (380). 15 tests pass. The firm pinch on made-up boxes: 150 g
holds in 10 of 14 tries (0 to 8 before).

**Not done**: the cucumber, the can on its side, the butter and the phone are as they were. The hand can now give
what they need; their grips do not ask for it yet. Nothing is committed.

## 2026-11-23: the cucumber and the can on its side again, with the stronger hand (not solved)

**The owner**: "Yes, go on" (the cucumber and the can on its side, now with the stronger hand).

**Found**: strength is no longer what stops them. With the fingers' strings pulled to a force worked out from the
weight the cucumber is held and carried, but it swings round in the hand; the reasons and everything tried are in
`docs/lessons.md` ("with the stronger hand") and on "How grip works". Nothing was kept: the code is as it was after
the hand was made stronger, and the last check of all 50 stands (18 pass every time). What it needs is the place of
the hand for this grip rebuilt here for the thumb as it holds; `docs/plan.toml` puts that choice to the owner.
Nothing is committed.

## 2026-11-23, 03:00: the owner stops the work to get an overview (the Timeline, the log)

**The owner** (a voice note, with a picture of the cucumber's page): the film shows the cucumber pinched at its
sides, "grip it a little under"; what takes the time when a run takes a second; a chart of what is done when, a
timeline of the project, and a log of every version of the hand and everything that gets better; and the long round
things should be taken from above, not from the side.

**Built**: `docs/log.toml` (every piece of work, the hand's versions), `docs/checks.toml` (every check of all the
things; `sim/check.py` adds its own entry from now on), `web/worklog.py` (where each piece's time went, measured from
the chat program's own record of every message and command) and the website's Timeline page. What the record says:
7 h 50 min by the clock in this chat up to then, of which 2 h 10 min thinking and writing, 1 h 40 min trial runs,
1 h 15 min checks of all 50, and 2 h 15 min with the computer asleep (its lid shut in the middle of a piece).

**Changed in the set-up**: the sweet potato and the aubergine come from above (`sim/world/things.toml`). From above
no way of gripping is worked out for them (they failed every try from the side too). The rule for a wide lying box
(butter, phone) stays on "How grip works" as planned, not built. Nothing is committed.

## 2026-11-23, 03:20: the Timeline as the owner wants it, and a cleaner website

**The owner** (a long voice note): the first Timeline was not it. One long line, newest at the top, steps as long as
they took, marks where they wrote, where something was achieved and where the hand changed; writing code apart from
writing notes; the sleeping computer left out. Too much small text on the whole site and three titles on every page;
two questions on "For you" already answered; in the grid a mark should open the thing and Back should return to the
same place. Also: the servos must be far stronger than this if the hand cannot carry 300 g; the thumb looks absurdly
long (a tea light: the whole hand is tipped) and should be shortened; work one thing at a time from the top of the
grid, looking from every side; the assistant seems to work half blind and needs better ways of seeing.

**Built**: `web/worklog.py` now gives steps (thinking, writing code, writing notes, runs, check of all 50) and marks;
the Timeline page draws them as one line. Up to then the record says 5 h 26 min of work: runs 2 h 05, thinking
1 h 33, checks 1 h 17, writing code 23 min, writing notes 9 min. Every page has one title; the front page, the Grip
page and the plan's words are a few lines; the kind-list page is no longer linked; Back keeps the scroll. The three
questions were taken off the page as answered (`docs/owner.md` has what the owner said on each).

**Not done, said in the report**: the shorter thumb (a new version of the hand), motors set from a real servo, and
better pictures of a grip. Nothing is committed.

## 2026-11-23, 03:33: the Timeline, third time

**The owner**: still not a line: "nu ser det ut som en tabell". One line in the middle, ticks on it, a small box out
to the side for what they wrote or what was reached, a squiggle where time is left out, and longer.

**Built**: the Timeline page draws one unbroken line (14 pixels a minute of work), coloured by what was being done;
marks are ticks with boxes beside the line, laid out so that they never cover each other; on a phone the line stands
at the left. The totals and the step labels are gone. Nothing is committed.

## 2026-11-23, 03:45 to 07:00: Hand 3, reading a run, and two new ways from above (the night's work)

**The owner** (03:45): the Timeline is right now. Change the hand first: the thumb as long as the fingers ("en
jättestor förändring"), and strong: it must carry 300 g and up to a kilogram, "vi har redan ideella servon". Build
better ways of seeing a grip than pictures, an investigation for every run, written on the run. Keep the eyes on the
goal: every thing gripped, faster. Then go through the things one by one. Work through the night.

**Hand 3** (`robot/hardware/hand/flat/hand.toml`): the thumb at 0.77 of its length (98 mm), the fingers' first joints
600 N on their string, their outer joints 320 N, the thumb's root 1.5 Nm. With nothing else changed 7 of 50 passed:
every pinch shaped round the long thumb broke.

**Reading a run** (`sim/story.py`): every contact between the hand and the thing every 20 ms, told as events in plain
words and the hold in numbers, with a force drawing; stored with each filmed run and shown under its film.

**The level pinch** (things up to about 45 mm, from above): palm level, the fingers straight down at their stop as a
wall, the thumb's tip opposite. 21 of 50 at 04:59; the cucumber, the egg, the banana and the tea light for the first
time.

**From the side**: fingers told fully closed are held there as hard as the thumb will press them (told a place, a
string pulls 40 N whatever the motor: a 1 kg bottle 12 to 14 of 14); a thing needing over 6 N a side is drawn against
the thumb as a wall, a box too (a 350 g can 6 to 14); a box that sticks out past the fingers is pressed harder, by a
calculation (a cereal box 0 to 14). Not general for boxes of in-between sizes; the 85 by 45 mm box stays at 12.

**The wide grip** (things from about 45 to 110 mm, from above): the thumb straight down as a post, the fingers opened
wide and curled, the hand sliding to the thing and the fingers squeezing by their string's pull, the thumb told to
lean in by what the fingers press (`closing.Span`). Grip's answer now carries how much harder each of the fingers'
strings should pull: "How grip works" was changed to say so, **after** the code, which is the wrong order by the
owner's rule; said in the report. Butter, a food box, a jar lid, a sweet potato, an aubergine, a tape roll on its
edge, a bun and a can on its side are lifted for the first time, all 14 of 14; a tomato 12 to 14.

**The set**: the tuna can and the bun are now taken from above (they were set to be taken from the side, where a
hand cannot get round a thing 36 or 45 mm high and 86 or 100 wide). The assistant's choice, for the owner to undo.

**The check of 06:49**: 33 of 50 every try, 548 of 700 tries. Open: thin things lying down (marker, chopstick,
table knife, gum stick, chocolate button, phone flat and on its edge), a book, a bread loaf, a long roll, and at 12
of 14 a tuna can, a pasta box, a lip balm, a thimble, a dice and a grape; a macaron at 10. Not done: the thumb's kick
when a round thing is let go (lying cylinders still roll away afterwards), motors set from a real servo, taking the
unused long-thumb pinches out of the files. Nothing is committed.

## 2026-11-23, 07:13 to 08:00: letting go, the films of failing tries, the grid keeping its place

**The owner**: many things are "moved on the table": the thumb shoves, or the four fingers let go too fast and the
thumb pushes the thing after them, and every round thing rolls off; the thumb must be able to stand still. For the
things that fail only sometimes the film shows a try that works, "jag vet ju inte riktigt vad det är som gör att det
inte går" (asked many times). Some films will not load. Back to the grid lands at the top again.

**Found and changed** (`docs/lessons.md`, "About letting go"): the wide grip let its fingers' pull off in a sixth of a
second while the thumb was still told to lean in: now both together over half a second, then the thumb backs off
until it feels nothing, then the fingers open, the thumb standing still. The level pinch lets go of a thing that can
roll slowly, both sides at the same pace. Tried and worse: letting the press off first and opening afterwards.

**The check films a failing try** of a thing that fails only sometimes, with one that works beside it, and the page
says which try each is; no film where there is no way of gripping (six empty files were what would not load).
"← Grip", Back and a reload all return to where the grid was scrolled.

**The check of 07:50**: 33 of 50 every try as before; 26 clean (22), 7 moved on the table (11), 17 fail. Still
rolling off after they are let go: a cork on its side, a can on its side, a grape. Why each of the nine that fail
only sometimes fails is in `docs/lessons.md` ("Why the ones that fail only sometimes fail"). Nothing is committed.

## 2026-11-23, 08:10 to 09:15: rolling resistance, a disc on its rim, small things standing 5 mm off

**The owner**, thinking aloud: would it not be better to try each thing once, exactly placed, and add misplacement
later? Then: 5 mm is not much, "vi låter det vara"; why 14? Could the hand feel its way, as part of the algorithm? A
little rolling resistance, not too much. Within 1 cm of where it was set down is fine. Then go on until every thing
is picked up.

**Done**: a cylinder lying on its side has 0.01 of its weight as rolling resistance (`sim/world/things.toml`): every
one now ends within 1 cm. A disc standing on its rim is pinched across its flat faces (the tape roll, which the
rolling resistance had cost two tries). For a short thing the hand is put along the row of fingers by what the
thumb's slant shifts its touch: a lip balm, a thimble and a dice go from 12 to 14 of 14. The wall of fingers going to
the thing first, by feel, is built and switched off (a dice better, a grape and a tea light worse).

**The check of 09:10**: 36 of 50 every try (33), 554 of 700 tries; 33 clean, 3 moved on the table (the large
bottle is pushed 13 mm, the tomato and the grapefruit end 18 and 12 mm off), 14 fail. Nothing is committed.

## 2026-11-23, 13:17 to 14:30: thin things lying down, half way

**The owner**: "Thin things next."

**Worked out on the hand's map, before any run** (`docs/lessons.md`, "About thin things lying down"): with straight
fingers the thumb's point is never lower than about 10 mm above the fingertips' ends, and its face 36 to 46 degrees
askew; with the fingers curled a little the two tips are level and the face square. The rule was written on "How grip
works" first, then built: the level pinch's shape takes a curl (`pinch.level`), the curl is chosen as the one at
which both touches are level and low (`ways.level_curled`), the hand lands on the thumb's end and sinks as the
thumb sweeps in just over the table, the thumb is placed and then squeezes from its root, and the fingers' string
holds their curl (`closing.LeanIn._placed`, `_keep_curl`).

**Where it stands**: a marker and a table knife are reached by both sides, level, at the right height, pressed
equally, and not lifted: 0.17 N where 0.35 is asked, 0.4 where 1.2 is asked. The thumb's lean goes into
straightening its own middle joint and into the soft skin. Tried and not squeezing: sliding the hand (an error of
thought: the thumb moves with it), the thumb's string (it curls over the top), leaning faster (it climbs). A
chopstick, a stick of gum and a chocolate button are out of reach of this thumb's tip by the map.

**Next, proposed**: squeeze with the fingers' first joints, pulled by their string as in the wide grip (the stiff,
strong part of the hand), against the thumb as a post, in this pinch's shape. And a question for the owner: three of
the thin things want a different thumb tip or a different way altogether.

**The check of 14:27**: 36 of 50 every try, as before; nothing that passed got worse. Nothing is committed.


## 2026-11-23, 22:25 to past midnight: thin things lying down, the fingers squeeze

**The owner**: "Yes, go on" (with the squeeze: the fingers pulled by their string against the thumb as a post).

**What the first trace showed** (every joint on both sides, tick by tick): the afternoon's fault was not the thumb
alone. The curled fingertips, held only by a string told a place, opened 8 degrees and the knife was shoved 10 mm
across the table into them.

**What this hand is** (read from its model, `docs/lessons.md`): three strings for the four fingers' twelve joints and
one for the thumb's two outer joints. Pressed, every finger and the thumb changes shape (the middle joint straightens,
the last joint hooks); the four fingers always press equally; only a joint at its stop is stiff.

**Built** (the rule on "How grip works" first, then the code; `ways.low_shape`, `ways._low`, `closing.Span`):
the shape is planned for the hand as it presses (`pinch.level(..., settled, base, hooked)`, `pinch.hook`), the
fingers 4 degrees short of their stop, the fingertips' round ends counted; the hand comes in with the fingers swung
out, lands, keeps its tips at a steady height by its own joint angles (`Span._ride`), slides until the thumb
touches; the fingers close and squeeze to the lesser of the two sides' press; the hand follows the thumb's give
(`Span._follow`); the hooked tips' strings are held by what the joints say; the hand is turned 5 degrees to the
thing so that the index and middle fingers squeeze and the ring and little fingers stand back. A way may say it
needs longer to close than the usual 3 s (`close_max_s`). The first build's code and numbers are taken out.

**Tried and dropped**: the thumb's root leaning in for its own give (slammed the knife, 2 N); pressing harder (3 and
5 N: the hooked tips fold); the fingers closer to their stop (worse); a straight thumb and straight fingers with the
palm tilted (worked out on the map: the fingers would lean over the thing and touch its top edge).

**The boundary between the two pinches** (`[level] over_mm`, 2.0 to 1.2): by the evidence, a grape pressed 1.4 mm
above its middle with straight fingers passed 12 of 14; as a low thing it passes 14.

**Letting go of a low round thing**: three tries at making it gentle, each undone (`docs/lessons.md`): the marker and
the grape roll 36 to 40 mm when the hand lets go.

**The check of 00:32** (24 November): 38 of 50 pass every try (36), 33 clean, 5 moved on the table; 570 of 700
tries. A marker 0 to 14 and a grape 12 to 14, both "moved on the table"; nothing else changed. A table knife is
lifted and carried in 12 of 14 tries and rolls 11 to 16 degrees about its own length: a question for the owner
whether that roll should count. The website's sentence for a thing that fails every try no longer says "never gets
it off the table" when it is lifted and then slips. 16 tests pass. Nothing is committed.

## 2026-11-24, 03:00 to about 05:30: the lowest things, with the fingertips' very ends

**The owner** (a voice note at 03:00, after looking at the table knife's film): the knife tilting in the hand is
not okay ("vi måste räkna med det värsta ... vi måste ha marginal"): the roll counts, the judging stays. For the
very small things, a new way of pinching with the fingertips instead of the insides of the fingers, tried until it
works. And a way of working for a thing with no grip yet: lift it a little, see why it is lost, change that, again
("ett sånt självreglerande system"). Both questions on "For you" were thereby answered and taken off.

**Built**:
- `sim/lift.py`: a thing taken and raised 2 cm (`sim.run.run(..., only_lift=True)`, `[lift]` in run.toml), seen
  exactly and 5 mm off each way, a line a try: how far it rose, whether it is in the hand, and who pressed where,
  how hard and which way at the moment that decided it. `--set` changes a number of grip.toml and `--sim` a number
  of the simulation, for that try only.
- The pinch with the very ends (`ways.ends_shape`, `_level` with `rest_mm`, `[ends]` in grip.toml, `pinch.ends`,
  `ends_look`, `profile`; "How grip works" first): the fingers straight at their stop, the hand tilted with its
  wrist's side lower until the thumb's round end comes down beside theirs; the hand lands on the thumb's end and
  keeps its lowest point at the table by its joint angles (`closing._Ride`, now shared by `LeanIn` and `Span`);
  the fingers' ends come down 6 mm beyond the thing and the thumb's end sweeps it to them. The ends' radii are in
  the hand's description (`hand.toml` `end_mm`). The shape search is remembered on disk (`data/cache/bodymap/`).

**Found**: the simulated skin sinks about 3 mm before it presses 0.3 N, deeper for a light thing; a real soft
fingertip gives a few tenths of a millimetre. With it a chocolate button is lifted 0 times of 7; with a firmer skin
(an experiment in memory) 4 of 7. A stick of gum is too low for round ends 9 and 10 mm thick whatever the skin; no
shape was found for a chopstick. A new question for the owner: make the skin as firm as a real one? (All 50 things
would have to be checked again.) `docs/lessons.md`, "About the lowest things", has every reading.

**Tried and dropped**: the low thing's pinch with curled fingertips resting at the table (pressed at their very
ends they fold open, and the fingers that miss the thing run on over it); the thumb planned as straightened by the
press (it met the button 4 mm too high); the thumb's own middle joint telling the touch (1 of 7).

**Not done**: the table knife held flat; letting go of a low round thing; the unused long-thumb pinches are still
in the files.


## 2026-11-26: an idea for seeing, and what can be bought ready-made

**The owner** (a voice note, 10:12): an idea to write down, and a question. The idea: the AI that decides sees the
camera picture with marks over it, every thing that can be taken framed and coloured, and can "click" a thing to get
what is known about it (`docs/owner.md`, "Where it is all going"). The question: can a finished hand be ordered from
China, so that only the arm is built, or the whole arm too, so that only the software is left?

**Found** (web searches that morning; dealers' prices in US dollars, before freight and Swedish VAT, and the
listings disagree with each other, so every number is "about"):

- Hands, five fingers, six motors each (every finger closes by one motor, the thumb has two):
  Linkerbot's Linker Hand O6, 370 g, 1,500 to 2,500, fingertips press 20 to 33 N by listing, touch sensors extra;
  Inspire's RH56, 540 g, 4,500 to 10,500 by model, fingers press 10 N and the thumb 15 N on the common model, and
  a 2026 paper says its force reading has to be calibrated by hand; BrainCo's Revo 2, 5,400 to 8,900; Unitree's
  Dex5, 24,000 and up. Open designs to print and build: 600 to 2,000 in parts (LEAP, ORCA, Ruka, ISyHand).
- Arms: the hobby arm everyone prints (SO-101, 100 to 500) carries 0.2 to 0.5 kg, less than a hand weighs.
  AgileX's PiPER, 2,000 to 5,000 by dealer, carries 1.5 kg at 63 cm reach: a 0.4 kg hand leaves about a kilogram,
  no margin. Fairino's FR3, about 5,300, carries 3 kg. Unitree's Z1, 12,000 to 21,000, 2 to 3 kg.
- So the hand and a kilogram in it need an arm that carries 2 kg or more: arm and hand together from about 7,000.

**What it means here**: a bought hand is another hand than Hand 3 (six motors and rigid links, not three strings
for the fingers' twelve joints; other lengths). The layout takes a new hand in `robot/hardware` and `robot/bodymap`,
but every way of gripping was worked out on Hand 3's shape and would have to be gone through on the new one. Not
checked: which of these hands come with a description for the simulation, and what any of them costs delivered to
Sweden. Nothing was decided and no code changed.

## 2026-11-30, evening: why the tuna can and the phone move in the hand, a film of every try, and the ungripped things beside the hand

The owner came back after six days and looked through the failing things. Asked: how a tuna can can slip when the
fingers go into it; why the phone rocks and then falls; the chocolate button to be left for now but kept (they cannot
pick it up with their own fingers either); the film of every try, since the macaron is nearly there; and the things
with no way of gripping shown beside the hand, so that they can work out a way themselves.

**Found** (the hold read every 20 ms, with the skin as it is and with the firmer skin of 2026-11-24, in memory only):
both are the soft simulated skin. Fingers drawn inside a thing are that skin giving 3 mm, not a hold. The tuna can
sags 3 mm and tips 3 degrees into it in the first 0.15 s off the table and then never moves again; with the firmer
skin it sags 0.3 mm and the failing try passes. The phone bounces between the thumb and the fingers about five times
a second, 3 mm each way, undamped, and each bounce lets its edges slide: after two seconds it is out of the hand; with
the firmer skin it is held still and two tries that failed pass. The details are in `docs/lessons.md`. The firmer skin does not explain the macaron (left on the table in the same two placements either
way), the pasta box (lost in the same one) or the table knife (still dips an end 4 to 8 degrees). No change was
made to grip or to the simulation: whether to make the skin firm is still the owner's question, now with this
behind it (`docs/plan.toml`).

**Built**:
- The check films every one of the 14 tries of a thing that fails any (`sim/check.py`; `--every-try` for a thing
  that passes them all), each with its story and force drawing. On the website a try's mark is a button: the film,
  the words under it and the story are that try's. The eight failing things that have a way were filmed again
  (their results are unchanged: nothing in grip changed).
- `sim/beside.py`: a thing with no way of gripping, drawn beside the open hand from four sides, to scale. The hand
  is shown as it would take the nearest thing it does have a way for, found by changing one measurement at a time;
  the words under the picture say which measurement and by how much. The website shows it on the thing's page.

**Decided by the owner**: the chocolate button is set aside and stays in the set.

**The four things with no way, and the nearest thing that has one** (from `sim/beside.py`): a chopstick 9 mm across
instead of 6; a stick of gum 17 mm wide instead of 19; a book 105 mm wide instead of 150 (the hand is 115 mm open
between the thumb's end and the fingertips there); a bread loaf 99 mm wide instead of 110 (105 mm open).

**Not done**: nothing in grip changed, so 38 of 50 stands. The macaron's two placements, the knife and the rest
wait for the owner's answer about the skin.

## 2026-12-01, night: the bread loaf made smaller; three things wait for a grip from below

**The owner, after seeing the four ungripped things beside the hand**: many of the small things must be drawn to
the edge of the surface and caught from below, a wholly different grip that also needs a path along the surface
round the other things on it; possible, but not the focus now. The book is the same for the opposite reason: it
must be taken from below to be reached round at all, and a person moves it a little to take it along its shortest
side. The bread loaf was just too big. **Decided**: a chopstick, a stick of gum and a book get the new grip
(nothing built; written on "How grip works" as the way it is to go); the bread loaf is made smaller now and
practised on with the others.

**Done**: the bread loaf is 220 x 90 x 80 mm and 260 g (it was 280 x 110 x 100 and 500 g). One rule of the wide
grip from above changed for it: down a high upright side the fingertips go as deep as the hand has room for (0.6
of the height, else 0.5, 0.4, 0.3), where before a box 90 wide and 80 high had no plan at 0.6 and was handed to
the old pinch, which lifted nothing. The loaf is taken in all 14 tries: **39 of 50**. No other thing's way
changed (asked for all 50 before and after). 17 tests pass.

**Honest about it**: the pass has little to spare. The thumb holds the loaf by its top edge and the fingers use
nine tenths of the skin's hold; at 400 g it slides 9 mm, at 95 mm wide it turns 7 to 10 degrees, and with the
firmer skin (tried in memory) it fails every try. Details and numbers in `docs/lessons.md`. The owner's question
about the skin is still open and now says so.

## 2026-12-01, later that night: the skin made firmer, all 50 checked, three things solved

**The owner**: their own fingertip gives 2 mm at most; 3 is too much; 1 to 2 mm. How can sinking in be a problem at
all, should it not hold better? Look it up. And: finish them, thing by thing.

**The skin** (`sim/physics/physics.toml` `[skin]`, put over the old project's by `sim/physics/old.py`): about 1 mm
in at the first felt touch, 1.6 to 1.8 mm in a hold, 2.3 at most, measured in real runs on twelve things (it was
2 to 3.4 and 3 to 4.8). Why sinking in does not help here, and what the usual simple model is, is in
`docs/lessons.md`, "About the skin".

**The check with the new skin** (02:32, all 50): 37. The phone lying flat 2 → 14 and the tuna can 12 → 14. Worse:
bread loaf 14 → 0, food box 14 → 2, dice 14 → 8, tape roll on its edge 14 → 12, table knife 12 → 0.

**Solved the same night** (each tried on its own, then checked with films):
- *A box from above (bread loaf, food box)*: each finger's middle segment was holding the box by its top corner
  and the fingertips hung loose. The tips now go no further down an upright side than the fingertip is long
  (21 mm); this replaces the stepped depths of the afternoon. Both 14 of 14; butter and tuna can unchanged at 14.
- *Letting go of a light thing (dice)*: the thumb's end came 7 mm lower as it opened and tipped the dice over. The
  hand rises by as much. 14 of 14, and all 20 things pinched this way were checked again: none worse, most end
  nearer where they were set down.

**40 of 50.** Left: macaron 10, tape roll on its edge 12, pasta box 12, paper towel roll 2, table knife 0, phone on
its edge 0; chopstick, stick of gum and book wait for the grip from below; the chocolate button is set aside.

**Tried and not kept**: the wall of fingers going to the thing first, for the macaron (still 10 of 14, and ten
other things pushed further and ending further off). Letting go slowly and evenly, for the dice (saves it, but it
and a lipstick box end 9 to 10 mm off).

**The macaron, as far as it got**: when it lies 5 mm towards the thumb, the thumb reaches it early and shoves it
11 mm across the table; it is lens-shaped and rests on one point, its far edge slides in under the fingertips'
round ends, and both sides end up on its upper curve, pressing down (`sim/look.py "macaron" 1.7 2.3 2.95 --seen
5 0 0 --place same`; `sim/trace.py "macaron" --touches 2.95 --off=5,0,0`, new).

## 2026-12-01, afternoon: the macaron and the tape roll on its edge; the hand feels what it lands on

**The owner**: yes, go on, one at a time.

**Solved**: the macaron (10 → 14 of 14) and the tape roll on its edge (12 → 14). One cause: the pinch from above
opens 54 mm at the most, both are 45 mm across, and a thing may stand 5 mm off, so an end of the hand came down on
the thing itself. Three small pieces of feeling its way, all in the pinch from above (`docs/lessons.md`, "About a
thing as wide as the pinch opens"; "How grip works" says them):
- landing: an end that touches more than 2.5 mm early makes the hand lift, step aside and come down again; lower
  the second time means the first touch was the thing (`closing.LeanIn._land`, `[level] probe_…`);
- moving in to a tall thing: an end that touches has come down on its top; stop, lift, step aside, go on
  (`grip._aside`, `[take] aside_touch_N`);
- the hand sinks as the thumb leans in, so that the fingertips' ends reach the table (`ride_take`).
Tried on the macaron at 8 and 45 g and 40 mm wide (14 each; 16 mm high: 12), then all 20 things pinched this way
checked with films: 19 pass every try (the phone on its edge is the one that does not, as before). Round things
lying down end 2 to 4 mm further from where they were set down than before, within the limit.

**42 of 50.** Left: pasta box 12, paper towel roll 2, table knife 0, phone on its edge 0.

**The pasta box, as far as it got**: the thumb's tip curls round the far corner of the box and presses with its
very end; its friction points downwards at nearly all its skin can hold. Four quick changes, each alone, moved
nothing (`docs/lessons.md`, "About the pasta box").

**Tools**: `sim/trace.py --touches … --off=5,0,0` lists the contacts of a try seen off.

## 2026-12-01, late afternoon: the pasta box; the table knife measured

**The owner**: yes, go on.

**Solved: the pasta box** (12 → 14 of 14; `docs/lessons.md`, "About the pasta box"). Two things, the second only
visible once the first was done: the fingers are held 1.4 times as hard where the thumb stands as a wall
(`[side] wall_share`: they must carry the thing alone), and the thumb's outer joints close 0.3 round a box, not
0.45 (`[side] box_thumb_bend`). All eleven things taken from the side checked with films: 14 of 14 each.
**43 of 50.**

**Not solved: the table knife** (`docs/lessons.md`, "About the table knife"). Carried flat; an 8 degree roll for a
third of a second as the table lets go. A slow first lift makes the judging pass it 12 of 14 without curing it, so
it is not built; the owner is asked whether the wobble counts (`docs/plan.toml`).

**Not begun**: the paper towel roll, the phone on its edge.

**Scratch scripts that found things today, worth keeping as tools next** (they are in the chat's scratch folder,
not in the repository): the heights of the wrist, each end and the thing as differences from where they began;
each side's press and lift with the table's push; all 14 tries of things with numbers put over in memory.

## 2026-12-01, night: three kinds of thing; the paper towel roll; the phone on its edge

**The owner**: make the paper towel roll smaller; the phone on its edge we could do better; the table knife, the
chocolate button and the grape go with the slide-to-the-edge things; the shrunk large ones are for two hands in
the future, not thought about now; after the roll and the standing phone, the neural network (`docs/owner.md`).

**Done**:
- The six things for the other grip carry `later = "edge"` in `sim/world/things.toml`; the website shows them as
  "For another grip", apart and uncounted (`web/status.py`, `web/page/`). The question about the knife's wobble
  came off "For you": answered by this.
- The paper towel roll is 100 by 230 mm and 165 g (110 and 200 g before; every size from 100 down to 80 passed
  14 of 14 with the wide grip as it is). Checked with its film: 14 of 14.
- The pinch from above, two changes for the phone on its edge that hold for every thing (all 21 things pinched so
  checked again: the 19 that passed still pass): the fingers are held at their stop only as hard as the thumb
  presses at that moment, and the hand sinks by what the thumb's end rises while it takes a thing, also on a tall
  thing (`docs/lessons.md`, "About the phone on its edge").

**43 of the 44.** The phone on its edge: lifted and carried in every try, 0 of 14 by the judging (it turns 16 to 22
degrees). The hand turned 12 to 17 degrees takes the swing away for it and breaks a toothpaste box, a carrot and
a tape roll on its edge; taken out again.


## 2026-12-02: the simulated joints' stops made firm; the phone on its edge solved; four grips put right

**The owner**: yes, go on (with the phone on its edge).

**Found**: the phone swung round because the simulated joints' end stops were springs (`docs/lessons.md`, "About
the joints' end stops"): the wall of fingers gave a millimetre a newton and the index fingertip bent 9 degrees
backwards. That softness is the engine's, not a hand's.

**Done**:
- `sim/physics/physics.toml` `[stops]`, put on by `sim/physics/old.py`: a stiffer stop and a little inertia on
  every joint that has one. A joint stands 0.1 degrees past its stop at most. The phone on its edge: 0 to 14 of 14,
  with no change to its grip.
- Four grips that had leant on the soft stops, each put right in general terms: a box square between thumb and
  fingers from the side is pressed by the fingertips' own string (`[side] box_fingers_share`); the old closing's
  fingers go on closing when they lose the thing (`closing.Claw`); the pinch from above tells the thing from the
  table by which side touched (`[level] probe_lowest_mm`); and before it steps aside on the way in, the hand goes
  straight up until the end that touched feels nothing (`[take] aside_clear_mm`).
- All 50 checked twice (once with too much inertia on the joints: a bread loaf, a food box and a big bottle
  slipped; then with the numbers kept).

**43 of the 44.** Steadier than before: a can on its side, a phone lying, a sweet potato, an aubergine, a bread
loaf, a food box (each pushed 2 to 3 mm where it was 5 to 10), a pasta box (3 mm in the hand at 350 to 700 g), a
marker (it no longer rolls 30 mm away). Worse: a toothpaste box, 14 to 10 (`docs/lessons.md`, "About the
toothpaste box"); three cures tried and taken out.

**Scratch scripts worth keeping as tools** (in the chat's scratch folder, not in the repository): each digit's
press with where along the thing it is and every finger's joints, from a story's rows; one try's story.

## 2026-12-02, afternoon: the toothpaste box; all 44 pass

**The owner**: yes, go on (with the toothpaste box).

**Found** (`docs/lessons.md`, "About the toothpaste box"): the thumb's root is a spring, and pressed it gives way
along the arc it leans on. Swung so that its face is square to a wide thing, that arc is 44 degrees off square:
every press dragged the thumb's point along the box with all the skin's friction, and off the table the box slid
5 mm along the fingers.

**Done**: against upright sides the thumb is swung at least 10 degrees, where its face and its arc are about
equally off square, if the hand then still opens 5 mm each side (`[level] square_swing_deg`, `ways.level_shape`).
Five things change: a tea light, a cork, a matchbox, a stock cube, the toothpaste box. Six other cures were tried
and taken out (the lesson lists them).

**44 of the 44** (all 50 checked, 16:44): 42 clean, 2 moved on the table (a tape roll on its edge, pushed 20 mm in
one try; a big bottle, 13 mm). The question of how the neural network is to begin is on "For you".

## 2026-12-02, evening: the neural network begun

**The owner**: "Network now" (asked: straight away with the grip as it is, or after the grip is made simpler?).

**Built**: the network as a function with grip's question and answer (`robot/grip/network.py`, `network.toml`,
`test_network.py`); the examples (`sim/examples.py`: every tick of the 44 things' 14 tries, 545 000 ticks); the
training, written out with numpy because no library is installed (`sim/train.py`); the network in grip's place
(`sim/trynet.py`); teaching in turns, the network in charge and grip saying beside it what it would do
(`sim/examples.py --turn N`, `sim/teach.py`). The website's "How grip works" has a section for it, with its numbers
made from `data/grip/network/`.

**Where it stands**: copying grip's own tries only, 15 of 112 tries on 8 things; after one turn of teaching, 198 of
616 tries and 6 of 44 things every try. Grip itself is unchanged: all 44.

**Asked** ("For you"): more turns through the night; a training library.

## 2026-12-02, late evening: PyTorch; things in between; a page for each way of gripping; the night's teaching

**The owner** (a voice note): install PyTorch, an ordinary library ("varför har du byggt det själv för?"); more turns
tonight; explain how it was trained and how it does on what it was trained on and on what it was not; train on all
the things and then try things that lie in between; films, and a way to flip between the old grip function and the
new one, each with its own status page (`docs/owner.md`).

**Done**:
- PyTorch 2.15 in this project's own `.venv` (787 MB on disk); the fitting is `sim/fit.py`, the hand-written
  training is gone. The simulation's Python and MuJoCo are as they were.
- 17 things in between (`sim/world/between.toml`), never trained on.
- `sim/check.py --by network` and `--set between`: the network's own results and films.
- The website's Grip page has a switch, "The function" and "The network", each with its grid, its films and the
  things in between under it.
- Measured after one turn: the 44, 6 every try and 204 of 616 tries; the 17 in between, 1 every try and 73 of 238.
  The function on the 17: 14 every try, and two it cannot lift (a gap for lying things about 50 mm wide).
- Eight more turns started at 22:12 (`sim/teach.py --turns 8`, then the network's two checks; the log is
  `data/grip/network/night.log`).

## 2026-12-03, just after midnight: the night's teaching went wrong and was mended

**Asked**: how the network looks exactly, and exactly what goes in and what comes out.

**Found on the way**: the night's turns were getting worse, not better: 320 of 616 tries after the second turn,
167 after the third, 23 after the fourth, nothing lifted in the fifth. Stopped at 00:04.

**Why**: beside a network whose hand had strayed, the function's own place for the hand was far off, and the
network was taught "go there in one tick": a jump the function never makes (its largest step is 2.8 mm). By the
fourth turn four answers in five were such jumps (`docs/lessons.md`, "About the network that copies grip").

**Done**:
- The wrist's step is bounded to 3 mm and half a degree a tick, in what the network is taught and in what it may
  say (`robot/grip/network.toml [limit]`, `network.answer`, `said`; a test).
- `sim/teach.py` keeps every turn's network, puts the best one back at the end, and stops when a turn passes
  fewer than half the best turn's tries.
- The third, fourth and fifth turns' examples are set aside (`data/grip/examples_spoilt/`; the spoilt night's
  log and standings: `data/grip/network/night_spoilt.log`, `turns_spoilt.json`).
- Started again at 00:06: trained on the function's tries and the first two turns under the bound, tried, then
  six more turns and the network's two checks (`data/grip/network/night.log`).
- "How grip works" says exactly what the network is asked (105 numbers) and what it answers (19).

## 2026-12-03, 00:50: the network is to be grown, not its size guessed

**Asked** (the owner, after a lesson in how training works): begin with few layers, train until flat, add layers
and nodes that at first change nothing, train again, until it does exactly as the function. "Yes, tonight."

**Built** (new files only: the night's teaching was running): `sim/grow.py`, `sim/growfit.py`, `sim/grow.toml`,
`sim/test_grow.py`. Eight sizes from two layers of 128 to six of 1024, each trained until its miss on the taught
tries stops falling; growing is checked to change no answer (the miss is printed before and after; a test).
Taught on the function's own 528 tries, measured on the 88 kept out; the fourth, sixth and eighth sizes are also
put in the function's place for all 616 tries. Rehearsed with tiny sizes on one thing; set to start by itself when
the teaching's log says "ended" (`data/grip/network/grow/grow.log`, `grow.json`).

**Not done**: the measurement of how much the function's memory matters (the examples do not record which step
the function is in; it would have to be recorded again). The website shows nothing of the growing yet.

## 2026-12-03, 01:20: the night's teaching ended; the growing runs

**The teaching** (started again at 00:06): the second turn again, with the wrist's step bounded: 14 of 44 things
every try, 324 of 616 tries. The third turn: 154 tries; the teaching stopped itself there (under half the best
turn) and put the second turn's network back. Then the network's two checks: the 44 things 324 of 616 tries (6
clean, 8 moved on the table, 30 fail), the 17 in between 4 every try and 109 of 238 tries. Films and stories of
both are on the website's network page.

**Found**: nine tenths of what the training counted as the network's miss was the one answer "done" (yes on one
tick in 440, and counted 450 times a motor). `sim/growfit.py` counts the yes-or-no answers as they are; the
ordinary training (`sim/fit.py`) is not changed yet, since that makes a new network that must be taught again.

**The growing** started at 01:18 by itself, was stopped at its third size for that fault, and started again at
01:20 (`data/grip/network/grow/grow.log`; the first, stopped run: `grow_first.log`).

**The page** says which turn's network is shown (the best, not the last).

## 2026-12-03, 02:00: the network grown, size by size

**Run**: 01:20 to 01:56. Eight sizes from 2×128 to 6×1024, each taught on the function's own tries until it got
no better; the fourth, sixth and eighth put in the function's place for all 616 tries.

**What it showed**: every size copies a little closer, and the curve bends flat long before zero. Nearly all of
the miss is at the few ticks where the function starts a new step of its plan; between them the copy is very
nearly exact. In charge: 61, 59 and 126 of 616 tries, against 324 for the fourth size after two turns of doing.
Size is not what is missing; the function's memory is, and teaching by doing is worth more than size
(`docs/lessons.md`, "About the network that copies grip").

**On the website**: "How grip works" draws the miss against the size (three small drawings: the strings, the
angles, the wrist) and says how each tried size did in charge (`web/status.py` `grown`, `web/page/app.js` `grown`).

**Not done**: `sim/fit.py` still counts "done" 450 times a motor; why the third turn of teaching falls; the
measurement of what the function's step is worth to the network.


## 2026-12-03, noon to evening: what the function remembers, and the network that answers the notebook too

**The owner** (noon): the function should have no memory and no side effects; what is its memory? And the yes-or-no
counting must be looked at.

**Found**: nothing is kept inside grip (asked again all 545 088 recorded moments, it gave every recorded answer
exactly), but its note is its memory, and the network was not given it. Measured on the same network taught three
ways: the note is two thirds of the strings' miss and nearly all of the miss at the sudden changes
(`docs/lessons.md`, "About what the function remembers"). `sim/fit.py` now counts the yes-or-no answers as they are.

**The owner** (12:11): then the network is to put out the note too; the function's output is to be exactly
the network's output, memory and inputs and all.

**Built**: `robot/grip/twin.py`, `twin.toml`, `sim/twin.py`, `sim/twinfit.py`, `robot/grip/test_twin.py`. The note
as one row of 218 numbers; the network answers how it changes. Three faults found and put right: the half-made
change of step (two networks: decide, then answer), the moments just after a missed change (asked of grip itself,
23 451 of them), the clocks (kept as counts of ticks).

**Where it stands**: with grip's own note it copies the strings two to three times closer; in grip's place 0 of 616
tries (lifted in 78). Not on the website's switch; "How grip works" says where it stands.

**Not done**: the row turned back into grip's note, and with it teaching by doing on one shared notebook; the plan
of the first tick; the first network taught again with the yes-or-no answers counted rightly.

## 2026-12-03, evening: the notebook's choices taught so that late still counts

The owner, 18:23: one tick that decides everything is tiny in the training; coming a tick late is counted as wholly
wrong; rewrite it so that it can match, then train on real cases with a score for every thing done well
(`docs/owner.md`). Measured first: the function asked a few ticks late still makes its change nine times in ten; the
network never made some changes at all. **Built**: `robot/grip/decide.py` (the notebook's words, yes-or-no entries
and clocks as choices; a word only follows a word it was seen to follow), the first network taught by it
(`sim/twinfit.py` `choosing`; `python sim/twin.py fit first`, a minute), `sim/twin.py off` counting changes on the
tick, late, and made where grip makes none. **Result**: every change on the tick on the taught tries, 94 of 100 on
those kept out; about 27 changes a try that grip does not make; in grip's place still nothing (`docs/lessons.md`).
**Not done**: the row turned back into grip's note and teaching at the moments the network reaches itself; a score
to train against in the world; a smaller notebook. The old decision weights are kept as `weights_as_changes.npz`.

## 2026-12-03, 19:15: a fourth level, "done, untidily"

The owner, looking at the network's grid: much red, yet many of the red ones lift the thing and set it down.
**Built**: `robot/grip/levels.py` `did` (a failing try still got the job done: lifted, carried, set down standing
within `near_mm` = 30 of its place; read from the judge's whole verdict), the level "rough" where every failing try
is such, `sim/check.py` stores `did` with each try, the website draws a violet triangle and each such try's mark cut
across its corner. The network's designed tries were filled in from the verdicts `sim/trynet.py` had recorded (the
same network, the same tries: all 616 agree); the in-between things were tried again without films. **Result**: the
network's 44 things: 6 clean, 8 moved, 9 done untidily, 21 fail; tries 324, 115, 177. The six things for another
grip have no such mark (their verdicts were not recorded). **Not done**: a film of every try of the network's
things (one a thing now: about 640 more films, three quarters of an hour on six processes).


## 2026-12-03, 19:43: a page that shows how each machine is built, and a fifth level

The owner wanted to see exactly what goes into and comes out of the function and each network, and one more mark.
**Built**: `web/inside.py` lists, for the function, the first network and the network with the notebook (its two
networks), every value in and out, in groups, with its kind (a number, yes or no, one of a few, a count of ticks,
whether an entry is there), each network's layers and how many numbers the teaching set (read from the trained
weights), and the function's steps as a flow with what ends each (its numbers from `robot/grip/grip.toml`). The
notebook's entries are read from the teaching's layout and given plain words by hand (`PLAIN`); `web/test_inside.py`
checks that the lists add up to what each network really takes and gives, and that no value is shown by its name
in the code. The page: `#inside-grip`, `#inside-network`, `#inside-twin`, linked from both Grip pages and from
"How grip works". The level "lifted" (`robot/grip/levels.py` `lifted`): every try gets the thing off the table, but
one does not finish. The marks' colours go red, orange, yellow, yellow-green, green (the triangle is yellow now,
not violet). **Counted**: the function's notebook is 181 entries, 121 numbers, 5 counts of ticks, 55 neither (14
yes-or-no, 4 one of three, 10 words, 27 "is this group of entries there"); 88 more are settings, the same in every
try. The network's 44 things: 6 clean, 8 moved, 9 untidy, 2 lifted, 19 never off the table. **Not done**: nothing
in the grip or the networks was changed; the rebuild the owner points at (nothing discrete out of the function) is
a question in `docs/plan.toml`.

## 2026-12-03, 20:20: the website reaches the owner's phone

The owner wanted to look at the site on the phone. `web/server.py` now also listens on this computer's own Tailscale
address (asked for with `tailscale ip -4`, nothing in Tailscale changed; `web/site.toml` `tailscale = true`), so only
the owner's devices on Tailscale reach it; not on the home network. Checked from this computer on both addresses.
The phone did not answer over Tailscale at first (its Tailscale was not connected); once it was, the owner opened
the site on the phone and it works.

## 2026-12-03, 21:00: one tick drawn with lines

The owner asked for "a diagram with lines": where the input comes from, how it moves through the two networks and
where the output goes. `web/inside.py` `wiring` describes one tick of each machine, `web/page/app.js` `wiring` draws
it at the top of "How it is built", tall and narrow so that it reads on a phone: the senses, the outside and the
notebook go in; the first network decides, the second answers; the hand's orders go to the motors and the new
notebook comes back in at the next tick (dashed).

## 2026-12-03, 23:00: the notebook's choices listed in the open

The website had been stopped by the chat program at 21:42 and the owner's phone got nothing; started again (it
only runs while the chat program keeps it up: the owner was asked whether the computer should keep it up itself,
not answered). The owner then asked which the notebook's yes-or-no questions are and whether they could be on the
page. "How it is built" now has, for the function and for the network with the notebook, a card under the drawing:
"What in the notebook is not an ordinary number", 60 entries in five kinds, each in plain words with the answers it
may have (10 names, 14 yes-or-no, 4 one of two or three, 5 counts of ticks, 27 that say whether entries are there,
shut). `web/inside.py` `chosen_of`, and `WORDS`, `VALUES` for every answer in plain words (the step's answers in the
order of the flow); `web/page/app.js` `chosen`; a test that the list is what the first network decides and holds no
word from the code. Nothing under `robot/` or `sim/` was changed.

## 2026-12-03, 23:15: the network with the notebook taught by leading; a night of it started

The owner: "let's just start the training for the new model", then "for the night". What could be started at once
was only the fitting on the function's own tries, done already; the training next in his order was letting the
network lead the hand with the function correcting it, and that needed the way back from the network's row to the
function's notebook. Built (`sim/twinteach.py`: `Book`, `kinds`, `back`, `lead`, `try`, `teach`), checked (the same
answer from the rebuilt notebook in 77 944 of 77 945 recorded ticks), rehearsed on two things, and started for the
night at 23:42: up to 20 turns, no new turn that would end after 06:30. A first start of three turns was stopped
after two minutes when the owner said "for the night". New in `robot/`: `twin.bounded` (a number in the network's
notebook stays within the room the function uses and as much again to each side) and `[teach]` in `twin.toml`.
`sim/twinfit.py` reads the moments of the last three turns beside the function's own tries. Before any turn the
network alone passed 0 of 616 tries and lifted in 72. The owner was told that "just start" was read as "not the
rebuild of the function now"; that question stays on "For you". `docs/lessons.md`, "Taught by leading".


## 2026-12-04, 05:35: the night of leading ended; it taught nothing, and why

Eight turns ran from 23:43 to 05:35 (a ninth would not have ended by 06:30). The network alone was worse after
every turn: before, 2 of 616 tries passed and 76 got the thing off the table; after a turn at most 4 and 12. The
script kept turn 3's networks (it counts passed before lifted); the ones from before the night were put back by
hand, and every turn's are kept beside them. Read from the night's own tries, without a new run: 118 of the
notebook's 144 numbers are written by the function at a few moments and then only carried; the network, writing
the notebook itself, changes them at nearly every other tick until they stand at their bounds; the function,
asked what it would do with that notebook, carries the wrong numbers on, so the teaching has nothing that puts
them right; and for the numbers it does rewrite, what is taught is a correction some thirty times the usual size,
which drowned the rest of the fitting (the motors' miss on what was taught went from 0.001 to 0.07).
One thing was tried the same morning, without training and without a change to the grip or the network (a
scratch run of all 616 tries, 10 minutes): the 100 carried numbers that the function only writes when a choice
changes were copied exactly at every other tick. The network from before the night then passes 22 tries and
lifts in 106 (2 and 76 without it), none of the 22 among the 88 tries kept out. The wear is a cause, not the
only one.
Decided by this: `sim/twinteach.py teach` is not to be run again as it is. What it points at is the rebuild already
asked of the owner, now worded "Rebuild the function so that it has next to nothing to remember?", its first part
being that what is worked out once is handed in as given at every tick. The plan's text on the website was cut
to what stands now. Nothing under `robot/` or `sim/` was changed this morning. `docs/lessons.md`, "What the night
of leading showed".


## 2026-12-04, morning: no rewrite; the function drawn as a machine

The owner read the night's result and said they do not want the function rewritten ("jag orkar inte att vi ska göra
om allt"); their idea instead is to put small networks in the function's place piece by piece, each first matched
exactly to its piece, kept only if at least as good, merged slowly (`docs/owner.md`). Found while answering, and
told them: the plan is worked out by the function at the first tick of "take" and never changed (but for the step
aside), and each closing copies its fixed settings into the notebook (its whole state is kept, settings and all), so
a large part of the notebook the network must carry is not memory at all. Handing the plan and the settings in at
every tick needs no rewrite of the function.
They asked for a drawing of the function as a machine to see where to begin. `web/inside.py` `flow()` now gives the
three orders as chains of steps, each step what is done every tick and the decision that ends it (by feel, a clock,
an order, the simulation, at once), the turns a step may take (stepping aside; checking what it landed on; the thumb
on a finger, opened and tried again), and the four closings with their steps for closing and for letting go, each
with how many of the 44 use it (`closings_used`, from the last check and `ways.PLAIN` read without importing it).
`web/page/app.js` `flowOf`, `chain` draws it right under the drawing of one tick on "How it is built" (the function).
What the drawing shows: the orders differ little; hold is the closing going on, putting down keeps it and lets go its
way; the feel is almost all inside the four closings, so a cut by closing (or by a closing's step) fits better than a
cut by order. Nothing under `robot/` or `sim/` was changed.

## 2026-12-04, afternoon: what the notebook holds; three networks proposed

The owner still could not see what the notebook is, and asked for a clearer picture of it; also whether the outside
is static, whether one network could steer the fingers every tick given the state but never changing it, with
something else deciding the state, and how the plan could be learnt from 44 things. `sim/notebook.py` reads the
function's notebook at every tick of the 616 recorded tries (`data/grip/network/twin/notes/`) and sorts every entry by
how it changes: the same in every try; written at the first tick and never changed; written once later, when
something is felt; changed now and then (a step begins, something happens); a clock; changed most ticks. It writes
`data/grip/notebook.json`; `web/inside.py` `holds()` and `web/page/app.js` `holdsOf` draw it on "How it is built"
under the drawing of one tick. `inside.TOLD` picks out, by meaning, the entries that are parts of what the function
told the hand (its last answer: the wrist's place, how far each joint is told to close, the strings' extra pull).
What it found: 274 numbers in all (one try holds 116 to 176, by closing); 129 settings (42 of them the old project's,
copied into the closing), 52 worked out at the first tick for the thing, 27 its own last answer; 66 memory: 31
written when a step begins or something happens, 17 written once when felt and then kept, 5 clocks, 13 that add up
how far along a small move it is. Of the 40 numbers that change every tick, 27 are its last answer.
The outside: the order changes three times a try; the thing as numbers never changes; where the thing is comes
through the senses every tick, and the function reads it only at the first tick (the plan) and when it lets go.
The function's planning (`ways.way`) takes about 2.6 seconds a thing and needs no simulation.
Proposed to the owner (`docs/plan.toml`): a mover, a decider, a planner, each first copying its part exactly; the
mover first. Nothing under `robot/` was changed.

## 2026-12-05, evening: the mover

The owner: "Yes, the mover". `robot/grip/mover.py` (`mover.toml`): the function runs every tick and keeps its notebook;
a network is told that notebook as it leaves the tick, without what the function told the hand (`mover.TOLD`, the
same list as `web/inside.py` `TOLD`, and the two yes-or-no places that only say whether the strings were told to
pull), plus the moment, where the wrist was told to be seen from the plan's places (`near`, in the hand's own
directions) and its own last answer; it answers the motors and the wrist, and the function says when an order is
done. Its examples are made from the twin's tables in seconds (`sim/mover.py tables`; the row the live mover makes
agrees with them, `same`), fitted with PyTorch in 40 seconds (`sim/moverfit.py`). Copy on the tries kept out: strings
0.0038 of their travel, wrist 0.006 mm a tick. In charge (`sim/mover.py try`): 462 of 616 tries, 22 of 44 things
every try, lifted in 544; kept out 61 of 88; the 17 things in between 4 every try and 108 of 238 (the first network 4 and 109). The small pinch from above and the heavy grip fail. Tried and not kept:
without its last answer (24 lifted of 70 against 40); four ways of made-up moments with the hand shifted off its
plan (`[shift]`, off): worse every time (`docs/lessons.md`, "About the mover"). The website: a third way on the Grip
page's switch (`web/status.py` `WAYS`, page `#mover`, `sim/check.py --by mover`), and the mover on "How it is
built" (`inside.mover_box`). Asked of the owner: a night of teaching it by doing, the function keeping its own
notebook. Nothing in the function was changed.

## 2026-12-17: a short look at teaching the mover by doing; the function with a shaken hand

The owner, back after twelve days, could not read the question on the "For you" page (it was rewritten in plain
words) and asked what the function, its notebook and the three networks are; then said yes to trying, as a short look
of half an hour to an hour, not a night, and asked for the function itself to be tried with the kind of small errors
a network makes ("off by a millimeter ... give it to the function and see how it handles it"). They also want to look
into renting a computer to go faster: the tries are what take the time (processor cores, not a graphics card).

Built: `sim/practice.py` (`shake`, `lead`, `teach`, `look`, `back`; numbers in `robot/grip/mover.toml` `[practice]`,
`[shake]`), and `sim/moverfit.py` takes more examples beside the tables. Nothing in the function was changed.

Found (`docs/lessons.md`, "About the mover"): the function passes 120 of 132 tries with the hand up to 1 mm off and
97 with it up to 3 mm off. (Too dark: that error jumped every tick; see the next entry.) Practice made the mover much worse, 158 of 220 tries, then 51, then 32: it learnt the
function's corrections and lost the ordinary moves. The mover of before is back in place. Asked of the owner: one more
short look with the mover told where the function wants the wrist.

## 2026-12-17, evening: the function made to bear a rough world

The owner, on the result above: "om det är så att funktionen failar när det är 2 mm snett, då måste vi göra
funktionen bättre. Det måste ju vara mål 1. Lägg på någon form av noise ... testa sämre servon och massa olika noise
och grejer, och bara få den att bli bättre och iterera." The networks wait.

Built: `sim/rough.py` and `sim/rough.toml` (fourteen kinds of trouble and all at once; `--set`, `--only`, `--tries`,
`--table`), `sim/run.py` `run(..., rough=...)`, the website's page In a rough world (`web/status.py` `rough`,
`web/site.toml` `[[rough]]` for the plain names, `docs/plan.toml` `[rough]` for its words).

Changed in the function (`docs/lessons.md`, "About a rough world"): every touch reading smoothed over 30 ms
(`grip._felt`, `[feel]`); the landing on the table slower, at 0.1 N, and up again until nothing is felt
(`closing._Land`, `[land]`); the small pinch's press put right twice as fast (`[level] hold_deg_per_Ns`); the wide
grip's squeeze no faster than its motor winds (`[span] pull_max_N_per_s`).

Measured (88 tries: 44 things, two tries each): everything a little wrong at once 69 → 82; the hand hearing 30 ms
late 17 of 36 on the 18 most fragile things → 87 of 88; noisy touch 22 of 36 → 88 of 88; motors off their place 76 →
79; the wrist 2 mm off 84 → 86. The exact check is as it was: 45 things every time, 630 of 700 tries (43 clean and 1
moved on the table of the 44; a big bottle is now clean). `docs/checks.toml` has three checks from this evening: the
second (22:58, 43 things, 626 tries) is the gentler squeeze that was tried and taken out.

Corrected: the afternoon's "120 of 132 at 1 mm, 97 at 3 mm" came from an error that jumped at every tick; with an
error that sways the function as it was passed 84 of 88 at 2 mm.

Left: the two-point pinch of a light thing with the thumb's motors a degree or two off (asked of the owner: go on,
or a demand on the motors); a macaron, a gherkin and a cherry tomato now and then not lifted; a jar lid with a hand
put together wrong; a bread loaf sliding 5 mm when the hand hears late. The mover and the other networks were taught
from the function as it was: they run, and are not measured again. Nothing is committed.

