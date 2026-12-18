"""The pinch from above with the thumb's last segment upright: the hand's shape for a thing of a given width.

Why (docs/lessons.md, 2026-11-22): the thumb is 3 cm longer than the fingers, so for both tips to reach a thing from
above the palm tilts and the fingers lean about 35 degrees, their tips towards the thumb: a ramp that leans away from
the thing. Only a fingertip's lower edge touches. The old pinch put that edge level with the thumb's tip: two points,
and a standing thing turned between them and lay back against the ramp. Here the hand is turned so that the thumb's
flat last segment stands upright against the thing's side, and the fingertip's edge presses the other side partway up
that face: a flat face and an edge opposite it hold a thing upright.

For a heavier thing (`firm`): the shape the thumb takes when it presses is not the shape it has in the air. Its two
outer joints share one string, and a press on its last segment pushes the middle joint open until it is at its stop,
the last joint bending more by the string that frees (`settle`). Only then is it stiff. So the hand is turned and
placed for that settled shape; and the row of four fingertips is laid along the thing's far side, the thumb swung so
that, settled, it stands inside the row, between the index and the middle fingertip (leaning in, it slides along the
row towards the index finger, and at the end of the row a long thing swings round that one finger). Swinging it
further, to the middle of the row, slopes the row: the little finger ends 2 cm lower than the index.

Worked out on the old project's hand map (robot/bodymap/old.py: the hand's parts placed by its joint angles, asked of
the physics engine): to be rebuilt from robot/hardware's description alone, as reach.py is."""
import math
from functools import lru_cache
from pathlib import Path

import mujoco
import numpy as np

from robot.bodymap import old


@lru_cache(maxsize=1)
def _parts():
    hm = old.hand_map()
    last = hm.thumb[2]
    return hm, last, hm.pad[last], [hm.pad[g] for _f, i, g in hm.fingers if i == 3]


def _corners(hm, geom):
    at, turn, half = hm.d.geom_xpos[geom], hm.d.geom_xmat[geom].reshape(3, 3), hm.m.geom_size[geom]
    return np.array([at + turn @ (half * np.array([a, b, c])) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)])


def gap_m(swing_deg, lift_deg, bend):
    """Between the flat of the thumb's last segment and the nearest fingertip's, the fingers at their stop (m)."""
    hm, _last, face, tips = _parts()
    hm.shape(swing_deg, lift_deg, bend, 1.0, 0.0)
    return float(min(mujoco.mj_geomDistance(hm.m, hm.d, face, g, 0.3, hm.fromto) for g in tips))


@lru_cache(maxsize=1024)
def upright(width_mm, swing_deg, open_mm, lift_min_deg, lift_deg=None):
    """The shape for a thing `width_mm` wide, the thumb swung `swing_deg`, or None if the hand cannot make it:

    lift_deg   how far the thumb leans in from the palm (90: straight out of it): as far as still leaves the hand
               `open_mm` open on each side of the thing with the thumb straight. The further it leans in, the
               higher up its last segment the fingertips press. (`lift_deg` given: that lean instead, for a low
               thing: the thumb leaning in less, the fingertips lower against it)
    bend       the thumb's outer joints, at which its last segment's flat is `width_mm` from the nearest fingertip
    down, axis, mid   in the hand's own directions: the way the thumb's last segment points (to be held straight
               down), the way its flat faces (level, towards the fingertips), and the point midway between that flat
               and the fingertip, at the fingertip's height, on the flat's middle line (the thing's middle goes there)
    up_mm      how far up the flat from its end the fingertip presses
    lean_deg   how far the fingers lean from straight down
    opens_mm   how far the hand is open on each side of the thing with the thumb straight"""
    hm, last, face, tips = _parts()
    w = width_mm / 1000.0
    lift = lift_deg if lift_deg is not None else next(
        (float(a) for a in np.arange(lift_min_deg, 90.01, 1.0) if gap_m(swing_deg, float(a), 0.0) >= w + 2e-3 * open_mm), 90.0)
    step = 0.01
    hi = next((float(b) for b in np.arange(step, 0.6, step) if gap_m(swing_deg, lift, float(b)) <= w), None)
    if hi is None or gap_m(swing_deg, lift, 0.0) <= w:
        return None
    lo = hi - step
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if gap_m(swing_deg, lift, mid) > w else (lo, mid)
    bend = (lo + hi) / 2
    hm.shape(swing_deg, lift, bend, 1.0, 0.0)
    turn = hm.d.xmat[hm.m.geom_bodyid[last]].reshape(3, 3)
    slab = hm.d.geom_xmat[face].reshape(3, 3)                         # the flat's own slab: its length and its face
    down = slab[:, 2] * np.sign(slab[:, 2] @ (turn @ old.link_dirs(hm.m)[last]))
    axis = slab[:, 0] * np.sign(slab[:, 0] @ (turn @ old.inside_normals(hm.m)[last]))
    side = np.cross(down, axis)
    c = _corners(hm, face)
    flat, end = float(np.max(c @ axis)), float(np.max(c @ down))
    edge = min((p for g in tips for p in _corners(hm, g)), key=lambda p: float(p @ axis))    # the fingertip's corner nearest the flat
    mid = axis * (flat + float(edge @ axis)) / 2 + down * float(edge @ down) + side * float(hm.d.geom_xpos[face] @ side)
    return {"lift_deg": lift, "bend": bend, "down": down, "axis": axis, "mid": mid, "up_mm": 1000 * (end - float(edge @ down)),
            "lean_deg": math.degrees(math.acos(float(np.clip(down[0], -1.0, 1.0)))),
            "opens_mm": 1000 * (gap_m(swing_deg, lift, 0.0) - w) / 2}


