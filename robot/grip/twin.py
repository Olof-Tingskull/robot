"""The network that is asked exactly what grip is asked and answers exactly what grip answers, its notebook too
(the owner, 2026-12-03: what the function is told the network is told, what it hands back the network hands back).

    out, note = twin(order, given, sense, note)

robot/grip/network.py is not told grip's notebook, so two moments that look alike to it can have different answers
from grip. This one is given the whole notebook as one row of numbers of a fixed length (the same for every way of
gripping; sim/twin.py lays it out from grip's own tries and teaches the network) and writes the next row itself:
it is two networks of the same size. The first decides: of every entry that is a word, a yes-or-no or one of a few
values it says which it is after this tick, and of every clock (kept as a count of ticks) one of four things: it
stays, ticks on, or starts again at nought or at one (robot/grip/decide.py). The second, told the decision, answers
the motors, the wrist and how the notebook's numbers change, which is mostly not at all. The note it hands back
holds that row, where the thing was first seen (the row's places are told from there) and, for people and for the
run's measuring, which step it is in.

An experiment begun 2026-12-03. Its numbers are in twin.toml; the layout and the weights in data/ (not in version
control): without them `twin` raises."""
import json, tomllib
from functools import lru_cache
from pathlib import Path

import numpy as np

from robot.grip import decide as D
from robot.grip import network as N

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ANSWER = 19                                              # what the motors and the wrist are told: robot/grip/network.py `answer`


@lru_cache(maxsize=1)
def numbers():
    return tomllib.loads((HERE / "twin.toml").read_text())


def folder():
    return ROOT / numbers()["net"]["folder"]


@lru_cache(maxsize=1)
def layout():
    path = folder() / "layout.json"
    if not path.exists():
        raise FileNotFoundError(f"the notebook has not been laid out on this computer: {path} is missing (python sim/twin.py tables)")
    return json.loads(path.read_text())


@lru_cache(maxsize=2)
def weights(name="weights.npz"):
    path = folder() / name
    if not path.exists():
        raise FileNotFoundError(f"this network has not been trained on this computer: {path} is missing (python sim/twin.py fit)")
    with np.load(path) as z:
        return {k: z[k] for k in z.files}


def seen(note, order, sense):
    """The note at the start of a tick: where the thing was seen when "take" began (the row's places are told from there)."""
    note = dict(note)
    if note.get("order_now") != order:
        if order == "take" or "seen0" not in note:
            note["seen0"] = [list(sense["thing"][0]), list(sense["thing"][1])]
        note["order_now"] = order
    return note


def asked(order, thing, sense, seen0, row):
    """What it is asked, as one row of numbers: what robot/grip/network.py is asked of the present moment (without its
    clock and its last answer: those are in the notebook), how the hand and the thing are turned in the room and
    where the wrist was told to be from where the thing was first seen, and the notebook."""
    p0 = np.asarray(seen0[0], float)
    now = N.asked(order, thing, sense, {"seen0": seen0, "t": 0.0, "last": [0.0] * N.LAST})
    return np.concatenate([now, sense["hand"][1], sense["hand_told"][1], sense["thing"][1],
                           (np.asarray(sense["hand_told"][0], float) - p0) / N.numbers()["scale"]["near_m"], digits(row), row])


def digits(row):
    """Each of the notebook's clocks, which the row holds as a count of ticks, written out in twos (1, 2, 4, …) as
    well: grip changes step when a clock reaches a certain tick, and as one number among hundreds the 39th tick and
    the 40th look alike to a network (2026-12-03: it never once changed step on a clock)."""
    lay, bits = layout(), numbers()["note"]["clock_digits"]
    count = np.clip(np.round(np.asarray(row, float)[lay["clocks"]]), 0, 2 ** bits - 1).astype(int)
    return ((count[:, None] >> np.arange(bits)) & 1).astype(float).ravel()


CLOCK = D.CLOCK


@lru_cache(maxsize=1)
def choices():
    """The notebook's choices as the first network answers them (sim/twinfit.py lays them out when it is taught)."""
    path = folder() / "decide.json"
    if not path.exists():
        raise FileNotFoundError(f"this network has not been trained on this computer: {path} is missing (python sim/twin.py fit)")
    return json.loads(path.read_text())


def decided(row, y, lay):
    """The notebook's words, yes-or-no and few-valued entries and its clocks after this tick, from the first network's
    answer `y`: of each the choice it said loudest, among those that can follow where the entry is."""
    spec = choices()
    return D.put(spec, lay, row, D.chosen(spec, row, y, numbers()["decide"]["follow"]))[0]


def bounded(row, lay):
    """The row with every number no further from its usual value than the function was ever seen to have it, and a
    little more ([note] `most_spreads`); a clock no longer than its digits can say. Writing its own notebook tick
    after tick, a network that is a little off can add to a number for ever (2026-12-03, the first try at teaching
    it by doing: numbers of 10 000 000 000 in the notebook, and no answer to learn from)."""
    n = lay["numbers"]
    top = numbers()["note"]["most_spreads"] * np.asarray(lay["scale"][:n], float)
    row[:n] = np.clip(row[:n], -top, top)
    row[lay["clocks"]] = np.clip(row[lay["clocks"]], 0, 2 ** numbers()["note"]["clock_digits"] - 1)
    return row


def step_of(row, lay):
    a, names = lay["step"]
    return names[int(np.argmax(np.asarray(row)[a:a + len(names)]))]


def twin(order, given, sense, note):
    lay, w, w2 = layout(), weights(), weights("weights2.npz")
    note = seen(note, order, sense)
    row = np.asarray(note["row"], float) if "row" in note else np.asarray(lay["empty"], float)
    x = asked(order, N.thing_row(given), sense, note["seen0"], row)
    # First what is decided: the notebook's yes-or-no, counted and word entries after this tick. Then everything else,
    # asked again with that decision beside the question (sim/twinfit.py says why: a half-made change of step).
    after = decided(row, N.forward(w, x).astype(float), lay)
    y = N.forward(w2, np.concatenate([x, after])).astype(float)
    row = bounded(row + y[ANSWER:ANSWER + len(row)], lay)
    row[lay["decided"]] = after
    note["row"], note["step"] = row.tolist(), step_of(row, lay)
    out = N.said(y[:ANSWER], sense)
    out["says"] = "the network with the notebook: " + note["step"]
    return out, note
