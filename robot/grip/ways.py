"""The way of gripping a thing, worked out from its measurements and the direction the hand comes from: where the hand
ends up at the thing, the way it moves in, its open shape, and the closing that goes with it. Never from a name.

For now the working out is the old grip project's (robot/bodymap/old.py), with its default numbers: no numbers found
for one thing, no rules by name. Which of its ways is tried first is a rule on the measurements (robot/grip/grip.toml).

Rules on the measurements, for a standing thing taken from the side (docs/grip.toml says them in plain words):
`thumb_waits` (a thing the fingers go right round, a heavy round one, a wide box: the fingers close first, the thumb
after them), `squeeze` (how hard the fingers' outer joints pull, by the thing's width and weight) and `box_place_m`
(a box stands in the hand by its side between thumb and fingers, and is taken across its narrower side).

For a small light standing thing pinched from above: `flat_pinch` (a shape fits in which the thumb's flat last segment
stands upright against its side clear of the table, and it is light enough for the thumb's lean to hold) and `_upright` (where
the hand goes for it; the shape is robot/bodymap/pinch.py). A heavier one, a box lying down: `firm_pinch` (the same pinch
planned for the shape the thumb takes when it presses, the row of fingertips along the thing's far side, the thumb
just inside the row, squeezing by its root and its string together: `firm_shape`)."""
import copy, math, tomllib
from functools import lru_cache
from pathlib import Path

import numpy as np

from robot.bodymap import old, pinch, reach
from robot.grip import closing

HERE = Path(__file__).resolve().parent
PLAIN = {"side": "Taken round its side", "side, thumb waits": "Taken round its side, the fingers first and the thumb after", "top": "Taken from above, round its top",
         "above": "Pinched from above with the fingertips",
         "above, upright": "Pinched from above, the thumb's flat against its side and the fingertips opposite",
         "above, firm": "Pinched from above across its narrow side, the thumb's flat against one long side and the four fingertips along the other",
         "above, level": "Pinched from above, the fingers straight down on one side and the thumb's tip on the other",
         "above, wide": "Taken from above, the thumb straight down on one side as a post and the fingers opened wide on the other",
         "above, curled": "Pinched from above, the fingertips curled in to meet the thumb's tip, both down at the table",
         "above, ends": "Pinched from above with the very ends of the thumb and the fingertips, resting at the table",
         "over": "The whole hand over it from above",
         "lying": "The hand laid over it, fingers curled round it", "pinch": "Pinched with the fingertips along the table"}


def numbers():
    return tomllib.loads((HERE / "grip.toml").read_text())


def middle_mm(given):
    d = [float(x) for x in given["size_mm"]]
    return sorted([d[0], d[0], d[1]] if given["shape"] == "cylinder" else d)[1]


def rolls(given):
    return given["shape"] == "sphere" or (given["shape"] == "cylinder" and given.get("rests") == "lying")


def order(given):
    """The ways to try, first to last, from the direction and the measurements."""
    w = numbers()["ways"]
    if given["from"] == "side":
        return list(w["side"])
    return list(w["above_wide"] if rolls(given) and middle_mm(given) >= w["wide_mm"] else w["above_narrow"])


def stands(given):
    """A thing with a flat end or side to stand on: a cylinder on its end, a cuboid."""
    return given["shape"] == "cuboid" or (given["shape"] == "cylinder" and given.get("rests") == "standing")


def across_mm(given):
    """How wide a standing thing is for the fingers going round it: a cylinder's width; a cuboid's, as the round thing
    with the same way round (its two sides along the table, times 2 over pi)."""
    d = [float(x) for x in given["size_mm"]]
    return d[0] if given["shape"] == "cylinder" else 2.0 * (d[0] + d[1]) / math.pi


def press_N(given):
    """Everything that presses on a held thing must together press this hard (N): its weight, and what carrying adds,
    over the friction, with a margin (the old claw's sum, with its numbers)."""
    c, h = old.load("grips"), old.load("hand")
    mu = min(c["claw"]["friction_guess"], h["glove"]["friction"][0])
    return c["side"]["default"]["safety"] * given["weight_g"] / 1000.0 * (h["sim"]["gravity_m_s2"] + c["claw"]["accel_m_s2"]) / mu


def narrow(given):
    """A standing thing so narrow that the fingertips, closed round it, come right round to its front, where the thumb
    would press (robot/bodymap/reach.py: plain geometry)."""
    return stands(given) and reach.round_it(across_mm(given))["round_deg"] >= numbers()["side"]["narrow_deg"]


def heavy(given):
    """A standing thing that needs more press from each side than a pressing thumb holds steadily: it is drawn
    against the thumb standing at its stop instead. (Round things only until Hand 3: with the short thumb a 520 g
    box held by a pressing thumb shifted 5 mm at the lift.)"""
    return stands(given) and press_N(given) / 2.0 > numbers()["side"]["thumb_max_N"]


def into_palm(given):
    """Whether the fingers get far enough round a round standing thing for their last segments to press it into the
    palm. (Round a wider one, and round a box, their press goes towards the wrist: pulling harder levers it out.)"""
    return given["shape"] == "cylinder" and reach.round_it(across_mm(given))["into_palm"] >= numbers()["side"]["into_palm_min"]


def box_sides(given, azimuth_deg):
    """A standing box taken from the side, coming in at `azimuth_deg` (0: along its second measurement; 90: along its
    first): (how far it sticks out of the palm, how wide it is between thumb and fingers), mm."""
    d = [float(x) for x in given["size_mm"]]
    return (d[1], d[0]) if azimuth_deg % 180.0 < 45.0 or azimuth_deg % 180.0 > 135.0 else (d[0], d[1])


def square_fit_mm():
    """The widest thing that stands square in the hand: its near side just clear of the thumb standing straight out
    of the palm, its far side under the fingers folded at their first joints (the hand's own measurements)."""
    h = reach.hand()
    return h["palm"]["knuckles_mm"] - h["finger"]["face_mm"] - h["palm"]["thumb_clear_mm"] + numbers()["side"]["snug_mm"]


def _along_mm(half):
    """Where the old calculation puts a thing's middle along the fingers, from the wrist, by half its width (mm): in the
    corner of the fingers if it fits, else its near side just clear of the thumb."""
    h = reach.hand()
    return max(h["palm"]["knuckles_mm"] - h["finger"]["face_mm"] - half + numbers()["side"]["snug_mm"], h["palm"]["thumb_clear_mm"] + half)


def box_place_m(given, azimuth_deg):
    """How much nearer the wrist a box must stand in the hand than the old calculation puts it (m, as its `in_m`:
    negative is nearer the wrist). It places a thing along the fingers as if it were round, by how far it sticks out
    of the palm; a box goes by its side between thumb and fingers."""
    out, across = box_sides(given, azimuth_deg)
    return (_along_mm(across / 2.0) - _along_mm(out / 2.0)) / 1000.0


def wide_box(given, azimuth_deg):
    """A standing box wider between thumb and fingers than stands square in the hand: the fingers go round its far
    corner and push it towards the wrist, onto the thumb."""
    return given["shape"] == "cuboid" and box_sides(given, azimuth_deg)[1] > square_fit_mm()