@lru_cache(maxsize=1)
def _string():
    """The thumb's two outer joints (where their angles are kept) and how much of its string each takes per radian."""
    hm = old.hand_map()
    m = hm.m
    jid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n)
    t = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_TENDON, "thumb_flex_tendon")
    a = m.tendon_adr[t]
    assert [m.wrap_objid[a], m.wrap_objid[a + 1]] == [jid("thumb_2"), jid("thumb_3")], "the thumb's string changed"
    return (m.jnt_qposadr[jid("thumb_2")], m.jnt_qposadr[jid("thumb_3")], abs(float(m.wrap_prm[a])), abs(float(m.wrap_prm[a + 1])),
            float(m.jnt_range[jid("thumb_3")][1]))


def settle(hm):
    """The thumb as it is when its last segment presses on something: its middle joint straight, at its stop, and
    its last joint bent by all of the string (the string's length unchanged)."""
    q2, q3, c2, c3, most = _string()
    hm.d.qpos[q3] = min(most, hm.d.qpos[q3] + hm.d.qpos[q2] * c2 / c3)
    hm.d.qpos[q2] = 0.0
    mujoco.mj_kinematics(hm.m, hm.d)
    return hm


@lru_cache(maxsize=1)
def _finger_strings():
    """Each finger's two outer joints (where their angles are kept) and how much of their string each takes per radian
    (one string runs over all eight)."""
    hm = old.hand_map()
    m = hm.m
    t = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_TENDON, "fingers_tips_tendon")
    a, out = m.tendon_adr[t], []
    for k in range(0, m.tendon_num[t], 2):
        j2, j3 = int(m.wrap_objid[a + k]), int(m.wrap_objid[a + k + 1])
        out.append((int(m.jnt_qposadr[j2]), int(m.jnt_qposadr[j3]), abs(float(m.wrap_prm[a + k])), abs(float(m.wrap_prm[a + k + 1])),
                    float(m.jnt_range[j3][1])))
    return out


def hook(hm, share=1.0):
    """The fingers as they are when their last segments press on something, as the thumb (`settle`): each middle joint
    straightened (`share` of the way to its stop: all of it, or as far as it is seen to go), and the last joint bent
    by the string that frees. (Seen in a run: a table knife pressed 1 N by the four fingertips, their middle joints
    went from 20 degrees to 5 and the tips 13 mm back.)"""
    for q2, q3, c2, c3, most in _finger_strings():
        hm.d.qpos[q3] = min(most, hm.d.qpos[q3] + share * hm.d.qpos[q2] * c2 / c3)
        hm.d.qpos[q2] = (1.0 - share) * hm.d.qpos[q2]
    mujoco.mj_kinematics(hm.m, hm.d)
    return hm


def _row_frame(hm):
    """With the row of fingertips as the wall, level along the thing's far side: straight down (the way the thumb's
    last segment points, less its part along the row: swung, the thumb leans a little sideways along the thing's
    near side, and its leading long edge still lies against it), the way from the thumb to the row (square to
    both), the way along the row, and the flat's own facing. (Holding the thumb upright instead slopes the row: the
    little finger 1 to 2 cm lower than the index, the fingertips pressing at four heights.)"""
    _hm, last, face, tips = _parts()
    turn = hm.d.xmat[hm.m.geom_bodyid[last]].reshape(3, 3)
    slab = hm.d.geom_xmat[face].reshape(3, 3)
    along = slab[:, 2] * np.sign(slab[:, 2] @ (turn @ old.link_dirs(hm.m)[last]))
    facing = slab[:, 0] * np.sign(slab[:, 0] @ (turn @ old.inside_normals(hm.m)[last]))
    row = hm.d.geom_xpos[tips[-1]] - hm.d.geom_xpos[tips[0]]
    row /= np.linalg.norm(row)
    down = along - row * float(along @ row)
    down /= np.linalg.norm(down)
    axis = np.cross(row, down)
    axis *= np.sign(axis @ facing)
    return down, axis, np.cross(down, axis), facing, along


def _row_width(hm):
    """From the leading edge of the thumb's flat to the nearest fingertip, square to the row (m)."""
    _hm, _last, face, tips = _parts()
    _down, axis, _side, _facing, _along = _row_frame(hm)
    return min(float(np.min(_corners(hm, g) @ axis)) for g in tips) - float(np.max(_corners(hm, face) @ axis))


