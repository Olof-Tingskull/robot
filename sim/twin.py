"""The network that is asked and answers exactly what grip does, the notebook too (robot/grip/twin.py; the owner,
2026-12-03): its teaching, from grip's own recorded tries.

    python sim/twin.py notes       grip asked again every recorded moment of its own tries (data/grip/examples/*.npz:
                                   no simulation, the recorded senses), its whole notebook written out flat at every
                                   tick. It must give every recorded answer again exactly, and says so. 20 minutes.
    python sim/twin.py tables      the notebook laid out as one row of numbers of a fixed length (layout.json), and
                                   the two tables: what is asked (the moment and the notebook as it came in), what is
                                   answered (the motors, the wrist, and how the notebook changed)
    python sim/twin.py fit [first | second]   the fitting, by PyTorch (sim/twinfit.py, with this project's .venv): both
                                   networks, or only the one that decides the notebook's choices (a minute), or
                                   only the one that answers the rest (five)
    python sim/twin.py off         how far its answers are from grip's, tick by tick, the notebook too, and how many
                                   of its choices are right on the tick or when asked late
    (A try that breaks the physics engine kills its process, and `try` then waits for ever: stop it and try the
    things one at a time.)
    python sim/twin.py try [things]   every thing's 14 tries with it in grip's place, writing its own notebook

Everything is written to data/grip/network/twin/ (robot/grip/twin.toml `folder`). Nothing random but the seed.

The layout is read off the notebooks themselves: every number grip ever keeps gets a place (an entry that is the
same in every try is left out: it is a setting, not memory), every word it keeps (which step, which closing, what
the closing is doing) gets a yes-or-no place for each word seen, and entries that are not always there get a
yes-or-no place saying whether they are. Places in the room are told from where the thing was first seen."""
import hashlib, json, os, subprocess, sys, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
try:
    import mujoco  # noqa: F401
except ModuleNotFoundError:
    py = tomllib.loads((ROOT / "old.toml").read_text())["handsim"]["python"]
    os.execv(py, [py, *sys.argv])

from multiprocessing import get_context                  # noqa: E402

import numpy as np                                       # noqa: E402

from robot.grip import network as N                      # noqa: E402
from robot.grip import twin as T                         # noqa: E402

EXAMPLES = ROOT / "data" / "grip" / "examples"
SKIP = ("fn.state.c", "fn.state.p", "way.fn")            # settings handed along unchanged (checked), and the closing itself under a second name
PLACES = ("at.0.", "path.p0.", "path.p1.", "way.pos.")   # places in the room: told from where the thing was first seen
NOT_KEPT = ("way.plain",)                                # words for people


def flat(v, path, nums, strs, counted=None):
    """A notebook as two flat lists: its numbers and its words, each under the path to it. `counted`: the paths of
    the entries that are a yes or no or a count."""
    if path in SKIP:
        return
    if isinstance(v, dict):
        for k, x in v.items():
            flat(x, f"{path}.{k}" if path else str(k), nums, strs, counted)
    elif isinstance(v, str):
        strs[path] = v
    elif v is None:
        strs[path] = "<none>"
    elif isinstance(v, (bool, int, float, np.floating, np.integer, np.bool_)):
        nums[path] = float(v)
        if counted is not None and isinstance(v, (bool, int, np.integer, np.bool_)):
            counted.add(path)
    elif isinstance(v, (list, tuple, np.ndarray)):
        for i, x in enumerate(v):
            flat(x, f"{path}.{i}", nums, strs, counted)
    else:
        raise TypeError(f"{path}: {type(v)}")


def later(note, clocks, by):
    """`note` with its running clocks `by` seconds on (a copy)."""
    import copy
    note = copy.deepcopy(note)
    for path in clocks:
        at, parts = note, path.split(".")
        for part in parts[:-1]:
            at = at[int(part)] if isinstance(at, (list, tuple)) or hasattr(at, "shape") else at[part]
        if isinstance(at, tuple):                         # (a tuple cannot be written in: such a clock is left as it is)
            continue
        key = int(parts[-1]) if isinstance(at, list) or hasattr(at, "shape") else parts[-1]
        at[key] += by
    return note