def box_turn(given, azimuth_deg):
    """How many times harder a standing box taken from the side is pressed than its weight alone asks. Thumb and
    fingers hold it between two strips as long as the fingers; a box that sticks further out of the palm has its
    middle beyond the strips' middle, and its weight turns it about the line between them. A strip pressed evenly
    holds such a turn like its whole press a quarter of its length from its middle (`hold_spread`); so the press
    grows by (how far the middle is beyond) over (that quarter), on top of the carrying."""
    reach_mm = sum(reach.hand()["finger"]["segments_mm"])
    beyond = max(0.0, box_sides(given, azimuth_deg)[0] / 2.0 - reach_mm / 2.0)
    return 1.0 + beyond / (numbers()["side"]["hold_spread"] * reach_mm)


def thumb_waits(given, azimuth_deg=0.0):
    """Whether the fingers close first and the thumb closes after them:

    narrow     the thumb then comes down over the fingers, as a person's does round a thin jar
    heavy      the fingers draw it in against the thumb standing at its stop, straight out of the palm: a wall, which
               does not give way as a pressing thumb does; then the thumb closes round it
    wide box   the same wall: the fingers push such a box onto the thumb whatever it weighs"""
    return narrow(given) or heavy(given) or wide_box(given, azimuth_deg)


def squeeze(given):
    """How hard the fingers' outer joints pull round a narrow or a heavy standing thing taken from the side (their
    tendon's pull over four, as the old claw counts it), or None for the standard pull. Two parts, both calculated:

    the curl    what the tendon must pull to bend the outer joints round a thing this wide against their own springs,
                before they press anything (robot/bodymap/reach.py; the old standard pull is just that for a thing
                66 mm wide: round a narrower one the fingers took their shape and pressed nothing)
    the press   by the thing's weight. Everything that presses on it must together press `press_N`, and here that
                is the outer joints pressing the thing against the palm, half from each: round a narrow thing the
                thumb lies on the fingers, and for a heavy one it is a wall that presses nothing by itself. (Counting
                on the thumb for 16 N of it held a 1200 g bottle and a 500 g one, and dropped the same bottle at
                700 to 1050 g.) Round a thing too wide for the fingers to press it into the palm they press
                lightly: harder, they lever it out of the hand."""
    if not (narrow(given) or heavy(given)):
        return None
    n, c, need = numbers()["side"], old.load("grips"), press_N(given)
    rest = need if narrow(given) or into_palm(given) else 0.0
    f = reach.hand()["finger"]
    each = max(c["claw"]["min_touch_N"], rest / 2.0 / 4.0)               # each finger's press
    pull = reach.round_it(across_mm(given))["curl_N"] + each * n["outer_lever_mm"] / f["outer_arms_mm"][0]
    return float(min(reach.hand()["motors"]["outer_joints_pull_max_N"], max(4.0 * c["side"]["default"]["wrap_N"], pull)) / 4.0)


def _reach_m(s, bends, leans=(0.0,), settled=False):
    """How far below the fingertips' edge the hand reaches (m), in the shape `s`, at its worst over these bends of the
    thumb and these leans in from its lift (degrees); `settled`: the thumb as it is when it presses (its middle joint
    straight)."""
    a, hm = numbers()["above"], old.hand_map()
    sw = s.get("swing_deg", a["thumb_swing_deg"])
    shape = lambda le, be: pinch.settle(hm.shape(sw, s["lift_deg"] - le, be, 1.0, 0.0)) if settled else hm.shape(sw, s["lift_deg"] - le, be, 1.0, 0.0)
    return max(float(v) - float(s["mid"] @ s["down"]) for be in bends for le in leans for v in old.lowest(shape(le, be), s["down"]))


@lru_cache(maxsize=1024)
def upright_shape(width_mm, top_mm=None):
    """The hand's shape for the pinch with the thumb's last segment upright (robot/bodymap/pinch.py), or None.

    With `top_mm` (how tall the thing stands): the fingertips must press at least `top_margin_mm` below its top
    while the thumb, closed and leant in, stays clear of the table. The thumb reaches 13 to 20 mm lower than the
    fingertips' edge in the usual shape; for a thing too low for that it leans in less from the palm, which brings
    the fingertips lower against it, until they fit. None if they never do."""
    a = numbers()["above"]
    w = round(2.0 * width_mm) / 2.0
    s = pinch.upright(w, a["thumb_swing_deg"], a["open_mm"], a["lift_min_deg"])
    if s is None or top_mm is None:
        return s
    fits = lambda s: 1000.0 * _reach_m(s, (s["bend"],), (0.0, a["lean_in_deg"])) + a["clear_mm"] <= top_mm - a["top_margin_mm"]
    lift = s["lift_deg"]
    while not fits(s):
        lift += 1.0
        if lift > 90.0:
            return None
        s = pinch.upright(w, a["thumb_swing_deg"], a["open_mm"], a["lift_min_deg"], lift)
        if s is None:
            return None
    return s


def flat_pinch(given, width_mm, top_mm):
    """A small light standing thing pinched from above with the thumb's flat last segment upright against its side:

    a shape fits  the fingertips press its other side below its top while the thumb stays clear of the table
                  (`upright_shape`)
    light enough  the thumb squeezes by leaning in, which presses about `lean_press_N`: that, on two sides, with the
                  skin's friction, must carry its weight"""
    a = numbers()["above"]
    if not stands(given) or upright_shape(width_mm, top_mm) is None:
        return False
    h = old.load("hand")
    return given["weight_g"] <= 2.0 * h["glove"]["friction"][0] * a["lean_press_N"] / h["sim"]["gravity_m_s2"] * 1000.0


@lru_cache(maxsize=1024)
def firm_shape(width_mm, top_mm):
    """The hand's shape for the firm pinch (robot/bodymap/pinch.py `firm`), or None: the thumb swung just far enough
    to stand, once it presses, inside the row of fingertips; and, as `upright_shape`, leaning in less from
    the palm for a low thing, until the fingertips press at least `top_margin_mm` below its top with the pressing
    thumb clear of the table."""
    a = numbers()["above"]
    w = round(2.0 * width_mm) / 2.0
    sw = pinch.inside_swing(w, tuple(float(x) for x in a["firm_swings_deg"]), a["firm_inside_mm"], a["open_mm"], a["lift_min_deg"], a["settle_max_deg"])
    if sw is None:
        return None
    lift = None
    while True:
        s = pinch.firm(w, sw, a["open_mm"], a["lift_min_deg"], a["settle_max_deg"], lift)
        if s is None:
            return None
        s = {**s, "swing_deg": sw}
        # (pressing, the thumb stays where it settled: the thing is in its way, and what it is told past that is squeeze)
        if 1000.0 * _reach_m(s, (s["bend"],), (s["settle_deg"],), settled=True) + a["clear_mm"] <= top_mm - a["top_margin_mm"]:
            return s
        lift = s["lift_deg"] + 1.0
        if lift > 90.0:
            return None


def firm_pinch(given, width_mm, top_mm):
    """A thing with upright sides, pinched from above, too heavy for the light pinch (`flat_pinch`) and not too heavy
    for the fingers: the most the thumb may press against them (`firm_max_N`), on two sides, with the skin's
    friction, must carry its weight `firm_min_safety` times; and a shape fits (`firm_shape`)."""
    a, h = numbers()["above"], old.load("hand")
    carries_g = lambda press_N: 2.0 * h["glove"]["friction"][0] * press_N / h["sim"]["gravity_m_s2"] * 1000.0
    if not stands(given) or not carries_g(a["lean_press_N"]) < given["weight_g"] <= carries_g(a["firm_max_N"]) / a["firm_min_safety"]:
        return False
    return firm_shape(width_mm, top_mm) is not None


