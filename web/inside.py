"""What each way of gripping is built of, value by value (the owner, 2026-12-03: "exakt, värde för värde, indelat i
kategorier och underkategorier, vad varje input är ... alla outputs, även diskreta"): everything that goes into the
function and into each network, everything that comes out, what kind of value each is, how big each network is, and
the function's steps as a flow. The website's page "How it is built" draws it (web/page/app.js `inside`).

A value's kind: "n" a number that can be anything in a range; "yn" yes or no; "pick" one of a few (words or whole
values: `of` lists them); "clock" a count of ticks; "there" whether an entry of the notebook is there at all.

What is listed here by hand (what the hand feels, the first network's question) is checked against the code and the
trained weights by web/test_inside.py. The notebook is read from the layout the teaching made
(data/grip/network/twin/layout.json): on a fresh copy of the repository it is not there, and the page says so."""
import json, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TWIN = ROOT / "data" / "grip" / "network" / "twin"
FINGERS = ("index", "middle", "ring", "little")
STRINGS = ("the string of the fingers' first joints", "the string of the fingers' outer joints", "the thumb's string")
ANGLES = ("how far the fingers are spread", "the thumb's swing", "the thumb's lean")
XYZ, TURN4, TURN6 = ("x", "y", "z"), ("w", "x", "y", "z"), ("1", "2", "3", "4", "5", "6")

v = lambda name, kind="n", code="", of=None: {"name": name, "kind": kind, "code": code, **({"of": of} if of else {})}
many = lambda what, names, kind="n", code="": [v(f"{what}{n}", kind, code) for n in names]
group = lambda name, means, values=None, sub=None: {"name": name, "means": means, "values": values or [], "sub": sub or []}


def feel():
    """What the hand feels, in the order the hand gives it (the old project's hand.py `Feel`)."""
    pads = [v(f"the {f} finger's {('first', 'middle', 'last')[i]} segment") for f in FINGERS for i in range(3)] \
        + [v(f"the thumb's {('first', 'middle', 'last')[i]} link") for i in range(3)] + [v(f"the palm, patch {i + 1}") for i in range(4)]
    joints = [v(f"the {f} finger's {k}") for f in FINGERS for k in ("spread", "first joint", "middle joint", "last joint")] \
        + [v(f"the thumb's {k}") for k in ("swing", "lean", "roll", "middle joint", "last joint")]
    return [group("The skin's pads", "How hard each patch of skin on the inside of the hand is pressed, in newtons.", pads),
            group("The fingertips' ends", "How hard the round end of each fingertip is pressed.", many("the end of the ", (*[f + " finger" for f in FINGERS], "thumb"))),
            group("The strings' pull", "How hard each of the hand's three strings pulls.", many("", STRINGS)),
            group("Where the strings were told to be", "From 0, open, to 1, closed.", many("", STRINGS)),
            group("The three motors that set an angle", "Where each stands.", many("", ANGLES)),
            group("Every joint's angle", "All 21 joints of the hand.", joints)]


def asked_now(blank=False):
    """What the first network is asked (robot/grip/network.py `asked`): 105 values, in its order. `blank`: the two that
    the network with the notebook is handed empty (they are in its notebook instead)."""
    no = " (left empty here: it is in the notebook)" if blank else ""
    return [
        group("The order", "Which of the three orders it is carrying out.", [v("the order", "pick", of=["take", "hold", "put down"]) | {"places": 3}]),
        group("The thing", "The thing as numbers. Never its name.", [
            v("its shape", "pick", of=["cylinder", "cuboid", "sphere"]) | {"places": 3}, v("it is standing", "yn"), v("it is lying", "yn"),
            v("the hand comes from above", "yn"), *many("its measurement ", ("across", "the other way across", "along or up")), v("the weight it is thought to have")]),
        group("Time", "How long ago the order began." + no, [v("seconds since the order began")]),
        group("The thing, seen from the hand", "Where the thing is and how it is turned, in the hand's own directions.",
              [*many("where it is, ", XYZ), *many("how it is turned, ", TURN6)]),
        group("The hand, seen from where the thing first stood", "Where the hand is and how it is turned, from the place the thing was first seen.",
              [*many("where it is, ", XYZ), *many("how it is turned, ", TURN6)]),
        group("Which way is down", "In the hand's own directions, and how high the hand is over the table.", [*many("down, ", XYZ), v("the hand's height")]),
        group("Behind or ahead", "How far the hand is from where the wrist was last told to be.", many("", XYZ)),
        *feel(),
        group("On the table", "Whether the thing stands on the table. From the simulation today, not from the fingers.", [v("the thing is on the table", "yn")]),
        group("Its own last answer", "What it told the hand the tick before." + no, [
            *many("", STRINGS), *many("", ANGLES), v("how hard the fingers were held at their stop"), v("the fingers were held at their stop", "yn"),
            *many("how much harder ", STRINGS[:2]), v("it said done", "yn")]),
    ]


def answer():
    """What a network answers about the hand (robot/grip/network.py `answer`): 19 values."""
    return [
        group("The fingers", "Where each string and each angle motor should be.", [*many("", STRINGS), *many("", ANGLES)]),
        group("The wrist's next step", "How far to move and turn the wrist in this tick, in the hand's own directions.",
              [*many("move, ", XYZ), *many("turn, ", XYZ)]),
        group("Yes or no", "", [v("the wrist is moved by it at all", "yn"), v("the order is done", "yn")]),
        group("The fingers held at their stop", "Whether the fingers' string holds them at their stop, and how hard.",
              [v("held at their stop", "yn"), v("how hard")]),
        group("The strings pull harder", "Whether the fingers' two strings pull harder than their place asks, and how much.",
              [v("pull harder", "yn"), *many("how much, ", STRINGS[:2])]),
    ]