def sense_of(row):
    """A recorded tick as the sense grip was given (the old project's own kind of feel, which its closings ask things of)."""
    from handsim.hand import Feel
    s = N.sense_of(row)
    f = s["feel"]
    s["feel"] = Feel(t=0.0, pads=f.pads.copy(), pull=f.pull.copy(), close=f.close.copy(), servos=f.servos.copy(),
                     tips=f.tips.copy(), joints=f.joints.copy())
    for k in ("hand", "hand_told", "thing"):
        s[k] = [list(s[k][0]), list(s[k][1])]
    return s


def noted(path):
    """One recorded try asked again: the notebook at every tick as it came in, and after the last as it went out."""
    from robot.grip.grip import grip
    out = T.folder() / "notes" / path.name
    if out.exists() and out.stat().st_mtime >= path.stat().st_mtime:
        return path.name, 0.0, ""
    with np.load(path) as z:
        ticks, given = z["ticks"], json.loads(str(z["given"]))
    note, rows, worst, odd, kept = {}, [], 0.0, "", {}
    late, missed, extra = T.numbers()["late"]["ticks"], [], []
    for row in ticks:
        nums, strs, counted = {}, {}, set()
        flat(note, "", nums, strs, counted)
        rows.append((nums, strs))
        for k in SKIP[:2]:                               # the settings handed along must not change once they are there
            v = note
            for part in k.split("."):
                v = v.get(part) if isinstance(v, dict) else None
            if v is not None:
                j = json.dumps(v, sort_keys=True, default=lambda a: a.tolist() if hasattr(a, "tolist") else str(a))
                if kept.setdefault(k, j) != j:
                    odd, kept[k] = k + " changed", j
        s, order = sense_of(row), N.ORDERS[int(row[0])]
        # The moments just after a change the notebook missed: a few ticks ago grip changed a word, a yes-or-no or a
        # count in its notebook (a new step, the thumb has touched). Had it not, the notebook would now be that old
        # one with its running clocks further on. Grip is asked what it does then, at this tick's senses: a network
        # that misses a change by a tick is in such a moment, and grip itself never is.
        for m in missed:
            m["ago"] += 1
            if m["order"] == order:
                was = later(m["note"], m["clocks"], m["ago"] * s["dt"])
                try:
                    o2, after = grip(order, given, s, was)
                except Exception:                        # (a notebook grip cannot go on from)
                    continue
                a, b = ({}, {}), ({}, {})
                flat(was, "", *a)
                flat(after, "", *b)
                extra.append((N.recorded(order, s, o2), a, b))
        missed = [m for m in missed if m["ago"] < late]
        before = note
        o, note = grip(order, given, s, note)
        n2, s2 = {}, {}
        flat(note, "", n2, s2)
        if s2 != strs or any(n2.get(k) != nums.get(k) for k in counted | {k for k in n2 if k not in nums}):
            last = rows[-2][0] if len(rows) > 1 else {}
            clocks = [k for k, v in nums.items() if k in last and abs(v - last[k] - s["dt"]) < 1e-9]
            missed.append({"note": before, "clocks": clocks, "ago": 0, "order": order})
        d = np.abs(N.recorded(order, s, o)[78:95] - row[78:95])
        d = d[~np.isnan(d)]
        worst = max(worst, float(d.max()) if len(d) else 0.0)
    nums, strs = {}, {}
    flat(note, "", nums, strs)
    rows.append((nums, strs))
    every = rows + [a for _, a, _ in extra] + [b for _, _, b in extra]
    nk, sk = sorted({k for n, _ in every for k in n}), sorted({k for _, s_ in every for k in s_})
    table = lambda v: (np.array([[n.get(k, np.nan) for k in nk] for n, _ in v], np.float64).reshape(len(v), len(nk)),
                       np.array([[s_.get(k, "") for k in sk] for _, s_ in v], dtype="U40").reshape(len(v), len(sk)))
    (nums, strs), (n_was, s_was), (n_after, s_after) = table(rows), table([a for _, a, _ in extra]), table([b for _, _, b in extra])
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, nk=json.dumps(nk), sk=json.dumps(sk), nums=nums, strs=strs,
                        late=np.array([r for r, _, _ in extra], float).reshape(len(extra), len(ticks[0])),
                        late_was=n_was, late_was_words=s_was, late_after=n_after, late_after_words=s_after)
    return path.name, worst, odd