def row_gap_m(swing_deg, lift_deg, bend, settled=False):
    """Between the thumb's flat and the row of fingertips, the fingers at their stop (m): the thumb as it is in the
    air, or `settled` as it is when it presses."""
    hm = _parts()[0].shape(swing_deg, lift_deg, bend, 1.0, 0.0)
    return _row_width(settle(hm) if settled else hm)


@lru_cache(maxsize=1024)
def firm(width_mm, swing_deg, open_mm, lift_min_deg, lean_max_deg, lift_deg=None):
    """The shape for a firm pinch of a thing `width_mm` wide, the thumb swung `swing_deg`, or None:

    lift_deg, bend   the thumb in the air, as it comes to the thing (as `upright`, measured to the row)
    settle_deg       how much further it must lean in from there until, pressing, its middle joint is straight and
                     its flat is `width_mm` from the row
    last_joint_rad   its last joint's bend then
    tilt_per_lean    how much its last segment tips towards the fingers for each bit it leans in further (rad per rad)
    down, axis, mid, up_mm, lean_deg   as `upright`, for that settled shape: the hand is turned and placed for it;
                     `mid` is where the thumb's leading edge stands along the row
    opens_mm         how far the hand is open on each side with the thumb straight
    askew_deg        how far the thumb's flat is from facing the row squarely (it then presses with one long edge)
    sideways_deg     how far the thumb's last segment leans along the row from straight down
    along_mm         where the four fingertips are along the row from the thumb's leading edge, index first"""
    hm, last, face, tips = _parts()
    w = width_mm / 1000.0
    lift = lift_deg if lift_deg is not None else next(
        (float(a) for a in np.arange(lift_min_deg, 90.01, 1.0) if row_gap_m(swing_deg, float(a), 0.0) >= w + 2e-3 * open_mm), 90.0)
    step = 0.01
    hi = next((float(b) for b in np.arange(step, 0.6, step) if row_gap_m(swing_deg, lift, float(b)) <= w), None)
    if hi is None or row_gap_m(swing_deg, lift, 0.0) <= w:
        return None
    lo = hi - step
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if row_gap_m(swing_deg, lift, mid) > w else (lo, mid)
    bend = (lo + hi) / 2
    if row_gap_m(swing_deg, lift - lean_max_deg, bend, True) > w:
        return None                                                   # it never settles onto a thing this narrow
    lo, hi = 0.0, lean_max_deg
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if row_gap_m(swing_deg, lift - mid, bend, True) > w else (lo, mid)
    lean = (lo + hi) / 2
    settle(hm.shape(swing_deg, lift - lean, bend, 1.0, 0.0))
    down, axis, side, facing, _along = _row_frame(hm)
    c = _corners(hm, face)
    lead = c[int(np.argmax(c @ axis))]
    end = float(np.max(c @ down))
    # each fingertip's pressing edge (its corner nearest the thumb); the highest of them is where the height is counted
    # from: with the thumb swung, the row slopes, the little finger lowest
    edge = min((min(_corners(hm, g), key=lambda p: float(p @ axis)) for g in tips), key=lambda p: float(p @ down))
    mid = axis * (float(lead @ axis) + float(edge @ axis)) / 2 + down * float(edge @ down) + side * float(lead @ side)
    tilt = lambda: (lambda v: math.atan2(float(v @ axis), float(v @ down)))(_row_frame(hm)[4])
    last_joint, here = float(hm.d.qpos[_string()[1]]), tilt()
    settle(hm.shape(swing_deg, lift - lean - 1.0, bend, 1.0, 0.0))
    per_lift = (tilt() - here) / math.radians(1.0)
    return {"lift_deg": lift, "bend": bend, "settle_deg": lean, "last_joint_rad": last_joint, "tilt_per_lean": per_lift,
            "down": down, "axis": axis, "mid": mid,
            "up_mm": 1000 * (end - float(edge @ down)), "lean_deg": math.degrees(math.acos(float(np.clip(down[0], -1.0, 1.0)))),
            "opens_mm": 1000 * (row_gap_m(swing_deg, lift, 0.0) - w) / 2,
            "askew_deg": math.degrees(math.acos(float(np.clip(facing @ axis, -1.0, 1.0)))),
            "sideways_deg": math.degrees(math.asin(float(np.clip(abs(np.cross(down, axis) @ (c[4] - c[0])) / np.linalg.norm(c[4] - c[0]), 0.0, 1.0)))),
            "along_mm": [1000 * float((hm.d.geom_xpos[g] - lead) @ side) for g in tips]}