# The notebook's entries by the name they have in the code, sorted into what a person would call them.
NOTE = [
    ("order", "The order it is carrying out", "So that it notices when a new order comes."),
    ("step", "Which step it is in", "One of the steps in the flow further down."),
    ("t", "The step's clock", "Ticks since the step began. Four steps end when it reaches a number."),
    ("way.", "The plan", "Worked out once, in the first tick, from the thing's shape and measurements: where the hand is to stand round the thing, how it is turned, which way it comes in. Read every tick after."),
    ("path.", "The path it is on", "When the hand is to go from one place to another: where it started, where it is going, how it is turned at each end, how long it should take, and how long it has been going."),
    ("at.", "Where the wrist is told to be", "The place and the turning it tells the wrist this tick."),
    ("nudge", "Small corrections", "Added to the wrist's place while the fingers close."),
    ("came_in", "Where the thing was when the hand arrived", "Seen from the hand. Letting go, the hand goes back there."),
    ("aside", "Stepping aside", "When a fingertip came down on top of the thing: which way to step and how far is left."),
    ("aside_side", "Stepping aside", ""), ("aside_up", "Stepping aside", ""),
    ("stepped", "Stepping aside", ""),
    ("met", "Bringing the thumb to it", "How far the hand has slid."),
    ("told", "What it told the fingers last tick", "To see whether its own answer has stopped changing."),
    ("rest", "How long its answer has stood still", "A clock, in ticks."),
    ("held", "How the closing ended", "It holds the thing, or it ran out of time."),
    ("lowering", "Lowering", "Whether it has begun to lower the thing."),
    ("fn.kind", "Which closing it uses", "One of four ways of closing the hand."),
    ("fn.state.", "The closing's own notes", "What the closing has felt and decided so far, and numbers it worked out when it began. Each of the four closings keeps notes of its own."),
    ("there", "Whether an entry is there", "Not every entry is there at every moment (no path before the hand moves). One yes-or-no for each bundle of entries that come and go together."),
]
PLAIN = {   # the entries whose meaning is plain from the code; the others are shown by the code's name alone
    "t": "ticks since the step began", "rest": "ticks its answer has stood still", "path.t": "ticks it has been on the path", "path.s": "how long the path should take",
    "way.back_m": "how far back from the thing the hand starts", "way.meet": "the thumb is brought to the thing first",
    "met": "how far the hand has slid", "lowering": "it has begun to lower the thing", "stepped": "how far it is into stepping aside",
    "aside_side": "which side it steps to", "aside_up": "how far it has lifted first",
    "fn.state.calm_s": "ticks the press has been right, in a row", "fn.state.settled": "the hold has settled", "fn.state.wall_on": "the fingers feel the thing",
    "fn.state.thumb_on": "the thumb has reached the thing", "fn.state.landed": "the hand has come down onto the table", "fn.state.free": "the thing is free of the hand",
    "fn.state.thumb_up": "the thumb has lifted off", "fn.state.lift": "the thumb's lean, as told", "fn.state.swing": "the thumb's swing, as told",
    "fn.state.contact_lift": "the thumb's lean when it touched", "fn.state.stop_pull_N": "how hard the fingers are held at their stop",
    **{f"fn.state.close.{i}": f"how far {s} is told closed" for i, s in enumerate(STRINGS)},
    **{f"fn.state.targets.{i}": f"the press wanted of the {n}" for i, n in enumerate((*[f + " finger" for f in FINGERS], "thumb"))},
    **{f"fn.state.pull_N.{i}": f"how much harder {s} pulls" for i, s in enumerate(STRINGS[:2])},
    **{f"{k}.{i}": f"{w}, {a}" for k, w, ax in (("way.pos", "where the hand is to stand", XYZ), ("way.quat", "how it is to be turned", TURN4), ("way.in", "the way it comes in", XYZ),
                                               ("path.p0", "where it started", XYZ), ("path.q0", "how it was turned there", TURN4), ("path.p1", "where it is going", XYZ),
                                               ("path.q1", "how it is to be turned there", TURN4), ("at.0", "the wrist's place", XYZ), ("at.1", "the wrist's turning", TURN4),
                                               ("nudge", "correction", XYZ), ("came_in", "where the thing was", XYZ), ("aside", "the step aside", XYZ)) for i, a in enumerate(ax)},
    **{f"told.{i}": f"told: {s}" for i, s in enumerate((*STRINGS, *ANGLES))},
    # the closings' own notes (robot/grip/closing.py and the old project's pinch and claw)
    **{f"fn.state.axis.{i}": f"the direction from the thumb's tip to the fingertips, {a}" for i, a in enumerate(XYZ)},
    **{f"fn.state.down.{i}": f"which way is down for the hand, {a}" for i, a in enumerate(XYZ)},
    **{f"fn.state.pull_let_go.{i}": f"how hard {s} pulled when letting go began" for i, s in enumerate(STRINGS[:2])},
    **{"fn.state." + k: w for k, w in {
        "back_left": "how far it still has to go back up after touching the table", "land_left": "how far it may still go down to find the table",
        "land_m": "how much higher than planned the hand came in", "rise_m": "how far above the table the grip is planned",
        "thumb_landed": "the thumb's end is what met the table", "reach_landed": "how low the hand reached when it landed",
        "low_landed": "how low the hand's lowest point was when it landed", "thumb_reach_landed": "how low the thumb's end was when it landed",
        "bend": "how far the thumb is told bent", "bend_open": "the thumb's bend when open", "bend_meet": "the bend at which the thumb is planned to meet the thing",
        "bend_max": "the most the thumb may be bent", "bend_more": "extra bend told to the thumb, to hold its string",
        "by_lift": "the thumb squeezes by leaning, not by bending", "rate": "how fast the thumb bends", "rate_lift": "how fast the thumb leans",
        "lift_open": "the thumb's lean when open", "lift_min": "the furthest the thumb may lean in", "settle_lift": "the lean at which the thumb is planned to settle",
        "flat_q3": "the bend planned for the thumb's last joint as it presses", "tilt_per_lean": "how much the thumb's tip tilts as it leans",
        "string": "extra pull on the thumb's string, to keep its tip flat", "target": "the press wanted of the thumb",
        "fingers": "how far closed the fingers are planned", "fingers_now": "how far closed the fingers are told now",
        "fingers_meet": "the closing at which the fingertips are planned to meet the thing", "tips": "how far the fingertips' string is told closed",
        "curl": "the curl planned for the fingertips", "pull_fingers": "the fingers do the squeezing", "wrap_N": "the pull wanted of the fingertips' string",
        "pull_most_N": "the hardest the fingers may be held at their stop", "stop_pull_most_N": "the hardest the fingers may be held at their stop",
        "open_m": "how far the wrist moves as the thumb closes", "moved": "how much of that move the wrist has made",
        "slid": "how far the hand has slid, bringing the thumb to the thing", "slide_max_m": "the furthest it may slide",
        "wall_m": "how far the fingers may slide to find the thing", "rise_per_closing": "how much the hand rises as the fingers close",
        "ride": "the hand rides up and down as its fingers swing", "rode": "how far the hand has ridden up or down",
        "sunk": "how far the hand has sunk as the thumb leant in", "sink_room_m": "the room the plan left under the fingertips",
        "rose": "how far the hand has risen as the thumb opened", "thumb_reach": "how low the thumb's end was when it began to open",
        "mid_air": "the thumb's middle joint before it touched anything", "followed": "how far the hand has followed the thumb giving way",
        "want_m": "how far the hand should have followed it", "post": "where the thumb's root stood when it met the thing",
        "post_more": "how much further in the thumb's root is told, to stay there", "string_out_ms": "how much of the fingertips' string has been drawn out, added up",
        "thumb_out_ms": "how much of the thumb's string has been drawn out, added up", "thumb_string_m": "how much string the thumb had taken when both sides pressed right",
        "probe_m": "how far it steps aside if it lands on the thing", "probe_came": "how far down the hand had come when an end first touched",
        "probe_left": "how far is left of this part of stepping aside", "probe_side": "which side it steps to, feeling its way down",
        "letting": "it is letting go", "letting_go": "it has begun to let go", "ease_s": "ticks the thumb has been leaning back, letting go",
        "back_off_max": "how far the thumb may lean back as it lets go", "base": "the shape planned for a low thing lying down",
        "behind_m": "how far behind the hand may be before the squeeze waits", "flat_gain": "how fast the thumb's string keeps its tip flat",
        "lift_met": "the thumb's lean when it met the thing", "probe_early_m": "how early a touch is taken for the thing",
        "pull_N_per_s": "how fast the fingers are held harder", "walled": "the fingers have reached the thing",
        "phase": "the claw's stage", "probe": "feeling its way down: which part", "stage": "the stage of closing fingers first",
        "state": "closing or holding", "thumb_phase": "what the thumb is doing"}.items()},
    "order": "the order", "step": "the step", "held": "how the closing ended", "fn.kind": "which closing", "way.way": "from above or from the side",
}