def notes(workers):
    files, bad, odds = sorted(EXAMPLES.glob("*.npz")), 0.0, set()
    with get_context("spawn").Pool(workers) as pool:
        for i, (name, worst, odd) in enumerate(pool.imap_unordered(noted, files, chunksize=1)):
            bad, odds = max(bad, worst), odds | ({odd} if odd else set())
            if i % 50 == 0:
                print(f"{i:4d} of {len(files)}  {name}", flush=True)
    print(f"the largest difference from the recorded answers: {bad}; settings that changed: {sorted(odds) or 'none'}")


def _first(path):
    """Where the thing was first seen in a recorded try (its first tick is the first of "take")."""
    with np.load(path) as z:
        return N.sense_of(z["ticks"][0])["thing"]


def _load(name):
    with np.load(T.folder() / "notes" / name) as z:
        return json.loads(str(z["nk"])), json.loads(str(z["sk"])), z["nums"], z["strs"]


def lay_out(files):
    """The layout, read off every notebook: (layout, and what is needed to fill a row: see `rows`)."""
    least = T.numbers()["note"]["least"]
    paths, words, lens = set(), {}, {}
    for f in files:
        nk, sk, nums, strs = _load(f.name)
        paths |= set(nk)
        lens[f.name] = len(nums)
        for i, k in enumerate(sk):
            words.setdefault(k, set()).update(set(strs[:, i].tolist()))
        for k in set(words) - set(sk):
            words[k].add("")
    for k in words:
        words[k].add("")
    paths = sorted(paths)
    stat = {k: [0, 0.0, 0.0, np.inf, -np.inf, True, True, 0] for k in paths}     # how many, sum, sum of squares, least, most, all whole, all whole ticks, times it ticked on
    tick = T.numbers()["note"]["tick_s"]
    there = {k: hashlib.sha1() for k in paths}
    for f in files:
        nk, _, nums, _ = _load(f.name)
        p0 = np.asarray(_first(f)[0], float)
        for k in paths:
            if k not in nk:
                there[k].update(bytes(lens[f.name]))
                continue
            v = nums[:, nk.index(k)]
            ok = ~np.isnan(v)
            there[k].update(ok.tobytes())
            v = v[ok] - (p0[int(k.rsplit(".", 1)[1])] if k.startswith(PLACES) else 0.0)
            if len(v):
                s = stat[k]
                s[0], s[1], s[2] = s[0] + len(v), s[1] + float(v.sum()), s[2] + float((v ** 2).sum())
                s[3], s[4], s[5] = min(s[3], float(v.min())), max(s[4], float(v.max())), s[5] and bool(np.all(v == np.round(v)))
                s[6] = s[6] and bool(np.all(np.abs(v / tick - np.round(v / tick)) < 1e-6))
                s[7] += int((np.abs(np.diff(nums[:, nk.index(k)]) - tick) < 1e-9).sum())
    kept = [k for k in paths if stat[k][4] - stat[k][3] > 0.0]          # (the same in every try: a setting, not memory)
    groups = {}
    for k in paths:
        groups.setdefault(there[k].hexdigest(), []).append(k)
    groups = sorted(groups.values())
    wordy = {k: sorted(v) for k, v in sorted(words.items()) if k not in NOT_KEPT and not k.endswith("#") and not set(v) <= {"", "<none>"}}
    names = kept + [f"there: {g[0]} (and {len(g) - 1} more)" for g in groups] + [f"{k} = {v!r}" for k, vs in wordy.items() for v in vs]
    # A clock: an entry that is always a whole number of ticks and ticks on (the step's time, the path's, how long the
    # hand has been calm). It is kept as a count of ticks, so that it can be rounded and never wears.
    clocks = [i for i, k in enumerate(kept) if stat[k][6] and not stat[k][5] and stat[k][7] > 100]
    unit = [tick if i in clocks else 1.0 for i in range(len(kept))]
    whole = [i for i, k in enumerate(kept) if stat[k][5] or i in clocks] + list(range(len(kept), len(kept) + len(groups)))
    # A number is told from its mean over all the tries, so that an entry that appears (the whole plan, in the first
    # tick) changes by how far it is from the usual, not by its whole size. And it is brought to size by its spread,
    # but by no less than a quarter of the room between its least and its most: an entry that is nearly always the
    # same and rarely another value has a tiny spread, and counted in that the rare change swamped everything else
    # (the first fitting: one entry was 200 times all the others together).
    mean = [0.0 if stat[k][5] or i in clocks else stat[k][1] / stat[k][0] for i, k in enumerate(kept)]
    scale = [1.0 if stat[k][5] or i in clocks else max(least, (stat[k][4] - stat[k][3]) / 4.0, float(np.sqrt(max(0.0, stat[k][2] / stat[k][0] - (stat[k][1] / stat[k][0]) ** 2)))) for i, k in enumerate(kept)]
    scale += [1.0] * (len(names) - len(kept))
    at, spans = len(kept) + len(groups), []
    empty = [0.0] * len(names)
    for k, vs in wordy.items():
        spans.append([at, len(vs)])
        empty[at + vs.index("")] = 1.0
        if k == "step":
            step = [at, vs]
        at += len(vs)
    decided = sorted(set(whole) | {i for a, n in spans for i in range(a, a + n)})
    lay = {"names": names, "decided": decided, "whole": whole, "words": spans, "step": step, "empty": empty, "scale": scale, "mean": mean, "unit": unit, "clocks": clocks,
           "numbers": len(kept), "there": len(groups), "left_out_as_settings": len(paths) - len(kept)}
    return lay, {"kept": kept, "groups": groups, "wordy": wordy}


