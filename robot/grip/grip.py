"""Grip: one function (the owner, 2026-11-21; docs/grip.toml says it in plain words).

    out, note = grip(order, given, sense, note)

It is asked every tick. `order` is "take", "hold" or "put down", given from outside. `given` is the thing as numbers
(shape, rests, size_mm, weight_g as it is thought to be, and `from`: the direction the hand came from). `sense` is what
the hand knows now (robot/senses). `note` is what the last call handed back (start with {}): the last commands and a
few values from the past. Nothing else is remembered anywhere: the same question gets the same answer, and neither
`sense` nor `note` is changed.

`out`: `fingers` (what the hand's motors should do), `hand_to` (where the wrist should be now, a small step from where
it is; None while holding: something else moves the hand then), `done` (this order is finished), `says` (one plain
line for people).

Inside, an order goes through steps. Take: the open hand takes its shape, moves in, (for a thing the fingers will
draw against the standing thumb: slides along its fingers until the thumb feels it,) closes by feel. Hold: keeps its
hold. Put down: lowers until the thing touches the table, lets go, makes room, backs out. The closing by feel is the
old project's (robot/bodymap/old.py: its claw and its pinch), run here from plain numbers each tick."""
import copy, dataclasses, math, tomllib
from pathlib import Path

import numpy as np

from robot.bodymap import old
from robot.grip import closing, ways

HERE = Path(__file__).resolve().parent
KINDS = {"Claw": closing.Claw, "Wrap": old.Wrap, "Pinch": old.Pinch, "FingersFirst": closing.FingersFirst, "LeanIn": closing.LeanIn, "Span": closing.Span}


def numbers():
    return tomllib.loads((HERE / "grip.toml").read_text())


def _closing(note):
    """The old closing, built afresh from the note's plain numbers."""
    fn = object.__new__(KINDS[note["fn"]["kind"]])
    fn.__dict__.update(copy.deepcopy(note["fn"]["state"]))
    return fn


def _keep(note, fn):
    note["fn"]["state"] = copy.deepcopy(vars(fn))


def _path(note, to_pos, to_quat, seconds):
    """A smooth move of the wrist from where it is told to be now."""
    note["path"] = {"p0": list(note["at"][0]), "q0": list(note["at"][1]), "p1": [float(x) for x in to_pos],
                    "q1": [float(x) for x in to_quat], "s": max(float(seconds), 1e-6), "t": 0.0}


def _along(note, dt):
    """One tick along the path: where the wrist should be, and whether the path has ended."""
    p = note.get("path")
    if p is None:
        return False
    p["t"] += dt
    f = old.min_jerk(min(1.0, p["t"] / p["s"]))
    pos = np.array(p["p0"]) + f * (np.array(p["p1"]) - np.array(p["p0"]))
    note["at"] = [pos.tolist(), old.slerp(np.array(p["q0"]), np.array(p["q1"]), f).tolist()]
    if p["t"] >= p["s"] - 1e-9:
        note["path"] = None
        return True
    return False


def _nudge(note, cmd, sense, n):
    """The closing's own small move of the hand (the pinch lands on the table by feel), within its limits."""
    mv = np.asarray(cmd.move, float)
    if mv.any():
        v = old.mat_from_quat(np.array(sense["hand"][1])) @ mv
        sp = float(np.linalg.norm(v))
        if sp > n["hand"]["nudge_max_m_s"]:
            v *= n["hand"]["nudge_max_m_s"] / sp
        a = np.array(note["nudge"]) + v * sense["dt"]
        far = float(np.linalg.norm(a))
        if far > n["hand"]["nudge_max_m"]:
            a *= n["hand"]["nudge_max_m"] / far
        note["nudge"] = a.tolist()


def _aside(note, fn, feel, n, dt):
    """Moving in tight (the closing says how far to step: `probe_m`), an end of the thumb or of a finger touches: it has
    come down on the thing itself, which stands a little off. The hand stops where it is on its way, lifts a little and
    steps away from that end's side (the thumb's: towards the thumb), once; then it goes on. Before it steps it goes
    straight up until that end feels nothing (`aside_clear_mm` at most). True while it steps."""
    step_m = getattr(fn, "probe_m", 0.0)
    if step_m <= 0.0:
        return False
    if note.get("aside") is None:
        ends = feel.tips if getattr(feel, "tips", None) is not None else feel.parts()[:5]
        touch, at = float(np.max(ends[:5])) >= n["take"]["aside_touch_N"], int(note.get("stepped") or 0)
        if at == 2 or (at == 0 and not touch):
            return False
        rot = old.mat_from_quat(np.array(note["at"][1]))
        if at == 0:
            note.update(stepped=1, aside_side=-1.0 if float(ends[4]) >= n["take"]["aside_touch_N"] else 1.0, aside_up=0.0)
        if touch and note["aside_up"] < n["take"]["aside_clear_mm"] / 1000.0:
            # first straight up until that end feels nothing: it may be pressed into the thing, and a step to the side
            # then drags the thing along (a tape roll on its edge went with the fingertip that stood on its rim)
            go = n["hand"]["nudge_max_m_s"] * dt
            note["nudge"] = (np.array(note["nudge"]) - rot @ np.asarray(fn.down, float) * go).tolist()
            note["aside_up"] += go
            return True
        v = rot @ (note["aside_side"] * np.asarray(fn.axis, float) * step_m - np.asarray(fn.down, float) * fn.probe_up_m)
        note.update(aside=v.tolist(), stepped=2)
    v, go = np.array(note["aside"]), n["hand"]["nudge_max_m_s"] * dt
    far = float(np.linalg.norm(v))
    now = v if far <= go else v * go / far
    note["nudge"] = (np.array(note["nudge"]) + now).tolist()
    note["aside"] = None if far <= go else (v - now).tolist()
    return True