# Every answer a word-entry may have, in plain words and in the order it goes through them (the code's word on the left).
WORDS = {
    "order": {"take": "take", "hold": "hold", "put down": "put down"},
    "step": {"shape": "takes its shape", "in": "moves in", "meet": "brings the thumb to it", "close": "closes", "held": "has it", "holding": "holds",
             "down": "lowers it", "let go": "lets go", "make room": "makes room", "back": "backs out", "clear": "clear"},
    "way.way": {"above": "from above", "side": "from the side"},
    "fn.kind": {"FingersFirst": "fingers first, then the thumb", "Claw": "all round a wide light thing", "LeanIn": "the thumb leans in against the fingers",
                "Span": "the fingers squeeze towards the thumb"},
    "held": {"holds it": "it holds the thing", "ran out of time closing": "it ran out of time"},
    "fn.state.stage": {"fingers": "the fingers close", "wrap": "the fingertips wrap round", "thumb": "the thumb closes"},
    "fn.state.phase": {"closing": "closing", "pressing": "pressing", "wrapped": "wrapped round it"},
    "fn.state.thumb_phase": {"lower": "coming down", "hold": "holding"},
    "fn.state.state": {"closing": "closing", "holding": "holding"},
    "fn.state.probe": {"up": "lifting off the thing", "side": "stepping aside", "down": "coming down again", "back": "stepping back", "done": "done"},
}
SIDE = {-1: "towards the thumb", 0: "not stepping", 1: "towards the fingers"}
VALUES = {"aside_side": SIDE, "fn.state.probe_side": SIDE, "stepped": {0: "not", 1: "lifting first", 2: "stepping"}, "way.in.2": {-1: "straight down", 0: "level"}}
NONE = "nothing yet"


def answers(code, words):
    """The answers of one word-entry in plain words, in the order of WORDS; an empty word is "nothing yet"."""
    known = WORDS.get(code, {})
    return [NONE] * ("" in words) + [known[w] for w in known if w in words] + [w for w in words if w and w not in known]


def there(code):
    """Plain words for one "is it there" entry of the layout ("there: path.p0.0 (and 15 more)")."""
    first, more = code[len("there: "):].split(" (and ")
    n = int(more.split(" ")[0]) + 1
    return first, (f"whether this is there: {PLAIN.get(first, first)}" if n == 1 else f"whether these {n} are there: {PLAIN.get(first, first)}, and the entries that come and go with it")


def plain(code):
    return there(code)[1] if code.startswith("there: ") else PLAIN.get(code, code)


def notebook():
    """The notebook as the teaching laid it out: its 218 places, sorted. None on a computer where it was never laid out."""
    if not (TWIN / "layout.json").exists():
        return None
    lay = json.loads((TWIN / "layout.json").read_text())
    names, clocks, whole = lay["names"], set(lay["clocks"]), set(lay["whole"])
    spec = json.loads((TWIN / "decide.json").read_text()) if (TWIN / "decide.json").exists() else []
    values_of = {g["at"]: g["values"] for g in spec if g["kind"] == "value"}
    by, places = {}, 0
    def put(code, value):
        key = next((i for i, (pre, _, _) in enumerate(NOTE) if code == pre or code.startswith(pre) and (pre.endswith(".") or code[len(pre):len(pre) + 1] in (".", ""))), len(NOTE) - 1)
        by.setdefault(NOTE[key][1], [NOTE[key][2], []])[1].append(value)
    for i, code in enumerate(names[:lay["numbers"]]):
        plain = PLAIN.get(code, "")
        if i in clocks:
            put(code, v(plain or code, "clock", code))
        elif i in whole:
            vals = [int(x) for x in values_of.get(i, [0, 1])]
            put(code, v(plain or code, "yn" if vals == [0, 1] else "pick", code, None if vals == [0, 1] else [VALUES.get(code, {}).get(x, str(x)) for x in vals]))
        else:
            put(code, v(plain or code, "n", code))
    for code in names[lay["numbers"]:lay["numbers"] + lay["there"]]:
        put("there", v(there(code)[1], "there", there(code)[0]))
    for a, n in lay["words"]:
        code = names[a].split(" = ")[0]
        words = answers(code, [names[a + k].split(" = ")[1].strip("'") for k in range(n)])
        put(code, {**v(PLAIN.get(code, code), "pick", code, words), "places": n})
    order = [n for _, n, _ in NOTE]
    groups = [group(name, means, values) for name, (means, values) in sorted(by.items(), key=lambda kv: order.index(kv[0]))]
    return {"groups": groups, "places": len(names), "left_out": lay.get("left_out_as_settings", 0),
            "clocks": len(clocks), "decided": len(lay["decided"])}