def rows(name, p0, lay, how):
    """A try's notebooks as rows: one a tick as it came in, and the last as it went out."""
    return as_rows(*_load(name), p0, lay, how)


def as_rows(nk, sk, nums, strs, p0, lay, how):
    r = np.zeros((len(nums), len(lay["names"])), np.float32)
    for i, k in enumerate(how["kept"]):
        if k in nk:
            v = nums[:, nk.index(k)] - (p0[int(k.rsplit(".", 1)[1])] if k.startswith(PLACES) else 0.0)
            r[:, i] = np.where(np.isnan(v), 0.0, (v - lay["mean"][i]) / lay["unit"][i])
    for j, g in enumerate(how["groups"]):
        if g[0] in nk:
            r[:, len(how["kept"]) + j] = ~np.isnan(nums[:, nk.index(g[0])])
    at = len(how["kept"]) + len(how["groups"])
    for k, vs in how["wordy"].items():
        col = strs[:, sk.index(k)] if k in sk else np.full(len(nums), "")
        for v in vs:
            r[:, at] = col == v
            at += 1
    return r


def answered(before, after, lay):
    """What is to be answered about the notebook: how the row changes, and of each clock which of its four things it
    does (stays, ticks on, starts again at nought, or at one)."""
    d = after - before
    said = np.zeros((len(d), T.CLOCK * len(lay["clocks"])), np.float32)
    for k, i in enumerate(lay["clocks"]):
        step, to = np.round(d[:, i]), np.round(after[:, i])
        what = np.where(step == 0, 0, np.where(step == 1, 1, np.where(to == 0, 2, np.where(to == 1, 3, 0))))
        said[np.arange(len(d)), T.CLOCK * k + what] = 1.0
    return np.concatenate([d, said], 1)