def _felt(sense, note, n):
    """What the hand feels, every touch and string-pull reading smoothed over `[feel] smooth_s` (kept in the note: what
    was felt up to now). One reading is never believed alone: a real sensor is noisy, and everything here is decided
    by a touch crossing a line."""
    feel, s = sense["feel"], n["feel"]["smooth_s"]
    if s <= 0.0 or not dataclasses.is_dataclass(feel):
        return feel
    k, was = 1.0 - math.exp(-sense["dt"] / s), note.get("felt")
    now = {key: np.asarray(getattr(feel, key), float) for key in ("pads", "tips", "pull") if getattr(feel, key, None) is not None}
    if was is not None:
        now = {key: np.asarray(was[key]) + k * (v - np.asarray(was[key])) for key, v in now.items()}
    note["felt"] = {key: v.tolist() for key, v in now.items()}
    return dataclasses.replace(feel, **now)


def _in_hand(sense):
    """Where the thing is, seen from the hand."""
    hp, hq = np.array(sense["hand"][0]), np.array(sense["hand"][1])
    return (old.mat_from_quat(hq).T @ (np.array(sense["thing"][0]) - hp)).tolist()


def _out(note, cmd, done, says, moves=True):
    cmd = copy.copy(cmd)
    cmd.move, cmd.turn = np.zeros(3), np.zeros(3)          # the hand's place is said in `hand_to`, not here
    hand_to = [(np.array(note["at"][0]) + np.array(note["nudge"])).tolist(), list(note["at"][1])] if moves else None
    # (`stop_pull_N`: a closing that stands the fingers at their stop as a wall may ask how hard their string holds them there)
    return {"fingers": cmd, "hand_to": hand_to, "done": bool(done), "says": says,
            "stop_pull_N": note.get("fn", {}).get("state", {}).get("stop_pull_N"),
            # (`pull_N`: a closing may ask the fingers' two strings to pull this much harder than their place asks: [the
            # first joints', the outer joints']. Fingers short of their stop hold a thing by pull alone)
            "pull_N": note.get("fn", {}).get("state", {}).get("pull_N")}, note


