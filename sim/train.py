"""The neural network trained to answer as grip does (robot/grip/network.py), on the examples sim/examples.py
recorded. Every tick of a recorded try is one example: what grip was asked, with the note the network would hold if it
had answered as grip did until then, and what grip answered. And every tick of the tries the network itself was in
charge of (sim/examples.py --turn N): the moment as the network came to it, and what grip said beside it.

    python sim/train.py                 train, and write the weights and data/grip/network/report.json
    python sim/train.py --epochs 5      a short one

This file turns the recorded tries into two tables of numbers and measures the trained network; the fitting itself is
PyTorch's (sim/fit.py, run with this project's own .venv: network.toml [train] `python`). It measures the network on
tries it was not trained on (`held_tries`, `held_things`): how far its answer is from grip's, tick by tick, with
grip's own past answers in its note. That is not yet the hand doing a thing: sim/trynet.py puts the network in
grip's place."""
import hashlib, json, os, subprocess, sys, time, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
try:
    import mujoco  # noqa: F401
except ModuleNotFoundError:
    py = tomllib.loads((ROOT / "old.toml").read_text())["handsim"]["python"]
    os.execv(py, [py, *sys.argv])

import argparse                                          # noqa: E402

import numpy as np                                       # noqa: E402

from robot.grip import network as N                      # noqa: E402

EXAMPLES = ROOT / "data" / "grip" / "examples"
# what the answer's columns are, for the report: (name, columns, the unit's name, what one unit of the row is in it)
PARTS = (("the fingers' and thumb's strings (0 open to 1 closed)", slice(0, 3), "of the way", 1.0),
         ("the spread, the thumb's swing and lean", slice(3, 6), "degrees", 57.29578),
         ("where the wrist goes next", slice(6, 9), "mm a tick", 1.0),
         ("how the wrist turns next", slice(9, 12), "degrees a tick", 0.5729578),
         ("how hard the fingers are held at their stop", slice(15, 16), "N", 100.0),
         ("how much harder the two strings pull", slice(17, 19), "N", 50.0))
FLAGS = (("the hand is moved", 12), ("done", 13), ("held at the stop by a pull", 14), ("the strings pull harder", 16))


def _kept():
    """Where the examples are kept as rows of numbers once worked out: a folder named by how a row is made (the
    network's own file and its scales), so that rows made another way are never mixed in."""
    made = (ROOT / "robot" / "grip" / "network.py").read_bytes() + json.dumps(N.numbers()["scale"], sort_keys=True).encode()
    return ROOT / "data" / "grip" / "network" / "rows" / hashlib.sha1(made).hexdigest()[:10]


def rows_of(path):
    """One recorded try as examples: (asked, answered), tick by tick, the note carried as if the network had answered
    as grip did. Worked out once and kept (`_kept`)."""
    kept = _kept() / path.relative_to(EXAMPLES)
    if kept.exists() and kept.stat().st_mtime >= path.stat().st_mtime:
        with np.load(kept) as z:
            return z["x"], z["y"]
    x, y = _rows_of(path)
    kept.parent.mkdir(parents=True, exist_ok=True)
    np.savez(kept, x=x, y=y)
    return x, y


def _rows_of(path):
    with np.load(path) as z:
        ticks, given = z["ticks"], json.loads(str(z["given"]))
    thing, note, xs, ys = N.thing_row(given), {}, [], []
    for row in ticks:
        order, sense = N.ORDERS[int(row[0])], N.sense_of(row)
        note = N.begin(note, order, sense)
        if len(row) > 95:                                # a try the network was in charge of: the last answer is the one it had in its note
            note["last"] = [float(v) for v in row[95:95 + N.LAST]]
        y = N.answer(N.out_of(row), sense)
        xs.append(N.asked(order, thing, sense, note))
        ys.append(y)
        note["last"] = N.remembered(y)
    return np.array(xs, np.float32), np.array(ys, np.float32)