@lru_cache(maxsize=256)
def inside_swing(width_mm, swings_deg, inside_mm, open_mm, lift_min_deg, lean_max_deg):
    """The least swing of the thumb, of those given (rising), at which, settled on a thing `width_mm` wide, its leading
    edge stands at least `inside_mm` inside the row of fingertips (past the index fingertip's middle, towards the
    middle finger's): then two fingers press against it, one on each side. The further it swings, the more the row
    slopes (the little finger lowest) and the more askew its flat is. If none does, the swing that gets furthest
    in; None if no shape is found at any."""
    found = [(float(s["along_mm"][0]), float(sw)) for sw in swings_deg
             for s in [firm(width_mm, float(sw), open_mm, lift_min_deg, lean_max_deg)] if s is not None]
    return next((sw for along, sw in found if along <= -inside_mm), min(found)[1] if found else None)


# ---- Hand 3 (the thumb as long as the fingers): the pinch with the palm level -------------------------------------
# The fingers stand at their stop, straight down: a flat wall as tall as they are long. The thumb leans in and its tip
# meets the thing level with the fingertips' ends. With the long thumb this could not be (its tip was 3 cm lower, so
# the palm had to tip and the fingers leant like a ramp); the pinch above this line was shaped round that.

@lru_cache(maxsize=1)
def _level_frame(tilt_deg=0.0):
    """The hand's own directions for this pinch: straight down (the way the fingers point at their stop), from the
    thumb to the fingers, and along the row of fingertips. `tilt_deg`: the hand tilted that much about the row, its
    wrist's side lower (the thumb's root comes down, the fingers lean with their tips towards the thumb): "down" and
    "from the thumb to the fingers" are then the table's, not the fingers'."""
    if tilt_deg:
        down, axis, side = _level_frame()
        c, s = math.cos(math.radians(tilt_deg)), math.sin(math.radians(tilt_deg))
        return c * down - s * axis, c * axis + s * down, side
    hm, _last, _face, tips = _parts()
    hm.shape(0.0, 90.0, 0.0, 1.0, 0.0)
    g = tips[0]
    body = next(b for _f, i, b in hm.fingers if i == 3)
    down = hm.d.xmat[hm.m.geom_bodyid[body]].reshape(3, 3) @ old.link_dirs(hm.m)[body]
    row = hm.d.geom_xpos[tips[-1]] - hm.d.geom_xpos[tips[0]]
    row = row - down * float(row @ down)
    row /= np.linalg.norm(row)
    axis = np.cross(row, down)
    root = hm.d.xpos[mujoco.mj_name2id(hm.m, mujoco.mjtObj.mjOBJ_BODY, "thumb_0")]
    axis *= np.sign(float((hm.d.geom_xpos[g] - root) @ axis))
    return down, axis, np.cross(down, axis)


def level_look(swing_deg, lift_deg, bend, settled=True, curl=0.0, base=1.0, hooked=False):
    """One shape of the thumb against the fingers' wall: how wide a thing fits between the thumb's leading point and
    the fingertips' faces (m), how far that point is above the fingertips' ends, how far the thumb reaches below
    them, where the fingertips are along the row from that point, and whether the thumb points backwards.
    `curl`: the fingers' outer joints' closing (0: straight). `base`: their first joints' closing (1: at their stop;
    less than the stop's: short of it, and the fingertips' faces lean a little outwards). `hooked`: the fingers as
    they are when they press (`hook`; a number: that share of the way)."""
    hm, last, face, tips = _parts()
    down, axis, side = _level_frame()
    hm.shape(swing_deg, lift_deg, bend, base, curl)
    if settled:
        settle(hm)
    if hooked:
        hook(hm, float(hooked))
    pads = [hm.pad[g] for g in hm.thumb[1:]]
    c = np.vstack([_corners(hm, g) for g in pads if g >= 0])
    lead = c[int(np.argmax(c @ axis))]
    bar = hm.thumb[2]                                    # the round bar across the tip's end reaches a little further than the flat
    if hm.m.geom_type[bar] == mujoco.mjtGeom.mjGEOM_CAPSULE:
        along, half, r = hm.d.geom_xmat[bar].reshape(3, 3)[:, 2], float(hm.m.geom_size[bar][1]), float(hm.m.geom_size[bar][0])
        ends = [hm.d.geom_xpos[bar] + k * half * along + r * axis for k in (-1.0, 1.0)]
        far = max(ends, key=lambda q: float(q @ axis))
        if float(far @ axis) > float(lead @ axis):
            lead = (ends[0] + ends[1]) / 2 if abs(float((ends[0] - ends[1]) @ axis)) < 0.0015 else far      # (level with the fingers: its middle)
    low = old.lowest(hm, down)
    fc = [_corners(hm, g) for g in tips]
    for _f, i, g in hm.fingers:                          # … and the round bar across each fingertip's end, as the thumb's
        if i == 3 and hm.m.geom_type[g] == mujoco.mjtGeom.mjGEOM_CAPSULE:
            along, half, r = hm.d.geom_xmat[g].reshape(3, 3)[:, 2], float(hm.m.geom_size[g][1]), float(hm.m.geom_size[g][0])
            fc.append(np.array([hm.d.geom_xpos[g] + k * half * along - r * axis for k in (-1.0, 1.0)]))
    fc = np.vstack(fc)
    nearest = fc[int(np.argmin(fc @ axis))]             # the fingertips' point nearest the thumb
    near = float(nearest @ axis)
    slab = hm.d.geom_xmat[face].reshape(3, 3)
    turn = hm.d.xmat[hm.m.geom_bodyid[last]].reshape(3, 3)
    facing = slab[:, 0] * np.sign(slab[:, 0] @ (turn @ old.inside_normals(hm.m)[last]))
    level_part = facing - down * float(facing @ down)
    askew = math.degrees(math.acos(float(np.clip(_unit(level_part) @ axis, -1.0, 1.0))))
    return {"width": near - float(lead @ axis), "up": float(low[1]) - float(lead @ down), "below": float(low[0]) - float(low[1]), "askew_deg": askew,
            "along": [float(hm.d.geom_xpos[g] @ side) - float(lead @ side) for g in tips], "back": hm.thumb_back(),
            "lean_deg": math.degrees(math.acos(min(1.0, abs(float(slab[:, 2] @ down))))), "lead": lead.copy(), "near": near,
            "ends": float(low[1]), "last_joint_rad": float(hm.d.qpos[_string()[1]]),
            "near_up": float(low[1]) - float(nearest @ down)}