def grip(order, given, sense, note):
    n, dt = numbers(), sense["dt"]
    note = copy.deepcopy(note)
    if note.get("order") != order:                       # a new order: its first step
        note["order"], note["t"] = order, 0.0
        if order == "take":
            w = ways.way(given, sense["thing"][0], sense["thing"][1])
            note.update(step="shape", way=w, fn=w.get("fn"), at=[list(sense["hand_told"][0]), list(sense["hand_told"][1])],
                        nudge=[0.0, 0.0, 0.0], path=None, came_in=None, aside=None, stepped=0)
        elif order == "hold":
            note["step"] = "holding"
        elif order == "put down":
            note.update(step="down", at=[list(sense["hand_told"][0]), list(sense["hand_told"][1])], nudge=[0.0, 0.0, 0.0],
                        path=None)
    note["t"] += dt
    if note.get("way", {}).get("way") is None:           # no way of gripping could be worked out: nothing to do
        return {"fingers": old.Command(), "hand_to": None, "done": True, "says": "no way of gripping worked out: " + note.get("way", {}).get("why", "")}, note
    fn, feel, step = _closing(note), _felt(sense, note, n), note["step"]
    way = note["way"]

    if order == "take":
        if step == "shape":                              # the open hand takes its shape, standing still
            cmd = fn.shape()
            if note["t"] >= n["take"]["shape_s"]:
                note.update(step="in", t=0.0)
                _path(note, way["pos"], way["quat"], 1.875 * way["back_m"] / n["take"]["approach_m_s"])
            _keep(note, fn)
            return _out(note, cmd, False, "taking its shape")
        if step == "in":                                 # in to the thing, the shape kept
            cmd = fn.shape()
            if _aside(note, fn, feel, n, dt):
                return _out(note, cmd, False, "stepping aside: an end came down on the thing")
            if _along(note, dt):
                note.update(step="meet" if way.get("meet") else "close", t=0.0, came_in=_in_hand(sense), met=0.0)
            return _out(note, cmd, False, "moving in")
        if step == "meet":                               # the hand slides along its fingers until the standing thumb feels the thing:
            cmd = fn.shape()                             # the fingers will draw the thing against it, and it need not be drawn far
            m = n["take"]
            if feel.parts()[4] >= m["meet_touch_N"] or note["met"] >= m["meet_max_m"]:
                note.update(step="close", t=0.0)         # (`came_in` stays as it was before this slide: letting go, the hand
                                                         # goes back to where its thumb stood clear of the thing)
            else:
                along = old.mat_from_quat(np.array(note["at"][1])) @ np.array([0.0, 0.0, -1.0])    # the way the fingers point
                note["at"][0] = (np.array(note["at"][0]) + along * m["meet_m_s"] * dt).tolist()
                note["met"] += m["meet_m_s"] * dt
            return _out(note, cmd, False, "bringing the thumb to it")
        if step == "close":                              # closing by feel
            cmd, _ = fn.step(feel, dt)
            _nudge(note, cmd, sense, n)
            _keep(note, fn)
            # out of time, the closing still waits (a little) while what it tells the hand is changing: a thumb being
            # pushed back to its stop by the fingers moves the thing in the hand, and a lift begun then carries that along
            told = [float(x) for x in (*cmd.close, cmd.spread, cmd.swing, cmd.lift)]
            still = note.get("told") is not None and max(abs(x - y) for x, y in zip(told, note["told"])) <= n["take"]["rest_step"]
            note.update(told=told, rest=note.get("rest", 0.0) + dt if still else 0.0)
            late = note["t"] - way.get("close_max_s", n["take"]["close_max_s"])    # (a way with more steps may say it needs longer)
            if fn.settled or fn.gave_up or (late >= 0.0 and (note["rest"] >= n["take"]["rest_s"] or late >= n["take"]["rest_wait_max_s"])):
                note.update(step="held", held="holds it" if fn.settled else "gave up: the thumb lay on a finger" if fn.gave_up
                            else "ran out of time closing")
                return _out(note, cmd, True, note["held"])
            return _out(note, cmd, False, "closing")
        cmd, _ = fn.step(feel, dt)                       # held: waiting for the next order, keeping its hold
        _keep(note, fn)
        return _out(note, cmd, True, note["held"])

    if order == "hold":                                  # the hand is moved by something else: only the fingers
        cmd, _ = fn.step(feel, dt)
        _keep(note, fn)
        return _out(note, cmd, False, "holding", moves=False)

    # put down
    p = n["put_down"]
    if step == "down":                                   # lowered until the thing touches the table
        cmd, _ = fn.step(feel, dt)
        _nudge(note, cmd, sense, n)
        _keep(note, fn)
        if not sense["on_table"] and not note.get("lowering"):
            note["lowering"] = True
            _path(note, np.array(note["at"][0]) - np.array([0.0, 0.0, p["down_max_m"]]), note["at"][1],
                  p["down_max_m"] / p["down_m_s"])
        if sense["on_table"] or _along(note, dt):        # it touches, or the hand has gone as far down as it may
            note.update(step="let go", t=0.0, path=None, lowering=False)
        return _out(note, cmd, False, "setting it down")
    if step == "let go":                                 # the hand still, both sides let out evenly (if this closing can)
        cmd = fn.release(feel, dt)
        cmd = cmd[0] if isinstance(cmd, tuple) else cmd
        _nudge(note, cmd, sense, n)
        _keep(note, fn)
        if not getattr(fn, "even", False) or fn.free or note["t"] >= p["let_go_max_s"]:
            room = old.mat_from_quat(np.array(sense["hand"][1])) @ (np.array(_in_hand(sense)) - np.array(note["came_in"]))
            room[2] = 0.0                                # back to where the hand stood round the thing as it came in
            far = float(np.linalg.norm(room))
            if far > p["make_room_max_m"]:
                room *= p["make_room_max_m"] / far
            note.update(step="make room", t=0.0)
            _path(note, np.array(note["at"][0]) + room, note["at"][1], max(p["open_s"], far / p["make_room_m_s"]))
        return _out(note, cmd, False, "letting go")
    cmd = fn.release(feel, dt)
    cmd = cmd[0] if isinstance(cmd, tuple) else cmd
    _nudge(note, cmd, sense, n)
    _keep(note, fn)
    if step == "make room":                              # opening, the hand moving off the thing
        if _along(note, dt):
            back = np.array(note["at"][0]) - np.array(way["in"]) * way["back_m"] + np.array([0.0, 0.0, p["back_up_m"]])
            note.update(step="back", t=0.0)
            _path(note, back, note["at"][1], p["back_s"])
        return _out(note, cmd, False, "opening")
    if step == "back":                                   # out the way it came, and up
        if _along(note, dt):
            note["step"] = "clear"
        return _out(note, cmd, note["step"] == "clear", "backing out")
    return _out(note, cmd, True, "clear of the thing")
