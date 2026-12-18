# Lessons

What we found out, so nobody has to find it out again. Read this before changing grip or a run. The old grip project
has much more on the closing itself (`/Users/oloftingskull/Eget/hand-sim/docs/grips.md`, `docs/plan.md`, `CLAUDE.md`).

## About the results

- **The old results leaned on numbers found for each thing** (2026-11-21). The old project gripped 76 of its 81 things
  every time, each with about ten numbers of its own found by a search. With the standard numbers and nothing per
  thing, 9 of the 50 designed things pass. The old ways of gripping are not general; the searches hid it.
- **What passes with standard numbers**: a can and a toilet roll taken round the side; small things pinched from above
  (carrot, cork on its side, matchbox, macaron, gherkin, cherry tomato, egg).
- **What fails, as seen in the films**: the hand closes its fingers past a narrow standing thing (salt shaker) and
  lifts without it; a tall heavy bottle slides in the hand; small standing things are knocked over or turn in the
  pinch; for seven things (too big, too thin, too flat) no way of gripping can even be worked out.
- **The new function is the old behaviour in a new form**: with the same standard grip, eight things gave the same
  numbers through `sim/run.py` as through the old project's own trial. A difference between the two is a bug here.

## About taking a standing thing from the side (2026-11-21)

- **What the hand feels is not what is on the thing.** A touch pad sums everything in its volume, the hand's own
  parts too. Round the salt shaker the hand felt 1.7 N at the thumb and 0.5 N a finger and said "holds it": all of it
  was thumb on fingers; on the thing there was 0.1 N. Look at the simulation's own forces on the thing
  (`world.contacts()`) beside what the hand feels before believing a hold.
- **This hand's fingers go right round anything up to about 50 mm wide** (98 mm of finger; `robot/bodymap/reach.py`
  is the map: 36 mm → the tips end 40° past the front; 66 mm → 30° short of it; 76 mm → 50° short; 90 mm → just past
  the far side; 105 mm → at the far side). Under 50 mm the thumb has nowhere to press: the fingers close first and the
  thumb lies over them.
- **The old standard pull of the outer finger joints only shapes the fingers.** Their own springs take 12 N of the
  tendon to bend round a 66 mm thing and 17 N round a 36 mm one; the standard pull is 12 N. Round a narrow thing the
  fingers took their shape and pressed nothing. The pull must be the curl (by the width) plus the press (by the weight).
- **Every finger pushes a wide thing towards the wrist; only the thumb pushes back, and its motor is the weak one**
  (it stalls at about 8 N). While the thing stands on the table the table's friction hides this. When it is lifted, a
  pressing thumb is pushed back to the end of its travel and the thing shifts 5 to 15 mm in the hand. **A thumb that
  stands at the end of its travel from the start is a wall**: fingers first, drawing the thing in against it (wine
  bottle: 15 mm of sliding → 1 to 3 mm).
- **Pulling harder with the outer joints only helps where the last segment presses into the palm** (the map's
  `into_palm`: 0.56 for 76 mm, 0.2 for 90 mm, under 0 from 100 mm). Round a 90 mm bottle the fingers lever it 6 mm out
  of the palm; it falls back when lifted and slides 7 to 14 mm. Standing it 6 or 12 mm nearer the wrist would let the
  fingers round it, but then the old calculation finds no way in for the thumb. Not solved.
- **Boxes are not round things.** Fingers first and a harder pull made two heavy tall boxes worse (the milk carton 8 →
  0 of 14, the pasta box 10 → 2: the fingertips bend round the far corner and press with their ends). The heavy rule
  is for cylinders only; boxes are untouched and are their own kind.
- **The thumb comes in 7 mm clear of the thing, and fingers that close first push the thing those 7 mm across the
  table.** The hand now slides along its fingers until the standing thumb feels the thing, then closes (grip's "meet"
  step): tea box pushed 15 → 4 mm, milk carton 18 → 6, wine bottle 12 → 7. Letting go, the hand backs off to where it
  stood before that slide: left touching, the thumb rubbed a bottle 25 mm along as the hand backed out.
- **A wall presses nothing by itself.** The first heavy rule counted on the thumb for 16 N of the press. It held the
  76 mm bottle at 1200 g and at 500 g and dropped it at 700 to 1050 g: a lucky fit, found by trying the same bottle at
  other weights. Counting on the fingers and the palm for all of it holds it from 450 to 1500 g. **Try a rule on the
  same shape at other weights and widths before believing it.**
