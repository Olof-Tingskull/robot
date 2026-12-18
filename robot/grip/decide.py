"""The decisions in grip's notebook, for the network that answers the notebook too (robot/grip/twin.py): every entry
that is a word (which step), a yes-or-no or one of a few whole values (has the thumb touched), and every clock.

Each is one choice among a few: a word among the words seen, a value among the values seen, and of a clock one of
four things (it stays, ticks on, starts again at nought, or at one). The network says of each which one it is after
this tick, not how the entry changes: a change happens on one tick in hundreds, and a network taught "how it changes"
learns to say "it does not" (2026-12-03: it never once said the fingers had met the thing; docs/lessons.md).

Plain numpy and nothing else of this project, so that the fitting (sim/twinfit.py, another Python) can use it too.
The choices are laid out from grip's own notebooks (`laid`), with which choice was seen to follow which: asked to,
a word or a value only goes to one the function has gone to from where it is (the owner, 2026-12-03: an order of
steps that cannot be does nothing)."""
import numpy as np

CLOCK = 4                                                # what a clock may do in a tick: stay, tick on, start again at nought, or at one


def laid(lay, before, after):
    """The choices, from the notebook's layout and every row seen as it came in and as it went out."""
    names, clocks, spec = lay["names"], list(lay["clocks"]), []
    for a, n in lay["words"]:
        spec.append({"kind": "word", "name": names[a].split(" = ")[0], "at": a, "n": n})
    for i in lay["whole"]:
        if i not in clocks:
            values = sorted({*np.unique(np.round(before[:, i])).tolist(), *np.unique(np.round(after[:, i])).tolist()})
            spec.append({"kind": "value", "name": names[i], "at": i, "n": len(values), "values": values})
    for k, i in enumerate(clocks):
        spec.append({"kind": "clock", "name": names[i], "at": i, "n": CLOCK, "k": k})
    out = 0
    for g in spec:
        g["out"] = out if g["n"] > 1 else None           # (a choice of one is no choice: nothing is asked of the network)
        out += g["n"] if g["n"] > 1 else 0
        if g["kind"] != "clock":
            seen = np.zeros((g["n"], g["n"]), int)
            np.add.at(seen, (_class(g, before), _class(g, after)), 1)
            g["follows"] = (seen > 0).astype(int).tolist()
    return spec


def width(spec):
    return sum(g["n"] for g in spec if g["out"] is not None)


def _class(g, rows):
    """Which of its choices a word or a value is, in each row."""
    if g["kind"] == "word":
        return rows[:, g["at"]:g["at"] + g["n"]].argmax(1)
    return np.abs(rows[:, [g["at"]]] - np.asarray(g["values"], float)[None]).argmin(1)


def classes(spec, before, after, said):
    """Each choice in each row, as it came in and as grip left it: (rows, choices) twice. `said`: of each clock which
    of its four things it did (sim/twin.py `answered`). A clock has no choice as it comes in (-1)."""
    was, to = np.full((len(before), len(spec)), -1), np.zeros((len(before), len(spec)), int)
    for j, g in enumerate(spec):
        if g["kind"] == "clock":
            to[:, j] = said[:, CLOCK * g["k"]:CLOCK * (g["k"] + 1)].argmax(1)
        else:
            was[:, j], to[:, j] = _class(g, before), _class(g, after)
    return was, to


def chosen(spec, rows, y, follow=True):
    """What the network chooses for each row: `y` is its answer, one number for each choice of each entry, the largest
    wins. With `follow`, a word or a value only stays or goes where the function was seen to go from where it is."""
    rows, y = np.atleast_2d(np.asarray(rows, float)), np.atleast_2d(np.asarray(y, float))
    cls = np.zeros((len(rows), len(spec)), int)
    for j, g in enumerate(spec):
        if g["out"] is None:
            continue
        v = y[:, g["out"]:g["out"] + g["n"]]
        if follow and "follows" in g:
            may = np.asarray(g["follows"], bool)
            may[~may.any(1)] = True                      # (from a choice never seen as it came in: anywhere)
            v = np.where(may[_class(g, rows)], v, -np.inf)
        cls[:, j] = v.argmax(1)
    return cls


def put(spec, lay, rows, cls):
    """The notebook's decided entries (layout `decided`, in its order) after this tick, each as chosen."""
    rows = np.atleast_2d(np.asarray(rows, float))
    new, all_ = rows.copy(), np.arange(len(rows))
    for j, g in enumerate(spec):
        if g["kind"] == "word":
            new[:, g["at"]:g["at"] + g["n"]] = 0.0
            new[all_, g["at"] + cls[:, j]] = 1.0
        elif g["kind"] == "value":
            new[:, g["at"]] = np.asarray(g["values"], float)[cls[:, j]]
        else:
            count = np.round(rows[:, g["at"]])
            new[:, g["at"]] = np.choose(cls[:, j], [count, count + 1, np.zeros(len(rows)), np.ones(len(rows))])
    return new[:, lay["decided"]]