def disc(given):
    """A cylinder lying on its round side that is much shorter than it is wide: a disc standing on its rim (a roll of
    tape on its edge). It is pinched across its two flat faces, as a person takes a wheel, not across its width."""
    d = [float(x) for x in given["size_mm"]]
    return given["shape"] == "cylinder" and given.get("rests") == "lying" and d[1] <= numbers()["level"]["disc_share"] * d[0]


def along_mm(given, width_mm):
    """How long the thing is along the row of fingertips when it is pinched across `width_mm`: its other measurement
    along the table."""
    d = [float(x) for x in given["size_mm"]]
    if given["shape"] == "cylinder":
        return d[0] if given.get("rests") == "standing" or disc(given) else d[1]
    rest = [x for x in d[:2]]
    if min(rest, key=lambda x: abs(x - width_mm)) in rest:
        rest.remove(min(rest, key=lambda x: abs(x - width_mm)))
    return rest[0]


def level_shape(width_mm, top_mm, rounded=False, long=False):
    """The hand's shape for the level pinch (robot/bodymap/pinch.py `level`), or None. On a round thing lying down the
    thumb's point is at its middle's height or under it (so that it is pressed up, not down); on any other thing
    `top_margin_mm` below its top.
    `long`: a thing long enough for a finger on each side of the thumb; a shorter one is pinched between the thumb
    and one fingertip."""
    a = numbers()["level"]
    clear = old.load("grips")["above"]["clearance_m"] * 1000.0
    most = None if rounded else top_mm - a["top_margin_mm"] - clear
    under = round(top_mm / 2.0 - a["under_mm"], 1) if rounded else None
    shape = lambda swings: pinch.level(round(2.0 * width_mm) / 2.0, under, tuple(float(x) for x in swings), a["open_mm"],
                                       a["lift_min_deg"], a["inside_mm"] if long else None, None if most is None else round(most, 1))
    if not rounded:
        # upright sides: the thumb swung at least `square_swing_deg`, where the way it gives when pressed is no further
        # off square than its face is (docs/lessons.md, "About the toothpaste box"), if the hand then still opens round
        # the thing as far as it may stand off
        s = shape([x for x in a["swings_deg"] if x >= a["square_swing_deg"]])
        if s is not None and s["opens_mm"] >= a["wall_more_mm"]:
            return s
    return shape(a["swings_deg"])


def level_press_N(given):
    """How hard the level pinch presses a thing this heavy from each side: `safety` times what just carries it, between
    the least the hand can feel and the most the thumb holds."""
    a, h, cl = numbers()["level"], old.load("hand"), old.load("grips")["claw"]
    carry = given["weight_g"] / 1000.0 * (h["sim"]["gravity_m_s2"] + cl["accel_m_s2"]) / (2.0 * h["glove"]["friction"][0])
    return float(np.clip(a["safety"] * carry, a["press_min_N"], a["press_max_N"]))


def level_or_low(given, width_mm, top_mm, rounded):
    """The shape for a pinch from above with the palm level: the level pinch's, with straight fingers at their stop,
    if that will do (a shape fits, each side has room on the way in, and on a round thing lying down the thumb's
    point is no more than `over_mm` above its middle); else the low thing's (`low_shape`: its `base` is short of
    the stop). None if neither does.

    Why not always straight: the thumb is as long as the fingers and its root is 56 mm from theirs; leaning in to
    reach straight fingers lifts its tip, and its point is never lower than about 10 mm above their ends. On a
    marker that is over its middle, on a table knife at its top."""
    a = numbers()["level"]
    long = along_mm(given, width_mm) >= a["long_mm"]
    s = level_shape(width_mm, top_mm, rounded, long)
    if s is not None and s["opens_mm"] >= a["open_min_mm"]:
        point = max(0.0, s["below_mm"]) + s["up_mm"]          # the thumb's point above the hand's lowest point
        if not (rounded and point - top_mm / 2.0 > a["over_mm"]):
            return s
    s = low_shape(given, width_mm, top_mm, rounded)
    return s if s is not None else ends_shape(given, width_mm, top_mm, rounded)


def low_shape(given, width_mm, top_mm, rounded):
    """The shape for a low thing lying down, or None: the hand as it is when it presses (robot/bodymap/pinch.py
    `level`, the thumb settled and the fingers hooked: each one's middle joint straight and its last joint bent by
    the string that frees), the fingers `short_deg` short of their stop. Of the curls (`curls`), the one at which the
    thumb's point and the fingertips' stand most nearly level with each other, and the two sides' ends too, the
    thumb's face square; both points low enough on the thing (a round one: no more than `over_mm` above its middle;
    any other: [low] `top_margin_mm` below its top), the tips `hover_mm` over the table. To the shape are added
    `thumb_mm`, `fingers_mm`: the two points above the table."""
    a, n, f = numbers()["level"], numbers()["low"], reach.hand()["finger"]
    long = along_mm(given, width_mm) >= a["long_mm"]
    base = (f["stops_deg"][0] - n["short_deg"]) / numbers()["span"]["first_joints_deg_per_closing"]
    clear = old.load("grips")["above"]["clearance_m"] * 1000.0 + n["hover_mm"]
    most = top_mm / 2.0 + a["over_mm"] if rounded else top_mm - n["top_margin_mm"]
    under = round(top_mm / 2.0 - a["under_mm"], 1) if rounded else None
    best = None
    for curl in n["curls"]:
        s = pinch.level(round(2.0 * width_mm) / 2.0, under, tuple(float(x) for x in a["swings_deg"]), a["open_mm"], a["lift_min_deg"],
                        a["inside_mm"] if long else None, None, float(curl), True, round(base, 4), float(n["hooked_share"]))
        if s is None:
            continue
        ends = max(0.0, s["below_mm"])                       # the fingertips' ends above the hand's lowest point
        thumb, fingers = clear + ends + s["up_mm"], clear + ends + s["near_up_mm"]
        if max(thumb, fingers) > most:
            continue
        off = abs(thumb - fingers) + abs(s["below_mm"]) + n["askew_mm_per_deg"] * s["askew_deg"]
        if best is None or off < best[0] - 1e-9:
            best = (off, {**s, "thumb_mm": thumb, "fingers_mm": fingers})
    return None if best is None else best[1]


def ends_shape(given, width_mm, top_mm, rounded):
    """The shape for one of the lowest things lying down, pinched with the very ends of the thumb and the fingertips
    (robot/bodymap/pinch.py `ends`), or None: a thing lower than the level pinch and the low thing's pinch take, no
    higher than `top_max_mm`. The fingers stand straight at their stop, the rigid wall of the level pinch; the thumb
    is straight or nearly; the whole hand is tilted about the row of fingertips, its wrist's side lower, until the
    thumb's round end comes down to the table beside theirs. The two ends rest `rest_mm` over the table and meet the
    thing with their lower curve, below their own widest points: each press then also pushes the thing down, and
    the skin's friction must hold against that (it holds to 39 degrees at a friction of 0.8), so not if either would
    point more than `slope_max_deg` below level."""
    a, e = numbers()["level"], numbers()["ends"]
    if top_mm > e["top_max_mm"]:
        return None
    long = along_mm(given, width_mm) >= a["long_mm"]
    s = pinch.ends(round(2.0 * width_mm) / 2.0, round(2.0 * top_mm) / 2.0, bool(rounded), e["rest_mm"], tuple(float(x) for x in e["swings_deg"]),
                   tuple(float(x) for x in e["tilts_deg"]), tuple(float(x) for x in e["bends"]), e["lift_min_deg"],
                   a["inside_mm"] if long else None, e["level_mm"], e["slope_max_deg"], bool(e["settles"]))
    return None if s is None else {**s, "rest_mm": e["rest_mm"]}