# What the notebook holds, sorted by how each entry changes (sim/notebook.py measures it on the recorded tries and
# writes data/grip/notebook.json; the owner, 2026-12-04: "what does the notebook consist of? I have to understand it").
HOLDS = ROOT / "data" / "grip" / "notebook.json"
CLOSING_NAME = {"Claw": "the claw", "FingersFirst": "fingers first", "LeanIn": "leaning in", "Span": "the wide grip"}
# The entries that are parts of what it told the hand: its own last answer, written down. (The wrist's place in two
# parts: the path's point and the closing's own small moves.)
TOLD = ("at", "nudge", "told", "fn.state.close", "fn.state.lift", "fn.state.bend", "fn.state.fingers_now", "fn.state.bend_more",
        "fn.state.string", "fn.state.pull_N", "fn.state.stop_pull_N")
KINDS = [  # (key, name, what it means, memory: whether it needs remembering at all)
    ("same", "The same in every try", "Settings from the files, copied in at the first tick.", False),
    ("start", "Worked out at the first tick, for this thing", "Then never changed. Two parts: the plan, and the numbers the closing works out for this thing.", False),
    ("told", "What it told the hand last tick", "Its own last answer, written down. A network handed its own last answer needs none of these.", False),
    ("moments", "Written when a step begins or something happens", "", True),
    ("later", "Written once, when something is felt, then kept", "Something it found out about this thing, handed on to the steps after.", True),
    ("clock", "Clocks", "Each counts up a hundredth of a second every tick.", True),
    ("ticks", "How far along a small move it is", "Added to a little every tick.", True),
]
GROUP_WORDS = {   # entries that are a list of numbers, said as one thing
    "at": "where the wrist is told to be, and how it is turned", "nudge": "the closing's own small moves of the hand, added up",
    "told": "what it told the fingers and the thumb (to see whether that has stopped changing)",
    "path.p0": "the move the wrist is on: where it started", "path.q0": "the move the wrist is on: how it was turned there",
    "path.p1": "the move the wrist is on: where it is going", "path.q1": "the move the wrist is on: how it is to be turned there",
    "path.s": "the move the wrist is on: how long it should take", "path.t": "how long the wrist has been on its move",
    "came_in": "where the thing was in the hand when the hand had come in (letting go, the hand goes back there)",
    "aside": "what is left of the step aside", "way.pos": "where the hand is to stand round the thing", "way.quat": "how the hand is to be turned",
    "way.in": "the way the hand comes in", "way.back_m": "how far back from the thing the hand starts", "way.meet": "whether the thumb is brought to the thing first",
    "way.close_max_s": "how long closing may take", "fn.state.close": "how far the fingers' first joints, their outer joints and the thumb are told to close",
    "fn.state.pull_N": "how much harder the fingers' two strings are told to pull", "fn.state.pull_let_go": "how hard the fingers' strings pulled when letting go began",
    "fn.state.targets": "how hard each finger and the thumb should press", "fn.state.axis": "the direction from the thumb's tip to the fingertips",
    "fn.state.down": "which way is down for the hand", "fn.state.pull_most_N": "the hardest the fingers' strings may pull",
    "fn.state.lift": "how far the thumb's root is told to lean", "fn.state.swing": "how far the thumb is swung", "fn.state.spread": "how far the fingers are spread",
    "t": "how long it has been in this step", "rest": "how long what it tells the fingers has stayed the same", "met": "how far the hand has slid to bring the thumb to the thing",
    "fn.state.calm_s": "how long the press has stayed as asked (long enough: it holds it)", "fn.state.ease_s": "how long the thumb has been leaning back, letting go",
    "fn.state.settled": "whether it holds the thing", "fn.state.free": "whether the thing is free of the hand, letting go",
    "fn.state.land_left": "how far it may still come down looking for the table", "fn.state.probe_left": "how far is left of this part of stepping aside",
    "fn.state.moved": "how far the wrist has gone on its own move as the thumb closes", "fn.state.contact_lift": "where the thumb's root stood when the thumb first touched the thing",
    "fn.state.lift_met": "where the thumb's root was told to stand when it met the thing", "fn.state.post": "where the thumb's root stood when it met the thing",
    "fn.state.tips": "how far the fingertips are told to close", "fn.state.wrap_N": "how hard the fingertips' string should pull",
    "fn.state.reach_landed": "how low the hand reached when it landed", "fn.state.thumb_reach": "how low the thumb's end was when it began to open",
    "fn.state.mid_air": "how bent the thumb's middle joint was before it pressed", "fn.state.stop_pull_most_N": "the hardest the fingers may be held at their stop",
    "fn.state.ride": "whether the hand rides up and down as its fingers swing", "fn.state.land_m": "how much higher than planned the hand comes in",
    "aside_side": "which way it steps aside (towards the thumb or the fingers)", "aside_up": "how far it has lifted before stepping aside",
    "stepped": "whether it has stepped aside yet", "lowering": "whether it has begun to lower the thing", "held": "how the closing ended: it holds it, or it ran out of time",
    "order": "the order it is carrying out (take, hold or put down), to notice when a new one comes", "step": "which step of the order it is in",
    "way.way": "from above or from the side", "fn.kind": "which of the four closings",
    "fn.state.state": "leaning in and the wide grip: closing or holding", "fn.state.phase": "the claw and fingers first: closing, wrapped round or pressing",
    "fn.state.stage": "fingers first: the fingers, the fingertips or the thumb", "fn.state.thumb_phase": "the thumb: coming down or holding",
    "fn.state.probe": "feeling its way down: lifting off, stepping aside, coming down again, stepping back, done",
    "fn.state.probe_side": "which way it steps aside, feeling its way down", "fn.state.letting": "whether it is letting go", "fn.state.letting_go": "whether it has begun to let go",
}


def _said(g):
    return GROUP_WORDS.get(g) or PLAIN.get(g) or PLAIN.get(g.split(".")[-1])