def _table(job):
    path, lay, how = job
    T.layout.cache_clear()
    with np.load(path) as z:
        ticks, given = z["ticks"], json.loads(str(z["given"]))
    seen0 = _first(path)
    seen0 = [list(seen0[0]), list(seen0[1])]
    r, thing = rows(path.name, np.asarray(seen0[0], float), lay, how), N.thing_row(given)
    assert len(r) == len(ticks) + 1, path
    xs, ys, note = [], [], answered(r[:-1], r[1:], lay)
    for k, row in enumerate(ticks):
        order, sense = N.ORDERS[int(row[0])], N.sense_of(row)
        xs.append(T.asked(order, thing, sense, seen0, r[k]))
        ys.append(np.concatenate([N.answer(N.out_of(row), sense), note[k]]))
    main = len(xs)
    with np.load(T.folder() / "notes" / path.name) as z:  # the moments just after a change the notebook missed
        nk, sk, late = json.loads(str(z["nk"])), json.loads(str(z["sk"])), z["late"]
        was = as_rows(nk, sk, z["late_was"], z["late_was_words"], np.asarray(seen0[0], float), lay, how)
        after = as_rows(nk, sk, z["late_after"], z["late_after_words"], np.asarray(seen0[0], float), lay, how)
    note = answered(was, after, lay)
    for k, row in enumerate(late):
        order, sense = N.ORDERS[int(row[0])], N.sense_of(row)
        xs.append(T.asked(order, thing, sense, seen0, was[k]))
        ys.append(np.concatenate([N.answer(N.out_of(row), sense), note[k]]))
    out = T.folder() / "rows" / path.name
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez(out, x=np.array(xs, np.float32), y=np.array(ys, np.float32), main=main)
    return path.name


def tables(workers):
    files = sorted(EXAMPLES.glob("*.npz"))
    lay, how = lay_out(files)
    (T.folder() / "layout.json").write_text(json.dumps(lay))
    (T.folder() / "layout_paths.json").write_text(json.dumps(how, indent=1))
    T.layout.cache_clear()
    print(f"the clocks: {[how['kept'][i] for i in lay['clocks']]}")
    print(f"the notebook as a row: {len(lay['names'])} places ({lay['numbers']} numbers, {lay['there']} that say whether entries are there, "
          f"{len(lay['names']) - lay['numbers'] - lay['there']} for words); {lay['left_out_as_settings']} entries left out, the same in every try")
    with get_context("spawn").Pool(workers) as pool:
        for i, name in enumerate(pool.imap_unordered(_table, [(f, lay, how) for f in files], chunksize=4)):
            if i % 100 == 0:
                print(f"{i:4d} of {len(files)}  {name}", flush=True)
    held, sets = N.numbers()["train"]["held_tries"], {"": [], "h": []}
    for f in files:
        sets["h" if int(f.stem.rsplit("__", 1)[1]) in held else ""].append(f.name)
    for key, names in sets.items():
        parts = [np.load(T.folder() / "rows" / n) for n in names]
        np.save(T.folder() / f"x{key}.npy", np.concatenate([p["x"][:int(p["main"])] for p in parts]))
        np.save(T.folder() / f"y{key}.npy", np.concatenate([p["y"][:int(p["main"])] for p in parts]))
        np.save(T.folder() / f"len{key}.npy", np.array([int(p["main"]) for p in parts]))
        np.save(T.folder() / f"x{key}_late.npy", np.concatenate([p["x"][int(p["main"]):] for p in parts]))
        np.save(T.folder() / f"y{key}_late.npy", np.concatenate([p["y"][int(p["main"]):] for p in parts]))
        print(f"{'kept out' if key else 'taught'}: {sum(int(p['main']) for p in parts)} ticks of {len(names)} tries, and "
              f"{sum(len(p['x']) - int(p['main']) for p in parts)} moments just after a missed change; asked {parts[0]['x'].shape[1]} numbers, answered {parts[0]['y'].shape[1]}")


def fit(argv):
    subprocess.run([str(ROOT / N.numbers()["train"]["python"]), str(ROOT / "sim" / "twinfit.py"), *argv], check=True)