def level_pinch(given, width_mm, top_mm, rounded):
    """A thing pinched from above with the palm level (Hand 3): a shape fits (the low thing's, if the level pinch's does not), and
    the thumb's press, on two sides with the skin's friction, carries its weight `min_safety` times."""
    a, h = numbers()["level"], old.load("hand")
    if level_or_low(given, width_mm, top_mm, rounded) is None:
        return False
    return given["weight_g"] <= 2.0 * h["glove"]["friction"][0] * a["press_max_N"] / h["sim"]["gravity_m_s2"] * 1000.0 / a["min_safety"]


def _level(o, given, pos, quat, azimuth_deg, across):
    """Where the hand goes for the level pinch, and its closing: (plan as `_way` gives it, or None; why not).

    The fingers stand at their stop straight down, the wall; the thumb comes in open, closes its bend and leans in
    until it has settled against the thing and presses it as hard as its weight needs, its last segment kept at the
    planned tilt by its string (closing.LeanIn). The fingertips' ends go down to just clear of the table, or
    `deep_mm` below the top of a tall thing."""
    a, c, pf = numbers()["level"], old.load("grips")["above"], old.load("grips")["pinch_feel"]
    width, a_w, top, rounded = across
    long = along_mm(given, 1000.0 * width) >= a["long_mm"]
    s = level_or_low(given, 1000.0 * width, 1000.0 * top, rounded)
    if s["base"] < 1.0:                                        # a low thing lying down: the fingers squeeze, the thumb stands
        return _low(o, given, s, pos, quat, across)
    sw, lift, bend, bend_open, base, tips = s["swing_deg"], s["open_deg"], s["bend"], s["bend_open"], c["fingers_close"], 0.0
    by_ends = "rest_mm" in s                                   # one of the lowest things: pinched with the very ends (`ends_shape`)
    if by_ends:                                                # the thumb comes in leant right back out, bent as it will be
        lift, bend_open = 90.0, bend
    hm = old.hand_map()
    h, cl = old.load("hand"), old.load("grips")["claw"]
    carry = o["mass_kg"] * (h["sim"]["gravity_m_s2"] + cl["accel_m_s2"]) / (2.0 * h["glove"]["friction"][0])     # each side, at the least
    target = float(np.clip(a["safety"] * carry, a["press_min_N"], a["press_max_N"]))
    # how far the thumb may lean in: to where it has settled, a margin for a thing that is not quite where it is seen,
    # and what its root's motor needs to be told further to press that hard (it holds a place: so much give a newton)
    import mujoco
    give = float(hm.m.actuator_gainprm[mujoco.mj_name2id(hm.m, mujoco.mjtObj.mjOBJ_ACTUATOR, "thumb_lift")][0])     # Nm a radian
    opening = s["opens_mm"] / 1000.0
    lean = (lift - s["lift_deg"]) + (numbers()["ends"]["press_deg"] if by_ends else a["press_deg"]) + math.degrees(target * sum(reach_hand()["finger"]["segments_mm"]) / 1000.0 / give)
    tip = lambda li, be: hm.shape(sw, li, be, base, tips).d.site_xpos[hm.tip].copy()
    per_bend = float(np.linalg.norm(tip(lift, bend) - tip(lift, bend_open))) / max(1e-6, bend - bend_open) if bend - bend_open > 1e-4 else 0.1
    per_deg = float(np.linalg.norm(tip(lift - 2.0, bend) - tip(lift, bend))) / 2.0
    way, down, axis = np.array([0.0, 0.0, -1.0]), s["down"], s["axis"]
    rot = np.column_stack([way, a_w, np.cross(way, a_w)]) @ np.column_stack([down, axis, np.cross(down, axis)]).T
    # how far below the fingertips' ends the hand reaches: the thumb open on the way in, and settled at the thing
    reach = lambda li, be, settled: max(float(v) for v in old.lowest(pinch.settle(hm.shape(sw, li, be, base, tips)) if settled
                                                                    else hm.shape(sw, li, be, base, tips), down)) - float(s["mid"] @ down)
    reach_open, dip = reach(lift, bend_open, False), max(reach(lift, bend_open, False), reach(lift, bend, False), reach(s["lift_deg"], bend, True))
    bottom = pos[2] - old.rest_z(o)
    if by_ends:
        # The hand lands by feel as it comes, on the end of its thumb (tilted, the open thumb's end hangs 9 mm lower
        # than the fingers'), goes back up `rest_mm`, and from then on keeps its lowest point there by its own joint
        # angles (closing.LeanIn `ride`): as the thumb leans in its end slides along the table and the fingers' ends
        # come down to it, just beyond the thing (`beyond_mm`: further than a thing may stand off, so that they never
        # come down on it). The thumb's end sweeps the thing along the table to them; where it meets the thing held
        # against them is where the plan has it, the two ends level
        e = numbers()["ends"]
        opening = e["beyond_mm"] / 1000.0
        if s["sweep_mm"] / 1000.0 - opening < e["thumb_clear_mm"] / 1000.0:
            return None, "the thumb does not open wide enough round it"
        height = s["rest_mm"] / 1000.0 + max(0.0, s["below_mm"] / 1000.0, reach_open)
        land, rise = pf["land_m"], max(0.0, s["rest_mm"] / 1000.0 - pf["land_back_m"])
    else:
        low = dip + c["clearance_m"]
        height = max(top - a["deep_mm"] / 1000.0, low)         # the fingertips' ends above the table
        if rounded and height > top / 2.0 - a["under_mm"] / 1000.0:
            return None, "the fingertips do not get below its middle"
        if height > top - a["top_margin_mm"] / 1000.0:
            return None, "too low to pinch so"
        rise = max(0.0, height - low)
        land = pf["land_m"] if rise <= pf["land_within_m"] else 0.0
        rise += max(0.0, dip - reach_open)
    wrist = np.array([pos[0], pos[1], bottom + height]) + a_w * opening - rot @ s["mid"]
    # a short thing, pinched between the thumb and one fingertip: the thumb's inside face meets it askew (36 to 46
    # degrees at 16 mm: it has to swing that far to stand opposite a fingertip), so it touches off its own middle, by
    # half the thing's width times the sine of that. The hand is put that far along the row, so that the touch is at
    # the face's middle and 5 mm either way stays on it. (Not a long thing: its thumb stands inside the row.)
    if not long:
        row = rot @ pinch._level_frame()[2]
        wrist = wrist - row * a["aim_share"] * (width / 2.0) * math.sin(math.radians(s["askew_deg"]))
    q = old.quat_from_mat(rot)
    fn = closing.LeanIn(target, sw, lift, tips, bend_open, bend, lean, per_bend, axis=axis, open_m=0.0 if by_ends else opening, sink_m=0.0,
                        down=down, fingers=base, tip_m_per_deg=per_deg, by_lift=True, press_bend=0.0, land_m=land,
                        rise_m=rise if land else 0.0)
    if rolls(given):                                           # a thing that can roll: both sides back off together, slowly
        fn.p = {**fn.p, "let_go": "even", "let_go_m_s": a["let_go_mm_s"] / 1000.0}
    fn.wall_first, fn.wall_m = bool(a["wall_first"]), opening + a["wall_more_mm"] / 1000.0   # the wall goes to the thing first
    if not by_ends and 1000.0 * opening < a["wall_more_mm"]:   # less open than a thing may stand off: what an end touches first may be the thing
        fn.probe_m = (a["wall_more_mm"] + a["probe_more_mm"]) / 1000.0 - opening
        fn.probe_early_m, fn.probe_up_m, fn.probe_lower_m = (a[k] / 1000.0 for k in ("probe_early_mm", "probe_up_mm", "probe_lower_mm"))
        fn.probe_lowest_m = a["probe_lowest_mm"] / 1000.0
    fn.target = target                                         # (the old pinch caps a thumb at 2.4 N: Hand 3's is stronger)
    fn.c = {**fn.c, "lift_gain_deg_per_Ns": a["hold_deg_per_Ns"]}
    fn.tip_feels = True                                        # the thumb's press is felt at its tip's end too
    fn.settle_lift, fn.flat_q3, fn.tilt_per_lean = math.radians(s["lift_deg"]), s["last_joint_rad"], s["tilt_per_lean"]
    fn.flat_gain, fn.string_max, fn.settled_q2 = a["flat_gain_per_s"], a["string_max"], math.radians(a["settled_deg"])
    fn.i2, fn.i3, fn.il = (old.JOINTS.index(n) for n in ("thumb_2", "thumb_3", "thumb_lift"))
    f, m = reach_hand()["finger"], reach_hand()["motors"]
    # the fingers' string holds them at their stop as hard as the thumb presses them at that moment (through the hand's
    # levers), from the usual pull up to what its whole press needs. (Held with all of it from the start, 148 N for a
    # 230 g phone on its edge, they stood 4 degrees past their stop and folded into the thumb in the air.)
    fn.stop_pull_per_N = a["wall_share"] * sum(f["segments_mm"]) / f["first_arm_mm"]
    fn.stop_pull_least_N, fn.stop_pull_most_N = m["stop_pull_N"], max(m["stop_pull_N"], fn.stop_pull_per_N * target)
    fn.stop_pull_N = fn.stop_pull_least_N
    # taking, the hand sinks as the thumb leans in, so that the thumb's end comes level to the thing (closing.LeanIn
    # `_thumb_level`); `sink_room_m`: how far the plan has the fingertips' ends over where they would just clear the table
    fn.ride, fn.ride_take = by_ends, not by_ends
    fn.sink_room_m = 0.0 if by_ends else max(0.0, height - low)
    if by_ends:                                                # (the thumb's string is left alone: it is pressed too lightly to straighten)
        fn.flat_gain = 0.0
    return {"way": "above", "plain": PLAIN["above, ends" if by_ends else "above, level"], "pos": (wrist - way * land).tolist(), "quat": np.asarray(q).tolist(),
            "in": way.tolist(), "back_m": float(c["standoff_m"]), "meet": False,
            "fn": {"kind": "LeanIn", "state": copy.deepcopy(vars(fn))}}, ""


