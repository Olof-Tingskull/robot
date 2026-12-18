"""The mover: a network that moves the hand every tick, and writes nothing (the owner, 2026-12-04: "a neural network
that runs every tick, steers the fingers the whole time, and gets a state; it updates no state"; "Yes, the mover").

    out, note = mover(order, given, sense, note)

The same question and kind of answer as robot/grip/grip.py `grip`. Inside, the function itself still runs every
tick and keeps its notebook: it decides which step the hand is in, makes the plan, and writes down what it finds out
on the way. The mover is told all of that after this tick's decisions, except what the function told the hand
(`TOLD`: where the wrist was told to be, how far each joint is told to close, the strings' pull). In its place it is
told its own last answer. From that it answers the motors and the wrist. The order is done when the function says so.

The notebook is laid out as one row of numbers by robot/grip/twin.py's layout (data/grip/network/twin/layout.json,
`python sim/twin.py tables`); the mover's weights are in data/grip/network/mover/ (`python sim/mover.py`). Without
them `mover` raises. Its numbers are in mover.toml.

So far the function believes its own answers were carried out: what it writes down that adds up its own moves (how
far it has slid, sunk, risen) is its own sum, not the mover's. Where the mover copies the function closely the two
are the same; where it does not, they part. That is the first thing to watch in its tries."""
import json, re, tomllib
from functools import lru_cache
from pathlib import Path

import numpy as np

from robot.grip import network as N
from robot.grip import twin as T

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ANSWER = 19                                              # what the motors and the wrist are told: robot/grip/network.py `answer`
LAST = 11                                                # network.asked's own last answer, at its end (not used here: see `columns`)
CLOCK_AT = 13                                            # network.asked's order clock (not used: the notebook has the step's own clocks)
# What the function told the hand last tick, by meaning (the entries of its notebook, without the numbers of a list).
# The mover is not told these: they are the function's answer, and the mover gives its own.
TOLD = ("at", "nudge", "told", "fn.state.close", "fn.state.lift", "fn.state.bend", "fn.state.fingers_now",
        "fn.state.bend_more", "fn.state.string", "fn.state.pull_N", "fn.state.stop_pull_N")
SKIP = ("fn.state.c", "fn.state.p", "way.fn", "mover")   # the closings' settings, the closing under a second name, the mover's own
PLACES = ("at.0.", "path.p0.", "path.p1.", "way.pos.")   # places in the room: told from where the thing was first seen


@lru_cache(maxsize=1)
def numbers():
    return tomllib.loads((HERE / "mover.toml").read_text())


def folder():
    return ROOT / numbers()["net"]["folder"]


@lru_cache(maxsize=1)
def paths():
    """What is needed to fill the notebook's row: its numbers, the groups that say whether entries are there, its words."""
    p = T.folder() / "layout_paths.json"
    if not p.exists():
        raise FileNotFoundError(f"the notebook has not been laid out on this computer: {p} is missing (python sim/twin.py tables)")
    return json.loads(p.read_text())


WRIST = ("at", "nudge")                                 # where the function's plan has the wrist now: its place and its small offset


def _told(k):
    g = re.sub(r"\.\d+", "", k)
    return g in TOLD and not (numbers()["net"]["wrist_told"] and g in WRIST)


@lru_cache(maxsize=1)
def told():
    """The places of the notebook's row that hold what the function told the hand: its numbers, and the yes-or-no
    places that only say whether such numbers are there (whether the strings were told to pull harder this tick)."""
    lay, how = T.layout(), paths()
    nums = [i for i, k in enumerate(lay["names"][:lay["numbers"]]) if _told(k)]
    return nums + [lay["numbers"] + j for j, g in enumerate(how["groups"]) if all(_told(k) for k in g)]


@lru_cache(maxsize=4)
def keep(width):
    """Which places of a row of robot/grip/twin.py `asked` (`width` long; the notebook last) the mover is told: all but
    network.asked's order clock and its empty last answer, and what the function told the hand."""
    lay = T.layout()
    row0 = width - len(lay["names"])
    now = row0 - len(lay["clocks"]) * T.numbers()["note"]["clock_digits"] - 15     # network.asked's part ends here
    drop = {CLOCK_AT, *range(now - LAST, now), *(row0 + i for i in told())}
    return np.array([i for i in range(width) if i not in drop])


def flat(v, path, nums, strs):
    """A notebook as two flat lists, its numbers and its words, each under the path to it (sim/twin.py `flat`)."""
    if path in SKIP:
        return
    if isinstance(v, dict):
        for k, x in v.items():
            flat(x, f"{path}.{k}" if path else str(k), nums, strs)
    elif isinstance(v, str):
        strs[path] = v
    elif v is None:
        strs[path] = "<none>"
    elif isinstance(v, (bool, int, float, np.floating, np.integer, np.bool_)):
        nums[path] = float(v)
    elif isinstance(v, (list, tuple, np.ndarray)):
        for i, x in enumerate(v):
            flat(x, f"{path}.{i}", nums, strs)
    else:
        raise TypeError(f"{path}: {type(v)}")