def holds():
    """The notebook by kind: for each, its entries in plain words, how many numbers each is and which closings keep it.
    None where sim/notebook.py has not been run."""
    if not HOLDS.exists():
        return None
    import re
    d = json.loads(HOLDS.read_text())
    rank = [k for k, *_ in KINDS[::-1]]
    by = {}
    for path, e in d["entries"].items():
        g = re.sub(r"\.\d+", "", path)
        x = by.setdefault(g, {"n": 0, "kind": e["kind"], "closings": set()})
        x["n"] += 1
        x["closings"] |= set(e["closings"])
        if rank.index(e["kind"]) > rank.index(x["kind"]):    # a list is as changing as its most changing number
            x["kind"] = e["kind"]
    for g, e in d["words"].items():
        by[g] = {"n": 0, "word": len(e["values"]), "kind": e["kind"], "closings": set(e["closings"])}
    for g in by:
        if g in TOLD:
            by[g]["kind"] = "told"
    every = set(CLOSING_NAME)
    kinds = []
    for key, name, means, memory in KINDS:
        first = lambda g, x: (0 if g in ("order", "step", "fn.kind") or g.startswith("way") else 1 if x.get("word") else 2 if g.startswith(("path", "at", "t")) else 3, g)
        groups = sorted(((g, x) for g, x in by.items() if x["kind"] == key), key=lambda gx: first(*gx))
        rows = [{"name": _said(g), "code": g, "n": x["n"], "words": x.get("word", 0), "plan": g.startswith("way") or g == "fn.kind",
                 "only": [] if x["closings"] >= every else [CLOSING_NAME[c] for c in sorted(x["closings"])]} for g, x in groups]
        n = sum(r["n"] for r in rows)
        if key == "same":                                # the closings' settings from the old project's files, not in the recorded notebooks
            n += max(d["settings"].values())
            rows = []                                    # (settings: counted, not listed)
        kinds.append({"key": key, "name": name, "means": means, "memory": memory, "numbers": n,
                      "words": sum(1 for r in rows if r["words"]), "rows": rows})
    return {"kinds": kinds, "tries": d["tries"],
            "per": [{"name": CLOSING_NAME[k], "numbers": v + d["settings"][k]} for k, v in sorted(d["per_closing"].items(), key=lambda kv: -kv[1])]}


def chosen_of(nb):
    """Everything in the notebook that is not an ordinary number, sorted by the kind of choice it is: the page lists it
    in the open (the owner, 2026-12-03: "which are these yes-and-no questions?")."""
    every = [x for g in nb["groups"] for x in g["values"] if x["kind"] != "n"]
    of = lambda *kinds, words=None: [{"name": x["name"], "kind": x["kind"], **({"of": x["of"]} if x.get("of") else {})} for x in every
                                     if x["kind"] in kinds and (words is None or (x["code"] in WORDS) == words)]
    kinds = [("A name", "One of a few names. Exactly one at a time.", of("pick", words=True), False),
             ("Yes or no", "Most are no until something happens, and then stay yes.", of("yn"), False),
             ("One of two or three", "", of("pick", words=False), False),
             ("A count of ticks", "A whole number: how many hundredths of a second something has lasted.", of("clock"), False),
             ("Whether entries are there", "Not every entry is there at every moment: there is no path before the hand moves. One yes-or-no for each bundle of entries that come and go together.", of("there"), True)]
    return {"count": len(every), "kinds": [{"name": n, "means": m, "values": vals, "shut": shut} for n, m, vals, shut in kinds if vals]}


def count(groups):
    """How many places a list of groups takes, by kind (a word of five takes five places in a network)."""
    n = {}
    for g in groups:
        for x in g["values"]:
            n[x["kind"]] = n.get(x["kind"], 0) + x.get("places", 1)
        for k, c in count(g["sub"]).items():
            n[k] = n.get(k, 0) + c
    return n


def size(path):
    """A network's layers and how many numbers the teaching set, from its trained weights (numpy's own file)."""
    if not path.exists():
        return None
    import zipfile, struct
    shapes = {}
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            key = name[:-4]
            if key[:1] in "wb" and key[1:].isdigit():
                with z.open(name) as f:
                    f.read(8)
                    head = f.read(struct.unpack("<H", f.read(2))[0]).decode()
                    shape = eval(head[head.index("'shape':") + 8:head.rindex("}")].strip().rstrip(","))
                shapes[key] = shape
    k = sum(1 for s in shapes if s.startswith("w"))
    layers = [shapes["w0"][0]] + [shapes[f"w{i}"][1] for i in range(k)]
    weights = sum((s[0] * s[1] if len(s) == 2 else s[0]) for s in shapes.values())
    return {"layers": layers, "weights": weights}


def _plain_ways():
    """The plain words for each way of gripping, read from robot/grip/ways.py without running it (it needs the
    physics engine's Python)."""
    import ast
    for node in ast.parse((ROOT / "robot" / "grip" / "ways.py").read_text()).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "PLAIN" for t in node.targets):
            return ast.literal_eval(node.value)
    return {}


# Which of the four closings each way of gripping uses (robot/grip/ways.py: the "kind" each way hands grip)
CLOSING_OF = {"above, level": "lean", "above, ends": "lean", "above, wide": "span", "above, curled": "span",
              "side, thumb waits": "first", "side": "claw"}


def closings_used():
    """How many of the things taken with one hand straight off the table use each closing, from the last check."""
    res, things = ROOT / "data" / "grip" / "results.json", ROOT / "sim" / "world" / "things.toml"
    if not res.exists():
        return {}
    later = {x["name"] for x in tomllib.loads(things.read_text())["thing"] if x.get("later")}
    kind = {words: CLOSING_OF.get(key) for key, words in _plain_ways().items()}
    n = {}
    for name, r in json.loads(res.read_text())["things"].items():
        k = kind.get(r.get("plain")) if r.get("way") and name not in later else None
        if k:
            n[k] = n.get(k, 0) + 1
    return n