- **A box is stood in the hand by its side between thumb and fingers**, not by how far it sticks out of the palm (the
  old calculation's mistake: it treats everything as round). The pasta box was 17 mm too far out on the fingers and
  shoved 2 cm; the cereal box 65 mm too far, beyond the palm, and pushed over.
- **48 mm stands square in this hand** (thumb at its stop to fingers folded at the first joints). A wider box is
  wrapped round its far corner and pushed onto the thumb: fingers first, the thumb a wall (tea box 12 → 14, milk
  carton 8 → 14). Tried and worse for such boxes: standing them 10 or 21 mm further out on the fingers; closing by
  the outer joints; a harder pull.
- **Fingers first is not for everything from the side**: round things that can roll are swept away by it (a grapefruit
  pushed 47 mm, a sweet potato 229 mm), a box that stands square is better with the old closing (pasta box 14 against
  12), and a low thing (a tuna can) is shoved either way.
- **A grip that settles when the thing leaves the table** is the thing to look for when "it slips in the hand": print
  where the thing is in the hand, tick by tick, across the first 0.2 s of the lift.

## About pinching a small standing thing from above (2026-11-22)

- **The fingers are a ramp, not a wall.** The thumb is 3 cm longer than the fingers, so for both tips to reach a thing
  from above the palm tilts and the fingers lean 30 to 45 degrees (more for a narrower thing), their tips towards the
  thumb. A standing thing touches only a fingertip's lower edge. With the palm level the thumb's tip is 26 to 32 mm
  below the fingertips whatever its swing (the old map's level pinch at other swings is a thumb pressing the index
  finger's side: not a pinch).
- **Two points do not hold a thing upright.** The old pinch puts the fingertip's edge level with the thumb's tip. On
  a 16 mm thing the edge is then 4 mm below where the thumb's flat face ends (`robot/bodymap/pinch.py` is the map):
  the thing turned between the two and lay back against the ramp, 20 to 30 degrees, and fell when set down.
- **A flat face and an edge partway up it do.** Thumb swung to -10 degrees (its flat then faces the row of fingertips
  squarely; at the old 5 degrees it is 10 degrees askew), leaning in from the palm as far as still leaves 10 mm of
  opening on each side (lift 77 degrees for 16 mm, 83 for 24 mm, 90 from 36 mm), the hand turned so that the thumb's
  last segment points straight down: the fingertips' edge is 8 mm up its 37 mm flat.
- **This thumb's last segment gives way under load.** Its two outer joints share one string: when the flat is pressed,
  one joint bends and the other straightens, and the flat turns. Squeezing by more bend turned it 10 to 25 degrees and
  the thing with it. Squeezing by leaning the whole thumb in at its root (the old pinch's "by lift") turns it 6
  degrees: the standing cork went from 0 to 14 of 14 with nothing else changed.
- **The lean's window is narrow.** 10 degrees of lean presses 0.16 to 0.25 N. At 5 and 7.5 degrees the 15 and 20 g
  things are dropped; at 16 and 24 the flat turns and everything slips. A little extra bend on top (0.02, 0.04):
  worse. Bringing the flat in leaning back 3 or 6 degrees: the lipstick box better (9 → 12), the matchbox on its edge
  worse (12 → 4). The depth of the pinch below the top (8, 11, 25, 35 mm): no better, and near the table much worse.
  So this pinch carries about 33 g at most, and the thinnest tall things (16 to 18 mm, 15 to 20 g) are at its edge.
- **A thing of a few grams is never felt.** The hand's touch threshold is 0.3 N; a 15 g thing pressed 0.2 N never
  reaches it. The old pinch waited out its 3 seconds every time. Grip's `LeanIn` says "holds it" when the thumb has
  leant in as far as it may.
- **A tall thin light thing falls at the first touch**: pushed above 13 mm (half its width over the table's
  friction) a 16 mm lip balm tips rather than slides, at 0.02 N, a tenth of what the hand can feel. When the hand is
  5 mm off, one side arrives first and tips it; mostly the closing rights it again, sometimes it rolls out sideways.
- **The closed thumb reaches lower than the open one**: 13 to 20 mm below the fingertips' edge when closed and
  leant in, 8 to 17 when open (`ways._reach_m`). The old plan only allows for the opposite, so near the table the
  thumb landed on the table open and then jammed against it as it closed: a thimble turned 14 to 20 degrees. The hand
  now backs off the table, after landing by touch, by what the closing thumb will reach.
- **A low thing: the thumb leans in less.** The further the thumb leans in from the palm, the higher on its flat the
  fingertips press; so for a thing too low for the usual shape the lean is taken back until the fingertips press 4 mm
  below its top with the thumb just clear of the table (a 16 mm dice: the thumb nearly straight out of the palm, the
  fingertips only 2 mm up its flat, the fingers leaning 43 degrees). A thing 38 mm wide and 16 tall (a tea light) is
  beyond it: with the thumb straight out it still reaches 20 mm below the fingertips.
- **Where the fingertips press below the top matters with the table near**: 21 mm suits the standing cork (14 of 14);
  at 15 it slips in 2 tries; at 31 and more nearly everything fails. (The first version meant 15 and, through the
  landing, did 21 for things near the table: the numbers of that night's depth tries are 6 mm off for those.)
- **The simulated thumb matches the map where it matters** (the flat 15.8 mm from the fingertip against the map's 16.0,
  1 degree from upright), but the open thumb does not straighten fully (30 mm of opening against the map's 36).

## About things on the table (from the old project, 2026-11-20)

- **Round things had no rolling resistance at all**: a tomato nudged at 5 cm/s rolled on for ever. It is now a guess
  (0.03 of the weight; the old project's `config/objects.toml`), not measured against a real tomato. Here the spheres
  get it through the old simulation, by their shape. **The lying cylinders do not**: in the old project only the named
  vegetables had it, so here a cucumber, a carrot and a can on its side roll on for ever once nudged (the cucumber
  ended up to 45 cm away). Whether a thing should have it is a property of the thing, to be put in
  `sim/world/things.toml`; the owner (2026-11-21) would rather make it hard than easy.
- **Thick long things lying down are dragged 4 to 6 cm** while the whole hand closes over them: the thumb comes down
  first and hardly feels a thing that rolls; the hooked fingers touch with their tip ends, feel nothing, close all the
  way and drag the thing under the palm. Four ways round it were tried on a zucchini; none worked. Ideas not tried: the
  wrist moving against the drag while the fingers close; laying the hand along the thing instead.
- **Letting go**: opening the hand at once lets one side go first, and the other flicks the thing away. Letting both
  sides out slowly, the side that is ahead waiting for the other, stopped a tomato rolling off; but as a rule for
  everything that rolls it made an apple and a lemon worse. It is not in the new function yet.

## About pinching something heavier: a box lying down (2026-11-22)

- **The thumb settles when it presses.** Its two outer joints share one string. A press on its last segment pushes
  the middle joint open until it is at its stop, and the string that frees bends the last joint more (8 parts to 6).
  Traced on a stock cube: middle joint 18 to 5 degrees, last joint 8 to 20, while the thumb leant in 10 degrees and
  pressed 0.2 N. Only with the middle joint straight is the thumb stiff. The light pinch stops before that, which
  is why its lean had such a narrow window. Plan for the settled shape (`pinch.settle`, `pinch.firm`).
- **Past that, the root alone opens the last joint again**: the flat tips back and presses the box's top edge. **A
  fixed share of string for each degree of lean curls the last joint under the box**: it was lifted 2 mm off the
  table before the lift began, and rolled 5 to 12 degrees. What works: the hand reads its own joints and pulls the
  string in or lets it out until the last segment is at the planned tilt, and only once the middle joint is straight.
- **Leaning in, the thumb slides along the row of fingers** (its root's axis is 35 degrees askew to its outer
  joints'): 13 mm for 10 degrees, towards the index finger. At the end of the row a long box swings round that one
  finger as it leaves the table (16 degrees). The thumb must stand inside the row, a finger on each side of it.
- **Swinging the thumb with its last segment held upright slopes the row**: at the row's middle the little finger
  is 2 cm lower than the index, and the fingertips press at four heights. Keep the row level along the thing and let
  the swung thumb lean sideways instead (18 to 30 degrees); its leading long edge still lies against the thing.
- **The four fingers are a weak wall.** They stand at their stop held by one string, and "fully closed" pulls that
  string 40 N (10 mm past the stops at 4000 N/m; its motor can pull 80, and the old project's hand clips a command
  at fully closed): about 1.1 N at the fingertips in all, not each. Measured: at 1.1 N the index finger's first
  joint gave 2.7 degrees. The old project's notes say 1.8 N a fingertip; that is not what the simulation does.
- **So a harder squeeze is not better.** A 100 g box: at 1.0 N it slides out, at 1.5 N it holds (the index finger
  gives a little), at 1.85 N it swings round in the hand. The pinch from above carries about 100 g with this hand.
- **One thing at 14 of 14 was luck, twice in this round.** The toothpaste box passed all 14 tries with two
  different squeezes that both failed on made-up boxes of other widths and weights. Always try the siblings
  (a scratch script that calls `sim.run.run` on made-up things).
- **Tried and dropped**: the thumb kept straight and closed by its root alone (stiff, but its end is then 22 to 38 mm
  below the fingertips, too low for anything under about 35 mm tall); the thumb swung to the middle of the row.
- **Tried in memory only, not adopted** (the old project's hand unchanged): "fully closed" pulling the strings 20 mm
  past the stops (80 N). 100 g boxes pass 14 of 14 and a 150 g one 10, but the 50 and 60 g ones got worse. Not a
  clear gain as it stands; it changes every grip, so it is the owner's call.

## About a heavy round thing lying down, the whole hand over it (2026-11-22, looked into, not solved)

- **What a run shows** (cucumber, 300 g, tick by tick): the hooked fingers' first joints are at 26 to 30 degrees, far
  from their stop, held by 24 N of string (of 80); each fingertip presses the cucumber 0.23 N and the table 0.37 N.
  Their inside faces feel nothing (the touch is at the tips' ends), so the old closing stops pulling. The thumb comes
  in bent (16 and 43 degrees) and soft; at the lift its middle joint straightens, its press goes from 2 to 3 N, and
  the cucumber sags 18 mm in the hand, then falls out at 7 cm up.
- **The sums**: held 25 degrees under its middle by the fingers and 15 by the thumb, with the skin's friction, 300 g
  needs about 1.35 N a side at the very least (1.6 and 1.4 with the thumb at the middle's height). At full pull the
  fingers' first joints give about 2.8 N in all and the thumb's root 2.7 N. Possible, with a margin under 2.
- **Tried, none kept**: the fingers feeling with their tips' ends (the old project's switch, for all hooked fingers:
  can 4 to 8 of 14, cucumber 2 to 0, tomato 12 to 10); both sides closing evenly (worse); the fingers pulled by their
  strings' own force (56 N and 32 N): they sweep the cucumber 27 to 50 cm past the soft thumb; a straight thumb: the
  old calculation finds no place, the thumb meets the table before it is under the thing.
- **Left to try**: the thumb first, leant in until its middle joint is straight (as in the firm pinch), then the
  fingers pulled by their strings' force against it; and the fingers' tips lifted off the table before they pull.

## About Hand 3 and the level pinch (the night of 2026-11-23)

- **A change to the hand's shape breaks every grip shaped round the old one.** With the thumb at 0.77 of its length
  and nothing else changed, 7 of 50 things passed every try (18 before): the grips from the side with the thumb as
  a wall survived, every pinch from above did not (its fingertips ended 14 to 20 mm beyond the thumb's flat). The
  old project found the same on 12 November. A new hand means making the pinch again, not adjusting it.
- **With the thumb as long as the fingers the pinch is simple** (`pinch.level`): palm level, the fingers at their
  stop straight down as a flat wall as tall as they are long, the thumb leaning in 13 to 30 degrees with its end
  level with the fingertips' ends. Shapes exist for 6 to about 45 mm; the hand opens 51 to 53 mm, so things over
  about 40 mm have too little room.
- **What decides the shape, found by reading runs** (`sim/story.py`):
  - a round thing lying down must be pressed at its middle's height or under it. With the thumb's end 5 to 8 mm
    above the fingertips' ends it pressed a carrot 2 to 3 mm above its middle, pointing 8 to 16 degrees down: the
    carrot was pushed onto the table, the skin's hold was used up, and it rolled out as it was lifted;
  - a thing with upright sides wants the thumb's inside face square to the fingers: swung 15 to 30 degrees it
    presses with a corner, and a thing standing 5 mm towards the index finger is then pressed with the thumb's
    side. For these the thumb's end may ride a few millimetres above the fingertips';
  - a short thing is pinched between the thumb and one fingertip (the thumb opposite that fingertip's middle); a
    long one with the thumb inside the row, a finger each side.
- **The thumb's root holds a place, not a force**: 3 Nm a radian, so 1.9 degrees of lean for each newton at its tip.
  The lean allowed must grow with the press wanted (a banana needed 1.8 N and got 0.8 N from a fixed 8 degrees),
  plus a margin for the thumb settling later than planned (5 degrees on the banana).
- **The thumb often presses with the round end of its tip**, which its inside faces do not feel: let it feel with
  its tip too (`closing._WithTip`), or it leans to the end of its travel thinking it touches nothing.
- **Light things want a light press**: the old least press of 0.6 N rolled a 5 g grape out of the hand. Now just
  over what the hand can feel (0.35 N).
- **Things that had never worked and do now** (first full family run): the cucumber (2 of 14 with every earlier
  hand) and the egg, both 14 of 14; the banana 14 (10 before); the tea light 14 (2 before). The cucumber is pressed
  4.7 N by the thumb 6 mm under its middle and 4.0 N by all four fingers; it turns 2 degrees while carried.
- **Still to do with this pinch**: thin lying things (a marker 15 mm, a chopstick 6 mm, a table knife): the thumb's
  point cannot get lower than about 10 mm above the fingertips' ends at narrow widths, which is above their
  middle. They need the fingertips swept along the table, not this pinch.

## About the grips from the side with Hand 3 (the morning of 2026-11-23)

- **"Fully closed" is a weak pull, whatever the motor.** A string told fully closed is told a place 10 mm past the
  stops, which is 40 N. Through the fingers' levers that holds 3 N against a box. Folded to their stop, the fingers
  were pushed open by a thumb pressing 8 N, and a 520 g box and a 1 kg bottle slid in the hand. A stronger motor
  changes nothing until the hand is told to pull harder: fingers told fully closed are now held there as hard as
  the thumb will press them (44 N of string for each newton at their tips). The 1 kg bottle: 12 to 14 of 14.
- **What the fingers' insides feel is no guide round a box**: a box's corner under the last segment pressed 6 N and
  the fingers felt 0.2. So the pull is worked out, not felt for.
- **A thing that needs more than 6 N a side is drawn against the thumb as a wall**, round or not (8 N and round
  things only, with the long thumb). A 350 g can: 6 to 14 of 14; a 520 g box: 2 to 12.
- **A box that sticks out past the fingers turns about the line between thumb and fingers.** One 190 mm deep has its
  middle 46 mm beyond the middle of the fingers' hold; it dipped 11 degrees and slid 19 mm at every lift. The press
  must hold the turn as well as the weight: 1 + (how far beyond) / (a quarter of the fingers' length) times as hard.
  The 190 mm box: 0 to 14 of 14, slipping half a millimetre; the same box at 600 g and one 220 mm deep too.
  **Not general yet**: made-up boxes 150 by 60, 190 by 40 and 120 by 60 mm still slide (2 to 4 of 14). Read from
  the force drawing: a box wider than 48 mm is held at its near corner by the fingers' first segments and halfway
  out by the thumb, two presses that are not opposite, and it swings round once it is off the table. Pressing with
  the fingers' outer joints instead held them still (1.5 mm) but with the nails.
- **The 85 by 45 mm box stays at 12 of 14.** It is held at its far corners by the tips of thumb and fingers, the
  palm at its back. Closing, the thumb's curl drags it 9 N downward against the table; at the lift that is let go
  and it slides 7 mm. Tried and not kept: the thumb kept still as a wall (pushed 8 mm backwards: its joints give),
  the thumb coming in already curled (it knocks things over on the way in), the thumb curling before the fingers
  close (a push of 0.75 N at 150 mm up tips a tall light box before it slides).

## About the wide grip from above (the morning of 2026-11-23)

A thing wider than the level pinch takes (over about 45 mm, up to about 110): the thumb straight down on one side as
a post, the fingers opened wide and curled on the other (`closing.Span`; where the hand goes is still the old
calculation's wide pinch, asked with the fingers curled). Each point below was one reading of a run's story or trace.

- **Fingers short of their stop hold by pull alone.** Told a place, their string pulls 54 N at the most: 1.2 N at the
  four fingertips together, whatever the motor can do. That is why the old wide pinch carried nothing over a
  chocolate bar. Grip may now ask a string to pull harder than its place asks (`pull_N` in its answer, for the first
  joints' string and the outer joints'); the fingers squeeze until the thumb feels the press asked for.
- **Straight fingers opened wide press on the top edge.** Opened, a straight finger leans in over the thing: it met
  a 45 mm block of butter on its top edge and pressed it 15 degrees downwards, onto the table. The fingers are
  curled so that their last segments stand upright (the curl among a few that stands the fingertips' insides
  squarest), and their outer joints' string holds that curl by what the joints say.
- **The thumb must come in straight.** Bent a little, as the old pinch closes it, it straightens when pushed (its
  middle joint opens to its stop): the fingers shoved the butter 18 mm across the table into it, and then thumb and
  fingers rocked against each other four times a second until it dropped. Straight, its outer joints are at their
  stops. So the thumb does not close at all: the whole hand slides until the thumb feels the thing, then the
  fingers close (the hand rising by as much as they swing lower).
- **The thumb's root gives 3 mm at its tip for each newton.** Held in place only by what its joint says afterwards,
  the thing was still shoved 9 to 15 mm as the squeeze built, and pressing harder made everything worse. Told
  further in at once, by exactly what the fingers are being told to press: butter 12 to 14 of 14, a 60 mm box 0 to
  14, and the shove is 3 to 4 mm.
- **From straight out of the palm the pressed thumb ends up pointing backwards** (6 mm): it comes in leaning 6
  degrees inwards.
- **A round thing wants the tips under its middle.** Level with it, they pressed a 300 g sweet potato 3 to 7 mm
  above its middle and 6 to 16 degrees downwards: squeezed up off the table, then out. With the tips 10 mm lower: a
  sweet potato, a can on its side (350 g, never solved before), a bun, a tomato, an aubergine: 14 of 14 each.
- **A thing with upright sides wants the tips well down it** (0.6 of its height below the top; the old 15 mm had
  the thumb's inside on the top edge): a tuna can 10 to 12, a 60 mm box 0 to 6 before the other changes.
- **Tried one at a time and not kept**: the thumb's string holding its outer joints from bending back (butter 12 to
  0), holding the thumb's place twice as fast (worse), pressing three times instead of twice what carries the thing
  (worse), choosing the shape by how the thumb and fingertips lean in the world (butter better, tuna can 10 to 2).
  All five together, before they were separated, took the jar lid from 14 to 7: **one change at a time.**
- **Not as clean as it sounds**: on a thing with upright sides the thumb still meets the top edge with the inside
  of its middle segment and presses 10 to 19 degrees downwards there (the butter's filmed run: 3.6 N, 42 mm up its
  45 mm, the fingers 3.1 N at 19 mm). It holds in all 14 tries and slips under 3 mm, but a person's thumb presses
  the side, lower. The thumb leaning in more was tried through "choosing by lean" and did not come out better.
- **Still open here**: a phone lying flat (12 mm high: the tips ride up over its edge), a long roll (held, but it
  turns 13 degrees), a bread loaf (no way in), a tuna can and a pasta box at 12 of 14.

## About letting go (2026-11-23, the owner: "tummen skjuter ifrån", "de fyra fingrarna släpper för snabbt")

Read from each run's story: who touches last, and how fast the thing moves just after.

- **The wide grip shoved things away.** Its fingers let their pull off in a sixth of a second while the thumb's
  root was still told to lean in by what they had pressed: the thumb, left pressing alone, pushed the thing after
  the fingers (a can on its side: 9 cm a second). Now the pull is let off over half a second and the thumb is told
  back by the same at the same moment; then the thumb leans back a little until it feels nothing (it met the thing
  at 0.3 N, the least it can feel, and that is enough to roll a round thing); only then the fingers open. The
  thumb does not otherwise move: grip moves the hand off the thing. A sweet potato, an aubergine and a tomato are
  left standing still; a can on its side moves 9 mm a second instead of 90.
- **The level pinch flicked round things.** Opened at once, the wall of fingers, bent by the thumb's push, sprang
  back as the thumb left (4 to 15 cm a second). Letting go evenly (the thumb backing off 4 mm a second for as long
  as it feels the thing, the wall drawing back at the same pace) leaves a carrot at 1 mm a second (it ended 54 mm
  off before, 5 now) and a cherry tomato still.
- **Only for things that can roll.** Let go slowly, a light standing thing is pushed 7 to 9 mm after the retreating
  wall by a thumb that is still leaning (3 mm for each newton); let go at once it moves 2 to 4.
- **Tried and worse**: letting only the press off first and opening afterwards (twice, two ways): the wall's
  spring then pushes a heavy round thing over the thumb's tip (a cucumber, 13 cm a second).
- **Not solved**: a cork on its side and a grape still roll off (3 and 1 cm a second after the thumb's last touch).
- **The simulation makes it look worse than a table would**: a lying cylinder has no rolling resistance here, so
  one left moving at 5 mm a second rolls on for centimetres. "Ends so far from where it was set down" is a poor
  measure for them; the speed just after the last touch is the honest one.

## Why the ones that fail only sometimes fail (read from the failing tries, 2026-11-23 07:50)

Nothing is random: each fails in one or two of its 14 placements and always the same ones. What differs is where the
thing stands against where the hand believes it is.

- **Lip balm, thimble (12 of 14)**: standing 5 mm towards the index finger. The thumb's tip is planned opposite one
  fingertip; 5 mm along the row it meets the thing off its own middle and presses with its side. It is held (0.3 N)
  and carried, but that is not a person's pinch, so it counts as failed.
- **Dice (12)**: 5 mm nearer the wrist. The thumb meets it high (17 mm up its 16 to 19) and presses 43 degrees
  downwards with its side.
- **Grape (12)**: 5 mm towards the index finger. The thumb rolls it 20 mm away before any finger is behind it;
  nothing ever presses it.
- **Macaron (10)**: 5 mm nearer or further along the fingers. The thumb pushes it 10 mm before a finger touches,
  then both press 0.1 to 0.3 N, which is the least the hand feels: it stays on the table.
- **Tuna can (12)**: 5 mm towards the index finger. Only three fingers are on it, the thumb is on its top edge
  pressing 10 degrees down, and it slides 6 mm at the lift (5 is the limit).
- **Pasta box (12)**: 5 mm further from the palm. Held by its far corners; the closing thumb drags it down 5 N
  against the table, and at the lift it slides 10 mm.
- **Phone lying flat (2)**: 12 mm high. The thumb is 10 mm up it, the fingers 5: both ride at its upper edge, and
  it slides out while carried.
- **Paper towel roll (2)**: the fingers press it 21 N at 80 mm up its 110, well above its middle and downwards;
  off the table it slides 18 mm in the hand.

One thread: the small ones all fail when the thing is 5 mm off **along the row of fingers**. The thumb is planned
opposite one fingertip, and a thing 16 to 18 mm wide has no room for being 5 mm off that.

## About rolling resistance, a disc on its rim, and a thing standing 5 mm off (2026-11-23, 08:10 on)

- **A little rolling resistance** (the owner: "lite, men inte för mycket"): a cylinder lying on its round side now
  has 0.01 of its weight (`sim/world/things.toml` `[defaults]`; round things like a tomato have had 0.03 since the
  old project). With the gentler letting go, every lying cylinder then ends within 1 cm of where it was set down
  (a cork on its side 9, a can on its side 8, a cucumber 6, a carrot 2). It is a guess, not measured on a real can.
- **It changed one grip**: a tape roll on its edge, taken across its 100 mm width, no longer rolled along to the
  fingers when the thumb met it, and the thumb was pushed 5.1 mm backwards (5 is the limit). A cylinder lying on
  its round side that is much shorter than it is wide is a disc on its rim, and is now pinched across its two flat
  faces, as a person takes a wheel: 14 of 14, and two made-up wheels too (80 by 30 and 60 by 20 mm). One 120 mm
  across has no way.
- **Why the small ones failed 5 mm towards the index finger**: by the hand's own measurements the thumb must swing
  20 to 30 degrees to stand opposite the index fingertip, and its inside face then meets a 16 mm thing 36 to 46
  degrees askew. It touches the thing off its own middle (half the thing's width times the sine of that: 5 mm),
  already near its edge; 5 mm more and it is on its side. The hand is now put that far along the row for a short
  thing, so the touch is at the face's middle: a lip balm, a thimble and a dice each 12 to 14 of 14. Not for a long
  thing (its thumb stands inside the row: a carrot and a gherkin lost 2 tries each with it). The other way round:
  2 of 14.
- **The wall first** (the owner: the hand should feel its way): the hand slides until a fingertip feels the thing,
  or as far as the thing can be, the thumb staying open, and only then the thumb closes. Built
  (`closing.LeanIn._to_the_thing`), switched off: it takes the dice to 14 by itself, but a grape from 12 to 10 and a
  tea light from 14 to 13. What limits feeling one's way to small things: a 5 g thing sliding on the table pushes
  back 0.025 N, and the hand feels nothing under 0.05. It cannot find a dice by touch; it can only push it against
  something. Next: work out why the grape gets worse, and whether the wall should stop short of a thing that rolls.
- **Still at 12 and 10**: a grape (the thumb rolls it away when it stands 5 mm towards the index finger) and a
  macaron (45 mm: the hand opens 4 mm each side of it, less than the 5 mm it may stand off; pressed 0.1 to 0.3 N).

## About thin things lying down (2026-11-23, two builds; lifted and carried now, not yet straight in the hand)

A marker passes all 14 tries (never lifted before) and a grape goes from 12 to 14; both roll 36 to 40 mm away when
the hand lets go ("moved on the table"). A table knife is lifted, carried and set down in 12 of 14 tries but rolls 11
to 16 degrees about its own length as it leaves the table (5 allowed). Each line below was one reading of a trace
(`sim/trace.py`: every joint on both sides, and every contact, tick by tick).

**How this hand is built, and what follows from it** (read from its model; the root of everything below):

- **Three strings for the four fingers' twelve joints.** One string closes all four first joints (2.25 mm arm each).
  One string closes all eight outer joints (1.75 mm at each middle joint, 1.25 mm at each last joint). The thumb's two
  outer joints share a third (8 and 6 mm). The joints' own springs are tiny (0.01 to 0.02 Nm a radian). A string told
  a place is a spring of 4 N a millimetre.
- **So every finger and the thumb changes shape freely under a press**, the string's length unchanged: the middle
  joint straightens and the last joint bends by the string that frees. The thumb's point goes back up to 8 mm in the
  hand, softly (0.2 to 0.45 N) before it is stiff; a fingertip up to 13 mm. And the four fingers press equally
  whatever happens, because they share their strings.
- **Only a joint at its stop is stiff.** Straight fingers at their first joints' stop are a rigid wall: that is why
  the level pinch works. Curled or short of the stop, they give.
- **In the air the hand's shape is not the shape it presses with.** The plan is now made for the pressed hand
  (`pinch.level(..., settled, hooked)`): the thumb settled, the fingers hooked.

**Why straight fingers cannot take a low thing** (the hand's map, no simulation): the thumb is as long as the fingers
and its root is 56 mm from theirs. To reach them it leans in, which lifts its tip: its point is never lower than about
10 mm above the fingertips' ends. On a marker (15 mm) that is over the middle; on a table knife (12 mm) at the top.
Curled a little, the fingertips come in and up to meet the thumb: pressed, the two points are level within 0.6 mm and
the thumb's face square.

**The first build** (afternoon: fingers at their stop and curled, the thumb squeezing by leaning in): the curled
fingertips, held only by a string told a place, opened 8 degrees and let a table knife be shoved 10 mm across the
table into them; pressed 0.7 N where 1.2 was asked; not lifted.

**The second build** (evening: the fingers squeeze by their string, the thumb stands; `ways._low`, `closing.Span`),
and what each trace added:

- **The fingers need room to close, and both sides' give uses it up.** Six degrees short of their stop, they arrived
  at the stop already: the thumb had gone back 8 mm and the fingertips 13.
- **The hand follows the thumb's give** (`Span._follow`): by what the thumb's middle joint says it has straightened,
  times the map's share, so that the thumb's point stays where it met the thing. Leaning the thumb's root in instead
  slammed it into the knife (2 N) and changed its shape.
- **The fingertips' round ends count** (`pinch.level_look`): each fingertip ends in a round bar across, 4.5 mm in
  radius, as the thumb's does. Counting only the pads' corners put the fingertips' point 2 to 3 mm too high.
- **Curled fingertips dip up to 4.6 mm lower in mid-swing than when they press.** They scraped the table on the way
  in, and the hand took the table for the thing. The hand now rides at a steady height by its own joint angles on
  the map (`Span._ride`).
- **On the table the thumb feels more than the fingers**: also what it takes to push the thing along the table
  (0.47 N for the knife). Squeezing until the thumb felt the press asked, the fingers pressed half of it and the
  knife dropped as it left the table. It squeezes to the lesser of the two sides now (`both`).
- **The squeeze waits for the hand** (`behind_mm`): squeezed on at once, the knife was shoved 8 mm into the soft
  thumb and pushed back.
- **A hooked tip is dragged open by the thing's weight.** The knife came 34 mm off the table and rolled out. The
  fingers' outer string and the thumb's are now held by what the joints say (drawn out: pulled harder, at once and
  for as long as it stays out). The thumb's is held as it stands when the press is reached: held to the plan's
  amount from the start, it wound itself in against the thing and the thumb's tip climbed a marker.
- **How hard to press**: at 0.6 N the marker turns 10 to 15 degrees and the knife is lifted in 10 of 14 tries; at
  1.8 N the marker passes 12 of 14 and the knife is lifted in all 14; at 3 and 5 N the hooked tips fold and nothing
  is lifted. There is no pressing through it.
- **Why a long thing turns in the hand**: the four fingers press equally (shared strings), so their push is centred
  at the middle of the row; the thumb can stand at most 11 mm inside the row, between the index and middle fingers
  (its swing stops at -10 degrees). Off the table that is a twist of 1.8 N at 19 mm, and the thing turns until the
  ring and little fingers stand at their stops. Fingers closer to their stop did not help (8 and 10 of 14).
  **What did**: the hand turned 5 degrees to the thing about the upright, its little finger's end away, as a person's
  is when picking up a pen. The ring and little fingers stand back; the index and middle fingers, which the thumb
  stands between, squeeze. The marker then turns under 2 degrees and passes 14 of 14 (at 10 degrees too; the knife
  is lifted less often at 10).
- **A flat thing 12 mm high rolls in this pinch.** The fingertips adapt by 2 to 3 mm (how far each hooks depends on
  its share of the press), so they end at another height than the thumb, and on a 12 mm side that tips the knife 11
  to 16 degrees as the table lets go of it. Planning the fingers 70 % hooked (what is seen) levelled the two sides
  on paper and the knife was not lifted at all in the one try. Bars 16 mm high (20 and 16 mm wide) are taken by the
  level pinch with straight fingers, 12 and 14 of 14.
- **The boundary between the two pinches** (`[level] over_mm`): a round thing lying down goes to the low thing's
  pinch if straight fingers would put the thumb's point more than 1.2 mm above its middle (it was 2.0). A grape,
  1.4 mm over, passed 12 of 14 with straight fingers and 14 as a low thing; a gherkin, 1.0 over, stays.
- **A gap, outside the designed set**: a round thing lying down 18 to 20 mm thick that weighs 60 to 100 g is lifted
  by neither pinch (0 of 14 with straight fingers, 2 of 14 as a low thing). At 14 to 16 mm and 12 to 30 g, and at
  24 mm and 100 g, they pass (14, 14 and 12 of 14). A 12 mm rod: 10 of 14.
- **Letting go of a round low thing is not solved** (it rolls 36 to 40 mm). Seen: when the fingers' pull is off, the
  bent thumb still presses 0.27 N, under the 0.3 N it can feel, and its middle joint springs back 8 mm; the fingers,
  told on to their stop while they pulled, press on by their place. Three tries, each one change:
  (1) the fingers told where they are, the hand drawing the thumb off until its joint is bent again, the fingers
  opening slowly: the marker stays through the opening, then the hand, going back to where it came in, carries the
  little finger over the marker's top (it is slow to open: all four first joints open by their own weak springs
  only) and flicks it 35 to 55 mm as it rises; (2) the same with the fingertips kept still on the table by their
  joints: the same flick; (3) the hand opening where it stands: a finger resting on the marker's far side drags it
  as it swings out, 130 mm. All three taken out again. **Next to try**: lift the hand straight up a few
  millimetres before opening, so that both sides leave the thing the same way.
- **Straight thumb, straight fingers and a tilted palm does not fit** (worked out on the hand's map): lowering the
  thumb's side makes the fingers lean over the thing with their tips away from it; they would touch its top edge
  with their pads, 12 mm up.

**Out of reach of any pinch with this thumb's tip**: its point is never under 5 mm above its own end. A chopstick
(6 mm), a stick of gum (3 mm) and a chocolate button (7 mm) need something else (a nail under the edge, or sliding
them to the table's edge).

## About the lowest things: the very ends, the tilted hand, and the simulated skin (the night of 2026-11-24)

The owner: pinch with the fingertips themselves; try until it works; lift it a little first and read each loss
(`sim/lift.py`). A chocolate button (7 mm, 2 g), a stick of gum (3 mm, 3 g), a chopstick (6 mm, 8 g). Not solved;
what each try showed:

- **The simulated skin is the wall.** One fingertip's round end pressed straight down on a thing resting on the
  table (`[soft_pads]` of the old project's hand: time constant 0.02 s, "half stiffness at first touch to 0.95 over
  4 mm", both tagged GUESS): 0.03 N at 1.5 mm of sinking and 0.33 N at 2.9 mm for a 200 g thing; 0.20 N at 2.8 mm
  for 20 g; 0.04 N at 2.6 mm for 2 g. So the skin sinks about 3 mm before it presses what the hand can feel
  (0.3 N), and deeper for a light thing (MuJoCo's soft contact is as stiff as the lighter of the two bodies is
  heavy). A real soft fingertip gives a few tenths of a millimetre at 0.3 N. A thing 7 mm high disappears into
  the skin: the thumb's end sank 1.5 mm into the button at 0.01 N and rode over it. **With a firmer skin**
  (`python sim/lift.py ... --sim hand.soft_pads.solref=[0.004,1.0] --sim hand.soft_pads.solimp=[0.8,0.95,0.001]`:
  0.25 N at 0.2 mm for 20 g; in memory, an experiment, never a result) the same pinch lifts the button 4 times of
  7. Every pinch that passes today was tuned on the soft skin (a marker sinks 3.6 mm into each fingertip at 1.1 N):
  changing it means checking all 50 again. The owner's decision (`docs/plan.toml`).
- **A curled fingertip pressed at its very end folds open.** The first try reused the low thing's pinch with the
  ends at the table. A press on the inside face of a hooked tip straightens the middle joint and hooks the last
  one; a press on the END un-curls both, and the string does not hold them: one string runs over all eight outer
  joints, and the fingers that touch nothing (they stand back, the hand being turned 5 degrees) curl in and take
  up the slack. The index finger alone pressed a chopstick 0.35 N with 540 N on the first joints' string, all of it
  going into the joints' soft stop (12 degrees past it). And the fingers that missed the thing ran on over it:
  the first joints share a string too, and a finger that is stopped hands its motion to the others, which jumped
  15 degrees in a tenth of a second and passed over a 6 mm chopstick. **Only joints standing at a stop are rigid.**
- **So: straight fingers at their stop, and the hand tilted** (`ways.ends_shape`, `pinch.ends`, `[ends]` in
  grip.toml). With the palm level a thumb as long as the fingers cannot bring its end down beside theirs (its root
  is 56 mm from theirs and 113 mm from their ends; it is 98 long). Tilted about the row of fingertips with the
  wrist's side lower (12 degrees for 18 mm), it can, the fingers leaning with their tips away from the thumb by
  the tilt. Not narrower than about 16 mm with every joint at a stop.
- **Tilted, the open thumb's end hangs 9 mm lower than the fingers' ends.** The first try crashed it into the
  table at 15 N on the way down. The hand now lands on the thumb's end, keeps its lowest point half a millimetre
  over the table by its own joint angles (`closing._Ride`, shared with the low thing's pinch), and the fingers'
  ends come down as the thumb leans in. They come down 6 mm beyond the thing (`beyond_mm`), so that they never
  land on it; the thumb's end sweeps the thing along the table to them (6 mm when it is seen exactly).
- **Measure the opening between the ends themselves, as they really lie.** The level pinch's measure took the
  leaning fingers' upper part for the nearest point (the wall stood 5 mm short of the button), and the thumb's
  end bar lies askew and tilted 12 to 25 degrees when the thumb leans in: it stands on one corner and leads with
  the other, 2 to 3 mm higher. `pinch.ends_look` puts the thing's cross-section on the table and finds where each
  end, bar and slab, first touches it, and which way that press points. A search over the thumb's bend and swing
  and the hand's tilt takes a minute and is remembered on disk (`data/cache/bodymap/`).
- **A straight thumb is rigid at once but stands 10 mm beyond the index finger along the row**; bent a little
  (0.08) it stands opposite the index finger and gives softly. These things are pressed too lightly (0.1 N) to
  straighten its middle joint: planned as straightened, it met the button 4 mm too high and tipped it over
  (0 of 7); planned as it is in the air, 4 of 7 (firmer skin).
- **How far the thumb may lean on past its planned place decides it** (`press_deg`; its end rises 1.6 mm a
  degree there): 0 degrees, it stops short, 0 of 7; 1.5, 3; 2 and 3, 4; 4, it climbs the button, 1 (firmer skin).
  It leans on because it wants to feel 0.3 N and the button needs 0.05. **Tried and taken out**: letting the
  thumb's own middle joint tell the touch (pushed 1.5 degrees straighter than in the air): 1 of 7.
- **A stick of gum is too low for these ends whatever the skin**: 3 mm high against round ends 9 and 10 mm
  thick, each can only press it 30 to 31 degrees below level (the skin holds to 39), and every tenth of a
  millimetre of sinking makes it steeper. With the firmer skin the thumb slid over it in all 7. It is not tried
  (`slope_max_deg` 30).
- **A chopstick**: no shape was found in which the two ends come 6 mm apart and press it within 30 degrees with
  the fingers straight. Not looked into further.
- **What is left for the button with a firmer skin**: seen 5 mm towards the thumb, towards the fingers, or along
  the row, it is pressed 0.1 N from both sides, little of the skin's hold used, and still stays on the table as
  the hand rises. Not read yet (`sim/trace.py` at the first centimetre of the lift).

## About a held thing that sags or rocks: the soft simulated skin again (2026-11-30)

The owner asked two things of the films: how a tuna can can slip when the fingers go into it, and why the phone
rocks and then falls. Both were read from the hold itself, every 20 ms (who presses where and how hard, how far the
thing has moved in the hand), with the skin as it is and with the firmer skin of the night of 2026-11-24
(`solref [0.004, 1.0]`, `solimp [0.8, 0.95, 0.001]`, in memory only: an experiment).

- **Fingers drawn inside a thing are the soft skin, not a hold.** The simulated skin gives about 3 mm before it
  presses what the hand squeezes with (3 to 4 N a side here). In a film that looks as if the fingers had gone into
  the thing. Nothing is locked by it: the thing is held by rubbing alone, on a spring 3 mm deep.
- **A tuna can (2 N) sags as its weight goes from the table into that spring.** Held at 3 N by the thumb on its rim
  and 3.5 N by the fingers, it drops and tips in the first 0.15 s off the table (3 mm and 3 degrees by its middle;
  the judging measures 6.3 mm against a limit of 5), then does not move again for the whole carry. In the try that
  fails, three fingers hold it 28 mm up and press it downwards while it is still on the table; in the tries that
  pass, four hold it 15 mm up and it sags 1 to 2 mm. With the firmer skin the failing try sags 0.3 mm and passes.
- **A phone lying flat (230 g, held by its 12 mm edges) bounces between the thumb and the fingers.** About five
  times a second, 3 mm each way, the thumb's press going between 2.9 and 3.9 N, and it never dies out: the mass of
  the phone on two soft springs, with nothing to damp it. Each bounce lets the edges slide a little: the presses
  walk up the edges from 5 and 10 mm to 15 mm in two seconds, and the phone drops out of the hand. With the
  firmer skin it does not bounce at all (0.8 mm moved in the whole carry) and two tries that failed pass.
- **What the firmer skin does not explain** (the small lift, 7 placements each, both skins): a macaron is left on
  the table in the same two placements either way (5 mm nearer the wrist or further out along the fingers than the
  hand believes: the thumb's tip and the wall of fingers do not come opposite each other); a pasta box is lost in
  the same one placement either way; a table knife still dips one end 4 to 8 degrees (11 with the soft skin).
  Those are faults of the grips.
- `sim/beside.py` is slow for a low thing (8 minutes for the four things): every changed thing it asks about has
  its pinches worked out from nothing.
- So the softness is not only about the lowest things. It decides every hold where a thing of a few hundred grams
  is squeezed with a few newtons. **Before changing a grip because a thing sags, rocks or creeps in the hand, try
  the same run with the firmer skin** (`sim/lift.py --sim ...`, or the scratch way of the day: `sim.lift._sim`
  before `sim.run.run`): if the fault goes away, it was the skin.

## About a high wide box from above: the bread loaf made smaller (2026-12-01)

- **The loaf was too big for the hand, and the owner made it smaller**: 280 x 110 x 100 mm and 500 g had no way at
  all; it is 220 x 90 x 80 mm and 260 g now (the same bread, by volume).
- **Why a box 90 or 95 mm wide and 80 high had no wide grip**: the tips were sent 0.6 of its height down its sides
  (48 mm), and opened that wide the fingers would meet the thing coming down; the old calculation then fell back
  to its own pinch, which lifted nothing in any try. A food box 90 wide and 60 high was fine (36 mm down). Now the
  tips go as deep as the first of 0.6, 0.5, 0.4, 0.3 of the height the hand has room for (`[span] depth_shares`).
  A thing that had a plan at 0.6 gets the same plan as before: every other thing's way was asked before and after
  and is the same, number for number.
- **What it gives, all 14 tries each**: 220 x 90 x 80 at 150 and 260 g: 14 of 14. At 400 g: 2 (it slides 9 mm and
  turns 5 to 7 degrees in the hand); at 550 g: none. 240 x 95 x 85 (315 g): 4 of 14, turns 7 to 10 degrees.
  250 x 100 x 90 (365 g): 2 of 14.
- **It passes with little to spare, and the story says why**: the thumb presses 79 to 81 mm up its 80 mm, the very
  top edge, pointing 9 degrees downwards; the fingers press 50 to 58 mm up and use 92 to 98 % of what the skin can
  hold. The two presses are 24 to 30 mm apart in height, which turns the thing. This is the fault the design page
  already names for the wide grip (the thumb meets the top edge with its inside); on a high thing it costs the
  hold. The next step is the thumb lower on the side, not more squeeze.
- **The firmer skin makes this one worse**: 260 g, the firmer skin (in memory): 0 of 14, it slides 12 mm and turns
  8 degrees in every try. The soft skin folds round the top edge and that is what holds the loaf today. So a
  firmer skin is not only a gain: it takes away holds that rest on an edge. Counted in the owner's question.
- **The same day, with the skin that sinks 2 mm: the real fault, and the rule that replaced the one above.** Every
  contact at the start of the hold (`sim/trace.py --touches`): each finger's *middle* segment pressed the top
  corner, 4 N each and downwards (the table carried 16 N more than the loaf weighs), and the fingertips hung loose
  37 mm down the side at 0.02 N. The thumb's middle segment the same. The fingertip is only 21 mm long: sent 32 or
  36 mm down, the middle segment comes down on the edge. So: **the tips go 0.6 of the height down an upright side,
  but never further than the fingertip is long** (`ways._wide_plan`; the stepped depths are gone, this covers
  them). Food box 2 → 14, bread loaf 0 → 14, butter and tuna can stay 14; the fingertips press level, 20 mm down,
  and the thing does not move in the hand. Still thin: the loaf at 400 g 10 of 14, at 550 g 2; 95 mm wide 4; a
  food box at 500 g none. The thumb still presses the top edge with its last segment, pointing 12 to 16 degrees
  down: that is what is left.

## About the skin: what sinking in does and does not do (2026-12-01, the owner's question, looked up)

- **The owner's intuition is right about a real finger and wrong about this simulation.** A real fingertip that
  sinks in makes a bigger patch and folds round a thin edge, so it holds better, also against turning. Here a
  finger is a rigid slab and the "skin" is only a spring between two rigid shapes that are allowed to overlap. The
  hold is the press times the skin's friction (0.8), the same at 1 mm in as at 4. Sinking adds no hold. It only
  takes: the thing hangs on a soft spring (it sags and bounces), and the hand feels it late (it stood 2 to 3 mm
  inside a thing before it felt 0.3 N, which is how a 7 mm button vanished).
- **The usual simple model is the "soft finger"**, and the simulation has had it all along: a contact that resists
  sliding (press x friction) and, because a soft finger touches with a patch and not a point, twisting about the
  direction it presses (press x a length that stands for the patch: 2.7 mm here, a patch of 5 mm radius). The
  engine has it built in, and a little rolling resistance on top (0.5 mm). What the simple model leaves out is
  exactly what the owner describes: the patch growing as the finger sinks, and skin folding round an edge. A thin
  edge pressed into a real fingertip is held against rolling by the skin on both sides of it; here it is not (the
  table knife).
- **A real fingertip is soft for the first newton and then stiff** (measured on people tapping a plate: soft under
  1 N, stiffening fast after). The owner pressed their own: 2 mm at most. So: `sim/physics/physics.toml` `[skin]`,
  about 1 mm at the first felt touch, 1.6 to 1.8 mm in a hold, 2.3 at most. Before: 2 to 3.4 mm and 3 to 4.8 mm.
- **The engine's spring is not a force for a depth**: the same press sinks a light thing deeper than a heavy one
  (the spring is set as an acceleration, so the thing's weight comes in). Measure the sinking in real runs (the
  deepest contact between hand and thing in the hold), never from the numbers.
- **A hold that rests on an edge loses with a firmer skin**: the wide grip's thumb on a high box's top edge (the
  bread loaf, the food box). The soft skin folded round that edge. The grip must put the thumb on the side.

## About letting go of a light thing: the thumb's end comes lower as it opens (2026-12-01)

- A dice (5 g) was held well and tipped over as it was let go, 6 tries of 14 with the skin that sinks 2 mm (none
  with the softer one, which gave way instead). The trace of the letting go: the thumb opens 16 degrees in a
  quarter of a second and for the first tenth of it feels *more*, 1.25 N where it held with 0.36. It swings about
  its root, 98 mm above: its end goes outwards and 7 mm *down*. Still sunk in the dice's side, it drags that side
  down and the dice goes over.
- So the hand rises by as much as the thumb's end reaches lower than when it began to open, from its own joint
  angles (`closing.LeanIn._leave_level`). Dice 14 of 14, and every small standing thing tried ends nearer where
  it was set down (a lipstick box 1.1 mm, from 2.9). Letting go slowly and evenly instead (as for a thing that
  rolls) also saves the dice but leaves it and a lipstick box 9 to 10 mm off: the thumb pushes them after the wall.
- **When a thing is disturbed as a side leaves, look at which way that side's end really travels.** A joint far
  from the tip moves the tip along an arc.

## About a thing as wide as the pinch opens: the macaron and the tape roll on its edge (2026-12-01, solved)

- **Print the heights before theorising** (a scratch script: how far each end stands over the table and from the
  thing, and how the thing lies, every tenth of a second). It showed at once what a trace of the joints and two
  rounds of stills had not: in the failing try the hand stopped coming down with its fingertips 11 mm over the
  table, where they should be 5.
- **The cause**: the pinch from above opens 54 mm at the most (fingers at their stop, the thumb straight down:
  it cannot open further). A thing 45 mm wide leaves 4.3 mm on each side, and a thing may stand 5 mm off. So an
  end comes down on the thing itself. Near the table the hand lands by feel and took the macaron for the table.
  On a tall thing (the tape roll on its edge, 100 mm) there is no landing, and the hand simply went on down with
  the thumb's end on the roll's top and pinched it by the top millimetre.
- **The cure, which is the owner's "feel its way"**: where the hand comes in less open than a thing may stand
  off, an end that touches early may be on the thing. The hand lifts 1.5 mm, steps away from that end's side by
  what it is short of open plus 2 mm (2.7 mm here) and comes down again; lower now: it was the thing, stay; not
  lower: it was the table, step back (`closing.LeanIn._land`). Moving in to a tall thing: an end that touches
  has come down on its top; stop, lift, step aside, go on (`grip._aside`). Macaron 10 → 14, tape roll 12 → 14.
- **A second fault behind the first**, found by trying the macaron heavier (45 g) and narrower (40 mm) before
  believing it: the open thumb's end hangs 5 mm lower than the fingertips' and is what lands; the hand then
  stayed at that height, the fingertips 5 mm over the table, their flat faces beginning 9.4 mm up. The thumb
  pushes a lens from low down, it tips (7 to 16 degrees), and its far edge slides in under the fingertips. Now
  the hand sinks as the thumb leans in and its end rises (`ride_take`: the lowest point stays where it landed),
  so the fingertips' ends come down to the table. Both variants 14 of 14. A macaron only 16 mm high: 12.
- **What it cost**: round things lying down end a little further from where they were set down (a cherry tomato
  6 mm, was 2; a cork on its side 8, was 4): still within the 10 mm. Riding while letting go as well was worse
  and is not done.
- **What did not work**: sending these things to another way of gripping. The next pinch down takes the macaron
  no better (10) and the tape roll worse (10, the thumb pushed backwards); the wide grip presses the macaron
  down at 37 degrees (0 of 14). The wall of fingers going to the thing first: no gain, ten others worse.

## About the pasta box: the fingers carried too little, and the thumb hooked its corner (2026-12-01, solved)

- 12 of 14 with either skin; the two that failed are the box seen 5 mm off one way, in both set-down places: it
  dipped an end 6 degrees and moved 9 mm in the hand as it left the table.
- **What found it: the heights of the wrist, of each end and of the thing, every tenth of a second, as differences
  from where they began** (a scratch script). Nothing moves a tenth of a millimetre until the lift. Then the hand
  rises 33 mm and the box 24: it slides 8 mm down the fingers in a fifth of a second and the thumb's tip is dragged
  down with it. Before that I had read "the thumb's friction points down 5 N" in the story for an hour and tried
  four things on the thumb; the fault was the fingers.
- **The fingers pressed 6 N, where the levers say 9.5**: that carries 4.9 N and the box weighs 5.1. In this way of
  gripping the thumb stands as a wall and the fingers squeeze the thing against it; the thumb's side gives way
  downwards (its tip sags 5 mm at 4 N) and carries nothing, in every heavy thing taken so (a wine bottle's fingers
  carry 13 N at 81 % of what their skin holds). So the fingers must carry the thing alone: they are held 1.4 times
  as hard (`[side] wall_share`), 9.8 N on this box, and it does not slide.
- **Then the two tries failed only on where the box was set down**, 13 mm off: 5 it was seen off, 4.5 it still
  moved in the hand, 4 the thumb nudged it letting go. The box is 85 mm deep and the thumb 98 long: its tip is at
  the far corner, and curled as round a round thing (0.45) it hooks round that corner and presses with its very
  end. Curled 0.3 (`[side] box_thumb_bend`) it lies along the face: 14 of 14, also at 700 g and as a box 70 by 40
  (350 g: 12). Straight is worse: the box turns 5 to 7 degrees.
- **Tried and not kept**: the box taken across its 85 mm (pushed away, 0 of 14, the cereal box too); the palm 7 or
  12 mm further from the box (worse); the thumb swung less or more (nothing).
- **The order mattered**: the straighter thumb alone, tried first, looked useless, because the fingers were still
  too weak. When one change does nothing, it may be waiting for another.

## About the table knife: a wobble as the table lets go (2026-12-01, not solved; a question for the owner)

- **What it is, measured from how the knife lay on the table** (not from the start of the hold): it rolls about
  its own length to 8 degrees within a twentieth of a second of leaving the table, and is back within half a degree
  of flat 0.4 to 0.6 s later. Carried, it lies flat (roll 0.3 degrees), one end dipped 3 degrees and swung 3 (7 and
  5 when it was seen 5 mm off). The judging counts the worst moment: 0 of 14 with the skin that sinks 2 mm.
- **Why**, from each side's press and how much of it lifts, every 60 ms (a scratch script on `sim.story.Story`'s
  rows): on the table the bent thumb pushes the knife *down* by 0.62 of its press (1.4 N at 2.3: along its own
  last segments, which point in and down), and the curled fingers pull it *up* by 0.38 of theirs (they close by
  curling, in and up). The table carries the difference, 1.5 N where the knife weighs 0.8. The two sides are 18 mm
  apart: when the table lets go, that is a roll, until the knife has turned far enough on the thumb's round end
  for the thumb to push level. Then the strings' slow holding of the joints brings both sides back.
- It is the shape of this pinch, not a number: the fingers' string three times as stiff: 9 to 10 degrees; the
  thumb's three times as stiff: not lifted, and a marker from 14 to 8.
- **A slow first lift by the hand itself** (the last step of taking: up 3 to 6 mm at 5 mm a second, then a third
  of a second still) makes the judging pass the knife 12 of 14. **That is not a cure**: the same 8 degree roll
  happens, now before the measuring starts. Not built. What it does do for real: a marker then ends within 6 mm of
  where it is set down (it rolls 30 mm away now), in all 14 tries; not understood yet.
- Not tried: the knife between a *straight* thumb and the fingers (a post pushes level), which needs its point
  lower than the hand's map says it gets; the hand rolled a few degrees the other way as it lifts.

## About the phone on its edge: three faults one behind the other (2026-12-01, lifted now, not yet held still)

A plate 151 by 76 mm, 12 thick, 230 g, standing on its long edge, pinched from above across its 12 mm.

- **The hand gave up in every try, and never reached the phone.** In the air, before any touch, the thumb felt
  6.5 N and the fingers' middle joints stood bent 69 degrees: the fingers' string held them at their stop with
  all the pull the thumb's whole press would need (148 N), they stood 4 degrees past the stop, met the thumb,
  which stands close for a thing this thin, and folded. The hand then came down with a folded finger on the
  phone's top. **Now the fingers are held only as hard as the thumb presses at that moment**
  (`closing.LeanIn.step`, `stop_pull_per_N`): from the usual 40 N up. The phone is pinched by all four fingers.
- **Then it swung 16 to 28 degrees seen from above, the moment the table let go.** Each side's press and lift
  every 80 ms: the leaning thumb carried the whole phone (+2.4 N, at all its skin holds) and the fingers pushed
  it down (-1.7): the thumb's end rises as it leans in and drags its face up. The hand now sinks by as much as
  the thumb's end rises, all the way (`LeanIn._thumb_level`; near the table this is the same thing that brings
  the fingertips' ends down to it). The thumb then lifts nothing before the lift; the fingers still push down
  1 N, because now it is their side that slides down the face while pressed. One of the two sides must slide.
- **The swing itself is the fingers' shared string** (as in "About thin things lying down"): the thumb stands
  between the index and middle fingers, all four fingers press equally, and off the table the ring and little
  fingers push the far end of the phone round until they lose it. The hand turned 12 to 17 degrees about the
  upright, so that those two stand back, takes the swing away, for this thing: what is left is a roll of 6 to 8
  degrees about its own length (5 allowed), because the thumb presses 22 mm up and the fingers' press is centred
  43 mm up. **But the same turn breaks other long things** (a toothpaste box 14 to 0, a carrot to 10, a tape
  roll on its edge to 12), so it is not built. Pressing harder is worse (9 degrees: the two sides fight harder).
- **Solved the next day, and not in the grip: the simulated joints' end stops were springs** (below). With firm
  stops the phone turns 2 degrees and rolls 1 as the table lets go: 14 of 14.

## About the joints' end stops: springs in the simulation, firm since 2026-12-02

- **What was seen** (the phone on its edge, each digit's press and each joint every 50 ms): on the table all four
  fingers pressed the phone equally, 0.85 N each, and the thumb 3.4 N opposite the index finger: the thumb reaches
  no further along the row (4 mm inside the index finger at its 25 degrees of swing; further round, its face stands
  50 degrees askew and no shape fits). So the fingers' press was centred 26 mm along the row from the thumb's, and
  the table's friction held that twist. Off the table the phone settled where the twist is none: the index finger
  2.3 N, the middle one 0.5, the other two nothing.
- **Why that took 14 to 20 degrees**: the wall of fingers was not a wall. Held at their stop by their string
  (146 N for this press), the fingers stood 2.5 degrees past it, and the one that then took the press came back
  1.4 degrees: about a millimetre a newton at the tips, as soft as the skin. And the index finger's two outer joints,
  which stand straight at their stop, bent 5.7 and 3.3 degrees backwards under 2 N, so its press walked up to its
  middle segment, 24 mm above the thumb's, and the phone rolled 6 degrees about its length as well.
- **It is the engine, not the hand**: MuJoCo makes a joint's end stop a spring whose give goes by how light the
  moving part is (the stop's force is worked out as an acceleration), and a fingertip weighs a few grams. A built
  hand's stop is plastic against plastic.
- **The cure** (`sim/physics/physics.toml` `[stops]`, put on by `sim/physics/old.py`): a stiffer stop (its spring as
  quick as the time step allows) and a little inertia on every joint that has a stop, as a motor and its string
  add. A joint then stands 0.1 degrees past its stop at most, and the phone on its edge turns 2 degrees: 14 of 14.
  **It was the fingers' outer joints that mattered for the phone** (those alone made firm: 14; the first joints
  alone: 0).
- **Two ways of making a stop firm that are wrong.** The stop's spring made near rigid: the light fingers chatter
  against it under the string's pull, 90 to 93 degrees and back, and the taking never settles. Much inertia (the
  0.0001 kg m2 the old model has on the thumb's root, on every joint): the stops are firm, but the fingers lag a
  tenth of a second behind what they are told, and a bread loaf (14 to 6), a food box and a big bottle slipped.
  With a tenth of that on the outer joints and half on the first, those three hold better than before.
- **What did not work for the phone, tried first**: the hand turned 4, 7 or 10 degrees so that the outer fingers
  stand back (8 to 13 degrees left: only the index finger then presses, and it bent backwards the more); the
  thumb's point midway between the index and middle fingers (its face too askew: the phone was thrown, 36 to 75
  degrees); with firm stops, the hand turned 3 degrees (worse than not turned).
- **Four grips had been leaning on the soft stops, and each was a fault that the softness hid:**
  - *A box from the side, square between thumb and fingers* (the pasta box, 14 to 12). Its fingers stand folded
    at their stop, and their press had been the string drawing them past it. A finger at a firm stop presses
    nothing: it is a wall. Letting the thumb lean in harder against that wall is wrong too: the thumb stands
    opposite the index finger, a rigid wall gives all its push to that one finger (3.7 to 5.5 N against 1.3 on the
    others), and the box turns 6 to 12 degrees. So does a thumb that leans until the fingers come off their stop
    (the first finger comes off alone). **What presses all four alike is the fingertips' own string**: the outer
    joints close onto the box's face (`[side] box_fingers_share`). Not for a box wider than stands square in the
    hand: there the fingertips reach round the far corner and curl onto their nails.
  - *A wide round thing from the side* (the grapefruit, 14 to 4). The old closing never closed its fingers again
    once they had felt the thing and lost it: the thumb pushed the fruit into the palm past the fingers' first
    segments, they felt it for a moment, and stood from then on 27 degrees closed pressing nothing. It was held
    between thumb and palm and fell at the lift (`closing.Claw`: they go on closing).
  - *A thing as wide as the pinch opens, standing 5 mm towards the fingers* (the macaron, 14 to 12). The wall of
    fingers brushed its side 2.4 mm before the table should come, just under the 2.5 that counts as early; the
    hand took it for the table and stayed 2.4 mm high, the fingertips' round ends pressed the macaron above its
    middle (their press pointing 22 degrees downwards) and squeezed it out during the carrying. **Which side
    touched says more than how early**: the open thumb's end hangs 4 to 5 mm lower than the fingertips', so a
    touch on the fingers while the thumb's end is lower cannot be the table (`[level] probe_lowest_mm`).
  - *The same on a tall thing* (the tape roll on its edge, 14 to 12). The fingertips came down on the roll's
    rim, 2 mm inside its face, already as the hand took its shape. The step aside then dragged the roll along:
    the fingertip was pressed 1.4 mm into it. The hand now goes straight up until that end feels nothing, and
    only then steps (`[take] aside_clear_mm`).
- **A rule from this**: where a grip is said to hold "at the stop", ask what presses. A stop holds a place; only
  a string that still has travel presses, and only a string presses several fingers alike.
- **How to see it again**: the scratch script of that day printed, from a `sim.story.Story`'s rows, each digit's
  press with where along the thing it is, and `row["joints"]` in degrees: a joint under 0 or over its stop is a
  stop giving way.

## About the toothpaste box: the thumb gives way askew (2026-12-02, solved the same day)

A box 150 by 35 mm, 30 high, 100 g, lying down, pinched from above across its 35 mm. 14 of 14 until the stops were
made firm; then 10 of 14, the four being those where it is seen 5 mm off along its length (and at 160 g: 2 of 14).

- **What was seen** (each digit's whole push in the box's own directions, every 40 ms): on the table the thumb
  pushed the box 1.1 N **along its length**, beside the 1.6 N it pressed it with; the fingers and the table pushed
  back. As the table let go, that push slid the box 5 mm along the fingers, the thumb's press halved for a fifth
  of a second, and the box ended hanging from the index finger and the thumb, one end 5 to 9 degrees down.
- **Why**: the thumb's root is a spring (1.9 degrees a newton), so whenever it is pressed its point gives way
  along the arc it leans on. By the hand's own shape, at the swing that puts the thumb's face square to a wide
  thing (-10 degrees) that arc runs 44 degrees off square: 1.2 mm along the row of fingers for every 1.2 mm in.
  The table holds the thing, so the point drags along it with all the skin's friction takes (0.7 of its press),
  and that leaves nothing to carry with. The string that bends the thumb's last joint drags it too, the other
  way. With soft fingers all four pressed and held the box against it; a rigid wall gives the push to one finger.
- **The arc is square at 33 degrees of swing**, where narrow things are pinched (a phone on its edge, a matchbox
  on its edge): that is why those hold, with the thumb's face 40 to 48 degrees askew. Face and arc cannot both be
  square with this thumb: its lean axis is 35 degrees from its face.
- **The cure** (`[level] square_swing_deg`, `ways.level_shape`): against upright sides the thumb is swung at least
  10 degrees, where face and arc are about equally off (20 and 24 degrees), if the hand then still opens 5 mm
  each side. It changes five things: a tea light, a cork, a matchbox, a stock cube, the toothpaste box. All pass,
  and so do the box at 160 g and 100 mm long, a matchbox at 20 and 30 g, a stock cube at 40 g. At 15 degrees a
  30 g matchbox loses two tries, at 20 ten: the askew face turns a low box. Not for a round thing lying down: a
  banana under a face 30 degrees askew turned 10 degrees.
- **Tried and taken out, each because it failed elsewhere** (do not try them again without a new reason):
  - the thumb's point half way up a thing with upright sides (this box 14, a lipstick box 14 to 12);
  - the thumb leaning in until the fingers feel as much as it does (every try turned 7 to 9 degrees, the phone
    on its edge 22: pressing harder makes a lopsided pinch worse);
  - a hair's rise of the hand before it says it holds (no difference);
  - the thumb's point midway between the index and middle fingers (this box 14; a matchbox at 30 g 0 and a
    toothpaste box 100 mm long 12, both 14 without it);
  - the thumb's swing following its lean so that its point goes straight in (this box 14, also at 160 g; but near
    straight out of the palm a degree of swing moves the point a third of a millimetre, so the swing went 9
    degrees and twisted the face: a banana 12);
  - the hand sliding along the row as the thumb presses (19 of the 20 things pinched from above pass, but the
    sliding fingers roll a tape roll on its edge away: 12, and the push along the box was still there).
- **A rule from this**: a part that holds by a spring gives way along its own arc, not along the way you want
  it to press. Ask the hand's map which way that is before blaming the grip (`hm.shape(...)` at a degree more
  lean; the scratch script of that day).

## About the network that copies grip (begun 2026-12-02)

- **What it is** (`robot/grip/network.py`, numbers in `network.toml`; `docs/grip.toml` `[[network]]` in plain words):
  105 numbers in, three layers of 512, 19 out, asked every tick like grip. Its note is plain bookkeeping, nothing
  learnt: the order and its clock, where the thing was seen when "take" began, its own last answer. The wrist's
  place is answered as a step from where it was last told to be, in the hand's own directions.
- **It is fitted with PyTorch, in this project's own `.venv`** (the owner's OK, 2026-12-02; `sim/fit.py`, run by
  `sim/train.py`). The first version wrote the layers and Adam out with numpy because nothing may be downloaded
  without the owner's OK: the owner called that the dumbest thing they had heard. **When only a download stands
  between the work and an ordinary tool, ask for the download at once.** The hand needs no PyTorch: the weights
  are plain arrays and `network.forward` is numpy, so the simulation's Python (with MuJoCo 3.3.2) is untouched.
  A million examples, 30 times through, three layers of 512: a minute and a half, most of it reading the examples.
- **`sim/train.py` keeps each try's rows once worked out** (`data/grip/network/rows/<hash>/`), in a folder named by
  `robot/grip/network.py` and its scales: change how a row is made and everything is worked out afresh. Do not
  edit `network.py` while a night of teaching runs.
- **Copying moment by moment is not doing.** Trained on grip's own 616 tries it answers almost as grip does on a
  try it has not seen (motors within 0.012 of their travel, the thumb 0.28 degrees, the wrist's step 0.02 mm a
  tick), and put in grip's place it passed 15 of 112 tries. A network that has only seen grip in charge has never
  seen the moments its own mistakes lead to.
- **The cure is to teach it its own moments** (`sim/examples.py --turn N`, `sim/teach.py`): the network runs the
  try, grip is asked beside it on the same senses with its own note, and the moment with grip's answer becomes an
  example. One turn: 198 of 616 tries, 6 of 44 things every try. Grip's note assumes its own answers were carried
  out, so on a share of the ticks they are (`[teach] grip_share`): else the hand strays and grip's plan says
  nothing sensible about where it is. Where grip cannot follow at all (it raises), no more examples of that try.
- **Never teach an answer grip itself never gives** (the night of 2026-12-02). The wrist's label is "where grip
  wants the hand, as a step from where the hand was last told to be". With grip in charge that step is at most
  2.8 mm a tick. Beside a network whose hand has strayed, grip's own place for the hand is somewhere else, and the
  label became "jump there this tick": 0.8 % of the answers over 3 mm in the first turn, 2.8 % in the second, 10 %
  in the third, 79 % in the fourth (the largest 970 mm). The network learnt to jump, strayed further, and was taught
  bigger jumps: 320 of 616 tries after the second turn, 167, 23, then nothing lifted. **The copy's own numbers said
  so two turns early**: "where the wrist goes next, off by" on the tries kept out went 0.3, 1.3, 5, 20 mm a tick.
  Read that line after every turn. Now the step is bounded in the label and in what the network may say
  (`network.toml [limit]`, `network.answer`, `said`): towards grip's place, as fast as grip ever goes. The rows are
  made from the recorded ticks, so the old examples are taught afresh under the new bound without being run again.
- **A night of turns must not be able to end worse than it began** (`sim/teach.py`): every turn's network is kept
  (`weights_turnN.npz` with its report and tries), the best is put back at the end, and a turn under half the best
  turn's tries ends the teaching (`[teach] stop_under`). The first night overwrote the best network three times.
  The spoilt turns' examples are in `data/grip/examples_spoilt/` (their moments are a jumping hand's: of no use).
- **The bound on the wrist's step was not the whole of it: the third turn falls again** (the night of 2026-12-03).
  Trained again on the first two turns under the bound: 324 of 616 tries, 14 things every try (8 without the
  bound, from the same examples: the jumps cost six things). The third turn, the network steering nine ticks in
  ten: 154 tries, 3 things; the spoilt night's third turn was 167. So the fall at the third turn is something
  else. Not found. The likely cause: grip's note assumes its own answers were carried out; steering one tick in
  ten it is beside a hand that is not where its plan thinks, and its answers (close now, lift now) are for the
  moment it imagines. To test: a turn at a share of a quarter again (does the fall come from the share or from the
  turn?), and how far the hand is from grip's own path in the third turn's examples.
- **A rare yes-or-no answer must not be brought to size like the rest** (`sim/fit.py` did until noon on
  2026-12-03; `sim/growfit.py` never after its first run). "Done" is yes on one tick in 440. Divided by its spread (0.047) a miss on it counts 450 times a miss
  on a motor: 92 % of the whole miss of a trained network was that one answer, and the worst 1 % of the moments
  carried 92 % of it. The training was mostly chasing one tick an order. Measure the miss part by part
  (`sim/train.py` `off`), never only the one number the training prints.
- **The network says "done" late**: a take lasts 0.6 to 2 s longer than grip's (butter 4.9 s against 2.8; a
  matchbox never, the run goes on when the time is up). `sim/run.py` goes on by itself when "take" has lasted its
  longest, so a network that never says "done" is not stopped by it, only slow.
- **`sim/run.py` reads grip's own note to know when letting go begins** (`note.get("step") != "down"`): the network's
  note has no step, so for the network the height the thing is let go at is measured as "put down" begins. A
  judging detail to put right before the network's put-downs are believed.
- **Where it stands after the night** (the kept network, two turns): from the side 130 of 154 tries, from above
  194 of 462. Fails: 150 not lifted, 97 slipped in the hand, 17 not held straight, 12 knocked over. In between: a
  plantain 4 of 14, which grip itself never lifts.
- **Growing it** (`sim/grow.py`, the owner's idea; Net2Net in the books; 36 minutes for eight sizes and three
  sizes tried in charge). Growing changes no answer (the miss before and after is printed, and equal to six
  decimals). From 2×128 (32 500 weights) to 6×1024 (5.4 million), on grip's own 528 tries: the strings 0.0098 →
  0.0058 of their travel, the angles 0.21 → 0.057 degrees, the wrist's step 0.019 → 0.0095 mm a tick; on the 88
  tries kept out 0.0098 → 0.0071, 0.21 → 0.078, 0.021 → 0.014 (the gap to the taught tries opens from the fourth
  size on). **Size buys little: 165 times the weights for half the miss.**
- **Where the miss sits is the finding.** At the largest size the median moment is copied to 0.0015 of a string's
  travel and 0.003 mm; 88 % of the strings' miss is in the worst 1 % of the moments, and 87 % of it within five
  ticks of an abrupt change in grip's own answer (a new step of its plan). "Done" is said at the right tick 535
  times of 1056. The network copies what grip does within a step, and cannot time the steps: that is grip's
  memory (its note), which the network does not have. A bigger network does not get it.
- **In charge, taught only by watching**: 3×512, 61 of 616 tries; 4×1024, 59; 6×1024, 126 (a bread loaf, a can on
  its side, a sweet potato, a tomato every try). The same 3×512 after two turns of doing: 324. **Teaching it its
  own moments is worth far more than size.**
- **Counting the yes-or-no answers as they are halves the miss at the same size**: 3×512 on grip's own tries copied
  to 0.012 of the strings, 0.28 degrees and 0.02 mm with "done" brought to size; 0.0062, 0.063 and 0.012 without.
  (Also longer training: 75 times through against 30.) `sim/fit.py` was changed at noon on 2026-12-03.
- **The growing's "flat" is impatient**: a size ends when the miss has not fallen by 1 % in four times through, at
  three step sizes; the large sizes ran 12 to 16 times through. A longer wait may bring them lower; it will not
  bring the step changes.
- **What came first and what did not**: the wide grip from above and the grips from the side (a bun, a tomato, a
  grapefruit, a can, a spice tin: 12 to 14 of 14) before the pinch from above (a dice, a matchbox, a phone on its
  edge: 0), where a millimetre and a degree decide.
- **The examples are 616 files a turn in `data/grip/examples/` (180 MB a turn)**, the weights and what was measured
  in `data/grip/network/`. Not in version control: on a fresh copy, `sim/examples.py`, then `sim/teach.py`.
- **Things in between** (`sim/world/between.toml`, the owner: "prova objekt som ligger någonstans där emellan"): 17
  things between the 44 in size and weight, never trained on. After one turn: the 44 it was taught 204 of 616
  tries, the two tries of each kept out 36 in a hundred against 33 for the twelve taught, the 17 in between 73 of
  238. All a third: **what it has learnt carries over; it has not learnt enough.** Say these three numbers
  apart every time (the owner asked for exactly that).
- **The function on the things in between: 14 of 17 every try**, a jam jar 13 of 14 (set down 10.2 mm off), and
  **a cracker box (140 by 50 by 38) and a plantain (170 by 48 across) never lifted**: lying things about 50 mm
  wide fall between the pinch from above (to 45 mm) and the wide grip. A gap in grip, found by this set; not
  worked on yet.
- **The check runs any way of gripping** (`sim/check.py --by network`, `--set between`): results and films in
  `data/grip/[network/][between/]`, one film a thing for the network (14 a failing thing would be 500 films). The
  website's Grip page flips between the ways (`web/status.py` `WAYS`).
- **Not known yet**: how many turns it takes; whether three layers are enough; whether it needs a memory of its
  own.

## About what the function remembers (2026-12-03, the owner: "funktionen ska ju ha no side effects")

- **Nothing is kept inside grip, but its note is its memory.** Asked again every one of its 545 088 recorded
  moments (616 tries, the recorded senses, no simulation), it gave every recorded answer to the last digit. With
  the note counted among what it is asked, every tick stands by itself; without it, not.
- **What the note holds**: the order and the step and the step's clock; the plan made in the first tick of "take"
  (the way, where the hand ends up, the way in, the closing and its numbers); where the wrist was last told to be,
  the path it is on and how far along; the closing's own state (40 to 70 entries a closing: has the thumb touched,
  have the fingers landed, calm for how long, tried again how many times, how far slid); where the thing lay in
  the hand as the hand arrived; a nudge; whether it stepped aside. `note["way"]["fn"]` is the closing itself under
  a second name (the same object, kept so by `deepcopy`): written out as numbers and read back, the two would part.
- **Four steps run on a clock**: taking its shape (0.4 s), the way in (a path of a set time, 1 s on average),
  opening to make room (0.8 s), backing out (0.6 s). The thumb's meeting, the closing, the lowering and the
  letting go end by feel, with a time limit behind. Of a try's 8.8 s: closing 2.2, held by the outside 3.0.
- **The first network was not given the note** (only the order's clock, where the thing was first seen, its own
  last answer). That, more than its size, is why it could not copy exactly. Measured: the same 3×512, the same 30
  times through grip's own tries, asked three ways. Typical miss, taught (kept out):
  as it was: strings 0.0081 (0.0085), angles 0.157 (0.162) degrees, wrist 0.0155 (0.0181) mm a tick;
  with the step, its clock and the path's progress: 0.0042 (0.0045), 0.130 (0.143), 0.0116 (0.0147);
  with the whole note: 0.0027 (0.0030), 0.124 (0.129), 0.0102 (0.0103).
  The share of the strings' miss within five ticks of a jump in grip's own answer: 0.80, 0.56, 0.09. What is left
  with the whole note is spread evenly: the ordinary miss that size and longer teaching wear down. "Done" on the
  right tick: 0, 1, 345 of 1056.
- **Grip can be asked again without the simulation**: `sim/twin.py notes` rebuilds the feel from a recorded row
  (the closings use the pads, the pulls, the closings told, the servos, the ends and the joints; never the time
  or the joints' speeds) and replays a try in 1 to 30 s; all 616 in 20 minutes on six processes. It gives grip's
  note at every tick, which the examples do not record.
- **The yes-or-no answers are counted as they are in the ordinary teaching too since this day** (`sim/fit.py`);
  the network on the website was taught before that and has not been taught again.

## About the network that answers the notebook too (`robot/grip/twin.py`, begun 2026-12-03)

- **The notebook as one row**: 218 places for every way of gripping together: 144 numbers, 27 that say whether
  entries are there, 47 for words (which step, which closing, what the closing is doing). 88 more entries are the
  same in every try (settings) and left out. The layout is read off the notebooks (`sim/twin.py tables`,
  `data/grip/network/twin/layout.json`): a new closing or a new entry means laying out and teaching again.
- **It answers how the row changes, not the row**: no change is nought, so a number it only carries along does not
  wear. A number is told from its mean over all tries and sized by its spread **but by no less than a quarter of
  its range**: the first fitting sized each by its spread alone, and one entry that is nearly always the same
  value counted 200 times all the others together (the "done" fault again, in another place).
- **Asked with grip's own notebook it copies closely**: strings 0.0022 (kept out 0.0028) against 0.0081 without
  the notebook, the same size and the same thirty times through.
- **In grip's place it failed at the first change of step**, for a reason worth keeping: grip switches on a hair
  (the clock reaches 0.40 s; the thumb's pad passes its threshold), a network answers smoothly. At the tick of a
  switch one network alone answers the mean of switching and not: the step's word is rounded back, the clock is
  half reset, and it has written itself a notebook grip never had. It stood in its first step for 155 ticks.
  **Two networks**: the first decides the yes-or-no, counted and word entries; the second, told the decision,
  answers the numbers and the motors (told grip's own decisions it copies five times closer still). That cured the
  half-made change and not the missed one: the switches made on a clock or a felt threshold were decided on the
  right tick 0 times of 88 (shape to in, close to held), those made by a new order from outside every time.
- **A missed switch is a moment grip is never in, so it must be asked for**: one tick late the notebook says
  "still taking its shape" with the clock at 0.40, and no recorded moment looks like that. Because grip keeps
  nothing inside, it can be asked anything: `sim/twin.py notes` asks it, after every change of a word, a yes-or-no
  or a count in its notebook, what it does 1, 2 and 3 ticks later had the change not been made (the old notebook,
  its running clocks further on, the later tick's senses). Those are taught beside its own moments
  (`x_late.npy`), never measured against.

- **A network cannot count hundredths**: grip leaves its first step when its clock reaches 0.40 s; as one number
  among hundreds 0.38 and 0.39 are 0.011 apart after sizing, and even with the just-missed moments taught, the
  change was decided 6 times of 264. The five clocks (the step's, the path's, the closing's calm and ease, grip's
  rest: found as the entries that are always a whole number of ticks and tick on) are kept as counts, written out
  in twos besides (nine digits), and of each the first network says one of four things: stays, ticks on, starts
  again at nought, or at one. They do nothing else in 545 000 ticks. After that it left its first step on tick 39
  or 41.
- **Where it stood at the end of 2026-12-03**: asked with grip's own notebook, kept-out tries: strings 0.0036
  (taught 0.0024), angles 0.155 (0.124) degrees, wrist 0.019 (0.013) mm a tick; "done" on the tick 88 of 176, never
  wrongly. (Before the just-missed moments were added: 0.0028, 0.123, 0.0100: they cost some closeness on grip's
  own moments.) In grip's place: 0 of 616 tries, lifted in 78 (4 before the clocks). On recorded senses its steps
  run shape 39, in 129, then "make room" and "held": after going in, its notebook goes to steps that do not follow.
  The plan it writes in the first tick is off by 0.18 of the entries' size (one tick a try: 528 examples of the
  hardest moment).
- **Built the same night (see "Taught by leading" below); as it was written before**: the row turned back into grip's note. With it grip can be asked at every
  moment the network itself comes to (teaching by doing with one shared notebook, in the simulation or along
  recorded senses), instead of the hand-made family of just-missed moments. It would also end the suspicion about
  the first network's third turn (grip beside it following a notebook of its own). To turn a row back: the 88
  settings left out, the closings' two settings tables, `way.fn` as the same object as `fn`, lists against tuples
  against arrays, and "not there" against "none" for each entry.
- **Each look cost 45 minutes** (replay 20, tables 3, fitting 11, the tries 12). The quick looks that found every
  fault needed no simulation: the networks writing their own notebook along a recorded try's senses, and where
  their first decided entry differs from grip's.

### The choices, taught as choices (2026-12-03, evening)

- **What was wrong** (the owner's diagnosis): a word or a yes-or-no in the notebook changes on one tick in hundreds.
  Taught "how does the entry change" by squared miss, the network learnt "it does not": on the tick it missed a
  third of the changes, "the fingers feel the thing" 120 times of 120, and asked three ticks late still 300 of 300.
  It is the network that predicts a sine curve by saying the last value again.
- **The function does not need the tick.** Asked 1 to 3 ticks late with the notebook as it was, it makes the change
  then in 3 460 of 3 795 moments (kept out). Its conditions mostly stay true: a clock past its time, a press that
  has been right for 30 ticks. The other tenth is inside the closing.
- **What is taught now** (`robot/grip/decide.py`, `sim/twinfit.py` `choosing`, `[decide]` in twin.toml): every
  decided entry is a choice among the few values seen (60 choices, 160 numbers answered), cross-entropy, half of
  every batch moments where a choice changes or a late moment, a miss there counted 10 times. A minute to fit.
  Result with grip's own notebook: taught, 24 377 of 24 377 changes on the tick, "done" 1 056 of 1 056, 8 tries of
  528 with every choice right on every tick (before: none); kept out, 3 796 of 4 029, "done" 170 of 176.
- **The price**: changes grip does not make, 4 311 on the taught tries and 2 419 on the 88 kept out, most in the
  two clocks that start again when the hand is not calm (a felt force wavering round a limit).
- **Do not let each choice be early by itself** (`early = 2`, tried and taken out): the step's clock started again
  two ticks before the step changed, and in grip's place the hand stood in its first step for 170 ticks. The
  choices of one tick must change together; grip's late answers are whole, an allowance per choice is not.
- **In grip's place it still passes nothing** (a salt shaker, a can, a wine bottle: 42 tries). Along recorded tries
  it is no test past the closing: the recorded orders change at grip's times, not the network's. In the examples
  "held" always lasts one tick and "holding" 300 (the outside answers at once), so the network learnt that
  "holding" follows "held" whatever the order is.
- **A try that breaks the physics** (the wine bottle: "insufficient arena memory") kills its process, and
  `sim/twin.py try` then waits for ever at 0 % load. Stop it; try the things one at a time.
- **What is hard for a network in this function**, in order of what it costs: one tick in hundreds that decides;
  many entries that must change together in one tick; a count that must reach an exact number; a felt force
  wavering round a limit; numbers written once and used for the whole try (the plan: one tick a try, 44 things);
  turning between the hand's directions and the room's (products of two inputs); and its own notebook, which
  nothing corrects. Between the changes the function is straight lines and steady rates, and those it copies.

### Taught by leading, the function asked with the network's own notebook (2026-12-03, night; `sim/twinteach.py`)

- **The way back is built** (`Book.overlay`): the function's notebook that says what a row says. It is not made
  from nothing: the function's own notebook of the tick before is copied and only the entries where the two rows
  differ are written into it, so the settings, the closing's two tables and the entries that are only ever empty
  stay as the function wrote them. `python sim/twinteach.py kinds` reads off the recorded tries what kind each of
  the 250 entries is and the 88 settings' values (`kinds.json`; again whenever grip or the things change).
- **It was checked the hard way** (`python sim/twinteach.py back`): every tick's notebook of two tries of every
  thing made into a row and back **from the first tick's notebook alone**, and the function asked with both: the
  same answer and the same next notebook in 77 944 of 77 945 ticks, never a notebook it could not go on from.
- **A clock is the tick added n times, not n times the tick**: the function leaves a step when its clock reaches
  a number, and 12 × 0.01 is not 0.01 added twelve times in the last digit. `Book.count`.
- **Writing its own notebook, the network adds to a number for ever**: the first rehearsal had notebook numbers of
  10 000 000 000, and nothing to learn from. Every number is now kept within the room the function was seen to use
  and as much again to each side (`twin.bounded`, `[note] most_spreads`), in the teaching and alone.
- **The function cannot go on from some of its notebooks**: the network names another closing than the plan's in
  the first tick (the hand then holds the notes of one closing and the name of another), or says the thumb is
  holding before it has touched. No answer, so nothing to teach at that moment; the mistake itself was taught the
  tick before, when the function was asked and said otherwise. The notebook is then set back to the last one the
  function wrote itself and the function leads the next stretch, so that the try goes on (`[teach]`).
- **Who leads changes in stretches of about 40 ticks**, not tick by tick: the function's stretches take the hand
  further into the job than the network gets alone, and the network's stretches start from every part of it.
- **A try that breaks the physics engine no longer stops everything**: `each` waits `try_wait_s` for a try and
  goes on without it.
- **The fitting is quick**: once through half a million moments in 11 s on the graphics processor. The slow parts
  of a turn are the tries.

### What the night of leading showed: the function is no teacher for a notebook it did not write (2026-12-04)

- **Eight turns, 23:43 to 05:35, and every one worse than before.** Alone in the function's place, of 616 tries:
  before, 2 passed and 76 lifted (kept out: 0 and 14 of 88); after the turns 1 and 2, 0 and 0, 4 and 12, 0 and 0,
  2 and 6, 0 and 0, 0 and 12, 0 and 0. With the function leading half of the stretches the two together passed
  11 of 528: the function does not rescue a try from the network's notebook either.
- **Most of the notebook is written once and then only carried.** Of its 144 numbers 118 are changed by the
  function in under 2 ticks of 100 (on average 0.27 of 100): the way in, the path, where the hand was told to be,
  most of the closing's. The network, writing the notebook itself, changes them in 44 ticks of 100, a little each
  time, and nothing pulls them back: by the end of a try the middle one stands 3 of its own sizes from where it
  stood (the bound is 4). A salt shaker's try: the most the string may pull wandered more than 1 100 N in five seconds.
- **The function believes its notebook.** Asked what it would do with a notebook whose carried number is wrong,
  it carries the wrong number on: its answer is "no change". Teaching by leading rests on a teacher who knows the
  right thing to do wherever the pupil has got to; here a part of where the pupil has got to is the teacher's own
  memory, and the teacher is blind exactly where the pupil is wrong.
- **What it does rewrite, it says to throw away**, and that swamped the fitting. In the function's own tries a
  taught change of a notebook number has a mean square of 1.1 (in the entry's own size) and 1 moment in 100 has
  one over ten sizes; in the led moments 1 262 (turn 3) and 3 moments in 4 (9 in 10 by turn 8). The second
  network's miss on the motors, on what it was taught, went from 0.001 to 0.07, on the notebook from 3.8 to 17.
- **The script kept the wrong turn**: it counts passed before lifted, and 4 passed with 12 lifted (turn 3) beat 2
  with 76 (before). While next to nothing passes, lifted must count first. The networks in place are the ones
  from before the night (`*_turn0` = `*_before_teach`); every turn's are kept beside them.
- **A threshold does not tell a write from a wandering**: a quarter of the function's own writes of a carried
  number are under 0.03 of its size, a tenth of the network's small changes are over 0.09.
- **Copying the carried numbers exactly helps, a little, with no training at all** (a scratch try the same
  morning, the networks from before the night): 100 of the 118 are written by the function only at a tick where
  a choice changes (a step, a yes-or-no, a clock starting again); kept exactly as they are at every other tick,
  the network alone passes 22 of 616 tries and lifts in 106 (before: 2 and 76). All 22 are tries it was taught:
  of the 88 kept out, 0 pass and 12 lift (before 0 and 14). Uneven: a bun 8 of 14, an egg 6, an aubergine 4; a
  tape roll on its edge from 10 lifted to none. So the wear is one cause and not the only one, and the copy is
  a patch on the network's side, not the cure (`tries_carried_copied.json`; it is not built into the network).
- **Seen in passing, not looked into**: the second network's miss on the notebook's numbers did not move in thirty
  times through the function's own tries (3.777 to 3.780, `curve.json`).
- **What a night costs**: a turn took 34 minutes at first and 64 at the end (with the network leading all the way
  a try goes on for longer); three tries broke the physics engine and were skipped; the folder is 24 GB (each
  turn's moments 650 MB, `x_turnN.npy`, `lead/`), to be cleared when nobody wants to look at them again.
- **What follows from it**: the cure is on the function's side, and it is the rebuild already asked of the owner:
  what is worked out once (the way in, the path, the closing's settings) is handed in as given at every tick and
  never remembered, and the clocks are counted outside. Then nothing carried can wear. Do not run
  `sim/twinteach.py teach` again as it is.

## About the mover: a network moves the hand, the function decides (`robot/grip/mover.py`, 2026-12-05)

- **What it is** (the owner, 2026-12-04: "a network that runs every tick, steers the fingers, and gets a state; it
  updates no state"; 2026-12-05: "Yes, the mover"). The function runs every tick as always and keeps its own
  notebook; the mover is told that notebook as it leaves the tick (the step, the plan, what was found out, the
  clocks) **without what the function told the hand** (`mover.TOLD`: where the wrist is told to be and its small
  offset, how far each joint closes, the strings' pull, and the two yes-or-no places that only say whether the
  strings were told to pull: 28 places of 218), plus the moment, where the wrist was told to be seen from the
  plan's places (`near`), and its own last answer. It answers the motors and the wrist; the function says when the
  order is done. 371 in, three layers of 512, 19 out. Taught on the function's 528 tries in 40 seconds.
- **It copies closely**: on the 88 tries kept out the strings 0.0038 of their travel (the first network 0.0081, the
  network handed the function's own notebook 0.0028), the wrist 0.006 mm a tick (0.0155).
- **In charge, the function deciding: 462 of 616 tries, 22 of the 44 things every try, lifted in 544** (the first
  network's best 324 and 14; the network writing its own notebook 2). Kept out: 61 of 88 (taught 401 of 528).
  **The 17 in between: 4 every try, 108 of 238, as the first network (4, 109)**: it copies the function's moves on
  things it was shown, it has not learnt more that carries over. On the website's levels: 16 clean, 6 moved on the
  table, 4 done untidily, 3 lifted, 13 fail.
  From the side nearly everything; what fails: the pinch from above where a millimetre decides (a marker never,
  a dice 5, a cork 6, a toothpaste box 0), and the heavy grip (a wine bottle 0: the function holds the fingers at
  their stop with 390 to 600 N and closes the thumb round it; the mover asks for 55 to 80 N and never closes the
  thumb: few things are taken that way, so few examples).
- **Told its own last answer, it learns to say it again**: on a dice's way in it kept its step at 1.0 mm a tick
  while the function's path went to 1.9, fell behind, and closed on air. Not told it (only where the wrist and
  the fingers were told to be, which is in the senses): 24 lifted of 70 against 40. Kept, with the plan's places
  added (`near`): 54 of 70.
- **Made-up shifted moments did not help, four ways** (`sim/mover.py shifted`, `[shift] copies = 0`): a recorded
  tick with the hand a few millimetres off, and the function's step from there, is exact (checked against the
  function asked the slow way: the same to 1e-7), because the function steers by its own plan and reads where the
  hand was told to be only as an order begins. But taught them, the mover copied the ordinary moments five to
  fifty times less finely, and in charge did worse every time (24, 22, 24, 18 lifted of 70). Why: in the closing
  steps the function's place is its path's point **plus the closing's small offset**, which is part of its answer;
  shifted there, the mover cannot tell a shift from an offset. Shifted only on paths, the places are far apart
  and a step of a tenth of a millimetre must come from taking one from the other: too fine. Told the plan's place
  for the wrist outright, a difference in the room's directions had to be turned into the hand's (a product of
  two inputs): even with that done for it, it over-corrected and swung at the 3 mm limit, and closed its fingers
  on the way in. What the hand really meets is not what was made up.
- **What follows**: the cure that worked for the first network, teaching it its own moments in the simulation,
  should work better here, because the function keeps its own notebook and stays a true teacher (the network that
  wrote its own notebook had a teacher blind to its mistakes). Its wrist answer beside a hand that has strayed is
  "back to my plan", bounded by the wrist's limit. Not built yet. And the rare grips need more examples: more
  things like them (the made-up things around the 44).
- **Teaching it by doing made it worse** (`sim/practice.py`, a short look on 2026-12-17: 5 of each thing's 14 tries,
  220 a round; the mover leads, the function's answer at every tick is kept, the mover is fitted again on the tables
  and those answers). 158 of 220 tries before; 51 after one round (120 000 moments added to 467 000); 32 after two.
  Measured after: on its own moments it now answers as the function did beside it (wrist 0.13 mm a tick off, from
  0.86), but on the function's own tries its wrist is 1.0 mm a tick off where it was 0.006, and its strings 0.017
  where they were 0.0038. Beside the mover the function's wrist answer is at the 3 mm limit in 13 % of the moments
  (never in its own tries): "back to my plan" at full speed. In the closing steps the mover is not told where that
  is (the place and its small offset are in `TOLD`), so those answers contradict the ordinary ones: the same
  fault as the made-up shifts above, now with real moments. Not tried: telling it the place (`wrist_told`), or
  leaving the wrist to the function. The weights of before are kept (`weights_watched_2026-12-05.npz`) and back.
- **The function with a hand that is a little off** (`python sim/practice.py shake`, the owner's test, 2026-12-17):
  its wrist answer carried out up to 1 mm wrong and each finger motor up to 2 % of its travel: 120 of 132 tries
  pass; up to 3 mm: 97 of 132. **Those numbers were too dark**: that error jumped a little at every tick (0.06 of its
  size, 2 m/s2 back and forth), which no arm does, and the jumping alone shook lightly pinched things loose. With an
  error that sways (`sim/rough.py`, the same evening) the function as it was passed 84 of 88 tries with the wrist up
  to 2 mm off. A network's own miss does jump from tick to tick, though its size is a hundredth of a millimetre.
  See "About a rough world" below.
- **Checking it**: `python sim/mover.py same` asks the function again along a recorded try and makes the row the
  live mover makes; it must agree with the tables (it does, to 5e-7). `python sim/mover.py off` measures the copy;
  `python sim/mover.py try` the tries in charge; `python sim/check.py --by mover [--set between]` the website's.
  `python sim/mover.py beside "dice" 0`: one try with the mover in charge, its answer and the function's side by
  side, tick by tick (the step, the strings, the wrist's step, the stop's pull): it found every fault above in one
  run each.

## About a rough world: the function with the wrist, the motors and the senses a little wrong (2026-12-17)

The owner: "om det är så att funktionen failar när det är 2 mm snett, då måste vi göra funktionen bättre. Det måste ju
vara mål 1." `sim/rough.py` (`sim/rough.toml`: each `[trouble.<name>]` one pass; `--set fragile`, `--set wide` a named
few; results in `data/grip/rough/`, those of before the changes in `before/`; the website's page In a rough world).
`sim/run.py` `run(..., rough=...)` asks a `Rough` for the thing as it really is, the motors as they really are, what
the hand is told it senses, what reaches the motors, and where the wrist really goes. The function believes it is
obeyed.

- **Every result until now was from an exact world**, and the function was tuned to it: it landed on the table at a
  touch of 0.05 N, went back up 0.5 mm, and worked there. Nearly every failure in a rough world was that half
  millimetre: **the hand ends up touching the table and takes the table for the thing.** The thumb's "I feel it"
  is a switch that stays on; from then on it presses gently where it stands, and the thing is never reached.
- **What hurt, each alone** (44 things, two tries each, the function as it was; the 18 most fragile things where it
  says so): hearing 30 ms late 17 of 36 (fragile); touch readings 0.05 N and a fifth off 22 of 36 (fragile); every
  motor up to 2 % or 2 degrees off its place, wandering, 76 of 88; the wrist up to 2 mm off 84 of 88; the wrist
  turned up to 2 degrees 31 of 36 (fragile); a fixed error in every motor 33 of 36 (fragile). **What did not hurt**
  (36 of 36 on the fragile things): motors at six tenths of their strength, at half speed, motors that stick for
  half a percent of travel, the thing seen 2 mm wandering, a thing three quarters as easy to hold, a thing 1.3
  times as heavy; joint angles read a degree off 35 of 36. Everything a little wrong at once: 69 of 88.
- **Late commands and the landing**: down at 30 mm a second, heard 30 ms late, the hand is 0.9 mm further down
  than it believes when it feels the table; "0.5 mm back up" then leaves it 0.4 mm into the table, the thumb's end
  resting at 0.75 N. The cure is not a number but a feel: after touching, go up until no end feels the table, and
  only then the half millimetre (`closing._Land`, `grip.toml [land]`). 17 → 36 of 36 on the fragile things.
- **Noisy touch**: a reading 0.05 N off each tick crosses a 0.05 N line at once, and three pads summed cross the
  hand's 0.3 N line now and then in 300 ticks. Every touch and pull reading is smoothed over 30 ms before anything
  is decided by it (`grip._felt`, kept in the note as `felt`; `[feel] smooth_s`), and the landing wants 0.1 N.
  22 → 36 of 36. The smoothing is 30 ms more lag in every loop that goes by feel: see the next point.
- **A squeeze that asks for more than its motor can give swings**: the wide grip's fingers were told to pull 150 N
  more a second for each newton the thumb was short, up to 570 N a second, of a string whose motor gives 240.
  Exact, it settles. Heard 30 ms late (and smoothed), the press swung between nothing and twice what was asked,
  twice a second, and a loaf hopped in the hand. A lower gain (50) cured it and broke a bun and a tuna can in the
  exact check (2 tries of 14 each: not squeezed in time). A cap on how fast the pull may grow (`[span]
  pull_max_N_per_s` 150) keeps the exact check and leaves one late try of a bread loaf sliding 5 mm. 120 breaks the
  bun again; 200 leaves the loaf sliding 6 mm in both tries. **A gain that suits one thing is too slow or too fast
  for another** (a newton of pull gave 0.1 N at the thumb on the loaf, 0.023 by the levers): this loop wants its
  gain from what the thing answers, not one number.
- **What is left is the two-point pinch of a light thing**: a dice, a lipstick box, a tea light, a thimble, a stock
  cube, a lip balm, pressed 0.35 N between the thumb's tip and one fingertip. A degree at the thumb's root is 1.7 mm
  at its tip and half a newton (its motor gives 1.9 degrees a newton); a thumb swung a degree aside moves its tip
  along the thing. The thing turns 5 to 12 degrees in the hand, which the check calls slipped. Putting the press
  right faster (`[level] hold_deg_per_Ns` 20, the old 10) gave a few tries. Not tried: pressing light things harder
  (the old pinch's 0.6 N rolled a 5 g grape out), two fingertips instead of one, or reading the thumb's joints and
  telling its motors back (which only helps if the joint is read apart from the motor).
- **After the evening**: everything at once 82 of 88; late 87; noisy touch 88; motors off their place 79; the wrist
  2 mm off 86. The exact check as before: 45 things every time, 630 of 700 tries.
- **An error has to move the way a real one does.** The first version's wandering error was a random walk pulled
  home: 0.2 mm of jump every tick at 2 mm. It made the first passes much darker (wrist 2 mm: 69 of 88, not 84) and
  would have sent the work after the wrong thing. Now the error follows its wandering aim with a lag of 0.1 s
  (`[rough] smooth_s`). The jumping passes are kept in `data/grip/rough/jitter/`.
- **How to work on it**: `python sim/rough.py <trouble> --set fragile` (36 runs, a minute and a half) between
  changes; a scratch script that runs one try with a `Rough` and prints what the hand feels beside what the
  simulation says touches the thing tells the table from the thing in one run; `python sim/rough.py none --only
  ... --tries 0 1 ... 13` is the exact check of a few things without touching the website's results. Always the
  exact check of every thing before believing a change (`sim/check.py --no-film`): the bun's 2 lost tries were
  among the 10 a quick look does not run.
- **Not captured**: how wrong a built hand is (every level is a guess); a wrist that gives way when pushed (it is
  held rigidly at its wrong place); the function still does not look at where the hand is.

## About reading a run instead of watching it (`sim/story.py`, the night of 2026-11-23)

- The owner's point (2026-11-23): the assistant worked half blind from films and a few stills. A run's forces are
  exact in the simulation; read them. `Story` records every contact every 20 ms (which part of the hand, where on
  the thing, push and rub) and tells the run as events in order, with the hold in numbers at the moments that
  matter: how hard each side presses and how high up the thing, how much each side carries, what share of the
  skin's hold is used, how far apart the two presses are in height and along the thing, which way each points,
  how the thing turned in the hand and about which way, who let go first and what the thing did after.
- **How it is used**: `tell.py "<thing>"` in the scratch folder prints one run's story (a few seconds); every check
  with films stores the story of each thing's filmed run in the results, and the website shows it under the film.
- **What it showed in its first hours**: a cork "dipped 13 degrees" because the two presses were 21 mm apart in
  height; a banana dropped because the thumb pressed 0.8 N where 1.8 was asked; a carrot slipped because the
  thumb pressed above its middle and downwards. Each was a sentence in the story and had taken many films and
  guesses before.
- **Its faults**: the height "up" is from the thing's lowest point, by its measurements (a turned thing is right
  only if its shape is one of the three); "the skin's hold used" is the rub over what the push allows, summed over
  a side, and reads 100 % when a contact slides.

## About a heavy round thing lying down, with the stronger hand (2026-11-23, tried again, not solved)

- **Strength is no longer the limit.** With the fingers' two strings pulled to a force worked out from the weight
  (18 N and 11 N a finger for 300 g: 0.58 N a fingertip at a 70 mm lever), the cucumber is held and carried.
- **It does not stay straight** (turned 17 to 72 degrees in 12 of 14 tries). Seen tick by tick: told to lean in until
  it presses, the thumb goes 18 to 24 degrees past the lift the plan touches at, because the fingers' wall is soft
  and gives; it rolls the cucumber 17 mm and slides to the end of the row. Then the fingers pull, the outer joints
  snap round the cucumber into a fist (100 and 85 degrees), it is lifted 12 to 19 mm before the hold begins, and
  only the index and middle fingers still carry.
- **A bent thumb changes shape a great deal under load.** At the old plan's bend (0.25) its joints are 38 and 22
  degrees in the air and 0 and about 70 when it holds. The old place calculation (`Over._place`) plans with the
  shape in the air.
- **The strings hold a place, not a force.** A pull that was reached is lost as soon as the fingers move (the
  fist): the closing must keep winding in and letting out to hold a pull.
- **Things that did not work**: the thumb stopped at its first touch (0.3 or 0.8 N) as a backstop: too soft, the
  cucumber is swept 12 to 26 cm; fingers first (grip's own `FingersFirst` on the lying way): nothing behind a lying
  cylinder, it rolls 30 to 90 cm; the plain pinch: not lifted, and the firm pinch has only 3 mm of room each side of
  a 44 mm cylinder; asking the old calculation for the thumb within 8 mm of the row's middle needs its "opposite"
  limit lowered from 0.95 to 0.85 (then: swing 20 degrees, 1 mm from the middle), which did not cure the turning,
  because the thumb does not stay where it is planned.
- **What it needs**: the place of the hand for this grip worked out here, with the thumb in its settled shape
  (`pinch.settle`) standing opposite the middle of the row, the fingers hooked to a known place, and a closing that
  brings the thumb to that place and no further, then holds the fingers' pulls. Scratch prototypes of the closing
  exist only in this session's scratch folder; the description above is enough to write it again.

## About the stronger hand (2026-11-22, the owner: "stronger hand first")

- **What changed**: the motor that pulls the one string of the four fingers' first joints, 80 to 160 N; the motor at
  the thumb's root, 0.3 to 0.6 Nm. They are numbers of this repository now (`robot/hardware/hand/flat/hand.toml`
  `[motors]`), put over the old project's when its hand is built (`robot/hardware/motors.py over_old_servos`, called
  by both bridges); the old project's files are as they were. With the old numbers there, the check is identical.
- **What each motor did by itself, no rule changed**: the fingers' motor alone: almost nothing (lip balm 6 to 8),
  because nothing asked for more pull. The thumb's root alone: big bottle 11 to 13, grapefruit 8 to 12, and a can
  14 to 13.
- **Why the can lost a try**: its closing ran out of time (3 s) with the stronger thumb still being pushed back to
  its stop by the fingers, and the lift began in the middle of that: 5.1 mm of slip, where the weak thumb had
  already given way. Cure, right in itself: out of time, the closing waits (at most 0.5 s) until what it tells the
  hand has stopped changing (`[take] rest_*`). 17 of the 50 things' closings end by running out of time; only the
  can and the grapefruit were still changing then. Waiting longer is not free: the fingers go on drawing the thing
  across the table (the can: 11.5 mm after 0.5 s, 12.6 after 0.8 s).
- **"Fully closed" is a fixed 40 N of pull at the stop**, whatever the motor can do (the pretend motor holds a
  place 10 mm past the stops). A closing can now ask how hard the fingers stand at their stop (`stop_pull_N` in
  grip's answer; `sim/physics/old.py command`).
- **A wall stiffer than needed is worse**: with the fingers held at 80 N and more, a low 60 g box was knocked away
  when the hand arrived 5 mm off (2 of 14). The firm pinch asks for as much as the thumb will press, no more.
- **What the stronger fingers bought the pinch**: a 150 g lying box from 0 to 8 of 14 tries to 10. Its limit is no
  longer force but the 4 to 5 degrees a box turns as it leaves the table.
- **Not done yet**: nothing asks the hooked fingers or the fingers short of their stop to pull harder. That is the
  work on the cucumber, the can on its side, the butter and the phone.

## About changing the hand so that it pinches like a person's (calculated 2026-11-22, no simulation)

The owner asked whether the hand should change, or whether turning a few things would do. Worked out on the hand's
map (scratch scripts that edit the hand's description in memory; nothing in the old project changed):

- **Why the faces never meet flat.** The thumb's root sits on the palm 71 mm from the fingers' first joints, and both
  bend the same way. To stand opposite a fingertip the thumb has to cross that distance, so its last segment always
  arrives leaning in: 35 degrees for a 16 mm thing, 31 for 24 mm, 24 for 36 mm, 14 for 50 mm. Turning the palm only
  chooses who leans: the thumb upright and the fingers leaning (what is built), or the other way round.
- **Arching the fingers** (first joints short of their stop, outer joints curled) does not help: the fingertips move
  away from the thumb faster than they turn towards it. The best shape found is still 33 to 35 degrees from flat at
  16 mm, and it is the fingers at their stop.
- **A shorter thumb** (0.9, 0.8, 0.75 of its length) leaves the lean where it is (30 to 40 degrees). It brings the two
  tips level with the palm level, which is what the old project found on 12 November, but then the fingertips are
  beyond the end of the thumb's flat face, so the flat-face pinch is lost. In the old project it made standing things
  better and thin lying things worse, and the thumb reaches less far round a can (79 degrees past its widest point at
  0.8, 99 as it is).
- **The thumb's root moved towards the fingers** does reduce the lean (by 15 mm: 30, 22 and 5 degrees for 16, 24 and
  36 mm; by 30 mm: 13 degrees for 16 mm), but the thumb then sticks 22 to 35 mm below the fingertips, and with the
  root 30 mm nearer it cannot open for anything wider than about 20 mm without pointing backwards. One root place is
  right for one width only.
- **A thumb that can turn about its own first link by its own motor** (today that turn is tied to the lift): no
  better, 28 to 32 degrees at 16 to 24 mm.
- **What a person has that this hand has not**: the thumb's root itself swings in front of the palm, the last joints
  of thumb and finger bend backwards a little under load, and the pads are soft and round, so they lie flat on a
  thing whatever the angle. Only the last of these is cheap here.
- **So**: no simple change makes the faces parallel. What limits the pinch more than its looks is its strength (about
  0.2 newtons, 33 g), and that is the thumb's two outer joints sharing one string. Not calculated: what a last thumb
  joint with its own motor, or a stiff one, would carry. That needs runs, not only the map.

## Things that bite

- **Tell the wrist where to be smoothly.** Grip answers once a tick (10 ms). A wrist that jumped to its new place once
  a tick moved 2 mm at a time during a lift and shook a can out of the hand. `sim/run.py` moves it there through the
  tick. A real motor does not jump either.
- **The old calculation remembers its work by a thing's name.** Two things given the same name are mixed up: a marker
  was worked out against the can that came before it in the same process. `robot/grip/ways.py` labels a thing by its
  measurements.
- **Friction**: the simulated hand has a friction of 0.8 against every thing (the old project's "glove": it wins over
  a thing's own number), and grip counts on 0.8 (the old claw's sum). A thing's own 0.6 and `[thing] friction` in
  `robot/grip/grip.toml` change nothing today (checked 2026-11-21: the can's thumb is asked for 6.46 N, which is the
  sum at 0.8; this note said 0.6 before). So every thing is equally easy to hold: a wet glass is not tried.
- **Two Pythons.** The physics engine is only in the old project's Python (`old.toml`). `sim/check.py` switches to it
  by itself; the tests need it named (`CLAUDE.md`). With plain `python3` the grip tests are skipped, which looks like a
  pass.
- **The old project's files are used as they are on disk**, uncommitted changes and all (everything there since 12
  November is uncommitted). A change there changes the results here. Change nothing there; if you must, run the check
  here before and after.
- **Never change code or config under `robot/` or `sim/` while a check runs**: each run reads the config afresh.
- **Waiting for a background job in a shell loop**: `pgrep -f "sim/check[.]py"` with the bracket, or the loop finds its
  own command line and never ends.
- **A long run can hang when the computer sleeps**: the old project's night run of 20 November stood at its first step
  for 19 hours at 0 % load. Not looked into.
- **The website reads its data and its Python afresh on every request**, so a change shows at once; only a change to
  `web/server.py` itself needs a restart. The page's own script is cached by the browser: reload the page.