def _unit(v):
    n = float(np.linalg.norm(v))
    return v / n if n > 1e-12 else v


def _solve(f, lo, hi, n=28):
    """Where f crosses nought between lo and hi (f(lo) > 0 > f(hi)), or None."""
    if f(lo) < 0.0 or f(hi) > 0.0:
        return None
    for _ in range(n):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0.0 else (lo, mid)
    return (lo + hi) / 2


@lru_cache(maxsize=1024)
def level(width_mm, up_mm, swings_deg, open_mm, lift_min_deg, inside_mm, up_max_mm=None, curl=0.0, settled=True, base=1.0, hooked=False):
    """The shape for the level pinch of a thing `width_mm` wide, or None.

    The thumb is taken as it is when it presses (`settle`: its middle joint straight). Of every swing and lean of
    the thumb at which its leading point is `width_mm` from the fingertips' faces, the one is chosen that best has:
    the thumb's end level with the fingertips' ends, or a little above them (it must not stand on the table first);
    its point at most `up_max_mm` above the fingertips' ends, if that is given (on a low thing: below its top); the thumb's
    point inside the row of fingertips, a finger each side of it (`inside_mm`; None for a short thing: opposite
    the middle of one fingertip); the thumb's inside face square to the fingers (swung, it presses with a corner,
    and a thing standing 5 mm to one side is then pressed with the thumb's side); its point no more than `up_mm` above
    the fingertips' ends, as far as that can be had (a round lying thing must be pressed at its middle's height or
    under it: pressed above it, a carrot is pushed down onto the table and slips); the thumb upright.

    swing_deg, lift_deg, bend   the settled thumb at the thing (lift: 90 is straight out of the palm)
    touch_deg       the lift at which the thumb, as it is in the air, first reaches the thing (it then leans in
                    `touch_deg - lift_deg` further while its middle joint straightens)
    open_deg, bend_open   the thumb as it comes in: open `opens_mm` on each side (leant back out, and unbent if that
                    is not enough)
    down, axis, mid the hand's directions, and the point midway between the thumb's point and the fingertips' faces,
                    level with the fingertips' ends, where the thumb stands along the row
    up_mm, below_mm how far above the fingertips' ends the thumb's point is, and how far below them it reaches
    near_up_mm      how far above their own ends the fingertips' point nearest the thumb is
    along_mm        the fingertips along the row from the thumb's point, index first
    `curl`: the fingers' outer joints' closing (0: straight). Curled a little, the fingertips point down and in and
    come to meet the thumb: its point is then lower against them, and its face squarer.
    `settled` False: the thumb as it is in the air, for a thing pressed too lightly to straighten its middle joint.
    `base`: the fingers' first joints' closing (1: at their stop; less: short of it, with room left to close).
    `hooked`: the fingers as they are when they press (`hook`)."""
    w = width_mm / 1000.0
    down, axis, side = _level_frame()
    best = None
    for sw in swings_deg:
        for lift in np.arange(lift_min_deg, 90.01, 1.0):
            bend = _solve(lambda b: level_look(sw, float(lift), b, settled, curl, base, hooked)["width"] - w, 0.0, 0.5)
            if bend is None:
                continue
            r = level_look(sw, float(lift), bend, settled, curl, base, hooked)
            if r["back"] > 1e-6 or (up_max_mm is not None and 1000.0 * r["up"] > up_max_mm):
                continue                                 # (the thumb's point must be on the thing: below its top)
            if inside_mm is None:                        # a short thing: the thumb's point opposite the middle of one fingertip
                outside = min(abs(1000.0 * x) for x in r["along"])
            else:                                        # a long one: inside the row, a finger each side of it
                outside = max(0.0, 1000.0 * r["along"][0] + inside_mm) + max(0.0, inside_mm - 1000.0 * r["along"][1])
            ends = 1000.0 * r["below"]
            if up_mm is not None:                        # a round thing lying down: the thumb's end must not ride above the
                score = abs(ends) + 0.5 * outside + 0.04 * r["lean_deg"] + 0.1 * r["askew_deg"]       # fingertips' (it then presses down)
            else:                                        # a thing with upright sides: a square thumb matters more than level ends
                score = (ends if ends > 0 else -0.4 * ends) + 0.5 * outside + 0.04 * r["lean_deg"] + 0.3 * r["askew_deg"]
            score = (score
                     + (1.0 * max(0.0, 1000.0 * r["up"] - up_mm) if up_mm is not None else 0.0))
            if best is None or score < best[0]:
                best = (score, float(sw), float(lift), float(bend), r)
    if best is None:
        return None
    _score, sw, lift, bend, r = best
    free = lambda li, be=bend: level_look(sw, li, be, False, curl, base, hooked)["width"]
    touch = _solve(lambda li: w - free(li), lift, 90.0) if free(90.0) > w else 90.0
    touch = lift if touch is None else touch
    # open: the thumb leant back out as far as straight out of the palm, and then unbent, until each side is clear
    opening = min(open_mm / 1000.0, max(0.0, (free(90.0, 0.0) - w) / 2))
    opened, bend_open = 90.0, bend
    if free(90.0) >= w + 2 * opening:
        opened = _solve(lambda li: (w + 2 * opening) - free(li), touch, 90.0) or 90.0
    else:
        bend_open = _solve(lambda b: free(90.0, b) - (w + 2 * opening), 0.0, bend) or 0.0
    mid = axis * (float(r["lead"] @ axis) + r["near"]) / 2 + down * r["ends"] + side * float(r["lead"] @ side)
    hm, last, face, _tips = _parts()
    tilt = lambda: (lambda v: math.atan2(float(v @ axis), float(v @ down)))(hm.d.geom_xmat[face].reshape(3, 3)[:, 2])
    level_look(sw, lift, bend, settled, curl, base, hooked)
    here = tilt()
    level_look(sw, lift - 1.0, bend, settled, curl, base, hooked)
    per = (tilt() - here) / math.radians(1.0)
    return {"swing_deg": sw, "lift_deg": lift, "bend": bend, "touch_deg": float(touch), "open_deg": float(opened), "bend_open": float(bend_open),
            "opens_mm": 1000.0 * opening,
            "down": down, "axis": axis, "mid": mid, "up_mm": 1000.0 * r["up"], "below_mm": 1000.0 * r["below"], "near_up_mm": 1000.0 * r["near_up"], "lean_deg": r["lean_deg"],
            "along_mm": [1000.0 * a for a in r["along"]], "askew_deg": r["askew_deg"], "last_joint_rad": r["last_joint_rad"], "tilt_per_lean": per, "curl": curl, "settled": settled, "base": base, "hooked": hooked}