def _low(o, given, s, pos, quat, across):
    """Where the hand goes for a low thing lying down (`s`: its shape when it presses, `low_shape`), and its closing
    (closing.Span): (plan as `_way` gives it, or None; why not).

    The thumb keeps its planned shape all the way. In the air its middle joint is bent, and its point stands further
    towards the fingers than it will when pressed; the hand comes in that much further back, and `open_mm` more, with
    the fingers swung out as far open on their side. It lands on the table by feel and goes back up `hover_mm`,
    slides until the thumb feels the thing (or as far as it came in open, times `slide_more`), and the fingers close
    and squeeze; as the thumb's middle joint straightens the hand follows, and ends where the plan has it."""
    a, n, sp, c, pf = numbers()["level"], numbers()["low"], numbers()["span"], old.load("grips")["above"], old.load("grips")["pinch_feel"]
    width, a_w, top, rounded = across
    sw, lift, bend, curl, meet = s["swing_deg"], s["lift_deg"], s["bend"], s["curl"], s["base"]
    way, down, axis = np.array([0.0, 0.0, -1.0]), s["down"], s["axis"]
    # the hand is turned a little about the upright, round the thumb's point, its little finger's end away from the
    # thing: the ring and little fingers then stand back, and the index and middle fingers, which the thumb stands
    # between, do the squeezing. (The four fingers share their strings and press equally: all four on a long thing push
    # at the middle of the row, 19 mm along it from the thumb, and the thing turned 10 to 15 degrees in the hand,
    # until the ring and little fingers stood at their stops.)
    yaw = math.radians(n["yaw_deg"])
    a_w = np.array([math.cos(yaw) * a_w[0] - math.sin(yaw) * a_w[1], math.sin(yaw) * a_w[0] + math.cos(yaw) * a_w[1], 0.0])
    pressed = pinch.level_look(sw, lift, bend, True, curl, meet, s["hooked"])
    air = pinch.level_look(sw, lift, bend, False, curl, meet, False)
    ahead = float((air["lead"] - pressed["lead"]) @ axis)      # the thumb's point in the air, ahead of where it is pressed
    q2 = pinch._string()[0]
    bent = float(old.hand_map().d.qpos[q2])                    # (the map stands at `air`: the thumb's middle joint in the air)
    gap = lambda b: pinch.level_look(sw, lift, bend, False, curl, b, False)["width"]
    open_m = min(a["open_mm"] / 1000.0, (gap(sp["first_joints_min"]) - width) / 2.0)
    if open_m < a["open_min_mm"] / 1000.0:
        return None, "the fingers do not open wide enough round it"
    fingers_open = pinch._solve(lambda b: gap(b) - (width + 2.0 * open_m), sp["first_joints_min"], meet)
    if fingers_open is None:
        return None, "the fingers do not open wide enough round it"
    rot = np.column_stack([way, a_w, np.cross(way, a_w)]) @ np.column_stack([down, axis, np.cross(down, axis)]).T
    hover = n["hover_mm"] / 1000.0
    ends = max(0.0, s["below_mm"]) / 1000.0                    # the fingertips' ends above the hand's lowest point, at the thing
    bottom = pos[2] - old.rest_z(o)
    wrist = np.array([pos[0], pos[1], bottom + c["clearance_m"] + hover + ends]) - a_w * (open_m + max(0.0, ahead)) - rot @ s["mid"]
    fn = closing.Span(level_press_N(given), sw, lift, curl, bend, bend, 0.0, 0.1, axis=axis, open_m=open_m, sink_m=0.0, down=down,
                      fingers=float(fingers_open), pull_fingers=True, land_m=pf["land_m"], rise_m=hover)
    f = reach.hand()["finger"]
    state = {**copy.deepcopy(vars(fn)), **_span(o, fn, width, meet)}
    takes = {int(q): c for q2, q3, c2, c3, _most in pinch._finger_strings() for q, c in ((q2, c2), (q3, c3))}
    import mujoco
    hm = old.hand_map()
    adr = lambda i: int(hm.m.jnt_qposadr[mujoco.mj_name2id(hm.m, mujoco.mjtObj.mjOBJ_JOINT, old.JOINTS[i])])
    strings = [takes[adr(i)] for i in state["i_curl"]]
    hm.shape(sw, lift, bend, float(fingers_open), curl)
    state["string_m"] = float(sum(w * hm.d.qpos[adr(i)] for w, i in zip(strings, state["i_curl"])))
    # the thumb's string: how much of it its two outer joints take a radian, how much is taken as planned, and how much
    # more is taken for a little more of its closing
    t2, t3, c2, c3, _most = pinch._string()
    taken = lambda: float(c2 * hm.d.qpos[t2] + c3 * hm.d.qpos[t3])
    here = taken()
    per_bend = (float(c2 * hm.shape(sw, lift, bend + 0.02, float(fingers_open), curl).d.qpos[t2] + c3 * hm.d.qpos[t3]) - here) / 0.02
    state.update(thumb_string_m=None, thumb_m_per_rad=[c2, c3], i_thumb=[old.JOINTS.index("thumb_2"), old.JOINTS.index("thumb_3")],
                 thumb_bend_per_m=n["thumb_string_times"] / per_bend, thumb_bend_per_m_s=n["thumb_string_times_s"] / per_bend,
                 bend_more_max=n["bend_more_max"])
    state.update(target=max(level_press_N(given), n["press_min_N"]), slide_max_m=n["slide_more"] * open_m,
                 # pressed, the thumb's point goes back in the hand by so much for each radian its middle joint straightens
                 settle_m_per_rad=max(0.0, ahead) / max(bent, 1e-6), i_mid=old.JOINTS.index("thumb_2"),
                 ride=True, rise_per_closing=0.0,           # the hand keeps its lowest point where it landed, by its own joints
                 behind_m=n["behind_mm"] / 1000.0, both=True,
                 # the fingers' outer joints' string: how much of it each joint takes a radian, and how much is taken as planned
                 string_m_per_rad=strings, string_N_per_m=n["string_N_per_mm"] * 1000.0, string_N_per_m_s=n["string_N_per_mm_s"] * 1000.0,
                 # the fingertips come to the thing no faster than this (closing a second)
                 fingers_per_s=n["fingers_mm_s"] / sum(f["segments_mm"]) / math.radians(sp["first_joints_deg_per_closing"]))
    return {"way": "above", "plain": PLAIN["above, curled"], "pos": (wrist - way * pf["land_m"]).tolist(),
            "quat": np.asarray(old.quat_from_mat(rot)).tolist(), "in": way.tolist(), "back_m": float(c["standoff_m"]), "meet": False,
            "close_max_s": n["close_max_s"],
            "fn": {"kind": "Span", "state": state}}, ""


