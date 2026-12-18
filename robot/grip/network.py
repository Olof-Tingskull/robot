"""The neural network that is to answer as grip does (the owner, 2026-12-02: "Network now"). A beginning.

    out, note = network(order, given, sense, note)

The same question and the same kind of answer as robot/grip/grip.py `grip`. What differs is the note: grip's note
holds its whole plan and where it is in it; the network's holds only what a network cannot read off the present
moment, and nothing it has worked out itself:

    order, t    the order it was last given, and for how long (s)
    seen0       where the thing was seen when "take" began (position, turn)
    last        its own last answer (the fingers, the strings, done)

What it is asked becomes one row of numbers (`asked`), what it answers another (`answer`, `said`); in between are
plain layers (`forward`). Trained by sim/train.py on what grip itself answered in real runs (sim/examples.py). The
numbers are in network.toml; the trained weights in data/ (not in version control): without them `network` raises.

It copies grip tick by tick and knows nothing else: it has no plan, no steps and no rules. Whether that is enough is
what is being found out."""
import tomllib
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from robot.bodymap import old

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORDERS = ("take", "hold", "put down")
SHAPES = ("cylinder", "cuboid", "sphere")
LAST = 11                                                # the last answer: the fingers (6), the stop's pull and whether, the two strings' pull, done


@lru_cache(maxsize=1)
def numbers():
    return tomllib.loads((HERE / "network.toml").read_text())


def _rotvec(q):
    """A turn (w, x, y, z) as an axis times its angle (rad)."""
    q = np.asarray(q, float)
    q = q if q[0] >= 0.0 else -q
    s = float(np.linalg.norm(q[1:]))
    return np.zeros(3) if s < 1e-12 else q[1:] / s * 2.0 * np.arctan2(s, q[0])


def _quat(v):
    a = float(np.linalg.norm(v))
    return np.array([1.0, 0.0, 0.0, 0.0]) if a < 1e-12 else np.concatenate([[np.cos(a / 2.0)], np.sin(a / 2.0) * np.asarray(v, float) / a])


def _most(v, top):
    """`v`, no longer than `top`."""
    n = float(np.linalg.norm(v))
    return np.asarray(v, float) if n <= top else np.asarray(v, float) * (top / n)


def _tops():
    """The longest step and the biggest turn the wrist may be asked for in a tick, in the row's own units."""
    n = numbers()
    return n["limit"]["step_mm"] * 0.001 / n["scale"]["step_m"], np.radians(n["limit"]["turn_deg"]) / n["scale"]["turn_rad"]


def thing_row(given):
    """The thing as numbers: its shape, how it rests, the way the hand comes, its three measurements, its weight."""
    s, d = numbers()["scale"], [float(x) for x in given["size_mm"]]
    d = [d[0], d[0], d[1]] if len(d) == 2 else d          # a cylinder: across, across, long
    return np.array([*(float(given["shape"] == k) for k in SHAPES), float(given.get("rests") == "standing"),
                     float(given.get("rests") == "lying"), float(given.get("from") == "above"),
                     *(x / s["size_mm"] for x in d), given["weight_g"] / s["weight_g"]])


def begin(note, order, sense):
    """The note at the start of a tick: a new order starts its clock, and "take" remembers where the thing is seen."""
    note = dict(note)
    if note.get("order") != order:
        note.update(order=order, t=0.0)
        if order == "take" or "seen0" not in note:
            note["seen0"] = [list(sense["thing"][0]), list(sense["thing"][1])]
    note["t"] = note["t"] + sense["dt"]
    note.setdefault("last", [0.0] * LAST)
    return note


def asked(order, thing, sense, note):
    """What the network is asked, as one row of numbers. `thing`: `thing_row(given)`; `note`: after `begin`."""
    s, f = numbers()["scale"], sense["feel"]
    hp, hq = np.asarray(sense["hand"][0], float), np.asarray(sense["hand"][1], float)
    rh = old.mat_from_quat(hq)
    tp, rt = np.asarray(sense["thing"][0], float), old.mat_from_quat(np.asarray(sense["thing"][1], float))
    p0, r0 = np.asarray(note["seen0"][0], float), old.mat_from_quat(np.asarray(note["seen0"][1], float))
    rel, back = rh.T @ rt, r0.T @ rh                      # the thing as the hand sees it; the hand from where the thing was first seen
    return np.concatenate([
        [float(order == k) for k in ORDERS], thing, [note["t"] / s["time_s"]],
        rh.T @ (tp - hp) / s["near_m"], rel[:, 0], rel[:, 1],
        r0.T @ (hp - p0) / s["near_m"], back[:, 0], back[:, 1],
        rh.T @ np.array([0.0, 0.0, -1.0]), [hp[2] / s["height_m"]],
        rh.T @ (np.asarray(sense["hand_told"][0], float) - hp) / s["behind_m"],
        np.asarray(f.pads, float) / s["touch_N"], np.asarray(f.tips, float) / s["touch_N"], np.asarray(f.pull, float) / s["pull_N"],
        np.asarray(f.close, float), np.asarray(f.servos, float), np.asarray(f.joints, float),
        [float(sense["on_table"])], np.asarray(note["last"], float)])