# ---- the lowest things: the two sides' very ends against a thing resting on the table (the hand may be tilted)

def profile(width_mm, top_mm, rounded, n=41):
    """A thing's cross-section, seen along the row of fingertips, as points on its outline: (across, up from the
    table) in metres. `rounded`: an ellipse (a lying cylinder, a flattened ball); else a rectangle."""
    a, b = width_mm / 2000.0, top_mm / 1000.0
    if rounded:
        th = np.linspace(0.0, 2.0 * math.pi, 2 * n, endpoint=False)
        return np.column_stack([a * np.cos(th), b / 2.0 + b / 2.0 * np.sin(th)])
    up, across = np.linspace(0.0, b, n), np.linspace(-a, a, n)
    return np.vstack([np.column_stack([np.full(n, -a), up]), np.column_stack([np.full(n, a), up]), np.column_stack([across, np.full(n, b)])])


def _to_capsule(p, a, b, r):
    """From each point to a capsule's surface (under nought: inside), and the capsule's middle line's nearest points."""
    ab = b - a
    t = np.clip((p - a) @ ab / float(ab @ ab), 0.0, 1.0)
    c = a + t[:, None] * ab
    return np.linalg.norm(p - c, axis=1) - r, c


def _to_box(p, at, turn, half):
    """From each point to a box's surface (under nought: inside), and the box's nearest points."""
    q = (p - at) @ turn
    c = np.clip(q, -half, half)
    out = np.linalg.norm(q - c, axis=1)
    inside = np.min(half - np.abs(q), axis=1)
    return np.where(out > 0.0, out, -inside), at + c @ turn.T