def _span(o, fn, width_m, meet=None):
    """The numbers of the wide grip from above's closing (closing.Span) for a thing this heavy and wide, the fingers
    curled as the plan has them: the thumb stays as it comes in; how far the fingers' first joints close to meet the
    thing (`meet`, if the plan has said), and how much lower they then reach (the hand's map)."""
    import mujoco
    a, h, cl = numbers()["span"], old.load("hand"), old.load("grips")["claw"]
    m, f, hm = reach.hand()["motors"], reach.hand()["finger"], old.hand_map()
    give = float(hm.m.actuator_gainprm[mujoco.mj_name2id(hm.m, mujoco.mjtObj.mjOBJ_ACTUATOR, "thumb_lift")][0])     # Nm a radian
    carry = o["mass_kg"] * (h["sim"]["gravity_m_s2"] + cl["accel_m_s2"]) / (2.0 * h["glove"]["friction"][0])     # each side, at the least
    sw, lift = math.degrees(fn.swing), math.degrees(fn.lift_open)
    shape = lambda base: hm.shape(sw, lift, fn.bend_open, base, fn.tips)
    q = shape(fn.fingers).d.qpos
    i_curl = [old.JOINTS.index(f"{f}_{k}") for f in ("index", "middle", "ring", "little") for k in (2, 3)]
    at = lambda n: int(hm.m.jnt_qposadr[mujoco.mj_name2id(hm.m, mujoco.mjtObj.mjOBJ_JOINT, n)])
    curl = float(np.mean([q[at(old.JOINTS[i])] for i in i_curl]))
    stop = reach.hand()["finger"]["stops_deg"][0] / a["first_joints_deg_per_closing"]      # the closing at which the first joints reach their stop
    lo, hi = (meet, meet) if meet is not None else (fn.fingers, stop)
    for _ in range(0 if meet is not None else 14):       # the closing at which the fingertips are the thing's width from the straight thumb
        mid = (lo + hi) / 2.0
        if old.pinch_opening(sw, lift, fn.bend_open, fn.tips, mid, False, False)[0] > width_m:
            lo = mid
        else:
            hi = mid
    low = lambda base: max(float(v) for v in old.lowest(shape(base), fn.down))
    rise = max(0.0, low(hi) - low(fn.fingers))
    return {"target": float(np.clip(a["safety"] * carry, a["press_min_N"], a["press_max_N"])),
            "bend_meet": fn.bend_open + 1e-6, "bend_max": fn.bend_open, "open_m": 0.0, "sink_m": 0.0,
            "slide_m_s": a["slide_m_s"], "slide_max_m": a["slide_more"] * fn.open_m,
            "fingers_meet": float(hi), "fingers_most": float(stop), "rise_per_closing": rise / max(1e-6, hi - fn.fingers),
            "pull_most_N": [m["first_joints_pull_max_N"], m["outer_joints_pull_max_N"]], "pull_gain_N_per_Ns": a["pull_gain_N_per_Ns"], "pull_max_N_per_s": a["pull_max_N_per_s"],
            "curl": curl, "i_curl": i_curl, "curl_gain_N_per_rad_s": a["curl_gain_N_per_rad_s"], "let_go_s": a["let_go_s"], "back_off_s": a["back_off_s"], "back_off_max": math.radians(a["back_off_deg"]),
            "post_gain_per_s": a["post_gain_per_s"], "post_max": math.radians(a["post_max_deg"]), "il": old.JOINTS.index("thumb_lift"),
            # a newton at the fingertips for so much pull on their string; so much lean of the thumb's root for a newton at its tip
            "press_per_pull": f["first_arm_mm"] / sum(f["segments_mm"]), "post_share": a["post_share"],
            "post_rad_per_N": sum(f["segments_mm"]) / 1000.0 / give}


def _wide_plan(g, o, pos, quat, azimuth_deg, across):
    """The old calculation's wide pinch from above, asked with the fingers curled more and more and coming in more or
    less open: the plan whose fingertips' insides stand squarest to the line between thumb and fingers. (Straight
    fingers opened wide lean in over a thing and press on its top edge, down onto the table: a block of butter 45 mm
    high slid out.) The thumb comes in leaning a little inwards; the tips go down a thing with upright sides, no further than
    the fingertip is long."""
    a, best = numbers()["span"], None
    # down an upright side: a share of its height, the fingertip's own length at most; a round thing: the old plan's own depth
    tip_m = reach.hand()["finger"]["segments_mm"][2] / 1000.0
    for more in [{"depth_m": min(a["depth_share"] * across[2], tip_m)} if not across[3] else {}]:
        for open_mm in a["open_mm"]:
            for curl in a["curls"]:
                p = g.plan(o, pos, quat, {"tips": curl, "open_m": open_mm / 1000.0, "lift_deg": a["post_lift_deg"], **more}, azimuth_deg)
                if not p.ok or not getattr(p.claw, "pull_fingers", False):
                    continue
                pm = old.pinch_map(math.degrees(p.claw.swing), a["post_lift_deg"], curl, p.claw.fingers, across[0], False)
                off = abs(pm["off_finger_deg"]) if pm is not None else 1e9
                if best is None or off < best[0]:
                    best = (off, p)
            if best is not None:
                return best[1]
    return None