def load(c):
    """Every recorded try, split: trained on, a try kept out, a thing kept out."""
    sets = {"train": [], "try": [], "thing": []}
    names = set()
    for path in sorted(EXAMPLES.glob("**/*.npz")):          # grip's own tries, and every turn the network has had (turnN/)
        with np.load(path) as z:
            name = str(z["name"])
        k = int(path.stem.rsplit("__", 1)[1])
        names.add(name)
        sets["thing" if name in c["held_things"] else "try" if k in c["held_tries"] else "train"].append(rows_of(path))
    cat = lambda v: (np.concatenate([x for x, _ in v]), np.concatenate([y for _, y in v])) if v else None
    return {k: cat(v) for k, v in sets.items()}, {k: len(v) for k, v in sets.items()}, len(names)


def fit(x, y, epochs):
    """The fitting, by PyTorch in this project's own Python (sim/fit.py): the two tables in, the weights out."""
    n = N.numbers()
    path = ROOT / Path(n["net"]["weights"]).parent
    path.mkdir(parents=True, exist_ok=True)
    np.save(path / "x.npy", x)
    np.save(path / "y.npy", y)
    subprocess.run([str(ROOT / n["train"]["python"]), str(ROOT / "sim" / "fit.py"), str(epochs)], check=True)
    (path / "x.npy").unlink()
    (path / "y.npy").unlink()
    N.weights.cache_clear()
    return N.weights()


def off(w, xy):
    """How far the network's answers are from grip's on these examples: each part's typical miss in its own unit, and
    how often each yes-or-no answer is right."""
    if xy is None:
        return None
    x, y = xy
    p = np.concatenate([N.forward(w, x[i:i + 65536]) for i in range(0, len(x), 65536)])
    out = {"ticks": int(len(x)), "parts": [], "flags": []}
    for name, cols, unit, per in PARTS:
        d = (p[:, cols] - y[:, cols]) * per
        out["parts"].append({"what": name, "unit": unit, "typical": round(float(np.sqrt((d ** 2).mean())), 4),
                             "worst_in_100": round(float(np.percentile(np.abs(d), 99)), 4)})
    for name, col in FLAGS:
        out["flags"].append({"what": name, "right": round(float(((p[:, col] >= 0.5) == (y[:, col] >= 0.5)).mean()), 5)})
    return out


def main(argv):
    n = dict(N.numbers())
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=n["train"]["epochs"])
    a = ap.parse_args(argv)
    began = time.time()                                  # (how long the training took: for the report only, never for a result)
    sets, counts, things = load(n["train"])
    x, y = sets["train"]
    print(f"{len(x)} examples of {things} things ({counts['train']} tries); kept out: {counts['try']} tries, {counts['thing']} tries of whole things")
    w = fit(x, y, a.epochs)
    path = ROOT / n["net"]["weights"]
    report = {"things": things, "examples": int(len(x)), "asked": int(x.shape[1]), "answers": int(y.shape[1]), "layers": n["net"]["hidden"],
              "times_through": a.epochs, "minutes": round((time.time() - began) / 60.0, 1),
              "trained_on": off(w, sets["train"]), "a_try_kept_out": off(w, sets["try"]), "a_thing_kept_out": off(w, sets["thing"])}
    (path.parent / "report.json").write_text(json.dumps(report, indent=1))
    for key in ("trained_on", "a_try_kept_out", "a_thing_kept_out"):
        r = report[key]
        if r:
            print(f"{key.replace('_', ' ')} ({r['ticks']} ticks):")
            for part in r["parts"]:
                print(f"    {part['what']:52s} off by {part['typical']:8.4f} {part['unit']} typically, {part['worst_in_100']:8.4f} one tick in a hundred")
            print("    " + "; ".join(f"{f['what']}: right {100 * f['right']:.2f} %" for f in r["flags"]))
    print(f"→ {path}")


if __name__ == "__main__":
    main(sys.argv[1:])