def flow():
    """The function's steps as a machine (robot/grip/grip.py, robot/grip/closing.py and the old project's claw and
    pinch): the three orders, the steps of each, and the four closings with steps of their own. A step is what is
    done afresh every tick; what ends it is a decision, made by a clock, by feel, by an order from outside, or by the
    simulation. `loop`: a turn the step may take and come back from; `only`: a step some ways of gripping skip."""
    g = tomllib.loads((ROOT / "robot" / "grip" / "grip.toml").read_text())
    folder = Path(tomllib.loads((ROOT / "old.toml").read_text())["handsim"]["folder"])
    c = tomllib.loads((folder / "config" / "grips.toml").read_text())["claw"]
    t, p, sp = g["take"], g["put_down"], g["span"]
    s = lambda name, tick, ends="", by="end", **more: {"name": name, "tick": tick, "ends": ends, "by": by, **more}
    held = f"the press right for {c['settle_s']:g} s"
    orders = [
        {"order": "Take", "starts": "The outside says: take this thing.", "steps": [
            s("Makes its plan", "Only in the first tick: from the thing's measurements and where it is seen, where the hand is to stand, how it is turned, the way in, and which of the four closings below, with its settings.", "at once", "once"),
            s("Takes its shape", "The fingers are told the open shape. The hand stands still.", f"after {t['shape_s']:g} s", "clock"),
            s("Moves in", "The wrist goes a little further along a smooth path to where the plan says.", "when the path is done, about a second", "clock",
              loop={"when": f"a fingertip or the thumb's end touches on the way (the pinch from above, coming in tight)", "does": f"Straight up until that end feels nothing ({t['aside_clear_mm']:g} mm at most), a few millimetres aside, on down. Once a try.", "by": "feel"}),
            s("Brings the thumb to it", "The hand slides along its fingers.", f"the thumb feels {t['meet_touch_N']:g} N, or it has slid {1000 * t['meet_max_m']:g} mm", "feel", only="a heavy thing from the side"),
            s("Closes", "One of the four closings below, by feel. Its own small moves of the hand are added to the wrist's.",
              f"the closing holds it ({held}), or gives up; or out of time ({t['close_max_s']:g} s, a low thing lying down {g['low']['close_max_s']:g} s) and the fingers have stood still {t['rest_s']:g} s", "feel"),
            s("Has it", "Says done. The closing keeps its hold.", "the outside says hold", "order")]},
        {"order": "Hold", "starts": "The outside lifts and carries the hand.", "steps": [
            s("Holds", "The closing keeps its hold by feel. The wrist is the outside's.", "the outside says put down", "order")]},
        {"order": "Put down", "starts": "The outside has brought the hand to just above the place.", "steps": [
            s("Lowers it", "The closing keeps its hold. The wrist goes down a smooth path.", f"the thing touches the table (the simulation says so today), or {1000 * p['down_max_m']:g} mm down", "sim"),
            s("Lets go", "The hand stands still. The closing lets go its own way (below).", f"the closing says the thing is free, at once for a closing that opens at once, or after {p['let_go_max_s']:g} s", "feel"),
            s("Makes room", "The closing goes on opening. The wrist moves back to where it stood round the thing as it came in.", f"when the path is done, {p['open_s']:g} s or more", "clock"),
            s("Backs out", "The closing goes on opening. The wrist goes out the way it came, and up.", f"after {p['back_s']:g} s", "clock"),
            s("Clear", "Says done.")]},
    ]
    land = s("Comes down", "The hand lowers until an end of a finger or of the thumb feels the table, then goes back up a hair.", "an end touches", "feel")
    n = closings_used()
    closings = [
        {"key": "lean", "name": "Leaning in", "for": "The pinch from above, up to about 45 mm wide; the lowest things.", "things": n.get("lean", 0), "steps": [
            {**land, "loop": {"when": "the end touched too early, or on the side that is not the hand's lowest: it came down on the thing", "does": "Up, a step aside, down again. Landing lower, it was the thing; if not, it steps back.", "by": "feel"}},
            s("The thumb leans in", "The thumb bends towards the wall of straight fingers, then leans at its root. The hand sinks as the thumb's end rises.", "the thumb feels the thing", "feel",
              loop={"when": f"the thumb has lain on a finger for {c['self_touch_settle_s']:g} s", "does": f"Opens for {c['reopen_s']:g} s and tries once more; the next time it gives up.", "by": "feel"}),
            s("Presses", "The thumb holds its press against the wall. The fingers are held at their stop as hard as the thumb presses. For a heavier thing the thumb's last segment is kept at its tilt.",
              f"{held}, or leant in all it may for {c['settle_s']:g} s: it holds", "feel")],
         "letting": [s("Lets the press off", "The thumb backs off slowly, the wall with it.", "the thumb feels nothing, or after a while", "feel", only="a thing that can roll"),
                     s("Opens", "The thumb swings open. The hand rises as the thumb's end comes lower.")]},
        {"key": "span", "name": "The wide grip", "for": "From above, wider things up to about 110 mm; low things lying down.", "things": n.get("span", 0), "steps": [
            land,
            s("The post comes to the thing", "The thumb stands straight down as a post. The whole hand slides towards the fingers' side.", "the thumb feels the thing, or the hand has slid as far as it may", "feel"),
            s("The fingers come", "Their first joints close. The hand rises by as much as they swing lower.", "a fingertip feels the thing", "feel"),
            s("Squeezes", "The fingers' string pulls harder until the thumb feels the press asked for. The string keeps their curl. The thumb is told further in as it gives way; the hand follows a bent thumb.", f"{held}: it holds", "feel")],
         "letting": [s("Lets the pull off", "The strings' extra pull goes down, the thumb told back by as much. The hand still.", f"after {sp['let_go_s']:g} s", "clock"),
                     s("The thumb eases back", "Slowly, until it feels nothing.", "the thumb feels nothing, or after a while", "feel"),
                     s("Opens", "The fingers open. The thumb stays standing as a post.")]},
        {"key": "first", "name": "Fingers first", "for": "From the side: a narrow standing thing, a heavy one, a box.", "things": n.get("first", 0), "steps": [
            s("The fingers close", "Their first joints close. Told fully closed, they are held there harder, step by step.", "they press as hard as asked, or stand at their stop held hard enough", "feel"),
            s("The fingers wrap", "Their outer joints close round the thing.", "their string pulls as hard as asked, or they are fully closed", "feel"),
            s("The thumb comes down", "The thumb's root lowers it.", "the thumb feels the thing, or it is all the way down", "feel"),
            s("The thumb presses", "It holds its press, a few degrees past where it touched at the most.", f"{held}: it holds", "feel")],
         "letting": [s("The thumb lifts off", "From where it really stands, up.", "the thumb is up", "clock"),
                     s("Opens", "The fingers open.")]},
        {"key": "claw", "name": "The claw", "for": "From the side: a wide round light thing.", "things": n.get("claw", 0), "steps": [
            s("Both sides close", "The fingers close and the thumb lowers, at the same time. Neither side is asked to press much harder than the other feels.", "a finger presses, and the thumb presses", "feel"),
            s("The fingers wrap", "Each pressing part holds its press. The outer joints close round the thing. Fingers that lose the thing close on.", f"their string pulls as hard as asked; then {held}: it holds", "feel")],
         "letting": [s("Opens", "The fingers open and the thumb lifts away, at once.")]},
    ]
    return {"orders": orders, "closings": closings}