def off():
    """How far its answers are from grip's, each tick asked with grip's own notebook (not yet its own); and of its
    choices (the notebook's words, yes-or-no entries and clocks), how many are right on the tick and how many near:
    made a tick or two before grip makes them, or made when it is asked a few ticks late."""
    from robot.grip import decide as D
    from sim.train import PARTS
    lay, w, w2, spec = T.layout(), dict(np.load(T.folder() / "weights.npz")), dict(np.load(T.folder() / "weights2.npz")), T.choices()
    A, R, res, d = T.ANSWER, len(lay["names"]), {}, T.numbers()["decide"]
    asked = [j for j, g in enumerate(spec) if g["out"] is not None]
    states = [j for j in asked if spec[j]["kind"] != "clock"]
    forward = lambda net, x: np.concatenate([N.forward(net, x[i:i + 32768]) for i in range(0, len(x), 32768)])
    for key, name in (("", "taught"), ("h", "kept_out")):
        x, y, lens = (np.load(T.folder() / f"{n}{key}.npy") for n in ("x", "y", "len"))
        row = x[:, -R:].astype(float)
        was, want = D.classes(spec, row, row + y[:, A:A + R], y[:, A + R:])
        got = D.chosen(spec, row, forward(w, x), d["follow"])           # what the first network decides …
        after = D.put(spec, lay, row, got).astype(np.float32)
        p = forward(w2, np.concatenate([x, after], 1))[:, :A + R]       # … and the second's answer after it
        p[:, A:][:, lay["decided"]] = after - row[:, lay["decided"]]
        y = y[:, :A + R]
        r = {"ticks": int(len(x)), "tries": int(len(lens))}
        for what, cols, unit, per in PARTS[:3]:
            miss = (p[:, cols] - y[:, cols]) * per
            r[what] = {"unit": unit, "typical": round(float(np.sqrt((miss ** 2).mean())), 5)}
        done = y[:, 13] >= 0.5
        r["done"] = {"said_on_the_tick": int(((p[:, 13] >= 0.5) & done).sum()), "of": int(done.sum()), "said_wrongly": int(((p[:, 13] >= 0.5) & ~done).sum())}
        first = np.concatenate([[0], np.cumsum(lens)[:-1]])
        new = np.zeros(len(x), bool)
        new[first] = True
        change = want != was                             # a word or a value that grip changes in this tick
        for j, g in enumerate(spec):                     # (a clock: it does another thing than the tick before)
            if g["kind"] == "clock":
                change[1:, j], change[first, j] = want[1:, j] != want[:-1, j], True
        wrong = got != want
        # a miss that is only early: the network already says what grip says one or two ticks on
        soon, coming, said_before = np.zeros(wrong.shape, bool), np.zeros(wrong.shape, bool), np.zeros(wrong.shape, bool)
        for k in range(1, d["early"] + 1):
            same = np.ones(len(x) - k, bool)
            for i in range(1, k + 1):
                same &= ~new[i:len(x) - k + i]
            soon[:-k] |= (got[:-k] == want[k:]) & same[:, None]
            coming[:-k] |= change[k:] & same[:, None]
            said_before[k:] |= (got[:-k] == want[k:]) & same[:, None]
        near_wrong = wrong & ~(soon & coming)
        tries = lambda bad: int(sum(not bad[a:a + n].any() for a, n in zip(first, lens)))
        xl, yl = np.load(T.folder() / f"x{key}_late.npy"), np.load(T.folder() / f"y{key}_late.npy")
        rowl = xl[:, -R:].astype(float)
        wasl, wantl = D.classes(spec, rowl, rowl + yl[:, A:A + R], yl[:, A + R:])
        gotl = D.chosen(spec, rowl, forward(w, xl), d["follow"])
        ch, chl = change[:, states], (wantl != wasl)[:, states]
        r["choices"] = {
            "ticks_with_one_wrong": int(wrong[:, asked].any(1).sum()),
            "tries_with_none_wrong": tries(wrong[:, asked]),
            "ticks_with_one_wrong_and_not_only_early": int(near_wrong[:, asked].any(1).sum()),
            "tries_with_none_wrong_or_only_early": tries(near_wrong[:, asked]),
            "changes_grip_makes": int(ch.sum()),
            "made_on_the_tick": int((ch & ~wrong[:, states]).sum()),
            "not_on_the_tick_but_said_a_tick_or_two_before": int((ch & wrong[:, states] & said_before[:, states]).sum()),
            "changes_made_where_grip_makes_none_then_or_soon": int(((got != was)[:, states] & ~ch & ~coming[:, states]).sum()),
            "asked_late": {"moments": int(len(xl)), "all_choices_right": int((gotl == wantl)[:, asked].all(1).sum()),
                           "changes_grip_makes_then": int(chl.sum()), "made": int((chl & (gotl == wantl)[:, states]).sum())}}
        worst = sorted(((int(near_wrong[:, j].sum()), int(change[:, j].sum()), spec[j]["name"]) for j in asked), reverse=True)[:12]
        r["choices"]["most_missed"] = [{"entry": n, "wrong_and_not_only_early": a, "changes": c} for a, c, n in worst if a]
        cont = np.ones(R, bool)
        cont[lay["decided"]] = False
        err = np.abs(p[:, A:][:, cont] - y[:, A:][:, cont]) / np.asarray(lay["scale"])[cont]
        r["numbers"] = {"typical_miss_in_their_own_spread": round(float(np.sqrt((err ** 2).mean())), 5),
                        "typical_miss_first_tick": round(float(np.sqrt((err[first] ** 2).mean())), 5)}
        res[name] = r
        print(name, json.dumps(r, indent=1))
    (T.folder() / "off.json").write_text(json.dumps(res, indent=1))