def _digit(hm, geom):
    """A digit's last segment as the shapes that can touch: its round end (a bar across) and its flat slab."""
    m, d, out = hm.m, hm.d, []
    for g in (geom, hm.pad[geom]):
        if g < 0:
            continue
        at, turn = d.geom_xpos[g].copy(), d.geom_xmat[g].reshape(3, 3).copy()
        if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_CAPSULE:
            half, r = float(m.geom_size[g][1]), float(m.geom_size[g][0])
            out.append(("capsule", at - half * turn[:, 2], at + half * turn[:, 2], r))
        else:
            out.append(("box", at, turn, m.geom_size[g].copy()))
    return out


def _meets(shapes, pts, axis, sign):
    """How far a thing (its outline's points `pts`) can go along `axis` (`sign` +1) or against it (-1) from where it
    is until it touches the digit, the touching point's place on the digit, and the way the digit's surface faces
    there. "under" if it never touches (it passes under the digit), "in" if it stands in the digit already."""
    def near(x):
        best = None
        for s in shapes:
            dist, c = _to_capsule(pts + sign * x * axis, *s[1:]) if s[0] == "capsule" else _to_box(pts + sign * x * axis, *s[1:])
            i = int(np.argmin(dist))
            if best is None or dist[i] < best[0]:
                best = (float(dist[i]), c[i], pts[i] + sign * x * axis)
        return best
    lo, hi = 0.0, 0.12
    if near(lo)[0] <= 0.0:
        return "in"
    step = 0.0005                                         # the first touch, coming from clear
    x = lo
    while x < hi and near(x + step)[0] > 0.0:
        x += step
    if x >= hi:
        return "under"
    lo, hi = x, x + step
    for _ in range(18):
        mid = (lo + hi) / 2.0
        lo, hi = (mid, hi) if near(mid)[0] > 0.0 else (lo, mid)
    dist, c, p = near(lo)
    return lo, p, _unit(p - c)


def ends_look(swing_deg, lift_deg, bend, tilt_deg, outline, rest_mm, settled=False):
    """The hand in one shape, tilted `tilt_deg` (`_level_frame`), its lowest end `rest_mm` over the table, the fingers
    straight at their stop; a thing with the cross-section `outline` (`profile`) resting on the table between the
    thumb's end and the fingers'. How much room it has between them (m: nought when both touch it, under nought when
    it does not fit), how far the thumb's end reaches below the fingers' ends, how far below level each side's press
    on it points (degrees), where each side touches it (m over the table), where the fingertips are along the row
    from the thumb's touch, and the point on the table under the thing's middle when it is held (hand's frame)."""
    hm, last, _face, _tips = _parts()
    down, axis, side = _level_frame(tilt_deg)
    hm.shape(swing_deg, lift_deg, bend, 1.0, 0.0)
    if settled:
        settle(hm)
    low = old.lowest(hm, down)
    table = max(float(low[0]), float(low[1])) + rest_mm / 1000.0           # along `down`
    thumb = _digit(hm, hm.thumb[2])
    fingers = [(_f, _digit(hm, g), g) for _f, i, g in hm.fingers if i == 3]
    t_at = float(hm.d.geom_xpos[hm.thumb[2]] @ axis), float(hm.d.geom_xpos[hm.thumb[2]] @ side)
    f_at = float(np.mean([hm.d.geom_xpos[g] @ axis for _f, _s, g in fingers]))
    start = (t_at[0] + f_at) / 2.0                         # the thing's middle to begin with: between the two sides
    along = np.linspace(-0.012, 0.012, 7)

    def pts(centre_side):
        return np.vstack([axis * (start + y) + down * (table - z) + side * (centre_side + a) for y, z in outline for a in along])
    t = _meets(thumb, pts(t_at[1]), axis, -1.0)
    found = [_meets(shapes, pts(float(hm.d.geom_xpos[g] @ side)), axis, 1.0) for _f, shapes, g in fingers]
    if t == "in" or "in" in found:                          # the two sides are nearer each other than the thing is wide
        return {"room": -1.0, "below": float(low[0]) - float(low[1])}
    best = min((f for f in found if f != "under"), key=lambda f: f[0], default=None)
    if t == "under" or best is None:                       # one side's end is too high over the table to meet it at all
        return {"room": 1.0, "below": float(low[0]) - float(low[1])}
    slope = lambda n: math.degrees(math.asin(float(np.clip(n @ down, -1.0, 1.0))))
    held = start + (best[0] - t[0]) / 2.0                  # (the thing's middle along `axis` with the room shared out)
    touch = t[1]
    return {"room": t[0] + best[0], "below": float(low[0]) - float(low[1]), "slopes_deg": (slope(t[2]), slope(best[2])),
            "touch_up": (table - float(t[1] @ down), table - float(best[1] @ down)),
            "along": [float(hm.d.geom_xpos[g] @ side) - float(touch @ side) for _f, _s, g in fingers], "back": hm.thumb_back(),
            "mid": axis * held + down * float(low[1]) + side * float(touch @ side), "ends": float(low[1])}