def build():
    note = notebook()
    blank = {"groups": [], "places": 0, "left_out": 0, "clocks": 0, "decided": 0}
    nb = note or blank
    book = lambda means: {**group("Its notebook", means, sub=nb["groups"]), "missing": note is None}
    own = lambda means: {**book(means), "sub": [{**g, "values": [{k: x[k] for k in x if k != "places"} for x in g["values"]]} for g in nb["groups"]]}   # (to the function a word is one entry, not a place for each word)
    raw = [group("The order", "Which of the three orders the outside gives.", [v("the order", "pick", of=["take", "hold", "put down"])]),
           group("The thing", "Given once: the thing as numbers, never its name.", [
               v("its shape", "pick", of=["cylinder", "cuboid", "sphere"]), v("how it rests", "pick", of=["standing", "lying"]), v("the hand comes from", "pick", of=["above", "the side"]),
               *many("its measurement ", ("across", "the other way across (a box)", "along or up")), v("the weight it is thought to have")]),
           group("Where things are", "The hand, where the wrist was last told to be, and the thing as it is seen: a place (3 numbers) and a turning (4) each.",
                 [*many("the hand's place, ", XYZ), *many("the hand's turning, ", TURN4), *many("where the wrist was told, ", XYZ), *many("how the wrist was told to turn, ", TURN4),
                  *many("the thing's place, ", XYZ), *many("the thing's turning, ", TURN4)]),
           group("What the hand feels", "Six kinds of feeling, 54 numbers.", sub=feel()),
           group("On the table", "Whether the thing stands on the table. From the simulation today, not from the fingers.", [v("the thing is on the table", "yn")]),
           own("What it wrote the tick before. It keeps nothing anywhere else.")]
    out = [group("The fingers", "Where each string and each angle motor should be.", [*many("", STRINGS), *many("", ANGLES)]),
           group("Where the wrist should be", "A place and a turning; or nothing, when the outside moves the hand.", [v("the wrist is moved by it at all", "yn"), *many("the place, ", XYZ), *many("the turning, ", TURN4)]),
           group("Done", "", [v("the order is done", "yn")]),
           group("The fingers held at their stop", "", [v("held at their stop", "yn"), v("how hard")]),
           group("The strings pull harder", "", [v("pull harder", "yn"), *many("how much, ", STRINGS[:2])]),
           own("What it hands itself for the next tick.")]
    now, now2 = asked_now(), asked_now(blank=True)
    more = [group("Turnings in the room", "How the hand, the wrist as told and the thing are turned, as the function is told them.",
                  [*many("the hand, ", TURN4), *many("the wrist as told, ", TURN4), *many("the thing, ", TURN4)]),
            group("Where the wrist was told to be", "From the place the thing was first seen.", many("", XYZ)),
            group("The clocks, written in twos", f"Each of the notebook's {nb['clocks']} clocks again as nine yes-or-no digits (1, 2, 4, 8 …), so that tick 39 and tick 40 do not look alike.",
                  [v(f"clock {c + 1}, the digit for {2 ** d}", "yn") for c in range(nb["clocks"]) for d in range(9)])]
    choices = json.loads((TWIN / "decide.json").read_text()) if (TWIN / "decide.json").exists() else []
    chosen = [group("Words", "Which word each word-entry is after this tick.", [v(plain(g["name"]), "pick", g["name"], [str(g["n"]) + " words"]) | {"places": g["n"]} for g in choices if g["kind"] == "word"]),
              group("Yes-or-no and few-valued entries", "Which value each is after this tick.", [v(plain(g["name"]), "yn" if g["n"] == 2 else "pick", g["name"]) | {"places": g["n"]} for g in choices if g["kind"] == "value"]),
              group("Clocks", "Of each clock one of four things: it stays, ticks on, starts again at zero, or at one.", [v(PLAIN.get(g["name"], g["name"]), "pick", g["name"], ["stays", "ticks on", "back to zero", "back to one"]) | {"places": 4} for g in choices if g["kind"] == "clock"])]
    decided = [d for d in (group(g["name"], "", [x for x in g["values"] if x["kind"] != "n"]) for g in nb["groups"]) if d["values"]]
    first, twin1, twin2 = size(ROOT / "data" / "grip" / "network" / "weights.npz"), size(TWIN / "weights.npz"), size(TWIN / "weights2.npz")
    machines = [
        {"key": "grip", "name": "The function", "grid": "grip", "what": "Rules written by hand. Asked a hundred times a second; every answer comes from what it is handed, nothing is kept inside.",
         "boxes": [{"name": "The function", "kind": "rules", "says": "Rules written by hand", "in": raw, "out": out}], "flow": flow(),
         "note": f"Laid out for a network the notebook takes {nb['places']} places: a word that is one of five takes five. {nb['left_out']} more entries are the same in every try (settings) and are left out." if note else ""},
        {"key": "network", "name": "The network", "grid": "net", "what": "One network in the function's place. It is not given the function's notebook; it is handed back only its own last answer and a clock.",
         "boxes": [{"name": "The network", "kind": "net", "size": first, "in": now, "out": answer()}]},
        {"key": "twin", "name": "The network with the notebook", "grid": None,
         "what": "Asked what the function is asked, the notebook too, and answers the next notebook. Two networks, one after the other. Not on the Grip page yet: in the function's place it takes nothing.",
         "boxes": [{"name": "First: it decides", "kind": "net", "size": twin1, "says": "Decides every entry of the notebook that is a choice",
                    "in": [group("The moment", "The same 105 values the first network is asked.", sub=now2), *more, book("As it came in.")], "out": chosen},
                   {"name": "Second: it answers", "kind": "net", "size": twin2, "says": "Told the decision, answers the rest",
                    "in": [group("Everything the first was asked", "The same values again.", sub=[group("The moment", "", sub=now2), *more, book("As it came in.")]),
                           group("What the first decided", "The notebook's words, yes-or-no entries and clocks as they are after this tick.", sub=decided)],
                    "out": [*answer(), {**book("How every place of the notebook changes in this tick. The choices are taken from the first network, not from here."), "name": "How the notebook changes"},
                            group("Not used", "Twenty numbers about the clocks that the first network now answers.", [v("unused") for _ in range(4 * nb["clocks"])])]}]},
    ]
    mover = mover_box(nb, now, more, raw)
    if mover:
        machines.insert(2, mover)
    if note:
        machines[0]["choices"] = {**chosen_of(nb), "says": "The rest of its notebook is ordinary numbers."}
        machines[-1]["choices"] = {**chosen_of(nb), "says": "These are what the first network decides. For each it gives every possible answer a score, and the highest score wins: the box in the middle of the drawing. It may only go to an answer the function has been seen to go to from where it is."}
    for m in machines:
        for b in m["boxes"]:
            for side in ("in", "out"):
                for g in b[side]:
                    g["count"] = count([g])
                b[side + "_count"] = count(b[side])
    machines[0]["holds"] = holds()
    for m in machines:
        m["wiring"] = wiring(m, nb)
    return machines