def tried(job):
    import sim.run as R
    from robot.grip.grip import grip
    thing, k, away, place = job
    R.grip = T.twin
    try:
        r = R.run(thing, away, place)
        out = {"ok": bool(r["success"]), "why": r["why"], "lifted": bool(r.get("lifted")), "pushed_mm": r.get("pushed_mm")}
    except Exception as e:                               # (a network may tell the hand something the run cannot carry out)
        out = {"ok": False, "why": f"broke: {type(e).__name__}: {e}", "lifted": False, "pushed_mm": None}
    finally:
        R.grip = grip
    return thing["name"], k, out


def try_(names, workers):
    from sim.examples import tries
    from sim.world.groups import things
    c = tomllib.loads((ROOT / "sim" / "run.toml").read_text())
    chosen = [t for t in things() if not t.get("later") and (not names or t["name"] in names)]
    jobs, res = [(t, k, away, place) for t in chosen for k, (away, place) in enumerate(tries(c))], {}
    with get_context("spawn").Pool(min(workers, c["check"]["workers"], len(jobs))) as pool:
        for name, k, out in pool.imap_unordered(tried, jobs, chunksize=1):
            res.setdefault(name, {})[k] = out
            if len(res[name]) == len(tries(c)):
                v = [res[name][i] for i in sorted(res[name])]
                whys = sorted({x["why"].split(";")[0].split(" (")[0] for x in v if not x["ok"]})
                print(f"{name:24s} {sum(x['ok'] for x in v):2d}/{len(v)}  lifted {sum(x['lifted'] for x in v):2d}  "
                      f"{''.join('.' if x['ok'] else 'x' for x in v)}  {'; '.join(whys)[:90]}", flush=True)
    path = T.folder() / "tries.json"
    known = json.loads(path.read_text()) if path.exists() else {}
    known.update({name: [v[i] for i in sorted(v)] for name, v in res.items()})
    path.write_text(json.dumps(known, indent=1))
    held = N.numbers()["train"]["held_tries"]
    every = sum(1 for v in res.values() if all(x["ok"] for x in v.values()))
    ok = lambda keep: (sum(x["ok"] for v in res.values() for k, x in v.items() if keep(k)), sum(1 for v in res.values() for k in v if keep(k)))
    print(f"→ {every} of {len(res)} things pass every try; taught tries {ok(lambda k: k not in held)}, tries kept out {ok(lambda k: k in held)}")


def main(argv):
    workers = tomllib.loads((ROOT / "sim" / "run.toml").read_text())["check"]["workers"]
    what, rest = (argv[0] if argv else ""), argv[1:]
    if what == "notes":
        notes(workers)
    elif what == "tables":
        tables(workers)
    elif what == "fit":
        fit(rest)
    elif what == "off":
        off()
    elif what == "try":
        try_(rest, workers)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