def row_of(note, p0):
    """The function's notebook as the row robot/grip/twin.py lays out (sim/twin.py `as_rows`, one tick)."""
    lay, how = T.layout(), paths()
    nums, strs = {}, {}
    flat(note, "", nums, strs)
    r = np.zeros(len(lay["names"]), np.float32)
    for i, k in enumerate(how["kept"]):
        if k in nums:
            v = nums[k] - (float(p0[int(k.rsplit(".", 1)[1])]) if k.startswith(PLACES) else 0.0)
            r[i] = (v - lay["mean"][i]) / lay["unit"][i]
    for j, g in enumerate(how["groups"]):
        r[len(how["kept"]) + j] = g[0] in nums
    at = len(how["kept"]) + len(how["groups"])
    for k, vs in how["wordy"].items():
        w = strs.get(k, "")
        for v in vs:
            r[at] = w == v
            at += 1
    return r


@lru_cache(maxsize=1)
def weights():
    path = folder() / "weights.npz"
    if not path.exists():
        raise FileNotFoundError(f"the mover has not been trained on this computer: {path} is missing (python sim/mover.py)")
    with np.load(path) as z:
        return {k: z[k] for k in z.files}


PLAN_PLACES = ("path.p0", "path.p1", "way.pos")       # the start and end of the path the wrist is on, and where the plan ends


def near(x):
    """Where the wrist was told to be, as seen from the plan's own places, in the hand's own directions (mm / `near_mm`), for
    rows of robot/grip/twin.py `asked` (one a row). The same numbers are in the row already, but as two places far
    apart, each told from where the thing was first seen: a network asked for a step of a tenth of a millimetre
    cannot take one from the other finely enough (2026-12-05: off by 0.33 mm a tick on the tries kept out)."""
    lay, x = T.layout(), np.atleast_2d(np.asarray(x, np.float64))
    row0 = x.shape[1] - len(lay["names"])
    told = x[:, 117:120] * N.numbers()["scale"]["near_m"]
    q = x[:, 109:113] / np.linalg.norm(x[:, 109:113], axis=1, keepdims=True)    # how the wrist was told to be turned
    w, a, b, c = q.T
    rot = np.stack([np.stack([1 - 2 * (b * b + c * c), 2 * (a * b - c * w), 2 * (a * c + b * w)], -1),
                    np.stack([2 * (a * b + c * w), 1 - 2 * (a * a + c * c), 2 * (b * c - a * w)], -1),
                    np.stack([2 * (a * c - b * w), 2 * (b * c + a * w), 1 - 2 * (a * a + b * b)], -1)], 1)
    hand = lambda v: np.einsum("nji,nj->ni", rot, v)     # in the hand's own directions, as its step is answered: turning
    out = []                                             # one into the other is a product a network of this kind does badly
    if numbers()["net"]["wrist_told"]:                   # where the plan has the wrist now: its place and offset added
        i = [lay["names"].index(f"at.0.{k}") for k in range(3)]
        j = [lay["names"].index(f"nudge.{k}") for k in range(3)]
        val = lambda idx: x[:, [row0 + q for q in idx]] * np.asarray(lay["unit"])[idx] + np.asarray(lay["mean"])[idx]
        out.append(hand(told - val(i) - val(j)) * 1000.0 / numbers()["net"]["near_mm"])
    for p in PLAN_PLACES:
        i = [lay["names"].index(f"{p}.{k}") for k in range(3)]
        out.append(hand(told - (x[:, [row0 + j for j in i]] * np.asarray(lay["unit"])[i] + np.asarray(lay["mean"])[i])) * 1000.0 / numbers()["net"]["near_mm"])
    return np.concatenate(out, 1).astype(np.float32)


def asked(order, given, sense, seen0, row, last):
    """What the mover is asked, as one row of numbers: the moment, the function's notebook after this tick without
    what it told the hand, where the wrist was told to be from the plan's places, and the mover's own last answer."""
    x = T.asked(order, N.thing_row(given), sense, seen0, row)
    parts = [x[keep(len(x))], near(x)[0]] + ([np.asarray(last, np.float32)] if numbers()["net"]["last"] else [])
    return np.concatenate(parts)


def mover(order, given, sense, note):
    from robot.grip.grip import grip
    mine = T.seen(note.get("mover", {}), order, sense)
    fn_out, fn_note = grip(order, given, sense, {k: v for k, v in note.items() if k != "mover"})
    row = row_of(fn_note, mine["seen0"][0])
    y = N.forward(weights(), asked(order, given, sense, mine["seen0"], row, mine.get("last", np.zeros(ANSWER)))).astype(float)
    out = N.said(y, sense)
    out["done"] = fn_out["done"]
    out["says"] = "the mover: " + str(fn_note.get("step", ""))
    mine["last"] = N.answer(out, sense).tolist()
    return out, {**fn_note, "mover": mine}