def mover_box(nb, now, more, raw):
    """The mover (robot/grip/mover.py): the function still runs every tick and decides; the mover is told what it
    decided, without what it told the hand, and answers the hand. None where it has not been laid out or trained."""
    import re
    if not nb["groups"] or not (TWIN / "layout_paths.json").exists():
        return None
    lay, how = json.loads((TWIN / "layout.json").read_text()), json.loads((TWIN / "layout_paths.json").read_text())
    mine = lambda k: re.sub(r"\.\d+", "", k) in TOLD               # (robot/grip/mover.py `told`: the same rule, without the physics engine)
    told = {k for k in lay["names"][:lay["numbers"]] if mine(k)}
    told_there = {g[0] for g in how["groups"] if all(mine(k) for k in g)}       # (a "there" place goes by its group's first entry)
    sized = size(ROOT / tomllib.loads((ROOT / "robot" / "grip" / "mover.toml").read_text())["net"]["folder"] / "weights.npz")
    kept = [{**g, "values": [x for x in g["values"] if x.get("code") not in (told_there if x["kind"] == "there" else told)]} for g in nb["groups"]]
    kept = [g for g in kept if g["values"]]
    after = {**group("The function's notebook", "As the function wrote it in this tick: which step, the plan, what it found out, its clocks. "
                     "Not what it told the hand: where the wrist should be, how far each joint should close, how hard the strings pull.", sub=kept)}
    moment = [g for g in now if g["name"] not in ("Time", "Its own last answer")]
    plan = group("Where the wrist was told to be, seen from the plan", "In millimetres, in the hand's own directions: from the start of the path it is on, "
                 "from its end, and from where the plan ends. The same numbers are in the notebook, but as places far apart.",
                 [*many("from the path's start, ", XYZ), *many("from the path's end, ", XYZ), *many("from where the plan ends, ", XYZ)])
    last = {**group("Its own last answer", "What it told the hand the tick before.", sub=answer())}
    out_fn = [{**after, "name": "What it decided"}]
    return {"key": "mover", "name": "The mover", "grid": "mover" if (ROOT / "data" / "grip" / "mover" / "results.json").exists() else None,
            "what": "The function still runs every tick: it decides the step, makes the plan and writes down what it finds. "
                    "A network moves the hand from that, and writes nothing. The function says when the order is done.",
            "boxes": [{"name": "The function", "kind": "rules", "says": "Decides, and writes its notebook", "in": raw, "out": out_fn},
                      {"name": "The mover", "kind": "net", "size": sized, "says": "Moves the hand",
                       "in": [group("The moment", "What the first network is asked of the present moment, without its clock and its last answer.", sub=moment),
                              *more, after, plan, last], "out": answer()}]}


def wiring(m, nb):
    """One tick of a machine as a drawing: where what it is asked comes from, what it goes through, where its answer
    goes, and what comes back the next tick (web/page/app.js `wiring` draws it)."""
    n = lambda b, side: sum(b[side + "_count"].values())
    box = lambda name, says: {"name": name, "says": says}
    big = lambda b: f"3 layers of {b['size']['layers'][1]}, {b['size']['weights']:,} numbers set by the teaching" if b.get("size") else "not trained on this computer yet"
    senses = box("The senses", "where things are, what the skin feels")
    moves = box("The hand moves", "and the skin feels something new")
    first = m["boxes"][0]
    if m["key"] == "grip":
        return {"sources": [senses, box("The outside", "the order, the thing's size"), box("Its notebook", "what it wrote the tick before")],
                "into": f"{n(first, 'in')} values", "stages": [box("The function", "rules written by hand")], "between": None, "again": "",
                "hand": box("To the hand", f"{n(first, 'out') - sum(first['out'][-1]['count'].values())} values: the strings, the angle motors, where the wrist should be, done"),
                "moves": moves, "keep": box("The new notebook", f"{sum(first['out'][-1]['count'].values())} values, kept for the next tick"), "kept": None}
    if m["key"] == "network":
        return {"sources": [senses, box("The outside", "the order and its clock, the thing's size"), box("Its answer", "what it told the hand the tick before")],
                "into": f"{n(first, 'in')} values", "stages": [box("The network", big(first))], "between": None, "again": "",
                "hand": box("To the hand", f"{n(first, 'out')} values: the strings, the angle motors, the wrist's next step, done"),
                "moves": moves, "keep": box("The same answer", "kept, and handed back to it the next tick"), "kept": None}
    if m["key"] == "mover":
        fn, mv = m["boxes"]
        return {"sources": [senses, box("The outside", "the order, the thing's size"), box("Its notebook", "what the function wrote the tick before")],
                "into": f"{n(fn, 'in')} values", "again": "the moment again, and the mover's own last answer",
                "stages": [box("The function", "decides the step, makes the plan, writes down what it finds"), box("The mover", big(mv))],
                "between": box("What the function decided", f"{sum(sum(g['count'].values()) for g in fn['out'])} values: not what it told the hand"),
                "hand": box("To the hand", f"{n(mv, 'out')} values: the strings, the angle motors, the wrist's next step (done: the function's)"),
                "moves": moves, "keep": box("The mover's answer", "handed back to it the next tick"),
                "kept": box("The function's notebook", "kept by the function for the next tick")}
    second = m["boxes"][1]
    choices = sum(1 for g in (json.loads((TWIN / "decide.json").read_text()) if (TWIN / "decide.json").exists() else []) if g.get("out") is not None)
    numbers = sum(1 for g in nb["groups"] for x in g["values"] if x["kind"] == "n")
    return {"sources": [senses, box("The outside", "the order, the thing's size"), box("The notebook", "as it was written the tick before")],
            "into": f"{n(first, 'in')} values", "again": "everything the first was asked, again",
            "stages": [box("First network: it decides", big(first)), box("Second network: it answers", big(second))],
            "between": box("What it decided", f"which step it is in, every yes-or-no, every count of ticks: {choices} choices"),
            "hand": box("To the hand", f"{sum(sum(g['count'].values()) for g in second['out'][:5])} values: the strings, the angle motors, the wrist's next step, done"),
            "moves": moves, "keep": box("New numbers", f"how each of the notebook's {numbers} ordinary numbers changes"),
            "kept": box("The new notebook", "the choices and the numbers together")}


if __name__ == "__main__":
    for m in build():
        for b in m["boxes"]:
            print(m["name"], "|", b["name"], "| in", sum(b["in_count"].values()), b["in_count"], "| out", sum(b["out_count"].values()), b["out_count"], "|", b.get("size"))