def answer(out, sense):
    """Grip's answer as one row of numbers: what the network is to say. The fingers (6); where the wrist should be,
    as a step from where it was last told to be, in the hand's own directions (3 and 3), no longer than the wrist
    may be asked for in a tick ([limit]: towards grip's place, where that is further off); whether the hand is moved
    at all, whether the order is done; whether the fingers are held at their stop by a pull, and how hard; whether
    the two strings pull harder, and how hard each."""
    s, c = numbers()["scale"], out["fingers"]
    step, moves = np.zeros(6), out.get("hand_to") is not None
    if moves:
        gp, gq = np.asarray(sense["hand_told"][0], float), np.asarray(sense["hand_told"][1], float)
        far, round_ = _tops()
        step[:3] = _most(old.mat_from_quat(gq).T @ (np.asarray(out["hand_to"][0], float) - gp) / s["step_m"], far)
        step[3:] = _most(_rotvec(old.quat_mul(old.quat_conj(gq), np.asarray(out["hand_to"][1], float))) / s["turn_rad"], round_)
    stop, pull = out.get("stop_pull_N"), out.get("pull_N")
    return np.concatenate([[*c.close, c.spread, c.swing, c.lift], step, [float(moves), float(bool(out["done"]))],
                           [float(stop is not None), 0.0 if stop is None else float(stop) / s["stop_pull_N"]],
                           [float(pull is not None), *((0.0, 0.0) if pull is None else (float(x) / s["pull_N"] for x in pull))]])


def remembered(y):
    """The part of an answer that is handed back in the note as `last`."""
    return [float(v) for v in (*y[:6], y[14], y[15], y[17], y[18], y[13])]


def said(y, sense):
    """A row the network answered, as grip's kind of answer."""
    s = numbers()["scale"]
    cmd = old.Command(close=tuple(float(np.clip(v, 0.0, 1.0)) for v in y[:3]), spread=float(y[3]), swing=float(y[4]), lift=float(y[5]))
    hand_to = None
    if y[12] >= 0.5:
        gp, gq = np.asarray(sense["hand_told"][0], float), np.asarray(sense["hand_told"][1], float)
        far, round_ = _tops()
        hand_to = [(gp + old.mat_from_quat(gq) @ (_most(y[6:9], far) * s["step_m"])).tolist(),
                   old.quat_mul(gq, _quat(_most(y[9:12], round_) * s["turn_rad"])).tolist()]
    return {"fingers": cmd, "hand_to": hand_to, "done": bool(y[13] >= 0.5), "says": "the network",
            "stop_pull_N": float(max(0.0, y[15]) * s["stop_pull_N"]) if y[14] >= 0.5 else None,
            "pull_N": [float(max(0.0, v) * s["pull_N"]) for v in y[17:19]] if y[16] >= 0.5 else None}


def forward(w, x):
    """The layers: `w` as sim/train.py saves it (what goes in and comes out brought to size, then each layer's weights)."""
    h = (np.asarray(x, np.float32) - w["x_mean"]) / w["x_std"]
    k = 0
    while f"w{k + 1}" in w:
        h = np.maximum(h @ w[f"w{k}"] + w[f"b{k}"], 0.0)
        k += 1
    return (h @ w[f"w{k}"] + w[f"b{k}"]) * w["y_std"] + w["y_mean"]


@lru_cache(maxsize=1)
def weights():
    path = ROOT / numbers()["net"]["weights"]
    if not path.exists():
        raise FileNotFoundError(f"the network has not been trained on this computer: {path} is missing (python sim/train.py)")
    with np.load(path) as z:
        return {k: z[k] for k in z.files}


def network(order, given, sense, note):
    note = begin(note, order, sense)
    y = forward(weights(), asked(order, thing_row(given), sense, note)).astype(float)
    note["last"] = remembered(y)
    return said(y, sense), note


def recorded(order, sense, out):
    """One tick as a row of plain numbers, for the examples (sim/examples.py): the order, what the hand knew, and
    what grip answered. `sense_of` and `out_of` read it back."""
    f, c, nan = sense["feel"], out["fingers"], float("nan")
    to, stop, pull = out.get("hand_to"), out.get("stop_pull_N"), out.get("pull_N")
    return np.concatenate([
        [ORDERS.index(order), sense["dt"]], f.pads, f.pull, f.close, f.servos, f.tips, f.joints,
        *sense["hand"], *sense["hand_told"], *sense["thing"], [float(sense["on_table"])],
        [*c.close, c.spread, c.swing, c.lift], *((to[0], to[1]) if to is not None else ([nan] * 3, [nan] * 4)),
        [float(bool(out["done"])), nan if stop is None else float(stop)], [nan, nan] if pull is None else [float(x) for x in pull]]).astype(float)


def sense_of(row):
    """A recorded tick as the sense it was."""
    feel = SimpleNamespace(pads=row[2:21], pull=row[21:24], close=row[24:27], servos=row[27:30], tips=row[30:35], joints=row[35:56])
    return {"dt": float(row[1]), "feel": feel, "hand": [row[56:59], row[59:63]], "hand_told": [row[63:66], row[66:70]],
            "thing": [row[70:73], row[73:77]], "on_table": bool(row[77])}


def out_of(row):
    """A recorded tick as the answer grip gave."""
    c = SimpleNamespace(close=tuple(row[78:81]), spread=row[81], swing=row[82], lift=row[83])
    return {"fingers": c, "hand_to": None if np.isnan(row[84]) else [row[84:87], row[87:91]], "done": bool(row[91]),
            "stop_pull_N": None if np.isnan(row[92]) else float(row[92]), "pull_N": None if np.isnan(row[93]) else [float(row[93]), float(row[94])]}
