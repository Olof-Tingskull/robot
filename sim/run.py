"""One run of a thing: the set-up, the outside's part, and the measuring. Grip itself is robot/grip/grip.py; this is
everything round it that exists only because we simulate.

The set-up (given, not grip's choice): the thing on the table, the hand at its start place for the direction it comes
from, where the thing should be put. The outside (what the arm will do one day): says "take", then lifts and carries
while saying "hold", lowers the thing to just above its place, says "put down". Measured (simulation data): how far the
thing was pushed while the hand closed, whether it was lifted, how it moved in the hand, where it ended.

    result = run(thing, seen_off_m=(0, 0, 0), place="same")"""
import math, tomllib
from pathlib import Path

import numpy as np

from robot.bodymap.old import mat_from_quat, min_jerk, quat_conj, quat_mul, slerp
from robot.grip import ways
from robot.grip.grip import grip, numbers as grip_numbers
from robot.hardware import motors
from robot.senses import senses
from sim.physics import old as physics

HERE = Path(__file__).resolve().parent
GIVEN = ("shape", "rests", "size_mm", "from", "weight_g")       # what grip is told about the thing: never its name


def numbers():
    return tomllib.loads((HERE / "run.toml").read_text())


def _angle_deg(q):
    return math.degrees(2.0 * math.acos(min(1.0, abs(float(q[0])))))


def _tilt(q0, q1):
    a, b = mat_from_quat(q0)[:, 2], mat_from_quat(q1)[:, 2]
    return math.degrees(math.acos(max(-1.0, min(1.0, float(a @ b)))))


def _turn_z(deg):
    h = math.radians(deg) / 2.0
    return np.array([math.cos(h), 0.0, 0.0, math.sin(h)])


def _shares(f):
    share = lambda k: round(float(f[2 * k] / f[2 * k + 1]), 2) if f[2 * k + 1] > 1e-6 else None
    links = [round(float(v / f[6:9].sum()), 2) for v in f[6:9]] if f[6:9].sum() > 1e-6 else None
    return {"thumb": share(0), "fingers": share(1), "palm": share(2)}, links


def run(thing, seen_off_m=(0.0, 0.0, 0.0), place="same", frame=None, only_lift=False, rough=None):
    """One run; its result as the old project's trials gave it, judged the same way. `frame(world, label)` is called
    every tick (for a film). `only_lift`: the thing is taken, raised a little ([lift] in run.toml) and held still a
    moment, and that is all (sim/lift.py: for a thing with no way of gripping yet; not judged). `rough`: the world made
    a little wrong for this try (sim/rough.py `Rough`: the wrist, the motors, the senses, the thing itself); grip is told
    the thing as it is said to be."""
    n = numbers()
    c, off = n["run"], np.asarray(seen_off_m, float)
    given = {k: thing[k] for k in GIVEN if k in thing}
    o = physics.old_thing(thing if rough is None else rough.thing(thing))
    w = physics.World(o)
    w.command = lambda fingers, stop_pull_N=None, pull_N=None: physics.command(w, fingers, stop_pull_N, pull_N)    # the pretend motors (robot/hardware/motors.py)
    if rough is not None:
        rough.world(w)
    try:
        return _run(w, o, thing, given, c, n, off, place, frame, only_lift, rough)
    finally:
        w.close()