def _under(o, p, pos):
    """How much lower than the old plan the hand goes for a round thing taken wide (m). The old plan puts the tips'
    middles level with the thing's middle; pressed there, or a few millimetres above as it turns out, both presses
    point downwards and the thing is squeezed out at the lift (a 300 g sweet potato: pressed 3 to 7 mm above its
    middle, 6 to 16 degrees downwards, dropped). As far under as `under_mm`, and no lower than just clear of the table."""
    a, hm = numbers()["span"], old.hand_map()
    fn = p.claw
    shape = hm.shape(math.degrees(fn.swing), math.degrees(fn.lift_open), fn.bend_open, fn.fingers, fn.tips)
    lowest = max(float(v) for v in old.lowest(shape, fn.down))           # the hand's lowest point below the wrist
    clear = (p.pos[2] - fn.land_m) - lowest - (pos[2] - old.rest_z(o))  # … above the table, at the plan's place
    return float(max(0.0, min(a["under_mm"] / 1000.0, clear - old.load("grips")["above"]["clearance_m"])))


def _open_old():
    """The old calculation's limits for its wide pinch from above, opened to what Hand 3 holds (in memory only)."""
    a = numbers()["span"]
    old.load("grips")["above"].update(wide_max_m=a["wide_max_mm"] / 1000.0, wide_top_max_m=a["top_max_mm"] / 1000.0,
                                      max_mass_kg=a["weight_max_g"] / 1000.0, wide_base_min=a["first_joints_min"])


_open_old()


def reach_hand():
    return reach.hand()


_POSERS = {}


def _upright(o, pos, quat, azimuth_deg, across, firm=False):
    """Where the hand goes for that pinch, and its closing (the old pinch, its thumb squeezing by its lift), as the old
    calculation's own plan for a pinch from above does it (handsim/grips/types.py `Above.plan`), with the shape from
    robot/bodymap/pinch.py: (plan as `_way` gives it, or None; why not). `firm`: the firm pinch (`firm_shape`): the
    thumb leans in until it has settled and on, as far as its press may take, pulling its string in step."""
    a, c, pf = numbers()["above"], old.load("grips")["above"], old.load("grips")["pinch_feel"]
    width, a_w, top, _round = across
    s = firm_shape(1000.0 * width, 1000.0 * top) if firm else upright_shape(1000.0 * width, 1000.0 * top)
    sw, lift, bend, base, tips = s.get("swing_deg", a["thumb_swing_deg"]), s["lift_deg"], s["bend"], c["fingers_close"], 0.0
    lean = s["settle_deg"] + a["firm_press_deg"] if firm else a["lean_in_deg"]
    hm = old.hand_map()
    tip = lambda li, be: hm.shape(sw, li, be, base, tips).d.site_xpos[hm.tip].copy()
    gap = (lambda be: pinch.row_gap_m(sw, lift, be)) if firm else (lambda be: pinch.gap_m(sw, lift, be))
    opening = min(a["open_mm"] / 1000.0, (gap(0.0) - width) / 2)
    if opening < c["open_min_m"]:
        return None, f"the hand opens only {1000 * gap(0.0):.0f} mm in this shape"
    lo, hi = 0.0, bend                                   # the open shape: the thumb unbent until each side is `opening` from the thing
    for _ in range(14):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if gap(mid) > width + 2 * opening else (lo, mid)
    bend_open = lo
    per_bend = float(np.linalg.norm(tip(lift, bend) - tip(lift, bend_open))) / max(1e-6, bend - bend_open)
    per_deg = float(np.linalg.norm(tip(lift - 2.0, bend) - tip(lift, bend))) / 2.0
    if old.thumb_back(sw, lift, bend_open, lift - lean, bend) > old.load("grips")["shapes"]["thumb_back_max_m"] + old.BACK_NOISE:
        return None, "the thumb would point backwards"
    way, down, axis = np.array([0.0, 0.0, -1.0]), s["down"], s["axis"]
    rot = np.column_stack([way, a_w, np.cross(way, a_w)]) @ np.column_stack([down, axis, np.cross(down, axis)]).T
    # how far below the fingertips' edge the hand reaches: open on the way in, and at its lowest through the closing
    # and the lean (the closed thumb reaches 5 to 7 mm lower than the open one)
    path = [bend_open + f * (bend - bend_open) for f in (0.0, 0.25, 0.5, 0.75, 1.0)]
    reach_open = _reach_m(s, (bend_open,))
    if firm:                                             # … pressing, the thumb is in its settled shape
        dip = max(_reach_m(s, path), _reach_m(s, (bend,), (s["settle_deg"],), settled=True))
    else:
        dip = max(_reach_m(s, path), _reach_m(s, (bend,), (lean / 2, lean)))
    sink = 0.0
    low = dip + c["clearance_m"]
    height = max(top - a["depth_mm"] / 1000.0, low)
    if height > top - a["top_margin_mm"] / 1000.0 + 1e-9:
        return None, "too low to pinch so"
    bottom = pos[2] - old.rest_z(o)
    rise = max(0.0, height - low)
    # near the table the old pinch lands on it by feel first, the hand open; it then goes back up by what the closing
    # thumb will reach lower than the open hand does (or the thumb jams against the table as it closes), and the rise
    land = pf["land_m"] if rise <= pf["land_within_m"] else 0.0
    rise += max(0.0, dip - reach_open)
    wrist = np.array([pos[0], pos[1], bottom + height + sink]) + a_w * opening - rot @ s["mid"]
    P = _POSERS.get(o["name"])
    if P is None:
        P = _POSERS[o["name"]] = old.Poser(o)
    below = np.array([0.0, 0.0, bottom])
    P.thing_at(np.asarray(pos, float) - below, quat)
    q = old.quat_from_mat(rot)
    ok, why = old.pinch_clear(P, wrist - below, q, way, c["standoff_m"], (sw, lift, bend_open, base, tips), (sw, lift, bend, base, tips),
                              old.load("grips")["shapes"]["margin_m"], way * sink - a_w * opening)
    if not ok:
        return None, why or "no clear way in"
    target = old.need_N(o["mass_kg"], old.load("hand")["glove"]["friction"][0], c["default"]["safety"])[4]
    if firm:                                             # the four fingers are the wall it presses against: no harder than they hold
        target = min(target, a["firm_max_N"])
    fn = closing.LeanIn(target, sw, lift, tips, bend_open, bend, lean, per_bend, axis=axis, open_m=opening, sink_m=sink,
                        down=down, fingers=base, tip_m_per_deg=per_deg, by_lift=True, press_bend=c["press_bend"], land_m=land,
                        rise_m=rise if land else 0.0)
    if firm:                                             # squeezing, it keeps its last segment at the settled shape's tilt, by its string
        fn.settle_lift, fn.flat_q3, fn.tilt_per_lean = math.radians(lift - s["settle_deg"]), s["last_joint_rad"], s["tilt_per_lean"]
        fn.flat_gain, fn.string_max, fn.settled_q2 = a["flat_gain_per_s"], a["string_max"], math.radians(a["settled_deg"])
        fn.i2, fn.i3, fn.il = (old.JOINTS.index(n) for n in ("thumb_2", "thumb_3", "thumb_lift"))
        # the fingers are its wall: their string holds them at their stop as hard as the thumb will press them, by their
        # lever (the fingertips' height under their first joints) over the string's; never less than "fully closed"
        f, m = reach.hand()["finger"], reach.hand()["motors"]
        lever_mm = sum(f["segments_mm"]) * math.cos(math.radians(s["lean_deg"]))
        fn.stop_pull_N = max(m["stop_pull_N"], a["firm_wall_share"] * fn.target * lever_mm / f["first_arm_mm"])
    return {"way": "above", "plain": PLAIN["above, firm" if firm else "above, upright"], "pos": (wrist - way * land).tolist(), "quat": np.asarray(q).tolist(),
            "in": way.tolist(), "back_m": float(c["standoff_m"]), "meet": False,
            "fn": {"kind": "LeanIn", "state": copy.deepcopy(vars(fn))}}, ""