def ends(*args):
    """`_ends`, worked out once and remembered on disk (data/cache/bodymap: a minute's search, the same for every run
    while the hand is the same hand; the file's name carries the question and the hand's measurements)."""
    import hashlib, json
    hm = old.hand_map()
    mark = hashlib.sha1(repr(args).encode() + hm.m.body_pos.tobytes() + hm.m.geom_size.tobytes() + hm.m.jnt_range.tobytes()
                        + hm.m.wrap_prm.tobytes() + Path(__file__).read_bytes()).hexdigest()[:20]
    path = Path(__file__).resolve().parents[2] / "data" / "cache" / "bodymap" / f"ends-{mark}.json"
    if path.exists():
        s = json.loads(path.read_text())
        return None if s is None else {k: np.array(v) if k in ("down", "axis", "mid") else v for k, v in s.items()}
    s = _ends(*args)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f".{id(s)}.tmp")
    tmp.write_text(json.dumps(None if s is None else {k: v.tolist() if isinstance(v, np.ndarray) else v for k, v in s.items()}))
    tmp.replace(path)
    return s


@lru_cache(maxsize=256)
def _ends(width_mm, top_mm, rounded, rest_mm, swings_deg, tilts_deg, bends, lift_min_deg, inside_mm, level_mm, slope_max_deg, settles=False):
    """The shape for one of the lowest things pinched with the very ends, or None: the fingers straight at their
    stop, the thumb straight or bent a little (`bends`; `settles`: bent, it is taken as it is once a press has
    straightened its middle joint, `settle`; else as it is in the air, for a thing pressed too lightly for that),
    the hand tilted. Of
    every bend and swing of the thumb and tilt of the hand, with the thumb leant in until the thing just fits
    between the two ends, the one that best has: the two sides' ends level with each other (within `level_mm`); the
    thumb's touch inside the row of fingertips, a finger each side of it (`inside_mm`; None for a short thing:
    opposite the middle of one fingertip); neither side's press pointing more than `slope_max_deg` below level, and
    as little as can be had.
    As `level` gives it, with `tilt_deg`, `slopes_deg`, `touch_mm` (where each side touches, over the table) and
    `sweep_mm` (how far the thumb's end travels towards the fingers from leant right out to there)."""
    outline = profile(width_mm, top_mm, rounded)
    hm, last, face, _tips = _parts()
    best = None
    for bend in bends:
        for sw in swings_deg:
            for tilt in tilts_deg:
                room = lambda li: ends_look(sw, li, bend, tilt, outline, rest_mm, (settles and bend > 0.0))["room"]
                lift = _solve(lambda li: -room(li), lift_min_deg, 90.0, 18)  # (leant out there is room; leant in, none)
                if lift is None:
                    continue
                r = ends_look(sw, lift + 0.02, bend, tilt, outline, rest_mm, (settles and bend > 0.0))
                if "back" not in r or r["back"] > 1e-6 or abs(1000.0 * r["below"]) > level_mm or max(r["slopes_deg"]) > slope_max_deg:
                    continue
                if inside_mm is None:
                    outside = min(abs(1000.0 * x) for x in r["along"])
                else:
                    outside = max(0.0, 1000.0 * r["along"][0] + inside_mm) + max(0.0, inside_mm - 1000.0 * r["along"][1])
                score = abs(1000.0 * r["below"]) + 0.5 * outside + 0.1 * max(0.0, max(r["slopes_deg"]))
                if best is None or score < best[0]:
                    best = (score, float(bend), float(sw), float(tilt), float(lift) + 0.02, r)
    if best is None:
        return None
    _score, bend, sw, tilt, lift, r = best
    down, axis, side = _level_frame(tilt)
    tip = hm.thumb[2]
    at = lambda li, settled: float((settle(hm.shape(sw, li, bend, 1.0, 0.0)) if settled else hm.shape(sw, li, bend, 1.0, 0.0)).d.geom_xpos[tip] @ axis)
    sweep = at(lift, (settles and bend > 0.0)) - at(90.0, False)
    slab = lambda: (lambda v: math.atan2(float(v @ axis), float(v @ down)))(hm.d.geom_xmat[face].reshape(3, 3)[:, 2])
    at(lift, (settles and bend > 0.0))
    here, last_joint = slab(), float(hm.d.qpos[_string()[1]])
    at(lift - 1.0, (settles and bend > 0.0))
    per = (slab() - here) / math.radians(1.0)
    return {"swing_deg": sw, "lift_deg": lift, "bend": bend, "touch_deg": lift, "open_deg": 90.0, "bend_open": bend,
            "opens_mm": 1000.0 * sweep, "down": down, "axis": axis, "mid": r["mid"],
            "below_mm": 1000.0 * r["below"], "along_mm": [1000.0 * a for a in r["along"]], "askew_deg": 0.0, "last_joint_rad": last_joint,
            "tilt_per_lean": per, "curl": 0.0, "settled": (settles and bend > 0.0), "base": 1.0, "hooked": False, "tilt_deg": tilt,
            "slopes_deg": list(r["slopes_deg"]), "touch_mm": [1000.0 * x for x in r["touch_up"]], "sweep_mm": 1000.0 * sweep}