def _run(w, o, thing, given, c, n, off, place, frame, only_lift=False, rough=None):
    dt = w.steps_per_tick * w.dt
    label = [""]

    def tick(order, note):
        sense = senses.read(w, dt, off)
        if rough is not None:
            sense = rough.sense(sense)
        out, note = grip(order, given, sense, note)
        motors.send(w, out if rough is None else rough.out(out))
        return out, note

    def told():                                          # where the wrist is told to be (in a rough world it stands a little off that)
        return w.hand.target() if rough is None or rough.told is None else rough.told

    def step(watch=None):
        goal, k = getattr(w, "wrist_goal", None), w.steps_per_tick
        a_p, a_q = w.hand.target()
        if rough is not None:
            goal = rough.wrist(goal, (a_p, a_q))
        for i in range(1, k + 1):                        # the wrist goes to where it was told through the tick, not at once
            if goal is not None:
                w.hand.set_target(a_p + (goal[0] - a_p) * i / k, slerp(a_q, goal[1], i / k))
            w.step(1)
        w.wrist_goal = None
        if watch is not None:
            watch()
        if frame is not None:
            frame(w, label[0])

    # the set-up: the thing settles, the hand out of the way
    away = (np.array([0.0, 0.0, 0.8]), np.array([1.0, 0.0, 0.0, 0.0]))
    w.hand.place(*away)
    for _ in range(round(c["settle_s"] / dt)):
        w.hand.set_target(*away)
        w.step(w.steps_per_tick)
    p0, q0 = w.thing_pose()
    dx, dy, turn = n["places"][place] if isinstance(place, str) else place
    way = ways.way(given, (p0 + off).tolist(), q0.tolist())
    out = {"thing": thing["name"], "seen_off_mm": (1000 * off).round(1).tolist(), "place": place, "way": way.get("way"),
           "plain": way.get("plain"), "upright": physics.upright(o), "long": physics.long_axis(o) is not None}
    if way["way"] is not None:                           # where the thing really stands against where it is seen, in the hand's
        really = mat_from_quat(np.array(way["quat"])).T @ (-off)    # own directions: out of the palm, index to little finger, to the wrist
        out["really_mm"] = (1000 * really).round(1).tolist()
    if way["way"] is None:                               # nothing to try
        out.update(planned=False, note=way["why"], lifted=False, lift_share=0.0, pushed_mm=0.0, knocked_over=False,
                   slip_mm=0.0, slip_deg=0.0, axis_deg=0.0, dropped=False, place_mm=0.0, tilt_deg=0.0, drag_mm=0.0,
                   release_gap_mm=0.0, thumb_back_mm=0.0, inside=None, thumb_links=None, gave_up=False)
        out.update(physics.judge(out))
        return out
    # … and the hand at its start place for this direction, open in the shape grip first asks for
    start = np.array(way["pos"]) - np.array(way["in"]) * way["back_m"]
    w.hand.place(start, np.array(way["quat"]))
    note = {}
    o1, note = tick("take", note)
    w.hand.snap()
    # take
    label[0] = "take"
    g = grip_numbers()
    most = (g["take"]["shape_s"] + 1.875 * way["back_m"] / g["take"]["approach_m_s"] + g["take"]["meet_max_m"] / g["take"]["meet_m_s"]
            + g["take"]["close_max_s"]) + c["take_slack_s"]
    t0 = w.t
    step()
    while w.t - t0 < most:
        o1, note = tick("take", note)
        step()
        if o1["done"]:
            break
    pc, qc = w.thing_pose()
    con = w.contacts()
    out["took"] = o1["says"]
    out["gave_up"] = "gave up" in o1["says"]
    out["pushed_mm"] = round(1000 * float(np.linalg.norm((pc - p0)[:2])), 1)
    out["knocked_over"] = bool(out["upright"] and _tilt(q0, qc) > 20)
    out["hand_on_table"] = bool(con["hand_on_table"])
    hold_p, hold_q = w.thing_in_hand()
    # hold: the outside lifts and carries, watching the thing in the hand
    long = physics.long_axis(o)
    axis0 = None if long is None else mat_from_quat(hold_q) @ np.asarray(long)
    worst = {"mm": 0.0, "deg": 0.0, "axis": 0.0, "lost_s": 0.0, "back": w.hand.thumb_back(), "faces": np.zeros(9), "ticks": 0}

    def watch():
        ph, qh = w.thing_in_hand()
        worst["mm"] = max(worst["mm"], 1000 * float(np.linalg.norm(ph - hold_p)))
        worst["deg"] = max(worst["deg"], _angle_deg(quat_mul(quat_conj(hold_q), qh)))
        if axis0 is not None:
            worst["axis"] = max(worst["axis"], math.degrees(math.acos(min(1.0, abs(float(axis0 @ (mat_from_quat(qh) @ np.asarray(long))))))))
        worst["lost_s"] = worst["lost_s"] + dt if w.contacts()["count"] == 0 else 0.0
        worst["back"] = max(worst["back"], w.hand.thumb_back())
        worst["faces"] += w.faces()
        worst["ticks"] += 1

    def carry(to_p, to_q, seconds, note):
        a_p, a_q = told()
        for i in range(1, round(seconds / dt) + 1):
            f = min_jerk(i * dt / seconds)
            _, note = tick("hold", note)
            motors.wrist(w, a_p + f * (np.asarray(to_p) - a_p), slerp(a_q, np.asarray(to_q), f))
            step(watch)
        return note

    label[0] = "hold"
    hp, hq = told()
    if only_lift:                                        # a little way up, and still a moment: is it in the hand?
        up = n["lift"]
        note = carry(hp + np.array([0.0, 0.0, up["up_m"]]), hq, up["up_s"], note)
        note = carry(hp + np.array([0.0, 0.0, up["up_m"]]), hq, up["wait_s"], note)
        pl, _ = w.thing_pose()
        out.update(rose_mm=round(1000 * float(pl[2] - p0[2]), 1), asked_mm=round(1000 * up["up_m"], 1),
                   in_hand=bool(w.contacts()["count"] > 0 and pl[2] - p0[2] >= 0.7 * up["up_m"]),
                   slip_mm=round(worst["mm"], 1), slip_deg=round(worst["deg"], 1), axis_deg=round(worst["axis"], 1))
        return out
    note = carry(hp + np.array([0.0, 0.0, c["lift_m"]]), hq, c["lift_s"], note)
    pl, _ = w.thing_pose()
    out["lifted"] = bool(pl[2] - p0[2] >= 0.7 * c["lift_m"])
    out["lift_share"] = round(float(np.clip((pl[2] - p0[2]) / c["lift_m"], 0.0, 1.0)), 3)
    rz = _turn_z(turn)
    wp, wq = told()
    note = carry(pl + mat_from_quat(rz) @ (wp - pl) + np.array([dx, dy, 0.0]), quat_mul(rz, wq), c["carry_s"], note)
    pk, _ = w.thing_pose()
    out["slip_mm"], out["slip_deg"], out["axis_deg"] = round(worst["mm"], 1), round(worst["deg"], 1), round(worst["axis"], 1)
    out["dropped"] = bool(out["lifted"] and (pk[2] - p0[2] < 0.5 * c["lift_m"] or worst["lost_s"] > 0.1))
    out["thumb_back_mm"] = round(1000 * max(0.0, worst["back"]), 1)
    out["inside"], out["thumb_links"] = _shares(worst["faces"])
    # … and lowers it to just above its place, by where it is seen in the hand
    fix = np.append(p0[:2] + np.array([dx, dy]) - pk[:2], 0.0)
    far = float(np.linalg.norm(fix))
    if far > c["place_by_sight_max_m"]:
        fix *= c["place_by_sight_max_m"] / far
    wp, wq = told()
    note = carry(wp + fix - np.array([0.0, 0.0, max(0.0, (pk[2] - p0[2]) - 0.002)]), wq, c["lower_s"], note)
    # put down
    label[0] = "put down"
    t0, gap, pr = w.t, None, None
    d = g["put_down"]
    most = (d["down_max_m"] / d["down_m_s"] + d["let_go_max_s"] + d["open_s"] + d["make_room_max_m"] / d["make_room_m_s"]
            + d["back_s"] + c["put_down_slack_s"])
    while w.t - t0 < most:
        o1, note = tick("put down", note)
        if note.get("step") != "down" and gap is None:   # as the hand starts letting go: set down, not dropped?
            gap, pr = round(1000 * max(0.0, w.gap_to_table()), 1), w.thing_pose()[0]
        step()
        if o1["done"]:
            break
    if gap is None:
        gap, pr = round(1000 * max(0.0, w.gap_to_table()), 1), w.thing_pose()[0]
    out["release_gap_mm"] = gap
    out["put_down"] = o1["says"]
    label[0] = "done"
    for _ in range(round(c["end_s"] / dt)):
        step()
    pe, qe = w.thing_pose()
    out["place_mm"] = round(1000 * float(np.linalg.norm(pe[:2] - (p0[:2] + np.array([dx, dy])))), 1)
    out["tilt_deg"] = round(_tilt(q0, qe), 1)
    out["drag_mm"] = round(1000 * float(np.linalg.norm((pe - pr)[:2])), 1)
    out["planned"] = True
    out.update(physics.judge(out))
    return out