def _yaw_deg(q):
    return math.degrees(math.atan2(2 * (q[0] * q[3] + q[1] * q[2]), 1 - 2 * (q[2] ** 2 + q[3] ** 2)))


def _old_thing(given):
    """The thing as the old project's calculation wants it: its measurements, and how heavy it is thought to be."""
    d = [float(x) / 1000.0 for x in given["size_mm"]]
    # (the old calculation remembers its work by a thing's name: the measurements themselves are the name here, so two
    # things are never mixed up; a marker was once worked out against the can before it)
    label = f"{given['shape']} {given.get('rests', '')} {'x'.join(f'{x:g}' for x in given['size_mm'])} mm {given['weight_g']:g} g"
    o = {"name": label, "mass_kg": given["weight_g"] / 1000.0, "friction": numbers()["thing"]["friction"], "color": [0.5, 0.5, 0.5]}
    if given["shape"] == "cylinder":
        return {**o, "shape": "cylinder", "size_m": [d[0] / 2, d[1]], "lying": given.get("rests") == "lying"}
    if given["shape"] == "cuboid":
        return {**o, "shape": "box", "size_m": d}
    if d[0] == d[1] == d[2]:
        return {**o, "shape": "sphere", "size_m": [d[0] / 2]}
    return {**o, "shape": "ellipsoid", "size_m": [x / 2 for x in d]}


@lru_cache(maxsize=256)
def _way(key):
    given, pos, quat = dict(key[0]), np.array(key[1]), np.array(key[2])
    given["size_mm"] = list(given["size_mm"])
    o, why = _old_thing(given), []
    for name in order(given):
        g = old.GRIPS[name]
        no = g.fits(o)
        if no is not None:
            why.append(f"{name}: {no}")
            continue
        box = name == "side" and given["shape"] == "cuboid"
        pull = squeeze(given) if name == "side" else None
        # a box from the side: across its narrower side first, thumb on one face and fingers on the other
        for az in sorted(g.azimuths(o), key=lambda a: box_sides(given, a)[1]) if box else g.azimuths(o):
            x = {} if pull is None else {"wrap_N": pull}
            if box and box_place_m(given, az):
                x["in_m"] = box_place_m(given, az)
            waits = name == "side" and thumb_waits(given, az)
            if name == "above":                          # a small light standing thing: the thumb's flat upright against its side
                across = g.across(o, _yaw_deg(quat), az)
                if disc(given):                          # across its flat faces: along its own axis, its sides upright
                    yaw = math.radians(_yaw_deg(quat))
                    axis = np.array([math.cos(yaw), math.sin(yaw), 0.0]) * (1.0 if az < 90 else -1.0)
                    across = (given["size_mm"][1] / 1000.0, axis, given["size_mm"][0] / 1000.0, False)
                if level_pinch(given, 1000.0 * across[0], 1000.0 * across[2], across[3]):    # Hand 3: the palm level
                    mine, no = _level(o, given, pos, quat, az, across)
                    if mine is not None:
                        return mine
                    why.append(f"above, the palm level, from {az:.0f}°: {no}")
                if g._wide(across, old.load("grips")["above"]):      # a wide thing: the thumb a post, the fingers curled and squeezing
                    p = _wide_plan(g, o, pos, quat, az, across)
                    if p is not None:
                        if across[3]:                    # a round thing: the tips a little under its middle, so that they cradle it
                            p.pos = p.pos - np.array([0.0, 0.0, _under(o, p, pos)])
                        return {"way": name, "plain": PLAIN["above, wide"], "pos": p.pos.tolist(), "quat": p.quat.tolist(),
                                "in": p.way.tolist(), "back_m": float(p.standoff_m), "meet": False,
                                "fn": {"kind": "Span", "state": {**copy.deepcopy(vars(p.claw)), **_span(o, p.claw, across[0])}}}
            p = g.plan(o, pos, quat, x or None, az)
            if p.ok:
                state = copy.deepcopy(vars(p.claw))
                if name == "side" and narrow(given):     # the thumb lies on the fingers: a light touch is all it is asked for
                    state["targets"][4] = old.load("grips")["claw"]["min_touch_N"]
                if box:                                  # a box that sticks out past the fingers is pressed harder
                    state["targets"] = [box_turn(given, az) * x for x in state["targets"]]
                    state["bend"] = numbers()["side"]["box_thumb_bend"]     # … and the thumb lies along its face
                if waits:                                # fingers told fully closed are held there as hard as the thumb will press them
                    m, f, n = reach.hand()["motors"], reach.hand()["finger"], numbers()["side"]
                    wall = n["wall_share"] * state["targets"][4] * sum(f["segments_mm"]) / f["first_arm_mm"]
                    state.update(pull_from_N=m["stop_pull_N"], pull_N_per_s=n["pull_N_per_s"],
                                 pull_most_N=float(min(m["first_joints_pull_max_N"], max(m["stop_pull_N"], wall))))
                    if box and not wide_box(given, az):
                        # a box stands square against the fingers at their stop, and a stop does not squeeze: the fingers'
                        # press is their outer joints', by their own string, each finger as hard as the others
                        each = n["box_fingers_share"] * state["targets"][4] / 4.0
                        pull = 4.0 * each * n["outer_lever_mm"] / f["outer_arms_mm"][0]
                        state["wrap_N"] = float(max(state["wrap_N"], min(m["outer_joints_pull_max_N"], pull) / 4.0))
                return {"way": name, "plain": PLAIN[name + (", thumb waits" if waits else "")], "pos": p.pos.tolist(),
                        "quat": p.quat.tolist(), "in": p.way.tolist(), "back_m": float(p.standoff_m),
                        "meet": bool(waits and not narrow(given)),    # the thumb is to be a wall: the hand brings it to the thing first
                        "fn": {"kind": "FingersFirst" if waits else type(p.claw).__name__, "state": state}}
            why.append(f"{name} from {az:.0f}°: {p.note or 'no clear way in'}")
    return {"way": None, "why": "; ".join(why) or "nothing to try"}


def way(given, pos, quat):
    """The way of gripping `given` (shape, rests, size_mm, from, weight_g) standing at `pos`, `quat` as it is seen:
    {"way", "plain", "pos", "quat" (the hand at the thing), "in" (the direction it moves in), "back_m" (it starts this
    far back along it), "fn" (the closing: its kind and its state, plain numbers)}; or {"way": None, "why"}. The same
    question always gets the same answer (remembered, so it is worked out once)."""
    key = (tuple(sorted((k, tuple(v) if isinstance(v, (list, tuple)) else v) for k, v in given.items()
                        if k in ("shape", "rests", "size_mm", "from", "weight_g"))),
           tuple(round(float(x), 6) for x in pos), tuple(round(float(x), 6) for x in quat))
    return copy.deepcopy(_way(key))
